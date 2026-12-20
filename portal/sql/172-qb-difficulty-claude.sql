-- 172: DTM question bank — difficulty rated by Claude through the Anthropic API (20 Dec 2026). Needs 165 and 170. Safe to run twice. Replaces nothing.
--
-- Faster and better than the local AI of 170 for the first big pass: the Edge Function "qb-rate-claude" (portal/functions/qb-rate-claude)
-- sends questions to Claude with the Message Batches API (half price, results within hours), using the ANTHROPIC_API_KEY secret that
-- the website assistant already has. The key never leaves Supabase. Claude also sees the right answer, so it can judge how close
-- the wrong options are. LEVEL 1–5 → difficulty 1–3 (qb_rate_level of 170), diff_by = 'claude', which ranks above 'ai':
-- qb_rate_finish (170) never changes a 'claude' level, and the question's waiting local-AI rating job is removed.
-- Order of trust stays: teacher > data (real answers, 166) > claude > ai > rule.
--
-- Pieces:
--   qb_rcl_batches / qb_rcl_items (no grants): one row per API batch (tokens, how many saved) and which question is in which batch;
--   qb_rcl_pick / qb_rcl_open / qb_rcl_save / qb_rcl_open_batches: used ONLY by the Edge Function (service_role);
--   qb_rcl_call(action, body): the SQL Editor / pg_cron way to call the function (secret cron_secrets 'qb_rate', made here, never shown);
--   pg_cron 'qb-rcl-collect' every 10 minutes: collects finished batches (does nothing when none is open).

create table if not exists public.qb_rcl_batches (
  id text primary key,                                   -- the API's batch id
  model text not null,
  n int not null,
  status text not null default 'open' check (status in ('open', 'ended', 'failed')),
  in_tok bigint, out_tok bigint, saved int, failed int, note text,
  created_at timestamptz not null default now(), ended_at timestamptz
);
create table if not exists public.qb_rcl_items (
  question_id bigint primary key references public.qb_questions(id) on delete cascade,
  batch_id text not null references public.qb_rcl_batches(id) on delete cascade,
  score smallint
);
alter table public.qb_rcl_batches enable row level security;
alter table public.qb_rcl_items enable row level security;
revoke all on public.qb_rcl_batches, public.qb_rcl_items from anon, authenticated;

insert into public.cron_secrets (name, value)
select 'qb_rate', encode(extensions.gen_random_bytes(24), 'hex')
 where not exists (select 1 from public.cron_secrets where name = 'qb_rate');

-- questions still without a better level than the local AI's, not yet sent, approved first; p_ids = exactly these (for tests)
create or replace function public.qb_rcl_pick(p_n int, p_ids bigint[] default null)
returns table (id bigint, subject text, lang text, prompt text, options jsonb, answer int, passage text)
language sql stable security definer set search_path = '' as $$
  with ids as materialized (          -- narrow first: only ids are sorted, the texts are read for the chosen ones (11 s → 0.2 s)
    select q.id from public.qb_questions q
     where q.status <> 'out' and q.image is null and coalesce(q.diff_by, 'rule') in ('rule', 'ai')
       and (p_ids is null or q.id = any (p_ids))
       and not exists (select 1 from public.qb_rcl_items i where i.question_id = q.id)
     order by (q.status = 'ok') desc, md5(q.id::text)
     limit least(greatest(p_n, 1), 10000))
  select q.id, t.subject, q.lang, q.prompt, q.options, q.answer, (select left(g.body, 6000) from public.qb_passages g where g.id = q.passage_id)
    from ids join public.qb_questions q on q.id = ids.id join public.qb_topics t on t.id = q.topic_id
$$;

create or replace function public.qb_rcl_open(p_batch text, p_model text, p_ids bigint[])
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  insert into public.qb_rcl_batches (id, model, n) values (p_batch, p_model, cardinality(p_ids));
  insert into public.qb_rcl_items (question_id, batch_id) select unnest(p_ids), p_batch on conflict (question_id) do nothing;
  get diagnostics n = row_count;
  return n;
end $$;

create or replace function public.qb_rcl_open_batches()
returns setof text language sql stable security definer set search_path = '' as $$
  select id from public.qb_rcl_batches where status = 'open' order by created_at
$$;

-- p_rows = [{"q": question id, "s": score 1-5 or null}]; a question whose answer had no level is taken out of qb_rcl_items so it can be sent again
create or replace function public.qb_rcl_save(p_batch text, p_rows jsonb, p_in bigint, p_out bigint, p_status text default 'ended', p_note text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare ok int; bad int;
begin
  with r as (select (x->>'q')::bigint q, public.qb_rate_level((x->>'s')::int) lv, (x->>'s')::int s from jsonb_array_elements(coalesce(p_rows, '[]')) x),
  up as (update public.qb_questions qq set difficulty = r.lv, diff_by = 'claude'
           from r where qq.id = r.q and r.lv is not null and coalesce(qq.diff_by, 'rule') in ('rule', 'ai') returning qq.id)
  select count(*) into ok from up;
  update public.qb_rcl_items i set score = (x->>'s')::smallint
    from jsonb_array_elements(coalesce(p_rows, '[]')) x
   where i.question_id = (x->>'q')::bigint and i.batch_id = p_batch and public.qb_rate_level((x->>'s')::int) is not null;
  delete from public.qb_rcl_items where batch_id = p_batch and score is null;   -- no level (or not in the results): may be sent again
  get diagnostics bad = row_count;
  -- the local AI need not rate these any more
  delete from public.qb_rate_jobs j using public.qb_rcl_items i
   where i.batch_id = p_batch and j.question_id = i.question_id and j.status = 'waiting';
  update public.qb_rcl_batches set status = p_status, in_tok = p_in, out_tok = p_out, saved = ok, failed = bad, note = p_note, ended_at = now()
   where id = p_batch;
  return jsonb_build_object('saved', ok, 'failed', bad);
end $$;

-- SQL Editor / pg_cron: call the Edge Function with the secret (the secret is read here and never shown)
create or replace function public.qb_rcl_call(p_action text, p_body jsonb default '{}')
returns bigint language plpgsql security definer set search_path = '' as $$
declare k text;
begin
  if p_action not in ('submit', 'collect') then raise exception 'unknown action'; end if;
  select value into k from public.cron_secrets where name = 'qb_rate';
  return net.http_post(
    url := 'https://giktgjvhfsijthmogjna.supabase.co/functions/v1/qb-rate-claude',
    headers := jsonb_build_object('Content-Type', 'application/json', 'X-Rate-Key', k),
    body := coalesce(p_body, '{}') || jsonb_build_object('action', p_action),
    timeout_milliseconds := 140000);
end $$;

-- admins: how far the Claude pass is (for the SQL Editor and, later, the AI tab)
create or replace function public.qb_rcl_stats()
returns table (batches int, open int, sent int, rated int, in_tok bigint, out_tok bigint)
language sql stable security definer set search_path = '' as $$
  select count(*)::int, count(*) filter (where status = 'open')::int, coalesce(sum(n), 0)::int, coalesce(sum(saved), 0)::int,
         coalesce(sum(in_tok), 0)::bigint, coalesce(sum(out_tok), 0)::bigint
    from public.qb_rcl_batches where coalesce(public.is_admin(), false) or current_user in ('postgres', 'service_role')
$$;

revoke all on function public.qb_rcl_pick(int, bigint[]), public.qb_rcl_open(text, text, bigint[]), public.qb_rcl_open_batches(),
  public.qb_rcl_save(text, jsonb, bigint, bigint, text, text), public.qb_rcl_call(text, jsonb) from public, anon, authenticated;
grant execute on function public.qb_rcl_pick(int, bigint[]), public.qb_rcl_open(text, text, bigint[]), public.qb_rcl_open_batches(),
  public.qb_rcl_save(text, jsonb, bigint, bigint, text, text) to service_role;
revoke all on function public.qb_rcl_stats() from public, anon;
grant execute on function public.qb_rcl_stats() to authenticated;

do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') and exists (select 1 from pg_extension where extname = 'pg_net') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'qb-rcl-collect';
    perform cron.schedule('qb-rcl-collect', '*/10 * * * *',
      $c$select public.qb_rcl_call('collect') where exists (select 1 from public.qb_rcl_batches where status = 'open')$c$);
  end if;
end $$;
