from flask import Blueprint, current_app, jsonify, request
from utils import validate_required_fields

tracking_bp = Blueprint("tracking", __name__)


@tracking_bp.get("")
def list_deliveries():
    """List all active and completed deliveries."""
    service = current_app.extensions["delivery_service"]
    return jsonify({"deliveries": service.list_deliveries()}), 200


@tracking_bp.get("/<delivery_id>")
def get_delivery(delivery_id: str):
    """Retrieve live tracking details for a delivery."""
    service = current_app.extensions["delivery_service"]
    delivery = service.get_delivery(delivery_id)
    if not delivery:
        return jsonify({"error": "Delivery not found."}), 404
    return jsonify({"delivery": delivery}), 200


@tracking_bp.patch("/<delivery_id>/status")
def update_delivery_status(delivery_id: str):
    """Advance delivery status (picked_up -> in_transit -> delivered)."""
    payload = request.get_json(silent=True) or {}
    valid, error = validate_required_fields(payload, ("status",))
    if not valid:
        return jsonify({"error": error}), 400

    service = current_app.extensions["delivery_service"]
    delivery, update_error = service.update_status(delivery_id, payload["status"])
    if update_error:
        code = 404 if "not found" in update_error.lower() else 400
        return jsonify({"error": update_error}), code
    if payload.get("recipient_user_ids"):
        notif_service = current_app.extensions.get("notification_service")
        if notif_service:
            notif_service.try_emit(
                notif_service.notify_delivery_status_changed,
                status=delivery["status"],
                recipient_user_ids=payload["recipient_user_ids"],
                task_id=delivery["id"],
            )
    return jsonify({"delivery": delivery}), 200
