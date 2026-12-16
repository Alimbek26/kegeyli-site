-- Tests for 97-university-finder.sql (after 27's and 96's tests: a1 admin, c1 class teacher, d1 student).
reset role;
select public.test_ok((select count(*) = 20 from public.universities where country in ('South Korea','Kazakhstan','Turkey','China','Hungary','India')), 'twenty universities abroad, none twice');
select public.test_ok(not exists (select 1 from public.universities where deadline is not null and info_checked_on is null and name <> 'Test Info University'), 'a ready-made deadline always has the day it was checked');
select public.test_ok((select info_by is null from public.universities where name = 'UNIST'), 'no person is named as the checker of ready-made details');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000d1', false);
select public.test_ok((select scholarship = 'full' from public.universities where name = 'UNIST'), 'students read the finder details');
insert into public.universities (name, country, subjects, cost_year, cost_currency, scholarship, scholarship_note, ielts_min, sat_min, study_langs) values ('Test Finder University', 'Japan', array['it'], 0, 'USD', 'full', 'x', 5, 1000, array['en']);
select public.test_ok((select subjects is null and cost_year is null and cost_currency is null and scholarship is null and scholarship_note is null and ielts_min is null and sat_min is null and study_langs is null from public.universities where name = 'Test Finder University'), 'a student adds a university without finder details');
update public.universities set scholarship = 'full' where name = 'Test Finder University';
select public.test_ok((select scholarship is null from public.universities where name = 'Test Finder University'), 'a student cannot change finder details');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a1', false);
update public.universities set subjects = array['it','med'], cost_year = 5000, cost_currency = 'USD', scholarship = 'partial', ielts_min = 5.5, sat_min = 1200 where name = 'Test Finder University';
select public.test_ok((select scholarship = 'partial' and ielts_min = 5.5 from public.universities where name = 'Test Finder University'), 'an admin saves finder details');
select public.test_fails($$update public.universities set subjects = array['magic'] where name = 'Test Finder University'$$, 'only known subjects');
select public.test_fails($$update public.universities set scholarship = 'maybe' where name = 'Test Finder University'$$, 'only known scholarship levels');
select public.test_fails($$update public.universities set sat_min = 5 where name = 'Test Finder University'$$, 'SAT inside its scale');
reset role;
