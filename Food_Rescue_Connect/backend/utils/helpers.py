from datetime import datetime, timezone
import uuid


def generate_id(prefix: str = "id") -> str:
    """Generate a short unique identifier with a descriptive prefix."""
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def utc_now_iso() -> str:
    """Return the current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()
