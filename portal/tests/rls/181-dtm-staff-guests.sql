-- 181: staff members and typed-in guests in a DTM paper test. Invented people and questions only. Everything is rolled back at the end.
begin;
reset role;
delete from public.qx_exams; delete from public.qb_questions; delete from public.qb_topics; delete from public.qb_people;
insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-0000001810' || k)::uuid, k || '181@x', json_build_object('full_name', 'Person ' || k)::jsonb from unnest(array['a1','c1','c2','d1']) k;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000001810a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000001810c1', '00000000-0000-0000-0000-0000001810c2');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000001810d1';
insert into public.teachers (slug, full_name, subject, profile_id) values ('t181-one', 'Teacher One', 'Maths', '00000000-0000-0000-0000-0000001810c1'), ('t181-two', 'Teacher Two', 'Physics', null);
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2181/2182', '2181-09-02', '2182-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2181/2182', '11-X', 11, 'X');
select set_config('t.c', (select id from public.classes where name = '11-X')::text, true);
insert into public.students (full_name, admission_year, current_class_id, import_key, status) select 'Student ' || lpad(i::text, 2, '0'), 2025, current_setting('t.c')::bigint, 't181:' || i, 'studying' from generate_series(1, 3) i;
insert into public.cert_plans (student_id, block1, block2, native) select id, 'ma', 'fiz', 'uz' from public.students where import_key like 't181:%';
insert into public.qb_topics (subject, level, pos, name) select 'ma', 'm', i, 'Place ' || i from generate_series(1, 10) i;
insert into public.qb_topics (subject, level, pos, name) select s, 'b', i, 'Place ' || i from generate_series(1, 30) i, unnest(array['ma','fiz']) s;
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status) select t.id, 'uz', t.subject || t.level || t.pos || '-' || k, '["right","w1","w2","w3"]', 0, 'ok' from public.qb_topics t, generate_series(1, 2) k;
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001810a1', true);
select public.test_ok((select count(*) filter (where id = 't:t181-one') = 1 and count(*) filter (where id = 't:t181-two') = 1 and count(*) filter (where id = 'p:00000000-0000-0000-0000-0000001810c2') = 1
  and count(*) filter (where full_name in ('Person c1', 'Person d1', 'Student 01')) = 0 from public.qx_staff()), 'staff: teachers (also without an account) and unlinked teacher accounts; no students, no doubles');
create temp table o as select '[{"k":"staff","id":"t:t181-two"},{"k":"staff","id":"p:00000000-0000-0000-0000-0000001810c2"},{"k":"guest","name":"  Guest   <Pupil>  Name "},{"k":"staff","id":"t:t181-two"}]'::jsonb j;
-- only staff and guests: no class, an empty student list
select public.test_ok((select (j->>'students')::int = 3 and (j->>'others')::int = 3 and (j->>'ok')::boolean from (select public.qx_check('{}', array['mam','b1','b2'], 'uz', null, '{}', 'ma', 'fiz', (select j from o)) j) x), 'staff: a test of only staff and guests can be made (a double is counted once)');
select public.test_ok((select (select array_agg(distinct x->>'why') from jsonb_array_elements(j->'out') x) = array['oblk'] and (j->>'students')::int = 0 from (select public.qx_check('{}', array['mam','b1'], 'uz', null, '{}', null, null, (select j from o)) j) x), 'staff: no Block subject by name: left out with the reason oblk');
select public.test_ok((select (select array_agg(distinct x->>'why') from jsonb_array_elements(j->'out') x) = array['olang'] from (select public.qx_check('{}', array['mam'], null, null, '{}', null, null, (select j from o)) j) x), 'staff: no test language: left out with the reason olang');
select public.test_fails($$select public.qx_check('{}', array['mam'], 'uz', null, '{}', null, null, '[{"k":"staff","id":"t:nobody"}]')$$, 'staff: an unknown staff member is refused');
select public.test_fails($$select public.qx_check('{}', array['mam'], 'uz', null, '{}', null, null, '[{"k":"guest","name":"<a>"}]')$$, 'staff: a guest name must have 3 signs or more');
select public.test_fails($$select public.qx_check('{}', array['mam'], 'uz', null, '{}', null, null, '[{"k":"staff","id":"p:00000000-0000-0000-0000-0000001810d1"}]')$$, 'staff: a student account is not staff');
-- students and staff together
select set_config('t.e', public.qx_make('Mixed', '2182-01-10', array[current_setting('t.c')::bigint], array['mam','b1','b2'], 'uz', 2, null, 'none', (select array_agg(id) from public.students where import_key in ('t181:1', 't181:2')), 'ma', 'fiz', (select j from o))::text, true);
create temp table sh as select x->>'name' nm, x->>'class' cls, x->>'who' who, (x->>'code')::int code, (x->>'booklet')::int no, (x->>'seat')::int seat from jsonb_array_elements(public.qx_get(current_setting('t.e')::bigint)->'sheets') x;
select public.test_ok((select count(*) = 5 from sh) and (select count(*) = 2 from sh where who is null and cls = '11-X') and (select count(*) = 2 from sh where who = 'staff' and cls = 'Xodim')
  and (select nm = 'Guest Pupil Name' and cls = 'Mehmon' from sh where who = 'guest'), 'staff: 2 students + 2 staff + 1 guest; the class word is in the test language; the guest name is tidied');
select public.test_ok((select max(seat) filter (where who is null) < min(seat) filter (where who is not null) and bool_and(no is not null) from sh), 'staff: staff and guests sit after the students and get booklets');
reset role;
select public.test_ok((select bool_and(student_id is null and person_ref is not distinct from case who when 'guest' then null else person_ref end) and count(*) = 3 from public.qx_sheets where exam_id = current_setting('t.e')::bigint and who is not null)
  and (select others is not null and jsonb_array_length(others) = 3 from public.qx_exams where id = current_setting('t.e')::bigint), 'staff: sheets have no student; the exam keeps the cleaned list');
select public.test_fails($$insert into public.qx_sheets (code, exam_id, booklet_id, seat, class_name) select 199999, id, null, 0, 'x' from public.qx_exams limit 1$$, 'staff: a sheet needs a student or a person');
set role authenticated;
-- results: a staff sheet can be scanned; the list average is of the students only; staff never reach question statistics
create temp table bk as select (x->>'no')::int no, x->'items' items from jsonb_array_elements(public.qx_get(current_setting('t.e')::bigint)->'booklets') x;
create function pg_temp.k(n int) returns text language sql as $f$ select string_agg(coalesce(substr('ABCD', (y->>'a')::int + 1, 1), '-'), '' order by g) from generate_series(1, 90) g left join lateral (select y from bk, jsonb_array_elements(items) y where no = n and (y->>'n')::int = g) q on true $f$;
select public.test_ok((select (public.qx_save_result(current_setting('t.e')::bigint, code, no, pg_temp.k(no))->>'points')::numeric > 100 from sh where who = 'staff' limit 1), 'staff: a staff sheet is scanned and counted like any other');
select public.qx_save_result(current_setting('t.e')::bigint, code, no, repeat('-', 90)) from sh where who is null;
select public.test_ok((select avg_pct = 0 and results = 3 and one from public.qx_list() where id = current_setting('t.e')::bigint), 'staff: the list average is of the students only');
reset role;
select public.test_ok((select count(*) = 2 * 70 from public.qb_answer_rows()), 'staff: question statistics count the 2 students only');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001810c1', true);
select public.test_ok((select count(*) = 0 from public.qx_staff()), 'staff: a teacher gets no staff list');
select public.test_fails($$select public.qx_make('No', '2182-01-10', '{}', array['mam'], 'uz', 1, null, 'none', '{}', null, null, '[{"k":"guest","name":"Some Guest"}]')$$, 'staff: a teacher cannot make a test');
select public.test_fails($$select * from public.qx_people('{}', array['mam'], 'uz', null, '{}', null, null, '[]')$$, 'staff: the list of people is closed for pages');
set role anon;
select public.test_fails($$select * from public.qx_staff()$$, 'staff: a visitor cannot read the staff list');
rollback;
