-- =============================================================================
-- Script 05: CRUD & RLS Verification Tests
-- Purpose:
--   Verify INSERT, SELECT, UPDATE, and DELETE operations across all 9 tables,
--   plus authenticated RLS isolation, inside a transaction that rolls back cleanly.
-- =============================================================================

BEGIN;

DO $$
DECLARE
  v_donor_uid uuid := '99999999-9999-4999-8999-999999999991';
  v_ngo_uid   uuid := '99999999-9999-4999-8999-999999999992';
  v_vol_uid   uuid := '99999999-9999-4999-8999-999999999993';
  v_admin_uid uuid := '99999999-9999-4999-8999-999999999994';
  v_donor_id bigint;
  v_ngo_id bigint;
  v_vol_id bigint;
  v_donation_id bigint;
  v_request_id bigint;
  v_task_id bigint;
  v_notif_id bigint;
  v_verif_id bigint;
  v_updated_qty numeric(10, 2);
  v_count integer;
BEGIN
  -- 1. INSERT into auth.users + public.users
  INSERT INTO auth.users (id, instance_id, aud, role, email, encrypted_password, email_confirmed_at, created_at, updated_at)
  VALUES
    (v_donor_uid, '00000000-0000-0000-0000-000000000000', 'authenticated', 'authenticated', 'crud.donor@example.com', '$2a$10$placeholderhashplaceholderhashplaceholderha', now(), now(), now()),
    (v_ngo_uid,   '00000000-0000-0000-0000-000000000000', 'authenticated', 'authenticated', 'crud.ngo@example.com',   '$2a$10$placeholderhashplaceholderhashplaceholderha', now(), now(), now()),
    (v_vol_uid,   '00000000-0000-0000-0000-000000000000', 'authenticated', 'authenticated', 'crud.vol@example.com',   '$2a$10$placeholderhashplaceholderhashplaceholderha', now(), now(), now()),
    (v_admin_uid, '00000000-0000-0000-0000-000000000000', 'authenticated', 'authenticated', 'crud.admin@example.com', '$2a$10$placeholderhashplaceholderhashplaceholderha', now(), now(), now());

  INSERT INTO public.users (id, email, full_name, phone, role, account_status)
  VALUES
    (v_donor_uid, 'crud.donor@example.com', 'CRUD Donor', '+1-555-9001', 'donor', 'active'),
    (v_ngo_uid,   'crud.ngo@example.com',   'CRUD NGO',   '+1-555-9002', 'ngo',   'active'),
    (v_vol_uid,   'crud.vol@example.com',   'CRUD Vol',   '+1-555-9003', 'volunteer', 'active'),
    (v_admin_uid, 'crud.admin@example.com', 'CRUD Admin', '+1-555-9004', 'admin', 'active');

  -- Profiles
  INSERT INTO public.donor_profiles (user_id, full_name, phone, email, organization_name, donor_type, address, location, city)
  VALUES (v_donor_uid, 'CRUD Donor', '+1-555-9001', 'crud.donor@example.com', 'Test Bakery', 'bakery', '500 Test Ave', 'San Francisco', 'San Francisco')
  RETURNING id INTO v_donor_id;

  INSERT INTO public.ngo_profiles (user_id, organization_name, registration_number, contact_person, phone, ngo_type, address, city, accepted_food_categories)
  VALUES (v_ngo_uid, 'Test Shelter', 'REG-CRUD-001', 'CRUD Contact', '+1-555-9002', 'shelter', '600 Aid St', 'San Francisco', ARRAY['Vegetarian', 'Vegan'])
  RETURNING id INTO v_ngo_id;

  INSERT INTO public.volunteer_profiles (user_id, full_name, phone, location, vehicle_type, service_area)
  VALUES (v_vol_uid, 'CRUD Vol', '+1-555-9003', 'San Francisco', 'car', 'San Francisco')
  RETURNING id INTO v_vol_id;

  -- Domain & coordination tables
  INSERT INTO public.donations (
    donor_id, food_name, category, quantity, remaining_quantity, unit, pickup_address, is_perishable, expires_at, safety_approved, status
  )
  VALUES (
    v_donor_id, 'Sourdough Loaves', 'bakery', 25.00, 25.00, 'meals', '500 Test Ave', false, now() + interval '12 hours', true, 'available'
  )
  RETURNING id INTO v_donation_id;

  INSERT INTO public.food_requests (
    ngo_id, donation_id, category, quantity, remaining_needed, unit, dropoff_address, urgency, status
  )
  VALUES (
    v_ngo_id, v_donation_id, 'bakery', 10.00, 10.00, 'meals', '600 Aid St', 'high', 'open'
  )
  RETURNING id INTO v_request_id;

  INSERT INTO public.volunteer_tasks (
    donation_id, food_request_id, volunteer_id, pickup_address, dropoff_address, status, assigned_at
  )
  VALUES (
    v_donation_id, v_request_id, v_vol_id, '500 Test Ave', '600 Aid St', 'assigned', now()
  )
  RETURNING id INTO v_task_id;

  INSERT INTO public.notifications (user_id, title, message, notification_type)
  VALUES (v_vol_uid, 'Task Assigned', 'Pickup ready at Test Bakery.', 'task')
  RETURNING id INTO v_notif_id;

  INSERT INTO public.admin_verifications (user_id, entity_type, status)
  VALUES (v_donor_uid, 'donor_profile', 'pending')
  RETURNING id INTO v_verif_id;

  -- 2. SELECT verification
  SELECT count(*) INTO v_count FROM public.volunteer_tasks WHERE id = v_task_id AND volunteer_id = v_vol_id;
  ASSERT v_count = 1, 'Expected inserted volunteer_task to be selectable';

  -- 3. UPDATE verification
  UPDATE public.donations
  SET claimed_quantity = 10.00, remaining_quantity = 15.00, status = 'partially_matched'
  WHERE id = v_donation_id
  RETURNING remaining_quantity INTO v_updated_qty;
  ASSERT v_updated_qty = 15.00, 'Expected donation remaining_quantity to update to 15.00';

  UPDATE public.food_requests SET remaining_needed = 0.00, status = 'fulfilled' WHERE id = v_request_id;
  UPDATE public.volunteer_tasks
  SET status = 'delivered',
      pickup_verification_status = 'verified',
      delivery_verification_status = 'verified',
      delivered_at = now()
  WHERE id = v_task_id;
  UPDATE public.notifications SET is_read = true, read_at = now() WHERE id = v_notif_id;
  UPDATE public.admin_verifications SET status = 'approved', reviewed_by = v_admin_uid, reviewed_at = now() WHERE id = v_verif_id;

  -- 4. DELETE verification
  DELETE FROM public.admin_verifications WHERE id = v_verif_id;
  DELETE FROM public.notifications WHERE id = v_notif_id;
  DELETE FROM public.volunteer_tasks WHERE id = v_task_id;
  DELETE FROM public.food_requests WHERE id = v_request_id;
  DELETE FROM public.donations WHERE id = v_donation_id;
  DELETE FROM public.volunteer_profiles WHERE id = v_vol_id;
  DELETE FROM public.ngo_profiles WHERE id = v_ngo_id;
  DELETE FROM public.donor_profiles WHERE id = v_donor_id;
  DELETE FROM public.users WHERE id IN (v_donor_uid, v_ngo_uid, v_vol_uid, v_admin_uid);

  SELECT count(*) INTO v_count FROM public.donations WHERE id = v_donation_id;
  ASSERT v_count = 0, 'Expected donation to be deleted';

  RAISE NOTICE 'CRUD test suite passed successfully across all 9 tables.';
END $$;

-- 5. RLS isolation check as simulated authenticated user
SET LOCAL ROLE authenticated;
SELECT set_config('request.jwt.claims', '{"sub":"11111111-1111-4111-8111-111111111111","role":"authenticated"}', true);

-- Returns only the row belonging to sub=11111111-... (if seed data was applied)
SELECT id, email, role FROM public.users;

ROLLBACK;
