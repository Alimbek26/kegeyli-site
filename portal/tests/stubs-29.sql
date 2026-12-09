-- Stand-ins for three parts of 29-cert-desk.sql that cannot be built here (29 needs hand-made tables): used by 67.
create table if not exists public.issued_certs (id text primary key);
create or replace function public.cert_clean(s text, n int) returns text language sql immutable set search_path = '' as $$
  select left(btrim(regexp_replace(regexp_replace(coalesce(s, ''), '[\x00-\x1f]', ' ', 'g'), '^[=+\-@]+', '')), n)
$$;
create or replace function public.cert_desk_admin() returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profiles p where p.id = (select auth.uid()) and p.role = 'admin')
$$;
grant execute on function public.cert_desk_admin() to authenticated;
