-- 122: the "results are ready" notice of a paper test is sent only the first time the results are published. Safe to run twice.
-- Needs 119. Replaces qx_set of 119: re-run 122 after 119.
-- Before: hide + publish again sent every student the notice a second time (published_at went back to null, and that was the only mark).
-- Now qx_exams.told_at remembers the first notice. A sheet scanned after it gets no notice: the student sees the result on the page.

alter table public.qx_exams add column if not exists told_at timestamptz;          -- when the students were told (first publish)
update public.qx_exams set told_at = published_at where told_at is null and published_at is not null;

create or replace function public.qx_set(p_exam bigint, p_published boolean default null, p_archived boolean default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare e public.qx_exams; told int := 0;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  select * into e from public.qx_exams where id = p_exam for update;
  if e.id is null then raise exception 'no such test'; end if;
  if p_archived is not null then update public.qx_exams set archived = p_archived where id = p_exam; end if;
  if p_published is not null then
    update public.qx_exams set published_at = case when p_published then coalesce(published_at, now()) end where id = p_exam;
    if p_published and e.told_at is null then
      insert into public.notifications (user_id, kind, title, body, link)
        select st.profile_id, 'qx_result', e.title, 'DTM sınaq nátiyjesi tayar · DTM sinov natijasi tayyor', 'student.html#paper'
          from public.qx_results r join public.qx_sheets s on s.code = r.code join public.students st on st.id = s.student_id
         where r.exam_id = p_exam and st.profile_id is not null;
      get diagnostics told = row_count;
      update public.qx_exams set told_at = now() where id = p_exam;
    end if;
  end if;
  return jsonb_build_object('told', told, 'again', p_published is true and e.told_at is not null);
end $$;
revoke all on function public.qx_set(bigint, boolean, boolean) from public, anon;
grant execute on function public.qx_set(bigint, boolean, boolean) to authenticated;
