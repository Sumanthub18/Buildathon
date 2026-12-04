from flask import Blueprint, request, jsonify
from config import get_supabase
from services.delivery_service import assign_delivery

volunteer_bp = Blueprint("volunteers", __name__)


# 1. Register volunteer profile
@volunteer_bp.route("/api/volunteers", methods=["POST"])
def register_volunteer():
    data = request.get_json(silent=True) or {}

    required_fields = ["volunteer_id", "name", "phone"]

    missing = [
        field for field in required_fields
        if not isinstance(data.get(field), str) or not data[field].strip()
    ]

    if missing:
        return jsonify({
            "success": False,
            "message": "Missing or invalid required fields",
            "missing_fields": missing
        }), 400

    if "is_available" in data and not isinstance(data["is_available"], bool):
        return jsonify({
            "success": False,
            "message": "is_available must be true or false"
        }), 400

    volunteer_data = {
        "id": data["volunteer_id"].strip(),
        "name": data["name"].strip(),
        "phone": data["phone"].strip(),
        "is_available": data.get("is_available", True),
        "vehicle_type": data.get("vehicle_type"),
        "location": data.get("location")
    }

    try:
        supabase = get_supabase()

        result = (
            supabase.table("volunteers")
            .insert(volunteer_data)
            .execute()
        )

        if not result.data:
            return jsonify({
                "success": False,
                "message": "Volunteer registration failed"
            }), 500

        return jsonify({
            "success": True,
            "message": "Volunteer registered successfully",
            "volunteer": result.data[0]
        }), 201

    except Exception:
        return jsonify({
            "success": False,
            "message": "Could not register volunteer"
        }), 500


# 2. Update volunteer availability
@volunteer_bp.route(
    "/api/volunteers/<volunteer_id>/availability",
    methods=["PATCH"]
)
def update_availability(volunteer_id):
    data = request.get_json(silent=True) or {}

    if "is_available" not in data:
        return jsonify({
            "success": False,
            "message": "is_available field is required"
        }), 400

    if not isinstance(data["is_available"], bool):
        return jsonify({
            "success": False,
            "message": "is_available must be true or false"
        }), 400

    try:
        supabase = get_supabase()

        result = (
            supabase.table("volunteers")
            .update({"is_available": data["is_available"]})
            .eq("id", volunteer_id)
            .execute()
        )

        if not result.data:
            return jsonify({
                "success": False,
                "message": "Volunteer not found"
            }), 404

        return jsonify({
            "success": True,
            "message": "Availability updated successfully",
            "volunteer": result.data[0]
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Could not update volunteer availability"
        }), 500


# 3. Get available volunteers
@volunteer_bp.route("/api/volunteers/available", methods=["GET"])
def get_available_volunteers():
    try:
        supabase = get_supabase()

        result = (
            supabase.table("volunteers")
            .select("*")
            .eq("is_available", True)
            .execute()
        )

        return jsonify({
            "success": True,
            "total": len(result.data or []),
            "volunteers": result.data or []
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Could not retrieve available volunteers"
        }), 500


# 4. Assign volunteer to a delivery
@volunteer_bp.route("/api/volunteers/assign", methods=["POST"])
def assign_volunteer():
    data = request.get_json(silent=True) or {}

    volunteer_id = data.get("volunteer_id")
    request_id = data.get("request_id")

    if not volunteer_id or not request_id:
        missing = []

        if not volunteer_id:
            missing.append("volunteer_id")

        if not request_id:
            missing.append("request_id")

        return jsonify({
            "success": False,
            "message": "Missing required fields",
            "missing_fields": missing
        }), 400

    result = assign_delivery(
        volunteer_id=volunteer_id,
        request_id=request_id
    )

    if not result["success"]:
        return jsonify(result), 400

    return jsonify(result), 201


# 5. Get volunteer assignments
@volunteer_bp.route(
    "/api/volunteers/<volunteer_id>/assignments",
    methods=["GET"]
)
def get_volunteer_assignments(volunteer_id):
    try:
        supabase = get_supabase()

        result = (
            supabase.table("delivery_assignments")
            .select("*")
            .eq("volunteer_id", volunteer_id)
            .execute()
        )

        return jsonify({
            "success": True,
            "assignments": result.data or []
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Could not retrieve volunteer assignments"
        }), 500
