
from flask import Blueprint, request, jsonify
from config import get_supabase

request_bp = Blueprint("requests", __name__)


# 1. Create a food request
@request_bp.route("/api/requests", methods=["POST"])
def create_request():
    data = request.get_json(silent=True) or {}

    required_fields = [
        "donation_id",
        "ngo_id",
        "requested_quantity"
    ]

    missing = [field for field in required_fields if not data.get(field)]

    if missing:
        return jsonify({
            "success": False,
            "message": "Missing required fields",
            "missing_fields": missing
        }), 400

    try:
        quantity = float(data["requested_quantity"])
        if quantity <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Requested quantity must be greater than zero"
        }), 400

    request_data = {
        "donation_id": data["donation_id"],
        "ngo_id": data["ngo_id"],
        "requested_quantity": quantity,
        "status": "Pending"
    }

    try:
        supabase = get_supabase()

        result = (
            supabase.table("food_requests")
            .insert(request_data)
            .execute()
        )

        return jsonify({
            "success": True,
            "message": "Food request submitted successfully",
            "request": result.data[0]
        }), 201

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 2. Get all food requests
@request_bp.route("/api/requests", methods=["GET"])
def get_all_requests():
    try:
        supabase = get_supabase()

        result = (
            supabase.table("food_requests")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify({
            "success": True,
            "requests": result.data
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 3. Get requests belonging to an NGO
@request_bp.route("/api/requests/ngo/<ngo_id>", methods=["GET"])
def get_ngo_requests(ngo_id):
    try:
        supabase = get_supabase()

        result = (
            supabase.table("food_requests")
            .select("*")
            .eq("ngo_id", ngo_id)
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify({
            "success": True,
            "requests": result.data
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 4. Accept or reject a request
@request_bp.route(
    "/api/requests/<request_id>/status",
    methods=["PATCH"]
)
def update_request_status(request_id):
    data = request.get_json(silent=True) or {}
    new_status = data.get("status")

    if new_status not in ["Accepted", "Rejected"]:
        return jsonify({
            "success": False,
            "message": "Status must be Accepted or Rejected"
        }), 400

    try:
        supabase = get_supabase()

        result = (
            supabase.table("food_requests")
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

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 5. Cancel a request
@request_bp.route(
    "/api/requests/<request_id>/cancel",
    methods=["POST"]
)
def cancel_request(request_id):
    try:
        supabase = get_supabase()

        result = (
            supabase.table("food_requests")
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

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500
