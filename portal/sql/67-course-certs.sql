-- 67: Results and certificate requests of the public counsellor course (kegeyliqm.uz/course/).
-- 1) After passing a module's final test (80 %+) on the website, a person saves the result (name, contact…): a "module" row.
--    No notice, no certificate: it is only a record that counts later.
-- 2) The certificate is given only for the WHOLE course. When the last module is on the website, the admin marks the
--    course complete (course_set). Then a person who has a saved pass for EVERY module can ask for the certificate:
--    a "certificate" row + a notice to the admins (bell + Telegram, kind cert_course_request → group "certs", no name).
--    The counsellor issues it in the certificate desk (template "course"), which links the row to the certificate number.
-- The tests run in the reader's browser and can be cheated, so nothing is issued automatically.
-- Adding Module 2: select public.course_set(array['m1','m2'], false);  Course finished: select public.course_set(array['m1','m2',…], true);
-- Safe to run twice. Needs: 01 (profiles), 20 (notifications), 29 (issued_certs, cert_desk_admin, cert_clean).

-- ===== 1. TABLES =====
create table if not exists public.course_settings (
  id int primary key default 1 check (id = 1),
  modules text[] not null default array['m1'] check (cardinality(modules) between 1 and 20),
  complete boolean not null default false,
  updated_at timestamptz not null default now()
);
insert into public.course_settings (id) values (1) on conflict (id) do nothing;
alter table public.course_settings enable row level security;
revoke all on public.course_settings from public, anon, authenticated;

create table if not exists public.course_results (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  kind text not null check (kind in ('module', 'certificate')),
  module text check (module ~ '^m[0-9]{1,2}$'),
  full_name text not null check (char_length(full_name) between 5 and 80),
  org text check (char_length(org) <= 120),
  role text not null default 'other' check (role in ('counsellor', 'teacher', 'leader', 'student', 'parent', 'other')),
  city text check (char_length(city) <= 60),
  contact text not null check (char_length(contact) between 5 and 100),
  lang text not null default 'kaa' check (lang in ('kaa', 'en', 'uz', 'ru')),
  score int check (score between 0 and 100),
  total int check (total between 1 and 100),
  status text not null check (status in ('recorded', 'new', 'issued', 'rejected')),
  cert_id text,
  note text check (char_length(note) <= 300),
  handled_by uuid references public.profiles(id) on delete set null,
  handled_at timestamptz,
  token_hash text not null,
  check ((kind = 'module' and module is not null and status = 'recorded' and score is not null and total is not null)
      or (kind = 'certificate' and module is null and status in ('new', 'issued', 'rejected')))
);
create index if not exists course_results_kind on public.course_results (kind, status, created_at desc);
create index if not exists course_results_token on public.course_results (token_hash, created_at);
create index if not exists course_results_person on public.course_results (lower(full_name), lower(contact));
alter table public.course_results enable row level security;
-- no policies and no grants: read and written only through the functions below
revoke all on public.course_results from public, anon, authenticated;

-- ===== 2. HELPERS =====
create or replace function public.course_name(p text) returns text
language sql immutable set search_path = '' as $$
  select public.cert_clean(regexp_replace(coalesce(p, ''), '\s+', ' ', 'g'), 80)
$$;
revoke all on function public.course_name(text) from public, anon, authenticated;

-- the same person: same browser (token) or the same name + contact
create or replace function public.course_same(r public.course_results, h text, nm text, ct text) returns boolean
language sql immutable set search_path = '' as $$
  select r.token_hash = h or (lower(r.full_name) = lower(nm) and lower(r.contact) = lower(ct))
$$;
revoke all on function public.course_same(public.course_results, text, text, text) from public, anon, authenticated;

create or replace function public.course_check_person(p_name text, p_contact text, p_role text, p_lang text, p_token text, p_consent boolean)
returns void language plpgsql set search_path = '' as $$
declare nm text := public.course_name(p_name); ct text := public.cert_clean(p_contact, 100);
begin
  if not coalesce(p_consent, false) then raise exception 'please agree that the school keeps these details'; end if;
  if char_length(coalesce(p_token, '')) not between 16 and 100 then raise exception 'bad token'; end if;
  if char_length(nm) not between 5 and 80 or nm !~ '\S+\s+\S+' then raise exception 'write your full name (first name and surname)'; end if;
  if char_length(ct) not between 5 and 100 then raise exception 'write a contact (Telegram, phone or email)'; end if;
  if coalesce(p_role, 'other') not in ('counsellor', 'teacher', 'leader', 'student', 'parent', 'other') then raise exception 'unknown role'; end if;
  if coalesce(p_lang, 'kaa') not in ('kaa', 'en', 'uz', 'ru') then raise exception 'unknown language'; end if;
end $$;
revoke all on function public.course_check_person(text, text, text, text, text, boolean) from public, anon, authenticated;

-- ===== 3. PUBLIC (the website, no sign-in) =====
-- what the course looks like now: which modules count and whether the certificate can be requested
create or replace function public.course_status()
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('modules', to_jsonb(modules), 'complete', complete) from public.course_settings where id = 1
$$;
revoke all on function public.course_status() from public;
grant execute on function public.course_status() to anon, authenticated;

-- save a passed module test (80 %+); the same person again: keeps the best score
create or replace function public.course_result_save(p_module text, p_name text, p_org text, p_role text, p_city text,
  p_contact text, p_lang text, p_score int, p_total int, p_token text, p_consent boolean)
returns bigint language plpgsql security definer set search_path = '' as $$
declare h text := md5('course-cert:' || coalesce(p_token, '')); nm text := public.course_name(p_name);
  ct text := public.cert_clean(p_contact, 100); old_id bigint; new_id bigint;
begin
  perform public.course_check_person(p_name, p_contact, p_role, p_lang, p_token, p_consent);
  if not exists (select 1 from public.course_settings where id = 1 and p_module = any (modules)) then raise exception 'unknown module'; end if;
  if p_total is null or p_total < 10 or p_total > 100 or p_score is null or p_score > p_total or p_score * 5 < p_total * 4 then
    raise exception 'the module test is not passed';
  end if;
  select r.id into old_id from public.course_results r
   where r.kind = 'module' and r.module = p_module and public.course_same(r, h, nm, ct) order by r.created_at desc limit 1;
  if old_id is not null then
    update public.course_results set full_name = nm, org = nullif(public.cert_clean(p_org, 120), ''), role = coalesce(p_role, 'other'),
      city = nullif(public.cert_clean(p_city, 60), ''), contact = ct, lang = coalesce(p_lang, 'kaa'),
      score = greatest(score, p_score), total = p_total
     where id = old_id;
    return old_id;
  end if;
  if (select count(*) from public.course_results where token_hash = h and created_at > now() - interval '1 day') >= 5 then
    raise exception 'too many requests, please write to the counsellor on Telegram';
  end if;
  if (select count(*) from public.course_results where created_at > now() - interval '1 hour') >= 60 then
    raise exception 'too many requests right now, please try again later';
  end if;
  insert into public.course_results (kind, module, full_name, org, role, city, contact, lang, score, total, status, token_hash)
  values ('module', p_module, nm, nullif(public.cert_clean(p_org, 120), ''), coalesce(p_role, 'other'), nullif(public.cert_clean(p_city, 60), ''),
          ct, coalesce(p_lang, 'kaa'), p_score, p_total, 'recorded', h)
  returning id into new_id;
  return new_id;
end $$;
revoke all on function public.course_result_save(text, text, text, text, text, text, text, int, int, text, boolean) from public;
grant execute on function public.course_result_save(text, text, text, text, text, text, text, int, int, text, boolean) to anon, authenticated;

-- ask for the course certificate: only when the course is complete and every module has a saved pass
create or replace function public.course_cert_request(p_name text, p_org text, p_role text, p_city text, p_contact text,
  p_lang text, p_token text, p_consent boolean)
returns bigint language plpgsql security definer set search_path = '' as $$
declare h text := md5('course-cert:' || coalesce(p_token, '')); nm text := public.course_name(p_name);
  ct text := public.cert_clean(p_contact, 100); st public.course_settings; missing text[]; old_id bigint; new_id bigint;
begin
  perform public.course_check_person(p_name, p_contact, p_role, p_lang, p_token, p_consent);
  select * into st from public.course_settings where id = 1;
  if not st.complete then raise exception 'the course is not finished yet: the certificate is given after the whole course'; end if;
  select array_agg(m order by m) into missing from unnest(st.modules) m
   where not exists (select 1 from public.course_results r where r.kind = 'module' and r.module = m and public.course_same(r, h, nm, ct));
  if missing is not null then raise exception 'first pass and save the test of every module (missing: %)', array_to_string(missing, ', '); end if;
  if exists (select 1 from public.course_results r where r.kind = 'certificate' and r.status = 'issued' and public.course_same(r, h, nm, ct)) then
    raise exception 'a certificate was already issued to you; write to the counsellor if you need a copy';
  end if;
  select r.id into old_id from public.course_results r
   where r.kind = 'certificate' and r.status = 'new' and public.course_same(r, h, nm, ct) order by r.created_at desc limit 1;
  if old_id is not null then
    update public.course_results set full_name = nm, org = nullif(public.cert_clean(p_org, 120), ''), role = coalesce(p_role, 'other'),
      city = nullif(public.cert_clean(p_city, 60), ''), contact = ct, lang = coalesce(p_lang, 'kaa')
     where id = old_id;
    return old_id;
  end if;
  if (select count(*) from public.course_results where kind = 'certificate' and created_at > now() - interval '1 hour') >= 30 then
    raise exception 'too many requests right now, please try again later';
  end if;
  insert into public.course_results (kind, full_name, org, role, city, contact, lang, status, token_hash)
  values ('certificate', nm, nullif(public.cert_clean(p_org, 120), ''), coalesce(p_role, 'other'), nullif(public.cert_clean(p_city, 60), ''),
          ct, coalesce(p_lang, 'kaa'), 'new', h)
  returning id into new_id;
  -- notice for the admins (no name: it may go to Telegram)
  insert into public.notifications (user_id, kind, title, body, link)
  select p.id, 'cert_course_request', '📘 Kurs sertifikatına arza · Course certificate request', null, 'cert-desk.html#course'
    from public.profiles p where p.role = 'admin';
  return new_id;
end $$;
revoke all on function public.course_cert_request(text, text, text, text, text, text, text, boolean) from public;
grant execute on function public.course_cert_request(text, text, text, text, text, text, text, boolean) to anon, authenticated;

-- ===== 4. DESK (admins and the director, like the certificate desk) =====
-- p_status: new | issued | rejected (certificate requests, each with the person's module scores) or recorded (module passes)
create or replace function public.course_cert_requests_list(p_status text default 'new')
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.cert_desk_admin() then raise exception 'only the certificate desk admins can do this'; end if;
  if coalesce(p_status, '') not in ('new', 'issued', 'rejected', 'recorded') then raise exception 'unknown status'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', r.id, 'at', r.created_at, 'kind', r.kind, 'module', r.module, 'name', r.full_name,
      'org', r.org, 'role', r.role, 'city', r.city, 'contact', r.contact, 'lang', r.lang, 'score', r.score, 'total', r.total,
      'status', r.status, 'cert_id', r.cert_id, 'note', r.note,
      'modules', case when r.kind = 'certificate' then (select jsonb_object_agg(m.module, m.score || '/' || m.total)
                   from public.course_results m where m.kind = 'module' and public.course_same(m, r.token_hash, r.full_name, r.contact)) end)
      order by r.created_at desc)
    from (select * from public.course_results where status = p_status order by created_at desc limit 300) r), '[]'::jsonb);
end $$;
revoke all on function public.course_cert_requests_list(text) from public, anon;
grant execute on function public.course_cert_requests_list(text) to authenticated;

create or replace function public.course_cert_request_set(p_id bigint, p_status text, p_cert_id text default null, p_note text default null)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.cert_desk_admin() then raise exception 'only the certificate desk admins can do this'; end if;
  if coalesce(p_status, '') not in ('new', 'issued', 'rejected') then raise exception 'unknown status'; end if;
  if p_status = 'issued' and (p_cert_id is null or not exists (select 1 from public.issued_certs c where c.id = p_cert_id)) then
    raise exception 'certificate % not found', coalesce(p_cert_id, '');
  end if;
  update public.course_results
     set status = p_status, cert_id = case when p_status = 'issued' then p_cert_id else null end,
         note = nullif(public.cert_clean(p_note, 300), ''), handled_by = (select auth.uid()), handled_at = now()
   where id = p_id and kind = 'certificate';
  if not found then raise exception 'request not found'; end if;
end $$;
revoke all on function public.course_cert_request_set(bigint, text, text, text) from public, anon;
grant execute on function public.course_cert_request_set(bigint, text, text, text) to authenticated;

-- the admin: which modules count, and whether the whole course is finished (certificate requests open)
create or replace function public.course_set(p_modules text[], p_complete boolean)
returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  if not public.cert_desk_admin() then raise exception 'only the certificate desk admins can do this'; end if;
  if p_modules is null or cardinality(p_modules) = 0 or exists (select 1 from unnest(p_modules) m where m !~ '^m[0-9]{1,2}$') then
    raise exception 'modules look like m1, m2, …';
  end if;
  update public.course_settings set modules = p_modules, complete = coalesce(p_complete, false), updated_at = now() where id = 1;
  return public.course_status();
end $$;
revoke all on function public.course_set(text[], boolean) from public, anon;
grant execute on function public.course_set(text[], boolean) to authenticated;
