-- =============================================================================
-- Script 02: Tables, Constraints, Relationships, Indexes, and Triggers
-- Purpose:
--   Create core user, profile, coordination (donations & food_requests),
--   volunteer_tasks, notifications, and admin_verifications tables with
--   strict PKs, FKs, CHECK constraints, FK/RLS indexes, and updated_at triggers.
--   (No donation processing or claim business logic is implemented here.)
-- =============================================================================

-- 1. Core Users (1:1 extension of Supabase auth.users)
CREATE TABLE IF NOT EXISTS public.users (
  id uuid PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  email text NOT NULL UNIQUE,
  full_name text NOT NULL,
  phone text,
  role text NOT NULL CHECK (role IN ('donor', 'ngo', 'volunteer', 'admin')),
  account_status text NOT NULL DEFAULT 'pending'
    CHECK (account_status IN ('pending', 'active', 'suspended', 'rejected')),
  avatar_url text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

-- 2. Donor Profiles (1:1 with public.users)
CREATE TABLE IF NOT EXISTS public.donor_profiles (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id uuid NOT NULL UNIQUE REFERENCES public.users(id) ON DELETE CASCADE,
  full_name text NOT NULL,
  phone text NOT NULL,
  email text NOT NULL,
  organization_name text,
  donor_type text NOT NULL DEFAULT 'individual'
    CHECK (donor_type IN ('restaurant', 'grocery', 'bakery', 'caterer', 'event', 'individual', 'other')),
  address text NOT NULL,
  location text NOT NULL,
  city text,
  postal_code text,
  latitude numeric(9, 6),
  longitude numeric(9, 6),
  operating_hours text,
  is_verified boolean NOT NULL DEFAULT false,
  verification_status text NOT NULL DEFAULT 'pending'
    CHECK (verification_status IN ('pending', 'verified', 'rejected', 'suspended')),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

-- 3. NGO / Recipient Profiles (1:1 with public.users)
CREATE TABLE IF NOT EXISTS public.ngo_profiles (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id uuid NOT NULL UNIQUE REFERENCES public.users(id) ON DELETE CASCADE,
  organization_name text NOT NULL,
  registration_number text NOT NULL UNIQUE,
  contact_person text NOT NULL,
  phone text NOT NULL,
  ngo_type text NOT NULL DEFAULT 'shelter'
    CHECK (ngo_type IN ('shelter', 'food_bank', 'community_kitchen', 'charity', 'other')),
  address text NOT NULL,
  location text,
  city text,
  postal_code text,
  latitude numeric(9, 6),
  longitude numeric(9, 6),
  dietary_preferences text,
  food_requirements text,
  accepted_food_categories text[] NOT NULL DEFAULT ARRAY['Vegetarian', 'Vegan']
    CHECK (
      accepted_food_categories <@ ARRAY['Vegetarian', 'Non-Vegetarian', 'Vegan']::text[]
      AND cardinality(accepted_food_categories) > 0
    ),
  daily_capacity_meals integer CHECK (daily_capacity_meals IS NULL OR daily_capacity_meals > 0),
  cold_storage_available boolean NOT NULL DEFAULT false,
  is_verified boolean NOT NULL DEFAULT false,
  verification_status text NOT NULL DEFAULT 'pending'
    CHECK (verification_status IN ('pending', 'verified', 'rejected', 'suspended')),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

-- 4. Volunteer Profiles (1:1 with public.users)
CREATE TABLE IF NOT EXISTS public.volunteer_profiles (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id uuid NOT NULL UNIQUE REFERENCES public.users(id) ON DELETE CASCADE,
  full_name text NOT NULL,
  phone text NOT NULL,
  location text NOT NULL,
  vehicle_type text NOT NULL DEFAULT 'car'
    CHECK (vehicle_type IN ('bicycle', 'scooter', 'car', 'van', 'truck', 'on_foot')),
  license_plate text,
  service_area text,
  max_capacity_kg numeric(8, 2) CHECK (max_capacity_kg IS NULL OR max_capacity_kg > 0),
  is_available boolean NOT NULL DEFAULT true,
  completed_delivery_count integer NOT NULL DEFAULT 0 CHECK (completed_delivery_count >= 0),
  is_verified boolean NOT NULL DEFAULT false,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

-- 5. Donations (Coordinated with main backend developer)
CREATE TABLE IF NOT EXISTS public.donations (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  donor_id bigint NOT NULL REFERENCES public.donor_profiles(id) ON DELETE CASCADE,
  food_name text NOT NULL,
  description text,
  food_category text NOT NULL DEFAULT 'Vegetarian'
    CHECK (food_category IN ('Vegetarian', 'Non-Vegetarian', 'Vegan')),
  category text NOT NULL DEFAULT 'prepared'
    CHECK (category IN ('prepared', 'produce', 'bakery', 'dairy', 'packaged', 'beverages', 'other')),
  quantity numeric(10, 2) NOT NULL CHECK (quantity > 0),
  claimed_quantity numeric(10, 2) NOT NULL DEFAULT 0 CHECK (claimed_quantity >= 0),
  remaining_quantity numeric(10, 2) NOT NULL CHECK (remaining_quantity >= 0),
  unit text NOT NULL DEFAULT 'meals'
    CHECK (unit IN ('meals', 'portions', 'kg', 'lbs', 'boxes')),
  estimated_meals numeric(10, 2) CHECK (estimated_meals IS NULL OR estimated_meals >= 0),
  prepared_at timestamptz,
  storage_conditions text,
  ingredients text,
  allergens text,
  pickup_address text NOT NULL,
  pickup_availability text,
  latitude numeric(9, 6),
  longitude numeric(9, 6),
  is_perishable boolean NOT NULL DEFAULT true,
  properly_sealed boolean NOT NULL DEFAULT true,
  temperature_c numeric(5, 2),
  expires_at timestamptz NOT NULL,
  safety_checklist jsonb NOT NULL DEFAULT '{}'::jsonb,
  safety_approved boolean NOT NULL DEFAULT false,
  safety_notes text,
  is_reported boolean NOT NULL DEFAULT false,
  report_reason text,
  reported_at timestamptz,
  reported_by uuid REFERENCES public.users(id) ON DELETE SET NULL,
  status text NOT NULL DEFAULT 'available'
    CHECK (status IN ('available', 'partially_matched', 'matched', 'picked_up', 'delivered', 'expired', 'cancelled', 'rejected_safety')),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT chk_donations_quantity_consistency
    CHECK (claimed_quantity + remaining_quantity = quantity)
);

-- 6. Food Requests / Claims (Supports multiple NGOs requesting portions of the same donation)
CREATE TABLE IF NOT EXISTS public.food_requests (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  ngo_id bigint NOT NULL REFERENCES public.ngo_profiles(id) ON DELETE CASCADE,
  donation_id bigint REFERENCES public.donations(id) ON DELETE SET NULL,
  category text NOT NULL DEFAULT 'any'
    CHECK (category IN ('any', 'prepared', 'produce', 'bakery', 'dairy', 'packaged', 'beverages', 'other')),
  quantity numeric(10, 2) NOT NULL CHECK (quantity > 0),
  remaining_needed numeric(10, 2) NOT NULL CHECK (remaining_needed >= 0 AND remaining_needed <= quantity),
  unit text NOT NULL DEFAULT 'meals'
    CHECK (unit IN ('meals', 'portions', 'kg', 'lbs', 'boxes')),
  dropoff_address text NOT NULL,
  urgency text NOT NULL DEFAULT 'normal'
    CHECK (urgency IN ('low', 'normal', 'high', 'critical')),
  needed_by timestamptz,
  notes text,
  status text NOT NULL DEFAULT 'open'
    CHECK (status IN ('open', 'pending', 'accepted', 'rejected', 'partially_fulfilled', 'fulfilled', 'cancelled')),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

-- 7. Volunteer Tasks (Coordinated with backend DeliveryService)
CREATE TABLE IF NOT EXISTS public.volunteer_tasks (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  donation_id bigint NOT NULL REFERENCES public.donations(id) ON DELETE CASCADE,
  food_request_id bigint REFERENCES public.food_requests(id) ON DELETE SET NULL,
  volunteer_id bigint REFERENCES public.volunteer_profiles(id) ON DELETE SET NULL,
  pickup_address text NOT NULL,
  dropoff_address text NOT NULL,
  status text NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending', 'assigned', 'picked_up', 'in_transit', 'delivered', 'cancelled')),
  pickup_verification_status text NOT NULL DEFAULT 'pending'
    CHECK (pickup_verification_status IN ('pending', 'verified', 'failed')),
  delivery_verification_status text NOT NULL DEFAULT 'pending'
    CHECK (delivery_verification_status IN ('pending', 'verified', 'failed')),
  assigned_at timestamptz,
  picked_up_at timestamptz,
  delivered_at timestamptz,
  notes text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

-- 8. Notifications
CREATE TABLE IF NOT EXISTS public.notifications (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id uuid NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
  title text NOT NULL,
  message text NOT NULL,
  notification_type text NOT NULL DEFAULT 'system'
    CHECK (notification_type IN ('system', 'donation', 'request', 'task', 'verification', 'report')),
  related_donation_id bigint REFERENCES public.donations(id) ON DELETE SET NULL,
  related_request_id bigint REFERENCES public.food_requests(id) ON DELETE SET NULL,
  related_task_id bigint REFERENCES public.volunteer_tasks(id) ON DELETE SET NULL,
  related_entity_type text,
  related_entity_id bigint,
  is_read boolean NOT NULL DEFAULT false,
  read_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now()
);

-- 9. Admin Verifications
CREATE TABLE IF NOT EXISTS public.admin_verifications (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id uuid NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
  reviewed_by uuid REFERENCES public.users(id) ON DELETE SET NULL,
  entity_type text NOT NULL
    CHECK (entity_type IN ('donor_profile', 'ngo_profile', 'volunteer_profile')),
  document_url text,
  status text NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending', 'verified', 'approved', 'rejected', 'suspended', 'resubmission_requested')),
  review_notes text,
  reviewed_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

-- =============================================================================
-- Indexes (All foreign keys, RLS filter columns, and hot query paths)
-- =============================================================================
CREATE INDEX IF NOT EXISTS idx_users_role ON public.users (role);

CREATE INDEX IF NOT EXISTS idx_donor_profiles_city ON public.donor_profiles (city);
CREATE INDEX IF NOT EXISTS idx_ngo_profiles_city ON public.ngo_profiles (city);
CREATE INDEX IF NOT EXISTS idx_volunteer_profiles_available
  ON public.volunteer_profiles (service_area) WHERE is_available = true;

CREATE INDEX IF NOT EXISTS idx_donations_donor_id ON public.donations (donor_id);
CREATE INDEX IF NOT EXISTS idx_donations_available_expires
  ON public.donations (expires_at) WHERE status = 'available';
CREATE INDEX IF NOT EXISTS idx_donations_category_status
  ON public.donations (category, status);
CREATE INDEX IF NOT EXISTS idx_donations_reported
  ON public.donations (reported_at DESC) WHERE is_reported = true;
CREATE INDEX IF NOT EXISTS idx_donations_reported_by
  ON public.donations (reported_by);

CREATE INDEX IF NOT EXISTS idx_food_requests_ngo_id ON public.food_requests (ngo_id);
CREATE INDEX IF NOT EXISTS idx_food_requests_donation_id ON public.food_requests (donation_id);
CREATE INDEX IF NOT EXISTS idx_food_requests_open_urgency
  ON public.food_requests (urgency, created_at) WHERE status = 'open';

CREATE INDEX IF NOT EXISTS idx_volunteer_tasks_donation_id ON public.volunteer_tasks (donation_id);
CREATE INDEX IF NOT EXISTS idx_volunteer_tasks_food_request_id ON public.volunteer_tasks (food_request_id);
CREATE INDEX IF NOT EXISTS idx_volunteer_tasks_volunteer_id ON public.volunteer_tasks (volunteer_id);
CREATE INDEX IF NOT EXISTS idx_volunteer_tasks_status ON public.volunteer_tasks (status);

CREATE INDEX IF NOT EXISTS idx_notifications_user_created
  ON public.notifications (user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_notifications_user_unread
  ON public.notifications (user_id, created_at DESC) WHERE is_read = false;
CREATE INDEX IF NOT EXISTS idx_notifications_related_donation_id
  ON public.notifications (related_donation_id);
CREATE INDEX IF NOT EXISTS idx_notifications_related_request_id
  ON public.notifications (related_request_id);
CREATE INDEX IF NOT EXISTS idx_notifications_related_task_id
  ON public.notifications (related_task_id);

CREATE INDEX IF NOT EXISTS idx_admin_verifications_user_id ON public.admin_verifications (user_id);
CREATE INDEX IF NOT EXISTS idx_admin_verifications_reviewed_by ON public.admin_verifications (reviewed_by);
CREATE INDEX IF NOT EXISTS idx_admin_verifications_pending
  ON public.admin_verifications (created_at) WHERE status = 'pending';

-- =============================================================================
-- Updated-At Triggers
-- =============================================================================
DROP TRIGGER IF EXISTS trg_users_updated_at ON public.users;
CREATE TRIGGER trg_users_updated_at
  BEFORE UPDATE ON public.users
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_donor_profiles_updated_at ON public.donor_profiles;
CREATE TRIGGER trg_donor_profiles_updated_at
  BEFORE UPDATE ON public.donor_profiles
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_ngo_profiles_updated_at ON public.ngo_profiles;
CREATE TRIGGER trg_ngo_profiles_updated_at
  BEFORE UPDATE ON public.ngo_profiles
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_volunteer_profiles_updated_at ON public.volunteer_profiles;
CREATE TRIGGER trg_volunteer_profiles_updated_at
  BEFORE UPDATE ON public.volunteer_profiles
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_donations_updated_at ON public.donations;
CREATE TRIGGER trg_donations_updated_at
  BEFORE UPDATE ON public.donations
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_food_requests_updated_at ON public.food_requests;
CREATE TRIGGER trg_food_requests_updated_at
  BEFORE UPDATE ON public.food_requests
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_volunteer_tasks_updated_at ON public.volunteer_tasks;
CREATE TRIGGER trg_volunteer_tasks_updated_at
  BEFORE UPDATE ON public.volunteer_tasks
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_admin_verifications_updated_at ON public.admin_verifications;
CREATE TRIGGER trg_admin_verifications_updated_at
  BEFORE UPDATE ON public.admin_verifications
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

-- =============================================================================
-- Partial-Claim Integrity Guard (Prevent accepted claims > available quantity)
-- =============================================================================
CREATE OR REPLACE FUNCTION public.enforce_accepted_claims_within_donation_qty()
RETURNS trigger
LANGUAGE plpgsql
SECURITY INVOKER
SET search_path = ''
AS $$
DECLARE
  v_total_qty numeric(10, 2);
  v_other_claimed numeric(10, 2);
BEGIN
  IF NEW.donation_id IS NULL OR NEW.status NOT IN ('accepted', 'partially_fulfilled', 'fulfilled') THEN
    RETURN NEW;
  END IF;

  SELECT d.quantity INTO v_total_qty
  FROM public.donations d
  WHERE d.id = NEW.donation_id
  FOR UPDATE;

  IF v_total_qty IS NULL THEN
    RAISE EXCEPTION 'Referenced donation % does not exist.', NEW.donation_id;
  END IF;

  SELECT COALESCE(SUM(fr.quantity), 0) INTO v_other_claimed
  FROM public.food_requests fr
  WHERE fr.donation_id = NEW.donation_id
    AND fr.status IN ('accepted', 'partially_fulfilled', 'fulfilled')
    AND (NEW.id IS NULL OR fr.id <> NEW.id);

  IF (v_other_claimed + NEW.quantity) > v_total_qty THEN
    RAISE EXCEPTION 'Accepted claims (% + %) exceed donation total quantity (%).',
      v_other_claimed, NEW.quantity, v_total_qty;
  END IF;

  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_food_requests_claim_cap ON public.food_requests;
CREATE TRIGGER trg_food_requests_claim_cap
  BEFORE INSERT OR UPDATE OF donation_id, quantity, status ON public.food_requests
  FOR EACH ROW EXECUTE FUNCTION public.enforce_accepted_claims_within_donation_qty();
