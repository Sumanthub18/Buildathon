from flask import Blueprint, current_app, jsonify, request
from utils import validate_positive_number, validate_required_fields

donation_bp = Blueprint("donations", __name__)


@donation_bp.get("")
def list_donations():
    """List all donations, optionally filtered by status."""
    service = current_app.extensions["donation_service"]
    status = request.args.get("status")
    return jsonify({"donations": service.list_donations(status=status)}), 200


@donation_bp.post("")
def create_donation():
    """Create a new surplus food donation after validation and safety check."""
    payload = request.get_json(silent=True) or {}
    valid, error = validate_required_fields(
        payload, ("donor_name", "food_name", "quantity", "location")
    )
    if not valid:
        return jsonify({"error": error}), 400

    valid_qty, qty_error = validate_positive_number(payload["quantity"], "quantity")
    if not valid_qty:
        return jsonify({"error": qty_error}), 400

    service = current_app.extensions["donation_service"]
    donation = service.create_donation(payload)
    if donation["safety"]["is_safe"]:
        notif_service = current_app.extensions.get("notification_service")
        if notif_service:
            notif_service.try_emit(
                notif_service.notify_ngos_new_donation,
                food_name=donation["food_name"],
                donation_id=donation["id"],
                dietary_category=payload.get("dietary_category"),
                ngo_user_ids=payload.get("ngo_user_ids"),
                location=donation["location"],
            )
    status_code = 201 if donation["safety"]["is_safe"] else 422
    return jsonify({"donation": donation}), status_code


@donation_bp.get("/<donation_id>")
def get_donation(donation_id: str):
    """Retrieve a specific donation by ID."""
    service = current_app.extensions["donation_service"]
    donation = service.get_donation(donation_id)
    if not donation:
        return jsonify({"error": "Donation not found."}), 404
    return jsonify({"donation": donation}), 200
