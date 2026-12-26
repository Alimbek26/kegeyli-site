-- 206: lines for the training of Kitap. Invented people only. Own empty database with small stand-ins:
--   createdb kq_kt; psql -v ON_ERROR_STOP=1 -d kq_kt -f portal/tests/rls/206-kitap-lines.sql   (run from the repo root; prints PASS lines)
do $$ begin create role anon; create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('t.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, role text);
create function public.is_staff() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role in ('admin', 'teacher')) $$;
create function public.sd_feature(p_kind text, p_name text) returns text language sql as $$ select case when p_name ~ '^(assistant_|sn_|rv_)' then 'website' else 'other' end $$;
\i portal/sql/206-kitap-lines.sql
\i portal/sql/206-kitap-lines.sql
create function public.test_ok(c boolean, l text) returns void language plpgsql as $$ begin if coalesce(c, false) then raise warning 'PASS  %', l; else raise exception 'FAIL  %', l; end if; end $$;
create function public.test_fails(s text, l text) returns void language plpgsql as $$ begin begin execute s; exception when others then raise warning 'PASS  %', l; return; end; raise exception 'FAIL  %', l; end $$;
insert into public.profiles values ('00000000-0000-0000-0000-0000000206a1', 'teacher'), ('00000000-0000-0000-0000-0000000206b1', 'student');
create function public.pic(n int default 300, head text default 'ffd8ff') returns text language sql as $$ select replace(encode(decode(head || repeat('ab', n), 'hex'), 'base64'), E'\n', '') $$;
create function public.ln(t text, i text default public.pic()) returns jsonb language sql as $$ select jsonb_build_array(jsonb_build_object('t', t, 'was', 'old', 'img', i)) $$;
select test_ok(public.sd_feature('t', 'kt_lines') = 'website' and public.sd_feature('t', 'rv_x') = 'website', 'storage: belongs to the website');

set role anon;
select test_fails($$select public.kt_send('kaa', '[]')$$, 'a visitor cannot send');
select test_fails($$select * from public.kt_lines$$, 'a visitor cannot read');
set role authenticated; set t.uid = '00000000-0000-0000-0000-0000000206b1';
select test_ok(public.kt_send('kaa', public.ln('Qala')) ->> 'error' = 'staff', 'a student cannot send');
set t.uid = '00000000-0000-0000-0000-0000000206a1';
select test_fails($$select * from public.kt_lines$$, 'staff cannot read the table');
select test_fails($$select public.kt_clean()$$, 'staff cannot clean');
select test_ok((public.kt_send('kaa_cyrl', public.ln('Қала  қандай')) ->> 'added')::int = 1, 'a teacher sends a line');
select test_ok((public.kt_send('kaa_cyrl', public.ln('Қала қандай')) ->> 'added')::int = 0, 'the same line is kept once');
select test_ok(public.kt_send('uzb', public.ln('Shahar')) ->> 'error' = 'form', 'only Karakalpak');
select test_ok((public.kt_send('kaa', public.ln('Pasport 1234567')) ->> 'added')::int = 0, 'no long numbers');
select test_ok((public.kt_send('kaa', public.ln('Tel 90 123 45 67')) ->> 'added')::int = 0, 'no phone numbers');
select test_ok((public.kt_send('kaa', public.ln('a@b.uz jaz')) ->> 'added')::int = 0, 'no e-mail');
select test_ok((public.kt_send('kaa', public.ln('Qala', public.pic(300, '89504e'))) ->> 'added')::int = 0, 'only JPEG');
select test_ok((public.kt_send('kaa', public.ln('Qala', public.pic(25000))) ->> 'added')::int = 0, 'no big pictures');
select test_ok((public.kt_send('kaa', public.ln('Qala', '<script>')) ->> 'added')::int = 0, 'no rubbish instead of a picture');
select test_ok((public.kt_send('kaa', '[1, null, "x", {}]') ->> 'added')::int = 0, 'a broken list does no harm');
select test_ok(public.kt_send('kaa', (select jsonb_agg(1) from generate_series(1, 201))) ->> 'error' = 'form', 'at most 200 at once');
reset role;
select test_ok((select body = 'Қала қандай' and was = 'old' and who = '00000000-0000-0000-0000-0000000206a1' from public.kt_lines), 'saved as sent');
insert into public.kt_lines (who, lang, body, img, hash) select '00000000-0000-0000-0000-0000000206a1', 'kaa', 'xx', decode(public.pic(), 'base64'), 'h' || g from generate_series(1, 2999) g;
set role authenticated;
select test_ok(public.kt_send('kaa', public.ln('Taw')) ->> 'error' = 'many', 'at most 3,000 a day');
reset role;
update public.kt_lines set used_on = current_date where lang = 'kaa';
select test_ok(public.kt_clean() = 2999, 'used lines are deleted');
select test_ok((select count(*) from public.kt_lines) = 1, 'others stay');
