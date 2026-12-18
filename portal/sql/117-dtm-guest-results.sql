-- 117: scanning and results for the DTM tests of OTHER schools (dtm.html, step 2). Safe to run twice. Needs 116 and 114 (qx_score).
-- The teacher photographs the answer sheets on dtm.html#t<id>/scan; the photos are read on the phone (bank-scan.js, the same reader as the school's)
-- and never leave it: only the 90 letters are sent, and the points are worked out here from the frozen key of the booklet (qx_score).
-- Student names are optional: the guest teacher may write a name on a sheet (gx_sheets.name), only they and our admins see it.

alter table public.gx_sheets add column if not exists name text check (char_length(name) <= 120);

create table if not exists public.gx_results (
  code int primary key references public.gx_sheets(code) on delete cascade,
  test_id bigint not null references public.gx_tests(id) on delete cascade,
  answers text not null check (answers ~ '^[ABCD-]{90}$'),
  fixed int[] not null default '{}',     -- the questions a person decided (unclear marks, typed in)
  rights jsonb not null,
  points numeric not null,
  saved_at timestamptz not null default now()
);
create index if not exists gx_results_test on public.gx_results (test_id);
alter table public.gx_results enable row level security;
revoke all on public.gx_results from anon, authenticated;

-- the owner of the test, or an admin of our school
create or replace function public.gx_own(p_test bigint) returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.gx_tests t join public.gx_accounts a on a.profile_id = t.owner
                  where t.id = p_test and t.owner = (select auth.uid()) and a.status <> 'blocked') or coalesce(public.is_admin(), false);
$$;

-- same rules as qx_save_result: same letters = 'same'; other letters already saved = 'differs' unless p_replace
create or replace function public.gx_save_result(p_test bigint, p_code int, p_booklet int, p_answers text, p_fixed int[] default '{}', p_replace boolean default false)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s record; a text; r jsonb; pt numeric; old public.gx_results; fx int[];
begin
  if not public.gx_own(p_test) then raise exception 'no such test'; end if;
  if p_answers is null or p_answers !~ '^[ABCD-]{90}$' then raise exception 'answers are not complete'; end if;
  select x.code, x.test_id, x.booklet_no no, b.items into s from public.gx_sheets x join public.gx_booklets b on b.test_id = x.test_id and b.no = x.booklet_no where x.code = p_code;
  if s.code is null then raise exception 'unknown sheet'; end if;
  if s.test_id is distinct from p_test then raise exception 'sheet of another test'; end if;
  if s.no is distinct from p_booklet then raise exception 'booklet number does not match'; end if;
  select string_agg(case when i.n is null then '-' else substr(p_answers, g, 1) end, '' order by g) into a
    from generate_series(1, 90) g left join (select (y->>'n')::int n from jsonb_array_elements(s.items) y) i on i.n = g;
  select sc.rights, sc.points into r, pt from public.qx_score(s.items, a) sc;
  select coalesce(array_agg(distinct f order by f), '{}') into fx from unnest(coalesce(p_fixed, '{}')) f where f between 1 and 90;
  select * into old from public.gx_results where code = p_code for update;
  if old.code is not null and old.answers = a then return jsonb_build_object('state', 'same', 'points', old.points, 'rights', old.rights); end if;
  if old.code is not null and not coalesce(p_replace, false) then return jsonb_build_object('state', 'differs', 'points', old.points, 'new', pt); end if;
  insert into public.gx_results (code, test_id, answers, fixed, rights, points) values (p_code, p_test, a, fx, r, pt)
    on conflict (code) do update set answers = excluded.answers, fixed = excluded.fixed, rights = excluded.rights, points = excluded.points, saved_at = now();
  return jsonb_build_object('state', 'saved', 'points', pt, 'rights', r);
end $$;

create or replace function public.gx_results_list(p_test bigint)
returns table (code int, answers text, fixed int[], rights jsonb, points numeric, saved_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select r.code, r.answers, r.fixed, r.rights, r.points, r.saved_at from public.gx_results r where r.test_id = p_test and public.gx_own(p_test);
$$;

create or replace function public.gx_result_delete(p_code int)
returns void language plpgsql security definer set search_path = '' as $$
declare tid bigint := (select test_id from public.gx_sheets where code = p_code);
begin
  if tid is null or not public.gx_own(tid) then raise exception 'unknown sheet'; end if;
  delete from public.gx_results where code = p_code;
end $$;

-- a student's name on one sheet (empty = no name)
create or replace function public.gx_sheet_name(p_code int, p_name text)
returns void language plpgsql security definer set search_path = '' as $$
declare tid bigint := (select test_id from public.gx_sheets where code = p_code);
begin
  if tid is null or not public.gx_own(tid) then raise exception 'unknown sheet'; end if;
  update public.gx_sheets set name = nullif(left(trim(coalesce(p_name, '')), 120), '') where code = p_code;
end $$;

-- 116's gx_list and gx_get, now with the number of results and the names on the sheets
create or replace function public.gx_list()
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'title', t.title, 'held_on', t.held_on, 'parts', t.parts, 'lang', t.lang, 'b1', t.b1, 'b2', t.b2, 'versions', t.versions,
           'copies', t.copies, 'created_at', t.created_at, 'results', (select count(*) from public.gx_results r where r.test_id = t.id)) order by t.created_at desc), '[]')
    from public.gx_tests t where t.owner = (select auth.uid());
$$;
create or replace function public.gx_get(p_id bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare t public.gx_tests; a public.gx_accounts;
begin
  select * into t from public.gx_tests where id = p_id;
  if t.id is null or (t.owner is distinct from (select auth.uid()) and not coalesce(public.is_admin(), false)) then raise exception 'no such test'; end if;
  select * into a from public.gx_accounts where profile_id = t.owner;
  return jsonb_build_object('brand', jsonb_build_object('school', a.school),
    'exam', jsonb_build_object('id', 'G' || t.id, 'title', t.title, 'held_on', t.held_on, 'created_at', t.created_at, 'parts', t.parts, 'lang', t.lang, 'versions', t.versions, 'copies', t.copies, 'b1', t.b1, 'b2', t.b2),
    'booklets', (select jsonb_agg(jsonb_build_object('no', b.no, 'version', b.no, 'lang', t.lang, 'b1', t.b1, 'b2', t.b2, 'parts', t.parts, 'items', b.items,
                   'students', (select count(*) from public.gx_sheets s where s.test_id = t.id and s.booklet_no = b.no)) order by b.no) from public.gx_booklets b where b.test_id = t.id),
    'sheets', (select jsonb_agg(jsonb_build_object('code', s.code, 'seat', s.seat, 'booklet', s.booklet_no, 'name', coalesce(s.name, ''), 'class', '', 'lang', t.lang, 'b1', t.b1, 'b2', t.b2, 'parts', t.parts, 'certs', '{}'::jsonb) order by s.seat)
                 from public.gx_sheets s where s.test_id = t.id));
end $$;

do $$ declare f text; begin
  foreach f in array array['gx_save_result(bigint,int,int,text,int[],boolean)', 'gx_results_list(bigint)', 'gx_result_delete(int)', 'gx_sheet_name(int,text)', 'gx_list()', 'gx_get(bigint)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
  execute 'revoke all on function public.gx_own(bigint) from public, anon, authenticated';
end $$;
