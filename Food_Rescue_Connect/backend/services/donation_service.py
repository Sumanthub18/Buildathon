from typing import Any
from utils import generate_id, utc_now_iso
from .safety_service import SafetyService
from .quantity_service import QuantityService


class DonationService:
    """Manages surplus food donations and recipient requests."""

    def __init__(self) -> None:
        self._donations: dict[str, dict[str, Any]] = {}
        self._requests: dict[str, dict[str, Any]] = {}

    def create_donation(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Validate safety, estimate meals, and store a new food donation."""
        is_perishable = bool(payload.get("is_perishable", True))
        hours_until_expiry = float(payload.get("hours_until_expiry", 4))
        temperature_c = payload.get("temperature_c")
        properly_sealed = bool(payload.get("properly_sealed", True))

        safety = SafetyService.assess_donation(
            is_perishable=is_perishable,
            hours_until_expiry=hours_until_expiry,
            temperature_c=float(temperature_c) if temperature_c is not None else None,
            properly_sealed=properly_sealed,
        )

        quantity = float(payload["quantity"])
        unit = str(payload.get("unit", "meals"))
        donation_id = generate_id("don")

        record = {
            "id": donation_id,
            "donor_name": payload["donor_name"],
            "food_name": payload["food_name"],
            "category": payload.get("category", "prepared"),
            "quantity": quantity,
            "remaining_quantity": quantity,
            "unit": unit,
            "estimated_meals": QuantityService.estimate_meals(quantity, unit),
            "location": payload["location"],
            "is_perishable": is_perishable,
            "hours_until_expiry": hours_until_expiry,
            "safety": safety,
            "status": "available" if safety["is_safe"] else "rejected_safety",
            "created_at": utc_now_iso(),
        }
        self._donations[donation_id] = record
        return record

    def list_donations(self, status: str | None = None) -> list[dict[str, Any]]:
        """List stored donations, optionally filtered by status."""
        items = list(self._donations.values())
        if status:
            return [d for d in items if d["status"] == status]
        return items

    def get_donation(self, donation_id: str) -> dict[str, Any] | None:
        """Retrieve a single donation by ID."""
        return self._donations.get(donation_id)

    def create_request(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Create and store a recipient food request."""
        request_id = generate_id("req")
        quantity = float(payload["quantity"])
        record = {
            "id": request_id,
            "recipient_name": payload["recipient_name"],
            "category": payload.get("category", "any"),
            "quantity": quantity,
            "remaining_needed": quantity,
            "unit": str(payload.get("unit", "meals")),
            "location": payload["location"],
            "urgency": payload.get("urgency", "normal"),
            "status": "open",
            "created_at": utc_now_iso(),
        }
        self._requests[request_id] = record
        return record

    def list_requests(self, status: str | None = None) -> list[dict[str, Any]]:
        """List stored recipient requests, optionally filtered by status."""
        items = list(self._requests.values())
        if status:
            return [r for r in items if r["status"] == status]
        return items

    def get_request(self, request_id: str) -> dict[str, Any] | None:
        """Retrieve a single recipient request by ID."""
        return self._requests.get(request_id)

    def clear(self) -> None:
        """Reset all stored donations and requests (useful for tests)."""
        self._donations.clear()
        self._requests.clear()
