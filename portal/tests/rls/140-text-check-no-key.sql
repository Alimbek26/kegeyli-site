-- 140: a question without an answer key is not a "text problem"; a key outside A–D still is. Rolled back at the end.
begin;
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin
  if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if;
end $$;
select public.test_ok(not ('key' = any (public.qb_text_problems('Sample question number one', '["1","2","3","4"]', null))), 'text check: no key is not a problem');
select public.test_ok('key' = any (public.qb_text_problems('Sample question number one', '["1","2","3","4"]', 5)), 'text check: a key outside A-D still is');
select public.test_ok(cardinality(public.qb_text_problems('Sample question number one', '["1","2","3","4"]', 2)) = 0, 'text check: a good question has no problem');
select public.test_ok('dup_opt' = any (public.qb_text_problems('Sample question number one', '["1","1","3","4"]', null)), 'text check: other problems of a keyless question still count');
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 56, 'Sample topic');
insert into public.qb_questions (topic_id, lang, prompt, options, answer, import_key)
values ((select id from public.qb_topics where subject = 'ma' and pos = 56), 'uz', 'Sample keyless question', '["1","2","3","4"]', null, 't140:1');
select public.test_ok(not exists (select 1 from public.qb_text_flags f join public.qb_questions q on q.id = f.question_id where q.import_key = 't140:1'), 'text check: a keyless question is not flagged when saved');
rollback;
