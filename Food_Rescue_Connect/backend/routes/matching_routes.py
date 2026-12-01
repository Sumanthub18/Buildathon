import math
from flask import Blueprint, request, jsonify
from config import get_supabase

matching_bp = Blueprint("matching", __name__)

VALID_CATEGORIES = ["Vegetarian", "Non-Vegetarian", "Vegan"]


@matching_bp.route("/api/matching/donations", methods=["GET"])
def find_matching_donations():
    ngo_id = request.args.get("ngo_id")

    if not ngo_id:
        return jsonify({"success": False, "message": "ngo_id is required"}), 400

    try:
        supabase = get_supabase()

        ngo_result = (
            supabase.table("profiles")
            .select("*")
            .eq("id", ngo_id)
            .eq("role", "NGO")
            .single()
            .execute()
        )

        ngo = ngo_result.data

        if not ngo:
            return jsonify({"success": False, "message": "NGO not found"}), 404

        donation_result = (
            supabase.table("donations")
            .select("*")
            .gt("remaining_quantity", 0)
            .eq("status", "Available")
            .execute()
        )

        preferred_categories = ngo.get("dietary_preferences") or []
        ngo_location = (ngo.get("location") or "").strip().lower()

        if isinstance(preferred_categories, str):
            preferred_categories = [preferred_categories]

        preferred_categories = [
            category.strip()
            for category in preferred_categories
            if isinstance(category, str)
        ]

        matched_donations = []

        for donation in donation_result.data or []:
            category = donation.get("food_category")
            food_location = (
                donation.get("pickup_location") or ""
            ).strip().lower()

            category_match = (
                not preferred_categories
                or category in preferred_categories
            )

            location_match = (
                not ngo_location
                or not food_location
                or ngo_location in food_location
                or food_location in ngo_location
            )

            if category_match and location_match:
                matched_donations.append(donation)

        return jsonify({
            "success": True,
            "total_matches": len(matched_donations),
            "donations": matched_donations
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to find matching donations"
        }), 500


@matching_bp.route("/api/matching/category", methods=["GET"])
def filter_by_category():
    category = request.args.get("category")

    if category not in VALID_CATEGORIES:
        return jsonify({
            "success": False,
            "message": "Provide a valid food category"
        }), 400

    try:
        result = (
            get_supabase().table("donations")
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

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to filter donations"
        }), 500


@matching_bp.route("/api/matching/quantity", methods=["GET"])
def filter_by_quantity():
    try:
        minimum = float(request.args.get("minimum", 1))

        if not math.isfinite(minimum) or minimum <= 0:
            raise ValueError()

    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Minimum quantity must be a finite number greater than zero"
        }), 400

    try:
        result = (
            get_supabase().table("donations")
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

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to filter donations"
        }), 500
