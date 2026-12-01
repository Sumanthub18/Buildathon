
from flask import Blueprint, request, jsonify
from config import get_supabase
import secrets

tracking_bp = Blueprint("tracking", __name__)


# 1. Generate pickup and delivery OTPs
@tracking_bp.route(
    "/api/tracking/<request_id>/generate-otp",
    methods=["POST"]
)
def generate_otp(request_id):
    try:
        supabase = get_supabase()

        pickup_otp = str(secrets.randbelow(900000) + 100000)
        delivery_otp = str(secrets.randbelow(900000) + 100000)

        result = (
            supabase.table("delivery_assignments")
            .update({
                "pickup_otp": pickup_otp,
                "delivery_otp": delivery_otp
            })
            .eq("request_id", request_id)
            .execute()
        )

        if not result.data:
            return jsonify({
                "success": False,
                "message": "Delivery assignment not found"
            }), 404

        return jsonify({
            "success": True,
            "message": "Verification codes generated",
            "pickup_otp": pickup_otp,
            "delivery_otp": delivery_otp
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 2. Verify pickup OTP
@tracking_bp.route(
    "/api/tracking/<request_id>/verify-pickup",
    methods=["POST"]
)
def verify_pickup(request_id):
    data = request.get_json(silent=True) or {}
    entered_otp = data.get("otp")

    if not entered_otp:
        return jsonify({
            "success": False,
            "message": "Pickup OTP is required"
        }), 400

    try:
        supabase = get_supabase()

        result = (
            supabase.table("delivery_assignments")
            .select("*")
            .eq("request_id", request_id)
            .single()
            .execute()
        )

        assignment = result.data

        if str(assignment.get("pickup_otp")) != str(entered_otp):
            return jsonify({
                "success": False,
                "message": "Invalid pickup OTP"
            }), 400

        supabase.table("delivery_assignments").update({
            "status": "Picked Up"
        }).eq("request_id", request_id).execute()

        return jsonify({
            "success": True,
            "message": "Pickup verified successfully"
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 3. Verify delivery OTP
@tracking_bp.route(
    "/api/tracking/<request_id>/verify-delivery",
    methods=["POST"]
)
def verify_delivery(request_id):
    data = request.get_json(silent=True) or {}
    entered_otp = data.get("otp")

    if not entered_otp:
        return jsonify({
            "success": False,
            "message": "Delivery OTP is required"
        }), 400

    try:
        supabase = get_supabase()

        result = (
            supabase.table("delivery_assignments")
            .select("*")
            .eq("request_id", request_id)
            .single()
            .execute()
        )

        assignment = result.data

        if assignment.get("status") != "Picked Up":
            return jsonify({
                "success": False,
                "message": "Pickup must be verified first"
            }), 400

        if str(assignment.get("delivery_otp")) != str(entered_otp):
            return jsonify({
                "success": False,
                "message": "Invalid delivery OTP"
            }), 400

        supabase.table("delivery_assignments").update({
            "status": "Delivered",
            "delivery_verified": True
        }).eq("request_id", request_id).execute()

        return jsonify({
            "success": True,
            "message": "Delivery verified successfully"
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 4. Get delivery tracking details
@tracking_bp.route(
    "/api/tracking/<request_id>",
    methods=["GET"]
)
def get_tracking(request_id):
    try:
        supabase = get_supabase()

        result = (
            supabase.table("delivery_assignments")
            .select("*")
            .eq("request_id", request_id)
            .single()
            .execute()
        )

        assignment = result.data

        return jsonify({
            "success": True,
            "tracking": {
                "request_id": request_id,
                "volunteer_id": assignment.get("volunteer_id"),
                "status": assignment.get("status")
            }
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": "Tracking information not found"
        }), 404


# 5. Update delivery status
@tracking_bp.route(
    "/api/tracking/<request_id>/status",
    methods=["PATCH"]
)
def update_delivery_status(request_id):
    data = request.get_json(silent=True) or {}
    new_status = data.get("status")

    allowed_statuses = [
        "Assigned",
        "Picked Up",
        "In Transit",
        "Delivered"
    ]

    if new_status not in allowed_statuses:
        return jsonify({
            "success": False,
            "message": "Invalid delivery status"
        }), 400

    try:
        supabase = get_supabase()

        result = (
            supabase.table("delivery_assignments")
            .update({"status": new_status})
            .eq("request_id", request_id)
            .execute()
        )

        if not result.data:
            return jsonify({
                "success": False,
                "message": "Delivery assignment not found"
            }), 404

        return jsonify({
            "success": True,
            "message": "Delivery status updated",
            "status": new_status
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500
