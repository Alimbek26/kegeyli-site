-- 133: AI check, step 6: a phone as a light worker, and notices when a computer stops or a batch is finished (Dec 2026).
-- Needs 128-131, 20 (notifications), 34 (Telegram timer). Safe to run twice.
-- REPLACES qb_ai_claim and qb_ai_queue of 129, qb_ai_digest of 131 and qb_ai_overview of 131: re-run 133 after 129, 130 or 131.
--
-- Phone (portal/ai-worker.html): a small model runs inside Safari (WebLLM). Its model names start with "web:" (web:qwen2.5-3b …).
--  * Jobs for "web:" models are taken ONLY by qb_ai_claim_web, and only for questions of the compulsory part (qb_topics.level = 'm'),
--    the easier, shorter questions: this is the "light work" rule, kept in the database, not in the page.
--  * The computers' bridge (qb_ai_claim) never takes "web:" jobs, and a phone never takes a computer's jobs.
--  * "Add work" (qb_ai_queue) for a "web:" model adds only compulsory-part questions; the automatic check can't use a "web:" model.
--  * A small model is wrong more often, so its flags do not start the teachers' daily notice (qb_ai_digest); admins see them in the tab.
--  * A phone says {"kind":"web"} in qb_ai_hello; a sleeping phone is normal and never counts as "stopped".
-- Notices (switch qb_ai_settings.watch, off by default, pg_cron qb-ai-watch every 10 minutes, qb_ai_watch()): to admins only, no
-- question text: kind qb_ai_offline (a working computer has been silent for 15 minutes; once per silence) and kind qb_ai_done
-- (every job of a batch added with "Add work" is finished: numbers only; once per batch). The notify function sends them to Telegram.

alter table public.qb_ai_settings add column if not exists watch boolean not null default false;
alter table public.qb_ai_workers add column if not exists off_told_at timestamptz;
do $$ begin
  alter table public.qb_ai_settings add constraint qb_ai_settings_auto_not_web check (auto_model is null or auto_model not like 'web:%');
exception when duplicate_object then null; end $$;

create table if not exists public.qb_ai_batch_told (
  batch text not null,
  model text not null,
  told_at timestamptz not null default now(),
  primary key (batch, model)
);
alter table public.qb_ai_batch_told enable row level security;
revoke all on public.qb_ai_batch_told from anon, authenticated;

-- ---------- computers: never "web:" jobs ----------
create or replace function public.qb_ai_claim(p_token text, p_n int default 10, p_lease_hours int default 6)
returns table (job_id bigint, question_id bigint, model text, max_tokens int, lang text, prompt text, options jsonb)
language plpgsql security definer set search_path = public, extensions as $$
declare w text; pz boolean;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  update public.qb_ai_workers set last_seen = now() where name = w returning paused into pz;
  if pz then return; end if;                       -- paused from the portal: no new work
  return query
  with picked as (
    select j.id from public.qb_ai_jobs j
    where (j.status = 'waiting' or (j.status = 'taken' and j.lease_until < now())) and j.model not like 'web:%'
    order by j.id
    limit least(greatest(p_n, 1), 2000)
    for update skip locked
  ), upd as (
    update public.qb_ai_jobs j
    set status = 'taken', worker = w, taken_at = now(), tries = j.tries + 1,
        lease_until = now() + make_interval(hours => least(greatest(p_lease_hours, 1), 72))
    from picked where j.id = picked.id
    returning j.id, j.question_id, j.model, j.max_tokens
  )
  select u.id, u.question_id, u.model, u.max_tokens, q.lang, q.prompt, q.options
  from upd u join public.qb_questions q on q.id = u.question_id
  order by u.id;
end $$;

-- ---------- phone: its own model only, compulsory part only, a short lease (a phone can be closed at any time) ----------
create or replace function public.qb_ai_claim_web(p_token text, p_model text, p_n int default 1)
returns table (job_id bigint, question_id bigint, model text, max_tokens int, lang text, prompt text, options jsonb)
language plpgsql security definer set search_path = public, extensions as $$
declare w text; pz boolean;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  if coalesce(p_model, '') !~ '^web:[a-z0-9._-]{1,40}$' then raise exception 'bad model name'; end if;
  update public.qb_ai_workers set last_seen = now() where name = w returning paused into pz;
  if pz then return; end if;
  return query
  with picked as (
    select j.id from public.qb_ai_jobs j
      join public.qb_questions q on q.id = j.question_id
      join public.qb_topics t on t.id = q.topic_id
    where (j.status = 'waiting' or (j.status = 'taken' and j.lease_until < now())) and j.model = p_model
      and t.level = 'm' and q.image is null and q.passage_id is null and q.status <> 'out'
    order by j.id
    limit least(greatest(p_n, 1), 5)
    for update of j skip locked
  ), upd as (
    update public.qb_ai_jobs j
    set status = 'taken', worker = w, taken_at = now(), tries = j.tries + 1, lease_until = now() + interval '20 minutes'
    from picked where j.id = picked.id
    returning j.id, j.question_id, j.model, j.max_tokens
  )
  select u.id, u.question_id, u.model, least(u.max_tokens, 3000), q.lang, q.prompt, q.options
  from upd u join public.qb_questions q on q.id = u.question_id
  order by u.id;
end $$;
revoke all on function public.qb_ai_claim(text, int, int) from public;
revoke all on function public.qb_ai_claim_web(text, text, int) from public;
grant execute on function public.qb_ai_claim(text, int, int), public.qb_ai_claim_web(text, text, int) to anon, authenticated;

-- ---------- "Add work": a "web:" model gets compulsory-part questions only ----------
create or replace function public.qb_ai_queue(p_model text, p_subjects text[], p_status text[] default array['ok'], p_lang text default null,
  p_limit int default 500, p_max_tokens int default 12000, p_redo boolean default false)
returns int language plpgsql security definer set search_path = public as $$
declare n int; web boolean := p_model like 'web:%';
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  if p_model !~ '^[A-Za-z0-9._:/-]{1,80}$' then raise exception 'bad model name'; end if;
  if web and p_model !~ '^web:[a-z0-9._-]{1,40}$' then raise exception 'bad model name'; end if;
  insert into public.qb_ai_jobs (question_id, model, max_tokens, batch)
  select q.id, p_model, case when web then least(greatest(coalesce(p_max_tokens, 3000), 1000), 3000) else least(greatest(coalesce(p_max_tokens, 12000), 1000), 32000) end,
         'portal ' || to_char(now() at time zone 'Asia/Tashkent', 'YYYY-MM-DD HH24:MI')
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where t.subject = any(p_subjects) and q.status = any(coalesce(p_status, array['ok'])) and q.status <> 'out'
     and (p_lang is null or q.lang = p_lang) and q.image is null and q.passage_id is null
     and (not web or t.level = 'm')
     and (p_redo or not exists (select 1 from public.qb_ai_checks c where c.question_id = q.id and c.model = p_model))
   order by random()
   limit least(greatest(coalesce(p_limit, 500), 1), 25000)
  on conflict (question_id, model) do update set status = 'waiting', worker = null, lease_until = null, tries = 0,
     max_tokens = excluded.max_tokens, batch = excluded.batch
   where public.qb_ai_jobs.status in ('done', 'failed');
  get diagnostics n = row_count;
  return n;
end $$;
revoke all on function public.qb_ai_queue(text, text[], text[], text, int, int, boolean) from public, anon;
grant execute on function public.qb_ai_queue(text, text[], text[], text, int, int, boolean) to authenticated;

-- ---------- daily notice of 131, without the flags of "web:" models ----------
create or replace function public.qb_ai_digest(p_force boolean default false)
returns int language plpgsql security definer set search_path = public as $$
declare st public.qb_ai_settings; made int := 0;
begin
  select * into st from public.qb_ai_settings where id;
  if not (st.digest or p_force) then return 0; end if;
  with people as (
    select p.id as pid, null::text as subject, '' as lang from public.profiles p where p.role = 'admin'
    union all
    select b.profile_id, b.subject, b.lang from public.qb_people b join public.profiles p on p.id = b.profile_id where p.role = 'teacher'
  ), open as (
    select pe.pid, t.subject, count(*) as n, count(*) filter (where c.checked_at > coalesce(st.digest_at, '-infinity')) as fresh
      from people pe
      join public.qb_ai_checks c on c.agrees is not true and c.review is null and c.model not like 'web:%'
      join public.qb_questions q on q.id = c.question_id and q.status <> 'out'
      join public.qb_topics t on t.id = q.topic_id
     where (pe.subject is null or pe.subject = t.subject) and (pe.lang = '' or pe.lang = q.lang)
     group by pe.pid, t.subject
  ), per as (
    select pid, sum(n)::int as n, sum(fresh)::int as fresh,
           string_agg(public.qb_ai_sname(subject) || ' ' || n, ', ' order by n desc) as list
      from open group by pid having sum(fresh) > 0
  ), ins as (
    insert into public.notifications (user_id, kind, title, body, link)
    select pid, 'qb_ai_open',
           'JI tekseriwi: ' || fresh || ' jańa soraw · SI tekshiruvi: ' || fresh || ' ta yangi savol',
           'Qaraw kútip tur · Ko‘rib chiqishni kutmoqda: ' || n || ' (' || list || ')', 'bank.html#ai'
      from per
    returning 1
  )
  select count(*) into made from ins;
  update public.qb_ai_settings set digest_at = now() where id;
  return made;
end $$;
revoke all on function public.qb_ai_digest(boolean) from public, anon, authenticated;

-- ---------- watch: a computer went silent, a batch is finished ----------
create or replace function public.qb_ai_watch(p_force boolean default false)
returns int language plpgsql security definer set search_path = public as $$
declare made int := 0; k int;
begin
  if not (p_force or coalesce((select watch from public.qb_ai_settings where id), false)) then return 0; end if;
  -- a computer that was working (seen in the last 12 hours, not paused, not a phone) and has been silent for 15 minutes
  with gone as (
    update public.qb_ai_workers w set off_told_at = now()
     where w.active and not w.paused and coalesce(w.info->>'kind', '') <> 'web'
       and w.last_seen < now() - interval '15 minutes' and w.last_seen > now() - interval '12 hours'
       and (w.off_told_at is null or w.off_told_at < w.last_seen)
    returning w.name, w.last_seen,
      (select count(*) from public.qb_ai_jobs j where j.worker = w.name and j.status = 'taken') as held
  ), ins as (
    insert into public.notifications (user_id, kind, title, body, link)
    select p.id, 'qb_ai_offline',
           g.name || ': baylanıs joq · aloqa yo‘q',
           'Sońǵı baylanıs · Oxirgi aloqa: ' || to_char(g.last_seen at time zone 'Asia/Tashkent', 'DD.MM HH24:MI')
             || case when g.held > 0 then ' · qolında · qo‘lida: ' || g.held else '' end, 'bank.html#ai'
      from gone g cross join public.profiles p where p.role = 'admin'
    returning 1
  )
  select count(*) into k from ins;
  made := made + k;
  -- a batch added with "Add work" (not the automatic one) with nothing left waiting or in hand
  with fin as (
    select j.batch, j.model, count(*) filter (where j.status = 'done') as done, count(*) filter (where j.status = 'failed') as failed,
           count(*) filter (where c.agrees = false) as differ, count(*) filter (where j.status = 'done' and c.agrees is null) as none
      from public.qb_ai_jobs j
      left join public.qb_ai_checks c on c.question_id = j.question_id and c.model = j.model
     where j.batch like 'portal %' and j.created_at > now() - interval '14 days'
     group by j.batch, j.model
    having count(*) filter (where j.status in ('waiting', 'taken')) = 0
       and not exists (select 1 from public.qb_ai_batch_told b where b.batch = j.batch and b.model = j.model)
  ), mark as (
    insert into public.qb_ai_batch_told (batch, model) select batch, model from fin on conflict do nothing returning batch, model
  ), ins as (
    insert into public.notifications (user_id, kind, title, body, link)
    select p.id, 'qb_ai_done',
           f.model || ': ' || f.done || ' soraw tekserildi · ' || f.done || ' ta savol tekshirildi',
           'Basqasha · Boshqacha: ' || f.differ || ' · Juwapsız · Javobsiz: ' || f.none
             || case when f.failed > 0 then ' · Qáte · Xato: ' || f.failed else '' end, 'bank.html#ai'
      from fin f join mark m on m.batch = f.batch and m.model = f.model cross join public.profiles p where p.role = 'admin'
    returning 1
  )
  select count(*) into k from ins;
  return made + k;
end $$;
revoke all on function public.qb_ai_watch(boolean) from public, anon, authenticated;

create or replace function public.qb_ai_watch_set(p_on boolean)
returns boolean language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  if coalesce(p_on, false) and not (select watch from public.qb_ai_settings where id) then
    -- switching on: batches finished before now and computers already silent are not announced
    insert into public.qb_ai_batch_told (batch, model)
    select batch, model from public.qb_ai_jobs where batch like 'portal %' group by batch, model
    having count(*) filter (where status in ('waiting', 'taken')) = 0 on conflict do nothing;
    update public.qb_ai_workers set off_told_at = now() where last_seen < now() - interval '15 minutes';
  end if;
  update public.qb_ai_settings set watch = coalesce(p_on, false), changed_by = (select auth.uid()), changed_at = now() where id;
  return coalesce(p_on, false);
end $$;
revoke all on function public.qb_ai_watch_set(boolean) from public, anon;
grant execute on function public.qb_ai_watch_set(boolean) to authenticated;

do $$ begin
  begin
    create extension if not exists pg_cron;
  exception when others then raise notice 'pg_cron not available here: the watch is not scheduled';
  end;
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'qb-ai-watch';
    perform cron.schedule('qb-ai-watch', '*/10 * * * *', 'select public.qb_ai_watch()');
  end if;
end $$;

-- 131's overview + the watch switch + "web" per computer
create or replace function public.qb_ai_overview()
returns jsonb language plpgsql security definer set search_path = public stable as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  return jsonb_build_object(
    'now', now(),
    'workers', coalesce((select jsonb_agg(jsonb_build_object(
        'name', w.name, 'active', w.active, 'paused', w.paused, 'settings', w.settings, 'info', w.info, 'last_seen', w.last_seen,
        'online', w.active and w.last_seen > now() - interval '3 minutes',
        'web', coalesce(w.info->>'kind', '') = 'web',
        'enrol', w.enrol_until > now(),
        'taken', (select count(*) from public.qb_ai_jobs j where j.worker = w.name and j.status = 'taken'),
        'done_24h', (select count(*) from public.qb_ai_checks c where c.worker = w.name and c.checked_at > now() - interval '24 hours'),
        'tok_s', (select round(sum(c.tokens) / nullif(sum(c.seconds), 0), 1) from (select tokens, seconds from public.qb_ai_checks c
                   where c.worker = w.name and c.seconds > 0 order by c.checked_at desc limit 30) c),
        'commands', coalesce((select jsonb_agg(jsonb_build_object('id', m.id, 'cmd', m.cmd, 'arg', m.arg, 'status', m.status, 'result', m.result, 'at', m.created_at) order by m.id desc)
                   from (select * from public.qb_ai_commands m where m.worker = w.name order by m.id desc limit 5) m), '[]'::jsonb)
      ) order by w.active desc, w.name) from public.qb_ai_workers w), '[]'::jsonb),
    'queue', coalesce((select jsonb_agg(x order by x->>'model') from (select jsonb_build_object('model', model,
        'waiting', count(*) filter (where status = 'waiting'), 'taken', count(*) filter (where status = 'taken'),
        'done', count(*) filter (where status = 'done'), 'failed', count(*) filter (where status = 'failed')) x
      from public.qb_ai_jobs group by model) s), '[]'::jsonb),
    'subjects', coalesce((select jsonb_agg(x order by x->>'subject') from (select jsonb_build_object('subject', t.subject,
        'agree', count(*) filter (where c.agrees), 'differ', count(*) filter (where c.agrees = false),
        'none', count(*) filter (where c.agrees is null),
        'open', count(*) filter (where c.agrees is not true and c.review is null),
        'fixed', count(*) filter (where c.review = 'fix'), 'secs', round(avg(c.seconds))) x
      from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id join public.qb_topics t on t.id = q.topic_id
      group by t.subject) s), '[]'::jsonb),
    'bank', coalesce((select jsonb_object_agg(subject, n) from (select t.subject, count(*) n from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
      where q.status in ('ok', 'draft') and q.image is null and q.passage_id is null group by t.subject) b), '{}'::jsonb),
    'last_hour', (select count(*) from public.qb_ai_checks where checked_at > now() - interval '1 hour'),
    'auto', (select jsonb_build_object('model', auto_model, 'tokens', auto_tokens, 'at', changed_at,
        'day', (select count(*) from public.qb_ai_jobs j where j.batch = 'auto' and j.created_at > now() - interval '24 hours'),
        'digest', digest, 'digest_at', digest_at, 'watch', watch) from public.qb_ai_settings where id)
  );
end $$;
revoke all on function public.qb_ai_overview() from public, anon;
grant execute on function public.qb_ai_overview() to authenticated;
