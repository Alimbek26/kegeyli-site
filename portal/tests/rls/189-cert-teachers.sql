-- 189: the teacher on a certificate. Runs alone on an EMPTY database (invented people, small stand-ins for the hand-made tables):
--   createdb kq_189 && psql -v ON_ERROR_STOP=1 -v sql=portal/sql/189-cert-teachers.sql -f portal/tests/rls/189-cert-teachers.sql kq_189
\set QUIET on
do $$ begin create role anon; exception when duplicate_object then null; end $$;
do $$ begin create role authenticated; exception when duplicate_object then null; end $$;
create table teachers (slug text primary key);
create table classes (id bigint primary key, name text, grade int, letter text);
create table students (id uuid primary key, full_name text, status text, current_class_id bigint, left_reason text);
create table student_exam_certificates (id bigint primary key, student_id uuid, subject text, cert_type text, scope text, level text, result text, valid_from date, valid_to date, file_id uuid, file_key text);
create table academic_years (id text, starts_on date, is_current boolean);
create table pj_journals (id bigint, class_id bigint, subject text, teacher_slug text);
create table pj_students (piima_id bigint, class_id bigint, student_id uuid);
create table pj_lessons (id bigint, journal_id bigint);
create table pj_marks (lesson_id bigint, piima_student_id bigint);
create table cert_groups (id bigint, subject text, title text, teacher_slug text, tutor text, days int[], start_time time, end_time time, place text, room text, centre text, address text, map_url text, starts_on date, ends_on date, exam_date date, note text, active boolean);
create table cert_group_members (group_id bigint, student_id uuid, added_at timestamptz default now());
create table cert_plans (student_id uuid, block1 text, block2 text, native text);
create table cert_tracks (student_id uuid, subject text, status text, exam_date date, teacher_slug text, helped_slug text);
create function is_staff() returns boolean language sql as $$ select current_setting('t.staff', true) = '1' $$;
insert into teachers values ('t-one'), ('t-two');
insert into classes values (1, '10-A', 10, 'A');
insert into students values ('00000000-0000-0000-0000-000000000001', 'Test Bir', 'studying', 1, null), ('00000000-0000-0000-0000-000000000002', 'Test Eki', 'graduated', null, '11A klass, 2025-jılı pitkergen');
insert into student_exam_certificates (id, student_id, subject, cert_type, level, valid_from) values (1, '00000000-0000-0000-0000-000000000001', 'Matematika', 'milliy', 'A', '2026-11-20'), (2, '00000000-0000-0000-0000-000000000002', 'Tarix', 'milliy', 'B', '2025-05-01');
insert into academic_years values ('2026/2027', '2026-09-02', true);
-- two groups of one class: the student has marks only in the journal of t-one
insert into pj_journals values (1, 1, 'Algebra', 't-one'), (2, 1, 'Algebra', 't-two'), (3, 1, 'O''zbek tili (davlat tili)', 't-two');
insert into pj_students values (11, 1, '00000000-0000-0000-0000-000000000001');
insert into pj_lessons values (1, 1), (2, 2), (3, 3);
insert into pj_marks values (1, 11), (2, 99), (3, 11);
insert into cert_groups (id, subject, teacher_slug, active) values (1, 'ma', 't-two', true);
insert into cert_group_members (group_id, student_id) values (1, '00000000-0000-0000-0000-000000000001');
\ir :sql
\ir :sql
create function ok(c boolean, l text) returns void language plpgsql as $$ begin if c then raise notice 'PASS  %', l; else raise exception 'FAIL  %', l; end if; end $$;
create function fails(s text, l text) returns void language plpgsql as $$ begin begin execute s; exception when others then raise notice 'PASS  %', l; return; end; raise exception 'FAIL  % (it was allowed)', l; end $$;
select ok((select count(*) from student_exam_certificates where teacher_slug is not null) = 0, 'the file fills in no names');
select fails('select cert_teacher_hints()', 'only staff get suggestions');
select ok(not has_function_privilege('anon', 'cert_teacher_hints(uuid[])', 'execute'), 'visitors cannot call the suggestions');
select set_config('t.staff', '1', false);
select ok(cert_teacher_hints() -> 'j' = '[["00000000-0000-0000-0000-000000000001", "ma", "t-one"], ["00000000-0000-0000-0000-000000000001", "uz", "t-two"]]', 'suggestion = the journal with the student''s own marks');
select ok(cert_teacher_hints() -> 'g' = '[["00000000-0000-0000-0000-000000000001", "ma", "t-two"]]' and cert_teacher_hints() ->> 'from' = '2026-10-17', 'preparation group and first day');
select ok(jsonb_array_length(cert_teacher_hints(array['00000000-0000-0000-0000-000000000002']::uuid[]) -> 'j') = 0, 'nothing for a graduate');
select ok(position('t-one' in cert_public()::text) = 0 and position('t-one' in (cert_matrix() -> 'c')::text) = 0, 'a suggestion never reaches the website');
update student_exam_certificates set teacher_slug = 't-one' where id = 1;
update student_exam_certificates set teacher_other = 'Test Tutor' where id = 2;
select ok(cert_public() -> 0 ->> 9 = 't-one' and cert_matrix() -> 'c' -> 0 ->> 10 = 't-one', 'a named teacher does');
select ok(position('Tutor' in cert_public()::text || cert_matrix()::text) = 0, 'another person never does');
select fails($$update student_exam_certificates set teacher_slug = 'nobody' where id = 1$$, 'only our teachers');
select fails($$update student_exam_certificates set teacher_other = 'Both Names' where id = 1$$, 'a teacher or another person, not both');
delete from teachers where slug = 't-one';
select ok((select teacher_slug is null from student_exam_certificates where id = 1), 'a deleted teacher leaves the field empty');
