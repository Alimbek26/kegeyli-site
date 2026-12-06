-- 24: the author can delete their own report while it is still a draft (never signed or sent).
-- Sent, returned and accepted reports are school documents and can never be deleted.
-- Safe to run twice.
create or replace function public.report_delete_draft(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
declare r public.staff_reports;
begin
  select * into r from public.staff_reports where id = p_id for update;
  if not found or r.author_id <> (select auth.uid()) then raise exception 'Not found'; end if;
  if r.status <> 'draft' or r.author_signed_at is not null or r.report_no is not null then
    raise exception 'Only an unsent draft can be deleted';
  end if;
  delete from public.staff_reports where id = p_id;
end $$;
revoke all on function public.report_delete_draft(bigint) from public, anon;
grant execute on function public.report_delete_draft(bigint) to authenticated;
