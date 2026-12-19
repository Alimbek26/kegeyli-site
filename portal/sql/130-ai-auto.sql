-- 130: AI check, step 3: automatic check of new and changed questions (Dec 2026). Needs 128 + 129. Safe to run twice.
-- REPLACES qb_ai_overview of 129: re-run 130 after 129.
-- When an admin switches it on (qb_ai_auto_set: a model and a thinking limit), every question that is added or whose text, options
-- or key change goes into the AI queue by itself (imports, a teacher's edit, a fix after "Needs fixing"). The old AI decision of that
-- question is put back to "not reviewed", so a fixed question is checked again and leaves the list by itself when the AI now agrees.
-- Questions with a picture or a reading text, and rejected ones (out), are skipped: the model cannot see them.

create table if not exists public.qb_ai_settings (
  id boolean primary key default true check (id),
  auto_model text check (auto_model ~ '^[A-Za-z0-9._:/-]{1,80}$'),
  auto_tokens int not null default 12000 check (auto_tokens between 1000 and 32000),
  changed_by uuid,
  changed_at timestamptz not null default now()
);
insert into public.qb_ai_settings (id) values (true) on conflict do nothing;
alter table public.qb_ai_settings enable row level security;
revoke all on public.qb_ai_settings from anon, authenticated;

create or replace function public.qb_ai_auto_queue() returns trigger
language plpgsql security definer set search_path = public as $$
declare m text; tk int;
begin
  select auto_model, auto_tokens into m, tk from public.qb_ai_settings where id;
  if m is null or new.status = 'out' or new.image is not null or new.passage_id is not null then return new; end if;
  if tg_op = 'UPDATE' and new.prompt is not distinct from old.prompt and new.options is not distinct from old.options
     and new.answer is not distinct from old.answer then return new; end if;
  insert into public.qb_ai_jobs (question_id, model, max_tokens, batch)
  values (new.id, m, tk, 'auto')
  on conflict (question_id, model) do update set status = 'waiting', worker = null, lease_until = null, tries = 0,
     max_tokens = excluded.max_tokens, batch = 'auto'
   where public.qb_ai_jobs.status in ('done', 'failed', 'waiting');
  if tg_op = 'UPDATE' then
    update public.qb_ai_checks set review = null, reviewed_by = null, reviewed_at = null where question_id = new.id;
  end if;
  return new;
end $$;
revoke all on function public.qb_ai_auto_queue() from public, anon, authenticated;

drop trigger if exists qb_ai_auto on public.qb_questions;
create trigger qb_ai_auto after insert or update of prompt, options, answer, status, image, passage_id on public.qb_questions
  for each row execute function public.qb_ai_auto_queue();

-- admins: switch on (a model) or off (null)
create or replace function public.qb_ai_auto_set(p_model text, p_tokens int default 12000)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  if p_model is not null and p_model !~ '^[A-Za-z0-9._:/-]{1,80}$' then raise exception 'bad model name'; end if;
  update public.qb_ai_settings set auto_model = nullif(trim(p_model), ''), auto_tokens = least(greatest(coalesce(p_tokens, 12000), 1000), 32000),
         changed_by = (select auth.uid()), changed_at = now() where id;
  return (select jsonb_build_object('model', auto_model, 'tokens', auto_tokens) from public.qb_ai_settings where id);
end $$;
revoke all on function public.qb_ai_auto_set(text, int) from public, anon;
grant execute on function public.qb_ai_auto_set(text, int) to authenticated;

-- 129's overview + the automatic setting and how many jobs it added in the last 24 hours
create or replace function public.qb_ai_overview()
returns jsonb language plpgsql security definer set search_path = public stable as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  return jsonb_build_object(
    'now', now(),
    'workers', coalesce((select jsonb_agg(jsonb_build_object(
        'name', w.name, 'active', w.active, 'paused', w.paused, 'settings', w.settings, 'info', w.info, 'last_seen', w.last_seen,
        'online', w.active and w.last_seen > now() - interval '3 minutes',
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
        'day', (select count(*) from public.qb_ai_jobs j where j.batch = 'auto' and j.created_at > now() - interval '24 hours')) from public.qb_ai_settings where id)
  );
end $$;
