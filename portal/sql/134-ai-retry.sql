-- 134: AI check, automatic retry of questions that ran out of thinking tokens (Dec 2026). Needs 128-133. Safe to run twice.
-- REPLACES qb_ai_overview of 133: re-run 134 after 133.
-- When a check ends without an answer because the model reached the job's thinking limit (tokens >= 97 % of max_tokens), the job
-- goes back into the queue ONCE with a 1.5x higher limit (rounded up to 1,000, at most 32,000). If it runs out again it stays
-- under "No answer" for a person to look at, so nothing loops. The bridge does not change: this is a BEFORE trigger on qb_ai_jobs
-- that catches the moment qb_ai_finish marks the job done (it saves the check first, then the job).
-- qb_ai_jobs.retried_at = when it was sent back (null = not yet). Any other new start of the job (automatic check after an edit,
-- "Again without answer", "Retry failed") clears it, so a changed question gets its own retry again.
-- Phones ("web:" models, sql/133) finish through the same qb_ai_finish, so their jobs are retried the same way.
-- Switch: qb_ai_settings.retry (on by default, the owner asked for it), changed with qb_ai_retry_set(on).

alter table public.qb_ai_jobs add column if not exists retried_at timestamptz;
alter table public.qb_ai_settings add column if not exists retry boolean not null default true;

create or replace function public.qb_ai_retry_up(p_tokens int) returns int language sql immutable as $$
  select least(32000, (ceil(coalesce(p_tokens, 12000) * 1.5 / 1000.0) * 1000)::int)
$$;

create or replace function public.qb_ai_auto_retry() returns trigger
language plpgsql security definer set search_path = public as $$
declare c record; on_ boolean;
begin
  -- the job was started again from outside (done / failed -> waiting): it may be retried again later
  if new.status = 'waiting' and old.status in ('done', 'failed') then new.retried_at := null; return new; end if;
  -- only the moment a bridge finishes a job it had taken
  if not (new.status = 'done' and old.status = 'taken') or new.retried_at is not null or coalesce(new.max_tokens, 0) >= 32000 then return new; end if;
  select retry into on_ from public.qb_ai_settings where id;
  if not coalesce(on_, false) then return new; end if;
  select agrees, tokens into c from public.qb_ai_checks where question_id = new.question_id and model = new.model;
  if c is null or c.agrees is not null or coalesce(c.tokens, 0) < 0.97 * new.max_tokens then return new; end if;
  new.status := 'waiting'; new.worker := null; new.lease_until := null; new.taken_at := null; new.tries := 0;
  new.max_tokens := public.qb_ai_retry_up(new.max_tokens); new.retried_at := now();
  return new;
end $$;
revoke all on function public.qb_ai_auto_retry() from public, anon, authenticated;

drop trigger if exists qb_ai_auto_retry on public.qb_ai_jobs;
create trigger qb_ai_auto_retry before update of status on public.qb_ai_jobs
  for each row execute function public.qb_ai_auto_retry();

-- admins: switch on / off
create or replace function public.qb_ai_retry_set(p_on boolean)
returns boolean language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  update public.qb_ai_settings set retry = coalesce(p_on, false), changed_by = (select auth.uid()), changed_at = now() where id;
  return (select retry from public.qb_ai_settings where id);
end $$;
revoke all on function public.qb_ai_retry_set(boolean) from public, anon;
grant execute on function public.qb_ai_retry_set(boolean) to authenticated;

-- 133's overview + the automatic retry switch and how many questions it sent back in the last 24 hours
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
        'digest', digest, 'digest_at', digest_at, 'watch', watch,
        'retry', retry, 'retry_day', (select count(*) from public.qb_ai_jobs j where j.retried_at >= now() - interval '24 hours')) from public.qb_ai_settings where id)
  );
end $$;
revoke all on function public.qb_ai_overview() from public, anon;
grant execute on function public.qb_ai_overview() to authenticated;
