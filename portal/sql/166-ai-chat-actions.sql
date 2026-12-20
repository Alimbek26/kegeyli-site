-- 166: local AI chat can DO things and show questions (20 Dec 2026). Needs 165. Safe to run twice.
-- Replaces qb_ai_chat_facts() of 165 (re-run 166 after 165): adds question NUMBERS (ids only) of the lists a teacher works on,
-- and the fixed list of actions the model may propose as [[do …]] lines. The PAGE (bank-ai-chat.js, ACT) is the only place
-- that runs them, with the admin's own rights and only after the admin presses the button; anything not in that list is shown as text.
-- qb_one(id): one question for the chat's question window (same rule as the bank: qb_can of its subject and language).

create or replace function public.qb_ai_chat_facts()
returns text language plpgsql stable security definer set search_path = '' as $$
declare r record; t text; nm jsonb := '{"ma":"Mathematics","fiz":"Physics","kim":"Chemistry","bio":"Biology","en":"English","tar":"History",
  "geo":"Geography","ona":"Native language and literature (Uzbek/Karakalpak)","uzb":"Uzbek language","rus":"Russian language","huq":"Law"}';
begin
  t := 'LIVE FACTS about the school''s DTM question bank (as of ' || to_char(now() at time zone 'Asia/Tashkent', 'DD Mon YYYY HH24:MI') || ' Tashkent). '
    || 'Use them only when the question is about the bank; say these numbers come from the bank right now. Do not invent other numbers.' || E'\n';
  select count(*) filter (where status <> 'out') a, count(*) filter (where status = 'ok') ok, count(*) filter (where status = 'draft') dr,
         count(*) filter (where status = 'fix') fx, count(*) filter (where status = 'out') o,
         count(*) filter (where status <> 'out' and answer is null) nk, count(*) filter (where status <> 'out' and mz_id is not null) tg
    into r from public.qb_questions;
  t := t || format('Whole bank: %s questions in use (approved %s, draft %s, to fix %s), %s taken out; %s without an answer key; %s with a curriculum topic.',
                   r.a, r.ok, r.dr, r.fx, r.o, r.nk, r.tg) || E'\n' || 'Per subject:' || E'\n';
  for r in
    select tp.subject s, count(*) a, count(*) filter (where q.status = 'ok') ok, count(*) filter (where q.status = 'draft') dr,
           count(*) filter (where q.status = 'fix') fx, count(*) filter (where q.answer is null) nk, count(*) filter (where q.mz_id is not null) tg,
           string_agg(distinct q.lang, '/') lg
      from public.qb_questions q join public.qb_topics tp on tp.id = q.topic_id where q.status <> 'out'
     group by tp.subject order by count(*) desc
  loop
    t := t || format('- %s (%s): %s questions (approved %s, draft %s, to fix %s), no key %s, languages %s, with a topic %s (%s%%), curriculum topics %s, of them with no question %s',
      coalesce(nm->>r.s, r.s), r.s, r.a, r.ok, r.dr, r.fx, r.nk, r.lg, r.tg, round(100.0 * r.tg / greatest(r.a, 1)),
      (select count(*) from public.qb_curriculum c where c.subject = r.s and not exists (select 1 from public.qb_curriculum k where k.parent_id = c.id)),
      (select count(*) from public.qb_curriculum c where c.subject = r.s and not exists (select 1 from public.qb_curriculum k where k.parent_id = c.id)
          and not exists (select 1 from public.qb_questions q2 where q2.mz_id = c.id and q2.status <> 'out'))) || E'\n';
  end loop;
  select count(distinct question_id) q, count(*) filter (where agrees) ag,
         count(*) filter (where bank_answer is not null and model_answer is not null and not agrees) df,
         count(*) filter (where bank_answer is not null and model_answer is null) na
    into r from public.qb_ai_checks;
  t := t || format('AI answer check (the local model solves a question and compares with the key): %s questions checked; %s checks agree, %s disagree, %s gave no answer; %s questions wait for a teacher; %s checks in the queue.',
                   r.q, r.ag, r.df, r.na, (select count(*) from public.qb_ai_open() o where not o.pending),
                   (select count(*) from public.qb_ai_jobs where status in ('waiting', 'taken'))) || E'\n';
  t := t || format('Topic tagging queue: %s; waiting %s, done %s, failed %s.',
                   case when (select on_ from public.qb_tag_settings where id = 1) then 'running' else 'stopped' end,
                   (select count(*) from public.qb_tag_jobs where status in ('waiting', 'taken')),
                   (select count(*) from public.qb_tag_jobs where status = 'done'), (select count(*) from public.qb_tag_jobs where status = 'failed')) || E'\n';
  t := t || 'Computers: ' || coalesce((select string_agg(format('%s (%s%s, bridge %s)', w.name,
              case when w.last_seen > now() - interval '2 minutes' then 'online' else 'offline' end,
              case when w.paused then ', paused' else '' end, coalesce(w.info->>'version', '?')), '; ' order by w.name)
            from public.qb_ai_workers w where w.active), 'none') || '.' || E'\n';
  t := t || format('Paper DTM tests made: %s; published to students: %s; the latest: %s.',
                   (select count(*) from public.qx_exams), (select count(*) from public.qx_exams where published_at is not null),
                   coalesce((select string_agg(format('%s (%s)', x.title, coalesce(x.held_on::text, 'no date')), ', ')
                             from (select title, held_on from public.qx_exams order by created_at desc limit 3) x), 'none'));
  t := t || E'\n' || format('Question numbers (open them by writing the number like #12345): waiting for a teacher after the AI check: %s; marked to fix: %s; without an answer key: %s.',
      coalesce((select string_agg('#' || x.question_id, ' ') from (select distinct o.question_id from public.qb_ai_open() o where not o.pending order by 1 limit 20) x), 'none'),
      coalesce((select string_agg('#' || x.id, ' ') from (select id from public.qb_questions where status = 'fix' order by id limit 20) x), 'none'),
      coalesce((select string_agg('#' || x.id, ' ') from (select id from public.qb_questions where status <> 'out' and answer is null order by id limit 20) x), 'none'));
  t := t || E'\n\n' || 'You can also DO work in the portal. When the admin asks for one of these, write its line exactly, on its own line '
    || '(subject = one of the codes above, or all; n = a number or all). The admin then presses a button to run it, so never say it is already done:' || E'\n'
    || '[[do tag_add SUBJECT N]] put questions without a topic into the topic queue' || E'\n'
    || '[[do tag_start]] / [[do tag_stop]] / [[do tag_clear]] start, stop or empty the topic queue' || E'\n'
    || '[[do check_add SUBJECT N]] queue answer checks of approved questions' || E'\n'
    || '[[do check_cancel]] empty the answer-check queue; [[do retry_none]] check again the questions that got no answer' || E'\n'
    || '[[do pause COMPUTER]] / [[do resume COMPUTER]] pause or resume a computer by its name' || E'\n'
    || '[[do open LIST]] open a list on the AI tab: LIST = open, differ, none or text' || E'\n'
    || 'Write the number of a question as #12345 so the admin can tap it.';
  return t;
end $$;
revoke all on function public.qb_ai_chat_facts() from public, anon, authenticated;

create or replace function public.qb_one(p_id bigint)
returns table (id bigint, subject text, lang text, place text, pos int, level text, prompt text, options jsonb, answer int, status text, note text, topic text, image text)
language sql stable security definer set search_path = '' as $$
  select q.id, t.subject, q.lang, t.name, t.pos, t.level, q.prompt, q.options, q.answer, q.status, q.note, c.name, q.image
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id left join public.qb_curriculum c on c.id = q.mz_id
   where q.id = p_id and public.qb_can(t.subject, q.lang);
$$;
revoke all on function public.qb_one(bigint) from public, anon;
grant execute on function public.qb_one(bigint) to authenticated;
