-- 203: reviews of the school. Invented people only. Own empty database with small stand-ins:
--   createdb kq_rv; psql -v ON_ERROR_STOP=1 -d kq_rv -f portal/tests/rls/203-reviews.sql   (run from the repo root; prints PASS lines)
do $$ begin create role anon; create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('t.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text);
create table public.notifications (id bigint generated always as identity, user_id uuid, kind text, title text, body text, link text, read_at timestamptz, created_at timestamptz default now());
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.is_staff() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role in ('admin', 'teacher')) $$;
create function public.cert_desk_admin() returns boolean language sql as $$ select false $$;
create function public.abs_admin() returns boolean language sql as $$ select false $$;
create function public.abs_my_classes() returns text[] language sql as $$ select '{}'::text[] $$;
create function public.abs_today() returns date language sql as $$ select (now() at time zone 'Asia/Tashkent')::date $$;
create function public.portfolio_staff(bigint) returns boolean language sql as $$ select false $$;
create function public.cert_clean(s text, n int) returns text language sql as $$ select left(btrim(regexp_replace(coalesce(s, ''), '\s+', ' ', 'g')), n) $$;
create function public.forum_text_problem(p text) returns text language sql as $$ select case when p ~ '\m\d{2}[\s.-]?\d{3}[\s.-]?\d{2}[\s.-]?\d{2}\M' then 'phone' when p ~* 'fuck' then 'words' end $$;
create function public.sd_feature(p_kind text, p_name text) returns text language sql as $$ select case when p_name ~ '^assistant_' then 'website' else 'other' end $$;
create table public.abs_requests (status text, class text); create table public.portfolio_items (status text, confirmer_id uuid, student_id bigint);
create table public.issued_certs (status text, deleted_at timestamptz, stamp_req_at timestamptz); create table public.tp_questions (status text, subject text);
create table public.tp_reviewers (profile_id uuid, subject text); create table public.staff_reports (status text, author_id uuid, reviewer_id uuid);
create table public.ik_requests (status text); create table public.gx_accounts (status text);
\i portal/sql/203-reviews.sql
\i portal/sql/203-reviews.sql
create function public.test_ok(c boolean, l text) returns void language plpgsql as $$ begin if coalesce(c, false) then raise warning 'PASS  %', l; else raise exception 'FAIL  %', l; end if; end $$;
create function public.test_fails(s text, l text) returns void language plpgsql as $$ begin begin execute s; exception when others then raise warning 'PASS  %', l; return; end; raise exception 'FAIL  % (allowed)', l; end $$;
insert into public.profiles values ('00000000-0000-0000-0000-0000000203a1', 'Admin Example', 'admin'), ('00000000-0000-0000-0000-0000000203b1', 'Teacher Example', 'teacher');
create function public.try(p jsonb, tok text default 'device-aaaaaaaaaaaa') returns text language sql as $$
  select coalesce(x ->> 'error', 'ok') from public.rv_add('{"kind":"parent","name":"Aygul Example","stars":5,"body":"A good school, thank you."}'::jsonb || p, tok) x $$;

set role anon;
select test_ok(try('{"stars":0}') = 'stars' and try('{"stars":"5.5"}') = 'stars' and try('{"stars":6}') = 'stars', 'stars 1-5 only');
select test_ok(try('{"kind":"king"}') = 'kind' and try('{"name":"1"}') = 'name' and try('{"name":"123"}') = 'name', 'kind and name are checked');
select test_ok(try('{"kind":"student","name":"Bekzat Surname","detail":9}') = 'first', 'a student gives the first name only');
select test_ok(try('{"kind":"student","name":"Bekzat"}') = 'grade' and try('{"kind":"student","name":"Bekzat","detail":12}') = 'grade', 'a student gives the grade');
select test_ok(try('{"body":"short"}') = 'short' and try(jsonb_build_object('body', repeat('long ', 220))) = 'long', 'length of the text');
select test_ok(try('{"body":"call me at 90 123 45 67 please"}') = 'phone' and try('{"body":"see https://example.com now"}') = 'links' and try('{"body":"this is fuck all"}') = 'polite', 'phone numbers, links and bad words are refused');
select test_ok(try('{"website":"x"}') = 'ok' and try('{}', 'x') = 'form', 'robots and pages without a device mark');
select test_ok(try('{"stars":2,"body":"The canteen is too small for us."}') = 'ok' and try('{}') = 'ok' and try('{}') = 'ok' and try('{"kind":"student","name":"Bekzat","detail":9,"stars":4,"body":"I like the maths lessons."}') = 'ok', 'reviews are accepted; pressing twice is not an error');
select test_ok(try('{"body":"One more from this phone"}') = 'limit' and try('{"body":"From another phone, a guest","kind":"guest","stars":4}', 'device-bbbbbbbbbbbb') = 'ok', 'three a day from one device');
select test_ok((rv_public() ->> 'n')::int = 0 and rv_public() -> 'items' = '[]'::jsonb, 'nothing is public before it is checked');
select test_fails('select * from public.rv_reviews', 'visitors cannot read the table');
select test_fails($$insert into public.rv_reviews (kind, name, stars, body) values ('guest', 'xx', 5, 'direct writing')$$, 'visitors cannot write into the table');
select test_fails($$select public.rv_desk('list')$$, 'visitors cannot open the desk');
set role authenticated;
select set_config('t.uid', '00000000-0000-0000-0000-0000000203b1', false);
select test_fails($$select public.rv_desk('list')$$, 'a teacher cannot open the desk');
select test_ok((menu_counts() ->> 'reviews')::int = 0, 'a teacher has no number');
select set_config('t.uid', '00000000-0000-0000-0000-0000000203a1', false);
select test_ok(jsonb_array_length(rv_desk('list') -> 'items') = 4 and (menu_counts() ->> 'reviews')::int = 4 and rv_desk('list')::text !~ 'token', 'the administrator sees four waiting, no device mark');
select test_ok(rv_desk('hide', '{"id":1}') ->> 'error' = 'reason' and rv_desk('hide', '{"id":1,"reason":"negative"}') ->> 'error' = 'reason', 'criticism is not a reason for hiding');
select test_ok((rv_desk('show', '{"id":1}') ->> 'ok')::boolean and (rv_desk('show', '{"id":2}') ->> 'ok')::boolean and (rv_desk('show', '{"id":3}') ->> 'ok')::boolean and (rv_desk('hide', '{"id":4,"reason":"spam"}') ->> 'ok')::boolean, 'publish and hide');
select test_ok((rv_desk('reply', '{"id":1,"text":"Thank you, a new canteen is planned."}') ->> 'ok')::boolean, 'reply');
select test_ok(rv_desk('delete', '{"id":1}') ->> 'error' = 'hidefirst' and rv_desk('show', '{"id":99}') ->> 'error' = 'found', 'a published review cannot be deleted by one press');
set role anon;
select test_ok(p ->> 'n' = '3' and p ->> 'avg' = '3.7' and p -> 'dist' = '[0,1,0,1,1]' and jsonb_array_length(p -> 'items') = 3 and p -> 'items' -> 2 ->> 'reply' like 'Thank you%'
  and p::text !~ '(token|decided|Admin)', 'the website: numbers, reviews and the reply, nothing private') from (select rv_public() p) x;
select test_ok(jsonb_array_length(rv_public(2) -> 'items') = 2 and rv_public(2) ->> 'n' = '3', 'the home page asks for fewer');
reset role;
select test_ok(count(*) = 1 and bool_and(title !~ 'Example|canteen'), 'one notice, without a name or the text') from public.notifications;
select test_ok(pg_get_functiondef('public.sd_feature(text,text)'::regprocedure) like '%^(assistant_|rv_)%', 'storage dashboard knows the table');
