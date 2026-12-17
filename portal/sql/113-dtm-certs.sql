-- 113: certificates in the DTM paper tests. Safe to run twice. Needs 112. Run it AFTER 111 (it replaces qx_students, qx_check, qx_make, qx_list,
-- qx_get and qx_delete of 111: never run 111 again after this file).
-- A student with a valid certificate skips that subject and gets the points of the certificate. HOW MANY points is decided in ONE place,
-- portal/dtm-core.js (the rules change every year): the page sends them when the test is made and they are frozen here on the sheet.
-- certs of a sheet: {"b1": {"p": 78.69, "s": true, "l": "B · 55"}}: p = points, s = skips this part, l = the certificate in words.
-- s = false: a part-points certificate whose owner sits the test anyway (he may refuse it, regulation 578-son, clause 45): the test counts.

alter table public.qx_exams add column if not exists certs text not null default 'none' check (certs in ('none', 'full', 'all'));   -- who skips: nobody | full points only | every certificate
alter table public.qx_booklets add column if not exists parts text[];            -- the parts in this booklet (null = all parts of the test)
alter table public.qx_sheets add column if not exists parts text[], add column if not exists certs jsonb not null default '{}',
  add column if not exists b1 text, add column if not exists b2 text, add column if not exists lang text;
alter table public.qx_sheets alter column booklet_id drop not null;              -- null = nothing to sit, certificates cover everything

drop function if exists public.qx_students(bigint[], text[], text);
drop function if exists public.qx_check(bigint[], text[], text);
drop function if exists public.qx_make(text, date, bigint[], text[], text, int);

create or replace function public.qx_students(p_classes bigint[], p_parts text[], p_lang text, p_certs jsonb)
returns table (student_id uuid, full_name text, class_name text, b1 text, b2 text, lang text, parts text[], certs jsonb, g1 text, g2 text, problem text, ord bigint)
language sql stable security definer set search_path = '' as $$
  with s as (select s.id, s.full_name, c.name, case when 'b1' = any (p_parts) then x.block1 end b1, case when 'b2' = any (p_parts) then x.block2 end b2, coalesce(p_lang, x.native) lang,
      coalesce((select jsonb_object_agg(k.key, jsonb_build_object('p', (k.value->>'p')::numeric, 's', coalesce((k.value->>'s')::boolean, false), 'l', left(coalesce(k.value->>'l', ''), 60)))
        from jsonb_each(coalesce(p_certs->(s.id::text), '{}')) k where k.key = any (p_parts) and (k.value->>'p')::numeric between 0.01 and case k.key when 'b1' then 93 when 'b2' then 63 else 11 end), '{}') certs,
      row_number() over (order by c.grade, c.letter, s.full_name, s.id) ord
    from public.students s join public.classes c on c.id = s.current_class_id left join public.cert_plans x on x.student_id = s.id
    where s.current_class_id = any (p_classes) and s.status = 'studying'),
  t as (select s.*, coalesce((select array_agg(p order by array_position(array['ona','mam','tar','b1','b2'], p)) from unnest(p_parts) p where not coalesce((s.certs->p->>'s')::boolean, false)), '{}') parts from s)
  select id, full_name, name, b1, b2, lang, parts, certs, case when 'b1' = any (parts) then b1 end, case when 'b2' = any (parts) then b2 end,
    case when ('b1' = any (p_parts) and b1 is null) or ('b2' = any (p_parts) and b2 is null) then 'plan' when lang is null then 'lang' end, ord from t order by ord;
$$;
revoke all on function public.qx_students(bigint[], text[], text, jsonb) from public, anon, authenticated;

create or replace function public.qx_check(p_classes bigint[], p_parts text[], p_lang text default null, p_certs jsonb default null)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  return (with st as (select * from public.qx_students(p_classes, p_parts, p_lang, p_certs)),
    sit as (select * from st where problem is null and cardinality(parts) > 0),
    g as (select g1 b1, g2 b2, lang, parts, count(*)::int n from sit group by 1, 2, 3, 4),
    need as (select distinct x.part, r.subject, r.level, r.lang, r.places from g cross join lateral unnest(g.parts) x(part) cross join lateral public.qx_part(x.part, g.b1, g.b2, g.lang) r),
    have as (select n.*, (select count(*)::int from public.qx_places(n.subject, n.level, n.lang) p where p.ok > 0) ready, (select count(*)::int from public.qx_places(n.subject, n.level, n.lang)) planned,
               (select coalesce(min(p.ok), 0) from public.qx_places(n.subject, n.level, n.lang) p) least from need n)
    select jsonb_build_object('students', (select count(*) from sit),
      'groups', coalesce((select jsonb_agg(to_jsonb(g) order by n desc, cardinality(parts) desc, b1, b2) from g), '[]'),
      'out', coalesce((select jsonb_agg(jsonb_build_object('name', full_name, 'class', class_name, 'why', problem) order by ord) from st where problem is not null), '[]'),
      'skip', coalesce((select jsonb_agg(jsonb_build_object('name', full_name, 'class', class_name, 'certs', certs, 'free', cardinality(parts) = 0) order by ord) from st where problem is null and certs <> '{}'), '[]'),
      'need', coalesce((select jsonb_agg(to_jsonb(h) order by h.part, h.subject, h.lang) from have h), '[]'),
      'ok', exists (select 1 from g) and not exists (select 1 from have where ready <> places or planned <> places),
      'least', (select min(least) from have)));
end $$;

-- Questions are chosen per subject and VERSION, not per booklet: version 2 of maths is the same 10 questions in every booklet that has maths.
-- So a test with many different groups does not use up the bank. The order of questions and options is mixed anew in every booklet.
create or replace function public.qx_make(p_title text, p_date date, p_classes bigint[], p_parts text[], p_lang text default null, p_versions int default 4, p_certs jsonb default null, p_mode text default 'none')
returns bigint language plpgsql security definer set search_path = '' as $$
declare eid bigint; g record; r record; pl record; it record; part text; items jsonb; picks bigint[]; seen bigint[] := '{}'; qid bigint; nxt int; perm int[]; n int; cd int; chk jsonb; sets jsonb := '{}'; k text; ct jsonb;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  ct := case when p_mode = 'none' then null else p_certs end;
  chk := public.qx_check(p_classes, p_parts, p_lang, ct);
  if not (chk->>'ok')::boolean then raise exception 'the bank is not ready for this test'; end if;
  if (chk->>'students')::int > 400 then raise exception 'too many students for one test'; end if;
  perform pg_advisory_xact_lock(111);
  insert into public.qx_exams (title, held_on, parts, lang, versions, class_ids, certs) values (trim(p_title), p_date, p_parts, p_lang, p_versions, p_classes, p_mode) returning id into eid;
  select coalesce(max(no), 100) into nxt from public.qx_booklets;
  -- seats by class and name; the version changes from one neighbour to the next, also between different groups
  for g in select x.g1, x.g2, x.lang, x.parts, x.v from (select s.*, (row_number() over (order by s.ord) - 1) % p_versions + 1 v from public.qx_students(p_classes, p_parts, p_lang, ct) s
             where s.problem is null and cardinality(s.parts) > 0) x group by 1, 2, 3, 4, 5 order by 3, 1 nulls first, 2 nulls first, 4, 5 loop
    items := '[]'; nxt := nxt + 1;
    foreach part in array g.parts loop
      select * into r from public.qx_part(part, g.g1, g.g2, g.lang);
      k := concat_ws('|', r.subject, r.level, r.lang, g.v);
      if not sets ? k then
        picks := '{}';
        -- one question for every place: first those not yet in this test, then those used least, then by chance
        for pl in select * from public.qx_places(r.subject, r.level, r.lang) loop
          select q.id into qid from public.qb_questions q where q.topic_id = pl.topic_id and q.lang = r.lang and q.status = 'ok'
            order by coalesce(cardinality(array_positions(seen, q.id)), 0), q.used_n, random() limit 1;
          picks := picks || qid; seen := seen || qid;
        end loop;
        sets := sets || jsonb_build_object(k, to_jsonb(picks));
      end if;
      n := r.first_n;
      for it in select q.* from public.qb_questions q where q.id in (select x::bigint from jsonb_array_elements_text(sets->k) x) order by random() loop
        -- "all of the above" and the like only make sense in their own place
        if it.options::text ~* '(barcha|hamma|yuqorida|javob yo‘q|bárshe|barlıq|joqarıda|juwap joq|все |всё|выше|верного ответа нет|all of|none of|both )' then perm := array[0, 1, 2, 3];
        else select array_agg(x order by random()) into perm from generate_series(0, 3) x; end if;
        items := items || jsonb_build_array(jsonb_build_object('n', n, 'part', part, 'q', it.id, 'p', it.prompt,
          'o', (select jsonb_agg(it.options->u.k order by u.o) from unnest(perm) with ordinality u(k, o)), 'a', array_position(perm, it.answer) - 1));
        n := n + 1;
      end loop;
    end loop;
    insert into public.qx_booklets (no, exam_id, b1, b2, lang, version, items, parts) values (nxt, eid, g.g1, g.g2, g.lang, g.v, items, g.parts);
  end loop;
  update public.qb_questions set used_n = used_n + 1 where id = any (seen);   -- used_n = in how many tests
  for it in select s.*, case when cardinality(s.parts) > 0 then row_number() over (partition by cardinality(s.parts) > 0 order by s.ord) else 0 end seat
              from public.qx_students(p_classes, p_parts, p_lang, ct) s where s.problem is null order by s.ord loop
    loop cd := 100000 + floor(random() * 900000)::int; exit when not exists (select 1 from public.qx_sheets where code = cd); end loop;
    insert into public.qx_sheets (code, exam_id, student_id, booklet_id, seat, class_name, parts, certs, b1, b2, lang)
      values (cd, eid, it.student_id, case when it.seat > 0 then (select b.id from public.qx_booklets b where b.exam_id = eid and b.b1 is not distinct from it.g1 and b.b2 is not distinct from it.g2
        and b.lang = it.lang and b.parts = it.parts and b.version = (it.seat - 1) % p_versions + 1) end, it.seat, it.class_name, it.parts, it.certs, it.b1, it.b2, it.lang);
  end loop;
  return eid;
end $$;

create or replace function public.qx_list()
returns table (id bigint, title text, held_on date, parts text[], lang text, versions int, students int, booklets int, classes text, created_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select e.id, e.title, e.held_on, e.parts, e.lang, e.versions, (select count(*)::int from public.qx_sheets s where s.exam_id = e.id), (select count(*)::int from public.qx_booklets b where b.exam_id = e.id),
         (select string_agg(c.name, ', ' order by c.grade, c.letter) from public.classes c where c.id = any (e.class_ids)), e.created_at
    from public.qx_exams e where public.is_admin() order by e.held_on desc, e.id desc;
$$;
create or replace function public.qx_get(p_id bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  return (select jsonb_build_object('exam', to_jsonb(e),
    'booklets', (select jsonb_agg(to_jsonb(b) || jsonb_build_object('students', (select count(*) from public.qx_sheets s where s.booklet_id = b.id)) order by b.no) from public.qx_booklets b where b.exam_id = e.id),
    'sheets', (select jsonb_agg(jsonb_build_object('code', s.code, 'seat', s.seat, 'class', s.class_name, 'name', st.full_name, 'booklet', b.no, 'lang', coalesce(s.lang, b.lang), 'b1', coalesce(s.b1, b.b1), 'b2', coalesce(s.b2, b.b2),
                  'parts', coalesce(s.parts, e.parts), 'certs', s.certs) order by s.seat = 0, s.seat, st.full_name)
                 from public.qx_sheets s join public.students st on st.id = s.student_id left join public.qx_booklets b on b.id = s.booklet_id where s.exam_id = e.id))
    from public.qx_exams e where e.id = p_id);
end $$;
create or replace function public.qx_delete(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  update public.qb_questions q set used_n = greatest(0, used_n - 1) where q.id in (select (i->>'q')::bigint from public.qx_booklets b, jsonb_array_elements(b.items) i where b.exam_id = p_id);
  delete from public.qx_exams where id = p_id;
end $$;
do $$ declare f text; begin
  foreach f in array array['qx_check(bigint[],text[],text,jsonb)','qx_make(text,date,bigint[],text[],text,int,jsonb,text)','qx_list()','qx_get(bigint)','qx_delete(bigint)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;
