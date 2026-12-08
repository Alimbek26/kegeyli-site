-- =====================================================================
-- Kegeyli portal · 62: Telegram sign-in accounts count as confirmed (9 Dec 2026). Needs 57 and 58. Safe to run again.
-- Functions only; no tables or columns change.
--
-- Telegram (Supabase custom provider `custom:telegram`) gives no e-mail, so email_confirmed_at stays empty.
-- Before this file such an account looked like "never confirmed": no school record joined by name, a red badge
-- for the admin, and after 14 days it could even appear in the clean-up list. Now an account counts as
-- confirmed when its e-mail is confirmed OR it signed up with any sign-in service (Google, Apple, Telegram …),
-- because that service already checked who the person is.
--  · reg_verified(user row) – the one rule, used below
--  · reg_is_confirmed(), admin_accounts(), admin_stale_unconfirmed() – now use it
-- =====================================================================

create or replace function public.reg_verified(p_confirmed timestamptz, p_app jsonb)
returns boolean language sql immutable set search_path = '' as $$
  select p_confirmed is not null or coalesce(p_app->>'provider', 'email') not in ('email', 'phone')
$$;
revoke all on function public.reg_verified(timestamptz, jsonb) from public, anon, authenticated;

create or replace function public.reg_is_confirmed(p_user uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((select public.reg_verified(email_confirmed_at, raw_app_meta_data) from auth.users where id = p_user), false)
$$;
revoke all on function public.reg_is_confirmed(uuid) from public, anon, authenticated;

create or replace function public.admin_accounts()
returns table (id uuid, email text, confirmed boolean, created_at timestamptz, last_sign_in_at timestamptz, provider text)
language plpgsql stable security definer set search_path = '' as $$
begin
  perform public.require_admin();
  return query
    select u.id, u.email::text, public.reg_verified(u.email_confirmed_at, u.raw_app_meta_data), u.created_at, u.last_sign_in_at,
           coalesce(u.raw_app_meta_data->>'provider', 'email')
      from auth.users u;
end $$;
revoke all on function public.admin_accounts() from public, anon;
grant execute on function public.admin_accounts() to authenticated;

create or replace function public.admin_stale_unconfirmed(p_days int default 14)
returns setof uuid language sql stable security definer set search_path = '' as $$
  select u.id from auth.users u
   where not public.reg_verified(u.email_confirmed_at, u.raw_app_meta_data)
     and u.created_at < now() - make_interval(days => greatest(p_days, 7))
     and not exists (select 1 from public.students s where s.profile_id = u.id)
     and not exists (select 1 from public.profiles p where p.id = u.id and p.role in ('admin', 'teacher'))
$$;
revoke all on function public.admin_stale_unconfirmed(int) from public, anon, authenticated;
grant execute on function public.admin_stale_unconfirmed(int) to service_role;
