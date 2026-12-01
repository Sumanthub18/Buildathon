from flask import Blueprint, current_app, g, jsonify, request

from services.profile_service import ProfileError
from services.supabase_client import SupabaseConfigError
from utils.auth_middleware import require_auth

profile_bp = Blueprint("profiles", __name__)


def _handle_get_profile():
    profile_service = current_app.extensions["profile_service"]
    try:
        data = profile_service.get_profile(g.current_user, g.access_token)
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except ProfileError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    return jsonify(data), 200


def _handle_upsert_profile(expected_role: str | None = None):
    payload = request.get_json(silent=True) or {}
    profile_service = current_app.extensions["profile_service"]
    try:
        saved = profile_service.upsert_profile(
            g.current_user,
            g.access_token,
            payload,
            expected_role=expected_role,
        )
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except ProfileError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    return jsonify({"profile": saved, "role": g.current_user["role"]}), 200


@profile_bp.get("/me")
@require_auth()
def get_my_profile():
    """Retrieve the authenticated user's base info and role-specific profile."""
    return _handle_get_profile()


@profile_bp.post("/me")
@profile_bp.put("/me")
@require_auth()
def upsert_my_profile():
    """Create or update the authenticated user's role-specific profile."""
    return _handle_upsert_profile()


@profile_bp.get("/donor")
@require_auth(roles=["donor"])
def get_donor_profile():
    """Retrieve the authenticated donor's profile."""
    return _handle_get_profile()


@profile_bp.put("/donor")
@require_auth(roles=["donor"])
def update_donor_profile():
    """Create or update the authenticated donor's profile."""
    return _handle_upsert_profile(expected_role="donor")


@profile_bp.get("/ngo")
@require_auth(roles=["ngo"])
def get_ngo_profile():
    """Retrieve the authenticated NGO's profile."""
    return _handle_get_profile()


@profile_bp.put("/ngo")
@require_auth(roles=["ngo"])
def update_ngo_profile():
    """Create or update the authenticated NGO's profile."""
    return _handle_upsert_profile(expected_role="ngo")


@profile_bp.get("/volunteer")
@require_auth(roles=["volunteer"])
def get_volunteer_profile():
    """Retrieve the authenticated volunteer's profile."""
    return _handle_get_profile()


@profile_bp.put("/volunteer")
@require_auth(roles=["volunteer"])
def update_volunteer_profile():
    """Create or update the authenticated volunteer's profile."""
    return _handle_upsert_profile(expected_role="volunteer")


@profile_bp.patch("/volunteer/availability")
@require_auth(roles=["volunteer"])
def update_volunteer_availability():
    """Toggle the authenticated volunteer's availability status."""
    payload = request.get_json(silent=True) or {}
    if "is_available" not in payload:
        return jsonify({"error": "Field 'is_available' is required."}), 400

    profile_service = current_app.extensions["profile_service"]
    try:
        updated = profile_service.set_volunteer_availability(
            g.current_user, g.access_token, payload["is_available"]
        )
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except ProfileError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    return jsonify({"profile": updated}), 200


@profile_bp.get("/volunteer/tasks")
@require_auth(roles=["volunteer"])
def get_volunteer_tasks():
    """Retrieve task history for the authenticated volunteer."""
    profile_service = current_app.extensions["profile_service"]
    try:
        tasks = profile_service.get_volunteer_task_history(g.current_user, g.access_token)
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except ProfileError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    return jsonify({"tasks": tasks, "count": len(tasks)}), 200


@profile_bp.post("/verification-request")
@require_auth(roles=["donor", "ngo", "volunteer"])
def submit_verification_request():
    """Submit or verify an active pending verification request for admin review."""
    payload = request.get_json(silent=True) or {}
    profile_service = current_app.extensions["profile_service"]
    try:
        record = profile_service.submit_verification_request(
            g.current_user,
            g.access_token,
            document_url=payload.get("document_url"),
        )
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except ProfileError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    return jsonify({"verification": record}), 201
