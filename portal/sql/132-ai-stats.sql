-- 132: statistics for the AI check (bank.html#ai, Dec 2026). Safe to run twice. Needs 128, 129 (and 130 is fine before or after).
--  * qb_ai_seen: one row per computer and 10-minute slot in which its bridge called the portal (on/off history).
--    Filled by the trigger qb_ai_seen_log on qb_ai_workers.last_seen, so the bridge itself does not change (no reinstall).
--    busy = the bridge had questions in hand (info.inbox > 0) and was not paused. Kept 120 days.
--    The first run fills the past from the saved checks (a slot with a finished check = busy).
--  * qb_ai_stats(p_days): admins only, one call for the statistics section of the page: speed per computer, the thinking
--    limit per model (how many hit it, how many tokens answers really use), the on/off timeline, checks per day,
--    progress through the bank, and the numbers the page needs to estimate what the same checks would cost on a paid API.
--    The money is worked out in the page (bank-ai.js, prices in AI_PRICES): prices change, the database only counts.
--  qb_ai_checks keeps one row per question and model (a re-check replaces it), so "checks per day" counts the latest checks.

create table if not exists public.qb_ai_seen (
  worker text not null references public.qb_ai_workers(name) on delete cascade on update cascade,
  slot timestamptz not null,
  busy boolean not null default false,
  primary key (worker, slot)
);
comment on table public.qb_ai_seen is 'On/off history of AI-check computers: one row per 10-minute slot in which the bridge called. Filled by trigger qb_ai_seen_log.';
alter table public.qb_ai_seen enable row level security;
revoke all on public.qb_ai_seen from anon, authenticated;

create or replace function public.qb_ai_slot(t timestamptz) returns timestamptz language sql immutable as $$
  select date_bin('10 minutes', t, timestamptz '2000-01-01 00:00+00')
$$;

create or replace function public.qb_ai_seen_log() returns trigger
language plpgsql security definer set search_path = public as $$
declare b boolean;
begin
  if new.last_seen is null or new.last_seen is not distinct from old.last_seen then return new; end if;
  b := not new.paused and coalesce(case when (new.info->>'inbox') ~ '^[0-9]{1,6}$' then (new.info->>'inbox')::int > 0 end, false);
  insert into public.qb_ai_seen (worker, slot, busy) values (new.name, public.qb_ai_slot(new.last_seen), b)
  on conflict (worker, slot) do update set busy = public.qb_ai_seen.busy or excluded.busy;
  -- now and then throw away the oldest rows (about once in 500 calls = a few times a day)
  if random() < 0.002 then delete from public.qb_ai_seen where slot < now() - interval '120 days'; end if;
  return new;
end $$;
revoke all on function public.qb_ai_seen_log() from public, anon, authenticated;

drop trigger if exists qb_ai_seen_log on public.qb_ai_workers;
create trigger qb_ai_seen_log after update of last_seen on public.qb_ai_workers
  for each row execute function public.qb_ai_seen_log();

-- the past: every slot with a finished check counts as busy (only computers that still exist)
insert into public.qb_ai_seen (worker, slot, busy)
select distinct c.worker, public.qb_ai_slot(c.checked_at), true
from public.qb_ai_checks c join public.qb_ai_workers w on w.name = c.worker
on conflict (worker, slot) do nothing;

create or replace function public.qb_ai_stats(p_days int default 14)
returns jsonb language plpgsql security definer set search_path = public stable as $$
declare d int := least(greatest(coalesce(p_days, 14), 1), 60);
        tz text := 'Asia/Tashkent';
        since timestamptz;
        today date := (now() at time zone 'Asia/Tashkent')::date;
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  since := ((today - (d - 1))::timestamp at time zone tz);
  return jsonb_build_object(
    'now', now(), 'days', d, 'today', today,

    -- speed per computer: all its latest checks, and in the chosen days how many hours it was on / busy
    'workers', coalesce((select jsonb_agg(x order by x->>'name') from (
      select jsonb_build_object('name', w.name, 'active', w.active,
        'n', (select count(*) from public.qb_ai_checks c where c.worker = w.name),
        'n_days', (select count(*) from public.qb_ai_checks c where c.worker = w.name and c.checked_at >= since),
        'secs', (select round(avg(c.seconds)) from public.qb_ai_checks c where c.worker = w.name and c.seconds > 0),
        'tok', (select round(avg(c.tokens)) from public.qb_ai_checks c where c.worker = w.name and c.tokens > 0),
        'tok_p90', (select percentile_disc(0.9) within group (order by c.tokens) from public.qb_ai_checks c where c.worker = w.name and c.tokens > 0),
        'tok_s', (select round(sum(c.tokens) / nullif(sum(c.seconds), 0), 1) from public.qb_ai_checks c where c.worker = w.name and c.seconds > 0),
        'agree_pct', (select round(100.0 * count(*) filter (where c.agrees) / nullif(count(*), 0)) from public.qb_ai_checks c where c.worker = w.name),
        'on_h', (select round(count(*) / 6.0, 1) from public.qb_ai_seen s where s.worker = w.name and s.slot >= since),
        'busy_h', (select round(count(*) filter (where s.busy) / 6.0, 1) from public.qb_ai_seen s where s.worker = w.name and s.slot >= since)) x
      from public.qb_ai_workers w
      where w.active or exists (select 1 from public.qb_ai_checks c where c.worker = w.name)) s), '[]'::jsonb),

    -- thinking limit per model: "hit" = no answer and the tokens reached the job's limit (97 % or more)
    'models', coalesce((select jsonb_agg(x order by x->>'model') from (
      select jsonb_build_object('model', c.model,
        'n', count(*),
        'answered', count(*) filter (where c.agrees is not null),
        'none', count(*) filter (where c.agrees is null),
        'hit', count(*) filter (where c.agrees is null and c.tokens > 0 and j.max_tokens > 0 and c.tokens >= 0.97 * j.max_tokens),
        'limit', mode() within group (order by j.max_tokens),
        'p50', percentile_disc(0.5) within group (order by c.tokens) filter (where c.agrees is not null and c.tokens > 0),
        'p90', percentile_disc(0.9) within group (order by c.tokens) filter (where c.agrees is not null and c.tokens > 0),
        'p95', percentile_disc(0.95) within group (order by c.tokens) filter (where c.agrees is not null and c.tokens > 0),
        'max', max(c.tokens) filter (where c.agrees is not null),
        'secs', round(avg(c.seconds) filter (where c.seconds > 0))) x
      from public.qb_ai_checks c left join public.qb_ai_jobs j on j.question_id = c.question_id and j.model = c.model
      group by c.model) s), '[]'::jsonb),

    -- on/off timeline of the last (up to 14) days: per computer and day a string of 144 signs, one per 10 minutes
    -- (0 = off, 1 = on, 2 = on and working), Tashkent time
    'timeline', coalesce((select jsonb_agg(jsonb_build_object('name', w.name, 'days', (
        select jsonb_agg(jsonb_build_object('day', dd.day,
          's', (select string_agg(case when s.busy then '2' when s.slot is not null then '1' else '0' end, '' order by g)
                from generate_series((dd.day::timestamp at time zone tz), (dd.day::timestamp at time zone tz) + interval '23 hours 50 minutes', interval '10 minutes') g
                left join public.qb_ai_seen s on s.worker = w.name and s.slot = g)) order by dd.day desc)
        from (select (today - k) as day from generate_series(0, least(d, 14) - 1) k) dd)) order by w.name)
      from public.qb_ai_workers w where w.active), '[]'::jsonb),

    -- latest checks per day (Tashkent)
    'daily', coalesce((select jsonb_agg(jsonb_build_object('day', dd.day, 'n', coalesce(c.n, 0), 'agree', coalesce(c.agree, 0),
        'differ', coalesce(c.differ, 0), 'none', coalesce(c.none, 0)) order by dd.day)
      from (select (today - k) as day from generate_series(0, d - 1) k) dd
      left join (select (checked_at at time zone tz)::date as day, count(*) n, count(*) filter (where agrees) agree,
                        count(*) filter (where agrees = false) differ, count(*) filter (where agrees is null) none
                 from public.qb_ai_checks where checked_at >= since group by 1) c on c.day = dd.day), '[]'::jsonb),

    -- progress through the bank: questions the AI can read (no picture, no reading text, not rejected)
    'progress', (select jsonb_build_object('usable', count(*),
        'checked', count(*) filter (where exists (select 1 from public.qb_ai_checks c where c.question_id = q.id)),
        'answered', count(*) filter (where exists (select 1 from public.qb_ai_checks c where c.question_id = q.id and c.agrees is not null)))
      from public.qb_questions q where q.status in ('ok', 'draft') and q.image is null and q.passage_id is null),

    -- for the "money saved" estimate: what was sent and what came back, over all saved checks
    'cost', (select jsonb_build_object('n', count(*), 'out_tokens', coalesce(sum(c.tokens), 0),
        'in_chars', coalesce(sum(length(q.prompt) + length(q.options::text)), 0),
        'n_days', count(*) filter (where c.checked_at >= since),
        'out_days', coalesce(sum(c.tokens) filter (where c.checked_at >= since), 0),
        'in_days', coalesce(sum(length(q.prompt) + length(q.options::text)) filter (where c.checked_at >= since), 0))
      from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id)
  );
end $$;
revoke all on function public.qb_ai_stats(int) from public, anon;
grant execute on function public.qb_ai_stats(int) to authenticated;
