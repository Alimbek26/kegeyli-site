-- =====================================================================
-- Kegeyli site · STUDY ROOMS (public page study/, "Study room" tab)
-- Run after 45-study-board.sql (Supabase → SQL Editor → paste → Run). Safe to run again.
-- Adds 2 tables; changes no existing data.
--
-- A teacher or student creates a room (no login) and gets a 6-letter code; others join with the code and
-- everyone sees the same Pomodoro timer. Only the creator's phone (it keeps a secret host key; only its
-- md5 is stored) can start, pause, skip, reset or close the room. Everyone's name + class is shown while
-- their page is open (seen in the last 30 s). Rooms are deleted 12 hours after their last change.
-- The page reads and writes only through the functions below; the tables have no grants.
-- =====================================================================
create table if not exists public.study_rooms (
  code text primary key check (code ~ '^[A-Z2-9]{6}$'),
  title text not null check (char_length(title) between 2 and 60),
  host_hash text not null,
  f smallint not null default 25 check (f between 5 and 90),
  b smallint not null default 5 check (b between 1 and 30),
  l smallint not null default 15 check (l between 5 and 60),
  mode text not null default 'idle' check (mode in ('idle', 'focus', 'break')),
  dur_ms int not null default 0,
  ends_at timestamptz,
  paused boolean not null default false,
  left_ms int not null default 0,
  round int not null default 0,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists study_rooms_updated_idx on public.study_rooms (updated_at);

create table if not exists public.study_room_people (
  code text not null references public.study_rooms (code) on delete cascade,
  device text not null,
  name text not null check (char_length(name) between 2 and 40),
  cls text not null check (cls = 'guest' or cls ~ '^(5|6|7|8|9|10|11)-[A-D]$'),
  seen_at timestamptz not null default now(),
  primary key (code, device)
);

alter table public.study_rooms enable row level security;
alter table public.study_room_people enable row level security;
revoke all on public.study_rooms, public.study_room_people from anon, authenticated;

-- move a room forward if its time ran out: focus → break (round + 1, long break every 4th) → idle
create or replace function public.study_room_tick(p_code text)
returns void language plpgsql security definer set search_path = '' as $$
declare r public.study_rooms%rowtype;
begin
  select * into r from public.study_rooms where code = p_code for update;
  if not found or r.paused or r.mode = 'idle' or r.ends_at > now() then return; end if;
  if r.mode = 'focus' then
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

-- room state for the page (also marks this device as present)
create or replace function public.study_room_get(p_code text, p_device text default null, p_name text default null, p_cls text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare r public.study_rooms%rowtype;
        v_code text := upper(trim(coalesce(p_code, '')));
        v_name text := left(trim(regexp_replace(coalesce(p_name, ''), '\s+', ' ', 'g')), 40);
        v_cls text := coalesce(p_cls, 'guest');
begin
  perform public.study_room_tick(v_code);
  select * into r from public.study_rooms where code = v_code;
  if not found then return jsonb_build_object('ok', false); end if;
  if not (v_cls = 'guest' or v_cls ~ '^(5|6|7|8|9|10|11)-[A-D]$') then v_cls := 'guest'; end if;
  if char_length(coalesce(p_device, '')) between 16 and 64 and char_length(v_name) >= 2
     and v_name !~* '(https?://|www\.|t\.me/|@)' then
    if exists (select 1 from public.study_room_people where code = v_code and device = md5('study-room-dev:' || p_device))
       or (select count(*) from public.study_room_people where code = v_code and seen_at > now() - interval '30 seconds') < 80 then
      insert into public.study_room_people (code, device, name, cls) values (v_code, md5('study-room-dev:' || p_device), v_name, v_cls)
      on conflict (code, device) do update set name = excluded.name, cls = excluded.cls, seen_at = now();
    end if;
  end if;
  return jsonb_build_object('ok', true, 'code', r.code, 'title', r.title, 'f', r.f, 'b', r.b, 'l', r.l,
    'mode', r.mode, 'dur', r.dur_ms, 'paused', r.paused, 'left', r.left_ms, 'round', r.round,
    'ends', case when r.ends_at is null then null else round(extract(epoch from r.ends_at) * 1000) end,
    'now', round(extract(epoch from now()) * 1000),
    'people', coalesce((select jsonb_agg(jsonb_build_object('n', p.name, 'c', p.cls) order by p.cls, p.name)
                          from public.study_room_people p where p.code = v_code and p.seen_at > now() - interval '30 seconds'), '[]'::jsonb));
end;
$$;

-- create a room; p_key is a long random secret kept on the creator's phone
create or replace function public.study_room_create(p_title text, p_key text, p_f int default 25, p_b int default 5, p_l int default 15)
returns text language plpgsql security definer set search_path = '' as $$
declare v_title text := left(trim(regexp_replace(coalesce(p_title, ''), '\s+', ' ', 'g')), 60);
        v_code text; a text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; i int; tries int := 0;
begin
  if char_length(coalesce(p_key, '')) < 20 then raise exception 'bad_key'; end if;
  if char_length(v_title) < 2 or v_title ~* '(https?://|www\.|t\.me/|@)' then raise exception 'bad_title'; end if;
  if p_f not between 5 and 90 or p_b not between 1 and 30 or p_l not between 5 and 60 then raise exception 'bad_minutes'; end if;
  if (select count(*) from public.study_rooms where created_at > now() - interval '1 minute') >= 20 then raise exception 'busy'; end if;
  delete from public.study_rooms where updated_at < now() - interval '12 hours';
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

-- host controls: start | pause | resume | skip | reset | close
create or replace function public.study_room_control(p_code text, p_key text, p_action text)
returns boolean language plpgsql security definer set search_path = '' as $$
declare r public.study_rooms%rowtype; v_code text := upper(trim(coalesce(p_code, '')));
begin
  perform public.study_room_tick(v_code);
  select * into r from public.study_rooms where code = v_code for update;
  if not found then raise exception 'not_found'; end if;
  if r.host_hash <> md5('study-room-host:' || coalesce(p_key, '')) then raise exception 'not_host'; end if;
  if p_action = 'close' then delete from public.study_rooms where code = v_code; return true; end if;
  if p_action = 'start' and r.mode = 'idle' then
    update public.study_rooms set mode = 'focus', dur_ms = f * 60000, ends_at = now() + make_interval(mins => f), paused = false, updated_at = now() where code = v_code;
  elsif p_action = 'pause' and r.mode <> 'idle' and not r.paused then
    update public.study_rooms set paused = true, left_ms = greatest(0, round(extract(epoch from (ends_at - now())) * 1000))::int, updated_at = now() where code = v_code;
  elsif p_action = 'resume' and r.paused then
    update public.study_rooms set paused = false, ends_at = now() + make_interval(secs => left_ms / 1000.0), updated_at = now() where code = v_code;
  elsif p_action = 'skip' and r.mode = 'focus' then
    -- skipping a focus block doesn't count it as a finished pomodoro
    update public.study_rooms set mode = 'break', paused = false, dur_ms = b * 60000, ends_at = now() + make_interval(mins => b), updated_at = now() where code = v_code;
  elsif p_action = 'skip' and r.mode = 'break' then
    update public.study_rooms set mode = 'idle', paused = false, dur_ms = 0, ends_at = null, updated_at = now() where code = v_code;
  elsif p_action = 'reset' then
    update public.study_rooms set mode = 'idle', paused = false, dur_ms = 0, ends_at = null, round = 0, updated_at = now() where code = v_code;
  end if;
  return true;
end;
$$;

revoke all on function public.study_room_tick(text) from public, anon, authenticated;
revoke all on function public.study_room_get(text, text, text, text), public.study_room_create(text, text, int, int, int), public.study_room_control(text, text, text) from public;
grant execute on function public.study_room_get(text, text, text, text), public.study_room_create(text, text, int, int, int), public.study_room_control(text, text, text) to anon, authenticated;
