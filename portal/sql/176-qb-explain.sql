-- 176: Solutions for the DTM paper tests. When a test is made (qx_booklets / gx_booklets get their frozen items), its questions
-- are queued; every 5 minutes the timer sends the queue to Claude (Message Batches API, Edge Function qb-rate-claude, actions
-- xsubmit / xcollect). Claude SOLVES each question first and writes a short explanation in the question's language.
--   * Claude's answer = the bank key and it is sure  -> status 'ok'   : the explanation may be printed and shown to students
--   * otherwise                                     -> status 'flag' : never printed or shown; admins see it on the test page
-- Options are shuffled in every booklet, so explanations never name a letter (the solutions paper prints each booklet's letter).
-- Safe to run twice. Replaces nothing. Needs 110/111 (bank + tests), 116 (guest tests), 172 (secret 'qb_rate' and the function).
-- Owner's decision 21 Dec 2026: a separate solutions paper next to the keys (printing it is the owner's choice), and the same
-- explanations on the student's page next to the paper-test result.

-- ===== 1. TABLES (no grants: only the functions below read them) =====
create table if not exists public.qb_xpl (
  question_id bigint primary key references public.qb_questions(id) on delete cascade,
  key smallint,                        -- the bank key (0-3) when Claude answered
  ai smallint,                         -- Claude's answer (0-3), null = none
  sure boolean,
  body text check (char_length(body) <= 3000),
  status text not null check (status in ('ok', 'flag')),
  model text, made_at timestamptz not null default now()
);
create table if not exists public.qb_xpl_queue (
  question_id bigint primary key references public.qb_questions(id) on delete cascade,
  batch_id text,                       -- set while it is in a running batch
  tries smallint not null default 0,
  why text not null default 'test' check (why in ('test', 'admin')),
  added_at timestamptz not null default now()
);
create table if not exists public.qb_xpl_batches (
  id text primary key, model text not null, n int not null,
  status text not null default 'open' check (status in ('open', 'ended', 'failed')),
  in_tok bigint, out_tok bigint, ok int, flagged int, failed int, note text,
  created_at timestamptz not null default now(), ended_at timestamptz
);
create table if not exists public.qb_xpl_settings (
  id int primary key default 1 check (id = 1),
  on_ boolean not null default true,
  model text not null default 'claude-sonnet-5-5' check (model in ('claude-haiku-5-5', 'claude-sonnet-5-5')),
  cap_usd numeric not null default 30 check (cap_usd > 0 and cap_usd <= 200),   -- per month (Tashkent), all solution batches together
  chunk int not null default 2000 check (chunk between 10 and 5000),
  last_req bigint, last_at timestamptz
);
insert into public.qb_xpl_settings (id) values (1) on conflict do nothing;
alter table public.qb_xpl enable row level security;
alter table public.qb_xpl_queue enable row level security;
alter table public.qb_xpl_batches enable row level security;
alter table public.qb_xpl_settings enable row level security;
revoke all on public.qb_xpl, public.qb_xpl_queue, public.qb_xpl_batches, public.qb_xpl_settings from public, anon, authenticated;
grant select, insert, update, delete on public.qb_xpl, public.qb_xpl_queue, public.qb_xpl_batches to service_role;
grant select on public.qb_xpl_settings to service_role;

-- ===== 2. QUEUE: a question needs a (new) solution when it has none for its current key =====
create or replace function public.qb_xpl_need(p_q bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.qb_questions q
                  where q.id = p_q and q.answer is not null and coalesce(q.kind, 'abcd') = 'abcd' and q.image is null
                    and not exists (select 1 from public.qb_xpl x where x.question_id = q.id and x.key = q.answer))
$$;
create or replace function public.qb_xpl_enqueue(p_ids bigint[], p_why text default 'test')
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  insert into public.qb_xpl_queue (question_id, why)
  select distinct u, p_why from unnest(p_ids) u where public.qb_xpl_need(u)
  on conflict (question_id) do nothing;
  get diagnostics n = row_count;
  return n;
end $$;
-- every new booklet of a school test or a guest test queues its questions
create or replace function public.qb_xpl_on_booklet()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  perform public.qb_xpl_enqueue(array(select (y->>'q')::bigint from jsonb_array_elements(new.items) y where y ? 'q'), 'test');
  return new;
end $$;
drop trigger if exists qb_xpl_on_booklet on public.qx_booklets;
create trigger qb_xpl_on_booklet after insert on public.qx_booklets for each row execute function public.qb_xpl_on_booklet();
drop trigger if exists qb_xpl_on_booklet on public.gx_booklets;
create trigger qb_xpl_on_booklet after insert on public.gx_booklets for each row execute function public.qb_xpl_on_booklet();

-- ===== 3. FOR THE EDGE FUNCTION (service role) =====
create or replace function public.qb_xpl_pick(p_n int)
returns table (id bigint, subject text, lang text, prompt text, options jsonb, answer int, passage text)
language sql stable security definer set search_path = '' as $$
  with ids as materialized (
    select w.question_id id from public.qb_xpl_queue w where w.batch_id is null and w.tries < 3
     order by (w.why = 'test') desc, w.added_at, w.question_id limit least(greatest(p_n, 1), 5000))
  select q.id, t.subject, q.lang, q.prompt, q.options, q.answer, (select left(g.body, 6000) from public.qb_passages g where g.id = q.passage_id)
    from ids join public.qb_questions q on q.id = ids.id join public.qb_topics t on t.id = q.topic_id
   where q.answer is not null
$$;
create or replace function public.qb_xpl_open(p_batch text, p_model text, p_ids bigint[])
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  insert into public.qb_xpl_batches (id, model, n) values (p_batch, p_model, cardinality(p_ids));
  update public.qb_xpl_queue set batch_id = p_batch, tries = tries + 1 where question_id = any (p_ids);
  get diagnostics n = row_count;
  return n;
end $$;
create or replace function public.qb_xpl_open_batches()
returns setof text language sql stable security definer set search_path = '' as $$
  select id from public.qb_xpl_batches where status = 'open' order by created_at
$$;
-- p_rows = [{"q": id, "a": 0-3 | null, "sure": bool, "t": text}]; the key is read HERE (never trusted from outside)
create or replace function public.qb_xpl_save(p_batch text, p_model text, p_rows jsonb, p_in bigint, p_out bigint, p_note text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_ok int; v_flag int; v_left int; v_model text := (select model from public.qb_xpl_batches where id = p_batch);
begin
  with r as (select (x->>'q')::bigint q, case when (x->>'a') ~ '^[0-3]$' then (x->>'a')::smallint end a,
                    coalesce((x->>'sure')::boolean, false) sure, left(nullif(btrim(x->>'t'), ''), 3000) t
               from jsonb_array_elements(coalesce(p_rows, '[]')) x),
  k as (select r.*, qq.answer::smallint key from r join public.qb_questions qq on qq.id = r.q where qq.answer is not null)
  insert into public.qb_xpl (question_id, key, ai, sure, body, status, model, made_at)
  select q, key, a, sure, t, case when a = key and sure and t is not null then 'ok' else 'flag' end, coalesce(v_model, p_model), now() from k
  on conflict (question_id) do update set key = excluded.key, ai = excluded.ai, sure = excluded.sure, body = excluded.body,
         status = excluded.status, model = excluded.model, made_at = now();
  select count(*) filter (where x.status = 'ok'), count(*) filter (where x.status = 'flag') into v_ok, v_flag
    from public.qb_xpl x join public.qb_xpl_queue w on w.question_id = x.question_id where w.batch_id = p_batch;
  delete from public.qb_xpl_queue w using public.qb_xpl x where w.batch_id = p_batch and x.question_id = w.question_id;
  update public.qb_xpl_queue set batch_id = null where batch_id = p_batch;   -- no answer: sent again (at most 3 tries)
  get diagnostics v_left = row_count;
  update public.qb_xpl_batches set status = 'ended', in_tok = p_in, out_tok = p_out, ok = v_ok, flagged = v_flag, failed = v_left,
         note = left(p_note, 400), ended_at = now() where id = p_batch;
  return jsonb_build_object('ok', v_ok, 'flag', v_flag, 'again', v_left);
end $$;

-- ===== 4. TIMER =====
create or replace function public.qb_xpl_spent()
returns numeric language sql stable security definer set search_path = '' as $$
  select coalesce(sum(coalesce(b.in_tok, 0) / 1e6 * (public.qb_rcl_price(b.model)->>'in')::numeric
                    + coalesce(b.out_tok, 0) / 1e6 * (public.qb_rcl_price(b.model)->>'out')::numeric), 0)
    from public.qb_xpl_batches b
   where b.created_at >= (date_trunc('month', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent')
$$;
create or replace function public.qb_xpl_call(p_action text, p_body jsonb default '{}')
returns bigint language plpgsql security definer set search_path = '' as $$
declare k text;
begin
  if p_action not in ('xsubmit', 'xcollect') then raise exception 'unknown action'; end if;
  select value into k from public.cron_secrets where name = 'qb_rate';
  return net.http_post(
    url := 'https://giktgjvhfsijthmogjna.supabase.co/functions/v1/qb-rate-claude',
    headers := jsonb_build_object('Content-Type', 'application/json', 'X-Rate-Key', k),
    body := coalesce(p_body, '{}') || jsonb_build_object('action', p_action),
    timeout_milliseconds := 140000);
end $$;
create or replace function public.qb_xpl_tick()
returns text language plpgsql security definer set search_path = '' as $$
declare s record; n int;
begin
  if exists (select 1 from public.qb_xpl_batches where status = 'open') then perform public.qb_xpl_call('xcollect'); end if;
  select * into s from public.qb_xpl_settings where id = 1 for update;
  if not s.on_ then return 'off'; end if;
  if public.qb_xpl_spent() >= s.cap_usd then return 'cap'; end if;
  if s.last_at > now() - interval '2 minutes'
     and not exists (select 1 from net._http_response r where r.id = s.last_req) then return 'waiting'; end if;
  select count(*) into n from public.qb_xpl_queue where batch_id is null and tries < 3;
  if n = 0 then return 'idle'; end if;
  n := least(n, s.chunk);
  update public.qb_xpl_settings set last_req = public.qb_xpl_call('xsubmit', jsonb_build_object('n', n, 'model', s.model)), last_at = now() where id = 1;
  return 'sent ' || n;
end $$;
do $$ begin
  perform cron.unschedule('qb-xpl-tick') where exists (select 1 from cron.job where jobname = 'qb-xpl-tick');
  perform cron.schedule('qb-xpl-tick', '*/5 * * * *', 'select public.qb_xpl_tick()');
end $$;

-- ===== 5. FOR THE PAGES =====
-- admins, test page: the solutions of every question of a school test (q id -> state) + numbers
create or replace function public.qb_xpl_exam(p_exam bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare v jsonb;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'not allowed'; end if;
  with ids as (select distinct (y->>'q')::bigint q from public.qx_booklets b, jsonb_array_elements(b.items) y where b.exam_id = p_exam and y ? 'q'),
  st as (select i.q, x.status, x.body, x.ai, qq.answer, (x.key = qq.answer) cur, (w.question_id is not null) waiting
           from ids i join public.qb_questions qq on qq.id = i.q
           left join public.qb_xpl x on x.question_id = i.q left join public.qb_xpl_queue w on w.question_id = i.q)
  select jsonb_build_object(
    'total', count(*), 'ok', count(*) filter (where status = 'ok' and cur), 'flag', count(*) filter (where status = 'flag' and cur),
    'waiting', count(*) filter (where waiting), 'none', count(*) filter (where not coalesce(cur, false) and not waiting and public.qb_xpl_need(q)),
    'items', coalesce(jsonb_object_agg(q::text, jsonb_build_object('s', case when cur then status end, 't', case when status = 'ok' and cur then body end,
                                                                    'ai', case when status = 'flag' and cur then ai end, 'w', waiting)), '{}'),
    'flags', coalesce(jsonb_agg(q order by q) filter (where status = 'flag' and cur), '[]'))
    into v from st;
  return v;
end $$;
-- admins: make the missing ones now (questions of this test without a current solution go first in the queue)
create or replace function public.qb_xpl_exam_queue(p_exam bigint)
returns int language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'not allowed'; end if;
  update public.qb_xpl_queue w set tries = 0 where w.batch_id is null
     and w.question_id in (select (y->>'q')::bigint from public.qx_booklets b, jsonb_array_elements(b.items) y where b.exam_id = p_exam);
  return public.qb_xpl_enqueue(array(select (y->>'q')::bigint from public.qx_booklets b, jsonb_array_elements(b.items) y where b.exam_id = p_exam and y ? 'q'), 'test');
end $$;
-- admins: settings and numbers (the AI tab can show them later; the SQL Editor works today)
create or replace function public.qb_xpl_set(p_on boolean, p_model text, p_cap numeric)
returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'not allowed'; end if;
  update public.qb_xpl_settings set on_ = coalesce(p_on, on_), model = coalesce(p_model, model), cap_usd = coalesce(p_cap, cap_usd) where id = 1;
  return (select jsonb_build_object('on', on_, 'model', model, 'cap_usd', cap_usd, 'spent', round(public.qb_xpl_spent(), 4),
            'queue', (select count(*) from public.qb_xpl_queue), 'ok', (select count(*) from public.qb_xpl where status = 'ok'),
            'flag', (select count(*) from public.qb_xpl where status = 'flag')) from public.qb_xpl_settings where id = 1);
end $$;
-- the student page: explanations for one paper test of one student (same people and rule as qx_student_results of 123)
create or replace function public.qx_student_explain(p_student uuid, p_exam bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare adm boolean := coalesce(public.is_admin(), false);
begin
  if not (adm or public.is_own_student(p_student) or public.portfolio_staff(p_student)) then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_object_agg((y->>'n'), x.body)
    from public.qx_sheets s join public.qx_exams e on e.id = s.exam_id join public.qx_booklets b on b.id = s.booklet_id,
         jsonb_array_elements(b.items) y
    join public.qb_questions qq on qq.id = (y->>'q')::bigint
    join public.qb_xpl x on x.question_id = qq.id and x.status = 'ok' and x.key = qq.answer
   where s.student_id = p_student and s.exam_id = p_exam and (adm or e.published_at is not null)
     and not coalesce((y->>'v')::boolean, false)), '{}');
end $$;

revoke all on function public.qb_xpl_need(bigint), public.qb_xpl_enqueue(bigint[], text), public.qb_xpl_on_booklet(), public.qb_xpl_pick(int),
  public.qb_xpl_open(text, text, bigint[]), public.qb_xpl_open_batches(), public.qb_xpl_save(text, text, jsonb, bigint, bigint, text),
  public.qb_xpl_spent(), public.qb_xpl_call(text, jsonb), public.qb_xpl_tick(), public.qb_xpl_exam(bigint), public.qb_xpl_exam_queue(bigint),
  public.qb_xpl_set(boolean, text, numeric), public.qx_student_explain(uuid, bigint) from public, anon, authenticated;
grant execute on function public.qb_xpl_pick(int), public.qb_xpl_open(text, text, bigint[]), public.qb_xpl_open_batches(),
  public.qb_xpl_save(text, text, jsonb, bigint, bigint, text) to service_role;
grant execute on function public.qb_xpl_exam(bigint), public.qb_xpl_exam_queue(bigint), public.qb_xpl_set(boolean, text, numeric),
  public.qx_student_explain(uuid, bigint) to authenticated;
