-- 158: DTM question bank — list of topics, "Mavzular" (20 Dec 2026). Needs 110. Safe to run twice. Replaces nothing.
--
-- qb_topics are the PLACES of a DTM part (1–10 compulsory, 1–30 block): every question sits on one place, and the
-- test builder picks one question per place. This file adds a second, finer layer: the school curriculum as a tree
-- (subject → section → sub-section → topic). Step 1 = the tree and a read-only view on bank.html#topics.
-- Later steps (each asked for first): place ↔ topic links, a topic on every question (local AI proposes, a teacher
-- confirms), editing the tree in the page.
--   * the tree has no grants: pages read it only through qb_mz_list, limited by qb_can like the rest of the bank;
--   * rows are loaded from the SQL Editor (never from a page in step 1); the names are NOT kept in git;
--   * lang '' = one tree for every language of the subject; a language tree (kaa/uz/ru) can be added later.

create table if not exists public.qb_curriculum (
  id bigint generated always as identity primary key,
  subject text not null check (subject in ('ma','fiz','kim','bio','en','tar','geo','ona','uzb','rus','huq')),
  lang text not null default '' check (lang in ('', 'kaa', 'uz', 'ru', 'en')),
  parent_id bigint references public.qb_curriculum(id) on delete cascade,
  pos int not null default 0,
  name text not null check (char_length(name) between 1 and 200),
  source text not null default '' check (char_length(source) <= 60),
  created_at timestamptz not null default now()
);
create index if not exists qb_curriculum_tree on public.qb_curriculum (subject, lang, parent_id, pos);
do $$ begin
  alter table public.qb_curriculum add constraint qb_curriculum_one unique nulls not distinct (subject, lang, parent_id, name);
exception when duplicate_object or duplicate_table then null; end $$;
comment on table public.qb_curriculum is 'Curriculum topics as a tree (finer than the places in qb_topics). Read only through qb_mz_list.';

alter table public.qb_curriculum enable row level security;
revoke all on public.qb_curriculum from anon, authenticated;

-- ===== reading: the whole tree of one subject =====
-- depth 1 = section; leaf = no children. Ordered so that a page can draw it from top to bottom.
create or replace function public.qb_mz_list(p_subject text)
returns table (id bigint, parent_id bigint, depth int, pos int, name text, lang text, leaf boolean, path text)
language sql stable security definer set search_path = '' as $$
  with recursive t as (
    select c.id, c.parent_id, 1 as depth, c.pos, c.name, c.lang, array[lpad(c.pos::text, 4, '0') || lpad(c.id::text, 10, '0')] as k
      from public.qb_curriculum c
     where c.subject = p_subject and c.parent_id is null and public.qb_can(p_subject, null)
    union all
    select c.id, c.parent_id, t.depth + 1, c.pos, c.name, c.lang, t.k || (lpad(c.pos::text, 4, '0') || lpad(c.id::text, 10, '0'))
      from public.qb_curriculum c join t on c.parent_id = t.id
     where t.depth < 6
  )
  select t.id, t.parent_id, t.depth, t.pos, t.name, t.lang,
         not exists (select 1 from public.qb_curriculum x where x.parent_id = t.id), array_to_string(t.k, '/')
    from t order by t.k;
$$;

-- ===== numbers for the subject chips =====
create or replace function public.qb_mz_counts()
returns table (subject text, sections int, topics int)
language sql stable security definer set search_path = '' as $$
  -- sections = rows that hold other rows (any depth), topics = rows that hold none
  select c.subject, count(*) filter (where k.has)::int, count(*) filter (where not k.has)::int
    from public.qb_curriculum c
    cross join lateral (select exists (select 1 from public.qb_curriculum x where x.parent_id = c.id) as has) k
   where public.qb_can(c.subject, null) group by c.subject;
$$;

revoke all on function public.qb_mz_list(text) from public, anon;
revoke all on function public.qb_mz_counts() from public, anon;
grant execute on function public.qb_mz_list(text) to authenticated;
grant execute on function public.qb_mz_counts() to authenticated;
