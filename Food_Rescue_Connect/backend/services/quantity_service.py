import math
from config import get_supabase


def get_remaining_quantity(donation_id):
    """Get the remaining food quantity for a donation."""
    supabase = get_supabase()

    result = (
        supabase.table("donations")
        .select("total_quantity, claimed_quantity, remaining_quantity")
        .eq("id", donation_id)
        .single()
        .execute()
    )

    if not result.data:
        return 0

    return result.data.get("remaining_quantity", 0)


def claim_food(donation_id, requested_quantity, ngo_id):
    """Create an NGO request after checking available donation quantity."""

    try:
        requested_quantity = float(requested_quantity)

        if not math.isfinite(requested_quantity) or requested_quantity <= 0:
            return {
                "success": False,
                "message": "Requested quantity must be greater than zero"
            }

        if not donation_id or not ngo_id:
            return {
                "success": False,
                "message": "Donation ID and NGO ID are required"
            }

        supabase = get_supabase()

        result = (
            supabase.table("donations")
            .select("*")
            .eq("id", donation_id)
            .single()
            .execute()
        )

        donation = result.data

        if not donation:
            return {
                "success": False,
                "message": "Donation not found"
            }

        remaining = float(donation.get("remaining_quantity", 0))

        if not math.isfinite(remaining) or remaining <= 0:
            return {
                "success": False,
                "message": "Donation is no longer available"
            }

        if donation.get("status") != "Available":
            return {
                "success": False,
                "message": "Donation is no longer available"
            }

        if requested_quantity > remaining:
            return {
                "success": False,
                "message": f"Only {remaining} units are available"
            }

        request_result = (
            supabase.table("food_requests")
            .insert({
                "donation_id": donation_id,
                "ngo_id": ngo_id,
                "requested_quantity": requested_quantity,
                "status": "Pending"
            })
            .execute()
        )

        if not request_result.data:
            return {
                "success": False,
                "message": "Food request could not be created"
            }

        return {
            "success": True,
            "message": "Food request created successfully",
            "request": request_result.data[0]
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }

