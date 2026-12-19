-- 127: pictures and reading texts in the DTM question bank. Safe to run twice. Needs 110, 126; replaces qb_list, qb_save (110), qb_spot_next (126),
-- qx_make (118) and gx_make (121): after re-running 110, 118, 121 or 126 run 127 again.
-- Picture: one for a question, kept in the question itself as a small data: address (the page shrinks it first), printed under the question text.
-- Text (passage): saved once, tied to its questions with qb_questions.passage_id. In a test its questions stay together and the text is frozen into
-- the first of them (item keys: g = picture, x = text id, xt = the text, only on the first question of the group).

create table if not exists public.qb_passages (
  id bigint generated always as identity primary key,
  subject text not null check (subject in ('ma','fiz','kim','bio','en','tar','geo','ona','uzb','rus','huq')),
  lang text not null check (lang in ('kaa', 'uz', 'ru', 'en')),
  title text not null check (char_length(title) between 2 and 120),            -- only for the teachers' list, never printed
  body text not null check (char_length(body) between 20 and 3000),
  created_by uuid references public.profiles(id) on delete set null default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.qb_passages enable row level security;
revoke all on public.qb_passages from anon, authenticated;
alter table public.qb_questions add column if not exists image text;
alter table public.qb_questions add column if not exists passage_id bigint references public.qb_passages(id) on delete restrict;
do $$ begin
  if not exists (select 1 from pg_constraint where conname = 'qb_questions_image_ok') then
    alter table public.qb_questions add constraint qb_questions_image_ok check (image is null or (image ~ '^data:image/(png|jpeg|webp);base64,' and char_length(image) <= 120000));
  end if;
end $$;
create index if not exists qb_questions_passage on public.qb_questions (passage_id) where passage_id is not null;

-- ===== texts =====
create or replace function public.qb_passages_list(p_subject text, p_lang text default null)
returns table (id bigint, lang text, title text, body text, questions int, updated_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select p.id, p.lang, p.title, p.body, (select count(*) from public.qb_questions q where q.passage_id = p.id and q.status <> 'out')::int, p.updated_at
    from public.qb_passages p where p.subject = p_subject and public.qb_can(p.subject, p.lang) and (p_lang is null or p.lang = p_lang) order by p.title, p.id;
$$;
-- a changed text sends its approved questions back to "waiting": they must be read again with the new text
create or replace function public.qb_passage_save(p_id bigint, p_subject text, p_lang text, p_title text, p_body text)
returns bigint language plpgsql security definer set search_path = '' as $$
declare rid bigint; old record; b text := trim(coalesce(p_body, ''));
begin
  if p_id is null then
    if not public.qb_can(p_subject, p_lang) then raise exception 'no rights for this subject'; end if;
    if (p_subject = 'en') <> (p_lang = 'en') then raise exception 'wrong language for this topic'; end if;
    insert into public.qb_passages (subject, lang, title, body) values (p_subject, p_lang, trim(p_title), b) returning id into rid;
  else
    select * into old from public.qb_passages where id = p_id;
    if old.id is null then raise exception 'not found'; end if;
    if not public.qb_can(old.subject, old.lang) then raise exception 'no rights for this subject'; end if;
    update public.qb_passages set title = trim(p_title), body = b, updated_at = now() where id = p_id returning id into rid;
    if old.body is distinct from b then
      update public.qb_questions set status = 'draft', checked_by = null, checked_at = null, updated_at = now() where passage_id = p_id and status = 'ok';
    end if;
  end if;
  return rid;
end $$;
create or replace function public.qb_passage_delete(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
declare old record;
begin
  select * into old from public.qb_passages where id = p_id;
  if old.id is null then return; end if;
  if not public.qb_can(old.subject, old.lang) then raise exception 'no rights for this subject'; end if;
  if exists (select 1 from public.qb_questions where passage_id = p_id) then raise exception 'the text has questions'; end if;
  delete from public.qb_passages where id = p_id;
end $$;

-- ===== questions: the list also gives the picture and the text =====
drop function if exists public.qb_list(text, text, text, text, bigint, text, int);
create function public.qb_list(p_subject text, p_level text, p_lang text default null, p_status text default null,
                               p_topic bigint default null, p_search text default null, p_from int default 0)
returns table (id bigint, topic_id bigint, pos int, topic text, lang text, prompt text, options jsonb, answer int, solution text, status text, note text,
               source text, author text, checker text, checked_at timestamptz, updated_at timestamptz, total int, image text, passage_id bigint, passage text, passage_body text)
language sql stable security definer set search_path = '' as $$
  select q.id, t.id, t.pos, t.name, q.lang, q.prompt, q.options, q.answer, q.solution, q.status, q.note, q.source, a.full_name, c.full_name,
         q.checked_at, q.updated_at, count(*) over ()::int, q.image, q.passage_id, g.title, g.body
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
    left join public.profiles a on a.id = q.created_by left join public.profiles c on c.id = q.checked_by left join public.qb_passages g on g.id = q.passage_id
   where t.subject = p_subject and t.level = p_level and public.qb_can(t.subject, q.lang)
     and (p_lang is null or q.lang = p_lang) and (p_status is null or q.status = p_status) and (p_topic is null or t.id = p_topic)
     and (coalesce(trim(p_search), '') = '' or q.id::text = ltrim(trim(p_search), '№# ') or strpos(lower(q.prompt || ' ' || q.options::text), lower(trim(p_search))) > 0)
   order by t.pos, q.id limit 50 offset greatest(coalesce(p_from, 0), 0);
$$;

-- p_image: null = keep the picture, '' = take it away, else the new one. p_passage: null = keep, 0 = none, else the text.
-- (So a page from before this file, which sends neither, never loses a picture or a text.)
drop function if exists public.qb_save(bigint, bigint, text, text, jsonb, int, text);
create or replace function public.qb_save(p_id bigint, p_topic bigint, p_lang text, p_prompt text, p_options jsonb, p_answer int, p_solution text default null,
                                          p_image text default null, p_passage bigint default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare rid bigint; opts jsonb; sj text; pl text; old record; pg record;
begin
  select subject, lang into sj, pl from public.qb_topics where id = p_topic;
  if sj is null then raise exception 'choose a topic'; end if;
  if not public.qb_can(sj, p_lang) then raise exception 'no rights for this subject'; end if;
  if (sj = 'en') <> (p_lang = 'en') or (pl <> '' and pl <> p_lang) then raise exception 'wrong language for this topic'; end if;
  if jsonb_typeof(p_options) is distinct from 'array' then raise exception 'fill in all 4 options'; end if;
  select jsonb_agg(trim(x) order by n) into opts from jsonb_array_elements_text(p_options) with ordinality e(x, n) where trim(x) <> '';
  if coalesce(jsonb_array_length(opts), 0) <> 4 then raise exception 'fill in all 4 options'; end if;
  if (select count(distinct x) from jsonb_array_elements_text(opts) x) <> 4 then raise exception 'two options are the same'; end if;
  if p_answer is null or p_answer not between 0 and 3 then raise exception 'mark the right option'; end if;
  if p_image is not null and p_image <> '' and (p_image !~ '^data:image/(png|jpeg|webp);base64,' or char_length(p_image) > 120000) then raise exception 'the picture is too big'; end if;
  if coalesce(p_passage, 0) > 0 then
    select subject, lang into pg from public.qb_passages where id = p_passage;
    if pg.subject is distinct from sj or pg.lang is distinct from p_lang then raise exception 'the text belongs to another subject or language'; end if;
  end if;
  if exists (select 1 from public.qb_questions q where q.topic_id = p_topic and q.lang = p_lang and q.prompt = trim(p_prompt) and q.options = opts and q.id is distinct from p_id
               and q.passage_id is not distinct from nullif(p_passage, 0)) then
    raise exception 'this question is already in the bank'; end if;
  if p_id is null then
    insert into public.qb_questions (topic_id, lang, prompt, options, answer, solution, source, created_by, image, passage_id)
    values (p_topic, p_lang, trim(p_prompt), opts, p_answer, nullif(trim(coalesce(p_solution, '')), ''), 'teacher', (select auth.uid()), nullif(p_image, ''), nullif(p_passage, 0)) returning id into rid;
  else
    select q.lang, t.subject into old from public.qb_questions q join public.qb_topics t on t.id = q.topic_id where q.id = p_id;
    if old.subject is null then raise exception 'not found'; end if;
    if not public.qb_can(old.subject, old.lang) then raise exception 'no rights for this subject'; end if;
    update public.qb_questions set topic_id = p_topic, lang = p_lang, prompt = trim(p_prompt), options = opts, answer = p_answer,
      solution = nullif(trim(coalesce(p_solution, '')), ''), status = 'draft', note = null, checked_by = null, checked_at = null, updated_at = now(),
      image = case when p_image is null then image else nullif(p_image, '') end, passage_id = case when p_passage is null then passage_id else nullif(p_passage, 0) end
     where id = p_id returning id into rid;
  end if;
  return rid;
end $$;

-- the answer check shows the picture and the text too (still never the saved answer)
drop function if exists public.qb_spot_next(text, int);
create function public.qb_spot_next(p_subject text, p_n int default 10)
returns table (id bigint, level text, pos int, topic text, lang text, prompt text, options jsonb, image text, passage_body text)
language sql volatile security definer set search_path = '' as $$
  with me as materialized (
    select coalesce(public.is_admin(), false) as adm,
           array(select b.lang from public.qb_people b join public.profiles p on p.id = b.profile_id
                  where b.profile_id = (select auth.uid()) and p.role = 'teacher' and b.subject = p_subject) as langs)
  select q.id, t.level, t.pos, t.name, q.lang, q.prompt, q.options, q.image, (select g.body from public.qb_passages g where g.id = q.passage_id)
    from me m, public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where t.subject = p_subject and q.status = 'ok' and (m.adm or '' = any (m.langs) or q.lang = any (m.langs))
     and q.created_by is distinct from (select auth.uid())
     and not exists (select 1 from public.qb_spot s where s.question_id = q.id)
   order by random() limit least(greatest(coalesce(p_n, 10), 1), 30);
$$;

-- ===== making a test: the picture and the text are frozen into the booklet; the questions of one text stay together =====
create or replace function public.qx_make(p_title text, p_date date, p_classes bigint[], p_parts text[], p_lang text default null, p_versions int default 4, p_certs jsonb default null, p_mode text default 'none', p_students uuid[] default null, p_b1 text default null, p_b2 text default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare eid bigint; g record; r record; pl record; it record; part text; items jsonb; picks bigint[]; seen bigint[] := '{}'; qid bigint; pas bigint[]; sd text; lastp bigint; nxt int; perm int[]; n int; cd int; chk jsonb; sets jsonb := '{}'; k text; ct jsonb;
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
        picks := '{}'; pas := '{}';
        -- one question for every place: first those not yet in this test, then those used least, then by chance
        for pl in select * from public.qx_places(r.subject, r.level, r.lang) loop
          select q.id, q.passage_id into qid, lastp from public.qb_questions q where q.topic_id = pl.topic_id and q.lang = r.lang and q.status = 'ok'
            order by (q.passage_id is not null and q.passage_id = any (pas)) desc, coalesce(cardinality(array_positions(seen, q.id)), 0), q.used_n, random() limit 1;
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
              from public.qx_students(p_classes, p_parts, p_lang, ct, p_students, p_b1, p_b2) s where s.problem is null order by s.ord loop
    loop cd := 100000 + floor(random() * 900000)::int; exit when not exists (select 1 from public.qx_sheets where code = cd); end loop;
    insert into public.qx_sheets (code, exam_id, student_id, booklet_id, seat, class_name, parts, certs, b1, b2, lang)
      values (cd, eid, it.student_id, case when it.seat > 0 then (select b.id from public.qx_booklets b where b.exam_id = eid and b.b1 is not distinct from it.g1 and b.b2 is not distinct from it.g2
        and b.lang = it.lang and b.parts = it.parts and b.version = (it.seat - 1) % p_versions + 1) end, it.seat, it.class_name, it.parts, it.certs, it.b1, it.b2, it.lang);
  end loop;
  return eid;
end $$;

create or replace function public.gx_make(p_title text, p_date date, p_parts text[], p_lang text, p_b1 text, p_b2 text, p_versions int, p_copies int)
returns bigint language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); a public.gx_accounts; rd jsonb; tid bigint; part text; r record; pl record; it record; items jsonb; picks bigint[]; seen bigint[] := '{}';
  qid bigint; pas bigint[]; sd text; lastp bigint; perm int[]; n int; v int; cd int; ps text[]; b1 text := case when 'b1' = any (p_parts) then p_b1 end; b2 text := case when 'b2' = any (p_parts) then p_b2 end;
begin
  select * into a from public.gx_accounts where profile_id = uid for update;
  if a.profile_id is null or a.status <> 'approved' then raise exception 'account not approved'; end if;
  if p_lang is null or p_lang not in ('uz', 'kaa', 'ru') then raise exception 'unknown language'; end if;
  select array_agg(x order by array_position(array['ona','mam','tar','b1','b2'], x)) into ps from (select distinct x from unnest(p_parts) x where x in ('ona','mam','tar','b1','b2')) z;
  if ps is null then raise exception 'choose a part'; end if;
  if ('b1' = any (ps) and b1 is null) or ('b2' = any (ps) and b2 is null) or (b1 is not null and b1 = b2) then raise exception 'choose the block subjects'; end if;
  if p_versions is null or p_versions < 1 or p_versions > least(6, greatest(1, public.gx_set_int('max_versions'))) then raise exception 'too many versions'; end if;
  if p_copies is null or p_copies < 1 or p_copies > least(300, public.gx_set_int('max_copies')) then raise exception 'too many copies'; end if;
  if p_copies < p_versions * greatest(1, public.gx_set_int('min_per_version')) then raise exception 'too few copies for the versions'; end if;
  if a.credits < p_copies then raise exception 'not enough booklets'; end if;
  if (select count(*) from public.gx_tests t where t.owner = uid and t.created_at >= date_trunc('day', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent') >= public.gx_set_int('per_day') then
    raise exception 'daily limit reached'; end if;
  rd := public.gx_ready(p_lang);
  if exists (select 1 from unnest(ps) x where x in ('ona','mam','tar') and not rd->'m' ? x) or (b1 is not null and not rd->'b' ? b1) or (b2 is not null and not rd->'b' ? b2) then
    raise exception 'the bank is not ready for this test'; end if;
  insert into public.gx_tests (owner, title, held_on, parts, lang, b1, b2, versions, copies) values (uid, left(trim(coalesce(p_title, '')), 120), coalesce(p_date, current_date), ps, p_lang, b1, b2, p_versions, p_copies)
    returning id into tid;
  for v in 1 .. p_versions loop
    items := '[]';
    foreach part in array ps loop
      select * into r from public.qx_part(part, b1, b2, p_lang);
      picks := '{}'; pas := '{}';
      for pl in select * from public.qx_places(r.subject, r.level, r.lang) loop
        select q.id, q.passage_id into qid, lastp from public.qb_questions q where q.topic_id = pl.topic_id and q.lang = r.lang and q.status = 'ok'
          order by (q.passage_id is not null and q.passage_id = any (pas)) desc, coalesce(cardinality(array_positions(seen, q.id)), 0), random() limit 1;
        picks := picks || qid; seen := seen || qid; if lastp is not null then pas := pas || lastp; end if;   -- stay with a text that was begun
      end loop;
      n := r.first_n; sd := random()::text; lastp := null;
      for it in select q.* from public.qb_questions q where q.id = any (picks) order by md5(coalesce('p' || q.passage_id, 'q' || q.id) || sd), (select tt.pos from public.qb_topics tt where tt.id = q.topic_id), q.id loop   -- by chance, but the questions of one text stay together
        if it.options::text ~* '(barcha|hamma|yuqorida|javob yo‘q|bárshe|barlıq|joqarıda|juwap joq|все |всё|выше|верного ответа нет|all of|none of|both )' then perm := array[0, 1, 2, 3];
        else select array_agg(x order by random()) into perm from generate_series(0, 3) x; end if;
        items := items || jsonb_build_array(jsonb_strip_nulls(jsonb_build_object('n', n, 'part', part, 'q', it.id, 'p', it.prompt,
          'o', (select jsonb_agg(it.options->u.k order by u.o) from unnest(perm) with ordinality u(k, o)), 'a', array_position(perm, it.answer) - 1, 'g', it.image, 'x', it.passage_id,
          'xt', case when it.passage_id is distinct from lastp then (select pg.body from public.qb_passages pg where pg.id = it.passage_id) end)));
        lastp := it.passage_id;
        n := n + 1;
      end loop;
    end loop;
    insert into public.gx_booklets (test_id, no, items) values (tid, v, items);
  end loop;
  for n in 1 .. p_copies loop
    loop cd := 1000000 + floor(random() * 9000000)::int; exit when not exists (select 1 from public.gx_sheets where code = cd); end loop;
    insert into public.gx_sheets (code, test_id, booklet_no, seat) values (cd, tid, (n - 1) % p_versions + 1, n);
  end loop;
  update public.gx_accounts set credits = credits - p_copies where profile_id = uid;
  insert into public.gx_ledger (profile_id, delta, kind, test_id, done_by) values (uid, -p_copies, 'test', tid, uid);
  return tid;
end $$;

do $$ declare f text; begin
  foreach f in array array['qb_passages_list(text,text)', 'qb_passage_save(bigint,text,text,text,text)', 'qb_passage_delete(bigint)', 'qb_list(text,text,text,text,bigint,text,int)',
    'qb_save(bigint,bigint,text,text,jsonb,int,text,text,bigint)', 'qb_spot_next(text,int)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
