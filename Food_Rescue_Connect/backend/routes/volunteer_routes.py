
from flask import Blueprint, request, jsonify
from config import get_supabase

volunteer_bp = Blueprint("volunteers", __name__)


# 1. Register volunteer profile
@volunteer_bp.route("/api/volunteers", methods=["POST"])
def register_volunteer():
    data = request.get_json(silent=True) or {}

    required_fields = ["volunteer_id", "name", "phone"]

    missing = [
        field for field in required_fields
        if not data.get(field)
    ]

    if missing:
        return jsonify({
            "success": False,
            "message": "Missing required fields",
            "missing_fields": missing
        }), 400

    volunteer_data = {
        "id": data["volunteer_id"],
        "name": data["name"],
        "phone": data["phone"],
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

        return jsonify({
            "success": True,
            "message": "Volunteer registered successfully",
            "volunteer": result.data[0]
        }), 201

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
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

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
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
            "volunteers": result.data
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 4. Assign volunteer to a delivery
@volunteer_bp.route(
    "/api/volunteers/assign",
    methods=["POST"]
)
def assign_volunteer():
    data = request.get_json(silent=True) or {}

    required_fields = ["volunteer_id", "request_id"]

    missing = [
        field for field in required_fields
        if not data.get(field)
    ]

    if missing:
        return jsonify({
            "success": False,
            "message": "Missing required fields",
            "missing_fields": missing
        }), 400

    try:
        supabase = get_supabase()

        volunteer = (
            supabase.table("volunteers")
            .select("*")
            .eq("id", data["volunteer_id"])
            .eq("is_available", True)
            .single()
            .execute()
        )

        assignment = {
            "volunteer_id": data["volunteer_id"],
            "request_id": data["request_id"],
            "status": "Assigned"
        }

        result = (
            supabase.table("delivery_assignments")
            .insert(assignment)
            .execute()
        )

        supabase.table("volunteers").update({
            "is_available": False
        }).eq("id", data["volunteer_id"]).execute()

        return jsonify({
            "success": True,
            "message": "Volunteer assigned successfully",
            "assignment": result.data[0]
        }), 201

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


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
            "assignments": result.data
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500
