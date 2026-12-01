
from flask import Blueprint, request, jsonify
from config import get_supabase

donation_bp = Blueprint("donations", __name__)


# 1. Create a new food donation
@donation_bp.route("/api/donations", methods=["POST"])
def create_donation():
    data = request.get_json(silent=True) or {}

    required_fields = [
        "donor_id",
        "food_name",
        "food_category",
        "total_quantity",
        "quantity_unit",
        "preparation_datetime",
        "pickup_location",
        "pickup_time"
    ]

    missing = [field for field in required_fields if not data.get(field)]

    if missing:
        return jsonify({
            "success": False,
            "message": "Missing fields",
            "missing_fields": missing
        }), 400

    if data["food_category"] not in [
        "Vegetarian", "Non-Vegetarian", "Vegan"
    ]:
        return jsonify({
            "success": False,
            "message": "Invalid food category"
        }), 400

    try:
        quantity = float(data["total_quantity"])

        if quantity <= 0:
            raise ValueError()

    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Quantity must be greater than zero"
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
        "storage_conditions": data.get("storage_conditions"),
        "ingredients": data.get("ingredients", []),
        "allergens": data.get("allergens", []),
        "safe_consumption_deadline": data.get("safe_consumption_deadline"),
        "pickup_location": data["pickup_location"],
        "pickup_time": data["pickup_time"],
        "safety_checklist": data.get("safety_checklist", {}),
        "status": "Available"
    }

    try:
        supabase = get_supabase()

        result = supabase.table("donations").insert(
            donation
        ).execute()

        return jsonify({
            "success": True,
            "message": "Food donation created successfully",
            "donation": result.data[0]
        }), 201

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 2. Get all available donations
@donation_bp.route("/api/donations", methods=["GET"])
def get_donations():
    try:
        supabase = get_supabase()

        result = (
            supabase.table("donations")
            .select("*")
            .gt("remaining_quantity", 0)
            .eq("status", "Available")
            .order("created_at", desc=True)
            .execute()
        )

        return jsonify({
            "success": True,
            "donations": result.data
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 3. Get donation by ID
@donation_bp.route("/api/donations/<donation_id>", methods=["GET"])
def get_donation(donation_id):
    try:
        supabase = get_supabase()

        result = (
            supabase.table("donations")
            .select("*")
            .eq("id", donation_id)
            .single()
            .execute()
        )

        return jsonify({
            "success": True,
            "donation": result.data
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": "Donation not found"
        }), 404


# 4. Update donation
@donation_bp.route("/api/donations/<donation_id>", methods=["PATCH"])
def update_donation(donation_id):
    data = request.get_json(silent=True) or {}

    allowed_fields = [
        "food_name",
        "description",
        "storage_conditions",
        "ingredients",
        "allergens",
        "safe_consumption_deadline",
        "pickup_location",
        "pickup_time",
        "safety_checklist"
    ]

    updates = {
        key: value
        for key, value in data.items()
        if key in allowed_fields
    }

    if not updates:
        return jsonify({
            "success": False,
            "message": "No valid fields to update"
        }), 400

    try:
        supabase = get_supabase()

        result = (
            supabase.table("donations")
            .update(updates)
            .eq("id", donation_id)
            .execute()
        )

        if not result.data:
            return jsonify({
                "success": False,
                "message": "Donation not found"
            }), 404

        return jsonify({
            "success": True,
            "message": "Donation updated successfully",
            "donation": result.data[0]
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 5. Cancel donation
@donation_bp.route(
    "/api/donations/<donation_id>/cancel",
    methods=["POST"]
)
def cancel_donation(donation_id):
    try:
        supabase = get_supabase()

        result = (
            supabase.table("donations")
            .update({"status": "Cancelled"})
            .eq("id", donation_id)
            .execute()
        )

        if not result.data:
            return jsonify({
                "success": False,
                "message": "Donation not found"
            }), 404

        return jsonify({
            "success": True,
            "message": "Donation cancelled successfully"
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500
