import os
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app


class FakeNotifQuery:
    """Minimal PostgREST query builder mock for Notification API tests."""

    def __init__(self, db_store: dict[str, list[dict]], table_name: str) -> None:
        self._db = db_store
        self._table = table_name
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

    def _matches(self, row: dict) -> bool:
        return all(row.get(col) == val for col, val in self._filters)

    def execute(self):
        rows = self._db.setdefault(self._table, [])
        if self._op == "select":
            matched = [dict(r) for r in rows if self._matches(r)]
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
                if "id" not in rec:
                    rec["id"] = len(rows) + 1
                rec.setdefault("created_at", f"2026-12-01T11:40:{rec['id']:02d}+00:00")
                rows.append(rec)
                inserted.append(dict(rec))
            return SimpleNamespace(data=inserted)

        if self._op == "update":
            updated = []
            for row in rows:
                if self._matches(row):
                    row.update(self._payload)
                    updated.append(dict(row))
            return SimpleNamespace(data=updated)

        if self._op == "delete":
            kept = [row for row in rows if not self._matches(row)]
            deleted_count = len(rows) - len(kept)
            self._db[self._table] = kept
            return SimpleNamespace(data=[{"deleted": deleted_count}])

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

    def table(self, table_name: str) -> FakeNotifQuery:
        return FakeNotifQuery(self._db, table_name)


class FakeNotifSupabaseFactory:
    def __init__(self) -> None:
        self.donor_id = "11111111-1111-4111-8111-111111111111"
        self.ngo_id = "22222222-2222-4222-8222-222222222222"
        self.ngo_nonveg_id = "22222222-2222-4222-8222-222222222223"
        self.volunteer_id = "33333333-3333-4333-8333-333333333333"
        self.admin_id = "44444444-4444-4444-8444-444444444444"
        self.tokens = {
            "tok_donor": self.donor_id,
            "tok_ngo": self.ngo_id,
            "tok_volunteer": self.volunteer_id,
            "tok_admin": self.admin_id,
        }
        self.db_store = {
            "users": [
                {"id": self.donor_id, "email": "donor@example.com", "full_name": "Maya Lin", "role": "donor", "account_status": "active"},
                {"id": self.ngo_id, "email": "ngo@example.com", "full_name": "Carlos Mendez", "role": "ngo", "account_status": "active"},
                {"id": self.ngo_nonveg_id, "email": "ngo2@example.com", "full_name": "Sam Lee", "role": "ngo", "account_status": "active"},
                {"id": self.volunteer_id, "email": "vol@example.com", "full_name": "Alex Rivera", "role": "volunteer", "account_status": "active"},
                {"id": self.admin_id, "email": "admin@example.com", "full_name": "Priya Nair", "role": "admin", "account_status": "active"},
            ],
            "ngo_profiles": [
                {
                    "id": 1,
                    "user_id": self.ngo_id,
                    "organization_name": "Hope Shelter",
                    "accepted_food_categories": ["Vegetarian", "Vegan"],
                    "is_verified": True,
                },
                {
                    "id": 2,
                    "user_id": self.ngo_nonveg_id,
                    "organization_name": "City Kitchen",
                    "accepted_food_categories": ["Non-Vegetarian"],
                    "is_verified": True,
                },
            ],
            "notifications": [],
        }

    def get_anon_client(self):
        return FakeClient(self.db_store, self.tokens)

    def get_user_client(self, _token: str):
        return FakeClient(self.db_store, self.tokens)

    def get_admin_client(self):
        return FakeClient(self.db_store, self.tokens)


class TestNotificationsAPI(unittest.TestCase):
    """Tests for notification REST APIs, role isolation, and all 6 event triggers."""

    def setUp(self) -> None:
        self.factory = FakeNotifSupabaseFactory()
        self.app = create_app(supabase_factory=self.factory)
        self.client = self.app.test_client()
        self.admin_headers = {"Authorization": "Bearer tok_admin"}
        self.donor_headers = {"Authorization": "Bearer tok_donor"}
        self.ngo_headers = {"Authorization": "Bearer tok_ngo"}
        self.vol_headers = {"Authorization": "Bearer tok_volunteer"}

    def test_create_list_unread_read_and_delete_permissions(self) -> None:
        # Non-admin cannot manually create notifications via POST /api/notifications
        denied = self.client.post(
            "/api/notifications",
            headers=self.donor_headers,
            json={"user_id": self.factory.ngo_id, "title": "Fake", "message": "Spoof"},
        )
        self.assertEqual(denied.status_code, 403)

        # Admin creates two notifications for NGO and one for Volunteer
        for idx in (1, 2):
            res = self.client.post(
                "/api/notifications",
                headers=self.admin_headers,
                json={
                    "user_id": self.factory.ngo_id,
                    "title": f"Alert {idx}",
                    "message": f"Details {idx}",
                    "notification_type": "donation",
                    "related_donation_id": 100 + idx,
                },
            )
            self.assertEqual(res.status_code, 201)

        # NGO cannot read Donor's notifications
        cross_read = self.client.get(
            f"/api/notifications?user_id={self.factory.donor_id}",
            headers=self.ngo_headers,
        )
        self.assertEqual(cross_read.status_code, 403)

        # NGO checks unread count & lists own notifications
        count_res = self.client.get("/api/notifications/unread-count", headers=self.ngo_headers)
        self.assertEqual(count_res.status_code, 200)
        self.assertEqual(count_res.get_json()["unread_count"], 2)

        # Donor cannot mark NGO's notification as read or delete it
        bad_read = self.client.patch("/api/notifications/1/read", headers=self.donor_headers)
        self.assertEqual(bad_read.status_code, 403)
        bad_del = self.client.delete("/api/notifications/1", headers=self.donor_headers)
        self.assertEqual(bad_del.status_code, 403)

        # NGO marks notification 1 as read
        read_res = self.client.patch("/api/notifications/1/read", headers=self.ngo_headers)
        self.assertEqual(read_res.status_code, 200)
        self.assertTrue(read_res.get_json()["notification"]["is_read"])

        # Mark remaining unread notifications read
        read_all = self.client.patch("/api/notifications/read-all", headers=self.ngo_headers)
        self.assertEqual(read_all.status_code, 200)
        self.assertEqual(read_all.get_json()["updated_count"], 1)

        count_after = self.client.get("/api/notifications/unread-count", headers=self.ngo_headers)
        self.assertEqual(count_after.get_json()["unread_count"], 0)

        # Recipient can delete own notification
        del_own = self.client.delete("/api/notifications/1", headers=self.ngo_headers)
        self.assertEqual(del_own.status_code, 200)

        # Admin can delete remaining notification
        del_admin = self.client.delete("/api/notifications/2", headers=self.admin_headers)
        self.assertEqual(del_admin.status_code, 200)

    def test_all_six_coordinated_event_triggers(self) -> None:
        # 1. NGOs notified when suitable new donation becomes available (Vegan -> Hope Shelter only)
        don_res = self.client.post(
            "/api/donations",
            json={
                "donor_name": "Green Bistro",
                "food_name": "Vegan Quinoa Bowls",
                "quantity": 15,
                "location": "123 Market St",
                "hours_until_expiry": 4,
                "dietary_category": "Vegan",
            },
        )
        self.assertEqual(don_res.status_code, 201)
        ngo_notifs = self.client.get("/api/notifications", headers=self.ngo_headers).get_json()["notifications"]
        self.assertEqual(len(ngo_notifs), 1)
        self.assertEqual(ngo_notifs[0]["notification_type"], "donation")

        # 2. Donor notified when NGO submits food request
        req_res = self.client.post(
            "/api/requests",
            json={
                "recipient_name": "Hope Shelter",
                "quantity": 10,
                "location": "78 Pine St",
                "donor_user_id": self.factory.donor_id,
                "food_name": "Vegan Quinoa Bowls",
            },
        )
        self.assertEqual(req_res.status_code, 201)
        donor_notifs = self.client.get("/api/notifications", headers=self.donor_headers).get_json()["notifications"]
        self.assertEqual(len(donor_notifs), 1)
        self.assertEqual(donor_notifs[0]["notification_type"], "request")

        # 3. NGO notified when request is accepted or rejected
        dec_res = self.client.post(
            "/api/notifications/events/request-decision",
            headers=self.donor_headers,
            json={
                "ngo_user_id": self.factory.ngo_id,
                "decision": "accepted",
                "request_id": 42,
            },
        )
        self.assertEqual(dec_res.status_code, 201)
        self.assertEqual(dec_res.get_json()["notification"]["title"], "Food Request Accepted")

        # 4 & 5. Volunteer task assignment + delivery status updates across Donor, NGO, Volunteer
        self.client.post("/api/matches/run")
        matches = self.client.get("/api/matches").get_json()["matches"]
        vol = self.client.post("/api/volunteers", json={"name": "Alex Rivera", "phone": "555-0199"}).get_json()["volunteer"]

        assign_res = self.client.post(
            "/api/volunteers/assign",
            json={
                "match_id": matches[0]["id"],
                "volunteer_id": vol["id"],
                "volunteer_user_id": self.factory.volunteer_id,
            },
        )
        self.assertEqual(assign_res.status_code, 201)
        delivery_id = assign_res.get_json()["delivery"]["id"]

        vol_notifs = self.client.get("/api/notifications", headers=self.vol_headers).get_json()["notifications"]
        self.assertEqual(len(vol_notifs), 1)
        self.assertEqual(vol_notifs[0]["notification_type"], "task")

        status_res = self.client.patch(
            f"/api/tracking/{delivery_id}/status",
            json={
                "status": "picked_up",
                "recipient_user_ids": [self.factory.donor_id, self.factory.ngo_id, self.factory.volunteer_id],
            },
        )
        self.assertEqual(status_res.status_code, 200)
        self.assertEqual(
            self.client.get("/api/notifications/unread-count", headers=self.vol_headers).get_json()["unread_count"],
            2,
        )

        # 6. Admins notified when report or verification request is submitted
        alert_res = self.client.post(
            "/api/notifications/events/admin-alert",
            headers=self.ngo_headers,
            json={
                "event_kind": "report",
                "summary": "Listing #10 reported for expired food label.",
                "related_donation_id": 10,
            },
        )
        self.assertEqual(alert_res.status_code, 201)
        admin_notifs = self.client.get("/api/notifications", headers=self.admin_headers).get_json()["notifications"]
        self.assertEqual(len(admin_notifs), 1)
        self.assertEqual(admin_notifs[0]["notification_type"], "report")


if __name__ == "__main__":
    unittest.main()
