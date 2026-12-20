-- 161: DTM question bank — add topic-tagging work in portions (20 Dec 2026). Needs 160. Safe to run twice. Replaces nothing.
--
-- qb_tag_add(subject | null = all, n | null = all): an admin puts n more questions without a topic into the tag queue,
-- also while the queue is running (no Stop → Start needed). Questions of one-topic places are filled at once (as in qb_tag_start);
-- questions already waiting, taken or done are never queued twice; failed ones are queued again. Questions are taken in a mixed
-- order (md5), so a portion of "all subjects" holds every subject. It never switches the queue on or off.

create or replace function public.qb_tag_add(p_subject text default null, p_n int default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare a int; b int; m text; l int;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if p_n is not null and p_n < 1 then raise exception 'bad number'; end if;
  select model into m from public.qb_tag_settings where id = 1;
  with one as (select topic_id, min(mz_id) mz from public.qb_topic_mz group by topic_id having count(*) = 1)
  update public.qb_questions q set mz_id = one.mz, mz_by = 'auto' from one, public.qb_topics t
   where q.topic_id = one.topic_id and t.id = q.topic_id and q.mz_id is null and q.status <> 'out'
     and (p_subject is null or t.subject = p_subject);
  get diagnostics a = row_count;
  insert into public.qb_tag_jobs (question_id, model)
  select q.id, m from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where q.mz_id is null and q.status <> 'out' and (p_subject is null or t.subject = p_subject)
     and (select count(*) from public.qb_topic_mz l where l.topic_id = q.topic_id) >= 2
     and not exists (select 1 from public.qb_tag_jobs j where j.question_id = q.id and j.status in ('waiting', 'taken', 'done'))
   order by md5(q.id::text)
   limit p_n
  on conflict (question_id) do update set model = excluded.model, status = 'waiting', worker = null, lease_until = null,
     error = null, tries = 0;
  get diagnostics b = row_count;
  select count(*) into l from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where q.mz_id is null and q.status <> 'out' and (p_subject is null or t.subject = p_subject)
     and (select count(*) from public.qb_topic_mz l where l.topic_id = q.topic_id) >= 2
     and not exists (select 1 from public.qb_tag_jobs j where j.question_id = q.id and j.status in ('waiting', 'taken', 'done'));
  return jsonb_build_object('auto', a, 'queued', b, 'left', l, 'model', m);
end $$;

revoke all on function public.qb_tag_add(text, int) from public, anon;
grant execute on function public.qb_tag_add(text, int) to authenticated;
