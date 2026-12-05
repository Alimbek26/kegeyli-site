-- =====================================================================
-- Kegeyli portal · 10: students are approved automatically
-- Run after 01–09 (Supabase → SQL Editor → paste → Run). Safe to run again.
--
-- Someone who registers as a STUDENT and chooses a class becomes a
-- student straight away: no admin approval needed.
-- TEACHER sign-ups still wait as 'pending' until an admin approves them.
-- Admins can still block anyone later from the admin page.
--
-- To go back to manual approval for everyone, run 03-registration.sql again.
-- =====================================================================

create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = '' as $$
declare
  m jsonb := coalesce(new.raw_user_meta_data, '{}'::jsonb);
  req text := case when m->>'requested_role' in ('student','teacher') then m->>'requested_role' end;
  cls text := nullif(trim(m->>'class_name'), '');
begin
  insert into public.profiles (id, full_name, class_name, requested_role, phone, role)
  values (
    new.id,
    coalesce(nullif(trim(m->>'full_name'), ''), new.email),
    cls,
    req,
    nullif(trim(m->>'phone'), ''),
    case when req = 'student' and cls is not null then 'student' else 'pending' end);
  return new;
end;
$$;
