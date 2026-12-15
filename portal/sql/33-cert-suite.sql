-- =====================================================================
-- Kegeyli portal · 33: certificate suite (Dec 2026). Run after 28, 30, 31. Safe to run again.
--
-- 1. Attendance of preparation-group sessions   (cert_group_sessions, cert_group_attendance)
-- 2. Mock (practice) tests of a group             (cert_mocks, cert_mock_scores)
--    Who writes: admins, the group's creator, and the group's teacher (teachers.profile_id).
--    Who reads: staff everything; a student their own marks and scores.
-- 3. Reminders, every morning (pg_cron), into the portal notifications that also go to Telegram:
--    · exam in 7 days and tomorrow  → responsible teacher, class teacher, student
--    · group exam date in 7 days and tomorrow → group teacher, group students
--    · certificate runs out in 60, 30 and 7 days → class teacher, student
-- 4. A group's days, time or place changed → its students and teacher are told.
-- =====================================================================

-- ---------- who runs a group ----------
create or replace function public.can_run_group(gid bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.can_edit_group(gid) or exists (
    select 1 from public.cert_groups g join public.teachers t on t.slug = g.teacher_slug
     where g.id = gid and t.profile_id = (select auth.uid()));
$$;
revoke execute on function public.can_run_group(bigint) from public, anon;
grant execute on function public.can_run_group(bigint) to authenticated;

-- the student record of the person signed in (students.profile_id)
create or replace function public.my_student_id()
returns uuid language sql stable security definer set search_path = '' as $$
  select id from public.students where profile_id = (select auth.uid()) limit 1;
$$;
revoke execute on function public.my_student_id() from public, anon;
grant execute on function public.my_student_id() to authenticated;

-- ---------- 1. attendance ----------
create table if not exists public.cert_group_sessions (
  id bigint generated always as identity primary key,
  group_id bigint not null references public.cert_groups(id) on delete cascade,
  held_on date not null,
  topic text check (char_length(topic) <= 120),
  created_by uuid references public.profiles(id) on delete set null default auth.uid(),
  created_at timestamptz not null default now(),
  unique (group_id, held_on)
);
create table if not exists public.cert_group_attendance (
  session_id bigint not null references public.cert_group_sessions(id) on delete cascade,
  student_id uuid not null references public.students(id) on delete cascade,
  status text not null check (status in ('present', 'late', 'absent', 'excused')),
  primary key (session_id, student_id)
);
create index if not exists cert_att_student on public.cert_group_attendance (student_id);

-- ---------- 2. mock tests ----------
create table if not exists public.cert_mocks (
  id bigint generated always as identity primary key,
  group_id bigint not null references public.cert_groups(id) on delete cascade,
  title text not null check (char_length(title) between 1 and 80),
  taken_on date not null default current_date,
  max_score numeric not null default 100 check (max_score > 0 and max_score <= 2000),
  created_by uuid references public.profiles(id) on delete set null default auth.uid(),
  created_at timestamptz not null default now()
);
create table if not exists public.cert_mock_scores (
  mock_id bigint not null references public.cert_mocks(id) on delete cascade,
  student_id uuid not null references public.students(id) on delete cascade,
  score numeric not null check (score >= 0),
  primary key (mock_id, student_id)
);
create index if not exists cert_mock_student on public.cert_mock_scores (student_id);

alter table public.cert_group_sessions enable row level security;
alter table public.cert_group_attendance enable row level security;
alter table public.cert_mocks enable row level security;
alter table public.cert_mock_scores enable row level security;
grant select, insert, update, delete on public.cert_group_sessions, public.cert_group_attendance, public.cert_mocks, public.cert_mock_scores to authenticated;
revoke all on public.cert_group_sessions, public.cert_group_attendance, public.cert_mocks, public.cert_mock_scores from anon;

drop policy if exists sessions_read on public.cert_group_sessions;
create policy sessions_read on public.cert_group_sessions for select to authenticated using (public.is_member());
drop policy if exists sessions_write on public.cert_group_sessions;
create policy sessions_write on public.cert_group_sessions for all to authenticated
  using (public.can_run_group(group_id)) with check (public.can_run_group(group_id));

drop policy if exists att_read on public.cert_group_attendance;
create policy att_read on public.cert_group_attendance for select to authenticated
  using (public.is_staff() or student_id = public.my_student_id());
drop policy if exists att_write on public.cert_group_attendance;
create policy att_write on public.cert_group_attendance for all to authenticated
  using (public.can_run_group((select s.group_id from public.cert_group_sessions s where s.id = session_id)))
  with check (public.can_run_group((select s.group_id from public.cert_group_sessions s where s.id = session_id)));

drop policy if exists mocks_read on public.cert_mocks;
create policy mocks_read on public.cert_mocks for select to authenticated using (public.is_member());
drop policy if exists mocks_write on public.cert_mocks;
create policy mocks_write on public.cert_mocks for all to authenticated
  using (public.can_run_group(group_id)) with check (public.can_run_group(group_id));

drop policy if exists scores_read on public.cert_mock_scores;
create policy scores_read on public.cert_mock_scores for select to authenticated
  using (public.is_staff() or student_id = public.my_student_id());
drop policy if exists scores_write on public.cert_mock_scores;
create policy scores_write on public.cert_mock_scores for all to authenticated
  using (public.can_run_group((select m.group_id from public.cert_mocks m where m.id = mock_id)))
  with check (public.can_run_group((select m.group_id from public.cert_mocks m where m.id = mock_id)));

-- a student may read their own field and preparation (the dashboard card "My certificates")
drop policy if exists "student reads own plan" on public.cert_plans;
create policy "student reads own plan" on public.cert_plans for select to authenticated using (student_id = public.my_student_id());
drop policy if exists "student reads own tracks" on public.cert_tracks;
create policy "student reads own tracks" on public.cert_tracks for select to authenticated using (student_id = public.my_student_id());

-- ---------- 3. reminders ----------
create or replace function public.cert_subject_name(k text)
returns text language sql immutable set search_path = '' as $$
  select case k when 'ma' then 'Matematika' when 'en' then 'Ingliz tili' when 'fiz' then 'Fizika' when 'kim' then 'Ximiya'
    when 'bio' then 'Biologiya' when 'tar' then 'Tariyx' when 'geo' then 'Geografiya' when 'kaa' then 'Qaraqalpaq tili'
    when 'uz' then 'Ózbek tili' when 'ru' then 'Rus tili' when 'ielts' then 'IELTS' when 'sat' then 'SAT' else coalesce(k, '') end;
$$;

create or replace function public.cert_note(p_user uuid, p_kind text, p_title text, p_body text, p_link text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if p_user is null then return; end if;
  if exists (select 1 from public.notifications o where o.user_id = p_user and o.kind = p_kind and o.title = p_title
              and o.created_at > now() - interval '20 hours') then return; end if;
  insert into public.notifications (user_id, kind, title, body, link) values (p_user, p_kind, p_title, p_body, p_link);
end $$;
revoke all on function public.cert_note(uuid, text, text, text, text) from public, anon, authenticated;

create or replace function public.cert_reminders()
returns integer language plpgsql security definer set search_path = '' as $$
declare r record; u uuid; n integer := 0; d integer; ttl text;
begin
  -- exams the student is registered for
  for r in
    select tr.student_id, tr.subject, tr.exam_date, tr.teacher_slug, s.full_name, s.profile_id, s.current_class_id, c.name cls
      from public.cert_tracks tr join public.students s on s.id = tr.student_id and s.status = 'studying'
      left join public.classes c on c.id = s.current_class_id
     where tr.status = 'registered' and tr.exam_date - current_date in (7, 1)
  loop
    d := r.exam_date - current_date;
    ttl := '📝 ' || r.full_name || ' · ' || public.cert_subject_name(r.subject) || ' — ' ||
           case when d = 1 then 'erteń imtixan · ertaga imtihon' else d || ' kúnnen keyin imtixan · ' || d || ' kundan keyin imtihon' end;
    for u in select t.profile_id from public.teachers t where t.slug = r.teacher_slug
             union select tc.profile_id from public.teacher_classes tc where tc.class_id = r.current_class_id and tc.role = 'head' loop
      perform public.cert_note(u, 'cert_exam', ttl, r.cls || ' · ' || to_char(r.exam_date, 'DD.MM.YYYY'), 'certs.html?c=' || coalesce(r.cls, ''));
    end loop;
    perform public.cert_note(r.profile_id, 'cert_exam', ttl, to_char(r.exam_date, 'DD.MM.YYYY'), 'dashboard.html');
    n := n + 1;
  end loop;
  -- group exam dates
  for r in select g.id, g.title, g.subject, g.exam_date, g.teacher_slug from public.cert_groups g
            where g.active and g.exam_date - current_date in (7, 1)
  loop
    d := r.exam_date - current_date;
    ttl := '📝 ' || r.title || ' — ' || case when d = 1 then 'erteń imtixan · ertaga imtihon' else d || ' kúnnen keyin imtixan · ' || d || ' kundan keyin imtihon' end;
    perform public.cert_note((select t.profile_id from public.teachers t where t.slug = r.teacher_slug), 'cert_exam', ttl,
                             to_char(r.exam_date, 'DD.MM.YYYY'), 'certs.html#groups');
    for u in select s.profile_id from public.cert_group_members m join public.students s on s.id = m.student_id
              where m.group_id = r.id and s.profile_id is not null loop
      perform public.cert_note(u, 'cert_exam', ttl, to_char(r.exam_date, 'DD.MM.YYYY'), 'dashboard.html');
    end loop;
    n := n + 1;
  end loop;
  -- certificates running out
  for r in
    select e.subject, e.level, e.valid_to, s.full_name, s.profile_id, s.current_class_id, c.name cls
      from public.student_exam_certificates e join public.students s on s.id = e.student_id and s.status = 'studying'
      left join public.classes c on c.id = s.current_class_id
     where e.valid_to - current_date in (60, 30, 7)
  loop
    d := r.valid_to - current_date;
    ttl := '⏳ ' || r.full_name || ' · ' || coalesce(r.subject, '') || coalesce(' ' || r.level, '') || ' — ' || d || ' kúnnen keyin pitedi · ' || d || ' kundan keyin tugaydi';
    for u in select tc.profile_id from public.teacher_classes tc where tc.class_id = r.current_class_id and tc.role = 'head' loop
      perform public.cert_note(u, 'cert_expiry', ttl, r.cls || ' · ' || to_char(r.valid_to, 'DD.MM.YYYY'), 'certs.html?c=' || coalesce(r.cls, ''));
    end loop;
    perform public.cert_note(r.profile_id, 'cert_expiry', ttl, to_char(r.valid_to, 'DD.MM.YYYY'), 'dashboard.html');
    n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function public.cert_reminders() from public, anon, authenticated;

do $$
begin
  begin
    create extension if not exists pg_cron;
  exception when others then raise notice 'pg_cron not available here: reminders not scheduled';
  end;
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'cert-reminders';
    perform cron.schedule('cert-reminders', '5 4 * * *', 'select public.cert_reminders()');   -- 09:05 Tashkent
  end if;
end $$;

-- ---------- 4. a group's time or place changed ----------
create or replace function public.cert_group_changed()
returns trigger language plpgsql security definer set search_path = '' as $$
declare u uuid; dn text[] := array['Dú','Si','Sá','Pi','Ju','Sh','Ek']; body text; me uuid := (select auth.uid());
begin
  if not new.active then return new; end if;
  if (old.days, old.start_time, old.end_time, old.place, old.room, old.centre, old.address, old.exam_date)
     is not distinct from (new.days, new.start_time, new.end_time, new.place, new.room, new.centre, new.address, new.exam_date) then
    return new;
  end if;
  body := concat_ws(' · ',
    nullif(array_to_string(array(select dn[x] from unnest(new.days) x order by x), ', '), ''),
    case when new.start_time is not null then to_char(new.start_time, 'HH24:MI') || coalesce('–' || to_char(new.end_time, 'HH24:MI'), '') end,
    case when new.place = 'outside' then coalesce(new.centre, 'Mektepten sırtta') || coalesce(', ' || new.address, '')
         else 'Mektep' || coalesce(', ' || new.room || '-xana', '') end,
    case when new.exam_date is not null then 'Imtixan · Imtihon: ' || to_char(new.exam_date, 'DD.MM.YYYY') end);
  for u in select s.profile_id from public.cert_group_members m join public.students s on s.id = m.student_id
            where m.group_id = new.id and s.profile_id is not null
           union select t.profile_id from public.teachers t where t.slug = new.teacher_slug and t.profile_id is not null
  loop
    if u is distinct from me then
      insert into public.notifications (user_id, kind, title, body, link)
      values (u, 'cert_group', '🔄 ' || new.title || ' — waqtı yamasa orını ózgerdi · vaqti yoki joyi o‘zgardi', body, 'dashboard.html');
    end if;
  end loop;
  return new;
end $$;
revoke all on function public.cert_group_changed() from public, anon, authenticated;
drop trigger if exists cert_group_changed on public.cert_groups;
create trigger cert_group_changed after update on public.cert_groups for each row execute function public.cert_group_changed();

-- the audit log also records certificates (same as sql/32)
drop trigger if exists exam_certs_audit on public.student_exam_certificates;
create trigger exam_certs_audit after insert or update or delete on public.student_exam_certificates
  for each row execute function public.audit_row('student_id');
