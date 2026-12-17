-- 112: results of the DTM paper tests (bank.html, tab "Tests" → "Scan and results"). Safe to run twice. Needs 111.
-- Admins only. The page reads the photo on the device and sends only the letters; the points are worked out HERE from the frozen key
-- of the booklet, never taken from the page. Photos are not stored. Deleting a test deletes its results.

create table if not exists public.qx_results (
  code int primary key references public.qx_sheets(code) on delete cascade,
  exam_id bigint not null references public.qx_exams(id) on delete cascade,
  answers text not null check (answers ~ '^[ABCD-]{90}$'),     -- question 1–90 on the sheet; - = no answer (or a part that is not in this test)
  fixed int[] not null default '{}',                           -- questions decided by a person, not by the reader
  rights jsonb not null,                                       -- right answers of every part: {"mam": 7, "b1": 21}
  points numeric(5,1) not null,
  saved_by uuid references public.profiles(id) on delete set null default auth.uid(),
  saved_at timestamptz not null default now()
);
create index if not exists qx_results_exam on public.qx_results (exam_id);
alter table public.qx_results enable row level security;
revoke all on public.qx_results from anon, authenticated;

-- saves one sheet. An earlier result with other answers is never replaced silently: the page must ask (p_replace)
create or replace function public.qx_save_result(p_exam bigint, p_code int, p_booklet int, p_answers text, p_fixed int[] default '{}', p_replace boolean default false)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s record; a text; r jsonb; pt numeric; old public.qx_results; fx int[];
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  if p_answers is null or p_answers !~ '^[ABCD-]{90}$' then raise exception 'answers are not complete'; end if;
  select x.code, x.exam_id, b.no, b.items into s from public.qx_sheets x join public.qx_booklets b on b.id = x.booklet_id where x.code = p_code;
  if s.code is null then raise exception 'unknown sheet'; end if;
  if s.exam_id is distinct from p_exam then raise exception 'sheet of another test'; end if;
  if s.no is distinct from p_booklet then raise exception 'booklet number does not match'; end if;
  -- only the questions of this test count
  select string_agg(case when i.n is null then '-' else substr(p_answers, g, 1) end, '' order by g) into a
    from generate_series(1, 90) g left join (select (y->>'n')::int n from jsonb_array_elements(s.items) y) i on i.n = g;
  select jsonb_object_agg(part, k), sum(k * case part when 'b1' then 3.1 when 'b2' then 2.1 else 1.1 end) into r, pt
    from (select y->>'part' part, count(*) filter (where substr(a, (y->>'n')::int, 1) = substr('ABCD', (y->>'a')::int + 1, 1))::int k from jsonb_array_elements(s.items) y group by 1) z;
  select coalesce(array_agg(distinct f order by f), '{}') into fx from unnest(p_fixed) f where f between 1 and 90;
  select * into old from public.qx_results where code = p_code for update;
  if old.code is not null and old.answers = a then return jsonb_build_object('state', 'same', 'points', old.points, 'rights', old.rights); end if;
  if old.code is not null and not coalesce(p_replace, false) then return jsonb_build_object('state', 'differs', 'points', old.points, 'new', pt); end if;
  insert into public.qx_results (code, exam_id, answers, fixed, rights, points) values (p_code, p_exam, a, fx, r, pt)
    on conflict (code) do update set answers = excluded.answers, fixed = excluded.fixed, rights = excluded.rights, points = excluded.points, saved_by = (select auth.uid()), saved_at = now();
  return jsonb_build_object('state', 'saved', 'points', pt, 'rights', r);
end $$;

create or replace function public.qx_results_list(p_exam bigint)
returns table (code int, answers text, fixed int[], rights jsonb, points numeric, saved_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select r.code, r.answers, r.fixed, r.rights, r.points, r.saved_at from public.qx_results r where r.exam_id = p_exam and public.is_admin();
$$;

create or replace function public.qx_result_delete(p_code int)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  delete from public.qx_results where code = p_code;
end $$;
do $$ declare f text; begin
  foreach f in array array['qx_save_result(bigint,int,int,text,int[],boolean)','qx_results_list(bigint)','qx_result_delete(int)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;
