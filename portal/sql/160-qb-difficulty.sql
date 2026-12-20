-- 160: DTM question bank — difficulty (20 Dec 2026). Needs 110 and 127. Safe to run twice. Replaces nothing.
--
-- Every question gets a level: 1 easy, 2 medium, 3 hard (qb_questions.difficulty) and where it came from (diff_by):
--   rule    = a first guess from the look of the question (qb_diff_score below), until students have answered it;
--   claude  = rated by Claude when it wrote or checked the question;
--   data    = worked out from real answers on scanned sheets (step 2, later);
--   teacher = set by a person (later, from the bank page).
-- A rule guess is only a starting point: inside each subject the 30 % lowest scores are easy, the 20 % highest hard
-- (the mix the test builder will aim for), the rest medium. qb_diff_refresh() works this out again; it never
-- touches levels set by claude / data / teacher. Pages read nothing new yet.

alter table public.qb_questions add column if not exists difficulty smallint;
alter table public.qb_questions add column if not exists diff_by text;
alter table public.qb_questions add column if not exists diff_score int;
do $$ begin
  alter table public.qb_questions add constraint qb_questions_difficulty_ok check (difficulty is null or difficulty between 1 and 3);
exception when duplicate_object then null; end $$;
do $$ begin
  alter table public.qb_questions add constraint qb_questions_diff_by_ok check (diff_by is null or diff_by in ('rule', 'claude', 'data', 'teacher'));
exception when duplicate_object then null; end $$;
comment on column public.qb_questions.difficulty is '1 easy, 2 medium, 3 hard (null = not rated). Source in diff_by.';

-- ===== the look of a question → a score (higher = harder) =====
create or replace function public.qb_diff_score(p_prompt text, p_options jsonb, p_passage bigint, p_image text)
returns int language sql immutable set search_path = '' as $$
  select
      -- statements to judge one by one ("1) … 2) … 3) …", "I. … II. …")
      case when n_list >= 4 then 3 when n_list >= 2 then 2 when n_list = 1 then 1 else 0 end
      -- matching ("a-1, b-3")
    + case when exists (select 1 from jsonb_array_elements_text(p_options) o where o ~* '[a-e]\s*[-–]\s*[0-9]') then 2 else 0 end
      -- long reading
    + case when char_length(p_prompt) > 500 then 2 when char_length(p_prompt) > 220 then 1 else 0 end
      -- "which one is NOT …"
    + case when p_prompt ~* '(nadurıs|nadurys|noto.?g.?ri|xato|неверн|неправильн|кроме|bundan tashqari|tısqarı|\mNOT\M|EXCEPT|incorrect)' then 1 else 0 end
      -- long options to compare
    + case when (select avg(char_length(o)) from jsonb_array_elements_text(p_options) o) > 60 then 1 else 0 end
      -- several given numbers or formulas (counting)
    + case when (select count(*) from regexp_matches(p_prompt, '[0-9]+([.,][0-9]+)?|\\frac|\\sqrt|[√π∫∑]', 'g')) >= 5 then 2
           when (select count(*) from regexp_matches(p_prompt, '[0-9]+([.,][0-9]+)?|\\frac|\\sqrt|[√π∫∑]', 'g')) >= 3 then 1 else 0 end
      -- a text or a picture to read first
    + case when p_passage is not null or p_image is not null then 1 else 0 end
  from (select (select count(*) from regexp_matches(p_prompt, '(^|\n)\s*([0-9]+[).]|[IVX]+[.)])\s', 'g'))::int n_list) x
$$;

-- ===== rule levels for a whole subject (or every subject) =====
create or replace function public.qb_diff_refresh(p_subject text default null)
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  update public.qb_questions q set diff_score = public.qb_diff_score(q.prompt, q.options, q.passage_id, q.image)
   from public.qb_topics t where t.id = q.topic_id and (p_subject is null or t.subject = p_subject)
     and q.diff_score is distinct from public.qb_diff_score(q.prompt, q.options, q.passage_id, q.image);
  with r as (
    select q.id, percent_rank() over (partition by t.subject order by q.diff_score, char_length(q.prompt), q.id) pr
      from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
     where (p_subject is null or t.subject = p_subject) and q.status <> 'out' and coalesce(q.diff_by, 'rule') = 'rule')
  update public.qb_questions q set difficulty = case when r.pr < 0.30 then 1 when r.pr >= 0.80 then 3 else 2 end, diff_by = 'rule'
    from r where q.id = r.id and (q.difficulty is distinct from case when r.pr < 0.30 then 1 when r.pr >= 0.80 then 3 else 2 end or q.diff_by is null);
  get diagnostics n = row_count;
  return n;
end $$;
revoke all on function public.qb_diff_refresh(text) from public, anon, authenticated;

-- new questions get a rough level at once (fixed cut-offs); the weekly refresh puts them in line with their subject
create or replace function public.qb_diff_new() returns trigger language plpgsql set search_path = '' as $$
begin
  if new.difficulty is null then
    new.diff_score := public.qb_diff_score(new.prompt, new.options, new.passage_id, new.image);
    new.difficulty := case when new.diff_score <= 1 then 1 when new.diff_score >= 5 then 3 else 2 end;
    new.diff_by := 'rule';
  end if;
  return new;
end $$;
drop trigger if exists qb_diff_new on public.qb_questions;
create trigger qb_diff_new before insert on public.qb_questions for each row execute function public.qb_diff_new();

select public.qb_diff_refresh();

do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'qb-diff-refresh';
    perform cron.schedule('qb-diff-refresh', '40 22 * * 6', 'select public.qb_diff_refresh()');   -- Sun 03:40 Tashkent
  end if;
end $$;
