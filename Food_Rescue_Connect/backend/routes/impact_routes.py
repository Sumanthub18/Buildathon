from flask import Blueprint, jsonify
from config import get_supabase

impact_bp = Blueprint("impact", __name__)


@impact_bp.route("/api/impact", methods=["GET"])
def get_impact_statistics():
    try:
        supabase = get_supabase()

        donations_result = (
            supabase.table("donations")
            .select("id, total_quantity, remaining_quantity, quantity_unit, status")
            .execute()
        )

        requests_result = (
            supabase.table("food_requests")
            .select("id, status")
            .execute()
        )

        donations = donations_result.data or []
        requests = requests_result.data or []

        donated_by_unit = {}
        remaining_by_unit = {}

        for donation in donations:
            unit = donation.get("quantity_unit") or "Unspecified"

            donated_by_unit[unit] = (
                donated_by_unit.get(unit, 0)
                + float(donation.get("total_quantity") or 0)
            )

            remaining_by_unit[unit] = (
                remaining_by_unit.get(unit, 0)
                + float(donation.get("remaining_quantity") or 0)
            )

        return jsonify({
            "success": True,
            "impact": {
                "total_donations": len(donations),
                "available_donations": sum(
                    1 for d in donations if d.get("status") == "Available"
                ),
                "total_food_donated_by_unit": donated_by_unit,
                "food_remaining_by_unit": remaining_by_unit,
                "total_requests": len(requests),
                "accepted_requests": sum(
                    1 for r in requests if r.get("status") == "Accepted"
                )
            }
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to retrieve impact statistics"
        }), 500
