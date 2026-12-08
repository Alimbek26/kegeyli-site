-- 37: school blog. Invented people only. Everything is rolled back at the end.
-- a1 admin · c1 class teacher of 10-T · c2 another teacher · d1 student in 10-T · d2 another student
begin;
reset role;
-- these checks are about the "teacher approves first" way (sql/39 can switch that off)
do $$ begin if to_regclass('public.blog_settings') is not null then update public.blog_settings set instant = false; end if; end $$;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000037a1', 'a37@x', '{"full_name":"Admin Sınaq"}'),
  ('00000000-0000-0000-0000-0000000037c1', 'c37@x', '{"full_name":"Klass Basshısı"}'),
  ('00000000-0000-0000-0000-0000000037c2', 'c37b@x', '{"full_name":"Basqa Muǵallim"}'),
  ('00000000-0000-0000-0000-0000000037d1', 'd37@x', '{"full_name":"Jazıwshı Testova"}'),
  ('00000000-0000-0000-0000-0000000037d2', 'd37b@x', '{"full_name":"Basqa Oqıwshı"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000037a1';
update public.profiles set role = 'teacher' where id in ('00000000-0000-0000-0000-0000000037c1', '00000000-0000-0000-0000-0000000037c2');
update public.profiles set role = 'student' where id in ('00000000-0000-0000-0000-0000000037d1', '00000000-0000-0000-0000-0000000037d2');
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2037/2038', '2037-09-02', '2038-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2037/2038', '10-T', 10, 'T');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key) values
  ('Jazıwshı Testova', 2035, (select id from public.classes where name = '10-T'), '00000000-0000-0000-0000-0000000037d1', 't37:1');
insert into public.teacher_classes (profile_id, class_id, role) values ('00000000-0000-0000-0000-0000000037c1', (select id from public.classes where name = '10-T'), 'head');

-- the student writes a draft, then sends it for review
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000037d1', true);
insert into public.blog_posts (title, body, category, tags, status) values ('Bizdiń mektep olimpiadası!', 'Birinshi abzac.', 'olympiad', array['#Matematika', 'matematika', ' Olimpiada '], 'published');
select public.test_ok((select status = 'submitted' and slug ~ '^bizdin-mektep-olimpiadasi-[0-9]+$' and tags = array['matematika', 'olimpiada']
  from public.blog_posts where title like 'Bizdiń%'), 'a student cannot publish directly; readable address and clean tags');
update public.blog_posts set status = 'published', likes = 999, featured = true where title like 'Bizdiń%';
select public.test_ok((select status = 'submitted' and likes = 0 and not featured from public.blog_posts where title like 'Bizdiń%'),
  'the author cannot publish, add likes or feature the post by editing it');
select public.test_fails($$select public.blog_review((select id from public.blog_posts where title like 'Bizdiń%'), 'publish')$$, 'the author cannot approve their own post');

-- another teacher sees nothing; another student sees nothing yet
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000037c2', true);
select public.test_ok((select count(*) = 0 from public.blog_posts), 'a teacher who is not the class teacher does not see the waiting post');
select public.test_fails($$select public.blog_review((select id from public.blog_posts limit 1), 'publish')$$, 'and cannot approve it');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000037d2', true);
select public.test_ok((select count(*) = 0 from public.blog_posts), 'another student does not see a post that is not published');

-- the class teacher returns it with a note, the student fixes it, the class teacher approves
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000037c1', true);
select public.test_ok((select count(*) = 1 from public.blog_posts), 'the class teacher sees the post waiting for review');
reset role;
select public.test_ok((select count(*) >= 1 from public.notifications where kind = 'blog_review' and user_id = '00000000-0000-0000-0000-0000000037c1'), 'the class teacher got a notification');
select public.test_ok((select count(*) = 0 from public.notifications where kind = 'blog_review' and user_id = '00000000-0000-0000-0000-0000000037c2'), 'another teacher got no notification');
set role authenticated;
select public.test_fails($$select public.blog_review((select id from public.blog_posts limit 1), 'return', '')$$, 'returning a post needs a note');
select public.blog_review((select id from public.blog_posts limit 1), 'return', 'Atamanı qısqartıń.');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000037d1', true);
select public.test_ok((select status = 'rejected' and review_note = 'Atamanı qısqartıń.' from public.blog_posts), 'the student sees the post returned with the note');
update public.blog_posts set title = 'Olimpiada kúni', status = 'submitted';
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000037c1', true);
select public.blog_review((select id from public.blog_posts limit 1), 'publish');
select public.test_ok((select status = 'published' and published_at is not null and author_name = 'Jazıwshı Testova' and author_class = '10-T' and author_role = 'student'
  from public.blog_posts), 'the class teacher approves: published with the author''s name and class');
select public.test_fails($$select public.blog_review((select id from public.blog_posts limit 1), 'feature')$$, 'only the admin can feature a post');

-- the website (anyone): list, post, like once per browser, comment waits for approval
set role anon;
select public.test_ok((select jsonb_array_length(public.blog_public_list()) = 1 and public.blog_public_list() -> 0 ->> 'author' = 'Jazıwshı Testova'
  and not (public.blog_public_list() -> 0 ? 'body')), 'the website lists the approved post (without the text)');
select public.test_ok((select (public.blog_public_post((select public.blog_public_list() -> 0 ->> 'slug')) ->> 'body') = 'Birinshi abzac.'), 'the website opens the post');
select public.test_ok(public.blog_like((public.blog_public_list() -> 0 ->> 'id')::bigint, 'browser-token-aaaaaaaa') = 1
  and public.blog_like((public.blog_public_list() -> 0 ->> 'id')::bigint, 'browser-token-aaaaaaaa') = 1
  and public.blog_like((public.blog_public_list() -> 0 ->> 'id')::bigint, 'browser-token-bbbbbbbb') = 2, 'one like per browser');
select public.test_ok(public.blog_like((public.blog_public_list() -> 0 ->> 'id')::bigint, 'browser-token-aaaaaaaa', false) = 1, 'a like can be taken back');
select public.blog_comment((public.blog_public_list() -> 0 ->> 'id')::bigint, 'Ata-ana', 'Júdá jaqsı jazılǵan!', 'browser-token-cccccccc');
select public.test_ok((select jsonb_array_length(public.blog_public_post((select public.blog_public_list() -> 0 ->> 'slug')) -> 'comments') = 0), 'a new comment is not shown before approval');
select public.test_fails($$select count(*) from public.blog_posts$$, 'visitors cannot read the posts table directly');
select public.test_fails($$select count(*) from public.blog_comments$$, 'visitors cannot read comments directly');
select public.test_fails($$select public.blog_comment(1, 'X', 'too short name', 'browser-token-dddddddd')$$, 'a comment needs a real name');

-- the class teacher approves the comment
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000037c1', true);
select public.blog_comment_review((select id from public.blog_comments limit 1), 'approve');
set role anon;
select public.test_ok((select jsonb_array_length(public.blog_public_post((select public.blog_public_list() -> 0 ->> 'slug')) -> 'comments') = 1), 'an approved comment shows on the website');

-- editing a published post takes it off the website until approved again
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000037d1', true);
update public.blog_posts set body = 'Ózgertilgen tekst.';
set role anon;
select public.test_ok((select jsonb_array_length(public.blog_public_list()) = 0), 'an edited published post waits for approval again');

-- staff post: the admin approves; the admin may publish their own
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000037c2', true);
insert into public.blog_posts (title, body, status) values ('Muǵallim jazbası', 'Tekst', 'submitted');
select public.test_fails($$select public.blog_review((select id from public.blog_posts where title = 'Muǵallim jazbası'), 'publish')$$, 'a teacher cannot publish their own post');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000037a1', true);
select public.blog_review((select id from public.blog_posts where title = 'Muǵallim jazbası'), 'publish');
insert into public.blog_posts (title, body, status) values ('Admin jańalıǵı', 'Tekst', 'draft');
select public.blog_review((select id from public.blog_posts where title = 'Admin jańalıǵı'), 'publish');
select public.test_ok((select count(*) = 2 from public.blog_posts where status = 'published' and author_role in ('teacher', 'admin')), 'the admin approves staff posts and may publish their own');
select public.blog_review((select id from public.blog_posts where title = 'Admin jańalıǵı'), 'feature');
select public.test_ok((select featured from public.blog_posts where title = 'Admin jańalıǵı'), 'the admin can feature a post');
rollback;
