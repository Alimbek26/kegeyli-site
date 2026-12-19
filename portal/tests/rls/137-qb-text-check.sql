-- 137: broken-question finder. Invented data only. Everything is rolled back at the end.
begin;
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin
  if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if;
end $$;
create or replace function public.test_fails(stmt text, label text) returns void language plpgsql as $$
begin
  begin execute stmt; exception when others then raise warning 'PASS  %', label; return; end;
  raise exception 'FAIL  % (it was allowed)', label;
end $$;
grant execute on function public.test_ok(boolean, text), public.test_fails(text, text) to authenticated, anon;

-- the rules alone
select public.test_ok(cardinality(public.qb_text_problems('What is two plus two here?', '["1","2","3","4"]', 3)) = 0, 'rules: a normal question is fine');
select public.test_ok('page_no'::text = any(public.qb_text_problems('He is a friend of the Minister 114. but he was not', '["a","b","c","d"]', 0)), 'rules: a page number in the text');
select public.test_ok('dup_opt'::text = any(public.qb_text_problems('Pick the right number please', '["35","32","25","35"]', 0)), 'rules: two equal options');
select public.test_ok(not 'dup_opt'::text = any(public.qb_text_problems('Which genotype is right here?', '["AaBb","aabb","AABB","aaBB"]', 0)), 'rules: options that differ only in capital letters are not equal');
select public.test_ok('empty_opt'::text = any(public.qb_text_problems('Pick the right number please', '["1"," ","3","4"]', 0)), 'rules: an empty option');
select public.test_ok('key'::text = any(public.qb_text_problems('Pick the right number please', '["1","2","3","4"]', 4)), 'rules: a key outside the options');
select public.test_ok('dollar'::text = any(public.qb_text_problems('Find $x^2 when x = 3 in this', '["1","2","3","9"]', 3)), 'rules: an open formula');
select public.test_ok(not 'dollar'::text = any(public.qb_text_problems('Find $x^2$ when x = 3 in this', '["1","2","3","9"]', 3)), 'rules: a closed formula is fine');
select public.test_ok(not 'dollar'::text = any(public.qb_text_problems('It cost $55 a night, about 10$ more', '["1","2","3","9"]', 3)), 'rules: money with a lone "$" is fine');
select public.test_ok('sup'::text = any(public.qb_text_problems('Express 1¹/x₁ + 1²/x₂ through p', '["p","2p","3p","4p"]', 0)), 'rules: a lost fraction');
select public.test_ok(not 'sup'::text = any(public.qb_text_problems('Electrons in 6,02·10²³ atoms of 9x²/(x+1)', '["1","2","3","4"]', 0)), 'rules: ordinary powers are fine');
select public.test_ok('chars'::text = any(public.qb_text_problems('It costs 5 &amp; more in this shop', '["1","2","3","4"]', 0)), 'rules: characters from a broken copy');
select public.test_ok('short'::text = any(public.qb_text_problems('2+2', '["1","2","3","4"]', 3)), 'rules: almost no question text');

-- people, a subject, questions
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-000000137a01', 'a137@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000137b01', 'm137@x', '{"full_name":"Matematika Muǵallim"}'),
  ('00000000-0000-0000-0000-000000137b02', 'f137@x', '{"full_name":"Fizika Muǵallim"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000137a01';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-000000137b01', '00000000-0000-0000-0000-000000137b02');
insert into public.qb_people (profile_id, subject, lang) values ('00000000-0000-0000-0000-000000137b01', 'ma', ''), ('00000000-0000-0000-0000-000000137b02', 'fiz', '');
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 58, 'Sample topic');
delete from public.qb_text_flags;   -- only inside this transaction
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status, import_key)
select (select id from public.qb_topics where subject = 'ma' and pos = 58), 'uz', p, o::jsonb, 1, 'ok', 't137:' || k
  from (values (1, 'A fine sample question text', '["1","2","3","4"]'), (2, 'Sample question about the Minister 114. but no', '["1","2","3","4"]'),
               (3, 'Another fine sample question', '["7","7","3","4"]')) v(k, p, o);
create temp table k137 as select (select id from public.qb_questions where import_key = 't137:1') q1,
  (select id from public.qb_questions where import_key = 't137:2') q2, (select id from public.qb_questions where import_key = 't137:3') q3;
grant select on k137 to authenticated;
select public.test_ok((select count(*) from public.qb_text_flags f, k137 where f.question_id in (q1, q2, q3)) = 2, 'trigger: new questions are checked when saved');

-- who sees what
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000137b01', true);
select public.test_ok((public.qb_text_counts()->>'ma')::int = 2, 'counts: the Maths teacher sees 2 in Maths');
select public.test_ok(jsonb_array_length(public.qb_text_list('open', null, 30, 0)) = 2, 'list: the Maths teacher gets both');
select public.test_fails($$select count(*) from public.qb_text_flags$$, 'table: nobody reads it directly');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000137b02', true);
select public.test_ok(public.qb_text_counts() = '{}'::jsonb and jsonb_array_length(public.qb_text_list('open', null, 30, 0)) = 0, 'list: the Physics teacher sees no Maths');
select public.test_fails($$select public.qb_text_ok((select q2 from k137), false)$$, 'fine: not for another subject');
-- "the text is fine" hides it; it comes back when the text changes
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000137b01', true);
select public.qb_text_ok((select q3 from k137), false);
select public.test_ok(jsonb_array_length(public.qb_text_list('open', null, 30, 0)) = 1 and jsonb_array_length(public.qb_text_list('fine', null, 30, 0)) = 1, 'fine: moves to the "fine" list');
reset role;
update public.qb_questions set status = 'ok' where id = (select q3 from k137);   -- no text change
select public.test_ok((select ok_at is not null from public.qb_text_flags f, k137 where f.question_id = q3), 'fine: stays when the text does not change');
update public.qb_questions set options = '["8","8","3","4"]' where id = (select q3 from k137);
select public.test_ok((select ok_at is null from public.qb_text_flags f, k137 where f.question_id = q3), 'fine: comes back when the text changes');
-- fixing the text removes the flag
update public.qb_questions set prompt = 'Sample question about the Minister but no' where id = (select q2 from k137);
select public.test_ok(not exists (select 1 from public.qb_text_flags f, k137 where f.question_id = q2), 'fix: a repaired question leaves the list');
set role anon;
select public.test_fails($$select public.qb_text_list('open', null, 30, 0)$$, 'anon: no list');
reset role;
rollback;
