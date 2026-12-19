-- 137: broken-question finder (Dec 2026). Needs 110 (qb_questions, qb_topics, qb_can) and 128 (qb_ai_checks). Safe to run twice.
-- Plain rules, no AI: every question is checked when it is saved (trigger qb_text_check) and once when this file runs.
-- What is found lives in qb_text_flags (no grants; qb_questions is not changed). Codes (labels qb_at_c_<code> in bank-i18n.js):
--   page_no    a page or line number from the source stuck in the text ("… the Minister 114. but he …")
--   dup_opt    two options with the same text
--   empty_opt  an empty option
--   key        the key points to an option that does not exist
--   dollar     an odd number of "$" around formula signs (\, ^, _, {): the formula drawing (QM in bank-math.js) breaks; money stays fine
--   sup        a superscript in a place where a fraction was lost ("1¹/x₁", "2a/¹²")
--   chars      characters from a broken copy (�, Ã©, â€™, &amp;, <br>, control characters)
--   short      almost no question text
-- A teacher can say "the text is fine" (qb_text_ok): the flag stays hidden until the text, options or key change again.
-- Pages read only qb_text_list() / qb_text_counts(), limited by qb_can() like the rest of the bank.

create table if not exists public.qb_text_flags (
  question_id bigint primary key references public.qb_questions(id) on delete cascade,
  codes text[] not null,
  found_at timestamptz not null default now(),
  ok_by uuid,
  ok_at timestamptz
);
alter table public.qb_text_flags enable row level security;
revoke all on public.qb_text_flags from anon, authenticated;

-- repairs made by hand or by a helper (owner's request, 19 Dec 2026): the text before and after, so every repair can be undone
create table if not exists public.qb_text_fixes (
  id bigint generated always as identity primary key,
  question_id bigint not null references public.qb_questions(id) on delete cascade,
  old_prompt text, old_options jsonb, new_prompt text, new_options jsonb,
  why text, fixed_at timestamptz not null default now()
);
alter table public.qb_text_fixes enable row level security;
revoke all on public.qb_text_fixes from anon, authenticated;

-- the rules (one place); returns the codes found, empty when the text looks fine
create or replace function public.qb_text_problems(p_prompt text, p_options jsonb, p_answer int)
returns text[] language plpgsql immutable set search_path = public as $$
declare
  o text[] := coalesce((select array_agg(x) from jsonb_array_elements_text(case when jsonb_typeof(p_options) = 'array' then p_options else '[]'::jsonb end) x), '{}');
  t text := coalesce(p_prompt, '') || ' ¦ ' || array_to_string(o, ' ¦ ');
  r text[] := '{}';
begin
  if t ~ '\s[0-9]{3,5}\.\s+[a-z]' then r := array_append(r, 'page_no'); end if;
  if (select count(distinct regexp_replace(btrim(x), '\s+', ' ', 'g')) from unnest(o) x where btrim(x) <> '') < (select count(*) from unnest(o) x where btrim(x) <> '') then r := array_append(r, 'dup_opt'); end if;
  if exists (select 1 from unnest(o) x where btrim(x) = '') then r := array_append(r, 'empty_opt'); end if;
  if p_answer is null or p_answer < 0 or p_answer >= cardinality(o) then r := array_append(r, 'key'); end if;
  -- a lone "$" next to a number is money ("$55", "10$"); QM draws a formula only between two signs, so only a formula-looking one counts
  if (length(t) - length(replace(t, '$', ''))) % 2 = 1 and t ~ '\$[^$\s]*[\\^_{]' then r := array_append(r, 'dollar'); end if;
  if t ~ '/[⁰¹²³⁴⁵⁶⁷⁸⁹]' or t ~ '(^|[^0-9,.])1[¹²³]/' then r := array_append(r, 'sup'); end if;
  if t ~ '[�]|Ã[\u0080-\u00bf]|â€|&(amp|lt|gt|quot|nbsp|#[0-9]+);|<(br|p|span|div|sup|sub)[ />]|[\u0001-\u0008\u000b\u000c\u000e-\u001f]' then r := array_append(r, 'chars'); end if;
  if length(btrim(coalesce(p_prompt, ''))) < 8 then r := array_append(r, 'short'); end if;
  return r;
end $$;
revoke all on function public.qb_text_problems(text, jsonb, int) from public, anon, authenticated;

-- keeps qb_text_flags up to date; a change of the text puts a "fine" decision back
create or replace function public.qb_text_check() returns trigger
language plpgsql security definer set search_path = public as $$
declare c text[] := public.qb_text_problems(new.prompt, new.options, new.answer);
begin
  if cardinality(c) = 0 then
    delete from public.qb_text_flags where question_id = new.id;
  else
    insert into public.qb_text_flags (question_id, codes) values (new.id, c)
    on conflict (question_id) do update set codes = excluded.codes, found_at = now(), ok_by = null, ok_at = null
     where public.qb_text_flags.codes is distinct from excluded.codes
        or (tg_op = 'UPDATE' and (new.prompt, new.options, new.answer) is distinct from (old.prompt, old.options, old.answer));
  end if;
  return new;
end $$;
revoke all on function public.qb_text_check() from public, anon, authenticated;
drop trigger if exists qb_text_check on public.qb_questions;
create trigger qb_text_check after insert or update of prompt, options, answer on public.qb_questions
  for each row execute function public.qb_text_check();

-- the whole bank once (and again on every run of this file: rules may have changed)
delete from public.qb_text_flags f using public.qb_questions q
 where q.id = f.question_id and cardinality(public.qb_text_problems(q.prompt, q.options, q.answer)) = 0;
insert into public.qb_text_flags (question_id, codes)
select q.id, p from public.qb_questions q, lateral (select public.qb_text_problems(q.prompt, q.options, q.answer) p) x where cardinality(x.p) > 0
on conflict (question_id) do update set codes = excluded.codes,
  found_at = case when public.qb_text_flags.codes is distinct from excluded.codes then now() else public.qb_text_flags.found_at end,
  ok_by = case when public.qb_text_flags.codes is distinct from excluded.codes then null else public.qb_text_flags.ok_by end,
  ok_at = case when public.qb_text_flags.codes is distinct from excluded.codes then null else public.qb_text_flags.ok_at end;

-- numbers per subject (only subjects the person may edit); open = not rejected and not marked fine
create or replace function public.qb_text_counts()
returns jsonb language plpgsql security definer set search_path = public stable as $$
begin
  if not (public.is_admin() or public.is_staff()) then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_object_agg(subject, n) from (
    select t.subject, count(*) n from public.qb_text_flags f join public.qb_questions q on q.id = f.question_id join public.qb_topics t on t.id = q.topic_id
     where f.ok_at is null and q.status <> 'out' and public.qb_can(t.subject, q.lang) group by t.subject) s), '{}'::jsonb);
end $$;

-- the list; p_kind open | fine. ai_none = a computer model found no answer (the likely reason), ai_differ = it picked another option
create or replace function public.qb_text_list(p_kind text default 'open', p_subject text default null, p_limit int default 30, p_offset int default 0)
returns jsonb language plpgsql security definer set search_path = public stable as $$
begin
  if not (public.is_admin() or public.is_staff()) then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_agg(r) from (
    select q.id, q.lang, q.status, q.prompt, q.options, q.answer, q.image, q.note, t.subject, t.level, t.pos, t.name as topic,
           f.codes, f.found_at, f.ok_at,
           exists (select 1 from public.qb_ai_checks c where c.question_id = q.id and c.model_answer is null and c.model not like 'web:%') as ai_none,
           exists (select 1 from public.qb_ai_checks c where c.question_id = q.id and c.agrees = false and c.model not like 'web:%') as ai_differ
      from public.qb_text_flags f join public.qb_questions q on q.id = f.question_id join public.qb_topics t on t.id = q.topic_id
     where q.status <> 'out' and (p_subject is null or t.subject = p_subject) and public.qb_can(t.subject, q.lang)
       and case when p_kind = 'fine' then f.ok_at is not null else f.ok_at is null end
     order by (exists (select 1 from public.qb_ai_checks c where c.question_id = q.id and c.agrees is not true)) desc, t.subject, q.id
     limit least(greatest(p_limit, 1), 100) offset greatest(p_offset, 0)) r), '[]'::jsonb);
end $$;

-- "the text is fine" (or undo); fixing the text itself is done in the bank editor as usual
create or replace function public.qb_text_ok(p_id bigint, p_undo boolean default false)
returns boolean language plpgsql security definer set search_path = public as $$
declare s text; l text;
begin
  select t.subject, q.lang into s, l from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
   join public.qb_text_flags f on f.question_id = q.id where q.id = p_id;
  if s is null then raise exception 'not found'; end if;
  if not public.qb_can(s, l) then raise exception 'no rights for this subject'; end if;
  update public.qb_text_flags set ok_by = case when p_undo then null else (select auth.uid()) end,
         ok_at = case when p_undo then null else now() end where question_id = p_id;
  return not p_undo;
end $$;

revoke all on function public.qb_text_counts(), public.qb_text_list(text, text, int, int), public.qb_text_ok(bigint, boolean) from public, anon;
grant execute on function public.qb_text_counts(), public.qb_text_list(text, text, int, int), public.qb_text_ok(bigint, boolean) to authenticated;
