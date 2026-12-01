import logging
from typing import Any, Iterable

from utils.helpers import utc_now_iso
from utils.validators import validate_required_fields
from .supabase_client import SupabaseClientFactory, SupabaseConfigError

logger = logging.getLogger(__name__)


class NotificationError(Exception):
    """Domain exception for notification validation, authorization, or DB errors."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class NotificationService:
    """Centralized notification manager and event dispatcher backed by Supabase PostgreSQL."""

    VALID_TYPES = ("system", "donation", "request", "task", "verification", "report")
    VALID_DECISIONS = ("accepted", "rejected")
    VALID_DELIVERY_STATUSES = ("assigned", "picked_up", "in_transit", "delivered", "cancelled")
    VALID_ADMIN_EVENTS = ("report", "verification")

    def __init__(self, supabase_factory: SupabaseClientFactory) -> None:
        self._supabase = supabase_factory

    def _get_write_client(self, access_token: str | None = None):
        """Prefer service-role client for system cross-user notifications, else JWT client."""
        admin_client = self._supabase.get_admin_client()
        if admin_client is not None:
            return admin_client
        if access_token:
            return self._supabase.get_user_client(access_token)
        return self._supabase.get_anon_client()

    @staticmethod
    def _parse_optional_bigint(value: Any, field_name: str) -> int | None:
        if value is None or value == "":
            return None
        try:
            parsed = int(value)
        except (TypeError, ValueError) as exc:
            raise NotificationError(f"Field '{field_name}' must be an integer ID.", 400) from exc
        if parsed <= 0:
            raise NotificationError(f"Field '{field_name}' must be greater than zero.", 400)
        return parsed

    @staticmethod
    def _coerce_bigint_or_none(value: Any) -> int | None:
        if isinstance(value, bool) or value is None:
            return None
        try:
            parsed = int(value)
            return parsed if parsed > 0 else None
        except (TypeError, ValueError):
            return None

    @classmethod
    def _build_record(cls, payload: dict[str, Any]) -> dict[str, Any]:
        valid, err = validate_required_fields(payload, ("user_id", "title", "message"))
        if not valid:
            raise NotificationError(err or "Invalid notification payload.", 400)

        notif_type = str(payload.get("notification_type", "system")).strip().lower()
        if notif_type not in cls.VALID_TYPES:
            raise NotificationError(
                f"Invalid notification_type '{notif_type}'. Allowed: {', '.join(cls.VALID_TYPES)}.",
                400,
            )

        record: dict[str, Any] = {
            "user_id": str(payload["user_id"]).strip(),
            "title": str(payload["title"]).strip(),
            "message": str(payload["message"]).strip(),
            "notification_type": notif_type,
            "related_donation_id": cls._parse_optional_bigint(
                payload.get("related_donation_id"), "related_donation_id"
            ),
            "related_request_id": cls._parse_optional_bigint(
                payload.get("related_request_id"), "related_request_id"
            ),
            "related_task_id": cls._parse_optional_bigint(
                payload.get("related_task_id"), "related_task_id"
            ),
            "related_entity_type": (
                str(payload["related_entity_type"]).strip()
                if payload.get("related_entity_type")
                else None
            ),
            "related_entity_id": cls._parse_optional_bigint(
                payload.get("related_entity_id"), "related_entity_id"
            ),
            "is_read": False,
        }
        return record

    def create_notification(
        self, payload: dict[str, Any], access_token: str | None = None
    ) -> dict[str, Any]:
        """Insert a single notification row into public.notifications."""
        record = self._build_record(payload)
        client = self._get_write_client(access_token)
        try:
            res = client.table("notifications").insert(record).execute()
        except Exception as exc:
            raise NotificationError(f"Failed to create notification: {exc}", 400) from exc
        rows = getattr(res, "data", None) or []
        return rows[0] if rows else record

    def create_bulk_notifications(
        self, payloads: list[dict[str, Any]], access_token: str | None = None
    ) -> list[dict[str, Any]]:
        """Insert multiple notification records cleanly, returning created rows."""
        if not payloads:
            return []
        records = [self._build_record(item) for item in payloads]
        client = self._get_write_client(access_token)
        try:
            res = client.table("notifications").insert(records).execute()
        except Exception as exc:
            raise NotificationError(f"Failed to create notifications: {exc}", 400) from exc
        return getattr(res, "data", None) or records

    @staticmethod
    def _resolve_target_user_id(user: dict[str, Any], target_user_id: str | None) -> str:
        role = str(user.get("role", "")).lower()
        if not target_user_id or target_user_id == user["id"]:
            return user["id"]
        if role != "admin":
            raise NotificationError("You may only access your own notifications.", 403)
        return target_user_id

    def get_user_notifications(
        self,
        user: dict[str, Any],
        access_token: str,
        target_user_id: str | None = None,
        unread_only: bool = False,
        notification_type: str | None = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        """Retrieve notifications for the authenticated user (or target user if admin)."""
        resolved_user_id = self._resolve_target_user_id(user, target_user_id)
        safe_limit = max(1, min(int(limit), 100))

        client = self._supabase.get_user_client(access_token)
        query = (
            client.table("notifications")
            .select("*")
            .eq("user_id", resolved_user_id)
        )
        if unread_only:
            query = query.eq("is_read", False)
        if notification_type:
            norm_type = notification_type.strip().lower()
            if norm_type not in self.VALID_TYPES:
                raise NotificationError(
                    f"Invalid notification_type '{norm_type}'.", 400
                )
            query = query.eq("notification_type", norm_type)

        query = query.order("created_at", desc=True).limit(safe_limit)
        res = query.execute()
        return getattr(res, "data", None) or []

    def get_unread_count(
        self,
        user: dict[str, Any],
        access_token: str,
        target_user_id: str | None = None,
    ) -> int:
        """Return the unread notification count for the authenticated user."""
        resolved_user_id = self._resolve_target_user_id(user, target_user_id)
        client = self._supabase.get_user_client(access_token)
        res = (
            client.table("notifications")
            .select("id")
            .eq("user_id", resolved_user_id)
            .eq("is_read", False)
            .execute()
        )
        rows = getattr(res, "data", None) or []
        return len(rows)

    def _fetch_notification(self, client: Any, notification_id: int) -> dict[str, Any]:
        res = (
            client.table("notifications")
            .select("*")
            .eq("id", notification_id)
            .limit(1)
            .execute()
        )
        rows = getattr(res, "data", None) or []
        if not rows:
            raise NotificationError(f"Notification '{notification_id}' not found.", 404)
        return rows[0]

    def mark_as_read(
        self, notification_id: int, user: dict[str, Any], access_token: str
    ) -> dict[str, Any]:
        """Mark a single notification as read after checking ownership."""
        client = self._supabase.get_user_client(access_token)
        notif = self._fetch_notification(client, notification_id)
        if notif["user_id"] != user["id"]:
            raise NotificationError("Only the recipient can mark this notification as read.", 403)

        if notif.get("is_read"):
            return notif

        res = (
            client.table("notifications")
            .update({"is_read": True, "read_at": utc_now_iso()})
            .eq("id", notification_id)
            .eq("user_id", user["id"])
            .execute()
        )
        rows = getattr(res, "data", None) or []
        return rows[0] if rows else {**notif, "is_read": True}

    def mark_all_as_read(self, user: dict[str, Any], access_token: str) -> int:
        """Mark all unread notifications belonging to the authenticated user as read."""
        client = self._supabase.get_user_client(access_token)
        res = (
            client.table("notifications")
            .update({"is_read": True, "read_at": utc_now_iso()})
            .eq("user_id", user["id"])
            .eq("is_read", False)
            .execute()
        )
        rows = getattr(res, "data", None) or []
        return len(rows)

    def delete_notification(
        self, notification_id: int, user: dict[str, Any], access_token: str
    ) -> None:
        """Delete a notification if the caller is the recipient or an active admin."""
        client = self._supabase.get_user_client(access_token)
        notif = self._fetch_notification(client, notification_id)
        is_admin = str(user.get("role", "")).lower() == "admin"
        if notif["user_id"] != user["id"] and not is_admin:
            raise NotificationError("Not permitted to delete this notification.", 403)

        client.table("notifications").delete().eq("id", notification_id).execute()

    # =========================================================================
    # Coordinated Event Triggers (No donation/request processing logic here)
    # =========================================================================

    def _lookup_suitable_ngo_user_ids(
        self, dietary_category: str | None = None, access_token: str | None = None
    ) -> list[str]:
        client = self._get_write_client(access_token)
        res = (
            client.table("ngo_profiles")
            .select("user_id, accepted_food_categories, is_verified")
            .eq("is_verified", True)
            .execute()
        )
        rows = getattr(res, "data", None) or []
        if not dietary_category:
            return [r["user_id"] for r in rows if r.get("user_id")]

        target_cat = dietary_category.strip().lower()
        return [
            r["user_id"]
            for r in rows
            if r.get("user_id")
            and any(str(c).lower() == target_cat for c in (r.get("accepted_food_categories") or []))
        ]

    def _lookup_active_admin_user_ids(self, access_token: str | None = None) -> list[str]:
        client = self._get_write_client(access_token)
        res = (
            client.table("users")
            .select("id")
            .eq("role", "admin")
            .eq("account_status", "active")
            .execute()
        )
        rows = getattr(res, "data", None) or []
        return [r["id"] for r in rows if r.get("id")]

    def notify_ngos_new_donation(
        self,
        food_name: str,
        donation_id: Any = None,
        dietary_category: str | None = None,
        ngo_user_ids: Iterable[str] | None = None,
        location: str | None = None,
        access_token: str | None = None,
    ) -> list[dict[str, Any]]:
        """Trigger 1: Notify NGOs when suitable new donations become available."""
        recipients = (
            list(dict.fromkeys(ngo_user_ids))
            if ngo_user_ids is not None
            else self._lookup_suitable_ngo_user_ids(dietary_category, access_token)
        )
        loc_suffix = f" at {location}" if location else ""
        cat_prefix = f"[{dietary_category}] " if dietary_category else ""
        bigint_don_id = self._coerce_bigint_or_none(donation_id)
        payloads = [
            {
                "user_id": uid,
                "title": "New Suitable Donation Available",
                "message": f"{cat_prefix}{food_name} is now available for rescue{loc_suffix}.",
                "notification_type": "donation",
                "related_donation_id": bigint_don_id,
                "related_entity_type": "donations",
            }
            for uid in recipients
        ]
        return self.create_bulk_notifications(payloads, access_token=access_token)

    def notify_donor_food_request(
        self,
        donor_user_id: str,
        request_id: Any = None,
        donation_id: Any = None,
        ngo_name: str | None = None,
        food_name: str | None = None,
        access_token: str | None = None,
    ) -> dict[str, Any]:
        """Trigger 2: Notify a donor when an NGO submits a food request."""
        requester = ngo_name or "An NGO"
        item = f" for {food_name}" if food_name else ""
        return self.create_notification(
            {
                "user_id": donor_user_id,
                "title": "New Food Request Submitted",
                "message": f"{requester} submitted a food request{item}.",
                "notification_type": "request",
                "related_request_id": self._coerce_bigint_or_none(request_id),
                "related_donation_id": self._coerce_bigint_or_none(donation_id),
                "related_entity_type": "food_requests",
            },
            access_token=access_token,
        )

    def notify_ngo_request_decision(
        self,
        ngo_user_id: str,
        decision: str,
        request_id: Any = None,
        donation_id: Any = None,
        reason: str | None = None,
        access_token: str | None = None,
    ) -> dict[str, Any]:
        """Trigger 3: Notify an NGO when their food request is accepted or rejected."""
        norm_decision = decision.strip().lower()
        if norm_decision not in self.VALID_DECISIONS:
            raise NotificationError("Field 'decision' must be 'accepted' or 'rejected'.", 400)

        title = (
            "Food Request Accepted"
            if norm_decision == "accepted"
            else "Food Request Rejected"
        )
        reason_text = f" Reason: {reason}" if reason else ""
        message = f"Your food request has been {norm_decision}.{reason_text}"
        return self.create_notification(
            {
                "user_id": ngo_user_id,
                "title": title,
                "message": message,
                "notification_type": "request",
                "related_request_id": self._coerce_bigint_or_none(request_id),
                "related_donation_id": self._coerce_bigint_or_none(donation_id),
                "related_entity_type": "food_requests",
            },
            access_token=access_token,
        )

    def notify_volunteer_task_assigned(
        self,
        volunteer_user_id: str,
        task_id: Any = None,
        pickup_address: str = "",
        dropoff_address: str = "",
        donation_id: Any = None,
        request_id: Any = None,
        access_token: str | None = None,
    ) -> dict[str, Any]:
        """Trigger 4: Notify a volunteer when a rescue delivery task is assigned."""
        route_info = (
            f" Pickup: {pickup_address} -> Drop-off: {dropoff_address}."
            if pickup_address and dropoff_address
            else ""
        )
        return self.create_notification(
            {
                "user_id": volunteer_user_id,
                "title": "New Rescue Task Assigned",
                "message": f"You have been assigned a food rescue delivery task.{route_info}",
                "notification_type": "task",
                "related_task_id": self._coerce_bigint_or_none(task_id),
                "related_donation_id": self._coerce_bigint_or_none(donation_id),
                "related_request_id": self._coerce_bigint_or_none(request_id),
                "related_entity_type": "volunteer_tasks",
            },
            access_token=access_token,
        )

    def notify_delivery_status_changed(
        self,
        status: str,
        recipient_user_ids: Iterable[str],
        task_id: Any = None,
        donation_id: Any = None,
        request_id: Any = None,
        access_token: str | None = None,
    ) -> list[dict[str, Any]]:
        """Trigger 5: Notify donor, NGO, and volunteer when pickup/delivery status changes."""
        norm_status = status.strip().lower()
        if norm_status not in self.VALID_DELIVERY_STATUSES:
            raise NotificationError(
                f"Invalid delivery status '{norm_status}'.", 400
            )

        recipients = list(dict.fromkeys(uid for uid in recipient_user_ids if uid))
        label = norm_status.replace("_", " ").title()
        bigint_task = self._coerce_bigint_or_none(task_id)
        bigint_don = self._coerce_bigint_or_none(donation_id)
        bigint_req = self._coerce_bigint_or_none(request_id)
        payloads = [
            {
                "user_id": uid,
                "title": f"Delivery Status Update: {label}",
                "message": f"Rescue delivery status updated to '{norm_status}'.",
                "notification_type": "task",
                "related_task_id": bigint_task,
                "related_donation_id": bigint_don,
                "related_request_id": bigint_req,
                "related_entity_type": "volunteer_tasks",
            }
            for uid in recipients
        ]
        return self.create_bulk_notifications(payloads, access_token=access_token)

    def notify_admins_important_event(
        self,
        event_kind: str,
        summary: str,
        title: str | None = None,
        related_entity_type: str | None = None,
        related_entity_id: Any = None,
        related_donation_id: Any = None,
        admin_user_ids: Iterable[str] | None = None,
        access_token: str | None = None,
    ) -> list[dict[str, Any]]:
        """Trigger 6: Notify admins when reports or verification requests are submitted."""
        norm_kind = event_kind.strip().lower()
        if norm_kind not in self.VALID_ADMIN_EVENTS:
            raise NotificationError(
                "Field 'event_kind' must be 'report' or 'verification'.", 400
            )

        recipients = (
            list(dict.fromkeys(admin_user_ids))
            if admin_user_ids is not None
            else self._lookup_active_admin_user_ids(access_token)
        )
        default_title = (
            "New Food Listing Report"
            if norm_kind == "report"
            else "New Verification Request Submitted"
        )
        payloads = [
            {
                "user_id": uid,
                "title": title or default_title,
                "message": summary,
                "notification_type": norm_kind,
                "related_donation_id": self._coerce_bigint_or_none(related_donation_id),
                "related_entity_type": related_entity_type,
                "related_entity_id": self._coerce_bigint_or_none(related_entity_id),
            }
            for uid in recipients
        ]
        return self.create_bulk_notifications(payloads, access_token=access_token)

    def try_emit(self, callback, *args, **kwargs) -> None:
        """Non-blocking helper so notification failures never break core route responses."""
        try:
            callback(*args, **kwargs)
        except (SupabaseConfigError, NotificationError):
            pass
        except Exception as exc:
            logger.warning("Non-blocking notification emit skipped: %s", exc)
