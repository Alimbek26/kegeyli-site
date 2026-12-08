-- Tests for 51-letters-plus.sql (after 45's tests: a1 admin, c1 head of 5-A, c2 head of 5-B, d1 = Aygúl in 5-A,
-- d2 = Nargúl in 5-B; Aygúl has letters to c2 (from 27), c1 and a1 (from 45)). Invented names only.
reset role;
create temp table u49 (k text primary key, v text);
insert into u49 values ('aygul', (select id::text from public.students where full_name = 'Testova Aygúl'));
grant all on u49 to authenticated, anon;
set role authenticated;

-- kinds: the student asks a1 for a transcript although a teacher letter to a1 is open; a 2nd transcript is refused
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
insert into public.uni_letters (student_id, teacher_id, kind, universities) values ((select v::uuid from u49 where k = 'aygul'), '00000000-0000-0000-0000-0000000000a1', 'transcript', 'KAIST');
insert into u49 values ('tr', (select id::text from public.uni_letters where kind = 'transcript'));
select public.test_ok((select status = 'requested' from public.uni_letters where id = (select v::bigint from u49 where k = 'tr')), 'a transcript can be asked from the same person as a letter');
select public.test_fails($$insert into public.uni_letters (student_id, teacher_id, kind) values ((select v::uuid from u49 where k = 'aygul'), '00000000-0000-0000-0000-0000000000a1', 'transcript')$$,
  'the same kind cannot be asked twice while open');
select public.test_fails($$insert into public.uni_letters (student_id, teacher_id, kind) values ((select v::uuid from u49 where k = 'aygul'), '00000000-0000-0000-0000-0000000000c3', 'diploma')$$,
  'an unknown kind is refused');
select public.test_fails($$update public.uni_letters set kind = 'counselor' where id = (select v::bigint from u49 where k = 'tr')$$, 'the student cannot change the kind');

-- drafts: the student never reads or writes them; c2 cannot touch Aygúl's transcript; a1 (counsellor) can
select public.test_fails($$insert into public.uni_letter_drafts (letter_id, body) values ((select v::bigint from u49 where k = 'tr'), 'x')$$, 'the student cannot write a draft');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c2', false);
select public.test_fails($$insert into public.uni_letter_drafts (letter_id, body) values ((select v::bigint from u49 where k = 'tr'), 'x')$$, 'another teacher cannot write a draft');
select public.test_ok((select count(*) = 0 from public.uni_letter_drafts), 'another teacher reads no drafts');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
insert into public.uni_letter_drafts (letter_id, body, data) values ((select v::bigint from u49 where k = 'tr'), 'Secret text', '{"rows": []}');
update public.uni_letter_drafts set body = 'Secret text 2' where letter_id = (select v::bigint from u49 where k = 'tr');
select public.test_ok((select body = 'Secret text 2' and updated_by = '00000000-0000-0000-0000-0000000000a1' from public.uni_letter_drafts), 'the counsellor writes and updates the draft');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
select public.test_ok((select count(*) = 0 from public.uni_letter_drafts), 'the student cannot read the draft (the letter stays confidential)');

-- signatures: own only, staff only
select public.test_fails($$insert into public.letter_signatures (image) values ('data:image/png;base64,AAAA')$$, 'a student cannot store a signature');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c1', false);
insert into public.letter_signatures (image, title) values ('data:image/png;base64,iVBORw0KGgo=', 'Mathematics teacher');
select public.test_fails($$insert into public.letter_signatures (profile_id, image) values ('00000000-0000-0000-0000-0000000000c2', 'data:image/png;base64,AAAA')$$, 'nobody stores a signature for someone else');
select public.test_fails($$update public.letter_signatures set image = 'javascript:alert(1)'$$, 'only PNG/JPEG pictures are accepted');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c2', false);
select public.test_ok((select count(*) = 0 from public.letter_signatures), 'nobody else reads a signature');

-- load: numbers only, for members
select public.test_ok((select open >= 2 from public.letter_teacher_load() where teacher_id = '00000000-0000-0000-0000-0000000000a1'), 'teacher load counts open requests');

-- the public check tells the kind
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
select public.letter_issue((select v::bigint from u49 where k = 'tr'));
select public.letter_attach((select v::bigint from u49 where k = 'tr'), 'r2:11111111-2222-3333-4444-888888888888', repeat('ef', 32), 1);
reset role;
insert into u49 values ('code', (select verify_code from public.uni_letters where id = (select v::bigint from u49 where k = 'tr')));
set role anon;
select public.test_ok((public.letter_verify((select v from u49 where k = 'code')) -> 'letter' ->> 'kind') = 'transcript', 'the QR check says it is a transcript');
reset role;
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
select public.test_fails($$update public.uni_letters set kind = 'counselor' where id = (select v::bigint from u49 where k = 'tr')$$, 'an issued document keeps its kind');
reset role;
