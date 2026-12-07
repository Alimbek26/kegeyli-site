-- =====================================================================
-- Kegeyli portal · 30: certificate preparation groups (website certificates/ + portal certs.html)
-- Run after 28-cert-tracker.sql. Safe to run again.
--
-- A group = one preparation course: subject, teacher (or an outside tutor), days and time,
-- room at school or an outside centre (address, map link), dates and the target exam date.
-- Students from any class can be members. A member counts as "preparing" in that subject
-- on the website, and the group's teacher becomes the responsible teacher.
--
-- Who can change: admins and class teachers (anyone who is head of a class).
--   Groups: any class teacher may create one; the creator and admins edit or delete it.
--   Members: admins, the group's creator, or the class teacher of the student.
-- Everyone signed in can read; the website reads active groups through cert_matrix().
-- =====================================================================

create table if not exists public.cert_groups (
  id bigint generated always as identity primary key,
  subject text not null check (subject in ('ma','en','fiz','kim','bio','tar','geo','kaa','uz','ru','ielts','sat')),
  title text not null check (char_length(title) between 1 and 80),
  teacher_slug text references public.teachers(slug) on delete set null on update cascade,
  tutor text check (char_length(tutor) <= 80),             -- outside tutor, when not a school teacher
  days smallint[] not null default '{}' check (days <@ array[1,2,3,4,5,6,7]::smallint[]),  -- 1 = Monday
  start_time time, end_time time,
  place text not null default 'school' check (place in ('school','outside')),
  room text check (char_length(room) <= 40),               -- room at school, e.g. 204
  centre text check (char_length(centre) <= 80),           -- outside centre name
  address text check (char_length(address) <= 160),
  map_url text check (map_url is null or map_url ~ '^https://'),
  starts_on date, ends_on date, exam_date date,
  note text check (char_length(note) <= 300),
  active boolean not null default true,
  created_by uuid references public.profiles(id) on delete set null default auth.uid(),
  updated_by uuid references public.profiles(id) on delete set null default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  check (end_time is null or start_time is null or end_time > start_time),
  check (ends_on is null or starts_on is null or ends_on >= starts_on)
);

create table if not exists public.cert_group_members (
  group_id bigint not null references public.cert_groups(id) on delete cascade,
  student_id uuid not null references public.students(id) on delete cascade,
  added_by uuid references public.profiles(id) on delete set null default auth.uid(),
  added_at timestamptz not null default now(),
  primary key (group_id, student_id)
);
create index if not exists cert_group_members_student on public.cert_group_members(student_id);

-- server-set fields
create or replace function public.cert_group_touch()
returns trigger language plpgsql set search_path = '' as $$
begin
  if tg_op = 'INSERT' then new.created_by := (select auth.uid()); new.created_at := now(); end if;
  new.updated_by := (select auth.uid()); new.updated_at := now();
  return new;
end;
$$;
revoke execute on function public.cert_group_touch() from public, anon, authenticated;
drop trigger if exists cert_groups_touch on public.cert_groups;
create trigger cert_groups_touch before insert or update on public.cert_groups for each row execute function public.cert_group_touch();

create or replace function public.cert_member_touch()
returns trigger language plpgsql set search_path = '' as $$
begin new.added_by := (select auth.uid()); new.added_at := now(); return new; end;
$$;
revoke execute on function public.cert_member_touch() from public, anon, authenticated;
drop trigger if exists cert_group_members_touch on public.cert_group_members;
create trigger cert_group_members_touch before insert on public.cert_group_members for each row execute function public.cert_member_touch();

-- audit log (sql/06)
drop trigger if exists cert_groups_audit on public.cert_groups;
create trigger cert_groups_audit after insert or update or delete on public.cert_groups for each row execute function public.audit_row('id');
drop trigger if exists cert_group_members_audit on public.cert_group_members;
create trigger cert_group_members_audit after insert or delete on public.cert_group_members for each row execute function public.audit_row('student_id');

-- ---------- rights ----------
create or replace function public.is_class_teacher()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.teacher_classes where profile_id = (select auth.uid()) and role = 'head');
$$;
revoke execute on function public.is_class_teacher() from public, anon;
grant execute on function public.is_class_teacher() to authenticated;

create or replace function public.can_edit_group(gid bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_admin() or exists (select 1 from public.cert_groups g where g.id = gid and g.created_by = (select auth.uid()));
$$;
revoke execute on function public.can_edit_group(bigint) from public, anon;
grant execute on function public.can_edit_group(bigint) to authenticated;

alter table public.cert_groups enable row level security;
alter table public.cert_group_members enable row level security;

drop policy if exists cert_groups_read on public.cert_groups;
create policy cert_groups_read on public.cert_groups for select to authenticated using (public.is_member());
drop policy if exists cert_groups_insert on public.cert_groups;
create policy cert_groups_insert on public.cert_groups for insert to authenticated with check (public.is_admin() or public.is_class_teacher());
drop policy if exists cert_groups_update on public.cert_groups;
create policy cert_groups_update on public.cert_groups for update to authenticated using (public.can_edit_group(id)) with check (public.can_edit_group(id));
drop policy if exists cert_groups_delete on public.cert_groups;
create policy cert_groups_delete on public.cert_groups for delete to authenticated using (public.can_edit_group(id));

drop policy if exists cert_group_members_read on public.cert_group_members;
create policy cert_group_members_read on public.cert_group_members for select to authenticated using (public.is_member());
drop policy if exists cert_group_members_write on public.cert_group_members;
create policy cert_group_members_write on public.cert_group_members for insert to authenticated
  with check (public.can_edit_group(group_id) or ((public.is_admin() or public.is_class_teacher()) and public.can_track(student_id)));
drop policy if exists cert_group_members_delete on public.cert_group_members;
create policy cert_group_members_delete on public.cert_group_members for delete to authenticated
  using (public.can_edit_group(group_id) or public.can_track(student_id));

revoke all on public.cert_groups, public.cert_group_members from anon;
revoke all on public.cert_groups, public.cert_group_members from authenticated;
grant select, delete on public.cert_groups, public.cert_group_members to authenticated;
grant insert (subject, title, teacher_slug, tutor, days, start_time, end_time, place, room, centre, address, map_url, starts_on, ends_on, exam_date, note, active),
      update (subject, title, teacher_slug, tutor, days, start_time, end_time, place, room, centre, address, map_url, starts_on, ends_on, exam_date, note, active)
  on public.cert_groups to authenticated;
grant insert (group_id, student_id) on public.cert_group_members to authenticated;

-- ---------- website: cert_matrix() now also returns active groups ('g') and memberships ('m') ----------
create or replace function public.cert_matrix()
returns jsonb language sql stable security definer set search_path = '' as $$
  with st as (
    select s.id, s.full_name, c.name as cls,
           (row_number() over (order by c.grade, c.letter, s.full_name) - 1)::int as i
    from public.students s join public.classes c on c.id = s.current_class_id
    where s.status = 'studying'
  ), gr as (
    select g.*, (row_number() over (order by g.subject, g.title, g.id) - 1)::int as gi
    from public.cert_groups g where g.active
  )
  select jsonb_build_object(
    's', coalesce((select jsonb_agg(jsonb_build_array(st.full_name, st.cls, p.block1, p.block2, p.native) order by st.i)
                   from st left join public.cert_plans p on p.student_id = st.id), '[]'::jsonb),
    'c', coalesce((select jsonb_agg(jsonb_build_array(st.i, e.subject, e.scope, e.cert_type, e.level, e.result, e.valid_to))
                   from public.student_exam_certificates e join st on st.id = e.student_id), '[]'::jsonb),
    't', coalesce((select jsonb_agg(jsonb_build_array(st.i, k.subject, k.status, k.exam_date, k.teacher_slug, k.helped_slug))
                   from public.cert_tracks k join st on st.id = k.student_id
                   where k.status <> 'none' or k.teacher_slug is not null or k.helped_slug is not null), '[]'::jsonb),
    'g', coalesce((select jsonb_agg(jsonb_build_array(gr.subject, gr.title, gr.teacher_slug, gr.tutor, gr.days, gr.start_time, gr.end_time,
                                                      gr.place, gr.room, gr.centre, gr.address, gr.map_url, gr.starts_on, gr.ends_on, gr.exam_date, gr.note)
                                    order by gr.gi) from gr), '[]'::jsonb),
    'm', coalesce((select jsonb_agg(jsonb_build_array(st.i, gr.gi))
                   from public.cert_group_members m join gr on gr.id = m.group_id join st on st.id = m.student_id), '[]'::jsonb),
    'at', now()
  );
$$;
revoke execute on function public.cert_matrix() from public;
grant execute on function public.cert_matrix() to anon, authenticated;
