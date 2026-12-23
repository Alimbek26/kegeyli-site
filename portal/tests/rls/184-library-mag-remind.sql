-- 184: reminders for late magazines. Invented people only. Everything is rolled back at the end.
begin;
reset role;
delete from public.library_mag_copies; delete from public.library_staff;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000184b1', 'l184@x', '{"full_name":"Kitapxanashı Mısal"}'),
  ('00000000-0000-0000-0000-0000000184d1', 's184@x', '{"full_name":"Birinshi Oqıwshı"}');
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000000184b1';
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000184d1';
insert into public.library_staff (profile_id) values ('00000000-0000-0000-0000-0000000184b1');
insert into public.students (full_name, admission_year, profile_id, import_key) values ('Birinshi Oqıwshı', 2041, '00000000-0000-0000-0000-0000000184d1', 't184:1');
insert into public.library_mag_batches (issue_no, printed_on, n) values (4, public.lib_today(), 5);
-- 1 due tomorrow (pupil) · 2 late (pupil) · 3 late, a typed name without an account · 4 in a classroom · 5 late but already back
insert into public.library_mag_copies (issue_no, copy_no, batch_id, status, student_id, holder_name, due_on, since)
select 4, v.n, (select max(id) from public.library_mag_batches), v.st, case when v.p then (select id from public.students where import_key = 't184:1') end, v.nm, public.lib_today() + v.d, public.lib_today() - 9
from (values (1, 'loan', true, 'Birinshi Oqıwshı', 1), (2, 'loan', true, 'Birinshi Oqıwshı', -2), (3, 'loan', false, 'Atı Jazılǵan', -1), (4, 'class', false, '9-A', null), (5, 'shelf', false, null, null)) v(n, st, p, nm, d);
create or replace function public.t_n(p_kind text) returns int language sql set search_path = '' as $$ select count(*)::int from public.notifications where kind = p_kind $$;

select public.lib_mag_remind();
select public.test_ok(public.t_n('library_mag_soon') = 1 and exists (select 1 from public.notifications where kind = 'library_mag_soon' and title like '%J4-01' and user_id = '00000000-0000-0000-0000-0000000184d1'), 'one day before: the reader is told once');
select public.test_ok(public.t_n('library_mag_late') = 1 and exists (select 1 from public.notifications where kind = 'library_mag_late' and title like '%J4-02'), 'late: only the reader with an account is told');
select public.test_ok(public.t_n('library_mag_list') = case when extract(isodow from public.lib_today()) < 7 then 1 else 0 end, 'the librarian gets one list, not on Sunday');
select public.test_ok(not exists (select 1 from public.notifications where kind like 'library_mag%' and title || body like '%Oqıwshı%'), 'no names in the notices');
select public.test_ok(public.lib_mag_remind() = 0, 'a second run on the same day sends nothing');
update public.library_mag_copies set reminded_on = public.lib_today() - 2, due_on = public.lib_today() - 5 where copy_no = 2 and issue_no = 4;
select public.test_ok(public.lib_mag_remind() = 0, 'two days after a reminder: nothing yet');
update public.library_mag_copies set reminded_on = public.lib_today() - 3 where copy_no = 2 and issue_no = 4;
select public.test_ok(public.lib_mag_remind() = 1, 'three days after: reminded again');
update public.library_mag_copies set reminded_on = public.lib_today() - 1, due_on = public.lib_today() - 1 where copy_no = 2 and issue_no = 4;
select public.test_ok(public.lib_mag_remind() = 1, 'a new return date starts the reminders again');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000184b1', true);
select public.test_fails($$select public.lib_mag_remind()$$, 'nobody can start the reminders from a page');
reset role;
drop function public.t_n(text);
rollback;
