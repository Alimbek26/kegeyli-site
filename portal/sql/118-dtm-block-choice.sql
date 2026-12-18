-- 118: the Block subjects of a paper test can be chosen by name for everybody (8th-graders, students without a subject plan). Safe to run twice.
-- Needs 115. Replaces qx_students, qx_check, qx_make of 115 with the same functions plus p_b1 / p_b2 (null = each student's own subject from
-- cert_plans, as before). A certificate of a Block counts only when the chosen subject is the student's own subject (else the student sits it).
-- A student whose own Block II is the subject chosen for Block I (or the other way) is left out with the reason 'same'. Re-run 118 after 115.

drop function if exists public.qx_students(bigint[], text[], text, jsonb, uuid[]);
drop function if exists public.qx_check(bigint[], text[], text, jsonb, uuid[]);
drop function if exists public.qx_make(text, date, bigint[], text[], text, int, jsonb, text, uuid[]);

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
  t as (select s.*, coalesce((select array_agg(p order by array_position(array['ona','mam','tar','b1','b2'], p)) from unnest(p_parts) p where not coalesce((s.certs->p->>'s')::boolean, false)), '{}') parts from s)
  select id, full_name, name, b1, b2, lang, parts, certs, case when 'b1' = any (parts) then b1 end, case when 'b2' = any (parts) then b2 end,
    case when ('b1' = any (p_parts) and b1 is null) or ('b2' = any (p_parts) and b2 is null) then 'plan' when b1 = b2 then 'same' when lang is null then 'lang' end, ord from t order by ord;
$$;
revoke all on function public.qx_students(bigint[], text[], text, jsonb, uuid[], text, text) from public, anon, authenticated;

create or replace function public.qx_check(p_classes bigint[], p_parts text[], p_lang text default null, p_certs jsonb default null, p_students uuid[] default null, p_b1 text default null, p_b2 text default null)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  return (with st as (select * from public.qx_students(p_classes, p_parts, p_lang, p_certs, p_students, p_b1, p_b2)),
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
create or replace function public.qx_make(p_title text, p_date date, p_classes bigint[], p_parts text[], p_lang text default null, p_versions int default 4, p_certs jsonb default null, p_mode text default 'none', p_students uuid[] default null, p_b1 text default null, p_b2 text default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare eid bigint; g record; r record; pl record; it record; part text; items jsonb; picks bigint[]; seen bigint[] := '{}'; qid bigint; nxt int; perm int[]; n int; cd int; chk jsonb; sets jsonb := '{}'; k text; ct jsonb;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  ct := case when p_mode = 'none' then null else p_certs end;
  if p_students is not null and cardinality(p_students) = 0 then raise exception 'choose a student'; end if;
  if p_b1 is not null and p_b1 = p_b2 then raise exception 'choose the block subjects'; end if;
  chk := public.qx_check(p_classes, p_parts, p_lang, ct, p_students, p_b1, p_b2);
  if not (chk->>'ok')::boolean then raise exception 'the bank is not ready for this test'; end if;
  if (chk->>'students')::int > 400 then raise exception 'too many students for one test'; end if;
  perform pg_advisory_xact_lock(111);
  insert into public.qx_exams (title, held_on, parts, lang, versions, class_ids, certs, student_ids) values (trim(p_title), p_date, p_parts, p_lang, p_versions, p_classes, p_mode, p_students) returning id into eid;
  select coalesce(max(no), 100) into nxt from public.qx_booklets;
  -- seats by class and name; the version changes from one neighbour to the next, also between different groups
  for g in select x.g1, x.g2, x.lang, x.parts, x.v from (select s.*, (row_number() over (order by s.ord) - 1) % p_versions + 1 v from public.qx_students(p_classes, p_parts, p_lang, ct, p_students, p_b1, p_b2) s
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
              from public.qx_students(p_classes, p_parts, p_lang, ct, p_students, p_b1, p_b2) s where s.problem is null order by s.ord loop
    loop cd := 100000 + floor(random() * 900000)::int; exit when not exists (select 1 from public.qx_sheets where code = cd); end loop;
    insert into public.qx_sheets (code, exam_id, student_id, booklet_id, seat, class_name, parts, certs, b1, b2, lang)
      values (cd, eid, it.student_id, case when it.seat > 0 then (select b.id from public.qx_booklets b where b.exam_id = eid and b.b1 is not distinct from it.g1 and b.b2 is not distinct from it.g2
        and b.lang = it.lang and b.parts = it.parts and b.version = (it.seat - 1) % p_versions + 1) end, it.seat, it.class_name, it.parts, it.certs, it.b1, it.b2, it.lang);
  end loop;
  return eid;
end $$;

do $$ declare f text; begin
  foreach f in array array['qx_check(bigint[],text[],text,jsonb,uuid[],text,text)','qx_make(text,date,bigint[],text[],text,int,jsonb,text,uuid[],text,text)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;
