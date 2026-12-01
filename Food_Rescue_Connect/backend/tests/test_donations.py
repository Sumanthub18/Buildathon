import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from services.supabase_client import SupabaseClientFactory


class TestDonationsAPI(unittest.TestCase):
    """Tests for donation creation, validation, safety checks, and retrieval."""

    def setUp(self) -> None:
        self.app = create_app(supabase_factory=SupabaseClientFactory("", ""))
        self.client = self.app.test_client()

    def test_create_safe_donation(self) -> None:
        response = self.client.post(
            "/api/donations",
            json={
                "donor_name": "Green Bistro",
                "food_name": "Roasted Veggie Bowls",
                "quantity": 10,
                "unit": "meals",
                "location": "123 Market St",
                "hours_until_expiry": 4,
            },
        )
        self.assertEqual(response.status_code, 201)
        data = response.get_json()["donation"]
        self.assertEqual(data["status"], "available")
        self.assertTrue(data["safety"]["is_safe"])

    def test_reject_unsafe_donation(self) -> None:
        response = self.client.post(
            "/api/donations",
            json={
                "donor_name": "Corner Deli",
                "food_name": "Dairy Salad",
                "quantity": 5,
                "location": "45 Oak Ave",
                "is_perishable": True,
                "hours_until_expiry": 2,
                "temperature_c": 12.0,
            },
        )
        self.assertEqual(response.status_code, 422)
        data = response.get_json()["donation"]
        self.assertEqual(data["status"], "rejected_safety")
        self.assertFalse(data["safety"]["is_safe"])

    def test_missing_required_fields(self) -> None:
        response = self.client.post("/api/donations", json={"donor_name": "Solo"})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
