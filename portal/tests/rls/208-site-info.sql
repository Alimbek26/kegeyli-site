-- 208: contact details and admission dates changed in the portal. Invented people only. Own empty database with small stand-ins:
--   createdb kq_si; psql -v ON_ERROR_STOP=1 -d kq_si -f portal/tests/rls/208-site-info.sql   (run from the repo root; prints PASS lines)
do $$ begin create role anon; create role authenticated; exception when duplicate_object then null; end $$;
create schema auth; grant usage on schema auth to anon, authenticated;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('t.uid', true), '')::uuid $$;
create table public.profiles (id uuid primary key, full_name text, role text);
create function public.is_admin() returns boolean language sql stable security definer as $$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin') $$;
create function public.sd_feature(p_kind text, p_name text) returns text language sql as $$ select case when p_name ~ '^(assistant_|sn_|rv_)' then 'website' else 'other' end $$;
\i portal/sql/208-site-info.sql
\i portal/sql/208-site-info.sql
create function public.test_ok(c boolean, l text) returns void language plpgsql as $$ begin if coalesce(c, false) then raise warning 'PASS  %', l; else raise exception 'FAIL  %', l; end if; end $$;
create function public.test_fails(s text, l text) returns void language plpgsql as $$ begin begin execute s; exception when others then raise warning 'PASS  %', l; return; end; raise exception 'FAIL  % (allowed)', l; end $$;
insert into public.profiles values ('00000000-0000-0000-0000-0000000208a1', 'Admin Example', 'admin'), ('00000000-0000-0000-0000-0000000208b1', 'Teacher Example', 'teacher'), ('00000000-0000-0000-0000-0000000208c1', 'Student Example', 'student');
create function public.be(x text) returns void language sql as $$ select set_config('t.uid', case when x = '' then '' else '00000000-0000-0000-0000-0000000208' || x end, false) $$;
-- save on top of what is there now: the error, or the new number
create function public.sv(s text, p jsonb, rv int default null) returns text language plpgsql as $$ declare i jsonb := public.si_desk('get') -> 'info' -> s; x jsonb; begin
  x := public.si_desk('save', jsonb_build_object('section', s, 'rev', coalesce(rv, (i ->> 'rev')::int), 'data', (i -> 'data') || p)); return coalesce(x ->> 'error', x -> 'info' -> s ->> 'rev'); end $$;

set role anon; select be('');
select test_fails('select * from public.si_info', 'visitors cannot read the table');
select test_fails($$select public.si_desk('get')$$, 'visitors cannot open the desk');
select test_ok(si_public() -> 'contact' ->> 'phone' = '+998906543398' and si_public() -> 'admission' ->> 'open' = '2027-05-15' and si_public()::text !~ 'by|Admin', 'the website reads the values of today, without names');
set role authenticated;
select be('b1'); select test_ok(si_desk('get') ->> 'error' = 'rights' and si_desk('save', '{"section":"contact","rev":1,"data":{}}') ->> 'error' = 'rights', 'a teacher gets nothing');
select be('c1'); select test_ok(si_desk('get') ->> 'error' = 'rights', 'a student gets nothing');
select test_fails($$update public.si_info set data = '{}'$$, 'nobody writes the table directly');
select test_fails($$select public.si_clean('contact', '{}')$$, 'the inner functions are closed');

select be('a1');
select test_ok(jsonb_array_length(si_desk('get') -> 'log') = 2, 'the first values are in the history once');
select test_ok(sv('contact', '{}') = '1', 'saving without a change makes no new version');
select test_ok(sv('contact', '{"phone":"91 (111) 22-33","tg":"https://t.me/example_school/","tg2":"@example_helper","email":" School@Example.UZ "}') = '2', 'a phone, a link and an e-mail in any spelling');
select test_ok((select (c ->> 'phone') || (c ->> 'tg') || (c ->> 'tg2') || (c ->> 'email') = '+998911112233example_schoolexample_helperschool@example.uz' from (select si_public() -> 'contact' c) x), 'they are saved in one spelling');
select test_ok(sv('contact', '{}', 1) = 'changed', 'an old page cannot overwrite');
select test_ok(sv('contact', '{"phone":"12345"}') = 'phone' and sv('contact', '{"hot":""}') = 'hot', 'a wrong phone is refused');
select test_ok(sv('contact', '{"form":"<script>"}') = 'form' and sv('contact', '{"form":""}') = 'form', 'a wrong key of the contact form is refused');
select test_ok(sv('contact', '{"email":"nobody"}') = 'email' and sv('contact', '{"tg":"https://evil.example/x"}') = 'tg' and sv('contact', '{"tg2":""}') = 'tg2', 'a wrong e-mail or Telegram is refused');
select test_ok(sv('contact', '{"addr":{"kaa":"Úlgi kóshesi, 1-úy","en":"","uz":"Namuna ko‘chasi, 1","ru":"Улица Примерная, 1"}}') = 'addr_en', 'the address is needed in every language');
select test_ok(sv('contact', '{"addr":{"kaa":"Úlgi <b>kóshesi</b>","en":"1 Example street","uz":"Namuna ko‘chasi, 1","ru":"Улица Примерная, 1"}}') = 'addr_kaa', 'no HTML in the address');
select test_ok(sv('contact', '{"addr":{"kaa":"Úlgi kóshesi, 1-úy","en":"1 Example street","uz":"Namuna ko''chasi, 1","ru":"Улица Примерная, 1"}}') = '3', 'a new address is saved');
select test_ok(si_public() -> 'contact' -> 'addr' ->> 'uz' = 'Namuna ko’chasi, 1', 'a straight apostrophe becomes a curly one');
select test_ok(sv('contact', '{"lat":59.6,"lng":42.7}') = 'point' and sv('contact', '{"lat":"x"}') = 'point', 'swapped or broken numbers of the point are refused');
select test_ok(sv('contact', '{"map":"https://evil.example/maps"}') = 'map' and sv('contact', '{"map":"javascript:alert(1)"}') = 'map', 'only map links');
select test_ok(sv('contact', '{"from":"17:00","to":"08:30"}') = 'hours' and sv('contact', '{"days":"sun"}') = 'hours' and sv('contact', '{"to":"25:00"}') = 'hours', 'wrong office hours are refused');
select test_ok(sv('contact', '{"map":"","from":"09:00","to":"18:00","days":"fri","lat":42.8,"lng":59.7,"HACK":"x"}') = '4', 'map link may be empty');
select test_ok(si_public() -> 'contact' ->> 'HACK' is null and si_public() -> 'contact' ->> 'days' = 'fri', 'unknown fields are dropped');

select test_ok(sv('admission', '{"open":"2027-06-04","close":"2027-05-15"}') = 'order' and sv('admission', '{"open":"2027-01-01"}') = 'order', 'the end must follow the beginning');
select test_ok(sv('admission', '{"open":"2027-02-30"}') = 'date' and sv('admission', '{"close":""}') = 'date' and sv('admission', '{"open":"2099-01-01","close":"2099-02-01"}') = 'date', 'impossible dates are refused');
select test_ok(sv('admission', '{"test":"2027-05-01"}') = 'test' and sv('admission', '{"test":"2027-06-28","test_to":"2027-06-20"}') = 'test', 'the test cannot be before the applications');
select test_ok(sv('admission', '{"test":"2027-06-28","result":"2027-06-20"}') = 'result', 'results cannot be before the test');
select test_ok(sv('admission', '{"apply":"https://ariza-piima.uz"}') = 'apply' and sv('admission', '{"apply":"https://piima.uz.evil.example/"}') = 'apply' and sv('admission', '{"mygov":"http://my.gov.uz"}') = 'mygov', 'applications only through piima.uz or gov.uz');
select test_ok(sv('admission', '{"official2":true}') = '1' and si_public() -> 'admission' ->> 'official2' = 'false', 'nothing is official without a date');
select test_ok(sv('admission', '{"test":"2027-06-28","test_to":"2027-06-28","result":"2027-07-15","official2":true}') = '2', 'test and result dates are saved');
select test_ok((select a ->> 'test_to' = '' and a ->> 'official2' = 'true' and a ->> 'rev' = '2' from (select si_public() -> 'admission' a) x), 'one day is not a period');
select test_ok(si_desk('save', '{"section":"other","rev":1,"data":{}}') ->> 'error' = 'action' and si_desk('drop') ->> 'error' = 'action', 'unknown sections and actions are refused');
select test_ok((select count(*) from jsonb_array_elements(si_desk('get') -> 'log') l where l ->> 'section' = 'contact') = 4 and si_desk('get') -> 'log' -> 0 ->> 'by' = 'Admin Example', 'every version is in the history, with a name');
select test_ok(si_desk('save', (select jsonb_build_object('section', 'contact', 'rev', 4, 'data', l -> 'data') from jsonb_array_elements(si_desk('get') -> 'log') l where l ->> 'section' = 'contact' and l ->> 'rev' = '1')) ->> 'ok' = 'true', 'an older version can be saved again');
select test_ok(si_public() -> 'contact' ->> 'phone' = '+998906543398', 'and it is back');
reset role;
\i portal/sql/208-site-info.sql
select test_ok(si_public() -> 'admission' ->> 'rev' = '2', 'running the file again keeps what was saved');
select test_ok(sd_feature('t', 'si_info') = 'website', 'the storage dashboard knows the tables');
