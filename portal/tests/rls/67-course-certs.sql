-- 67: course results and certificate requests. Invented people only. Everything is rolled back at the end.
-- a1 admin · c1 teacher (not a desk admin) · anon visitor on the website
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000067a1', 'a67@x', '{"full_name":"Admin Sınaq"}'),
  ('00000000-0000-0000-0000-0000000067c1', 'c67@x', '{"full_name":"Muǵallim Sınaqova"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000067a1';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000000067c1';
insert into public.issued_certs (id) values ('KQM-2026-9001') on conflict do nothing;
update public.course_settings set modules = array['m1'], complete = false;

-- a visitor saves a module result
set role anon;
select public.test_ok((select public.course_status() = '{"modules": ["m1"], "complete": false}'::jsonb), 'course: anyone can read the course status');
select public.test_fails($$select public.course_result_save('m1', 'Ali Valiev', '', 'teacher', '', '@ali_test', 'en', 11, 15, 'tok-0123456789abcdef', true)$$, 'course: 11/15 is not a pass');
select public.test_fails($$select public.course_result_save('m2', 'Ali Valiev', '', 'teacher', '', '@ali_test', 'en', 15, 15, 'tok-0123456789abcdef', true)$$, 'course: a module not in the course');
select public.test_fails($$select public.course_result_save('m1', 'Ali', '', 'teacher', '', '@ali_test', 'en', 13, 15, 'tok-0123456789abcdef', true)$$, 'course: one word is not a full name');
select public.test_fails($$select public.course_result_save('m1', 'Ali Valiev', '', 'teacher', '', '@ali_test', 'en', 13, 15, 'tok-0123456789abcdef', false)$$, 'course: consent is needed');
select public.test_fails($$select public.course_result_save('m1', 'Ali Valiev', '', 'boss', '', '@ali_test', 'en', 13, 15, 'tok-0123456789abcdef', true)$$, 'course: unknown role');
select public.course_result_save('m1', '  Ali   Valiev ', 'Test mektebi', 'teacher', 'Nókis', '@ali_test', 'en', 13, 15, 'tok-0123456789abcdef', true);
select public.course_result_save('m1', 'Ali Valiev', 'Test mektebi', 'counsellor', 'Nókis', '@ali_test', 'en', 14, 15, 'tok-0123456789abcdef', true);
select public.test_fails($$select public.course_cert_request('Ali Valiev', '', 'teacher', '', '@ali_test', 'en', 'tok-0123456789abcdef', true)$$, 'course: no certificate before the course is complete');
select public.test_fails($$select * from public.course_results$$, 'course: a visitor cannot read the results');
select public.test_fails($$select public.course_set(array['m1'], true)$$, 'course: a visitor cannot change the course');
reset role;
select public.test_ok((select count(*) = 1 and min(full_name) = 'Ali Valiev' and min(role) = 'counsellor' and max(score) = 14 from public.course_results),
  'course: saving again keeps one row with the best score');
select public.test_ok((select count(*) = 0 from public.notifications where kind = 'cert_course_request'), 'course: a module result sends no notice');

-- a teacher who is not a desk admin
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000067c1', true);
select public.test_fails($$select public.course_cert_requests_list('recorded')$$, 'course: a teacher cannot list results');
select public.test_fails($$select public.course_set(array['m1', 'm2'], false)$$, 'course: a teacher cannot change the course');
select public.test_fails($$select * from public.course_results$$, 'course: a teacher cannot read the table');

-- the admin adds module 2 and finishes the course
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000067a1', true);
select public.test_ok((select jsonb_array_length(public.course_cert_requests_list('recorded')) = 1), 'course: the admin sees saved module results');
select public.course_set(array['m1', 'm2'], true);
reset role;

-- the visitor: certificate only with every module; from another browser with the same name + contact
set role anon;
select public.test_fails($$select public.course_cert_request('Ali Valiev', '', 'teacher', '', '@ali_test', 'en', 'tok-0123456789abcdef', true)$$, 'course: no certificate while a module is missing');
select public.course_result_save('m2', 'Ali Valiev', '', 'teacher', '', '@ali_test', 'en', 12, 15, 'tok-fedcba9876543210', true);
select public.course_cert_request('Ali Valiev', 'Test mektebi', 'counsellor', '', '@ali_test', 'ru', 'tok-fedcba9876543210', true);
select public.course_cert_request('Ali Valiev', 'Test mektebi', 'counsellor', '', '@ali_test', 'en', 'tok-0123456789abcdef', true);
select public.test_fails($$select public.course_cert_request('Bob Other', '', 'teacher', '', '@bob_test', 'en', 'tok-bbbbbbbbbbbbbbbb', true)$$, 'course: someone with no module results cannot ask');
reset role;
select public.test_ok((select count(*) = 1 and min(lang) = 'en' from public.course_results where kind = 'certificate'), 'course: asking twice keeps one request');
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'cert_course_request' and user_id = '00000000-0000-0000-0000-0000000067a1' and title not like '%Valiev%'),
  'course: one notice for the admin, without the name');

-- the admin issues it
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000067a1', true);
select public.test_ok((select public.course_cert_requests_list('new')->0->'modules' = '{"m1": "14/15", "m2": "12/15"}'::jsonb), 'course: the desk shows the module scores of a request');
select public.test_fails($$select public.course_cert_request_set((select (public.course_cert_requests_list('new')->0->>'id')::bigint), 'issued', 'KQM-2026-0000', null)$$, 'course: issued needs a real certificate number');
select public.test_fails($$select public.course_cert_request_set((select (public.course_cert_requests_list('recorded')->0->>'id')::bigint), 'rejected', null, null)$$, 'course: a module result is not a request');
select public.course_cert_request_set((select (public.course_cert_requests_list('new')->0->>'id')::bigint), 'issued', 'KQM-2026-9001', 'sent on Telegram');
select public.test_ok((select jsonb_array_length(public.course_cert_requests_list('new')) = 0 and public.course_cert_requests_list('issued')->0->>'cert_id' = 'KQM-2026-9001'),
  'course: the request is marked issued with the certificate number');
reset role;
set role anon;
select public.test_fails($$select public.course_cert_request('Ali Valiev', '', 'teacher', '', '@ali_test', 'en', 'tok-0123456789abcdef', true)$$, 'course: no second certificate after one was issued');
reset role;
rollback;
