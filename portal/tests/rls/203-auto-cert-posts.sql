-- 203: certificate congratulation posts. Invented data only. Own empty database: stand-ins of 153's helpers, 202, then the tables below, 203 twice, this file.
-- The tables (students, classes, student_exam_certificates, pj_*, cert_groups, cert_group_members) were partly made by hand, so they are made here when missing.
begin;
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if; end $$;
create or replace function public.test_fails(stmt text, label text) returns void language plpgsql as $$
begin begin execute stmt; exception when others then raise warning 'PASS  %', label; return; end; raise exception 'FAIL  % (it was allowed)', label; end $$;
grant execute on function public.test_ok(boolean, text), public.test_fails(text, text) to authenticated, anon;
insert into auth.users (id, email, raw_user_meta_data) values ('00000000-0000-0000-0000-000000203a01', 'a203@x', '{"full_name":"Admin Bir"}'), ('00000000-0000-0000-0000-000000203b01', 't203@x', '{"full_name":"Muǵallim Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000203a01'; update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-000000203b01';
create function pg_temp.who(uid text) returns void language plpgsql as $$ begin
  perform set_config('request.jwt.claims', json_build_object('sub', uid, 'role', 'authenticated', 'aal', 'aal1')::text, true); perform set_config('request.jwt.claim.sub', uid, true); end $$;
create function pg_temp.s(n int) returns uuid language sql immutable as $$ select ('00000000-0000-0000-0001-' || lpad(n::text, 12, '0'))::uuid $$;
insert into public.classes (id, name) values (1, '10-A');
insert into public.students (id, full_name, status, current_class_id) values (pg_temp.s(1), 'Mısalov Bir', 'studying', 1), (pg_temp.s(2), 'Mısalova Eki', 'studying', 1), (pg_temp.s(3), 'Mısalov Úsh', 'graduated', null);
insert into public.pj_students (piima_id, student_id, class_id) values (101, pg_temp.s(1), 1), (102, pg_temp.s(2), 1);
insert into public.pj_journals (id, class_id, subject, teacher_slug) values (1, 1, 'Algebra', 'alg-a'), (2, 1, 'Geometriya', 'geo-a'), (3, 1, 'Algebra', 'alg-b'), (4, 1, 'Ingliz tili', 'eng-a'), (5, 1, 'Fizika', 'fiz-a');
insert into public.pj_lessons (id, journal_id) values (11, 1), (12, 2), (13, 3), (14, 4), (15, 5);
insert into public.pj_marks (lesson_id, piima_student_id) values (11, 101), (12, 101), (13, 102), (14, 101), (15, 101);
insert into public.cert_groups (id, subject, teacher_slug) values (1, 'sat', 'sat-prep'); insert into public.cert_group_members (group_id, student_id) values (1, pg_temp.s(1));
-- the week 28 Dec 2026 – 3 Jan 2027
insert into public.student_exam_certificates (id, student_id, subject, cert_type, level, result, valid_from, file_id, added_at, teacher_slug, teacher_other) values
  (1, pg_temp.s(1), 'SAT', 'Digital Scholastic Assessment Test (Digital SAT)', null, '1040', '2026-12-05', gen_random_uuid(), '2026-12-29T10:00:00+05:00', null, 'Typed Name'),
  (2, pg_temp.s(1), 'SAT', 'Digital Scholastic Assessment Test (Digital SAT)', null, '1040', '2026-12-05', gen_random_uuid(), '2026-12-29T11:00:00+05:00', null, null),
  (3, pg_temp.s(2), 'Ingliz tili', 'IELTS (Academic)', 'B2', '5,5', '2026-12-05', gen_random_uuid(), '2026-12-29T10:00:00+05:00', 'eng-own', null),
  (4, pg_temp.s(1), 'Matematika', 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat', 'A+', '74.21', '2026-12-23', gen_random_uuid(), '2026-12-30T10:00:00+05:00', null, null),
  (5, pg_temp.s(2), 'Matematika', 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat', 'B+', '60', '2026-12-23', gen_random_uuid(), '2026-12-30T10:00:00+05:00', null, null),
  (6, pg_temp.s(2), 'Fizika', 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat', 'A', '66', '2025-05-23', gen_random_uuid(), '2026-12-30T10:00:00+05:00', null, null),
  (7, pg_temp.s(3), 'Ingliz tili', 'IELTS (Academic)', 'C1', '7.5', '2026-12-23', gen_random_uuid(), '2026-12-30T10:00:00+05:00', null, null),
  (8, pg_temp.s(2), 'Fizika', 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat', 'A', '67', '2026-12-23', null, '2026-12-30T10:00:00+05:00', null, null),
  (9, pg_temp.s(2), 'Ingliz tili', 'Chet tilini bilish darajasini aniqlash boʻyicha milliy sertifikat', 'B1', '40', '2026-12-23', gen_random_uuid(), '2026-12-30T10:00:00+05:00', null, null),
  (10, pg_temp.s(1), 'Matematika', 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat', 'A', '70', '2026-12-10', gen_random_uuid(), '2026-12-27T23:59:00+05:00', null, null),
  (11, pg_temp.s(1), 'Fizika', 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat', 'A', '70', '2026-12-10', gen_random_uuid(), '2027-01-04T00:00:01+05:00', null, null);
create temp table w as select * from public.auto_cert_pick('2026-12-28T00:00:00+05:00', '2027-01-04T00:00:00+05:00');
select public.test_ok((select array_agg(cert_id order by cert_id) from w) = '{1,3,4}', 'any international + A/A+ only; no double, old paper, graduate, missing PDF, language test, other weeks');
select public.test_ok((select teachers from w where cert_id = 1) = '{alg-a,eng-a,geo-a,sat-prep}', 'SAT: own maths and English teachers + the preparation group, not the other group''s teacher');
select public.test_ok((select teachers from w where cert_id = 4) = '{alg-a,geo-a}', 'mathematics: algebra and geometry teachers');
select public.test_ok((select teachers from w where cert_id = 3) = '{eng-own}', 'the teacher named on the certificate');

set local role authenticated; select pg_temp.who('00000000-0000-0000-0000-000000203a01');
select public.auto_cert_opts_set('{"intl_on":true,"nat_on":true,"teachers":false,"sat_min":1300,"ielts_min":5.5,"nat":"B+"}');
reset role;
select public.test_ok((select array_agg(cert_id order by cert_id) from public.auto_cert_pick('2026-12-28T00:00:00+05:00', '2027-01-04T00:00:00+05:00')) = '{3,4,5}' and
  (select bool_and(teachers = '{}') from public.auto_cert_pick('2026-12-28T00:00:00+05:00', '2027-01-04T00:00:00+05:00')), 'limits and "no teachers" work');
select public.test_ok((select opts ? 'upto' from public.auto_post_opts where kind = 'cert'), 'the rules never lose the date of the last week');
set local role authenticated;
select public.auto_cert_opts_set('{"intl_on":true,"nat_on":true,"teachers":true,"sat_min":0,"ielts_min":0,"nat":"A"}');
select public.test_fails($$select public.auto_cert_opts_set('{"intl_on":true,"nat_on":true,"teachers":true,"sat_min":9000,"ielts_min":0,"nat":"A"}')$$, 'impossible limit refused');
select public.test_fails($$select public.auto_cert_opts_set('{"intl_on":"x","nat_on":true,"teachers":true,"sat_min":0,"ielts_min":0,"nat":"A"}')$$, 'strange switch refused');
select public.test_fails($$select public.auto_cert_opts_set(null)$$, 'empty rules refused');
select public.auto_post_set('cert', 'c4', false);
select public.test_ok(jsonb_typeof(public.auto_cert_next() -> 'rows') = 'array', 'the tab opens');
select public.test_ok((public.auto_cert_next() ->> 'day')::date >= '2027-01-04', 'the first post is never promised for 28 December');
reset role;
select public.test_ok(public.auto_cert_week('2026-12-28') = 0, 'the first Monday: nothing yet');
select public.test_ok(public.auto_cert_week('2027-01-04') = 3 and public.auto_cert_week('2027-01-04') = 0, 'one post a week, never twice');
update public.students set current_class_id = null;
update public.auto_cert_items set day = (now() at time zone 'Asia/Tashkent')::date;   -- so that the post is out in the test
select public.test_ok((select array_agg(e ->> 'r') from jsonb_array_elements(public.auto_cert_public()) e) @> '{"1040","5,5"}' and jsonb_array_length(public.auto_cert_public()) = 2, 'the switched-off result is not public');
select public.test_ok(public.auto_cert_public()::text not like '%Typed Name%' and public.auto_cert_public() -> 0 ->> 'c' = '10-A', 'no typed teacher; the class stays as it was');
insert into public.student_exam_certificates (id, student_id, subject, cert_type, level, result, valid_from, file_id, added_at) values
  (20, pg_temp.s(1), 'SAT', 'Digital Scholastic Assessment Test (Digital SAT)', null, '1040', '2026-12-05', gen_random_uuid(), '2027-01-05T10:00:00+05:00');
select public.test_ok(not exists (select 1 from public.auto_cert_pick('2027-01-04T00:00:00+05:00', '2027-01-11T00:00:00+05:00') where cert_id = 20), 'the same paper again next week: no second congratulation');
set local role authenticated;
select public.auto_cert_show(1, false); select public.auto_cert_show(4, true);
select public.test_ok((select array_agg(e ->> 'r' order by e ->> 'r') from jsonb_array_elements(public.auto_cert_public()) e) = '{"5,5","74.21"}', 'a result taken out of a made post, another put back');
select public.test_fails($$select public.auto_cert_show(999, false)$$, 'unknown result refused');
select public.test_fails($$select * from public.auto_cert_items$$, 'tables are closed'); select public.test_fails($$select public.auto_cert_week()$$, 'the weekly step is closed');
select public.test_fails($$select * from public.auto_cert_pick(now(), now())$$, 'the choice is closed');
select pg_temp.who('00000000-0000-0000-0000-000000203b01');
select public.test_fails($$select public.auto_cert_next()$$, 'teacher: closed'); select public.test_fails($$select public.auto_cert_show(1, true)$$, 'teacher: cannot change a post');
select public.test_fails($$select public.auto_cert_opts_set('{"intl_on":true,"nat_on":true,"teachers":true,"sat_min":0,"ielts_min":0,"nat":"A"}')$$, 'teacher: cannot change the rules');
reset role; set local role anon; select set_config('request.jwt.claims', '{"role":"anon"}', true); select set_config('request.jwt.claim.sub', '', true);
select public.test_ok(jsonb_array_length(public.auto_cert_public()) = 2, 'the build reads the posts'); select public.test_fails($$select public.auto_cert_next()$$, 'visitor: the tab is closed');
rollback;
