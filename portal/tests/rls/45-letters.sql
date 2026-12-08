-- Tests for 45-letters.sql (after 06's and 27's tests: a1 admin, c1 head of 5-A, c2 head of 5-B (Aygúl's letter
-- teacher in 27), d1 student Aygúl in 5-A, d2 student Nargúl in 5-B). Invented names only.
reset role;
create temp table u45 (k text primary key, v text);
insert into u45 values ('aygul', (select id::text from public.students where full_name = 'Testova Aygúl'));
grant all on u45 to authenticated, anon;
set role authenticated;

-- the student asks c1 for a letter, with a brag sheet
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
insert into public.uni_letters (student_id, teacher_id, universities, due_date, relationship, brag, letter_no, verify_code)
  values ((select v::uuid from u45 where k = 'aygul'), '00000000-0000-0000-0000-0000000000c1', 'KAIST', current_date + 3,
          'Matematika sabaǵı, 2 jıl', '{"achievements": "Olimpiada"}', 'KQM-RL-2026-9999', 'AAAAAAAAAAAA');
insert into u45 values ('l1', (select id::text from public.uni_letters where teacher_id = '00000000-0000-0000-0000-0000000000c1'));
select public.test_ok((select letter_no is null and verify_code is null and status = 'requested' from public.uni_letters where id = (select v::bigint from u45 where k = 'l1')),
  'a new request cannot bring its own number or code');
select public.test_fails($$insert into public.uni_letters (student_id, teacher_id) values ((select v::uuid from u45 where k = 'aygul'), '00000000-0000-0000-0000-0000000000c1')$$,
  'the same teacher cannot be asked twice while a request is open');
select public.test_fails($$insert into public.uni_letters (student_id, teacher_id, due_date) values ((select v::uuid from u45 where k = 'aygul'), '00000000-0000-0000-0000-0000000000a1', current_date - 1)$$,
  'the due date cannot be in the past');
update public.uni_letters set relationship = 'Matematika, 3 jıl' where id = (select v::bigint from u45 where k = 'l1');
select public.test_ok((select relationship = 'Matematika, 3 jıl' from public.uni_letters where id = (select v::bigint from u45 where k = 'l1')), 'the student edits a waiting request');
select public.test_fails($$select public.letter_issue((select v::bigint from u45 where k = 'l1'))$$, 'the student cannot issue a code');

-- c2 (another teacher, not head of 5-A) cannot touch c1's letter
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c2', false);
select public.test_fails($$select public.letter_issue((select v::bigint from u45 where k = 'l1'))$$, 'another teacher cannot issue it');

-- the teacher (c1) declines without a reason: refused; accepts; issues; uploads
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c1', false);
select public.test_fails($$update public.uni_letters set letter_file = 'r2:11111111-2222-3333-4444-555555555555' where id = (select v::bigint from u45 where k = 'l1')$$,
  'the file cannot be set directly (only through the desk)');
select public.test_fails($$update public.uni_letters set status = 'written' where id = (select v::bigint from u45 where k = 'l1')$$, 'no "written" without a file');
update public.uni_letters set status = 'accepted' where id = (select v::bigint from u45 where k = 'l1');
select public.test_ok((select (public.letter_issue((select v::bigint from u45 where k = 'l1')) ->> 'code') ~ '^[A-HJ-NP-Z2-9]{12}$'), 'the teacher issues a 12-sign code');
select public.test_ok((select letter_no ~ '^KQM-RL-\d{4}-\d{4}$' from public.uni_letters where id = (select v::bigint from u45 where k = 'l1')), 'the letter gets a number');
select public.test_ok((select (public.letter_issue((select v::bigint from u45 where k = 'l1')) ->> 'code') = verify_code from public.uni_letters where id = (select v::bigint from u45 where k = 'l1')),
  'issuing again keeps the same code');
select public.test_ok(public.letter_attach((select v::bigint from u45 where k = 'l1'), 'r2:11111111-2222-3333-4444-666666666666', repeat('ab', 32), 2) is null, 'the teacher attaches the stamped PDF');
select public.test_ok((select status = 'written' and file_pages = 2 and issued_at is not null from public.uni_letters where id = (select v::bigint from u45 where k = 'l1')), '… and the letter is "written"');
select public.test_ok(public.letter_attach((select v::bigint from u45 where k = 'l1'), 'r2:11111111-2222-3333-4444-777777777777', repeat('cd', 32), 1) = 'r2:11111111-2222-3333-4444-666666666666',
  'a new version returns the old file to remove');
update public.uni_letters set status = 'sent', sent_note = 'Common App' where id = (select v::bigint from u45 where k = 'l1');
select public.test_ok((select sent_on is not null from public.uni_letters where id = (select v::bigint from u45 where k = 'l1')), '"sent" fills the sent date');
-- c2 is only the letter teacher (not Aygúl's class teacher) of the written letter from 27's tests
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c2', false);
select public.test_fails($$update public.uni_letters set status = 'accepted' where teacher_id = '00000000-0000-0000-0000-0000000000c2'$$, 'a teacher cannot move a written letter back');
select public.test_fails($$update public.uni_letters set brag = '{"x": "y"}' where teacher_id = '00000000-0000-0000-0000-0000000000c2'$$, 'the teacher cannot change the brag sheet');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c1', false);
select public.test_ok((public.letter_context((select v::bigint from u45 where k = 'l1')) ->> 'class') is not null, 'the teacher gets the student''s class for writing');

-- public check: anyone (anon) sees names and dates, never the text
reset role;
insert into u45 values ('code', (select verify_code from public.uni_letters where id = (select v::bigint from u45 where k = 'l1')));
set role anon;
select public.test_ok((select r ->> 'status' = 'valid' and r -> 'letter' ->> 'sha' = repeat('cd', 32) and r -> 'letter' ->> 'student' = 'Testova Aygúl'
                         and not (r -> 'letter' ? 'universities') and not (r -> 'letter' ? 'brag')
                       from public.letter_verify(lower((select v from u45 where k = 'code')) ) r), 'the QR check finds a valid letter (any letter case), without its text');
select public.test_ok((public.letter_verify('ZZZZZZZZZZZZ') ->> 'status') = 'notfound', 'an unknown code is "not found"');
select public.test_ok((public.letter_verify('abc') ->> 'status') = 'invalid', 'a short code is "invalid"');
select public.test_fails($$select public.letter_issue(1)$$, 'a visitor cannot issue codes');
reset role;
select public.test_ok((select verify_count = 1 from public.uni_letters where id = (select v::bigint from u45 where k = 'l1')), 'checks are counted');

-- withdraw: the student cannot; the counsellor (admin) can; an issued letter cannot be deleted
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
select public.test_fails($$select public.letter_revoke((select v::bigint from u45 where k = 'l1'), 'no')$$, 'the student cannot withdraw it');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
select public.test_fails($$select public.letter_revoke((select v::bigint from u45 where k = 'l1'), '')$$, 'withdrawing needs a reason');
select public.letter_revoke((select v::bigint from u45 where k = 'l1'), 'Qáte maǵlıwmat');
select public.test_ok((public.letter_verify((select v from u45 where k = 'code')) ->> 'status') = 'revoked', 'a withdrawn letter shows as withdrawn');
select public.test_fails($$delete from public.uni_letters where id = (select v::bigint from u45 where k = 'l1')$$, 'an issued letter cannot be deleted');
select public.letter_revoke((select v::bigint from u45 where k = 'l1'), null, true);
select public.test_ok((public.letter_verify((select v from u45 where k = 'code')) ->> 'status') = 'valid', 'the counsellor can bring it back');

-- reminders
insert into public.uni_letters (student_id, teacher_id, due_date) values ((select v::uuid from u45 where k = 'aygul'), '00000000-0000-0000-0000-0000000000a1', current_date + 1);
select public.letter_remind((select max(id) from public.uni_letters));
select public.test_fails($$select public.letter_remind((select max(id) from public.uni_letters))$$, 'a manual reminder only once a day');
reset role;
update public.uni_letters set reminded_on = null where id = (select max(id) from public.uni_letters);
select public.test_ok(public.uni_letter_reminders() >= 1, 'the daily job reminds about a letter due tomorrow');
select public.test_ok(public.uni_letter_reminders() = 0, 'running twice the same day does not repeat it');
