from config import get_supabase
import secrets


def assign_delivery(volunteer_id, request_id):
    """Assign an available volunteer to a food delivery."""

    if not volunteer_id or not request_id:
        return {
            "success": False,
            "message": "Volunteer ID and request ID are required"
        }

    try:
        supabase = get_supabase()

        existing = (
            supabase.table("delivery_assignments")
            .select("id")
            .eq("request_id", request_id)
            .execute()
        )

        if existing.data:
            return {
                "success": False,
                "message": "This request already has a delivery assignment"
            }

        volunteer_result = (
            supabase.table("volunteers")
            .select("*")
            .eq("id", volunteer_id)
            .eq("is_available", True)
            .single()
            .execute()
        )

        volunteer = volunteer_result.data

        if not volunteer:
            return {
                "success": False,
                "message": "Volunteer is not available"
            }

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

        supabase.table("volunteers").update({
            "is_available": False
        }).eq("id", volunteer_id).execute()

        return {
            "success": True,
            "message": "Volunteer assigned successfully",
            "assignment": {
                "request_id": request_id,
                "volunteer_id": volunteer_id,
                "status": "Assigned"
            },
            "pickup_otp": pickup_otp,
            "delivery_otp": delivery_otp
        }

    except Exception as e:
        return {
            "success": False,
            "message": "Delivery assignment failed"
        }


def update_delivery_status(request_id, new_status):
    """Update delivery progress without bypassing OTP verification."""

    allowed_statuses = [
        "Assigned",
        "In Transit"
    ]

    if not request_id:
        return {
            "success": False,
            "message": "Request ID is required"
        }

    if new_status not in allowed_statuses:
        return {
            "success": False,
            "message": "Invalid delivery status"
        }

    try:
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

    except Exception:
        return {
            "success": False,
            "message": "Could not update delivery status"
        }


def complete_delivery(request_id):
    """Prevent delivery completion without OTP verification."""

    if not request_id:
        return {
            "success": False,
            "message": "Request ID is required"
        }

    try:
        supabase = get_supabase()

        result = (
            supabase.table("delivery_assignments")
            .select("*")
            .eq("request_id", request_id)
            .single()
            .execute()
        )

        assignment = result.data

        if not assignment:
            return {
                "success": False,
                "message": "Delivery assignment not found"
            }

        if assignment.get("status") != "Delivered":
            return {
                "success": False,
                "message": "Delivery OTP verification is required"
            }

        if assignment.get("delivery_verified") is not True:
            return {
                "success": False,
                "message": "Delivery OTP verification is required"
            }

        supabase.table("volunteers").update({
            "is_available": True
        }).eq("id", assignment["volunteer_id"]).execute()

        return {
            "success": True,
            "message": "Delivery completed successfully"
        }

    except Exception:
        return {
            "success": False,
            "message": "Could not complete delivery"
        }
