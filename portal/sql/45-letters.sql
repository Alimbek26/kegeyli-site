-- 45: Recommendation letter desk (portal letters.html). Safe to run twice. Needs 06, 20 (task_notify), 27 (uni_letters).
-- Builds on the letter requests from 27 (same table, nothing is lost) and adds:
--   * a richer request: which applications it is for, how the teacher knows the student, a guided "brag sheet";
--   * a letter number (KQM-RL-2026-0001) and a 12-letter check code for every uploaded letter; the portal stamps
--     a QR code with that code onto the PDF, and anyone can check it on the website (kegeyliqm.uz/verify/letter/)
--     with letter_verify(): only names, dates and the file fingerprint are shown, never the letter's text;
--   * the SHA-256 fingerprint of the stamped PDF, so a university can drop the file on the page and see it is unchanged;
--   * "withdraw" (the letter then shows as withdrawn), "sent" date and note, reminders to teachers, a counter of checks.
-- Who: the student asks (and may edit while the request is "requested"); the teacher answers, uploads, marks sent;
--      the counsellor (admin or the class's head teacher, can_counsel) sees and manages all letters of their students.
-- Confidential: the student never opens the letter file (the files function lets only staff and the uploader read it).

-- ===== 1. MORE COLUMNS ON uni_letters =====
alter table public.uni_letters add column if not exists application_ids bigint[] not null default '{}';
alter table public.uni_letters add column if not exists relationship text;
alter table public.uni_letters add column if not exists brag jsonb not null default '{}'::jsonb;
alter table public.uni_letters add column if not exists waived boolean not null default true;
alter table public.uni_letters add column if not exists letter_no text;
alter table public.uni_letters add column if not exists verify_code text;
alter table public.uni_letters add column if not exists issued_at timestamptz;
alter table public.uni_letters add column if not exists issued_by uuid references public.profiles(id) on delete set null;
alter table public.uni_letters add column if not exists file_sha256 text;
alter table public.uni_letters add column if not exists file_pages int;
alter table public.uni_letters add column if not exists revoked_at timestamptz;
alter table public.uni_letters add column if not exists revoke_note text;
alter table public.uni_letters add column if not exists sent_on date;
alter table public.uni_letters add column if not exists sent_note text;
alter table public.uni_letters add column if not exists reminded_on date;
alter table public.uni_letters add column if not exists verify_count int not null default 0;
alter table public.uni_letters add column if not exists last_verified_at timestamptz;

do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'uni_letters_x_checks') then
    alter table public.uni_letters add constraint uni_letters_x_checks check (
      cardinality(application_ids) <= 20
      and (relationship is null or char_length(relationship) <= 300)
      and jsonb_typeof(brag) = 'object' and char_length(brag::text) <= 9000
      and (letter_no is null or letter_no ~ '^KQM-RL-\d{4}-\d{4}$')
      and (verify_code is null or verify_code ~ '^[A-HJ-NP-Z2-9]{12}$')
      and (file_sha256 is null or file_sha256 ~ '^[0-9a-f]{64}$')
      and (file_pages is null or file_pages between 1 and 60)
      and (revoke_note is null or char_length(revoke_note) <= 300)
      and (sent_note is null or char_length(sent_note) <= 300));
  end if;
end $$;
create unique index if not exists uni_letters_code on public.uni_letters (verify_code) where verify_code is not null;
create unique index if not exists uni_letters_no on public.uni_letters (letter_no) where letter_no is not null;
create index if not exists uni_letters_student on public.uni_letters (student_id);
create index if not exists uni_letters_due on public.uni_letters (due_date) where status in ('requested', 'accepted');

-- letter numbers: one counter per year (nobody reads it from the portal)
create table if not exists public.uni_letter_counter (year int primary key, n int not null default 0);
alter table public.uni_letter_counter enable row level security;
revoke all on public.uni_letter_counter from public, anon, authenticated;

create or replace function public.letter_today()
returns date language sql stable set search_path = '' as $$ select (now() at time zone 'Asia/Tashkent')::date $$;
grant execute on function public.letter_today() to authenticated;

-- ===== 2. WHO MAY CHANGE WHAT (replaces the guard from 27) =====
-- Number, code, file, fingerprint and "withdrawn" change only through the functions below (flag kqm.letter_fn).
create or replace function public.uni_letter_guard()
returns trigger language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid());
        counsel boolean := public.can_counsel(new.student_id);
        is_teacher boolean := new.teacher_id = me;
        fn boolean := coalesce(current_setting('kqm.letter_fn', true), '') = '1';
        sname text; tname text;
begin
  if tg_op = 'INSERT' then
    new.status := 'requested'; new.letter_file := null; new.teacher_note := null;
    new.letter_no := null; new.verify_code := null; new.issued_at := null; new.issued_by := null;
    new.file_sha256 := null; new.file_pages := null; new.revoked_at := null; new.revoke_note := null;
    new.sent_on := null; new.sent_note := null; new.reminded_on := null; new.verify_count := 0; new.last_verified_at := null;
    if new.due_date is not null and new.due_date < public.letter_today() then raise exception 'the due date is in the past'; end if;
    if exists (select 1 from public.uni_letters l where l.student_id = new.student_id and l.teacher_id = new.teacher_id
                and l.status in ('requested', 'accepted')) then
      raise exception 'you have already asked this teacher';
    end if;
    select full_name into sname from public.students where id = new.student_id;
    perform public.task_notify(new.teacher_id, 'uni_letter_new',
      'Usınıs xatı soralmaqta · Tavsiyanoma so‘ralmoqda: ' || coalesce(sname, ''),
      concat_ws(' · ', new.universities, case when new.due_date is not null then to_char(new.due_date, 'DD.MM.YYYY') end),
      'letters.html#l' || new.id);
    return new;
  end if;

  if new.student_id <> old.student_id or new.teacher_id <> old.teacher_id or new.created_at <> old.created_at then
    raise exception 'A request stays with its student and teacher';
  end if;
  if not fn then
    if new.letter_file is distinct from old.letter_file or new.letter_no is distinct from old.letter_no
       or new.verify_code is distinct from old.verify_code or new.issued_at is distinct from old.issued_at
       or new.issued_by is distinct from old.issued_by or new.file_sha256 is distinct from old.file_sha256
       or new.file_pages is distinct from old.file_pages or new.revoked_at is distinct from old.revoked_at
       or new.revoke_note is distinct from old.revoke_note or new.verify_count <> old.verify_count
       or new.last_verified_at is distinct from old.last_verified_at then
      raise exception 'the letter file and its code change only through the letter desk';
    end if;
    if not is_teacher and not counsel then
      -- the student: only the request, and only while it waits for an answer
      if old.status <> 'requested' or new.status <> old.status or new.teacher_note is distinct from old.teacher_note
         or new.sent_on is distinct from old.sent_on or new.sent_note is distinct from old.sent_note
         or new.reminded_on is distinct from old.reminded_on then
        raise exception 'Only the teacher can answer this request';
      end if;
    elsif is_teacher and not counsel then
      if new.universities is distinct from old.universities or new.message is distinct from old.message
         or new.due_date is distinct from old.due_date or new.application_ids is distinct from old.application_ids
         or new.relationship is distinct from old.relationship or new.brag is distinct from old.brag
         or new.waived is distinct from old.waived or new.reminded_on is distinct from old.reminded_on then
        raise exception 'The teacher cannot change the student''s request';
      end if;
    end if;
    if new.status <> old.status then
      if old.revoked_at is not null then raise exception 'this letter is withdrawn'; end if;
      if new.status in ('written', 'sent') and new.letter_file is null then raise exception 'upload the letter first'; end if;
      if new.status = 'declined' and coalesce(trim(new.teacher_note), '') = '' then raise exception 'write a short reason'; end if;
      if old.status in ('written', 'sent') and new.status not in ('written', 'sent') and not counsel then
        raise exception 'a written letter cannot go back';
      end if;
    end if;
  end if;

  if new.status = 'sent' and new.sent_on is null then new.sent_on := public.letter_today(); end if;
  if new.status <> 'sent' and old.status = 'sent' then new.sent_on := null; end if;
  if new.status <> old.status then
    select coalesce(t.full_name, pr.full_name) into tname
      from public.profiles pr left join public.teachers t on t.profile_id = pr.id where pr.id = new.teacher_id;
    perform public.task_notify(p.id, 'uni_letter_' || new.status, 'Usınıs xatı · Tavsiyanoma: ' || coalesce(tname, ''),
      new.teacher_note, 'letters.html#l' || new.id)
      from public.students s join public.profiles p on p.id = s.profile_id where s.id = new.student_id;
  end if;
  new.updated_at := now();
  return new;
end $$;
drop trigger if exists uni_letter_guard on public.uni_letters;
create trigger uni_letter_guard before insert or update on public.uni_letters for each row execute function public.uni_letter_guard();

-- An issued letter (it has a code and a file) is never deleted, so its QR code keeps answering: withdraw it instead.
create or replace function public.uni_letter_keep()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if old.verify_code is not null and old.letter_file is not null then
    raise exception 'an issued letter cannot be deleted: withdraw it instead';
  end if;
  return old;
end $$;
drop trigger if exists uni_letter_keep on public.uni_letters;
create trigger uni_letter_keep before delete on public.uni_letters for each row execute function public.uni_letter_keep();

-- ===== 3. THE LETTER DESK =====
create or replace function public.letter_can(r public.uni_letters)
returns boolean language sql stable security definer set search_path = '' as $$
  select r.teacher_id = (select auth.uid()) or public.can_counsel(r.student_id);
$$;
revoke all on function public.letter_can(public.uni_letters) from public, anon, authenticated;

-- 12 letters and digits without 0 O 1 I; 32 signs = 60 random bits
create or replace function public.letter_new_code()
returns text language plpgsql volatile set search_path = '' as $$
declare a text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; b bytea; c text; idx int[] := array[0,1,2,3,4,5,10,11,12,13,14,15];
begin
  loop
    b := uuid_send(gen_random_uuid()); c := '';
    for i in 1..12 loop c := c || substr(a, (get_byte(b, idx[i]) % 32) + 1, 1); end loop;
    exit when not exists (select 1 from public.uni_letters where verify_code = c);
  end loop;
  return c;
end $$;
revoke all on function public.letter_new_code() from public, anon, authenticated;

-- Step 1 of uploading: give the letter its number and check code (kept if it already has them).
-- Returns what the portal prints next to the QR code.
create or replace function public.letter_issue(p_id bigint)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare r public.uni_letters; y int := extract(year from public.letter_today()); k int;
begin
  select * into r from public.uni_letters where id = p_id for update;
  if not found then raise exception 'letter not found'; end if;
  if not public.letter_can(r) then raise exception 'only the teacher or the counsellor'; end if;
  if r.status = 'declined' then raise exception 'this request was declined'; end if;
  if r.revoked_at is not null then raise exception 'this letter is withdrawn'; end if;
  if r.verify_code is null then
    insert into public.uni_letter_counter as c (year, n) values (y, 1)
      on conflict (year) do update set n = c.n + 1 returning n into k;
    perform set_config('kqm.letter_fn', '1', true);
    update public.uni_letters set letter_no = 'KQM-RL-' || y || '-' || lpad(k::text, 4, '0'), verify_code = public.letter_new_code()
     where id = p_id returning * into r;
    perform set_config('kqm.letter_fn', '', true);
  end if;
  return jsonb_build_object('no', r.letter_no, 'code', r.verify_code,
    'student', (select full_name from public.students where id = r.student_id),
    'teacher', (select coalesce(t.full_name, p.full_name) from public.profiles p left join public.teachers t on t.profile_id = p.id where p.id = r.teacher_id));
end $$;
revoke all on function public.letter_issue(bigint) from public, anon;
grant execute on function public.letter_issue(bigint) to authenticated;

-- Step 2: save the stamped PDF (already uploaded through the files function) with its fingerprint and page count.
-- Returns the previous file (so the page can remove it), or null.
create or replace function public.letter_attach(p_id bigint, p_file text, p_sha text, p_pages int)
returns text language plpgsql volatile security definer set search_path = '' as $$
declare r public.uni_letters; old_file text;
begin
  select * into r from public.uni_letters where id = p_id for update;
  if not found then raise exception 'letter not found'; end if;
  if not public.letter_can(r) then raise exception 'only the teacher or the counsellor'; end if;
  if r.verify_code is null then raise exception 'issue the letter first'; end if;
  if r.revoked_at is not null then raise exception 'this letter is withdrawn'; end if;
  if r.status = 'declined' then raise exception 'this request was declined'; end if;
  if coalesce(p_file, '') !~ '^r2:[0-9a-f-]{36}$' then raise exception 'bad file'; end if;
  if coalesce(p_sha, '') !~ '^[0-9a-f]{64}$' then raise exception 'bad fingerprint'; end if;
  old_file := r.letter_file;
  perform set_config('kqm.letter_fn', '1', true);
  update public.uni_letters set letter_file = p_file, file_sha256 = p_sha, file_pages = least(greatest(coalesce(p_pages, 1), 1), 60),
         issued_at = now(), issued_by = (select auth.uid()),
         status = case when status in ('requested', 'accepted') then 'written' else status end
   where id = p_id;
  perform set_config('kqm.letter_fn', '', true);
  return case when old_file is distinct from p_file then old_file end;
end $$;
revoke all on function public.letter_attach(bigint, text, text, int) from public, anon;
grant execute on function public.letter_attach(bigint, text, text, int) to authenticated;

-- Withdraw a letter (its QR code then says "withdrawn"), or bring it back (p_undo).
create or replace function public.letter_revoke(p_id bigint, p_note text, p_undo boolean default false)
returns void language plpgsql volatile security definer set search_path = '' as $$
declare r public.uni_letters;
begin
  select * into r from public.uni_letters where id = p_id for update;
  if not found then raise exception 'letter not found'; end if;
  if not public.letter_can(r) then raise exception 'only the teacher or the counsellor'; end if;
  if r.verify_code is null or r.letter_file is null then raise exception 'there is no issued letter yet'; end if;
  if not p_undo and char_length(trim(coalesce(p_note, ''))) < 3 then raise exception 'write a short reason'; end if;
  perform set_config('kqm.letter_fn', '1', true);
  update public.uni_letters set revoked_at = case when p_undo then null else now() end,
         revoke_note = case when p_undo then null else left(trim(p_note), 300) end where id = p_id;
  perform set_config('kqm.letter_fn', '', true);
end $$;
revoke all on function public.letter_revoke(bigint, text, boolean) from public, anon;
grant execute on function public.letter_revoke(bigint, text, boolean) to authenticated;

-- Counsellor: nudge the teacher (once a day per letter)
create or replace function public.letter_remind(p_id bigint)
returns void language plpgsql volatile security definer set search_path = '' as $$
declare r public.uni_letters;
begin
  select * into r from public.uni_letters where id = p_id for update;
  if not found then raise exception 'letter not found'; end if;
  if not public.can_counsel(r.student_id) then raise exception 'only the counsellor'; end if;
  if r.status not in ('requested', 'accepted') then raise exception 'nothing to remind about'; end if;
  if r.reminded_on = public.letter_today() then raise exception 'already reminded today'; end if;
  perform public.task_notify(r.teacher_id, 'uni_letter_due',
    '⏰ Usınıs xatı · Tavsiyanoma: ' || coalesce((select full_name from public.students where id = r.student_id), ''),
    case when r.due_date is not null then to_char(r.due_date, 'DD.MM.YYYY') end, 'letters.html#l' || r.id);
  perform set_config('kqm.letter_fn', '1', true);
  update public.uni_letters set reminded_on = public.letter_today() where id = p_id;
  perform set_config('kqm.letter_fn', '', true);
end $$;
revoke all on function public.letter_remind(bigint) from public, anon;
grant execute on function public.letter_remind(bigint) to authenticated;

-- What the teacher needs to write: the student's class and the applications this letter is for
-- (a teacher cannot read uni_applications directly).
create or replace function public.letter_context(p_id bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare r public.uni_letters;
begin
  select * into r from public.uni_letters where id = p_id;
  if not found or not public.letter_can(r) then raise exception 'only the teacher or the counsellor'; end if;
  return jsonb_build_object(
    'class', (select c.name from public.students s left join public.classes c on c.id = s.current_class_id where s.id = r.student_id),
    'apps', coalesce((select jsonb_agg(jsonb_build_object('uni', u.name, 'country', u.country, 'program', a.program,
                       'round', a.round, 'deadline', a.deadline, 'year', a.intake_year) order by a.deadline nulls last)
                       from public.uni_applications a join public.universities u on u.id = a.university_id
                      where a.student_id = r.student_id
                        and (a.id = any (r.application_ids) or (cardinality(r.application_ids) = 0 and a.stage in ('considering', 'preparing')))),
                     '[]'::jsonb),
    'others', (select count(*) from public.uni_letters l where l.student_id = r.student_id and l.id <> r.id and l.status <> 'declined'));
end $$;
revoke all on function public.letter_context(bigint) from public, anon;
grant execute on function public.letter_context(bigint) to authenticated;

-- ===== 4. PUBLIC CHECK (website verify/letter/) =====
-- Only: number, student and teacher names, teacher's job, date, pages, fingerprint, withdrawn or not. Never the text,
-- the universities or anyone's notes. 60-bit codes cannot be guessed, so no try limit is needed.
create or replace function public.letter_verify(p_code text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare c text := upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g')); r public.uni_letters; res jsonb;
begin
  if c !~ '^[A-HJ-NP-Z2-9]{12}$' then return jsonb_build_object('ok', true, 'status', 'invalid'); end if;
  select * into r from public.uni_letters where verify_code = c;
  if not found then return jsonb_build_object('ok', true, 'status', 'notfound'); end if;
  if r.letter_file is null then return jsonb_build_object('ok', true, 'status', 'pending', 'no', r.letter_no); end if;
  res := jsonb_build_object('no', r.letter_no,
    'student', (select full_name from public.students where id = r.student_id),
    'teacher', (select coalesce(t.full_name, p.full_name) from public.profiles p left join public.teachers t on t.profile_id = p.id where p.id = r.teacher_id),
    'job', (select coalesce(nullif(t.position, ''), t.subject) from public.teachers t where t.profile_id = r.teacher_id),
    'issued', to_char(r.issued_at at time zone 'Asia/Tashkent', 'YYYY-MM-DD'),
    'pages', r.file_pages, 'sha', r.file_sha256);
  if r.revoked_at is not null then res := res || jsonb_build_object('revoked', to_char(r.revoked_at at time zone 'Asia/Tashkent', 'YYYY-MM-DD')); end if;
  perform set_config('kqm.letter_fn', '1', true);
  update public.uni_letters set verify_count = verify_count + 1, last_verified_at = now() where id = r.id;
  perform set_config('kqm.letter_fn', '', true);
  return jsonb_build_object('ok', true, 'status', case when r.revoked_at is null then 'valid' else 'revoked' end, 'letter', res);
end $$;
revoke all on function public.letter_verify(text) from public;
grant execute on function public.letter_verify(text) to anon, authenticated;

-- ===== 5. DAILY REMINDERS =====
-- To the teacher 7, 3 and 1 day before the due date, on the day, and the day after (then also to the admins).
create or replace function public.uni_letter_reminders()
returns int language plpgsql security definer set search_path = '' as $$
declare n int := 0; r record; d int; today date := public.letter_today();
begin
  perform set_config('kqm.letter_fn', '1', true);
  for r in
    select l.id, l.teacher_id, l.due_date, s.full_name from public.uni_letters l join public.students s on s.id = l.student_id
     where l.status in ('requested', 'accepted') and l.due_date - today in (7, 3, 1, 0, -1)
       and l.reminded_on is distinct from today
  loop
    d := r.due_date - today;
    insert into public.notifications (user_id, kind, title, body, link)
    select x.uid, 'uni_letter_due',
           case when d < 0 then '⚠️ ' else '⏰ ' end || 'Usınıs xatı · Tavsiyanoma: ' || r.full_name,
           to_char(r.due_date, 'DD.MM.YYYY') || case when d > 0 then ' · ' || d || ' kún · kun' else '' end,
           'letters.html#l' || r.id
      from (select r.teacher_id uid union select p.id from public.profiles p where d < 0 and p.role = 'admin') x;
    update public.uni_letters set reminded_on = today where id = r.id;
    n := n + 1;
  end loop;
  perform set_config('kqm.letter_fn', '', true);
  return n;
end $$;
revoke all on function public.uni_letter_reminders() from public, anon, authenticated;

do $$
begin
  begin
    create extension if not exists pg_cron;
  exception when others then raise notice 'pg_cron not available here: letter reminders not scheduled';
  end;
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'letter-reminders';
    perform cron.schedule('letter-reminders', '20 4 * * *', 'select public.uni_letter_reminders()');   -- 09:20 Tashkent
  end if;
end $$;
