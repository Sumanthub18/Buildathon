from typing import Any

from utils.helpers import utc_now_iso
from .supabase_client import SupabaseClientFactory


class AdminError(Exception):
    """Domain exception for admin authorization, lookup, or verification errors."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class AdminService:
    """Manages admin account verifications, user status moderation, and reported listings."""

    STATUS_ALIASES = {
        "pending": "pending",
        "verified": "verified",
        "approved": "verified",
        "rejected": "rejected",
        "suspended": "suspended",
    }

    STATUS_TO_ACCOUNT = {
        "pending": ("pending", False),
        "verified": ("active", True),
        "rejected": ("rejected", False),
        "suspended": ("suspended", False),
    }

    ROLE_TO_ENTITY = {
        "donor": ("donor_profiles", "donor_profile"),
        "ngo": ("ngo_profiles", "ngo_profile"),
        "volunteer": ("volunteer_profiles", "volunteer_profile"),
    }

    def __init__(
        self,
        supabase_factory: SupabaseClientFactory,
        notification_service: Any = None,
    ) -> None:
        self._supabase = supabase_factory
        self._notifications = notification_service

    @classmethod
    def normalize_verification_status(cls, raw_status: Any) -> str:
        """Normalize verification status strings to canonical values."""
        if not isinstance(raw_status, str):
            raise AdminError("Field 'status' must be a string.", 400)
        normalized = cls.STATUS_ALIASES.get(raw_status.strip().lower())
        if not normalized:
            raise AdminError(
                "Invalid verification status. Allowed values: pending, verified, rejected, suspended.",
                400,
            )
        return normalized

    def list_users(
        self,
        access_token: str,
        role: str | None = None,
        account_status: str | None = None,
    ) -> list[dict[str, Any]]:
        """List registered users with optional role and account_status filters."""
        client = self._supabase.get_user_client(access_token)
        query = client.table("users").select(
            "id, email, full_name, phone, role, account_status, avatar_url, created_at, updated_at"
        )
        if role:
            query = query.eq("role", role.strip().lower())
        if account_status:
            query = query.eq("account_status", account_status.strip().lower())

        res = query.execute()
        return getattr(res, "data", None) or []

    def list_profiles(
        self,
        access_token: str,
        profile_type: str | None = None,
        verification_status: str | None = None,
    ) -> dict[str, list[dict[str, Any]]]:
        """List donor and NGO profiles for admin review."""
        client = self._supabase.get_user_client(access_token)
        selected_types = (
            [profile_type.strip().lower()]
            if profile_type
            else ["donor", "ngo"]
        )
        for ptype in selected_types:
            if ptype not in ("donor", "ngo"):
                raise AdminError("Query param 'type' must be 'donor' or 'ngo'.", 400)

        norm_status = (
            self.normalize_verification_status(verification_status)
            if verification_status
            else None
        )

        result: dict[str, list[dict[str, Any]]] = {}
        for ptype in selected_types:
            table = "donor_profiles" if ptype == "donor" else "ngo_profiles"
            query = client.table(table).select("*")
            if norm_status:
                query = query.eq("verification_status", norm_status)
            res = query.execute()
            result[table] = getattr(res, "data", None) or []

        return result

    def list_pending_verifications(self, access_token: str) -> list[dict[str, Any]]:
        """Return pending verification requests ordered by submission time."""
        client = self._supabase.get_user_client(access_token)
        res = (
            client.table("admin_verifications")
            .select("*")
            .eq("status", "pending")
            .execute()
        )
        return getattr(res, "data", None) or []

    def list_verification_history(
        self,
        access_token: str,
        user_id: str | None = None,
        status: str | None = None,
    ) -> list[dict[str, Any]]:
        """Return historical verification and moderation audit records."""
        client = self._supabase.get_user_client(access_token)
        query = client.table("admin_verifications").select("*")
        if user_id:
            query = query.eq("user_id", user_id)
        if status:
            query = query.eq("status", self.normalize_verification_status(status))
        res = query.execute()
        return getattr(res, "data", None) or []

    def list_reported_listings(self, access_token: str) -> list[dict[str, Any]]:
        """View reported food listings from public.donations without processing them."""
        client = self._supabase.get_user_client(access_token)
        res = (
            client.table("donations")
            .select("*")
            .eq("is_reported", True)
            .execute()
        )
        return getattr(res, "data", None) or []

    def _fetch_target_user(self, client: Any, target_user_id: str) -> dict[str, Any]:
        res = (
            client.table("users")
            .select("id, email, full_name, phone, role, account_status")
            .eq("id", target_user_id)
            .limit(1)
            .execute()
        )
        rows = getattr(res, "data", None) or []
        if not rows:
            raise AdminError(f"User '{target_user_id}' not found.", 404)
        return rows[0]

    def _update_target_profile(
        self,
        client: Any,
        target_user_id: str,
        target_role: str,
        status: str,
        is_verified: bool,
    ) -> tuple[dict[str, Any] | None, str]:
        entity_info = self.ROLE_TO_ENTITY.get(target_role)
        if not entity_info:
            return None, "donor_profile"

        table_name, entity_type = entity_info
        profile_patch: dict[str, Any] = {"is_verified": is_verified}
        if target_role in ("donor", "ngo"):
            profile_patch["verification_status"] = status

        prof_res = (
            client.table(table_name)
            .update(profile_patch)
            .eq("user_id", target_user_id)
            .execute()
        )
        prof_rows = getattr(prof_res, "data", None) or []
        return (prof_rows[0] if prof_rows else None), entity_type

    def _upsert_verification_audit(
        self,
        client: Any,
        target_user_id: str,
        entity_type: str,
        audit_payload: dict[str, Any],
        verification_id: int | None,
    ) -> dict[str, Any]:
        if verification_id is not None:
            verif_res = (
                client.table("admin_verifications")
                .update(audit_payload)
                .eq("id", verification_id)
                .eq("user_id", target_user_id)
                .execute()
            )
            verif_rows = getattr(verif_res, "data", None) or []
            if not verif_rows:
                raise AdminError(
                    f"Verification record '{verification_id}' for user '{target_user_id}' not found.",
                    404,
                )
            return verif_rows[0]

        pending_res = (
            client.table("admin_verifications")
            .select("id")
            .eq("user_id", target_user_id)
            .eq("status", "pending")
            .limit(1)
            .execute()
        )
        pending_rows = getattr(pending_res, "data", None) or []
        if pending_rows:
            verif_res = (
                client.table("admin_verifications")
                .update(audit_payload)
                .eq("id", pending_rows[0]["id"])
                .execute()
            )
        else:
            verif_res = (
                client.table("admin_verifications")
                .insert(
                    {
                        "user_id": target_user_id,
                        "entity_type": entity_type,
                        **audit_payload,
                    }
                )
                .execute()
            )
        verif_rows = getattr(verif_res, "data", None) or []
        return verif_rows[0] if verif_rows else {
            "user_id": target_user_id,
            "entity_type": entity_type,
            **audit_payload,
        }

    def update_verification_status(
        self,
        admin_user: dict[str, Any],
        access_token: str,
        target_user_id: str,
        raw_status: str,
        reason: str | None = None,
        verification_id: int | None = None,
    ) -> dict[str, Any]:
        """Update user/profile verification status, audit log, and user notification."""
        status = self.normalize_verification_status(raw_status)
        if status in ("rejected", "suspended") and not (reason and str(reason).strip()):
            raise AdminError(
                f"A reason is required when setting status to '{status}'.", 400
            )
        if target_user_id == admin_user["id"] and status == "suspended":
            raise AdminError("Admins cannot suspend their own account.", 400)

        client = self._supabase.get_user_client(access_token)
        target_user = self._fetch_target_user(client, target_user_id)
        target_role = str(target_user.get("role", "")).lower()

        account_status, is_verified = self.STATUS_TO_ACCOUNT[status]
        clean_reason = str(reason).strip() if reason else f"Status updated to {status}"
        audit_payload = {
            "status": status,
            "review_notes": clean_reason,
            "reviewed_by": admin_user["id"],
            "reviewed_at": utc_now_iso(),
        }

        user_res = (
            client.table("users")
            .update({"account_status": account_status})
            .eq("id", target_user_id)
            .execute()
        )
        updated_users = getattr(user_res, "data", None) or []
        updated_user = (
            updated_users[0]
            if updated_users
            else {**target_user, "account_status": account_status}
        )

        updated_profile, entity_type = self._update_target_profile(
            client, target_user_id, target_role, status, is_verified
        )
        verification_record = self._upsert_verification_audit(
            client, target_user_id, entity_type, audit_payload, verification_id
        )

        if self._notifications is not None:
            self._notifications.try_emit(
                self._notifications.create_notification,
                {
                    "user_id": target_user_id,
                    "title": f"Account Verification Update: {status.title()}",
                    "message": f"Your account status is now '{status}'. {clean_reason}",
                    "notification_type": "verification",
                    "related_entity_type": "admin_verifications",
                    "related_entity_id": verification_record.get("id"),
                },
                access_token=access_token,
            )

        return {
            "user": updated_user,
            "profile": updated_profile,
            "verification": verification_record,
        }
