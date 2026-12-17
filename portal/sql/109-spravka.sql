-- 109: Maǵlıwmatnama (spravka.html): a paper that says a pupil studies here or a person works here. Safe to run twice.
-- Needs 01 (is_admin), 06 (students, student_private, classes, academic_years), 14 and 21 (teachers, task_level, position), 103 (ord_today),
-- and the hand-made table staff_records (staff list copied from Eduerp).
-- Who: admins only. The table has no grants: everything goes through the functions below.
-- The birth date, the class and the school year are read here, never taken from the page. No salary, passport or ID number is kept or printed.
-- A paper has its own numbers, apart from orders. A wrong one is cancelled (its number is not used again), never changed or deleted.
-- The portal does not sign anything: the director's signature and stamp are on paper, and the public page says so.
-- The public check (QR code, website verify/spravka/) gives the number, date, "studies" or "works" and a short name (Surname G.), nothing else.

create table if not exists public.spv_papers (
  id bigint generated always as identity primary key,
  kind text not null check (kind in ('student', 'staff')),
  student_id uuid references public.students(id) on delete set null,
  staff_id bigint,
  no int not null check (no between 1 and 99999),
  day date not null,
  year int generated always as (extract(year from day)::int) stored,
  short_name text not null,
  data jsonb not null check (jsonb_typeof(data) = 'object' and char_length(data::text) <= 4000),
  verify_code text not null unique check (verify_code ~ '^[A-HJ-NP-Z2-9]{12}$'),
  status text not null default 'issued' check (status in ('issued', 'cancelled')),
  cancel_note text check (char_length(cancel_note) <= 300),
  cancelled_at timestamptz,
  created_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  unique (year, no)
);
create index if not exists spv_papers_student on public.spv_papers (student_id);
create index if not exists spv_papers_by on public.spv_papers (created_by);
alter table public.spv_papers enable row level security;
revoke all on public.spv_papers from public, anon, authenticated;

create or replace function public.spv_admin()
returns void language plpgsql stable security definer set search_path = '' as $$
begin if not coalesce(public.is_admin(), false) then raise exception 'spv: no rights'; end if; end $$;

-- "Mısalov Arslan Mısal ulı" and "Arslan Mısalov" -> "Mısalov A.": the records have both orders, so the surname is found by its ending, else the first word
create or replace function public.spv_short(p_name text)
returns text language plpgsql immutable set search_path = '' as $$
declare w text[] := regexp_split_to_array(trim(p_name), '\s+'); k int := 1; g text;
begin
  for i in 1..cardinality(w) loop
    if char_length(w[i]) > 4 and w[i] ~* '(ov|ev|ova|eva|in|ina|skiy|skaya)$' then k := i; exit; end if;
  end loop;
  for i in 1..cardinality(w) loop
    if i <> k and w[i] !~* '(ovich|evich|ovna|evna|ulı|uli|qızı|qizi)$' then g := w[i]; exit; end if;
  end loop;
  return w[k] || coalesce(' ' || left(g, 1) || '.', '');
end $$;
-- the first word for comparing: small letters, ı = i = í, no apostrophes (the staff list is in capitals)
create or replace function public.spv_key(p_name text)
returns text language sql immutable set search_path = '' as $$ select translate(lower(split_part(trim(p_name), ' ', 1)), 'ıí‘’''`ʻʼ', 'ii') $$;
-- 12 letters and digits without 0 O 1 I, 60 random bits (as in 103)
create or replace function public.spv_new_code()
returns text language plpgsql volatile security definer set search_path = '' as $$
declare a text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; b bytea; c text; idx int[] := array[0,1,2,3,4,5,10,11,12,13,14,15];
begin
  loop
    b := uuid_send(gen_random_uuid()); c := '';
    for i in 1..12 loop c := c || substr(a, (get_byte(b, idx[i]) % 32) + 1, 1); end loop;
    exit when not exists (select 1 from public.spv_papers where verify_code = c);
  end loop;
  return c;
end $$;
revoke all on function public.spv_admin(), public.spv_short(text), public.spv_key(text), public.spv_new_code() from public, anon, authenticated;

-- the register
create or replace function public.spv_home()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  perform public.spv_admin();
  return jsonb_build_object('today', public.ord_today(),
    -- nothing is offered before the first paper of the year: the school's own book may be further on
    'next', (select max(no) + 1 from public.spv_papers where year = extract(year from public.ord_today())::int),
    'papers', coalesce((select jsonb_agg(jsonb_build_object('id', p.id, 'kind', p.kind, 'no', p.no, 'day', p.day, 'status', p.status, 'code', p.verify_code, 'data', p.data,
        'cancel_note', p.cancel_note, 'by', (select full_name from public.profiles where id = p.created_by)) order by p.id desc) from public.spv_papers p), '[]'::jsonb));
end $$;

-- people to choose from: pupils who study now, and the staff list
create or replace function public.spv_people()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  perform public.spv_admin();
  return jsonb_build_object('director', (select full_name from public.teachers where task_level = 'director' limit 1),
    'year', (select replace(id, '/', '–') from public.academic_years where is_current limit 1),
    'student', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'name', s.full_name, 'father', s.father_name, 'birth', v.birth_date, 'cls', c.name, 'since', s.admitted_on) order by s.full_name)
      from public.students s join public.classes c on c.id = s.current_class_id left join public.student_private v on v.student_id = s.id where s.status = 'studying'), '[]'::jsonb),
    'staff', coalesce((select jsonb_agg(jsonb_build_object('id', r.eduerp_person_id, 'name', r.full_name, 'birth', r.birth_date, 'position', t.position, 'subject', t.subject,
        'jobs', coalesce((select jsonb_agg(jsonb_build_object('job', j->>'position', 'emp', j->>'employment')) from jsonb_array_elements(case when jsonb_typeof(r.positions) = 'array' then r.positions else '[]'::jsonb end) j
          where nullif(trim(j->>'position'), '') is not null), '[]'::jsonb)) order by r.full_name)
      from public.staff_records r left join public.teachers t on t.slug = r.teacher_slug), '[]'::jsonb));
end $$;

-- p: {kind, id, no, lang (kaa | uz), name, job (staff), since, place}
create or replace function public.spv_issue(p jsonb)
returns bigint language plpgsql volatile security definer set search_path = '' as $$
declare k text := p->>'kind'; nm text; rec text; b date; cl text; yr text; jb text; pl text; snc date; n int; d date := public.ord_today(); res bigint; sid uuid; fid bigint; dir text;
begin
  perform public.spv_admin();
  if k = 'student' then
    begin sid := (p->>'id')::uuid; exception when others then sid := null; end;
    select s.full_name, v.birth_date, c.name, replace(c.year_id, '/', '–') into rec, b, cl, yr
      from public.students s join public.classes c on c.id = s.current_class_id left join public.student_private v on v.student_id = s.id where s.id = sid and s.status = 'studying';
  elsif k = 'staff' then
    begin fid := (p->>'id')::bigint; exception when others then fid := null; end;
    select full_name, birth_date into rec, b from public.staff_records where eduerp_person_id = fid;
    jb := regexp_replace(trim(coalesce(p->>'job', '')), '\s+', ' ', 'g');
  end if;
  if rec is null then raise exception 'spv: person'; end if;
  if b is null then raise exception 'spv: birth'; end if;
  if k = 'staff' and char_length(jb) not between 3 and 150 then raise exception 'spv: job'; end if;
  -- the full name may be written more fully or more nicely than in the record, but it must begin with the same word
  nm := regexp_replace(trim(coalesce(p->>'name', '')), '\s+', ' ', 'g');
  if char_length(nm) not between 5 and 120 or public.spv_key(nm) <> public.spv_key(rec) then raise exception 'spv: name'; end if;
  if coalesce(p->>'lang', '') not in ('kaa', 'uz') then raise exception 'spv: lang'; end if;
  pl := regexp_replace(trim(coalesce(p->>'place', '')), '\s+', ' ', 'g');
  if char_length(pl) > 150 then raise exception 'spv: place'; end if;
  begin snc := nullif(p->>'since', '')::date; exception when others then raise exception 'spv: since'; end;
  if snc > d or snc <= b then raise exception 'spv: since'; end if;
  if coalesce(p->>'no', '') !~ '^[1-9][0-9]{0,4}$' then raise exception 'spv: number'; end if;
  n := (p->>'no')::int;
  select full_name into dir from public.teachers where task_level = 'director' limit 1;
  insert into public.spv_papers (kind, student_id, staff_id, no, day, short_name, verify_code, created_by, data)
    values (k, sid, fid, n, d, public.spv_short(nm), public.spv_new_code(), (select auth.uid()),
      jsonb_strip_nulls(jsonb_build_object('name', nm, 'birth', b, 'cls', cl, 'year', yr, 'job', jb, 'since', snc, 'place', nullif(pl, ''), 'lang', p->>'lang', 'director', dir))) returning id into res;
  return res;
exception when unique_violation then raise exception 'spv: number taken';
end $$;

create or replace function public.spv_cancel(p_id bigint, p_note text)
returns void language plpgsql volatile security definer set search_path = '' as $$
begin
  perform public.spv_admin();
  if char_length(trim(coalesce(p_note, ''))) < 3 then raise exception 'spv: reason'; end if;
  update public.spv_papers set status = 'cancelled', cancel_note = left(trim(p_note), 300), cancelled_at = now() where id = p_id and status = 'issued';
  if not found then raise exception 'spv: closed'; end if;
end $$;

-- public check: never a full name, birth date, class, job or place
create or replace function public.spv_verify(p_code text)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare c text := upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g')); r public.spv_papers;
begin
  if c !~ '^[A-HJ-NP-Z2-9]{12}$' then return jsonb_build_object('ok', true, 'status', 'invalid'); end if;
  select * into r from public.spv_papers where verify_code = c;
  if not found then return jsonb_build_object('ok', true, 'status', 'notfound'); end if;
  return jsonb_build_object('ok', true, 'status', case r.status when 'issued' then 'valid' else 'cancelled' end,
    'paper', jsonb_build_object('no', r.no, 'date', r.day, 'kind', r.kind, 'name', r.short_name, 'cancelled', (r.cancelled_at at time zone 'Asia/Tashkent')::date));
end $$;

revoke all on function public.spv_home(), public.spv_people(), public.spv_issue(jsonb), public.spv_cancel(bigint, text), public.spv_verify(text) from public, anon;
grant execute on function public.spv_home(), public.spv_people(), public.spv_issue(jsonb), public.spv_cancel(bigint, text) to authenticated;
grant execute on function public.spv_verify(text) to anon, authenticated;
