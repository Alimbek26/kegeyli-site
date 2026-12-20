-- 162: difficulty from real answers. Run in the Supabase SQL Editor; it raises an exception at the end, so nothing stays.
-- Expect: stats 3, levels 3, flagged 1; first question easy (p 1.0), second medium with d -1.0 and a "Kilti durıs pa?" line,
-- third hard (p 0.25, d about +0.9). Uses 3 approved questions and 40 existing student ids only inside the rolled-back block.
do $$
declare e bigint; b bigint; q bigint[]; sid uuid[]; i int; ans text; out1 jsonb; st text;
begin
  select array_agg(id order by id) into q from (select id from qb_questions where status='ok' and diff_by='rule' order by id limit 3) z;
  select array_agg(id) into sid from (select id from students limit 40) z;
  insert into qx_exams(title, held_on, parts, versions, class_ids) values ('ZZ test', current_date, array['b1'], 1, '{}') returning id into e;
  insert into qx_booklets(no, exam_id, lang, version, items, parts) values (99901, e, 'kaa', 1,
    jsonb_build_array(jsonb_build_object('n',31,'part','b1','q',q[1],'a',0), jsonb_build_object('n',32,'part','b1','q',q[2],'a',1),
                      jsonb_build_object('n',33,'part','b1','q',q[3],'a',2)), array['b1']) returning id into b;
  for i in 1..40 loop   -- q1 everybody right; q2 only the weak half right (looks like a wrong key); q3 only the strongest 10 right
    ans := repeat('-',30) || 'A' || case when i <= 20 then 'B' else 'C' end || case when i > 30 then 'C' else 'D' end || repeat('-',57);
    insert into qx_sheets(code, exam_id, student_id, booklet_id, seat, class_name, parts, lang) values (990000+i, e, sid[i], b, i, '11A', array['b1'], 'kaa');
    insert into qx_results(code, exam_id, answers, rights, points) values (990000+i, e, ans, '{}', i);
  end loop;
  out1 := qb_stats_refresh();
  select string_agg(format('p=%s d=%s lvl=%s by=%s why=%s', s.p, s.d, x.difficulty, x.diff_by, left(coalesce(x.check_why,'-'),40)), ' | ' order by s.question_id)
    into st from qb_stats s join qb_questions x on x.id=s.question_id where s.question_id = any(q);
  raise exception 'ROLLBACK % %', out1, st;
end $$;
