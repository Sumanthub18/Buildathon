class QuantityService:
    """Converts food quantities across units and computes meal equivalents."""

    UNIT_TO_MEALS = {
        "meals": 1.0,
        "portions": 1.0,
        "kg": 2.5,
        "lbs": 1.13,
        "boxes": 5.0,
    }

    @classmethod
    def estimate_meals(cls, quantity: float, unit: str) -> float:
        """Estimate the number of meals from a given quantity and unit."""
        factor = cls.UNIT_TO_MEALS.get(unit.lower(), 1.0)
        return round(float(quantity) * factor, 2)

    @staticmethod
    def allocate(available: float, requested: float) -> tuple[float, float]:
        """Allocate up to the requested amount from available stock.

        Returns a tuple of (allocated_amount, remaining_available).
        """
        allocated = min(float(available), float(requested))
        remaining = round(float(available) - allocated, 2)
        return round(allocated, 2), max(remaining, 0.0)
