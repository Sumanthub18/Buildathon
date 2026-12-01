import math
from flask import Blueprint, request, jsonify
from config import get_supabase
from services.safety_service import validate_food_safety

donation_bp = Blueprint("donations", __name__)


@donation_bp.route("/api/donations", methods=["POST"])
def create_donation():
    data = request.get_json(silent=True) or {}

    required_fields = [
        "donor_id", "food_name", "food_category",
        "total_quantity", "quantity_unit",
        "preparation_datetime", "safe_consumption_deadline",
        "storage_conditions", "pickup_location", "pickup_time"
    ]

    missing = [field for field in required_fields if not data.get(field)]

    if missing:
        return jsonify({
            "success": False,
            "message": "Missing required fields",
            "missing_fields": missing
        }), 400

    try:
        quantity = float(data["total_quantity"])
        if not math.isfinite(quantity) or quantity <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Quantity must be a finite number greater than zero"
        }), 400

    safety = validate_food_safety(data)
    if not safety["valid"]:
        return jsonify({
            "success": False,
            "message": "Food safety validation failed",
            "errors": safety["errors"]
        }), 400

    donation = {
        "donor_id": data["donor_id"],
        "food_name": data["food_name"],
        "description": data.get("description"),
        "food_category": data["food_category"],
        "total_quantity": quantity,
        "claimed_quantity": 0,
        "remaining_quantity": quantity,
        "quantity_unit": data["quantity_unit"],
        "preparation_datetime": data["preparation_datetime"],
        "storage_conditions": data["storage_conditions"],
        "ingredients": data.get("ingredients", []),
        "allergens": data.get("allergens", []),
        "safe_consumption_deadline": data["safe_consumption_deadline"],
        "pickup_location": data["pickup_location"],
        "pickup_time": data["pickup_time"],
        "safety_checklist": data.get("safety_checklist", {}),
        "status": "Available"
    }

    try:
        result = get_supabase().table("donations").insert(donation).execute()

        if not result.data:
            return jsonify({"success": False, "message": "Donation could not be created"}), 500

        return jsonify({
            "success": True,
            "message": "Food donation created successfully",
            "donation": result.data[0]
        }), 201

    except Exception:
        return jsonify({"success": False, "message": "Failed to create donation"}), 500


@donation_bp.route("/api/donations", methods=["GET"])
def get_donations():
    try:
        result = (
            get_supabase().table("donations")
            .select("*")
            .gt("remaining_quantity", 0)
            .eq("status", "Available")
            .order("created_at", desc=True)
            .execute()
        )
        return jsonify({"success": True, "donations": result.data}), 200
    except Exception:
        return jsonify({"success": False, "message": "Failed to retrieve donations"}), 500


@donation_bp.route("/api/donations/<donation_id>", methods=["GET"])
def get_donation(donation_id):
    try:
        result = (
            get_supabase().table("donations")
            .select("*")
            .eq("id", donation_id)
            .single()
            .execute()
        )
        return jsonify({"success": True, "donation": result.data}), 200
    except Exception:
        return jsonify({"success": False, "message": "Donation not found"}), 404


@donation_bp.route("/api/donations/<donation_id>", methods=["PATCH"])
def update_donation(donation_id):
    data = request.get_json(silent=True) or {}

    allowed_fields = [
        "food_name", "description", "storage_conditions",
        "ingredients", "allergens", "safe_consumption_deadline",
        "pickup_location", "pickup_time", "safety_checklist"
    ]

    updates = {key: value for key, value in data.items() if key in allowed_fields}

    if not updates:
        return jsonify({"success": False, "message": "No valid fields to update"}), 400

    try:
        result = (
            get_supabase().table("donations")
            .update(updates)
            .eq("id", donation_id)
            .eq("status", "Available")
            .execute()
        )

        if not result.data:
            return jsonify({
                "success": False,
                "message": "Donation not found or cannot be updated"
            }), 404

        return jsonify({
            "success": True,
            "message": "Donation updated successfully",
            "donation": result.data[0]
        }), 200
    except Exception:
        return jsonify({"success": False, "message": "Failed to update donation"}), 500


@donation_bp.route("/api/donations/<donation_id>/cancel", methods=["POST"])
def cancel_donation(donation_id):
    try:
        result = (
            get_supabase().table("donations")
            .update({"status": "Cancelled"})
            .eq("id", donation_id)
            .eq("status", "Available")
            .execute()
        )

        if not result.data:
            return jsonify({
                "success": False,
                "message": "Donation not found or cannot be cancelled"
            }), 404

        return jsonify({
            "success": True,
            "message": "Donation cancelled successfully"
        }), 200
    except Exception:
        return jsonify({"success": False, "message": "Failed to cancel donation"}), 500
