-- 89: lighter journal copy. The bot's light copy (portal_sync.py without --full) skips PIIMA's two "lesson not added"
-- requests per journal and sends "keep_gap_kinds": [1]; those gaps (kind 1) are then kept from the last full copy
-- (weekly, or portal_sync.py --full). Everything else is as in 86. Safe to run twice. Re-run after 86.
create or replace function public.pj_ingest_class(p_secret text, p_data jsonb) returns jsonb
language plpgsql security definer set search_path to '' as $$
declare
  cid bigint; cname text := p_data->>'class';
  jids bigint[]; nles int := 0; nmarks int := 0;
  keep smallint[] := array(select (x)::smallint from jsonb_array_elements_text(coalesce(p_data->'keep_gap_kinds','[]')) x);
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
    -- kinds listed in keep_gap_kinds were not re-read this time: keep them (only for journals that still exist)
    delete from public.pj_gaps where class_id = cid and not (kind = any(keep));
    insert into public.pj_gaps (journal_id, class_id, date, kind, lesson_type, note)
    select nullif(g->>'journal','')::bigint, cid, nullif(g->>'date','')::date, (g->>'kind')::smallint, g->>'type', g->>'note'
      from jsonb_array_elements(p_data->'gaps') g
     where nullif(g->>'journal','')::bigint is null or exists (select 1 from public.pj_journals jj where jj.id = (g->>'journal')::bigint);
  end if;

  return jsonb_build_object('class', cname, 'class_id', cid, 'journals', cardinality(jids), 'lessons', nles, 'marks', nmarks);
end $$;
revoke all on function public.pj_ingest_class(text, jsonb) from public;
grant execute on function public.pj_ingest_class(text, jsonb) to anon, authenticated;
