from typing import Any
from utils import generate_id, utc_now_iso
from .donation_service import DonationService
from .quantity_service import QuantityService


class MatchingService:
    """Matches available food donations with open recipient requests."""

    def __init__(self, donation_service: DonationService) -> None:
        self._donation_service = donation_service
        self._matches: dict[str, dict[str, Any]] = {}

    @staticmethod
    def _is_compatible(donation: dict[str, Any], request: dict[str, Any]) -> bool:
        """Check whether a donation satisfies a request's category and availability."""
        if donation["status"] != "available" or donation["remaining_quantity"] <= 0:
            return False
        if request["status"] != "open" or request["remaining_needed"] <= 0:
            return False
        req_cat = str(request.get("category", "any")).lower()
        don_cat = str(donation.get("category", "prepared")).lower()
        return req_cat in ("any", don_cat)

    def find_matches(self) -> list[dict[str, Any]]:
        """Automatically match available donations to open requests."""
        created_matches: list[dict[str, Any]] = []
        donations = self._donation_service.list_donations(status="available")
        requests = self._donation_service.list_requests(status="open")

        for req in requests:
            for don in donations:
                if not self._is_compatible(don, req):
                    continue

                allocated, remaining_don = QuantityService.allocate(
                    don["remaining_quantity"], req["remaining_needed"]
                )
                if allocated <= 0:
                    continue

                don["remaining_quantity"] = remaining_don
                if remaining_don == 0:
                    don["status"] = "matched"

                req["remaining_needed"] = round(req["remaining_needed"] - allocated, 2)
                if req["remaining_needed"] <= 0:
                    req["remaining_needed"] = 0.0
                    req["status"] = "fulfilled"

                match_id = generate_id("mat")
                match_record = {
                    "id": match_id,
                    "donation_id": don["id"],
                    "request_id": req["id"],
                    "donor_name": don["donor_name"],
                    "recipient_name": req["recipient_name"],
                    "food_name": don["food_name"],
                    "allocated_quantity": allocated,
                    "unit": don["unit"],
                    "pickup_location": don["location"],
                    "dropoff_location": req["location"],
                    "status": "pending_pickup",
                    "created_at": utc_now_iso(),
                }
                self._matches[match_id] = match_record
                created_matches.append(match_record)

                if req["status"] == "fulfilled":
                    break

        return created_matches

    def list_matches(self) -> list[dict[str, Any]]:
        """Return all created matches."""
        return list(self._matches.values())

    def get_match(self, match_id: str) -> dict[str, Any] | None:
        """Retrieve a specific match by ID."""
        return self._matches.get(match_id)

    def clear(self) -> None:
        """Reset all matches (useful for tests)."""
        self._matches.clear()
