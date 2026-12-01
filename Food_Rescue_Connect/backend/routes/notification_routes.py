from flask import Blueprint, current_app, g, jsonify, request

from services.notification_service import NotificationError
from services.supabase_client import SupabaseConfigError
from utils.auth_middleware import require_auth

notification_bp = Blueprint("notifications", __name__)


def _handle_notification_call(fn):
    try:
        return fn()
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except NotificationError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@notification_bp.post("")
@require_auth(roles=["admin"])
def create_notification():
    """Create a notification (admin/system dispatch)."""
    payload = request.get_json(silent=True) or {}
    service = current_app.extensions["notification_service"]
    return _handle_notification_call(
        lambda: (
            jsonify(
                {
                    "notification": service.create_notification(
                        payload, access_token=g.access_token
                    )
                }
            ),
            201,
        )
    )


@notification_bp.get("")
@require_auth()
def get_user_notifications():
    """Get notifications for the authenticated user (or target user if admin)."""
    unread_only = request.args.get("unread_only", "false").lower() in ("true", "1", "yes")
    notif_type = request.args.get("type")
    target_user_id = request.args.get("user_id")
    try:
        limit = int(request.args.get("limit", "50"))
    except ValueError:
        return jsonify({"error": "Query parameter 'limit' must be an integer."}), 400

    service = current_app.extensions["notification_service"]

    def _run():
        items = service.get_user_notifications(
            user=g.current_user,
            access_token=g.access_token,
            target_user_id=target_user_id,
            unread_only=unread_only,
            notification_type=notif_type,
            limit=limit,
        )
        return jsonify({"notifications": items, "count": len(items)}), 200

    return _handle_notification_call(_run)


@notification_bp.get("/unread-count")
@require_auth()
def get_unread_count():
    """Get unread notification count for the authenticated user."""
    target_user_id = request.args.get("user_id")
    service = current_app.extensions["notification_service"]
    return _handle_notification_call(
        lambda: (
            jsonify(
                {
                    "unread_count": service.get_unread_count(
                        user=g.current_user,
                        access_token=g.access_token,
                        target_user_id=target_user_id,
                    )
                }
            ),
            200,
        )
    )


@notification_bp.patch("/<int:notification_id>/read")
@require_auth()
def mark_notification_read(notification_id: int):
    """Mark a single notification as read for its recipient."""
    service = current_app.extensions["notification_service"]
    return _handle_notification_call(
        lambda: (
            jsonify(
                {
                    "notification": service.mark_as_read(
                        notification_id=notification_id,
                        user=g.current_user,
                        access_token=g.access_token,
                    )
                }
            ),
            200,
        )
    )


@notification_bp.patch("/read-all")
@require_auth()
def mark_all_notifications_read():
    """Mark all unread notifications as read for the authenticated user."""
    service = current_app.extensions["notification_service"]
    return _handle_notification_call(
        lambda: (
            jsonify(
                {
                    "updated_count": service.mark_all_as_read(
                        user=g.current_user, access_token=g.access_token
                    )
                }
            ),
            200,
        )
    )


@notification_bp.delete("/<int:notification_id>")
@require_auth()
def delete_notification(notification_id: int):
    """Delete a notification if caller is the recipient or an admin."""
    service = current_app.extensions["notification_service"]

    def _run():
        service.delete_notification(
            notification_id=notification_id,
            user=g.current_user,
            access_token=g.access_token,
        )
        return jsonify({"message": "Notification deleted."}), 200

    return _handle_notification_call(_run)


@notification_bp.post("/events/request-decision")
@require_auth(roles=["donor", "admin"])
def trigger_request_decision_notification():
    """Notify an NGO when their food request is accepted or rejected."""
    payload = request.get_json(silent=True) or {}
    ngo_user_id = payload.get("ngo_user_id")
    decision = payload.get("decision")
    if not ngo_user_id or not decision:
        return jsonify({"error": "Fields 'ngo_user_id' and 'decision' are required."}), 400

    service = current_app.extensions["notification_service"]
    return _handle_notification_call(
        lambda: (
            jsonify(
                {
                    "notification": service.notify_ngo_request_decision(
                        ngo_user_id=str(ngo_user_id),
                        decision=str(decision),
                        request_id=payload.get("request_id"),
                        donation_id=payload.get("donation_id"),
                        reason=payload.get("reason"),
                        access_token=g.access_token,
                    )
                }
            ),
            201,
        )
    )


@notification_bp.post("/events/admin-alert")
@require_auth()
def trigger_admin_alert():
    """Notify admins when a report or verification request is submitted."""
    payload = request.get_json(silent=True) or {}
    event_kind = payload.get("event_kind")
    summary = payload.get("summary")
    if not event_kind or not summary:
        return jsonify({"error": "Fields 'event_kind' and 'summary' are required."}), 400

    service = current_app.extensions["notification_service"]
    return _handle_notification_call(
        lambda: (
            jsonify(
                {
                    "notifications": service.notify_admins_important_event(
                        event_kind=str(event_kind),
                        summary=str(summary),
                        title=payload.get("title"),
                        related_entity_type=payload.get("related_entity_type"),
                        related_entity_id=payload.get("related_entity_id"),
                        related_donation_id=payload.get("related_donation_id"),
                        access_token=g.access_token,
                    )
                }
            ),
            201,
        )
    )
