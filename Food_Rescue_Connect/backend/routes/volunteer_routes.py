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
    return jsonify({"delivery": delivery}), 201
