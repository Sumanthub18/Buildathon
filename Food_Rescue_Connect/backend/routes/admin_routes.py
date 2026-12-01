from flask import Blueprint, current_app, g, jsonify, request

from services.admin_service import AdminError
from services.supabase_client import SupabaseConfigError
from utils.auth_middleware import require_auth

admin_bp = Blueprint("admin", __name__)


def _handle_moderation_action(user_id: str, status: str, default_reason: str | None = None):
    """Shared handler for approve, reject, suspend, reactivate, and status updates."""
    payload = request.get_json(silent=True) or {}
    reason = payload.get("reason") or payload.get("review_notes") or default_reason
    verification_id = payload.get("verification_id")

    admin_service = current_app.extensions["admin_service"]
    try:
        result = admin_service.update_verification_status(
            admin_user=g.current_user,
            access_token=g.access_token,
            target_user_id=user_id,
            raw_status=status,
            reason=reason,
            verification_id=verification_id,
        )
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except AdminError as exc:
        return jsonify({"error": exc.message}), exc.status_code

    return jsonify(result), 200


@admin_bp.get("/users")
@require_auth(roles=["admin"])
def list_users():
    """View all registered users with optional role and account_status filters."""
    admin_service = current_app.extensions["admin_service"]
    try:
        users = admin_service.list_users(
            access_token=g.access_token,
            role=request.args.get("role"),
            account_status=request.args.get("status"),
        )
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except AdminError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    return jsonify({"users": users, "count": len(users)}), 200


@admin_bp.get("/profiles")
@require_auth(roles=["admin"])
def list_profiles():
    """View donor and NGO profiles for administrative review."""
    admin_service = current_app.extensions["admin_service"]
    try:
        profiles = admin_service.list_profiles(
            access_token=g.access_token,
            profile_type=request.args.get("type"),
            verification_status=request.args.get("status"),
        )
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except AdminError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    return jsonify(profiles), 200


@admin_bp.get("/verifications/pending")
@require_auth(roles=["admin"])
def list_pending_verifications():
    """View all pending verification records."""
    admin_service = current_app.extensions["admin_service"]
    try:
        pending = admin_service.list_pending_verifications(g.access_token)
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except AdminError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    return jsonify({"pending_verifications": pending, "count": len(pending)}), 200


@admin_bp.get("/verifications/history")
@require_auth(roles=["admin"])
def list_verification_history():
    """View admin verification audit history."""
    admin_service = current_app.extensions["admin_service"]
    try:
        history = admin_service.list_verification_history(
            access_token=g.access_token,
            user_id=request.args.get("user_id"),
            status=request.args.get("status"),
        )
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except AdminError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    return jsonify({"verifications": history, "count": len(history)}), 200


@admin_bp.patch("/verifications/<user_id>/status")
@require_auth(roles=["admin"])
def update_verification_status(user_id: str):
    """Update a donor or NGO verification status (pending, verified, rejected, suspended)."""
    payload = request.get_json(silent=True) or {}
    if "status" not in payload or not payload["status"]:
        return jsonify({"error": "Field 'status' is required."}), 400
    return _handle_moderation_action(user_id, str(payload["status"]))


@admin_bp.post("/accounts/<user_id>/approve")
@require_auth(roles=["admin"])
def approve_account(user_id: str):
    """Verify and approve a donor or NGO account."""
    return _handle_moderation_action(user_id, "verified", default_reason="Account verified by admin.")


@admin_bp.post("/accounts/<user_id>/reject")
@require_auth(roles=["admin"])
def reject_account(user_id: str):
    """Reject a donor or NGO account with a required reason."""
    return _handle_moderation_action(user_id, "rejected")


@admin_bp.post("/accounts/<user_id>/suspend")
@require_auth(roles=["admin"])
def suspend_account(user_id: str):
    """Suspend a user account with a required reason."""
    return _handle_moderation_action(user_id, "suspended")


@admin_bp.post("/accounts/<user_id>/reactivate")
@require_auth(roles=["admin"])
def reactivate_account(user_id: str):
    """Reactivate a suspended or rejected user account."""
    return _handle_moderation_action(user_id, "verified", default_reason="Account reactivated by admin.")


@admin_bp.get("/reported-listings")
@require_auth(roles=["admin"])
def list_reported_listings():
    """View reported food listings without processing donations or requests."""
    admin_service = current_app.extensions["admin_service"]
    try:
        listings = admin_service.list_reported_listings(g.access_token)
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except AdminError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    return jsonify({"reported_listings": listings, "count": len(listings)}), 200
