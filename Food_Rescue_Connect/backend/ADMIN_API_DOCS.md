# Food Rescue Connect — Admin Verification API Documentation

## 1. Authentication & Authorization

All endpoints under `/api/admin/*` are protected by `@require_auth(roles=["admin"])` in [auth_middleware.py](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/backend/utils/auth_middleware.py):
- **Authentication**: Requires a valid Supabase Auth JWT (`Authorization: Bearer <access_token>`) or active Flask session established via `POST /api/auth/login`. Missing/invalid tokens return `401 Unauthorized`.
- **Authorization**: Authoritative role (`role = 'admin'`) and `account_status` (`<> 'suspended'`) are loaded from `public.users` in Supabase PostgreSQL. Non-admin users (`donor`, `ngo`, `volunteer`) receive `403 Forbidden`.
- **Database Enforcement**: All queries run via a user-scoped Supabase client (`get_user_client`), enforcing PostgreSQL Row Level Security (`private.is_admin()`).

---

## 2. Verification & Account Statuses

| Verification Status | `public.users.account_status` | Profile `is_verified` | Profile `verification_status` | Notes |
|---|---|---|---|---|
| `pending` | `pending` | `false` | `pending` | Default state awaiting review |
| `verified` *(alias: `approved`)* | `active` | `true` | `verified` | Account verified and active |
| `rejected` | `rejected` | `false` | `rejected` | Requires `reason` |
| `suspended` | `suspended` | `false` | `suspended` | Requires `reason`; blocks login/API access |

Every moderation action stores:
- `review_notes` (verification/moderation reason)
- `reviewed_by` (admin `users.id`)
- `reviewed_at` (UTC ISO-8601 timestamp)
- `created_at` & `updated_at` in `public.admin_verifications`

---

## 3. REST API Endpoints

### `GET /api/admin/users`
List all registered users.
- **Query Params**: `role` (`donor`, `ngo`, `volunteer`, `admin`), `status` (`pending`, `active`, `rejected`, `suspended`)
- **Response (`200`)**: `{ "users": [...], "count": N }`

### `GET /api/admin/profiles`
View donor and NGO profiles for review.
- **Query Params**: `type` (`donor` or `ngo`; omit for both), `status` (`pending`, `verified`, `rejected`, `suspended`)
- **Response (`200`)**: `{ "donor_profiles": [...], "ngo_profiles": [...] }`

### `GET /api/admin/verifications/pending`
View all pending verification requests in `public.admin_verifications`.
- **Response (`200`)**: `{ "pending_verifications": [...], "count": N }`

### `GET /api/admin/verifications/history`
View verification and moderation audit history.
- **Query Params**: `user_id` (UUID), `status` (`pending`, `verified`, `rejected`, `suspended`)
- **Response (`200`)**: `{ "verifications": [...], "count": N }`

### `PATCH /api/admin/verifications/<user_id>/status`
Update verification status directly.
- **Body**:
  ```json
  {
    "status": "verified",
    "reason": "Documents checked",
    "verification_id": 1
  }
  ```
- **Response (`200`)**: `{ "user": {...}, "profile": {...}, "verification": {...} }`

### `POST /api/admin/accounts/<user_id>/approve`
Verify and activate a donor or NGO account.
- **Body (optional)**: `{ "reason": "Permit verified." }`

### `POST /api/admin/accounts/<user_id>/reject`
Reject a donor or NGO account.
- **Body (required)**: `{ "reason": "Expired registration certificate." }`

### `POST /api/admin/accounts/<user_id>/suspend`
Suspend a user account (admins cannot suspend themselves).
- **Body (required)**: `{ "reason": "Policy violation." }`

### `POST /api/admin/accounts/<user_id>/reactivate`
Reactivate a suspended or rejected account.
- **Body (optional)**: `{ "reason": "Issue resolved." }`

### `GET /api/admin/reported-listings`
View food listings flagged with `is_reported = true` in `public.donations` (read-only moderation view; no donation or request processing).
- **Response (`200`)**: `{ "reported_listings": [...], "count": N }`
