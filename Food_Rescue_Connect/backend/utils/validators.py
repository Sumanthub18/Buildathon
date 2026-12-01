
def validate_required_fields(data, required_fields):
    """Check whether all required fields are provided."""

    missing_fields = [
        field for field in required_fields
        if field not in data or data[field] is None or data[field] == ""
    ]

    return {
        "valid": len(missing_fields) == 0,
        "missing_fields": missing_fields
    }


def validate_quantity(quantity):
    """Check whether a food quantity is valid."""

    try:
        value = float(quantity)

        if value <= 0:
            return False

        return True

    except (ValueError, TypeError):
        return False


def validate_food_category(category):
    """Validate food category."""

    valid_categories = [
        "Vegetarian",
        "Non-Vegetarian",
        "Vegan"
    ]

    return category in valid_categories


def validate_email(email):
    """Basic email format validation."""

    if not isinstance(email, str) or not email:
        return False

    return (
        "@" in email
        and "." in email.split("@")[-1]
        and " " not in email
    )


def validate_phone(phone):
    """Basic phone number validation."""

    if not isinstance(phone, str):
        return False

    digits = "".join(char for char in phone if char.isdigit())

    return len(digits) == 10
