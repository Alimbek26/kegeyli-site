-- 68: Limits for the AI assistant on the website (Edge Function portal/functions/assistant, Claude Haiku; Google Gemini until Dec 2026).
-- The assistant answers visitors' questions from the public website only. This file keeps the cost
-- small: a daily number of questions per visitor and for the whole site, and an on/off switch.
-- Visitors are counted by a hash of their internet address made in the function (the address itself is never stored).
-- No question text is stored. Rows older than 7 days are deleted automatically.
-- In the Supabase SQL Editor:
--   change the limits:   update public.assistant_settings set per_visitor_day = 20, total_day = 400 where id = 1;
--   switch off at once:  update public.assistant_settings set enabled = false where id = 1;
--   today's use:         select sum(n) as questions, count(*) as visitors from public.assistant_usage
--                          where day = (now() at time zone 'Asia/Tashkent')::date;
-- Signed-in admins (e.g. a future portal page) use assistant_set(…) and assistant_today().
-- Safe to run twice. Needs: 01 (is_admin).

create table if not exists public.assistant_settings (
  id int primary key default 1 check (id = 1),
  enabled boolean not null default true,
  per_visitor_day int not null default 20 check (per_visitor_day between 1 and 500),
  total_day int not null default 400 check (total_day between 1 and 100000),
  updated_at timestamptz not null default now()
);
insert into public.assistant_settings (id) values (1) on conflict (id) do nothing;
alter table public.assistant_settings enable row level security;
revoke all on public.assistant_settings from public, anon, authenticated;

create table if not exists public.assistant_usage (
  day date not null,
  visitor text not null check (char_length(visitor) between 16 and 80),
  n int not null default 0,
  primary key (day, visitor)
);
alter table public.assistant_usage enable row level security;
-- no policies and no grants: only the functions below touch it
revoke all on public.assistant_usage from public, anon, authenticated;

-- Called by the Edge Function (service_role) before each question.
-- Returns {ok:true, left:n} or {ok:false, reason:'off'|'visitor'|'total'}.
create or replace function public.assistant_hit(p_visitor text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  s public.assistant_settings;
  d date := (now() at time zone 'Asia/Tashkent')::date;
  tot int; mine int;
begin
  if p_visitor is null or char_length(p_visitor) not between 16 and 80 then
    raise exception 'bad visitor key';
  end if;
  select * into s from public.assistant_settings where id = 1;
  if not found or not s.enabled then return jsonb_build_object('ok', false, 'reason', 'off'); end if;
  perform pg_advisory_xact_lock(hashtext('assistant_hit'));
  select coalesce(sum(n), 0) into tot from public.assistant_usage where day = d;
  if tot >= s.total_day then return jsonb_build_object('ok', false, 'reason', 'total'); end if;
  select n into mine from public.assistant_usage where day = d and visitor = p_visitor;
  if coalesce(mine, 0) >= s.per_visitor_day then return jsonb_build_object('ok', false, 'reason', 'visitor'); end if;
  insert into public.assistant_usage (day, visitor, n) values (d, p_visitor, 1)
    on conflict (day, visitor) do update set n = public.assistant_usage.n + 1;
  if random() < 0.02 then delete from public.assistant_usage where day < d - 7; end if;
  return jsonb_build_object('ok', true, 'left', s.per_visitor_day - coalesce(mine, 0) - 1);
end $$;
revoke all on function public.assistant_hit(text) from public, anon, authenticated;
grant execute on function public.assistant_hit(text) to service_role;

-- Admin: change the switch and limits (null = keep the old value).
create or replace function public.assistant_set(p_enabled boolean, p_per_visitor int, p_total int) returns public.assistant_settings
language plpgsql security definer set search_path = '' as $$
declare r public.assistant_settings;
begin
  if not public.is_admin() then raise exception 'admins only'; end if;
  update public.assistant_settings set
    enabled = coalesce(p_enabled, enabled),
    per_visitor_day = coalesce(p_per_visitor, per_visitor_day),
    total_day = coalesce(p_total, total_day),
    updated_at = now()
  where id = 1 returning * into r;
  return r;
end $$;
revoke all on function public.assistant_set(boolean, int, int) from public, anon;
grant execute on function public.assistant_set(boolean, int, int) to authenticated;

-- Admin: today's numbers (no visitor keys shown).
create or replace function public.assistant_today() returns table (questions int, visitors int, enabled boolean, per_visitor_day int, total_day int)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'admins only'; end if;
  return query
    select coalesce(sum(u.n), 0)::int, count(u.visitor)::int, s.enabled, s.per_visitor_day, s.total_day
    from public.assistant_settings s
    left join public.assistant_usage u on u.day = (now() at time zone 'Asia/Tashkent')::date
    where s.id = 1
    group by s.enabled, s.per_visitor_day, s.total_day;
end $$;
revoke all on function public.assistant_today() from public, anon;
grant execute on function public.assistant_today() to authenticated;
