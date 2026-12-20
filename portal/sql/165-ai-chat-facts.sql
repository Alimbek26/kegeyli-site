-- 165: local AI chat knows the question bank (20 Dec 2026). Needs 160, 164. Safe to run twice.
-- Replaces qb_ai_chat_claim() of 164 (re-run 165 after 164).
--
-- qb_ai_chat_facts() writes a short text of LIVE NUMBERS about the bank: per subject (questions, approved / draft / to fix,
-- no answer key, languages, with a topic, curriculum topics with no question), the AI answer check, the topic queue, the
-- computers and the paper tests. NEVER question text, answers, names of people or anything about students.
-- qb_ai_chat_claim() adds it in front of the admin's newest message ONLY in what goes to the model; the saved chat keeps
-- the admin's own words. Works with bridge 2.8 (no update needed). No grants on qb_ai_chat_facts (only the claim calls it).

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
  return t;
end $$;
revoke all on function public.qb_ai_chat_facts() from public, anon, authenticated;

-- = 164's claim, plus the facts in front of the newest message (only in what the model gets)
create or replace function public.qb_ai_chat_claim(p_token text)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare w text; inf jsonb; have text[]; j record; msgs jsonb; n int;
begin
  w := public.qb_ai_worker_name(p_token);
  if w is null then raise exception 'bad token'; end if;
  select info into inf from public.qb_ai_workers where name = w;
  if jsonb_typeof(inf->'models') = 'array' then
    select array_agg(x->>'name') into have from jsonb_array_elements(inf->'models') x where x->>'name' is not null;
  end if;
  select c.* into j from public.qb_ai_chat c
   where c.status = 'waiting' and (have is null or c.model = any(have) or c.model || ':latest' = any(have))
   order by c.id limit 1 for update skip locked;
  if j.id is not null then
    update public.qb_ai_chat set status = 'working', worker = w, done_at = now() where id = j.id;
    select coalesce(jsonb_agg(jsonb_build_object('role', m.role, 'content', m.content) order by m.id), '[]') into msgs
      from (select * from public.qb_ai_chat m0 where m0.owner = j.owner and m0.id < j.id and m0.status = 'done' and m0.content <> ''
            order by m0.id desc limit 20) m;
    n := jsonb_array_length(msgs);
    if n > 0 and msgs->(n - 1)->>'role' = 'user' then
      begin
        msgs := jsonb_set(msgs, array[(n - 1)::text, 'content'],
                          to_jsonb(public.qb_ai_chat_facts() || E'\n\nThe admin''s message:\n' || (msgs->(n - 1)->>'content')));
      exception when others then null;   -- the chat still works if the facts fail
      end;
    end if;
  end if;
  return jsonb_build_object('watch', coalesce((select watch_until > now() from public.qb_ai_chat_state where id = 1), false),
    'job', case when j.id is null then null else jsonb_build_object('id', j.id, 'model', j.model, 'think', j.think, 'messages', msgs) end);
end $$;
revoke all on function public.qb_ai_chat_claim(text) from public;
grant execute on function public.qb_ai_chat_claim(text) to anon, authenticated;
