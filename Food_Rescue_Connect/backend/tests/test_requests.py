
from services.quantity_service import (
    get_remaining_quantity,
    claim_food
)


def test_claim_food_rejects_zero_quantity():
    result = claim_food(
        "donation-1",
        0,
        "ngo-1"
    )

    assert result["success"] is False
    assert "greater than zero" in result["message"]


def test_claim_food_rejects_negative_quantity():
    result = claim_food(
        "donation-1",
        -5,
        "ngo-1"
    )

    assert result["success"] is False
    assert result["message"] == (
        "Requested quantity must be greater than zero"
    )


def test_claim_food_rejects_invalid_quantity():
    result = claim_food(
        "donation-1",
        "invalid",
        "ngo-1"
    )

    assert result["success"] is False


def test_quantity_functions_exist():
    assert callable(get_remaining_quantity)
    assert callable(claim_food)
from services.quantity_service import claim_food


def test_claim_food_rejects_nan_quantity():
    result = claim_food("DON001", "nan", "NGO001")
    assert result["success"] is False


def test_claim_food_rejects_infinite_quantity():
    result = claim_food("DON001", "inf", "NGO001")
    assert result["success"] is False


def test_claim_food_rejects_missing_donation_id():
    result = claim_food("", 5, "NGO001")
    assert result["success"] is False


def test_claim_food_rejects_missing_ngo_id():
    result = claim_food("DON001", 5, "")
    assert result["success"] is False
