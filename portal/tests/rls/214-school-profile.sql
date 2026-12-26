-- 214: saved versions of the school profile. Own empty database, invented people:
--   createdb kq_spr; psql -v ON_ERROR_STOP=1 -d kq_spr -f portal/tests/rls/214-school-profile.sql   (run from the repo root; prints PASS lines)
do $$ begin create role anon; exception when duplicate_object then null; end $$; do $$ begin create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth to public;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('t.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text); create table public.cns_staff (profile_id uuid);
insert into public.profiles values ('00000000-0000-0000-0000-0000000214a1', 'Admin Example', 'admin'), ('00000000-0000-0000-0000-0000000214c1', 'Counsellor Example', 'teacher'), ('00000000-0000-0000-0000-0000000214b1', 'Teacher Example', 'teacher');
insert into public.cns_staff values ('00000000-0000-0000-0000-0000000214c1');
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.cns_is() returns boolean language sql stable security definer as $$ select exists (select 1 from public.cns_staff where profile_id = auth.uid()) $$;
create function public.test_ok(b boolean, w text) returns text language plpgsql as $$ begin if b is not true then raise exception 'FAIL %', w; end if; return 'PASS ' || w; end $$;
create function public.test_fails(q text, w text) returns text language plpgsql as $$ begin begin execute q; exception when others then return 'PASS ' || w; end; raise exception 'FAIL %', w; end $$;
\i portal/sql/214-school-profile.sql
\i portal/sql/214-school-profile.sql
\pset tuples_only on
set role anon; select test_fails($$select public.spr_desk('list')$$, 'visitors: nothing');
set role authenticated;
select set_config('t.uid', '00000000-0000-0000-0000-0000000214b1', false); select test_fails($$select public.spr_desk('list')$$, 'a teacher: nothing');
select set_config('t.uid', '00000000-0000-0000-0000-0000000214c1', false);
select test_ok(jsonb_array_length(spr_desk('save', '{"year":"2026–2027","data":{"F":{"ceeb":"1"},"M":{"students":5},"extra":1}}') -> 'items') = 1, 'a counsellor saves');
select set_config('t.uid', '00000000-0000-0000-0000-0000000214a1', false);
select test_ok(x #>> '{item,by}' = 'Counsellor Example' and x #>> '{item,data,M,students}' = '5' and not (x #> '{item,data}') ? 'extra', 'an administrator opens it; only texts and numbers are kept') from (select spr_desk('get', jsonb_build_object('id', spr_desk('list') #> '{items,0,id}')) x) q;
select test_ok(spr_desk('get', '{"id":999}') -> 'item' = 'null'::jsonb, 'not there: nothing');
select test_fails($$select public.spr_desk('save', '{"year":"soon","data":{"F":{},"M":{}}}')$$, 'a wrong year is refused'); select test_fails($$select public.spr_desk('save', '{"year":"2026–2027","data":{}}')$$, 'an empty version is refused');
select test_fails($$select public.spr_desk('delete', '{"id":1}')$$, 'no deleting'); select test_fails($$select * from public.spr_versions$$, 'the table itself is closed');
