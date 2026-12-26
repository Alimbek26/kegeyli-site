-- 205: students send in their own certificates; an administrator approves them (profile.html#certificates → approvals.html).
-- Safe to run twice. Needs 06 (students), 20 (notifications), 186 (menu_counts) and the tables files, student_exam_certificates.
-- Who does what:
--   student (account joined to a school record): sends a file with its details for THEMSELVES only. The student is taken from the
--     account, never from the page. Sees only their own uploads. Can take back an upload that is not approved yet;
--   administrator: sees every upload, corrects the details, approves or returns it with a reason;
--   teachers and guests: nothing here.
-- Nothing reaches student_exam_certificates (records, website, reports) before cu_review() is called by an administrator.
-- The file lies in the private R2 bucket (folder cert-upload). Only the sender and administrators open it (cu_file(), asked by
-- the "files" function). On approval it becomes a normal certificate file that the sender can no longer delete.
-- Replaces menu_counts() of 204 (+ "uploads"): run 205 again after 186 or 204.

-- ===== 1. TABLE =====
create table if not exists public.cert_uploads (
  id bigint generated always as identity primary key,
  student_id uuid not null references public.students(id) on delete cascade,
  profile_id uuid references public.profiles(id) on delete set null,          -- the account that sent it
  file_id uuid unique references public.files(id) on delete set null,
  kind text not null check (kind in ('nat', 'lang', 'ielts', 'sat')),
  subject text not null check (char_length(subject) between 2 and 80),
  level text check (level ~ '^(A\+|B\+|C\+|A|B|C|A1|A2|B1|B2|C1|C2)$'),
  result text check (result ~ '^\d{1,4}([.,]\d{1,2})?$'),
  cert_number text check (char_length(cert_number) <= 40),
  valid_from date not null,
  valid_to date,
  sent jsonb,                                                                   -- what the student wrote, if it was corrected
  status text not null default 'waiting' check (status in ('waiting', 'approved', 'returned')),
  review_note text check (char_length(review_note) <= 300),
  reviewed_by uuid references public.profiles(id) on delete set null,
  reviewed_at timestamptz,
  cert_id bigint references public.student_exam_certificates(id) on delete set null,
  created_at timestamptz not null default now(),
  check (valid_to is null or valid_to >= valid_from)
);
create index if not exists cert_uploads_student on public.cert_uploads (student_id);
create index if not exists cert_uploads_profile on public.cert_uploads (profile_id, created_at desc);
create index if not exists cert_uploads_waiting on public.cert_uploads (created_at) where status = 'waiting';

alter table public.cert_uploads enable row level security;
revoke all on public.cert_uploads from public, anon, authenticated;
grant select on public.cert_uploads to authenticated;                           -- every change goes through the functions below
drop policy if exists "cert uploads: own or admin" on public.cert_uploads;
create policy "cert uploads: own or admin" on public.cert_uploads for select to authenticated
  using ((profile_id = (select auth.uid()) and public.is_member()) or public.is_admin());

-- ===== 2. HELPERS =====
-- the school record of an account that may send certificates: a student who studies here or has graduated
create or replace function public.cu_student(p_user uuid)
returns uuid language sql stable security definer set search_path = '' as $$
  select s.id from public.students s join public.profiles p on p.id = s.profile_id
   where p.id = p_user and p.role = 'student' and s.status in ('studying', 'graduated') limit 1;
$$;
-- asked by the "files" function only: may this account upload, is the file in use, may this account open it
create or replace function public.cu_file(p_user uuid, p_file uuid)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'upload', public.cu_student(p_user) is not null
      and (select count(*) from public.files f where f.owner_id = p_user and f.purpose = 'cert-upload' and f.created_at > now() - interval '1 day') < 20,
    'used', exists (select 1 from public.cert_uploads u where u.file_id = p_file and u.status in ('waiting', 'approved')),
    'open', exists (select 1 from public.files f where f.id = p_file and f.owner_id = p_user)
      or exists (select 1 from public.profiles p where p.id = p_user and p.role = 'admin'));
$$;
revoke all on function public.cu_student(uuid), public.cu_file(uuid, uuid) from public, anon, authenticated;
grant execute on function public.cu_file(uuid, uuid) to service_role;

-- the details of a certificate, checked the same way for the student and the administrator
create or replace function public.cu_fields(p jsonb)
returns public.cert_uploads language plpgsql stable set search_path = '' as $$
declare r public.cert_uploads; today date := (now() at time zone 'Asia/Tashkent')::date;
begin
  r.kind := p ->> 'kind';
  if r.kind is null or r.kind not in ('nat', 'lang', 'ielts', 'sat') then raise exception 'cu: kind'; end if;
  r.subject := case r.kind when 'ielts' then 'Ingliz tili' when 'sat' then 'SAT' else left(nullif(trim(p ->> 'subject'), ''), 80) end;
  r.level := upper(nullif(trim(p ->> 'level'), ''));
  r.result := replace(nullif(trim(p ->> 'result'), ''), ',', '.');
  r.cert_number := left(nullif(regexp_replace(trim(coalesce(p ->> 'number', '')), '\s+', ' ', 'g'), ''), 40);
  begin
    r.valid_from := nullif(p ->> 'from', '')::date; r.valid_to := nullif(p ->> 'to', '')::date;
  exception when others then raise exception 'cu: date'; end;
  if r.subject is null or char_length(r.subject) < 2 then raise exception 'cu: subject'; end if;
  if r.valid_from is null or r.valid_from > today or r.valid_from < date '2015-01-01' or r.valid_to < r.valid_from then raise exception 'cu: date'; end if;
  if r.level is not null and r.level !~ (case r.kind when 'nat' then '^[ABC]\+?$' else '^[ABC][12]$' end) then raise exception 'cu: level'; end if;
  if r.kind = 'sat' then r.level := null; end if;
  if r.kind in ('nat', 'lang') and r.level is null then raise exception 'cu: level'; end if;
  if r.kind in ('ielts', 'sat') and r.result is null then raise exception 'cu: result'; end if;
  if r.result is not null then
    if r.result !~ '^\d{1,4}(\.\d{1,2})?$' then raise exception 'cu: result'; end if;
    if (r.kind = 'ielts' and (r.result::numeric > 9 or r.result::numeric * 2 <> trunc(r.result::numeric * 2)))
       or (r.kind = 'sat' and (r.result::numeric not between 400 and 1600 or r.result::numeric % 10 <> 0))
       or (r.kind in ('nat', 'lang') and r.result::numeric > 100) then raise exception 'cu: result'; end if;
  end if;
  return r;
end $$;
revoke all on function public.cu_fields(jsonb) from public, anon, authenticated;

-- ===== 3. THE STUDENT =====
-- p: {kind, subject, level, result, number, from, to}. A student id in p is ignored: the record comes from the account.
create or replace function public.cu_send(p_file uuid, p jsonb)
returns bigint language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); sid uuid := public.cu_student(me); r public.cert_uploads; new_id bigint; a record;
begin
  if sid is null then raise exception 'cu: not allowed'; end if;
  perform pg_advisory_xact_lock(hashtextextended('cu_send:' || me::text, 0));   -- two sends at once cannot pass the limit
  if (select count(*) from public.cert_uploads where profile_id = me and status = 'waiting') >= 10 then raise exception 'cu: too many'; end if;
  if not exists (select 1 from public.files f where f.id = p_file and f.owner_id = me and f.purpose = 'cert-upload'
                   and f.visibility = 'private' and f.status = 'ready')
     or exists (select 1 from public.cert_uploads where file_id = p_file) then raise exception 'cu: file'; end if;
  r := public.cu_fields(p);
  insert into public.cert_uploads (student_id, profile_id, file_id, kind, subject, level, result, cert_number, valid_from, valid_to)
  values (sid, me, p_file, r.kind, r.subject, r.level, r.result, r.cert_number, r.valid_from, r.valid_to) returning id into new_id;
  -- one quiet notice per administrator: no second one while the first is unread
  for a in select id from public.profiles where role = 'admin' loop
    if not exists (select 1 from public.notifications where user_id = a.id and kind = 'cert_up_new' and read_at is null) then
      insert into public.notifications (user_id, kind, title, link)
      values (a.id, 'cert_up_new', (select s.full_name from public.students s where s.id = sid), 'approvals.html');
    end if;
  end loop;
  return new_id;
end $$;

-- take back an upload that is not approved. Returns the file, which the page then deletes.
create or replace function public.cu_withdraw(p_id bigint)
returns uuid language plpgsql security definer set search_path = '' as $$
declare u public.cert_uploads;
begin
  select * into u from public.cert_uploads where id = p_id and profile_id = (select auth.uid()) for update;
  if not found or u.status = 'approved' then raise exception 'cu: not allowed'; end if;
  delete from public.cert_uploads where id = p_id;
  return u.file_id;
end $$;

-- ===== 4. THE ADMINISTRATOR =====
-- everything that waits (oldest first) and the last 30 answers, with who the sender is: the site lets people register with any email,
-- so the administrator sees the account beside the name
create or replace function public.cu_queue()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'cu: only an admin'; end if;
  return coalesce((select jsonb_agg(to_jsonb(u) || jsonb_build_object('student', s.full_name, 'class', c.name, 'student_status', s.status,
      'file_name', f.name, 'file_mime', f.mime, 'file_size', f.size, 'email', a.email, 'joined', p.created_at,
      'linked', s.profile_id is not null and s.profile_id is not distinct from u.profile_id,
      'reviewer', (select full_name from public.profiles where id = u.reviewed_by)) order by u.status = 'waiting' desc,
      case when u.status = 'waiting' then u.created_at end, u.reviewed_at desc)
    from (select * from public.cert_uploads where status = 'waiting'
          union all (select * from public.cert_uploads where status <> 'waiting' order by reviewed_at desc limit 30)) u
    join public.students s on s.id = u.student_id left join public.classes c on c.id = s.current_class_id
    left join public.files f on f.id = u.file_id left join public.profiles p on p.id = u.profile_id left join auth.users a on a.id = u.profile_id), '[]');
end $$;

-- p_ok false: returned with a reason. p_ok true: saved as a certificate, with the details in p (the administrator may have corrected them).
-- p_attach: an existing record of the same student without a file gets this file (only its empty fields are filled).
-- p_sure: the administrator has seen the warning that this certificate may already be in the portal.
create or replace function public.cu_review(p_id bigint, p_ok boolean, p jsonb default null, p_note text default null, p_attach bigint default null, p_sure boolean default false)
returns bigint language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); u public.cert_uploads; r public.cert_uploads; f public.files; cid bigint; old public.student_exam_certificates; was jsonb; ext text;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'cu: only an admin'; end if;
  select * into u from public.cert_uploads where id = p_id for update;
  if not found then raise exception 'cu: gone'; end if;
  if u.status <> 'waiting' then raise exception 'cu: already answered'; end if;

  if p_ok is not true then
    if char_length(trim(coalesce(p_note, ''))) < 3 then raise exception 'cu: write the reason'; end if;
    update public.cert_uploads set status = 'returned', review_note = left(trim(p_note), 300), reviewed_by = me, reviewed_at = now() where id = p_id;
    insert into public.notifications (user_id, kind, title, body, link)
      select u.profile_id, 'cert_up_back', u.subject, left(trim(p_note), 300), 'profile.html#certificates' where u.profile_id is not null;
    return null;
  end if;

  -- the account was taken off this student after the upload: it must not add to the record any more
  if not exists (select 1 from public.students where id = u.student_id and profile_id = u.profile_id) then raise exception 'cu: account'; end if;
  select * into f from public.files where id = u.file_id and purpose = 'cert-upload' and status = 'ready' for update;
  if not found then raise exception 'cu: file'; end if;
  r := public.cu_fields(p);
  if not coalesce(p_sure, false) and exists (select 1 from public.student_exam_certificates c where c.id is distinct from p_attach and (
        (r.cert_number is not null and replace(c.cert_number, ' ', '') = replace(r.cert_number, ' ', ''))
        or (c.student_id = u.student_id and c.subject = r.subject and c.valid_from = r.valid_from and (c.cert_type ~* 'ielts') = (r.kind = 'ielts')))) then
    raise exception 'cu: duplicate';
  end if;

  -- from now on it is a school file: the student can open the certificate, but not delete the file
  ext := lower(substring(f.name from '\.([A-Za-z0-9]{2,5})$'));
  update public.files set purpose = 'exam-certs', owner_id = me,
    name = left((select s.full_name from public.students s where s.id = u.student_id) || ' - ' || r.subject || ' ' || r.valid_from, 180) || coalesce('.' || ext, '') where id = f.id;

  if p_attach is not null then
    select * into old from public.student_exam_certificates where id = p_attach and student_id = u.student_id for update;
    if not found or old.file_id is not null or old.file_key is not null then raise exception 'cu: attach'; end if;
    update public.student_exam_certificates set file_id = f.id, valid_from = coalesce(valid_from, r.valid_from), valid_to = coalesce(valid_to, r.valid_to),
      cert_number = coalesce(nullif(cert_number, ''), r.cert_number), result = coalesce(nullif(result, ''), r.result), level = coalesce(nullif(level, ''), r.level) where id = p_attach;
    cid := p_attach;
  else
    insert into public.student_exam_certificates (student_id, cert_type, scope, subject, level, result, cert_number, valid_from, valid_to, issued_by, file_id, added_by)
    values (u.student_id,
      case r.kind when 'ielts' then 'IELTS (Academic)' when 'sat' then 'Digital Scholastic Assessment Test (Digital SAT)'
        when 'lang' then 'Chet tilini bilish darajasini aniqlash boʻyicha milliy sertifikat' else 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat' end,
      case when r.kind in ('ielts', 'sat') then 'international' else 'national' end, r.subject, r.level, r.result, r.cert_number, r.valid_from, r.valid_to,
      case r.kind when 'ielts' then 'British Council' when 'sat' then 'College Board (USA)' else 'Bilim va malakalarni baholash agentligi' end, f.id, me)
    returning id into cid;
  end if;

  was := jsonb_build_object('kind', u.kind, 'subject', u.subject, 'level', u.level, 'result', u.result, 'number', u.cert_number, 'from', u.valid_from, 'to', u.valid_to);
  update public.cert_uploads set status = 'approved', kind = r.kind, subject = r.subject, level = r.level, result = r.result, cert_number = r.cert_number,
    valid_from = r.valid_from, valid_to = r.valid_to, cert_id = cid, reviewed_by = me, reviewed_at = now(), review_note = nullif(left(trim(coalesce(p_note, '')), 300), ''),
    sent = case when was is distinct from jsonb_build_object('kind', r.kind, 'subject', r.subject, 'level', r.level, 'result', r.result, 'number', r.cert_number, 'from', r.valid_from, 'to', r.valid_to) then was end
   where id = p_id;
  insert into public.notifications (user_id, kind, title, link)
    select u.profile_id, 'cert_up_ok', r.subject, 'profile.html#certificates' where u.profile_id is not null;
  return cid;
end $$;

do $$ declare f text; begin
  foreach f in array array['cu_send(uuid,jsonb)', 'cu_withdraw(bigint)', 'cu_queue()', 'cu_review(bigint,boolean,jsonb,text,bigint,boolean)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;

-- ===== 5. THE NUMBER IN THE MENU (menu_counts of 204 + "uploads") =====
create or replace function public.menu_counts() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); adm boolean; desk boolean; mine text[]; res jsonb;
begin
  if me is null or not coalesce(public.is_staff(), false) then return '{}'::jsonb; end if;
  adm := coalesce(public.is_admin(), false); desk := coalesce(public.cert_desk_admin(), false); mine := public.abs_my_classes();
  select jsonb_build_object(
    'absence', (select count(*) from public.abs_requests a where a.status = 'New' and (public.abs_admin() or a.class = any (mine))),
    'portfolio', (select count(*) from public.portfolio_items i where i.status = 'waiting'
                   and (i.confirmer_id = me or public.portfolio_staff(i.student_id))),
    'certs', case when desk then (select count(*) from public.issued_certs c
                   where c.status = 'Draft' and c.deleted_at is null and c.stamp_req_at is not null) else 0 end,
    'tests', (select count(*) from public.tp_questions q where q.status = 'draft'
                   and (adm or exists (select 1 from public.tp_reviewers r where r.profile_id = me and r.subject = q.subject))),
    'reports', (select count(*) from public.staff_reports r where r.status = 'submitted'
                   and r.author_id is distinct from me and (r.reviewer_id = me or adm)),
    'accounts', case when adm then (select count(*) from public.profiles p where p.role = 'pending') else 0 end,
    'admission', case when adm then (select count(*) from public.ik_requests k where k.status = 'new') else 0 end,
    'guests', case when adm then (select count(*) from public.gx_accounts g where g.status = 'waiting') else 0 end,
    'reviews', case when adm then (select count(*) from public.rv_reviews v where v.status = 'new') else 0 end,
    'uploads', case when adm then (select count(*) from public.cert_uploads u where u.status = 'waiting') else 0 end) into res;
  return res;
end $$;
revoke all on function public.menu_counts() from public, anon;
grant execute on function public.menu_counts() to authenticated;
