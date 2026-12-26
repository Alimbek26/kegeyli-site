-- =====================================================================
-- Kegeyli portal · 191: "It is right" in the Data check is shared by the whole school (26 Dec 2026)
-- Run after 19. Safe to run again. Replaces nothing, changes no certificate.
--
-- cert_check_ok = one row: somebody compared this certificate with its PDF and this finding is not a mistake.
--   code = the check (cc_* id in portal/certs-check.js), sig = the values of the record on that day.
--   The page hides a finding only while the record still has the same values, so a later change brings it back.
-- No table rights: read through cc_ok_list() (staff), written through cc_ok_set() (admins; class teachers for their own class).
-- =====================================================================
create table if not exists public.cert_check_ok (
  cert_id bigint not null references public.student_exam_certificates(id) on delete cascade,
  code text not null check (code ~ '^[a-z]{2,20}$'),
  sig text not null check (char_length(sig) <= 300),
  marked_by uuid references public.profiles(id) on delete set null,
  marked_at timestamptz not null default now(),
  primary key (cert_id, code)
);
create index if not exists cert_check_ok_by_idx on public.cert_check_ok (marked_by);
alter table public.cert_check_ok enable row level security;
revoke all on public.cert_check_ok from public, anon, authenticated;

create or replace function public.cc_ok_list()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if public.is_staff() is not true then raise exception 'staff only' using errcode = '42501'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('c', o.cert_id, 'k', o.code, 's', o.sig, 'who', p.full_name, 'at', (o.marked_at at time zone 'Asia/Tashkent')::date))
    from public.cert_check_ok o left join public.profiles p on p.id = o.marked_by), '[]'::jsonb);
end $$;

-- p_rows = [{c: certificate id, k: check, s: values}]; all or nothing. Answers how many were written.
create or replace function public.cc_ok_set(p_rows jsonb, p_on boolean)
returns int language plpgsql security definer set search_path = '' as $$
declare n int; adm boolean := public.is_admin();
begin
  if public.is_staff() is not true then raise exception 'staff only' using errcode = '42501'; end if;
  if p_on is null or jsonb_typeof(p_rows) is distinct from 'array' or jsonb_array_length(p_rows) not between 1 and 500 then raise exception 'bad list'; end if;
  if adm is not true and exists (
    select 1 from jsonb_array_elements(p_rows) r
    left join public.student_exam_certificates c on c.id = (r ->> 'c')::bigint
    where c.id is null or public.is_head_of(public.student_class(c.student_id)) is not true) then
    raise exception 'only the class teacher or an admin' using errcode = '42501';
  end if;
  if p_on then
    insert into public.cert_check_ok as o (cert_id, code, sig, marked_by, marked_at)
      select distinct on (c.id, r ->> 'k') c.id, r ->> 'k', r ->> 's', (select auth.uid()), now()
      from jsonb_array_elements(p_rows) r join public.student_exam_certificates c on c.id = (r ->> 'c')::bigint
      on conflict (cert_id, code) do update set sig = excluded.sig, marked_by = excluded.marked_by, marked_at = excluded.marked_at;
  else
    delete from public.cert_check_ok o using jsonb_array_elements(p_rows) r where o.cert_id = (r ->> 'c')::bigint and o.code = r ->> 'k';
  end if;
  get diagnostics n = row_count;
  return n;
end $$;
revoke all on function public.cc_ok_list() from public, anon;
revoke all on function public.cc_ok_set(jsonb, boolean) from public, anon;
grant execute on function public.cc_ok_list() to authenticated;
grant execute on function public.cc_ok_set(jsonb, boolean) to authenticated;
