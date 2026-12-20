-- 162: DTM question bank — empty the topic-tagging queue (20 Dec 2026). Needs 160. Safe to run twice. Replaces nothing.
--
-- qb_tag_clear(): an admin removes every WAITING or TAKEN tag job (topics already chosen stay; done/failed rows stay).
-- A computer that still holds a job gets "not taken by this worker" for it and drops the answer.
-- Work can be put back any time with "Add work" (qb_tag_add): questions without a topic are queued again.

create or replace function public.qb_tag_clear()
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  delete from public.qb_tag_jobs where status in ('waiting', 'taken');
  get diagnostics n = row_count;
  return n;
end $$;

revoke all on function public.qb_tag_clear() from public, anon;
grant execute on function public.qb_tag_clear() to authenticated;
