-- =====================================================================
-- Kegeyli site · CHESS (games/chess/): online games between portal members, ratings and leaderboards
-- Run once in Supabase → SQL Editor. Safe to run again. Nothing existing is changed: two new tables + functions.
--
-- How it stays fair:
--   * the page never writes to the tables; everything goes through the functions below;
--   * the database keeps whose turn it is and both clocks (the browser's clock is not trusted);
--   * a finished game is replayed by the Edge Function "chess-referee" (portal/functions/chess-referee),
--     which is the only caller of chess_judge(); an impossible move loses the game;
--   * until that function is deployed, both browsers must report the same ending (chess_claim);
--   * rating = Elo, start 1200, K = 40 for the first 20 games, then 20; only the first 3 rated games a day
--     between the same two players change the rating (stops "win farming").
-- Needs 01 (profiles, is_admin) and 03 (is_member).
-- =====================================================================

create table if not exists public.chess_players (
  profile_id uuid primary key references public.profiles (id) on delete cascade,
  rating int not null default 1200,
  peak int not null default 1200,
  games int not null default 0,
  wins int not null default 0,
  draws int not null default 0,
  losses int not null default 0,
  blocked boolean not null default false,
  updated_at timestamptz not null default now()
);

create table if not exists public.chess_games (
  id uuid primary key default gen_random_uuid(),
  host uuid not null references public.profiles (id) on delete cascade,
  host_color text not null default 'r' check (host_color in ('w', 'b', 'r')),
  invited uuid references public.profiles (id) on delete cascade,
  white uuid references public.profiles (id) on delete set null,
  black uuid references public.profiles (id) on delete set null,
  base_s int not null check (base_s in (180, 300, 600, 900)),
  inc_s int not null default 0 check (inc_s in (0, 2, 10)),
  rated boolean not null default true,
  status text not null default 'open' check (status in ('open', 'live', 'done', 'void')),
  moves text not null default '',
  ply int not null default 0,
  w_ms int, b_ms int,
  turn_at timestamptz,
  draw_by text check (draw_by in ('w', 'b')),
  claim_w text, claim_b text,
  result text check (result in ('1-0', '0-1', '1/2-1/2')),
  reason text,
  w_rating int, b_rating int, w_delta int not null default 0, b_delta int not null default 0,
  reported_by uuid,
  created_at timestamptz not null default now(),
  started_at timestamptz,
  ended_at timestamptz
);
create index if not exists chess_games_status_idx on public.chess_games (status, created_at desc);
create index if not exists chess_games_white_idx on public.chess_games (white, ended_at desc);
create index if not exists chess_games_black_idx on public.chess_games (black, ended_at desc);
create index if not exists chess_games_ended_idx on public.chess_games (ended_at desc) where status = 'done';

alter table public.chess_players enable row level security;
alter table public.chess_games enable row level security;
revoke all on public.chess_players, public.chess_games from anon, authenticated;
grant select on public.chess_players, public.chess_games to authenticated;      -- reading only; members may watch games
grant select on public.chess_games to service_role;      -- the referee function reads the moves (this project gives the service key no table rights by default)
drop policy if exists "chess players: members read" on public.chess_players;
create policy "chess players: members read" on public.chess_players for select to authenticated using (public.is_member());
drop policy if exists "chess games: members read" on public.chess_games;
create policy "chess games: members read" on public.chess_games for select to authenticated using (public.is_member());

-- live updates in the page (Supabase Realtime follows the read rule above)
do $$ begin
  if exists (select 1 from pg_publication where pubname = 'supabase_realtime')
     and not exists (select 1 from pg_publication_tables where pubname = 'supabase_realtime' and schemaname = 'public' and tablename = 'chess_games') then
    execute 'alter publication supabase_realtime add table public.chess_games';
  end if;
end $$;

-- ===== helpers (not callable from the page) =====
-- the signed-in member, or an error: not_member (no approved account) / blocked (an admin blocked chess for them)
create or replace function public.chess_uid()
returns uuid language plpgsql stable security definer set search_path = '' as $$
declare me uuid := (select auth.uid());
begin
  if me is null or not exists (select 1 from public.profiles where id = me and role in ('student', 'teacher', 'admin')) then raise exception 'not_member'; end if;
  if exists (select 1 from public.chess_players where profile_id = me and blocked) then raise exception 'blocked'; end if;
  return me;
end;
$$;

create or replace function public.chess_who(p_id uuid)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', p.id, 'name', coalesce(nullif(trim(p.full_name), ''), '—'),
           'cls', case when p.role = 'student' then coalesce(nullif(trim(p.class_name), ''), 'student') else p.role end,
           'rating', coalesce(c.rating, 1200), 'games', coalesce(c.games, 0))
    from public.profiles p left join public.chess_players c on c.profile_id = p.id where p.id = p_id
$$;

create or replace function public.chess_row(g public.chess_games)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', g.id, 'status', g.status, 'host', g.host, 'host_color', g.host_color, 'invited', g.invited,
    'white', public.chess_who(g.white), 'black', public.chess_who(g.black), 'host_who', public.chess_who(g.host),
    'base', g.base_s, 'inc', g.inc_s, 'rated', g.rated, 'moves', g.moves, 'ply', g.ply,
    'w_ms', g.w_ms, 'b_ms', g.b_ms,
    'spent', case when g.status = 'live' then greatest(0, floor(extract(epoch from clock_timestamp() - g.turn_at) * 1000))::int else 0 end,
    'draw_by', g.draw_by, 'result', g.result, 'reason', g.reason,
    'w_rating', g.w_rating, 'b_rating', g.b_rating, 'w_delta', g.w_delta, 'b_delta', g.b_delta,
    'started_at', g.started_at, 'ended_at', g.ended_at)
$$;

-- ends a live game and moves the ratings
create or replace function public.chess_finish(p_id uuid, p_result text, p_reason text)
returns void language plpgsql security definer set search_path = '' as $$
declare g public.chess_games%rowtype; rw int; rb int; gw int; gb int; sw numeric; ew numeric; nw int; nb int;
begin
  select * into g from public.chess_games where id = p_id for update;
  if not found or g.status <> 'live' then return; end if;
  if g.rated and g.white is not null and g.black is not null then
    insert into public.chess_players (profile_id) values (g.white), (g.black) on conflict do nothing;
    perform 1 from public.chess_players where profile_id in (g.white, g.black) order by profile_id for update;
    select rating, games into rw, gw from public.chess_players where profile_id = g.white;
    select rating, games into rb, gb from public.chess_players where profile_id = g.black;
    sw := case p_result when '1-0' then 1 when '0-1' then 0 else 0.5 end;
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
end;
$$;

-- time ran out for the player to move?  → the other side wins
create or replace function public.chess_flag_if_late(p_id uuid)
returns void language plpgsql security definer set search_path = '' as $$
declare g public.chess_games%rowtype; left_ms numeric;
begin
  select * into g from public.chess_games where id = p_id for update;
  if not found or g.status <> 'live' then return; end if;
  left_ms := (case when g.ply % 2 = 0 then g.w_ms else g.b_ms end) - extract(epoch from clock_timestamp() - g.turn_at) * 1000;
  if left_ms <= 0 then
    if g.ply < 2 then update public.chess_games set status = 'void', reason = 'aborted', ended_at = now() where id = p_id;   -- nobody really started
    else perform public.chess_finish(p_id, case when g.ply % 2 = 0 then '0-1' else '1-0' end, 'time'); end if;
  end if;
end;
$$;

-- ===== what the page calls =====
-- new challenge. p_color: w | b | r (random). p_invite: only this member may accept (else anybody in the lobby)
create or replace function public.chess_new(p_base int, p_inc int, p_color text default 'r', p_rated boolean default true, p_invite uuid default null)
returns uuid language plpgsql security definer set search_path = '' as $$
declare me uuid := public.chess_uid(); v uuid;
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
  return v;
end;
$$;

create or replace function public.chess_cancel(p_id uuid)
returns void language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid());
begin
  delete from public.chess_games where id = p_id and status = 'open' and (host = me or invited = me);
end;
$$;

create or replace function public.chess_join(p_id uuid)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := public.chess_uid(); g public.chess_games%rowtype; c text; w uuid; b uuid; r boolean;
begin
  select * into g from public.chess_games where id = p_id for update;
  if not found or g.status <> 'open' then raise exception 'gone'; end if;
  if g.host = me then raise exception 'own_game'; end if;
  if g.invited is not null and g.invited <> me then raise exception 'not_invited'; end if;
  if exists (select 1 from public.chess_games where status = 'live' and me in (white, black)) then raise exception 'busy'; end if;
  if exists (select 1 from public.chess_games where status = 'live' and g.host in (white, black))
     or exists (select 1 from public.chess_players where profile_id = g.host and blocked) then
    delete from public.chess_games where id = p_id; raise exception 'gone';
  end if;
  c := case when g.host_color = 'r' then (case when random() < 0.5 then 'w' else 'b' end) else g.host_color end;
  if c = 'w' then w := g.host; b := me; else w := me; b := g.host; end if;
  r := g.rated and (select count(*) from public.chess_games where status = 'done' and rated and ended_at > now() - interval '24 hours'
                     and ((white = w and black = b) or (white = b and black = w))) < 3;
  insert into public.chess_players (profile_id) values (w), (b) on conflict do nothing;
  delete from public.chess_games where host = me and status = 'open';
  update public.chess_games set white = w, black = b, status = 'live', rated = r, w_ms = base_s * 1000, b_ms = base_s * 1000,
         turn_at = clock_timestamp(), started_at = now(),
         w_rating = (select rating from public.chess_players where profile_id = w),
         b_rating = (select rating from public.chess_players where profile_id = b)
   where id = p_id returning * into g;
  return public.chess_row(g);
end;
$$;

-- one move, written like e2e4 or e7e8q. p_ply = how many moves the browser has seen (stops double sending).
create or replace function public.chess_move(p_id uuid, p_ply int, p_uci text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := public.chess_uid(); g public.chess_games%rowtype; side int; left_ms int;
begin
  select * into g from public.chess_games where id = p_id for update;
  if not found then raise exception 'gone'; end if;
  if g.status <> 'live' then return public.chess_row(g); end if;
  if p_uci is null or p_uci !~ '^[a-h][1-8][a-h][1-8][qrbn]?$' then raise exception 'bad_move'; end if;
  -- the same move sent twice (bad connection): answer as if it worked
  if p_ply = g.ply - 1 and me = (case when p_ply % 2 = 0 then g.white else g.black end) and g.moves ~ (p_uci || '$') then return public.chess_row(g); end if;
  side := g.ply % 2;
  if p_ply <> g.ply or me <> (case when side = 0 then g.white else g.black end) then raise exception 'not_your_turn'; end if;
  left_ms := (case when side = 0 then g.w_ms else g.b_ms end) - floor(extract(epoch from clock_timestamp() - g.turn_at) * 1000)::int;
  if left_ms <= 0 then
    perform public.chess_flag_if_late(p_id);
  else
    left_ms := left_ms + g.inc_s * 1000;
    update public.chess_games set moves = case when moves = '' then p_uci else moves || ' ' || p_uci end, ply = ply + 1,
           w_ms = case when side = 0 then left_ms else w_ms end, b_ms = case when side = 1 then left_ms else b_ms end,
           turn_at = clock_timestamp(), draw_by = null, claim_w = null, claim_b = null where id = p_id;
    if g.ply + 1 >= 600 then perform public.chess_finish(p_id, '1/2-1/2', 'length'); end if;
  end if;
  select * into g from public.chess_games where id = p_id;
  return public.chess_row(g);
end;
$$;

-- the current state of a game (also notices that a clock has run out)
create or replace function public.chess_game(p_id uuid)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare g public.chess_games%rowtype;
begin
  if not public.is_member() then raise exception 'not_member'; end if;
  perform public.chess_flag_if_late(p_id);
  select * into g from public.chess_games where id = p_id;
  if not found then return null; end if;
  return public.chess_row(g);
end;
$$;

create or replace function public.chess_resign(p_id uuid)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); g public.chess_games%rowtype;
begin
  select * into g from public.chess_games where id = p_id for update;
  if not found or me is null or me not in (g.white, g.black) then raise exception 'gone'; end if;
  if g.status = 'live' then
    if g.ply < 2 then update public.chess_games set status = 'void', reason = 'aborted', ended_at = now() where id = p_id;
    else perform public.chess_finish(p_id, case when me = g.white then '0-1' else '1-0' end, 'resign'); end if;
  end if;
  select * into g from public.chess_games where id = p_id;
  return public.chess_row(g);
end;
$$;

-- p_do: offer | accept | decline
create or replace function public.chess_draw(p_id uuid, p_do text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); g public.chess_games%rowtype; mine text; theirs text;
begin
  select * into g from public.chess_games where id = p_id for update;
  if not found or me is null or me not in (g.white, g.black) then raise exception 'gone'; end if;
  if g.status = 'live' then
    mine := case when me = g.white then 'w' else 'b' end; theirs := case when mine = 'w' then 'b' else 'w' end;
    if p_do in ('offer', 'accept') and g.draw_by = theirs then perform public.chess_finish(p_id, '1/2-1/2', 'agreed');
    elsif p_do = 'offer' and g.ply >= 2 then update public.chess_games set draw_by = mine where id = p_id;
    elsif p_do = 'decline' and g.draw_by = theirs then update public.chess_games set draw_by = null where id = p_id;
    end if;
  end if;
  select * into g from public.chess_games where id = p_id;
  return public.chess_row(g);
end;
$$;

-- Spare road while the referee function is not reachable: each browser reports the ending it sees on the board.
-- Admitting your own defeat counts at once; anything else needs the same report from both players.
create or replace function public.chess_claim(p_id uuid, p_ply int, p_result text, p_reason text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); g public.chess_games%rowtype; v text;
begin
  select * into g from public.chess_games where id = p_id for update;
  if not found or me is null or me not in (g.white, g.black) then raise exception 'gone'; end if;
  if g.status = 'live' and p_ply = g.ply and p_result in ('1-0', '0-1', '1/2-1/2') and p_reason in ('mate', 'stalemate', 'material', 'repetition', 'fifty')
     and (p_reason = 'mate') = (p_result <> '1/2-1/2') then
    v := p_result || '|' || p_reason;
    if (me = g.white and p_result = '0-1') or (me = g.black and p_result = '1-0') or v = (case when me = g.white then g.claim_b else g.claim_w end) then
      perform public.chess_finish(p_id, p_result, p_reason);
    elsif me = g.white then update public.chess_games set claim_w = v where id = p_id;
    else update public.chess_games set claim_b = v where id = p_id;
    end if;
  end if;
  select * into g from public.chess_games where id = p_id;
  return public.chess_row(g);
end;
$$;

-- Spare road, part 2: "my opponent's move is impossible" while the referee is not reachable. The game is cancelled
-- without rating changes and shown to the admin (Chess → Admin), who can block a player who cheats or reports falsely.
create or replace function public.chess_dispute(p_id uuid)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); g public.chess_games%rowtype;
begin
  select * into g from public.chess_games where id = p_id for update;
  if not found or me is null or me not in (g.white, g.black) then raise exception 'gone'; end if;
  if g.status = 'live' then
    update public.chess_games set status = 'void', reason = 'dispute', reported_by = me, ended_at = now() where id = p_id returning * into g;
  end if;
  return public.chess_row(g);
end;
$$;

-- The referee's verdict (Edge Function chess-referee, service key only). p_reason: mate, stalemate, material,
-- repetition, fifty, or illegal (the player who made an impossible move loses).
create or replace function public.chess_judge(p_id uuid, p_result text, p_reason text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if p_result not in ('1-0', '0-1', '1/2-1/2') or p_reason not in ('mate', 'stalemate', 'material', 'repetition', 'fifty', 'illegal') then raise exception 'bad_verdict'; end if;
  perform public.chess_finish(p_id, p_result, p_reason);
end;
$$;

-- the lobby: me, my game, open challenges, games being played. Also tidies up (old challenges, clocks that ran out).
create or replace function public.chess_lobby()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); r record; v_block boolean;
begin
  if not public.is_member() then raise exception 'not_member'; end if;
  delete from public.chess_games where status = 'open' and created_at < now() - interval '20 minutes';
  delete from public.chess_games where status = 'void' and reason = 'aborted' and ended_at < now() - interval '7 days';
  for r in select id from public.chess_games where status = 'live'
            and (case when ply % 2 = 0 then w_ms else b_ms end) - extract(epoch from clock_timestamp() - turn_at) * 1000 < -1500 limit 20 loop
    perform public.chess_flag_if_late(r.id);
  end loop;
  select coalesce(blocked, false) into v_block from public.chess_players where profile_id = me;
  return jsonb_build_object(
    'me', public.chess_who(me) || jsonb_build_object('blocked', coalesce(v_block, false), 'admin', public.is_admin(),
          'rank', (select 1 + count(*) from public.chess_players c where c.games > 0 and not c.blocked
                    and c.rating > coalesce((select rating from public.chess_players where profile_id = me), 1200)),
          'record', (select jsonb_build_object('w', wins, 'd', draws, 'l', losses, 'peak', peak) from public.chess_players where profile_id = me)),
    'mine', (select id from public.chess_games where status = 'live' and me in (white, black) order by started_at desc limit 1),
    'open', coalesce((select jsonb_agg(jsonb_build_object('id', g.id, 'who', public.chess_who(g.host), 'base', g.base_s, 'inc', g.inc_s,
              'rated', g.rated, 'color', g.host_color, 'mine', g.host = me, 'for_me', g.invited = me,
              'invited', case when g.host = me and g.invited is not null then public.chess_who(g.invited) end) order by (g.invited = me) desc nulls last, g.created_at desc)
              from public.chess_games g where g.status = 'open' and (g.invited is null or g.invited = me or g.host = me)), '[]'::jsonb),
    'live', coalesce((select jsonb_agg(x.j) from (select jsonb_build_object('id', g.id, 'white', public.chess_who(g.white), 'black', public.chess_who(g.black),
              'base', g.base_s, 'inc', g.inc_s, 'ply', g.ply, 'rated', g.rated) j
              from public.chess_games g where g.status = 'live' order by g.started_at desc limit 20) x), '[]'::jsonb));
end;
$$;

-- start of this week (Monday) / this month in school time
create or replace function public.chess_since(p_period text)
returns timestamptz language sql stable set search_path = '' as $$
  select case p_period
    when 'week' then date_trunc('week', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent'
    when 'month' then date_trunc('month', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent'
    else '2000-01-01'::timestamptz end
$$;

-- Leaderboard, open to every visitor. p_board: rating (all time) | week | month (points: win 1, draw ½).
create or replace function public.chess_top(p_board text default 'rating', p_limit int default 50)
returns table (id uuid, name text, cls text, rating int, games int, wins int, draws int, losses int, pts numeric, delta int)
language sql stable security definer set search_path = '' as $$
  select * from (
    select p.id, coalesce(nullif(trim(p.full_name), ''), '—') as name,
           case when p.role = 'student' then coalesce(nullif(trim(p.class_name), ''), 'student') else p.role end as cls,
           c.rating, c.games, c.wins, c.draws, c.losses, (c.wins + c.draws * 0.5)::numeric as pts, (c.rating - 1200) as delta
      from public.chess_players c join public.profiles p on p.id = c.profile_id
     where p_board = 'rating' and c.games > 0 and not c.blocked and p.role in ('student', 'teacher', 'admin')
    union all
    select p.id, coalesce(nullif(trim(p.full_name), ''), '—'),
           case when p.role = 'student' then coalesce(nullif(trim(p.class_name), ''), 'student') else p.role end,
           c.rating, t.n::int, t.w::int, t.d::int, t.l::int, (t.w + t.d * 0.5)::numeric, t.dl::int
      from (select who, count(*) n, sum((s = 1)::int) w, sum((s = 0.5)::int) d, sum((s = 0)::int) l, sum(dl) dl from (
              select g.white as who, case g.result when '1-0' then 1 when '0-1' then 0 else 0.5 end as s, g.w_delta as dl
                from public.chess_games g where g.status = 'done' and g.rated and g.ended_at >= public.chess_since(p_board)
              union all
              select g.black, case g.result when '0-1' then 1 when '1-0' then 0 else 0.5 end, g.b_delta
                from public.chess_games g where g.status = 'done' and g.rated and g.ended_at >= public.chess_since(p_board)) u
             where who is not null group by who) t
      join public.chess_players c on c.profile_id = t.who join public.profiles p on p.id = t.who
     where p_board in ('week', 'month') and not c.blocked and p.role in ('student', 'teacher', 'admin')) q
  order by case when p_board = 'rating' then q.rating else 0 end desc, q.pts desc, q.delta desc, q.games desc, q.name
  limit least(greatest(coalesce(p_limit, 50), 1), 100)
$$;

-- Class against class (students only): points won by a class's players in rated games. p_period: week | month | all
create or replace function public.chess_top_classes(p_period text default 'month')
returns table (cls text, players int, games int, pts numeric, best int)
language sql stable security definer set search_path = '' as $$
  select trim(p.class_name), count(distinct u.who)::int, count(*)::int, sum(u.s)::numeric, max(c.rating)
    from (select g.white as who, case g.result when '1-0' then 1 when '0-1' then 0 else 0.5 end as s
            from public.chess_games g where g.status = 'done' and g.rated and g.ended_at >= public.chess_since(p_period)
          union all
          select g.black, case g.result when '0-1' then 1 when '1-0' then 0 else 0.5 end
            from public.chess_games g where g.status = 'done' and g.rated and g.ended_at >= public.chess_since(p_period)) u
    join public.profiles p on p.id = u.who join public.chess_players c on c.profile_id = u.who
   where p.role = 'student' and nullif(trim(p.class_name), '') is not null and not c.blocked
   group by 1 order by 4 desc, 3, 1 limit 40
$$;

-- finished games of a member (default: mine), newest first
create or replace function public.chess_history(p_who uuid default null, p_limit int default 30)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare who uuid := coalesce(p_who, (select auth.uid()));
begin
  if not public.is_member() then raise exception 'not_member'; end if;
  return coalesce((select jsonb_agg(x.j) from (
    select jsonb_build_object('id', g.id, 'at', g.ended_at, 'white', g.white = who, 'opp', public.chess_who(case when g.white = who then g.black else g.white end),
             'result', g.result, 'reason', g.reason, 'delta', case when g.white = who then g.w_delta else g.b_delta end,
             'ply', g.ply, 'base', g.base_s, 'inc', g.inc_s, 'rated', g.rated) j
      from public.chess_games g where g.status = 'done' and who in (g.white, g.black)
     order by g.ended_at desc limit least(greatest(coalesce(p_limit, 30), 1), 100)) x), '[]'::jsonb);
end;
$$;

-- find a member to challenge by name
create or replace function public.chess_find(p_q text)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); q text := trim(coalesce(p_q, ''));
begin
  if not public.is_member() then raise exception 'not_member'; end if;
  if char_length(q) < 2 then return '[]'::jsonb; end if;
  return coalesce((select jsonb_agg(public.chess_who(x.id)) from (
    select p.id from public.profiles p left join public.chess_players c on c.profile_id = p.id
     where p.id <> me and p.role in ('student', 'teacher', 'admin') and not coalesce(c.blocked, false)
       and p.full_name ilike '%' || replace(replace(replace(q, '\', '\\'), '%', '\%'), '_', '\_') || '%'
     order by p.full_name limit 12) x), '[]'::jsonb);
end;
$$;

-- small card for the portal profile page
create or replace function public.chess_card(p_who uuid)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_member() then raise exception 'not_member'; end if;
  return (select jsonb_build_object('rating', c.rating, 'peak', c.peak, 'games', c.games, 'wins', c.wins, 'draws', c.draws, 'losses', c.losses,
            'rank', (select 1 + count(*) from public.chess_players o where o.games > 0 and not o.blocked and o.rating > c.rating))
            from public.chess_players c where c.profile_id = p_who and c.games > 0 and not c.blocked);
end;
$$;

-- ===== admin =====
create or replace function public.chess_admin_data()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'admin_only'; end if;
  return jsonb_build_object(
    'games', coalesce((select jsonb_agg(x.j) from (select jsonb_build_object('id', g.id, 'status', g.status, 'white', public.chess_who(g.white), 'black', public.chess_who(g.black),
               'result', g.result, 'reason', g.reason, 'rated', g.rated, 'ply', g.ply, 'w_delta', g.w_delta, 'b_delta', g.b_delta,
               'at', coalesce(g.ended_at, g.started_at), 'reported_by', g.reported_by) j
               from public.chess_games g where g.status in ('done', 'void', 'live') order by coalesce(g.ended_at, g.started_at) desc limit 60) x), '[]'::jsonb),
    'blocked', coalesce((select jsonb_agg(public.chess_who(c.profile_id)) from public.chess_players c where c.blocked), '[]'::jsonb));
end;
$$;

-- cancel a finished game and give the rating points back
create or replace function public.chess_admin_void(p_id uuid)
returns void language plpgsql security definer set search_path = '' as $$
declare g public.chess_games%rowtype; sw numeric;
begin
  if not public.is_admin() then raise exception 'admin_only'; end if;
  select * into g from public.chess_games where id = p_id for update;
  if not found then raise exception 'gone'; end if;
  if g.status = 'live' then update public.chess_games set status = 'void', reason = 'admin', ended_at = now() where id = p_id; return; end if;
  if g.status <> 'done' then return; end if;
  if g.rated then
    sw := case g.result when '1-0' then 1 when '0-1' then 0 else 0.5 end;
    update public.chess_players set rating = rating - g.w_delta, games = greatest(0, games - 1), wins = greatest(0, wins - (sw = 1)::int),
           draws = greatest(0, draws - (sw = 0.5)::int), losses = greatest(0, losses - (sw = 0)::int) where profile_id = g.white;
    update public.chess_players set rating = rating - g.b_delta, games = greatest(0, games - 1), wins = greatest(0, wins - (sw = 0)::int),
           draws = greatest(0, draws - (sw = 0.5)::int), losses = greatest(0, losses - (sw = 1)::int) where profile_id = g.black;
  end if;
  update public.chess_games set status = 'void', reason = 'admin', w_delta = 0, b_delta = 0 where id = p_id;
end;
$$;

-- stop (or allow again) a member's online chess; their running game is cancelled
create or replace function public.chess_admin_block(p_who uuid, p_on boolean)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'admin_only'; end if;
  insert into public.chess_players (profile_id, blocked) values (p_who, coalesce(p_on, true))
  on conflict (profile_id) do update set blocked = excluded.blocked, updated_at = now();
  if coalesce(p_on, true) then
    delete from public.chess_games where status = 'open' and host = p_who;
    update public.chess_games set status = 'void', reason = 'admin', ended_at = now() where status = 'live' and p_who in (white, black);
  end if;
end;
$$;

-- ===== who may call what =====
revoke all on function public.chess_uid(), public.chess_who(uuid), public.chess_row(public.chess_games), public.chess_finish(uuid, text, text),
  public.chess_flag_if_late(uuid), public.chess_new(int, int, text, boolean, uuid), public.chess_cancel(uuid), public.chess_join(uuid),
  public.chess_move(uuid, int, text), public.chess_game(uuid), public.chess_resign(uuid), public.chess_draw(uuid, text),
  public.chess_claim(uuid, int, text, text), public.chess_dispute(uuid), public.chess_judge(uuid, text, text), public.chess_lobby(),
  public.chess_since(text), public.chess_top(text, int), public.chess_top_classes(text), public.chess_history(uuid, int), public.chess_find(text),
  public.chess_card(uuid), public.chess_admin_data(), public.chess_admin_void(uuid), public.chess_admin_block(uuid, boolean) from public, anon, authenticated;
grant execute on function public.chess_new(int, int, text, boolean, uuid), public.chess_cancel(uuid), public.chess_join(uuid),
  public.chess_move(uuid, int, text), public.chess_game(uuid), public.chess_resign(uuid), public.chess_draw(uuid, text),
  public.chess_claim(uuid, int, text, text), public.chess_dispute(uuid), public.chess_lobby(), public.chess_history(uuid, int), public.chess_find(text),
  public.chess_card(uuid), public.chess_admin_data(), public.chess_admin_void(uuid), public.chess_admin_block(uuid, boolean) to authenticated;
grant execute on function public.chess_top(text, int), public.chess_top_classes(text), public.chess_since(text) to anon, authenticated;
grant execute on function public.chess_judge(uuid, text, text) to service_role;
