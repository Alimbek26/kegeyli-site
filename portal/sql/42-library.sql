-- 42: school library in the portal (library.html). Safe to run twice. Needs 01, 03 (is_member), 06 (students,
-- classes), 20 (notifications).
-- Who does what:
--   librarian (a teacher account added by the admin, table library_staff) and the admin: add / edit / import books,
--     give books out, take them back, extend, mark lost, answer requests, see every loan;
--   every member (students, teachers): search the catalogue, see how many copies are free, ask for a book (request),
--     see their own loans;
--   website visitors (no account): lib_public_list() only, titles and free copies, never who has a book.
-- Loans and requests are written only through the functions below (they check free copies and send notices).
-- A book is one title with N copies; "free" = copies - books given out and not yet back.

-- ===== 1. TABLES =====
create table if not exists public.library_staff (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  added_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);

create table if not exists public.library_books (
  id bigint generated always as identity primary key,
  title text not null check (char_length(trim(title)) between 1 and 300),
  author text check (char_length(author) <= 200),
  isbn text check (char_length(isbn) <= 20),
  publisher text check (char_length(publisher) <= 200),
  pub_year int check (pub_year between 1800 and 2100),
  lang text not null default 'uz' check (lang in ('kaa', 'uz', 'ru', 'en', 'other')),
  category text check (char_length(category) <= 60),       -- textbook, fiction, science, dictionary...
  grade text check (char_length(grade) <= 20),              -- "5", "10-11", empty = everyone
  shelf text check (char_length(shelf) <= 40),
  inv_no text check (char_length(inv_no) <= 200),           -- inventory numbers, as written in the library book
  copies int not null default 1 check (copies between 0 and 9999),
  description text check (char_length(description) <= 2000),
  cover_url text check (cover_url ~ '^https://'),
  archived boolean not null default false,                  -- written off: hidden from the catalogue, history kept
  import_key text unique,                                   -- lets one import file run twice without doubles
  created_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists library_books_title on public.library_books (lower(title));

create table if not exists public.library_loans (
  id bigint generated always as identity primary key,
  book_id bigint not null references public.library_books(id) on delete restrict,
  student_id uuid references public.students(id) on delete set null,     -- a pupil from the school records
  profile_id uuid references public.profiles(id) on delete set null,     -- a teacher / staff member with an account
  borrower_name text not null check (char_length(trim(borrower_name)) between 2 and 120),   -- kept as written then
  borrower_class text check (char_length(borrower_class) <= 20),
  issued_on date not null,
  due_on date not null,
  returned_on date,
  status text not null default 'out' check (status in ('out', 'returned', 'lost')),
  note text check (char_length(note) <= 300),
  reminded_on date,                                         -- last "please bring the book back" notice
  issued_by uuid references public.profiles(id) on delete set null,
  closed_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  check (due_on >= issued_on),
  check ((status = 'out') = (returned_on is null))
);
create index if not exists library_loans_book on public.library_loans (book_id) where status = 'out';
create index if not exists library_loans_student on public.library_loans (student_id);
create index if not exists library_loans_profile on public.library_loans (profile_id);

create table if not exists public.library_requests (
  id bigint generated always as identity primary key,
  book_id bigint not null references public.library_books(id) on delete cascade,
  profile_id uuid not null references public.profiles(id) on delete cascade,
  status text not null default 'waiting' check (status in ('waiting', 'ready', 'done', 'cancelled', 'declined')),
  note text check (char_length(note) <= 300),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists library_requests_open on public.library_requests (book_id, profile_id) where status in ('waiting', 'ready');

-- ===== 2. HELPERS =====
create or replace function public.lib_today()
returns date language sql stable set search_path = '' as $$ select (now() at time zone 'Asia/Tashkent')::date $$;

create or replace function public.lib_is_librarian()
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_admin() or exists (select 1 from public.library_staff l join public.profiles p on p.id = l.profile_id
    where l.profile_id = (select auth.uid()) and p.role in ('teacher', 'admin'));
$$;
-- the pupil record of the person who is logged in (null for teachers)
create or replace function public.lib_my_student()
returns uuid language sql stable security definer set search_path = '' as $$
  select id from public.students where profile_id = (select auth.uid()) limit 1;
$$;
-- the portal account that should get notices about a loan
create or replace function public.lib_loan_person(l public.library_loans)
returns uuid language sql stable security definer set search_path = '' as $$
  select coalesce(l.profile_id, (select s.profile_id from public.students s where s.id = l.student_id));
$$;
revoke all on function public.lib_is_librarian(), public.lib_my_student(), public.lib_loan_person(public.library_loans) from public, anon;
grant execute on function public.lib_is_librarian(), public.lib_my_student() to authenticated;
grant execute on function public.lib_today() to anon, authenticated;

-- ===== 3. RULES (RLS) =====
alter table public.library_staff enable row level security;
alter table public.library_books enable row level security;
alter table public.library_loans enable row level security;
alter table public.library_requests enable row level security;
revoke all on public.library_staff, public.library_books, public.library_loans, public.library_requests from anon, authenticated;
grant select on public.library_staff, public.library_books, public.library_loans, public.library_requests to authenticated;
grant insert, update, delete on public.library_books to authenticated;
grant insert, delete on public.library_staff to authenticated;

drop policy if exists "library staff: members see who the librarians are" on public.library_staff;
create policy "library staff: members see who the librarians are" on public.library_staff for select to authenticated using (public.is_member());
drop policy if exists "library staff: admin adds" on public.library_staff;
create policy "library staff: admin adds" on public.library_staff for insert to authenticated
  with check (public.is_admin() and exists (select 1 from public.profiles p where p.id = profile_id and p.role in ('teacher', 'admin')));
drop policy if exists "library staff: admin removes" on public.library_staff;
create policy "library staff: admin removes" on public.library_staff for delete to authenticated using (public.is_admin());

drop policy if exists "library books: members read" on public.library_books;
create policy "library books: members read" on public.library_books for select to authenticated
  using (public.is_member() and (not archived or public.lib_is_librarian()));
drop policy if exists "library books: librarian adds" on public.library_books;
create policy "library books: librarian adds" on public.library_books for insert to authenticated with check (public.lib_is_librarian());
drop policy if exists "library books: librarian edits" on public.library_books;
create policy "library books: librarian edits" on public.library_books for update to authenticated
  using (public.lib_is_librarian()) with check (public.lib_is_librarian());
-- a book that was ever given out cannot be deleted (the foreign key stops it): archive it instead
drop policy if exists "library books: librarian deletes" on public.library_books;
create policy "library books: librarian deletes" on public.library_books for delete to authenticated using (public.lib_is_librarian());

drop policy if exists "library loans: librarian or own" on public.library_loans;
create policy "library loans: librarian or own" on public.library_loans for select to authenticated
  using (public.lib_is_librarian() or profile_id = (select auth.uid()) or (student_id is not null and student_id = public.lib_my_student()));
drop policy if exists "library requests: librarian or own" on public.library_requests;
create policy "library requests: librarian or own" on public.library_requests for select to authenticated
  using (public.lib_is_librarian() or profile_id = (select auth.uid()));

create or replace function public.lib_books_touch()
returns trigger language plpgsql set search_path = '' as $$
begin
  new.updated_at := now();
  if tg_op = 'INSERT' then new.created_by := coalesce(new.created_by, (select auth.uid())); end if;
  new.title := trim(new.title);
  new.isbn := nullif(regexp_replace(coalesce(new.isbn, ''), '[^0-9Xx]', '', 'g'), '');
  return new;
end $$;
drop trigger if exists lib_books_touch on public.library_books;
create trigger lib_books_touch before insert or update on public.library_books for each row execute function public.lib_books_touch();

-- ===== 4. FREE COPIES (everyone in the portal) =====
create or replace function public.lib_avail()
returns table (book_id bigint, out_n int, waiting_n int)
language sql stable security definer set search_path = '' as $$
  select b.id,
    (select count(*)::int from public.library_loans l where l.book_id = b.id and l.status = 'out'),
    (select count(*)::int from public.library_requests r where r.book_id = b.id and r.status in ('waiting', 'ready'))
  from public.library_books b
  where public.is_member() and not b.archived;
$$;
revoke all on function public.lib_avail() from public, anon;
grant execute on function public.lib_avail() to authenticated;

-- ===== 5. FIND A READER (librarian): pupils from the school records and staff accounts =====
create or replace function public.lib_readers(q text)
returns table (kind text, id uuid, name text, cls text)
language sql stable security definer set search_path = '' as $$
  (select 'student', s.id, s.full_name, c.name
     from public.students s left join public.classes c on c.id = s.current_class_id
    where public.lib_is_librarian() and s.status = 'studying' and char_length(trim(q)) >= 2
      and s.search_key like '%' || public.norm_name(q) || '%'
    order by s.full_name limit 15)
  union all
  (select 'staff', p.id, p.full_name, null
     from public.profiles p
    where public.lib_is_librarian() and p.role in ('teacher', 'admin') and char_length(trim(q)) >= 2
      and lower(p.full_name) like '%' || lower(trim(q)) || '%'
    order by p.full_name limit 10);
$$;
revoke all on function public.lib_readers(text) from public, anon;
grant execute on function public.lib_readers(text) to authenticated;

-- ===== 6. GIVE OUT / TAKE BACK / EXTEND / LOST (librarian) =====
create or replace function public.lib_issue(p_book bigint, p_student uuid default null, p_profile uuid default null,
  p_name text default null, p_class text default null, p_due date default null, p_note text default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare b public.library_books; nm text := nullif(trim(coalesce(p_name, '')), ''); cl text := nullif(trim(coalesce(p_class, '')), '');
  who uuid; new_id bigint; due date := coalesce(p_due, public.lib_today() + 14);
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can give out books'; end if;
  select * into b from public.library_books where id = p_book for update;   -- one copy cannot go to two people at once
  if not found or b.archived then raise exception 'book not found'; end if;
  if (select count(*) from public.library_loans where book_id = p_book and status = 'out') >= b.copies then
    raise exception 'no free copies of this book';
  end if;
  if due < public.lib_today() then raise exception 'the return date is in the past'; end if;
  -- a pupil chosen by their portal account (e.g. from a request) is saved with their school record
  if p_student is null and p_profile is not null then
    select id into p_student from public.students where profile_id = p_profile limit 1;
    if p_student is not null then p_profile := null; end if;
  end if;
  if p_student is not null then
    select s.full_name, coalesce(c.name, cl), s.profile_id into nm, cl, who
      from public.students s left join public.classes c on c.id = s.current_class_id where s.id = p_student;
    if nm is null then raise exception 'pupil not found'; end if;
  elsif p_profile is not null then
    select full_name into nm from public.profiles where id = p_profile and role in ('student', 'teacher', 'admin');
    if nm is null then raise exception 'person not found'; end if;
    who := p_profile;
  elsif nm is null then
    raise exception 'write who takes the book';
  end if;
  insert into public.library_loans (book_id, student_id, profile_id, borrower_name, borrower_class, issued_on, due_on, note, issued_by)
  values (p_book, p_student, p_profile, nm, cl, public.lib_today(), due, nullif(trim(coalesce(p_note, '')), ''), (select auth.uid()))
  returning id into new_id;
  -- the request of this person for this book is now fulfilled
  update public.library_requests set status = 'done', updated_at = now()
   where book_id = p_book and status in ('waiting', 'ready') and profile_id = who;
  if who is not null then
    insert into public.notifications (user_id, kind, title, body, link)
    values (who, 'library_out', b.title, 'Qaytarıw múddeti · Qaytarish muddati: ' || to_char(due, 'DD.MM.YYYY'), 'library.html#mine');
  end if;
  return new_id;
end $$;

create or replace function public.lib_return(p_loan bigint, p_lost boolean default false)
returns void language plpgsql security definer set search_path = '' as $$
declare l public.library_loans; nx public.library_requests; ttl text;
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can take books back'; end if;
  select * into l from public.library_loans where id = p_loan for update;
  if not found or l.status <> 'out' then raise exception 'this loan is already closed'; end if;
  update public.library_loans set status = case when p_lost then 'lost' else 'returned' end,
    returned_on = public.lib_today(), closed_by = (select auth.uid()) where id = p_loan;
  if p_lost then   -- a lost copy is gone from the shelf
    update public.library_books set copies = greatest(copies - 1, 0) where id = l.book_id;
    return;
  end if;
  -- the copy is back: the first person waiting for it is told it is ready
  select * into nx from public.library_requests where book_id = l.book_id and status = 'waiting' order by created_at limit 1 for update;
  if found then
    update public.library_requests set status = 'ready', updated_at = now() where id = nx.id;
    select title into ttl from public.library_books where id = l.book_id;
    insert into public.notifications (user_id, kind, title, body, link)
    values (nx.profile_id, 'library_ready', ttl, 'Kitapxanadan alıp ketiń · Kutubxonadan olib keting', 'library.html#mine');
  end if;
end $$;

-- take back by mistake? give the copy back to the same person ("undo" right after a return)
create or replace function public.lib_reopen(p_loan bigint)
returns void language plpgsql security definer set search_path = '' as $$
declare l public.library_loans;
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can do this'; end if;
  select * into l from public.library_loans where id = p_loan for update;
  if not found or l.status = 'out' then raise exception 'this loan is open'; end if;
  if l.returned_on < public.lib_today() - 7 then raise exception 'too late to undo (more than 7 days)'; end if;
  if l.status = 'lost' then update public.library_books set copies = copies + 1 where id = l.book_id; end if;
  update public.library_loans set status = 'out', returned_on = null, closed_by = null where id = p_loan;
end $$;

create or replace function public.lib_extend(p_loan bigint, p_due date)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can extend a loan'; end if;
  if p_due is null or p_due < public.lib_today() then raise exception 'the new date is in the past'; end if;
  update public.library_loans set due_on = p_due, reminded_on = null where id = p_loan and status = 'out';
  if not found then raise exception 'this loan is already closed'; end if;
end $$;

-- ===== 7. REQUESTS: any member asks for a book; the librarian answers =====
create or replace function public.lib_request(p_book bigint, p_note text default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); new_id bigint; ttl text;
begin
  if not public.is_member() then raise exception 'members only'; end if;
  select title into ttl from public.library_books where id = p_book and not archived;
  if ttl is null then raise exception 'book not found'; end if;
  if (select count(*) from public.library_requests where profile_id = me and status in ('waiting', 'ready')) >= 5 then
    raise exception 'you can wait for at most 5 books at a time';
  end if;
  if exists (select 1 from public.library_requests where profile_id = me and book_id = p_book and status in ('waiting', 'ready')) then
    raise exception 'you have already asked for this book';
  end if;
  insert into public.library_requests (book_id, profile_id, note) values (p_book, me, nullif(trim(coalesce(p_note, '')), ''))
  returning id into new_id;
  -- tell the librarians (or the admins, while no librarian is named)
  insert into public.notifications (user_id, kind, title, body, link)
  select x.id, 'library_request', ttl, (select full_name from public.profiles where id = me), 'library.html#requests'
  from (select profile_id as id from public.library_staff
        union select id from public.profiles where role = 'admin' and not exists (select 1 from public.library_staff)) x
  where x.id <> me;
  return new_id;
end $$;

create or replace function public.lib_request_set(p_id bigint, p_status text, p_note text default null)
returns void language plpgsql security definer set search_path = '' as $$
declare r public.library_requests; ttl text;
begin
  select * into r from public.library_requests where id = p_id for update;
  if not found then raise exception 'request not found'; end if;
  if p_status = 'cancelled' then   -- the person who asked takes the request back
    if r.profile_id <> (select auth.uid()) and not public.lib_is_librarian() then raise exception 'not your request'; end if;
  elsif p_status in ('ready', 'declined', 'waiting') then
    if not public.lib_is_librarian() then raise exception 'only the librarian can answer requests'; end if;
  else raise exception 'unknown status';
  end if;
  if r.status not in ('waiting', 'ready') then raise exception 'this request is already closed'; end if;
  update public.library_requests set status = p_status, note = coalesce(nullif(trim(coalesce(p_note, '')), ''), note), updated_at = now() where id = p_id;
  if p_status in ('ready', 'declined') and r.profile_id <> (select auth.uid()) then
    select title into ttl from public.library_books where id = r.book_id;
    insert into public.notifications (user_id, kind, title, body, link)
    values (r.profile_id, 'library_' || p_status, ttl, nullif(trim(coalesce(p_note, '')), ''), 'library.html#mine');
  end if;
end $$;

revoke all on function public.lib_issue(bigint, uuid, uuid, text, text, date, text), public.lib_return(bigint, boolean),
  public.lib_reopen(bigint), public.lib_extend(bigint, date), public.lib_request(bigint, text),
  public.lib_request_set(bigint, text, text) from public, anon;
grant execute on function public.lib_issue(bigint, uuid, uuid, text, text, date, text), public.lib_return(bigint, boolean),
  public.lib_reopen(bigint), public.lib_extend(bigint, date), public.lib_request(bigint, text),
  public.lib_request_set(bigint, text, text) to authenticated;

-- ===== 8. WEBSITE: catalogue without any names (visitors too) =====
create or replace function public.lib_public_list()
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_strip_nulls(jsonb_build_object(
      'id', b.id, 't', b.title, 'a', b.author, 'y', b.pub_year, 'l', b.lang, 'c', b.category, 'g', b.grade,
      'n', b.copies, 'cv', b.cover_url, 'i', b.isbn,
      'f', greatest(b.copies - (select count(*) from public.library_loans l where l.book_id = b.id and l.status = 'out'), 0)))
    order by lower(b.title)), '[]'::jsonb)
  from public.library_books b where not b.archived;
$$;
revoke all on function public.lib_public_list() from public;
grant execute on function public.lib_public_list() to anon, authenticated;

-- ===== 9. DAILY REMINDER: late books (every 3 days, at 09:10 Tashkent) =====
create or replace function public.lib_remind_late()
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  with late as (
    update public.library_loans l set reminded_on = public.lib_today()
     where l.status = 'out' and l.due_on < public.lib_today()
       and (l.reminded_on is null or l.reminded_on <= public.lib_today() - 3)
       and public.lib_loan_person(l) is not null
    returning l.*)
  insert into public.notifications (user_id, kind, title, body, link)
  select coalesce(late.profile_id, (select s.profile_id from public.students s where s.id = late.student_id)), 'library_late', b.title,
         'Múddeti ótti · Muddati o‘tdi: ' || to_char(late.due_on, 'DD.MM.YYYY'), 'library.html#mine'
    from late join public.library_books b on b.id = late.book_id;
  get diagnostics n = row_count;
  return n;
end $$;
revoke all on function public.lib_remind_late() from public, anon, authenticated;

do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'library-late';
    perform cron.schedule('library-late', '10 4 * * *', 'select public.lib_remind_late()');   -- 04:10 UTC = 09:10 Tashkent
  end if;
end $$;
