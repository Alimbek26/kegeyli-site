-- 21 · Assignment planner: who can give tasks to whom (6 Dec 2026). Builds on sql/20.
--   director (and portal admins) → anyone on the staff, deputies included
--   deputy                       → teachers and other staff, but NOT the director or another deputy
--   everyone else                → cannot give tasks
-- Managers (director + deputies + admins) see all tasks (sql/20, unchanged).
-- A deputy can pass a task the director gave them on to staff: the new task points to the deputy's
-- assignment (parent_assignment_id); the deputy accepts those reports and can put their files into
-- the combined report for the director. Safe to run twice.

alter table public.teachers add column if not exists task_level text check (task_level in ('director', 'deputy'));
update public.teachers set task_level = 'director' where slug = 'feruza-nizamatdinova' and task_level is distinct from 'director';
update public.teachers set task_level = 'deputy'
 where slug in ('nurnazar-uteniyazov', 'islam-pirniyazov', 'azat-utepbergenov') and task_level is distinct from 'deputy';

-- can_assign_tasks (used by the "files" Edge Function) always follows task_level
create or replace function public.teachers_task_level_sync()
returns trigger language plpgsql set search_path = '' as $$
begin new.can_assign_tasks := new.task_level is not null; return new; end $$;
drop trigger if exists teachers_task_level_sync on public.teachers;
create trigger teachers_task_level_sync before insert or update of task_level, can_assign_tasks on public.teachers
  for each row execute function public.teachers_task_level_sync();
update public.teachers set can_assign_tasks = (task_level is not null) where can_assign_tasks is distinct from (task_level is not null);

-- My level: 'director' (director or portal admin), 'deputy', or null
create or replace function public.task_level()
returns text language sql stable security definer set search_path = '' as $$
  select case
    when exists (select 1 from public.profiles where id = (select auth.uid()) and role = 'admin') then 'director'
    else (select t.task_level from public.teachers t join public.profiles p on p.id = t.profile_id
           where t.profile_id = (select auth.uid()) and p.role in ('teacher', 'admin'))
  end;
$$;

create or replace function public.can_assign_tasks()
returns boolean language sql stable security definer set search_path = '' as $$
  select public.task_level() is not null;
$$;

-- May I give a task to this person?
create or replace function public.task_can_receive(p_user uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select p_user is distinct from (select auth.uid())
     and exists (select 1 from public.profiles where id = p_user and role in ('teacher', 'admin'))
     and case public.task_level()
           when 'director' then true
           when 'deputy' then not exists (select 1 from public.teachers where profile_id = p_user and task_level is not null)
           else false
         end;
$$;

-- People I can choose (the list already follows the rules above)
create or replace function public.task_people()
returns table (id uuid, full_name text, job_title text, subject text, kind text, avatar_path text)
language sql stable security definer set search_path = '' as $$
  select p.id, coalesce(t.full_name, p.full_name), t.position, t.subject, coalesce(t.kind, 'teacher'), p.avatar_path
    from public.profiles p left join public.teachers t on t.profile_id = p.id
   where public.task_can_receive(p.id)
   order by coalesce(t.kind, 'teacher') desc, coalesce(t.full_name, p.full_name);
$$;

-- ---------- pass a task on ----------
alter table public.staff_tasks add column if not exists parent_assignment_id bigint
  references public.staff_task_assignees(id) on delete set null;
create index if not exists staff_tasks_parent on public.staff_tasks (parent_assignment_id);

drop function if exists public.task_create(text, text, text, text, timestamptz, boolean, jsonb, uuid[]);
create or replace function public.task_create(p_title text, p_description text, p_category text, p_priority text,
  p_due timestamptz, p_requires_file boolean, p_files jsonb, p_assignees uuid[], p_parent bigint default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare tid bigint; u uuid; n int := 0; pa public.staff_task_assignees; skipped int := 0;
begin
  if not public.can_assign_tasks() then raise exception 'Only the director and deputies can give tasks'; end if;
  if coalesce(array_length(p_assignees, 1), 0) = 0 then raise exception 'Choose at least one person'; end if;
  if p_parent is not null then
    select * into pa from public.staff_task_assignees where id = p_parent for update;
    if not found or pa.assignee <> (select auth.uid()) or pa.status not in ('assigned', 'accepted', 'returned') then
      raise exception 'You can pass on only a task that was given to you and is not finished';
    end if;
    if (select status from public.staff_tasks where id = pa.task_id) <> 'open' then raise exception 'This task is closed'; end if;
    if pa.status = 'assigned' then   -- passing a task on means accepting it
      update public.staff_task_assignees set status = 'accepted', accepted_at = now() where id = p_parent;
      perform public.task_log(pa.task_id, p_parent, 'accepted', null);
    end if;
  end if;
  insert into public.staff_tasks (title, description, category, priority, due_at, requires_file, files, year_id, parent_assignment_id)
  values (trim(p_title), nullif(trim(coalesce(p_description, '')), ''), coalesce(p_category, 'report'),
          coalesce(p_priority, 'normal'), p_due, coalesce(p_requires_file, true), public.task_clean_files(p_files),
          (select id from public.academic_years where is_current limit 1), p_parent)
  returning id into tid;
  perform public.task_log(tid, null, 'created', null);
  foreach u in array (select array_agg(distinct x) from unnest(p_assignees) x) loop
    if public.task_can_receive(u) then
      insert into public.staff_task_assignees (task_id, assignee) values (tid, u);
      perform public.task_notify(u, 'task_new', trim(p_title), p_description, 'tasks.html#t' || tid);
      n := n + 1;
    else
      skipped := skipped + 1;
    end if;
  end loop;
  if n = 0 then raise exception 'You cannot give this task to the people chosen'; end if;
  if p_parent is not null then
    perform public.task_log(pa.task_id, p_parent, 'delegated', n::text);
  end if;
  return tid;
end $$;

create or replace function public.task_add_people(p_task bigint, p_people uuid[])
returns int language plpgsql security definer set search_path = '' as $$
declare t public.staff_tasks; u uuid; n int := 0;
begin
  t := public.task_require_manager(p_task);
  if t.status <> 'open' then raise exception 'This task is closed'; end if;
  foreach u in array coalesce(p_people, '{}') loop
    if public.task_can_receive(u) then
      insert into public.staff_task_assignees (task_id, assignee) values (p_task, u)
        on conflict (task_id, assignee) do update set status = 'assigned', decline_reason = null
        where public.staff_task_assignees.status in ('removed', 'declined');
      if found then
        perform public.task_notify(u, 'task_new', t.title, t.description, 'tasks.html#t' || p_task);
        perform public.task_log(p_task, (select id from public.staff_task_assignees where task_id = p_task and assignee = u), 'added', null);
        n := n + 1;
      end if;
    end if;
  end loop;
  return n;
end $$;

-- The deputy's combined report may include the files of accepted reports from the tasks they passed on
create or replace function public.task_submit(p_assignment bigint, p_text text, p_files jsonb)
returns void language plpgsql security definer set search_path = '' as $$
declare a public.staff_task_assignees; t public.staff_tasks; f jsonb := public.task_clean_files(p_files);
begin
  a := public.task_my_assignment(p_assignment);
  if a.status not in ('assigned', 'accepted', 'returned') then raise exception 'This report was already sent'; end if;
  select * into t from public.staff_tasks where id = a.task_id;
  if t.requires_file and jsonb_array_length(f) = 0 then raise exception 'Attach the report file'; end if;
  if jsonb_array_length(f) = 0 and coalesce(trim(p_text), '') = '' then raise exception 'Write a short report or attach a file'; end if;
  if exists (
    select 1 from jsonb_array_elements(f) x
     left join public.files fl on fl.id = substr(x ->> 'path', 4)::uuid
     where fl.id is null
        or (fl.owner_id <> (select auth.uid()) and not exists (
              select 1 from public.staff_task_assignees ca join public.staff_tasks ct on ct.id = ca.task_id
               where ct.parent_assignment_id = p_assignment and ca.status = 'approved'
                 and ca.report_files @> jsonb_build_array(jsonb_build_object('path', x ->> 'path'))))
  ) then raise exception 'Unknown file'; end if;
  update public.staff_task_assignees set status = 'submitted', report_text = nullif(trim(coalesce(p_text, '')), ''),
    report_files = f, submitted_at = now(), accepted_at = coalesce(accepted_at, now()) where id = p_assignment;
  perform public.task_log(a.task_id, p_assignment, case when a.status = 'returned' then 'resubmitted' else 'submitted' end, null);
  perform public.task_notify(t.created_by, 'report_submitted', t.title, null, 'tasks.html#t' || t.id);
end $$;

revoke all on function public.task_level(), public.task_can_receive(uuid),
  public.task_create(text, text, text, text, timestamptz, boolean, jsonb, uuid[], bigint) from public, anon;
grant execute on function public.task_level(), public.task_can_receive(uuid),
  public.task_create(text, text, text, text, timestamptz, boolean, jsonb, uuid[], bigint) to authenticated;
