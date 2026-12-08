-- 49: Letter desk, part 2 (portal letters.html). Safe to run twice. Needs 45-letters.sql.
--   * kinds of documents: teacher letter (as before), counsellor letter, transcript, school report. All of them get a
--     number, a QR code and the public check, like teacher letters. The website check now also says which kind it is.
--   * drafts written in the portal on the school letterhead (uni_letter_drafts). Only the writer and the counsellor
--     read them, never the student (the letter's text is confidential), so they are NOT columns of uni_letters.
--   * each staff member's own signature picture (letter_signatures), used only on their own documents.
--   * letter_teacher_load(): how many open requests each teacher has (numbers only), shown to students when they choose.

-- ===== 1. KINDS =====
alter table public.uni_letters add column if not exists kind text not null default 'teacher';
do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'uni_letters_kind_check') then
    alter table public.uni_letters add constraint uni_letters_kind_check
      check (kind in ('teacher', 'counselor', 'transcript', 'school_report'));
  end if;
end $$;

-- the guard from 45, plus: a kind never changes (except by the counsellor); "already asked" is per kind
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
    new.kind := coalesce(new.kind, 'teacher');
    if new.due_date is not null and new.due_date < public.letter_today() then raise exception 'the due date is in the past'; end if;
    if exists (select 1 from public.uni_letters l where l.student_id = new.student_id and l.teacher_id = new.teacher_id
                and l.kind = new.kind and l.status in ('requested', 'accepted')) then
      raise exception 'you have already asked this teacher';
    end if;
    select full_name into sname from public.students where id = new.student_id;
    perform public.task_notify(new.teacher_id, 'uni_letter_new',
      case when new.kind = 'teacher' then 'Usınıs xatı soralmaqta · Tavsiyanoma so‘ralmoqda: '
           else 'Hújjet soralmaqta · Hujjat so‘ralmoqda: ' end || coalesce(sname, ''),
      concat_ws(' · ', new.universities, case when new.due_date is not null then to_char(new.due_date, 'DD.MM.YYYY') end),
      'letters.html#l' || new.id);
    return new;
  end if;

  if new.student_id <> old.student_id or new.teacher_id <> old.teacher_id or new.created_at <> old.created_at then
    raise exception 'A request stays with its student and teacher';
  end if;
  if not fn then
    if new.kind <> old.kind and not counsel then raise exception 'The teacher cannot change the student''s request'; end if;
    if new.letter_file is distinct from old.letter_file or new.letter_no is distinct from old.letter_no
       or new.verify_code is distinct from old.verify_code or new.issued_at is distinct from old.issued_at
       or new.issued_by is distinct from old.issued_by or new.file_sha256 is distinct from old.file_sha256
       or new.file_pages is distinct from old.file_pages or new.revoked_at is distinct from old.revoked_at
       or new.revoke_note is distinct from old.revoke_note or new.verify_count <> old.verify_count
       or new.last_verified_at is distinct from old.last_verified_at then
      raise exception 'the letter file and its code change only through the letter desk';
    end if;
    if new.kind <> old.kind and old.verify_code is not null then raise exception 'the letter file and its code change only through the letter desk'; end if;
    if not is_teacher and not counsel then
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
    perform public.task_notify(p.id, 'uni_letter_' || new.status,
      case when new.kind = 'teacher' then 'Usınıs xatı · Tavsiyanoma: ' else 'Hújjet · Hujjat: ' end || coalesce(tname, ''),
      new.teacher_note, 'letters.html#l' || new.id)
      from public.students s join public.profiles p on p.id = s.profile_id where s.id = new.student_id;
  end if;
  new.updated_at := now();
  return new;
end $$;
drop trigger if exists uni_letter_guard on public.uni_letters;
create trigger uni_letter_guard before insert or update on public.uni_letters for each row execute function public.uni_letter_guard();

-- ===== 2. DRAFTS AND SIGNATURES =====
-- may this person write this letter? (the letter's teacher or the counsellor)
create or replace function public.letter_can_id(p_id bigint)
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.uni_letters l where l.id = p_id
                  and (l.teacher_id = (select auth.uid()) or public.can_counsel(l.student_id)));
$$;
revoke all on function public.letter_can_id(bigint) from public, anon;
grant execute on function public.letter_can_id(bigint) to authenticated;

-- body: the letter's text; data: the form of a transcript or school report (grades, ratings, …)
create table if not exists public.uni_letter_drafts (
  letter_id bigint primary key references public.uni_letters(id) on delete cascade,
  body text check (char_length(body) <= 20000),
  data jsonb not null default '{}'::jsonb check (jsonb_typeof(data) = 'object' and char_length(data::text) <= 30000),
  updated_by uuid default auth.uid() references public.profiles(id) on delete set null,
  updated_at timestamptz not null default now()
);
alter table public.uni_letter_drafts enable row level security;
drop policy if exists "letter drafts: writer" on public.uni_letter_drafts;
create policy "letter drafts: writer" on public.uni_letter_drafts for all to authenticated
  using (public.letter_can_id(letter_id)) with check (public.letter_can_id(letter_id));
revoke all on public.uni_letter_drafts from anon;
grant select, insert, update, delete on public.uni_letter_drafts to authenticated;

create or replace function public.uni_letter_draft_stamp()
returns trigger language plpgsql set search_path = '' as $$
begin new.updated_at := now(); new.updated_by := (select auth.uid()); return new; end $$;
drop trigger if exists uni_letter_draft_stamp on public.uni_letter_drafts;
create trigger uni_letter_draft_stamp before insert or update on public.uni_letter_drafts for each row execute function public.uni_letter_draft_stamp();

-- a staff member's signature picture (PNG/JPEG, small): only they read and change it
create table if not exists public.letter_signatures (
  profile_id uuid primary key default auth.uid() references public.profiles(id) on delete cascade,
  image text not null check (image ~ '^data:image/(png|jpeg);base64,[A-Za-z0-9+/=]+$' and char_length(image) <= 300000),
  title text check (char_length(title) <= 120),            -- job title printed under the name, e.g. "Mathematics teacher"
  updated_at timestamptz not null default now()
);
alter table public.letter_signatures enable row level security;
drop policy if exists "signatures: own" on public.letter_signatures;
create policy "signatures: own" on public.letter_signatures for all to authenticated
  using (profile_id = (select auth.uid()) and public.is_staff()) with check (profile_id = (select auth.uid()) and public.is_staff());
revoke all on public.letter_signatures from anon;
grant select, insert, update, delete on public.letter_signatures to authenticated;

-- ===== 3. HOW BUSY EACH TEACHER IS (numbers only, no names of students) =====
create or replace function public.letter_teacher_load()
returns table (teacher_id uuid, open int)
language sql stable security definer set search_path = '' as $$
  select l.teacher_id, count(*)::int from public.uni_letters l
   where l.status in ('requested', 'accepted') and l.revoked_at is null and public.is_member()
   group by l.teacher_id;
$$;
revoke all on function public.letter_teacher_load() from public, anon;
grant execute on function public.letter_teacher_load() to authenticated;

-- ===== 4. PUBLIC CHECK: now also says the kind =====
create or replace function public.letter_verify(p_code text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare c text := upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g')); r public.uni_letters; res jsonb;
begin
  if c !~ '^[A-HJ-NP-Z2-9]{12}$' then return jsonb_build_object('ok', true, 'status', 'invalid'); end if;
  select * into r from public.uni_letters where verify_code = c;
  if not found then return jsonb_build_object('ok', true, 'status', 'notfound'); end if;
  if r.letter_file is null then return jsonb_build_object('ok', true, 'status', 'pending', 'no', r.letter_no); end if;
  res := jsonb_build_object('no', r.letter_no, 'kind', r.kind,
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
