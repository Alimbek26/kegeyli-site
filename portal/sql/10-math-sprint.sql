-- =====================================================================
-- Kegeyli site · MATHS SPRINT GAME (public page sprint/)
-- Run after 01–09. Safe to run again.
-- Anyone can play and put a score on the leaderboard (no login).
-- A game must be started on the server first (start_sprint) and the score can only be sent
-- once, 60+ seconds later, so scores can't simply be posted without playing.
-- Staff can delete bad names / scores in the portal (Admin → Comments → Maths sprint).
-- =====================================================================

create table if not exists public.sprint_runs (
  token uuid primary key default gen_random_uuid(),
  level smallint not null check (level between 1 and 3),
  started_at timestamptz not null default now(),
  used boolean not null default false
);
create index if not exists sprint_runs_started_idx on public.sprint_runs (started_at);

create table if not exists public.sprint_scores (
  id bigint generated always as identity primary key,
  run uuid unique,
  name text not null check (char_length(name) between 2 and 40),
  cls text not null check (cls = 'guest' or cls ~ '^(5|6|7|8|9|10|11)-[A-D]$'),
  level smallint not null check (level between 1 and 3),
  score smallint not null check (score between 0 and 80),
  lang text not null default 'kaa' check (lang in ('kaa','en','uz','ru')),
  created_at timestamptz not null default now()
);
create index if not exists sprint_scores_board_idx on public.sprint_scores (level, created_at desc, score desc);
create index if not exists sprint_scores_cls_idx on public.sprint_scores (cls, created_at desc);

alter table public.sprint_runs enable row level security;
alter table public.sprint_scores enable row level security;
revoke all on public.sprint_runs from anon, authenticated;
revoke all on public.sprint_scores from anon;
grant select, delete on public.sprint_scores to authenticated;
drop policy if exists "staff read sprint" on public.sprint_scores;
create policy "staff read sprint" on public.sprint_scores for select to authenticated using (public.is_staff());
drop policy if exists "staff delete sprint" on public.sprint_scores;
create policy "staff delete sprint" on public.sprint_scores for delete to authenticated using (public.is_staff());

-- Level a class plays in the class battle: 5–6 → 1, 7–8 → 2, 9–11 → 3
create or replace function public.sprint_class_level(p_cls text)
returns smallint language sql immutable set search_path = '' as $$
  select case when p_cls ~ '^(5|6)-' then 1 when p_cls ~ '^(7|8)-' then 2 when p_cls ~ '^(9|10|11)-' then 3 else null end::smallint;
$$;

-- Start of a period in school time (Asia/Samarkand)
create or replace function public.sprint_since(p_period text)
returns timestamptz language sql stable set search_path = '' as $$
  select case p_period
    when 'day'  then (date_trunc('day',  now() at time zone 'Asia/Samarkand')) at time zone 'Asia/Samarkand'
    when 'week' then (date_trunc('week', now() at time zone 'Asia/Samarkand')) at time zone 'Asia/Samarkand'
    else '2000-01-01'::timestamptz end;
$$;

-- 1) Start a game: returns a one-time token
create or replace function public.start_sprint(p_level int)
returns uuid language plpgsql security definer set search_path = '' as $$
declare v uuid;
begin
  if p_level not between 1 and 3 then raise exception 'bad_level'; end if;
  if (select count(*) from public.sprint_runs where started_at > now() - interval '1 minute') >= 400 then raise exception 'busy'; end if;
  delete from public.sprint_runs where started_at < now() - interval '1 day';
  insert into public.sprint_runs (level) values (p_level) returning token into v;
  return v;
end;
$$;

-- 2) Send the score of a finished game; returns the player's place this week at that level
create or replace function public.add_sprint_score(p_token uuid, p_name text, p_cls text, p_score int, p_lang text default 'kaa')
returns int language plpgsql security definer set search_path = '' as $$
declare r public.sprint_runs%rowtype;
        v_name text := left(trim(regexp_replace(coalesce(p_name, ''), '\s+', ' ', 'g')), 40);
        v_cls text := coalesce(p_cls, 'guest');
        v_since timestamptz := public.sprint_since('week');
        v_best int;
begin
  select * into r from public.sprint_runs where token = p_token for update;
  if not found or r.used then raise exception 'bad_run'; end if;
  if now() - r.started_at < interval '58 seconds' or now() - r.started_at > interval '15 minutes' then raise exception 'bad_time'; end if;
  if p_score is null or p_score < 0 or p_score > 80 then raise exception 'bad_score'; end if;
  if char_length(v_name) < 2 or v_name ~* '(https?://|www\.|t\.me/|@)' then raise exception 'bad_name'; end if;
  if not (v_cls = 'guest' or v_cls ~ '^(5|6|7|8|9|10|11)-[A-D]$') then v_cls := 'guest'; end if;
  update public.sprint_runs set used = true where token = p_token;
  insert into public.sprint_scores (run, name, cls, level, score, lang)
  values (p_token, v_name, v_cls, r.level, p_score, case when p_lang in ('kaa','en','uz','ru') then p_lang else 'kaa' end);
  -- place = 1 + number of other players (name+class) whose best this week is higher
  select max(score) into v_best from public.sprint_scores
   where level = r.level and created_at >= v_since and lower(name) = lower(v_name) and cls = v_cls;
  return 1 + (select count(*) from (
      select lower(name) n, cls, max(score) b from public.sprint_scores
       where level = r.level and created_at >= v_since group by 1, 2) t
     where t.b > v_best and not (t.n = lower(v_name) and t.cls = v_cls));
end;
$$;

-- 3) Leaderboard: best score of each player (name + class)
create or replace function public.sprint_board(p_level int, p_period text default 'week')
returns table (name text, cls text, score int, at timestamptz)
language sql stable security definer set search_path = '' as $$
  select distinct on (lower(s.name), s.cls) s.name, s.cls, s.score::int, s.created_at
    from public.sprint_scores s
   where s.level = p_level and s.created_at >= public.sprint_since(p_period)
   order by lower(s.name), s.cls, s.score desc, s.created_at
$$;
-- wrapper that sorts and limits (distinct on needs its own order)
create or replace function public.sprint_top(p_level int, p_period text default 'week')
returns table (name text, cls text, score int, at timestamptz)
language sql stable security definer set search_path = '' as $$
  select * from public.sprint_board(p_level, p_period) b order by b.score desc, b.at limit 20
$$;

-- 4) Class battle: team score = sum of the class's 5 best players ÷ 5 (at the class's own level)
create or replace function public.sprint_classes(p_period text default 'week')
returns table (cls text, players int, team numeric, best int)
language sql stable security definer set search_path = '' as $$
  with b as (
    select s.cls, lower(s.name) n, max(s.score) sc from public.sprint_scores s
     where s.cls <> 'guest' and s.level = public.sprint_class_level(s.cls) and s.created_at >= public.sprint_since(p_period)
     group by 1, 2),
  r as (select b.*, row_number() over (partition by b.cls order by b.sc desc) k from b)
  select r.cls, (select count(*) from b where b.cls = r.cls)::int, round(sum(r.sc) filter (where r.k <= 5) / 5.0, 1), max(r.sc)::int
    from r group by r.cls order by 3 desc, 4 desc
$$;

revoke all on function public.start_sprint(int) from public;
revoke all on function public.add_sprint_score(uuid, text, text, int, text) from public;
revoke all on function public.sprint_board(int, text) from public;
revoke all on function public.sprint_top(int, text) from public;
revoke all on function public.sprint_classes(text) from public;
grant execute on function public.start_sprint(int) to anon, authenticated;
grant execute on function public.add_sprint_score(uuid, text, text, int, text) to anon, authenticated;
grant execute on function public.sprint_top(int, text) to anon, authenticated;
grant execute on function public.sprint_classes(text) to anon, authenticated;
