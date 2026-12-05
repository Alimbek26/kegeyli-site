-- 22 · Report builder (6 Dec 2026): staff write a report in the portal (title, date, text, photos), sign it with
-- their drawn signature and send it; the director or a deputy accepts it and their signature (and stamp) is added.
-- Accepted reports get a number + check code (same series as task reports, KQM-H-YYYY-NNNN) and a QR code.
-- A report is either part of a task (assignment_id: sending it hands in the task) or standalone (chosen reviewer).
-- The PDF is drawn in the browser from this record, so everything printed comes from here. Safe to run twice.

-- ---------- signatures ----------
create table if not exists public.staff_signatures (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  sig_data text check (sig_data ~ '^data:image/png;base64,[A-Za-z0-9+/=]+$' and char_length(sig_data) < 300000),
  stamp_data text check (stamp_data ~ '^data:image/(png|jpeg);base64,[A-Za-z0-9+/=]+$' and char_length(stamp_data) < 400000),
  updated_at timestamptz not null default now()
);
alter table public.staff_signatures enable row level security;
drop policy if exists "signatures: own" on public.staff_signatures;
create policy "signatures: own" on public.staff_signatures for select to authenticated
  using (profile_id = (select auth.uid()) or public.is_admin());
revoke all on public.staff_signatures from anon, authenticated;
grant select on public.staff_signatures to authenticated;

create or replace function public.my_signature_set(p_sig text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_staff() then raise exception 'Only staff can save a signature'; end if;
  insert into public.staff_signatures (profile_id, sig_data) values ((select auth.uid()), p_sig)
  on conflict (profile_id) do update set sig_data = excluded.sig_data, updated_at = now();
end $$;

-- The stamp image is set by an admin (only for people who accept reports)
create or replace function public.signature_stamp_set(p_profile uuid, p_stamp text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform public.require_admin();
  insert into public.staff_signatures (profile_id, stamp_data) values (p_profile, nullif(p_stamp, ''))
  on conflict (profile_id) do update set stamp_data = excluded.stamp_data, updated_at = now();
end $$;

-- ---------- reports ----------
create table if not exists public.staff_reports (
  id bigint generated always as identity primary key,
  assignment_id bigint unique references public.staff_task_assignees(id) on delete set null,
  title text not null check (char_length(trim(title)) between 3 and 200),
  report_date date not null default current_date,
  body jsonb not null default '[]'::jsonb check (jsonb_typeof(body) = 'array' and jsonb_array_length(body) <= 120),
  author_id uuid not null default auth.uid() references public.profiles(id),
  reviewer_id uuid references public.profiles(id),
  status text not null default 'draft' check (status in ('draft', 'submitted', 'returned', 'approved')),
  author_sig text,
  author_signed_at timestamptz,
  reviewer_sig text,
  reviewer_stamp text,
  reviewed_at timestamptz,
  review_note text check (char_length(review_note) <= 1000),
  report_no text unique,
  check_code text,
  content_sha256 text,
  year_id text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists staff_reports_author on public.staff_reports (author_id, status);
alter table public.staff_reports enable row level security;
drop policy if exists "reports: author, reviewer, managers" on public.staff_reports;
create policy "reports: author, reviewer, managers" on public.staff_reports for select to authenticated
  using (author_id = (select auth.uid()) or reviewer_id = (select auth.uid()) or public.can_assign_tasks());
revoke all on public.staff_reports from anon, authenticated;
grant select on public.staff_reports to authenticated;
drop trigger if exists staff_reports_audit on public.staff_reports;
create trigger staff_reports_audit after insert or update or delete on public.staff_reports
  for each row execute function public.audit_row();
drop trigger if exists staff_reports_touch on public.staff_reports;
create trigger staff_reports_touch before update on public.staff_reports
  for each row execute function public.touch_updated_at();

-- Blocks: [{t:'h'|'p'|'list', text}] or [{t:'photo', path:'r2:<id>', caption, name}] (photos only from the author's uploads)
create or replace function public.report_clean_body(p jsonb)
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(case when b ->> 't' = 'photo'
      then jsonb_strip_nulls(jsonb_build_object('t', 'photo', 'path', b ->> 'path', 'caption', left(b ->> 'caption', 300), 'name', left(b ->> 'name', 200)))
      else jsonb_build_object('t', b ->> 't', 'text', left(b ->> 'text', 8000)) end order by ord), '[]'::jsonb)
    from jsonb_array_elements(case when jsonb_typeof(p) = 'array' then p else '[]'::jsonb end) with ordinality as x(b, ord)
   where (b ->> 't' in ('h', 'p', 'list') and coalesce(trim(b ->> 'text'), '') <> '')
      or (b ->> 't' = 'photo' and b ->> 'path' ~ '^r2:[0-9a-f-]{36}$'
          and exists (select 1 from public.files f where f.id = substr(b ->> 'path', 4)::uuid and f.owner_id = (select auth.uid())));
$$;
revoke all on function public.report_clean_body(jsonb) from public, anon, authenticated;

-- People who can accept a standalone report (director, deputies, admins), not me
create or replace function public.report_reviewers()
returns table (id uuid, full_name text, job_title text)
language sql stable security definer set search_path = '' as $$
  select p.id, coalesce(t.full_name, p.full_name), t.position
    from public.profiles p left join public.teachers t on t.profile_id = p.id
   where p.id <> (select auth.uid()) and public.is_staff()
     and (t.task_level is not null or p.role = 'admin')
   order by case t.task_level when 'director' then 0 when 'deputy' then 1 else 2 end, 2;
$$;

-- Create or update a draft. A report for a task needs an open assignment of mine.
create or replace function public.report_save(p_id bigint, p_assignment bigint, p_title text, p_date date, p_body jsonb, p_reviewer uuid)
returns bigint language plpgsql security definer set search_path = '' as $$
declare r public.staff_reports; a public.staff_task_assignees; rid bigint;
begin
  if not public.is_staff() then raise exception 'Only staff can write reports'; end if;
  if p_id is null then
    if p_assignment is not null then
      select * into a from public.staff_task_assignees where id = p_assignment;
      if not found or a.assignee <> (select auth.uid()) or a.status not in ('assigned', 'accepted', 'returned') then
        raise exception 'This task is not open for your report';
      end if;
      select id into rid from public.staff_reports where assignment_id = p_assignment;
      if rid is not null then p_id := rid; end if;
    end if;
  end if;
  if p_id is null then
    insert into public.staff_reports (assignment_id, title, report_date, body, reviewer_id, year_id)
    values (p_assignment, trim(p_title), coalesce(p_date, current_date), public.report_clean_body(p_body),
            case when p_assignment is null then p_reviewer end,
            (select id from public.academic_years where is_current limit 1))
    returning id into rid;
    return rid;
  end if;
  select * into r from public.staff_reports where id = p_id for update;
  if not found or r.author_id <> (select auth.uid()) then raise exception 'Not found'; end if;
  if r.status not in ('draft', 'returned') then raise exception 'A sent report cannot be changed'; end if;
  -- photos already in the report stay even if they were checked earlier
  update public.staff_reports set title = trim(p_title), report_date = coalesce(p_date, report_date),
    body = public.report_clean_body(p_body), reviewer_id = case when assignment_id is null then p_reviewer else reviewer_id end
   where id = p_id;
  return p_id;
end $$;

-- Sign (snapshot of my signature) and send
create or replace function public.report_sign_send(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
declare r public.staff_reports; sig text; a public.staff_task_assignees; t public.staff_tasks;
begin
  select * into r from public.staff_reports where id = p_id for update;
  if not found or r.author_id <> (select auth.uid()) then raise exception 'Not found'; end if;
  if r.status not in ('draft', 'returned') then raise exception 'This report was already sent'; end if;
  if jsonb_array_length(r.body) = 0 then raise exception 'The report is empty'; end if;
  select sig_data into sig from public.staff_signatures where profile_id = (select auth.uid());
  if sig is null then raise exception 'Draw your signature first'; end if;
  if r.assignment_id is not null then
    select * into a from public.staff_task_assignees where id = r.assignment_id for update;
    if a.assignee <> (select auth.uid()) or a.status not in ('assigned', 'accepted', 'returned') then raise exception 'This task is not open for your report'; end if;
    select * into t from public.staff_tasks where id = a.task_id;
    if t.status <> 'open' then raise exception 'This task is closed'; end if;
    update public.staff_reports set status = 'submitted', author_sig = sig, author_signed_at = now(), reviewer_id = t.created_by where id = p_id;
    update public.staff_task_assignees set status = 'submitted', report_text = r.title, submitted_at = now(),
      accepted_at = coalesce(accepted_at, now()) where id = a.id;
    perform public.task_log(a.task_id, a.id, case when a.status = 'returned' then 'resubmitted' else 'submitted' end, null);
    perform public.task_notify(t.created_by, 'report_submitted', t.title, r.title, 'tasks.html#t' || t.id);
  else
    if r.reviewer_id is null or not exists (select 1 from public.profiles p left join public.teachers tt on tt.profile_id = p.id
        where p.id = r.reviewer_id and p.id <> (select auth.uid()) and (tt.task_level is not null or p.role = 'admin')) then
      raise exception 'Choose who accepts the report';
    end if;
    update public.staff_reports set status = 'submitted', author_sig = sig, author_signed_at = now() where id = p_id;
    perform public.task_notify(r.reviewer_id, 'report_submitted', r.title, null, 'reports.html#r' || p_id);
  end if;
end $$;

-- Accepting adds the reviewer's signature + stamp, number and check code. A task report is accepted
-- through task_review (same rules as the Tasks page); the trigger below copies the result here.
create or replace function public.report_finish(p_report bigint, p_approve boolean, p_note text, p_no text, p_code text)
returns void language plpgsql security definer set search_path = '' as $$
declare s public.staff_signatures;
begin
  if p_approve then
    select * into s from public.staff_signatures where profile_id = (select auth.uid());
    if s.sig_data is null then raise exception 'Draw your signature first'; end if;
    update public.staff_reports set status = 'approved', reviewer_id = (select auth.uid()), reviewer_sig = s.sig_data,
      reviewer_stamp = s.stamp_data, reviewed_at = now(), review_note = nullif(trim(coalesce(p_note, '')), ''),
      report_no = p_no, check_code = p_code,
      content_sha256 = encode(sha256(convert_to(title || '|' || report_date || '|' || body::text, 'UTF8')), 'hex')
     where id = p_report;
  else
    update public.staff_reports set status = 'returned', review_note = trim(p_note), reviewed_at = now() where id = p_report;
  end if;
end $$;
revoke all on function public.report_finish(bigint, boolean, text, text, text) from public, anon, authenticated;

create or replace function public.staff_assignment_report_sync()
returns trigger language plpgsql security definer set search_path = '' as $$
declare rid bigint;
begin
  if new.status is not distinct from old.status then return new; end if;
  select id into rid from public.staff_reports where assignment_id = new.id and status = 'submitted';
  if rid is null then return new; end if;
  if new.status = 'approved' then perform public.report_finish(rid, true, new.review_note, new.report_no, new.check_code);
  elsif new.status = 'returned' then perform public.report_finish(rid, false, new.review_note, null, null);
  end if;
  return new;
end $$;
drop trigger if exists staff_assignment_report_sync on public.staff_task_assignees;
create trigger staff_assignment_report_sync after update of status on public.staff_task_assignees
  for each row execute function public.staff_assignment_report_sync();

create or replace function public.report_review(p_id bigint, p_approve boolean, p_note text)
returns text language plpgsql security definer set search_path = '' as $$
declare r public.staff_reports; no text; code text; alphabet constant text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
begin
  select * into r from public.staff_reports where id = p_id for update;
  if not found then raise exception 'Not found'; end if;
  if r.status <> 'submitted' then raise exception 'There is no sent report to review'; end if;
  if r.assignment_id is not null then
    return public.task_review(r.assignment_id, p_approve, p_note);   -- the trigger finishes the report
  end if;
  if not (r.reviewer_id = (select auth.uid()) or public.is_admin()) then raise exception 'Only the chosen reviewer can accept this report'; end if;
  if r.author_id = (select auth.uid()) then raise exception 'You cannot accept your own report'; end if;
  if not p_approve and coalesce(trim(p_note), '') = '' then raise exception 'Write what needs to be changed'; end if;
  if p_approve then
    no := 'KQM-H-' || extract(year from now())::int || '-' || lpad(nextval('public.staff_report_seq')::text, 4, '0');
    code := (select string_agg(substr(alphabet, 1 + (get_byte(b, i) % 32), 1), '')
               from (select decode(replace(gen_random_uuid()::text, '-', ''), 'hex') b) x, generate_series(0, 5) i);
  end if;
  perform public.report_finish(p_id, p_approve, p_note, no, code);
  perform public.task_notify(r.author_id, case when p_approve then 'report_approved' else 'report_returned' end,
    r.title, coalesce(no, p_note), 'reports.html#r' || p_id);
  return no;
end $$;

-- ---------- public check: task reports (sql/20) and documents ----------
create or replace function public.verify_staff_report(p_no text, p_code text)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare r record; d record;
begin
  select a.report_no, a.check_code, a.submitted_at, a.reviewed_at, a.report_files,
         t.title, t.category, t.created_at, t.due_at,
         coalesce(ta.full_name, pa.full_name) as staff_name, ta.position as staff_position,
         coalesce(tr.full_name, pr.full_name) as reviewer_name, tr.position as reviewer_position
    into r
    from public.staff_task_assignees a
    join public.staff_tasks t on t.id = a.task_id
    join public.profiles pa on pa.id = a.assignee left join public.teachers ta on ta.profile_id = a.assignee
    left join public.profiles pr on pr.id = a.reviewed_by left join public.teachers tr on tr.profile_id = a.reviewed_by
   where a.report_no = upper(trim(p_no)) and a.status = 'approved';
  select s.report_no, s.check_code, s.title, s.report_date, s.author_signed_at, s.reviewed_at, s.content_sha256,
         coalesce(ta.full_name, pa.full_name) as staff_name, ta.position as staff_position,
         coalesce(tr.full_name, pr.full_name) as reviewer_name, tr.position as reviewer_position
    into d
    from public.staff_reports s
    join public.profiles pa on pa.id = s.author_id left join public.teachers ta on ta.profile_id = s.author_id
    left join public.profiles pr on pr.id = s.reviewer_id left join public.teachers tr on tr.profile_id = s.reviewer_id
   where s.report_no = upper(trim(p_no)) and s.status = 'approved';
  if r.report_no is null and d.report_no is null then return jsonb_build_object('result', 'not_found'); end if;
  if upper(trim(coalesce(p_code, ''))) <> coalesce(r.check_code, d.check_code) then return jsonb_build_object('result', 'bad_code'); end if;
  if r.report_no is not null then
    return jsonb_build_object('result', 'valid', 'report_no', r.report_no, 'title', r.title, 'category', r.category,
      'staff_name', r.staff_name, 'staff_position', r.staff_position,
      'reviewer_name', r.reviewer_name, 'reviewer_position', r.reviewer_position,
      'given_on', r.created_at, 'due_at', r.due_at, 'submitted_at', r.submitted_at, 'accepted_at', r.reviewed_at,
      'signed', d.report_no is not null, 'report_date', d.report_date, 'content_sha256', d.content_sha256,
      'files', (select coalesce(jsonb_agg(jsonb_build_object('name', f ->> 'name', 'size', f -> 'size', 'sha256', f ->> 'sha256')), '[]'::jsonb)
                  from jsonb_array_elements(r.report_files) f));
  end if;
  return jsonb_build_object('result', 'valid', 'kind', 'document', 'report_no', d.report_no, 'title', d.title, 'category', 'document',
    'staff_name', d.staff_name, 'staff_position', d.staff_position, 'reviewer_name', d.reviewer_name, 'reviewer_position', d.reviewer_position,
    'report_date', d.report_date, 'submitted_at', d.author_signed_at, 'accepted_at', d.reviewed_at, 'signed', true,
    'content_sha256', d.content_sha256, 'files', '[]'::jsonb);
end $$;

revoke all on function public.my_signature_set(text), public.signature_stamp_set(uuid, text), public.report_reviewers(),
  public.report_save(bigint, bigint, text, date, jsonb, uuid), public.report_sign_send(bigint), public.report_review(bigint, boolean, text)
  from public, anon;
grant execute on function public.my_signature_set(text), public.signature_stamp_set(uuid, text), public.report_reviewers(),
  public.report_save(bigint, bigint, text, date, jsonb, uuid), public.report_sign_send(bigint), public.report_review(bigint, boolean, text)
  to authenticated;
grant execute on function public.verify_staff_report(text, text) to anon, authenticated;
