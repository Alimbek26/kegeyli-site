-- =====================================================================
-- Kegeyli portal · 28: certificate tracker (website page certificates/ + portal page certs.html)
-- Run after 01–27. Safe to run again.
--
-- 1. cert_plans  — each student's chosen field for university admission:
--      block1, block2 = the two specialised DTM subjects; native = mother tongue (kaa / uz / ru).
--      The mandatory block is always: mother tongue + Maths + History.
--      While a student has no plan, the website shows every subject.
-- 2. cert_tracks — per student and subject: preparing / registered for an exam (with date),
--      the responsible teacher (only if different from the class's subject teacher)
--      and the teacher who helped get the certificate.
-- 3. cert_matrix() — what the public website page reads: names, classes, plans, certificate
--      levels/results/validity and tracks. No certificate numbers, files or personal data.
--
-- Who can change plans and tracks: admins, and the class teacher (head) of the student's class.
-- Every approved portal member can read them. Every change goes to the audit log.
-- =====================================================================

-- ---------- 1. plans ----------
create table if not exists public.cert_plans (
  student_id uuid primary key references public.students(id) on delete cascade,
  block1 text check (block1 in ('ma','fiz','kim','bio','en','tar','geo','ona','uzb','rus','huq')),
  block2 text check (block2 in ('ma','fiz','kim','bio','en','tar','geo','ona','uzb','rus','huq')),
  native text check (native in ('kaa','uz','ru')),
  updated_by uuid references public.profiles(id) on delete set null default auth.uid(),
  updated_at timestamptz not null default now(),
  check (block1 is null or block2 is null or block1 <> block2)
);

-- ---------- 2. tracks ----------
create table if not exists public.cert_tracks (
  student_id uuid not null references public.students(id) on delete cascade,
  subject text not null check (subject in ('ma','en','fiz','kim','bio','tar','geo','kaa','uz','ru')),
  status text not null default 'none' check (status in ('none','preparing','registered')),
  exam_date date,
  teacher_slug text references public.teachers(slug) on delete set null on update cascade,
  helped_slug text references public.teachers(slug) on delete set null on update cascade,
  note text check (char_length(note) <= 300),
  updated_by uuid references public.profiles(id) on delete set null default auth.uid(),
  updated_at timestamptz not null default now(),
  primary key (student_id, subject)
);

-- updated_at / updated_by are always set by the server
create or replace function public.cert_touch()
returns trigger language plpgsql set search_path = '' as $$
begin
  new.updated_at := now();
  new.updated_by := (select auth.uid());
  return new;
end;
$$;
revoke execute on function public.cert_touch() from public, anon, authenticated;
drop trigger if exists cert_plans_touch on public.cert_plans;
create trigger cert_plans_touch before insert or update on public.cert_plans for each row execute function public.cert_touch();
drop trigger if exists cert_tracks_touch on public.cert_tracks;
create trigger cert_tracks_touch before insert or update on public.cert_tracks for each row execute function public.cert_touch();

-- audit log (sql/06)
drop trigger if exists cert_plans_audit on public.cert_plans;
create trigger cert_plans_audit after insert or update or delete on public.cert_plans
  for each row execute function public.audit_row('student_id');
drop trigger if exists cert_tracks_audit on public.cert_tracks;
create trigger cert_tracks_audit after insert or update or delete on public.cert_tracks
  for each row execute function public.audit_row('student_id');

-- ---------- rights ----------
create or replace function public.can_track(sid uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_admin() or public.is_head_of(public.student_class(sid));
$$;
revoke execute on function public.can_track(uuid) from public, anon;
grant execute on function public.can_track(uuid) to authenticated;

alter table public.cert_plans enable row level security;
alter table public.cert_tracks enable row level security;

drop policy if exists cert_plans_read on public.cert_plans;
create policy cert_plans_read on public.cert_plans for select to authenticated using (public.is_member());
drop policy if exists cert_plans_write on public.cert_plans;
create policy cert_plans_write on public.cert_plans for all to authenticated
  using (public.can_track(student_id)) with check (public.can_track(student_id));

drop policy if exists cert_tracks_read on public.cert_tracks;
create policy cert_tracks_read on public.cert_tracks for select to authenticated using (public.is_member());
drop policy if exists cert_tracks_write on public.cert_tracks;
create policy cert_tracks_write on public.cert_tracks for all to authenticated
  using (public.can_track(student_id)) with check (public.can_track(student_id));

revoke all on public.cert_plans, public.cert_tracks from anon;
revoke all on public.cert_plans, public.cert_tracks from authenticated;
grant select, delete on public.cert_plans, public.cert_tracks to authenticated;
grant insert (student_id, block1, block2, native), update (block1, block2, native) on public.cert_plans to authenticated;
grant insert (student_id, subject, status, exam_date, teacher_slug, helped_slug, note),
      update (status, exam_date, teacher_slug, helped_slug, note) on public.cert_tracks to authenticated;

-- ---------- 3. public read for the website ----------
-- Students who study now, in class order. Arrays use the student's position (no ids leave the database).
create or replace function public.cert_matrix()
returns jsonb language sql stable security definer set search_path = '' as $$
  with st as (
    select s.id, s.full_name, c.name as cls,
           (row_number() over (order by c.grade, c.letter, s.full_name) - 1)::int as i
    from public.students s join public.classes c on c.id = s.current_class_id
    where s.status = 'studying'
  )
  select jsonb_build_object(
    's', coalesce((select jsonb_agg(jsonb_build_array(st.full_name, st.cls, p.block1, p.block2, p.native) order by st.i)
                   from st left join public.cert_plans p on p.student_id = st.id), '[]'::jsonb),
    'c', coalesce((select jsonb_agg(jsonb_build_array(st.i, e.subject, e.scope, e.cert_type, e.level, e.result, e.valid_to))
                   from public.student_exam_certificates e join st on st.id = e.student_id), '[]'::jsonb),
    't', coalesce((select jsonb_agg(jsonb_build_array(st.i, k.subject, k.status, k.exam_date, k.teacher_slug, k.helped_slug))
                   from public.cert_tracks k join st on st.id = k.student_id
                   where k.status <> 'none' or k.teacher_slug is not null or k.helped_slug is not null), '[]'::jsonb),
    'at', now()
  );
$$;
revoke execute on function public.cert_matrix() from public;
grant execute on function public.cert_matrix() to anon, authenticated;
