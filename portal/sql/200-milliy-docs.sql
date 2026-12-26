-- =====================================================================
-- Kegeyli portal · 200: Milliy dástúr, documents of a programme student (26 Dec 2026)
-- Run after 192. Safe to run again. Replaces nothing, changes no old table.
--
-- md_docs = the list of a student's papers: whose, what kind, which file. The file itself lives privately in Cloudflare R2 (folder "student-docs"
-- of the files function: only admins upload and open it, through a link that works for 10 minutes); nothing of it is in this database.
--   kind   id = passport, ID card or birth certificate (the owner's decision, 26 Dec 2026: these are kept too) | transcript | exam | award | photo | other
-- Only admins. Never give a student, teacher, parent or guest a way in, never add it to md_me(), a report, the large screen or a notice; never type a
-- document number into a title. A student with documents cannot be deleted before the documents are (else the files would stay behind in R2).
-- =====================================================================
create table if not exists public.md_docs (
  id bigint generated always as identity primary key,
  student_id bigint not null references public.md_students(id) on delete restrict,
  kind text not null check (kind in ('id', 'transcript', 'exam', 'award', 'photo', 'other')),
  title text not null check (char_length(trim(title)) between 1 and 200),
  on_date date,
  file_path text not null unique check (file_path ~ '^r2:[A-Za-z0-9_-]{8,80}$'),
  file_name text not null check (char_length(file_name) between 1 and 200),
  size_kb int check (size_kb between 0 and 204800),
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  constraint md_docs_once unique (student_id, file_name)      -- the same folder can be added twice: nothing is doubled
);
alter table public.md_docs enable row level security;
revoke all on public.md_docs from public, anon, authenticated;
grant select, insert, delete on public.md_docs to authenticated;
drop policy if exists "milliy dastur: admins" on public.md_docs;
create policy "milliy dastur: admins" on public.md_docs for all to authenticated using ((select public.is_admin())) with check ((select public.is_admin()) and created_by = (select auth.uid()));
