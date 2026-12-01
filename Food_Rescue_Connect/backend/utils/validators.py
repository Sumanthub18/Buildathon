from typing import Any, Iterable, Tuple, Optional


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
