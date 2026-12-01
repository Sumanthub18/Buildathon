-- =============================================================================
-- Script 04: Sample Seed Data
-- Purpose:
--   Insert deterministic sample test records across all 9 tables for local or
--   staging verification in Supabase SQL Editor.
--   Note: Creates matching placeholder rows in `auth.users` so foreign key
--   constraints on `public.users(id)` succeed cleanly.
-- =============================================================================

BEGIN;

-- 1. Placeholder Auth Users (for Supabase SQL Editor testing)
INSERT INTO auth.users (id, instance_id, aud, role, email, encrypted_password, email_confirmed_at, created_at, updated_at)
VALUES
  ('11111111-1111-4111-8111-111111111111', '00000000-0000-0000-0000-000000000000', 'authenticated', 'authenticated', 'donor.bistro@example.com', '$2a$10$placeholderhashplaceholderhashplaceholderha', now(), now(), now()),
  ('22222222-2222-4222-8222-222222222222', '00000000-0000-0000-0000-000000000000', 'authenticated', 'authenticated', 'ngo.hopecenter@example.com', '$2a$10$placeholderhashplaceholderhashplaceholderha', now(), now(), now()),
  ('33333333-3333-4333-8333-333333333333', '00000000-0000-0000-0000-000000000000', 'authenticated', 'authenticated', 'volunteer.alex@example.com', '$2a$10$placeholderhashplaceholderhashplaceholderha', now(), now(), now()),
  ('44444444-4444-4444-8444-444444444444', '00000000-0000-0000-0000-000000000000', 'authenticated', 'authenticated', 'admin.ops@example.com', '$2a$10$placeholderhashplaceholderhashplaceholderha', now(), now(), now())
ON CONFLICT (id) DO NOTHING;

-- 2. Public Users
INSERT INTO public.users (id, email, full_name, phone, role, account_status)
VALUES
  ('11111111-1111-4111-8111-111111111111', 'donor.bistro@example.com', 'Maya Lin', '+1-555-0101', 'donor', 'active'),
  ('22222222-2222-4222-8222-222222222222', 'ngo.hopecenter@example.com', 'Carlos Mendez', '+1-555-0102', 'ngo', 'active'),
  ('33333333-3333-4333-8333-333333333333', 'volunteer.alex@example.com', 'Alex Rivera', '+1-555-0103', 'volunteer', 'active'),
  ('44444444-4444-4444-8444-444444444444', 'admin.ops@example.com', 'Priya Nair', '+1-555-0104', 'admin', 'active')
ON CONFLICT (id) DO NOTHING;

-- 3. Donor, NGO, and Volunteer Profiles
INSERT INTO public.donor_profiles (
  user_id, full_name, phone, email, organization_name, donor_type, address, location, city, postal_code, latitude, longitude, operating_hours, is_verified, verification_status
)
VALUES (
  '11111111-1111-4111-8111-111111111111',
  'Maya Lin',
  '+1-555-0101',
  'donor.bistro@example.com',
  'Green Bistro',
  'restaurant',
  '123 Market St',
  'Downtown San Francisco',
  'San Francisco',
  '94103',
  37.774929,
  -122.419416,
  '09:00-22:00',
  true,
  'verified'
)
ON CONFLICT (user_id) DO NOTHING;

INSERT INTO public.ngo_profiles (
  user_id, organization_name, registration_number, contact_person, phone, ngo_type, address, city, postal_code, latitude, longitude, dietary_preferences, accepted_food_categories, daily_capacity_meals, cold_storage_available, is_verified, verification_status
)
VALUES (
  '22222222-2222-4222-8222-222222222222',
  'Hope Community Shelter',
  'NGO-SF-2026-089',
  'Carlos Mendez',
  '+1-555-0102',
  'shelter',
  '78 Pine St',
  'San Francisco',
  '94111',
  37.791845,
  -122.398712,
  'Low-sodium, nut-free preferred',
  ARRAY['Vegetarian', 'Vegan'],
  250,
  true,
  true,
  'verified'
)
ON CONFLICT (user_id) DO NOTHING;

INSERT INTO public.volunteer_profiles (
  user_id, full_name, phone, location, vehicle_type, license_plate, service_area, max_capacity_kg, is_available, completed_delivery_count, is_verified
)
VALUES (
  '33333333-3333-4333-8333-333333333333',
  'Alex Rivera',
  '+1-555-0103',
  'San Francisco Downtown',
  'car',
  '8FRC420',
  'San Francisco Downtown',
  60.00,
  true,
  14,
  true
)
ON CONFLICT (user_id) DO NOTHING;

-- 4. Donations, Food Requests, Volunteer Tasks, Notifications, and Admin Verifications
WITH
  donor AS (SELECT id, address FROM public.donor_profiles WHERE user_id = '11111111-1111-4111-8111-111111111111'),
  ngo AS (SELECT id, address FROM public.ngo_profiles WHERE user_id = '22222222-2222-4222-8222-222222222222'),
  vol AS (SELECT id FROM public.volunteer_profiles WHERE user_id = '33333333-3333-4333-8333-333333333333'),
  ins_donation AS (
    INSERT INTO public.donations (
      donor_id, food_name, category, quantity, remaining_quantity, unit, estimated_meals,
      pickup_address, is_perishable, properly_sealed, temperature_c, expires_at,
      safety_approved, safety_notes, status
    )
    SELECT
      donor.id, 'Roasted Vegetable Pasta Trays', 'prepared', 40.00, 40.00, 'meals', 40.00,
      donor.address, true, true, 4.00, now() + interval '5 hours',
      true, 'Sealed catering trays kept at 4C.', 'available'
    FROM donor
    RETURNING id, pickup_address
  ),
  ins_request AS (
    INSERT INTO public.food_requests (
      ngo_id, donation_id, category, quantity, remaining_needed, unit, dropoff_address, urgency, needed_by, status
    )
    SELECT
      ngo.id, NULL, 'prepared', 30.00, 30.00, 'meals', ngo.address, 'high', now() + interval '4 hours', 'open'
    FROM ngo
    RETURNING id, dropoff_address
  )
INSERT INTO public.volunteer_tasks (
  donation_id, food_request_id, volunteer_id, pickup_address, dropoff_address, status, assigned_at, notes
)
SELECT
  ins_donation.id,
  ins_request.id,
  vol.id,
  ins_donation.pickup_address,
  ins_request.dropoff_address,
  'assigned',
  now(),
  'Sample coordinated pickup task'
FROM ins_donation, ins_request, vol;

INSERT INTO public.notifications (user_id, title, message, notification_type, related_entity_type, is_read)
VALUES
  ('33333333-3333-4333-8333-333333333333', 'New Pickup Assigned', 'Pickup ready at Green Bistro (123 Market St).', 'task', 'volunteer_tasks', false),
  ('22222222-2222-4222-8222-222222222222', 'Verification Approved', 'Your NGO profile has been verified by an administrator.', 'verification', 'ngo_profiles', true);

INSERT INTO public.admin_verifications (user_id, reviewed_by, entity_type, document_url, status, review_notes, reviewed_at)
VALUES
  ('11111111-1111-4111-8111-111111111111', '44444444-4444-4444-8444-444444444444', 'donor_profile', 'https://example.com/docs/green-bistro-permit.pdf', 'verified', 'Valid food service permit verified.', now()),
  ('22222222-2222-4222-8222-222222222222', '44444444-4444-4444-8444-444444444444', 'ngo_profile', 'https://example.com/docs/hope-shelter-501c3.pdf', 'verified', 'Active charity registration verified.', now());

COMMIT;
