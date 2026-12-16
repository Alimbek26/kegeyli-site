-- 90: Journal → "Absences" tab (journal.js) and a warning to subject teachers when parents report an absence.
-- Needs 82 (absences) and 86 (journal copy). Safe to run twice.
--
--  · pj_abs_view(days): one call for the tab. Staff only.
--      reported   — parents' (and teachers') absence reports, not rejected, for the classes the viewer teaches (subject
--                   teacher: classes of own journals), heads (class teacher) or all (admin), from `days` ago to 14 days ahead.
--                   Never the parent's name, phone or reason. `graded` = lessons on those days where the pupil got a GRADE
--                   instead of NB (only in journals the viewer may read) → "check the journal".
--      unreported — class teachers (own class) and admins only: NB in the journal copy with no parent report covering
--                   that day. One row per pupil and day: NB lessons / lessons that day, how many marked excused in PIIMA.
--  · Names: absence reports hold a typed name; it is matched to the journal pupil with pj_abs_same() (same rules as
--    pj_match_student: first two words either order, then the consonant skeleton).
--  · Trigger abs_requests_notify_subj: a new report → portal notice kind abs_subj to the class's subject teachers who have
--    a portal account (class teachers already get abs_new). Like abs_new it carries the class and dates only, never a name
--    (notices also go to Telegram); the names are on journal.html#abs.

create or replace function public.pj_abs_same(a text, b text) returns boolean
language sql immutable set search_path = '' as $$
  select public.pj_key(a) = public.pj_key(b) or public.pj_key_rev(a) = public.pj_key(b)
      or (public.pj_skel(a) <> '' and public.pj_skel(a) = public.pj_skel(b))
$$;

create or replace function public.pj_abs_view(p_days int default 14) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  today date := public.abs_today();
  d0 date := public.abs_today() - greatest(1, least(coalesce(p_days, 14), 60));
  adm boolean := public.is_admin() or public.abs_admin();
  heads text[]; subj text[]; vis text[]; rep jsonb; unr jsonb;
begin
  if not public.is_staff() then raise exception 'staff_only'; end if;
  select coalesce(array_agg(distinct c.name), '{}') into heads
    from public.classes c join public.academic_years y on y.id = c.year_id and y.is_current
   where adm or c.name = any (public.abs_my_classes()) or public.pj_can_class(c.id);
  select coalesce(array_agg(distinct j.class_name), '{}') into subj
    from public.pj_journals j where j.teacher_slug in (select public.pj_my_slugs());
  vis := array(select distinct x from unnest(heads || subj) x);

  select coalesce(jsonb_agg(x order by x->>'from' desc, x->>'cls', x->>'student'), '[]') into rep from (
    select jsonb_build_object('cls', r.class, 'student', r.student, 'type', r.type, 'from', r.from_day, 'to', r.to_day,
             'days', r.days, 'time', r.at_time, 'status', r.status, 'source', r.source,
             'graded', coalesce(g.n, 0), 'graded_subj', coalesce(g.subj, '[]'::jsonb)) x
      from public.abs_requests r
      left join lateral (
        select count(*) n, jsonb_agg(distinct jsonb_build_object('subject', j.subject, 'date', l.date)) subj
          from public.pj_students s
          join public.pj_journals j on j.class_id = s.class_id and j.class_name = r.class
          join public.pj_lessons l on l.journal_id = j.id and l.date between r.from_day and least(r.to_day, today)
          join public.pj_marks m on m.lesson_id = l.id and m.piima_student_id = s.piima_id
         where public.pj_abs_same(s.full_name, r.student) and not m.absent and m.grade is not null
           and r.type not in ('late', 'early') and public.pj_can_journal(j.id)) g on true
     where r.status <> 'Rejected' and r.to_day >= d0 and r.from_day <= today + 14 and r.class = any (vis)) q;

  select coalesce(jsonb_agg(x order by x->>'date' desc, x->>'cls', x->>'student'), '[]') into unr from (
    select jsonb_build_object('cls', nb.cls, 'student', nb.full_name, 'date', nb.date, 'nb', nb.nb, 'excused', nb.ex,
             'lessons', (select count(*) from public.pj_lessons l2 join public.pj_journals j2 on j2.id = l2.journal_id
                          where j2.class_name = nb.cls and l2.date = nb.date and (j2.group_no = 0 or j2.group_no = nb.grp))) x
      from (select j.class_name cls, s.piima_id, s.full_name, coalesce(s.group_no, 0) grp, l.date,
                   count(*) nb, count(*) filter (where m.excused) ex
              from public.pj_marks m
              join public.pj_lessons l on l.id = m.lesson_id
              join public.pj_journals j on j.id = l.journal_id
              join public.pj_students s on s.piima_id = m.piima_student_id
             where m.absent and l.date between d0 and today and j.class_name = any (heads)
             group by 1, 2, 3, 4, 5) nb
     where not exists (select 1 from public.abs_requests r
                        where r.class = nb.cls and nb.date between r.from_day and r.to_day and r.status <> 'Rejected'
                          and public.pj_abs_same(r.student, nb.full_name))) q;

  return jsonb_build_object('today', today, 'from', d0, 'admin', adm, 'heads', to_jsonb(heads), 'subj', to_jsonb(subj),
                            'reported', rep, 'unreported', unr);
end $$;

revoke all on function public.pj_abs_same(text, text) from public, anon, authenticated;
revoke all on function public.pj_abs_view(int) from public, anon;
grant execute on function public.pj_abs_view(int) to authenticated;

-- warning to subject teachers (portal notice; no name — the list is on journal.html#abs)
create or replace function public.abs_notify_subj() returns trigger
language plpgsql security definer set search_path = '' as $$
declare dd text;
begin
  if new.status = 'Rejected' or new.to_day < public.abs_today() - 3 then return new; end if;
  dd := to_char(new.from_day, 'DD.MM') || case when new.to_day <> new.from_day then '–' || to_char(new.to_day, 'DD.MM') else '' end;
  insert into public.notifications (user_id, kind, title, body, link)
  select distinct t.profile_id, 'abs_subj',
         '⚠️ ' || new.class || ' · ' || dd || ': oqıwshı sabaqta bolmaydı — NB qoyıwda itibar beriń · a pupil is absent, mark NB carefully',
         null, 'journal.html#abs'
    from public.pj_journals j
    join public.teachers t on t.slug = j.teacher_slug and t.profile_id is not null
    join public.profiles p on p.id = t.profile_id and p.role in ('teacher', 'admin')
   where j.class_name = new.class
     and t.profile_id is distinct from new.decided_by
     and not exists (select 1 from public.teacher_classes tc join public.classes c on c.id = tc.class_id
                      join public.academic_years y on y.id = c.year_id and y.is_current
                      where tc.profile_id = t.profile_id and tc.role = 'head' and c.name = new.class);
  return new;
end $$;
revoke all on function public.abs_notify_subj() from public, anon, authenticated;

drop trigger if exists abs_requests_notify_subj on public.abs_requests;
create trigger abs_requests_notify_subj after insert on public.abs_requests
  for each row execute function public.abs_notify_subj();
