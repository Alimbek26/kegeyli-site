-- 183: the school magazine «Jıldırım» in the library (library.html#jildirim). Safe to run twice. Needs 42 (library).
-- Books are "one title with N copies"; a magazine is different: it is printed in runs, partly given away, and every printed
-- copy has its own number (J5-07 = issue 5, copy 7). So each copy is one row and every step of its life is kept in a log.
-- Who does what:
--   librarian (library_staff) and the admin: issues, print runs, hand out, take back, lost, history, stickers;
--   every other member: the issues that are shown, how many copies are on the shelf, and the copies they have themselves.
--   Nobody else sees who has a copy. Not on the website.
-- The tables have NO grants: pages use only the functions below.
-- The last copy rule: the school always keeps at least one copy of an issue (archive or shelf); lib_mag_give refuses otherwise.

-- ===== 1. TABLES =====
create table if not exists public.library_mag_issues (
  no int primary key check (no between 1 and 999),
  pub_month date not null,                                       -- first day of the month on the cover
  pages int check (pages between 1 and 500),
  cover_url text check (cover_url ~ '^(https://|/photos/jildirim/)'),
  read_url text check (read_url ~ '^(https://|/jildirim/)'),     -- where the issue can be read
  color text not null default '#0b2a6b' check (color ~ '^#[0-9a-f]{6}$'),
  shown boolean not null default false,                          -- members see it only when true
  created_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);
create table if not exists public.library_mag_batches (
  id bigint generated always as identity primary key,
  issue_no int not null references public.library_mag_issues(no) on delete restrict,
  kind text not null default 'print' check (kind in ('print', 'found')),   -- found = old copies that were already in the school
  printed_on date not null,
  n int not null check (n between 1 and 500),
  cost numeric(14, 2) check (cost >= 0),
  cur text not null default 'USD' check (cur in ('USD', 'UZS')),
  note text check (char_length(note) <= 300),
  created_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now()
);
create table if not exists public.library_mag_copies (
  id bigint generated always as identity primary key,
  issue_no int not null references public.library_mag_issues(no) on delete restrict,
  copy_no int not null check (copy_no between 1 and 9999),
  batch_id bigint not null references public.library_mag_batches(id) on delete cascade,
  status text not null default 'shelf' check (status in ('shelf', 'archive', 'loan', 'class', 'gift', 'lost')),
  student_id uuid references public.students(id) on delete set null,
  profile_id uuid references public.profiles(id) on delete set null,
  holder_name text check (char_length(holder_name) between 1 and 120),   -- kept as written then; for "lost" = who had it last
  holder_class text check (char_length(holder_class) <= 20),
  due_on date,
  since date not null,
  note text check (char_length(note) <= 300),
  unique (issue_no, copy_no),
  check (status not in ('loan', 'class', 'gift') or holder_name is not null),
  check (status <> 'loan' or due_on is not null)
);
create index if not exists library_mag_copies_batch on public.library_mag_copies (batch_id);
create table if not exists public.library_mag_log (
  id bigint generated always as identity primary key,
  copy_id bigint not null references public.library_mag_copies(id) on delete cascade,
  what text not null check (what in ('added', 'loan', 'class', 'gift', 'archive', 'shelf', 'lost', 'extend')),
  who text, cls text, due_on date, note text,
  by_id uuid references public.profiles(id) on delete set null,
  at timestamptz not null default now()
);
create index if not exists library_mag_log_copy on public.library_mag_log (copy_id);

alter table public.library_mag_issues enable row level security;
alter table public.library_mag_batches enable row level security;
alter table public.library_mag_copies enable row level security;
alter table public.library_mag_log enable row level security;
revoke all on public.library_mag_issues, public.library_mag_batches, public.library_mag_copies, public.library_mag_log from public, anon, authenticated;

-- the four issues that are already out (issue 5 is added on the page when it is printed)
insert into public.library_mag_issues (no, pub_month, pages, cover_url, read_url, color, shown) values
  (1, '2024-02-01', 42, '/photos/jildirim/jildirim-1.webp', '/jildirim/#n1', '#0f4a3c', true),
  (2, '2024-06-01', 50, '/photos/jildirim/jildirim-2.webp', '/jildirim/#n2', '#2563c9', true),
  (3, '2025-03-01', 64, '/photos/jildirim/jildirim-3.webp', '/jildirim/#n3', '#e8890c', true),
  (4, '2026-04-01', 50, '/photos/jildirim/jildirim-4.webp', '/jildirim/#n4', '#2f9e3a', true)
on conflict (no) do nothing;

-- ===== 2. READ =====
create or replace function public.lib_mag_home()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare lib boolean := public.lib_is_librarian(); me uuid := (select auth.uid()); sid uuid := public.lib_my_student();
begin
  if not public.is_member() then raise exception 'members only'; end if;
  if not lib then
    return jsonb_build_object('lib', false,
      'issues', coalesce((select jsonb_agg(jsonb_build_object('no', i.no, 'pub', i.pub_month, 'pages', i.pages, 'cover', i.cover_url,
          'read', i.read_url, 'color', i.color, 'shelf', (select count(*) from public.library_mag_copies c where c.issue_no = i.no and c.status = 'shelf'))
          order by i.no desc) from public.library_mag_issues i where i.shown), '[]'::jsonb),
      'mine', coalesce((select jsonb_agg(jsonb_build_object('no', c.issue_no, 'copy', c.copy_no, 'due', c.due_on, 'since', c.since) order by c.due_on)
          from public.library_mag_copies c where c.status = 'loan' and (c.profile_id = me or (sid is not null and c.student_id = sid))), '[]'::jsonb));
  end if;
  return jsonb_build_object('lib', true,
    'issues', coalesce((select jsonb_agg(jsonb_build_object('no', i.no, 'pub', i.pub_month, 'pages', i.pages, 'cover', i.cover_url,
        'read', i.read_url, 'color', i.color, 'shown', i.shown) order by i.no desc) from public.library_mag_issues i), '[]'::jsonb),
    'copies', coalesce((select jsonb_agg(jsonb_strip_nulls(jsonb_build_object('id', c.id, 'no', c.issue_no, 'copy', c.copy_no, 'b', c.batch_id,
        'st', c.status, 'who', c.holder_name, 'cls', c.holder_class, 'due', c.due_on, 'since', c.since, 'note', c.note)) order by c.issue_no, c.copy_no)
        from public.library_mag_copies c), '[]'::jsonb),
    'batches', coalesce((select jsonb_agg(jsonb_build_object('id', b.id, 'no', b.issue_no, 'kind', b.kind, 'on', b.printed_on, 'n', b.n,
        'cost', b.cost, 'cur', b.cur, 'note', b.note) order by b.printed_on desc, b.id desc) from public.library_mag_batches b), '[]'::jsonb),
    'classes', coalesce((select jsonb_agg(c.name order by c.grade, c.letter) from public.classes c
        join public.academic_years y on y.id = c.year_id where y.is_current), '[]'::jsonb));
end $$;

create or replace function public.lib_mag_history(p_copy bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can do this'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('what', l.what, 'who', l.who, 'cls', l.cls, 'due', l.due_on, 'note', l.note, 'at', l.at,
      'by', (select p.full_name from public.profiles p where p.id = l.by_id)) order by l.id desc)
    from public.library_mag_log l where l.copy_id = p_copy), '[]'::jsonb);
end $$;

-- ===== 3. ISSUES AND PRINT RUNS =====
create or replace function public.lib_mag_issue_save(p jsonb)
returns int language plpgsql security definer set search_path = '' as $$
declare v_no int := (p->>'no')::int;
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can do this'; end if;
  if v_no is null or p->>'pub' is null then raise exception 'issue number and month are needed'; end if;
  insert into public.library_mag_issues (no, pub_month, pages, cover_url, read_url, color, shown, created_by)
  values (v_no, date_trunc('month', (p->>'pub')::date)::date, (p->>'pages')::int, nullif(p->>'cover', ''), nullif(p->>'read', ''),
          coalesce(nullif(p->>'color', ''), '#0b2a6b'), coalesce((p->>'shown')::boolean, false), (select auth.uid()))
  on conflict (no) do update set pub_month = excluded.pub_month, pages = excluded.pages, cover_url = excluded.cover_url,
    read_url = excluded.read_url, color = excluded.color, shown = excluded.shown;
  return v_no;
end $$;

-- a new run gets the next free numbers; the first p_archive copies go straight to the locked archive
create or replace function public.lib_mag_print(p_no int, p_n int, p_on date, p_archive int default 0, p_kind text default 'print',
  p_cost numeric default null, p_cur text default 'USD', p_note text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_from int; v_b bigint; v_on date := coalesce(p_on, public.lib_today()); v_arch int := greatest(coalesce(p_archive, 0), 0);
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can do this'; end if;
  if p_n is null or p_n not between 1 and 500 then raise exception 'number of copies must be 1 to 500'; end if;
  if v_arch > p_n then raise exception 'more archive copies than printed'; end if;
  if v_on > public.lib_today() then raise exception 'the print date is in the future'; end if;
  perform 1 from public.library_mag_issues where no = p_no for update;   -- two runs at once cannot get the same numbers
  if not found then raise exception 'issue not found'; end if;
  select coalesce(max(copy_no), 0) + 1 into v_from from public.library_mag_copies where issue_no = p_no;
  insert into public.library_mag_batches (issue_no, kind, printed_on, n, cost, cur, note, created_by)
  values (p_no, coalesce(p_kind, 'print'), v_on, p_n, p_cost, coalesce(p_cur, 'USD'), nullif(trim(coalesce(p_note, '')), ''), (select auth.uid()))
  returning id into v_b;
  with c as (
    insert into public.library_mag_copies (issue_no, copy_no, batch_id, status, since)
    select p_no, v_from + g - 1, v_b, case when g <= v_arch then 'archive' else 'shelf' end, public.lib_today() from generate_series(1, p_n) g
    returning id, status)
  insert into public.library_mag_log (copy_id, what, by_id)
  select c.id, w.what, (select auth.uid()) from c cross join (values (1, 'added'), (2, 'archive')) w(o, what)
   where w.what = 'added' or c.status = 'archive' order by c.id, w.o;
  return jsonb_build_object('batch', v_b, 'from', v_from, 'to', v_from + p_n - 1);
end $$;

-- typed the wrong number? A run can be removed while none of its copies was ever handed out or lost, and it is the newest of the issue
create or replace function public.lib_mag_print_undo(p_batch bigint)
returns void language plpgsql security definer set search_path = '' as $$
declare v_no int;
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can do this'; end if;
  select issue_no into v_no from public.library_mag_batches where id = p_batch;
  if v_no is null then raise exception 'print run not found'; end if;
  perform 1 from public.library_mag_issues where no = v_no for update;
  if exists (select 1 from public.library_mag_batches where issue_no = v_no and id > p_batch)
     or exists (select 1 from public.library_mag_log l join public.library_mag_copies c on c.id = l.copy_id
                 where c.batch_id = p_batch and l.what in ('loan', 'class', 'gift', 'lost')) then
    raise exception 'this print run is already in use';
  end if;
  delete from public.library_mag_batches where id = p_batch;
end $$;

-- ===== 4. HAND OUT =====
-- p_items: [{"copy": 12, "student": uuid | "profile": uuid | "name": "…", "cls": "9-A"}]. One bad line stops everything.
create or replace function public.lib_mag_give(p_kind text, p_items jsonb, p_due date default null, p_note text default null)
returns int language plpgsql security definer set search_path = '' as $$
declare x jsonb; c public.library_mag_copies; nm text; cl text; sid uuid; pid uuid; v_n int := 0; v_no int;
  v_note text := nullif(trim(coalesce(p_note, '')), '');
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can do this'; end if;
  if p_kind is null or p_kind not in ('loan', 'class', 'gift') then raise exception 'unknown kind'; end if;
  if jsonb_typeof(p_items) is distinct from 'array' or jsonb_array_length(p_items) not between 1 and 200 then raise exception 'choose at least one copy'; end if;
  if p_kind = 'loan' and (p_due is null or p_due < public.lib_today()) then raise exception 'the return date is in the past'; end if;
  perform 1 from public.library_mag_issues where no in (select k.issue_no from public.library_mag_copies k
     where k.id in (select (e->>'copy')::bigint from jsonb_array_elements(p_items) e)) order by no for update;
  for x in select value from jsonb_array_elements(p_items) loop
    select * into c from public.library_mag_copies where id = (x->>'copy')::bigint for update;
    if not found then raise exception 'copy not found'; end if;
    if c.status = 'archive' then raise exception 'archive copies are locked'; end if;
    if c.status <> 'shelf' then raise exception 'this copy is not on the shelf'; end if;
    sid := nullif(x->>'student', '')::uuid; pid := nullif(x->>'profile', '')::uuid;
    nm := nullif(trim(coalesce(x->>'name', '')), ''); cl := nullif(trim(coalesce(x->>'cls', '')), '');
    if p_kind = 'class' then sid := null; pid := null; cl := coalesce(cl, nm); nm := coalesce(nm, cl);
    elsif sid is not null then
      pid := null; nm := null;
      select s.full_name, coalesce(k.name, cl) into nm, cl from public.students s left join public.classes k on k.id = s.current_class_id where s.id = sid;
      if nm is null then raise exception 'person not found'; end if;
    elsif pid is not null then
      nm := null; cl := null;
      select full_name into nm from public.profiles where id = pid and role in ('teacher', 'admin');
      if nm is null then raise exception 'person not found'; end if;
    end if;
    if nm is null then raise exception 'write who takes the copy'; end if;
    update public.library_mag_copies set status = p_kind, student_id = sid, profile_id = pid, holder_name = left(nm, 120), holder_class = left(cl, 20),
      due_on = case when p_kind = 'loan' then p_due end, since = public.lib_today(), note = v_note where id = c.id;
    insert into public.library_mag_log (copy_id, what, who, cls, due_on, note, by_id)
    values (c.id, p_kind, left(nm, 120), left(cl, 20), case when p_kind = 'loan' then p_due end, v_note, (select auth.uid()));
    v_n := v_n + 1;
  end loop;
  for v_no in select distinct k.issue_no from public.library_mag_copies k where k.id in (select (e->>'copy')::bigint from jsonb_array_elements(p_items) e) loop
    if not exists (select 1 from public.library_mag_copies where issue_no = v_no and status in ('shelf', 'archive')) then
      raise exception 'the last copy stays at school';   -- undoes everything above
    end if;
  end loop;
  return v_n;
end $$;

-- ===== 5. BACK TO THE SHELF / ARCHIVE / LOST / LONGER =====
create or replace function public.lib_mag_set(p_ids bigint[], p_to text, p_note text default null)
returns int language plpgsql security definer set search_path = '' as $$
declare c public.library_mag_copies; v_n int := 0; v_note text := nullif(trim(coalesce(p_note, '')), '');
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can do this'; end if;
  if p_to is null or p_to not in ('shelf', 'archive', 'lost') then raise exception 'unknown kind'; end if;
  if coalesce(cardinality(p_ids), 0) not between 1 and 200 then raise exception 'choose at least one copy'; end if;
  perform 1 from public.library_mag_issues where no in (select issue_no from public.library_mag_copies where id = any(p_ids)) order by no for update;
  for c in select * from public.library_mag_copies where id = any(p_ids) order by id for update loop
    if c.status = p_to or (p_to = 'archive' and c.status <> 'shelf') or (p_to = 'lost' and c.status = 'gift') then
      raise exception 'this copy cannot be changed like that';
    end if;
    update public.library_mag_copies set status = p_to, since = public.lib_today(), due_on = null, note = v_note,
      student_id = case when p_to = 'lost' then student_id end, profile_id = case when p_to = 'lost' then profile_id end,
      holder_name = case when p_to = 'lost' then holder_name end, holder_class = case when p_to = 'lost' then holder_class end where id = c.id;
    insert into public.library_mag_log (copy_id, what, who, cls, note, by_id)
    values (c.id, p_to, c.holder_name, c.holder_class, v_note, (select auth.uid()));
    v_n := v_n + 1;
  end loop;
  if v_n = 0 then raise exception 'copy not found'; end if;
  return v_n;
end $$;

create or replace function public.lib_mag_extend(p_ids bigint[], p_due date)
returns int language plpgsql security definer set search_path = '' as $$
declare v_n int;
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can do this'; end if;
  if p_due is null or p_due < public.lib_today() then raise exception 'the return date is in the past'; end if;
  with u as (update public.library_mag_copies set due_on = p_due where id = any(p_ids) and status = 'loan' returning id, holder_name, holder_class)
  insert into public.library_mag_log (copy_id, what, who, cls, due_on, by_id) select id, 'extend', holder_name, holder_class, p_due, (select auth.uid()) from u;
  get diagnostics v_n = row_count;
  if v_n = 0 then raise exception 'copy not found'; end if;
  return v_n;
end $$;

revoke all on function public.lib_mag_home(), public.lib_mag_history(bigint), public.lib_mag_issue_save(jsonb),
  public.lib_mag_print(int, int, date, int, text, numeric, text, text), public.lib_mag_print_undo(bigint),
  public.lib_mag_give(text, jsonb, date, text), public.lib_mag_set(bigint[], text, text), public.lib_mag_extend(bigint[], date) from public, anon;
grant execute on function public.lib_mag_home(), public.lib_mag_history(bigint), public.lib_mag_issue_save(jsonb),
  public.lib_mag_print(int, int, date, int, text, numeric, text, text), public.lib_mag_print_undo(bigint),
  public.lib_mag_give(text, jsonb, date, text), public.lib_mag_set(bigint[], text, text), public.lib_mag_extend(bigint[], date) to authenticated;
