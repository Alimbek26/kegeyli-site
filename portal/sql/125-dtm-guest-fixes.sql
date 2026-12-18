-- 125: a teacher of another school can fix a mistake in a question of a test they made (dtm.html#t<id>/scan). Safe to run twice.
-- Needs 114 (qx_fix_item, qx_score), 116 and 117. The same idea as qx_find / qx_fix for our own tests:
--   key  = another option is right (chosen by its text in one version, found again in every version of the test)
--   void = the question is cancelled: everybody gets the point
--   undo = back to the key of the day the test was made
-- Only the owner of the test (or our admins) may do it, and only inside that one test: the bank is never changed from here.
-- Every key / void by a guest sends our admins a notice with the bank question number, so the bank gets checked too.

create table if not exists public.gx_fixes (
  id bigint generated always as identity primary key,
  test_id bigint not null references public.gx_tests(id) on delete cascade,
  question_id bigint not null,
  action text not null check (action in ('key', 'void', 'undo')),
  answer text,                                                   -- key: the option that counts now (its text)
  note text check (char_length(note) <= 300),
  results int not null default 0,
  changed int not null default 0,
  done_by uuid references public.profiles(id) on delete set null default auth.uid(),
  done_at timestamptz not null default now()
);
create index if not exists gx_fixes_test on public.gx_fixes (test_id, question_id);
alter table public.gx_fixes enable row level security;
revoke all on public.gx_fixes from anon, authenticated;

-- "version 2, question 47" → the question as printed and what was fixed before
create or replace function public.gx_find(p_test bigint, p_booklet int, p_n int)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare items jsonb; it jsonb; qid bigint;
begin
  if not public.gx_own(p_test) then raise exception 'no such test'; end if;
  select b.items into items from public.gx_booklets b where b.test_id = p_test and b.no = p_booklet;
  if items is null then raise exception 'no such booklet'; end if;
  select y into it from jsonb_array_elements(items) y where (y->>'n')::int = p_n;
  if it is null then raise exception 'no such question in this booklet'; end if;
  qid := (it->>'q')::bigint;
  return jsonb_build_object('booklet', p_booklet, 'item', it,
    'booklets', (select count(*) from public.gx_booklets x where x.test_id = p_test and x.items @> jsonb_build_array(jsonb_build_object('q', qid))),
    'results', (select count(*) from public.gx_results r join public.gx_sheets s on s.code = r.code join public.gx_booklets x on x.test_id = s.test_id and x.no = s.booklet_no
                 where r.test_id = p_test and x.items @> jsonb_build_array(jsonb_build_object('q', qid))),
    'fixes', coalesce((select jsonb_agg(jsonb_build_object('action', f.action, 'answer', f.answer, 'note', f.note, 'results', f.results, 'changed', f.changed, 'at', f.done_at) order by f.done_at)
                        from public.gx_fixes f where f.test_id = p_test and f.question_id = qid), '[]'::jsonb));
end $$;

-- p_letter = 0–3, the option as printed in version p_booklet (only for 'key')
create or replace function public.gx_fix(p_test bigint, p_booklet int, p_n int, p_action text, p_letter int default null, p_note text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare items jsonb; it jsonb; qid bigint; txt text; bk record; r record; sc record; nb int := 0; nr int := 0; nc int := 0; sch text;
begin
  if not public.gx_own(p_test) then raise exception 'no such test'; end if;
  if p_action is null or p_action not in ('key', 'void', 'undo') then raise exception 'unknown fix'; end if;
  select b.items into items from public.gx_booklets b where b.test_id = p_test and b.no = p_booklet;
  if items is null then raise exception 'no such booklet'; end if;
  select y into it from jsonb_array_elements(items) y where (y->>'n')::int = p_n;
  if it is null then raise exception 'no such question in this booklet'; end if;
  qid := (it->>'q')::bigint;
  if p_action = 'key' then
    if p_letter is null or p_letter not between 0 and 3 then raise exception 'choose the right option'; end if;
    txt := it->'o'->>p_letter;
    if txt is null then raise exception 'choose the right option'; end if;
  end if;
  for bk in select x.id, x.items from public.gx_booklets x where x.test_id = p_test and x.items @> jsonb_build_array(jsonb_build_object('q', qid)) order by x.id for update loop
    update public.gx_booklets set items = (select jsonb_agg(case when (e.y->>'q')::bigint = qid then public.qx_fix_item(e.y, p_action, txt) else e.y end order by e.i)
                                             from jsonb_array_elements(bk.items) with ordinality e(y, i)) where id = bk.id;
    nb := nb + 1;
  end loop;
  for r in select q.code, q.answers, q.points, x.items from public.gx_results q join public.gx_sheets s on s.code = q.code join public.gx_booklets x on x.test_id = s.test_id and x.no = s.booklet_no
            where q.test_id = p_test and x.items @> jsonb_build_array(jsonb_build_object('q', qid)) for update of q loop
    select * into sc from public.qx_score(r.items, r.answers);
    update public.gx_results set rights = sc.rights, points = sc.points where code = r.code;
    nr := nr + 1; if sc.points is distinct from r.points then nc := nc + 1; end if;
  end loop;
  insert into public.gx_fixes (test_id, question_id, action, answer, note, results, changed)
    values (p_test, qid, p_action, txt, nullif(left(trim(coalesce(p_note, '')), 300), ''), nr, nc);
  -- tell our admins, so the question is looked at in the bank too (not for an undo, not when an admin did it)
  if p_action <> 'undo' and not coalesce(public.is_admin(), false) then
    select a.school into sch from public.gx_tests t join public.gx_accounts a on a.profile_id = t.owner where t.id = p_test;
    perform public.reg_notify_admins('reg_gx_fix', 'DTM bank: № ' || qid || ' · ' || coalesce(sch, ''),
      case p_action when 'void' then 'Basqa mektep sorawdı biykar etti · Boshqa maktab savolni bekor qildi'
                    else 'Basqa mektep durıs juwaptı ózgertti · Boshqa maktab to‘g‘ri javobni o‘zgartirdi: ' || left(coalesce(txt, ''), 120) end
        || coalesce(' · ' || nullif(left(trim(coalesce(p_note, '')), 200), ''), ''), 'bank.html#questions');
  end if;
  return jsonb_build_object('booklets', nb, 'results', nr, 'changed', nc);
end $$;

do $$ declare f text; begin
  foreach f in array array['gx_find(bigint,int,int)', 'gx_fix(bigint,int,int,text,int,text)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;
