-- 185: shelf check for the magazine (Jıldırım): the librarian scans the copies, the portal says what is missing.
-- Safe to run twice. Needs 183. Replaces nothing. The page (library-mag-check.js) hides the button while this file is not run.
-- What should be there is worked out HERE from the copies' states (shelf + archive of the chosen issues), never taken from the page.
create table if not exists public.library_mag_checks (
  id bigint generated always as identity primary key,
  done_at timestamptz not null default now(),
  done_by uuid references public.profiles(id) on delete set null,
  issues int[] not null,
  expected int not null,
  found int not null,
  missing jsonb not null default '[]',   -- [{no, copy, who (last person, may be empty), lost}]
  back jsonb not null default '[]',      -- [{no, copy, who, was}] copies found although they were given out or lost
  note text check (char_length(note) <= 300)
);
alter table public.library_mag_checks enable row level security;
revoke all on public.library_mag_checks from public, anon, authenticated;

-- the last person who had a copy (a copy on the shelf has no holder any more, the history still knows)
create or replace function public.lib_mag_last(p_ids bigint[])
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can do this'; end if;
  return coalesce((select jsonb_object_agg(x.copy_id, jsonb_build_object('who', x.who, 'cls', x.cls, 'on', x.d)) from (
    select distinct on (l.copy_id) l.copy_id, l.who, l.cls, (l.at at time zone 'Asia/Tashkent')::date as d from public.library_mag_log l
     where l.copy_id = any(p_ids) and l.what in ('loan', 'class', 'gift') and l.who is not null order by l.copy_id, l.id desc) x), '{}'::jsonb);
end $$;

create or replace function public.lib_mag_checks()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can do this'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', c.id, 'at', c.done_at, 'by', (select p.full_name from public.profiles p where p.id = c.done_by),
      'issues', c.issues, 'expected', c.expected, 'found', c.found, 'missing', c.missing, 'back', c.back, 'note', c.note) order by c.id desc)
    from (select * from public.library_mag_checks order by id desc limit 24) c), '[]'::jsonb);
end $$;

-- p_found: every copy that was seen. p_lost: missing copies to mark as lost. p_back: seen copies that were out, lost or given away → on the shelf again.
create or replace function public.lib_mag_check_save(p_issues int[], p_found bigint[], p_lost bigint[] default '{}', p_back bigint[] default '{}', p_note text default null)
returns bigint language plpgsql security definer set search_path = '' as $$
declare v_exp bigint[]; v_miss bigint[]; v_missing jsonb; v_back jsonb; v_id bigint; v_last jsonb;
begin
  if not public.lib_is_librarian() then raise exception 'only the librarian can do this'; end if;
  if coalesce(cardinality(p_issues), 0) = 0 then raise exception 'choose at least one issue'; end if;
  p_found := coalesce(p_found, '{}'); p_lost := coalesce(p_lost, '{}'); p_back := coalesce(p_back, '{}');
  perform 1 from public.library_mag_issues where no = any(p_issues) order by no for update;   -- nobody hands copies out in between
  select coalesce(array_agg(id), '{}') into v_exp from public.library_mag_copies where issue_no = any(p_issues) and status in ('shelf', 'archive');
  if cardinality(v_exp) = 0 and cardinality(p_back) = 0 then raise exception 'nothing to check'; end if;
  select coalesce(array_agg(x), '{}') into v_miss from unnest(v_exp) x where not x = any(p_found);
  if exists (select 1 from unnest(p_lost) x where not x = any(v_miss)) then raise exception 'the copies changed during the check'; end if;
  if exists (select 1 from unnest(p_back) x where not x = any(p_found) or not exists (select 1 from public.library_mag_copies c
      where c.id = x and c.issue_no = any(p_issues) and c.status in ('loan', 'class', 'gift', 'lost'))) then raise exception 'the copies changed during the check'; end if;
  v_last := public.lib_mag_last(v_miss);
  select coalesce(jsonb_agg(jsonb_build_object('no', c.issue_no, 'copy', c.copy_no, 'who', v_last -> c.id::text ->> 'who', 'lost', c.id = any(p_lost)) order by c.issue_no, c.copy_no), '[]')
    into v_missing from public.library_mag_copies c where c.id = any(v_miss);
  select coalesce(jsonb_agg(jsonb_build_object('no', c.issue_no, 'copy', c.copy_no, 'who', c.holder_name, 'was', c.status) order by c.issue_no, c.copy_no), '[]')
    into v_back from public.library_mag_copies c where c.id = any(p_back);
  insert into public.library_mag_checks (done_by, issues, expected, found, missing, back, note)
  values ((select auth.uid()), (select array_agg(distinct x order by x) from unnest(p_issues) x), cardinality(v_exp), cardinality(v_exp) - cardinality(v_miss), v_missing, v_back, nullif(trim(coalesce(p_note, '')), ''))
  returning id into v_id;
  if cardinality(p_lost) > 0 then perform public.lib_mag_set(p_lost, 'lost', null); end if;
  if cardinality(p_back) > 0 then perform public.lib_mag_set(p_back, 'shelf', null); end if;
  return v_id;
end $$;
revoke all on function public.lib_mag_last(bigint[]), public.lib_mag_checks(), public.lib_mag_check_save(int[], bigint[], bigint[], bigint[], text) from public, anon;
grant execute on function public.lib_mag_last(bigint[]), public.lib_mag_checks(), public.lib_mag_check_save(int[], bigint[], bigint[], bigint[], text) to authenticated;
