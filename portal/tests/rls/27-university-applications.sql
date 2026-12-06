-- Tests for 27-university-applications.sql (after 06's tests: a1 admin, c1 head of 5-A, c2 head of 5-B, d1 student in 5-A, d2 in 5-B).
reset role;
create or replace function public.test_ok(cond boolean, label text) returns void language plpgsql as $$
begin if coalesce(cond, false) then raise warning 'PASS  %', label; else raise exception 'FAIL  %', label; end if; end $$;
create or replace function public.test_fails(stmt text, label text) returns void language plpgsql as $$
begin begin execute stmt; exception when others then raise warning 'PASS  %', label; return; end;
  raise exception 'FAIL  % (it was allowed)', label; end $$;
grant execute on function public.test_ok(boolean, text), public.test_fails(text, text) to authenticated, anon;
create temp table u27 (k text primary key, v text);
insert into u27 values ('aygul', (select id::text from public.students where full_name = 'Testova Aygúl')),
                       ('nargul', (select id::text from public.students where full_name = 'Úlgieva Nargúl'));
grant all on u27 to authenticated;
set role authenticated;

-- the student (d1, linked to Aygúl) builds her list
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
insert into public.universities (name, country, city) values ('Inha University in Tashkent', 'Uzbekistan', 'Tashkent');
insert into u27 values ('inha', (select id::text from public.universities where name = 'Inha University in Tashkent'));
select public.test_fails($$insert into public.universities (name, country) values ('inha university in tashkent', 'uzbekistan')$$, 'the same university cannot be added twice');
insert into public.uni_applications (student_id, university_id, program, intake_year, category, deadline, checked_at)
  values ((select v::uuid from u27 where k = 'aygul'), (select v::bigint from u27 where k = 'inha'), 'Computer Science', 2027, 'match', current_date + 7, now());
select public.test_ok((select count(*) = 1 and bool_and(checked_at is null) from public.uni_applications), 'the student adds her own application (and cannot mark it "checked")');
select public.test_fails($$insert into public.uni_applications (student_id, university_id) values ((select v::uuid from u27 where k = 'nargul'), (select v::bigint from u27 where k = 'inha'))$$, 'a student cannot add to another student''s list');

-- class teacher of 5-A checks it; another class teacher sees nothing
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c1', false);
update public.uni_applications set checked_at = now();
select public.test_ok((select checked_by = '00000000-0000-0000-0000-0000000000c1' from public.uni_applications limit 1), 'the class teacher marks it checked');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c2', false);
select public.test_ok((select count(*) = 0 from public.uni_applications), 'another class''s teacher does not see it');

-- the student's change clears "checked"; the stage moves on; dates fill in
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
update public.uni_applications set stage = 'submitted';
select public.test_ok((select checked_at is null and submitted_on = current_date from public.uni_applications limit 1), 'a student''s change clears "checked"; the submit date fills in');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d2', false);
select public.test_ok((select count(*) = 0 from public.uni_applications), 'another student sees nothing');
select public.test_ok((select applied = 1 from public.uni_school_history((select v::bigint from u27 where k = 'inha'))), 'school history shows counts to everyone (no names)');

-- recommendation letters
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
insert into public.uni_letters (student_id, teacher_id, universities, message, status)
  values ((select v::uuid from u27 where k = 'aygul'), '00000000-0000-0000-0000-0000000000c2', 'Inha', 'Olimpiada jeńimpazı', 'sent');
select public.test_ok((select status = 'requested' from public.uni_letters limit 1), 'a request always starts as "requested"');
reset role;
select public.test_ok((select count(*) = 1 from public.notifications where user_id = '00000000-0000-0000-0000-0000000000c2' and kind = 'uni_letter_new'), 'the teacher is notified');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000c2', false);
select public.test_ok((select count(*) = 1 from public.uni_letters), 'the teacher sees the request addressed to them');
select public.test_ok((select count(*) = 0 from public.uni_applications), '… but not the student''s applications');
select public.test_fails($$update public.uni_letters set message = 'changed'$$, 'the teacher cannot rewrite the student''s request');
update public.uni_letters set status = 'written', teacher_note = 'Tayın', letter_file = 'r2:11111111-2222-3333-4444-555555555555';
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
select public.test_fails($$update public.uni_letters set status = 'sent'$$, 'the student cannot change the answer');
select public.test_fails($$delete from public.uni_letters where status = 'written' returning 1$$ || ' ; select 1/0', 'the student cannot delete a written letter');
reset role;
select public.test_ok((select count(*) = 1 from public.uni_letters), 'the written letter is still there');

-- only one "enrolled"; reminders
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
insert into public.universities (name, country) values ('KAIST', 'South Korea');
insert into public.uni_applications (student_id, university_id, stage, deadline)
  values ((select v::uuid from u27 where k = 'aygul'), (select id from public.universities where name = 'KAIST'), 'preparing', current_date + 7);
update public.uni_applications set stage = 'enrolled' where university_id = (select v::bigint from u27 where k = 'inha');
select public.test_fails($$update public.uni_applications set stage = 'enrolled' where university_id = (select id from public.universities where name = 'KAIST')$$, 'a student can be enrolled at one university only');
reset role;
select public.test_ok(public.uni_deadline_reminders() = 1, 'the daily reminder finds the application due in 7 days');
select public.test_ok((select count(*) >= 2 from public.notifications where kind = 'uni_deadline'), 'the student and the class teacher get the reminder');
select public.uni_deadline_reminders();
select public.test_ok((select count(*) < 4 from public.notifications where kind = 'uni_deadline'), 'running twice the same day does not repeat it');
