# Food Rescue Connect — Consolidated Backend API Documentation

Base URL: `http://localhost:5000/api`

---

## 1. Error Handling & Response Format

Centralized error handlers in [app.py](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/backend/app.py) guarantee JSON responses for every failure:

| HTTP Status | Meaning | Example Payload |
|---|---|---|
| `400` | Validation or malformed request error | `{"error": "Missing required fields: email, password"}` |
| `401` | Missing, invalid, or expired JWT / session | `{"error": "Authentication token required."}` |
| `403` | Role mismatch, suspended account, or RLS restriction | `{"error": "Insufficient permissions for this role."}` |
| `404` | Resource or route not found | `{"error": "Notification '99' not found."}` |
| `405` | HTTP method not allowed on route | `{"error": "The method is not allowed for the requested URL."}` |
| `422` | Food safety check rejected donation | `{"donation": {"status": "rejected_safety", ...}}` |
| `500` | Unexpected server error | `{"error": "Internal server error."}` |
| `503` | Supabase credentials not configured | `{"error": "Supabase credentials are not configured..."}` |

---

## 2. Endpoint Reference

### Health & Integration Readiness
- `GET /api/health` — Returns `{ "status": "ok", "supabase_configured": bool, "modules": [...] }`.

### Authentication (`/api/auth`)
- `POST /api/auth/register` — Register `donor`, `ngo`, or `volunteer` via Supabase Auth (blocks `admin` self-registration; never stores passwords in PostgreSQL).
- `POST /api/auth/login` — Authenticate via Supabase Auth, start Flask cookie session, return JWT + authoritative `public.users` record.
- `POST /api/auth/logout` — Revoke Supabase Auth session and clear Flask session.
- `POST /api/auth/refresh` — Exchange `refresh_token` for a fresh session.
- `GET /api/auth/me` *(alias `/api/auth/session`)* — Return authenticated user (`?include_profile=true` also embeds role profile).

### Profiles (`/api/profiles`)
- `GET /api/profiles/me` — Get base user + extended role profile.
- `POST /api/profiles/me` & `PUT /api/profiles/me` — Upsert role profile (auto-creates `'pending'` `admin_verifications` entry and notifies admins on first creation).
- `GET /api/profiles/donor`, `PUT /api/profiles/donor` — Donor-only (`full_name`, `phone`, `email`, `address`, `location`).
- `GET /api/profiles/ngo`, `PUT /api/profiles/ngo` — NGO-only (`organization_name`, `registration_number`, `contact_person`, `phone`, `address`, `dietary_preferences`, `accepted_food_categories` ∈ `{Vegetarian, Non-Vegetarian, Vegan}`).
- `GET /api/profiles/volunteer`, `PUT /api/profiles/volunteer` — Volunteer-only (`full_name`, `phone`, `location`, `is_available`, read-only `completed_delivery_count`).
- `PATCH /api/profiles/volunteer/availability` — Toggle volunteer `is_available`.
- `GET /api/profiles/volunteer/tasks` — Retrieve volunteer task history (`volunteer_tasks`).
- `POST /api/profiles/verification-request` — Submit/re-submit verification document URL.

### Admin Verification & Moderation (`/api/admin`, role=`admin`)
- `GET /api/admin/users` (`?role=&status=`)
- `GET /api/admin/profiles` (`?type=donor|ngo&status=`)
- `GET /api/admin/verifications/pending`
- `GET /api/admin/verifications/history` (`?user_id=&status=`)
- `PATCH /api/admin/verifications/<user_id>/status` (`pending` | `verified` | `rejected` | `suspended`)
- `POST /api/admin/accounts/<user_id>/approve`
- `POST /api/admin/accounts/<user_id>/reject` *(requires `reason`)*
- `POST /api/admin/accounts/<user_id>/suspend` *(requires `reason`)*
- `POST /api/admin/accounts/<user_id>/reactivate`
- `GET /api/admin/reported-listings` *(read-only view of `is_reported = true` donations)*

### Notifications (`/api/notifications`)
- `POST /api/notifications` *(admin)* — Create notification (`user_id`, `title`, `message`, `notification_type`).
- `GET /api/notifications` — List caller's notifications (`?unread_only=true&type=&limit=50`).
- `GET /api/notifications/unread-count` — Get unread notification count.
- `PATCH /api/notifications/<id>/read` — Mark single notification read (recipient-only).
- `PATCH /api/notifications/read-all` — Mark all caller's notifications read.
- `DELETE /api/notifications/<id>` — Delete notification (recipient or admin).
- `POST /api/notifications/events/request-decision` *(donor/admin)* — Notify NGO of `accepted`/`rejected` decision.
- `POST /api/notifications/events/admin-alert` — Notify active admins of `report` or `verification`.

### Core Rescue Operations (`/api/donations`, `/api/requests`, `/api/matches`, `/api/volunteers`, `/api/tracking`)
- `GET/POST /api/donations`, `GET /api/donations/<id>` *(notifies suitable verified NGOs on safe donation)*
- `GET/POST /api/requests`, `GET /api/requests/<id>` *(notifies donor if `donor_user_id` supplied)*
- `GET /api/matches`, `POST /api/matches/run`, `GET /api/matches/<id>`
- `GET/POST /api/volunteers`, `POST /api/volunteers/assign` *(notifies volunteer if `volunteer_user_id` supplied)*
- `GET /api/tracking`, `GET /api/tracking/<id>`, `PATCH /api/tracking/<id>/status` *(notifies `recipient_user_ids` on status change)*

---

## 3. Sample API Requests

### Register & Login
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "bistro@example.com",
    "password": "StrongPassword123!",
    "full_name": "Maya Lin",
    "phone": "+1-555-0101",
    "role": "donor"
  }'

curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "bistro@example.com",
    "password": "StrongPassword123!"
  }'
```

### Upsert NGO Profile
```bash
curl -X PUT http://localhost:5000/api/profiles/ngo \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "organization_name": "Hope Community Shelter",
    "registration_number": "NGO-SF-2026-089",
    "contact_person": "Carlos Mendez",
    "phone": "+1-555-0102",
    "address": "78 Pine St",
    "dietary_preferences": "Plant-based, nut-free",
    "accepted_food_categories": ["Vegetarian", "Vegan"]
  }'
```

### Admin Approve Account
```bash
curl -X POST http://localhost:5000/api/admin/accounts/<USER_UUID>/approve \
  -H "Authorization: Bearer <ADMIN_ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{ "reason": "Verified registration and permit." }'
```

### Read & Mark Notifications
```bash
curl -H "Authorization: Bearer <ACCESS_TOKEN>" \
  http://localhost:5000/api/notifications/unread-count

curl -X PATCH -H "Authorization: Bearer <ACCESS_TOKEN>" \
  http://localhost:5000/api/notifications/read-all
```
