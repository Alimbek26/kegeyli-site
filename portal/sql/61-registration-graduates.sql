-- =====================================================================
-- Kegeyli portal · 61: graduates can register; join code guessing limit; admin reads/changes the code (9 Dec 2026)
-- Needs 56–60. Safe to run again.
--
--  · Graduates: the class list on the registration page also offers "Graduate of <year>" with the value 'G<year>'
--    (e.g. G2026 = students with status 'graduated' and left_on in 2026). reg_grad_years() gives the page those years.
--    reg_class_ok(class) accepts a real class or a G<year> that has graduates; reg_pick_ok / reg_class_students
--    understand both. A graduate's profile keeps class_name = 'G<year>' (role student) and is joined to the picked record.
--  · Guessing limit: reg_code_try(code) — at most 10 wrong codes per 10 minutes per internet address (x-forwarded-for,
--    kept only as a hash in reg_code_tries, rows older than a day are removed). Then 'too_many_tries' for 10 minutes.
--    Used by reg_check_code and reg_class_students.
--  · reg_get_code(): admin reads the current code (Admin → People card); reg_set_code (59) saves a new one.
-- =====================================================================

create table if not exists public.reg_code_tries (
  who text not null,
  at timestamptz not null default now()
);
create index if not exists reg_code_tries_who_at on public.reg_code_tries (who, at);
alter table public.reg_code_tries enable row level security;
revoke all on public.reg_code_tries from public, anon, authenticated;

create or replace function public.reg_code_try(p_code text)
returns boolean language plpgsql volatile security definer set search_path = '' as $$
declare
  h json := nullif(current_setting('request.headers', true), '')::json;
  ip text := coalesce(nullif(trim(split_part(coalesce(h->>'x-forwarded-for', ''), ',', 1)), ''), h->>'cf-connecting-ip', 'unknown');
  v_who text := md5('kq-reg:' || trim(ip));
begin
  if (select count(*) from public.reg_code_tries t where t.who = v_who and t.at > now() - interval '10 minutes') >= 10 then
    raise exception 'too_many_tries';
  end if;
  if public.reg_code_ok(p_code) then return true; end if;
  insert into public.reg_code_tries (who) values (v_who);
  if random() < 0.05 then delete from public.reg_code_tries where at < now() - interval '1 day'; end if;
  return false;
end $$;
revoke all on function public.reg_code_try(text) from public, anon, authenticated;

create or replace function public.reg_check_code(p_code text)
returns boolean language sql volatile security definer set search_path = '' as $$
  select public.reg_code_try(p_code)
$$;
revoke all on function public.reg_check_code(text) from public;
grant execute on function public.reg_check_code(text) to anon, authenticated;

create or replace function public.reg_get_code()
returns text language plpgsql stable security definer set search_path = '' as $$
begin
  perform public.require_admin();
  return (select join_code from public.reg_settings where id = 1);
end $$;
revoke all on function public.reg_get_code() from public, anon;
grant execute on function public.reg_get_code() to authenticated;

-- a real class, or G<year> with graduates of that year → the same text; anything else → null
create or replace function public.reg_class_ok(p_class text)
returns text language sql stable security definer set search_path = '' as $$
  select coalesce(
    (select c.name from public.classes c where c.name = nullif(trim(p_class), '') limit 1),
    (select trim(p_class) where trim(p_class) ~ '^G[0-9]{4}$' and exists (
       select 1 from public.students s where s.status = 'graduated'
          and extract(year from s.left_on) = substr(trim(p_class), 2)::int)))
$$;
revoke all on function public.reg_class_ok(text) from public, anon, authenticated;

-- years with graduates (no names) for the class list on the registration page
create or replace function public.reg_grad_years()
returns table (grad_year int) language sql stable security definer set search_path = '' as $$
  select distinct extract(year from left_on)::int from public.students
   where status = 'graduated' and left_on is not null order by 1 desc
$$;
revoke all on function public.reg_grad_years() from public;
grant execute on function public.reg_grad_years() to anon, authenticated;

create or replace function public.reg_pick_ok(p_student uuid, p_class text)
returns text language sql stable security definer set search_path = '' as $$
  select s.full_name from public.students s left join public.classes c on c.id = s.current_class_id
   where s.id = p_student and s.profile_id is null
     and ((s.status = 'studying' and c.name = p_class)
       or (s.status = 'graduated' and p_class ~ '^G[0-9]{4}$' and extract(year from s.left_on) = substr(p_class, 2)::int))
$$;

drop function if exists public.reg_class_students(text, text);
create or replace function public.reg_class_students(p_class text, p_code text)
returns table (id uuid, name text) language plpgsql volatile security definer set search_path = '' as $$
begin
  if not public.reg_code_try(p_code) then return; end if;
  return query
    select s.id, s.full_name from public.students s left join public.classes c on c.id = s.current_class_id
     where s.profile_id is null
       and ((s.status = 'studying' and c.name = p_class)
         or (s.status = 'graduated' and p_class ~ '^G[0-9]{4}$' and extract(year from s.left_on) = substr(p_class, 2)::int))
     order by s.full_name;
end $$;
revoke all on function public.reg_class_students(text, text) from public;
grant execute on function public.reg_class_students(text, text) to anon, authenticated;

create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = '' as $$
declare
  m jsonb := coalesce(new.raw_user_meta_data, '{}'::jsonb);
  ok boolean := public.reg_code_ok(m->>'join_code');
  req text := case when ok and m->>'requested_role' in ('student','teacher') then m->>'requested_role' end;
  cls text := public.reg_class_ok(m->>'class_name');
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
  if rec is not null and new.email_confirmed_at is not null then perform public.reg_link_pick(new.id, sid); end if;
  return new;
end $$;

create or replace function public.reg_complete(p_role text, p_class text, p_student uuid, p_name text,
                                               p_phone text default null, p_code text default null)
returns text language plpgsql security definer set search_path = '' as $$
declare
  me uuid := (select auth.uid());
  p public.profiles;
  cls text := public.reg_class_ok(p_class);
  rec text;
  nm text := nullif(trim(p_name), '');
begin
  if me is null then raise exception 'Not signed in'; end if;
  select * into p from public.profiles where id = me;
  if not found or p.role <> 'pending' or p.requested_role is not null then
    raise exception 'Registration is already finished';
  end if;
  if not public.reg_code_try(p_code) then raise exception 'Wrong join code'; end if;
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
