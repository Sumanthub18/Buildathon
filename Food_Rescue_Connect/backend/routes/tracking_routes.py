from flask import Blueprint, request, jsonify
from config import get_supabase
from services.delivery_service import complete_delivery
import secrets

tracking_bp = Blueprint("tracking", __name__)


# 1. Generate pickup and delivery OTPs
@tracking_bp.route("/api/tracking/<request_id>/generate-otp", methods=["POST"])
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
            return jsonify({"success": False, "message": "Delivery assignment not found"}), 404

        return jsonify({
            "success": True,
            "message": "Verification codes generated",
            "pickup_otp": pickup_otp,
            "delivery_otp": delivery_otp
        }), 200

    except Exception:
        return jsonify({"success": False, "message": "Could not generate verification codes"}), 500


# 2. Verify pickup OTP
@tracking_bp.route("/api/tracking/<request_id>/verify-pickup", methods=["POST"])
def verify_pickup(request_id):
    data = request.get_json(silent=True) or {}
    entered_otp = data.get("otp")

    if not entered_otp:
        return jsonify({"success": False, "message": "Pickup OTP is required"}), 400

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

        if not assignment:
            return jsonify({"success": False, "message": "Delivery assignment not found"}), 404

        if assignment.get("status") != "Assigned":
            return jsonify({"success": False, "message": "Pickup cannot be verified in the current status"}), 400

        if str(assignment.get("pickup_otp")) != str(entered_otp):
            return jsonify({"success": False, "message": "Invalid pickup OTP"}), 400

        supabase.table("delivery_assignments").update({
            "status": "Picked Up"
        }).eq("request_id", request_id).execute()

        return jsonify({"success": True, "message": "Pickup verified successfully"}), 200

    except Exception:
        return jsonify({"success": False, "message": "Could not verify pickup"}), 500


# 3. Verify delivery OTP
@tracking_bp.route("/api/tracking/<request_id>/verify-delivery", methods=["POST"])
def verify_delivery(request_id):
    data = request.get_json(silent=True) or {}
    entered_otp = data.get("otp")

    if not entered_otp:
        return jsonify({"success": False, "message": "Delivery OTP is required"}), 400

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

        if not assignment:
            return jsonify({"success": False, "message": "Delivery assignment not found"}), 404

        if assignment.get("status") != "Picked Up":
            return jsonify({"success": False, "message": "Pickup must be verified first"}), 400

        if str(assignment.get("delivery_otp")) != str(entered_otp):
            return jsonify({"success": False, "message": "Invalid delivery OTP"}), 400

        update_result = (
            supabase.table("delivery_assignments")
            .update({
                "status": "Delivered",
                "delivery_verified": True
            })
            .eq("request_id", request_id)
            .execute()
        )

        if not update_result.data:
            return jsonify({"success": False, "message": "Could not update delivery status"}), 500

        completion = complete_delivery(request_id)

        if not completion["success"]:
            return jsonify({
                "success": False,
                "message": "Delivery verified, but volunteer availability could not be updated"
            }), 500

        return jsonify({
            "success": True,
            "message": "Delivery verified successfully",
            "status": "Delivered",
            "volunteer_available": True
        }), 200

    except Exception:
        return jsonify({"success": False, "message": "Could not verify delivery"}), 500


# 4. Get delivery tracking details
@tracking_bp.route("/api/tracking/<request_id>", methods=["GET"])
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

        if not assignment:
            return jsonify({"success": False, "message": "Tracking information not found"}), 404

        return jsonify({
            "success": True,
            "tracking": {
                "request_id": request_id,
                "volunteer_id": assignment.get("volunteer_id"),
                "status": assignment.get("status")
            }
        }), 200

    except Exception:
        return jsonify({"success": False, "message": "Tracking information not found"}), 404


# 5. Update delivery status
@tracking_bp.route("/api/tracking/<request_id>/status", methods=["PATCH"])
def update_delivery_status(request_id):
    data = request.get_json(silent=True) or {}
    new_status = data.get("status")

    allowed_statuses = ["Assigned", "In Transit"]

    if new_status not in allowed_statuses:
        return jsonify({"success": False, "message": "Invalid delivery status"}), 400

    try:
        supabase = get_supabase()

        result = (
            supabase.table("delivery_assignments")
            .update({"status": new_status})
            .eq("request_id", request_id)
            .execute()
        )

        if not result.data:
            return jsonify({"success": False, "message": "Delivery assignment not found"}), 404

        return jsonify({
            "success": True,
            "message": "Delivery status updated",
            "status": new_status
        }), 200

    except Exception:
        return jsonify({"success": False, "message": "Could not update delivery status"}), 500
