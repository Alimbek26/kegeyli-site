-- 102: what the public website may read about seminars. Invented people only; everything is rolled back at the end.
begin;
reset role;
delete from public.sem_seminars; delete from public.teachers;
insert into public.teachers (slug, full_name, name_cyr, kind, subject) values ('t102-1', 'Birinshi Muǵallim', 'Биринши Муғаллим', 'teacher', 'Matematika'), ('t102-2', 'Jasırın Qatnasıwshı', 'Жасырын Қатнасыўшы', 'teacher', 'Fizika');
insert into public.sem_seminars (held_on, topic, topic_tr, guests, files) values ('2026-12-05', 'Ashıq tema', '{"en":"Open topic"}', 'Jasırın qonaq', '[{"path":"r2:jasirin","name":"jasirin.pdf"}]');
insert into public.sem_seminars (held_on, topic, cancelled) values ('2026-12-12', 'Biykar tema', true);
insert into public.sem_trainers select id, 't102-1' from public.sem_seminars;
insert into public.sem_attendance (seminar_id, slug) select id, 't102-2' from public.sem_seminars where not cancelled;
set role anon;
select public.test_ok(jsonb_array_length(public.sem_public()) = 1 and public.sem_public()->0->>'topic' = 'Ashıq tema' and public.sem_public()->0->'topic_tr'->>'en' = 'Open topic'
  and public.sem_public()->0->'who' = '["Биринши Муғаллим"]'::jsonb and public.sem_public()->0->>'at' = '10:00', 'sem public: a visitor sees date, time, trainer and topic; cancelled seminars are left out');
select public.test_ok(public.sem_public()::text !~* 'jas[ıi]r[ıi]n|Жасырын|guests|files|"id"|came|count', 'sem public: no attendance, guests, files or numbers');
select public.test_fails($$select public.sem_home()$$, 'sem public: the staff list stays closed');
rollback;
