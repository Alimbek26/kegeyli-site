-- 136: AI check — a phone model ("web:*") agreeing with the key no longer clears a question (19 Dec 2026, owner's decision).
-- Why: the iPhone's qwen2.5-1.5b is right only about half the time, so on a 4-option question it can land on a WRONG key by luck.
-- Now only a computer model's agreement counts as "checked": qb_ai_open (the one rule for "needs a person"), the "cleared" filter of
-- qb_ai_list, the agree/cleared numbers of qb_ai_mine and qb_ai_overview. The judge trigger also sends questions the phone AGREED on
-- to the second-opinion model (before, only disagreements and "no answer" went there).
-- Needs 135. Safe to run twice (a function already changed is left alone). Re-run 136 after 135.
do $mig$
declare f text; d text; n text;
        old_s text := 'c2.agrees and c2.bank_answer = q.answer)';
        new_s text := 'c2.agrees and c2.bank_answer = q.answer and c2.model not like ''web:%'')';
begin
  foreach f in array array['qb_ai_open', 'qb_ai_list', 'qb_ai_mine', 'qb_ai_overview'] loop
    select pg_get_functiondef(p.oid) into d from pg_proc p join pg_namespace s on s.oid = p.pronamespace
     where s.nspname = 'public' and p.proname = f;
    if d is null then raise exception 'function % missing: run 135 first', f; end if;
    if position(new_s in d) > 0 then continue; end if;               -- already done
    if position(old_s in d) = 0 then raise exception 'unexpected body in %', f; end if;
    n := replace(d, old_s, new_s);
    if f = 'qb_ai_mine' then
      n := replace(n, 'filter (where c.agrees and c.bank_answer = q.answer)',
                      'filter (where c.agrees and c.bank_answer = q.answer and c.model not like ''web:%'')');
    end if;
    execute n;
  end loop;

  select pg_get_functiondef(p.oid) into d from pg_proc p join pg_namespace s on s.oid = p.pronamespace
   where s.nspname = 'public' and p.proname = 'qb_ai_judge_queue';
  if position('new.model not like ''web:%''' in d) = 0 then
    if position('new.agrees is true then' in d) = 0 then raise exception 'unexpected body in qb_ai_judge_queue'; end if;
    execute replace(d, 'new.agrees is true then', '(new.agrees is true and new.model not like ''web:%'') then');
  end if;
end $mig$;

-- Questions the phone already agreed on, with no computer check yet, go to the second-opinion model once.
insert into public.qb_ai_jobs (question_id, model, max_tokens, batch)
select distinct c.question_id, st.judge_model, st.judge_tokens, 'judge'
  from public.qb_ai_checks c join public.qb_questions q on q.id = c.question_id
  cross join public.qb_ai_settings st
 where st.id and st.judge_model is not null
   and c.model like 'web:%' and c.agrees and q.status <> 'out' and q.image is null and q.passage_id is null
   and not exists (select 1 from public.qb_ai_checks c2 where c2.question_id = c.question_id and c2.model not like 'web:%')
on conflict (question_id, model) do nothing;
