-- 23 · Assignment planner: an admin may give a task to themselves (to try the whole flow on their own).
-- Everyone else still cannot. Safe to run twice.
create or replace function public.task_can_receive(p_user uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select (p_user is distinct from (select auth.uid()) or public.is_admin())
     and exists (select 1 from public.profiles where id = p_user and role in ('teacher', 'admin'))
     and case public.task_level()
           when 'director' then true
           when 'deputy' then not exists (select 1 from public.teachers where profile_id = p_user and task_level is not null)
           else false
         end;
$$;
