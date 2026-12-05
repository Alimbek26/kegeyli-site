-- Security tests for 06-records-core.sql. Each check prints PASS or stops with FAIL.
-- People: a1 admin · c1 head of 5-A · c2 head of 5-B · d1 student in 5-A · d2 student in 5-B
--         e1 pending sign-up · f1 blocked account
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin
  if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if;
end $$;
grant execute on function public.test_ok(boolean, text) to authenticated, anon;

-- ---------- setup (as the database owner, like the SQL Editor) ----------
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000000a1', 'admin@x', '{"full_name":"Admin Alimbek"}'),
  ('00000000-0000-0000-0000-0000000000c1', 'c1@x', '{"full_name":"Muǵallimov Bekbol","phone":"+998 90 111 11 11"}'),
  ('00000000-0000-0000-0000-0000000000c2', 'c2@x', '{"full_name":"Oqıtıwshıeva Gúlzar"}'),
  ('00000000-0000-0000-0000-0000000000d1', 'd1@x', '{"full_name":"Testova Aygúl","phone":"+998 91 222 22 22"}'),
  ('00000000-0000-0000-0000-0000000000d2', 'd2@x', '{"full_name":"Úlgieva Nargúl"}'),
  ('00000000-0000-0000-0000-0000000000e1', 'e1@x', '{"full_name":"Pending Person"}'),
  ('00000000-0000-0000-0000-0000000000f1', 'f1@x', '{"full_name":"Blocked Person"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000000a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000000c1', '00000000-0000-0000-0000-0000000000c2');
update public.profiles set role = 'student', class_name = '5-A' where id = '00000000-0000-0000-0000-0000000000d1';
update public.profiles set role = 'student', class_name = '5-B' where id = '00000000-0000-0000-0000-0000000000d2';
update public.profiles set role = 'blocked' where id = '00000000-0000-0000-0000-0000000000f1';

insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2026/2027', '2026-09-02', '2027-05-25', true);
insert into public.classes (year_id, name, grade, letter) values
  ('2026/2027', '5-A', 5, 'A'), ('2026/2027', '5-B', 5, 'B'), ('2026/2027', '11-A', 11, 'A');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key) values
  ('Testova Aygúl', 2026, (select id from public.classes where name = '5-A'), '00000000-0000-0000-0000-0000000000d1', 't:1'),
  ('Sınaqov Erjan',  2026, (select id from public.classes where name = '5-A'), null, 't:2'),
  ('Úlgieva Nargúl',  2026, (select id from public.classes where name = '5-B'), '00000000-0000-0000-0000-0000000000d2', 't:3'),
  ('Mısalova Biybiraysa', 2025, (select id from public.classes where name = '11-A'), null, 't:4');
insert into public.enrollments (student_id, class_id, reason) select id, current_class_id, 'imported' from public.students;
insert into public.student_private (student_id, birth_date, phone)
  select id, '2015-03-01', '+998 93 333 33 33' from public.students;
insert into public.teacher_classes (profile_id, class_id, role) values
  ('00000000-0000-0000-0000-0000000000c1', (select id from public.classes where name = '5-A'), 'head'),
  ('00000000-0000-0000-0000-0000000000c2', (select id from public.classes where name = '5-B'), 'head');

select public.test_ok((select count(*) = 4 from public.students where student_code ~ '^KQM-20(25|26)-\d{4}$'), 'student IDs are generated automatically (KQM-YYYY-NNNN)');
select public.test_ok((select count(distinct student_code) = 4 from public.students), 'student IDs are unique');
select public.test_ok(public.norm_name('Allamuratov') = public.norm_name('allamuratov')
  and public.norm_name('Qutlımuratova') = public.norm_name('Kutlimuratova')
  and public.norm_name('Алламуратов') = 'allamuratov' and public.norm_name('Toxtarbayev') = public.norm_name('Toxtarbaev')
  and public.norm_name('Ǵárezsiz Ńókis') = 'garezsiz nokis'
  and public.norm_name('Ma’mur O‘g‘li') = 'mamur ogli'
  and public.norm_name('Qaldibayeva ÁNSULU' collate "C") = 'kaldibaeva ansulu' and public.norm_name('АЛЛАМУРАТОВ' collate "C") = 'allamuratov'
  and public.norm_name('Ánsulu') = 'ansulu', 'name search ignores case, Karakalpak letters, Cyrillic and spelling variants');

-- ---------- pending and blocked accounts see nothing ----------
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000e1', false);
select public.test_ok((select count(*) = 0 from public.students), 'pending: sees no students');
select public.test_ok((select count(*) = 0 from public.student_private), 'pending: sees no private details');
select public.test_ok((select count(*) = 0 from public.classes), 'pending: sees no classes');
select public.test_ok((select count(*) = 0 from public.enrollments), 'pending: sees no class history');
select public.test_ok((select count(*) = 1 from public.profiles), 'pending: sees only own profile');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000f1', false);
select public.test_ok((select count(*) = 0 from public.students) and (select count(*) = 0 from public.classes), 'blocked: sees nothing');
do $$ begin
  insert into public.students (full_name) values ('Hacker Test');
  perform public.test_ok(false, 'blocked: cannot add a student');
exception when insufficient_privilege then perform public.test_ok(true, 'blocked: cannot add a student'); end $$;

-- ---------- not logged in (anon) ----------
reset role; set role anon;
select set_config('request.jwt.claim.sub', '', false);
do $$ begin
  perform count(*) from public.students;
  perform public.test_ok(false, 'anonymous visitor: cannot read students');
exception when insufficient_privilege then perform public.test_ok(true, 'anonymous visitor: cannot read students'); end $$;
do $$ begin
  perform count(*) from public.people();
  perform public.test_ok(false, 'anonymous visitor: cannot read people');
exception when insufficient_privilege then perform public.test_ok(true, 'anonymous visitor: cannot read people'); end $$;
reset role; set role authenticated;

-- ---------- student d1 ----------
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
select public.test_ok((select count(*) = 1 and min(full_name) = 'Testova Aygúl' from public.students), 'student: sees only own record');
select public.test_ok((select count(*) = 1 from public.student_private), 'student: reads own private details');
select public.test_ok((select count(*) = 1 from public.enrollments), 'student: reads only own class history');
select public.test_ok((select count(*) = 0 from public.audit_log), 'student: cannot read the audit log');
select public.test_ok((select count(*) = 1 from public.people()), 'student: people() shows only themself');
select public.test_ok(public.my_student_id() is not null, 'student: my_student_id() finds the linked record');
update public.student_private set phone = '000' ;
select public.test_ok((select phone <> '000' from public.student_private), 'student: cannot change own private details');
update public.students set full_name = 'Changed By Student';
select public.test_ok((select full_name = 'Testova Aygúl' from public.students), 'student: cannot rename own record');
do $$ begin
  perform public.move_students(array(select id from public.students), (select id from public.classes limit 1));
  perform public.test_ok(false, 'student: cannot move students');
exception when others then perform public.test_ok(sqlerrm like '%administrator%', 'student: cannot move students'); end $$;
do $$ begin
  insert into public.academic_years (id, starts_on, ends_on) values ('2030/2031', '2030-09-02', '2031-05-25');
  perform public.test_ok(false, 'student: cannot add an academic year');
exception when insufficient_privilege then perform public.test_ok(true, 'student: cannot add an academic year'); end $$;

-- ---------- head teacher c1 (5-A) ----------
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c1', false);
select public.test_ok((select count(*) = 4 from public.students), 'teacher: sees basic list of all students (decision D5)');
select public.test_ok((select count(*) = 2 from public.student_private), 'teacher: reads private details of own class only');
select public.test_ok((select bool_and(public.student_class(student_id) = (select id from public.classes where name = '5-A'))
  from public.student_private), 'teacher: the private rows are all from 5-A');
select public.test_ok((select count(*) = 1 from public.profiles), 'teacher: profiles table shows only own profile (D6)');
select public.test_ok((select count(*) >= 6 from public.people()), 'teacher: people() lists everyone…');
select public.test_ok(pg_get_function_result('public.people()'::regprocedure) not like '%phone%',
  '…without phone numbers');
update public.student_private set phone = '+998 99 999 99 99' where student_id in (select id from public.students where full_name = 'Sınaqov Erjan');
reset role;
select public.test_ok((select phone = '+998 99 999 99 99' from public.student_private p join public.students s on s.id = p.student_id
  where s.full_name = 'Sınaqov Erjan'), 'teacher: edits private details of own class');
set role authenticated;
update public.student_private set phone = 'X' where student_id in (select id from public.students where full_name = 'Úlgieva Nargúl');
reset role;
select public.test_ok((select phone <> 'X' from public.student_private p join public.students s on s.id = p.student_id
  where s.full_name = 'Úlgieva Nargúl'), 'teacher: cannot edit another class''s private details');
set role authenticated;
update public.students set full_name = 'Sınaqov Erjanbek' where full_name = 'Sınaqov Erjan';
select public.test_ok(exists (select 1 from public.students where full_name = 'Sınaqov Erjanbek'), 'teacher: can correct a name in own class');
update public.students set full_name = 'Renamed' where full_name = 'Úlgieva Nargúl';
select public.test_ok(not exists (select 1 from public.students where full_name = 'Renamed'), 'teacher: cannot rename a student in another class');
do $$ begin
  update public.students set status = 'expelled' where full_name = 'Sınaqov Erjanbek';
  perform public.test_ok(false, 'teacher: cannot change a student''s status');
exception when others then perform public.test_ok(sqlerrm like '%administrator%', 'teacher: cannot change a student''s status'); end $$;
do $$ begin
  insert into public.students (full_name) values ('New By Teacher');
  perform public.test_ok(false, 'teacher: cannot add students');
exception when insufficient_privilege then perform public.test_ok(true, 'teacher: cannot add students'); end $$;
delete from public.students;
reset role;
select public.test_ok((select count(*) = 4 from public.students), 'teacher: cannot delete students');
set role authenticated;
select public.test_ok((select count(*) = 0 from public.audit_log), 'teacher: cannot read the audit log');
do $$ begin
  insert into public.audit_log (table_name, action) values ('students', 'delete');
  perform public.test_ok(false, 'teacher: cannot write into the audit log');
exception when insufficient_privilege then perform public.test_ok(true, 'teacher: cannot write into the audit log'); end $$;
do $$ begin
  insert into public.applications (student_id, university) values ('00000000-0000-0000-0000-0000000000d1', 'X');
  perform public.test_ok(false, 'teacher: cannot add applications any more (D6)');
exception when insufficient_privilege then perform public.test_ok(true, 'teacher: cannot add applications any more (D6)'); end $$;
do $$ begin
  perform public.set_class_head((select id from public.classes where name = '5-B'), '00000000-0000-0000-0000-0000000000c1');
  perform public.test_ok(false, 'teacher: cannot make themself head of another class');
exception when others then perform public.test_ok(sqlerrm like '%administrator%', 'teacher: cannot make themself head of another class'); end $$;

-- ---------- admin ----------
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
select public.test_ok((select count(*) = 4 from public.student_private), 'admin: reads all private details');
select public.test_ok((select count(*) = 7 from public.profiles), 'admin: reads all profiles (with phones)');
select public.test_ok((select count(*) > 0 from public.audit_log where table_name = 'student_private' and action = 'update'
  and actor = '00000000-0000-0000-0000-0000000000c1' and changed ? 'phone'), 'audit log: records who changed a phone number');
select public.test_ok((select count(*) > 0 from public.audit_log where table_name = 'students' and changed ? 'full_name'
  and actor_name = 'Muǵallimov Bekbol'), 'audit log: records name corrections with the teacher''s name');
do $$ begin
  update public.students set student_code = 'KQM-1999-0001' where full_name = 'Úlgieva Nargúl';
  perform public.test_ok(false, 'admin: student ID can never change');
exception when others then perform public.test_ok(sqlerrm like '%cannot be changed%', 'admin: student ID can never change'); end $$;

select public.test_ok((select (r->'added'->0->>'code') ~ '^KQM-2026-\d{4}$' and jsonb_array_length(r->'skipped') = 1
    and jsonb_array_length(r->'errors') = 1
  from (select public.admit_students('[
    {"full_name":"Jańaeva Dana","class_name":"5-b","admission_year":"2026","phone":"+998 90 000"},
    {"full_name":"úlgieva  nargúl","class_name":"5-B"},
    {"full_name":"Somebody","class_name":"9-Z"}]'::jsonb) r) x),
  'admin: CSV admission adds new, skips duplicates, reports unknown classes');
select public.test_ok((select p.phone = '+998 90 000' from public.students s join public.student_private p on p.student_id = s.id
  where s.full_name = 'Jańaeva Dana'), 'admin: admission stores personal fields in the private table');

select public.test_ok(public.move_students(array(select id from public.students where full_name = 'Jańaeva Dana'),
  (select id from public.classes where name = '5-A')) = 1, 'admin: moves a student to another class');
select public.test_ok((select count(*) = 2 from public.enrollments e join public.students s on s.id = e.student_id
  where s.full_name = 'Jańaeva Dana'), 'admin: the old class stays in the history');

-- New-year preview changes nothing
select public.test_ok((select (public.new_academic_year('2027/2028', '2027-09-02', '2028-05-25', false) ->> 'graduates')::int = 1),
  'new year preview: counts 1 graduate');
select public.test_ok((select count(*) = 1 from public.academic_years), 'new year preview: nothing changed');
do $$ begin
  perform public.new_academic_year('2029/2030', '2029-09-02', '2030-05-25', true);
  perform public.test_ok(false, 'new year: refuses to skip a year');
exception when others then perform public.test_ok(sqlerrm like '%must be the one after%', 'new year: refuses to skip a year'); end $$;
select public.new_academic_year('2027/2028', '2027-09-02', '2028-05-25', true);
select public.test_ok((select id = '2027/2028' from public.academic_years where is_current), 'new year: 2027/2028 is now current');
select public.test_ok((select c.name = '6-A' from public.students s join public.classes c on c.id = s.current_class_id
  where s.full_name = 'Sınaqov Erjanbek'), 'new year: 5-A students are now in 6-A');
select public.test_ok((select status = 'graduated' and left_on = '2027-05-25' from public.students where full_name = 'Mısalova Biybiraysa'),
  'new year: 11th grader is graduated');
select public.test_ok((select count(*) = 2 from public.classes where year_id = '2027/2028' and grade = 5),
  'new year: empty 5-A and 5-B are created');
select public.test_ok((select count(*) = 3 from public.classes where year_id = '2026/2027'), 'new year: old classes are kept');
select public.test_ok((select count(*) = 4 + 1 from public.students), 'new year: no student deleted');
do $$ begin
  perform public.new_academic_year('2027/2028', '2027-09-02', '2028-05-25', true);
  perform public.test_ok(false, 'new year: cannot run twice');
exception when others then perform public.test_ok(sqlerrm like '%must be the one after%' or sqlerrm like '%already exists%', 'new year: cannot run twice'); end $$;
-- Class teacher of last year no longer heads the new 6-A: private details are closed to them until re-assigned
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c1', false);
select public.test_ok((select count(*) = 0 from public.student_private), 'new year: last year''s class teacher loses access until re-assigned');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
select public.set_class_head((select id from public.classes where name = '6-A' and year_id = '2027/2028'), '00000000-0000-0000-0000-0000000000c1');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c1', false);
select public.test_ok((select count(*) = 3 from public.student_private), 'new year: re-assigned class teacher sees the class again');

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
select public.test_ok(public.set_students_status(array(select id from public.students where full_name = 'Úlgieva Nargúl'), 'transferred', '2027-10-01', 'Test reason') = 1,
  'admin: marks a student transferred');
select public.test_ok((select to_date = '2027-10-01' and end_reason = 'transferred' from public.enrollments e join public.students s on s.id = e.student_id
  where s.full_name = 'Úlgieva Nargúl' and e.to_date is not null order by e.id desc limit 1), 'admin: transfer closes the class history');
do $$ begin
  perform public.link_student_account((select id from public.students where full_name = 'Sınaqov Erjanbek'), '00000000-0000-0000-0000-0000000000c2');
  perform public.test_ok(false, 'admin: cannot link a teacher account to a student');
exception when others then perform public.test_ok(sqlerrm like '%not an approved student%', 'admin: cannot link a teacher account to a student'); end $$;

-- ---------- SQL Editor (database owner, no logged-in user) ----------
reset role;
select set_config('request.jwt.claim.sub', '', false);
update public.students set admission_year = 2025 where full_name = 'Sınaqov Erjanbek';
select public.test_ok((select admission_year = 2025 from public.students where full_name = 'Sınaqov Erjanbek'),
  'SQL Editor: the counselor can still fix records directly');
select public.test_ok((select actor_name = 'SQL Editor' from public.audit_log where table_name = 'students' and changed ? 'admission_year'
  order by id desc limit 1), 'SQL Editor: such changes are logged as "SQL Editor"');
drop function public.test_ok(boolean, text);
