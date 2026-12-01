
from services.donation_service import (
    create_donation,
    get_all_donations,
    get_donation_by_id,
    update_donation,
    cancel_donation
)


def test_create_donation(monkeypatch):
    class MockResult:
        data = [{"id": "donation-1", "food_name": "Rice"}]

    class MockTable:
        def insert(self, data):
            return self

        def execute(self):
            return MockResult()

    class MockSupabase:
        def table(self, name):
            assert name == "donations"
            return MockTable()

    monkeypatch.setattr(
        "services.donation_service.get_supabase",
        lambda: MockSupabase()
    )

    result = create_donation({
        "food_name": "Rice"
    })

    assert result["id"] == "donation-1"


def test_get_all_donations(monkeypatch):
    class MockResult:
        data = [{"id": "donation-1"}]

    class MockTable:
        def select(self, fields):
            return self

        def eq(self, field, value):
            return self

        def gt(self, field, value):
            return self

        def execute(self):
            return MockResult()

    class MockSupabase:
        def table(self, name):
            return MockTable()

    monkeypatch.setattr(
        "services.donation_service.get_supabase",
        lambda: MockSupabase()
    )

    result = get_all_donations()

    assert len(result) == 1


def test_calculate_donation_functions_exist():
    assert callable(create_donation)
    assert callable(get_all_donations)
    assert callable(get_donation_by_id)
    assert callable(update_donation)
    assert callable(cancel_donation)
