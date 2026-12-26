-- 203: automatic congratulation posts for new student certificates (Control panel → Avtomat postlar). Needs 153, 189, 202, 86 (journal), cert_groups.
-- Replaces auto_post_kinds() of 202: re-run 203 after 202. Safe to run twice. No existing data is changed.
-- One post a week, on Monday: pg_cron 'auto-cert-week' (Mon 00:01 Tashkent, just before the nightly website build) freezes the week's results in
-- auto_cert_items (class and teachers as they were), the build reads anon auto_cert_public(). The first week begins on 28 Dec 2026.
-- Which results: auto_post_opts (kind 'cert'): every international certificate from sat_min / ielts_min up, national ones from level nat up. Only with a PDF, only
-- pupils who study now, only certificates issued in the 120 days before they were added (an old paper added later is not news).
-- Teachers (owner, 26 Dec 2026: "all the teachers who taught in that subject"): the pupil's OWN teachers = journals of this year where the pupil has a mark,
-- the preparation group, and the teacher named on the certificate. teacher_other (typed) is never published.
create table if not exists public.auto_post_opts (kind text primary key, opts jsonb not null, updated_at timestamptz not null default now(), by_id uuid);
create table if not exists public.auto_cert_items (
  cert_id bigint primary key,
  day date not null,                 -- the Monday of the post
  shown boolean not null,            -- false = switched off that week
  cls text,
  teachers text[] not null default '{}',
  same_key text not null,            -- pupil + exam + result: a second copy of the same paper is not news
  made_at timestamptz not null default now()
);
alter table public.auto_post_opts enable row level security;
alter table public.auto_cert_items enable row level security;
revoke all on public.auto_post_opts, public.auto_cert_items from public, anon, authenticated;
insert into public.auto_post_opts (kind, opts) values ('cert', '{"intl_on": true, "nat_on": true, "teachers": true, "sat_min": 0, "ielts_min": 0, "nat": "A", "upto": "2026-12-28"}') on conflict (kind) do nothing;

create or replace function public.auto_post_kinds()
returns text[] language sql immutable set search_path = '' as $$ select array['teacher_bday', 'cert'] $$;
revoke all on function public.auto_post_kinds() from public, anon, authenticated;

create or replace function public.auto_post_is_on(p_kind text, p_who text)
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((select is_on from public.auto_post_log where kind = p_kind and who = p_who order by id desc limit 1), true)
$$;
revoke all on function public.auto_post_is_on(text, text) from public, anon, authenticated;

create or replace function public.auto_cert_num(p text)
returns numeric language sql immutable set search_path = '' as $$
  select case when replace(p, ',', '.') ~ '^\s*\d+(\.\d+)?\s*$' then replace(p, ',', '.')::numeric end
$$;
revoke all on function public.auto_cert_num(text) from public, anon, authenticated;

-- national (school subject) | natlang (national language test) | sat | ielts | intl
create or replace function public.auto_cert_kind(p_type text)
returns text language sql immutable set search_path = '' as $$
  select case when p_type ilike '%IELTS%' then 'ielts' when p_type ilike '%SAT%' and p_type not ilike '%milliy%' then 'sat'
              when p_type ilike 'Chet til%' then 'natlang' when p_type ilike '%milliy%' then 'nat' else 'intl' end
$$;
revoke all on function public.auto_cert_kind(text) from public, anon, authenticated;

-- the results added between two moments that deserve a post by today's rules
create or replace function public.auto_cert_pick(p_from timestamptz, p_to timestamptz)
returns table (cert_id bigint, name text, cls text, kind text, subject text, ctype text, level text, result text, issued date, teachers text[], same_key text)
language sql stable security definer set search_path = '' as $$
  with o as (select opts from public.auto_post_opts where kind = 'cert'),
  c as (
    select e.*, s.full_name, k.name as cls, public.auto_cert_kind(e.cert_type) as kd, public.auto_cert_num(e.result) as num,
           e.student_id || '|' || e.cert_type || '|' || coalesce(e.subject, '') || '|' || coalesce(e.level, '') || '|' || coalesce(e.result, '') as sk
      from public.student_exam_certificates e
      join public.students s on s.id = e.student_id and s.status = 'studying'
      left join public.classes k on k.id = s.current_class_id
     where e.added_at >= p_from and e.added_at < p_to and (e.file_id is not null or e.file_key is not null)
       and e.valid_from is not null and e.valid_from > (e.added_at at time zone 'Asia/Tashkent')::date - 120
  ), w as (
    select distinct on (c.sk) c.* from c, o
     where (o.opts ->> case when c.kd = 'nat' then 'nat_on' else 'intl_on' end)::boolean
       and case c.kd when 'sat' then c.num between greatest((o.opts ->> 'sat_min')::numeric, 400) and 1600
                     when 'ielts' then c.num > 0 and c.num between (o.opts ->> 'ielts_min')::numeric and 9
                     when 'nat' then c.num is not null and array_position(array['A+', 'A', 'B+', 'B', 'C+', 'C'], c.level) <= array_position(array['A+', 'A', 'B+', 'B', 'C+', 'C'], o.opts ->> 'nat')
                     when 'intl' then coalesce(c.result, c.level) is not null
                     else false end
       and not exists (select 1 from public.auto_cert_items i where i.cert_id = c.id or i.same_key = c.sk)
     order by c.sk, c.id
  ), k as (
    select w.*, case when kd = 'sat' then array['ma', 'en'] when kd = 'ielts' then array['en']
        when subject = 'Matematika' then array['ma'] when subject = 'Fizika' then array['fiz'] when subject = 'Kimyo' then array['kim'] when subject = 'Biologiya' then array['bio']
        when subject = 'Geografiya' then array['geo'] when subject = 'Tarix' then array['tar'] when subject = 'Ingliz tili' then array['en']
        when subject like 'Qoraqalpoq tili%' then array['kaa'] when subject like 'Ona tili va adabiyot%' then array['uz'] when subject like 'Rus tili%' then array['ru'] else '{}'::text[] end as ks
      from w
  )
  select k.id, k.full_name, k.cls, k.kd, k.subject, k.cert_type, k.level, k.result, k.valid_from,
    case when (select (opts ->> 'teachers')::boolean from o) then array(select x.t from (
        select k.teacher_slug as t, 0 as o where k.teacher_slug is not null
        union all
        select j.teacher_slug, 1 from public.pj_students p join public.pj_journals j on j.class_id = p.class_id
         where p.student_id = k.student_id and j.teacher_slug is not null
           and case when j.subject in ('Algebra', 'Geometriya', 'Matematika') then 'ma' when j.subject = 'Fizika' then 'fiz' when j.subject = 'Kimyo' then 'kim' when j.subject = 'Biologiya' then 'bio'
                    when j.subject = 'Geografiya' then 'geo' when j.subject = 'Ingliz tili' then 'en' when j.subject in ('Jahon tarixi', 'O''zbekiston tarixi') then 'tar'
                    when j.subject in ('Ona tili', 'Adabiyot') then 'kaa' when j.subject like 'O_zbek tili%' then 'uz' when j.subject = 'Rus tili' then 'ru' end = any (k.ks)
           and exists (select 1 from public.pj_lessons l join public.pj_marks m on m.lesson_id = l.id where l.journal_id = j.id and m.piima_student_id = p.piima_id)
        union all
        select g.teacher_slug, 2 from public.cert_group_members m join public.cert_groups g on g.id = m.group_id
         where m.student_id = k.student_id and g.teacher_slug is not null and (g.subject = any (k.ks) or g.subject = k.kd)
      ) x group by x.t order by min(x.o), x.t) else '{}'::text[] end,
    k.sk
  from k order by k.kd = 'nat', k.num desc nulls last, k.full_name
$$;
revoke all on function public.auto_cert_pick(timestamptz, timestamptz) from public, anon, authenticated;

create or replace function public.auto_cert_week(p_day date default null)
returns int language plpgsql security definer set search_path = '' as $$
declare v_day date := coalesce(p_day, date_trunc('week', now() at time zone 'Asia/Tashkent')::date); v_from date; n int;
begin
  select (opts ->> 'upto')::date into v_from from public.auto_post_opts where kind = 'cert' for update;
  if v_from is null or v_from >= v_day then return 0; end if;
  insert into public.auto_cert_items (cert_id, day, shown, cls, teachers, same_key)
  select p.cert_id, v_day, public.auto_post_is_on('cert', '') and public.auto_post_is_on('cert', 'c' || p.cert_id), p.cls, p.teachers, p.same_key
    from public.auto_cert_pick(v_from::timestamp at time zone 'Asia/Tashkent', v_day::timestamp at time zone 'Asia/Tashkent') p
  on conflict do nothing;
  get diagnostics n = row_count;
  update public.auto_post_opts set opts = opts || jsonb_build_object('upto', v_day) where kind = 'cert';
  return n;
end $$;
revoke all on function public.auto_cert_week(date) from public, anon, authenticated;

-- for the website build (public key): only results that are in a published post; a corrected or deleted certificate changes the post too
create or replace function public.auto_cert_public()
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('d', i.day, 'n', s.full_name, 'c', i.cls, 'k', public.auto_cert_kind(e.cert_type), 's', e.subject, 'y', e.cert_type,
           'l', e.level, 'r', e.result, 't', to_jsonb(i.teachers)) order by i.day, public.auto_cert_kind(e.cert_type) = 'nat', public.auto_cert_num(e.result) desc nulls last, s.full_name), '[]'::jsonb)
    from public.auto_cert_items i join public.student_exam_certificates e on e.id = i.cert_id join public.students s on s.id = e.student_id
   where i.shown and i.day <= (now() at time zone 'Asia/Tashkent')::date
$$;
revoke all on function public.auto_cert_public() from public;
grant execute on function public.auto_cert_public() to anon, authenticated;

-- the tab: rules and what will be in the next post
create or replace function public.auto_cert_next()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare o jsonb;
begin
  perform public.cp_need('auto');
  select opts into o from public.auto_post_opts where kind = 'cert';
  return jsonb_build_object('opts', o, 'day', greatest(date_trunc('week', now() at time zone 'Asia/Tashkent')::date, (o ->> 'upto')::date) + 7,
    'rows', (select coalesce(jsonb_agg(jsonb_build_object('w', 'c' || p.cert_id, 'n', p.name, 'c', p.cls, 'k', p.kind, 's', p.subject, 'y', p.ctype, 'l', p.level, 'r', p.result,
                 't', to_jsonb(p.teachers), 'on', public.auto_post_is_on('cert', 'c' || p.cert_id))), '[]'::jsonb)
               from public.auto_cert_pick((o ->> 'upto')::timestamp at time zone 'Asia/Tashkent', now() + interval '1 minute') p),
    'done', (select coalesce(jsonb_agg(jsonb_build_object('id', i.cert_id, 'd', i.day, 'n', s.full_name, 'c', i.cls, 'k', public.auto_cert_kind(e.cert_type), 's', e.subject, 'y', e.cert_type,
                 'l', e.level, 'r', e.result, 't', to_jsonb(i.teachers), 'on', i.shown) order by i.day desc, s.full_name), '[]'::jsonb)
               from (select * from public.auto_cert_items order by day desc, cert_id desc limit 60) i
               join public.student_exam_certificates e on e.id = i.cert_id join public.students s on s.id = e.student_id));
end $$;
revoke all on function public.auto_cert_next() from public, anon;
grant execute on function public.auto_cert_next() to authenticated;

create or replace function public.auto_cert_opts_set(p_opts jsonb)
returns void language plpgsql security definer set search_path = '' as $$
declare v_sat numeric; v_ielts numeric; o jsonb;
begin
  perform public.cp_need('auto');
  v_sat := public.auto_cert_num(p_opts ->> 'sat_min'); v_ielts := public.auto_cert_num(p_opts ->> 'ielts_min');
  if v_sat is null or v_sat > 1600 or v_ielts is null or v_ielts > 9 or coalesce(p_opts ->> 'nat', '') not in ('A+', 'A', 'B+', 'B', 'C+', 'C')
     or jsonb_typeof(p_opts -> 'intl_on') is distinct from 'boolean' or jsonb_typeof(p_opts -> 'nat_on') is distinct from 'boolean' or jsonb_typeof(p_opts -> 'teachers') is distinct from 'boolean' then
    raise exception 'auto: wrong limits'; end if;
  o := jsonb_build_object('sat_min', v_sat, 'ielts_min', v_ielts, 'nat', p_opts ->> 'nat', 'intl_on', p_opts -> 'intl_on', 'nat_on', p_opts -> 'nat_on', 'teachers', p_opts -> 'teachers');
  update public.auto_post_opts set opts = opts || o, updated_at = now(), by_id = (select auth.uid()) where kind = 'cert';
end $$;
revoke all on function public.auto_cert_opts_set(jsonb) from public, anon;
grant execute on function public.auto_cert_opts_set(jsonb) to authenticated;

-- take one result out of a post that is already on the website (or put it back); works from the next build
create or replace function public.auto_cert_show(p_id bigint, p_on boolean)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform public.cp_need('auto');
  if p_on is null then raise exception 'auto: no value'; end if;
  update public.auto_cert_items set shown = p_on where cert_id = p_id;
  if not found then raise exception 'auto: unknown result'; end if;
end $$;
revoke all on function public.auto_cert_show(bigint, boolean) from public, anon;
grant execute on function public.auto_cert_show(bigint, boolean) to authenticated;

do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.schedule('auto-cert-week', '1 19 * * 0', 'select public.auto_cert_week()');
  end if;
end $$;
