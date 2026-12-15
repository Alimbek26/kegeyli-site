-- =====================================================================
-- 86: copy of the PIIMA journal in the portal (journal.html). Run in Supabase → SQL Editor. Safe to run twice.
-- Filled twice a day (14:00, 20:00) by the PIIMA journal bot server (private repo Alimbek26/piima-jurnal-bot,
-- portal_sync.py) through pj_ingest_start / pj_ingest_class / pj_ingest_finish. Those check a shared secret; only its
-- sha256 is stored, in cron_secrets ('pj_sync_sha256'), set by hand, never in git:
--   insert into cron_secrets(name, value) values ('pj_sync_sha256', '<sha256 hex of the secret>')
--     on conflict (name) do update set value = excluded.value;
-- Pages only READ. Who sees what (RLS): students their own marks (+ lessons/topics of their class), class teachers
-- their class (teacher_classes 'head' or teachers.head_classes), subject teachers their journals (teachers.slug),
-- admins everything. Admins fix name matches: pj_set_student_match(), table pj_teacher_map.
-- =====================================================================
create table if not exists public.pj_journals (
  id bigint primary key,                    -- PIIMA journalId
  class_id bigint references public.classes(id) on delete cascade,
  class_name text not null,
  subject text not null,
  teacher_name text,                        -- as written in PIIMA
  teacher_slug text references public.teachers(slug) on update cascade on delete set null,
  group_no smallint not null default 0,     -- 0 whole class, 1/2 group
  assessed boolean not null default true,
  updated_at timestamptz not null default now()
);
create index if not exists pj_journals_class_id_idx on public.pj_journals(class_id);
create index if not exists pj_journals_teacher_slug_idx on public.pj_journals(teacher_slug);

create table if not exists public.pj_lessons (
  id bigint primary key,                    -- PIIMA lesson id
  journal_id bigint not null references public.pj_journals(id) on delete cascade,
  date date, lesson_no int, term smallint, type_code text, type_name text, topic text, homework text,
  max_score smallint                         -- PIIMA maxScore (10 at this school)
);
alter table public.pj_lessons add column if not exists max_score smallint;
create index if not exists pj_lessons_journal_id_date_idx on public.pj_lessons(journal_id, date);

create table if not exists public.pj_students (
  piima_id bigint primary key,
  class_id bigint references public.classes(id) on delete set null,
  full_name text not null,
  group_no smallint,
  student_id uuid references public.students(id) on delete set null,
  match_manual boolean not null default false,
  updated_at timestamptz not null default now()
);
create index if not exists pj_students_student_id_idx on public.pj_students(student_id);
create index if not exists pj_students_class_id_idx on public.pj_students(class_id);

create table if not exists public.pj_marks (
  lesson_id bigint not null references public.pj_lessons(id) on delete cascade,
  piima_student_id bigint not null,
  grade text, absent boolean not null default false, excused boolean not null default false,
  primary key (lesson_id, piima_student_id)
);
create index if not exists pj_marks_piima_student_id_idx on public.pj_marks(piima_student_id);

create table if not exists public.pj_gaps (
  id bigserial primary key,
  journal_id bigint references public.pj_journals(id) on delete cascade,
  class_id bigint references public.classes(id) on delete cascade,
  date date,
  kind smallint,          -- 1 lesson not added, 2 no grades at all, 3 BSB/ChSB grades missing
  lesson_type text, note text
);
create index if not exists pj_gaps_journal_id_idx on public.pj_gaps(journal_id);

create table if not exists public.pj_teacher_map (   -- manual fixes: PIIMA teacher name -> portal teacher
  piima_name text primary key,
  teacher_slug text not null references public.teachers(slug) on update cascade on delete cascade
);

create table if not exists public.pj_sync (
  id bigserial primary key,
  started_at timestamptz not null default now(), finished_at timestamptz, ok boolean,
  classes int, journals int, lessons int, marks int, unmatched_students int, unmatched_teachers int,
  note text, sample jsonb
);

alter table public.pj_journals enable row level security;
alter table public.pj_lessons enable row level security;
alter table public.pj_students enable row level security;
alter table public.pj_marks enable row level security;
alter table public.pj_gaps enable row level security;
alter table public.pj_teacher_map enable row level security;
alter table public.pj_sync enable row level security;

-- ---------- name helpers (PIIMA writes names in CAPITALS, the portal in Karakalpak Latin)
create or replace function public.pj_norm(t text) returns text      -- lower case Latin letters only (Cyrillic transliterated)
language sql immutable set search_path to '' as $$
  select array_to_string(array(
    select w from unnest(string_to_array(
      regexp_replace(
        translate(
          replace(replace(replace(replace(replace(replace(replace(lower(coalesce(t,'')),
            'щ','sh'),'ш','sh'),'ч','ch'),'ц','ts'),'ю','yu'),'я','ya'),'ё','yo'),
          'абвгғдежзийкқлмнңоөпрстуүўфхҳыэǵğńıíáäóöúüşçъьʻʼ‘’`''',
          'abvggdejziykqlmnnooprstuuwfxhieggniiaaoouusc'),
        '[^a-z ]', '', 'g'), ' ')) w where w <> ''), ' ')
$$;
create or replace function public.pj_key(t text) returns text
language sql immutable set search_path to '' as $$
  select array_to_string((string_to_array(public.pj_norm(t), ' '))[1:2], ' ')
$$;
create or replace function public.pj_key_rev(t text) returns text
language sql immutable set search_path to '' as $$
  select array_to_string(array[(string_to_array(public.pj_norm(t), ' '))[2], (string_to_array(public.pj_norm(t), ' '))[1]], ' ')
$$;

-- consonant skeleton of the first two words: PIIMA (Uzbek spelling) vs portal (Karakalpak): Joldasbayev = Joldasbaev, q = k, x = h
create or replace function public.pj_skel(t text) returns text
language sql immutable set search_path to '' as $$
  select array_to_string(array(select regexp_replace(translate(w, 'qx', 'kh'), '[aeiouyw]', '', 'g')
                                 from unnest((string_to_array(public.pj_norm(t), ' '))[1:2]) w), ' ')
$$;
-- teacher: manual map → same first two words (either order) → the only teacher with the same skeleton
create or replace function public.pj_match_teacher(p_name text) returns text
language sql stable security definer set search_path to '' as $$
  select coalesce(
    (select tm.teacher_slug from public.pj_teacher_map tm where public.pj_norm(tm.piima_name) = public.pj_norm(p_name) limit 1),
    (select t.slug from public.teachers t
      where public.pj_key(t.full_name) in (public.pj_key(p_name), public.pj_key_rev(p_name)) order by t.slug limit 1),
    (select min(t.slug) from public.teachers t where public.pj_skel(t.full_name) = public.pj_skel(p_name)
      having count(*) = 1))
$$;
-- student of a class: same first two words → the only pupil of the class with the same skeleton
create or replace function public.pj_match_student(p_class bigint, p_name text) returns uuid
language sql stable security definer set search_path to '' as $$
  select coalesce(
    (select st.id from public.students st where st.current_class_id = p_class and st.status = 'studying'
        and (public.pj_key(st.full_name) = public.pj_key(p_name) or public.pj_key_rev(st.full_name) = public.pj_key(p_name))
      order by st.id limit 1),
    (select (array_agg(st.id))[1] from public.students st where st.current_class_id = p_class and st.status = 'studying'
        and public.pj_skel(st.full_name) = public.pj_skel(p_name) having count(*) = 1))
$$;
revoke all on function public.pj_match_teacher(text) from public, anon, authenticated;
revoke all on function public.pj_match_student(bigint, text) from public, anon, authenticated;

-- ---------- access helpers
create or replace function public.pj_my_slugs() returns setof text
language sql stable security definer set search_path to '' as $$
  select t.slug from public.teachers t join public.profiles p on p.id = t.profile_id
   where t.profile_id = (select auth.uid()) and p.role in ('teacher','admin')
$$;
create or replace function public.pj_can_class(cid bigint) returns boolean
language sql stable security definer set search_path to '' as $$
  select public.is_admin()
      or public.is_head_of(cid)
      or exists (select 1 from public.teachers t join public.profiles p on p.id = t.profile_id
                  join public.classes c on c.id = cid
                 where t.profile_id = (select auth.uid()) and p.role in ('teacher','admin')
                   and c.name = any(t.head_classes))
$$;
create or replace function public.pj_can_journal(jid bigint) returns boolean
language sql stable security definer set search_path to '' as $$
  select exists (select 1 from public.pj_journals j where j.id = jid
                  and (public.pj_can_class(j.class_id) or j.teacher_slug in (select public.pj_my_slugs())))
$$;
create or replace function public.pj_my_piima_ids() returns setof bigint
language sql stable security definer set search_path to '' as $$
  select ps.piima_id from public.pj_students ps
   where ps.student_id = public.my_student_id() and public.is_member()
$$;
create or replace function public.pj_my_class() returns bigint
language sql stable security definer set search_path to '' as $$
  select ps.class_id from public.pj_students ps
   where ps.student_id = public.my_student_id() and public.is_member() limit 1
$$;

-- ---------- read rules (no write rules: writes only through pj_ingest_* and the admin functions below)
drop policy if exists pj_journals_read on public.pj_journals;
create policy pj_journals_read on public.pj_journals for select to authenticated
  using (public.pj_can_class(class_id) or teacher_slug in (select public.pj_my_slugs()) or class_id = public.pj_my_class());
drop policy if exists pj_lessons_read on public.pj_lessons;
create policy pj_lessons_read on public.pj_lessons for select to authenticated
  using (public.pj_can_journal(journal_id)
         or exists (select 1 from public.pj_journals j where j.id = journal_id and j.class_id = public.pj_my_class()));
drop policy if exists pj_students_read on public.pj_students;
create policy pj_students_read on public.pj_students for select to authenticated
  using (public.pj_can_class(class_id) or piima_id in (select public.pj_my_piima_ids())
         or exists (select 1 from public.pj_journals j where j.class_id = pj_students.class_id
                     and j.teacher_slug in (select public.pj_my_slugs())));
drop policy if exists pj_marks_read on public.pj_marks;
create policy pj_marks_read on public.pj_marks for select to authenticated
  using (piima_student_id in (select public.pj_my_piima_ids())
         or exists (select 1 from public.pj_lessons l where l.id = lesson_id and public.pj_can_journal(l.journal_id)));
drop policy if exists pj_gaps_read on public.pj_gaps;
create policy pj_gaps_read on public.pj_gaps for select to authenticated
  using (public.pj_can_class(class_id) or public.pj_can_journal(journal_id));
drop policy if exists pj_sync_read on public.pj_sync;
create policy pj_sync_read on public.pj_sync for select to authenticated using (public.is_admin());
drop policy if exists pj_teacher_map_read on public.pj_teacher_map;
create policy pj_teacher_map_read on public.pj_teacher_map for select to authenticated using (public.is_admin());
drop policy if exists pj_teacher_map_admin on public.pj_teacher_map;
create policy pj_teacher_map_admin on public.pj_teacher_map for all to authenticated
  using (public.is_admin()) with check (public.is_admin());

-- admin fixes a student match by hand (kept on later syncs)
create or replace function public.pj_set_student_match(p_piima bigint, p_student uuid) returns void
language plpgsql security definer set search_path to '' as $$
begin
  if not public.is_admin() then raise exception 'admin_only'; end if;
  update public.pj_students set student_id = p_student, match_manual = p_student is not null, updated_at = now()
   where piima_id = p_piima;
end $$;
revoke all on function public.pj_set_student_match(bigint, uuid) from public, anon;
grant execute on function public.pj_set_student_match(bigint, uuid) to authenticated;

-- ---------- writing (the bot server)
create or replace function public.pj_check(p_secret text) returns void
language plpgsql stable security definer set search_path to '' as $$
begin
  if p_secret is null or length(p_secret) < 30
     or not exists (select 1 from public.cron_secrets
                     where name = 'pj_sync_sha256'
                       and value = encode(extensions.digest(convert_to(p_secret, 'UTF8'), 'sha256'), 'hex')) then
    raise exception 'bad_secret';
  end if;
end $$;

create or replace function public.pj_ingest_start(p_secret text, p_sample jsonb default null) returns bigint
language plpgsql security definer set search_path to '' as $$
declare sid bigint;
begin
  perform public.pj_check(p_secret);
  insert into public.pj_sync (sample) values (p_sample) returning id into sid;
  delete from public.pj_sync where started_at < now() - interval '60 days';
  return sid;
end $$;

-- one class per call: students (+ name match), journals (+ teacher match), lessons, marks, gaps
create or replace function public.pj_ingest_class(p_secret text, p_data jsonb) returns jsonb
language plpgsql security definer set search_path to '' as $$
declare
  cid bigint; cname text := p_data->>'class';
  jids bigint[]; nles int := 0; nmarks int := 0;
begin
  perform public.pj_check(p_secret);
  select c.id into cid from public.classes c join public.academic_years y on y.id = c.year_id and y.is_current
   where c.name = cname limit 1;
  if cid is null then
    select id into cid from public.classes where name = cname order by id desc limit 1;
  end if;

  insert into public.pj_students (piima_id, class_id, full_name, group_no, updated_at)
  select (s->>'id')::bigint, cid, s->>'name', nullif(s->>'group','')::smallint, now()
    from jsonb_array_elements(coalesce(p_data->'students','[]')) s
  on conflict (piima_id) do update set class_id = excluded.class_id, full_name = excluded.full_name,
     group_no = excluded.group_no, updated_at = now();

  update public.pj_students ps set student_id = public.pj_match_student(cid, ps.full_name)
   where ps.class_id = cid and not ps.match_manual
     and ps.student_id is distinct from public.pj_match_student(cid, ps.full_name);

  insert into public.pj_journals (id, class_id, class_name, subject, teacher_name, teacher_slug, group_no, assessed, updated_at)
  select (j->>'id')::bigint, cid, cname, coalesce(j->>'subject','?'), j->>'teacher', public.pj_match_teacher(j->>'teacher'),
         coalesce((j->>'group')::smallint, 0), coalesce((j->>'assessed')::boolean, true), now()
    from jsonb_array_elements(coalesce(p_data->'journals','[]')) j
  on conflict (id) do update set class_id = excluded.class_id, class_name = excluded.class_name,
     subject = excluded.subject, teacher_name = excluded.teacher_name, teacher_slug = excluded.teacher_slug,
     group_no = excluded.group_no, assessed = excluded.assessed, updated_at = now();

  select array_agg((j->>'id')::bigint) into jids from jsonb_array_elements(coalesce(p_data->'journals','[]')) j;
  jids := coalesce(jids, '{}');
  if coalesce((p_data->>'complete')::boolean, false) then
    delete from public.pj_journals where class_id = cid and not (id = any(jids));
  end if;

  delete from public.pj_lessons l where l.journal_id = any(jids)
     and not exists (select 1 from jsonb_array_elements(coalesce(p_data->'journals','[]')) j,
                                   jsonb_array_elements(coalesce(j->'lessons','[]')) le
                      where (le->>'id')::bigint = l.id);
  insert into public.pj_lessons (id, journal_id, date, lesson_no, term, type_code, type_name, topic, homework, max_score)
  select (le->>'id')::bigint, (j->>'id')::bigint, nullif(le->>'date','')::date, nullif(le->>'no','')::int,
         nullif(le->>'term','')::smallint, le->>'code', le->>'type', nullif(le->>'topic',''), nullif(le->>'hw',''),
         nullif(le->>'max','')::smallint
    from jsonb_array_elements(coalesce(p_data->'journals','[]')) j, jsonb_array_elements(coalesce(j->'lessons','[]')) le
  on conflict (id) do update set journal_id = excluded.journal_id, date = excluded.date, lesson_no = excluded.lesson_no,
     term = excluded.term, type_code = excluded.type_code, type_name = excluded.type_name,
     topic = excluded.topic, homework = excluded.homework, max_score = excluded.max_score;
  get diagnostics nles = row_count;

  delete from public.pj_marks m using public.pj_lessons l where l.id = m.lesson_id and l.journal_id = any(jids);
  insert into public.pj_marks (lesson_id, piima_student_id, grade, absent, excused)
  select (le->>'id')::bigint, (mk->>0)::bigint, nullif(mk->>1,''), coalesce((mk->>2)::boolean,false), coalesce((mk->>3)::boolean,false)
    from jsonb_array_elements(coalesce(p_data->'journals','[]')) j,
         jsonb_array_elements(coalesce(j->'lessons','[]')) le,
         jsonb_array_elements(coalesce(le->'marks','[]')) mk
  on conflict (lesson_id, piima_student_id) do update set grade = excluded.grade, absent = excluded.absent, excused = excluded.excused;
  get diagnostics nmarks = row_count;

  if p_data ? 'gaps' then
    delete from public.pj_gaps where class_id = cid;
    insert into public.pj_gaps (journal_id, class_id, date, kind, lesson_type, note)
    select nullif(g->>'journal','')::bigint, cid, nullif(g->>'date','')::date, (g->>'kind')::smallint, g->>'type', g->>'note'
      from jsonb_array_elements(p_data->'gaps') g
     where nullif(g->>'journal','')::bigint is null or exists (select 1 from public.pj_journals jj where jj.id = (g->>'journal')::bigint);
  end if;

  return jsonb_build_object('class', cname, 'class_id', cid, 'journals', cardinality(jids), 'lessons', nles, 'marks', nmarks);
end $$;

create or replace function public.pj_ingest_finish(p_secret text, p_sync bigint, p_ok boolean, p_note text default null) returns jsonb
language plpgsql security definer set search_path to '' as $$
declare r jsonb;
begin
  perform public.pj_check(p_secret);
  -- refresh planner statistics right after the bulk rewrite (16 Dec 2026: stale statistics made the page time out)
  analyze public.pj_marks, public.pj_lessons, public.pj_journals, public.pj_students, public.pj_gaps;
  update public.pj_sync set finished_at = now(), ok = p_ok, note = p_note,
    classes = (select count(distinct class_id) from public.pj_journals),
    journals = (select count(*) from public.pj_journals),
    lessons = (select count(*) from public.pj_lessons),
    marks = (select count(*) from public.pj_marks),
    unmatched_students = (select count(*) from public.pj_students where student_id is null),
    unmatched_teachers = (select count(distinct teacher_name) from public.pj_journals where teacher_slug is null)
   where id = p_sync
  returning to_jsonb(pj_sync.*) - 'sample' into r;
  return r;
end $$;

revoke all on function public.pj_check(text) from public, anon, authenticated;
revoke all on function public.pj_ingest_start(text, jsonb) from public;
revoke all on function public.pj_ingest_class(text, jsonb) from public;
revoke all on function public.pj_ingest_finish(text, bigint, boolean, text) from public;
grant execute on function public.pj_ingest_start(text, jsonb) to anon, authenticated;
grant execute on function public.pj_ingest_class(text, jsonb) to anon, authenticated;
grant execute on function public.pj_ingest_finish(text, bigint, boolean, text) to anon, authenticated;

-- table rights (the rules above still decide which rows each person sees); nothing for anon
grant select on public.pj_journals, public.pj_lessons, public.pj_students, public.pj_marks, public.pj_gaps, public.pj_sync to authenticated;
grant select, insert, update, delete on public.pj_teacher_map to authenticated;
revoke all on public.pj_journals, public.pj_lessons, public.pj_students, public.pj_marks, public.pj_gaps, public.pj_sync, public.pj_teacher_map from anon;
