-- 205: certificates sent in by students. Invented people only; rolled back. a1 admin, b1 teacher, d1 d2 pupils, d3 a pupil account without a record, d4 a pupil who left.
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-0000000190' || x)::uuid, x || '190@x', jsonb_build_object('full_name', x) from unnest(array['a1','b1','d1','d2','d3','d4']) x;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000190a1';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000000190b1';
update public.profiles set role = 'student' where id::text like '00000000-0000-0000-0000-0000000190d%';
create function pg_temp.u(x text) returns uuid language sql as $$ select ('00000000-0000-0000-0000-0000000190' || x)::uuid $$;
create function pg_temp.f(n int) returns uuid language sql as $$ select ('00000000-0000-0000-0000-0000190f' || lpad(n::text, 4, '0'))::uuid $$;
create function pg_temp.me(x text) returns void language sql as $$ select set_config('request.jwt.claim.sub', pg_temp.u(x)::text, true) $$;
create temp table kids (k text primary key, v uuid); create temp table ids (k text primary key, v bigint); grant all on kids, ids to authenticated;
with s as (insert into public.students (full_name, profile_id, status) values ('Testov Aziz', pg_temp.u('d1'), 'studying'), ('Mısalova Dana', pg_temp.u('d2'), 'studying'), ('Ketken Bala', pg_temp.u('d4'), 'expelled')
  returning id, profile_id) insert into kids select right(profile_id::text, 2), id from s;
-- 1–9 ready uploads of d1; 11 of d2; 12 wrong folder; 13 not confirmed; 20+ for the limit
insert into public.files (id, visibility, key, name, mime, size, purpose, status, owner_id)
  select pg_temp.f(g), 'private', 'cert-upload/' || g || '.pdf', 'sertifikat ' || g || '.pdf', 'application/pdf', 1000, 'cert-upload', 'ready', pg_temp.u('d1') from unnest(array[1,2,3,4,5,6,7,20,21,22,23,24,25,26,27,28,29]) g
  union all select pg_temp.f(11), 'private', 'cert-upload/11.pdf', 'b.pdf', 'application/pdf', 1000, 'cert-upload', 'ready', pg_temp.u('d2')
  union all select pg_temp.f(12), 'private', 'general/12.pdf', 'c.pdf', 'application/pdf', 1000, 'general', 'ready', pg_temp.u('d1')
  union all select pg_temp.f(13), 'private', 'cert-upload/13.pdf', 'd.pdf', 'application/pdf', 1000, 'cert-upload', 'pending', pg_temp.u('d1');
create function pg_temp.c(p jsonb default '{}') returns jsonb language sql as $$ select '{"kind":"nat","subject":"Tarix","level":"A","result":"66,5","number":"UZ26  100200","from":"2026-05-06","to":"2029-05-05"}'::jsonb || p $$;
grant execute on all functions in schema pg_temp to authenticated;

set role authenticated;
select pg_temp.me('d1');
insert into ids select 'one', public.cu_send(pg_temp.f(1), pg_temp.c(jsonb_build_object('student_id', (select v from kids where k = 'd2'))));
select public.test_ok((select student_id = (select v from kids where k = 'd1') and status = 'waiting' and result = '66.5' and cert_number = 'UZ26 100200' from public.cert_uploads where id = (select v from ids where k = 'one')),
  'uploads: the record comes from the account, a student id sent by the page is ignored');
select public.test_ok((select count(*) = 0 from public.student_exam_certificates), 'uploads: nothing is in the records before approval');
select public.test_fails($$insert into public.cert_uploads (student_id, kind, subject, valid_from) values ((select v from kids where k='d2'), 'nat', 'Tarix', '2026-01-01')$$, 'uploads: no direct writing');
select public.test_fails($$update public.cert_uploads set status = 'approved'$$, 'uploads: a student cannot approve by hand');
select public.test_fails($$delete from public.cert_uploads$$, 'uploads: no direct deleting');
select public.test_fails($$select public.cu_review((select v from ids where k='one'), true, pg_temp.c())$$, 'uploads: a student cannot approve through the function');
select public.test_fails($$select public.cu_queue()$$, 'uploads: a student cannot read the list');
select public.test_fails($$select public.cu_file(pg_temp.u('a1'), pg_temp.f(1))$$, 'uploads: the file check is only for the files function');
select public.test_fails($$select public.cu_student(pg_temp.u('d2'))$$, 'uploads: helpers cannot be called');
select public.test_fails($$select public.cu_send(pg_temp.f(1), pg_temp.c())$$, 'uploads: one file, one upload');
select public.test_fails($$select public.cu_send(pg_temp.f(11), pg_temp.c())$$, 'uploads: not another student''s file');
select public.test_fails($$select public.cu_send(pg_temp.f(12), pg_temp.c())$$, 'uploads: not a file from another folder');
select public.test_fails($$select public.cu_send(pg_temp.f(13), pg_temp.c())$$, 'uploads: not a file that was not checked');
select public.test_fails($$select public.cu_send(pg_temp.f(2), pg_temp.c('{"from":"2099-01-01"}'))$$, 'uploads: no date in the future');
select public.test_fails($$select public.cu_send(pg_temp.f(2), pg_temp.c('{"to":"2020-01-01"}'))$$, 'uploads: the end is not before the start');
select public.test_fails($$select public.cu_send(pg_temp.f(2), pg_temp.c('{"level":"Z"}'))$$, 'uploads: only real levels');
select public.test_fails($$select public.cu_send(pg_temp.f(2), pg_temp.c('{"kind":"ielts","level":"","result":"9.3"}'))$$, 'uploads: IELTS goes in half bands');
select public.test_fails($$select public.cu_send(pg_temp.f(2), pg_temp.c('{"kind":"sat","level":"","result":"1705"}'))$$, 'uploads: SAT is 400 to 1600');
insert into ids select 'two', public.cu_send(pg_temp.f(2), pg_temp.c('{"kind":"ielts","level":"B2","result":"6.5","number":"","from":"2026-03-01","to":""}'));
insert into ids select 'three', public.cu_send(pg_temp.f(3), pg_temp.c('{"subject":"Matematika","number":"UZ26 100300"}'));
insert into ids select 'four', public.cu_send(pg_temp.f(4), pg_temp.c('{"subject":"Fizika","number":"UZ26 100400"}'));
select pg_temp.me('d2');
select public.test_ok((select count(*) = 0 from public.cert_uploads), 'uploads: a student does not see another student''s uploads');
select public.test_fails($$select public.cu_withdraw((select v from ids where k='one'))$$, 'uploads: a student cannot take back another student''s upload');
insert into ids select 'dana', public.cu_send(pg_temp.f(11), pg_temp.c());
select pg_temp.me('d3');
select public.test_fails($$select public.cu_send(pg_temp.f(5), pg_temp.c())$$, 'uploads: an account without a school record cannot send');
select pg_temp.me('d4');
select public.test_fails($$select public.cu_send(pg_temp.f(5), pg_temp.c())$$, 'uploads: a pupil who left cannot send');
select pg_temp.me('b1');
select public.test_fails($$select public.cu_send(pg_temp.f(5), pg_temp.c())$$, 'uploads: a teacher cannot send');
select public.test_ok((select count(*) = 0 from public.cert_uploads), 'uploads: a teacher sees none');
select public.test_fails($$select public.cu_queue()$$, 'uploads: a teacher cannot read the list');
select public.test_fails($$select public.cu_review((select v from ids where k='one'), true, pg_temp.c())$$, 'uploads: a teacher cannot approve');
set role anon;
select public.test_fails($$select public.cu_queue()$$, 'uploads: visitors cannot call the functions');
select public.test_fails($$select * from public.cert_uploads$$, 'uploads: visitors cannot read the table');

reset role;
select public.test_ok(public.cu_file(pg_temp.u('d1'), pg_temp.f(1)) = '{"open": true, "used": true, "upload": true}', 'file check: the sender opens the file, and it is in use');
select public.test_ok(public.cu_file(pg_temp.u('d2'), pg_temp.f(1)) ->> 'open' = 'false' and public.cu_file(pg_temp.u('b1'), pg_temp.f(1)) ->> 'open' = 'false', 'file check: another student and a teacher do not open it');
select public.test_ok(public.cu_file(pg_temp.u('a1'), pg_temp.f(1)) ->> 'open' = 'true' and public.cu_file(pg_temp.u('d3'), null) ->> 'upload' = 'false', 'file check: an admin opens it, an account without a record cannot upload');
select public.test_ok((select count(*) = 1 from public.notifications where user_id = pg_temp.u('a1') and kind = 'cert_up_new'), 'uploads: five uploads, one unread notice for the admin');

set role authenticated;
select pg_temp.me('a1');
select public.test_ok((select jsonb_array_length(q) = 5 and q -> 0 ->> 'student' = 'Testov Aziz' and q -> 0 ->> 'email' = 'd1190@x' and (q -> 0 ->> 'linked')::boolean from (select public.cu_queue() q) x), 'list: five wait, oldest first, with the account');
select public.test_ok((public.menu_counts() ->> 'uploads')::int = 5, 'list: the number in the menu');
insert into ids select 'c1', public.cu_review((select v from ids where k='one'), true, pg_temp.c('{"result":"66.9"}'));
select public.test_ok((select c.student_id = (select v from kids where k='d1') and c.result = '66.9' and c.file_id = pg_temp.f(1) and c.issued_by like 'Bilim%' and c.scope = 'national' and c.added_by = pg_temp.u('a1') from public.student_exam_certificates c where id = (select v from ids where k='c1')),
  'approve: the corrected details are saved like an import');
select public.test_ok((select status = 'approved' and sent ->> 'result' = '66.5' and result = '66.9' from public.cert_uploads where id = (select v from ids where k='one')), 'approve: what the student wrote is kept');
select public.test_fails($$select public.cu_review((select v from ids where k='one'), true, pg_temp.c())$$, 'approve: only once');
select public.test_fails($$select public.cu_review((select v from ids where k='one'), false, null, 'late change')$$, 'approve: an approved one is not returned');
select public.test_fails($$select public.cu_review((select v from ids where k='dana'), true, pg_temp.c())$$, 'approve: the same number on another student stops');
select public.test_ok(public.cu_review((select v from ids where k='dana'), true, pg_temp.c(), null, null, true) is not null, 'approve: "it is right" lets it through');
select public.test_fails($$select public.cu_review((select v from ids where k='two'), false, null, ' ')$$, 'return: a reason is needed');
select public.cu_review((select v from ids where k='two'), false, null, 'The photo is not clear');
insert into public.student_exam_certificates (student_id, subject, level) select v, 'Matematika', 'A' from kids where k = 'd1';
insert into ids select 'old', max(id) from public.student_exam_certificates;
insert into public.student_exam_certificates (student_id, subject, level) select v, 'Matematika', 'A' from kids where k = 'd2';
select public.test_fails($$select public.cu_review((select v from ids where k='three'), true, pg_temp.c('{"subject":"Matematika","number":"UZ26 100300"}'), null, (select max(id) from public.student_exam_certificates))$$, 'attach: not to another student''s record');
select public.test_ok(public.cu_review((select v from ids where k='three'), true, pg_temp.c('{"subject":"Matematika","number":"UZ26 100300"}'), null, (select v from ids where k='old')) = (select v from ids where k='old'), 'attach: the old record is used, no second one');
select public.test_ok((select file_id = pg_temp.f(3) and cert_number = 'UZ26 100300' and result = '66.5' from public.student_exam_certificates where id = (select v from ids where k='old')), 'attach: the file goes to the old record and fills what is empty');
select public.test_fails($$select public.cu_review((select v from ids where k='four'), true, pg_temp.c('{"subject":"Fizika","number":"UZ26 100400"}'), null, (select v from ids where k='old'))$$, 'attach: not to a record that has a file');

reset role;
select public.test_ok((select purpose = 'exam-certs' and owner_id = pg_temp.u('a1') and name = 'Testov Aziz - Tarix 2026-05-06.pdf' from public.files where id = pg_temp.f(1)), 'approve: the file now belongs to the school');
select public.test_ok((select purpose = 'cert-upload' and owner_id = pg_temp.u('d1') from public.files where id = pg_temp.f(4)), 'attach: a stopped approval does not touch the file');
select public.test_ok((select count(*) = 2 from public.notifications where user_id = pg_temp.u('d1') and kind = 'cert_up_ok') and (select body = 'The photo is not clear' from public.notifications where user_id = pg_temp.u('d1') and kind = 'cert_up_back'), 'the student is told about each answer');
set role authenticated;
select pg_temp.me('d1');
select public.test_ok((select count(*) = 4 from public.cert_uploads) and (select count(*) = 2 from public.student_exam_certificates), 'the student sees the own uploads and the own approved certificates');
select public.test_fails($$select public.cu_withdraw((select v from ids where k='one'))$$, 'take back: not an approved one');
select public.test_ok(public.cu_withdraw((select v from ids where k='two')) = pg_temp.f(2), 'take back: a returned one, the file id comes back');
reset role;
select public.test_ok(public.cu_file(pg_temp.u('d1'), pg_temp.f(2)) ->> 'used' = 'false', 'take back: then the file can be deleted');
-- the account is taken off the record after the upload
update public.students set profile_id = null where id = (select v from kids where k = 'd1');
set role authenticated;
select pg_temp.me('a1');
select public.test_fails($$select public.cu_review((select v from ids where k='four'), true, pg_temp.c('{"subject":"Fizika","number":"UZ26 100400"}'))$$, 'approve: not when the account no longer belongs to the student');
reset role;
update public.students set profile_id = pg_temp.u('d1') where id = (select v from kids where k = 'd1');
set role authenticated;
select pg_temp.me('d1');
select count(public.cu_send(pg_temp.f(g), pg_temp.c(jsonb_build_object('number', 'UZ26 2' || g)))) from generate_series(20, 28) g;
select public.test_fails($$select public.cu_send(pg_temp.f(29), pg_temp.c('{"number":"UZ26 9"}'))$$, 'limit: ten wait at most');
rollback;
