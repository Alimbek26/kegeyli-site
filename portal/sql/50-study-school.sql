-- =====================================================================
-- Kegeyli site · STUDY TIMER FOR THE WHOLE SCHOOL (study/, home page, portal dashboard) · Dec 2026
-- Run after 48-study-plus.sql (Supabase → SQL Editor → paste → Run). Safe to run again.
-- Adds 2 tables and 3 columns to study_rooms; changes no existing data.
--
-- 1. study_public_stats(): school numbers for the home page and the dashboard (only from the public leaderboard:
--    minutes, players, the leading class, past "class of the week" winners). No names.
-- 2. Class of the week: every Friday 18:00 (Tashkent) the class with the most leaderboard minutes since Monday wins
--    (pg_cron "study-challenge"). Results in study_challenge, shown on the site.
-- 3. Teacher praise: teachers send a short message (👏 Great week!) to a signed-in student; it shows on the
--    student's study page and goes to their Telegram through the notifications table.
-- 4. Monthly report for staff: study_staff_report(from, to) — classes, top 20, minutes per day.
-- 5. Auto-start for permanent rooms: staff set a time and days; pg_cron "study-room-auto" starts the room.
-- Also: study_staff_overview() now returns each student's id (for praise).
-- =====================================================================

-- ---------- 1. public numbers ----------
create table if not exists public.study_challenge (
  week_start date primary key,
  cls text not null,
  minutes int not null,
  players int not null,
  podium jsonb not null default '[]'::jsonb,   -- [{c, m, p}] places 1–3
  decided_at timestamptz not null default now()
);
alter table public.study_challenge enable row level security;
revoke all on public.study_challenge from anon, authenticated;

create or replace function public.study_public_stats()
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'week', (select jsonb_build_object('minutes', coalesce(sum(minutes), 0), 'players', count(distinct (lower(name), cls)), 'sessions', count(*))
               from public.study_scores where created_at >= public.study_since('week')),
    'today', (select jsonb_build_object('minutes', coalesce(sum(minutes), 0), 'players', count(distinct (lower(name), cls)))
               from public.study_scores where created_at >= public.study_since('day')),
    'classes', coalesce((select jsonb_agg(jsonb_build_object('c', c, 'm', m, 'p', p) order by m desc) from (
               select cls c, sum(minutes)::int m, count(distinct lower(name))::int p from public.study_scores
                where cls <> 'guest' and created_at >= public.study_since('week') group by cls order by 2 desc limit 5) q), '[]'::jsonb),
    'winners', coalesce((select jsonb_agg(jsonb_build_object('w', week_start, 'c', cls, 'm', minutes, 'p', players, 'podium', podium) order by week_start desc)
               from (select * from public.study_challenge order by week_start desc limit 8) w), '[]'::jsonb),
    'now', round(extract(epoch from now()) * 1000))
$$;

-- ---------- 2. class of the week (Friday 18:00 Tashkent) ----------
create or replace function public.study_challenge_close(p_at timestamptz default now())   -- p_at only for tests
returns text language plpgsql security definer set search_path = '' as $$
declare loc timestamp := p_at at time zone 'Asia/Samarkand';
        ws date := date_trunc('week', loc)::date;
        since timestamptz := (ws::timestamp) at time zone 'Asia/Samarkand';
        pod jsonb; top record;
begin
  if exists (select 1 from public.study_challenge where week_start = ws) then return null; end if;
  select coalesce(jsonb_agg(jsonb_build_object('c', c, 'm', m, 'p', p) order by m desc, p desc), '[]'::jsonb) into pod from (
    select cls c, sum(minutes)::int m, count(distinct lower(name))::int p from public.study_scores
     where cls <> 'guest' and created_at >= since and created_at <= p_at group by cls order by 2 desc, 3 desc limit 3) q;
  if jsonb_array_length(pod) = 0 then return null; end if;
  insert into public.study_challenge (week_start, cls, minutes, players, podium)
  values (ws, pod -> 0 ->> 'c', (pod -> 0 ->> 'm')::int, (pod -> 0 ->> 'p')::int, pod);
  return pod -> 0 ->> 'c';
end;
$$;
revoke all on function public.study_challenge_close(timestamptz) from public, anon, authenticated;

-- ---------- 3. teacher praise ----------
create table if not exists public.study_praise (
  id bigint generated always as identity primary key,
  from_id uuid not null references public.profiles (id) on delete cascade,
  to_id uuid not null references public.profiles (id) on delete cascade,
  emoji text not null check (emoji in ('👏', '🌟', '🔥', '💪', '🏆', '❤️')),
  body text not null check (char_length(body) between 1 and 200),
  created_at timestamptz not null default now(),
  seen_at timestamptz
);
create index if not exists study_praise_to_idx on public.study_praise (to_id, created_at desc);
alter table public.study_praise enable row level security;
revoke all on public.study_praise from anon, authenticated;

create or replace function public.study_praise_send(p_to uuid, p_emoji text, p_body text)
returns boolean language plpgsql security definer set search_path = '' as $$
declare v_body text := left(trim(regexp_replace(coalesce(p_body, ''), '\s+', ' ', 'g')), 200); v_from text;
begin
  if not public.is_staff() then raise exception 'not_staff'; end if;
  if not exists (select 1 from public.profiles where id = p_to and role = 'student') then raise exception 'not_student'; end if;
  if char_length(v_body) < 1 or p_emoji not in ('👏', '🌟', '🔥', '💪', '🏆', '❤️') then raise exception 'bad'; end if;
  if (select count(*) from public.study_praise where from_id = auth.uid() and created_at > now() - interval '1 hour') >= 60 then raise exception 'busy'; end if;
  insert into public.study_praise (from_id, to_id, emoji, body) values (auth.uid(), p_to, p_emoji, v_body);
  select full_name into v_from from public.profiles where id = auth.uid();
  insert into public.notifications (user_id, kind, title, body, link)
  values (p_to, 'study', p_emoji || ' ' || coalesce(v_from, ''), v_body, '/study/');
  return true;
end;
$$;

create or replace function public.study_praise_mine()
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', x.id, 'e', x.emoji, 'b', x.body, 'from', p.full_name,
           'at', round(extract(epoch from x.created_at) * 1000), 'new', x.seen_at is null) order by x.created_at desc), '[]'::jsonb)
    from (select * from public.study_praise where to_id = auth.uid() order by created_at desc limit 10) x
    left join public.profiles p on p.id = x.from_id
$$;

create or replace function public.study_praise_seen()
returns boolean language sql security definer set search_path = '' as $$
  update public.study_praise set seen_at = now() where to_id = auth.uid() and seen_at is null returning true
$$;

-- overview again, now with each student's id (for praise)
create or replace function public.study_staff_overview(p_class text default null)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare d date := (now() at time zone 'Asia/Samarkand')::date; w text := to_char(d - 6, 'YYYY-MM-DD'); t text := to_char(d, 'YYYY-MM-DD');
        ws timestamptz := public.study_since('week'); res jsonb;
begin
  if not public.is_staff() then raise exception 'not_staff'; end if;
  with st as (
    select p.id, p.full_name n, coalesce(p.class_name, '') c, s.updated_at,
           (select coalesce(sum(public.study_day_min(e.value)), 0) from jsonb_each(coalesce(s.data -> 'log', '{}')) e where e.key >= w and e.key <= t)::int m7,
           (select count(*) from jsonb_each(coalesce(s.data -> 'log', '{}')) e where e.key >= w and e.key <= t and public.study_day_min(e.value) > 0)::int d7,
           public.study_day_min(s.data -> 'log' -> t) m0,
           (select max(e.key) from jsonb_each(coalesce(s.data -> 'log', '{}')) e where public.study_day_min(e.value) > 0) last
      from public.study_sync s join public.profiles p on p.id = s.user_id
     where p.role = 'student' and (p_class is null or p_class = '' or p.class_name = p_class))
  select jsonb_build_object(
    'students', coalesce((select jsonb_agg(jsonb_build_object('id', id, 'n', n, 'c', c, 'm7', m7, 'd7', d7, 'm0', m0, 'last', last) order by m7 desc, n) from st), '[]'),
    'classes', coalesce((select jsonb_agg(x order by (x ->> 'm7')::int desc) from (
        select jsonb_build_object('c', c, 'n', count(*), 'active', count(*) filter (where m7 > 0), 'm7', sum(m7)) x from st group by c) q), '[]'),
    'board', (select jsonb_build_object('players', count(distinct (lower(name), cls)), 'minutes', coalesce(sum(minutes), 0), 'sessions', count(*))
                from public.study_scores where created_at >= ws),
    'board_prev', (select jsonb_build_object('players', count(distinct (lower(name), cls)), 'minutes', coalesce(sum(minutes), 0), 'sessions', count(*))
                from public.study_scores where created_at >= ws - interval '7 days' and created_at < ws),
    'synced', (select count(*) from public.study_sync),
    'reminders', (select count(*) from public.study_reminders),
    'rooms', (select count(*) from public.study_rooms where updated_at > now() - interval '7 days'))
  into res;
  return res;
end;
$$;

-- ---------- 4. report for a period (staff) ----------
create or replace function public.study_staff_report(p_from date, p_to date)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare v_a timestamptz := (p_from::timestamp) at time zone 'Asia/Samarkand'; v_b timestamptz := ((p_to + 1)::timestamp) at time zone 'Asia/Samarkand';
        fa text := to_char(p_from, 'YYYY-MM-DD'); fb text := to_char(p_to, 'YYYY-MM-DD'); res jsonb;
begin
  if not public.is_staff() then raise exception 'not_staff'; end if;
  if p_from is null or p_to is null or p_to < p_from or p_to - p_from > 370 then raise exception 'bad_dates'; end if;
  with sc as (select * from public.study_scores where created_at >= v_a and created_at < v_b),
  sy as (select p.class_name c, s.user_id,
             (select coalesce(sum(public.study_day_min(e.value)), 0) from jsonb_each(coalesce(s.data -> 'log', '{}')) e where e.key >= fa and e.key <= fb)::int m
           from public.study_sync s join public.profiles p on p.id = s.user_id where p.role = 'student')
  select jsonb_build_object(
    'board', (select jsonb_build_object('minutes', coalesce(sum(minutes), 0), 'players', count(distinct (lower(name), cls)), 'sessions', count(*)) from sc),
    'synced', (select jsonb_build_object('minutes', coalesce(sum(m), 0), 'active', count(*) filter (where m > 0), 'all', count(*)) from sy),
    'classes', coalesce((select jsonb_agg(jsonb_build_object('c', c, 'm', m, 'p', p, 's', s) order by m desc) from (
        select cls c, sum(minutes)::int m, count(distinct lower(name))::int p, count(*)::int s from sc where cls <> 'guest' group by cls) q), '[]'::jsonb),
    'synced_classes', coalesce((select jsonb_agg(jsonb_build_object('c', q.c, 'm', q.m, 'a', q.act, 'n', q.cnt) order by q.m desc) from (
        select coalesce(sy.c, '—') c, sum(sy.m)::int m, count(*) filter (where sy.m > 0)::int act, count(*)::int cnt from sy group by sy.c) q), '[]'::jsonb),
    'top', coalesce((select jsonb_agg(jsonb_build_object('n', n, 'c', c, 'm', m, 's', s) order by m desc) from (
        select (array_agg(name order by created_at desc))[1] n, cls c, sum(minutes)::int m, count(*)::int s from sc group by lower(name), cls order by 3 desc limit 20) q), '[]'::jsonb),
    'days', coalesce((select jsonb_agg(jsonb_build_object('d', d, 'm', m) order by d) from (
        select to_char((created_at at time zone 'Asia/Samarkand')::date, 'YYYY-MM-DD') d, sum(minutes)::int m from sc group by 1) q), '[]'::jsonb),
    'winners', coalesce((select jsonb_agg(jsonb_build_object('w', week_start, 'c', cls, 'm', minutes) order by week_start)
        from public.study_challenge where week_start between p_from - 6 and p_to), '[]'::jsonb))
  into res;
  return res;
end;
$$;

-- ---------- 5. auto-start for permanent rooms ----------
alter table public.study_rooms add column if not exists auto_at time;
alter table public.study_rooms add column if not exists auto_days smallint not null default 31 check (auto_days between 0 and 127);   -- bit 0 = Monday
alter table public.study_rooms add column if not exists last_auto date;

create or replace function public.study_room_auto_set(p_code text, p_key text, p_at text, p_days int default 31)
returns boolean language plpgsql security definer set search_path = '' as $$
declare v_code text := upper(trim(coalesce(p_code, '')));
begin
  if not public.is_staff() then raise exception 'not_staff'; end if;
  if not exists (select 1 from public.study_rooms where code = v_code and keep and host_hash = md5('study-room-host:' || coalesce(p_key, ''))) then raise exception 'not_host'; end if;
  if p_at is not null and p_at <> '' and (p_at !~ '^([01]\d|2[0-3]):[0-5]\d$' or p_days not between 1 and 127) then raise exception 'bad_time'; end if;
  update public.study_rooms set auto_at = nullif(p_at, '')::time, auto_days = coalesce(p_days, 31), updated_at = now() where code = v_code;
  return true;
end;
$$;

create or replace function public.study_room_auto(p_at timestamptz default now())   -- p_at only for tests
returns int language plpgsql security definer set search_path = '' as $$
declare loc timestamp := p_at at time zone 'Asia/Samarkand'; d date := loc::date; bit int := extract(isodow from loc)::int - 1; n int;
begin
  update public.study_rooms set mode = 'focus', paused = false, dur_ms = f * 60000, ends_at = p_at + make_interval(mins => f), last_auto = d, updated_at = now()
   where keep and mode = 'idle' and auto_at is not null and (auto_days & (1 << bit)) <> 0 and (last_auto is null or last_auto < d)
     and auto_at <= loc::time and auto_at > (loc - interval '5 minutes')::time;
  get diagnostics n = row_count;
  return n;
end;
$$;
revoke all on function public.study_room_auto(timestamptz) from public, anon, authenticated;

-- room state also tells the page the auto-start time
create or replace function public.study_room_auto_get(p_code text)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('at', to_char(auto_at, 'HH24:MI'), 'days', auto_days) from public.study_rooms where code = upper(trim(coalesce(p_code, '')))
$$;

do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname in ('study-challenge', 'study-room-auto');
    perform cron.schedule('study-challenge', '0 13 * * 5', 'select public.study_challenge_close()');      -- Friday 13:00 UTC = 18:00 Tashkent
    perform cron.schedule('study-room-auto', '*/5 1-16 * * *', 'select public.study_room_auto()');       -- every 5 min, 06:00–21:59 Tashkent
  end if;
end $$;

revoke all on function public.study_public_stats(), public.study_room_auto_get(text) from public;
grant execute on function public.study_public_stats(), public.study_room_auto_get(text) to anon, authenticated;
revoke all on function public.study_praise_send(uuid, text, text), public.study_praise_mine(), public.study_praise_seen(),
  public.study_staff_report(date, date), public.study_staff_overview(text), public.study_room_auto_set(text, text, text, int) from public, anon;
grant execute on function public.study_praise_send(uuid, text, text), public.study_praise_mine(), public.study_praise_seen(),
  public.study_staff_report(date, date), public.study_staff_overview(text), public.study_room_auto_set(text, text, text, int) to authenticated;
