-- Tests for 26-student-profile-plus.sql (runs after 06's tests; reuses a1 admin, c1 head of 5-A, c2 head of 5-B, d1 student in 5-A, d2 in 5-B).
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if; end $$;
grant execute on function public.test_ok(boolean, text) to authenticated, anon;
create or replace function public.test_fails(stmt text, label text) returns void language plpgsql as $$
begin begin execute stmt; exception when others then raise warning 'PASS  %', label; return; end;
  raise exception 'FAIL  % (it was allowed)', label; end $$;
grant execute on function public.test_fails(text, text) to authenticated, anon;
create temp table sp26 (k text primary key, v uuid);
insert into sp26 values ('aygul', (select id from public.students where full_name = 'Testova Aygúl')),
                        ('nargul', (select id from public.students where full_name = 'Úlgieva Nargúl'));
grant all on sp26 to authenticated;
set role authenticated;

-- head teacher of 5-A fills in goals for a 5-A student
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c1', false);
insert into public.student_profile_extra (student_id, goal_countries, goal_major, clubs, student_email)
  values ((select v from sp26 where k = 'aygul'), '{USA,Korea}', 'Computer science', 'Robototexnika', 'aygul@example.com');
select public.test_ok((select goal_major = 'Computer science' and updated_by = '00000000-0000-0000-0000-0000000000c1' from public.student_profile_extra where student_id = (select v from sp26 where k = 'aygul')),
  'the head teacher adds goals; who changed it is stamped automatically');
select public.test_fails($$insert into public.student_profile_extra (student_id, goal_major) values ((select v from sp26 where k = 'nargul'), 'x')$$,
  'a head teacher cannot fill in another class''s student');
select public.test_fails($$update public.student_profile_extra set student_email = 'not-an-email' where student_id = (select v from sp26 where k = 'aygul')$$,
  'a wrong email is refused');
-- a note
insert into public.student_notes (student_id, kind, body) values ((select v from sp26 where k = 'aygul'), 'meeting', 'Ata-anası menen sóylesildi');
select public.test_ok((select count(*) = 1 from public.student_notes), 'the head teacher writes a note');

-- the head teacher of 5-B sees neither
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c2', false);
select public.test_ok((select count(*) = 0 from public.student_profile_extra), 'another class''s head teacher cannot read the extras');
select public.test_ok((select count(*) = 0 from public.student_notes), 'another class''s head teacher cannot read the notes');
select public.test_fails($$insert into public.student_notes (student_id, body) values ((select v from sp26 where k = 'aygul'), 'meniki')$$, 'nor write a note there');

-- the student reads own goals but never the notes, and cannot edit
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
select public.test_ok((select count(*) = 1 from public.student_profile_extra), 'the student reads their own goals and interests');
select public.test_ok((select count(*) = 0 from public.student_notes), 'the student never sees staff notes');
update public.student_profile_extra set goal_major = 'hack' where student_id = (select v from sp26 where k = 'aygul');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d2', false);
select public.test_ok((select count(*) = 0 from public.student_profile_extra), 'another student sees nothing');

-- admin
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
select public.test_ok((select goal_major = 'Computer science' from public.student_profile_extra where student_id = (select v from sp26 where k = 'aygul')), 'the student''s edit changed nothing');
select public.test_ok((select count(*) = 1 from public.student_notes), 'the admin reads the notes');
update public.student_notes set body = 'admin rewrites';
select public.test_ok((select body from public.student_notes limit 1) = 'Ata-anası menen sóylesildi', 'the admin cannot rewrite a teacher''s note');
select public.test_ok((select count(*) >= 1 from public.audit_log where table_name = 'student_profile_extra'), 'changes are in the change log');
delete from public.student_notes;
select public.test_ok((select count(*) = 0 from public.student_notes), 'the admin can delete a note');
reset role;
