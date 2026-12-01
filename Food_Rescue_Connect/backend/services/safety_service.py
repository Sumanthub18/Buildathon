from typing import Any


class SafetyService:
    """Evaluates food safety eligibility for donated items."""

    SAFE_TEMPERATURE_MAX_C = 5.0

    @classmethod
    def assess_donation(
        cls,
        is_perishable: bool,
        hours_until_expiry: float,
        temperature_c: float | None = None,
        properly_sealed: bool = True,
    ) -> dict[str, Any]:
        """Return safety assessment and approval status for a food donation."""
        reasons: list[str] = []

        if not properly_sealed:
            reasons.append("Packaging must be sealed and intact.")

        if hours_until_expiry <= 0:
            reasons.append("Food item is past its safe consumption window.")
        elif is_perishable and hours_until_expiry < 1:
            reasons.append("Perishable items require at least 1 hour before expiry.")

        if is_perishable and temperature_c is not None and temperature_c > cls.SAFE_TEMPERATURE_MAX_C:
            reasons.append(
                f"Perishable temperature ({temperature_c}°C) exceeds {cls.SAFE_TEMPERATURE_MAX_C}°C limit."
            )

        return {
            "is_safe": len(reasons) == 0,
            "reasons": reasons,
        }
