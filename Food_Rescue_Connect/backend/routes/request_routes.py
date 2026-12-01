from flask import Blueprint, request, jsonify
from config import get_supabase
from services.quantity_service import claim_food

request_bp = Blueprint("requests", __name__)


@request_bp.route("/api/requests", methods=["POST"])
def create_request():
    data = request.get_json(silent=True) or {}

    required_fields = ["donation_id", "ngo_id", "requested_quantity"]
    missing = [
        field for field in required_fields
        if data.get(field) is None or data.get(field) == ""
    ]

    if missing:
        return jsonify({
            "success": False,
            "message": "Missing required fields",
            "missing_fields": missing
        }), 400

    result = claim_food(
        donation_id=data["donation_id"],
        requested_quantity=data["requested_quantity"],
        ngo_id=data["ngo_id"]
    )

    if not result["success"]:
        message = result.get("message", "Unable to submit food request")

        status_code = 404 if message == "Donation not found" else 400

        if message == "Could not process food request":
            status_code = 500

        return jsonify(result), status_code

    return jsonify({
        "success": True,
        "message": result["message"],
        "request": result["request"],
        "remaining_quantity_before_request": result.get(
            "remaining_quantity_before_request"
        ),
        "quantity_unit": result.get("quantity_unit")
    }), 201


@request_bp.route("/api/requests", methods=["GET"])
def get_all_requests():
    try:
        result = (
            get_supabase().table("food_requests")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify({
            "success": True,
            "requests": result.data or []
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to retrieve requests"
        }), 500


@request_bp.route("/api/requests/ngo/<ngo_id>", methods=["GET"])
def get_ngo_requests(ngo_id):
    try:
        result = (
            get_supabase().table("food_requests")
            .select("*")
            .eq("ngo_id", ngo_id)
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify({
            "success": True,
            "requests": result.data or []
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to retrieve NGO requests"
        }), 500


@request_bp.route("/api/requests/<request_id>/status", methods=["PATCH"])
def update_request_status(request_id):
    data = request.get_json(silent=True) or {}
    new_status = data.get("status")

    if new_status not in ["Accepted", "Rejected"]:
        return jsonify({
            "success": False,
            "message": "Status must be Accepted or Rejected"
        }), 400

    try:
        result = (
            get_supabase().table("food_requests")
            .update({"status": new_status})
            .eq("id", request_id)
            .eq("status", "Pending")
            .execute()
        )

        if not result.data:
            return jsonify({
                "success": False,
                "message": "Pending request not found"
            }), 404

        return jsonify({
            "success": True,
            "message": f"Request {new_status.lower()} successfully",
            "request": result.data[0]
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to update request"
        }), 500


@request_bp.route("/api/requests/<request_id>/cancel", methods=["POST"])
def cancel_request(request_id):
    try:
        result = (
            get_supabase().table("food_requests")
            .update({"status": "Cancelled"})
            .eq("id", request_id)
            .eq("status", "Pending")
            .execute()
        )

        if not result.data:
            return jsonify({
                "success": False,
                "message": "Pending request not found"
            }), 404

        return jsonify({
            "success": True,
            "message": "Request cancelled successfully"
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to cancel request"
        }), 500
