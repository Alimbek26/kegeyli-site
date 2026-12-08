-- 38: forum on the website. Invented people only. Everything is rolled back at the end.
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000038a1', 'a38@x', '{"full_name":"Admin Sınaq"}'),
  ('00000000-0000-0000-0000-0000000038c1', 'c38@x', '{"full_name":"Muǵallim Sınaq"}'),
  ('00000000-0000-0000-0000-0000000038d1', 'd38@x', '{"full_name":"Oqıwshı Testova"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000038a1';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000000038c1';
update public.profiles set role = 'student', class_name = '10-T' where id = '00000000-0000-0000-0000-0000000038d1';
update public.forum_settings set guest_mode = 'instant';

-- a student starts a topic in the portal (still works, no guest fields sneak in)
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000038d1', true);
insert into public.forum_threads (category_id, title, guest_name) values ((select id from public.forum_categories where slug = 'study'), 'Matematikadan járdem kerek', 'Teacher Fake');
insert into public.forum_posts (thread_id, body, is_first, guest_name) values ((select id from public.forum_threads where title = 'Matematikadan járdem kerek'), 'Kvadrat teńlemeni qalay sheshemiz?', true, 'Teacher Fake');
select public.test_ok((select author_id is not null and guest_name is null from public.forum_threads where title = 'Matematikadan járdem kerek')
  and (select guest_name is null from public.forum_posts where body like 'Kvadrat%'), 'portal posts still work and cannot fake a guest name');

-- ids for the steps below (visitors cannot read the tables themselves)
reset role;
select set_config('t.th', (select id::text from public.forum_threads where title = 'Matematikadan járdem kerek'), true);
-- the website reads everything, with the author's name and class
set role anon;
select public.test_ok((select (public.forum_public_home() -> 'stats' ->> 'threads')::int >= 1), 'the website reads the forum overview');
select public.test_ok((select public.forum_public_threads('study') -> 0 -> 'who' ->> 'name' = 'Oqıwshı Testova' and public.forum_public_threads('study') -> 0 -> 'who' ->> 'cls' = '10-T'),
  'topics show the student''s name and class');
select public.test_ok((select jsonb_array_length(public.forum_public_threads(null, 'kvadrat')) = 1), 'search finds words in the text');

-- a guest answers and starts a topic from the website: shown at once, marked as guest
select public.forum_guest_reply(current_setting('t.th')::bigint, 'Diskriminanttı tabıń: D = b² − 4ac.', 'Aziz', '11-A', 'guest-token-aaaaaaaaaaaa');
select public.test_ok((select jsonb_array_length(public.forum_public_thread(current_setting('t.th')::bigint) -> 'posts') = 2
  and public.forum_public_thread(current_setting('t.th')::bigint) -> 'posts' -> 1 -> 'who' ->> 'role' = 'guest'), 'a guest answer shows at once, marked as a website guest');
select public.forum_guest_thread('ideas', 'Mektepte robot klubı', 'Robot klubın ashsaq boladı ma?', 'Dilnaz', '9-B', 'guest-token-bbbbbbbbbbbb');
select public.test_ok((select jsonb_array_length(public.forum_public_threads('ideas')) = 1), 'a guest can start a topic');
reset role;
select set_config('t.robot', (select id::text from public.forum_threads where title = 'Mektepte robot klubı'), true);
select set_config('t.disk', (select id::text from public.forum_posts where body like 'Diskriminant%'), true);
set role anon;
select public.test_fails($$select public.forum_guest_thread('news', 'Jalǵan jańalıq', 'Tekst', 'X Y', null, 'guest-token-cccccccccccc')$$, 'guests cannot start topics in teacher-only categories');
select public.test_fails($$select public.forum_guest_reply(1, 'Meniń nomerim +998 90 123 45 67', 'Ali', null, 'guest-token-dddddddddddd')$$, 'phone numbers are refused');
select public.test_fails($$select public.forum_guest_reply((select (public.forum_public_threads('study') -> 0 ->> 'id')::bigint), 'you are a bitch', 'Ali', null, 'guest-token-dddddddddddd')$$, 'rude words are refused');
select public.test_fails($$select public.forum_guest_reply((select (public.forum_public_threads('study') -> 0 ->> 'id')::bigint), 'https://a.uz https://b.uz https://c.uz', 'Ali', null, 'guest-token-dddddddddddd')$$, 'more than 2 links are refused');
select public.test_fails($$select public.forum_guest_reply(1, 'ok text', 'A', null, 'guest-token-dddddddddddd')$$, 'a name is needed');
select public.test_fails($$select count(*) from public.forum_threads$$, 'visitors cannot read the tables directly');
do $$ begin
  for i in 1..10 loop perform public.forum_guest_reply(current_setting('t.th')::bigint, 'Juwap ' || i, 'Spammer', null, 'guest-token-eeeeeeeeeeee'); end loop;
end $$;
select public.test_fails($$select public.forum_guest_reply(current_setting('t.th')::bigint, 'Juwap 11', 'Spammer', null, 'guest-token-eeeeeeeeeeee')$$, 'one browser can write at most 10 posts an hour');

-- likes: once per browser
select public.test_ok(public.forum_guest_like(current_setting('t.disk')::bigint, 'like-token-aaaaaaaaaaaa') = 1
  and public.forum_guest_like(current_setting('t.disk')::bigint, 'like-token-aaaaaaaaaaaa') = 1
  and public.forum_guest_like(current_setting('t.disk')::bigint, 'like-token-bbbbbbbbbbbb') = 2, 'one like per browser');

-- three reports from different browsers hide the post
reset role; select set_config('t.j1', (select id::text from public.forum_posts where body = 'Juwap 1'), true); set role anon;
select public.forum_guest_report(current_setting('t.j1')::bigint, 'spam', 'rep-token-aaaaaaaaaaaaa');
select public.forum_guest_report(current_setting('t.j1')::bigint, 'spam', 'rep-token-aaaaaaaaaaaaa');
reset role;
select public.test_ok((select not hidden from public.forum_posts where body = 'Juwap 1'), 'the same browser reporting twice counts once');
set role anon;
select public.forum_guest_report(current_setting('t.j1')::bigint, 'spam', 'rep-token-bbbbbbbbbbbbb');
select public.forum_guest_report(current_setting('t.j1')::bigint, 'spam', 'rep-token-ccccccccccccc');
reset role;
select public.test_ok((select hidden from public.forum_posts where body = 'Juwap 1'), 'three reports hide the post until staff look');

-- the teacher marks the best answer and hides a guest post in the portal
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000038c1', true);
update public.forum_threads set solved_post_id = current_setting('t.disk')::bigint where title = 'Matematikadan járdem kerek';
update public.forum_posts set hidden = true where body = 'Juwap 2';
set role anon;
select public.test_ok((select (public.forum_public_thread(current_setting('t.th')::bigint) ->> 'best')::bigint
  = current_setting('t.disk')::bigint), 'the best answer shows on the website');
select public.test_ok((select not (public.forum_public_thread(current_setting('t.th')::bigint)::text like '%Juwap 2%')), 'a post hidden in the portal disappears from the website');

-- the admin switch: approve first, then read-only
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000038c1', true);
update public.forum_settings set guest_mode = 'off';
select public.test_ok((select guest_mode = 'instant' from public.forum_settings), 'a teacher cannot change the switch');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000038a1', true);
update public.forum_settings set guest_mode = 'approve';
set role anon;
select public.test_ok((select (public.forum_guest_reply(current_setting('t.robot')::bigint, 'Men de qosılaman!', 'Bekzat', null, 'guest-token-ffffffffffff') ->> 'shown')::boolean = false)
  and (select not (public.forum_public_thread(current_setting('t.robot')::bigint)::text like '%Men de qosılaman%')), '"approve first": a guest post waits for a teacher');
reset role; update public.forum_settings set guest_mode = 'off'; set role anon;
select public.test_fails($$select public.forum_guest_reply(current_setting('t.robot')::bigint, 'Jáne bir', 'Bekzat', null, 'guest-token-ffffffffffff')$$, '"off": the website is read-only');
rollback;
