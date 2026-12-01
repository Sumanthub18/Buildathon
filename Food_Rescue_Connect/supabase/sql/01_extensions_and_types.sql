-- =============================================================================
-- Script 01: Extensions, Private Schema, and Timestamp Helper
-- Purpose:
--   1. Create an unexposed `private` schema for internal security helpers so
--      they are never callable via Supabase's Data API (PostgREST).
--   2. Define a reusable `set_updated_at()` trigger function (SECURITY INVOKER)
--      to keep `updated_at` timestamps synchronized across mutable tables.
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS private;

REVOKE ALL ON SCHEMA private FROM PUBLIC;
GRANT USAGE ON SCHEMA private TO authenticated;

CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS trigger
LANGUAGE plpgsql
SECURITY INVOKER
SET search_path = ''
AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$;
