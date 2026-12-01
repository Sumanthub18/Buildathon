-- =============================================================================
-- Script 03: Row Level Security (RLS) Policies & Least-Privilege Grants
-- Purpose:
--   1. Revoke unsafe default PUBLIC privileges and grant explicit Data API
--      table permissions to `authenticated` (and deny anonymous PII access).
--   2. Create private SECURITY DEFINER role/ownership helpers with explicit
--      (select auth.uid()) checks and empty search_path.
--   3. Enable RLS on every public table and enforce ownership/role isolation.
-- =============================================================================

-- Revoke default public access; grant explicit table access to authenticated role
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM PUBLIC, anon;
GRANT USAGE ON SCHEMA public TO authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON
  public.users,
  public.donor_profiles,
  public.ngo_profiles,
  public.volunteer_profiles,
  public.donations,
  public.food_requests,
  public.volunteer_tasks,
  public.notifications,
  public.admin_verifications
TO authenticated;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO authenticated;

-- Private security helper: check if current authenticated user is an active admin
CREATE OR REPLACE FUNCTION private.is_admin()
RETURNS boolean
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = ''
AS $$
  SELECT EXISTS (
    SELECT 1
    FROM public.users u
    WHERE u.id = (SELECT auth.uid())
      AND u.role = 'admin'
      AND u.account_status = 'active'
  );
$$;

REVOKE ALL ON FUNCTION private.is_admin() FROM PUBLIC, anon;
GRANT EXECUTE ON FUNCTION private.is_admin() TO authenticated;

-- Enable RLS on every table
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.donor_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ngo_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.volunteer_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.donations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.food_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.volunteer_tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.admin_verifications ENABLE ROW LEVEL SECURITY;

-- -----------------------------------------------------------------------------
-- 1. public.users
-- -----------------------------------------------------------------------------
CREATE POLICY users_select_own_or_admin ON public.users
  FOR SELECT TO authenticated
  USING ((SELECT auth.uid()) = id OR (SELECT private.is_admin()));

CREATE POLICY users_insert_own ON public.users
  FOR INSERT TO authenticated
  WITH CHECK ((SELECT auth.uid()) = id AND role <> 'admin');

CREATE POLICY users_update_own ON public.users
  FOR UPDATE TO authenticated
  USING ((SELECT auth.uid()) = id OR (SELECT private.is_admin()))
  WITH CHECK (
    (
      (SELECT auth.uid()) = id
      AND role = (SELECT u.role FROM public.users u WHERE u.id = (SELECT auth.uid()))
      AND account_status = (SELECT u.account_status FROM public.users u WHERE u.id = (SELECT auth.uid()))
    )
    OR (SELECT private.is_admin())
  );

CREATE POLICY users_delete_admin_only ON public.users
  FOR DELETE TO authenticated
  USING ((SELECT private.is_admin()));

-- -----------------------------------------------------------------------------
-- 2. public.donor_profiles
-- -----------------------------------------------------------------------------
CREATE POLICY donor_profiles_select_authenticated ON public.donor_profiles
  FOR SELECT TO authenticated
  USING (
    (SELECT auth.uid()) = user_id
    OR is_verified = true
    OR (SELECT private.is_admin())
  );

CREATE POLICY donor_profiles_insert_own ON public.donor_profiles
  FOR INSERT TO authenticated
  WITH CHECK ((SELECT auth.uid()) = user_id AND is_verified = false AND verification_status = 'pending');

CREATE POLICY donor_profiles_update_own_or_admin ON public.donor_profiles
  FOR UPDATE TO authenticated
  USING ((SELECT auth.uid()) = user_id OR (SELECT private.is_admin()))
  WITH CHECK (
    (
      (SELECT auth.uid()) = user_id
      AND is_verified = (SELECT dp.is_verified FROM public.donor_profiles dp WHERE dp.user_id = (SELECT auth.uid()))
      AND verification_status = (SELECT dp.verification_status FROM public.donor_profiles dp WHERE dp.user_id = (SELECT auth.uid()))
    )
    OR (SELECT private.is_admin())
  );

CREATE POLICY donor_profiles_delete_own_or_admin ON public.donor_profiles
  FOR DELETE TO authenticated
  USING ((SELECT auth.uid()) = user_id OR (SELECT private.is_admin()));

-- -----------------------------------------------------------------------------
-- 3. public.ngo_profiles
-- -----------------------------------------------------------------------------
CREATE POLICY ngo_profiles_select_authenticated ON public.ngo_profiles
  FOR SELECT TO authenticated
  USING (
    (SELECT auth.uid()) = user_id
    OR is_verified = true
    OR (SELECT private.is_admin())
  );

CREATE POLICY ngo_profiles_insert_own ON public.ngo_profiles
  FOR INSERT TO authenticated
  WITH CHECK ((SELECT auth.uid()) = user_id AND is_verified = false AND verification_status = 'pending');

CREATE POLICY ngo_profiles_update_own_or_admin ON public.ngo_profiles
  FOR UPDATE TO authenticated
  USING ((SELECT auth.uid()) = user_id OR (SELECT private.is_admin()))
  WITH CHECK (
    (
      (SELECT auth.uid()) = user_id
      AND is_verified = (SELECT np.is_verified FROM public.ngo_profiles np WHERE np.user_id = (SELECT auth.uid()))
      AND verification_status = (SELECT np.verification_status FROM public.ngo_profiles np WHERE np.user_id = (SELECT auth.uid()))
    )
    OR (SELECT private.is_admin())
  );

CREATE POLICY ngo_profiles_delete_own_or_admin ON public.ngo_profiles
  FOR DELETE TO authenticated
  USING ((SELECT auth.uid()) = user_id OR (SELECT private.is_admin()));

-- -----------------------------------------------------------------------------
-- 4. public.volunteer_profiles
-- -----------------------------------------------------------------------------
CREATE POLICY volunteer_profiles_select_own_or_admin ON public.volunteer_profiles
  FOR SELECT TO authenticated
  USING ((SELECT auth.uid()) = user_id OR (SELECT private.is_admin()));

CREATE POLICY volunteer_profiles_insert_own ON public.volunteer_profiles
  FOR INSERT TO authenticated
  WITH CHECK (
    (SELECT auth.uid()) = user_id
    AND is_verified = false
    AND completed_delivery_count = 0
  );

CREATE POLICY volunteer_profiles_update_own_or_admin ON public.volunteer_profiles
  FOR UPDATE TO authenticated
  USING ((SELECT auth.uid()) = user_id OR (SELECT private.is_admin()))
  WITH CHECK (
    (
      (SELECT auth.uid()) = user_id
      AND is_verified = (SELECT vp.is_verified FROM public.volunteer_profiles vp WHERE vp.user_id = (SELECT auth.uid()))
      AND completed_delivery_count = (SELECT vp.completed_delivery_count FROM public.volunteer_profiles vp WHERE vp.user_id = (SELECT auth.uid()))
    )
    OR (SELECT private.is_admin())
  );

CREATE POLICY volunteer_profiles_delete_own_or_admin ON public.volunteer_profiles
  FOR DELETE TO authenticated
  USING ((SELECT auth.uid()) = user_id OR (SELECT private.is_admin()));

-- -----------------------------------------------------------------------------
-- 5. public.donations
-- -----------------------------------------------------------------------------
CREATE POLICY donations_select_visible ON public.donations
  FOR SELECT TO authenticated
  USING (
    status IN ('available', 'partially_matched')
    OR EXISTS (
      SELECT 1 FROM public.donor_profiles dp
      WHERE dp.id = donor_id AND dp.user_id = (SELECT auth.uid())
    )
    OR (SELECT private.is_admin())
  );

CREATE POLICY donations_insert_owner ON public.donations
  FOR INSERT TO authenticated
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM public.donor_profiles dp
      WHERE dp.id = donor_id AND dp.user_id = (SELECT auth.uid())
    )
  );

CREATE POLICY donations_update_owner_or_admin ON public.donations
  FOR UPDATE TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM public.donor_profiles dp
      WHERE dp.id = donor_id AND dp.user_id = (SELECT auth.uid())
    )
    OR (SELECT private.is_admin())
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM public.donor_profiles dp
      WHERE dp.id = donor_id AND dp.user_id = (SELECT auth.uid())
    )
    OR (SELECT private.is_admin())
  );

CREATE POLICY donations_delete_owner_or_admin ON public.donations
  FOR DELETE TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM public.donor_profiles dp
      WHERE dp.id = donor_id AND dp.user_id = (SELECT auth.uid())
    )
    OR (SELECT private.is_admin())
  );

-- -----------------------------------------------------------------------------
-- 6. public.food_requests
-- -----------------------------------------------------------------------------
CREATE POLICY food_requests_select_visible ON public.food_requests
  FOR SELECT TO authenticated
  USING (
    status IN ('open', 'partially_fulfilled')
    OR EXISTS (
      SELECT 1 FROM public.ngo_profiles np
      WHERE np.id = ngo_id AND np.user_id = (SELECT auth.uid())
    )
    OR (SELECT private.is_admin())
  );

CREATE POLICY food_requests_insert_owner ON public.food_requests
  FOR INSERT TO authenticated
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM public.ngo_profiles np
      WHERE np.id = ngo_id AND np.user_id = (SELECT auth.uid())
    )
  );

CREATE POLICY food_requests_update_owner_or_admin ON public.food_requests
  FOR UPDATE TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM public.ngo_profiles np
      WHERE np.id = ngo_id AND np.user_id = (SELECT auth.uid())
    )
    OR (SELECT private.is_admin())
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM public.ngo_profiles np
      WHERE np.id = ngo_id AND np.user_id = (SELECT auth.uid())
    )
    OR (SELECT private.is_admin())
  );

CREATE POLICY food_requests_delete_owner_or_admin ON public.food_requests
  FOR DELETE TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM public.ngo_profiles np
      WHERE np.id = ngo_id AND np.user_id = (SELECT auth.uid())
    )
    OR (SELECT private.is_admin())
  );

-- -----------------------------------------------------------------------------
-- 7. public.volunteer_tasks
-- -----------------------------------------------------------------------------
CREATE POLICY volunteer_tasks_select_involved ON public.volunteer_tasks
  FOR SELECT TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM public.volunteer_profiles vp
      WHERE vp.id = volunteer_id AND vp.user_id = (SELECT auth.uid())
    )
    OR EXISTS (
      SELECT 1
      FROM public.donations d
      JOIN public.donor_profiles dp ON dp.id = d.donor_id
      WHERE d.id = donation_id AND dp.user_id = (SELECT auth.uid())
    )
    OR EXISTS (
      SELECT 1
      FROM public.food_requests fr
      JOIN public.ngo_profiles np ON np.id = fr.ngo_id
      WHERE fr.id = food_request_id AND np.user_id = (SELECT auth.uid())
    )
    OR (SELECT private.is_admin())
  );

CREATE POLICY volunteer_tasks_insert_admin_only ON public.volunteer_tasks
  FOR INSERT TO authenticated
  WITH CHECK ((SELECT private.is_admin()));

CREATE POLICY volunteer_tasks_update_volunteer_or_admin ON public.volunteer_tasks
  FOR UPDATE TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM public.volunteer_profiles vp
      WHERE vp.id = volunteer_id AND vp.user_id = (SELECT auth.uid())
    )
    OR (SELECT private.is_admin())
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM public.volunteer_profiles vp
      WHERE vp.id = volunteer_id AND vp.user_id = (SELECT auth.uid())
    )
    OR (SELECT private.is_admin())
  );

CREATE POLICY volunteer_tasks_delete_admin_only ON public.volunteer_tasks
  FOR DELETE TO authenticated
  USING ((SELECT private.is_admin()));

-- -----------------------------------------------------------------------------
-- 8. public.notifications
-- -----------------------------------------------------------------------------
CREATE POLICY notifications_select_own ON public.notifications
  FOR SELECT TO authenticated
  USING ((SELECT auth.uid()) = user_id OR (SELECT private.is_admin()));

CREATE POLICY notifications_insert_admin_only ON public.notifications
  FOR INSERT TO authenticated
  WITH CHECK ((SELECT private.is_admin()));

CREATE POLICY notifications_update_own ON public.notifications
  FOR UPDATE TO authenticated
  USING ((SELECT auth.uid()) = user_id)
  WITH CHECK ((SELECT auth.uid()) = user_id);

CREATE POLICY notifications_delete_own_or_admin ON public.notifications
  FOR DELETE TO authenticated
  USING ((SELECT auth.uid()) = user_id OR (SELECT private.is_admin()));

-- -----------------------------------------------------------------------------
-- 9. public.admin_verifications
-- -----------------------------------------------------------------------------
CREATE POLICY admin_verifications_select_own_or_admin ON public.admin_verifications
  FOR SELECT TO authenticated
  USING ((SELECT auth.uid()) = user_id OR (SELECT private.is_admin()));

CREATE POLICY admin_verifications_insert_own_or_admin ON public.admin_verifications
  FOR INSERT TO authenticated
  WITH CHECK (
    ((SELECT auth.uid()) = user_id AND status = 'pending' AND reviewed_by IS NULL)
    OR (SELECT private.is_admin())
  );

CREATE POLICY admin_verifications_update_admin_only ON public.admin_verifications
  FOR UPDATE TO authenticated
  USING ((SELECT private.is_admin()))
  WITH CHECK ((SELECT private.is_admin()));

CREATE POLICY admin_verifications_delete_admin_only ON public.admin_verifications
  FOR DELETE TO authenticated
  USING ((SELECT private.is_admin()));
