
from flask import Blueprint, request, jsonify
from config import get_supabase

matching_bp = Blueprint("matching", __name__)


# 1. Find matching food donations for an NGO
@matching_bp.route("/api/matching/donations", methods=["GET"])
def find_matching_donations():
    ngo_id = request.args.get("ngo_id")

    if not ngo_id:
        return jsonify({
            "success": False,
            "message": "ngo_id is required"
        }), 400

    try:
        supabase = get_supabase()

        # Fetch NGO preferences
        ngo_result = (
            supabase.table("profiles")
            .select("*")
            .eq("id", ngo_id)
            .eq("role", "NGO")
            .single()
            .execute()
        )

        ngo = ngo_result.data

        # Fetch available donations
        donation_result = (
            supabase.table("donations")
            .select("*")
            .gt("remaining_quantity", 0)
            .eq("status", "Available")
            .execute()
        )

        donations = donation_result.data

        # Read NGO preferences
        preferred_categories = ngo.get("dietary_preferences", [])
        ngo_location = ngo.get("location", "")

        if isinstance(preferred_categories, str):
            preferred_categories = [preferred_categories]

        matched_donations = []

        for donation in donations:
            category = donation.get("food_category")
            food_location = donation.get("pickup_location", "")

            # Match dietary preferences
            category_match = (
                not preferred_categories
                or category in preferred_categories
            )

            # Basic location matching
            location_match = (
                not ngo_location
                or ngo_location.lower() in food_location.lower()
                or food_location.lower() in ngo_location.lower()
            )

            if category_match and location_match:
                matched_donations.append(donation)

        return jsonify({
            "success": True,
            "total_matches": len(matched_donations),
            "donations": matched_donations
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 2. Filter donations by food category
@matching_bp.route("/api/matching/category", methods=["GET"])
def filter_by_category():
    category = request.args.get("category")

    valid_categories = [
        "Vegetarian",
        "Non-Vegetarian",
        "Vegan"
    ]

    if category not in valid_categories:
        return jsonify({
            "success": False,
            "message": "Provide a valid food category"
        }), 400

    try:
        supabase = get_supabase()

        result = (
            supabase.table("donations")
            .select("*")
            .eq("food_category", category)
            .eq("status", "Available")
            .gt("remaining_quantity", 0)
            .execute()
        )

        return jsonify({
            "success": True,
            "category": category,
            "donations": result.data
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# 3. Filter donations by minimum available quantity
@matching_bp.route("/api/matching/quantity", methods=["GET"])
def filter_by_quantity():
    try:
        minimum = float(request.args.get("minimum", 1))

        if minimum <= 0:
            raise ValueError()

    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Minimum quantity must be greater than zero"
        }), 400

    try:
        supabase = get_supabase()

        result = (
            supabase.table("donations")
            .select("*")
            .gte("remaining_quantity", minimum)
            .eq("status", "Available")
            .execute()
        )

        return jsonify({
            "success": True,
            "minimum_quantity": minimum,
            "donations": result.data
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500
