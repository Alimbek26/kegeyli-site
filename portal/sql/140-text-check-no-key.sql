-- 140: the broken-question finder (137) no longer counts a question WITHOUT an answer key (139) as broken (19 Dec 2026, owner's decision).
-- Why: booklets without keys are loaded on purpose; they already have their own "No key" list in the bank, so in "Text problems"
-- they would only hide the really broken questions. A key outside A–D is still a problem ('key').
-- How: in qb_text_problems the rule "p_answer is null or …" becomes "p_answer < 0 or …" (null gives no flag). The function text is
-- changed in place, so whatever else 137 or later files put in it stays. Then the flags of questions without a key are worked out again.
-- Needs 137 and 139. Safe to run twice. Re-run 140 after 137.
do $mig$
declare d text;
begin
  d := pg_get_functiondef('public.qb_text_problems(text, jsonb, int)'::regprocedure);
  if position('p_answer is null or p_answer < 0' in d) > 0 then
    execute replace(d, 'p_answer is null or p_answer < 0', 'p_answer < 0');
  end if;
end $mig$;
revoke all on function public.qb_text_problems(text, jsonb, int) from public, anon, authenticated;

-- questions without a key: drop the flag when nothing else is wrong, else keep only the other problems
delete from public.qb_text_flags f using public.qb_questions q
 where q.id = f.question_id and q.answer is null and cardinality(public.qb_text_problems(q.prompt, q.options, q.answer)) = 0;
update public.qb_text_flags f set codes = public.qb_text_problems(q.prompt, q.options, q.answer)
  from public.qb_questions q
 where q.id = f.question_id and q.answer is null and f.codes is distinct from public.qb_text_problems(q.prompt, q.options, q.answer);
