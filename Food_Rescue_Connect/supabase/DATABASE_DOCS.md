# Food Rescue Connect — Supabase PostgreSQL Database Documentation

## 1. Overview & Script Execution Order

All SQL setup scripts live in `supabase/sql/` and are designed for **Supabase PostgreSQL**. When you connect your Supabase project, run them in the **Supabase Dashboard → SQL Editor** (or via `psql` / `supabase db query`) in numeric order:

1. [01_extensions_and_types.sql](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/supabase/sql/01_extensions_and_types.sql) — Creates the unexposed `private` schema and the shared `public.set_updated_at()` trigger function.
2. [02_tables_and_relationships.sql](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/supabase/sql/02_tables_and_relationships.sql) — Creates all 9 tables, PKs, FKs, `CHECK` constraints, FK/query indexes, and `updated_at` triggers.
3. [03_rls_policies.sql](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/supabase/sql/03_rls_policies.sql) — Revokes default `PUBLIC`/`anon` table access, grants least-privilege permissions to `authenticated`, defines `private.is_admin()`, enables RLS on all tables, and applies ownership/role policies.
4. [04_seed_test_data.sql](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/supabase/sql/04_seed_test_data.sql) — *(Optional, dev/staging only)* Inserts sample test users, profiles, donations, requests, tasks, notifications, and verifications.
5. [05_crud_tests.sql](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/supabase/sql/05_crud_tests.sql) — Runs `INSERT`, `SELECT`, `UPDATE`, `DELETE`, and RLS checks inside a `ROLLBACK` transaction so no test artifacts remain.
6. [06_storage_buckets.sql](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/supabase/sql/06_storage_buckets.sql) — Configures the private `verification-docs` Supabase Storage bucket with folder-scoped RLS policies (`SELECT`, `INSERT`, `UPDATE`, `DELETE`).

> [!NOTE]
> Per Module 1 scope, this database layer enforces schema integrity, constraints, relationships, timestamps, and Row Level Security only. Donation processing, safety scoring, and claim/matching algorithms remain in the Python backend services.

---

## 2. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    AUTH_USERS ||--|| USERS : "1:1 id"
    USERS ||--o| DONOR_PROFILES : "1:1 user_id"
    USERS ||--o| NGO_PROFILES : "1:1 user_id"
    USERS ||--o| VOLUNTEER_PROFILES : "1:1 user_id"
    USERS ||--o{ NOTIFICATIONS : "1:N user_id"
    USERS ||--o{ ADMIN_VERIFICATIONS : "1:N user_id"
    USERS ||--o{ ADMIN_VERIFICATIONS : "reviews (reviewed_by)"

    DONOR_PROFILES ||--o{ DONATIONS : "1:N donor_id"
    NGO_PROFILES ||--o{ FOOD_REQUESTS : "1:N ngo_id"
    DONATIONS ||--o{ FOOD_REQUESTS : "optional link (donation_id)"

    DONATIONS ||--o{ VOLUNTEER_TASKS : "1:N donation_id"
    FOOD_REQUESTS ||--o{ VOLUNTEER_TASKS : "optional link (food_request_id)"
    VOLUNTEER_PROFILES ||--o{ VOLUNTEER_TASKS : "assigned (volunteer_id)"
```

---

## 3. Coordination with Backend Services

The schemas for `donations`, `food_requests`, and `volunteer_tasks` are aligned with the Flask backend models in:
- [donation_service.py](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/backend/services/donation_service.py)
- [matching_service.py](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/backend/services/matching_service.py)
- [delivery_service.py](file:///c:/Users/ADMIN/OneDrive/文档/Desktop/Buildaton/Food_Rescue_Connect/backend/services/delivery_service.py)

Key alignments:
- `donations` stores `quantity`, `remaining_quantity`, `unit` (`meals`, `portions`, `kg`, `lbs`, `boxes`), `estimated_meals`, `is_perishable`, `properly_sealed`, `temperature_c`, `expires_at`, `safety_approved`, and `status`.
- `food_requests` stores `quantity`, `remaining_needed`, `unit`, `category`, `urgency`, and `status`.
- `volunteer_tasks` stores `pickup_address` and `dropoff_address` directly (alongside FKs to `donations`, `food_requests`, and `volunteer_profiles`) to avoid circular RLS lookups when volunteers read assigned tasks.

---

## 4. Table & Column Reference

### 4.1 `public.users`
Extends Supabase `auth.users` with application role and account status.

| Column | Type | Constraints / Default | Description |
|---|---|---|---|
| `id` | `uuid` | `PRIMARY KEY`, `REFERENCES auth.users(id) ON DELETE CASCADE` | Matches Supabase Auth user UUID (`auth.uid()`) |
| `email` | `text` | `NOT NULL UNIQUE` | User email address |
| `full_name` | `text` | `NOT NULL` | Display / contact name |
| `phone` | `text` | nullable | Contact phone number |
| `role` | `text` | `NOT NULL`, `CHECK (role IN ('donor','ngo','volunteer','admin'))` | Application role |
| `account_status` | `text` | `NOT NULL DEFAULT 'pending'`, `CHECK (... 'pending','active','suspended','rejected')` | Account approval/lifecycle state |
| `avatar_url` | `text` | nullable | Profile avatar URL |
| `created_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Creation timestamp |
| `updated_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Auto-updated via trigger |

### 4.2 `public.donor_profiles`
| Column | Type | Constraints / Default | Description |
|---|---|---|---|
| `id` | `bigint` | `GENERATED ALWAYS AS IDENTITY PRIMARY KEY` | Surrogate primary key |
| `user_id` | `uuid` | `NOT NULL UNIQUE REFERENCES public.users(id) ON DELETE CASCADE` | Owner user ID |
| `full_name` | `text` | `NOT NULL` | Donor contact full name |
| `phone` | `text` | `NOT NULL` | Donor contact phone number |
| `email` | `text` | `NOT NULL` | Donor contact email |
| `organization_name` | `text` | nullable | Optional business or donor organization name |
| `donor_type` | `text` | `NOT NULL DEFAULT 'individual'`, `CHECK (... 'restaurant','grocery','bakery','caterer','event','individual','other')` | Donor category |
| `address` | `text` | `NOT NULL` | Street address for pickups |
| `location` | `text` | `NOT NULL` | Area / neighborhood / geo label |
| `city` | `text` | nullable | City name |
| `postal_code` | `text` | nullable | Postal/ZIP code |
| `latitude` | `numeric(9,6)` | nullable | Geo latitude |
| `longitude` | `numeric(9,6)` | nullable | Geo longitude |
| `operating_hours` | `text` | nullable | Pickup availability window |
| `is_verified` | `boolean` | `NOT NULL DEFAULT false` | Admin verification flag |
| `created_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Creation timestamp |
| `updated_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Auto-updated via trigger |

### 4.3 `public.ngo_profiles`
| Column | Type | Constraints / Default | Description |
|---|---|---|---|
| `id` | `bigint` | `GENERATED ALWAYS AS IDENTITY PRIMARY KEY` | Surrogate primary key |
| `user_id` | `uuid` | `NOT NULL UNIQUE REFERENCES public.users(id) ON DELETE CASCADE` | Owner user ID |
| `organization_name` | `text` | `NOT NULL` | NGO / shelter name |
| `registration_number` | `text` | `NOT NULL UNIQUE` | Official charity/NGO registration ID |
| `contact_person` | `text` | `NOT NULL` | Primary NGO contact person |
| `phone` | `text` | `NOT NULL` | NGO contact phone number |
| `ngo_type` | `text` | `NOT NULL DEFAULT 'shelter'`, `CHECK (... 'shelter','food_bank','community_kitchen','charity','other')` | Organization type |
| `address` | `text` | `NOT NULL` | Drop-off street address |
| `location` | `text` | nullable | Area / neighborhood location |
| `city` | `text` | nullable | City name |
| `postal_code` | `text` | nullable | Postal/ZIP code |
| `latitude` | `numeric(9,6)` | nullable | Geo latitude |
| `longitude` | `numeric(9,6)` | nullable | Geo longitude |
| `dietary_preferences` | `text` | nullable | Specific dietary notes/requirements |
| `food_requirements` | `text` | nullable | Ongoing NGO food requirements |
| `accepted_food_categories` | `text[]` | `NOT NULL DEFAULT ARRAY['Vegetarian','Vegan']`, `CHECK (subset of ('Vegetarian','Non-Vegetarian','Vegan') AND cardinality > 0)` | Accepted dietary food categories |
| `daily_capacity_meals` | `integer` | `CHECK (NULL OR > 0)` | Daily meal handling capacity |
| `cold_storage_available` | `boolean` | `NOT NULL DEFAULT false` | Whether refrigerated storage is available |
| `is_verified` | `boolean` | `NOT NULL DEFAULT false` | Admin verification flag |
| `created_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Creation timestamp |
| `updated_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Auto-updated via trigger |

### 4.4 `public.volunteer_profiles`
| Column | Type | Constraints / Default | Description |
|---|---|---|---|
| `id` | `bigint` | `GENERATED ALWAYS AS IDENTITY PRIMARY KEY` | Surrogate primary key |
| `user_id` | `uuid` | `NOT NULL UNIQUE REFERENCES public.users(id) ON DELETE CASCADE` | Owner user ID |
| `full_name` | `text` | `NOT NULL` | Volunteer full name |
| `phone` | `text` | `NOT NULL` | Volunteer phone number |
| `location` | `text` | `NOT NULL` | Volunteer base location / neighborhood |
| `vehicle_type` | `text` | `NOT NULL DEFAULT 'car'`, `CHECK (... 'bicycle','scooter','car','van','truck','on_foot')` | Transport mode |
| `license_plate` | `text` | nullable | Vehicle plate (if applicable) |
| `service_area` | `text` | nullable | Optional expanded coverage zone |
| `max_capacity_kg` | `numeric(8,2)` | `CHECK (NULL OR > 0)` | Carrying capacity in kg |
| `is_available` | `boolean` | `NOT NULL DEFAULT true` | Current availability status |
| `completed_delivery_count` | `integer` | `NOT NULL DEFAULT 0 CHECK (>= 0)` | Total completed deliveries |
| `is_verified` | `boolean` | `NOT NULL DEFAULT false` | Admin verification flag |
| `created_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Creation timestamp |
| `updated_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Auto-updated via trigger |

### 4.5 `public.donations`
| Column | Type | Constraints / Default | Description |
|---|---|---|---|
| `id` | `bigint` | `GENERATED ALWAYS AS IDENTITY PRIMARY KEY` | Surrogate primary key |
| `donor_id` | `bigint` | `NOT NULL REFERENCES public.donor_profiles(id) ON DELETE CASCADE` | Originating donor profile |
| `food_name` | `text` | `NOT NULL` | Description/title of food |
| `description` | `text` | nullable | Detailed food description |
| `food_category` | `text` | `NOT NULL DEFAULT 'Vegetarian'`, `CHECK (... 'Vegetarian','Non-Vegetarian','Vegan')` | Dietary food category |
| `category` | `text` | `NOT NULL DEFAULT 'prepared'`, `CHECK (... 'prepared','produce','bakery','dairy','packaged','beverages','other')` | Food type category |
| `quantity` | `numeric(10,2)` | `NOT NULL CHECK (quantity > 0)` | Initial total donated amount |
| `claimed_quantity` | `numeric(10,2)` | `NOT NULL DEFAULT 0 CHECK (claimed_quantity >= 0)` | Total claimed quantity |
| `remaining_quantity` | `numeric(10,2)` | `NOT NULL CHECK (remaining_quantity >= 0)` | Remaining quantity (`claimed + remaining = quantity`) |
| `unit` | `text` | `NOT NULL DEFAULT 'meals'`, `CHECK (... 'meals','portions','kg','lbs','boxes')` | Quantity unit |
| `estimated_meals` | `numeric(10,2)` | `CHECK (NULL OR >= 0)` | Normalized meal estimate |
| `prepared_at` | `timestamptz` | nullable | Preparation date and time |
| `storage_conditions` | `text` | nullable | Storage condition details |
| `ingredients` | `text` | nullable | Ingredient list |
| `allergens` | `text` | nullable | Allergen information |
| `pickup_address` | `text` | `NOT NULL` | Pickup location |
| `pickup_availability` | `text` | nullable | Pickup availability window |
| `latitude` | `numeric(9,6)` | nullable | Geo latitude |
| `longitude` | `numeric(9,6)` | nullable | Geo longitude |
| `is_perishable` | `boolean` | `NOT NULL DEFAULT true` | Perishable flag |
| `properly_sealed` | `boolean` | `NOT NULL DEFAULT true` | Packaging integrity flag |
| `temperature_c` | `numeric(5,2)` | nullable | Storage temperature in °C |
| `expires_at` | `timestamptz` | `NOT NULL` | Safe consumption deadline |
| `safety_checklist` | `jsonb` | `NOT NULL DEFAULT '{}'::jsonb` | Structured food safety checklist details |
| `safety_approved` | `boolean` | `NOT NULL DEFAULT false` | Outcome of backend safety assessment |
| `safety_notes` | `text` | nullable | Safety inspection notes |
| `is_reported` | `boolean` | `NOT NULL DEFAULT false` | Flag indicating listing was reported |
| `report_reason` | `text` | nullable | Reason listing was flagged |
| `reported_at` | `timestamptz` | nullable | Timestamp of report |
| `reported_by` | `uuid` | `REFERENCES public.users(id) ON DELETE SET NULL` | User who reported the listing |
| `status` | `text` | `NOT NULL DEFAULT 'available'`, `CHECK (... 'available','partially_matched','matched','picked_up','delivered','expired','cancelled','rejected_safety')` | Donation lifecycle status |
| `created_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Creation timestamp |
| `updated_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Auto-updated via trigger |

### 4.6 `public.food_requests`
| Column | Type | Constraints / Default | Description |
|---|---|---|---|
| `id` | `bigint` | `GENERATED ALWAYS AS IDENTITY PRIMARY KEY` | Surrogate primary key |
| `ngo_id` | `bigint` | `NOT NULL REFERENCES public.ngo_profiles(id) ON DELETE CASCADE` | Requesting NGO profile |
| `donation_id` | `bigint` | `REFERENCES public.donations(id) ON DELETE SET NULL` | Optional linked donation |
| `category` | `text` | `NOT NULL DEFAULT 'any'`, `CHECK (... 'any','prepared','produce','bakery','dairy','packaged','beverages','other')` | Requested category |
| `quantity` | `numeric(10,2)` | `NOT NULL CHECK (quantity > 0)` | Requested amount |
| `remaining_needed` | `numeric(10,2)` | `NOT NULL CHECK (remaining_needed >= 0 AND remaining_needed <= quantity)` | Unfulfilled amount remaining |
| `unit` | `text` | `NOT NULL DEFAULT 'meals'`, `CHECK (... 'meals','portions','kg','lbs','boxes')` | Quantity unit |
| `dropoff_address` | `text` | `NOT NULL` | Delivery destination |
| `urgency` | `text` | `NOT NULL DEFAULT 'normal'`, `CHECK (... 'low','normal','high','critical')` | Priority level |
| `needed_by` | `timestamptz` | nullable | Target fulfillment time |
| `notes` | `text` | nullable | Additional instructions |
| `status` | `text` | `NOT NULL DEFAULT 'open'`, `CHECK (... 'open','pending','accepted','rejected','partially_fulfilled','fulfilled','cancelled')` | Request lifecycle status (partial claims capped by trigger) |
| `created_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Creation timestamp |
| `updated_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Auto-updated via trigger |

### 4.7 `public.volunteer_tasks`
| Column | Type | Constraints / Default | Description |
|---|---|---|---|
| `id` | `bigint` | `GENERATED ALWAYS AS IDENTITY PRIMARY KEY` | Surrogate primary key |
| `donation_id` | `bigint` | `NOT NULL REFERENCES public.donations(id) ON DELETE CASCADE` | Donation to pick up |
| `food_request_id` | `bigint` | `REFERENCES public.food_requests(id) ON DELETE SET NULL` | Optional matched request |
| `volunteer_id` | `bigint` | `REFERENCES public.volunteer_profiles(id) ON DELETE SET NULL` | Assigned volunteer |
| `pickup_address` | `text` | `NOT NULL` | Snapshot of pickup address |
| `dropoff_address` | `text` | `NOT NULL` | Snapshot of drop-off address |
| `status` | `text` | `NOT NULL DEFAULT 'pending'`, `CHECK (... 'pending','assigned','picked_up','in_transit','delivered','cancelled')` | Delivery task status |
| `pickup_verification_status` | `text` | `NOT NULL DEFAULT 'pending'`, `CHECK (... 'pending','verified','failed')` | Pickup verification status |
| `delivery_verification_status` | `text` | `NOT NULL DEFAULT 'pending'`, `CHECK (... 'pending','verified','failed')` | Delivery verification status |
| `assigned_at` | `timestamptz` | nullable | Assignment timestamp |
| `picked_up_at` | `timestamptz` | nullable | Pickup timestamp |
| `delivered_at` | `timestamptz` | nullable | Delivery completion timestamp |
| `notes` | `text` | nullable | Courier instructions |
| `created_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Creation timestamp |
| `updated_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Auto-updated via trigger |

### 4.8 `public.notifications`
| Column | Type | Constraints / Default | Description |
|---|---|---|---|
| `id` | `bigint` | `GENERATED ALWAYS AS IDENTITY PRIMARY KEY` | Surrogate primary key |
| `user_id` | `uuid` | `NOT NULL REFERENCES public.users(id) ON DELETE CASCADE` | Recipient user ID |
| `title` | `text` | `NOT NULL` | Short notification title |
| `message` | `text` | `NOT NULL` | Notification body |
| `notification_type` | `text` | `NOT NULL DEFAULT 'system'`, `CHECK (... 'system','donation','request','task','verification','report')` | Event category |
| `related_donation_id` | `bigint` | `REFERENCES public.donations(id) ON DELETE SET NULL` | Related donation ID (if applicable) |
| `related_request_id` | `bigint` | `REFERENCES public.food_requests(id) ON DELETE SET NULL` | Related food request ID (if applicable) |
| `related_task_id` | `bigint` | `REFERENCES public.volunteer_tasks(id) ON DELETE SET NULL` | Related volunteer task ID (if applicable) |
| `related_entity_type` | `text` | nullable | Optional generic referenced table name |
| `related_entity_id` | `bigint` | nullable | Optional generic referenced row ID |
| `is_read` | `boolean` | `NOT NULL DEFAULT false` | Read/unread flag |
| `read_at` | `timestamptz` | nullable | Read timestamp |
| `created_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Creation timestamp |

### 4.9 `public.admin_verifications`
| Column | Type | Constraints / Default | Description |
|---|---|---|---|
| `id` | `bigint` | `GENERATED ALWAYS AS IDENTITY PRIMARY KEY` | Surrogate primary key |
| `user_id` | `uuid` | `NOT NULL REFERENCES public.users(id) ON DELETE CASCADE` | Applicant user |
| `reviewed_by` | `uuid` | `REFERENCES public.users(id) ON DELETE SET NULL` | Reviewing admin user |
| `entity_type` | `text` | `NOT NULL CHECK (... 'donor_profile','ngo_profile','volunteer_profile')` | Profile type under review |
| `document_url` | `text` | nullable | Verification document link |
| `status` | `text` | `NOT NULL DEFAULT 'pending'`, `CHECK (... 'pending','verified','approved','rejected','suspended','resubmission_requested')` | Review outcome |
| `review_notes` | `text` | nullable | Admin reviewer notes |
| `reviewed_at` | `timestamptz` | nullable | Review timestamp |
| `created_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Creation timestamp |
| `updated_at` | `timestamptz` | `NOT NULL DEFAULT now()` | Auto-updated via trigger |

---

## 5. Row Level Security (RLS) Summary

- **Anonymous (`anon`) access**: Revoked across all tables in `public` so PII (`email`, `phone`, `address`) is never exposed unauthenticated.
- **Role / Admin checks**: Implemented via `private.is_admin()` (`SECURITY DEFINER`, `SET search_path = ''`, explicit `(SELECT auth.uid())` check) inside the unexposed `private` schema — never via client-editable `user_metadata`.
- **Performance**: All `auth.uid()` and `private.is_admin()` calls inside policies are wrapped in `(SELECT ...)` subqueries, and every FK / RLS filter column is indexed.
- **Privilege escalation protection**: Users cannot self-assign `role = 'admin'`, modify their own `account_status`, or flip `is_verified = true` on their own profile.
- **Data access matrix**:
  - `users`: Users can read/update only their own row; only admins can delete or change roles/status.
  - `donor_profiles` & `ngo_profiles`: Users manage their own profiles; verified profiles are readable by authenticated users.
  - `volunteer_profiles`: Private to the owner and admins.
  - `donations` & `food_requests`: Active listings (`available` / `open` / partial) are readable by authenticated users; full CRUD is restricted to the owning donor/NGO or admins.
  - `volunteer_tasks`: Readable by the assigned volunteer, originating donor, target NGO, or admins; volunteers can update their assigned tasks; inserts/deletes are admin/backend-service controlled.
  - `notifications`: Private to the recipient user (`SELECT`, `UPDATE` read status, `DELETE`); creation restricted to admins/backend service role.
  - `admin_verifications`: Users can submit (`pending`) and view their own requests; only admins can review (`UPDATE`) or `DELETE`.
