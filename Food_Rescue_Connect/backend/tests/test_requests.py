import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from services.supabase_client import SupabaseClientFactory


class TestRequestsAPI(unittest.TestCase):
    """Tests for recipient food request creation and retrieval."""

    def setUp(self) -> None:
        self.app = create_app(supabase_factory=SupabaseClientFactory("", ""))
        self.client = self.app.test_client()

    def test_create_and_list_request(self) -> None:
        create_res = self.client.post(
            "/api/requests",
            json={
                "recipient_name": "Hope Shelter",
                "quantity": 15,
                "location": "78 Pine St",
                "urgency": "high",
            },
        )
        self.assertEqual(create_res.status_code, 201)
        req_id = create_res.get_json()["request"]["id"]

        get_res = self.client.get(f"/api/requests/{req_id}")
        self.assertEqual(get_res.status_code, 200)
        self.assertEqual(get_res.get_json()["request"]["recipient_name"], "Hope Shelter")

    def test_invalid_quantity(self) -> None:
        res = self.client.post(
            "/api/requests",
            json={
                "recipient_name": "Hope Shelter",
                "quantity": -3,
                "location": "78 Pine St",
            },
        )
        self.assertEqual(res.status_code, 400)


if __name__ == "__main__":
    unittest.main()
