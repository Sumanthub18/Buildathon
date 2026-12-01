from flask import Blueprint, current_app, g, jsonify, request, session

from services.auth_service import AuthError
from services.supabase_client import SupabaseConfigError
from utils.auth_middleware import extract_access_token, require_auth

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    """Register a new donor, NGO, or volunteer account via Supabase Auth."""
    payload = request.get_json(silent=True) or {}
    auth_service = current_app.extensions["auth_service"]
    try:
        result = auth_service.register_user(payload)
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except AuthError as exc:
        return jsonify({"error": exc.message}), exc.status_code

    session_data = result.get("session")
    if session_data and session_data.get("access_token"):
        session["access_token"] = session_data["access_token"]
        session["refresh_token"] = session_data.get("refresh_token")
        session["user_id"] = result["user"]["id"]
        session["role"] = result["user"]["role"]

    return jsonify(result), 201


@auth_bp.post("/login")
def login():
    """Authenticate a user via Supabase Auth and start a Flask session."""
    payload = request.get_json(silent=True) or {}
    auth_service = current_app.extensions["auth_service"]
    try:
        result = auth_service.login_user(payload)
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except AuthError as exc:
        return jsonify({"error": exc.message}), exc.status_code

    session["access_token"] = result["session"]["access_token"]
    session["refresh_token"] = result["session"].get("refresh_token")
    session["user_id"] = result["user"]["id"]
    session["role"] = result["user"]["role"]
    return jsonify(result), 200


@auth_bp.post("/logout")
def logout():
    """Log out the current user from Supabase Auth and clear the Flask session."""
    token = extract_access_token()
    if not token:
        session.clear()
        return jsonify({"error": "Authentication token required."}), 401

    payload = request.get_json(silent=True) or {}
    refresh_token = payload.get("refresh_token") or session.get("refresh_token")

    auth_service = current_app.extensions["auth_service"]
    try:
        auth_service.logout_user(token, refresh_token=refresh_token)
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except AuthError as exc:
        return jsonify({"error": exc.message}), exc.status_code
    finally:
        session.clear()

    return jsonify({"message": "Logged out successfully."}), 200


@auth_bp.post("/refresh")
def refresh():
    """Refresh an expired access token using a Supabase refresh token."""
    payload = request.get_json(silent=True) or {}
    refresh_token = payload.get("refresh_token") or session.get("refresh_token")
    auth_service = current_app.extensions["auth_service"]
    try:
        result = auth_service.refresh_session(refresh_token)
    except SupabaseConfigError as exc:
        return jsonify({"error": str(exc)}), 503
    except AuthError as exc:
        return jsonify({"error": exc.message}), exc.status_code

    session["access_token"] = result["session"]["access_token"]
    session["refresh_token"] = result["session"].get("refresh_token")
    return jsonify(result), 200


@auth_bp.get("/me")
@auth_bp.get("/session")
@require_auth()
def current_session():
    """Return the authenticated user, authoritative role, and optional profile."""
    payload: dict = {"user": g.current_user, "authenticated": True}
    if request.args.get("include_profile", "false").lower() in ("true", "1", "yes"):
        profile_service = current_app.extensions["profile_service"]
        profile_data = profile_service.get_profile(g.current_user, g.access_token)
        payload["profile"] = profile_data.get("profile")
    return jsonify(payload), 200
