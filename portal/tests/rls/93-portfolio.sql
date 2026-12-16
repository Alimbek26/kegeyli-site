-- 93: student portfolio. Invented people only. Everything is rolled back at the end.
-- a1 admin · h1 class teacher of 11-P · c1 other teacher · d1 pupil 11-P · d2 pupil 10-P
begin;
reset role;
grant select on public.notifications to authenticated;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000093a1', 'a93@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000093b1', 'h93@x', '{"full_name":"Basshı Mısal"}'),
  ('00000000-0000-0000-0000-0000000093c1', 'c93@x', '{"full_name":"Muǵallim Mısal"}'),
  ('00000000-0000-0000-0000-0000000093d1', 'd93@x', '{"full_name":"Testova Aygúl"}'),
  ('00000000-0000-0000-0000-0000000093d2', 'e93@x', '{"full_name":"Sınaqov Bekzat"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000093a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000093b1', '00000000-0000-0000-0000-0000000093c1');
update public.profiles set role = 'student' where id in ('00000000-0000-0000-0000-0000000093d1', '00000000-0000-0000-0000-0000000093d2');
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2093/2094', '2093-09-02', '2094-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2093/2094', '11-P', 11, 'P'), ('2093/2094', '10-P', 10, 'P');
insert into public.teacher_classes (profile_id, class_id, role) values ('00000000-0000-0000-0000-0000000093b1', (select id from public.classes where name = '11-P'), 'head');
insert into public.students (id, full_name, admission_year, current_class_id, profile_id, import_key, status) values
  ('00000000-0000-0000-0000-000000009301', 'Portfolova Testgúl', 2055, (select id from public.classes where name = '11-P'), '00000000-0000-0000-0000-0000000093d1', 't93:1', 'studying'),
  ('00000000-0000-0000-0000-000000009302', 'Portfolov Sınaqbek', 2055, (select id from public.classes where name = '10-P'), '00000000-0000-0000-0000-0000000093d2', 't93:2', 'studying');
insert into public.student_exam_certificates (student_id, subject, cert_type, level, result, valid_from, verified) values
  ('00000000-0000-0000-0000-000000009301', 'English', 'IELTS (Academic)', null, '7.0', '2026-05-01', true),
  ('00000000-0000-0000-0000-000000009301', 'Matematika', 'Milliy', 'B', '60', '2026-04-01', false);
insert into public.issued_certs (id, name, cls, type, reason, issue_date, status) values
  ('T93-1', 'Testgúl Portfolova', '11-P', 'Olympiad', 'Matematika olimpiadası', '2026-03-01', 'Valid'),
  ('T93-2', 'Portfolova Testgúl', '11-P', 'Olympiad', 'Biykar', '2026-03-01', 'Cancelled');
insert into public.files (id, visibility, key, name, mime, purpose, status, owner_id) values
  ('00000000-0000-0000-0000-00000000f931', 'private', 'portfolio/a', 'a.pdf', 'application/pdf', 'portfolio', 'ready', '00000000-0000-0000-0000-0000000093d1'),
  ('00000000-0000-0000-0000-00000000f932', 'private', 'portfolio/b', 'b.pdf', 'application/pdf', 'portfolio', 'ready', '00000000-0000-0000-0000-0000000093d2');
\set d1 '\'00000000-0000-0000-0000-000000009301\''

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000093d1', true);
select set_config('t.i1', public.portfolio_save(:d1, '{"kind":"olympiad","title":"Matematika olimpiadası","level":"region","result":"2-orın","start_on":"2026-02-10","proof_file":"00000000-0000-0000-0000-00000000f931"}')::text, true);
select public.test_ok((select status = 'waiting' from public.portfolio_items where id = current_setting('t.i1')::bigint), 'portfolio: a pupil''s entry waits for a teacher');
select set_config('t.i2', public.portfolio_save(:d1, '{"kind":"club","title":"Jas akademikler","role":"Aǵza","confirmer_id":"00000000-0000-0000-0000-0000000093c1"}')::text, true);
select set_config('t.b1', public.portfolio_save(:d1, '{"kind":"book","title":"Alpamıs","org":"Xalıq dástanı"}')::text, true);
select public.test_ok((select status = 'self' from public.portfolio_items where id = current_setting('t.b1')::bigint), 'portfolio: books need no confirmation');
select public.test_fails($$select public.portfolio_save('00000000-0000-0000-0000-000000009301', '{"kind":"project","title":"X1","status":"confirmed","proof_file":"00000000-0000-0000-0000-00000000f932"}')$$, 'portfolio: someone else''s file cannot be attached');
select public.test_fails($$select public.portfolio_save('00000000-0000-0000-0000-000000009301', '{"kind":"project","title":"X1","link_url":"javascript:alert(1)"}')$$, 'portfolio: only http(s) links');
select public.test_fails($$select public.portfolio_save('00000000-0000-0000-0000-000000009301', '{"kind":"project","title":"X1","confirmer_id":"00000000-0000-0000-0000-0000000093d2"}')$$, 'portfolio: a pupil cannot be the confirmer');
select public.test_fails($$select public.portfolio_save('00000000-0000-0000-0000-000000009302', '{"kind":"project","title":"X1"}')$$, 'portfolio: not into another pupil''s portfolio');
select public.test_fails($$select public.portfolio_review(current_setting('t.i1')::bigint, true)$$, 'portfolio: a pupil cannot confirm');
select public.test_fails($$update public.portfolio_items set status = 'confirmed'$$, 'portfolio: no direct writes to entries');
select public.test_fails($$insert into public.portfolio_issues (student_id, code, name, lang, snap) values ('00000000-0000-0000-0000-000000009301', 'ABCDEFGHJKLM', 'x', 'en', '{}')$$, 'portfolio: no direct writes to issued PDFs');
insert into public.portfolio_about (student_id, headline, about, email) values (:d1, 'Keleshek injener', 'Jeke tekst', 'a@b.uz');
select public.test_ok((select jsonb_array_length(a -> 'exams') = 2 and jsonb_array_length(a -> 'school') = 1 and a -> 'school' -> 0 ->> 'id' = 'T93-1' from (select public.portfolio_auto(:d1) a) x), 'portfolio: exam and valid school certificates are found (any word order)');

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000093d2', true);
select public.test_ok((select count(*) = 0 from public.portfolio_items) and (select count(*) = 0 from public.portfolio_about), 'portfolio: another pupil sees nothing');
select public.test_fails($$select public.portfolio_auto('00000000-0000-0000-0000-000000009301')$$, 'portfolio: another pupil cannot read the certificates');
select public.test_fails($$select public.portfolio_delete(current_setting('t.i1')::bigint)$$, 'portfolio: another pupil cannot delete');
select public.test_ok((select count(*) = 0 from public.portfolio_students()) and (select count(*) = 0 from public.portfolio_queue()), 'portfolio: pupils get no staff lists');

-- the named teacher sees and answers only that entry
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000093c1', true);
select public.test_ok((select count(*) = 1 and min(title) = 'Jas akademikler' from public.portfolio_items), 'portfolio: the named teacher sees only that entry');
select public.test_ok((select count(*) = 1 from public.portfolio_queue()) and (select count(*) = 0 from public.portfolio_about), 'portfolio: the named teacher has one entry to check, no personal text');
select public.test_fails($$select public.portfolio_review(current_setting('t.i1')::bigint, true)$$, 'portfolio: a teacher cannot confirm an entry of others');
select public.test_fails($$select public.portfolio_review(current_setting('t.i2')::bigint, false, '')$$, 'portfolio: returning needs a reason');
select public.portfolio_review(current_setting('t.i2')::bigint, true);
select public.test_ok((select count(*) = 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000093c1' and kind = 'port_new' and title = '11-P'), 'portfolio: the notice has the class, no name');

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000093b1', true);
select public.test_ok((select count(*) = 1 and min(class_name) = '11-P' from public.portfolio_students()), 'portfolio: the class teacher lists own class only');
select public.test_fails($$select public.portfolio_save('00000000-0000-0000-0000-000000009302', '{"kind":"project","title":"X1"}')$$, 'portfolio: the class teacher cannot write for another class');
select public.portfolio_review(current_setting('t.i1')::bigint, false, 'Orın qáte');
select set_config('t.h1', public.portfolio_save(:d1, '{"kind":"volunteer","title":"Kóshet egiw"}')::text, true);
select public.test_ok((select status = 'confirmed' and reviewed_name = 'Basshı Mısal' from public.portfolio_items where id = current_setting('t.h1')::bigint), 'portfolio: an entry added by the class teacher is confirmed');

-- the PDF: contents come from the database
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000093d1', true);
select set_config('t.iss', public.portfolio_issue(:d1, 'KAIST', 'en', jsonb_build_object('items', jsonb_build_array(current_setting('t.i1')::bigint, current_setting('t.i2')::bigint, current_setting('t.b1')::bigint),
  'exams', (select jsonb_agg(id) from public.student_exam_certificates), 'school', '["T93-1","T93-2"]'::jsonb, 'about', true, 'contact', true, 'photo', true))::text, true);
select public.test_ok((current_setting('t.iss')::jsonb -> 'snap' ->> 'photo')::boolean, 'portfolio: the choice "with photo" is kept with the PDF');
select public.test_ok(jsonb_array_length(current_setting('t.iss')::jsonb -> 'snap' -> 'items') = 2 and jsonb_array_length(current_setting('t.iss')::jsonb -> 'snap' -> 'school') = 1, 'portfolio: returned entries and cancelled certificates are not printed');
select public.portfolio_save(:d1, '{"kind":"club","title":"Jas akademikler PREZIDENTI","role":"Prezident"}', current_setting('t.i2')::bigint);
select public.test_ok((select status = 'waiting' and reviewed_by is null from public.portfolio_items where id = current_setting('t.i2')::bigint), 'portfolio: a changed entry is checked again');
select public.test_fails($$select public.portfolio_issue('00000000-0000-0000-0000-000000009301', 'x', 'en', '{}')$$, 'portfolio: an empty PDF is refused');

-- anyone with the code
reset role; set role anon;
select set_config('request.jwt.claim.sub', '', true);
select set_config('t.v', public.portfolio_verify(current_setting('t.iss')::jsonb ->> 'code')::text, true);
select public.test_ok(current_setting('t.v')::jsonb ->> 'status' = 'valid' and jsonb_array_length(current_setting('t.v')::jsonb -> 'doc' -> 'items') = 1
  and current_setting('t.v')::jsonb -> 'doc' -> 'items' -> 0 ->> 'title' = 'Jas akademikler', 'portfolio: the check shows what was confirmed on that day');
select public.test_ok(jsonb_array_length(current_setting('t.v')::jsonb -> 'doc' -> 'exams') = 1 and current_setting('t.v') not like '%Jeke tekst%' and current_setting('t.v') not like '%a@b.uz%' and current_setting('t.v') not like '%Alpamıs%', 'portfolio: the check shows no personal text, e-mail or unconfirmed entries');
select public.test_ok(public.portfolio_verify('AAAABBBBCCCC') ->> 'status' = 'notfound' and public.portfolio_verify('x') ->> 'status' = 'invalid', 'portfolio: unknown and wrong codes');
select public.test_fails($$select * from public.portfolio_items$$, 'portfolio: visitors read no tables');
select public.test_fails($$select public.portfolio_auto('00000000-0000-0000-0000-000000009301')$$, 'portfolio: visitors cannot call the inner functions');
reset role; set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000093d1', true);
select public.portfolio_revoke((current_setting('t.iss')::jsonb ->> 'id')::bigint);
select public.test_ok(public.portfolio_verify(current_setting('t.iss')::jsonb ->> 'code') ->> 'status' = 'revoked', 'portfolio: a withdrawn PDF says so');
reset role;
rollback;
