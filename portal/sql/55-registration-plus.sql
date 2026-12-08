-- =====================================================================
-- Kegeyli portal · 55: registration — pick your name from the class list,
-- finish registration after "Sign in with Google" (9 Dec 2026)
-- Needs 10 (handle_new_user) and 13 (auto-link). Safe to run again.
-- Adds functions only; no tables or columns change.
--  · admin_end_sessions(user): for the admin-users Edge Function (password reset by the admin).
--
--  · reg_class_students(class)  → names of students in that class who have no portal account yet.
--    Anyone may call it (the registration page runs before login). Names + classes are already public
--    on the website (cert_matrix), so nothing new is shown.
--  · handle_new_user(): a sign-up may carry metadata student_id (picked from that list). If it really is a
--    studying, not-yet-linked student of the chosen class, the account takes the record's exact name and
--    is linked to it at once. Otherwise everything works as before (typed name → auto-link by name, 13).
--  · reg_complete(...): accounts made with Google start as 'pending' with no role asked for; the
--    dashboard asks "student or teacher, which class, which name" once and saves it here.
-- =====================================================================

create or replace function public.reg_class_students(p_class text)
returns table (id uuid, name text) language sql stable security definer set search_path = '' as $$
  select s.id, s.full_name
    from public.students s join public.classes c on c.id = s.current_class_id
   where c.name = p_class and s.status = 'studying' and s.profile_id is null
   order by s.full_name
$$;
revoke all on function public.reg_class_students(text) from public;
grant execute on function public.reg_class_students(text) to anon, authenticated;

-- the record a sign-up picked, if it is a free student of that class
create or replace function public.reg_pick_ok(p_student uuid, p_class text)
returns text language sql stable security definer set search_path = '' as $$
  select s.full_name from public.students s join public.classes c on c.id = s.current_class_id
   where s.id = p_student and c.name = p_class and s.status = 'studying' and s.profile_id is null
$$;
revoke all on function public.reg_pick_ok(uuid, text) from public, anon, authenticated;

create or replace function public.reg_link_pick(p_profile uuid, p_student uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if p_student is null then return; end if;
  if exists (select 1 from public.students where profile_id = p_profile) then return; end if;  -- 13 already linked it
  update public.students set profile_id = p_profile where id = p_student and profile_id is null;
end $$;
revoke all on function public.reg_link_pick(uuid, uuid) from public, anon, authenticated;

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
  if rec is not null then perform public.reg_link_pick(new.id, sid); end if;
  return new;
end;
$$;

-- Finish registration (Google accounts): only once, only for your own account that is still waiting
create or replace function public.reg_complete(p_role text, p_class text, p_student uuid, p_name text, p_phone text default null)
returns text language plpgsql security definer set search_path = '' as $$
declare
  me uuid := (select auth.uid());
  p public.profiles;
  cls text := nullif(trim(p_class), '');
  rec text;
  nm text := nullif(trim(p_name), '');
begin
  if me is null then raise exception 'Not signed in'; end if;
  select * into p from public.profiles where id = me;
  if not found or p.role <> 'pending' or p.requested_role is not null then
    raise exception 'Registration is already finished';
  end if;
  if p_role not in ('student', 'teacher') then raise exception 'Choose student or teacher'; end if;
  if p_role = 'student' and cls is null then raise exception 'Choose your class'; end if;
  if p_role = 'student' and p_student is not null then rec := public.reg_pick_ok(p_student, cls); end if;
  nm := coalesce(rec, nm, p.full_name);
  if char_length(coalesce(nm, '')) < 3 then raise exception 'Write your full name'; end if;
  update public.profiles
     set full_name = left(nm, 100),
         class_name = case when p_role = 'student' then cls end,
         requested_role = p_role,
         phone = coalesce(nullif(trim(p_phone), ''), phone),
         role = case when p_role = 'student' then 'student' else 'pending' end
   where id = me;
  if rec is not null then perform public.reg_link_pick(me, p_student); end if;
  return case when p_role = 'student' then 'student' else 'pending' end;
end $$;
revoke all on function public.reg_complete(text, text, uuid, text, text) from public, anon;
grant execute on function public.reg_complete(text, text, uuid, text, text) to authenticated;

-- Used by the admin-users Edge Function after a password reset: ends every login of that account.
-- Only the server key (service_role) may call it.
create or replace function public.admin_end_sessions(p_user uuid)
returns void language sql security definer set search_path = '' as $$
  delete from auth.sessions where user_id = p_user
$$;
revoke all on function public.admin_end_sessions(uuid) from public, anon, authenticated;
grant execute on function public.admin_end_sessions(uuid) to service_role;
