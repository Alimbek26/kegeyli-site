-- 39: blog posts published at once. Invented people only. Everything is rolled back at the end.
-- a1 admin · c1 class teacher of 10-U · d1 student in 10-U · d2 another student
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000039a1', 'a39@x', '{"full_name":"Admin Mısal"}'),
  ('00000000-0000-0000-0000-0000000039c1', 'c39@x', '{"full_name":"Klass Mısal"}'),
  ('00000000-0000-0000-0000-0000000039d1', 'd39@x', '{"full_name":"Jazıwshı Mısalova"}'),
  ('00000000-0000-0000-0000-0000000039d2', 'd39b@x', '{"full_name":"Oqıwshı Mısalov"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000039a1';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000000039c1';
update public.profiles set role = 'student' where id in ('00000000-0000-0000-0000-0000000039d1', '00000000-0000-0000-0000-0000000039d2');
insert into public.academic_years (id, starts_on, ends_on, is_current) values ('2039/2040', '2039-09-02', '2040-05-25', false) on conflict do nothing;
insert into public.classes (year_id, name, grade, letter) values ('2039/2040', '10-U', 10, 'U');
insert into public.students (full_name, admission_year, current_class_id, profile_id, import_key) values
  ('Jazıwshı Mısalova', 2037, (select id from public.classes where name = '10-U'), '00000000-0000-0000-0000-0000000039d1', 't39:1');
insert into public.teacher_classes (profile_id, class_id, role) values ('00000000-0000-0000-0000-0000000039c1', (select id from public.classes where name = '10-U'), 'head');
update public.blog_settings set instant = true;
select public.test_ok(public.blog_instant(), 'publishing at once is on by default');

-- a student sends a post: it is on the website straight away, with name and class
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000039d1', true);
insert into public.blog_posts (title, body, category, status) values ('Bizdiń sayaxat', 'Tekst.', 'life', 'submitted');
select public.test_ok((select status = 'published' and published_at is not null and author_name = 'Jazıwshı Mısalova' and author_class = '10-U' and author_role = 'student'
  from public.blog_posts where title = 'Bizdiń sayaxat'), 'a sent post is published at once with the author''s name and class');
insert into public.blog_posts (title, body, status) values ('Qaralama mısal', 'Tekst.', 'draft');
select public.test_ok((select status = 'draft' from public.blog_posts where title = 'Qaralama mısal'), 'a draft stays a draft');
update public.blog_posts set likes = 50, featured = true where title = 'Bizdiń sayaxat';
select public.test_ok((select likes = 0 and not featured from public.blog_posts where title = 'Bizdiń sayaxat'), 'the author still cannot add likes or feature the post');
set role anon;
select public.test_ok((select public.blog_public_list() @> '[{"title":"Bizdiń sayaxat"}]'::jsonb), 'the website lists it');
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000039d2', true);
select public.test_ok((select count(*) = 1 from public.blog_posts where title = 'Bizdiń sayaxat'), 'another student sees it in the portal');
reset role;
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'blog_new' and user_id = '00000000-0000-0000-0000-0000000039c1'), 'the class teacher is told about the new post');
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'blog_new' and user_id = '00000000-0000-0000-0000-0000000039a1'), 'the admin is told too');
select public.test_ok((select count(*) = 0 from public.notifications where kind = 'blog_new' and user_id = '00000000-0000-0000-0000-0000000039d2'), 'other students are not told');

-- the author edits the published post: it stays published
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000039d1', true);
update public.blog_posts set body = 'Jańa tekst.' where title = 'Bizdiń sayaxat';
select public.test_ok((select status = 'published' and body = 'Jańa tekst.' from public.blog_posts where title = 'Bizdiń sayaxat'), 'an edited post stays published');

-- the class teacher hides it: editing does not bring it back, it waits for a teacher
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000039c1', true);
select public.blog_review((select id from public.blog_posts where title = 'Bizdiń sayaxat'), 'hide', 'Tekseremiz');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000039d1', true);
update public.blog_posts set body = 'Taǵı ózgertildi.', status = 'submitted' where title = 'Bizdiń sayaxat';
select public.test_ok((select status = 'submitted' from public.blog_posts where title = 'Bizdiń sayaxat'), 'a hidden post, once edited, waits for a teacher (not published again by itself)');

-- only the admin switches the setting; with it off, posts wait for a teacher again
with u as (update public.blog_settings set instant = false returning 1) select public.test_ok((select count(*) = 0 from u), 'a student cannot change the setting');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000039a1', true);
update public.blog_settings set instant = false;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000039d1', true);
insert into public.blog_posts (title, body, status) values ('Tekseriwli mısal', 'Tekst.', 'submitted');
select public.test_ok((select status = 'submitted' from public.blog_posts where title = 'Tekseriwli mısal'), 'with "checked first", a sent post waits for a teacher');
set role anon;
select public.test_fails($$select * from public.blog_settings$$, 'visitors cannot read the settings table');
select public.test_fails($$select public.blog_publish_now()$$, 'nobody can call the trigger function directly');
reset role;
rollback;
