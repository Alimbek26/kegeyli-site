-- 180: incoming letters part 2. Invented people only; rolled back. a1 admin, b1 teacher with a task, e1 deputy director, c1 teacher.
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) select ('00000000-0000-0000-0000-0000000180' || x)::uuid, x || '180@x', jsonb_build_object('full_name', x) from unnest(array['a1','b1','c1','e1']) x;
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000180a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000180b1', '00000000-0000-0000-0000-0000000180c1', '00000000-0000-0000-0000-0000000180e1');
insert into public.teachers (slug, full_name, profile_id) values ('t180-b', 'Juwapker Bahadır', '00000000-0000-0000-0000-0000000180b1'),
  ('t180-c', 'Basqa Ǵayrat', '00000000-0000-0000-0000-0000000180c1');
insert into public.teachers (slug, full_name, profile_id, task_level) values ('t180-e', 'Orınbasar Erkin', '00000000-0000-0000-0000-0000000180e1', 'deputy');
delete from public.notifications where kind like 'task_ix%';
update public.ix_settings set remind = true, digest_on = null;
create temp table ids (k text primary key, v bigint); grant all on ids to authenticated;
create function pg_temp.me(x text) returns void language sql as $$ select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000180' || x, true) $$;
set role authenticated;

select pg_temp.me('e1');
select public.test_ok(public.ix_role() = 'office', 'ix180: a deputy director is office');
insert into ids select 'l1', (public.ix_save(jsonb_build_object('sender', 'Agentlik (oylap tabılǵan)', 'sender_no', '01-180', 'title', 'Esabat soraw', 'kind', 'request',
  'body', 'Tolıq tekst: isitiw sistemasın tekseriw kerek.', 'dates', jsonb_build_array(jsonb_build_object('d', (current_date + 30)::text, 'what', 'Sabaqlar')),
  'tasks', jsonb_build_array(jsonb_build_object('text', 'Erteń', 'who_slug', 't180-b', 'due_on', (current_date + 1)::text),
                             jsonb_build_object('text', 'Búgin', 'who_slug', 't180-b', 'due_on', current_date::text),
                             jsonb_build_object('text', 'Keshikken', 'who_slug', 't180-b', 'due_on', (current_date - 3)::text)))) ->> 'id')::bigint;
select public.test_ok((select (l ->> 'reply_needed')::boolean and l ->> 'body' like 'Tolıq tekst%' from jsonb_array_elements(public.ix_home() -> 'letters') l where (l ->> 'id')::bigint = (select v from ids where k = 'l1')),
  'ix180: a request needs an answer by itself; the full text is kept');
select public.test_ok(public.ix_reply((select v from ids where k = 'l1'), '{"on":"2000-01-02","no":"15","note":"jiberildi"}') ->> 'reply_no' = '15', 'ix180: the answer is recorded');
select public.test_fails($$select public.ix_reply((select v from ids where k = 'l1'), '{"on":"2999-01-01"}')$$, 'ix180: no answer in the future');
select public.test_fails($$select public.ix_settings_set('claude-haiku-5-5', 5, 1, false)$$, 'ix180: a deputy cannot change the settings');

select pg_temp.me('c1');
select public.test_fails($$select public.ix_reply((select v from ids where k = 'l1'), '{"on":null}')$$, 'ix180: a teacher cannot record an answer');
select public.test_ok(jsonb_array_length(public.ix_calendar(current_date - 10, current_date + 390)) = 0, 'ix180: a teacher without a task sees no letter dates');
select pg_temp.me('b1');
select public.test_ok((select count(*) = 4 from jsonb_array_elements(public.ix_calendar(current_date - 10, current_date + 390)) x), 'ix180: the doer sees the letter date and own deadlines in the calendar');
select public.test_ok((select bool_and(l ->> 'reply_note' is null) from jsonb_array_elements(public.ix_home() -> 'letters') l), 'ix180: the doer does not see the answer note');

reset role;
select public.test_ok((public.ix_remind() ->> 'late')::int = 1, 'ix180: reminders sent');
select public.test_ok((select count(*) = 3 from public.notifications where user_id = '00000000-0000-0000-0000-0000000180b1' and kind = 'task_ix_due'), 'ix180: tomorrow, today and late: one notice each');
select public.test_ok((select count(*) >= 2 from public.notifications where kind = 'task_ix_digest'), 'ix180: the office gets one list each (admin, deputy)');
select public.ix_remind();
select public.test_ok((select count(*) = 3 from public.notifications where user_id = '00000000-0000-0000-0000-0000000180b1' and kind = 'task_ix_due')
  and (select count(*) from public.notifications where kind = 'task_ix_digest' and user_id = '00000000-0000-0000-0000-0000000180e1') = 1, 'ix180: running again tells nobody twice');
update public.ix_settings set remind = false;
select public.test_ok((public.ix_remind() ->> 'off')::boolean, 'ix180: the switch turns reminders off');
select public.test_ok((public.ord_file('00000000-0000-0000-0000-0000000180e1', null) ->> 'upload')::boolean, 'ix180: a deputy may upload letter pages');
rollback;
