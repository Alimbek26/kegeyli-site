-- =====================================================================
-- Kegeyli site · STEM LAB MISSIONS leaderboard (public page lab/jet-engine/)
-- Run after 01–09. Safe to run again. Adds 2 tables; changes no existing data.
-- Anyone can play a mission and put a time on the leaderboard (name + class, no login), like the Maths sprint:
-- a mission must be started on the server first (lab_start) and the time can only be sent once, and only if at
-- least that much real time has passed, so times can't simply be posted without playing.
-- Missions (lower time is better):
--   jet-ramp      mechanical control, idle → 98 % without a surge          (best possible ≈ 5 s)
--   jet-targets   computer control, hold 5 thrust targets 2 s each           (best possible ≈ 20 s)
--   jet-targets2  the same with mechanical control, a surge ends it          (best possible ≈ 20 s)
-- Staff can read and delete scores (bad names) in the SQL editor or the portal later.
-- =====================================================================
create table if not exists public.lab_runs (
  token uuid primary key default gen_random_uuid(),
  mission text not null check (mission in ('jet-ramp', 'jet-targets', 'jet-targets2')),
  started_at timestamptz not null default now(),
  used boolean not null default false
);
create index if not exists lab_runs_started_idx on public.lab_runs (started_at);

create table if not exists public.lab_scores (
  id bigint generated always as identity primary key,
  run uuid unique,
  mission text not null check (mission in ('jet-ramp', 'jet-targets', 'jet-targets2')),
  name text not null check (char_length(name) between 2 and 40),
  cls text not null check (cls = 'guest' or cls ~ '^(5|6|7|8|9|10|11)-[A-D]$'),
  ms int not null check (ms between 1000 and 600000),
  lang text not null default 'kaa' check (lang in ('kaa','en','uz','ru')),
  created_at timestamptz not null default now()
);
create index if not exists lab_scores_board_idx on public.lab_scores (mission, created_at desc, ms);

alter table public.lab_runs enable row level security;
alter table public.lab_scores enable row level security;
revoke all on public.lab_runs from anon, authenticated;
revoke all on public.lab_scores from anon;
grant select, delete on public.lab_scores to authenticated;
drop policy if exists "staff read lab" on public.lab_scores;
create policy "staff read lab" on public.lab_scores for select to authenticated using (public.is_staff());
drop policy if exists "staff delete lab" on public.lab_scores;
create policy "staff delete lab" on public.lab_scores for delete to authenticated using (public.is_staff());

-- start of a period in school time (Asia/Samarkand): this week / today / all time
create or replace function public.lab_since(p_period text)
returns timestamptz language sql stable set search_path = '' as $$
  select case p_period
    when 'day'  then (date_trunc('day',  now() at time zone 'Asia/Samarkand')) at time zone 'Asia/Samarkand'
    when 'week' then (date_trunc('week', now() at time zone 'Asia/Samarkand')) at time zone 'Asia/Samarkand'
    else '2000-01-01'::timestamptz end;
$$;

-- fastest time a mission can really be done in (ms); anything quicker is refused
create or replace function public.lab_floor(p_mission text)
returns int language sql immutable set search_path = '' as $$
  select case p_mission when 'jet-ramp' then 4500 when 'jet-targets' then 17000 when 'jet-targets2' then 17000 else null end;
$$;

-- 1) Start a mission: returns a one-time ticket
create or replace function public.lab_start(p_mission text)
returns uuid language plpgsql security definer set search_path = '' as $$
declare v uuid;
begin
  if public.lab_floor(p_mission) is null then raise exception 'bad_mission'; end if;
  if (select count(*) from public.lab_runs where started_at > now() - interval '1 minute') >= 400 then raise exception 'busy'; end if;
  delete from public.lab_runs where started_at < now() - interval '1 day';
  insert into public.lab_runs (mission) values (p_mission) returning token into v;
  return v;
end;
$$;

-- 2) Send the time of a finished mission; returns the player's place this week in that mission
create or replace function public.lab_add_score(p_token uuid, p_name text, p_cls text, p_ms int, p_lang text default 'kaa')
returns int language plpgsql security definer set search_path = '' as $$
declare r public.lab_runs%rowtype;
        v_name text := left(trim(regexp_replace(coalesce(p_name, ''), '\s+', ' ', 'g')), 40);
        v_cls text := coalesce(p_cls, 'guest');
        v_since timestamptz := public.lab_since('week');
        v_best int;
begin
  select * into r from public.lab_runs where token = p_token for update;
  if not found or r.used then raise exception 'bad_run'; end if;
  if p_ms is null or p_ms < public.lab_floor(r.mission) or p_ms > 600000 then raise exception 'bad_time'; end if;
  -- the mission can't have taken longer than the real time since the ticket (2 s allowance for the network)
  if extract(epoch from (now() - r.started_at)) * 1000 < p_ms - 2000 or now() - r.started_at > interval '15 minutes' then raise exception 'bad_time'; end if;
  if char_length(v_name) < 2 or v_name ~* '(https?://|www\.|t\.me/|@)' then raise exception 'bad_name'; end if;
  if not (v_cls = 'guest' or v_cls ~ '^(5|6|7|8|9|10|11)-[A-D]$') then v_cls := 'guest'; end if;
  update public.lab_runs set used = true where token = p_token;
  insert into public.lab_scores (run, mission, name, cls, ms, lang)
  values (p_token, r.mission, v_name, v_cls, p_ms, case when p_lang in ('kaa','en','uz','ru') then p_lang else 'kaa' end);
  select min(ms) into v_best from public.lab_scores
   where mission = r.mission and created_at >= v_since and lower(name) = lower(v_name) and cls = v_cls;
  return 1 + (select count(*) from (
      select lower(name) n, cls, min(ms) b from public.lab_scores
       where mission = r.mission and created_at >= v_since group by 1, 2) t
     where t.b < v_best and not (t.n = lower(v_name) and t.cls = v_cls));
end;
$$;

-- 3) Leaderboard: best (lowest) time of each player (name + class), top 20
create or replace function public.lab_top(p_mission text, p_period text default 'week')
returns table (name text, cls text, ms int, at timestamptz)
language sql stable security definer set search_path = '' as $$
  select * from (
    select distinct on (lower(s.name), s.cls) s.name, s.cls, s.ms, s.created_at
      from public.lab_scores s
     where s.mission = p_mission and s.created_at >= public.lab_since(p_period)
     order by lower(s.name), s.cls, s.ms, s.created_at) b
  order by b.ms, b.created_at limit 20
$$;

revoke all on function public.lab_start(text), public.lab_add_score(uuid, text, text, int, text), public.lab_top(text, text) from public;
grant execute on function public.lab_start(text), public.lab_add_score(uuid, text, text, int, text), public.lab_top(text, text) to anon, authenticated;
