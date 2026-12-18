-- 114: fixing a question of a test that was already made (bank.html, tab "Tests" → a test → "A mistake in a question"). Safe to run twice.
-- Needs 111, 112 and 113. Replaces qx_save_result of 112: re-run 114 after 112.
-- A booklet keeps its own frozen copy of every question (qx_booklets.items: n, part, q, p, o, a). Fixing the bank does not touch a test that
-- was already made, so a mistake found after the test is fixed HERE, for that test only:
--   key  = another option is right (chosen by its text in one booklet, found again in every booklet of the test, whatever the order)
--   void = the question is cancelled: everybody gets the point for it
--   undo = back to the key of the day the test was made (kept in a0)
-- Then every saved result of the test that has this question is worked out again. Admins only. Every change is written to qx_fixes.

create table if not exists public.qx_fixes (
  id bigint generated always as identity primary key,
  exam_id bigint not null references public.qx_exams(id) on delete cascade,
  question_id bigint not null,
  action text not null check (action in ('key', 'void', 'undo')),
  answer text,                                                   -- key: the option that counts now (its text)
  note text check (char_length(note) <= 300),
  results int not null default 0,                                -- saved results with this question
  changed int not null default 0,                                -- of them, how many got other points
  done_by uuid references public.profiles(id) on delete set null default auth.uid(),
  done_at timestamptz not null default now()
);
create index if not exists qx_fixes_exam on public.qx_fixes (exam_id, question_id);
alter table public.qx_fixes enable row level security;
revoke all on public.qx_fixes from anon, authenticated;

-- points of one sheet from the frozen key. A cancelled question (v) counts as right for everybody. Same weights as 112: b1 3.1, b2 2.1, others 1.1
create or replace function public.qx_score(p_items jsonb, p_answers text, out rights jsonb, out points numeric)
language sql immutable set search_path = '' as $$
  select coalesce(jsonb_object_agg(part, k), '{}'::jsonb), coalesce(sum(k * case part when 'b1' then 3.1 when 'b2' then 2.1 else 1.1 end), 0)
    from (select y->>'part' part,
                 count(*) filter (where coalesce((y->>'v')::boolean, false) or substr(p_answers, (y->>'n')::int, 1) = substr('ABCD', (y->>'a')::int + 1, 1))::int k
            from jsonb_array_elements(p_items) y group by 1) z;
$$;

-- same as 112, the points now come from qx_score (so a fixed or cancelled question counts the same way for sheets saved later)
create or replace function public.qx_save_result(p_exam bigint, p_code int, p_booklet int, p_answers text, p_fixed int[] default '{}', p_replace boolean default false)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s record; a text; r jsonb; pt numeric; old public.qx_results; fx int[];
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  if p_answers is null or p_answers !~ '^[ABCD-]{90}$' then raise exception 'answers are not complete'; end if;
  select x.code, x.exam_id, b.no, b.items into s from public.qx_sheets x join public.qx_booklets b on b.id = x.booklet_id where x.code = p_code;
  if s.code is null then raise exception 'unknown sheet'; end if;
  if s.exam_id is distinct from p_exam then raise exception 'sheet of another test'; end if;
  if s.no is distinct from p_booklet then raise exception 'booklet number does not match'; end if;
  -- only the questions of this test count
  select string_agg(case when i.n is null then '-' else substr(p_answers, g, 1) end, '' order by g) into a
    from generate_series(1, 90) g left join (select (y->>'n')::int n from jsonb_array_elements(s.items) y) i on i.n = g;
  select sc.rights, sc.points into r, pt from public.qx_score(s.items, a) sc;
  select coalesce(array_agg(distinct f order by f), '{}') into fx from unnest(p_fixed) f where f between 1 and 90;
  select * into old from public.qx_results where code = p_code for update;
  if old.code is not null and old.answers = a then return jsonb_build_object('state', 'same', 'points', old.points, 'rights', old.rights); end if;
  if old.code is not null and not coalesce(p_replace, false) then return jsonb_build_object('state', 'differs', 'points', old.points, 'new', pt); end if;
  insert into public.qx_results (code, exam_id, answers, fixed, rights, points) values (p_code, p_exam, a, fx, r, pt)
    on conflict (code) do update set answers = excluded.answers, fixed = excluded.fixed, rights = excluded.rights, points = excluded.points, saved_by = (select auth.uid()), saved_at = now();
  return jsonb_build_object('state', 'saved', 'points', pt, 'rights', r);
end $$;

-- what a student or teacher reports: "booklet 103, question 47" → the question as printed, the bank question behind it and its fixes
create or replace function public.qx_find(p_exam bigint, p_booklet int, p_n int)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare b record; it jsonb; qid bigint;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  select bk.id, bk.no, bk.exam_id, bk.lang, bk.items into b from public.qx_booklets bk where bk.no = p_booklet;
  if b.id is null then raise exception 'no such booklet'; end if;
  if b.exam_id is distinct from p_exam then raise exception 'booklet of another test'; end if;
  select y into it from jsonb_array_elements(b.items) y where (y->>'n')::int = p_n;
  if it is null then raise exception 'no such question in this booklet'; end if;
  qid := (it->>'q')::bigint;
  return jsonb_build_object('booklet', b.no, 'lang', b.lang, 'item', it,
    'bank', (select jsonb_build_object('id', q.id, 'subject', t.subject, 'level', t.level, 'lang', q.lang, 'topic', t.pos || '. ' || t.name, 'status', q.status,
                                       'changed', q.updated_at > (select e.created_at from public.qx_exams e where e.id = p_exam))
               from public.qb_questions q join public.qb_topics t on t.id = q.topic_id where q.id = qid),
    'booklets', (select count(*) from public.qx_booklets x where x.exam_id = p_exam and x.items @> jsonb_build_array(jsonb_build_object('q', qid))),
    'results', (select count(*) from public.qx_results r join public.qx_sheets s on s.code = r.code join public.qx_booklets x on x.id = s.booklet_id
                 where r.exam_id = p_exam and x.items @> jsonb_build_array(jsonb_build_object('q', qid))),
    'fixes', coalesce((select jsonb_agg(jsonb_build_object('action', f.action, 'answer', f.answer, 'note', f.note, 'results', f.results, 'changed', f.changed,
                                                           'by', p.full_name, 'at', f.done_at) order by f.done_at)
                        from public.qx_fixes f left join public.profiles p on p.id = f.done_by where f.exam_id = p_exam and f.question_id = qid), '[]'::jsonb));
end $$;

-- one item of a booklet after a fix (txt = text of the option that counts now)
create or replace function public.qx_fix_item(y jsonb, p_action text, txt text)
returns jsonb language plpgsql immutable set search_path = '' as $$
declare pos int; base jsonb := case when y ? 'a0' then '{}'::jsonb else jsonb_build_object('a0', y->'a') end;
begin
  if p_action = 'undo' then return (y - 'v' - 'a0') || jsonb_build_object('a', coalesce(y->'a0', y->'a')); end if;
  if p_action = 'void' then return y || base || jsonb_build_object('v', true); end if;
  select o.i - 1 into pos from jsonb_array_elements_text(y->'o') with ordinality o(v, i) where o.v = txt order by o.i limit 1;
  if pos is null then raise exception 'option not found in booklet'; end if;
  return (y - 'v') || base || jsonb_build_object('a', pos);
end $$;

-- p_letter = 0–3, the option as printed in booklet p_booklet (only for 'key')
create or replace function public.qx_fix(p_exam bigint, p_booklet int, p_n int, p_action text, p_letter int default null, p_note text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare b record; it jsonb; qid bigint; txt text; bk record; r record; sc record; nb int := 0; nr int := 0; nc int := 0;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  if p_action is null or p_action not in ('key', 'void', 'undo') then raise exception 'unknown fix'; end if;
  select x.id, x.exam_id, x.items into b from public.qx_booklets x where x.no = p_booklet;
  if b.id is null then raise exception 'no such booklet'; end if;
  if b.exam_id is distinct from p_exam then raise exception 'booklet of another test'; end if;
  select y into it from jsonb_array_elements(b.items) y where (y->>'n')::int = p_n;
  if it is null then raise exception 'no such question in this booklet'; end if;
  qid := (it->>'q')::bigint;
  if p_action = 'key' then
    if p_letter is null or p_letter not between 0 and 3 then raise exception 'choose the right option'; end if;
    txt := it->'o'->>p_letter;
    if txt is null then raise exception 'choose the right option'; end if;
  end if;
  -- every booklet of the test with this question (other versions have it under another number and in another order)
  for bk in select x.id, x.items from public.qx_booklets x where x.exam_id = p_exam and x.items @> jsonb_build_array(jsonb_build_object('q', qid)) order by x.id for update loop
    update public.qx_booklets set items = (select jsonb_agg(case when (e.y->>'q')::bigint = qid then public.qx_fix_item(e.y, p_action, txt) else e.y end order by e.i)
                                             from jsonb_array_elements(bk.items) with ordinality e(y, i)) where id = bk.id;
    nb := nb + 1;
  end loop;
  -- work the saved results out again (answers stay as they were read)
  for r in select q.code, q.answers, q.points, x.items from public.qx_results q join public.qx_sheets s on s.code = q.code join public.qx_booklets x on x.id = s.booklet_id
            where q.exam_id = p_exam and x.items @> jsonb_build_array(jsonb_build_object('q', qid)) for update of q loop
    select * into sc from public.qx_score(r.items, r.answers);
    update public.qx_results set rights = sc.rights, points = sc.points where code = r.code;
    nr := nr + 1; if sc.points is distinct from r.points then nc := nc + 1; end if;
  end loop;
  insert into public.qx_fixes (exam_id, question_id, action, answer, note, results, changed)
    values (p_exam, qid, p_action, txt, nullif(left(trim(coalesce(p_note, '')), 300), ''), nr, nc);
  return jsonb_build_object('booklets', nb, 'results', nr, 'changed', nc);
end $$;

do $$ declare f text; begin
  foreach f in array array['qx_save_result(bigint,int,int,text,int[],boolean)','qx_find(bigint,int,int)','qx_fix(bigint,int,int,text,int,text)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
  foreach f in array array['qx_score(jsonb,text)','qx_fix_item(jsonb,text,text)'] loop
    execute format('revoke all on function public.%s from public, anon, authenticated', f); end loop;
end $$;
