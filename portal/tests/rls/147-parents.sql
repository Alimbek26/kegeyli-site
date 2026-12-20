-- 147: parent accounts. Invented people only. Everything is rolled back at the end.
-- a1 admin · c1 class teacher of 7-P · c2 teacher without a class · s1, s2 pupils (s1 has an account) · p1, p2 parents-to-be
-- Needs 06, 82, 86 and a stand-in reg_notify_admins (run.sh makes them on its own copy).
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-000000147a01', 'a147@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-000000147c01', 'c147@x', '{"full_name":"Klass Basshısı"}'),
  ('00000000-0000-0000-0000-000000147c02', 'd147@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-000000147d01', 's147@x', '{"full_name":"Sınaq Oqıwshı"}'),
  ('00000000-0000-0000-0000-000000147e01', 'p147@x', '{"full_name":"Sınaq Ata"}'),
  ('00000000-0000-0000-0000-000000147e02', 'q147@x', '{"full_name":"Basqa Ata"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-000000147a01';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-000000147c01', '00000000-0000-0000-0000-000000147c02');
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-000000147d01';
update public.profiles set role = 'pending' where id in ('00000000-0000-0000-0000-000000147e01', '00000000-0000-0000-0000-000000147e02');
update public.academic_years set is_current = false;
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2147/2148', '2147-09-02', '2148-05-25', true);
insert into public.classes (year_id, name, grade, letter) values ('2147/2148', '7-P', 7, 'P'), ('2147/2148', '8-P', 8, 'P');
insert into public.teacher_classes (profile_id, class_id, role) values ('00000000-0000-0000-0000-000000147c01', (select id from public.classes where name = '7-P'), 'head');
insert into public.students (id, full_name, current_class_id, profile_id) values
  ('00000000-0000-0000-0000-000000147b01', 'Sınaqov Bir', (select id from public.classes where name = '7-P'), '00000000-0000-0000-0000-000000147d01'),
  ('00000000-0000-0000-0000-000000147b02', 'Sınaqov Eki', (select id from public.classes where name = '8-P'), null);
-- journal copy: one lesson each, a grade for both pupils
insert into public.pj_journals (id, class_id, class_name, subject) values
  (914701, (select id from public.classes where name = '7-P'), '7-P', 'Matematika'), (914702, (select id from public.classes where name = '8-P'), '8-P', 'Fizika');
insert into public.pj_lessons (id, journal_id, date, max_score, homework) values (914711, 914701, current_date - 1, 10, '§12, 3-shınıǵıw'), (914712, 914702, current_date - 1, 10, '§5');
insert into public.pj_students (piima_id, class_id, full_name, student_id) values
  (914721, (select id from public.classes where name = '7-P'), 'Sınaqov Bir', '00000000-0000-0000-0000-000000147b01'),
  (914722, (select id from public.classes where name = '8-P'), 'Sınaqov Eki', '00000000-0000-0000-0000-000000147b02');
insert into public.pj_marks (lesson_id, piima_student_id, grade) values (914711, 914721, '9'), (914712, 914722, '4');

-- switched off: nothing works
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147a01', true);
select public.test_fails($$select public.parent_code_make('00000000-0000-0000-0000-000000147b01')$$, 'parents: off = no codes, even for an admin');
reset role;
update public.parent_settings set "on" = true;

-- codes: only the class teacher of the pupil or an admin
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147c02', true);
select public.test_fails($$select public.parent_code_make('00000000-0000-0000-0000-000000147b01')$$, 'parents: a teacher without the class cannot make a code');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147d01', true);
select public.test_fails($$select public.parent_code_make('00000000-0000-0000-0000-000000147b01')$$, 'parents: a pupil cannot make a code');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147c01', true);
select set_config('t.c1', public.parent_code_make('00000000-0000-0000-0000-000000147b01'), true);
select public.test_ok(current_setting('t.c1') ~ '^[A-Z2-9]{5}-[A-Z2-9]{5}$', 'parents: the class teacher gets a code XXXXX-XXXXX');
select public.test_fails($$select public.parent_code_make('00000000-0000-0000-0000-000000147b02')$$, 'parents: the class teacher cannot make a code for another class');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147a01', true);
select set_config('t.c2', public.parent_code_make('00000000-0000-0000-0000-000000147b02'), true);
select public.test_ok(length(current_setting('t.c2')) = 11, 'parents: an admin makes a code for any pupil');

-- tables are closed
select public.test_fails($$select * from public.parent_codes$$, 'parents: codes table is closed');
select public.test_fails($$select * from public.parent_links$$, 'parents: links table is closed');

-- joining
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147d01', true);
select public.test_fails(format($$select public.parent_join(%L)$$, current_setting('t.c1')), 'parents: a pupil account cannot use a code');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147e01', true);
select public.test_ok(public.parent_join('AAAAA-BBBBB') is null, 'parents: a wrong code links nothing');
select public.parent_join('AAAAA-BBBB' || n) from generate_series(1, 9) n;
select public.test_fails(format($$select public.parent_join(%L)$$, current_setting('t.c1')), 'parents: after 10 wrong codes even the right one waits an hour');
reset role;
delete from public.parent_code_tries;
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147e01', true);
select public.test_ok(public.parent_join(lower(current_setting('t.c1'))) = '00000000-0000-0000-0000-000000147b01', 'parents: the right code links the child (small letters and dash are fine)');
select public.test_ok((select role from public.profiles where id = auth.uid()) = 'parent', 'parents: the account becomes a parent account');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147e02', true);
select public.test_ok(public.parent_join(current_setting('t.c1')) is null, 'parents: a code works only once');

-- reading: own child only
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147e01', true);
select public.test_ok((select count(*) from public.parent_children()) = 1, 'parents: one child listed');
select public.test_ok((select grade from public.parent_grades('00000000-0000-0000-0000-000000147b01')) = '9', 'parents: sees the child''s grade');
select public.test_ok((select count(*) from public.parent_homework('00000000-0000-0000-0000-000000147b01')) = 1, 'parents: sees the child''s homework');
select public.test_fails($$select * from public.parent_grades('00000000-0000-0000-0000-000000147b02')$$, 'parents: cannot read another pupil''s grades');
select public.test_fails($$select * from public.parent_homework('00000000-0000-0000-0000-000000147b02')$$, 'parents: cannot read another class''s homework');
select public.test_ok((select count(*) from public.students) = 0, 'parents: the students table shows nothing');
select public.test_ok((select count(*) from public.pj_marks) = 0, 'parents: journal marks table shows nothing directly');
select public.test_fails($$select * from public.parent_links_list(null)$$, 'parents: a parent cannot list links');
select public.test_fails($$select public.parent_code_make('00000000-0000-0000-0000-000000147b01')$$, 'parents: a parent cannot make codes');

-- admin: list and remove
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147a01', true);
select public.test_ok((select count(*) from public.parent_links_list(null)) = 1, 'parents: the admin sees the link');
select public.parent_unlink('00000000-0000-0000-0000-000000147e01', '00000000-0000-0000-0000-000000147b01');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147e01', true);
select public.test_ok((select count(*) from public.parent_children()) = 0, 'parents: after removing, the child is gone at once');
reset role;
select public.test_ok((select role from public.profiles where id = '00000000-0000-0000-0000-000000147e01') = 'pending', 'parents: a parent without children goes back to pending');

-- switched off again: a linked parent reads nothing
insert into public.parent_links (parent_id, student_id) values ('00000000-0000-0000-0000-000000147e01', '00000000-0000-0000-0000-000000147b01');
update public.profiles set role = 'parent' where id = '00000000-0000-0000-0000-000000147e01';
update public.parent_settings set "on" = false;
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-000000147e01', true);
select public.test_ok((select count(*) from public.parent_children()) = 0, 'parents: switch off = parents see nothing');
reset role;
rollback;
