from flask import Blueprint, current_app, jsonify, request
from utils import validate_positive_number, validate_required_fields

request_bp = Blueprint("requests", __name__)


@request_bp.get("")
def list_requests():
    """List all recipient food requests, optionally filtered by status."""
    service = current_app.extensions["donation_service"]
    status = request.args.get("status")
    return jsonify({"requests": service.list_requests(status=status)}), 200


@request_bp.post("")
def create_request():
    """Create a new recipient food request."""
    payload = request.get_json(silent=True) or {}
    valid, error = validate_required_fields(
        payload, ("recipient_name", "quantity", "location")
    )
    if not valid:
        return jsonify({"error": error}), 400

    valid_qty, qty_error = validate_positive_number(payload["quantity"], "quantity")
    if not valid_qty:
        return jsonify({"error": qty_error}), 400

    service = current_app.extensions["donation_service"]
    food_request = service.create_request(payload)
    if payload.get("donor_user_id"):
        notif_service = current_app.extensions.get("notification_service")
        if notif_service:
            notif_service.try_emit(
                notif_service.notify_donor_food_request,
                donor_user_id=payload["donor_user_id"],
                request_id=food_request["id"],
                donation_id=payload.get("donation_id"),
                ngo_name=food_request["recipient_name"],
                food_name=payload.get("food_name"),
            )
    return jsonify({"request": food_request}), 201


@request_bp.get("/<request_id>")
def get_request(request_id: str):
    """Retrieve a specific food request by ID."""
    service = current_app.extensions["donation_service"]
    food_request = service.get_request(request_id)
    if not food_request:
        return jsonify({"error": "Request not found."}), 404
    return jsonify({"request": food_request}), 200
