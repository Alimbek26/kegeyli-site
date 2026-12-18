-- 120: a paper test can be made even when the bank has no questions for the subject of SOME students. Safe to run twice.
-- Needs 118. Replaces qx_students and qx_check of 118 (qx_make stays as it is: it reads both). Re-run 120 after 118.
-- Before: one student with Physics as a Block subject (no Physics in the bank) kept the whole class from getting a test.
-- Now such a student is left out with the reason 'bank' (shown in the list "Students who will be left out"), like 'plan' / 'same' / 'lang'.
-- A part the student skips with a certificate needs no questions, so it never leaves the student out.
-- qx_check still lists what is missing in the bank (need), now also for the students who are left out because of it.

create or replace function public.qx_students(p_classes bigint[], p_parts text[], p_lang text, p_certs jsonb, p_students uuid[] default null, p_b1 text default null, p_b2 text default null)
returns table (student_id uuid, full_name text, class_name text, b1 text, b2 text, lang text, parts text[], certs jsonb, g1 text, g2 text, problem text, ord bigint)
language sql stable security definer set search_path = '' as $$
  with s as (select s.id, s.full_name, c.name, case when 'b1' = any (p_parts) then coalesce(p_b1, x.block1) end b1, case when 'b2' = any (p_parts) then coalesce(p_b2, x.block2) end b2, coalesce(p_lang, x.native) lang,
      coalesce((select jsonb_object_agg(k.key, jsonb_build_object('p', (k.value->>'p')::numeric, 's', coalesce((k.value->>'s')::boolean, false), 'l', left(coalesce(k.value->>'l', ''), 60)))
        from jsonb_each(coalesce(p_certs->(s.id::text), '{}')) k where k.key = any (p_parts) and not (k.key = 'b1' and p_b1 is distinct from null and p_b1 is distinct from x.block1) and not (k.key = 'b2' and p_b2 is distinct from null and p_b2 is distinct from x.block2)
          and (k.value->>'p')::numeric between 0.01 and case k.key when 'b1' then 93 when 'b2' then 63 else 11 end), '{}') certs,
      row_number() over (order by c.grade, c.letter, s.full_name, s.id) ord
    from public.students s join public.classes c on c.id = s.current_class_id left join public.cert_plans x on x.student_id = s.id
    where s.current_class_id = any (p_classes) and s.status = 'studying' and (p_students is null or s.id = any (p_students))),
  t as (select s.*, coalesce((select array_agg(p order by array_position(array['ona','mam','tar','b1','b2'], p)) from unnest(p_parts) p where not coalesce((s.certs->p->>'s')::boolean, false)), '{}') parts from s),
  -- every subject + level + language somebody sits, looked up in the bank once: ready = the whole topic plan is there and every place has an approved question
  combo as materialized (select distinct r.subject, r.level, r.lang, r.places from t cross join lateral unnest(t.parts) p(part) cross join lateral public.qx_part(p.part, t.b1, t.b2, t.lang) r
                          where r.subject is not null and r.lang is not null),
  rd as materialized (select c.subject, c.level, c.lang, (select count(*) = c.places and coalesce(bool_and(x.ok > 0), false) from public.qx_places(c.subject, c.level, c.lang) x) good from combo c)
  select id, full_name, name, b1, b2, lang, parts, certs, case when 'b1' = any (parts) then b1 end, case when 'b2' = any (parts) then b2 end,
    case when ('b1' = any (p_parts) and b1 is null) or ('b2' = any (p_parts) and b2 is null) then 'plan' when b1 = b2 then 'same' when lang is null then 'lang'
         when exists (select 1 from unnest(t.parts) p(part) cross join lateral public.qx_part(p.part, t.b1, t.b2, t.lang) r join rd on rd.subject = r.subject and rd.level = r.level and rd.lang = r.lang where not rd.good) then 'bank' end, ord
    from t order by ord;
$$;
revoke all on function public.qx_students(bigint[], text[], text, jsonb, uuid[], text, text) from public, anon, authenticated;

create or replace function public.qx_check(p_classes bigint[], p_parts text[], p_lang text default null, p_certs jsonb default null, p_students uuid[] default null, p_b1 text default null, p_b2 text default null)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  return (with st as (select * from public.qx_students(p_classes, p_parts, p_lang, p_certs, p_students, p_b1, p_b2)),
    sit as (select * from st where problem is null and cardinality(parts) > 0),
    g as (select g1 b1, g2 b2, lang, parts, count(*)::int n from sit group by 1, 2, 3, 4),
    -- what is needed from the bank: for those who sit, and for those left out only because the bank lacks their subject (so the page can say what is missing)
    ga as (select distinct g1 b1, g2 b2, lang, parts, problem is null sits from st where (problem is null or problem = 'bank') and cardinality(parts) > 0),
    need as (select x.part, r.subject, r.level, r.lang, r.places, bool_or(ga.sits) sits from ga cross join lateral unnest(ga.parts) x(part) cross join lateral public.qx_part(x.part, ga.b1, ga.b2, ga.lang) r group by 1, 2, 3, 4, 5),
    have as (select n.*, (select count(*)::int from public.qx_places(n.subject, n.level, n.lang) p where p.ok > 0) ready, (select count(*)::int from public.qx_places(n.subject, n.level, n.lang)) planned,
               (select coalesce(min(p.ok), 0) from public.qx_places(n.subject, n.level, n.lang) p) least from need n)
    select jsonb_build_object('students', (select count(*) from sit),
      'groups', coalesce((select jsonb_agg(to_jsonb(g) order by n desc, cardinality(parts) desc, b1, b2) from g), '[]'),
      'out', coalesce((select jsonb_agg(jsonb_build_object('name', full_name, 'class', class_name, 'why', problem) order by ord) from st where problem is not null), '[]'),
      'skip', coalesce((select jsonb_agg(jsonb_build_object('name', full_name, 'class', class_name, 'certs', certs, 'free', cardinality(parts) = 0) order by ord) from st where problem is null and certs <> '{}'), '[]'),
      'need', coalesce((select jsonb_agg(to_jsonb(h) - 'sits' order by h.part, h.subject, h.lang) from have h), '[]'),
      'ok', exists (select 1 from g) and not exists (select 1 from have where sits and (ready <> places or planned <> places)),
      'least', (select min(least) from have where sits)));
end $$;

do $$ declare f text; begin
  foreach f in array array['qx_check(bigint[],text[],text,jsonb,uuid[],text,text)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;
