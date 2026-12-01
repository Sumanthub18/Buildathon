import os
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app


class FakeAdminQuery:
    """Minimal PostgREST query builder mock for Admin API tests."""

    def __init__(self, db_store: dict[str, list[dict]], table_name: str) -> None:
        self._db = db_store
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
        rows = self._db.setdefault(self._table, [])
        if self._op == "select":
            matched = [dict(r) for r in rows if self._matches(r)]
            if self._limit is not None:
                matched = matched[: self._limit]
            return SimpleNamespace(data=matched)

        if self._op == "insert":
            rec = dict(self._payload)
            if "id" not in rec:
                rec["id"] = len(rows) + 1
            rec.setdefault("created_at", "2026-12-01T11:30:00+00:00")
            rec.setdefault("updated_at", "2026-12-01T11:30:00+00:00")
            rows.append(rec)
            return SimpleNamespace(data=[dict(rec)])

        if self._op == "update":
            updated = []
            for row in rows:
                if self._matches(row):
                    row.update(self._payload)
                    row["updated_at"] = "2026-12-01T11:35:00+00:00"
                    updated.append(dict(row))
            return SimpleNamespace(data=updated)

        return SimpleNamespace(data=[])


class FakeAuth:
    def __init__(self, tokens: dict[str, str]) -> None:
        self._tokens = tokens

    def get_user(self, jwt: str | None = None):
        uid = self._tokens.get(jwt or "")
        if not uid:
            raise ValueError("Invalid token")
        return SimpleNamespace(user=SimpleNamespace(id=uid))


class FakeClient:
    def __init__(self, db_store: dict, tokens: dict[str, str]) -> None:
        self._db = db_store
        self.auth = FakeAuth(tokens)

    def table(self, table_name: str) -> FakeAdminQuery:
        return FakeAdminQuery(self._db, table_name)


class FakeAdminSupabaseFactory:
    def __init__(self) -> None:
        self.admin_id = "44444444-4444-4444-8444-444444444444"
        self.donor_id = "11111111-1111-4111-8111-111111111111"
        self.ngo_id = "22222222-2222-4222-8222-222222222222"
        self.tokens = {
            "tok_admin": self.admin_id,
            "tok_donor": self.donor_id,
            "tok_ngo": self.ngo_id,
        }
        self.db_store = {
            "users": [
                {
                    "id": self.admin_id,
                    "email": "admin@example.com",
                    "full_name": "Priya Nair",
                    "phone": "+1-555-0104",
                    "role": "admin",
                    "account_status": "active",
                    "avatar_url": None,
                    "created_at": "2026-12-01T10:00:00+00:00",
                    "updated_at": "2026-12-01T10:00:00+00:00",
                },
                {
                    "id": self.donor_id,
                    "email": "donor@example.com",
                    "full_name": "Maya Lin",
                    "phone": "+1-555-0101",
                    "role": "donor",
                    "account_status": "pending",
                    "avatar_url": None,
                    "created_at": "2026-12-01T10:05:00+00:00",
                    "updated_at": "2026-12-01T10:05:00+00:00",
                },
                {
                    "id": self.ngo_id,
                    "email": "ngo@example.com",
                    "full_name": "Carlos Mendez",
                    "phone": "+1-555-0102",
                    "role": "ngo",
                    "account_status": "pending",
                    "avatar_url": None,
                    "created_at": "2026-12-01T10:10:00+00:00",
                    "updated_at": "2026-12-01T10:10:00+00:00",
                },
            ],
            "donor_profiles": [
                {
                    "id": 1,
                    "user_id": self.donor_id,
                    "full_name": "Maya Lin",
                    "phone": "+1-555-0101",
                    "email": "donor@example.com",
                    "address": "123 Market St",
                    "location": "Downtown SF",
                    "is_verified": False,
                    "verification_status": "pending",
                }
            ],
            "ngo_profiles": [
                {
                    "id": 1,
                    "user_id": self.ngo_id,
                    "organization_name": "Hope Shelter",
                    "registration_number": "NGO-101",
                    "contact_person": "Carlos Mendez",
                    "phone": "+1-555-0102",
                    "address": "78 Pine St",
                    "accepted_food_categories": ["Vegetarian", "Vegan"],
                    "is_verified": False,
                    "verification_status": "pending",
                }
            ],
            "admin_verifications": [
                {
                    "id": 1,
                    "user_id": self.donor_id,
                    "reviewed_by": None,
                    "entity_type": "donor_profile",
                    "status": "pending",
                    "review_notes": None,
                    "reviewed_at": None,
                    "created_at": "2026-12-01T10:06:00+00:00",
                    "updated_at": "2026-12-01T10:06:00+00:00",
                }
            ],
            "donations": [
                {
                    "id": 10,
                    "donor_id": 1,
                    "food_name": "Boxed Sandwiches",
                    "is_reported": True,
                    "report_reason": "Incorrect expiry time listed",
                    "reported_at": "2026-12-01T11:00:00+00:00",
                    "status": "available",
                },
                {
                    "id": 11,
                    "donor_id": 1,
                    "food_name": "Fresh Apples",
                    "is_reported": False,
                    "report_reason": None,
                    "reported_at": None,
                    "status": "available",
                },
            ],
        }

    def get_anon_client(self):
        return FakeClient(self.db_store, self.tokens)

    def get_user_client(self, _token: str):
        return FakeClient(self.db_store, self.tokens)

    def get_admin_client(self):
        return FakeClient(self.db_store, self.tokens)


class TestAdminAPI(unittest.TestCase):
    """Tests for admin authorization, verification workflow, moderation, and audit logs."""

    def setUp(self) -> None:
        self.factory = FakeAdminSupabaseFactory()
        self.app = create_app(supabase_factory=self.factory)
        self.client = self.app.test_client()
        self.admin_headers = {"Authorization": "Bearer tok_admin"}
        self.donor_headers = {"Authorization": "Bearer tok_donor"}

    def test_unauthorized_and_non_admin_blocked(self) -> None:
        no_auth = self.client.get("/api/admin/users")
        self.assertEqual(no_auth.status_code, 401)

        non_admin = self.client.get("/api/admin/users", headers=self.donor_headers)
        self.assertEqual(non_admin.status_code, 403)

        non_admin_approve = self.client.post(
            f"/api/admin/accounts/{self.factory.ngo_id}/approve",
            headers=self.donor_headers,
        )
        self.assertEqual(non_admin_approve.status_code, 403)

    def test_view_users_profiles_and_pending_verifications(self) -> None:
        users_res = self.client.get("/api/admin/users", headers=self.admin_headers)
        self.assertEqual(users_res.status_code, 200)
        self.assertEqual(users_res.get_json()["count"], 3)

        profiles_res = self.client.get("/api/admin/profiles", headers=self.admin_headers)
        self.assertEqual(profiles_res.status_code, 200)
        pdata = profiles_res.get_json()
        self.assertEqual(len(pdata["donor_profiles"]), 1)
        self.assertEqual(len(pdata["ngo_profiles"]), 1)

        pending_res = self.client.get("/api/admin/verifications/pending", headers=self.admin_headers)
        self.assertEqual(pending_res.status_code, 200)
        self.assertEqual(pending_res.get_json()["count"], 1)

    def test_approve_reject_suspend_reactivate_and_history(self) -> None:
        # Approve donor (updates existing pending admin_verifications record)
        app_res = self.client.post(
            f"/api/admin/accounts/{self.factory.donor_id}/approve",
            headers=self.admin_headers,
            json={"reason": "Food safety permit verified."},
        )
        self.assertEqual(app_res.status_code, 200)
        app_data = app_res.get_json()
        self.assertEqual(app_data["user"]["account_status"], "active")
        self.assertTrue(app_data["profile"]["is_verified"])
        self.assertEqual(app_data["profile"]["verification_status"], "verified")
        self.assertEqual(app_data["verification"]["reviewed_by"], self.factory.admin_id)
        self.assertEqual(app_data["verification"]["review_notes"], "Food safety permit verified.")
        self.assertIsNotNone(app_data["verification"]["reviewed_at"])

        # Reject NGO without reason -> 400
        bad_rej = self.client.post(
            f"/api/admin/accounts/{self.factory.ngo_id}/reject",
            headers=self.admin_headers,
            json={},
        )
        self.assertEqual(bad_rej.status_code, 400)

        # Reject NGO with reason -> 200 (inserts new audit record)
        rej_res = self.client.post(
            f"/api/admin/accounts/{self.factory.ngo_id}/reject",
            headers=self.admin_headers,
            json={"reason": "Registration certificate expired."},
        )
        self.assertEqual(rej_res.status_code, 200)
        self.assertEqual(rej_res.get_json()["user"]["account_status"], "rejected")
        self.assertEqual(rej_res.get_json()["profile"]["verification_status"], "rejected")

        # Suspend donor & reactivate donor
        sus_res = self.client.post(
            f"/api/admin/accounts/{self.factory.donor_id}/suspend",
            headers=self.admin_headers,
            json={"reason": "Repeated no-show complaints."},
        )
        self.assertEqual(sus_res.status_code, 200)
        self.assertEqual(sus_res.get_json()["user"]["account_status"], "suspended")
        self.assertFalse(sus_res.get_json()["profile"]["is_verified"])

        react_res = self.client.post(
            f"/api/admin/accounts/{self.factory.donor_id}/reactivate",
            headers=self.admin_headers,
            json={"reason": "Issue resolved after follow-up."},
        )
        self.assertEqual(react_res.status_code, 200)
        self.assertEqual(react_res.get_json()["user"]["account_status"], "active")
        self.assertTrue(react_res.get_json()["profile"]["is_verified"])

        # Admin cannot suspend self
        self_sus = self.client.post(
            f"/api/admin/accounts/{self.factory.admin_id}/suspend",
            headers=self.admin_headers,
            json={"reason": "Test"},
        )
        self.assertEqual(self_sus.status_code, 400)

        # History contains all audit entries
        hist_res = self.client.get("/api/admin/verifications/history", headers=self.admin_headers)
        self.assertEqual(hist_res.status_code, 200)
        self.assertGreaterEqual(hist_res.get_json()["count"], 4)

    def test_update_status_and_reported_listings(self) -> None:
        status_res = self.client.patch(
            f"/api/admin/verifications/{self.factory.ngo_id}/status",
            headers=self.admin_headers,
            json={"status": "verified", "reason": "Updated documents checked."},
        )
        self.assertEqual(status_res.status_code, 200)
        self.assertEqual(status_res.get_json()["profile"]["verification_status"], "verified")

        rep_res = self.client.get("/api/admin/reported-listings", headers=self.admin_headers)
        self.assertEqual(rep_res.status_code, 200)
        rep_data = rep_res.get_json()
        self.assertEqual(rep_data["count"], 1)
        self.assertEqual(rep_data["reported_listings"][0]["food_name"], "Boxed Sandwiches")


if __name__ == "__main__":
    unittest.main()
