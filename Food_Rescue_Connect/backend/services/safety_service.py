from datetime import datetime, timezone


def validate_food_safety(food_data):
    """Validate food safety information before a donation is listed."""

    if not isinstance(food_data, dict):
        return {
            "valid": False,
            "errors": ["Food information must be an object"]
        }

    errors = []

    required_fields = [
        "food_name",
        "food_category",
        "preparation_datetime",
        "safe_consumption_deadline",
        "storage_conditions"
    ]

    for field in required_fields:
        value = food_data.get(field)

        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field} is required")

    valid_categories = [
        "Vegetarian",
        "Non-Vegetarian",
        "Vegan"
    ]

    if food_data.get("food_category") not in valid_categories:
        errors.append("Invalid food category")

    preparation = food_data.get("preparation_datetime")
    deadline = food_data.get("safe_consumption_deadline")

    if preparation and deadline:
        try:
            prepared_at = datetime.fromisoformat(
                preparation.replace("Z", "+00:00")
            )

            deadline_at = datetime.fromisoformat(
                deadline.replace("Z", "+00:00")
            )

            if prepared_at.tzinfo is None:
                prepared_at = prepared_at.replace(tzinfo=timezone.utc)

            if deadline_at.tzinfo is None:
                deadline_at = deadline_at.replace(tzinfo=timezone.utc)

            current_time = datetime.now(timezone.utc)

            if prepared_at > current_time:
                errors.append("Preparation time cannot be in the future")

            if deadline_at <= prepared_at:
                errors.append(
                    "Safe consumption deadline must be after preparation time"
                )

            if deadline_at <= current_time:
                errors.append("Food consumption deadline has expired")

        except (ValueError, TypeError, AttributeError):
            errors.append("Invalid date or time format")

    ingredients = food_data.get("ingredients", [])
    allergens = food_data.get("allergens", [])

    if not isinstance(ingredients, list):
        errors.append("Ingredients must be a list")

    if not isinstance(allergens, list):
        errors.append("Allergens must be a list")

    checklist = food_data.get("safety_checklist", {})

    if not isinstance(checklist, dict):
        errors.append("Safety checklist must be an object")
    elif any(not isinstance(value, bool) for value in checklist.values()):
        errors.append("Safety checklist values must be true or false")

    return {
        "valid": len(errors) == 0,
        "errors": errors
    }


def get_food_safety_information(food_data):
    """Return food safety details for display."""

    if not isinstance(food_data, dict):
        food_data = {}

    return {
        "preparation_datetime": food_data.get(
            "preparation_datetime"
        ),
        "storage_conditions": food_data.get(
            "storage_conditions"
        ),
        "safe_consumption_deadline": food_data.get(
            "safe_consumption_deadline"
        ),
        "ingredients": food_data.get("ingredients", []),
        "allergens": food_data.get("allergens", []),
        "safety_checklist": food_data.get(
            "safety_checklist", {}
        ),
        "safety_notice": (
            "This information is provided by the donor. "
            "It does not guarantee that the food is safe to consume."
        )
    }
