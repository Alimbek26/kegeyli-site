-- 20 · Assignment planner (6 Dec 2026): the director and deputies give tasks to staff, staff accept them,
-- upload a report and mark them done, the person who gave the task accepts the report.
-- Every accepted report gets a number (KQM-H-2026-0001) and a check code, printed as a QR code;
-- anyone can check it on portal/report.html (facts only: the file itself stays behind login).
-- Safe to run twice. Workflow changes go only through the functions below (no direct writes).

-- ---------- who may give tasks ----------
alter table public.teachers add column if not exists can_assign_tasks boolean not null default false;
-- Director and deputy directors (sql/15). Change later in SQL or Admin → Staff.
update public.teachers set can_assign_tasks = true
 where slug in ('feruza-nizamatdinova', 'nurnazar-uteniyazov', 'islam-pirniyazov', 'azat-utepbergenov')
   and not can_assign_tasks;

create or replace function public.can_assign_tasks()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profiles p where p.id = (select auth.uid()) and p.role = 'admin')
      or exists (select 1 from public.teachers t join public.profiles p on p.id = t.profile_id
                  where t.profile_id = (select auth.uid()) and t.can_assign_tasks and p.role in ('teacher', 'admin'));
$$;

-- ---------- tables ----------
-- R2 file register (already made by hand on 4 Dec 2026 for the "files" Edge Function; repeated here so a fresh
-- database has it too — nothing changes where it exists).
create table if not exists public.files (
  id uuid primary key default gen_random_uuid(),
  visibility text not null check (visibility in ('public', 'private')),
  key text not null unique,
  name text not null check (char_length(name) between 1 and 200),
  mime text not null,
  size bigint check (size >= 0),
  purpose text not null default 'general' check (purpose ~ '^[a-z0-9-]{2,30}$'),
  status text not null default 'pending' check (status in ('pending', 'ready')),
  owner_id uuid not null references public.profiles(id),
  created_at timestamptz not null default now()
);
alter table public.files enable row level security;

create table if not exists public.staff_tasks (
  id bigint generated always as identity primary key,
  title text not null check (char_length(trim(title)) between 3 and 200),
  description text check (char_length(description) <= 5000),
  category text not null default 'report'
    check (category in ('report', 'plan', 'event', 'document', 'inspection', 'lesson', 'other')),
  priority text not null default 'normal' check (priority in ('low', 'normal', 'high', 'urgent')),
  due_at timestamptz,
  requires_file boolean not null default true,
  files jsonb not null default '[]'::jsonb check (jsonb_typeof(files) = 'array'),
  year_id text,
  status text not null default 'open' check (status in ('open', 'closed', 'cancelled')),
  created_by uuid not null default auth.uid() references public.profiles(id),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.staff_task_assignees (
  id bigint generated always as identity primary key,
  task_id bigint not null references public.staff_tasks(id) on delete cascade,
  assignee uuid not null references public.profiles(id),
  status text not null default 'assigned'
    check (status in ('assigned', 'accepted', 'declined', 'submitted', 'returned', 'approved', 'removed')),
  accepted_at timestamptz,
  decline_reason text check (char_length(decline_reason) <= 1000),
  report_text text check (char_length(report_text) <= 5000),
  report_files jsonb not null default '[]'::jsonb check (jsonb_typeof(report_files) = 'array'),
  submitted_at timestamptz,
  review_note text check (char_length(review_note) <= 1000),
  reviewed_by uuid references public.profiles(id),
  reviewed_at timestamptz,
  report_no text unique,
  check_code text,
  updated_at timestamptz not null default now(),
  unique (task_id, assignee)
);
create index if not exists staff_task_assignees_assignee on public.staff_task_assignees (assignee, status);

-- Readable history of every step (who, what, when)
create table if not exists public.staff_task_events (
  id bigint generated always as identity primary key,
  task_id bigint not null references public.staff_tasks(id) on delete cascade,
  assignment_id bigint references public.staff_task_assignees(id) on delete cascade,
  actor uuid references public.profiles(id),
  kind text not null,
  note text,
  at timestamptz not null default now()
);
create index if not exists staff_task_events_task on public.staff_task_events (task_id, at);

-- Portal notifications (bell on the dashboard); Telegram sends them too when connected
create table if not exists public.notifications (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  kind text not null,
  title text not null,
  body text,
  link text,
  read_at timestamptz,
  tg_sent_at timestamptz,
  created_at timestamptz not null default now()
);
create index if not exists notifications_user on public.notifications (user_id, created_at desc);

-- Telegram chat of each portal member (written only by the "notify" Edge Function)
create table if not exists public.telegram_links (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  chat_id bigint not null unique,
  username text,
  linked_at timestamptz not null default now()
);
create table if not exists public.telegram_link_codes (
  code text primary key,
  profile_id uuid not null references public.profiles(id) on delete cascade,
  created_at timestamptz not null default now()
);

create sequence if not exists public.staff_report_seq;

-- ---------- row level security: read only; every change goes through the functions ----------
alter table public.staff_tasks enable row level security;
alter table public.staff_task_assignees enable row level security;
alter table public.staff_task_events enable row level security;
alter table public.notifications enable row level security;
alter table public.telegram_links enable row level security;
alter table public.telegram_link_codes enable row level security;

drop policy if exists "tasks: managers and assignees read" on public.staff_tasks;
create policy "tasks: managers and assignees read" on public.staff_tasks for select to authenticated
  using (public.can_assign_tasks() or exists (
    select 1 from public.staff_task_assignees a where a.task_id = staff_tasks.id and a.assignee = (select auth.uid()) and a.status <> 'removed'));

drop policy if exists "task assignees: managers and self read" on public.staff_task_assignees;
create policy "task assignees: managers and self read" on public.staff_task_assignees for select to authenticated
  using (public.can_assign_tasks() or (assignee = (select auth.uid()) and status <> 'removed'));

drop policy if exists "task events: managers and assignees read" on public.staff_task_events;
create policy "task events: managers and assignees read" on public.staff_task_events for select to authenticated
  using (public.can_assign_tasks() or exists (
    select 1 from public.staff_task_assignees a where a.id = staff_task_events.assignment_id and a.assignee = (select auth.uid()) and a.status <> 'removed'));

drop policy if exists "notifications: own" on public.notifications;
create policy "notifications: own" on public.notifications for select to authenticated
  using (user_id = (select auth.uid()));

drop policy if exists "telegram: own link" on public.telegram_links;
create policy "telegram: own link" on public.telegram_links for select to authenticated
  using (profile_id = (select auth.uid()) or public.is_admin());

revoke all on public.staff_tasks, public.staff_task_assignees, public.staff_task_events,
  public.notifications, public.telegram_links, public.telegram_link_codes from anon, authenticated;
grant select on public.staff_tasks, public.staff_task_assignees, public.staff_task_events,
  public.notifications, public.telegram_links to authenticated;
-- The "notify" Edge Function works with the server key (service_role). On this project that role gets no rights on
-- new tables by itself, so they are given here (found 15 Dec 2026: "permission denied for table notifications").
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'service_role') then
    execute 'grant select, update on public.notifications to service_role';
    execute 'grant select, insert, update, delete on public.telegram_links to service_role';
    execute 'grant select, delete on public.telegram_link_codes to service_role';
  end if;
end $$;

-- Audit log (sql/06) for the official records
drop trigger if exists staff_tasks_audit on public.staff_tasks;
create trigger staff_tasks_audit after insert or update or delete on public.staff_tasks
  for each row execute function public.audit_row();
drop trigger if exists staff_task_assignees_audit on public.staff_task_assignees;
create trigger staff_task_assignees_audit after insert or update or delete on public.staff_task_assignees
  for each row execute function public.audit_row();
drop trigger if exists staff_tasks_touch on public.staff_tasks;
create trigger staff_tasks_touch before update on public.staff_tasks
  for each row execute function public.touch_updated_at();
drop trigger if exists staff_task_assignees_touch on public.staff_task_assignees;
create trigger staff_task_assignees_touch before update on public.staff_task_assignees
  for each row execute function public.touch_updated_at();

-- ---------- helpers ----------
create or replace function public.task_notify(p_user uuid, p_kind text, p_title text, p_body text, p_link text)
returns void language sql security definer set search_path = '' as $$
  insert into public.notifications (user_id, kind, title, body, link)
  select p_user, p_kind, left(p_title, 200), left(p_body, 1000), p_link
   where p_user is not null and p_user is distinct from (select auth.uid());
$$;
revoke all on function public.task_notify(uuid, text, text, text, text) from public, anon, authenticated;

create or replace function public.task_log(p_task bigint, p_assignment bigint, p_kind text, p_note text)
returns void language sql security definer set search_path = '' as $$
  insert into public.staff_task_events (task_id, assignment_id, actor, kind, note)
  values (p_task, p_assignment, (select auth.uid()), p_kind, nullif(trim(coalesce(p_note, '')), ''));
$$;
revoke all on function public.task_log(bigint, bigint, text, text) from public, anon, authenticated;

-- Files are [{path:"r2:<id>", name, size, type, sha256}] from the "files" Edge Function
create or replace function public.task_clean_files(p jsonb)
returns jsonb language sql immutable set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_strip_nulls(jsonb_build_object(
      'path', f ->> 'path', 'name', left(f ->> 'name', 200), 'size', (f ->> 'size')::bigint,
      'type', left(f ->> 'type', 100), 'sha256', case when f ->> 'sha256' ~ '^[0-9a-f]{64}$' then f ->> 'sha256' end))), '[]'::jsonb)
    from jsonb_array_elements(case when jsonb_typeof(p) = 'array' then p else '[]'::jsonb end) f
   where f ->> 'path' ~ '^r2:[0-9a-f-]{36}$' and coalesce(f ->> 'name', '') <> '';
$$;

-- Staff who can receive tasks (approved teachers and admins), with their job title
create or replace function public.task_people()
returns table (id uuid, full_name text, job_title text, subject text, kind text, avatar_path text)
language sql stable security definer set search_path = '' as $$
  select p.id, coalesce(t.full_name, p.full_name), t.position, t.subject, coalesce(t.kind, 'teacher'), p.avatar_path
    from public.profiles p left join public.teachers t on t.profile_id = p.id
   where p.role in ('teacher', 'admin') and public.can_assign_tasks()
   order by coalesce(t.kind, 'teacher') desc, coalesce(t.full_name, p.full_name);
$$;

-- Names for the people shown on a task (managers see all staff names; staff see who gave their task)
create or replace function public.task_names(ids uuid[])
returns table (id uuid, full_name text, job_title text, avatar_path text)
language sql stable security definer set search_path = '' as $$
  select p.id, coalesce(t.full_name, p.full_name), t.position, p.avatar_path
    from public.profiles p left join public.teachers t on t.profile_id = p.id
   where p.id = any(ids) and public.is_staff();
$$;

create or replace function public.task_require_manager(p_task bigint)
returns public.staff_tasks language plpgsql stable security definer set search_path = '' as $$
declare t public.staff_tasks;
begin
  select * into t from public.staff_tasks where id = p_task;
  if not found then raise exception 'Task not found'; end if;
  if not (t.created_by = (select auth.uid()) or public.is_admin()) then
    raise exception 'Only the person who gave this task can change it';
  end if;
  return t;
end $$;
revoke all on function public.task_require_manager(bigint) from public, anon, authenticated;

-- ---------- manager actions ----------
create or replace function public.task_create(p_title text, p_description text, p_category text, p_priority text,
  p_due timestamptz, p_requires_file boolean, p_files jsonb, p_assignees uuid[])
returns bigint language plpgsql security definer set search_path = '' as $$
declare tid bigint; u uuid; n int := 0;
begin
  if not public.can_assign_tasks() then raise exception 'Only the director and deputies can give tasks'; end if;
  if coalesce(array_length(p_assignees, 1), 0) = 0 then raise exception 'Choose at least one person'; end if;
  insert into public.staff_tasks (title, description, category, priority, due_at, requires_file, files, year_id)
  values (trim(p_title), nullif(trim(coalesce(p_description, '')), ''), coalesce(p_category, 'report'),
          coalesce(p_priority, 'normal'), p_due, coalesce(p_requires_file, true), public.task_clean_files(p_files),
          (select id from public.academic_years where is_current limit 1))
  returning id into tid;
  perform public.task_log(tid, null, 'created', null);
  foreach u in array (select array_agg(distinct x) from unnest(p_assignees) x) loop
    if exists (select 1 from public.profiles where id = u and role in ('teacher', 'admin')) then
      insert into public.staff_task_assignees (task_id, assignee) values (tid, u);
      perform public.task_notify(u, 'task_new', trim(p_title), p_description, 'tasks.html#t' || tid);
      n := n + 1;
    end if;
  end loop;
  if n = 0 then raise exception 'Choose at least one staff member'; end if;
  return tid;
end $$;

create or replace function public.task_update(p_task bigint, p_title text, p_description text, p_category text,
  p_priority text, p_due timestamptz, p_requires_file boolean, p_files jsonb)
returns void language plpgsql security definer set search_path = '' as $$
declare t public.staff_tasks; a record;
begin
  t := public.task_require_manager(p_task);
  if t.status <> 'open' then raise exception 'This task is closed'; end if;
  update public.staff_tasks set title = trim(p_title), description = nullif(trim(coalesce(p_description, '')), ''),
    category = coalesce(p_category, category), priority = coalesce(p_priority, priority), due_at = p_due,
    requires_file = coalesce(p_requires_file, requires_file), files = public.task_clean_files(p_files)
   where id = p_task;
  perform public.task_log(p_task, null, 'edited', null);
  if t.due_at is distinct from p_due then
    for a in select assignee from public.staff_task_assignees where task_id = p_task and status in ('assigned', 'accepted', 'returned') loop
      perform public.task_notify(a.assignee, 'task_due', trim(p_title), null, 'tasks.html#t' || p_task);
    end loop;
  end if;
end $$;

create or replace function public.task_add_people(p_task bigint, p_people uuid[])
returns int language plpgsql security definer set search_path = '' as $$
declare t public.staff_tasks; u uuid; n int := 0;
begin
  t := public.task_require_manager(p_task);
  if t.status <> 'open' then raise exception 'This task is closed'; end if;
  foreach u in array coalesce(p_people, '{}') loop
    if exists (select 1 from public.profiles where id = u and role in ('teacher', 'admin')) then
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

create or replace function public.task_remove_person(p_assignment bigint)
returns void language plpgsql security definer set search_path = '' as $$
declare a public.staff_task_assignees;
begin
  select * into a from public.staff_task_assignees where id = p_assignment;
  if not found then raise exception 'Not found'; end if;
  perform public.task_require_manager(a.task_id);
  if a.status = 'approved' then raise exception 'An accepted report cannot be removed'; end if;
  update public.staff_task_assignees set status = 'removed' where id = p_assignment;
  perform public.task_log(a.task_id, p_assignment, 'removed', null);
end $$;

create or replace function public.task_set_status(p_task bigint, p_status text)
returns void language plpgsql security definer set search_path = '' as $$
declare t public.staff_tasks; a record;
begin
  t := public.task_require_manager(p_task);
  if p_status not in ('open', 'closed', 'cancelled') then raise exception 'Bad status'; end if;
  update public.staff_tasks set status = p_status where id = p_task;
  perform public.task_log(p_task, null, p_status, null);
  if p_status = 'cancelled' then
    for a in select assignee from public.staff_task_assignees where task_id = p_task and status not in ('removed', 'declined', 'approved') loop
      perform public.task_notify(a.assignee, 'task_cancelled', t.title, null, 'tasks.html#t' || p_task);
    end loop;
  end if;
end $$;

-- Accept (approve = true) or return for changes (approve = false) one person's report
create or replace function public.task_review(p_assignment bigint, p_approve boolean, p_note text)
returns text language plpgsql security definer set search_path = '' as $$
declare a public.staff_task_assignees; t public.staff_tasks; no text; code text;
  alphabet constant text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
begin
  select * into a from public.staff_task_assignees where id = p_assignment for update;
  if not found then raise exception 'Not found'; end if;
  t := public.task_require_manager(a.task_id);
  if a.status <> 'submitted' then raise exception 'There is no submitted report to review'; end if;
  if p_approve then
    no := 'KQM-H-' || extract(year from now())::int || '-' || lpad(nextval('public.staff_report_seq')::text, 4, '0');
    code := (select string_agg(substr(alphabet, 1 + (get_byte(b, i) % 32), 1), '')
               from (select decode(replace(gen_random_uuid()::text, '-', ''), 'hex') b) r, generate_series(0, 5) i);
    update public.staff_task_assignees set status = 'approved', review_note = nullif(trim(coalesce(p_note, '')), ''),
      reviewed_by = (select auth.uid()), reviewed_at = now(), report_no = coalesce(report_no, no), check_code = coalesce(check_code, code)
     where id = p_assignment returning report_no into no;
    perform public.task_log(a.task_id, p_assignment, 'approved', p_note);
    perform public.task_notify(a.assignee, 'report_approved', t.title, no, 'tasks.html#t' || a.task_id);
    -- Everyone done → the task closes itself
    if not exists (select 1 from public.staff_task_assignees where task_id = a.task_id and status not in ('approved', 'removed', 'declined')) then
      update public.staff_tasks set status = 'closed' where id = a.task_id and status = 'open';
    end if;
    return no;
  else
    if coalesce(trim(p_note), '') = '' then raise exception 'Write what needs to be changed'; end if;
    update public.staff_task_assignees set status = 'returned', review_note = trim(p_note),
      reviewed_by = (select auth.uid()), reviewed_at = now() where id = p_assignment;
    perform public.task_log(a.task_id, p_assignment, 'returned', p_note);
    perform public.task_notify(a.assignee, 'report_returned', t.title, p_note, 'tasks.html#t' || a.task_id);
    return null;
  end if;
end $$;

-- ---------- staff actions ----------
create or replace function public.task_my_assignment(p_assignment bigint)
returns public.staff_task_assignees language plpgsql security definer set search_path = '' as $$
declare a public.staff_task_assignees;
begin
  select * into a from public.staff_task_assignees where id = p_assignment for update;
  if not found or a.assignee <> (select auth.uid()) or a.status = 'removed' then raise exception 'Not found'; end if;
  if (select status from public.staff_tasks where id = a.task_id) <> 'open' then raise exception 'This task is closed'; end if;
  return a;
end $$;
revoke all on function public.task_my_assignment(bigint) from public, anon, authenticated;

create or replace function public.task_accept(p_assignment bigint)
returns void language plpgsql security definer set search_path = '' as $$
declare a public.staff_task_assignees; t public.staff_tasks;
begin
  a := public.task_my_assignment(p_assignment);
  if a.status not in ('assigned', 'declined') then raise exception 'Already accepted'; end if;
  update public.staff_task_assignees set status = 'accepted', accepted_at = now(), decline_reason = null where id = p_assignment;
  select * into t from public.staff_tasks where id = a.task_id;
  perform public.task_log(a.task_id, p_assignment, 'accepted', null);
  perform public.task_notify(t.created_by, 'task_accepted', t.title, null, 'tasks.html#t' || t.id);
end $$;

create or replace function public.task_decline(p_assignment bigint, p_reason text)
returns void language plpgsql security definer set search_path = '' as $$
declare a public.staff_task_assignees; t public.staff_tasks;
begin
  a := public.task_my_assignment(p_assignment);
  if a.status <> 'assigned' then raise exception 'Only a new task can be declined'; end if;
  if coalesce(trim(p_reason), '') = '' then raise exception 'Write the reason'; end if;
  update public.staff_task_assignees set status = 'declined', decline_reason = trim(p_reason) where id = p_assignment;
  select * into t from public.staff_tasks where id = a.task_id;
  perform public.task_log(a.task_id, p_assignment, 'declined', p_reason);
  perform public.task_notify(t.created_by, 'task_declined', t.title, p_reason, 'tasks.html#t' || t.id);
end $$;

-- Upload the report and confirm the task is done
create or replace function public.task_submit(p_assignment bigint, p_text text, p_files jsonb)
returns void language plpgsql security definer set search_path = '' as $$
declare a public.staff_task_assignees; t public.staff_tasks; f jsonb := public.task_clean_files(p_files);
begin
  a := public.task_my_assignment(p_assignment);
  if a.status not in ('assigned', 'accepted', 'returned') then raise exception 'This report was already sent'; end if;
  select * into t from public.staff_tasks where id = a.task_id;
  if t.requires_file and jsonb_array_length(f) = 0 then raise exception 'Attach the report file'; end if;
  if jsonb_array_length(f) = 0 and coalesce(trim(p_text), '') = '' then raise exception 'Write a short report or attach a file'; end if;
  -- the files must have been uploaded by this person
  if exists (select 1 from jsonb_array_elements(f) x left join public.files fl on fl.id = substr(x ->> 'path', 4)::uuid
              where fl.id is null or fl.owner_id <> (select auth.uid())) then raise exception 'Unknown file'; end if;
  update public.staff_task_assignees set status = 'submitted', report_text = nullif(trim(coalesce(p_text, '')), ''),
    report_files = f, submitted_at = now(), accepted_at = coalesce(accepted_at, now()) where id = p_assignment;
  perform public.task_log(a.task_id, p_assignment, case when a.status = 'returned' then 'resubmitted' else 'submitted' end, null);
  perform public.task_notify(t.created_by, 'report_submitted', t.title, null, 'tasks.html#t' || t.id);
end $$;

-- ---------- notifications ----------
create or replace function public.notifications_read(p_ids bigint[] default null)
returns void language sql security definer set search_path = '' as $$
  update public.notifications set read_at = now()
   where user_id = (select auth.uid()) and read_at is null and (p_ids is null or id = any(p_ids));
$$;

-- One-time code for linking Telegram (t.me/<bot>?start=<code>), valid 30 minutes
create or replace function public.telegram_link_code()
returns text language plpgsql security definer set search_path = '' as $$
declare c text;
begin
  if not public.is_member() then raise exception 'Not allowed'; end if;
  delete from public.telegram_link_codes where profile_id = (select auth.uid()) or created_at < now() - interval '30 minutes';
  c := replace(gen_random_uuid()::text, '-', '');
  insert into public.telegram_link_codes (code, profile_id) values (c, (select auth.uid()));
  return c;
end $$;

create or replace function public.telegram_unlink()
returns void language sql security definer set search_path = '' as $$
  delete from public.telegram_links where profile_id = (select auth.uid());
$$;

-- ---------- public check (QR code): facts only, never the file ----------
create or replace function public.verify_staff_report(p_no text, p_code text)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare r record;
begin
  select a.report_no, a.check_code, a.submitted_at, a.reviewed_at, a.report_files,
         t.title, t.category, t.created_at, t.due_at, t.status as task_status,
         coalesce(ta.full_name, pa.full_name) as staff_name, ta.position as staff_position,
         coalesce(tr.full_name, pr.full_name) as reviewer_name, tr.position as reviewer_position
    into r
    from public.staff_task_assignees a
    join public.staff_tasks t on t.id = a.task_id
    join public.profiles pa on pa.id = a.assignee left join public.teachers ta on ta.profile_id = a.assignee
    left join public.profiles pr on pr.id = a.reviewed_by left join public.teachers tr on tr.profile_id = a.reviewed_by
   where a.report_no = upper(trim(p_no)) and a.status = 'approved';
  if not found then return jsonb_build_object('result', 'not_found'); end if;
  if upper(trim(coalesce(p_code, ''))) <> r.check_code then return jsonb_build_object('result', 'bad_code'); end if;
  return jsonb_build_object('result', 'valid', 'report_no', r.report_no, 'title', r.title, 'category', r.category,
    'staff_name', r.staff_name, 'staff_position', r.staff_position,
    'reviewer_name', r.reviewer_name, 'reviewer_position', r.reviewer_position,
    'given_on', r.created_at, 'due_at', r.due_at, 'submitted_at', r.submitted_at, 'accepted_at', r.reviewed_at,
    'files', (select coalesce(jsonb_agg(jsonb_build_object('name', f ->> 'name', 'size', f -> 'size', 'sha256', f ->> 'sha256')), '[]'::jsonb)
                from jsonb_array_elements(r.report_files) f));
end $$;

-- ---------- grants ----------
revoke all on function public.can_assign_tasks(), public.task_people(), public.task_names(uuid[]),
  public.task_create(text, text, text, text, timestamptz, boolean, jsonb, uuid[]),
  public.task_update(bigint, text, text, text, text, timestamptz, boolean, jsonb),
  public.task_add_people(bigint, uuid[]), public.task_remove_person(bigint), public.task_set_status(bigint, text),
  public.task_review(bigint, boolean, text), public.task_accept(bigint), public.task_decline(bigint, text),
  public.task_submit(bigint, text, jsonb), public.notifications_read(bigint[]), public.telegram_link_code(),
  public.telegram_unlink(), public.verify_staff_report(text, text) from public, anon;
grant execute on function public.can_assign_tasks(), public.task_people(), public.task_names(uuid[]),
  public.task_create(text, text, text, text, timestamptz, boolean, jsonb, uuid[]),
  public.task_update(bigint, text, text, text, text, timestamptz, boolean, jsonb),
  public.task_add_people(bigint, uuid[]), public.task_remove_person(bigint), public.task_set_status(bigint, text),
  public.task_review(bigint, boolean, text), public.task_accept(bigint), public.task_decline(bigint, text),
  public.task_submit(bigint, text, jsonb), public.notifications_read(bigint[]), public.telegram_link_code(),
  public.telegram_unlink() to authenticated;
grant execute on function public.verify_staff_report(text, text) to anon, authenticated;
