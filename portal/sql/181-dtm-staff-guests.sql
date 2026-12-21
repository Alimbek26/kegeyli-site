-- 181: staff members and typed-in guests can sit a DTM paper test next to (or instead of) students. Safe to run twice.
-- Needs 120 (qx_students, qx_check), 167 (qx_make), 113 (qx_get), 119 (qx_list), 166 (qb_answer_rows).
-- REPLACES qx_check of 120, qx_make of 167, qx_get of 113, qx_list of 119 and qb_answer_rows of 166: re-run 181 after any of them.
-- qx_check / qx_make get a new last argument p_others, so their old versions are dropped first (two versions would confuse the page).
--
-- Who:  p_others = [{"k": "staff", "id": "t:<teachers.slug>" | "p:<profile uuid>"}, {"k": "guest", "name": "Typed name"}]
--   * staff = every row of teachers (also people without an account) and every teacher/admin account not linked to a teachers row (qx_staff());
--     the name always comes from the database, never from the page.
--   * guest = any name typed by the admin (another school's pupil, a new pupil not in the portal yet, a trial person). 3–80 signs, max 50 people.
-- Staff and guests have no certificates and no cert_plans: they sit every chosen part, in the test language of the form, with the Block subjects
-- chosen by name (p_b1 / p_b2). Without those they are left out with the reason 'olang' / 'oblk'.
-- Their answer sheet has no student_id: who = 'staff' | 'guest', person = the name, person_ref = the staff id. class_name = 'Xızmetker' / 'Mehman';
-- qx_get gives the word in the sheet's language. They never reach a student page, notices (qx_set joins students), the list average (qx_list)
-- or the question statistics (qb_answer_rows).

alter table public.qx_exams add column if not exists others jsonb;    -- the cleaned p_others of the day the test was made
alter table public.qx_sheets alter column student_id drop not null;
alter table public.qx_sheets add column if not exists who text, add column if not exists person text, add column if not exists person_ref text;
alter table public.qx_sheets drop constraint if exists qx_sheets_who_check;
alter table public.qx_sheets add constraint qx_sheets_who_check check (who in ('staff', 'guest'));
alter table public.qx_sheets drop constraint if exists qx_sheets_one_person;
alter table public.qx_sheets add constraint qx_sheets_one_person check ((student_id is null) = (who is not null) and (who is null or char_length(person) between 2 and 80));

-- the word shown where a student's class would be
create or replace function public.qx_who_word(p_who text, p_lang text)
returns text language sql immutable set search_path = '' as $$
  select case p_who when 'staff' then case p_lang when 'uz' then 'Xodim' when 'ru' then 'Сотрудник' else 'Xızmetker' end
                    when 'guest' then case p_lang when 'uz' then 'Mehmon' when 'ru' then 'Гость' else 'Mehman' end end;
$$;

-- staff the admin can pick: teachers rows + teacher/admin accounts without a teachers row
create or replace function public.qx_staff()
returns table (id text, full_name text, job text)
language sql stable security definer set search_path = '' as $$
  select x.id, x.full_name, x.job from (
    select 't:' || t.slug id, t.full_name, coalesce(nullif(t.position, ''), t.subject) job from public.teachers t
    union all
    select 'p:' || p.id, p.full_name, case p.role when 'admin' then 'admin' end from public.profiles p
     where p.role in ('teacher', 'admin') and coalesce(trim(p.full_name), '') <> '' and p.full_name !~ '@'
       and not exists (select 1 from public.teachers t where t.profile_id = p.id)) x
   where coalesce(public.is_admin(), false) and char_length(trim(x.full_name)) >= 2
   order by x.full_name;
$$;
revoke all on function public.qx_staff() from public, anon;
grant execute on function public.qx_staff() to authenticated;

-- p_others cleaned: known staff only (name from the database), guests with a tidy name, no doubles, at most 50
create or replace function public.qx_others_clean(p_others jsonb)
returns table (who text, person text, person_ref text, n bigint)
language plpgsql stable security definer set search_path = '' as $$
declare o jsonb; nm text; rf text; k text; seen text[] := '{}'; i bigint := 0;
begin
  if p_others is null or jsonb_typeof(p_others) <> 'array' then return; end if;
  if jsonb_array_length(p_others) > 50 then raise exception 'at most 50 staff and guests in one test'; end if;
  for o in select * from jsonb_array_elements(p_others) loop
    k := o->>'k'; nm := null; rf := null;
    if k = 'staff' then
      rf := o->>'id';
      if rf like 't:%' then select t.full_name into nm from public.teachers t where t.slug = substr(rf, 3);
      elsif rf ~ '^p:[0-9a-f-]{36}$' then select p.full_name into nm from public.profiles p where p.id = substr(rf, 3)::uuid and p.role in ('teacher', 'admin'); end if;
      if nm is null then raise exception 'unknown staff member'; end if;
    elsif k = 'guest' then
      nm := regexp_replace(regexp_replace(coalesce(o->>'name', ''), '[[:cntrl:]<>]', '', 'g'), '\s+', ' ', 'g');
    else raise exception 'bad person kind'; end if;
    nm := trim(nm);
    if char_length(nm) not between 3 and 80 then raise exception 'name too short or too long'; end if;
    if (k || ':' || coalesce(rf, lower(nm))) = any (seen) then continue; end if;
    seen := seen || (k || ':' || coalesce(rf, lower(nm))); i := i + 1;
    who := k; person := nm; person_ref := rf; n := i; return next;
  end loop;
end $$;
revoke all on function public.qx_others_clean(jsonb) from public, anon, authenticated;

-- students (qx_students of 120, unchanged) + staff and guests, in one list with the same columns; who / person_ref null for students
create or replace function public.qx_people(p_classes bigint[], p_parts text[], p_lang text, p_certs jsonb, p_students uuid[] default null, p_b1 text default null, p_b2 text default null, p_others jsonb default null)
returns table (student_id uuid, full_name text, class_name text, b1 text, b2 text, lang text, parts text[], certs jsonb, g1 text, g2 text, problem text, ord bigint, who text, person_ref text)
language sql stable security definer set search_path = '' as $$
  select s.*, null::text, null::text from public.qx_students(coalesce(p_classes, '{}'), p_parts, p_lang, p_certs, p_students, p_b1, p_b2) s
  union all
  select null::uuid, o.person, public.qx_who_word(o.who, 'kaa'), o.b1, o.b2, p_lang, o.parts, '{}'::jsonb,
         case when 'b1' = any (o.parts) then o.b1 end, case when 'b2' = any (o.parts) then o.b2 end,
         case when ('b1' = any (p_parts) and o.b1 is null) or ('b2' = any (p_parts) and o.b2 is null) then 'oblk'
              when o.b1 = o.b2 then 'same' when p_lang is null then 'olang'
              when exists (select 1 from unnest(o.parts) p(part) cross join lateral public.qx_part(p.part, o.b1, o.b2, p_lang) r
                            where (select count(*) from public.qx_places(r.subject, r.level, r.lang)) <> r.places
                               or exists (select 1 from public.qx_places(r.subject, r.level, r.lang) x where x.ok = 0)) then 'bank' end,
         1000000 + o.n, o.who, o.person_ref
    from (select c.*, case when 'b1' = any (p_parts) then p_b1 end b1, case when 'b2' = any (p_parts) then p_b2 end b2,
                 (select array_agg(p order by array_position(array['ona','mam','tar','b1','b2'], p)) from unnest(p_parts) p) parts
            from public.qx_others_clean(p_others) c) o
  order by 12;
$$;
revoke all on function public.qx_people(bigint[], text[], text, jsonb, uuid[], text, text, jsonb) from public, anon, authenticated;

drop function if exists public.qx_check(bigint[], text[], text, jsonb, uuid[], text, text);
create or replace function public.qx_check(p_classes bigint[], p_parts text[], p_lang text default null, p_certs jsonb default null, p_students uuid[] default null, p_b1 text default null, p_b2 text default null, p_others jsonb default null)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  return (with st as (select * from public.qx_people(p_classes, p_parts, p_lang, p_certs, p_students, p_b1, p_b2, p_others)),
    sit as (select * from st where problem is null and cardinality(parts) > 0),
    g as (select g1 b1, g2 b2, lang, parts, count(*)::int n from sit group by 1, 2, 3, 4),
    -- what is needed from the bank: for those who sit, and for those left out only because the bank lacks their subject (so the page can say what is missing)
    ga as (select distinct g1 b1, g2 b2, lang, parts, problem is null sits from st where (problem is null or problem = 'bank') and cardinality(parts) > 0),
    need as (select x.part, r.subject, r.level, r.lang, r.places, bool_or(ga.sits) sits from ga cross join lateral unnest(ga.parts) x(part) cross join lateral public.qx_part(x.part, ga.b1, ga.b2, ga.lang) r group by 1, 2, 3, 4, 5),
    have as (select n.*, (select count(*)::int from public.qx_places(n.subject, n.level, n.lang) p where p.ok > 0) ready, (select count(*)::int from public.qx_places(n.subject, n.level, n.lang)) planned,
               (select coalesce(min(p.ok), 0) from public.qx_places(n.subject, n.level, n.lang) p) least from need n)
    select jsonb_build_object('students', (select count(*) from sit), 'others', (select count(*) from sit where who is not null),
      'groups', coalesce((select jsonb_agg(to_jsonb(g) order by n desc, cardinality(parts) desc, b1, b2) from g), '[]'),
      'out', coalesce((select jsonb_agg(jsonb_build_object('name', full_name, 'class', class_name, 'why', problem) order by ord) from st where problem is not null), '[]'),
      'skip', coalesce((select jsonb_agg(jsonb_build_object('name', full_name, 'class', class_name, 'certs', certs, 'free', cardinality(parts) = 0) order by ord) from st where problem is null and certs <> '{}'), '[]'),
      'need', coalesce((select jsonb_agg(to_jsonb(h) - 'sits' order by h.part, h.subject, h.lang) from have h), '[]'),
      'ok', exists (select 1 from g) and not exists (select 1 from have where sits and (ready <> places or planned <> places)),
      'least', (select min(least) from have where sits)));
end $$;
revoke all on function public.qx_check(bigint[], text[], text, jsonb, uuid[], text, text, jsonb) from public, anon;
grant execute on function public.qx_check(bigint[], text[], text, jsonb, uuid[], text, text, jsonb) to authenticated;

-- qx_make of 167; changed: p_others, qx_people instead of qx_students, the sheet columns who / person / person_ref, qx_exams.others
drop function if exists public.qx_make(text, date, bigint[], text[], text, int, jsonb, text, uuid[], text, text);
create or replace function public.qx_make(p_title text, p_date date, p_classes bigint[], p_parts text[], p_lang text default null, p_versions int default 4, p_certs jsonb default null, p_mode text default 'none', p_students uuid[] default null, p_b1 text default null, p_b2 text default null, p_others jsonb default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare eid bigint; g record; r record; pl record; it record; part text; items jsonb; picks bigint[]; seen bigint[] := '{}'; qid bigint; pas bigint[]; sd text; lastp bigint; nxt int; perm int[]; n int; cd int; chk jsonb; sets jsonb := '{}'; k text; ct jsonb; wants smallint[]; lv int; lft int[]; dl smallint; oth jsonb;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  ct := case when p_mode = 'none' then null else p_certs end;
  oth := (select jsonb_agg(jsonb_strip_nulls(jsonb_build_object('k', c.who, 'id', c.person_ref, 'name', c.person)) order by c.n) from public.qx_others_clean(p_others) c);
  if p_students is not null and cardinality(p_students) = 0 and oth is null then raise exception 'choose a student'; end if;
  if p_b1 is not null and p_b1 = p_b2 then raise exception 'choose the block subjects'; end if;
  chk := public.qx_check(coalesce(p_classes, '{}'), p_parts, p_lang, ct, p_students, p_b1, p_b2, oth);
  if not (chk->>'ok')::boolean then raise exception 'the bank is not ready for this test'; end if;
  if (chk->>'students')::int > 400 then raise exception 'too many students for one test'; end if;
  perform pg_advisory_xact_lock(111);
  insert into public.qx_exams (title, held_on, parts, lang, versions, class_ids, certs, student_ids, others) values (trim(p_title), p_date, p_parts, p_lang, p_versions, coalesce(p_classes, '{}'), p_mode, p_students, oth) returning id into eid;
  select coalesce(max(no), 100) into nxt from public.qx_booklets;
  -- seats by class and name (staff and guests last); the version changes from one neighbour to the next, also between different groups
  for g in select x.g1, x.g2, x.lang, x.parts, x.v from (select s.*, (row_number() over (order by s.ord) - 1) % p_versions + 1 v from public.qx_people(coalesce(p_classes, '{}'), p_parts, p_lang, ct, p_students, p_b1, p_b2, oth) s
             where s.problem is null and cardinality(s.parts) > 0) x group by 1, 2, 3, 4, 5 order by 3, 1 nulls first, 2 nulls first, 4, 5 loop
    items := '[]'; nxt := nxt + 1;
    foreach part in array g.parts loop
      select * into r from public.qx_part(part, g.g1, g.g2, g.lang);
      k := concat_ws('|', r.subject, r.level, r.lang, g.v);
      if not sets ? k then
        picks := '{}'; pas := '{}'; lv := 0;
        wants := public.qx_level_plan((select count(*) from public.qx_places(r.subject, r.level, r.lang))::int);
        lft := array[(select count(*) from unnest(wants) w where w = 1), (select count(*) from unnest(wants) w where w = 2), (select count(*) from unnest(wants) w where w = 3)]::int[];
        -- one question for every place: a text that was begun, then not yet in this test, then the wanted level (qx_level_plan), then used least, then by chance
        for pl in select * from public.qx_places(r.subject, r.level, r.lang) loop
          lv := lv + 1;
          select x.id, x.passage_id, x.lvl into qid, lastp, dl from public.qx_pick(pl.topic_id, r.lang, pas, seen, wants[lv], lft, true) x;
          if dl is not null then lft[dl] := lft[dl] - 1; end if;
          picks := picks || qid; seen := seen || qid; if lastp is not null then pas := pas || lastp; end if;   -- stay with a text that was begun
        end loop;
        sets := sets || jsonb_build_object(k, to_jsonb(picks));
      end if;
      n := r.first_n; sd := random()::text; lastp := null;
      for it in select q.* from public.qb_questions q where q.id in (select x::bigint from jsonb_array_elements_text(sets->k) x) order by md5(coalesce('p' || q.passage_id, 'q' || q.id) || sd), (select tt.pos from public.qb_topics tt where tt.id = q.topic_id), q.id loop   -- by chance, but the questions of one text stay together
        -- "all of the above" and the like only make sense in their own place
        if it.options::text ~* '(barcha|hamma|yuqorida|javob yo‘q|bárshe|barlıq|joqarıda|juwap joq|все |всё|выше|верного ответа нет|all of|none of|both )' then perm := array[0, 1, 2, 3];
        else select array_agg(x order by random()) into perm from generate_series(0, 3) x; end if;
        items := items || jsonb_build_array(jsonb_strip_nulls(jsonb_build_object('n', n, 'part', part, 'q', it.id, 'p', it.prompt,
          'o', (select jsonb_agg(it.options->u.k order by u.o) from unnest(perm) with ordinality u(k, o)), 'a', array_position(perm, it.answer) - 1, 'g', it.image, 'x', it.passage_id,
          'xt', case when it.passage_id is distinct from lastp then (select pg.body from public.qb_passages pg where pg.id = it.passage_id) end)));
        lastp := it.passage_id;
        n := n + 1;
      end loop;
    end loop;
    insert into public.qx_booklets (no, exam_id, b1, b2, lang, version, items, parts) values (nxt, eid, g.g1, g.g2, g.lang, g.v, items, g.parts);
  end loop;
  update public.qb_questions set used_n = used_n + 1 where id = any (seen);   -- used_n = in how many tests
  for it in select s.*, case when cardinality(s.parts) > 0 then row_number() over (partition by cardinality(s.parts) > 0 order by s.ord) else 0 end seat
              from public.qx_people(coalesce(p_classes, '{}'), p_parts, p_lang, ct, p_students, p_b1, p_b2, oth) s where s.problem is null order by s.ord loop
    loop cd := 100000 + floor(random() * 900000)::int; exit when not exists (select 1 from public.qx_sheets where code = cd); end loop;
    insert into public.qx_sheets (code, exam_id, student_id, booklet_id, seat, class_name, parts, certs, b1, b2, lang, who, person, person_ref)
      values (cd, eid, it.student_id, case when it.seat > 0 then (select b.id from public.qx_booklets b where b.exam_id = eid and b.b1 is not distinct from it.g1 and b.b2 is not distinct from it.g2
        and b.lang = it.lang and b.parts = it.parts and b.version = (it.seat - 1) % p_versions + 1) end, it.seat, it.class_name, it.parts, it.certs, it.b1, it.b2, it.lang,
        it.who, case when it.who is not null then it.full_name end, it.person_ref);
  end loop;
  return eid;
end $$;
revoke all on function public.qx_make(text, date, bigint[], text[], text, int, jsonb, text, uuid[], text, text, jsonb) from public, anon;
grant execute on function public.qx_make(text, date, bigint[], text[], text, int, jsonb, text, uuid[], text, text, jsonb) to authenticated;

-- qx_get of 113; changed: staff and guests (no students row) are kept, their "class" is the word in the sheet's language, 'who' added
create or replace function public.qx_get(p_id bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  return (select jsonb_build_object('exam', to_jsonb(e),
    'booklets', (select jsonb_agg(to_jsonb(b) || jsonb_build_object('students', (select count(*) from public.qx_sheets s where s.booklet_id = b.id)) order by b.no) from public.qx_booklets b where b.exam_id = e.id),
    'sheets', (select jsonb_agg(jsonb_strip_nulls(jsonb_build_object('code', s.code, 'seat', s.seat, 'name', coalesce(st.full_name, s.person), 'certs', s.certs, 'who', s.who))
                  || jsonb_build_object('class', coalesce(public.qx_who_word(s.who, coalesce(s.lang, b.lang)), s.class_name), 'lang', coalesce(s.lang, b.lang), 'b1', coalesce(s.b1, b.b1), 'b2', coalesce(s.b2, b.b2),
                  'parts', coalesce(s.parts, e.parts), 'booklet', b.no) order by s.seat = 0, s.seat, coalesce(st.full_name, s.person))
                 from public.qx_sheets s left join public.students st on st.id = s.student_id left join public.qx_booklets b on b.id = s.booklet_id
                where s.exam_id = e.id and (s.student_id is null or st.id is not null)))
    from public.qx_exams e where e.id = p_id);
end $$;

-- qx_list of 119; changed: the average is of the students only (staff and guests are left out)
create or replace function public.qx_list()
returns table (id bigint, title text, held_on date, parts text[], lang text, versions int, students int, booklets int, classes text, created_at timestamptz,
               class_ids bigint[], results int, avg_pct numeric, published_at timestamptz, archived boolean, one boolean)
language sql stable security definer set search_path = '' as $$
  select e.id, e.title, e.held_on, e.parts, e.lang, e.versions,
         (select count(*)::int from public.qx_sheets s where s.exam_id = e.id and s.booklet_id is not null),
         (select count(*)::int from public.qx_booklets b where b.exam_id = e.id),
         (select string_agg(c.name, ', ' order by c.grade, c.letter) from public.classes c where c.id = any (e.class_ids)), e.created_at, e.class_ids,
         (select count(*)::int from public.qx_results r where r.exam_id = e.id),
         -- average of the test part, in % of what each student sat
         (select round(avg(r.points * 100.0 / nullif((select sum(case p when 'b1' then 93 when 'b2' then 63 else 11 end) from unnest(s.parts) p), 0)), 1)
            from public.qx_results r join public.qx_sheets s on s.code = r.code where r.exam_id = e.id and s.who is null),
         e.published_at, e.archived, e.student_ids is not null or e.others is not null
    from public.qx_exams e where public.is_admin() order by e.held_on desc, e.id desc;
$$;

-- qb_answer_rows of 166; changed: answers of staff and guests do not count for the question statistics
create or replace function public.qb_answer_rows()
returns table (question_id bigint, ok boolean, blank boolean, grp text)
language sql stable security definer set search_path = '' as $$
  with sheets as (
    select 'qx' || r.exam_id k, r.answers, b.items, s.parts, r.points
      from public.qx_results r join public.qx_sheets s on s.code = r.code join public.qx_booklets b on b.id = s.booklet_id
     where s.who is null
    union all
    select 'gx' || r.test_id, r.answers, b.items, null::text[], r.points
      from public.gx_results r join public.gx_sheets s on s.code = r.code
      join public.gx_booklets b on b.test_id = s.test_id and b.no = s.booklet_no
  ), ranked as (
    select sh.*, percent_rank() over (partition by sh.k order by sh.points) pr, count(*) over (partition by sh.k) n from sheets sh
  )
  select (y->>'q')::bigint,
         substr(rk.answers, (y->>'n')::int, 1) = substr('ABCD', (y->>'a')::int + 1, 1),
         substr(rk.answers, (y->>'n')::int, 1) = '-',
         case when rk.n < 10 then null when rk.pr >= 0.73 then 'hi' when rk.pr <= 0.27 then 'lo' end
    from ranked rk, jsonb_array_elements(rk.items) y
   where y ? 'q' and not coalesce((y->>'v')::boolean, false)
     and (rk.parts is null or y->>'part' = any (rk.parts))
$$;
revoke all on function public.qb_answer_rows() from public, anon, authenticated;
