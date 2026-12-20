-- 168: DTM question bank — language twins (20 Dec 2026). Needs 110. Safe to run twice. Replaces nothing.
--
-- The same question often exists in Karakalpak and in Uzbek. Booklets keep their own numbers (they match the printed papers),
-- so the two versions are joined by one shared key instead: qb_questions.twin_key. Versions with the same twin_key are the
-- same question in different languages.
--   * New questions: the trigger fills twin_key from import_key without its language ending (-kaa / -uz / -ru), so
--     "X" and "X-uz" become twins by themselves. A key given on insert is kept.
--   * Old questions from different printed booklets were matched by hand and given the same twin_key in the SQL Editor
--     (pairs are question data: they are never kept in git).
-- qb_twin_gaps(subject): approved questions (kaa / uz) whose twin in the other language is missing or not approved,
-- so a gap is found in a second. Only for people who may see that subject (qb_can).

alter table public.qb_questions add column if not exists twin_key text;
create index if not exists qb_questions_twin on public.qb_questions (twin_key);

create or replace function public.qb_twin_fill()
returns trigger language plpgsql set search_path = '' as $$
begin
  if new.twin_key is null and new.import_key is not null then
    new.twin_key := regexp_replace(new.import_key, '-(kaa|uz|ru)$', '');
  end if;
  return new;
end $$;

drop trigger if exists qb_twin_fill on public.qb_questions;
create trigger qb_twin_fill before insert or update of import_key on public.qb_questions
  for each row execute function public.qb_twin_fill();

-- old rows: the same rule once (rows matched by hand already have a key and are left alone)
update public.qb_questions set twin_key = regexp_replace(import_key, '-(kaa|uz|ru)$', '')
 where twin_key is null and import_key is not null;

create or replace function public.qb_twin_gaps(p_subject text)
returns table (id bigint, import_key text, lang text, twin_key text, other_lang text, other_status text)
language sql stable security definer set search_path = '' as $$
  select q.id, q.import_key, q.lang, q.twin_key,
         case q.lang when 'kaa' then 'uz' else 'kaa' end,
         (select o.status from public.qb_questions o
           where o.twin_key = q.twin_key and o.lang = case q.lang when 'kaa' then 'uz' else 'kaa' end
           order by (o.status = 'ok') desc limit 1)
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where public.qb_can(p_subject) and t.subject = p_subject and q.status = 'ok' and q.lang in ('kaa', 'uz')
     and not exists (select 1 from public.qb_questions o
                      where o.twin_key = q.twin_key and o.status = 'ok'
                        and o.lang = case q.lang when 'kaa' then 'uz' else 'kaa' end)
   order by q.lang, q.import_key;
$$;
revoke all on function public.qb_twin_gaps(text) from public, anon;
grant execute on function public.qb_twin_gaps(text) to authenticated;
