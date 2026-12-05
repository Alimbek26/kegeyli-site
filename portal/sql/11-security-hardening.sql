-- =====================================================================
-- Kegeyli portal · 11: security clean-up (from the Supabase security check)
-- Run after 01–10. Safe to run again.
--
-- 1. Trigger functions run by themselves when data changes. Nobody needs to
--    call them through the API, so nobody may (logged in or not).
--    Triggers keep working: PostgreSQL does not check this permission when a
--    trigger fires.
-- 2. is_admin() / is_staff() only make sense for logged-in people.
-- 3. to_bigint_or_null gets a fixed search_path.
-- Functions that public pages use on purpose (event registration, news
-- comments, events list) are NOT changed.
-- =====================================================================

-- 1. Trigger and event-trigger functions: not callable through the API
revoke execute on function
  public.handle_new_user(),
  public.guard_forum_post(),
  public.guard_forum_thread(),
  public.guard_submission(),
  public.forum_like_counts(),
  public.forum_post_counts(),
  public.rls_auto_enable()
from public, anon, authenticated;

-- 2. Role checks: logged-in people only
revoke execute on function public.is_admin(), public.is_staff() from public, anon;
grant execute on function public.is_admin(), public.is_staff() to authenticated;

-- 3. Fixed search_path
alter function public.to_bigint_or_null(text) set search_path = pg_catalog;
