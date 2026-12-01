from functools import wraps
from flask import current_app, g, jsonify, request, session

from services.auth_service import AuthError
from services.supabase_client import SupabaseConfigError


def extract_access_token() -> str | None:
    """Extract JWT bearer token from Authorization header or Flask session."""
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:].strip()
        if token:
            return token
    return session.get("access_token")


def require_auth(roles: tuple[str, ...] | list[str] | None = None):
    """Protect Flask routes with Supabase Auth JWT validation and role checks."""
    allowed_roles = {r.lower() for r in roles} if roles else None

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            token = extract_access_token()
            if not token:
                return jsonify({"error": "Authentication token required."}), 401

            auth_service = current_app.extensions["auth_service"]
            try:
                user = auth_service.get_authenticated_user(token)
            except SupabaseConfigError as exc:
                return jsonify({"error": str(exc)}), 503
            except AuthError as exc:
                return jsonify({"error": exc.message}), exc.status_code

            if allowed_roles and user.get("role", "").lower() not in allowed_roles:
                return jsonify({"error": "Insufficient permissions for this role."}), 403

            g.current_user = user
            g.access_token = token
            return fn(*args, **kwargs)

        return wrapper

    return decorator
