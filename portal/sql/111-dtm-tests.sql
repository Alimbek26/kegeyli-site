-- 111: test builder for the DTM paper tests (bank.html, tab "Tests"). Safe to run twice. Needs 06, 28 (cert_plans), 110.
-- Admins only. A test = chosen classes and parts. For every group of students with the same subjects and language the database makes
-- several booklet versions from APPROVED questions, mixes questions and options, and freezes them: a later change in the bank never
-- changes a printed booklet or its key. Every student gets a sheet with a random 6-digit number (the QR code on the answer sheet).

alter table public.qb_questions add column if not exists used_n int not null default 0;   -- in how many booklets it has been

create table if not exists public.qx_exams (
  id bigint generated always as identity primary key,
  title text not null check (char_length(title) between 3 and 120),
  held_on date not null,
  parts text[] not null check (array_length(parts, 1) between 1 and 5 and parts <@ array['ona','mam','tar','b1','b2']),
  lang text check (lang in ('kaa', 'uz', 'ru')),            -- one language for everybody; null = each student's own
  versions int not null check (versions between 1 and 6),
  class_ids bigint[] not null,
  created_by uuid references public.profiles(id) on delete set null default auth.uid(),
  created_at timestamptz not null default now()
);
create table if not exists public.qx_booklets (
  id bigint generated always as identity primary key,
  no int not null unique check (no between 101 and 99999),
  exam_id bigint not null references public.qx_exams(id) on delete cascade,
  b1 text, b2 text, lang text not null, version int not null,
  items jsonb not null                                       -- [{n, part, q, p, o: [4], a}] n = number on the answer sheet (1–90), a = right option from 0
);
create index if not exists qx_booklets_exam on public.qx_booklets (exam_id);
create table if not exists public.qx_sheets (
  code int primary key check (code between 100000 and 999999),
  exam_id bigint not null references public.qx_exams(id) on delete cascade,
  student_id uuid not null references public.students(id) on delete cascade,
  booklet_id bigint not null references public.qx_booklets(id) on delete cascade,
  seat int not null, class_name text not null,
  unique (exam_id, student_id)
);
alter table public.qx_exams enable row level security;
alter table public.qx_booklets enable row level security;
alter table public.qx_sheets enable row level security;
revoke all on public.qx_exams, public.qx_booklets, public.qx_sheets from anon, authenticated;

-- one row for each student of the classes: the group, or why the student cannot take this test. Not for pages.
create or replace function public.qx_students(p_classes bigint[], p_parts text[], p_lang text)
returns table (student_id uuid, full_name text, class_name text, b1 text, b2 text, lang text, problem text)
language sql stable security definer set search_path = '' as $$
  select s.id, s.full_name, c.name, case when 'b1' = any (p_parts) then x.block1 end, case when 'b2' = any (p_parts) then x.block2 end, coalesce(p_lang, x.native),
    case when ('b1' = any (p_parts) and x.block1 is null) or ('b2' = any (p_parts) and x.block2 is null) then 'plan' when coalesce(p_lang, x.native) is null then 'lang' end
  from public.students s join public.classes c on c.id = s.current_class_id left join public.cert_plans x on x.student_id = s.id
  where s.current_class_id = any (p_classes) and s.status = 'studying' order by c.grade, c.letter, s.full_name;
$$;
-- what every part needs: subject, level, language of the questions, number of places, first number on the answer sheet
create or replace function public.qx_part(p_part text, p_b1 text, p_b2 text, p_lang text)
returns table (subject text, level text, lang text, places int, first_n int) language sql immutable set search_path = '' as $$
  select s, l, case when s = 'en' then 'en' else p_lang end, k, f from (values ('ona','ona','m',10,1), ('mam','ma','m',10,11), ('tar','tar','m',10,21), ('b1',p_b1,'b',30,31), ('b2',p_b2,'b',30,61)) v(p, s, l, k, f) where p = p_part;
$$;
-- places of a part: how many approved questions each has in this language
create or replace function public.qx_places(p_subject text, p_level text, p_lang text)
returns table (topic_id bigint, pos int, ok int) language sql stable security definer set search_path = '' as $$
  select t.id, t.pos, (select count(*)::int from public.qb_questions q where q.topic_id = t.id and q.lang = p_lang and q.status = 'ok')
    from public.qb_topics t where t.subject = p_subject and t.level = p_level and (t.lang = '' or t.lang = p_lang);
$$;
revoke all on function public.qx_students(bigint[], text[], text), public.qx_part(text, text, text, text), public.qx_places(text, text, text) from public, anon, authenticated;

-- look before making: groups, students left out, and what is missing in the bank
create or replace function public.qx_check(p_classes bigint[], p_parts text[], p_lang text default null)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  return (with st as (select * from public.qx_students(p_classes, p_parts, p_lang)),
    g as (select b1, b2, lang, count(*)::int n from st where problem is null group by 1, 2, 3),
    need as (select distinct x.part, r.subject, r.level, r.lang, r.places from g cross join unnest(p_parts) x(part) cross join lateral public.qx_part(x.part, g.b1, g.b2, g.lang) r),
    have as (select n.*, (select count(*)::int from public.qx_places(n.subject, n.level, n.lang) p where p.ok > 0) ready, (select count(*)::int from public.qx_places(n.subject, n.level, n.lang)) planned,
               (select coalesce(min(p.ok), 0) from public.qx_places(n.subject, n.level, n.lang) p) least from need n)
    select jsonb_build_object('students', (select count(*) from st where problem is null),
      'groups', coalesce((select jsonb_agg(to_jsonb(g) order by n desc) from g), '[]'),
      'out', coalesce((select jsonb_agg(jsonb_build_object('name', full_name, 'class', class_name, 'why', problem)) from st where problem is not null), '[]'),
      'need', coalesce((select jsonb_agg(to_jsonb(h) order by h.part, h.subject, h.lang) from have h), '[]'),
      'ok', exists (select 1 from g) and not exists (select 1 from have where ready <> places or planned <> places),
      'least', (select min(least) from have)));
end $$;

create or replace function public.qx_make(p_title text, p_date date, p_classes bigint[], p_parts text[], p_lang text default null, p_versions int default 4)
returns bigint language plpgsql security definer set search_path = '' as $$
declare eid bigint; bid bigint; g record; r record; pl record; it record; part text; v int; items jsonb; picks bigint[]; seen bigint[] := '{}'; qid bigint; nxt int; perm int[]; n int; cd int; used int[] := '{}'; chk jsonb;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  chk := public.qx_check(p_classes, p_parts, p_lang);
  if not (chk->>'ok')::boolean then raise exception 'the bank is not ready for this test'; end if;
  if (chk->>'students')::int > 400 then raise exception 'too many students for one test'; end if;
  perform pg_advisory_xact_lock(111);
  insert into public.qx_exams (title, held_on, parts, lang, versions, class_ids) values (trim(p_title), p_date, p_parts, p_lang, p_versions, p_classes) returning id into eid;
  select coalesce(max(no), 100) into nxt from public.qx_booklets;
  for g in select s.b1, s.b2, s.lang, count(*)::int c from public.qx_students(p_classes, p_parts, p_lang) s where s.problem is null group by 1, 2, 3 order by 3, 1, 2 loop
    for v in 1..least(p_versions, g.c) loop
      items := '[]'; nxt := nxt + 1;
      foreach part in array array['ona','mam','tar','b1','b2'] loop
        continue when not part = any (p_parts);
        select * into r from public.qx_part(part, g.b1, g.b2, g.lang);
        picks := '{}';
        -- one question for every place: first those not yet in this test, then those used least, then by chance
        for pl in select * from public.qx_places(r.subject, r.level, r.lang) loop
          select q.id into qid from public.qb_questions q where q.topic_id = pl.topic_id and q.lang = r.lang and q.status = 'ok'
            order by coalesce(cardinality(array_positions(seen, q.id)), 0), q.used_n, random() limit 1;
          picks := picks || qid; seen := seen || qid;
        end loop;
        n := r.first_n;
        for it in select q.* from public.qb_questions q where q.id = any (picks) order by random() loop
          -- "all of the above" and the like only make sense in their own place
          if it.options::text ~* '(barcha|hamma|yuqorida|javob yo‘q|bárshe|barlıq|joqarıda|juwap joq|все |всё|выше|верного ответа нет|all of|none of|both )' then perm := array[0, 1, 2, 3];
          else select array_agg(x order by random()) into perm from generate_series(0, 3) x; end if;
          items := items || jsonb_build_array(jsonb_build_object('n', n, 'part', part, 'q', it.id, 'p', it.prompt,
            'o', (select jsonb_agg(it.options->k order by o) from unnest(perm) with ordinality u(k, o)), 'a', array_position(perm, it.answer) - 1));
          n := n + 1;
        end loop;
      end loop;
      insert into public.qx_booklets (no, exam_id, b1, b2, lang, version, items) values (nxt, eid, g.b1, g.b2, g.lang, v, items);
      update public.qb_questions set used_n = used_n + 1 where id in (select (x->>'q')::bigint from jsonb_array_elements(items) x);
    end loop;
  end loop;
  -- seats by class and name; the version changes from one neighbour to the next
  for it in select s.*, row_number() over () seat, row_number() over (partition by s.b1, s.b2, s.lang order by s.ord) k, count(*) over (partition by s.b1, s.b2, s.lang) c
              from public.qx_students(p_classes, p_parts, p_lang) with ordinality s(student_id, full_name, class_name, b1, b2, lang, problem, ord) where s.problem is null order by s.ord loop
    select b.id into bid from public.qx_booklets b where b.exam_id = eid and b.b1 is not distinct from it.b1 and b.b2 is not distinct from it.b2 and b.lang = it.lang
       and b.version = (it.k - 1) % least(p_versions, it.c) + 1;
    loop cd := 100000 + floor(random() * 900000)::int; exit when not exists (select 1 from public.qx_sheets where code = cd); end loop;
    insert into public.qx_sheets (code, exam_id, student_id, booklet_id, seat, class_name) values (cd, eid, it.student_id, bid, it.seat, it.class_name);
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
    'sheets', (select jsonb_agg(jsonb_build_object('code', s.code, 'seat', s.seat, 'class', s.class_name, 'name', st.full_name, 'booklet', b.no, 'lang', b.lang, 'b1', b.b1, 'b2', b.b2) order by s.seat)
                 from public.qx_sheets s join public.students st on st.id = s.student_id join public.qx_booklets b on b.id = s.booklet_id where s.exam_id = e.id))
    from public.qx_exams e where e.id = p_id);
end $$;
create or replace function public.qx_delete(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  update public.qb_questions q set used_n = greatest(0, used_n - x.n) from (select (i->>'q')::bigint id, count(*)::int n from public.qx_booklets b, jsonb_array_elements(b.items) i where b.exam_id = p_id group by 1) x where x.id = q.id;
  delete from public.qx_exams where id = p_id;
end $$;
do $$ declare f text; begin
  foreach f in array array['qx_check(bigint[],text[],text)','qx_make(text,date,bigint[],text[],text,int)','qx_list()','qx_get(bigint)','qx_delete(bigint)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;
