from datetime import datetime, timedelta, timezone

from services.safety_service import (
    validate_food_safety,
    get_food_safety_information
)


def valid_food_data():
    now = datetime.now(timezone.utc)

    return {
        "food_name": "Vegetable Rice",
        "food_category": "Vegetarian",
        "preparation_datetime": (now - timedelta(hours=1)).isoformat(),
        "safe_consumption_deadline": (now + timedelta(hours=3)).isoformat(),
        "storage_conditions": "Refrigerated",
        "ingredients": ["Rice", "Vegetables"],
        "allergens": [],
        "safety_checklist": {
            "properly_stored": True,
            "fresh_food": True
        }
    }


def test_valid_food_safety_information():
    assert validate_food_safety(valid_food_data())["valid"] is True


def test_invalid_food_category():
    data = valid_food_data()
    data["food_category"] = "Invalid"

    result = validate_food_safety(data)

    assert result["valid"] is False
    assert "Invalid food category" in result["errors"]


def test_expired_food_deadline():
    data = valid_food_data()
    data["safe_consumption_deadline"] = (
        datetime.now(timezone.utc) - timedelta(hours=1)
    ).isoformat()

    result = validate_food_safety(data)

    assert result["valid"] is False
    assert "Food consumption deadline has expired" in result["errors"]


def test_future_preparation_time():
    data = valid_food_data()
    data["preparation_datetime"] = (
        datetime.now(timezone.utc) + timedelta(hours=2)
    ).isoformat()

    result = validate_food_safety(data)

    assert result["valid"] is False
    assert "Preparation time cannot be in the future" in result["errors"]


def test_invalid_ingredients_format():
    data = valid_food_data()
    data["ingredients"] = "Rice and vegetables"

    result = validate_food_safety(data)

    assert result["valid"] is False
    assert "Ingredients must be a list" in result["errors"]


def test_invalid_allergens_format():
    data = valid_food_data()
    data["allergens"] = "Peanuts"

    result = validate_food_safety(data)

    assert result["valid"] is False
    assert "Allergens must be a list" in result["errors"]


def test_invalid_safety_checklist():
    data = valid_food_data()
    data["safety_checklist"] = {
        "properly_stored": "yes"
    }

    result = validate_food_safety(data)

    assert result["valid"] is False
    assert "Safety checklist values must be true or false" in result["errors"]


def test_safety_information_display():
    data = valid_food_data()

    result = get_food_safety_information(data)

    assert result["ingredients"] == ["Rice", "Vegetables"]
    assert "safety_notice" in result
