-- 25: administrators can delete an accepted document (task report or signed report) from the archive.
-- Protection: admin role + the admin's own portal password, checked here in the database (not only in the browser),
-- and a reason. A short record stays forever, so the public QR check says "withdrawn on <date>" instead of "not found".
-- Safe to run twice.
create table if not exists public.deleted_documents (
  report_no text primary key,
  check_code text,
  title text,
  kind text not null check (kind in ('task', 'document')),
  staff_id uuid,
  deleted_by uuid not null references public.profiles(id),
  deleted_at timestamptz not null default now(),
  reason text not null check (char_length(trim(reason)) between 5 and 500)
);
alter table public.deleted_documents enable row level security;
drop policy if exists "deleted documents: admins" on public.deleted_documents;
create policy "deleted documents: admins" on public.deleted_documents for select to authenticated using (public.is_admin());
grant select on public.deleted_documents to authenticated;

create or replace function public.document_delete(p_no text, p_password text, p_reason text)
returns text language plpgsql security definer set search_path = '' as $$
declare no text := upper(trim(coalesce(p_no, ''))); a record; s record; ok boolean;
begin
  if not public.is_admin() then raise exception 'Only an administrator can delete documents'; end if;
  if char_length(trim(coalesce(p_reason, ''))) < 5 then raise exception 'Write the reason (at least 5 letters)'; end if;
  select coalesce(u.encrypted_password, '') <> '' and u.encrypted_password = extensions.crypt(coalesce(p_password, ''), u.encrypted_password)
    into ok from auth.users u where u.id = (select auth.uid());
  if not coalesce(ok, false) then raise exception 'Wrong password'; end if;

  select x.id, x.task_id, x.check_code, x.assignee, t.title into a
    from public.staff_task_assignees x join public.staff_tasks t on t.id = x.task_id
   where x.report_no = no and x.status = 'approved' for update of x;
  if a.id is not null then
    insert into public.deleted_documents (report_no, check_code, title, kind, staff_id, deleted_by, reason)
    values (no, a.check_code, a.title, 'task', a.assignee, (select auth.uid()), trim(p_reason));
    delete from public.staff_reports where assignment_id = a.id;
    delete from public.staff_task_assignees where id = a.id;
    -- the task itself goes too once nobody is left on it
    delete from public.staff_tasks t where t.id = a.task_id and not exists (select 1 from public.staff_task_assignees y where y.task_id = t.id);
    return no;
  end if;

  select r.id, r.check_code, r.title, r.author_id into s from public.staff_reports r where r.report_no = no and r.status = 'approved' for update;
  if s.id is null then raise exception 'Not found'; end if;
  insert into public.deleted_documents (report_no, check_code, title, kind, staff_id, deleted_by, reason)
  values (no, s.check_code, s.title, 'document', s.author_id, (select auth.uid()), trim(p_reason));
  delete from public.staff_reports where id = s.id;
  return no;
end $$;
revoke all on function public.document_delete(text, text, text) from public, anon;
grant execute on function public.document_delete(text, text, text) to authenticated;

-- Public QR check: a deleted document answers "withdrawn" (with the right code), never its content or the reason
create or replace function public.verify_withdrawn(p_no text, p_code text)
returns jsonb language sql stable security definer set search_path = '' as $$
  select case when d.report_no is null then jsonb_build_object('result', 'not_found')
              when upper(trim(coalesce(p_code, ''))) <> coalesce(d.check_code, '') then jsonb_build_object('result', 'bad_code')
              else jsonb_build_object('result', 'withdrawn', 'report_no', d.report_no, 'withdrawn_at', d.deleted_at) end
    from (select 1) one left join public.deleted_documents d on d.report_no = upper(trim(coalesce(p_no, '')));
$$;
grant execute on function public.verify_withdrawn(text, text) to anon, authenticated;
