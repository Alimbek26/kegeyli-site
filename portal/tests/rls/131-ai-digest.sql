-- 131: daily notice of the AI check to subject teachers. Invented data only. Everything is rolled back at the end.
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
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-000000131a01', 'a131@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000131b01', 'm131@x', '{"full_name":"Matematika Muǵallim"}'),
  ('00000000-0000-0000-0000-000000131b02', 'f131@x', '{"full_name":"Fizika Muǵallim"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000131a01';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-000000131b01', '00000000-0000-0000-0000-000000131b02');
delete from public.profiles where role = 'admin' and id <> '00000000-0000-0000-0000-000000131a01';   -- only inside this transaction
insert into public.qb_people (profile_id, subject, lang) values ('00000000-0000-0000-0000-000000131b01', 'ma', ''), ('00000000-0000-0000-0000-000000131b02', 'fiz', '');
insert into public.qb_topics (subject, level, lang, pos, name) values ('ma', 'm', '', 56, 'Sample topic'), ('fiz', 'b', '', 56, 'Sample topic');
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status, import_key)
select (select id from public.qb_topics where subject = s and pos = 56), 'uz', 'Sample ' || i, '["1","2","3","4"]'::jsonb, 1, 'ok', 't131:' || i
  from (values (1, 'ma'), (2, 'ma'), (3, 'ma'), (4, 'fiz')) v(i, s);
delete from public.qb_ai_checks;   -- only inside this transaction
insert into public.qb_ai_checks (question_id, model, model_answer, bank_answer, agrees)
select id, 'm:1', case when import_key = 't131:3' then 1 else 2 end, 1, import_key = 't131:3' from public.qb_questions where import_key like 't131:%';
delete from public.notifications where kind = 'qb_ai_open';

-- only an admin switches it; switched off = nothing is sent
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000131b01', true);
select public.test_fails($$select public.qb_ai_digest_set(true)$$, 'digest: a teacher cannot switch it on');
select public.test_fails($$select public.qb_ai_digest()$$, 'digest: a teacher cannot send it');
reset role;
select public.test_ok(public.qb_ai_digest() = 0, 'digest: off = no notices');

-- switched on: counting starts now, so old flags are not "new"
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000131a01', true);
select public.test_ok(public.qb_ai_digest_set(true), 'digest: the admin switches it on');
reset role;
select public.test_ok(public.qb_ai_digest() = 0, 'digest: flags found before switching on are not announced');

-- new flags: one notice per person, only their subjects
update public.qb_ai_checks set checked_at = now() + interval '1 minute';
select public.test_ok(public.qb_ai_digest() = 3, 'digest: admin + Maths teacher + Physics teacher get one notice each');
select public.test_ok((select title like 'JI tekseriwi: 2 jańa%' and body like '%Matematika 2%' and body not like '%Fizika%' and link = 'bank.html#ai'
  from public.notifications where kind = 'qb_ai_open' and user_id = '00000000-0000-0000-0000-000000131b01'), 'digest: the Maths teacher sees only Maths (2 open)');
select public.test_ok((select body like '%Matematika 2%' and body like '%Fizika 1%' from public.notifications where kind = 'qb_ai_open' and user_id = '00000000-0000-0000-0000-000000131a01'), 'digest: the admin sees all subjects');
select public.test_ok(not exists (select 1 from public.notifications where kind = 'qb_ai_open' and body ~ 'Sample'), 'digest: no question text in a notice');
update public.qb_ai_checks set checked_at = now() - interval '1 minute';   -- the clock stands still in one transaction: put the found flags before the notice
select public.test_ok(public.qb_ai_digest() = 0, 'digest: the same flags are not sent again');

-- a reviewed flag no longer counts
update public.qb_ai_checks set review = 'ok' where question_id = (select id from public.qb_questions where import_key = 't131:4');
insert into public.qb_ai_checks (question_id, model, model_answer, bank_answer, agrees, checked_at)
select id, 'm:2', 3, 1, false, now() + interval '2 minutes' from public.qb_questions where import_key = 't131:1';
select public.test_ok(public.qb_ai_digest() = 2, 'digest: a new Maths flag tells the Maths teacher and the admin, not Physics');
rollback;
