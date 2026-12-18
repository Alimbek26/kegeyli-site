-- 126: spot-check of the answer keys in the DTM question bank (bank.html#check, portal/bank-spot.js). Safe to run twice. Needs 110.
-- Why: the bank was loaded as "approved" without a teacher looking at every key. A teacher of the subject gets approved questions picked at random,
-- WITHOUT the saved answer, and marks the option they think is right. Same as the bank = the key is confirmed. Different = the teacher sees the saved
-- answer and says who is right. A wrong key or a faulty question goes to "needs fixing" (status fix), so it cannot get into a new test.
-- One check for each question (the first one counts). Tests that were already made are not touched (their questions are frozen copies).

create table if not exists public.qb_spot (
  question_id bigint primary key references public.qb_questions(id) on delete cascade,
  profile_id uuid references public.profiles(id) on delete set null default auth.uid(),
  verdict text not null check (verdict in ('ok', 'key', 'bad')),        -- key confirmed · the saved key is wrong · the question itself is faulty
  pick int not null check (pick between 0 and 3),                       -- what the teacher marked, from 0
  key_was int not null check (key_was between 0 and 3),                 -- the saved answer on that day
  note text check (char_length(note) <= 500),
  created_at timestamptz not null default now()
);
create index if not exists qb_spot_who on public.qb_spot (profile_id);
alter table public.qb_spot enable row level security;
revoke all on public.qb_spot from anon, authenticated;

-- the next questions to check: approved, not checked yet, not written by me. The saved answer and the solution are NOT sent.
create or replace function public.qb_spot_next(p_subject text, p_n int default 10)
returns table (id bigint, level text, pos int, topic text, lang text, prompt text, options jsonb)
language sql volatile security definer set search_path = '' as $$
  with me as materialized (
    select coalesce(public.is_admin(), false) as adm,
           array(select b.lang from public.qb_people b join public.profiles p on p.id = b.profile_id
                  where b.profile_id = (select auth.uid()) and p.role = 'teacher' and b.subject = p_subject) as langs)
  select q.id, t.level, t.pos, t.name, q.lang, q.prompt, q.options
    from me m, public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   where t.subject = p_subject and q.status = 'ok' and (m.adm or '' = any (m.langs) or q.lang = any (m.langs))
     and q.created_by is distinct from (select auth.uid())
     and not exists (select 1 from public.qb_spot s where s.question_id = q.id)
   order by random() limit least(greatest(coalesce(p_n, 10), 1), 30);
$$;

-- one answer. p_verdict is only needed when the teacher's option differs from the saved one: without it nothing is saved and the saved answer comes back.
create or replace function public.qb_spot_answer(p_id bigint, p_pick int, p_verdict text default null, p_note text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare r record; v text; nt text := nullif(trim(coalesce(p_note, '')), ''); n int;
begin
  select q.answer, q.solution, q.status, q.lang, t.subject into r from public.qb_questions q join public.qb_topics t on t.id = q.topic_id where q.id = p_id;
  if r.subject is null then raise exception 'not found'; end if;
  if not public.qb_can(r.subject, r.lang) then raise exception 'no rights for this subject'; end if;
  if p_pick is null or p_pick not between 0 and 3 then raise exception 'choose the right option'; end if;
  if r.status <> 'ok' or exists (select 1 from public.qb_spot where question_id = p_id) then return jsonb_build_object('done', true); end if;
  if p_pick = r.answer then v := 'ok';
  elsif p_verdict is null then return jsonb_build_object('same', false, 'answer', r.answer, 'solution', r.solution);
  elsif p_verdict not in ('ok', 'key', 'bad') then raise exception 'unknown verdict';
  else v := p_verdict; end if;
  if v = 'bad' and nt is null then raise exception 'write what to fix'; end if;
  insert into public.qb_spot (question_id, profile_id, verdict, pick, key_was, note) values (p_id, (select auth.uid()), v, p_pick, r.answer, left(nt, 500))
    on conflict (question_id) do nothing;
  get diagnostics n = row_count;
  if n = 0 then return jsonb_build_object('done', true); end if;
  if v in ('key', 'bad') then
    update public.qb_questions set status = 'fix', checked_by = (select auth.uid()), checked_at = now(), updated_at = now(),
      note = left(case when v = 'key' then 'Tekseriw: durıs juwap ' || substr('ABCD', p_pick + 1, 1) || ' (bankte ' || substr('ABCD', r.answer + 1, 1) || ')' || coalesce('. ' || nt, '')
                       else 'Tekseriw: ' || nt end, 500)
     where id = p_id;
  end if;
  return jsonb_build_object('same', p_pick = r.answer, 'verdict', v);
end $$;

-- numbers for each of my subjects: approved now, checked, wrong keys, faulty questions, checked by me
create or replace function public.qb_spot_stats()
returns table (subject text, total int, checked int, wrong_key int, wrong_q int, mine int)
language sql stable security definer set search_path = '' as $$
  select t.subject, (count(*) filter (where q.status = 'ok'))::int, count(s.question_id)::int, (count(*) filter (where s.verdict = 'key'))::int,
         (count(*) filter (where s.verdict = 'bad'))::int, (count(*) filter (where s.profile_id = (select auth.uid())))::int
    from public.qb_topics t join public.qb_questions q on q.topic_id = t.id left join public.qb_spot s on s.question_id = q.id
   where t.subject in (select a.subject from public.qb_access() a)
   group by t.subject;
$$;

do $$ declare f text; begin
  foreach f in array array['qb_spot_next(text,int)', 'qb_spot_answer(bigint,int,text,text)', 'qb_spot_stats()'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
