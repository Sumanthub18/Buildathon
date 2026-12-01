from flask import Blueprint, current_app, jsonify, request
from utils import validate_required_fields

volunteer_bp = Blueprint("volunteers", __name__)


@volunteer_bp.get("")
def list_volunteers():
    """List all registered volunteers."""
    service = current_app.extensions["delivery_service"]
    return jsonify({"volunteers": service.list_volunteers()}), 200


@volunteer_bp.post("")
def register_volunteer():
    """Register a new volunteer driver or courier."""
    payload = request.get_json(silent=True) or {}
    valid, error = validate_required_fields(payload, ("name", "phone"))
    if not valid:
        return jsonify({"error": error}), 400

    service = current_app.extensions["delivery_service"]
    volunteer = service.register_volunteer(payload)
    return jsonify({"volunteer": volunteer}), 201


@volunteer_bp.post("/assign")
def assign_volunteer():
    """Assign a volunteer to a matched donation pickup."""
    payload = request.get_json(silent=True) or {}
    valid, error = validate_required_fields(payload, ("match_id", "volunteer_id"))
    if not valid:
        return jsonify({"error": error}), 400

    service = current_app.extensions["delivery_service"]
    delivery, assign_error = service.assign_delivery(
        payload["match_id"], payload["volunteer_id"]
    )
    if assign_error:
        return jsonify({"error": assign_error}), 404
    if payload.get("volunteer_user_id"):
        notif_service = current_app.extensions.get("notification_service")
        if notif_service:
            notif_service.try_emit(
                notif_service.notify_volunteer_task_assigned,
                volunteer_user_id=payload["volunteer_user_id"],
                task_id=delivery["id"],
                pickup_address=delivery["pickup_location"],
                dropoff_address=delivery["dropoff_location"],
            )
    return jsonify({"delivery": delivery}), 201
