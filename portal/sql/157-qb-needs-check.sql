-- 157: DTM question bank — "Needs checking" (20 Dec 2026). Needs 110, 127 and 139. Safe to run twice. Replaces nothing.
--
-- Questions loaded from scanned or keyless booklets often get a key that someone (Claude, a local AI) worked out.
-- Most of those keys are sure; a few are not. Such a question can already be live (status ok) and still need a
-- subject teacher to look at ONE thing. That thing is written in qb_questions.check_why (null = nothing to check).
--   * the field is filled only by whoever loads questions (SQL Editor / import), never by a page;
--   * it disappears by itself when a person acts on the question: approves / rejects / sends it to "fix" (qb_set sets
--     checked_at), changes the text, options or key (qb_save, qb_key_from_ai), or presses "Checked" (qb_check_done);
--   * pages read it only through qb_check_list / qb_check_count, limited by qb_can like everything else in the bank.
-- The note field stays what it was: where the question came from.

alter table public.qb_questions add column if not exists check_why text;
do $$ begin
  alter table public.qb_questions add constraint qb_questions_check_why_len check (check_why is null or char_length(check_why) between 3 and 500);
exception when duplicate_object then null; end $$;
comment on column public.qb_questions.check_why is 'What a subject teacher should check (null = nothing). Cleared when a person acts on the question.';

-- ===== cleared by itself =====
create or replace function public.qb_check_clear() returns trigger
language plpgsql set search_path = '' as $$
begin
  if old.check_why is not null and new.check_why is not distinct from old.check_why and (
       new.checked_at is distinct from old.checked_at
    or new.prompt is distinct from old.prompt or new.options is distinct from old.options or new.answer is distinct from old.answer
    or (new.status = 'out' and old.status <> 'out')) then
    new.check_why := null;
  end if;
  return new;
end $$;
drop trigger if exists qb_check_clear on public.qb_questions;
create trigger qb_check_clear before update on public.qb_questions for each row execute function public.qb_check_clear();

-- ===== count for the chip =====
create or replace function public.qb_check_count(p_subject text, p_level text, p_lang text default null)
returns int language sql stable security definer set search_path = '' as $$
  select count(*)::int from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where t.subject = p_subject and t.level = p_level and public.qb_can(t.subject, q.lang)
     and (p_lang is null or q.lang = p_lang) and q.check_why is not null and q.status <> 'out';
$$;

-- ===== the list (same columns as qb_list + check_why) =====
create or replace function public.qb_check_list(p_subject text, p_level text, p_lang text default null,
                                                p_topic bigint default null, p_search text default null, p_from int default 0)
returns table (id bigint, topic_id bigint, pos int, topic text, lang text, prompt text, options jsonb, answer int, solution text, status text, note text,
               source text, author text, checker text, checked_at timestamptz, updated_at timestamptz, total int, image text, passage_id bigint, passage text,
               passage_body text, check_why text)
language sql stable security definer set search_path = '' as $$
  select q.id, t.id, t.pos, t.name, q.lang, q.prompt, q.options, q.answer, q.solution, q.status, q.note, q.source, a.full_name, c.full_name,
         q.checked_at, q.updated_at, count(*) over ()::int, q.image, q.passage_id, g.title, g.body, q.check_why
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
    left join public.profiles a on a.id = q.created_by left join public.profiles c on c.id = q.checked_by left join public.qb_passages g on g.id = q.passage_id
   where t.subject = p_subject and t.level = p_level and public.qb_can(t.subject, q.lang)
     and (p_lang is null or q.lang = p_lang) and (p_topic is null or t.id = p_topic)
     and q.check_why is not null and q.status <> 'out'
     and (coalesce(trim(p_search), '') = '' or q.id::text = ltrim(trim(p_search), '№# ') or strpos(lower(q.prompt || ' ' || q.options::text), lower(trim(p_search))) > 0)
   order by t.pos, q.id limit 50 offset greatest(coalesce(p_from, 0), 0);
$$;

-- ===== "Checked" button: the teacher looked and the key stays =====
create or replace function public.qb_check_done(p_id bigint)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if not exists (select 1 from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
                  where q.id = p_id and public.qb_can(t.subject, q.lang)) then raise exception 'no rights for this subject'; end if;
  update public.qb_questions set check_why = null, checked_by = (select auth.uid()), checked_at = now(), updated_at = now()
   where id = p_id and check_why is not null;
  return found;
end $$;

revoke all on function public.qb_check_clear() from public, anon, authenticated;
revoke all on function public.qb_check_count(text, text, text) from public, anon;
revoke all on function public.qb_check_list(text, text, text, bigint, text, int) from public, anon;
revoke all on function public.qb_check_done(bigint) from public, anon;
grant execute on function public.qb_check_count(text, text, text) to authenticated;
grant execute on function public.qb_check_list(text, text, text, bigint, text, int) to authenticated;
grant execute on function public.qb_check_done(bigint) to authenticated;
