-- 113: certificates in the paper tests. Invented people and questions only. Everything is rolled back at the end.
begin;
reset role;
delete from public.qx_exams; delete from public.qb_questions; delete from public.qb_topics; delete from public.qb_people;
insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-0000001130' || k)::uuid, k || '113@x', json_build_object('full_name', 'Person ' || k)::jsonb from unnest(array['a1','c1','d1']) k;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000001130a1';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000001130c1';
update public.profiles set role = 'student' where id = '00000000-0000-0000-0000-0000001130d1';
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2115/2116', '2115-09-02', '2116-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2115/2116', '11-X', 11, 'X');
select set_config('t.c', (select id from public.classes where name = '11-X')::text, true);
insert into public.students (full_name, admission_year, current_class_id, import_key, status) select 'Student ' || lpad(i::text, 2, '0'), 2025, current_setting('t.c')::bigint, 't113:' || i, case when i = 12 then 'transferred' else 'studying' end from generate_series(1, 12) i;
-- 1–5 maths+physics uz · 6–8 maths+english uz · 9 maths+english kaa · 10 no subjects, no language · 11 no subjects, uz
insert into public.cert_plans (student_id, block1, block2, native) select id, 'ma', case when full_name <= 'Student 05' then 'fiz' else 'en' end, case when full_name = 'Student 09' then 'kaa' else 'uz' end from public.students where import_key like 't113:%' and full_name <= 'Student 09';
insert into public.cert_plans (student_id, native) select id, 'uz' from public.students where import_key = 't113:11';
insert into public.qb_topics (subject, level, pos, name) select 'ma', 'm', i, 'Place ' || i from generate_series(1, 10) i;
insert into public.qb_topics (subject, level, pos, name) select s, 'b', i, 'Place ' || i from generate_series(1, 30) i, unnest(array['ma','fiz','en']) s;
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status) select t.id, case when t.subject = 'en' then 'en' else 'uz' end, t.subject || t.level || t.pos || '-' || k, '["right","w1","w2","w3"]', 0, 'ok' from public.qb_topics t, generate_series(1, 3) k;
insert into public.qb_questions (topic_id, lang, prompt, options, answer, status) select t.id, 'uz', 'UNCHECKED', '["a","b","c","d"]', 0, 'draft' from public.qb_topics t where level = 'm';
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001130a1', true);
-- certificates: 01 full maths block + compulsory · 02 part maths (sits the test) · 03 English? not his subject · 06 everything · 10 no field: compulsory maths only · a stranger and rubbish are ignored
create temp table ct as select jsonb_object_agg(id, c) j from (select id::text, case full_name when 'Student 01' then '{"b1":{"p":93,"s":true,"l":"A 66"},"mam":{"p":11,"s":true,"l":"A 66"}}'::jsonb
  when 'Student 02' then '{"b1":{"p":78.69,"s":false,"l":"B 55"},"mam":{"p":11,"s":true,"l":"B 55"}}' when 'Student 03' then '{"b1":{"p":999,"s":true},"xx":{"p":5,"s":true}}'
  when 'Student 06' then '{"b1":{"p":93,"s":true,"l":"A+"},"mam":{"p":11,"s":true,"l":"A+"},"b2":{"p":47.25,"s":true,"l":"B1"}}' end c from public.students where import_key like 't113:%') x where c is not null;
select public.test_ok((select (j->>'students')::int = 8 and jsonb_array_length(j->'skip') = 3 and (select count(*) = 1 from jsonb_array_elements(j->'skip') k where (k->>'free')::boolean) and (j->>'ok')::boolean
  from (select public.qx_check(array[current_setting('t.c')::bigint], array['mam','b1','b2'], 'uz', (select j from ct)) j) x), 'certificates: 8 sit the test, 3 have certificates, 1 of them has nothing to sit');
select set_config('t.e', public.qx_make('Try', '2116-01-10', array[current_setting('t.c')::bigint], array['mam','b1','b2'], 'uz', 2, (select j from ct), 'all')::text, true);
create temp table e as select public.qx_get(current_setting('t.e')::bigint) j;
create temp table sh as select x->>'name' nm, (x->>'code')::int code, (x->>'booklet')::int no, (x->>'seat')::int seat, x->'parts' parts, x->'certs' certs, x->>'b1' b1, x->>'b2' b2 from e, jsonb_array_elements(j->'sheets') x;
create temp table bk as select (x->>'no')::int no, x->'items' items, x->'parts' parts, (x->>'version')::int v, x->>'b1' b1 from e, jsonb_array_elements(j->'booklets') x;
select public.test_ok((select j->'exam'->>'certs' = 'all' from e) and (select count(*) = 9 from sh), 'certificates: everybody is on the list, also who has nothing to sit');
select public.test_ok((select parts = '["b2"]' and b1 = 'ma' and b2 = 'fiz' and (certs->'b1'->>'p')::numeric = 93 from sh where nm = 'Student 01'), 'certificates: full maths: only block II is left, the certificate points are on the sheet');
select public.test_ok((select parts = '["b1","b2"]' and not (certs->'b1'->>'s')::boolean from sh where nm = 'Student 02'), 'certificates: part points refused: sits block I, compulsory maths stays with the certificate');
select public.test_ok((select parts = '["mam","b1","b2"]' and certs = '{}' from sh where nm = 'Student 03'), 'certificates: impossible points and unknown parts are ignored');
select public.test_ok((select no is null and seat = 0 and parts = '[]' from sh where nm = 'Student 06'), 'certificates: all covered: no booklet and no seat');
select public.test_ok((select bool_and(s.parts = b.parts and jsonb_array_length(b.items) = (select sum(case when p #>> '{}' in ('b1','b2') then 30 else 10 end) from jsonb_array_elements(b.parts) p)) from sh s join bk b using (no)), 'certificates: a booklet has exactly the parts of its student');
select public.test_ok((select bool_and(b.v = (s.seat - 1) % 2 + 1) and count(*) = 8 from sh s join bk b using (no)), 'certificates: neighbours have different versions, also from different groups');
create temp table it as select b.no, b.v, b.b1, y->>'part' part, (y->>'q')::int q from bk b, jsonb_array_elements(b.items) y;
select public.test_ok((select count(distinct q) = 20 from it where part = 'mam') and (select count(distinct q) = 60 from it where part = 'b1'), 'certificates: many groups, but only 2 versions of every subject leave the bank');
reset role; select public.test_ok((select max(used_n) = 1 and sum(used_n) = (select count(distinct q) from it) from public.qb_questions), 'certificates: used_n counts tests, not booklets'); set role authenticated;
-- results
create function pg_temp.k(n int) returns text language sql as $f$ select string_agg(coalesce(substr('ABCD', (y->>'a')::int + 1, 1), '-'), '' order by g) from generate_series(1, 90) g left join lateral (select y from bk, jsonb_array_elements(items) y where no = n and (y->>'n')::int = g) q on true $f$;
select public.test_ok((select (public.qx_save_result(current_setting('t.e')::bigint, code, no, pg_temp.k(no))->>'points')::numeric = 63 from sh where nm = 'Student 01'), 'certificates: the saved points are only those of the test (63); certificate points stay apart');
select public.test_fails($$select public.qx_save_result(current_setting('t.e')::bigint, code, 101, repeat('-', 90)) from sh where nm = 'Student 06'$$, 'certificates: no result can be typed in for a student with nothing to sit');
select set_config('t.e2', public.qx_make('None', '2116-01-11', array[current_setting('t.c')::bigint], array['mam'], 'uz', 1, (select j from ct), 'none')::text, true);
select public.test_ok((select bool_and(x->'certs' = '{}') and count(*) = 11 from jsonb_array_elements(public.qx_get(current_setting('t.e2')::bigint)->'sheets') x), 'certificates: mode "none": everybody sits everything');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001130c1', true);
select public.test_fails($$select public.qx_check(array[1]::bigint[], array['mam'], 'uz', '{}')$$, 'certificates: a teacher cannot ask');
select public.test_fails($$select * from public.qx_students(array[1]::bigint[], array['mam'], 'uz', '{}')$$, 'certificates: the list of students is closed for pages');
set role anon;
select public.test_fails($$select public.qx_check(array[1]::bigint[], array['mam'])$$, 'certificates: a visitor cannot ask');
set role authenticated; select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000001130a1', true);
select public.qx_delete(id) from public.qx_list();
reset role; select public.test_ok((select max(used_n) = 0 from public.qb_questions), 'certificates: deleting gives the questions back');
rollback;
