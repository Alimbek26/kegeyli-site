-- =====================================================================
-- Kegeyli site · STUDY TIMER PLUS (public page study/) · Dec 2026
-- Run after 47-study-rooms.sql (Supabase → SQL Editor → paste → Run). Safe to run again.
-- Adds 3 tables and 2 columns to the study-room tables; changes no existing data.
--
-- 1. Sync: a signed-in portal member's timer data (stats, tasks, badges, plan, exam) is kept in study_sync, so it
--    survives a new phone. Only the owner reads/writes it (through functions). Staff see a summary (point 3).
-- 2. Telegram reminder: a signed-in member picks a time (07:00–21:30, every 30 min) and days; a pg_cron job puts a
--    notification in public.notifications 5 minutes before, and the existing notify job sends it to Telegram
--    (only to people who linked Telegram in the portal). No reminder if that day's goal is already reached.
-- 3. Staff view: study_staff_overview() for teachers/admin: each signed-in student's minutes today and in 7 days,
--    plus school totals from the leaderboard. Students are told on the page that teachers can see this.
-- 4. Study rooms: reactions (👍🔥💪👏🍅), minutes per person in the room, handing the host role to someone else,
--    and staff can keep a room (no 12-hour clean-up; removed after 30 days unused).
-- =====================================================================

-- ---------- 1. sync ----------
create table if not exists public.study_sync (
  user_id uuid primary key references public.profiles (id) on delete cascade,
  data jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
alter table public.study_sync enable row level security;
revoke all on public.study_sync from anon, authenticated;

create or replace function public.study_sync_get()
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('data', s.data, 'at', round(extract(epoch from s.updated_at) * 1000))
    from public.study_sync s where s.user_id = auth.uid()
$$;

create or replace function public.study_sync_put(p_data jsonb)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'not_signed_in'; end if;
  if p_data is null or jsonb_typeof(p_data) <> 'object' or octet_length(p_data::text) > 400000 then raise exception 'bad_data'; end if;
  insert into public.study_sync (user_id, data, updated_at) values (auth.uid(), p_data, now())
  on conflict (user_id) do update set data = excluded.data, updated_at = now();
  return true;
end;
$$;

-- minutes in one day's log entry {"0": 25, "g": 50, "n": 3} (keys except "n" are subjects)
create or replace function public.study_day_min(p jsonb)
returns int language sql immutable set search_path = '' as $$
  select coalesce(sum(case when e.value ~ '^\d{1,4}(\.\d+)?$' then e.value::numeric else 0 end), 0)::int
    from jsonb_each_text(case when jsonb_typeof(p) = 'object' then p else '{}'::jsonb end) e where e.key <> 'n'
$$;

-- ---------- 2. Telegram reminder ----------
create table if not exists public.study_reminders (
  user_id uuid primary key references public.profiles (id) on delete cascade,
  at_time time not null check (at_time between '07:00' and '21:30' and extract(minute from at_time) in (0, 30)),
  days smallint not null default 127 check (days between 1 and 127),   -- bit 0 = Monday … bit 6 = Sunday
  last_sent date,
  created_at timestamptz not null default now()
);
alter table public.study_reminders enable row level security;
revoke all on public.study_reminders from anon, authenticated;

create or replace function public.study_reminder_get()
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'tg', exists (select 1 from public.telegram_links t where t.profile_id = auth.uid()),
    'at', (select to_char(r.at_time, 'HH24:MI') from public.study_reminders r where r.user_id = auth.uid()),
    'days', (select r.days from public.study_reminders r where r.user_id = auth.uid()))
$$;

create or replace function public.study_reminder_set(p_at text, p_days int default 127)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'not_signed_in'; end if;
  if p_at is null or p_at = '' then delete from public.study_reminders where user_id = auth.uid(); return true; end if;
  if p_at !~ '^([01]\d|2[01]):(00|30)$' or p_at < '07:00' or p_days not between 1 and 127 then raise exception 'bad_time'; end if;
  insert into public.study_reminders (user_id, at_time, days) values (auth.uid(), p_at::time, p_days)
  on conflict (user_id) do update set at_time = excluded.at_time, days = excluded.days;
  return true;
end;
$$;

-- runs every 10 minutes at :05, :15 …; picks reminders due in the next 10 minutes (sent by notify-flush at :00/:10 …)
drop function if exists public.study_remind();
create or replace function public.study_remind(p_at timestamptz default now())   -- p_at only for tests
returns int language plpgsql security definer set search_path = '' as $$
declare loc timestamp := p_at at time zone 'Asia/Samarkand'; d date := (p_at at time zone 'Asia/Samarkand')::date;
        bit int := extract(isodow from (p_at at time zone 'Asia/Samarkand'))::int - 1; n int;
begin
  with due as (
    select r.user_id from public.study_reminders r
     where r.at_time >= loc::time and r.at_time < (loc + interval '10 minutes')::time
       and (r.days & (1 << bit)) <> 0 and (r.last_sent is null or r.last_sent < d)
       and exists (select 1 from public.telegram_links t where t.profile_id = r.user_id)
       and not exists (select 1 from public.study_sync s where s.user_id = r.user_id
             and coalesce((s.data #>> array['log', to_char(d, 'YYYY-MM-DD'), 'n'])::numeric, 0)
                 >= greatest(1, coalesce(case when (s.data #>> '{cfg,goal}') ~ '^\d{1,2}$' then (s.data #>> '{cfg,goal}')::int end, 4)))),
  upd as (update public.study_reminders r set last_sent = d from due where r.user_id = due.user_id returning r.user_id)
  insert into public.notifications (user_id, kind, title, body, link)
  select u.user_id, 'study', '🍅 Oqıw waqtı! · Время учиться! · O‘qish vaqti!',
         'Búgingi pomodorolarıńızdı baslań. · Начните сегодняшние помидоры. · Bugungi pomodorolaringizni boshlang.', '/study/'
    from upd u;
  get diagnostics n = row_count;
  return n;
end;
$$;
revoke all on function public.study_remind(timestamptz) from public, anon, authenticated;

do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'study-remind';
    perform cron.schedule('study-remind', '5-55/10 1-16 * * *', 'select public.study_remind()');   -- UTC 01–16 = 06:05–21:55 Tashkent
  end if;
end $$;

-- ---------- 3. staff view ----------
create or replace function public.study_staff_overview(p_class text default null)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare d date := (now() at time zone 'Asia/Samarkand')::date; w text := to_char(d - 6, 'YYYY-MM-DD'); t text := to_char(d, 'YYYY-MM-DD');
        ws timestamptz := public.study_since('week'); res jsonb;
begin
  if not public.is_staff() then raise exception 'not_staff'; end if;
  with st as (
    select p.full_name n, coalesce(p.class_name, '') c, s.updated_at,
           (select coalesce(sum(public.study_day_min(e.value)), 0) from jsonb_each(coalesce(s.data -> 'log', '{}')) e where e.key >= w and e.key <= t)::int m7,
           (select count(*) from jsonb_each(coalesce(s.data -> 'log', '{}')) e where e.key >= w and e.key <= t and public.study_day_min(e.value) > 0)::int d7,
           public.study_day_min(s.data -> 'log' -> t) m0,
           (select max(e.key) from jsonb_each(coalesce(s.data -> 'log', '{}')) e where public.study_day_min(e.value) > 0) last
      from public.study_sync s join public.profiles p on p.id = s.user_id
     where p.role = 'student' and (p_class is null or p_class = '' or p.class_name = p_class))
  select jsonb_build_object(
    'students', coalesce((select jsonb_agg(jsonb_build_object('n', n, 'c', c, 'm7', m7, 'd7', d7, 'm0', m0, 'last', last) order by m7 desc, n) from st), '[]'),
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

-- ---------- 4. study rooms: reactions, minutes per person, host hand-over, kept rooms ----------
alter table public.study_room_people add column if not exists mins int not null default 0;
alter table public.study_rooms add column if not exists keep boolean not null default false;
alter table public.study_rooms add column if not exists hand_to text;      -- md5 of the device that will become host
alter table public.study_rooms add column if not exists hand_key text;     -- its new host key, given to that device once

create table if not exists public.study_room_reacts (
  id bigint generated always as identity primary key,
  code text not null references public.study_rooms (code) on delete cascade,
  device text not null,
  emoji text not null check (emoji in ('👍', '🔥', '💪', '👏', '🍅')),
  at timestamptz not null default now()
);
create index if not exists study_room_reacts_idx on public.study_room_reacts (code, at desc);
alter table public.study_room_reacts enable row level security;
revoke all on public.study_room_reacts from anon, authenticated;

-- focus → break also adds the focus minutes to everyone present (seen in the last 90 s)
create or replace function public.study_room_tick(p_code text)
returns void language plpgsql security definer set search_path = '' as $$
declare r public.study_rooms%rowtype;
begin
  select * into r from public.study_rooms where code = p_code for update;
  if not found or r.paused or r.mode = 'idle' or r.ends_at > now() then return; end if;
  if r.mode = 'focus' then
    update public.study_room_people set mins = mins + r.f where code = p_code and seen_at > now() - interval '90 seconds';
    r.round := r.round + 1;
    r.dur_ms := (case when r.round % 4 = 0 then r.l else r.b end) * 60000;
    r.ends_at := r.ends_at + make_interval(secs => r.dur_ms / 1000);
    r.mode := 'break';
  end if;
  if r.mode = 'break' and r.ends_at <= now() then r.mode := 'idle'; r.ends_at := null; r.dur_ms := 0; end if;
  update public.study_rooms set mode = r.mode, round = r.round, dur_ms = r.dur_ms, ends_at = r.ends_at, updated_at = now()
   where code = p_code;
end;
$$;

create or replace function public.study_room_get(p_code text, p_device text default null, p_name text default null, p_cls text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare r public.study_rooms%rowtype;
        v_code text := upper(trim(coalesce(p_code, '')));
        v_name text := left(trim(regexp_replace(coalesce(p_name, ''), '\s+', ' ', 'g')), 40);
        v_cls text := coalesce(p_cls, 'guest');
        v_dev text := case when char_length(coalesce(p_device, '')) between 16 and 64 then md5('study-room-dev:' || p_device) end;
        v_key text;
begin
  perform public.study_room_tick(v_code);
  select * into r from public.study_rooms where code = v_code;
  if not found then return jsonb_build_object('ok', false); end if;
  if not (v_cls = 'guest' or v_cls ~ '^(5|6|7|8|9|10|11)-[A-D]$') then v_cls := 'guest'; end if;
  if v_dev is not null and char_length(v_name) >= 2 and v_name !~* '(https?://|www\.|t\.me/|@)' then
    if exists (select 1 from public.study_room_people where code = v_code and device = v_dev)
       or (select count(*) from public.study_room_people where code = v_code and seen_at > now() - interval '30 seconds') < 80 then
      insert into public.study_room_people (code, device, name, cls) values (v_code, v_dev, v_name, v_cls)
      on conflict (code, device) do update set name = excluded.name, cls = excluded.cls, seen_at = now();
    end if;
  end if;
  -- host hand-over: the chosen device collects its new key once
  if v_dev is not null and r.hand_to = v_dev and r.hand_key is not null then
    v_key := r.hand_key;
    update public.study_rooms set host_hash = md5('study-room-host:' || r.hand_key), hand_to = null, hand_key = null, updated_at = now() where code = v_code;
  end if;
  delete from public.study_room_reacts where code = v_code and at < now() - interval '1 minute';
  return jsonb_build_object('ok', true, 'code', r.code, 'title', r.title, 'f', r.f, 'b', r.b, 'l', r.l, 'keep', r.keep,
    'mode', r.mode, 'dur', r.dur_ms, 'paused', r.paused, 'left', r.left_ms, 'round', r.round,
    'ends', case when r.ends_at is null then null else round(extract(epoch from r.ends_at) * 1000) end,
    'now', round(extract(epoch from now()) * 1000), 'hostkey', v_key,
    'people', coalesce((select jsonb_agg(jsonb_build_object('n', p.name, 'c', p.cls, 'm', p.mins, 'id', left(p.device, 10), 'me', p.device = v_dev) order by p.cls, p.name)
                          from public.study_room_people p where p.code = v_code and p.seen_at > now() - interval '30 seconds'), '[]'::jsonb),
    'top', coalesce((select jsonb_agg(jsonb_build_object('n', q.name, 'c', q.cls, 'm', q.mins) order by q.mins desc, q.name)
                       from (select name, cls, mins from public.study_room_people where code = v_code and mins > 0 order by mins desc limit 10) q), '[]'::jsonb),
    'reacts', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'e', x.emoji) order by x.id)
                          from public.study_room_reacts x where x.code = v_code and x.at > now() - interval '15 seconds'), '[]'::jsonb));
end;
$$;

create or replace function public.study_room_react(p_code text, p_device text, p_emoji text)
returns boolean language plpgsql security definer set search_path = '' as $$
declare v_code text := upper(trim(coalesce(p_code, ''))); v_dev text := md5('study-room-dev:' || coalesce(p_device, ''));
begin
  if char_length(coalesce(p_device, '')) not between 16 and 64 or p_emoji not in ('👍', '🔥', '💪', '👏', '🍅') then raise exception 'bad'; end if;
  if not exists (select 1 from public.study_room_people where code = v_code and device = v_dev and seen_at > now() - interval '60 seconds') then raise exception 'not_in_room'; end if;
  if exists (select 1 from public.study_room_reacts where code = v_code and device = v_dev and at > now() - interval '2 seconds') then return false; end if;
  insert into public.study_room_reacts (code, device, emoji) values (v_code, v_dev, p_emoji);
  return true;
end;
$$;

-- 12-hour clean-up now skips kept rooms; kept rooms go after 30 days without use
create or replace function public.study_room_create(p_title text, p_key text, p_f int default 25, p_b int default 5, p_l int default 15)
returns text language plpgsql security definer set search_path = '' as $$
declare v_title text := left(trim(regexp_replace(coalesce(p_title, ''), '\s+', ' ', 'g')), 60);
        v_code text; a text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; i int; tries int := 0;
begin
  if char_length(coalesce(p_key, '')) < 20 then raise exception 'bad_key'; end if;
  if char_length(v_title) < 2 or v_title ~* '(https?://|www\.|t\.me/|@)' then raise exception 'bad_title'; end if;
  if p_f not between 5 and 90 or p_b not between 1 and 30 or p_l not between 5 and 60 then raise exception 'bad_minutes'; end if;
  if (select count(*) from public.study_rooms where created_at > now() - interval '1 minute') >= 20 then raise exception 'busy'; end if;
  delete from public.study_rooms where (not keep and updated_at < now() - interval '12 hours') or updated_at < now() - interval '30 days';
  loop
    v_code := '';
    for i in 1..6 loop v_code := v_code || substr(a, 1 + floor(random() * length(a))::int, 1); end loop;
    exit when not exists (select 1 from public.study_rooms where code = v_code);
    tries := tries + 1; if tries > 20 then raise exception 'busy'; end if;
  end loop;
  insert into public.study_rooms (code, title, host_hash, f, b, l) values (v_code, v_title, md5('study-room-host:' || p_key), p_f, p_b, p_l);
  return v_code;
end;
$$;

-- host controls: start | pause | resume | skip | reset | close | keep | unkeep | hand:<person id>
create or replace function public.study_room_control(p_code text, p_key text, p_action text)
returns boolean language plpgsql security definer set search_path = '' as $$
declare r public.study_rooms%rowtype; v_code text := upper(trim(coalesce(p_code, ''))); v_to text;
begin
  perform public.study_room_tick(v_code);
  select * into r from public.study_rooms where code = v_code for update;
  if not found then raise exception 'not_found'; end if;
  if r.host_hash <> md5('study-room-host:' || coalesce(p_key, '')) then raise exception 'not_host'; end if;
  if p_action = 'close' then delete from public.study_rooms where code = v_code; return true; end if;
  if p_action like 'hand:%' then
    select device into v_to from public.study_room_people
     where code = v_code and left(device, 10) = substr(p_action, 6) and seen_at > now() - interval '60 seconds' limit 1;
    if v_to is null then raise exception 'not_in_room'; end if;
    -- the old key keeps working until the new host's phone collects its key (a few seconds), so a room is never left without a host
    update public.study_rooms set hand_to = v_to, hand_key = replace(gen_random_uuid()::text, '-', '') || replace(gen_random_uuid()::text, '-', ''),
           updated_at = now() where code = v_code;
    return true;
  end if;
  if p_action in ('keep', 'unkeep') then
    if not public.is_staff() then raise exception 'not_staff'; end if;
    update public.study_rooms set keep = (p_action = 'keep'), updated_at = now() where code = v_code;
    return true;
  end if;
  if p_action = 'start' and r.mode = 'idle' then
    update public.study_rooms set mode = 'focus', dur_ms = f * 60000, ends_at = now() + make_interval(mins => f), paused = false, updated_at = now() where code = v_code;
  elsif p_action = 'pause' and r.mode <> 'idle' and not r.paused then
    update public.study_rooms set paused = true, left_ms = greatest(0, round(extract(epoch from (ends_at - now())) * 1000))::int, updated_at = now() where code = v_code;
  elsif p_action = 'resume' and r.paused then
    update public.study_rooms set paused = false, ends_at = now() + make_interval(secs => left_ms / 1000.0), updated_at = now() where code = v_code;
  elsif p_action = 'skip' and r.mode = 'focus' then
    update public.study_rooms set mode = 'break', paused = false, dur_ms = b * 60000, ends_at = now() + make_interval(mins => b), updated_at = now() where code = v_code;
  elsif p_action = 'skip' and r.mode = 'break' then
    update public.study_rooms set mode = 'idle', paused = false, dur_ms = 0, ends_at = null, updated_at = now() where code = v_code;
  elsif p_action = 'reset' then
    update public.study_rooms set mode = 'idle', paused = false, dur_ms = 0, ends_at = null, round = 0, updated_at = now() where code = v_code;
  end if;
  return true;
end;
$$;

revoke all on function public.study_sync_get(), public.study_sync_put(jsonb), public.study_reminder_get(), public.study_reminder_set(text, int),
  public.study_staff_overview(text) from public, anon;
grant execute on function public.study_sync_get(), public.study_sync_put(jsonb), public.study_reminder_get(), public.study_reminder_set(text, int),
  public.study_staff_overview(text) to authenticated;
revoke all on function public.study_room_react(text, text, text) from public;
grant execute on function public.study_room_react(text, text, text), public.study_room_get(text, text, text, text),
  public.study_room_create(text, text, int, int, int), public.study_room_control(text, text, text) to anon, authenticated;
