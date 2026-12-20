-- 163: DTM tests — easy, medium and hard in every version (20 Dec 2026). Needs 127 and 161.
-- REPLACES qx_make and gx_make of 127 (only the picking of one question per place changed): re-run 163 after 127.
--
-- Step 3 of the difficulty work. Before a part is picked, qx_level_plan(places) shares the places out by chance as
-- 30 % easy, 50 % medium, 20 % hard (10 places = 3/5/2, 30 places = 9/15/6). At each place qx_pick() then prefers, in this order:
--   1. a question of a reading text already begun (the questions of one text stay together),
--   2. a question not yet used in this test (so the versions differ),
--   3. a level whose share is not used up yet (a place without its level passes the share on), then the level planned for the place
--      (qb_questions.difficulty from 161/162; a question without a level counts as medium),
--   4. (school tests) the question used in the fewest tests, then chance.
-- So the topic plan always comes first; the level mix is the best the bank allows. qx_level_mix(items) counts the levels
-- of a frozen booklet (for checking).

create or replace function public.qx_level_plan(p_n int)
returns smallint[] language sql volatile set search_path = '' as $$
  select coalesce(array_agg(l order by random()), '{}')
    from (select case when g <= round(p_n * 0.3) then 1 when g > p_n - round(p_n * 0.2) then 3 else 2 end::smallint l
            from generate_series(1, greatest(p_n, 0)) g) z
$$;

drop function if exists public.qx_pick(bigint, text, bigint[], bigint[], smallint, boolean);
-- p_left = places still wanted at each level {easy, medium, hard} in this part; the caller lowers it after each pick,
-- so a place that has no question of its level passes its share on to the places after it
create or replace function public.qx_pick(p_topic bigint, p_lang text, p_pas bigint[], p_seen bigint[], p_want smallint, p_left int[], p_used boolean)
returns table (id bigint, passage_id bigint, lvl smallint) language sql volatile set search_path = '' as $$
  select q.id, q.passage_id, coalesce(q.difficulty, 2)::smallint from public.qb_questions q
   where q.topic_id = p_topic and q.lang = p_lang and q.status = 'ok'
   order by (q.passage_id is not null and q.passage_id = any (p_pas)) desc,
            coalesce(cardinality(array_positions(p_seen, q.id)), 0),
            coalesce(p_left[coalesce(q.difficulty, 2)], 0) > 0 desc,
            abs(coalesce(q.difficulty, 2) - coalesce(p_want, 2)),
            case when p_used then q.used_n else 0 end,
            random()
   limit 1
$$;

create or replace function public.qx_level_mix(p_items jsonb)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('easy', count(*) filter (where q.difficulty = 1), 'medium', count(*) filter (where coalesce(q.difficulty, 2) = 2),
                            'hard', count(*) filter (where q.difficulty = 3))
    from jsonb_array_elements(p_items) y join public.qb_questions q on q.id = (y->>'q')::bigint
$$;
revoke all on function public.qx_level_plan(int) from public, anon, authenticated;
revoke all on function public.qx_pick(bigint, text, bigint[], bigint[], smallint, int[], boolean) from public, anon, authenticated;
revoke all on function public.qx_level_mix(jsonb) from public, anon, authenticated;

create or replace function public.qx_make(p_title text, p_date date, p_classes bigint[], p_parts text[], p_lang text default null, p_versions int default 4, p_certs jsonb default null, p_mode text default 'none', p_students uuid[] default null, p_b1 text default null, p_b2 text default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare eid bigint; g record; r record; pl record; it record; part text; items jsonb; picks bigint[]; seen bigint[] := '{}'; qid bigint; pas bigint[]; sd text; lastp bigint; nxt int; perm int[]; n int; cd int; chk jsonb; sets jsonb := '{}'; k text; ct jsonb; wants smallint[]; lv int; lft int[]; dl smallint;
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
  qid bigint; pas bigint[]; sd text; lastp bigint; perm int[]; n int; v int; cd int; ps text[]; b1 text := case when 'b1' = any (p_parts) then p_b1 end; b2 text := case when 'b2' = any (p_parts) then p_b2 end; wants smallint[]; lv int; lft int[]; dl smallint;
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
      picks := '{}'; pas := '{}'; lv := 0;
      wants := public.qx_level_plan((select count(*) from public.qx_places(r.subject, r.level, r.lang))::int);
        lft := array[(select count(*) from unnest(wants) w where w = 1), (select count(*) from unnest(wants) w where w = 2), (select count(*) from unnest(wants) w where w = 3)]::int[];
      for pl in select * from public.qx_places(r.subject, r.level, r.lang) loop
        lv := lv + 1;
        select x.id, x.passage_id, x.lvl into qid, lastp, dl from public.qx_pick(pl.topic_id, r.lang, pas, seen, wants[lv], lft, false) x;
        if dl is not null then lft[dl] := lft[dl] - 1; end if;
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
