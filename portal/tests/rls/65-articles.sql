-- 65: articles. Invented people only. Everything is rolled back at the end.
-- a1 admin · c1 teacher · d1 student (no permission) · d2 student the admin lets write
begin;
reset role;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000065a1', 'a65@x', '{"full_name":"Admin Sınaq"}'),
  ('00000000-0000-0000-0000-0000000065c1', 'c65@x', '{"full_name":"Muǵallim Sınaqova"}'),
  ('00000000-0000-0000-0000-0000000065d1', 'd65@x', '{"full_name":"Oqıwshı Bir"}'),
  ('00000000-0000-0000-0000-0000000065d2', 'd65b@x', '{"full_name":"Oqıwshı Eki"}');
update public.profiles set role = 'admin' where id = '00000000-0000-0000-0000-0000000065a1';
update public.profiles set role = 'teacher' where id = '00000000-0000-0000-0000-0000000065c1';
update public.profiles set role = 'student' where id in ('00000000-0000-0000-0000-0000000065d1', '00000000-0000-0000-0000-0000000065d2');

-- a teacher writes and sends; cannot publish, feature or add views by herself
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000065c1', true);
insert into public.articles (title, summary, body, category, audience, tags, status) values ('IELTS-ke tayarlıq!', 'Qısqa.', 'Tekst.', 'exams', 'g9_11', array['#IELTS', 'ielts'], 'published');
select public.test_ok((select status = 'submitted' and slug ~ '^ielts-ke-tayarliq-[0-9]+$' and tags = array['ielts'] from public.articles where title like 'IELTS%'),
  'articles: a teacher cannot publish directly; clean address and tags');
update public.articles set status = 'published', views = 999, featured = true, useful_yes = 50 where title like 'IELTS%';
select public.test_ok((select status = 'submitted' and views = 0 and not featured and useful_yes = 0 from public.articles where title like 'IELTS%'),
  'articles: the author cannot publish, feature or add counts by editing');
select public.test_fails($$select public.art_review((select id from public.articles where title like 'IELTS%'), 'publish', null)$$, 'articles: a teacher cannot approve');
select public.test_ok((select jsonb_array_length(public.art_public_list()) = 0), 'articles: nothing on the website before approval');

-- a student without permission cannot write
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000065d1', true);
select public.test_fails($$insert into public.articles (title, body) values ('Meniń maqalam', 'x')$$, 'articles: a student cannot write without permission');
select public.test_ok((select count(*) = 0 from public.articles), 'articles: a student cannot see articles in review');
select public.test_fails($$insert into public.article_writers (profile_id) values ('00000000-0000-0000-0000-0000000065d1')$$, 'articles: a student cannot give himself permission');

-- the admin: notice, return needs a note, publish, feature, lets a student write
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000065a1', true);
reset role;
select public.test_ok((select count(*) = 1 from public.notifications where kind = 'blog_art_review' and user_id = '00000000-0000-0000-0000-0000000065a1'), 'articles: the admin gets a notice');
set role authenticated;
select public.test_fails($$select public.art_review((select id from public.articles where title like 'IELTS%'), 'return', '')$$, 'articles: returning needs a note');
select public.art_review((select id from public.articles where title like 'IELTS%'), 'publish', null);
select public.art_review((select id from public.articles where title like 'IELTS%'), 'feature', null);
select public.test_ok((select status = 'published' and featured and author_name = 'Muǵallim Sınaqova' from public.articles where title like 'IELTS%'), 'articles: the admin publishes and features');
insert into public.article_writers (profile_id, added_by) values ('00000000-0000-0000-0000-0000000065d2', '00000000-0000-0000-0000-0000000065a1');

-- the allowed student can write; editing a published article sends it back
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000065d2', true);
insert into public.articles (title, body, category) values ('Shet elde oqıw tájiriybem', 'Tekst.', 'abroad');
select public.test_ok((select count(*) = 1 from public.articles where title like 'Shet elde%'), 'articles: a student the admin allowed can write');
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000065c1', true);
update public.articles set body = 'Jańa tekst.' where title like 'IELTS%';
select public.test_ok((select status = 'submitted' from public.articles where title like 'IELTS%'), 'articles: an edited published article goes back for review');
reset role;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000065a1', true);
set role authenticated;
select public.art_review((select id from public.articles where title like 'IELTS%'), 'publish', null);

-- visitors: list, read (counts a view), vote once per browser
reset role;
select id as aid, slug as aslug from public.articles where title like 'IELTS%' \gset
set role anon;
select public.test_ok((select jsonb_array_length(public.art_public_list()) = 1), 'articles: the website lists published articles only');
select public.test_ok((select (public.art_public_get(:'aslug') ->> 'views')::int = 1), 'articles: reading counts a view');
select public.art_vote(:aid, 'tokentokentoken1234', true);
select public.test_ok((select (public.art_vote(:aid, 'tokentokentoken1234', false) ->> 'no')::int = 1
  and (public.art_public_get(:'aslug') ->> 'yes')::int = 0), 'articles: one answer per browser, can be changed');
select public.test_fails($$select * from public.articles$$, 'articles: visitors cannot read the table');
select public.test_fails($$select * from public.article_votes$$, 'articles: visitors cannot read votes');
reset role;
rollback;
