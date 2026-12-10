-- =====================================================================
-- Kegeyli site · CHESS, PART 2 (games/chess/): daily puzzle, tournaments, Telegram notice for challenges
-- Run once in Supabase → SQL Editor, after 72-chess.sql. Safe to run again. New tables: chess_puzzles,
-- chess_puzzle_runs, chess_tours, chess_tour_players; one new column chess_games.tour_id. Nothing is deleted.
-- It replaces five functions of 72 (chess_row, chess_finish, chess_flag_if_late, chess_resign, chess_new) and two of 63
-- (notify_group, set_my_tg_muted): if you ever run 72 or 63 again, run this file again after them.
--
--  · Daily puzzle: the answers stay in the database (table without rights); the page sends one move at a time to
--    chess_puzzle_move(), so nobody can read the solution from the page. Everyone may solve; members get points
--    (3 = no mistake, 2 = one mistake, 1 = more) and a streak (days in a row). Older puzzles are free practice.
--  · Tournaments ("arena"): admins and teachers create them; players press Play and are paired automatically with
--    somebody who is also waiting; win 1, draw ½. Games are ordinary rated games (72), so the referee checks them.
--    A player who does not make the first move within 45 seconds, or leaves at once, loses that game (no rating change).
--  · Notice: a personal challenge makes a portal notification (kind chess_challenge → Telegram for members who
--    connected it); a new notice group "chess" can be muted on the profile page.
-- Needs 01, 03, 20 (notifications), 63, 72.
-- =====================================================================

-- ===== A. NOTICES =====
create or replace function public.notify_group(p_kind text)
returns text language sql immutable set search_path = '' as $$
  select case
    when p_kind like 'task\_%' or p_kind like 'report\_%' then 'tasks'
    when p_kind like 'uni\_%' then 'university'
    when p_kind like 'library\_%' or p_kind like 'lib\_%' then 'library'
    when p_kind like 'blog\_%' or p_kind like 'forum\_%' or p_kind like 'chat\_%' then 'community'
    when p_kind like 'psy\_%' then 'psych'
    when p_kind like 'obs\_%' then 'observe'
    when p_kind like 'cert\_%' then 'certs'
    when p_kind like 'reg\_%' then 'admin'
    when p_kind like 'chess\_%' then 'chess'
    else 'other' end
$$;

create or replace function public.set_my_tg_muted(p_groups text[])
returns text[] language plpgsql security definer set search_path = '' as $$
declare g text[];
begin
  if (select auth.uid()) is null then raise exception 'Please log in first'; end if;
  select coalesce(array_agg(distinct x order by x), '{}') into g
    from unnest(coalesce(p_groups, '{}')) x
   where x in ('tasks', 'university', 'library', 'community', 'psych', 'observe', 'certs', 'admin', 'chess');
  update public.profiles set tg_muted = g where id = (select auth.uid());
  return g;
end $$;
revoke all on function public.set_my_tg_muted(text[]) from public, anon;
grant execute on function public.set_my_tg_muted(text[]) to authenticated;

-- ===== B. TOURNAMENTS: tables =====
create table if not exists public.chess_tours (
  id uuid primary key default gen_random_uuid(),
  name text not null check (char_length(name) between 3 and 60),
  created_by uuid references public.profiles (id) on delete set null,
  starts_at timestamptz not null,
  minutes int not null check (minutes in (20, 30, 45, 60, 90)),
  base_s int not null check (base_s in (180, 300, 600)),
  inc_s int not null default 0 check (inc_s in (0, 2)),
  cancelled boolean not null default false,
  created_at timestamptz not null default now()
);
create index if not exists chess_tours_starts_idx on public.chess_tours (starts_at desc);
create table if not exists public.chess_tour_players (
  tour_id uuid not null references public.chess_tours (id) on delete cascade,
  profile_id uuid not null references public.profiles (id) on delete cascade,
  score numeric(5,1) not null default 0,
  games int not null default 0,
  wins int not null default 0,
  waiting boolean not null default false,
  seen_at timestamptz,
  last_opp uuid,
  joined_at timestamptz not null default now(),
  primary key (tour_id, profile_id)
);
alter table public.chess_games add column if not exists tour_id uuid references public.chess_tours (id) on delete set null;
create index if not exists chess_games_tour_idx on public.chess_games (tour_id) where tour_id is not null;

alter table public.chess_tours enable row level security;
alter table public.chess_tour_players enable row level security;
revoke all on public.chess_tours, public.chess_tour_players from anon, authenticated;      -- only through the functions below

-- ===== C. PUZZLES: tables =====
create table if not exists public.chess_puzzles (
  n int primary key,
  fen text not null,
  sol text not null,          -- "solver defender solver …" (the page never gets this column)
  mate int not null check (mate between 1 and 3)
);
create table if not exists public.chess_puzzle_runs (
  profile_id uuid not null references public.profiles (id) on delete cascade,
  day date not null,
  step int not null default 0,
  mistakes int not null default 0,
  gave_up boolean not null default false,
  started_at timestamptz not null default now(),
  solved_at timestamptz,
  primary key (profile_id, day)
);
create index if not exists chess_puzzle_runs_day_idx on public.chess_puzzle_runs (day) where solved_at is not null;
alter table public.chess_puzzles enable row level security;
alter table public.chess_puzzle_runs enable row level security;
revoke all on public.chess_puzzles, public.chess_puzzle_runs from anon, authenticated;

-- ===== D. Functions of 72, with tournaments added =====
create or replace function public.chess_row(g public.chess_games)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', g.id, 'status', g.status, 'host', g.host, 'host_color', g.host_color, 'invited', g.invited,
    'white', public.chess_who(g.white), 'black', public.chess_who(g.black), 'host_who', public.chess_who(g.host),
    'base', g.base_s, 'inc', g.inc_s, 'rated', g.rated, 'moves', g.moves, 'ply', g.ply,
    'w_ms', g.w_ms, 'b_ms', g.b_ms,
    'spent', case when g.status = 'live' then greatest(0, floor(extract(epoch from clock_timestamp() - g.turn_at) * 1000))::int else 0 end,
    'draw_by', g.draw_by, 'result', g.result, 'reason', g.reason,
    'w_rating', g.w_rating, 'b_rating', g.b_rating, 'w_delta', g.w_delta, 'b_delta', g.b_delta,
    'started_at', g.started_at, 'ended_at', g.ended_at, 'tour', g.tour_id)
$$;

create or replace function public.chess_finish(p_id uuid, p_result text, p_reason text)
returns void language plpgsql security definer set search_path = '' as $$
declare g public.chess_games%rowtype; rw int; rb int; gw int; gb int; sw numeric; ew numeric; nw int; nb int;
begin
  select * into g from public.chess_games where id = p_id for update;
  if not found or g.status <> 'live' then return; end if;
  sw := case p_result when '1-0' then 1 when '0-1' then 0 else 0.5 end;
  if g.rated and g.white is not null and g.black is not null then
    insert into public.chess_players (profile_id) values (g.white), (g.black) on conflict do nothing;
    perform 1 from public.chess_players where profile_id in (g.white, g.black) order by profile_id for update;
    select rating, games into rw, gw from public.chess_players where profile_id = g.white;
    select rating, games into rb, gb from public.chess_players where profile_id = g.black;
    ew := 1 / (1 + power(10::numeric, (rb - rw) / 400.0));
    nw := greatest(100, rw + round((case when gw < 20 then 40 else 20 end) * (sw - ew))::int);
    nb := greatest(100, rb + round((case when gb < 20 then 40 else 20 end) * (ew - sw))::int);
    update public.chess_players set rating = nw, peak = greatest(peak, nw), games = games + 1, wins = wins + (sw = 1)::int,
           draws = draws + (sw = 0.5)::int, losses = losses + (sw = 0)::int, updated_at = now() where profile_id = g.white;
    update public.chess_players set rating = nb, peak = greatest(peak, nb), games = games + 1, wins = wins + (sw = 0)::int,
           draws = draws + (sw = 0.5)::int, losses = losses + (sw = 1)::int, updated_at = now() where profile_id = g.black;
    g.w_delta := nw - rw; g.b_delta := nb - rb;
  end if;
  update public.chess_games set status = 'done', result = p_result, reason = p_reason, ended_at = now(), draw_by = null,
         w_delta = g.w_delta, b_delta = g.b_delta where id = p_id;
  -- tournament points: win 1, draw ½ (the game counts when it STARTED inside the tournament)
  if g.tour_id is not null and exists (select 1 from public.chess_tours where id = g.tour_id and not cancelled) then
    update public.chess_tour_players set score = score + sw, games = games + 1, wins = wins + (sw = 1)::int where tour_id = g.tour_id and profile_id = g.white;
    update public.chess_tour_players set score = score + (1 - sw), games = games + 1, wins = wins + (sw = 0)::int where tour_id = g.tour_id and profile_id = g.black;
  end if;
end;
$$;

create or replace function public.chess_flag_if_late(p_id uuid)
returns void language plpgsql security definer set search_path = '' as $$
declare g public.chess_games%rowtype; spent numeric; left_ms numeric;
begin
  select * into g from public.chess_games where id = p_id for update;
  if not found or g.status <> 'live' then return; end if;
  spent := extract(epoch from clock_timestamp() - g.turn_at) * 1000;
  left_ms := (case when g.ply % 2 = 0 then g.w_ms else g.b_ms end) - spent;
  if g.tour_id is not null and g.ply < 2 and spent > 45000 then      -- tournament: did not come to the board
    update public.chess_games set rated = false where id = p_id;
    perform public.chess_finish(p_id, case when g.ply % 2 = 0 then '0-1' else '1-0' end, 'noshow');
  elsif left_ms <= 0 then
    if g.ply < 2 then update public.chess_games set status = 'void', reason = 'aborted', ended_at = now() where id = p_id;
    else perform public.chess_finish(p_id, case when g.ply % 2 = 0 then '0-1' else '1-0' end, 'time'); end if;
  end if;
end;
$$;

create or replace function public.chess_resign(p_id uuid)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); g public.chess_games%rowtype;
begin
  select * into g from public.chess_games where id = p_id for update;
  if not found or me is null or me not in (g.white, g.black) then raise exception 'gone'; end if;
  if g.status = 'live' then
    if g.ply < 2 and g.tour_id is null then update public.chess_games set status = 'void', reason = 'aborted', ended_at = now() where id = p_id;
    else
      if g.ply < 2 then update public.chess_games set rated = false where id = p_id; end if;      -- tournament: leaving at once is a loss, without rating
      perform public.chess_finish(p_id, case when me = g.white then '0-1' else '1-0' end, 'resign');
    end if;
  end if;
  select * into g from public.chess_games where id = p_id;
  return public.chess_row(g);
end;
$$;

create or replace function public.chess_new(p_base int, p_inc int, p_color text default 'r', p_rated boolean default true, p_invite uuid default null)
returns uuid language plpgsql security definer set search_path = '' as $$
declare me uuid := public.chess_uid(); v uuid; nm text;
begin
  if (p_base, p_inc) not in ((180, 2), (300, 0), (600, 0), (900, 10)) then raise exception 'bad_time'; end if;
  if p_color not in ('w', 'b', 'r') then raise exception 'bad_color'; end if;
  if exists (select 1 from public.chess_games where status = 'live' and me in (white, black)) then raise exception 'busy'; end if;
  if (select count(*) from public.chess_games where host = me and created_at > now() - interval '1 minute') >= 6 then raise exception 'slow_down'; end if;
  if p_invite is not null and (p_invite = me or not exists (select 1 from public.profiles where id = p_invite and role in ('student', 'teacher', 'admin'))
     or exists (select 1 from public.chess_players where profile_id = p_invite and blocked)) then raise exception 'bad_invite'; end if;
  delete from public.chess_games where host = me and status = 'open';
  insert into public.chess_games (host, host_color, invited, base_s, inc_s, rated)
  values (me, p_color, p_invite, p_base, p_inc, coalesce(p_rated, true)) returning id into v;
  if p_invite is not null then      -- one notice per challenger and person in 10 minutes
    select coalesce(nullif(trim(full_name), ''), '—') into nm from public.profiles where id = me;
    if not exists (select 1 from public.notifications where user_id = p_invite and kind = 'chess_challenge' and title = nm and created_at > now() - interval '10 minutes') then
      insert into public.notifications (user_id, kind, title, body, link)
      values (p_invite, 'chess_challenge', nm, '♟ Shaxmat oynawǵa shaqıradı · Shaxmat o‘ynashga chaqiradi (' || (p_base / 60) || '+' || p_inc || ')', '../games/chess/?g=' || v);
    end if;
  end if;
  return v;
end;
$$;

-- ===== E. TOURNAMENTS: functions =====
-- planned | running | done | cancelled
create or replace function public.chess_tour_state(t public.chess_tours)
returns text language sql stable set search_path = '' as $$
  select case when t.cancelled then 'cancelled' when now() < t.starts_at then 'planned'
              when now() < t.starts_at + make_interval(mins => t.minutes) then 'running' else 'done' end
$$;

create or replace function public.chess_tour_new(p_name text, p_starts timestamptz, p_minutes int, p_base int, p_inc int)
returns uuid language plpgsql security definer set search_path = '' as $$
declare v uuid; nm text := left(trim(regexp_replace(coalesce(p_name, ''), '\s+', ' ', 'g')), 60);
begin
  if not public.is_staff() then raise exception 'staff_only'; end if;
  if char_length(nm) < 3 then raise exception 'bad_name'; end if;
  if p_starts is null or p_starts < now() - interval '2 minutes' or p_starts > now() + interval '90 days' then raise exception 'bad_start'; end if;
  if p_minutes not in (20, 30, 45, 60, 90) or (p_base, p_inc) not in ((180, 2), (300, 0), (600, 0)) then raise exception 'bad_time'; end if;
  if (select count(*) from public.chess_tours where created_at > now() - interval '1 hour' and created_by = (select auth.uid())) >= 10 then raise exception 'slow_down'; end if;
  insert into public.chess_tours (name, created_by, starts_at, minutes, base_s, inc_s)
  values (nm, (select auth.uid()), greatest(p_starts, now()), p_minutes, p_base, p_inc) returning id into v;
  return v;
end;
$$;

create or replace function public.chess_tour_cancel(p_id uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  update public.chess_tours set cancelled = true
   where id = p_id and (created_by = (select auth.uid()) or public.is_admin()) and now() < starts_at + make_interval(mins => minutes);
  if not found then raise exception 'not_allowed'; end if;
end;
$$;

create or replace function public.chess_tour_join(p_id uuid, p_on boolean default true)
returns void language plpgsql security definer set search_path = '' as $$
declare me uuid := public.chess_uid(); t public.chess_tours%rowtype;
begin
  select * into t from public.chess_tours where id = p_id;
  if not found or public.chess_tour_state(t) not in ('planned', 'running') then raise exception 'gone'; end if;
  if coalesce(p_on, true) then
    insert into public.chess_tour_players (tour_id, profile_id) values (p_id, me) on conflict do nothing;
    insert into public.chess_players (profile_id) values (me) on conflict do nothing;
  elsif public.chess_tour_state(t) = 'planned' then delete from public.chess_tour_players where tour_id = p_id and profile_id = me;
  else update public.chess_tour_players set waiting = false where tour_id = p_id and profile_id = me;
  end if;
end;
$$;

-- pairs p_me with somebody else who is waiting in the same tournament (not callable from the page)
create or replace function public.chess_tour_pair(p_tour uuid, p_me uuid)
returns uuid language plpgsql security definer set search_path = '' as $$
declare t public.chess_tours%rowtype; m public.chess_tour_players%rowtype; o public.chess_tour_players%rowtype; w uuid; b uuid; v uuid; r boolean;
begin
  select * into t from public.chess_tours where id = p_tour;
  if not found or public.chess_tour_state(t) <> 'running' then return null; end if;
  select * into m from public.chess_tour_players where tour_id = p_tour and profile_id = p_me and waiting for update skip locked;
  if not found then return null; end if;
  if exists (select 1 from public.chess_games where status = 'live' and p_me in (white, black))
     or exists (select 1 from public.chess_players where profile_id = p_me and blocked) then
    update public.chess_tour_players set waiting = false where tour_id = p_tour and profile_id = p_me; return null;
  end if;
  select p.* into o from public.chess_tour_players p
   where p.tour_id = p_tour and p.profile_id <> p_me and p.waiting and p.seen_at > now() - interval '12 seconds'
     and not exists (select 1 from public.chess_games g where g.status = 'live' and p.profile_id in (g.white, g.black))
     and not exists (select 1 from public.chess_players c where c.profile_id = p.profile_id and c.blocked)
   order by (p.profile_id = m.last_opp) asc nulls first, abs(p.score - m.score), p.seen_at
   limit 1 for update skip locked;
  if not found then return null; end if;
  if random() < 0.5 then w := p_me; b := o.profile_id; else w := o.profile_id; b := p_me; end if;
  r := (select count(*) from public.chess_games where status = 'done' and rated and ended_at > now() - interval '24 hours'
         and ((white = w and black = b) or (white = b and black = w))) < 3;
  insert into public.chess_players (profile_id) values (w), (b) on conflict do nothing;
  delete from public.chess_games where status = 'open' and host in (w, b);
  insert into public.chess_games (host, host_color, white, black, base_s, inc_s, rated, status, w_ms, b_ms, turn_at, started_at, w_rating, b_rating, tour_id)
  values (w, 'w', w, b, t.base_s, t.inc_s, r, 'live', t.base_s * 1000, t.base_s * 1000, clock_timestamp(), now(),
          (select rating from public.chess_players where profile_id = w), (select rating from public.chess_players where profile_id = b), p_tour)
  returning id into v;
  update public.chess_tour_players set waiting = false, last_opp = case when profile_id = p_me then o.profile_id else p_me end
   where tour_id = p_tour and profile_id in (p_me, o.profile_id);
  return v;
end;
$$;

-- class against class inside one tournament: the three best scores of every class
create or replace function public.chess_tour_classes(p_id uuid)
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('cls', x.cls, 'pts', x.pts, 'players', x.n) order by x.pts desc, x.cls), '[]'::jsonb) from (
    select q.cls, sum(q.score) filter (where q.rk <= 3) as pts, count(*) as n from (
      select trim(p.class_name) as cls, tp.score, row_number() over (partition by trim(p.class_name) order by tp.score desc, tp.games) as rk
        from public.chess_tour_players tp join public.profiles p on p.id = tp.profile_id
       where tp.tour_id = p_id and p.role = 'student' and nullif(trim(p.class_name), '') is not null) q
     group by q.cls) x
$$;

create or replace function public.chess_tour_table(p_id uuid, p_limit int default 100)
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(x.j order by x.score desc, x.wins desc, x.games, x.name), '[]'::jsonb) from (
    select tp.score, tp.wins, tp.games, coalesce(nullif(trim(p.full_name), ''), '—') as name,
           jsonb_build_object('id', p.id, 'name', coalesce(nullif(trim(p.full_name), ''), '—'),
             'cls', case when p.role = 'student' then coalesce(nullif(trim(p.class_name), ''), 'student') else p.role end,
             'score', tp.score, 'games', tp.games, 'wins', tp.wins, 'rating', coalesce(c.rating, 1200),
             'playing', exists (select 1 from public.chess_games g where g.status = 'live' and g.tour_id = p_id and p.id in (g.white, g.black)),
             'waiting', tp.waiting and tp.seen_at > now() - interval '12 seconds') as j
      from public.chess_tour_players tp join public.profiles p on p.id = tp.profile_id left join public.chess_players c on c.profile_id = p.id
     where tp.tour_id = p_id order by tp.score desc, tp.wins desc, tp.games limit least(greatest(coalesce(p_limit, 100), 1), 200)) x
$$;

create or replace function public.chess_tour_head(t public.chess_tours)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', t.id, 'name', t.name, 'state', public.chess_tour_state(t), 'starts_at', t.starts_at, 'minutes', t.minutes,
    'base', t.base_s, 'inc', t.inc_s, 'by', (select coalesce(nullif(trim(full_name), ''), '—') from public.profiles where id = t.created_by),
    'starts_in', greatest(0, ceil(extract(epoch from t.starts_at - now())))::int,
    'left', greatest(0, ceil(extract(epoch from t.starts_at + make_interval(mins => t.minutes) - now())))::int,
    'players', (select count(*) from public.chess_tour_players where tour_id = t.id))
$$;

-- the tournament page for a member; a waiting player is paired here too (the page asks every few seconds)
create or replace function public.chess_tour(p_id uuid)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); t public.chess_tours%rowtype; m public.chess_tour_players%rowtype; r record; gid uuid;
begin
  if not public.is_member() then raise exception 'not_member'; end if;
  select * into t from public.chess_tours where id = p_id;
  if not found then return null; end if;
  for r in select id from public.chess_games where status = 'live' and tour_id = p_id
            and ((ply < 2 and clock_timestamp() - turn_at > interval '45 seconds')
              or (case when ply % 2 = 0 then w_ms else b_ms end) - extract(epoch from clock_timestamp() - turn_at) * 1000 < -1500) limit 20 loop
    perform public.chess_flag_if_late(r.id);
  end loop;
  update public.chess_tour_players set seen_at = now() where tour_id = p_id and profile_id = me returning * into m;
  if found and m.waiting then gid := public.chess_tour_pair(p_id, me); end if;
  if public.chess_tour_state(t) <> 'running' then update public.chess_tour_players set waiting = false where tour_id = p_id and profile_id = me and waiting; end if;
  select * into m from public.chess_tour_players where tour_id = p_id and profile_id = me;
  return public.chess_tour_head(t) || jsonb_build_object(
    'mine', t.created_by = me or public.is_admin(),
    'me', case when m.profile_id is null then null else jsonb_build_object('score', m.score, 'games', m.games, 'waiting', m.waiting,
            'game', (select id from public.chess_games where status = 'live' and me in (white, black) order by started_at desc limit 1)) end,
    'table', public.chess_tour_table(p_id), 'classes', public.chess_tour_classes(p_id),
    'live', coalesce((select jsonb_agg(jsonb_build_object('id', g.id, 'white', public.chess_who(g.white), 'black', public.chess_who(g.black)))
              from public.chess_games g where g.status = 'live' and g.tour_id = p_id), '[]'::jsonb));
end;
$$;

-- "I am ready for the next game" (p_on false = take a break)
create or replace function public.chess_tour_ready(p_id uuid, p_on boolean default true)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := public.chess_uid(); t public.chess_tours%rowtype;
begin
  select * into t from public.chess_tours where id = p_id;
  if not found then raise exception 'gone'; end if;
  if coalesce(p_on, true) and public.chess_tour_state(t) = 'running' then
    update public.chess_tour_players set waiting = true, seen_at = now() where tour_id = p_id and profile_id = me;
    if not found then raise exception 'not_joined'; end if;
  else update public.chess_tour_players set waiting = false where tour_id = p_id and profile_id = me;
  end if;
  return public.chess_tour(p_id);
end;
$$;

-- list for the lobby: running and planned first, then the last finished ones
create or replace function public.chess_tours_list()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare me uuid := (select auth.uid());
begin
  if not public.is_member() then raise exception 'not_member'; end if;
  return jsonb_build_object('staff', public.is_staff(), 'list', coalesce((select jsonb_agg(x.j) from (
    select public.chess_tour_head(t) || jsonb_build_object(
             'joined', exists (select 1 from public.chess_tour_players where tour_id = t.id and profile_id = me),
             'winner', case when public.chess_tour_state(t) = 'done' then public.chess_tour_table(t.id, 1) -> 0 -> 'name' end) as j
      from public.chess_tours t
     where not t.cancelled and t.starts_at > now() - interval '30 days'
     order by (public.chess_tour_state(t) = 'done'), case when public.chess_tour_state(t) = 'done' then null else t.starts_at end, t.starts_at desc
     limit 12) x), '[]'::jsonb));
end;
$$;

-- for every visitor: the tournament that is running, else the next one, else the last finished one (14 days)
create or replace function public.chess_tour_public()
returns jsonb language sql stable security definer set search_path = '' as $$
  select public.chess_tour_head(t) || jsonb_build_object('table', public.chess_tour_table(t.id, 20), 'classes', public.chess_tour_classes(t.id))
    from public.chess_tours t
   where not t.cancelled and t.starts_at > now() - interval '14 days'
   order by case public.chess_tour_state(t) when 'running' then 0 when 'planned' then 1 else 2 end,
            case when public.chess_tour_state(t) = 'planned' then t.starts_at end, t.starts_at desc
   limit 1
$$;

-- ===== F. PUZZLES: functions =====
create or replace function public.chess_puzzle_today()
returns date language sql stable set search_path = '' as $$ select (now() at time zone 'Asia/Tashkent')::date $$;

-- which puzzle belongs to a day (puzzle 1 = Monday 7 Dec 2026; the list repeats when it ends)
create or replace function public.chess_puzzle_no(p_day date)
returns int language sql stable security definer set search_path = '' as $$
  select case when p_day < date '2026-12-07' or (select count(*) from public.chess_puzzles) = 0 then null
              else 1 + ((p_day - date '2026-12-07') % (select count(*)::int from public.chess_puzzles)) end
$$;

create or replace function public.chess_puzzle_streak(p_who uuid)
returns int language plpgsql stable security definer set search_path = '' as $$
declare d date := public.chess_puzzle_today(); n int := 0;
begin
  if not exists (select 1 from public.chess_puzzle_runs where profile_id = p_who and day = d and solved_at is not null) then d := d - 1; end if;
  while exists (select 1 from public.chess_puzzle_runs where profile_id = p_who and day = d and solved_at is not null) loop n := n + 1; d := d - 1; end loop;
  return n;
end;
$$;

create or replace function public.chess_puzzle_points(p_mistakes int)
returns int language sql immutable set search_path = '' as $$ select case when p_mistakes = 0 then 3 when p_mistakes = 1 then 2 else 1 end $$;

-- the puzzle of a day (default today) WITHOUT its answer. A member opening today's puzzle starts their attempt.
create or replace function public.chess_puzzle(p_day date default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); td date := public.chess_puzzle_today(); d date := coalesce(p_day, td); z public.chess_puzzles%rowtype;
        r public.chess_puzzle_runs%rowtype; sol text[]; member boolean := public.is_member(); mine jsonb := null; shown int;
begin
  if d > td then d := td; end if;
  select * into z from public.chess_puzzles c where c.n = public.chess_puzzle_no(d);
  if not found then return null; end if;
  sol := string_to_array(z.sol, ' ');
  if member and d = td then
    insert into public.chess_puzzle_runs (profile_id, day) values (me, d) on conflict do nothing;
  end if;
  if member then select * into r from public.chess_puzzle_runs where profile_id = me and day = d; end if;
  if r.profile_id is not null then
    shown := case when r.solved_at is not null or r.gave_up then array_length(sol, 1) else least(2 * r.step, array_length(sol, 1)) end;
    mine := jsonb_build_object('step', r.step, 'mistakes', r.mistakes, 'solved', r.solved_at is not null, 'gave_up', r.gave_up,
              'points', case when r.solved_at is not null then public.chess_puzzle_points(r.mistakes) else 0 end,
              'played', array_to_string(sol[1:shown], ' '));
  end if;
  return jsonb_build_object('day', d, 'today', td, 'first', date '2026-12-07', 'no', (d - date '2026-12-07') + 1, 'fen', z.fen, 'mate', z.mate,
    'mine', mine, 'member', member,
    'streak', case when member then public.chess_puzzle_streak(me) end,
    'solvers', (select count(*) from public.chess_puzzle_runs where day = d and solved_at is not null));
end;
$$;

-- one move of the solver. p_step counts the solver's moves from 0. Answer: was it right, the defender's reply, finished?
create or replace function public.chess_puzzle_move(p_day date, p_step int, p_uci text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); td date := public.chess_puzzle_today(); z public.chess_puzzles%rowtype; sol text[]; len int;
        ok boolean; fin boolean; r public.chess_puzzle_runs%rowtype; pts int := null;
begin
  if p_day is null or p_day > td or p_step is null or p_step < 0 or p_uci is null or p_uci !~ '^[a-h][1-8][a-h][1-8][qrbn]?$' then raise exception 'bad_move'; end if;
  select * into z from public.chess_puzzles c where c.n = public.chess_puzzle_no(p_day);
  if not found then raise exception 'gone'; end if;
  sol := string_to_array(z.sol, ' '); len := array_length(sol, 1);
  if 2 * p_step + 1 > len then raise exception 'bad_move'; end if;
  ok := sol[2 * p_step + 1] = p_uci; fin := ok and 2 * p_step + 1 = len;
  if p_day = td and public.is_member() then
    select * into r from public.chess_puzzle_runs where profile_id = me and day = td for update;
    if found and r.solved_at is null and not r.gave_up and p_step = r.step then
      if ok then update public.chess_puzzle_runs set step = step + 1, solved_at = case when fin then now() end where profile_id = me and day = td;
      else update public.chess_puzzle_runs set mistakes = mistakes + 1 where profile_id = me and day = td; end if;
      if fin then pts := public.chess_puzzle_points(r.mistakes); end if;
    end if;
  end if;
  return jsonb_build_object('ok', ok, 'reply', case when ok and not fin then sol[2 * p_step + 2] end, 'done', fin, 'points', pts,
    'streak', case when pts is not null then public.chess_puzzle_streak(me) end);
end;
$$;

-- "show me the answer": free for older puzzles; today it ends a member's attempt without points
create or replace function public.chess_puzzle_show(p_day date)
returns text language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); td date := public.chess_puzzle_today(); z public.chess_puzzles%rowtype;
begin
  if p_day is null or p_day > td then raise exception 'gone'; end if;
  select * into z from public.chess_puzzles c where c.n = public.chess_puzzle_no(p_day);
  if not found then raise exception 'gone'; end if;
  if p_day = td and public.is_member() then
    update public.chess_puzzle_runs set gave_up = true where profile_id = me and day = td and solved_at is null;
  end if;
  return z.sol;
end;
$$;

-- puzzle leaderboard for every visitor. p_period: week | month | all
create or replace function public.chess_puzzle_top(p_period text default 'month', p_limit int default 50)
returns table (id uuid, name text, cls text, pts int, solved int, clean int, streak int)
language sql stable security definer set search_path = '' as $$
  select p.id, coalesce(nullif(trim(p.full_name), ''), '—'),
         case when p.role = 'student' then coalesce(nullif(trim(p.class_name), ''), 'student') else p.role end,
         t.pts::int, t.solved::int, t.clean::int, public.chess_puzzle_streak(p.id)
    from (select r.profile_id, sum(public.chess_puzzle_points(r.mistakes)) as pts, count(*) as solved, count(*) filter (where r.mistakes = 0) as clean
            from public.chess_puzzle_runs r
           where r.solved_at is not null and r.day >= (public.chess_since(p_period) at time zone 'Asia/Tashkent')::date group by r.profile_id) t
    join public.profiles p on p.id = t.profile_id
   where p.role in ('student', 'teacher', 'admin') and not exists (select 1 from public.chess_players c where c.profile_id = p.id and c.blocked)
   order by t.pts desc, t.clean desc, t.solved desc, 2 limit least(greatest(coalesce(p_limit, 50), 1), 100)
$$;

-- ===== G. Who may call what =====
revoke all on function public.chess_tour_state(public.chess_tours), public.chess_tour_new(text, timestamptz, int, int, int), public.chess_tour_cancel(uuid),
  public.chess_tour_join(uuid, boolean), public.chess_tour_pair(uuid, uuid), public.chess_tour_classes(uuid), public.chess_tour_table(uuid, int),
  public.chess_tour_head(public.chess_tours), public.chess_tour(uuid), public.chess_tour_ready(uuid, boolean), public.chess_tours_list(), public.chess_tour_public(),
  public.chess_puzzle_today(), public.chess_puzzle_no(date), public.chess_puzzle_streak(uuid), public.chess_puzzle_points(int), public.chess_puzzle(date),
  public.chess_puzzle_move(date, int, text), public.chess_puzzle_show(date), public.chess_puzzle_top(text, int),
  public.chess_row(public.chess_games), public.chess_finish(uuid, text, text), public.chess_flag_if_late(uuid), public.chess_resign(uuid),
  public.chess_new(int, int, text, boolean, uuid) from public, anon, authenticated;
grant execute on function public.chess_tour_new(text, timestamptz, int, int, int), public.chess_tour_cancel(uuid), public.chess_tour_join(uuid, boolean),
  public.chess_tour(uuid), public.chess_tour_ready(uuid, boolean), public.chess_tours_list(), public.chess_resign(uuid),
  public.chess_new(int, int, text, boolean, uuid) to authenticated;
grant execute on function public.chess_tour_public(), public.chess_puzzle_today(), public.chess_puzzle(date), public.chess_puzzle_move(date, int, text), public.chess_puzzle_show(date),
  public.chess_puzzle_top(text, int) to anon, authenticated;

-- ===== H. The puzzles (made by `node _src/chess_puzzles_make.js`, checked by the tests; do not edit by hand) =====
-- >>> puzzles
insert into public.chess_puzzles (n, fen, sol, mate) values
  (1, '2kr1bnr/pp2p1p1/5p1p/q1p1P3/1n3Q2/PbP5/1P1NNPPP/R1B1KB1R b - - 4 13', 'b4d3', 1),
  (2, '5b1r/2qp3p/1pn2p1p/3Qp3/1kB1P3/r4N2/1PP2PPP/R2R2K1 w - - 0 23', 'd5b5', 1),
  (3, '5rk1/4qp1p/1r1p4/Q5p1/1P1b1p2/1b3P1P/1P1K2P1/R1B2B1R b - - 2 23', 'e7e3', 1),
  (4, '2kr1bnr/pp2p1p1/4bp1p/q1p1P3/1n3Q2/P1P5/1P1NNPPP/R1BK1B1R b - - 2 12', 'e6b3 d1e1 b4d3', 2),
  (5, 'r2qk1nr/ppp2ppp/2n5/5b2/1P2p3/P1N1PNbP/2PPK1P1/R1BQ1B1R b kq - 2 10', 'd8d3 c2d3 e4d3', 2),
  (6, 'rn3r1k/pbp3pp/3b4/1P2p3/2BpPN2/P4q2/1PQP3P/1RB3KR b - - 3 21', 'f8f4 d2d3 f3f1', 2),
  (7, 'r4r2/p5k1/2bp2p1/4n2q/PbBQ1p2/1N3P2/1P6/R1B2K1R b - - 8 29', 'h5f3 d4f2 f3d1 f2e1 d1e1', 3),
  (8, 'r3k2r/2p2p1p/p1pp2pb/2n1p2P/P3nNPq/1P6/1BP2P2/RN1QKBR1 b Qkq - 2 14', 'h4f2', 1),
  (9, '2r1kb1r/p1q1p2p/Bp1n1pp1/3Q4/1n1P4/1P2P3/PBP2PPP/2KR3R b k - 8 19', 'c7c2', 1),
  (10, '1r3bQ1/ppk5/nq1p1p2/1PpP2p1/8/PR4Pb/2PP1P1P/2B1rBKR b - - 3 21', 'e1f1', 1),
  (11, '5rk1/4qp1p/1r1pb3/Q5p1/1P1b1p2/5P1P/1P4P1/R1BK1B1R b - - 0 22', 'e6b3 d1d2 e7e3', 2),
  (12, '1r3bQ1/ppk1r3/nq1p1p2/1PpP2p1/8/PR1B2Pb/2PP1P1P/2B3KR b - - 1 20', 'e7e1 d3f1 e1f1', 2),
  (13, '6n1/pQp1b2r/2r1kq1p/3pNpp1/3P4/4P2P/PP1B1PP1/1R3K1R w - - 2 22', 'b7c8 e6d6 c8d7', 2),
  (14, '5r2/2n1b2k/p5Rn/4PBp1/1p4P1/1P1rBN2/1K3P2/4R3 w - - 5 58', 'e1h1 d3b3 b2b3 a6a5 h1h6', 3),
  (15, '2Q3n1/p1p1b2r/2rk1q1p/3pNpp1/3P4/4P2P/PP1B1PP1/1R3K1R w - - 4 23', 'c8d7', 1),
  (16, '2kr4/1pp2ppp/p1n1rn2/4B2q/1P5P/P3K1b1/2P3P1/R1NQ1B1R b - - 1 20', 'e6e5', 1),
  (17, 'rn1q1b2/pp1b1Np1/4k1B1/6Q1/4p3/P6p/1P4PP/R3K2R w KQ - 2 28', 'g5e5', 1),
  (18, 'r4b1r/2qp1Q1p/1pn2p1p/2k1p3/2B1P3/5N2/PPP2PPP/R2R2K1 w - - 4 21', 'f7d5 c5b4 d5b5', 2),
  (19, 'rn1q1b2/pp1b1Np1/5kB1/8/4p1Q1/P6p/1P4PP/R3K2R w KQ - 0 27', 'g4g5 f6e6 g5e5', 2),
  (20, 'r2nk1r1/7p/2p5/p1Q1P3/P1PPR3/3K4/P4q2/1R6 b - - 2 42', 'g8g3 e4e3 g3e3', 2),
  (21, '8/6p1/8/2P2k2/7K/1Rr5/7P/8 b - - 4 42', 'c3b3 h2h3 g7g5 h4h5 b3h3', 3),
  (22, 'r7/2n1b2k/p5Rn/4PBp1/1p4P1/1P1rBN2/1K3P2/7R w - - 7 59', 'h1h6', 1),
  (23, '3r2k1/2p5/pp5p/8/b2b4/N3p2P/RQP2q2/4R2K b - - 2 46', 'a4c6', 1),
  (24, 'r2nk3/7p/2p5/p1Q1P3/P1PP4/3KR1r1/P4q2/1R6 b - - 4 43', 'g3e3', 1),
  (25, '5b2/5pp1/p3Bk2/1P6/6p1/N1p4r/P2r1P2/R1K2R2 b - - 0 33', 'f8a3 c1b1 c3c2', 2),
  (26, 'r7/1r4pp/2R5/p2pkp2/8/2P1P2P/1PK2PP1/7R w - a6 0 39', 'f2f4 e5e4 c6e6', 2),
  (27, 'r1bq1k1r/1p4pp/3pnN1n/p6Q/2B1P3/BP4P1/P1PP3P/R4RK1 w - - 0 18', 'a3d6 d8e7 h5e8', 2),
  (28, 'r1bq1k1r/1p1p2pp/4nN1n/p6Q/2B1P3/1P4P1/PBPP3P/R4RK1 w - - 1 17', 'b2a3 e6c5 f6h7 f8e7 h5e5', 3),
  (29, 'r7/1r4pp/2R5/p2p1p2/4kP2/2P1P2P/1PK3P1/7R w - - 1 40', 'c6e6', 1),
  (30, '1r6/8/1p4R1/2k4P/1pP5/P1K5/8/8 w - - 0 65', 'a3b4', 1),
  (31, 'rnbq1b1r/pk3Np1/1p3n1p/3pQ3/1P1N3P/P3P3/2P2PP1/R1B1KB1R w KQ - 1 15', 'f7d8', 1),
  (32, '2krr3/1pp2ppp/p1n1Nn2/7q/1P5P/P3K1b1/1BP3P1/R1NQ1B1R b - - 2 19', 'e8e6 b2e5 e6e5', 2),
  (33, 'r1b5/1p4pr/N7/1k3p1n/1q1Q1P1p/4P2P/P1P3P1/1R2BK1R w - - 2 29', 'b1b4 b5a6 d4b6', 2),
  (34, '2b2br1/4n1kp/1p6/2n3NP/p3PB2/P7/1PP3P1/R3K2R w Q - 0 29', 'f4e5 g7h6 g5f7', 2),
  (35, '5k2/6p1/p5p1/5pK1/3pQ2P/6P1/2P5/5q2 b - - 1 43', 'f5e4 g5g6 f1f6 g6h5 f6f5', 3),
  (36, 'r5k1/1pp3pp/p2b4/4p3/2Pn4/5rqb/PP1P2N1/RNBQ2KR b - - 5 27', 'g3g2', 1),
  (37, 'rnqk1bQ1/pbppp3/8/4P2p/3P4/2N1B3/PPP1N1PP/R5K1 w - - 0 19', 'g8f8', 1),
  (38, 'r3k2r/ppp2ppp/8/3p3P/8/1NP1pP1B/1PP1q3/1Q4KR b kq - 1 24', 'e2f2', 1),
  (39, 'r4r2/p5k1/2bp2p1/4n3/PbB2p2/1N3q2/1P3Q2/R1B2K1R b - - 1 30', 'f3d1 f2e1 d1e1', 2),
  (40, '7R/4kP1b/2p1q3/p1pp4/P4P2/2P5/P2K4/R4B2 w - - 2 31', 'f7f8q e7d7 f8d8', 2),
  (41, '1r6/8/1p4R1/p1k4P/2P5/PPK5/8/8 w - - 7 64', 'b3b4 a5b4 a3b4', 2),
  (42, '1k5r/p4ppp/BpQbP3/8/P1Nrq3/6B1/1Pn2P1P/R3R1K1 w - - 1 28', 'e1e4 d4d1 a1d1 d6g3 c6b7', 3),
  (43, '1r3rk1/2p2p1p/2Qp2pq/pP2p3/8/P2P3B/1P2Pb2/1R3R1K b - - 4 28', 'h6h3', 1),
  (44, '3r1k1r/1pp5/p7/4n2p/1b4b1/4BP1P/PP2KP2/1R3B1R b - - 0 26', 'g4f3', 1),
  (45, '2b2br1/4n2p/1p5k/2n1B1NP/p3P3/P7/1PP3P1/R3K2R w Q - 2 30', 'g5f7', 1),
  (46, '1rq2k2/p2pp3/1p6/4P3/3p2QP/N7/PPP3K1/R7 w - - 4 29', 'a1f1 f8e8 g4g8', 2),
  (47, 'r7/pp6/5k2/P1b2b1p/8/5P2/5r1P/3RKB1R b - - 0 40', 'a8e8 f1e2 e8e2', 2),
  (48, '4r3/2k4r/3Nq1p1/5p2/4P2p/PQ3P2/4K3/3R2R1 w - - 0 41', 'b3b7 c7d8 d6f7', 2),
  (49, '3r2k1/2p5/ppq4p/8/b2bp1B1/N6P/R1P2r2/2QR3K b - - 5 41', 'e4e3 g4f3 c6f3 h1g1 f3g2', 3),
  (50, '7r/p1k1b1p1/1n6/7P/2pK1p1R/2P2N2/PP2rP2/5R2 b - - 4 32', 'h8d8', 1),
  (51, '1k5r/p3b1p1/1n6/7P/2pK1p1R/2P5/PP2rP1N/5R2 b - - 6 33', 'h8d8', 1),
  (52, '8/5pp1/p3Bk2/1P6/6p1/b1p4r/P2r1P2/RK3R2 b - - 1 34', 'c3c2', 1),
  (53, '3R4/5p1k/7p/rp6/p2BP1P1/P7/2r3P1/5RK1 w - - 5 41', 'f1f7 h7g6 f7g7', 2),
  (54, '7k/8/4p3/p3p3/P3n1p1/Pp2P2p/2r5/2BR2K1 b - - 5 53', 'h3h2 g1h1 e4g3', 2),
  (55, '8/5p1p/8/2R3p1/p4k2/r7/1r5P/R3K3 b - - 6 41', 'a3a1 c5c1 a1c1', 2),
  (56, '6k1/3R1p2/7p/rp6/p2BP1P1/P7/2r3P1/5RK1 w - - 3 40', 'd7d8 g8h7 f1f7 h7g6 f7g7', 3),
  (57, '2q2bkr/1p4p1/2brp2p/pp1pN2P/3P4/3B1Q2/PPP2PP1/1RB3KR w - - 2 24', 'f3f7', 1),
  (58, 'rn5k/pbp3pp/3b4/1P2p3/2BpPr2/P2P1q2/1PQ4P/1RB3KR b - - 0 22', 'f3f1', 1),
  (59, '1rq1k3/p2pp3/1p6/4P3/3p2QP/N7/PPP3K1/5R2 w - - 6 30', 'g4g8', 1),
  (60, 'r1bk2r1/1p2nppp/3p4/qBp3B1/P3P2P/5N2/P1PQ1PPR/R4K2 w - - 0 18', 'd2d6 c8d7 d6d7', 2),
  (61, 'r3Qbr1/p1k5/1pp2p2/3P3p/3P1q2/2B2N1P/P1P3P1/R3R1K1 w - - 2 29', 'e8c6 c7b8 e1e8', 2),
  (62, 'r1k2b1r/5pp1/pp4bp/1B6/5B2/P1N5/1PP2PPP/2KRR3 w - - 2 27', 'e1e8 c8b7 d1d7', 2),
  (63, '1r6/5p1p/8/2R3p1/p4k2/r7/5K1P/R7 b - - 4 40', 'b8b2 f2e1 a3a1 c5c1 a1c1', 3),
  (64, '4r3/pp6/5k2/P1b2b1p/8/5P2/4Br1P/3RK2R b - - 2 41', 'e8e2', 1),
  (65, '3kr3/1Q5r/3Nq1p1/5p2/4P2p/P4P2/4K3/3R2R1 w - - 2 42', 'd6f7', 1),
  (66, 'R4B2/2p2p1p/4rk1q/4p3/4P1Q1/8/1P3PP1/1K6 w - - 0 35', 'g4f5', 1),
  (67, 'r3r1k1/1pp2p2/p1B4p/2b5/1P3P2/P5P1/2PKPq1P/R1B3R1 b - - 4 26', 'f2e3 d2d1 e3e2', 2),
  (68, '2r3k1/1ppb3p/p7/2bP2p1/2P1p3/P5KP/1PN1r3/2R2R2 b - - 1 26', 'c5d6 f1f4 d6f4', 2),
  (69, 'r5k1/2p1n1pp/p3q3/8/6nP/6P1/P1P1p1K1/RQ2Br1R b - - 2 26', 'e6e4 g2h3 f1h1', 2),
  (70, 'r7/pb1Q2pp/1p3k2/n2ppp2/3P1P1P/1Pb1P3/P1P3P1/1K1n1BNR w - - 0 25', 'f4e5 f6g6 d7e6 g6h5 f1e2', 3),
  (71, '7k/8/4p3/p3p3/P3n1p1/Pp2P3/2r4p/2BR3K b - - 1 54', 'e4g3', 1),
  (72, '2kb2R1/3R4/2P5/8/4p3/8/5PK1/1r6 w - - 26 77', 'g8d8', 1),
  (73, 'r1bq1b1r/ppppk3/4p1Qp/4P1N1/4p3/4P1P1/PPP2P1P/R1B1KB1R w KQ - 3 15', 'g6f7', 1),
  (74, 'r5k1/2p1n1pp/p3q3/8/7P/4n1P1/P1P1p2K/RQ2Br1R b - - 4 27', 'e6h3 h2h3 f1h1', 2),
  (75, 'r3r1k1/3Q1p2/7p/6p1/2qPp1n1/4P3/P4PP1/4K1NR b - - 0 44', 'c4c1 e1e2 a8a2', 2),
  (76, '8/8/P7/5B2/3k4/4q1P1/8/3K4 b - - 16 69', 'd4c3 g3g4 e3d2', 2),
  (77, 'r1b2b1k/p1p2q2/np2p1Q1/1N1p4/3P4/P2B4/1PP2PPP/R4RK1 w - - 0 24', 'g6f7 f8g7 f7e8 g7f8 e8f8', 3),
  (78, 'r3r1k1/pp4p1/2n2n1p/3p3b/P1p2P2/1Pq1BP2/2P1K3/R2Q1BR1 b - - 0 21', 'c3e3', 1),
  (79, 'r3r1k1/1pp2p2/p1B4p/2b5/1P3P2/P3q1P1/2P1P2P/R1B1K1R1 b - - 6 27', 'e3e2', 1),
  (80, 'r1b1r1k1/pp1p1ppp/6n1/5K2/2P5/7P/P2qRPP1/1Q3B1R b - - 3 22', 'd2f4', 1),
  (81, 'rnb1k2r/pppp1ppp/8/8/Q1P2pn1/P2P3N/3qP1PP/1R3BKR b kq - 5 14', 'd2e3 h3f2 e3f2', 2),
  (82, '3rk2r/1p2bpp1/p1p1p3/3p1q1n/3P1P2/1BPN2Pp/RP5P/1NBR3K b k - 3 23', 'f5e4 h1g1 e4g2', 2),
  (83, 'r7/pb1Q2pp/1p4k1/n2pPp2/3P3P/1Pb1P3/P1P3P1/1K1n1BNR w - - 1 26', 'd7e6 g6h5 f1e2', 2),
  (84, 'r2k1br1/p7/1pp1Qp2/3P3p/3P1q2/2B2N1P/P1P3P1/R3R1K1 w - - 0 28', 'e6e8 d8c7 e8c6 c7b8 e1e8', 3),
  (85, 'r4k1r/p2Q2b1/5pPp/2pp4/2pP1P2/5q1P/2N5/4KBR1 w - - 0 34', 'd7f7', 1),
  (86, '2r3k1/1ppb3p/p2b4/3P2p1/2P1pR2/P5KP/1PN1r3/2R5 b - - 3 27', 'd6f4', 1),
  (87, 'r3r1k1/3Q1p2/7p/6p1/3Pp1n1/4P3/P3KPP1/2q3NR b - - 2 45', 'a8a2', 1),
  (88, '2kr2r1/1p3ppp/p7/3p1b2/P1p2Pn1/N1P1Pq2/3PR3/R1QK4 b - - 2 25', 'f3f1 e2e1 g4f2', 2),
  (89, '3rk2r/p1p2p2/7p/Np4n1/4p1bR/1PN1P1p1/P1P5/4KB2 b k - 0 25', 'g5f3 e1e2 d8d2', 2),
  (90, '2r1q2r/p1p4P/bp6/2k1BpN1/4Q1P1/3P4/PPP5/R3K2R w KQ - 2 26', 'b2b4 c5b5 a2a4', 2),
  (91, 'r4b1r/3k1pp1/pp4bp/8/5B2/P1NB4/1PP2PPP/2KRR3 w - - 0 26', 'd3b5 d7c8 e1e8 c8b7 d1d7', 3),
  (92, '5R2/p1p2qk1/6Bp/1P5P/8/P1b1P3/2P1K1P1/5R2 w - - 0 41', 'f1f7', 1),
  (93, 'Q7/8/8/5k2/3K2p1/6P1/P1r5/4q3 b - - 1 63', 'e1d2', 1),
  (94, 'rnb1k2r/pppp1ppp/8/8/Q1P2pn1/P2Pq3/4PNPP/1R3BKR b kq - 7 15', 'e3f2', 1),
  (95, 'r5kr/ppq3pp/8/1Np3bn/P7/3p4/2bN2K1/R1B1QR2 w - - 4 29', 'e1e6 c7f7 e6f7', 2),
  (96, '1n1r4/ppNk1bpp/5p2/3Pn3/1B6/3B4/P1R2PPP/3K3R w - - 5 26', 'd3f5 f7e6 f5e6', 2),
  (97, '1rk5/2p4R/p4qr1/1p1p4/1P1Pp3/P7/1B1PK3/RNQ5 b - - 2 25', 'f6f3 e2e1 g6g1', 2),
  (98, '8/8/P7/5B2/3k4/6P1/3K4/5q2 b - - 20 71', 'f1f2 d2c1 d4c3 c1b1 f2b2', 3),
  (99, '3rk2r/1p2bpp1/p1p1p3/3p3n/3PqP2/1BPN2Pp/RP5P/1NBR2K1 b k - 5 24', 'e4g2', 1),
  (100, 'r2k2r1/1p1bnppp/3Q4/qBp3B1/P3P2P/5N2/P1P2PPR/R4K2 w - - 1 19', 'd6d7', 1),
  (101, '2kr2r1/1p3ppp/p7/3p1b2/P1p2Pn1/N1P1P3/3P4/R1QKRq2 b - - 4 26', 'g4f2', 1),
  (102, '7r/p5pp/1kqQP3/3p4/8/2R5/PP5P/1R4K1 w - - 9 30', 'd6c6 b6a5 b2b4', 2),
  (103, 'r1bqk3/1pp2p2/1bnp4/p5p1/4p1P1/6P1/PPPP3r/1RBQKBN1 b q - 5 17', 'b6f2 e1e2 c6d4', 2),
  (104, 'r4bkr/pp6/3pbq1p/4p3/Q1PnP3/1PNn3P/P5KR/R1B5 b - - 3 20', 'f6f2 g2h1 f2f1', 2),
  (105, '1n1r4/ppN2bpp/3k1p2/B2Pn3/8/3B4/P1R2PPP/3K3R w - - 3 25', 'a5b4 d6d7 d3f5 f7e6 f5e6', 3),
  (106, '3rk2r/p1p2p2/7p/Np6/4p1bR/1PN1Pnp1/P1P1K3/5B2 b k - 2 26', 'd8d2', 1),
  (107, '2r1q2r/p1p4P/bp6/1k2BpN1/1P2Q1P1/3P4/P1P5/R3K2R w KQ - 1 27', 'a2a4', 1),
  (108, 'r5kr/pp3qpp/4Q3/1Np3bn/P7/3p4/2bN2K1/R1B2R2 w - - 6 30', 'e6f7', 1),
  (109, '2b2bnr/rp2pp1p/pk3P2/2p5/2P2B2/3Q4/PP4PP/R3KB1R w KQ - 0 17', 'd3d8 b6c6 d8c7', 2),
  (110, '4r1r1/ppp3bp/6k1/3b2p1/3p1qP1/3K1P1P/PPP1B1R1/RNB5 b - - 0 35', 'f4c1 b1d2 e8e3', 2),
  (111, 'r3kb1N/1p3p1p/p3b3/2n3n1/8/2P1Q3/q3PP1P/4KB1R b - - 0 28', 'a2b1 e1d2 c5b3', 2),
  (112, '1rkq4/2p4R/p5r1/1p1p4/1P1Pp3/P7/1B1P1K2/RNQ5 b - - 0 24', 'd8f6 f2e1 g6g1 e1e2 f6f3', 3),
  (113, 'r1b1k1r1/1p2n3/p1n2p2/8/1b1p4/7P/1P3N1K/RN3B1R b q - 0 27', 'b4d6', 1),
  (114, '3r2k1/4p3/p2q3B/2pp4/1n2p1P1/P1Q5/1PP3P1/R3R1K1 w - - 1 29', 'c3g7', 1),
  (115, '3q3k/5Q2/1p5p/p2P1Np1/P5P1/5P2/1P5P/5K2 w - - 4 57', 'f7g7', 1),
  (116, 'r3kb1N/1p3p1p/p3b3/6n1/8/1nP1Q3/q3PPBP/3K3R b - - 8 32', 'a2b1 e3c1 b1c1', 2),
  (117, '2r5/1p3ppp/p2k4/2N3P1/P2p1P1P/1b6/1P5r/R1K5 b - - 10 34', 'c8c5 c1b1 h2h1', 2),
  (118, '2k1r3/1pp5/2n4R/p1p4p/4nr1P/P2p4/RP1N4/3K4 b - - 1 33', 'e4f2 d1c1 e8e1', 2),
  (119, '6k1/1p3ppp/p7/4p3/4bPPb/7N/1rrNB2P/3K2R1 b - - 9 32', 'c2d2 d1c1 d2c2 c1d1 b2b1', 3),
  (120, 'r2q1bnr/p1p1p1pp/3pp2k/4P1N1/4Q3/8/PPP1BPPP/RNB1K2R w KQ - 5 15', 'g5f7', 1),
  (121, 'r2q1bnr/p1p1p1pp/3pp1k1/4P1N1/7Q/8/PPP1BPPP/RNB1K2R w KQ - 7 16', 'e2d3', 1),
  (122, 'r1bqk3/1pp2p2/2np4/p5p1/4p1P1/6P1/PPPPKb1r/1RBQ1BN1 b q - 7 18', 'c6d4', 1),
  (123, '4r1kr/pp4pp/8/5b2/P2p2P1/4bN1P/4P3/4KBR1 b - g3 0 26', 'e8c8 e1d1 c8c1', 2),
  (124, 'r7/p3Q3/1p5k/6p1/pP6/7b/3B1Pp1/5RK1 b - - 2 42', 'g2f1q g1h2 f1g2', 2),
  (125, '3r4/2p5/k7/p5p1/R1Prn3/8/6PK/1B6 b - - 1 52', 'd8h8 h2g1 d4d1', 2),
  (126, 'r1b1Q3/3p2kp/p5p1/q1pN4/3n1P1P/P7/1PP3P1/R1B2K1R w - - 1 23', 'e8e7 g7h6 e7f8 h6h5 d5f6', 3),
  (127, 'r4bkr/pp6/3pb2p/4p3/Q1PnP3/1PNn3P/P4q1R/R1B4K b - - 5 21', 'f2f1', 1),
  (128, '2bQ1bnr/rp2pp1p/p1k2P2/2p5/2P2B2/8/PP4PP/R3KB1R w KQ - 2 18', 'd8c7', 1),
  (129, '1r1R4/qb4k1/p4ppp/2p1p3/2P1P3/1Q2P2P/P1P2PB1/K2R4 w - - 4 38', 'd1d7', 1),
  (130, '4krQ1/7R/1p1np3/8/8/3PP3/6K1/8 w - - 10 54', 'g8e6 e8d8 e6d7', 2),
  (131, '4k3/2R3br/3P2R1/3B4/2K2p2/8/1P6/8 w - - 3 62', 'd5e6 f4f3 c7c8', 2),
  (132, '5R2/8/6P1/8/8/8/2K5/4k3 w - - 1 76', 'c2d3 e1d1 f8f1', 2),
  (133, '4k1r1/4bppR/n1p1p3/p3B3/2PP2P1/P7/1P3qP1/1R1K4 b - - 0 28', 'e7g5 e5f4 g5f4 b1a1 f2d2', 3),
  (134, '6r1/q1p4p/rp4pb/1P1BP3/2PP3k/P3BQ2/6PP/1R3K1R w - - 13 32', 'f3h3', 1),
  (135, '6r1/q1p4p/rp4pb/1P1BP3/2PP4/P3BQPk/7P/1R3K1R w - - 1 33', 'd5e6', 1),
  (136, '2rq1k2/1pp4R/p3p1Q1/2npP3/8/PP6/1BP2PP1/R3K3 w Q - 3 25', 'g6f7', 1),
  (137, '1rq1r1k1/1pp2pp1/1b1p1n2/p7/2PpPn2/Q2b2KP/PP3P2/RNB1R3 b - - 0 28', 'c8h3 g3f4 h3g4', 2),
  (138, '1rq1r1k1/1pp2pp1/1b1p4/p6n/2PpPn2/Q2b3P/PP3P1K/RNB1R3 b - - 2 29', 'c8h3 h2g1 h3g2', 2),
  (139, '1k3b2/p2rpp2/1p2b3/2p1n3/P2pPp1q/1P1P2N1/1RPN1K2/3Q1B1r b - - 3 29', 'h4g3 f2e2 g3e3', 2),
  (140, '6k1/2p2p2/r4b1p/p1p1q3/2bPpNP1/5P1P/3K2B1/2R3R1 b - - 0 30', 'e5d4 d2c2 a6d6 c1a1 d4b2', 3),
  (141, '2k1r3/1pp5/2n4R/p1p4p/5r1P/P2p4/RP1N1n2/2K5 b - - 3 34', 'e8e1', 1),
  (142, '2r3kr/pp4pp/8/5b2/P2p2P1/4bN1P/4P3/3K1BR1 b - - 2 27', 'c8c1', 1),
  (143, '2r2r2/1p2k3/1n2b2p/3p2pP/3Pp3/p3K2N/4N3/5BR1 b - - 3 38', 'b6c4', 1),
  (144, '1q3b2/rbp1p3/pk1p2Q1/1p2NB2/1P1PP1P1/8/P1P3P1/1R2K2R w K - 3 25', 'e5d7 b6c6 d4d5', 2),
  (145, '2b2rk1/1pp1ppbp/8/4P3/3P2PQ/1Np2q1P/2n2P2/5K1R b - - 1 25', 'c2e3 f1e1 f3d1', 2),
  (146, '4bk1r/Q6p/2p3p1/1rNp2P1/3P3P/4P1b1/PP1P4/R1B3K1 w - - 1 31', 'c5e6 f8g8 a7g7', 2),
  (147, '5K2/8/2r5/5k2/8/8/7p/8 b - - 1 50', 'f5f6 f8e8 c6d6 e8f8 d6d8', 3),
  (148, '8/k3p3/bR1bP3/Q7/P3P3/5KP1/8/2r5 w - - 0 76', 'a5a6', 1),
  (149, '8/k3p3/bR2P3/Q1b5/P3P1K1/6P1/8/2r5 w - - 2 77', 'a5a6', 1),
  (150, '4kb2/2R4r/3PB1R1/8/2K2p2/8/1P6/8 w - - 5 63', 'c7c8', 1),
  (151, '3r1rk1/2p3p1/8/4n2p/P3q3/2P1B3/2P1KP1P/R6R b - - 8 25', 'e4c4 e2e1 e5f3', 2),
  (152, '2r5/8/6pp/1p6/1P3k1P/2P2p2/4p3/4K3 b - - 1 64', 'f4e3 c3c4 f3f2', 2),
  (153, '2b1k1nr/3n3p/p1p1p1p1/p2p2N1/3bpQ2/2N5/PPPB2PP/2KR3R w k - 0 15', 'f4f7 e8d8 g5e6', 2),
  (154, '1q3b2/rbp1p3/p1kp2Q1/1p3B2/1P1PP1P1/5N2/P1P3P1/1R2K2R w K - 1 24', 'f3e5 c6b6 e5d7 b6c6 d4d5', 3),
  (155, 'rnb1k1nr/1ppp1pp1/p2b3p/1P6/4P3/B1N2pP1/P1PP4/RN1QKB1R b KQkq - 0 9', 'd6g3', 1),
  (156, 'r1b4r/p5p1/k1n2p1n/1pQ4p/8/4PN2/1PP2PPP/2KR1B1R w - b6 0 17', 'c5b5', 1),
  (157, '2b2rk1/1pp1ppbp/8/4P3/3P2PQ/1Np1nq1P/5P2/4K2R b - - 3 26', 'f3d1', 1),
  (158, '1k1r4/1pp1n2p/pbn1R3/3p4/P2P1p2/1PN1Pqp1/1B1P1P2/3R2K1 b - - 1 33', 'f3f2 g1h1 f2h2', 2),
  (159, 'rn3br1/pp2n1p1/3N1q1p/1B4N1/1k4b1/4B3/PPP3PP/R3K2R w KQ - 0 18', 'a2a3 b4a5 b2b4', 2),
  (160, '3r1k2/2p3p1/2n2n2/p2p4/3Pp1q1/P3P1P1/1R1K1P2/2BQ3r b - - 0 37', 'g4d1 d2c3 d1d3', 2),
  (161, 'k7/6R1/p1p3B1/1pPp3p/3P3P/P5B1/5PPK/r7 w - - 7 70', 'g6e8 a1h1 h2h1 b5b4 e8c6', 3),
  (162, '4b1kr/Q6p/2p1N1p1/1r1p2P1/3P3P/4P1b1/PP1P4/R1B3K1 w - - 3 32', 'a7g7', 1),
  (163, '3r1rk1/2p3p1/8/4n2p/P1q5/2P1B3/2P2P1P/R3K2R b - - 10 26', 'e5f3', 1),
  (164, '4R3/2p4k/6p1/1p4B1/3p1N2/8/P1P1RKPP/1q6 w - - 0 39', 'e2e7', 1),
  (165, '4k2r/rpp5/2P1b2P/5p2/1b2p2P/PPn1P3/4B1P1/K1R5 b k - 0 35', 'a7a3 a1b2 a3a2', 2),
  (166, '6k1/1p3ppp/p7/4p3/4bPPb/7N/1r1rB2P/2K3R1 b - - 1 33', 'd2c2 c1d1 b2b1', 2),
  (167, '4k3/5R2/4B3/2p2N2/p1P5/Pp6/1P1K1R1P/6q1 w - - 2 51', 'f5d6 e8d8 f7d7', 2),
  (168, '8/1P5R/3k4/8/4P3/3K4/8/8 w - - 5 74', 'b7b8q d6c6 h7b7 c6c5 b8c7', 3),
  (169, 'r7/p3Q3/1p5k/6p1/pP6/7b/3B1P1K/5q2 b - - 1 43', 'f1g2', 1),
  (170, 'r6k/6b1/p6p/5p2/4p3/5bPB/5K2/1r3Q2 b - - 0 40', 'g7d4', 1),
  (171, '8/8/p1k5/8/1P3r1p/P6b/7P/7K b - - 7 52', 'f4f1', 1),
  (172, '1Rbk4/1p1p4/1P1P1r2/4P3/3N4/2P2R2/1P3K2/8 w - - 0 59', 'f3f6 d8e8 b8c8', 2),
  (173, '2R5/8/p5r1/8/3P3k/8/PP5P/2K3R1 w - - 0 41', 'c8h8 g6h6 h8h6', 2),
  (174, 'q7/p7/8/8/2Q5/P2R4/5PPP/1k4K1 w - - 0 34', 'c4b3 b1a1 d3d1', 2),
  (175, '8/1P5R/8/2k5/4P3/4K3/8/8 w - - 7 75', 'b7b8q c5c6 h7b7 c6c5 b8c7', 3),
  (176, '3k4/5R2/4Q3/8/2P3P1/8/1K6/7q w - - 0 73', 'e6d7', 1),
  (177, '4rb1r/pbp2ppp/nk1pp2n/4N3/P3P3/2Q2NPB/1P3P1P/R1B2RK1 w - - 1 17', 'e5d7', 1),
  (178, '2bk3r/Q3bp1p/2Pp2pn/3NpqN1/4P2P/2P1B1P1/PP3P2/R4RK1 w - - 3 20', 'a7e7', 1),
  (179, 'q7/p7/8/8/2Q5/P7/1k3PPP/3R2K1 w - - 2 35', 'd1d2 b2b1 c4f1', 2),
  (180, '2kr4/1p1b1p2/p2p1n1p/P2p2p1/1b2pP2/1P2P2P/r1P3P1/2KB1RN1 b - - 4 33', 'b4c3 c1b1 a2a1', 2),
  (181, 'r1b1q3/1p1p4/3Pp2k/p3Q3/P2P4/3B3P/1PP2PP1/1KR4R w - - 3 36', 'e5f6 e8g6 f6g6', 2),
  (182, '8/8/8/6p1/4k3/7p/4r3/5K2 b - - 1 71', 'e2g2 f1e1 h3h2 e1f1 h2h1q', 3),
  (183, '2b1k2r/Q3bp1p/1BPp2pn/3NpqN1/4P2P/2P3P1/PP3P2/R4RK1 w - - 5 21', 'a7e7', 1),
  (184, '2bk2nr/3n1Q1p/p1p1p1p1/p2p2N1/3bp3/2N5/PPPB2PP/2KR3R w - - 2 16', 'g5e6', 1),
  (185, 'rn3br1/pp2n1p1/3N1q1p/kB4N1/6b1/P3B3/1PP3PP/R3K2R w KQ - 1 19', 'b2b4', 1),
  (186, '2b2kr1/4npp1/3pp2p/8/3p4/Q5PK/1PPPq2P/2B5 b - - 0 33', 'e6e5 g3g4 e2g4', 2),
  (187, '2b2kr1/4npp1/3pp2p/8/3p3K/Q5P1/1PPP3P/2B2q2 b - - 2 34', 'e7g6 h4g4 f1f5', 2),
  (188, '5k2/p2p1qr1/1pn4p/5n1P/P1P2P1B/1P2PP1K/8/1R6 b - - 4 42', 'f7h5 b1a1 h5h4', 2),
  (189, '4rb1r/pbp2ppp/n1kpp2n/8/2N1P3/2Q2NPB/PP3P1P/R1B2RK1 w - - 1 15', 'c4e5 c6b6 e5d7 b6b5 a2a4', 3),
  (190, 'r1b5/1p4pr/k7/5p1n/1R1Q1P1p/4P2P/P1P3P1/4BK1R w - - 0 30', 'd4b6', 1),
  (191, '1Q3b2/6pr/7p/1B1kppN1/2bP4/8/PB1K1PPP/8 w - - 0 30', 'b8e5', 1),
  (192, '8/1p3r2/pR1p2p1/P3p1Pp/3kP3/1PR5/3B1P1P/6K1 w - - 0 35', 'b6b4', 1),
  (193, '1k3r2/1p2Q2p/pB3Np1/3r4/1P5P/P2P4/2b2PP1/R5K1 w - - 0 34', 'e7f8 d5d8 f8d8', 2),
  (194, '1bq3k1/4P2r/1p3P2/2p5/B1P5/4Q3/PP4P1/2R3KR w - - 1 48', 'e7e8q c8e8 e3e8', 2),
  (195, '6k1/1p5p/6p1/1b1n4/2r4P/1pr2P1B/3K1P2/5R2 b - - 14 36', 'c4d4 d2e1 c3c1', 2),
  (196, '1k1r4/1pp1n2p/pbn1R3/3p4/P2P1pp1/1PN1Pq2/1B1P1P2/3R1K2 b - - 1 32', 'f3h1 f1e2 f4f3 e2d3 c6b4', 3),
  (197, '8/1p1r4/pR1p2p1/P3p1Pp/3kP3/1PR2P2/3B3P/6K1 w - - 1 36', 'b6b4', 1),
  (198, '1Q3b2/6pr/7p/4ppN1/2kP4/8/PB1K1PPP/8 w - - 0 31', 'b8b3', 1),
  (199, '1b2q1k1/7r/1p3P2/2p5/B1P5/4Q3/PP4P1/2R3KR w - - 0 49', 'e3e8', 1),
  (200, '1r4n1/4N3/1p6/3pQpk1/8/5p2/P1P3PP/5RK1 w - - 0 38', 'e5f5 g5h6 f5g6', 2),
  (201, '8/r7/Pk3n1p/5B2/3PP1P1/7P/5R2/2R4K w - - 3 42', 'f2b2 b6a5 c1a1', 2),
  (202, '8/2p4R/4kp2/1P1p3p/3P1q2/8/3Q3P/2KR4 w - - 2 32', 'd2f4 h5h4 d1e1', 2),
  (203, '8/8/1Rn5/5k2/8/6K1/P7/3R4 w - - 11 76', 'b6c6 f5e4 c6c5 e4e3 c5e5', 3),
  (204, '5k2/3R4/4B3/2p2N2/p1P5/Pp6/1P1K1R1P/6q1 w - - 0 50', 'd7d8', 1),
  (205, '7R/8/p6r/8/3P3k/8/PP5P/2K3R1 w - - 2 42', 'h8h6', 1),
  (206, 'r3k1nr/ppp2ppp/2n5/5b2/1P2p3/P1NPPNbP/3PK1P1/R1BQ1B1R b kq - 0 11', 'e4d3', 1),
  (207, '5k2/p1P3b1/2R5/P2Rp3/4P3/8/4KP2/8 w - - 5 67', 'c7c8q f8e7 d5d7', 2),
  (208, '4k3/R5P1/8/8/p1P2r1P/8/1P1R1P1K/8 w - - 3 61', 'g7g8q f4f8 g8e6', 2),
  (209, '1k6/8/1r6/p7/2B5/2PKQ3/P5P1/8 w - - 0 51', 'e3b6 b8a8 c4d5', 2),
  (210, '8/8/8/8/3K4/1k6/8/4Q3 w - - 7 78', 'e1b1 b3a4 d4c4 a4a5 b1b5', 3),
  (211, '2kr4/1p1b1p2/p2p1n1p/P2p2p1/4pPB1/1Pb1P2P/r1P3P1/2K2RN1 b - - 6 34', 'a2a1', 1),
  (212, 'r1b5/1p1p4/3PpQqk/p7/P2P4/3B3P/1PP2PP1/1KR4R w - - 5 37', 'f6g6', 1),
  (213, '1k5r/p4ppp/B1QbP3/8/P1prR3/6B1/1Pn2P1P/4R1K1 w - - 0 30', 'c6b7', 1)
on conflict (n) do update set fen = excluded.fen, sol = excluded.sol, mate = excluded.mate;
delete from public.chess_puzzles where n > 213;
-- <<< puzzles
