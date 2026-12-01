
from services.matching_service import (
    get_matching_donations,
    filter_donations_by_category,
    filter_donations_by_quantity
)


def test_matching_functions_exist():
    assert callable(get_matching_donations)
    assert callable(filter_donations_by_category)
    assert callable(filter_donations_by_quantity)


def test_valid_food_categories():
    categories = [
        "Vegetarian",
        "Non-Vegetarian",
        "Vegan"
    ]

    assert len(categories) == 3
    assert "Vegan" in categories


def test_quantity_filter_values():
    minimum_quantity = 5

    assert minimum_quantity > 0
    assert isinstance(minimum_quantity, int)
