import os
import sys
import unittest
from types import SimpleNamespace
import uuid

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from services.supabase_client import SupabaseConfigError


class FakeQuery:
    """Minimal PostgREST query builder mock backed by an in-memory table store."""

    def __init__(self, store: dict[str, list[dict]], table_name: str) -> None:
        self._store = store
        self._table = table_name
        self._op = "select"
        self._payload = None
        self._filters: list[tuple[str, object]] = []
        self._limit: int | None = None

    def select(self, _cols: str = "*"):
        self._op = "select"
        return self

    def insert(self, payload: dict):
        self._op = "insert"
        self._payload = dict(payload)
        return self

    def update(self, payload: dict):
        self._op = "update"
        self._payload = dict(payload)
        return self

    def eq(self, column: str, value: object):
        self._filters.append((column, value))
        return self

    def limit(self, count: int):
        self._limit = count
        return self

    def _matches(self, row: dict) -> bool:
        return all(row.get(col) == val for col, val in self._filters)

    def execute(self):
        rows = self._store.setdefault(self._table, [])
        if self._op == "select":
            matched = [dict(r) for r in rows if self._matches(r)]
            if self._limit is not None:
                matched = matched[: self._limit]
            return SimpleNamespace(data=matched)

        if self._op == "insert":
            record = dict(self._payload)
            if self._table != "users" and "id" not in record:
                record["id"] = len(rows) + 1
            if self._table == "volunteer_profiles" and "completed_delivery_count" not in record:
                record["completed_delivery_count"] = 0
            rows.append(record)
            return SimpleNamespace(data=[dict(record)])

        if self._op == "update":
            updated = []
            for r in rows:
                if self._matches(r):
                    r.update(self._payload)
                    updated.append(dict(r))
            return SimpleNamespace(data=updated)

        return SimpleNamespace(data=[])


class FakeSupabaseAuth:
    """Mock Supabase Auth client storing credentials in-memory only (not in Postgres)."""

    def __init__(self, auth_store: dict) -> None:
        self._auth = auth_store

    def sign_up(self, credentials: dict):
        email = credentials["email"]
        if email in self._auth["users_by_email"]:
            raise ValueError("User already registered")
        uid = str(uuid.uuid4())
        self._auth["users_by_email"][email] = {
            "id": uid,
            "email": email,
            "password": credentials["password"],
        }
        token = f"tok_{uid}"
        refresh = f"ref_{uid}"
        self._auth["tokens"][token] = uid
        return SimpleNamespace(
            user=SimpleNamespace(id=uid, email=email),
            session=SimpleNamespace(
                access_token=token,
                refresh_token=refresh,
                expires_in=3600,
                expires_at=9999999999,
                token_type="bearer",
            ),
        )

    def sign_in_with_password(self, credentials: dict):
        email = credentials["email"]
        rec = self._auth["users_by_email"].get(email)
        if not rec or rec["password"] != credentials["password"]:
            raise ValueError("Invalid login credentials")
        uid = rec["id"]
        token = f"tok_{uid}"
        refresh = f"ref_{uid}"
        self._auth["tokens"][token] = uid
        return SimpleNamespace(
            user=SimpleNamespace(id=uid, email=email),
            session=SimpleNamespace(
                access_token=token,
                refresh_token=refresh,
                expires_in=3600,
                expires_at=9999999999,
                token_type="bearer",
            ),
        )

    def get_user(self, jwt: str | None = None):
        uid = self._auth["tokens"].get(jwt or "")
        if not uid:
            raise ValueError("Invalid JWT")
        return SimpleNamespace(user=SimpleNamespace(id=uid))

    def refresh_session(self, refresh_token: str | None = None):
        if not refresh_token or not refresh_token.startswith("ref_"):
            raise ValueError("Invalid refresh token")
        uid = refresh_token[4:]
        token = f"tok_{uid}_new"
        self._auth["tokens"][token] = uid
        return SimpleNamespace(
            session=SimpleNamespace(
                access_token=token,
                refresh_token=refresh_token,
                expires_in=3600,
                expires_at=9999999999,
                token_type="bearer",
            )
        )

    @property
    def admin(self):
        auth_store = self._auth

        class _Admin:
            @staticmethod
            def sign_out(jwt: str, scope: str = "global"):
                auth_store["tokens"].pop(jwt, None)

            @staticmethod
            def delete_user(user_id: str):
                to_del = [e for e, u in auth_store["users_by_email"].items() if u["id"] == user_id]
                for email in to_del:
                    auth_store["users_by_email"].pop(email, None)

        return _Admin()


class FakeSupabaseClient:
    def __init__(self, db_store: dict, auth_store: dict) -> None:
        self._db = db_store
        self.auth = FakeSupabaseAuth(auth_store)

    def table(self, table_name: str) -> FakeQuery:
        return FakeQuery(self._db, table_name)


class FakeSupabaseFactory:
    def __init__(self) -> None:
        self.db_store: dict[str, list[dict]] = {}
        self.auth_store: dict = {"users_by_email": {}, "tokens": {}}

    def get_anon_client(self):
        return FakeSupabaseClient(self.db_store, self.auth_store)

    def get_user_client(self, _access_token: str):
        return FakeSupabaseClient(self.db_store, self.auth_store)

    def get_admin_client(self):
        return FakeSupabaseClient(self.db_store, self.auth_store)


class TestAuthAndProfilesAPI(unittest.TestCase):
    """API tests for Supabase Auth registration/login/logout and role profiles."""

    def setUp(self) -> None:
        self.factory = FakeSupabaseFactory()
        self.app = create_app(supabase_factory=self.factory)
        self.client = self.app.test_client()

    def _register(self, email: str, role: str, full_name: str = "Test User", phone: str = "+1-555-0100"):
        return self.client.post(
            "/api/auth/register",
            json={
                "email": email,
                "password": "StrongPassword123!",
                "full_name": full_name,
                "phone": phone,
                "role": role,
            },
        )

    def test_register_login_session_logout_and_no_password_in_postgres(self) -> None:
        reg_res = self._register("donor@example.com", "Donor", full_name="Maya Lin")
        self.assertEqual(reg_res.status_code, 201)
        reg_data = reg_res.get_json()
        self.assertEqual(reg_data["user"]["role"], "donor")

        # Verify password is NEVER stored in public.users
        stored_user = self.factory.db_store["users"][0]
        self.assertNotIn("password", stored_user)

        # Login with password
        login_res = self.client.post(
            "/api/auth/login",
            json={"email": "donor@example.com", "password": "StrongPassword123!"},
        )
        self.assertEqual(login_res.status_code, 200)
        token = login_res.get_json()["session"]["access_token"]

        # Session check via Bearer token
        me_res = self.client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        self.assertEqual(me_res.status_code, 200)
        self.assertEqual(me_res.get_json()["user"]["role"], "donor")

        # Logout revokes token and clears Flask session
        logout_res = self.client.post(
            "/api/auth/logout",
            headers={"Authorization": f"Bearer {token}"},
        )
        self.assertEqual(logout_res.status_code, 200)

        after_logout = self.client.get("/api/auth/me")
        self.assertEqual(after_logout.status_code, 401)

    def test_admin_self_registration_blocked(self) -> None:
        res = self._register("hacker@example.com", "admin")
        self.assertEqual(res.status_code, 403)

    def test_donor_profile_crud(self) -> None:
        reg = self._register("donor2@example.com", "donor", full_name="Chef Sam").get_json()
        token = reg["session"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        put_res = self.client.put(
            "/api/profiles/donor",
            headers=headers,
            json={
                "full_name": "Chef Sam",
                "phone": "+1-555-0200",
                "email": "donor2@example.com",
                "address": "123 Market St",
                "location": "Downtown SF",
            },
        )
        self.assertEqual(put_res.status_code, 200)
        profile = put_res.get_json()["profile"]
        self.assertEqual(profile["location"], "Downtown SF")

        get_res = self.client.get("/api/profiles/donor", headers=headers)
        self.assertEqual(get_res.status_code, 200)
        self.assertEqual(get_res.get_json()["profile"]["address"], "123 Market St")

        # Cross-role access blocked
        forbidden = self.client.get("/api/profiles/ngo", headers=headers)
        self.assertEqual(forbidden.status_code, 403)

    def test_ngo_profile_crud_and_category_validation(self) -> None:
        reg = self._register("ngo@example.com", "ngo", full_name="Carlos Mendez").get_json()
        token = reg["session"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        bad_res = self.client.put(
            "/api/profiles/ngo",
            headers=headers,
            json={
                "organization_name": "Hope Shelter",
                "registration_number": "NGO-101",
                "contact_person": "Carlos Mendez",
                "phone": "+1-555-0300",
                "address": "78 Pine St",
                "dietary_preferences": "Low sodium",
                "accepted_food_categories": ["Raw Meat"],
            },
        )
        self.assertEqual(bad_res.status_code, 400)

        good_res = self.client.put(
            "/api/profiles/ngo",
            headers=headers,
            json={
                "organization_name": "Hope Shelter",
                "registration_number": "NGO-101",
                "contact_person": "Carlos Mendez",
                "phone": "+1-555-0300",
                "address": "78 Pine St",
                "location": "North Beach",
                "dietary_preferences": "Nut-free preferred",
                "food_requirements": "100 dinner meals nightly",
                "accepted_food_categories": ["vegetarian", "Vegan", "Non-Vegetarian"],
            },
        )
        self.assertEqual(good_res.status_code, 200)
        ngo_prof = good_res.get_json()["profile"]
        self.assertEqual(
            ngo_prof["accepted_food_categories"],
            ["Vegetarian", "Vegan", "Non-Vegetarian"],
        )
        self.assertEqual(ngo_prof["food_requirements"], "100 dinner meals nightly")
        self.assertEqual(ngo_prof["location"], "North Beach")

    def test_volunteer_profile_and_availability_toggle(self) -> None:
        reg = self._register("vol@example.com", "volunteer", full_name="Alex Rivera").get_json()
        token = reg["session"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        put_res = self.client.put(
            "/api/profiles/volunteer",
            headers=headers,
            json={
                "full_name": "Alex Rivera",
                "phone": "+1-555-0400",
                "location": "Mission District",
                "is_available": True,
                "completed_delivery_count": 999,  # Must be ignored by service
            },
        )
        self.assertEqual(put_res.status_code, 200)
        profile = put_res.get_json()["profile"]
        self.assertEqual(profile["completed_delivery_count"], 0)
        self.assertTrue(profile["is_available"])

        toggle_res = self.client.patch(
            "/api/profiles/volunteer/availability",
            headers=headers,
            json={"is_available": False},
        )
        self.assertEqual(toggle_res.status_code, 200)
        self.assertFalse(toggle_res.get_json()["profile"]["is_available"])

        self.factory.db_store.setdefault("volunteer_tasks", []).append(
            {"id": 1, "volunteer_id": profile["id"], "status": "delivered"}
        )
        tasks_res = self.client.get("/api/profiles/volunteer/tasks", headers=headers)
        self.assertEqual(tasks_res.status_code, 200)
        self.assertEqual(tasks_res.get_json()["count"], 1)

    def test_missing_supabase_config_returns_503(self) -> None:
        class _UnconfiguredFactory:
            def get_anon_client(self):
                raise SupabaseConfigError("Supabase credentials are not configured.")

        app = create_app(supabase_factory=_UnconfiguredFactory())
        client = app.test_client()
        res = client.post(
            "/api/auth/login",
            json={"email": "x@example.com", "password": "Password123!"},
        )
        self.assertEqual(res.status_code, 503)


if __name__ == "__main__":
    unittest.main()
