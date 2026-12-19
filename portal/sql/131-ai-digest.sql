-- 131: AI check, step 4: daily notice to subject teachers (Dec 2026). Needs 128-130, 20 (notifications), 34 (Telegram timer). Safe to run twice.
-- REPLACES qb_ai_overview of 130: re-run 131 after 130.
-- When an admin switches it on (qb_ai_digest_set), pg_cron runs qb_ai_digest() at 15:00 Tashkent, Monday to Saturday. Every subject
-- teacher (qb_people) and every admin gets ONE notice (kind qb_ai_open, Telegram through the notify function) when the AI found
-- new questions to look at in their subjects since the last notice: "N new, M waiting in all", per subject. No question text,
-- no answers in the notice. Nobody is reminded of the same old questions every day: only new ones start a notice.

alter table public.qb_ai_settings add column if not exists digest boolean not null default false;
alter table public.qb_ai_settings add column if not exists digest_at timestamptz;

create or replace function public.qb_ai_sname(s text) returns text language sql immutable as $$
  select case s when 'ma' then 'Matematika' when 'fiz' then 'Fizika' when 'kim' then 'Ximiya' when 'bio' then 'Biologiya'
    when 'en' then 'Inglis tili' when 'tar' then 'Tariyx' when 'geo' then 'Geografiya' when 'ona' then 'Ana tili'
    when 'uzb' then 'Ózbek tili' when 'rus' then 'Rus tili' when 'huq' then 'Huqıqtanıw' else s end
$$;

-- one notice per person with new open questions in their subjects; returns how many notices were made
create or replace function public.qb_ai_digest(p_force boolean default false)
returns int language plpgsql security definer set search_path = public as $$
declare st public.qb_ai_settings; made int := 0;
begin
  select * into st from public.qb_ai_settings where id;
  if not (st.digest or p_force) then return 0; end if;
  with people as (   -- admins see every subject; a teacher the subjects (and language) an admin gave them
    select p.id as pid, null::text as subject, '' as lang from public.profiles p where p.role = 'admin'
    union all
    select b.profile_id, b.subject, b.lang from public.qb_people b join public.profiles p on p.id = b.profile_id where p.role = 'teacher'
  ), open as (
    select pe.pid, t.subject, count(*) as n, count(*) filter (where c.checked_at > coalesce(st.digest_at, '-infinity')) as fresh
      from people pe
      join public.qb_ai_checks c on c.agrees is not true and c.review is null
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
revoke all on function public.qb_ai_sname(text) from public, anon, authenticated;

create or replace function public.qb_ai_digest_set(p_on boolean)
returns boolean language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  -- switching on starts counting from now: questions found before are not announced as "new"
  update public.qb_ai_settings set digest = coalesce(p_on, false),
         digest_at = case when coalesce(p_on, false) and not digest then now() else digest_at end,
         changed_by = (select auth.uid()), changed_at = now() where id;
  return coalesce(p_on, false);
end $$;
revoke all on function public.qb_ai_digest_set(boolean) from public, anon;
grant execute on function public.qb_ai_digest_set(boolean) to authenticated;

do $$ begin
  begin
    create extension if not exists pg_cron;
  exception when others then raise notice 'pg_cron not available here: the daily notice is not scheduled';
  end;
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'qb-ai-digest';
    perform cron.schedule('qb-ai-digest', '0 10 * * 1-6', 'select public.qb_ai_digest()');   -- 15:00 Tashkent, Mon–Sat
  end if;
end $$;

-- 130's overview + the daily notice setting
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
        'day', (select count(*) from public.qb_ai_jobs j where j.batch = 'auto' and j.created_at > now() - interval '24 hours'),
        'digest', digest, 'digest_at', digest_at) from public.qb_ai_settings where id)
  );
end $$;
