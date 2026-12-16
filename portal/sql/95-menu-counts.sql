-- 95: numbers in the portal menu ("what is waiting for me"). Run after 22, 29, 76, 79, 82 and 93. Safe to run twice.
-- One function that only COUNTS: it changes nothing and returns no names. Each number follows the rule of the page it belongs to:
--   absence   requests not answered yet (admin and director: all classes; class teacher: the own class)
--   portfolio entries waiting for this person (same rule as portfolio_queue)
--   certs     drafts whose author asked for confirmation (admin and director)
--   tests     questions not checked yet (admins and named reviewers)
--   reports   reports sent to this person (an admin: every sent report except the own ones)
--   accounts  new accounts waiting for approval (admins)
-- Students, waiting accounts and visitors get nothing.
create or replace function public.menu_counts() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); adm boolean; desk boolean; mine text[]; res jsonb;
begin
  if me is null or not coalesce(public.is_staff(), false) then return '{}'::jsonb; end if;
  adm := coalesce(public.is_admin(), false); desk := coalesce(public.cert_desk_admin(), false); mine := public.abs_my_classes();
  select jsonb_build_object(
    'absence', (select count(*) from public.abs_requests a where a.status = 'New' and (public.abs_admin() or a.class = any (mine))),
    'portfolio', (select count(*) from public.portfolio_items i where i.status = 'waiting'
                   and (i.confirmer_id = me or public.portfolio_staff(i.student_id))),
    'certs', case when desk then (select count(*) from public.issued_certs c
                   where c.status = 'Draft' and c.deleted_at is null and c.stamp_req_at is not null) else 0 end,
    'tests', (select count(*) from public.tp_questions q where q.status = 'draft'
                   and (adm or exists (select 1 from public.tp_reviewers r where r.profile_id = me and r.subject = q.subject))),
    'reports', (select count(*) from public.staff_reports r where r.status = 'submitted'
                   and r.author_id is distinct from me and (r.reviewer_id = me or adm)),
    'accounts', case when adm then (select count(*) from public.profiles p where p.role = 'pending') else 0 end) into res;
  return res;
end $$;
revoke all on function public.menu_counts() from public, anon;
grant execute on function public.menu_counts() to authenticated;
