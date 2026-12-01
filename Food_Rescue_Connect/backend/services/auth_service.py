from typing import Any
import httpx

from utils.validators import normalize_role, validate_email, validate_required_fields
from .supabase_client import SupabaseClientFactory


class AuthError(Exception):
    """Domain exception for authentication and authorization failures."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class AuthService:
    """Handles user registration, login, logout, and role resolution via Supabase Auth."""

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, supabase_factory: SupabaseClientFactory) -> None:
        self._supabase = supabase_factory

    @staticmethod
    def _serialize_session(session_obj: Any) -> dict[str, Any] | None:
        if not session_obj:
            return None
        return {
            "access_token": getattr(session_obj, "access_token", None),
            "refresh_token": getattr(session_obj, "refresh_token", None),
            "expires_in": getattr(session_obj, "expires_in", None),
            "expires_at": getattr(session_obj, "expires_at", None),
            "token_type": getattr(session_obj, "token_type", "bearer"),
        }

    def _fetch_public_user(self, client: Any, user_id: str) -> dict[str, Any] | None:
        res = (
            client.table("users")
            .select("id, email, full_name, phone, role, account_status, avatar_url, created_at, updated_at")
            .eq("id", user_id)
            .limit(1)
            .execute()
        )
        rows = getattr(res, "data", None) or []
        return rows[0] if rows else None

    def _validate_registration_payload(
        self, payload: dict[str, Any]
    ) -> tuple[str, str, str, str, str | None]:
        valid, err = validate_required_fields(
            payload, ("email", "password", "full_name", "role")
        )
        if not valid:
            raise AuthError(err or "Invalid registration payload.", 400)

        email = str(payload["email"]).strip().lower()
        email_ok, email_err = validate_email(email)
        if not email_ok:
            raise AuthError(email_err or "Invalid email.", 400)

        password = str(payload["password"])
        if len(password) < self.MIN_PASSWORD_LENGTH:
            raise AuthError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters long.",
                400,
            )

        role, role_err = normalize_role(payload["role"], allow_admin=False)
        if not role:
            code = 403 if "Admin" in (role_err or "") else 400
            raise AuthError(role_err or "Invalid role.", code)

        full_name = str(payload["full_name"]).strip()
        phone = str(payload["phone"]).strip() if payload.get("phone") else None
        return email, password, full_name, role, phone

    def _persist_public_user(
        self,
        user_record: dict[str, Any],
        session_data: dict[str, Any] | None,
    ) -> dict[str, Any]:
        db_client = (
            self._supabase.get_user_client(session_data["access_token"])
            if session_data and session_data.get("access_token")
            else self._supabase.get_admin_client()
        )
        if db_client is None:
            raise AuthError(
                "Email confirmation is enabled without SUPABASE_SERVICE_ROLE_KEY configured; "
                "cannot persist public.users record until session or service key is available.",
                503,
            )

        try:
            insert_res = db_client.table("users").insert(user_record).execute()
            rows = getattr(insert_res, "data", None) or []
            return rows[0] if rows else user_record
        except Exception as exc:
            admin_client = self._supabase.get_admin_client()
            if admin_client is not None:
                try:
                    admin_client.auth.admin.delete_user(user_record["id"])
                except Exception:
                    pass
            raise AuthError(f"Failed to save user profile metadata: {exc}", 500) from exc

    def register_user(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Register a user in Supabase Auth and persist non-credential metadata in public.users."""
        email, password, full_name, role, phone = self._validate_registration_payload(payload)
        anon_client = self._supabase.get_anon_client()
        try:
            auth_res = anon_client.auth.sign_up(
                {
                    "email": email,
                    "password": password,
                    "options": {"data": {"full_name": full_name}},
                }
            )
        except Exception as exc:
            raise AuthError(f"Supabase registration failed: {exc}", 400) from exc

        auth_user = getattr(auth_res, "user", None)
        if not auth_user or not getattr(auth_user, "id", None):
            raise AuthError("Registration did not return a valid Supabase Auth user.", 502)

        session_data = self._serialize_session(getattr(auth_res, "session", None))
        # Never store password in PostgreSQL; only store profile & role metadata.
        user_record = {
            "id": str(auth_user.id),
            "email": email,
            "full_name": full_name,
            "phone": phone,
            "role": role,
            "account_status": "active",
        }
        created_user = self._persist_public_user(user_record, session_data)
        return {
            "user": created_user,
            "session": session_data,
            "email_confirmation_required": session_data is None,
        }

    def login_user(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Authenticate a user via Supabase Auth and resolve their PostgreSQL role."""
        valid, err = validate_required_fields(payload, ("email", "password"))
        if not valid:
            raise AuthError(err or "Email and password are required.", 400)

        email = str(payload["email"]).strip().lower()
        email_ok, email_err = validate_email(email)
        if not email_ok:
            raise AuthError(email_err or "Invalid email.", 400)

        anon_client = self._supabase.get_anon_client()
        try:
            auth_res = anon_client.auth.sign_in_with_password(
                {"email": email, "password": str(payload["password"])}
            )
        except Exception as exc:
            raise AuthError(f"Invalid email or password: {exc}", 401) from exc

        auth_user = getattr(auth_res, "user", None)
        session_obj = getattr(auth_res, "session", None)
        session_data = self._serialize_session(session_obj)
        if not auth_user or not session_data or not session_data.get("access_token"):
            raise AuthError("Authentication failed: no active session returned.", 401)

        user_id = str(auth_user.id)
        user_client = self._supabase.get_user_client(session_data["access_token"])
        public_user = self._fetch_public_user(user_client, user_id)
        if not public_user:
            raise AuthError("User record not found in public.users.", 404)

        if public_user.get("account_status") == "suspended":
            raise AuthError("Account is suspended. Contact an administrator.", 403)

        return {
            "user": public_user,
            "session": session_data,
        }

    def get_authenticated_user(self, access_token: str) -> dict[str, Any]:
        """Verify access_token with Supabase Auth and load authoritative user role."""
        if not access_token:
            raise AuthError("Authentication token required.", 401)

        anon_client = self._supabase.get_anon_client()
        try:
            user_res = anon_client.auth.get_user(access_token)
        except Exception as exc:
            raise AuthError(f"Invalid or expired session token: {exc}", 401) from exc

        auth_user = getattr(user_res, "user", None)
        if not auth_user or not getattr(auth_user, "id", None):
            raise AuthError("Invalid or expired session token.", 401)

        user_client = self._supabase.get_user_client(access_token)
        public_user = self._fetch_public_user(user_client, str(auth_user.id))
        if not public_user:
            raise AuthError("User record not found in public.users.", 404)

        if public_user.get("account_status") == "suspended":
            raise AuthError("Account is suspended.", 403)

        return public_user

    def refresh_session(self, refresh_token: str) -> dict[str, Any]:
        """Exchange a Supabase refresh token for a new session."""
        if not refresh_token:
            raise AuthError("Field 'refresh_token' is required.", 400)

        anon_client = self._supabase.get_anon_client()
        try:
            auth_res = anon_client.auth.refresh_session(refresh_token)
        except Exception as exc:
            raise AuthError(f"Failed to refresh session: {exc}", 401) from exc

        session_data = self._serialize_session(getattr(auth_res, "session", None))
        if not session_data:
            raise AuthError("Refresh did not return a session.", 401)
        return {"session": session_data}

    def logout_user(self, access_token: str, refresh_token: str | None = None) -> None:
        """Revoke the active Supabase Auth session."""
        if not access_token:
            raise AuthError("Authentication token required.", 401)

        admin_client = self._supabase.get_admin_client()
        if admin_client is not None:
            try:
                admin_client.auth.admin.sign_out(access_token, scope="global")
                return
            except Exception as exc:
                raise AuthError(f"Logout failed: {exc}", 400) from exc

        if refresh_token:
            user_client = self._supabase.get_anon_client()
            try:
                user_client.auth.set_session(access_token, refresh_token)
                user_client.auth.sign_out()
                return
            except Exception as exc:
                raise AuthError(f"Logout failed: {exc}", 400) from exc

        # Fallback: direct Supabase Auth logout endpoint using caller's bearer token
        self._supabase._ensure_configured()
        try:
            resp = httpx.post(
                f"{self._supabase.supabase_url}/auth/v1/logout",
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "apikey": self._supabase.supabase_key,
                },
                timeout=10.0,
            )
        except Exception as exc:
            raise AuthError(f"Logout request failed: {exc}", 502) from exc

        if resp.status_code not in (200, 204):
            raise AuthError(f"Supabase logout failed with status {resp.status_code}.", 400)
