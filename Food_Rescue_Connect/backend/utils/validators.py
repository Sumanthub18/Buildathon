import re
from typing import Any, Iterable, Optional, Tuple

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
VALID_ROLES = ("donor", "ngo", "volunteer", "admin")
SELF_REGISTER_ROLES = ("donor", "ngo", "volunteer")
ACCEPTED_FOOD_CATEGORY_MAP = {
    "vegetarian": "Vegetarian",
    "non-vegetarian": "Non-Vegetarian",
    "non_vegetarian": "Non-Vegetarian",
    "vegan": "Vegan",
}


def validate_required_fields(
    payload: dict[str, Any], required_fields: Iterable[str]
) -> Tuple[bool, Optional[str]]:
    """Verify that all required fields exist and are non-empty."""
    if not isinstance(payload, dict):
        return False, "Request payload must be a JSON object."

    missing = [
        field
        for field in required_fields
        if field not in payload or payload[field] in (None, "")
    ]
    if missing:
        return False, f"Missing required fields: {', '.join(missing)}"
    return True, None


def validate_positive_number(
    value: Any, field_name: str = "quantity"
) -> Tuple[bool, Optional[str]]:
    """Verify that a value is a positive numeric value."""
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return False, f"Field '{field_name}' must be a valid number."

    if numeric <= 0:
        return False, f"Field '{field_name}' must be greater than zero."
    return True, None


def validate_email(email: Any) -> Tuple[bool, Optional[str]]:
    """Verify that an email string has a valid basic structure."""
    if not isinstance(email, str) or not EMAIL_REGEX.match(email.strip()):
        return False, "Invalid email address format."
    return True, None


def normalize_role(role: Any, allow_admin: bool = False) -> Tuple[Optional[str], Optional[str]]:
    """Normalize and validate user role against supported Food Rescue Connect roles."""
    if not isinstance(role, str):
        return None, "Field 'role' must be a string."

    normalized = role.strip().lower()
    allowed = VALID_ROLES if allow_admin else SELF_REGISTER_ROLES
    if normalized not in VALID_ROLES:
        return None, f"Invalid role '{role}'. Allowed roles: {', '.join(VALID_ROLES)}."
    if normalized not in allowed:
        return None, "Admin accounts cannot be self-registered."
    return normalized, None


def normalize_accepted_food_categories(
    categories: Any,
) -> Tuple[Optional[list[str]], Optional[str]]:
    """Validate and canonicalize NGO accepted food categories."""
    if not isinstance(categories, list) or len(categories) == 0:
        return None, "Field 'accepted_food_categories' must be a non-empty list."

    normalized: list[str] = []
    for item in categories:
        if not isinstance(item, str):
            return None, "Each item in 'accepted_food_categories' must be a string."
        canonical = ACCEPTED_FOOD_CATEGORY_MAP.get(item.strip().lower())
        if not canonical:
            return (
                None,
                "Invalid food category "
                f"'{item}'. Allowed values: Vegetarian, Non-Vegetarian, Vegan.",
            )
        if canonical not in normalized:
            normalized.append(canonical)
    return normalized, None
