
from config import get_supabase
import secrets


def assign_delivery(volunteer_id, request_id):
    """Assign an available volunteer to a food delivery."""

    supabase = get_supabase()

    # Check volunteer availability
    volunteer_result = (
        supabase.table("volunteers")
        .select("*")
        .eq("id", volunteer_id)
        .eq("is_available", True)
        .single()
        .execute()
    )

    if not volunteer_result.data:
        return {
            "success": False,
            "message": "Volunteer is not available"
        }

    # Generate verification OTPs
    pickup_otp = str(secrets.randbelow(900000) + 100000)
    delivery_otp = str(secrets.randbelow(900000) + 100000)

    assignment_data = {
        "volunteer_id": volunteer_id,
        "request_id": request_id,
        "status": "Assigned",
        "pickup_otp": pickup_otp,
        "delivery_otp": delivery_otp,
        "delivery_verified": False
    }

    result = (
        supabase.table("delivery_assignments")
        .insert(assignment_data)
        .execute()
    )

    if not result.data:
        return {
            "success": False,
            "message": "Could not create delivery assignment"
        }

    # Mark volunteer unavailable
    supabase.table("volunteers").update({
        "is_available": False
    }).eq("id", volunteer_id).execute()

    return {
        "success": True,
        "message": "Volunteer assigned successfully",
        "assignment": result.data[0],
        "pickup_otp": pickup_otp,
        "delivery_otp": delivery_otp
    }


def update_delivery_status(request_id, new_status):
    """Update delivery progress."""

    allowed_statuses = [
        "Assigned",
        "Picked Up",
        "In Transit",
        "Delivered"
    ]

    if new_status not in allowed_statuses:
        return {
            "success": False,
            "message": "Invalid delivery status"
        }

    supabase = get_supabase()

    result = (
        supabase.table("delivery_assignments")
        .update({"status": new_status})
        .eq("request_id", request_id)
        .execute()
    )

    if not result.data:
        return {
            "success": False,
            "message": "Delivery assignment not found"
        }

    return {
        "success": True,
        "message": "Delivery status updated",
        "assignment": result.data[0]
    }


def complete_delivery(request_id):
    """Mark a verified delivery as completed."""

    supabase = get_supabase()

    result = (
        supabase.table("delivery_assignments")
        .update({
            "status": "Delivered",
            "delivery_verified": True
        })
        .eq("request_id", request_id)
        .execute()
    )

    if not result.data:
        return {
            "success": False,
            "message": "Delivery assignment not found"
        }

    assignment = result.data[0]

    # Make volunteer available again
    supabase.table("volunteers").update({
        "is_available": True
    }).eq("id", assignment["volunteer_id"]).execute()

    return {
        "success": True,
        "message": "Delivery completed successfully"
    }
