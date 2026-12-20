-- 162: DTM question bank — difficulty from real answers (20 Dec 2026). Needs 112, 114, 116, 117 and 161. Safe to run twice. Replaces nothing.
--
-- Step 2 of the difficulty work. Every scanned answer sheet (school tests qx_results and other schools' tests gx_results) says
-- for every question whether the student got it right. qb_stats_refresh() counts that per bank question:
--   seen  = students who had the question (a cancelled question, item "v", does not count; a part the student did not sit does not count)
--   right = students whose answer is the key of today's frozen booklet ("a", so a key fixed later with qx_fix / gx_fix counts)
--   p     = right / seen (how easy: 0.85 = 85 % got it right)
--   d     = p among the strongest 27 % of that test minus p among the weakest 27 % ("discrimination"; a good question is about +0.3,
--           below 0 means strong students fail it more often than weak ones: very often a wrong key or two right options)
-- With at least MIN_SEEN (20) students a question gets diff_by = 'data': p > 0.70 easy, p < 0.30 hard, else medium.
-- A level set by a teacher (diff_by = 'teacher') is never changed. A question with d < 0 (and 30+ students) gets a "needs checking"
-- line (check_why, see 157) if it has none, so a person looks at its key; this job is the only writer of such lines apart from imports.
-- Blank answers count as wrong (as in the DTM). Student names never enter qb_stats.

create table if not exists public.qb_stats (
  question_id bigint primary key references public.qb_questions(id) on delete cascade,
  seen int not null default 0,
  right_n int not null default 0,
  blank_n int not null default 0,
  p numeric(4,3),
  d numeric(4,3),
  updated_at timestamptz not null default now()
);
alter table public.qb_stats enable row level security;
revoke all on public.qb_stats from anon, authenticated;

-- one row per (student sheet, question): did the student get it right, and is the student in the strong / weak group of that test
create or replace function public.qb_answer_rows()
returns table (question_id bigint, ok boolean, blank boolean, grp text)
language sql stable security definer set search_path = '' as $$
  with sheets as (
    select 'qx' || r.exam_id k, r.answers, b.items, s.parts, r.points
      from public.qx_results r join public.qx_sheets s on s.code = r.code join public.qx_booklets b on b.id = s.booklet_id
    union all
    select 'gx' || r.test_id, r.answers, b.items, null::text[], r.points
      from public.gx_results r join public.gx_sheets s on s.code = r.code
      join public.gx_booklets b on b.test_id = s.test_id and b.no = s.booklet_no
  ), ranked as (
    select sh.*, percent_rank() over (partition by sh.k order by sh.points) pr, count(*) over (partition by sh.k) n from sheets sh
  )
  select (y->>'q')::bigint,
         substr(rk.answers, (y->>'n')::int, 1) = substr('ABCD', (y->>'a')::int + 1, 1),
         substr(rk.answers, (y->>'n')::int, 1) = '-',
         case when rk.n < 10 then null when rk.pr >= 0.73 then 'hi' when rk.pr <= 0.27 then 'lo' end
    from ranked rk, jsonb_array_elements(rk.items) y
   where y ? 'q' and not coalesce((y->>'v')::boolean, false)
     and (rk.parts is null or y->>'part' = any (rk.parts))
$$;
revoke all on function public.qb_answer_rows() from public, anon, authenticated;

create or replace function public.qb_stats_refresh()
returns jsonb language plpgsql security definer set search_path = '' as $$
declare min_seen constant int := 20; n_stats int; n_level int; n_flag int;
begin
  with a as (
    select question_id, count(*) seen, count(*) filter (where ok) right_n, count(*) filter (where blank) blank_n,
           avg(ok::int) filter (where grp = 'hi') p_hi, avg(ok::int) filter (where grp = 'lo') p_lo,
           count(*) filter (where grp = 'hi') n_hi, count(*) filter (where grp = 'lo') n_lo
      from public.qb_answer_rows() group by 1
  )
  insert into public.qb_stats (question_id, seen, right_n, blank_n, p, d, updated_at)
  select a.question_id, a.seen, a.right_n, a.blank_n, round(a.right_n::numeric / a.seen, 3),
         case when a.n_hi >= 5 and a.n_lo >= 5 then round((a.p_hi - a.p_lo)::numeric, 3) end, now()
    from a join public.qb_questions q on q.id = a.question_id
  on conflict (question_id) do update set seen = excluded.seen, right_n = excluded.right_n, blank_n = excluded.blank_n,
    p = excluded.p, d = excluded.d, updated_at = now()
  where (qb_stats.seen, qb_stats.right_n, qb_stats.blank_n, qb_stats.p, qb_stats.d)
        is distinct from (excluded.seen, excluded.right_n, excluded.blank_n, excluded.p, excluded.d);
  get diagnostics n_stats = row_count;

  update public.qb_questions q set difficulty = case when s.p > 0.70 then 1 when s.p < 0.30 then 3 else 2 end, diff_by = 'data'
    from public.qb_stats s
   where s.question_id = q.id and s.seen >= min_seen and coalesce(q.diff_by, 'rule') <> 'teacher'
     and (q.diff_by is distinct from 'data' or q.difficulty is distinct from case when s.p > 0.70 then 1 when s.p < 0.30 then 3 else 2 end);
  get diagnostics n_level = row_count;

  update public.qb_questions q
     set check_why = format('Natiyjeler: kúshli oqıwshılar hálsizlerden kóbirek qáte islegen (D = %s, %s oqıwshı, %s %% durıs). Kilti durıs pa?',
                            s.d, s.seen, round(s.p * 100))
    from public.qb_stats s
   where s.question_id = q.id and s.seen >= 30 and s.d < 0 and q.check_why is null and q.status <> 'out';
  get diagnostics n_flag = row_count;

  return jsonb_build_object('stats', n_stats, 'levels', n_level, 'flagged', n_flag);
end $$;
revoke all on function public.qb_stats_refresh() from public, anon, authenticated;

-- the weekly rule refresh (161) leaves 'data' rows alone already (it only touches diff_by = 'rule')

do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'qb-stats-refresh';
    perform cron.schedule('qb-stats-refresh', '30 21 * * *', 'select public.qb_stats_refresh()');   -- every night 02:30 Tashkent
  end if;
end $$;

select public.qb_stats_refresh();
