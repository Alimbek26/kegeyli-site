-- =====================================================================
-- Kegeyli portal · 59: registration join code (9 Dec 2026)
-- Needs 56, 57, 58. Safe to run again. Run AFTER 56/58 if you ever re-run those
-- (they would bring back the old versions without a code; this file removes them again).
--
-- One school-wide join code. Without it nobody can become a student, ask to be a teacher,
-- or see the class name lists on the registration page.
--  · reg_settings (one row): the code. NOT in this file (the repository is public).
--    Set or change it in the SQL Editor:   select public.reg_set_code('NewCode');   (admin)
--    or as the owner:   update public.reg_settings set join_code = 'NewCode' where id = 1;
--    No row / empty code = no code asked (old behaviour).
--  · reg_check_code(code): yes/no for the registration page (no other information).
--  · reg_class_students(class, code): names only with the right code (the old 1-argument version is dropped).
--  · handle_new_user(): metadata join_code must be right; otherwise the account starts as 'pending' with no
--    role asked, and the dashboard asks again (reg_complete). The class must be a real class.
--  · reg_complete(..., code): needs the code too (the old 5-argument version is dropped).
-- Capital letters and spaces around the code don't matter.
-- =====================================================================

create table if not exists public.reg_settings (
  id int primary key default 1 check (id = 1),
  join_code text,
  updated_at timestamptz not null default now()
);
alter table public.reg_settings enable row level security;
revoke all on public.reg_settings from public, anon, authenticated;

create or replace function public.reg_code_ok(p_code text)
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((select nullif(trim(join_code), '') is null
                          or lower(trim(coalesce(p_code, ''))) = lower(trim(join_code))
                     from public.reg_settings where id = 1), true)
$$;
revoke all on function public.reg_code_ok(text) from public, anon, authenticated;

create or replace function public.reg_check_code(p_code text)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.reg_code_ok(p_code)
$$;
revoke all on function public.reg_check_code(text) from public;
grant execute on function public.reg_check_code(text) to anon, authenticated;

create or replace function public.reg_set_code(p_code text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform public.require_admin();
  insert into public.reg_settings (id, join_code, updated_at) values (1, nullif(trim(p_code), ''), now())
  on conflict (id) do update set join_code = excluded.join_code, updated_at = now();
end $$;
revoke all on function public.reg_set_code(text) from public, anon;
grant execute on function public.reg_set_code(text) to authenticated;

-- class name list: only with the code
drop function if exists public.reg_class_students(text);
create or replace function public.reg_class_students(p_class text, p_code text)
returns table (id uuid, name text) language sql stable security definer set search_path = '' as $$
  select s.id, s.full_name
    from public.students s join public.classes c on c.id = s.current_class_id
   where public.reg_code_ok(p_code) and c.name = p_class and s.status = 'studying' and s.profile_id is null
   order by s.full_name
$$;
revoke all on function public.reg_class_students(text, text) from public;
grant execute on function public.reg_class_students(text, text) to anon, authenticated;

-- new account: the code decides whether the asked role counts
create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = '' as $$
declare
  m jsonb := coalesce(new.raw_user_meta_data, '{}'::jsonb);
  ok boolean := public.reg_code_ok(m->>'join_code');
  req text := case when ok and m->>'requested_role' in ('student','teacher') then m->>'requested_role' end;
  cls text := (select c.name from public.classes c where c.name = nullif(trim(m->>'class_name'), '') limit 1);
  sid uuid := case when req = 'student' and m->>'student_id' ~ '^[0-9a-f-]{36}$' then (m->>'student_id')::uuid end;
  rec text := case when sid is not null and cls is not null then public.reg_pick_ok(sid, cls) end;
begin
  if req = 'student' and cls is null then req := null; end if;     -- no real class → ask again on the dashboard
  insert into public.profiles (id, full_name, class_name, requested_role, phone, role)
  values (
    new.id,
    coalesce(rec, nullif(trim(m->>'full_name'), ''), nullif(trim(m->>'name'), ''), new.email),
    case when req = 'student' then cls end,
    req,
    nullif(trim(m->>'phone'), ''),
    case when req = 'student' then 'student' else 'pending' end);
  -- confirmed already (e.g. Google): join the picked record now; otherwise reg_on_confirm does it later
  if rec is not null and new.email_confirmed_at is not null then perform public.reg_link_pick(new.id, sid); end if;
  return new;
end $$;

-- finishing registration (Google sign-ins, or a sign-up with a wrong code)
drop function if exists public.reg_complete(text, text, uuid, text, text);
create or replace function public.reg_complete(p_role text, p_class text, p_student uuid, p_name text,
                                               p_phone text default null, p_code text default null)
returns text language plpgsql security definer set search_path = '' as $$
declare
  me uuid := (select auth.uid());
  p public.profiles;
  cls text := (select c.name from public.classes c where c.name = nullif(trim(p_class), '') limit 1);
  rec text;
  nm text := nullif(trim(p_name), '');
begin
  if me is null then raise exception 'Not signed in'; end if;
  select * into p from public.profiles where id = me;
  if not found or p.role <> 'pending' or p.requested_role is not null then
    raise exception 'Registration is already finished';
  end if;
  if not public.reg_code_ok(p_code) then raise exception 'Wrong join code'; end if;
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
  perform public.reg_after_join(me);
  return case when p_role = 'student' then 'student' else 'pending' end;
end $$;
revoke all on function public.reg_complete(text, text, uuid, text, text, text) from public, anon;
grant execute on function public.reg_complete(text, text, uuid, text, text, text) to authenticated;
