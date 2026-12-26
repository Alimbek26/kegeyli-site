-- 213: reviews chosen for the home page. Own empty database; begins with the whole test of 204 (reviews 1-3 published, 4 hidden, invented people):
--   createdb kq_rvh; psql -v ON_ERROR_STOP=1 -d kq_rvh -f portal/tests/rls/213-reviews-home.sql   (run from the repo root; prints PASS lines)
\i portal/tests/rls/204-reviews.sql
\i portal/sql/213-reviews-home.sql
\i portal/sql/213-reviews-home.sql
insert into public.rv_reviews (kind, name, stars, body, status) values ('parent', 'Fifth Example', 5, 'A fifth review, published.', 'shown'), ('parent', 'Sixth Example', 5, 'A sixth review, waiting.', 'new');
select set_config('t.five', (select id::text from public.rv_reviews where name = 'Fifth Example'), false), set_config('t.six', (select id::text from public.rv_reviews where name = 'Sixth Example'), false);
create function public.home(p_id text, p_on boolean default true) returns text language sql as $$ select coalesce(x ->> 'error', 'ok') from public.rv_desk('home', jsonb_build_object('id', p_id, 'on', p_on)) x $$;

set role anon;
select test_ok(rv_public() -> 'home' = '[]'::jsonb and jsonb_array_length(rv_public(3) -> 'items') = 3, 'nobody chosen: the website gets the newest as before');
select test_fails($$select public.rv_desk('home', '{"id":1,"on":true}')$$, 'visitors cannot choose');
set role authenticated;
select set_config('t.uid', '00000000-0000-0000-0000-0000000203b1', false);
select test_fails($$select public.rv_desk('home', '{"id":1,"on":true}')$$, 'a teacher cannot choose');
select set_config('t.uid', '00000000-0000-0000-0000-0000000203a1', false);
select test_ok(home('4') = 'notshown' and home(current_setting('t.six')) = 'notshown' and home('999') = 'found', 'only published reviews');
select test_ok(home('2') = 'ok', 'first'); select test_ok(home('1') = 'ok', 'second'); select test_ok(home('3') = 'ok', 'third');
select test_ok(home(current_setting('t.five')) = 'three' and home('1') = 'ok', 'never four; pressing twice is not an error');
set role anon;
select test_ok(jsonb_path_query_array(p, '$.home[*].id') = '[2,1,3]' and p ->> 'n' = '4' and p ->> 'avg' = '4.0' and p::text !~ '(token|decided|home_at|Admin)', 'the website: in the order chosen; number and average count every review; nothing private') from (select rv_public(1) p) x;
set role authenticated;
select test_ok((rv_desk('hide', '{"id":1,"reason":"private"}') ->> 'ok')::boolean and (rv_desk('show', '{"id":1}') ->> 'ok')::boolean, 'taken off and published again');
select test_ok((select count(*) from jsonb_array_elements(rv_desk('list') -> 'items') x where (x ->> 'home')::boolean) = 2, 'taking a review off the website takes it off the home page');
select test_ok(home('2', false) = 'ok' and home(current_setting('t.five')) = 'ok', 'one off, another on');
select test_ok((rv_desk('reply', '{"id":3,"text":"Thanks"}') ->> 'ok')::boolean and rv_desk('delete', '{"id":3}') ->> 'error' = 'hidefirst', 'the other buttons work as before');
reset role;
