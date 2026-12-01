import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from services.supabase_client import SupabaseClientFactory


class TestMatchingAndDeliveryAPI(unittest.TestCase):
    """Tests for matching donations to requests and volunteer delivery tracking."""

    def setUp(self) -> None:
        self.app = create_app(supabase_factory=SupabaseClientFactory("", ""))
        self.client = self.app.test_client()

    def test_end_to_end_matching_and_delivery(self) -> None:
        don_res = self.client.post(
            "/api/donations",
            json={
                "donor_name": "Harvest Bakery",
                "food_name": "Artisan Loaves",
                "category": "bakery",
                "quantity": 20,
                "location": "10 Main St",
                "is_perishable": False,
                "hours_until_expiry": 12,
            },
        )
        self.assertEqual(don_res.status_code, 201)

        req_res = self.client.post(
            "/api/requests",
            json={
                "recipient_name": "Community Pantry",
                "category": "bakery",
                "quantity": 12,
                "location": "88 Elm St",
            },
        )
        self.assertEqual(req_res.status_code, 201)

        match_res = self.client.post("/api/matches/run")
        self.assertEqual(match_res.status_code, 200)
        match_data = match_res.get_json()
        self.assertEqual(match_data["count"], 1)
        match_id = match_data["created_matches"][0]["id"]
        self.assertEqual(match_data["created_matches"][0]["allocated_quantity"], 12.0)

        vol_res = self.client.post(
            "/api/volunteers",
            json={"name": "Alex Rivera", "phone": "555-0199"},
        )
        self.assertEqual(vol_res.status_code, 201)
        vol_id = vol_res.get_json()["volunteer"]["id"]

        assign_res = self.client.post(
            "/api/volunteers/assign",
            json={"match_id": match_id, "volunteer_id": vol_id},
        )
        self.assertEqual(assign_res.status_code, 201)
        delivery_id = assign_res.get_json()["delivery"]["id"]

        for stage in ("picked_up", "in_transit", "delivered"):
            upd = self.client.patch(
                f"/api/tracking/{delivery_id}/status",
                json={"status": stage},
            )
            self.assertEqual(upd.status_code, 200)
            self.assertEqual(upd.get_json()["delivery"]["status"], stage)


if __name__ == "__main__":
    unittest.main()
