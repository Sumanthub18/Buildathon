
from config import get_supabase


def get_matching_donations(ngo_id):
    """Find food donations matching an NGO's preferences."""

    supabase = get_supabase()

    # Get NGO profile
    ngo_result = (
        supabase.table("profiles")
        .select("*")
        .eq("id", ngo_id)
        .eq("role", "NGO")
        .single()
        .execute()
    )

    ngo = ngo_result.data

    preferred_categories = ngo.get("dietary_preferences", [])
    ngo_location = ngo.get("location", "")

    if isinstance(preferred_categories, str):
        preferred_categories = [preferred_categories]

    # Get available donations
    donation_result = (
        supabase.table("donations")
        .select("*")
        .eq("status", "Available")
        .gt("remaining_quantity", 0)
        .execute()
    )

    matches = []

    for donation in donation_result.data:
        category = donation.get("food_category")
        food_location = donation.get("pickup_location", "")

        category_match = (
            not preferred_categories
            or category in preferred_categories
        )

        location_match = (
            not ngo_location
            or ngo_location.lower() in food_location.lower()
            or food_location.lower() in ngo_location.lower()
        )

        if category_match and location_match:
            matches.append(donation)

    return matches


def filter_donations_by_category(category):
    """Filter available donations by food category."""

    supabase = get_supabase()

    result = (
        supabase.table("donations")
        .select("*")
        .eq("food_category", category)
        .eq("status", "Available")
        .gt("remaining_quantity", 0)
        .execute()
    )

    return result.data


def filter_donations_by_quantity(minimum_quantity):
    """Find donations with sufficient remaining quantity."""

    supabase = get_supabase()

    result = (
        supabase.table("donations")
        .select("*")
        .eq("status", "Available")
        .gte("remaining_quantity", minimum_quantity)
        .execute()
    )

    return result.data
