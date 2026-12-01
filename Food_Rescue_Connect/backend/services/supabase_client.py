from supabase import Client, create_client
from supabase.lib.client_options import SyncClientOptions


class SupabaseConfigError(RuntimeError):
    """Raised when required Supabase configuration is missing."""


class SupabaseClientFactory:
    """Creates stateless per-request Supabase clients for Auth and RLS-scoped Postgres."""

    def __init__(
        self,
        supabase_url: str,
        supabase_key: str,
        service_role_key: str = "",
    ) -> None:
        normalized_url = (supabase_url or "").strip().rstrip("/")
        if normalized_url.endswith("/rest/v1"):
            normalized_url = normalized_url[: -len("/rest/v1")]
        self.supabase_url = normalized_url
        self.supabase_key = (supabase_key or "").strip()
        self.service_role_key = (service_role_key or "").strip()

    def _ensure_configured(self) -> None:
        if not self.supabase_url or not self.supabase_key:
            raise SupabaseConfigError(
                "Supabase credentials are not configured. "
                "Set SUPABASE_URL and SUPABASE_KEY in environment variables."
            )

    def get_anon_client(self) -> Client:
        """Return a stateless Supabase client using the publishable/anon key."""
        self._ensure_configured()
        options = SyncClientOptions(persist_session=False, auto_refresh_token=False)
        return create_client(self.supabase_url, self.supabase_key, options=options)

    def get_user_client(self, access_token: str) -> Client:
        """Return a stateless Supabase client scoped to the user's JWT for RLS."""
        self._ensure_configured()
        options = SyncClientOptions(
            persist_session=False,
            auto_refresh_token=False,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        return create_client(self.supabase_url, self.supabase_key, options=options)

    def get_admin_client(self) -> Client | None:
        """Return a service-role Supabase client for server-side admin operations."""
        if not self.supabase_url or not self.service_role_key:
            return None
        options = SyncClientOptions(persist_session=False, auto_refresh_token=False)
        return create_client(self.supabase_url, self.service_role_key, options=options)
