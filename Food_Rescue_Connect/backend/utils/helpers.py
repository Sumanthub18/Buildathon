
from datetime import datetime, timezone
import uuid


def generate_id():
    """Generate a unique identifier."""

    return str(uuid.uuid4())


def get_current_timestamp():
    """Get current UTC timestamp."""

    return datetime.now(timezone.utc).isoformat()


def format_response(success, message, data=None):
    """Create a consistent API response."""

    response = {
        "success": success,
        "message": message
    }

    if data is not None:
        response["data"] = data

    return response


def calculate_remaining_quantity(total, claimed):
    """Calculate remaining food quantity."""

    try:
        total = float(total)
        claimed = float(claimed)

        return max(total - claimed, 0)

    except (ValueError, TypeError):
        return 0


def normalize_food_category(category):
    """Normalize food category input."""

    if not isinstance(category, str):
        return None

    categories = {
        "veg": "Vegetarian",
        "vegetarian": "Vegetarian",
        "non-veg": "Non-Vegetarian",
        "non vegetarian": "Non-Vegetarian",
        "non-vegetarian": "Non-Vegetarian",
        "vegan": "Vegan"
    }

    return categories.get(category.strip().lower())
