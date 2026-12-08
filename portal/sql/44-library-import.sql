-- 44: library import with "update" and "undo" (portal/library-tools.js). Safe to run twice. Needs 42.
-- Every import is one batch (library_imports): new books remember their batch, updated books keep a copy of what
-- they were before (snapshot). Undo deletes the new books that were never given out and puts the old values back.
-- Writing goes only through lib_import() / lib_import_undo() (librarian or admin).

create table if not exists public.library_imports (
  id bigint generated always as identity primary key,
  source text check (char_length(source) <= 200),          -- file name, or "pasted table"
  added int not null default 0,
  updated int not null default 0,
  snapshot jsonb not null default '[]'::jsonb,              -- updated books as they were before: [{id, title, ...}]
  created_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  undone_at timestamptz,
  undone_by uuid references public.profiles(id) on delete set null
);
alter table public.library_books add column if not exists import_batch bigint references public.library_imports(id) on delete set null;
create index if not exists library_books_batch on public.library_books (import_batch) where import_batch is not null;

alter table public.library_imports enable row level security;
revoke all on public.library_imports from anon, authenticated;
grant select on public.library_imports to authenticated;
drop policy if exists "library imports: librarian reads" on public.library_imports;
create policy "library imports: librarian reads" on public.library_imports for select to authenticated using (public.lib_is_librarian());

-- p_rows: [{id?, title, author, isbn, publisher, pub_year, lang, category, grade, shelf, inv_no, copies, description,
--           cover_url, import_key}]. With "id": update only the fields that are present. Without: a new book.
create or replace function public.lib_import(p_rows jsonb, p_source text default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare r jsonb; b public.library_books; bid bigint; n_add int := 0; n_upd int := 0; n_skip int := 0;
  snap jsonb := '[]'::jsonb; out_n int; new_id bigint;
  F text[] := array['title', 'author', 'isbn', 'publisher', 'pub_year', 'lang', 'category', 'grade', 'shelf', 'inv_no', 'copies', 'description', 'cover_url'];
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can import books'; end if;
  if jsonb_typeof(p_rows) <> 'array' or jsonb_array_length(p_rows) = 0 then raise exception 'nothing to import'; end if;
  if jsonb_array_length(p_rows) > 5000 then raise exception 'at most 5000 rows at a time'; end if;
  insert into public.library_imports (source, created_by) values (left(nullif(trim(coalesce(p_source, '')), ''), 200), (select auth.uid()))
  returning id into bid;
  for r in select * from jsonb_array_elements(p_rows) loop
    if r ? 'id' then
      select * into b from public.library_books where id = (r ->> 'id')::bigint for update;
      if not found then n_skip := n_skip + 1; continue; end if;
      if r ? 'copies' then
        select count(*) into out_n from public.library_loans where book_id = b.id and status = 'out';
        if (r ->> 'copies')::int < out_n then
          raise exception 'copies of "%" cannot be fewer than the % given out', b.title, out_n;
        end if;
      end if;
      snap := snap || jsonb_build_array((select jsonb_build_object('id', b.id) || coalesce(jsonb_object_agg(k, to_jsonb(b) -> k), '{}'::jsonb)
                                         from unnest(F) k where r ? k));
      update public.library_books set
        title = case when r ? 'title' then r ->> 'title' else title end,
        author = case when r ? 'author' then nullif(r ->> 'author', '') else author end,
        isbn = case when r ? 'isbn' then nullif(r ->> 'isbn', '') else isbn end,
        publisher = case when r ? 'publisher' then nullif(r ->> 'publisher', '') else publisher end,
        pub_year = case when r ? 'pub_year' then (nullif(r ->> 'pub_year', ''))::int else pub_year end,
        lang = case when r ? 'lang' then coalesce(nullif(r ->> 'lang', ''), lang) else lang end,
        category = case when r ? 'category' then nullif(r ->> 'category', '') else category end,
        grade = case when r ? 'grade' then nullif(r ->> 'grade', '') else grade end,
        shelf = case when r ? 'shelf' then nullif(r ->> 'shelf', '') else shelf end,
        inv_no = case when r ? 'inv_no' then nullif(r ->> 'inv_no', '') else inv_no end,
        copies = case when r ? 'copies' then (r ->> 'copies')::int else copies end,
        description = case when r ? 'description' then nullif(r ->> 'description', '') else description end,
        cover_url = case when r ? 'cover_url' then nullif(r ->> 'cover_url', '') else cover_url end,
        archived = false
      where id = b.id;
      n_upd := n_upd + 1;
    else
      insert into public.library_books (title, author, isbn, publisher, pub_year, lang, category, grade, shelf, inv_no, copies,
        description, cover_url, import_key, import_batch)
      values (r ->> 'title', nullif(r ->> 'author', ''), nullif(r ->> 'isbn', ''), nullif(r ->> 'publisher', ''),
        (nullif(r ->> 'pub_year', ''))::int, coalesce(nullif(r ->> 'lang', ''), 'uz'), nullif(r ->> 'category', ''),
        nullif(r ->> 'grade', ''), nullif(r ->> 'shelf', ''), nullif(r ->> 'inv_no', ''), coalesce((r ->> 'copies')::int, 1),
        nullif(r ->> 'description', ''), nullif(r ->> 'cover_url', ''), nullif(r ->> 'import_key', ''), bid)
      on conflict (import_key) do nothing
      returning id into new_id;
      if new_id is null then n_skip := n_skip + 1; else n_add := n_add + 1; end if;
      new_id := null;
    end if;
  end loop;
  update public.library_imports set added = n_add, updated = n_upd, snapshot = snap where id = bid;
  return jsonb_build_object('id', bid, 'added', n_add, 'updated', n_upd, 'skipped', n_skip);
end $$;

create or replace function public.lib_import_undo(p_id bigint)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare im public.library_imports; s jsonb; n_del int; n_keep int; n_res int := 0; out_n int;
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can undo an import'; end if;
  select * into im from public.library_imports where id = p_id for update;
  if not found then raise exception 'import not found'; end if;
  if im.undone_at is not null then raise exception 'this import was already undone'; end if;
  -- new books: delete those never given out; the others stay (their history matters)
  delete from public.library_books b where b.import_batch = p_id
    and not exists (select 1 from public.library_loans l where l.book_id = b.id)
    and not exists (select 1 from public.library_requests q where q.book_id = b.id);
  get diagnostics n_del = row_count;
  select count(*) into n_keep from public.library_books where import_batch = p_id;
  -- updated books: old values back (never fewer copies than are out now)
  for s in select * from jsonb_array_elements(im.snapshot) loop
    select count(*) into out_n from public.library_loans where book_id = (s ->> 'id')::bigint and status = 'out';
    update public.library_books set
      title = case when s ? 'title' then s ->> 'title' else title end,
      author = case when s ? 'author' then s ->> 'author' else author end,
      isbn = case when s ? 'isbn' then s ->> 'isbn' else isbn end,
      publisher = case when s ? 'publisher' then s ->> 'publisher' else publisher end,
      pub_year = case when s ? 'pub_year' then (s ->> 'pub_year')::int else pub_year end,
      lang = case when s ? 'lang' then s ->> 'lang' else lang end,
      category = case when s ? 'category' then s ->> 'category' else category end,
      grade = case when s ? 'grade' then s ->> 'grade' else grade end,
      shelf = case when s ? 'shelf' then s ->> 'shelf' else shelf end,
      inv_no = case when s ? 'inv_no' then s ->> 'inv_no' else inv_no end,
      copies = case when s ? 'copies' then greatest((s ->> 'copies')::int, out_n) else copies end,
      description = case when s ? 'description' then s ->> 'description' else description end,
      cover_url = case when s ? 'cover_url' then s ->> 'cover_url' else cover_url end
    where id = (s ->> 'id')::bigint;
    if found then n_res := n_res + 1; end if;
  end loop;
  update public.library_imports set undone_at = now(), undone_by = (select auth.uid()) where id = p_id;
  return jsonb_build_object('deleted', n_del, 'kept', n_keep, 'restored', n_res);
end $$;

revoke all on function public.lib_import(jsonb, text), public.lib_import_undo(bigint) from public, anon;
grant execute on function public.lib_import(jsonb, text), public.lib_import_undo(bigint) to authenticated;
