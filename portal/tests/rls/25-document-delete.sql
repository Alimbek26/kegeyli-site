-- Tests for 25-document-delete.sql (after 22/24; reuses their people and reports). Prints PASS or stops with FAIL.
reset role;
-- Supabase keeps pgcrypto in the "extensions" schema; locally it may be in public, so add the same names there
create schema if not exists extensions;
create extension if not exists pgcrypto;
do $$ begin
  if to_regprocedure('extensions.crypt(text,text)') is null then
    create function extensions.crypt(text, text) returns text language sql as 'select public.crypt($1, $2)';
    create function extensions.gen_salt(text) returns text language sql as 'select public.gen_salt($1)';
  end if;
end $$;
grant usage on schema extensions to authenticated, anon;
alter table auth.users add column if not exists encrypted_password text;
update public.profiles set role = 'admin' where id = '20000000-0000-0000-0000-0000000000f1';   -- P becomes an administrator
update auth.users set encrypted_password = extensions.crypt('Admin-pass-1', extensions.gen_salt('bf')) where id = '20000000-0000-0000-0000-0000000000f1';
update auth.users set encrypted_password = extensions.crypt('Teacher-pass', extensions.gen_salt('bf')) where id = '20000000-0000-0000-0000-0000000000e1';
-- an accepted standalone document of teacher T
insert into public.staff_reports (title, author_id, reviewer_id, status, author_signed_at, reviewed_at, report_no, check_code)
values ('Qabıl etilgen hújjet', '20000000-0000-0000-0000-0000000000e1', '20000000-0000-0000-0000-0000000000d0', 'approved', now(), now(), 'KQM-T-2026-9001', 'ZXCV23')
on conflict (report_no) do nothing;
set role authenticated;
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000e1', false);
select public.test_fails($$select public.document_delete('KQM-T-2026-9001', 'Teacher-pass', 'tekseriw ushın')$$, 'a teacher cannot delete an accepted document');
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000d0', false);
select public.test_fails($$select public.document_delete('KQM-T-2026-9001', 'x', 'tekseriw ushın')$$, 'the director (not an admin) cannot delete it');
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000f1', false);
select public.test_fails($$select public.document_delete('KQM-T-2026-9001', 'wrong-pass', 'tekseriw ushın')$$, 'an admin with a wrong password cannot delete it');
select public.test_fails($$select public.document_delete('KQM-T-2026-9001', 'Admin-pass-1', 'abc')$$, 'a reason is required');
select public.test_ok(public.document_delete('KQM-T-2026-9001', 'Admin-pass-1', 'Qátelik penen jaratılǵan') = 'KQM-T-2026-9001', 'an admin with the right password deletes it');
select public.test_ok((select count(*) = 1 from public.deleted_documents where report_no = 'KQM-T-2026-9001'), 'admins see the record of the deleted document');
set role anon;
select public.test_ok((public.verify_withdrawn('KQM-T-2026-9001', 'ZXCV23') ->> 'result') = 'withdrawn', 'the public QR check says withdrawn');
select public.test_ok((public.verify_withdrawn('KQM-T-2026-9001', 'ZXCV23') ->> 'reason') is null, 'the public check never shows the reason');
select public.test_ok((public.verify_withdrawn('KQM-T-2026-9001', 'AAAAAA') ->> 'result') = 'bad_code', 'with a wrong code it says the code does not match');
select public.test_ok((public.verify_staff_report('KQM-T-2026-9001', 'ZXCV23') ->> 'result') = 'not_found', 'the document itself is gone');
set role authenticated;
select set_config('request.jwt.claim.sub', '20000000-0000-0000-0000-0000000000e1', false);
select public.test_ok((select count(*) = 0 from public.deleted_documents), 'teachers cannot read the deletion records');
reset role;
