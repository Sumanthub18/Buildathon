from typing import Any

from utils.validators import (
    normalize_accepted_food_categories,
    validate_email,
    validate_required_fields,
)
from .supabase_client import SupabaseClientFactory


class ProfileError(Exception):
    """Domain exception for profile validation or persistence errors."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ProfileService:
    """Manages Donor, NGO, and Volunteer profiles in Supabase PostgreSQL."""

    ROLE_TABLE_MAP = {
        "donor": "donor_profiles",
        "ngo": "ngo_profiles",
        "volunteer": "volunteer_profiles",
    }

    ROLE_TO_ENTITY = {
        "donor": "donor_profile",
        "ngo": "ngo_profile",
        "volunteer": "volunteer_profile",
    }

    def __init__(
        self,
        supabase_factory: SupabaseClientFactory,
        notification_service: Any = None,
    ) -> None:
        self._supabase = supabase_factory
        self._notifications = notification_service

    def _get_role_table(self, role: str) -> str:
        table = self.ROLE_TABLE_MAP.get(role.lower())
        if not table:
            raise ProfileError(f"Role '{role}' does not have an extended profile table.", 400)
        return table

    def get_profile(self, user: dict[str, Any], access_token: str) -> dict[str, Any]:
        """Fetch the authenticated user's base record and role-specific profile."""
        role = str(user.get("role", "")).lower()
        result: dict[str, Any] = {"user": user, "profile": None}

        if role not in self.ROLE_TABLE_MAP:
            return result

        client = self._supabase.get_user_client(access_token)
        table = self._get_role_table(role)
        res = (
            client.table(table)
            .select("*")
            .eq("user_id", user["id"])
            .limit(1)
            .execute()
        )
        rows = getattr(res, "data", None) or []
        result["profile"] = rows[0] if rows else None
        return result

    def _build_donor_record(self, user: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        merged = {
            "full_name": payload.get("full_name", user.get("full_name")),
            "phone": payload.get("phone", user.get("phone")),
            "email": payload.get("email", user.get("email")),
            "address": payload.get("address"),
            "location": payload.get("location"),
        }
        valid, err = validate_required_fields(
            merged, ("full_name", "phone", "email", "address", "location")
        )
        if not valid:
            raise ProfileError(err or "Invalid donor profile data.", 400)

        email_ok, email_err = validate_email(merged["email"])
        if not email_ok:
            raise ProfileError(email_err or "Invalid email.", 400)

        record: dict[str, Any] = {
            "user_id": user["id"],
            "full_name": str(merged["full_name"]).strip(),
            "phone": str(merged["phone"]).strip(),
            "email": str(merged["email"]).strip().lower(),
            "address": str(merged["address"]).strip(),
            "location": str(merged["location"]).strip(),
        }
        for optional_key in (
            "organization_name",
            "donor_type",
            "city",
            "postal_code",
            "latitude",
            "longitude",
            "operating_hours",
        ):
            if optional_key in payload and payload[optional_key] is not None:
                record[optional_key] = payload[optional_key]
        return record

    def _build_ngo_record(self, user: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        merged = {
            "organization_name": payload.get("organization_name"),
            "registration_number": payload.get("registration_number"),
            "contact_person": payload.get("contact_person", user.get("full_name")),
            "phone": payload.get("phone", user.get("phone")),
            "address": payload.get("address"),
            "accepted_food_categories": payload.get("accepted_food_categories"),
        }
        valid, err = validate_required_fields(
            merged,
            (
                "organization_name",
                "registration_number",
                "contact_person",
                "phone",
                "address",
                "accepted_food_categories",
            ),
        )
        if not valid:
            raise ProfileError(err or "Invalid NGO profile data.", 400)

        categories, cat_err = normalize_accepted_food_categories(
            merged["accepted_food_categories"]
        )
        if not categories:
            raise ProfileError(cat_err or "Invalid accepted_food_categories.", 400)

        record: dict[str, Any] = {
            "user_id": user["id"],
            "organization_name": str(merged["organization_name"]).strip(),
            "registration_number": str(merged["registration_number"]).strip(),
            "contact_person": str(merged["contact_person"]).strip(),
            "phone": str(merged["phone"]).strip(),
            "address": str(merged["address"]).strip(),
            "dietary_preferences": (
                str(payload["dietary_preferences"]).strip()
                if payload.get("dietary_preferences")
                else None
            ),
            "food_requirements": (
                str(payload["food_requirements"]).strip()
                if payload.get("food_requirements")
                else None
            ),
            "accepted_food_categories": categories,
        }
        for optional_key in (
            "ngo_type",
            "location",
            "city",
            "postal_code",
            "latitude",
            "longitude",
            "daily_capacity_meals",
            "cold_storage_available",
        ):
            if optional_key in payload and payload[optional_key] is not None:
                record[optional_key] = payload[optional_key]
        return record

    def _build_volunteer_record(
        self, user: dict[str, Any], payload: dict[str, Any]
    ) -> dict[str, Any]:
        merged = {
            "full_name": payload.get("full_name", user.get("full_name")),
            "phone": payload.get("phone", user.get("phone")),
            "location": payload.get("location"),
        }
        valid, err = validate_required_fields(merged, ("full_name", "phone", "location"))
        if not valid:
            raise ProfileError(err or "Invalid volunteer profile data.", 400)

        is_available = payload.get("is_available", True)
        if not isinstance(is_available, bool):
            raise ProfileError("Field 'is_available' must be a boolean.", 400)

        record: dict[str, Any] = {
            "user_id": user["id"],
            "full_name": str(merged["full_name"]).strip(),
            "phone": str(merged["phone"]).strip(),
            "location": str(merged["location"]).strip(),
            "is_available": is_available,
        }
        for optional_key in (
            "vehicle_type",
            "license_plate",
            "service_area",
            "max_capacity_kg",
        ):
            if optional_key in payload and payload[optional_key] is not None:
                record[optional_key] = payload[optional_key]
        return record

    def upsert_profile(
        self,
        user: dict[str, Any],
        access_token: str,
        payload: dict[str, Any],
        expected_role: str | None = None,
    ) -> dict[str, Any]:
        """Create or update the authenticated user's role-specific profile."""
        role = str(user.get("role", "")).lower()
        if expected_role and role != expected_role.lower():
            raise ProfileError(f"Endpoint restricted to '{expected_role}' accounts.", 403)

        builders = {
            "donor": self._build_donor_record,
            "ngo": self._build_ngo_record,
            "volunteer": self._build_volunteer_record,
        }
        builder = builders.get(role)
        if not builder:
            raise ProfileError(f"Role '{role}' does not support extended profiles.", 400)

        record = builder(user, payload)
        table = self._get_role_table(role)
        client = self._supabase.get_user_client(access_token)

        existing_res = (
            client.table(table)
            .select("id")
            .eq("user_id", user["id"])
            .limit(1)
            .execute()
        )
        existing_rows = getattr(existing_res, "data", None) or []

        try:
            if existing_rows:
                update_payload = {k: v for k, v in record.items() if k != "user_id"}
                res = (
                    client.table(table)
                    .update(update_payload)
                    .eq("user_id", user["id"])
                    .execute()
                )
            else:
                res = client.table(table).insert(record).execute()
        except Exception as exc:
            raise ProfileError(f"Failed to save profile: {exc}", 400) from exc

        rows = getattr(res, "data", None) or []
        saved_profile = rows[0] if rows else record

        if not existing_rows:
            self._ensure_pending_verification(client, user, access_token)

        return saved_profile

    def _ensure_pending_verification(
        self,
        client: Any,
        user: dict[str, Any],
        access_token: str,
        document_url: str | None = None,
    ) -> dict[str, Any] | None:
        """Create a pending admin verification record on first profile creation and alert admins."""
        role = str(user.get("role", "")).lower()
        entity_type = self.ROLE_TO_ENTITY.get(role)
        if not entity_type:
            return None

        existing = (
            client.table("admin_verifications")
            .select("*")
            .eq("user_id", user["id"])
            .eq("entity_type", entity_type)
            .eq("status", "pending")
            .limit(1)
            .execute()
        )
        existing_rows = getattr(existing, "data", None) or []
        if existing_rows:
            return existing_rows[0]

        verif_payload: dict[str, Any] = {
            "user_id": user["id"],
            "entity_type": entity_type,
            "status": "pending",
            "reviewed_by": None,
        }
        if document_url:
            verif_payload["document_url"] = str(document_url).strip()

        verif_res = client.table("admin_verifications").insert(verif_payload).execute()
        verif_rows = getattr(verif_res, "data", None) or []
        created = verif_rows[0] if verif_rows else verif_payload

        if self._notifications is not None:
            self._notifications.try_emit(
                self._notifications.notify_admins_important_event,
                event_kind="verification",
                summary=f"New {role} verification request submitted by {user.get('full_name') or user.get('email')}.",
                related_entity_type="admin_verifications",
                related_entity_id=created.get("id"),
                access_token=access_token,
            )
        return created

    def submit_verification_request(
        self,
        user: dict[str, Any],
        access_token: str,
        document_url: str | None = None,
    ) -> dict[str, Any]:
        """Explicitly submit or re-submit a verification request for the authenticated user."""
        role = str(user.get("role", "")).lower()
        if role not in self.ROLE_TO_ENTITY:
            raise ProfileError(f"Role '{role}' does not require verification.", 400)

        client = self._supabase.get_user_client(access_token)
        record = self._ensure_pending_verification(
            client, user, access_token, document_url=document_url
        )
        if not record:
            raise ProfileError("Unable to create verification request.", 400)
        return record

    def set_volunteer_availability(
        self, user: dict[str, Any], access_token: str, is_available: Any
    ) -> dict[str, Any]:
        """Update only a volunteer's availability status."""
        if str(user.get("role", "")).lower() != "volunteer":
            raise ProfileError("Only volunteer accounts can update availability status.", 403)
        if not isinstance(is_available, bool):
            raise ProfileError("Field 'is_available' must be a boolean.", 400)

        client = self._supabase.get_user_client(access_token)
        try:
            res = (
                client.table("volunteer_profiles")
                .update({"is_available": is_available})
                .eq("user_id", user["id"])
                .execute()
            )
        except Exception as exc:
            raise ProfileError(f"Failed to update availability: {exc}", 400) from exc

        rows = getattr(res, "data", None) or []
        if not rows:
            raise ProfileError("Volunteer profile not found. Create your profile first.", 404)
        return rows[0]

    def get_volunteer_task_history(
        self, user: dict[str, Any], access_token: str
    ) -> list[dict[str, Any]]:
        """Retrieve volunteer task history from volunteer_tasks for the authenticated volunteer."""
        if str(user.get("role", "")).lower() != "volunteer":
            raise ProfileError("Only volunteer accounts can view volunteer task history.", 403)

        client = self._supabase.get_user_client(access_token)
        prof_res = (
            client.table("volunteer_profiles")
            .select("id")
            .eq("user_id", user["id"])
            .limit(1)
            .execute()
        )
        prof_rows = getattr(prof_res, "data", None) or []
        if not prof_rows:
            raise ProfileError("Volunteer profile not found. Create your profile first.", 404)

        volunteer_profile_id = prof_rows[0]["id"]
        tasks_res = (
            client.table("volunteer_tasks")
            .select("*")
            .eq("volunteer_id", volunteer_profile_id)
            .execute()
        )
        return getattr(tasks_res, "data", None) or []
