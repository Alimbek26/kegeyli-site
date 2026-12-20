-- 148: how often each portal page is opened (owner asked, 20 Dec 2026), so rarely used pages can be found.
-- Privacy: NO person is stored. One row per day + page + role with a count; a browser sends at most one count per page and day
-- (sessionStorage/localStorage in config.js `pageUse`). Kept 400 days. Only admins read it (pu_stats). Safe to run twice.

create table if not exists public.pu_counts (
  day date not null,
  page text not null check (page ~ '^[a-z0-9-]{1,40}$'),
  role text not null check (role in ('admin', 'teacher', 'student', 'parent', 'guest', 'pending', 'other')),
  n integer not null default 0,
  primary key (day, page, role)
);
alter table public.pu_counts enable row level security;
revoke all on public.pu_counts from public, anon, authenticated;

-- one page open by the signed-in person (role read from profiles, never sent by the page)
create or replace function public.pu_hit(p_page text)
returns void language plpgsql security definer set search_path = '' as $$
declare r text; d date := (now() at time zone 'Asia/Tashkent')::date;
begin
  if (select auth.uid()) is null or p_page is null or p_page !~ '^[a-z0-9-]{1,40}$' then return; end if;
  select coalesce(role, 'other') into r from public.profiles where id = (select auth.uid());
  if r is null or r not in ('admin', 'teacher', 'student', 'parent', 'guest', 'pending') then r := 'other'; end if;
  insert into public.pu_counts (day, page, role, n) values (d, p_page, r, 1)
    on conflict (day, page, role) do update set n = public.pu_counts.n + 1;
  -- tidy now and then (about 1 in 200 calls)
  if random() < 0.005 then delete from public.pu_counts where day < d - 400; end if;
end $$;

-- admins: per page and role, opens in the last p_days days and the last day it was opened
create or replace function public.pu_stats(p_days int default 30)
returns table (page text, role text, opens bigint, days bigint, last_day date)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'admins only'; end if;
  return query select c.page, c.role, sum(c.n)::bigint, count(*)::bigint, max(c.day)
    from public.pu_counts c
   where c.day > (now() at time zone 'Asia/Tashkent')::date - greatest(1, least(coalesce(p_days, 30), 400))
   group by c.page, c.role order by 3 desc;
end $$;

revoke all on function public.pu_hit(text), public.pu_stats(int) from public, anon;
grant execute on function public.pu_hit(text), public.pu_stats(int) to authenticated;
