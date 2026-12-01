-- =============================================================================
-- Script 06: Supabase Storage Bucket & RLS Policies
-- Purpose:
--   Configure the private `verification-docs` storage bucket for donor/NGO/
--   volunteer verification documents and apply strict RLS policies (including
--   SELECT + INSERT + UPDATE so upserts work cleanly).
-- =============================================================================

INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'verification-docs',
  'verification-docs',
  false,
  5242880,
  ARRAY['application/pdf', 'image/png', 'image/jpeg']
)
ON CONFLICT (id) DO NOTHING;

CREATE POLICY verification_docs_select_own_or_admin ON storage.objects
  FOR SELECT TO authenticated
  USING (
    bucket_id = 'verification-docs'
    AND (
      (storage.foldername(name))[1] = (SELECT auth.uid()::text)
      OR (SELECT private.is_admin())
    )
  );

CREATE POLICY verification_docs_insert_own ON storage.objects
  FOR INSERT TO authenticated
  WITH CHECK (
    bucket_id = 'verification-docs'
    AND (storage.foldername(name))[1] = (SELECT auth.uid()::text)
  );

CREATE POLICY verification_docs_update_own ON storage.objects
  FOR UPDATE TO authenticated
  USING (
    bucket_id = 'verification-docs'
    AND (storage.foldername(name))[1] = (SELECT auth.uid()::text)
  )
  WITH CHECK (
    bucket_id = 'verification-docs'
    AND (storage.foldername(name))[1] = (SELECT auth.uid()::text)
  );

CREATE POLICY verification_docs_delete_own_or_admin ON storage.objects
  FOR DELETE TO authenticated
  USING (
    bucket_id = 'verification-docs'
    AND (
      (storage.foldername(name))[1] = (SELECT auth.uid()::text)
      OR (SELECT private.is_admin())
    )
  );
