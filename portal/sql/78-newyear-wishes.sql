-- 78: New Year wish tree on the home page (Dec 2026). Owner's choice, as for birthday wishes (sql/71): anyone can write
-- (no login) and wishes show at once.
-- Visitors write their name + a short wish; it hangs on the tree as an ornament (website: _src/newyear.py).
-- Safety: the forum text check (no rude words, no phone numbers, at most 2 links), 3 wishes per device per hour,
-- 200 per hour for the whole site, wishes only from 1 December to 10 January (Tashkent time), and an admin can hide
-- any wish (✕ on the website when logged in to the portal as admin).
-- Wishes belong to one season: the year of the New Year they are for (December 2026 and January 2027 → 2027).
-- Needs sql/38 (forum_text_problem). Safe to run twice.

create table if not exists public.ny_wishes (
  id bigint generated always as identity primary key,
  season int not null,
  name text not null check (char_length(name) between 2 and 40),
  body text not null check (char_length(body) between 2 and 140),
  token_hash text not null,
  hidden boolean not null default false,
  created_at timestamptz not null default now()
);
create index if not exists ny_wishes_season on public.ny_wishes (season, created_at desc);
create index if not exists ny_wishes_token on public.ny_wishes (token_hash, created_at);
alter table public.ny_wishes enable row level security;
revoke all on public.ny_wishes from anon, authenticated;

-- the New Year the current date belongs to (July–December → next year)
create or replace function public.ny_season()
returns int language sql stable set search_path = '' as $$
  select (extract(year from now() at time zone 'Asia/Tashkent')
          + case when extract(month from now() at time zone 'Asia/Tashkent') >= 7 then 1 else 0 end)::int;
$$;
-- are wishes accepted today? 1 December – 10 January
create or replace function public.ny_open()
returns boolean language sql stable set search_path = '' as $$
  select extract(month from d) = 12 or (extract(month from d) = 1 and extract(day from d) <= 10)
  from (select (now() at time zone 'Asia/Tashkent')::date as d) t;
$$;

create or replace function public.ny_wishes_list()
returns table (id bigint, name text, body text, created_at timestamptz)
language sql stable security definer set search_path = public as $$
  select w.id, w.name, w.body, w.created_at from public.ny_wishes w
  where w.season = public.ny_season() and not w.hidden
  order by w.created_at desc, w.id desc limit 300;
$$;

create or replace function public.ny_wish_add(p_name text, p_body text, p_token text)
returns table (id bigint, name text, body text, created_at timestamptz)
language plpgsql security definer set search_path = public as $$
#variable_conflict use_column
declare h text; pr text; nm text := trim(coalesce(p_name, '')); bd text := trim(regexp_replace(coalesce(p_body, ''), '\s+', ' ', 'g'));
begin
  if char_length(coalesce(p_token, '')) not between 16 and 100 then raise exception 'bad token'; end if;
  if not public.ny_open() then raise exception 'closed'; end if;
  if char_length(nm) not between 2 and 40 then raise exception 'name'; end if;
  if char_length(bd) not between 2 and 140 then raise exception 'text'; end if;
  pr := public.forum_text_problem(nm || ' ' || bd);
  if pr = 'phone' then raise exception 'phone'; end if;
  if pr = 'links' then raise exception 'links'; end if;
  if pr = 'words' then raise exception 'polite'; end if;
  h := md5('ny-wish:' || p_token);
  if (select count(*) from public.ny_wishes w where w.token_hash = h and w.created_at > now() - interval '1 hour') >= 3
    then raise exception 'too many'; end if;
  if (select count(*) from public.ny_wishes w where w.created_at > now() - interval '1 hour') >= 200
    then raise exception 'too many'; end if;
  return query with ins as (
    insert into public.ny_wishes as w (season, name, body, token_hash)
    values (public.ny_season(), nm, bd, h)
    returning w.id, w.name, w.body, w.created_at)
  select ins.id, ins.name, ins.body, ins.created_at from ins;
end;
$$;

-- admin: hide a wish (it disappears from the tree)
create or replace function public.ny_wish_hide(p_id bigint)
returns void language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'admins only'; end if;
  update public.ny_wishes set hidden = true where id = p_id;
end;
$$;
create or replace function public.ny_wish_can_hide()
returns boolean language sql stable security definer set search_path = public as $$ select coalesce(public.is_admin(), false) $$;

revoke all on function public.ny_season() from public;
revoke all on function public.ny_open() from public;
revoke all on function public.ny_wishes_list() from public;
revoke all on function public.ny_wish_add(text, text, text) from public;
revoke all on function public.ny_wish_hide(bigint) from public;
revoke all on function public.ny_wish_can_hide() from public;
grant execute on function public.ny_season() to anon, authenticated;
grant execute on function public.ny_open() to anon, authenticated;
grant execute on function public.ny_wishes_list() to anon, authenticated;
grant execute on function public.ny_wish_add(text, text, text) to anon, authenticated;
grant execute on function public.ny_wish_hide(bigint) to authenticated;
grant execute on function public.ny_wish_can_hide() to authenticated;
