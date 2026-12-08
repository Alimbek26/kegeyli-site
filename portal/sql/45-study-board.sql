-- =====================================================================
-- Kegeyli site · STUDY TIMER LEADERBOARD (public page study/)
-- Run after 01–09 (Supabase → SQL Editor → paste → Run). Safe to run again.
-- Adds 2 tables; changes no existing data.
--
-- Students who switch on "Show me on the leaderboard" on the study timer (name + class, no login)
-- get their finished focus sessions counted: minutes today / this week / all time, and a class battle.
-- Like the Maths sprint, a session must be started on the server first (study_start) and can only be
-- sent once, and only after at least that many real minutes have passed, so minutes can't be posted
-- without the timer really running. Extra rules: one player's sessions can't overlap, at most 600
-- minutes a day per player.
-- Staff can delete bad names in the portal (Admin → Comments → Maths sprint scores list, tag "study").
-- =====================================================================
create table if not exists public.study_runs (
  token uuid primary key default gen_random_uuid(),
  minutes smallint not null check (minutes between 5 and 90),
  started_at timestamptz not null default now(),
  used boolean not null default false
);
create index if not exists study_runs_started_idx on public.study_runs (started_at);

create table if not exists public.study_scores (
  id bigint generated always as identity primary key,
  run uuid unique,
  name text not null check (char_length(name) between 2 and 40),
  cls text not null check (cls = 'guest' or cls ~ '^(5|6|7|8|9|10|11)-[A-D]$'),
  minutes smallint not null check (minutes between 5 and 90),
  lang text not null default 'kaa' check (lang in ('kaa','en','uz','ru')),
  created_at timestamptz not null default now()
);
create index if not exists study_scores_time_idx on public.study_scores (created_at desc);
create index if not exists study_scores_player_idx on public.study_scores (lower(name), cls, created_at desc);

alter table public.study_runs enable row level security;
alter table public.study_scores enable row level security;
revoke all on public.study_runs from anon, authenticated;
revoke all on public.study_scores from anon;
grant select, delete on public.study_scores to authenticated;
drop policy if exists "staff read study" on public.study_scores;
create policy "staff read study" on public.study_scores for select to authenticated using (public.is_staff());
drop policy if exists "staff delete study" on public.study_scores;
create policy "staff delete study" on public.study_scores for delete to authenticated using (public.is_staff());

-- start of a period in school time (Asia/Samarkand): today / this week / all time
create or replace function public.study_since(p_period text)
returns timestamptz language sql stable set search_path = '' as $$
  select case p_period
    when 'day'  then (date_trunc('day',  now() at time zone 'Asia/Samarkand')) at time zone 'Asia/Samarkand'
    when 'week' then (date_trunc('week', now() at time zone 'Asia/Samarkand')) at time zone 'Asia/Samarkand'
    else '2000-01-01'::timestamptz end;
$$;

-- 1) Start a focus session of p_min minutes: returns a one-time ticket
create or replace function public.study_start(p_min int)
returns uuid language plpgsql security definer set search_path = '' as $$
declare v uuid;
begin
  if p_min is null or p_min not between 5 and 90 then raise exception 'bad_minutes'; end if;
  if (select count(*) from public.study_runs where started_at > now() - interval '1 minute') >= 400 then raise exception 'busy'; end if;
  delete from public.study_runs where started_at < now() - interval '1 day';
  insert into public.study_runs (minutes) values (p_min) returning token into v;
  return v;
end;
$$;

-- 2) Send a finished session; returns the player's place this week
create or replace function public.study_add(p_token uuid, p_name text, p_cls text, p_lang text default 'kaa')
returns int language plpgsql security definer set search_path = '' as $$
declare r public.study_runs%rowtype;
        v_name text := left(trim(regexp_replace(coalesce(p_name, ''), '\s+', ' ', 'g')), 40);
        v_cls text := coalesce(p_cls, 'guest');
        v_since timestamptz := public.study_since('week');
        v_mine int;
begin
  select * into r from public.study_runs where token = p_token for update;
  if not found or r.used then raise exception 'bad_run'; end if;
  -- at least the session length must have passed (15 s allowance); pauses allowed up to 4 hours
  if now() - r.started_at < make_interval(secs => r.minutes * 60 - 15) or now() - r.started_at > interval '4 hours' then raise exception 'bad_time'; end if;
  if char_length(v_name) < 2 or v_name ~* '(https?://|www\.|t\.me/|@)' then raise exception 'bad_name'; end if;
  if not (v_cls = 'guest' or v_cls ~ '^(5|6|7|8|9|10|11)-[A-D]$') then v_cls := 'guest'; end if;
  -- the same player can't run two sessions at once (1 minute allowance)
  if exists (select 1 from public.study_scores where lower(name) = lower(v_name) and cls = v_cls
              and created_at > r.started_at + interval '1 minute') then raise exception 'overlap'; end if;
  -- at most 600 minutes a day per player
  if coalesce((select sum(minutes) from public.study_scores where lower(name) = lower(v_name) and cls = v_cls
                and created_at >= public.study_since('day')), 0) + r.minutes > 600 then raise exception 'cap'; end if;
  update public.study_runs set used = true where token = p_token;
  insert into public.study_scores (run, name, cls, minutes, lang)
  values (p_token, v_name, v_cls, r.minutes, case when p_lang in ('kaa','en','uz','ru') then p_lang else 'kaa' end);
  select sum(minutes) into v_mine from public.study_scores
   where created_at >= v_since and lower(name) = lower(v_name) and cls = v_cls;
  return 1 + (select count(*) from (
      select lower(name) n, cls, sum(minutes) m from public.study_scores
       where created_at >= v_since group by 1, 2) t
     where t.m > v_mine and not (t.n = lower(v_name) and t.cls = v_cls));
end;
$$;

-- 3) Leaderboard: minutes of each player (name + class) in the period, top 20
create or replace function public.study_top(p_period text default 'week')
returns table (name text, cls text, minutes int, sessions int)
language sql stable security definer set search_path = '' as $$
  select (array_agg(s.name order by s.created_at desc))[1], s.cls, sum(s.minutes)::int, count(*)::int
    from public.study_scores s
   where s.created_at >= public.study_since(p_period)
   group by lower(s.name), s.cls
   order by 3 desc, 4 desc limit 20
$$;

-- 4) Class battle: all minutes of a class in the period, and how many students took part
create or replace function public.study_classes(p_period text default 'week')
returns table (cls text, players int, minutes int)
language sql stable security definer set search_path = '' as $$
  select s.cls, count(distinct lower(s.name))::int, sum(s.minutes)::int
    from public.study_scores s
   where s.cls <> 'guest' and s.created_at >= public.study_since(p_period)
   group by s.cls
   order by 3 desc, 2 desc limit 30
$$;

revoke all on function public.study_start(int), public.study_add(uuid, text, text, text), public.study_top(text), public.study_classes(text) from public;
grant execute on function public.study_start(int), public.study_add(uuid, text, text, text), public.study_top(text), public.study_classes(text) to anon, authenticated;
