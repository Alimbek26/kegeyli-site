-- 93: student portfolio (portfolio.html). Safe to run twice. Needs 01, 03, 06 (students, classes, norm_name),
-- 20 (notifications), 42 (library), 64 (cns_is) and the tables files, student_exam_certificates, issued_certs.
-- Who does what:
--   student: writes own olympiads, projects, clubs, volunteering, leadership, books; makes the PDF;
--   class teacher, counsellor, admin: read the portfolios of their students, confirm or return entries, may add entries
--     themselves (those are confirmed at once);
--   a teacher named by the student ("who can confirm this?"): sees and answers only that one entry;
--   anyone with the code on a PDF: portfolio_verify() → name, class, date and the CONFIRMED entries printed in that PDF.
-- The PDF is drawn in the student's browser, so the database keeps its own copy (snapshot) of what was confirmed at
-- that moment. The check page shows that copy: a changed PDF does not match it.

-- ===== 1. TABLES =====
create table if not exists public.portfolio_about (
  student_id uuid primary key references public.students(id) on delete cascade,
  headline text check (char_length(headline) <= 120),
  about text check (char_length(about) <= 900),
  email text check (email is null or email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  languages text check (char_length(languages) <= 200),
  skills text check (char_length(skills) <= 300),
  updated_at timestamptz not null default now()
);

create table if not exists public.portfolio_items (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  kind text not null check (kind in ('olympiad', 'project', 'club', 'volunteer', 'leadership', 'other', 'book')),
  title text not null check (char_length(trim(title)) between 2 and 140),
  org text check (char_length(org) <= 140),            -- organiser / club / author of the book
  role text check (char_length(role) <= 100),
  subject text check (char_length(subject) <= 60),
  level text check (level in ('school', 'district', 'region', 'republic', 'international')),
  result text check (char_length(result) <= 100),
  start_on date,
  end_on date,
  hours_week numeric(4,1) check (hours_week > 0 and hours_week <= 60),
  description text check (char_length(description) <= 500),
  link_url text check (link_url is null or (char_length(link_url) <= 300 and link_url ~* '^https?://[^\s<>"]+$')),
  proof_file uuid,                                     -- files.id (purpose portfolio, private)
  confirmer_id uuid references public.profiles(id) on delete set null,
  status text not null default 'waiting' check (status in ('waiting', 'confirmed', 'returned', 'self')),  -- self = books, no check needed
  review_note text check (char_length(review_note) <= 300),
  reviewed_by uuid references public.profiles(id) on delete set null,
  reviewed_name text,
  reviewed_at timestamptz,
  created_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  check (end_on is null or start_on is null or end_on >= start_on)
);
create index if not exists portfolio_items_student on public.portfolio_items (student_id);
create index if not exists portfolio_items_waiting on public.portfolio_items (created_at) where status = 'waiting';
create index if not exists portfolio_items_confirmer on public.portfolio_items (confirmer_id);

-- saved choices: "for KAIST", "for Webster" …
create table if not exists public.portfolio_versions (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  name text not null check (char_length(trim(name)) between 1 and 60),
  lang text not null default 'en' check (lang in ('en', 'uz', 'ru', 'kaa')),
  pick jsonb not null default '{}' check (jsonb_typeof(pick) = 'object' and pg_column_size(pick) < 8000),
  updated_at timestamptz not null default now()
);
create index if not exists portfolio_versions_student on public.portfolio_versions (student_id);

-- every PDF that was made, with the school's own copy of its contents
create table if not exists public.portfolio_issues (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  code text not null unique check (code ~ '^[A-HJ-NP-Z2-9]{12}$'),
  name text not null,
  lang text not null,
  snap jsonb not null,
  issued_by uuid references public.profiles(id) on delete set null,
  issued_at timestamptz not null default now(),
  revoked_at timestamptz,
  checks int not null default 0,
  last_check timestamptz
);
create index if not exists portfolio_issues_student on public.portfolio_issues (student_id, issued_at desc);

-- ===== 2. HELPERS =====
-- staff who look after this student: admin, class teacher, counsellor
create or replace function public.portfolio_staff(sid uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_admin() or public.cns_is() or coalesce(public.is_head_of(public.student_class(sid)), false);
$$;
create or replace function public.portfolio_can(sid uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_own_student(sid) or public.portfolio_staff(sid);
$$;
-- the same name in any word order ("Testova Aygúl" = "Aygúl Testova")
create or replace function public.portfolio_name_key(p text)
returns text language sql stable set search_path = '' as $$
  select string_agg(w, ' ' order by w) from regexp_split_to_table(trim(public.norm_name(coalesce(p, ''))), '\s+') w where w <> '';
$$;
revoke all on function public.portfolio_staff(uuid), public.portfolio_can(uuid), public.portfolio_name_key(text) from public, anon, authenticated;
grant execute on function public.portfolio_staff(uuid), public.portfolio_can(uuid) to authenticated;

-- ===== 3. RULES (RLS) =====
alter table public.portfolio_about enable row level security;
alter table public.portfolio_items enable row level security;
alter table public.portfolio_versions enable row level security;
alter table public.portfolio_issues enable row level security;
revoke all on public.portfolio_about, public.portfolio_items, public.portfolio_versions, public.portfolio_issues from anon, authenticated;
grant select, insert, update on public.portfolio_about to authenticated;
grant select on public.portfolio_items, public.portfolio_issues to authenticated;   -- changes only through the functions
grant select, insert, update, delete on public.portfolio_versions to authenticated;

drop policy if exists "portfolio about: read" on public.portfolio_about;
create policy "portfolio about: read" on public.portfolio_about for select to authenticated using (public.portfolio_can(student_id));
drop policy if exists "portfolio about: add" on public.portfolio_about;
create policy "portfolio about: add" on public.portfolio_about for insert to authenticated with check (public.portfolio_can(student_id));
drop policy if exists "portfolio about: edit" on public.portfolio_about;
create policy "portfolio about: edit" on public.portfolio_about for update to authenticated
  using (public.portfolio_can(student_id)) with check (public.portfolio_can(student_id));
drop policy if exists "portfolio items: read" on public.portfolio_items;
create policy "portfolio items: read" on public.portfolio_items for select to authenticated
  using (public.portfolio_can(student_id) or (confirmer_id = (select auth.uid()) and public.is_staff()));
drop policy if exists "portfolio versions: own" on public.portfolio_versions;
create policy "portfolio versions: own" on public.portfolio_versions for all to authenticated
  using (public.portfolio_can(student_id)) with check (public.portfolio_can(student_id));
drop policy if exists "portfolio issues: read" on public.portfolio_issues;
create policy "portfolio issues: read" on public.portfolio_issues for select to authenticated using (public.portfolio_can(student_id));

-- ===== 4. ENTRIES =====
-- one quiet notice per person and student: no second one while the first is unread
create or replace function public.portfolio_tell(p_user uuid, p_student uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if p_user is null or p_user = (select auth.uid()) then return; end if;
  if exists (select 1 from public.notifications where user_id = p_user and kind = 'port_new' and read_at is null
             and link = 'portfolio.html#check') then return; end if;
  insert into public.notifications (user_id, kind, title, link)
  values (p_user, 'port_new', coalesce((select c.name from public.students s join public.classes c on c.id = s.current_class_id where s.id = p_student), '—'),
          'portfolio.html#check');
end $$;
revoke all on function public.portfolio_tell(uuid, uuid) from public, anon, authenticated;

create or replace function public.portfolio_save(p_student uuid, p jsonb, p_id bigint default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); staff boolean := public.portfolio_staff(p_student); o public.portfolio_items; r public.portfolio_items;
  u record;
begin
  if not public.portfolio_can(p_student) then raise exception 'portfolio: not allowed'; end if;
  if p_id is not null then
    select * into o from public.portfolio_items where id = p_id and student_id = p_student for update;
    if not found then raise exception 'portfolio: entry not found'; end if;
  elsif (select count(*) from public.portfolio_items where student_id = p_student) >= 80 then
    raise exception 'portfolio: at most 80 entries';
  end if;
  r.kind := p ->> 'kind';
  r.title := trim(p ->> 'title');
  r.org := nullif(trim(p ->> 'org'), '');
  r.role := nullif(trim(p ->> 'role'), '');
  r.subject := nullif(trim(p ->> 'subject'), '');
  r.level := nullif(p ->> 'level', '');
  r.result := nullif(trim(p ->> 'result'), '');
  r.start_on := nullif(p ->> 'start_on', '')::date;
  r.end_on := nullif(p ->> 'end_on', '')::date;
  r.hours_week := nullif(p ->> 'hours_week', '')::numeric;
  r.description := nullif(trim(p ->> 'description'), '');
  r.link_url := nullif(trim(p ->> 'link_url'), '');
  r.proof_file := nullif(p ->> 'proof_file', '')::uuid;
  r.confirmer_id := nullif(p ->> 'confirmer_id', '')::uuid;
  if r.start_on > (now() at time zone 'Asia/Tashkent')::date then raise exception 'portfolio: the date is in the future'; end if;
  if r.confirmer_id is not null and not exists (select 1 from public.profiles where id = r.confirmer_id and role in ('teacher', 'admin')) then
    raise exception 'portfolio: only a teacher can confirm';
  end if;
  -- a proof file must be the caller's own upload for a portfolio (or the one that was already there)
  if r.proof_file is not null and r.proof_file is distinct from o.proof_file and not exists (
    select 1 from public.files f where f.id = r.proof_file and f.owner_id = me and f.purpose = 'portfolio' and f.visibility = 'private') then
    raise exception 'portfolio: file not allowed';
  end if;
  if staff then
    r.status := case when r.kind = 'book' then 'self' else 'confirmed' end;
    if r.kind <> 'book' then
      r.reviewed_by := me; r.reviewed_at := now();
      r.reviewed_name := (select full_name from public.profiles where id = me);
    end if;
  else
    r.status := case when r.kind = 'book' then 'self' else 'waiting' end;   -- every change by the student is checked again
  end if;
  if p_id is null then
    insert into public.portfolio_items (student_id, kind, title, org, role, subject, level, result, start_on, end_on, hours_week, description,
      link_url, proof_file, confirmer_id, status, reviewed_by, reviewed_name, reviewed_at, created_by)
    values (p_student, r.kind, r.title, r.org, r.role, r.subject, r.level, r.result, r.start_on, r.end_on, r.hours_week, r.description,
      r.link_url, r.proof_file, r.confirmer_id, r.status, r.reviewed_by, r.reviewed_name, r.reviewed_at, me) returning id into p_id;
  else
    update public.portfolio_items set kind = r.kind, title = r.title, org = r.org, role = r.role, subject = r.subject, level = r.level,
      result = r.result, start_on = r.start_on, end_on = r.end_on, hours_week = r.hours_week, description = r.description, link_url = r.link_url,
      proof_file = r.proof_file, confirmer_id = r.confirmer_id, status = r.status, review_note = null, reviewed_by = r.reviewed_by,
      reviewed_name = r.reviewed_name, reviewed_at = r.reviewed_at, updated_at = now() where id = p_id;
  end if;
  if r.status = 'waiting' then
    if r.confirmer_id is not null then perform public.portfolio_tell(r.confirmer_id, p_student);
    else
      for u in select tc.profile_id uid from public.teacher_classes tc where tc.role = 'head' and tc.class_id = public.student_class(p_student)
               union select cs.profile_id from public.cns_staff cs loop
        perform public.portfolio_tell(u.uid, p_student);
      end loop;
    end if;
  end if;
  return p_id;
end $$;

create or replace function public.portfolio_delete(p_id bigint)
returns uuid language plpgsql security definer set search_path = '' as $$
declare o public.portfolio_items;
begin
  select * into o from public.portfolio_items where id = p_id;
  if not found or not public.portfolio_can(o.student_id) then raise exception 'portfolio: not allowed'; end if;
  delete from public.portfolio_items where id = p_id;
  return o.proof_file;
end $$;

-- confirm, or return with a reason. Never one's own entry: a student is never staff, so the check below is enough.
create or replace function public.portfolio_review(p_id bigint, p_ok boolean, p_note text default null)
returns void language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); o public.portfolio_items;
begin
  select * into o from public.portfolio_items where id = p_id for update;
  -- "is not distinct from": with a plain = an entry without a named teacher gives NULL here and would let everybody in
  if not found or not (public.portfolio_staff(o.student_id) or (me is not null and o.confirmer_id is not distinct from me and public.is_staff())) then
    raise exception 'portfolio: not allowed';
  end if;
  if o.kind = 'book' then raise exception 'portfolio: books need no confirmation'; end if;
  if not p_ok and char_length(trim(coalesce(p_note, ''))) < 3 then raise exception 'portfolio: write the reason'; end if;
  update public.portfolio_items set status = case when p_ok then 'confirmed' else 'returned' end, review_note = nullif(trim(p_note), ''),
    reviewed_by = me, reviewed_name = (select full_name from public.profiles where id = me), reviewed_at = now() where id = p_id;
  insert into public.notifications (user_id, kind, title, body, link)
  select s.profile_id, case when p_ok then 'port_confirmed' else 'port_returned' end, o.title, case when p_ok then null else trim(p_note) end, 'portfolio.html'
    from public.students s where s.id = o.student_id and s.profile_id is not null and s.profile_id <> me;
end $$;

-- entries waiting for the caller, with the pupil's name and class
create or replace function public.portfolio_queue()
returns table (item jsonb, student_id uuid, full_name text, class_name text)
language sql stable security definer set search_path = '' as $$
  select to_jsonb(i), s.id, s.full_name, c.name from public.portfolio_items i
    join public.students s on s.id = i.student_id left join public.classes c on c.id = s.current_class_id
   where i.status = 'waiting' and public.is_staff()
     and (i.confirmer_id = (select auth.uid()) or public.portfolio_staff(i.student_id))
   order by i.updated_at limit 300;
$$;

-- the students the caller looks after, with how far each portfolio is
create or replace function public.portfolio_students()
returns table (student_id uuid, full_name text, class_name text, grade int, has_account boolean, entries int, confirmed int, waiting int, exams int, pdfs int)
language sql stable security definer set search_path = '' as $$
  select s.id, s.full_name, c.name, c.grade, s.profile_id is not null,
    coalesce(i.n, 0)::int, coalesce(i.ok, 0)::int, coalesce(i.w, 0)::int, coalesce(e.n, 0)::int, coalesce(p.n, 0)::int
  from public.students s join public.classes c on c.id = s.current_class_id
  left join (select x.student_id sid, count(*) n, count(*) filter (where x.status = 'confirmed') ok, count(*) filter (where x.status = 'waiting') w
               from public.portfolio_items x group by 1) i on i.sid = s.id
  left join (select x.student_id sid, count(*) n from public.student_exam_certificates x group by 1) e on e.sid = s.id
  left join (select x.student_id sid, count(*) n from public.portfolio_issues x where x.revoked_at is null group by 1) p on p.sid = s.id
  where s.status = 'studying' and public.is_staff()
    and ((select public.is_admin()) or (select public.cns_is()) or exists (select 1 from public.teacher_classes tc
      where tc.class_id = c.id and tc.role = 'head' and tc.profile_id = (select auth.uid())))
  order by c.grade desc, c.name, s.full_name;
$$;

-- teachers with an account: the list "who can confirm this?"
create or replace function public.portfolio_confirmers()
returns table (id uuid, full_name text, subject text)
language sql stable security definer set search_path = '' as $$
  select p.id, coalesce(t.full_name, p.full_name), t.subject from public.profiles p left join public.teachers t on t.profile_id = p.id
   where p.role in ('teacher', 'admin') and public.is_member() order by 2;
$$;

-- ===== 5. WHAT THE SCHOOL ALREADY KNOWS =====
-- exam certificates, school certificates (by name, only when the name belongs to one pupil), returned library books
create or replace function public.portfolio_auto(p_student uuid)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare k text; n int; res jsonb;
begin
  if not public.portfolio_can(p_student) then raise exception 'portfolio: not allowed'; end if;
  select public.portfolio_name_key(full_name) into k from public.students where id = p_student;
  select count(*) into n from public.students where public.portfolio_name_key(full_name) = k;
  select jsonb_build_object(
    'exams', coalesce((select jsonb_agg(jsonb_build_object('id', e.id, 'subject', e.subject, 'type', e.cert_type, 'level', e.level, 'result', e.result,
        'date', coalesce(e.valid_from, e.doc_date), 'to', e.valid_to, 'ok', coalesce(e.verified, false)) order by coalesce(e.valid_from, e.doc_date) desc nulls last, e.id)
      from public.student_exam_certificates e where e.student_id = p_student), '[]'::jsonb),
    'school', case when n = 1 then coalesce((select jsonb_agg(jsonb_build_object('id', c.id, 'type', c.type, 'reason', c.reason, 'date', c.issue_date)
        order by c.issue_date desc, c.id) from public.issued_certs c
       where c.status = 'Valid' and c.deleted_at is null and public.portfolio_name_key(c.name) = k), '[]'::jsonb) else '[]'::jsonb end,
    'books', coalesce((select jsonb_agg(jsonb_build_object('id', b.id, 'title', b.title, 'author', b.author, 'date', l.d) order by l.d desc, b.id)
      from (select book_id, max(returned_on) d from public.library_loans where student_id = p_student and status = 'returned' group by 1) l
      join public.library_books b on b.id = l.book_id), '[]'::jsonb)) into res;
  return res;
end $$;

-- ===== 6. THE PDF =====
create or replace function public.portfolio_new_code()
returns text language plpgsql volatile set search_path = '' as $$
declare a text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; b bytea; c text; idx int[] := array[0,1,2,3,4,5,10,11,12,13,14,15];
begin
  loop
    b := uuid_send(gen_random_uuid()); c := '';
    for i in 1..12 loop c := c || substr(a, (get_byte(b, idx[i]) % 32) + 1, 1); end loop;
    exit when not exists (select 1 from public.portfolio_issues where code = c);
  end loop;
  return c;
end $$;
revoke all on function public.portfolio_new_code() from public, anon, authenticated;

-- p_pick: {items:[ids], exams:[ids], school:[ids], books:[ids], about:bool, contact:bool, photo:bool}. The contents are read here, in the
-- database, never taken from the page. Returned entries cannot be printed; waiting ones are printed without the school's mark.
create or replace function public.portfolio_issue(p_student uuid, p_name text, p_lang text, p_pick jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s record; a jsonb; snap jsonb; c text; iid bigint;
begin
  if not public.portfolio_can(p_student) then raise exception 'portfolio: not allowed'; end if;
  if p_lang not in ('en', 'uz', 'ru', 'kaa') then raise exception 'portfolio: unknown language'; end if;
  if (select count(*) from public.portfolio_issues where student_id = p_student and issued_at > now() - interval '1 day') >= 15 then
    raise exception 'portfolio: at most 15 PDFs a day';
  end if;
  select st.full_name, cl.name cls into s from public.students st left join public.classes cl on cl.id = st.current_class_id where st.id = p_student;
  a := public.portfolio_auto(p_student);
  snap := jsonb_build_object('student', s.full_name, 'cls', s.cls, 'photo', coalesce((p_pick ->> 'photo')::boolean, false),
    'items', coalesce((select jsonb_agg(jsonb_build_object('id', i.id, 'kind', i.kind, 'title', i.title, 'org', i.org, 'role', i.role, 'subject', i.subject,
        'level', i.level, 'result', i.result, 'start_on', i.start_on, 'end_on', i.end_on, 'hours_week', i.hours_week, 'description', i.description,
        'link_url', i.link_url, 'ok', i.status = 'confirmed') order by coalesce(i.end_on, i.start_on) desc nulls last, i.id)
      from public.portfolio_items i where i.student_id = p_student and i.status <> 'returned' and (p_pick -> 'items') @> to_jsonb(i.id)), '[]'::jsonb),
    'exams', coalesce((select jsonb_agg(x) from jsonb_array_elements(a -> 'exams') x where (p_pick -> 'exams') @> (x -> 'id')), '[]'::jsonb),
    'school', coalesce((select jsonb_agg(x) from jsonb_array_elements(a -> 'school') x where (p_pick -> 'school') @> (x -> 'id')), '[]'::jsonb),
    'books', coalesce((select jsonb_agg(x) from jsonb_array_elements(a -> 'books') x where (p_pick -> 'books') @> (x -> 'id')), '[]'::jsonb),
    'about', (select jsonb_build_object('headline', b.headline, 'languages', b.languages, 'skills', b.skills,
        'about', case when (p_pick ->> 'about')::boolean then b.about end, 'email', case when (p_pick ->> 'contact')::boolean then b.email end)
      from public.portfolio_about b where b.student_id = p_student));
  if jsonb_array_length(snap -> 'items') + jsonb_array_length(snap -> 'exams') + jsonb_array_length(snap -> 'school') + jsonb_array_length(snap -> 'books') = 0 then
    raise exception 'portfolio: choose at least one entry';
  end if;
  c := public.portfolio_new_code();
  insert into public.portfolio_issues (student_id, code, name, lang, snap, issued_by)
  values (p_student, c, left(coalesce(nullif(trim(p_name), ''), 'Portfolio'), 60), p_lang, snap, (select auth.uid())) returning id into iid;
  return jsonb_build_object('id', iid, 'code', c, 'snap', snap, 'issued', to_char(now() at time zone 'Asia/Tashkent', 'YYYY-MM-DD'));
end $$;

create or replace function public.portfolio_revoke(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  update public.portfolio_issues set revoked_at = now() where id = p_id and revoked_at is null and public.portfolio_can(student_id);
  if not found then raise exception 'portfolio: not allowed'; end if;
end $$;

-- public check (website verify/portfolio/): only what the school stands behind. Never the text about the student, the e-mail,
-- descriptions, links or entries nobody confirmed (only their number).
create or replace function public.portfolio_verify(p_code text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare c text := upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g')); r public.portfolio_issues; res jsonb;
begin
  if c !~ '^[A-HJ-NP-Z2-9]{12}$' then return jsonb_build_object('ok', true, 'status', 'invalid'); end if;
  select * into r from public.portfolio_issues where code = c;
  if not found then return jsonb_build_object('ok', true, 'status', 'notfound'); end if;
  update public.portfolio_issues set checks = checks + 1, last_check = now() where id = r.id;
  if r.revoked_at is not null then
    return jsonb_build_object('ok', true, 'status', 'revoked', 'doc', jsonb_build_object('student', r.snap ->> 'student',
      'issued', to_char(r.issued_at at time zone 'Asia/Tashkent', 'YYYY-MM-DD'), 'revoked', to_char(r.revoked_at at time zone 'Asia/Tashkent', 'YYYY-MM-DD')));
  end if;
  res := jsonb_build_object('student', r.snap ->> 'student', 'cls', r.snap ->> 'cls', 'issued', to_char(r.issued_at at time zone 'Asia/Tashkent', 'YYYY-MM-DD'),
    'items', coalesce((select jsonb_agg(jsonb_build_object('kind', x ->> 'kind', 'title', x ->> 'title', 'role', x ->> 'role', 'level', x ->> 'level',
        'result', x ->> 'result', 'start_on', x ->> 'start_on', 'end_on', x ->> 'end_on')) from jsonb_array_elements(r.snap -> 'items') x where (x ->> 'ok')::boolean), '[]'::jsonb),
    'exams', coalesce((select jsonb_agg(x - 'id' - 'ok' - 'to') from jsonb_array_elements(r.snap -> 'exams') x where (x ->> 'ok')::boolean), '[]'::jsonb),
    'school', coalesce((select jsonb_agg(x) from jsonb_array_elements(r.snap -> 'school') x), '[]'::jsonb),
    'other', (select count(*) from jsonb_array_elements(r.snap -> 'items') x where not (x ->> 'ok')::boolean)
           + (select count(*) from jsonb_array_elements(r.snap -> 'exams') x where not (x ->> 'ok')::boolean));
  return jsonb_build_object('ok', true, 'status', 'valid', 'doc', res);
end $$;

revoke all on function public.portfolio_save(uuid, jsonb, bigint), public.portfolio_delete(bigint), public.portfolio_review(bigint, boolean, text),
  public.portfolio_queue(), public.portfolio_students(), public.portfolio_confirmers(), public.portfolio_auto(uuid),
  public.portfolio_issue(uuid, text, text, jsonb), public.portfolio_revoke(bigint), public.portfolio_verify(text) from public, anon;
grant execute on function public.portfolio_save(uuid, jsonb, bigint), public.portfolio_delete(bigint), public.portfolio_review(bigint, boolean, text),
  public.portfolio_queue(), public.portfolio_students(), public.portfolio_confirmers(), public.portfolio_auto(uuid),
  public.portfolio_issue(uuid, text, text, jsonb), public.portfolio_revoke(bigint) to authenticated;
grant execute on function public.portfolio_verify(text) to anon, authenticated;
