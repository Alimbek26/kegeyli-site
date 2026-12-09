-- 68: AI assistant limits. Invented people only. Everything is rolled back at the end.
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000068a1', 'a68@x', '{"full_name":"Admin Sınaq"}'),
  ('00000000-0000-0000-0000-0000000068d1', 'd68@x', '{"full_name":"Oqıwshı Sınaq"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000068a1';
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000068d1';
update public.assistant_settings set enabled = true, per_visitor_day = 2, total_day = 3 where id = 1;
delete from public.assistant_usage;

set role service_role;
select public.test_ok((public.assistant_hit(repeat('a', 40)) ->> 'left')::int = 1, 'assistant: first question allowed, 1 left');
select public.test_ok((public.assistant_hit(repeat('a', 40)) ->> 'ok')::boolean, 'assistant: second question allowed');
select public.test_ok(public.assistant_hit(repeat('a', 40)) ->> 'reason' = 'visitor', 'assistant: third question of the same visitor refused');
select public.test_ok((public.assistant_hit(repeat('b', 40)) ->> 'ok')::boolean, 'assistant: another visitor allowed');
select public.test_ok(public.assistant_hit(repeat('c', 40)) ->> 'reason' = 'total', 'assistant: the whole-site daily limit stops everyone');
select public.test_fails($$select public.assistant_hit('short')$$, 'assistant: a bad visitor key is refused');
reset role;
update public.assistant_settings set enabled = false where id = 1;
set role service_role;
select public.test_ok(public.assistant_hit(repeat('d', 40)) ->> 'reason' = 'off', 'assistant: switched off answers off');
reset role;

set role anon;
select public.test_fails($$select public.assistant_hit(repeat('e', 40))$$, 'assistant: visitors cannot call the counter directly');
select public.test_fails($$select * from public.assistant_usage$$, 'assistant: visitors cannot read the counts');
reset role;
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000068d1', true);
select public.test_fails($$select public.assistant_set(true, 500, 100000)$$, 'assistant: a student cannot change the limits');
select public.test_fails($$select * from public.assistant_today()$$, 'assistant: a student cannot see the numbers');
select public.test_fails($$select public.assistant_hit(repeat('f', 40))$$, 'assistant: signed-in users cannot call the counter directly');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000068a1', true);
select public.test_ok((select enabled and per_visitor_day = 10 from public.assistant_set(true, 10, null)), 'assistant: the admin switches it on and changes the limit');
select public.test_ok((select questions = 3 and visitors = 2 from public.assistant_today()), 'assistant: the admin sees today''s numbers');
reset role;
rollback;
