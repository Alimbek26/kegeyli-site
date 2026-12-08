-- 44: library import (update + undo). Invented people only. Everything is rolled back at the end.
-- a1 admin · s1 student
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000043a1', 'a43@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000043d1', 's43@x', '{"full_name":"Oqıwshı Mısal"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000043a1';
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000000043d1';
insert into public.library_books (title, author, copies, shelf, import_key) values ('Eski kitap', 'Avtor A', 2, 'A-1', 't43:old');
select set_config('t.old', (select id::text from public.library_books where import_key = 't43:old'), true);
insert into public.library_loans (book_id, borrower_name, issued_on, due_on) values (current_setting('t.old')::bigint, 'Qonaq', current_date, current_date + 7);

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043d1', true);
select public.test_fails($$select public.lib_import('[{"title":"X"}]')$$, 'a student cannot import');
select public.test_ok((select count(*) = 0 from public.library_imports), 'a student cannot see import history');

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000043a1', true);
select public.test_fails(format($$select public.lib_import('[{"id":%s,"copies":0}]')$$, current_setting('t.old')), 'copies cannot go below the books given out');
select set_config('t.imp', (public.lib_import(format('[{"title":"Jańa 1","copies":3,"import_key":"t43:n1"},{"title":"Jańa 2","import_key":"t43:n2"},{"title":"Jańa 1 qayta","import_key":"t43:n1"},{"id":%s,"copies":5,"shelf":"B-7"}]', current_setting('t.old'))::jsonb, 'kitaplar.xlsx') ->> 'id'), true);
select public.test_ok((select added = 2 and updated = 1 and source = 'kitaplar.xlsx' from public.library_imports where id = current_setting('t.imp')::bigint), 'import adds 2, updates 1, skips the repeated key');
select public.test_ok((select copies = 5 and shelf = 'B-7' and author = 'Avtor A' from public.library_books where id = current_setting('t.old')::bigint), 'an update changes only the given fields');
select public.test_ok((select copies = 1 and lang = 'uz' and import_batch = current_setting('t.imp')::bigint from public.library_books where import_key = 't43:n2'), 'new books get default copies and language, and remember the import');
-- a new book from this import is given out before the undo: it must stay
select public.lib_issue((select id from public.library_books where import_key = 't43:n1'), null, null, 'Qonaq Adam');
select set_config('t.res', public.lib_import_undo(current_setting('t.imp')::bigint)::text, true);
select public.test_ok(current_setting('t.res')::jsonb = '{"deleted":1,"kept":1,"restored":1}'::jsonb, 'undo deletes the unused new book, keeps the lent one, restores the updated one');
select public.test_ok((select copies = 2 and shelf = 'A-1' from public.library_books where id = current_setting('t.old')::bigint), 'the updated book is back as it was');
select public.test_fails(format('select public.lib_import_undo(%s)', current_setting('t.imp')), 'an import cannot be undone twice');
reset role;
rollback;
