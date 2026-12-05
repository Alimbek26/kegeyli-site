-- 19 · Certificates are added by staff only (Dec 2026)
-- * Students can no longer upload their own certificates (profile "My certificates").
-- * Class (head) teachers and admins add exam certificates to a student's record (student_exam_certificates),
--   with an optional PDF/photo stored in R2 (files table, purpose 'exam-certs').
-- * Head teachers can change/delete only the certificates added by hand (eduerp_id is null), for students of
--   their class. Rows copied from Eduerp stay admin-only.
-- Safe to run more than once.

-- 1. Exam certificates: link to an uploaded file
alter table public.student_exam_certificates add column if not exists file_id uuid references public.files(id) on delete set null;
alter table public.student_exam_certificates add column if not exists added_by uuid references public.profiles(id) on delete set null default auth.uid();
alter table public.student_exam_certificates add column if not exists added_at timestamptz default now();

-- Columns the browser may write. eduerp_id, eduerp_status, file_key, synced_at, verified stay server/admin-SQL only.
revoke insert, update, truncate, references, trigger on public.student_exam_certificates from authenticated, anon;
grant select, delete on public.student_exam_certificates to authenticated;
grant insert (student_id, subject, cert_type, scope, level, result, cert_number, issued_by, valid_from, valid_to, doc_date, note, file_id)
  on public.student_exam_certificates to authenticated;
grant update (subject, cert_type, scope, level, result, cert_number, issued_by, valid_from, valid_to, doc_date, note, file_id)
  on public.student_exam_certificates to authenticated;

drop policy if exists "head teacher adds certificates" on public.student_exam_certificates;
create policy "head teacher adds certificates" on public.student_exam_certificates for insert to authenticated
  with check (eduerp_id is null and public.is_head_of(public.student_class(student_id)));
drop policy if exists "head teacher edits certificates" on public.student_exam_certificates;
create policy "head teacher edits certificates" on public.student_exam_certificates for update to authenticated
  using (eduerp_id is null and public.is_head_of(public.student_class(student_id)))
  with check (eduerp_id is null and public.is_head_of(public.student_class(student_id)));
drop policy if exists "head teacher deletes certificates" on public.student_exam_certificates;
create policy "head teacher deletes certificates" on public.student_exam_certificates for delete to authenticated
  using (eduerp_id is null and public.is_head_of(public.student_class(student_id)));

-- The attached file must be an exam-certificate upload made by the same person (or any, for admins)
create or replace function public.check_exam_cert_file()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.file_id is not null and (tg_op = 'INSERT' or new.file_id is distinct from old.file_id) then
    if not exists (select 1 from public.files f where f.id = new.file_id and f.purpose = 'exam-certs'
                   and (f.owner_id = (select auth.uid()) or public.is_admin())) then
      raise exception 'invalid certificate file';
    end if;
  end if;
  return new;
end $$;
revoke execute on function public.check_exam_cert_file() from public, anon, authenticated;
drop trigger if exists exam_cert_file_check on public.student_exam_certificates;
create trigger exam_cert_file_check before insert or update on public.student_exam_certificates
  for each row execute function public.check_exam_cert_file();

-- 2. Personal certificates (profile page): staff only, students cannot upload
drop policy if exists "own certificates" on public.certificates;
create policy "own certificates" on public.certificates for all to authenticated
  using (owner_id = (select auth.uid()) and public.is_staff())
  with check (owner_id = (select auth.uid()) and public.is_staff());
