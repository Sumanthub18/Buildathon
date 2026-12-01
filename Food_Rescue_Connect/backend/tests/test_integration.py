import os
from pathlib import Path
import re
import sys
import unittest
from types import SimpleNamespace
import uuid

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app


class RLSAwareQuery:
    """In-memory PostgREST mock enforcing basic RLS ownership & admin rules."""

    def __init__(self, db: dict, table_name: str, caller_uid: str | None, is_admin_role: bool) -> None:
        self._db = db
        self._table = table_name
        self._uid = caller_uid
        self._is_service = is_admin_role
        self._op = "select"
        self._payload = None
        self._filters: list[tuple[str, object]] = []
        self._order_col: str | None = None
        self._order_desc: bool = False
        self._limit: int | None = None

    def select(self, _cols: str = "*"):
        self._op = "select"
        return self

    def insert(self, payload: dict | list[dict]):
        self._op = "insert"
        self._payload = payload
        return self

    def update(self, payload: dict):
        self._op = "update"
        self._payload = dict(payload)
        return self

    def delete(self):
        self._op = "delete"
        return self

    def eq(self, column: str, value: object):
        self._filters.append((column, value))
        return self

    def order(self, column: str, desc: bool = False):
        self._order_col = column
        self._order_desc = desc
        return self

    def limit(self, count: int):
        self._limit = count
        return self

    def _caller_is_admin(self) -> bool:
        if self._is_service:
            return True
        if not self._uid:
            return False
        return any(
            u["id"] == self._uid and u.get("role") == "admin" and u.get("account_status") == "active"
            for u in self._db.get("users", [])
        )

    def _can_select(self, row: dict) -> bool:
        if self._caller_is_admin():
            return True
        if self._table == "users":
            return row.get("id") == self._uid
        if self._table in ("donor_profiles", "ngo_profiles"):
            return row.get("user_id") == self._uid or bool(row.get("is_verified"))
        if self._table in ("volunteer_profiles", "notifications", "admin_verifications"):
            return row.get("user_id") == self._uid
        return True

    def _matches(self, row: dict) -> bool:
        return all(row.get(col) == val for col, val in self._filters)

    def execute(self):
        rows = self._db.setdefault(self._table, [])
        if self._op == "select":
            matched = [dict(r) for r in rows if self._matches(r) and self._can_select(r)]
            if self._order_col:
                matched.sort(key=lambda r: r.get(self._order_col, ""), reverse=self._order_desc)
            if self._limit is not None:
                matched = matched[: self._limit]
            return SimpleNamespace(data=matched)

        if self._op == "insert":
            items = self._payload if isinstance(self._payload, list) else [self._payload]
            inserted = []
            for item in items:
                rec = dict(item)
                if self._table != "users" and "id" not in rec:
                    rec["id"] = len(rows) + 1
                if self._table == "donor_profiles":
                    rec.setdefault("is_verified", False)
                    rec.setdefault("verification_status", "pending")
                if self._table == "ngo_profiles":
                    rec.setdefault("is_verified", False)
                    rec.setdefault("verification_status", "pending")
                if self._table == "volunteer_profiles":
                    rec.setdefault("is_verified", False)
                    rec.setdefault("completed_delivery_count", 0)
                rec.setdefault("created_at", f"2026-12-01T11:45:{len(rows):02d}+00:00")
                rec.setdefault("updated_at", rec["created_at"])
                rows.append(rec)
                inserted.append(dict(rec))
            return SimpleNamespace(data=inserted)

        if self._op == "update":
            updated = []
            for row in rows:
                if self._matches(row) and self._can_select(row):
                    row.update(self._payload)
                    updated.append(dict(row))
            return SimpleNamespace(data=updated)

        if self._op == "delete":
            kept = [row for row in rows if not (self._matches(row) and self._can_select(row))]
            deleted_count = len(rows) - len(kept)
            self._db[self._table] = kept
            return SimpleNamespace(data=[{"deleted": deleted_count}])

        return SimpleNamespace(data=[])


class IntegratedAuthMock:
    def __init__(self, auth_state: dict) -> None:
        self._auth = auth_state

    def sign_up(self, creds: dict):
        email = creds["email"]
        if email in self._auth["by_email"]:
            raise ValueError("Already registered")
        uid = str(uuid.uuid4())
        self._auth["by_email"][email] = {"id": uid, "password": creds["password"]}
        tok = f"tok_{uid}"
        ref = f"ref_{uid}"
        self._auth["tokens"][tok] = uid
        return SimpleNamespace(
            user=SimpleNamespace(id=uid, email=email),
            session=SimpleNamespace(access_token=tok, refresh_token=ref, expires_in=3600, expires_at=9999999999, token_type="bearer"),
        )

    def sign_in_with_password(self, creds: dict):
        rec = self._auth["by_email"].get(creds["email"])
        if not rec or rec["password"] != creds["password"]:
            raise ValueError("Invalid credentials")
        uid = rec["id"]
        tok = f"tok_{uid}"
        self._auth["tokens"][tok] = uid
        return SimpleNamespace(
            user=SimpleNamespace(id=uid, email=creds["email"]),
            session=SimpleNamespace(access_token=tok, refresh_token=f"ref_{uid}", expires_in=3600, expires_at=9999999999, token_type="bearer"),
        )

    def get_user(self, jwt: str | None = None):
        uid = self._auth["tokens"].get(jwt or "")
        if not uid:
            raise ValueError("Invalid JWT")
        return SimpleNamespace(user=SimpleNamespace(id=uid))

    @property
    def admin(self):
        auth_state = self._auth

        class _Admin:
            @staticmethod
            def sign_out(jwt: str, scope: str = "global"):
                auth_state["tokens"].pop(jwt, None)

        return _Admin()


class IntegratedClient:
    def __init__(self, db: dict, auth_state: dict, caller_uid: str | None, is_service: bool) -> None:
        self._db = db
        self.auth = IntegratedAuthMock(auth_state)
        self._uid = caller_uid
        self._is_service = is_service

    def table(self, table_name: str) -> RLSAwareQuery:
        return RLSAwareQuery(self._db, table_name, self._uid, self._is_service)


class IntegratedSupabaseFactory:
    """Single shared Supabase mock factory across Auth, Profiles, Admin, and Notifications."""

    def __init__(self) -> None:
        self.supabase_url = "https://mock-project.supabase.co"
        self.supabase_key = "mock-publishable-key"
        self.admin_uid = "44444444-4444-4444-8444-444444444444"
        self.auth_state = {
            "by_email": {
                "admin@example.com": {"id": self.admin_uid, "password": "AdminPassword123!"}
            },
            "tokens": {"tok_admin": self.admin_uid},
        }
        self.db = {
            "users": [
                {
                    "id": self.admin_uid,
                    "email": "admin@example.com",
                    "full_name": "Priya Nair",
                    "phone": "+1-555-0104",
                    "role": "admin",
                    "account_status": "active",
                    "avatar_url": None,
                    "created_at": "2026-12-01T10:00:00+00:00",
                    "updated_at": "2026-12-01T10:00:00+00:00",
                }
            ],
            "donor_profiles": [],
            "ngo_profiles": [],
            "volunteer_profiles": [],
            "admin_verifications": [],
            "notifications": [],
            "donations": [
                {
                    "id": 99,
                    "donor_id": 1,
                    "food_name": "Reported Box",
                    "is_reported": True,
                    "report_reason": "Suspicious label",
                    "reported_at": "2026-12-01T11:00:00+00:00",
                }
            ],
        }

    def get_anon_client(self):
        return IntegratedClient(self.db, self.auth_state, None, False)

    def get_user_client(self, access_token: str):
        uid = self.auth_state["tokens"].get(access_token)
        return IntegratedClient(self.db, self.auth_state, uid, False)

    def get_admin_client(self):
        return IntegratedClient(self.db, self.auth_state, None, True)


class TestEndToEndIntegration(unittest.TestCase):
    """Module 5 cross-module integration, RLS, schema sync, and error handling tests."""

    def setUp(self) -> None:
        self.factory = IntegratedSupabaseFactory()
        self.app = create_app(supabase_factory=self.factory)
        self.client = self.app.test_client()
        self.admin_headers = {"Authorization": "Bearer tok_admin"}

    def test_schema_consistency_with_sql_definitions(self) -> None:
        sql_path = Path(__file__).resolve().parents[2] / "supabase/sql/02_tables_and_relationships.sql"
        sql_text = sql_path.read_text(encoding="utf-8")

        expected_tables = {
            "users",
            "donor_profiles",
            "ngo_profiles",
            "volunteer_profiles",
            "donations",
            "food_requests",
            "volunteer_tasks",
            "notifications",
            "admin_verifications",
        }
        found_tables = set(re.findall(r"CREATE TABLE IF NOT EXISTS public\.(\w+)", sql_text))
        self.assertEqual(expected_tables, found_tables)

        for col in ("verification_status", "is_verified", "full_name", "phone", "email", "address", "location"):
            self.assertIn(col, sql_text)
        for col in ("accepted_food_categories", "dietary_preferences", "food_requirements", "contact_person", "completed_delivery_count"):
            self.assertIn(col, sql_text)
        for col in (
            "description",
            "food_category",
            "claimed_quantity",
            "prepared_at",
            "storage_conditions",
            "ingredients",
            "allergens",
            "pickup_availability",
            "safety_checklist",
            "pickup_verification_status",
            "delivery_verification_status",
            "related_donation_id",
            "related_request_id",
            "related_task_id",
            "is_reported",
        ):
            self.assertIn(col, sql_text)

    def test_full_cross_module_lifecycle(self) -> None:
        # 1. Health check reports all integrated modules & Supabase configured
        health = self.client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertTrue(health.get_json()["supabase_configured"])

        # 2. Register Donor, NGO, and Volunteer
        donor_reg = self.client.post(
            "/api/auth/register",
            json={
                "email": "bistro@example.com",
                "password": "Password123!",
                "full_name": "Maya Lin",
                "phone": "+1-555-0101",
                "role": "donor",
            },
        ).get_json()
        donor_uid = donor_reg["user"]["id"]
        donor_headers = {"Authorization": f"Bearer {donor_reg['session']['access_token']}"}

        ngo_reg = self.client.post(
            "/api/auth/register",
            json={
                "email": "hope@example.com",
                "password": "Password123!",
                "full_name": "Carlos Mendez",
                "phone": "+1-555-0102",
                "role": "ngo",
            },
        ).get_json()
        ngo_uid = ngo_reg["user"]["id"]
        ngo_headers = {"Authorization": f"Bearer {ngo_reg['session']['access_token']}"}

        vol_reg = self.client.post(
            "/api/auth/register",
            json={
                "email": "alex@example.com",
                "password": "Password123!",
                "full_name": "Alex Rivera",
                "phone": "+1-555-0103",
                "role": "volunteer",
            },
        ).get_json()
        vol_uid = vol_reg["user"]["id"]
        vol_headers = {"Authorization": f"Bearer {vol_reg['session']['access_token']}"}

        # 3. Create profiles -> auto-creates pending verifications & alerts admin
        self.assertEqual(
            self.client.put(
                "/api/profiles/donor",
                headers=donor_headers,
                json={
                    "full_name": "Maya Lin",
                    "phone": "+1-555-0101",
                    "email": "bistro@example.com",
                    "address": "123 Market St",
                    "location": "Downtown SF",
                },
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.put(
                "/api/profiles/ngo",
                headers=ngo_headers,
                json={
                    "organization_name": "Hope Shelter",
                    "registration_number": "NGO-900",
                    "contact_person": "Carlos Mendez",
                    "phone": "+1-555-0102",
                    "address": "78 Pine St",
                    "dietary_preferences": "Plant-based",
                    "accepted_food_categories": ["Vegan", "Vegetarian"],
                },
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.put(
                "/api/profiles/volunteer",
                headers=vol_headers,
                json={"full_name": "Alex Rivera", "phone": "+1-555-0103", "location": "SF"},
            ).status_code,
            200,
        )

        # Auth + Profile unified lookup
        me_with_profile = self.client.get("/api/auth/me?include_profile=true", headers=ngo_headers)
        self.assertEqual(me_with_profile.status_code, 200)
        self.assertEqual(me_with_profile.get_json()["profile"]["organization_name"], "Hope Shelter")

        # Admin sees 3 pending verifications + 3 verification notifications
        pending = self.client.get("/api/admin/verifications/pending", headers=self.admin_headers).get_json()
        self.assertEqual(pending["count"], 3)
        admin_notifs = self.client.get("/api/notifications", headers=self.admin_headers).get_json()
        self.assertEqual(admin_notifs["count"], 3)

        # 4. Admin verifies Donor & NGO -> both receive verification notifications
        self.assertEqual(
            self.client.post(
                f"/api/admin/accounts/{donor_uid}/approve",
                headers=self.admin_headers,
                json={"reason": "Permit checked."},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.post(
                f"/api/admin/accounts/{ngo_uid}/approve",
                headers=self.admin_headers,
                json={"reason": "Charity ID valid."},
            ).status_code,
            200,
        )

        # 5. Operations -> Notifications across Donor, NGO, Volunteer
        don_res = self.client.post(
            "/api/donations",
            json={
                "donor_name": "Maya Lin",
                "food_name": "Vegan Curry",
                "quantity": 20,
                "location": "123 Market St",
                "hours_until_expiry": 4,
                "dietary_category": "Vegan",
            },
        )
        self.assertEqual(don_res.status_code, 201)

        req_res = self.client.post(
            "/api/requests",
            json={
                "recipient_name": "Hope Shelter",
                "quantity": 10,
                "location": "78 Pine St",
                "donor_user_id": donor_uid,
                "food_name": "Vegan Curry",
            },
        )
        self.assertEqual(req_res.status_code, 201)

        self.client.post("/api/matches/run")
        matches = self.client.get("/api/matches").get_json()["matches"]
        vol = self.client.post("/api/volunteers", json={"name": "Alex Rivera", "phone": "+1-555-0103"}).get_json()["volunteer"]
        assign = self.client.post(
            "/api/volunteers/assign",
            json={"match_id": matches[0]["id"], "volunteer_id": vol["id"], "volunteer_user_id": vol_uid},
        ).get_json()
        del_id = assign["delivery"]["id"]

        self.client.patch(
            f"/api/tracking/{del_id}/status",
            json={"status": "picked_up", "recipient_user_ids": [donor_uid, ngo_uid, vol_uid]},
        )

        # Donor received: verification + food request + delivery update = 3 notifications
        donor_notifs = self.client.get("/api/notifications", headers=donor_headers).get_json()
        self.assertEqual(donor_notifs["count"], 3)

        # 6. Admin suspends donor -> donor notified & blocked from authenticated APIs until reactivated
        sus = self.client.post(
            f"/api/admin/accounts/{donor_uid}/suspend",
            headers=self.admin_headers,
            json={"reason": "Audit hold."},
        )
        self.assertEqual(sus.status_code, 200)
        blocked_me = self.client.get("/api/auth/me", headers=donor_headers)
        self.assertEqual(blocked_me.status_code, 403)

        react = self.client.post(f"/api/admin/accounts/{donor_uid}/reactivate", headers=self.admin_headers)
        self.assertEqual(react.status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me", headers=donor_headers).status_code, 200)

    def test_centralized_json_error_handlers(self) -> None:
        not_found = self.client.get("/api/nonexistent-endpoint")
        self.assertEqual(not_found.status_code, 404)
        self.assertIn("error", not_found.get_json())

        wrong_method = self.client.delete("/api/health")
        self.assertEqual(wrong_method.status_code, 405)
        self.assertIn("error", wrong_method.get_json())


if __name__ == "__main__":
    unittest.main()
