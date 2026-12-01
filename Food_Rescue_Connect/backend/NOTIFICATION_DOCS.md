# Food Rescue Connect — Notification Management Documentation

## 1. Database Table (`public.notifications`)

Defined in [02_tables_and_relationships.sql](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/supabase/sql/02_tables_and_relationships.sql) and secured via RLS in [03_rls_policies.sql](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/supabase/sql/03_rls_policies.sql):

- **Columns**: `id`, `user_id` (`REFERENCES public.users(id)`), `title`, `message`, `notification_type` (`system`, `donation`, `request`, `task`, `verification`, `report`), `related_donation_id`, `related_request_id`, `related_task_id`, `related_entity_type`, `related_entity_id`, `is_read`, `read_at`, `created_at`.
- **RLS Access Control**:
  - `SELECT`: Recipients view only their own notifications (`(SELECT auth.uid()) = user_id`); active admins can audit all.
  - `INSERT`: Restricted to active admins / backend `service_role` (`notifications_insert_admin_only`).
  - `UPDATE`: Only the recipient can mark their notifications as read.
  - `DELETE`: Recipients can delete their own notifications; admins can delete any.

---

## 2. Flask REST APIs (`/api/notifications`)

Implemented in [notification_routes.py](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/backend/routes/notification_routes.py) and [notification_service.py](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/backend/services/notification_service.py):

| Method & Path | Role Access | Description |
|---|---|---|
| `POST /api/notifications` | `admin` | Create a targeted notification (`user_id`, `title`, `message`, `notification_type`, optional `related_*_id`) |
| `GET /api/notifications` | Authenticated (`donor`, `ngo`, `volunteer`, `admin`) | Fetch caller's notifications (`?unread_only=true`, `?type=...`, `?limit=50`; `?user_id=...` admin-only) |
| `GET /api/notifications/unread-count` | Authenticated | Return `{ "unread_count": N }` for the caller |
| `PATCH /api/notifications/<id>/read` | Recipient only | Mark a single notification as read |
| `PATCH /api/notifications/read-all` | Authenticated | Mark all unread notifications for the caller as read |
| `DELETE /api/notifications/<id>` | Recipient or `admin` | Delete notification (`403` for non-recipient non-admins) |
| `POST /api/notifications/events/request-decision` | `donor`, `admin` | Notify NGO when a request is `accepted` or `rejected` |
| `POST /api/notifications/events/admin-alert` | Authenticated | Notify active admins when a `report` or `verification` request is submitted |

---

## 3. Integration Instructions (Event Triggers)

All 6 event triggers live in `NotificationService` (`app.extensions["notification_service"]`) without duplicating donation or request processing logic:

1. **New suitable donation → NGOs**:
   - Wired in [donation_routes.py](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/backend/routes/donation_routes.py) (`POST /api/donations` when `safety.is_safe` is true), or call:
     ```python
     notif_service.notify_ngos_new_donation(
         food_name=donation["food_name"],
         donation_id=donation["id"],
         dietary_category="Vegan",  # filters verified ngo_profiles
         location=donation["location"],
     )
     ```
2. **New food request → Donor**:
   - Wired in [request_routes.py](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/backend/routes/request_routes.py) (`POST /api/requests` when `donor_user_id` is supplied), or call `notify_donor_food_request(...)`.
3. **Request accepted/rejected → NGO**:
   - Call `POST /api/notifications/events/request-decision` or `notif_service.notify_ngo_request_decision(ngo_user_id, decision, request_id=..., reason=...)`.
4. **Volunteer task assigned → Volunteer**:
   - Wired in [volunteer_routes.py](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/backend/routes/volunteer_routes.py) (`POST /api/volunteers/assign` when `volunteer_user_id` is supplied), or call `notify_volunteer_task_assigned(...)`.
5. **Pickup/delivery status changed → Donor, NGO, Volunteer**:
   - Wired in [tracking_routes.py](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/backend/routes/tracking_routes.py) (`PATCH /api/tracking/<id>/status` when `recipient_user_ids` is supplied), or call `notify_delivery_status_changed(status, recipient_user_ids, ...)`.
6. **Report or verification submitted → Admins**:
   - Call `POST /api/notifications/events/admin-alert` or `notif_service.notify_admins_important_event(event_kind="report"|"verification", summary=...)`.
