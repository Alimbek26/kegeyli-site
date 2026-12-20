-- 173: DTM question bank — the Claude difficulty rating controlled from the portal (20 Dec 2026). Needs 172. Safe to run twice.
-- Replaces qb_rcl_pick of 172 (adds subjects and the national-certificate kind filter) and qb_rcl_call of 172 (adds 'cancel');
-- the pg_cron job 'qb-rcl-collect' of 172 becomes 'qb-rcl-tick'. Re-run 173 after 172.
--
-- The AI tab card "Difficulty by Claude" (portal/bank-ai-claude.js, admins only) never calls the Edge Function itself:
--   qb_rcl_start(subjects, n, model, cap) remembers what to send in qb_rcl_settings; qb_rcl_tick() (pg_cron every 5 minutes,
--   and once at once on Start) collects finished batches and sends the next portion of at most `chunk` questions while
--   `left` > 0 and the money spent is under `cap_usd`. qb_rcl_stop(cancel) stops sending (cancel = also cancel running batches);
--   qb_rcl_refresh() collects now; qb_rcl_panel() is everything the card shows. The API key stays in the Edge Function's secrets.
-- Prices: ONLY in qb_rcl_price() (Message Batches API, USD per million tokens; checked 20 Dec 2026). Change them there.
-- Only ordinary A–D questions are rated (qb_questions.kind of 171); pictures are left out (the model does not see them).

create table if not exists public.qb_rcl_settings (
  id int primary key default 1 check (id = 1),
  left_n int not null default 0 check (left_n >= 0),          -- questions still to send in this run
  subjects text[],                                            -- null = all subjects
  model text not null default 'claude-haiku-5-5',
  cap_usd numeric not null default 10 check (cap_usd > 0 and cap_usd <= 200),
  chunk int not null default 5000 check (chunk between 50 and 5000),
  last_req bigint, last_at timestamptz,                       -- the last send (pg_net request) and when
  stop_why text,                                              -- 'cap' when the money limit stopped a run
  started_at timestamptz, started_by uuid
);
insert into public.qb_rcl_settings (id) values (1) on conflict do nothing;
alter table public.qb_rcl_settings enable row level security;
revoke all on public.qb_rcl_settings from anon, authenticated;

create or replace function public.qb_rcl_price(p_model text)
returns jsonb language sql immutable set search_path = '' as $$
  select case p_model
    when 'claude-haiku-5-5'  then '{"in": 0.05, "out": 0.25}'::jsonb   -- batch = half the normal price
    when 'claude-sonnet-5-5' then '{"in": 1.00, "out": 5.00}'::jsonb
  end
$$;

create or replace function public.qb_rcl_spent()
returns numeric language sql stable security definer set search_path = '' as $$
  select coalesce(sum(coalesce(b.in_tok, 0) / 1e6 * (public.qb_rcl_price(b.model)->>'in')::numeric
                    + coalesce(b.out_tok, 0) / 1e6 * (public.qb_rcl_price(b.model)->>'out')::numeric), 0)
    from public.qb_rcl_batches b
$$;

-- questions Claude may still rate (no better level yet, not sent, no picture, ordinary A–D)
create or replace function public.qb_rcl_left(p_subjects text[] default null)
returns int language sql stable security definer set search_path = '' as $$
  select count(*)::int from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where q.status <> 'out' and q.image is null and coalesce(q.kind, 'abcd') = 'abcd' and coalesce(q.diff_by, 'rule') in ('rule', 'ai')
     and (p_subjects is null or t.subject = any (p_subjects))
     and not exists (select 1 from public.qb_rcl_items i where i.question_id = q.id)
$$;

drop function if exists public.qb_rcl_pick(int, bigint[]);
create or replace function public.qb_rcl_pick(p_n int, p_ids bigint[] default null, p_subjects text[] default null)
returns table (id bigint, subject text, lang text, prompt text, options jsonb, answer int, passage text)
language sql stable security definer set search_path = '' as $$
  with ids as materialized (
    select q.id from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
     where q.status <> 'out' and q.image is null and coalesce(q.kind, 'abcd') = 'abcd' and coalesce(q.diff_by, 'rule') in ('rule', 'ai')
       and (p_ids is null or q.id = any (p_ids))
       and (p_subjects is null or t.subject = any (p_subjects))
       and not exists (select 1 from public.qb_rcl_items i where i.question_id = q.id)
     order by (q.status = 'ok') desc, md5(q.id::text)
     limit least(greatest(p_n, 1), 10000))
  select q.id, t.subject, q.lang, q.prompt, q.options, q.answer, (select left(g.body, 6000) from public.qb_passages g where g.id = q.passage_id)
    from ids join public.qb_questions q on q.id = ids.id join public.qb_topics t on t.id = q.topic_id
$$;
revoke all on function public.qb_rcl_pick(int, bigint[], text[]) from public, anon, authenticated;
grant execute on function public.qb_rcl_pick(int, bigint[], text[]) to service_role;

create or replace function public.qb_rcl_call(p_action text, p_body jsonb default '{}')
returns bigint language plpgsql security definer set search_path = '' as $$
declare k text;
begin
  if p_action not in ('submit', 'collect', 'cancel') then raise exception 'unknown action'; end if;
  select value into k from public.cron_secrets where name = 'qb_rate';
  return net.http_post(
    url := 'https://giktgjvhfsijthmogjna.supabase.co/functions/v1/qb-rate-claude',
    headers := jsonb_build_object('Content-Type', 'application/json', 'X-Rate-Key', k),
    body := coalesce(p_body, '{}') || jsonb_build_object('action', p_action),
    timeout_milliseconds := 140000);
end $$;
revoke all on function public.qb_rcl_call(text, jsonb) from public, anon, authenticated;

-- the timer: collect, then send the next portion (one portion per tick, so two sends never pick the same questions)
create or replace function public.qb_rcl_tick()
returns text language plpgsql security definer set search_path = '' as $$
declare s record; n int; avail int;
begin
  if exists (select 1 from public.qb_rcl_batches where status = 'open') then perform public.qb_rcl_call('collect'); end if;
  select * into s from public.qb_rcl_settings where id = 1 for update;
  if s.left_n = 0 then return 'idle'; end if;
  if public.qb_rcl_spent() >= s.cap_usd then
    update public.qb_rcl_settings set left_n = 0, stop_why = 'cap' where id = 1; return 'cap';
  end if;
  if s.last_at > now() - interval '2 minutes'
     and not exists (select 1 from net._http_response r where r.id = s.last_req) then return 'waiting'; end if;   -- the last send is still running
  avail := public.qb_rcl_left(s.subjects);
  if avail = 0 then update public.qb_rcl_settings set left_n = 0 where id = 1; return 'done'; end if;
  n := least(s.chunk, s.left_n, avail);
  update public.qb_rcl_settings
     set last_req = public.qb_rcl_call('submit', jsonb_build_object('n', n, 'model', s.model) || case when s.subjects is null then '{}'::jsonb else jsonb_build_object('subjects', s.subjects) end),
         last_at = now(), left_n = greatest(s.left_n - n, 0)
   where id = 1;
  return 'sent ' || n;
end $$;
revoke all on function public.qb_rcl_tick() from public, anon, authenticated;

-- ===== admins (the AI tab card) =====
create or replace function public.qb_rcl_start(p_subjects text[], p_n int, p_model text, p_cap numeric)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare avail int; sj text[];
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if public.qb_rcl_price(p_model) is null then raise exception 'unknown model'; end if;
  if p_cap is null or p_cap <= 0 or p_cap > 200 then raise exception 'bad limit'; end if;
  sj := case when p_subjects is null or cardinality(p_subjects) = 0 then null else p_subjects end;
  if p_n is not null and p_n < 1 then raise exception 'bad number'; end if;
  avail := public.qb_rcl_left(sj);
  if avail = 0 then raise exception 'nothing left to rate'; end if;
  if public.qb_rcl_spent() >= p_cap then raise exception 'the money limit is already reached'; end if;
  update public.qb_rcl_settings set left_n = least(coalesce(p_n, avail), avail), subjects = sj, model = p_model, cap_usd = p_cap,
         stop_why = null, started_at = now(), started_by = auth.uid(), last_at = null
   where id = 1;
  perform public.qb_rcl_tick();
  return jsonb_build_object('queued', least(coalesce(p_n, avail), avail), 'left', avail);
end $$;

create or replace function public.qb_rcl_stop(p_cancel boolean default false)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare open_n int;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  update public.qb_rcl_settings set left_n = 0, stop_why = null where id = 1;
  select count(*) into open_n from public.qb_rcl_batches where status = 'open';
  if p_cancel and open_n > 0 then perform public.qb_rcl_call('cancel'); end if;
  return jsonb_build_object('open', open_n, 'cancelled', p_cancel and open_n > 0);
end $$;

create or replace function public.qb_rcl_refresh()
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if exists (select 1 from public.qb_rcl_batches where status = 'open') then perform public.qb_rcl_call('collect'); return true; end if;
  return false;
end $$;

create or replace function public.qb_rcl_panel()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare s record; r jsonb; done_saved bigint; done_in bigint; done_out bigint;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  select * into s from public.qb_rcl_settings where id = 1;
  select coalesce(sum(saved + failed), 0), coalesce(sum(in_tok), 0), coalesce(sum(out_tok), 0) into done_saved, done_in, done_out
    from public.qb_rcl_batches where status <> 'open' and in_tok > 0;
  with q as (
    select t.subject, q.difficulty, q.diff_by, q.image, q.kind, q.status,
           exists (select 1 from public.qb_rcl_items i where i.question_id = q.id) sent,
           exists (select 1 from public.qb_rcl_items i join public.qb_rcl_batches b on b.id = i.batch_id where i.question_id = q.id and b.status = 'open') running
      from public.qb_questions q join public.qb_topics t on t.id = q.topic_id where q.status <> 'out'),
  sj as (
    select subject,
           count(*) filter (where diff_by = 'claude')::int rated,
           count(*) filter (where running)::int open,
           count(*) filter (where not sent and image is null and coalesce(kind, 'abcd') = 'abcd' and coalesce(diff_by, 'rule') in ('rule', 'ai'))::int left_n,
           count(*) filter (where diff_by = 'claude' and difficulty = 1)::int e,
           count(*) filter (where diff_by = 'claude' and difficulty = 2)::int m,
           count(*) filter (where diff_by = 'claude' and difficulty = 3)::int h,
           count(*) filter (where diff_by in ('data', 'teacher'))::int better
      from q group by subject)
  select jsonb_build_object(
    'left_n', s.left_n, 'subjects', s.subjects, 'model', s.model, 'cap', s.cap_usd, 'chunk', s.chunk, 'stop_why', s.stop_why,
    'started_at', s.started_at, 'last_at', s.last_at,
    'last', (select jsonb_build_object('code', x.status_code, 'body', left(x.content, 300), 'err', x.error_msg) from net._http_response x where x.id = s.last_req),
    'spent', round(public.qb_rcl_spent(), 4),
    'avg_in', case when done_saved > 0 then round(done_in::numeric / done_saved) end,
    'avg_out', case when done_saved > 0 then round(done_out::numeric / done_saved) end,
    'prices', jsonb_build_object('claude-haiku-5-5', public.qb_rcl_price('claude-haiku-5-5'), 'claude-sonnet-5-5', public.qb_rcl_price('claude-sonnet-5-5')),
    'subj', coalesce((select jsonb_agg(to_jsonb(sj) order by sj.subject) from sj), '[]'),
    'batches', coalesce((select jsonb_agg(jsonb_build_object('id', b.id, 'model', b.model, 'n', b.n, 'status', b.status, 'saved', b.saved, 'failed', b.failed,
        'cost', round(coalesce(b.in_tok, 0) / 1e6 * (public.qb_rcl_price(b.model)->>'in')::numeric + coalesce(b.out_tok, 0) / 1e6 * (public.qb_rcl_price(b.model)->>'out')::numeric, 4),
        'note', b.note, 'created_at', b.created_at, 'ended_at', b.ended_at) order by b.created_at desc)
        from (select * from public.qb_rcl_batches order by created_at desc limit 12) b), '[]'))
    into r;
  return r;
end $$;

do $$ declare f text; begin
  foreach f in array array['qb_rcl_start(text[], int, text, numeric)', 'qb_rcl_stop(boolean)', 'qb_rcl_refresh()', 'qb_rcl_panel()'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
revoke all on function public.qb_rcl_price(text), public.qb_rcl_spent(), public.qb_rcl_left(text[]) from public, anon, authenticated;

do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') and exists (select 1 from pg_extension where extname = 'pg_net') then
    perform cron.unschedule(jobid) from cron.job where jobname in ('qb-rcl-collect', 'qb-rcl-tick');
    perform cron.schedule('qb-rcl-tick', '*/5 * * * *',
      $c$select public.qb_rcl_tick() where exists (select 1 from public.qb_rcl_batches where status = 'open') or exists (select 1 from public.qb_rcl_settings where left_n > 0)$c$);
  end if;
end $$;
