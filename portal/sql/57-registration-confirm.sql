-- =====================================================================
-- Kegeyli portal · 57: a school record is joined to an account only after the
-- e-mail is confirmed (9 Dec 2026). Needs 13 and 56. Safe to run again.
-- Functions and one trigger only; no tables or columns change.
--
-- Since "Confirm email" is on in Supabase, a sign-up that never opens its e-mail must not take a student's
-- name from the class list. Now:
--  · handle_new_user(): links the picked record at once only when the account is already confirmed
--    (Google accounts are). Otherwise the pick waits in the sign-up data (student_id).
--  · profiles_auto_link() (13/14, link by name): students are linked only once confirmed; teachers as before (14).
--    Needs 14 (auto_link_teacher).
--  · reg_on_confirm(): when the e-mail gets confirmed, the picked record (or the name match) is linked then.
-- =====================================================================

create or replace function public.reg_is_confirmed(p_user uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((select email_confirmed_at is not null from auth.users where id = p_user), false)
$$;
revoke all on function public.reg_is_confirmed(uuid) from public, anon, authenticated;

create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = '' as $$
declare
  m jsonb := coalesce(new.raw_user_meta_data, '{}'::jsonb);
  req text := case when m->>'requested_role' in ('student','teacher') then m->>'requested_role' end;
  cls text := nullif(trim(m->>'class_name'), '');
  sid uuid := case when req = 'student' and m->>'student_id' ~ '^[0-9a-f-]{36}$' then (m->>'student_id')::uuid end;
  rec text := case when sid is not null and cls is not null then public.reg_pick_ok(sid, cls) end;
begin
  insert into public.profiles (id, full_name, class_name, requested_role, phone, role)
  values (
    new.id,
    coalesce(rec, nullif(trim(m->>'full_name'), ''), nullif(trim(m->>'name'), ''), new.email),
    cls,
    req,
    nullif(trim(m->>'phone'), ''),
    case when req = 'student' and cls is not null then 'student' else 'pending' end);
  -- confirmed already (e.g. Google): join the picked record now; otherwise reg_on_confirm does it later
  if rec is not null and new.email_confirmed_at is not null then perform public.reg_link_pick(new.id, sid); end if;
  return new;
end;
$$;

create or replace function public.profiles_auto_link()
returns trigger language plpgsql security definer set search_path to '' as $$
begin
  if new.role = 'student' and public.reg_is_confirmed(new.id) then perform public.auto_link_student(new.id); end if;
  if new.role in ('teacher', 'admin') then perform public.auto_link_teacher(new.id); end if;   -- as in 14, unchanged
  return new;
end $$;

create or replace function public.reg_on_confirm()
returns trigger language plpgsql security definer set search_path = '' as $$
declare
  m jsonb := coalesce(new.raw_user_meta_data, '{}'::jsonb);
  sid uuid := case when m->>'student_id' ~ '^[0-9a-f-]{36}$' then (m->>'student_id')::uuid end;
  p public.profiles;
begin
  if old.email_confirmed_at is not null or new.email_confirmed_at is null then return new; end if;
  select * into p from public.profiles where id = new.id;
  if not found or p.role <> 'student' then return new; end if;
  if sid is not null and p.class_name is not null and public.reg_pick_ok(sid, p.class_name) is not null then
    perform public.reg_link_pick(new.id, sid);
  end if;
  perform public.auto_link_student(new.id);      -- typed name, or the picked record was taken meanwhile: match by name
  return new;
exception when others then
  return new;                                    -- never block an e-mail confirmation; the admin can still link by hand
end $$;
revoke all on function public.reg_on_confirm() from public, anon, authenticated;
drop trigger if exists reg_on_confirm on auth.users;
create trigger reg_on_confirm after update of email_confirmed_at on auth.users
  for each row execute function public.reg_on_confirm();
