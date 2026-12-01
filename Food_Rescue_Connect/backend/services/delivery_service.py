from typing import Any
from utils import generate_id, utc_now_iso
from .matching_service import MatchingService


class DeliveryService:
    """Coordinates volunteer registration and delivery status tracking."""

    VALID_TRANSITIONS = {
        "assigned": {"picked_up"},
        "picked_up": {"in_transit"},
        "in_transit": {"delivered"},
        "delivered": set(),
    }

    def __init__(self, matching_service: MatchingService) -> None:
        self._matching_service = matching_service
        self._volunteers: dict[str, dict[str, Any]] = {}
        self._deliveries: dict[str, dict[str, Any]] = {}

    def register_volunteer(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Register a volunteer available for food rescue pickups."""
        volunteer_id = generate_id("vol")
        record = {
            "id": volunteer_id,
            "name": payload["name"],
            "phone": payload["phone"],
            "vehicle_type": payload.get("vehicle_type", "car"),
            "area": payload.get("area", "downtown"),
            "available": True,
            "created_at": utc_now_iso(),
        }
        self._volunteers[volunteer_id] = record
        return record

    def list_volunteers(self) -> list[dict[str, Any]]:
        """List all registered volunteers."""
        return list(self._volunteers.values())

    def assign_delivery(self, match_id: str, volunteer_id: str) -> tuple[dict[str, Any] | None, str | None]:
        """Assign a volunteer to a match and initialize delivery tracking."""
        match = self._matching_service.get_match(match_id)
        if not match:
            return None, f"Match '{match_id}' not found."

        volunteer = self._volunteers.get(volunteer_id)
        if not volunteer:
            return None, f"Volunteer '{volunteer_id}' not found."

        delivery_id = generate_id("del")
        timestamp = utc_now_iso()
        delivery = {
            "id": delivery_id,
            "match_id": match_id,
            "volunteer_id": volunteer_id,
            "volunteer_name": volunteer["name"],
            "pickup_location": match["pickup_location"],
            "dropoff_location": match["dropoff_location"],
            "status": "assigned",
            "history": [{"status": "assigned", "timestamp": timestamp}],
            "updated_at": timestamp,
        }
        self._deliveries[delivery_id] = delivery
        match["status"] = "assigned"
        volunteer["available"] = False
        return delivery, None

    def update_status(self, delivery_id: str, next_status: str) -> tuple[dict[str, Any] | None, str | None]:
        """Advance a delivery through its valid lifecycle stages."""
        delivery = self._deliveries.get(delivery_id)
        if not delivery:
            return None, f"Delivery '{delivery_id}' not found."

        current = delivery["status"]
        if next_status not in self.VALID_TRANSITIONS.get(current, set()):
            return None, f"Invalid transition from '{current}' to '{next_status}'."

        timestamp = utc_now_iso()
        delivery["status"] = next_status
        delivery["updated_at"] = timestamp
        delivery["history"].append({"status": next_status, "timestamp": timestamp})

        match = self._matching_service.get_match(delivery["match_id"])
        if match:
            match["status"] = next_status

        if next_status == "delivered":
            volunteer = self._volunteers.get(delivery["volunteer_id"])
            if volunteer:
                volunteer["available"] = True

        return delivery, None

    def get_delivery(self, delivery_id: str) -> dict[str, Any] | None:
        """Retrieve tracking details for a delivery."""
        return self._deliveries.get(delivery_id)

    def list_deliveries(self) -> list[dict[str, Any]]:
        """List all deliveries."""
        return list(self._deliveries.values())

    def clear(self) -> None:
        """Reset all volunteers and deliveries (useful for tests)."""
        self._volunteers.clear()
        self._deliveries.clear()
