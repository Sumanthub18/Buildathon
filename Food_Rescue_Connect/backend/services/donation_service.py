
from config import get_supabase


def create_donation(donation_data):
    """Create a new food donation."""

    supabase = get_supabase()

    result = (
        supabase.table("donations")
        .insert(donation_data)
        .execute()
    )

    return result.data[0] if result.data else None


def get_all_donations():
    """Get all available food donations."""

    supabase = get_supabase()

    result = (
        supabase.table("donations")
        .select("*")
        .eq("status", "Available")
        .gt("remaining_quantity", 0)
        .execute()
    )

    return result.data


def get_donation_by_id(donation_id):
    """Get a donation using its ID."""

    supabase = get_supabase()

    result = (
        supabase.table("donations")
        .select("*")
        .eq("id", donation_id)
        .single()
        .execute()
    )

    return result.data


def update_donation(donation_id, update_data):
    """Update donation details."""

    supabase = get_supabase()

    result = (
        supabase.table("donations")
        .update(update_data)
        .eq("id", donation_id)
        .execute()
    )

    return result.data[0] if result.data else None


def cancel_donation(donation_id):
    """Cancel a food donation."""

    supabase = get_supabase()

    result = (
        supabase.table("donations")
        .update({"status": "Cancelled"})
        .eq("id", donation_id)
        .execute()
    )

    return result.data[0] if result.data else None
