-- Local stand-ins for the hand-made tables that sql/205 needs, with the columns and the file check they have in Supabase.
drop table if exists public.student_exam_certificates cascade;
create table if not exists public.files (id uuid primary key default gen_random_uuid(), visibility text not null, key text not null, name text not null, mime text not null, size bigint,
  purpose text not null default 'general', status text not null default 'pending', owner_id uuid not null, created_at timestamptz not null default now());
create table public.student_exam_certificates (id bigint generated always as identity primary key, student_id uuid not null references public.students(id) on delete cascade, eduerp_id bigint unique,
  subject text, cert_type text, scope text, level text, result text, cert_number text, issued_by text, valid_from date, valid_to date, doc_date date, eduerp_status text, verified boolean, note text,
  synced_at timestamptz not null default now(), file_key text, file_id uuid references public.files(id) on delete set null, added_by uuid default auth.uid(), added_at timestamptz default now());
alter table public.student_exam_certificates enable row level security;
grant select, insert, update, delete on public.student_exam_certificates to authenticated;
create policy "admin manages certificates" on public.student_exam_certificates for all using (public.is_admin()) with check (public.is_admin());
create policy "staff or own student reads certificates" on public.student_exam_certificates for select using (public.is_staff() or public.is_own_student(student_id));
create or replace function public.check_exam_cert_file() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.file_id is not null and (tg_op = 'INSERT' or new.file_id is distinct from old.file_id) then
    if not exists (select 1 from public.files f where f.id = new.file_id and f.purpose = 'exam-certs' and (f.owner_id = (select auth.uid()) or public.is_admin())) then
      raise exception 'invalid certificate file'; end if;
  end if;
  return new;
end $$;
create trigger exam_cert_file_check before insert or update on public.student_exam_certificates for each row execute function public.check_exam_cert_file();
-- tables that menu_counts() counts and that this copy of the database does not have
create table if not exists public.portfolio_items (id bigint, student_id uuid, confirmer_id uuid, status text);
create or replace function public.portfolio_staff(sid uuid) returns boolean language sql stable as $$ select false $$;
create table if not exists public.issued_certs (id text, status text);
alter table public.issued_certs add column if not exists status text, add column if not exists deleted_at timestamptz, add column if not exists stamp_req_at timestamptz;
create table if not exists public.staff_reports (id bigint, author_id uuid, reviewer_id uuid, status text);
create table if not exists public.ik_requests (id bigint, status text);
create table if not exists public.rv_reviews (id bigint, status text);   -- sql/204, read by menu_counts()
