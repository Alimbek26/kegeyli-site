-- 71: birthday wishes on the website (Dec 2026). Owner's choice: anyone can write (no login), wishes show at once.
-- Under every birthday card (home page, teachers/, classes/, class pages, teacher and student profiles) visitors write
-- their name + a wish. Safety: the forum text check (no rude words, no phone numbers, at most 2 links),
-- 5 wishes per device per hour, 300 per hour for the whole site, and an admin can hide any wish (✕ on the website
-- when logged in to the portal as admin).
-- kind 'teacher': target = teachers.slug. kind 'student': target = '<class>|<full name>' of a current student,
-- accepted only on the birthday and up to 3 days after. Wishes belong to one year (Tashkent time).
-- Needs sql/38 (forum_text_problem). Safe to run twice.

create table if not exists public.bday_wishes (
  id bigint generated always as identity primary key,
  kind text not null check (kind in ('teacher', 'student')),
  target text not null check (char_length(target) between 2 and 160),
  year int not null,
  name text not null check (char_length(name) between 2 and 40),
  body text not null check (char_length(body) between 2 and 400),
  token_hash text not null,
  hidden boolean not null default false,
  created_at timestamptz not null default now()
);
create index if not exists bday_wishes_target on public.bday_wishes (kind, target, year);
create index if not exists bday_wishes_token on public.bday_wishes (token_hash, created_at);
alter table public.bday_wishes enable row level security;
revoke all on public.bday_wishes from anon, authenticated;

-- is this a person we can wish a happy birthday to right now?
create or replace function public.bday_wish_target_ok(p_kind text, p_target text)
returns boolean language sql stable security definer set search_path = public as $$
  select case
    when p_kind = 'teacher' then exists (select 1 from public.teachers t where t.slug = p_target)
    when p_kind = 'student' then exists (
      select 1 from public.students s
      join public.classes c on c.id = s.current_class_id
      join public.student_private p on p.student_id = s.id
      cross join (select (now() at time zone 'Asia/Tashkent')::date as today) t
      where s.status = 'studying' and p.birth_date is not null
        and c.name || '|' || s.full_name = p_target
        and exists (select 1 from generate_series(0, 3) k
                    where extract(month from t.today - k) = extract(month from p.birth_date)
                      and extract(day from t.today - k) = extract(day from p.birth_date)))
    else false end;
$$;
revoke all on function public.bday_wish_target_ok(text, text) from public, anon, authenticated;

create or replace function public.bday_wishes_list(p_kind text, p_target text)
returns table (id bigint, name text, body text, created_at timestamptz)
language sql stable security definer set search_path = public as $$
  select w.id, w.name, w.body, w.created_at from public.bday_wishes w
  where w.kind = p_kind and w.target = p_target and not w.hidden
    and w.year = extract(year from now() at time zone 'Asia/Tashkent')::int
  order by w.created_at desc limit 300;
$$;

create or replace function public.bday_wish_add(p_kind text, p_target text, p_name text, p_body text, p_token text)
returns table (id bigint, name text, body text, created_at timestamptz)
language plpgsql security definer set search_path = public as $$
#variable_conflict use_column
declare h text; pr text; nm text := trim(coalesce(p_name, '')); bd text := trim(coalesce(p_body, ''));
begin
  if char_length(coalesce(p_token, '')) not between 16 and 100 then raise exception 'bad token'; end if;
  if not public.bday_wish_target_ok(p_kind, p_target) then raise exception 'not today'; end if;
  if char_length(nm) not between 2 and 40 then raise exception 'name'; end if;
  if char_length(bd) not between 2 and 400 then raise exception 'text'; end if;
  pr := public.forum_text_problem(nm || ' ' || bd);
  if pr = 'phone' then raise exception 'phone'; end if;
  if pr = 'links' then raise exception 'links'; end if;
  if pr = 'words' then raise exception 'polite'; end if;
  h := md5('bday-wish:' || p_token);
  if (select count(*) from public.bday_wishes w where w.token_hash = h and w.created_at > now() - interval '1 hour') >= 5
    then raise exception 'too many'; end if;
  if (select count(*) from public.bday_wishes w where w.created_at > now() - interval '1 hour') >= 300
    then raise exception 'too many'; end if;
  return query with ins as (
    insert into public.bday_wishes as w (kind, target, year, name, body, token_hash)
    values (p_kind, p_target, extract(year from now() at time zone 'Asia/Tashkent')::int, nm, bd, h)
    returning w.id, w.name, w.body, w.created_at)
  select ins.id, ins.name, ins.body, ins.created_at from ins;
end;
$$;

-- admin: hide a wish (it disappears from the website)
create or replace function public.bday_wish_hide(p_id bigint)
returns void language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'admins only'; end if;
  update public.bday_wishes set hidden = true where id = p_id;
end;
$$;
create or replace function public.bday_wish_can_hide()
returns boolean language sql stable security definer set search_path = public as $$ select coalesce(public.is_admin(), false) $$;

revoke all on function public.bday_wishes_list(text, text) from public;
revoke all on function public.bday_wish_add(text, text, text, text, text) from public;
revoke all on function public.bday_wish_hide(bigint) from public;
revoke all on function public.bday_wish_can_hide() from public;
grant execute on function public.bday_wishes_list(text, text) to anon, authenticated;
grant execute on function public.bday_wish_add(text, text, text, text, text) to anon, authenticated;
grant execute on function public.bday_wish_hide(bigint) to authenticated;
grant execute on function public.bday_wish_can_hide() to authenticated;
