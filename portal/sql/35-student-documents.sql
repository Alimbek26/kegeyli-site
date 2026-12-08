-- =====================================================================
-- Kegeyli portal · 35: student documents (Dec 2026). Safe to run again.
--
-- A place for a student's papers: spravka, mandat, kvota, application papers, certificate scans,
-- shahodatnama (graduates imported from Notion "Pitkeriwshiler Kegeyli QM", and later any student).
-- The file itself lives privately in Cloudflare R2 (folder "student-docs": only admins upload and open it,
-- through short secure links; see portal/functions/files);
-- this table only says whose file it is and what kind.
-- Who: admins see, add and delete; the head teacher of the student's current class sees and adds.
-- ID / passport scans and ID numbers are NOT kept here (they stay in Notion).
-- =====================================================================

create table if not exists public.student_documents (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  kind text not null check (kind in ('spravka', 'mandat', 'kvota', 'application', 'shahodatnama', 'certificate', 'other')),
  title text check (char_length(title) <= 200),
  file_path text not null check (file_path ~ '^r2:[A-Za-z0-9_-]{8,80}$'),
  file_name text check (char_length(file_name) <= 200),
  size_kb int check (size_kb is null or size_kb between 0 and 204800),
  source text check (char_length(source) <= 200),     -- e.g. 'notion:<page id>': lets the import run twice safely
  created_by uuid default auth.uid() references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);
create index if not exists student_documents_student on public.student_documents (student_id);
create unique index if not exists student_documents_once on public.student_documents (student_id, kind, source) where source is not null;

alter table public.student_documents enable row level security;
revoke all on public.student_documents from anon;
grant select, insert, delete on public.student_documents to authenticated;

drop policy if exists "documents: readers" on public.student_documents;
create policy "documents: readers" on public.student_documents for select to authenticated
  using (public.is_admin() or public.is_head_of(public.student_class(student_id)));
drop policy if exists "documents: add" on public.student_documents;
create policy "documents: add" on public.student_documents for insert to authenticated
  with check ((public.is_admin() or public.is_head_of(public.student_class(student_id))) and created_by = (select auth.uid()));
drop policy if exists "documents: admins delete" on public.student_documents;
create policy "documents: admins delete" on public.student_documents for delete to authenticated using (public.is_admin());

-- changes are written to the audit log like the other student tables
drop trigger if exists audit on public.student_documents;
create trigger audit after insert or update or delete on public.student_documents
  for each row execute function public.audit_row('id');
