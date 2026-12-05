-- =====================================================================
-- Kegeyli site · LEADERBOARDS FOR THE QUIZ GAMES (games/words, games/flags, games/elements)
-- Same rules as the Maths sprint (10-math-sprint.sql): a game is started on the server,
-- the score is sent once, 60+ seconds later. Staff can delete scores in the portal.
-- =====================================================================
create table if not exists public.game_runs (
  token uuid primary key default gen_random_uuid(),
  game text not null,
  started_at timestamptz not null default now(),
  used boolean not null default false
);
create index if not exists game_runs_started_idx on public.game_runs (started_at);

create table if not exists public.game_scores (
  id bigint generated always as identity primary key,
  run uuid unique,
  game text not null check (game in ('words-ielts','words-sat','flags','capitals','el-name','el-sym')),
  name text not null check (char_length(name) between 2 and 40),
  cls text not null check (cls = 'guest' or cls ~ '^(5|6|7|8|9|10|11)-[A-D]$'),
  score smallint not null check (score between 0 and 80),
  lang text not null default 'kaa' check (lang in ('kaa','en','uz','ru')),
  created_at timestamptz not null default now()
);
create index if not exists game_scores_board_idx on public.game_scores (game, created_at desc, score desc);

alter table public.game_runs enable row level security;
alter table public.game_scores enable row level security;
revoke all on public.game_runs from anon, authenticated;
revoke all on public.game_scores from anon;
grant select, delete on public.game_scores to authenticated;
drop policy if exists "staff read games" on public.game_scores;
create policy "staff read games" on public.game_scores for select to authenticated using (public.is_staff());
drop policy if exists "staff delete games" on public.game_scores;
create policy "staff delete games" on public.game_scores for delete to authenticated using (public.is_staff());

create or replace function public.start_game(p_game text)
returns uuid language plpgsql security definer set search_path = '' as $$
declare v uuid;
begin
  if p_game not in ('words-ielts','words-sat','flags','capitals','el-name','el-sym') then raise exception 'bad_game'; end if;
  if (select count(*) from public.game_runs where started_at > now() - interval '1 minute') >= 400 then raise exception 'busy'; end if;
  delete from public.game_runs where started_at < now() - interval '1 day';
  insert into public.game_runs (game) values (p_game) returning token into v;
  return v;
end;
$$;

create or replace function public.add_game_score(p_token uuid, p_name text, p_cls text, p_score int, p_lang text default 'kaa')
returns int language plpgsql security definer set search_path = '' as $$
declare r public.game_runs%rowtype;
        v_name text := left(trim(regexp_replace(coalesce(p_name, ''), '\s+', ' ', 'g')), 40);
        v_cls text := coalesce(p_cls, 'guest');
        v_since timestamptz := public.sprint_since('week');
        v_best int;
begin
  select * into r from public.game_runs where token = p_token for update;
  if not found or r.used then raise exception 'bad_run'; end if;
  if now() - r.started_at < interval '58 seconds' or now() - r.started_at > interval '15 minutes' then raise exception 'bad_time'; end if;
  if p_score is null or p_score < 0 or p_score > 80 then raise exception 'bad_score'; end if;
  if char_length(v_name) < 2 or v_name ~* '(https?://|www\.|t\.me/|@)' then raise exception 'bad_name'; end if;
  if not (v_cls = 'guest' or v_cls ~ '^(5|6|7|8|9|10|11)-[A-D]$') then v_cls := 'guest'; end if;
  update public.game_runs set used = true where token = p_token;
  insert into public.game_scores (run, game, name, cls, score, lang)
  values (p_token, r.game, v_name, v_cls, p_score, case when p_lang in ('kaa','en','uz','ru') then p_lang else 'kaa' end);
  select max(score) into v_best from public.game_scores
   where game = r.game and created_at >= v_since and lower(name) = lower(v_name) and cls = v_cls;
  return 1 + (select count(*) from (
      select lower(name) n, cls, max(score) b from public.game_scores
       where game = r.game and created_at >= v_since group by 1, 2) t
     where t.b > v_best and not (t.n = lower(v_name) and t.cls = v_cls));
end;
$$;

create or replace function public.game_top(p_game text, p_period text default 'week')
returns table (name text, cls text, score int, at timestamptz)
language sql stable security definer set search_path = '' as $$
  select * from (
    select distinct on (lower(s.name), s.cls) s.name, s.cls, s.score::int, s.created_at
      from public.game_scores s
     where s.game = p_game and s.created_at >= public.sprint_since(p_period)
     order by lower(s.name), s.cls, s.score desc, s.created_at) b
  order by b.score desc, b.created_at limit 20
$$;

revoke all on function public.start_game(text) from public;
revoke all on function public.add_game_score(uuid, text, text, int, text) from public;
revoke all on function public.game_top(text, text) from public;
grant execute on function public.start_game(text) to anon, authenticated;
grant execute on function public.add_game_score(uuid, text, text, int, text) to anon, authenticated;
grant execute on function public.game_top(text, text) to anon, authenticated;
