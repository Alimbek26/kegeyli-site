-- 42: school library. Invented people only. Everything is rolled back at the end.
-- a1 admin · l1 librarian (teacher) · c2 another teacher · s1, s2 students in 7-X
begin;
reset role;
grant select on public.notifications to authenticated;   -- the local stand-in has no rules; lets the checks below look at notices
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000042a1', 'a42@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000042b1', 'l42@x', '{"full_name":"Kitapxanashı Mısal"}'),
  ('00000000-0000-0000-0000-0000000042c2', 'c42@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000042d1', 's42a@x', '{"full_name":"Birinshi Oqıwshı"}'),
  ('00000000-0000-0000-0000-0000000042d2', 's42b@x', '{"full_name":"Ekinshi Oqıwshı"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000042a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000042b1', '00000000-0000-0000-0000-0000000042c2');
update public.profiles set role = 'student' where id in ('00000000-0000-0000-0000-0000000042d1', '00000000-0000-0000-0000-0000000042d2');
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2042/2043', '2042-09-02', '2043-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2042/2043', '7-X', 7, 'X');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key) values
  ('Birinshi Oqıwshı', 2040, (select id from public.classes where name = '7-X'), '00000000-0000-0000-0000-0000000042d1', 't42:1'),
  ('Ekinshi Oqıwshı', 2040, (select id from public.classes where name = '7-X'), '00000000-0000-0000-0000-0000000042d2', 't42:2');

-- the admin names the librarian; a teacher cannot name themself
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000042c2', true);
select public.test_fails($$insert into public.library_staff (profile_id) values ('00000000-0000-0000-0000-0000000042c2')$$, 'a teacher cannot make themself the librarian');
select public.test_fails($$insert into public.library_books (title) values ('Jasırın kitap')$$, 'a teacher who is not the librarian cannot add books');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000042a1', true);
select public.test_fails($$insert into public.library_staff (profile_id) values ('00000000-0000-0000-0000-0000000042d1')$$, 'a student cannot be the librarian');
insert into public.library_staff (profile_id) values ('00000000-0000-0000-0000-0000000042b1');

-- the librarian adds books
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000042b1', true);
select public.test_ok(public.lib_is_librarian(), 'the named teacher is the librarian');
insert into public.library_books (title, author, isbn, copies, import_key) values
  ('  Algebra 7  ', 'Mısal Avtor', '978-9943-00-000-1', 1, 'tb:1'), ('Sóz dúrdanaları', 'Basqa Avtor', null, 3, 'tb:2');
select set_config('t.b1', (select id::text from public.library_books where import_key = 'tb:1'), true);
select set_config('t.b2', (select id::text from public.library_books where import_key = 'tb:2'), true);
select public.test_ok((select title = 'Algebra 7' and isbn = '9789943000001' and created_by = '00000000-0000-0000-0000-0000000042b1'
  from public.library_books where import_key = 'tb:1'), 'titles are trimmed, ISBN keeps only digits, the author of the row is saved');
select public.test_ok((select count(*) = 1 from public.lib_readers('birinshi')) and (select cls from public.lib_readers('birinshi')) = '7-X',
  'the librarian finds pupils by name, with their class');

-- give out: the only copy goes to student 1; a second loan of it is refused
select set_config('t.l1', public.lib_issue(current_setting('t.b1')::bigint, (select id from public.students where import_key = 't42:1'))::text, true);
select public.test_ok((select borrower_name = 'Birinshi Oqıwshı' and borrower_class = '7-X' and due_on = public.lib_today() + 14
  from public.library_loans where id = current_setting('t.l1')::bigint), 'a loan keeps the name and class; return date is in 2 weeks by default');
select public.test_ok(exists (select 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000042d1' and kind = 'library_out'), 'the pupil gets a notice');
select public.test_fails($$select public.lib_issue(current_setting('t.b1')::bigint, null, null, 'Qonaq Adam')$$, 'no free copies: the book cannot be given out twice');
select public.test_fails($$select public.lib_issue(current_setting('t.b2')::bigint)$$, 'a loan needs a person');
select public.test_fails($$select public.lib_issue(current_setting('t.b2')::bigint, null, null, 'Qonaq Adam', null, public.lib_today() - 1)$$, 'a return date in the past is refused');
select public.lib_issue(current_setting('t.b2')::bigint, null, '00000000-0000-0000-0000-0000000042c2');

-- students: see books and free copies, only their own loans, cannot write loans
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000042d2', true);
select public.test_ok((select count(*) = 2 from public.library_books where import_key like 'tb:%'), 'a student sees the catalogue');
select public.test_ok((select out_n = 1 from public.lib_avail() where book_id = current_setting('t.b1')::bigint), 'and how many copies are out');
select public.test_ok((select count(*) = 0 from public.library_loans), 'a student does not see other people''s loans');
select public.test_fails($$insert into public.library_loans (book_id, borrower_name, issued_on, due_on) values (current_setting('t.b2')::bigint, 'Men', current_date, current_date)$$, 'loans cannot be written past the functions');
select public.test_fails($$select public.lib_issue(current_setting('t.b2')::bigint, null, null, 'Men')$$, 'a student cannot give out books');
update public.library_books set copies = 99 where id = current_setting('t.b2')::bigint;
select public.test_ok((select copies = 3 from public.library_books where id = current_setting('t.b2')::bigint), 'a student cannot change books');
select public.test_ok((select count(*) = 0 from public.lib_readers('birinshi')), 'a student cannot search the pupil list');

-- student 2 asks for the book that is out; a second request for the same book is refused
select set_config('t.r1', public.lib_request(current_setting('t.b1')::bigint)::text, true);
select public.test_fails($$select public.lib_request(current_setting('t.b1')::bigint)$$, 'one open request per book');
select public.test_ok(exists (select 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000042b1' and kind = 'library_request'), 'the librarian is told about the request');
select public.test_fails($$select public.lib_request_set(current_setting('t.r1')::bigint, 'ready')$$, 'a student cannot mark their own request ready');

-- student 1 sees only their own loan
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000042d1', true);
select public.test_ok((select count(*) = 1 from public.library_loans) and (select id from public.library_loans) = current_setting('t.l1')::bigint, 'a pupil sees their own loan');
select public.test_fails($$select public.lib_return(current_setting('t.l1')::bigint)$$, 'a pupil cannot close their own loan');

-- the book comes back: the waiting student is told it is ready
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000042b1', true);
select public.lib_return(current_setting('t.l1')::bigint);
select public.test_ok((select status = 'returned' and returned_on = public.lib_today() from public.library_loans where id = current_setting('t.l1')::bigint), 'the loan is closed');
select public.test_ok((select status = 'ready' from public.library_requests where id = current_setting('t.r1')::bigint)
  and exists (select 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000042d2' and kind = 'library_ready'), 'the first person waiting is told the book is ready');
select public.test_fails($$select public.lib_return(current_setting('t.l1')::bigint)$$, 'a closed loan cannot be closed twice');
-- giving it to the waiting student closes their request
-- (given from the request: by portal account, saved with the pupil's school record)
select set_config('t.l2', public.lib_issue(current_setting('t.b1')::bigint, null, '00000000-0000-0000-0000-0000000042d2')::text, true);
select public.test_ok((select status = 'done' from public.library_requests where id = current_setting('t.r1')::bigint), 'giving the book out fulfils the request');
select public.test_ok((select student_id = (select id from public.students where import_key = 't42:2') and profile_id is null and borrower_class = '7-X'
  from public.library_loans where id = current_setting('t.l2')::bigint), 'a pupil chosen by account is saved with their school record and class');

-- extend, mark lost (one copy fewer), undo
select public.lib_extend(current_setting('t.l2')::bigint, public.lib_today() + 30);
select public.test_ok((select due_on = public.lib_today() + 30 from public.library_loans where id = current_setting('t.l2')::bigint), 'a loan can be extended');
select public.lib_return(current_setting('t.l2')::bigint, true);
select public.test_ok((select copies = 0 from public.library_books where id = current_setting('t.b1')::bigint), 'a lost copy is taken off the shelf');
select public.lib_reopen(current_setting('t.l2')::bigint);
select public.test_ok((select copies = 1 from public.library_books where id = current_setting('t.b1')::bigint)
  and (select status = 'out' from public.library_loans where id = current_setting('t.l2')::bigint), 'undo puts the copy and the loan back');
select public.test_fails($$delete from public.library_books where id = current_setting('t.b1')::bigint$$, 'a book with loan history cannot be deleted (archive it)');

-- late books: one reminder, not again the next run
reset role;
update public.library_loans set issued_on = public.lib_today() - 20, due_on = public.lib_today() - 2 where id = current_setting('t.l2')::bigint;
select public.test_ok(public.lib_remind_late() = 1 and public.lib_remind_late() = 0, 'a late book gets one reminder, not one every run');
select public.test_ok(exists (select 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000042d2' and kind = 'library_late'), 'the late reader is told');

-- archived books leave the catalogue
update public.library_books set archived = true where id = current_setting('t.b2')::bigint;
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000042d1', true);
select public.test_ok((select count(*) = 1 from public.library_books where import_key like 'tb:%'), 'archived books are hidden from members');

-- website visitors: titles and free copies, never names
set role anon;
select public.test_ok(jsonb_array_length(public.lib_public_list()) >= 1 and public.lib_public_list()::text not like '%Oqıwshı%', 'the website list has books and no reader names');
select public.test_fails($$select * from public.library_loans$$, 'visitors cannot read loans');
select public.test_fails($$select * from public.library_books$$, 'visitors cannot read the table directly');
reset role;
rollback;
