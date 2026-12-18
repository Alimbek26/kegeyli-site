-- 119: more for the DTM paper tests. Safe to run twice. Needs 112, 116, 117, 118.
-- Our school:  results for students (qx_exams.published_at → student page tab "Paper tests", qx_student_results), archive and a richer list (qx_list).
-- Other schools: at most N versions a test (gx_settings.max_versions), their own logo on the papers (gx_accounts.logo, a small picture kept as text),
--                Telegram notices (gx_tg_code → the portal bot) and a notice when an admin approves them or adds booklets.

-- ===================== our school =====================
alter table public.qx_exams add column if not exists published_at timestamptz;   -- results shown to the students from this moment
alter table public.qx_exams add column if not exists archived boolean not null default false;

drop function if exists public.qx_list();
create or replace function public.qx_list()
returns table (id bigint, title text, held_on date, parts text[], lang text, versions int, students int, booklets int, classes text, created_at timestamptz,
               class_ids bigint[], results int, avg_pct numeric, published_at timestamptz, archived boolean, one boolean)
language sql stable security definer set search_path = '' as $$
  select e.id, e.title, e.held_on, e.parts, e.lang, e.versions,
         (select count(*)::int from public.qx_sheets s where s.exam_id = e.id and s.booklet_id is not null),
         (select count(*)::int from public.qx_booklets b where b.exam_id = e.id),
         (select string_agg(c.name, ', ' order by c.grade, c.letter) from public.classes c where c.id = any (e.class_ids)), e.created_at, e.class_ids,
         (select count(*)::int from public.qx_results r where r.exam_id = e.id),
         -- average of the test part, in % of what each student sat
         (select round(avg(r.points * 100.0 / nullif((select sum(case p when 'b1' then 93 when 'b2' then 63 else 11 end) from unnest(s.parts) p), 0)), 1)
            from public.qx_results r join public.qx_sheets s on s.code = r.code where r.exam_id = e.id),
         e.published_at, e.archived, e.student_ids is not null
    from public.qx_exams e where public.is_admin() order by e.held_on desc, e.id desc;
$$;

-- publish the results to the students (they get a notice the first time) or hide them again; archive or bring back
create or replace function public.qx_set(p_exam bigint, p_published boolean default null, p_archived boolean default null)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare e public.qx_exams; told int := 0;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin makes tests'; end if;
  select * into e from public.qx_exams where id = p_exam for update;
  if e.id is null then raise exception 'no such test'; end if;
  if p_archived is not null then update public.qx_exams set archived = p_archived where id = p_exam; end if;
  if p_published is not null then
    update public.qx_exams set published_at = case when p_published then coalesce(published_at, now()) end where id = p_exam;
    if p_published and e.published_at is null then
      insert into public.notifications (user_id, kind, title, body, link)
        select st.profile_id, 'qx_result', e.title, 'DTM sınaq nátiyjesi tayar · DTM sinov natijasi tayyor', 'student.html#paper'
          from public.qx_results r join public.qx_sheets s on s.code = r.code join public.students st on st.id = s.student_id
         where r.exam_id = p_exam and st.profile_id is not null;
      get diagnostics told = row_count;
    end if;
  end if;
  return jsonb_build_object('told', told);
end $$;

-- one student's results: the student (published tests only), their class teacher / counsellor (published only) and admins (all)
create or replace function public.qx_student_results(p_student uuid)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare adm boolean := coalesce(public.is_admin(), false);
begin
  if not (adm or public.is_own_student(p_student) or public.portfolio_staff(p_student)) then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_agg(x order by x->>'held_on' desc, (x->>'id')::bigint desc) from (
    select jsonb_build_object('id', e.id, 'title', e.title, 'held_on', e.held_on, 'published', e.published_at is not null,
      'parts', s.parts, 'certs', s.certs, 'booklet', b.no, 'lang', b.lang, 'b1', b.b1, 'b2', b.b2,
      'points', r.points, 'rights', r.rights, 'saved_at', r.saved_at,
      'total', r.points + coalesce((select sum((c.value->>'p')::numeric) from jsonb_each(s.certs) c where coalesce((c.value->>'s')::boolean, false)), 0),
      'rank', 1 + (select count(*) from public.qx_results r2 join public.qx_sheets s2 on s2.code = r2.code where r2.exam_id = e.id
                     and r2.points + coalesce((select sum((c.value->>'p')::numeric) from jsonb_each(s2.certs) c where coalesce((c.value->>'s')::boolean, false)), 0)
                       > r.points + coalesce((select sum((c.value->>'p')::numeric) from jsonb_each(s.certs) c where coalesce((c.value->>'s')::boolean, false)), 0)),
      'of', (select count(*) from public.qx_results r2 where r2.exam_id = e.id),
      'avg', (select round(avg(r2.points), 1) from public.qx_results r2 where r2.exam_id = e.id),
      -- every question of the booklet with the student's letter and the topic of the bank question
      'items', (select jsonb_agg(jsonb_build_object('n', (y->>'n')::int, 'part', y->>'part', 'p', y->>'p', 'o', y->'o', 'a', (y->>'a')::int, 'v', coalesce((y->>'v')::boolean, false),
                   'my', nullif(substr(r.answers, (y->>'n')::int, 1), '-'), 'topic', tp.name, 'tpos', tp.pos) order by (y->>'n')::int)
                  from jsonb_array_elements(b.items) y left join public.qb_questions q on q.id = (y->>'q')::bigint left join public.qb_topics tp on tp.id = q.topic_id)) x
      from public.qx_sheets s join public.qx_exams e on e.id = s.exam_id join public.qx_results r on r.code = s.code join public.qx_booklets b on b.id = s.booklet_id
     where s.student_id = p_student and (adm or e.published_at is not null)) z), '[]');
end $$;

-- ===================== other schools =====================
insert into public.gx_settings values ('max_versions', '3') on conflict (key) do nothing;
alter table public.gx_accounts add column if not exists logo text
  check (logo is null or (char_length(logo) <= 90000 and logo ~ '^data:image/(png|jpeg);base64,[A-Za-z0-9+/=]+$'));

create or replace function public.gx_me()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); p public.profiles; a public.gx_accounts;
begin
  if uid is null then raise exception 'sign in first'; end if;
  select * into p from public.profiles where id = uid;
  select * into a from public.gx_accounts where profile_id = uid;
  return jsonb_build_object('role', p.role,
    'account', case when a.profile_id is null then null else jsonb_build_object('full_name', a.full_name, 'school', a.school, 'region', a.region, 'phone', a.phone, 'status', a.status, 'credits', a.credits,
      'logo', a.logo, 'tg', exists (select 1 from public.telegram_links l where l.profile_id = uid), 'decided_at', a.decided_at,
      'today', (select count(*) from public.gx_tests t where t.owner = uid and t.created_at >= date_trunc('day', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent')) end,
    'per_day', public.gx_set_int('per_day'), 'max_copies', public.gx_set_int('max_copies'), 'max_versions', greatest(1, public.gx_set_int('max_versions')), 'trial', public.gx_set_int('trial'),
    'pay_text', (select value from public.gx_settings where key = 'pay_text'),
    'ledger', case when a.status = 'approved' then coalesce((select jsonb_agg(jsonb_build_object('delta', l.delta, 'kind', l.kind, 'at', l.done_at, 'test', l.test_id) order by l.done_at desc)
        from (select * from public.gx_ledger where profile_id = uid order by done_at desc limit 20) l), '[]') end);
end $$;

-- the logo printed on the guest's papers instead of ours (a picture of at most ~60 KB, made small by the page); null removes it
create or replace function public.gx_set_logo(p_logo text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not exists (select 1 from public.gx_accounts where profile_id = (select auth.uid()) and status <> 'blocked') then raise exception 'account not approved'; end if;
  update public.gx_accounts set logo = nullif(p_logo, '') where profile_id = (select auth.uid());
end $$;

-- a code for the portal's Telegram bot ("/start <code>"), the same way staff connect Telegram on the profile page
create or replace function public.gx_tg_code()
returns text language plpgsql security definer set search_path = '' as $$
declare c text;
begin
  if not exists (select 1 from public.gx_accounts where profile_id = (select auth.uid()) and status <> 'blocked') then raise exception 'account not approved'; end if;
  delete from public.telegram_link_codes where profile_id = (select auth.uid()) or created_at < now() - interval '30 minutes';
  c := replace(gen_random_uuid()::text, '-', '');
  insert into public.telegram_link_codes (code, profile_id) values (c, (select auth.uid()));
  return c;
end $$;
create or replace function public.gx_tg_off()
returns void language sql security definer set search_path = '' as $$
  delete from public.telegram_links where profile_id = (select auth.uid());
$$;

-- 116's gx_make with the version limit
create or replace function public.gx_make(p_title text, p_date date, p_parts text[], p_lang text, p_b1 text, p_b2 text, p_versions int, p_copies int)
returns bigint language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); a public.gx_accounts; rd jsonb; tid bigint; part text; r record; pl record; it record; items jsonb; picks bigint[]; seen bigint[] := '{}';
  qid bigint; perm int[]; n int; v int; cd int; ps text[]; b1 text := case when 'b1' = any (p_parts) then p_b1 end; b2 text := case when 'b2' = any (p_parts) then p_b2 end;
begin
  select * into a from public.gx_accounts where profile_id = uid for update;
  if a.profile_id is null or a.status <> 'approved' then raise exception 'account not approved'; end if;
  if p_lang is null or p_lang not in ('uz', 'kaa', 'ru') then raise exception 'unknown language'; end if;
  select array_agg(x order by array_position(array['ona','mam','tar','b1','b2'], x)) into ps from (select distinct x from unnest(p_parts) x where x in ('ona','mam','tar','b1','b2')) z;
  if ps is null then raise exception 'choose a part'; end if;
  if ('b1' = any (ps) and b1 is null) or ('b2' = any (ps) and b2 is null) or (b1 is not null and b1 = b2) then raise exception 'choose the block subjects'; end if;
  if p_versions is null or p_versions < 1 or p_versions > least(6, greatest(1, public.gx_set_int('max_versions'))) then raise exception 'too many versions'; end if;
  if p_copies is null or p_copies < 1 or p_copies > least(300, public.gx_set_int('max_copies')) then raise exception 'too many copies'; end if;
  if a.credits < p_copies then raise exception 'not enough booklets'; end if;
  if (select count(*) from public.gx_tests t where t.owner = uid and t.created_at >= date_trunc('day', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent') >= public.gx_set_int('per_day') then
    raise exception 'daily limit reached'; end if;
  rd := public.gx_ready(p_lang);
  if exists (select 1 from unnest(ps) x where x in ('ona','mam','tar') and not rd->'m' ? x) or (b1 is not null and not rd->'b' ? b1) or (b2 is not null and not rd->'b' ? b2) then
    raise exception 'the bank is not ready for this test'; end if;
  insert into public.gx_tests (owner, title, held_on, parts, lang, b1, b2, versions, copies) values (uid, left(trim(coalesce(p_title, '')), 120), coalesce(p_date, current_date), ps, p_lang, b1, b2, p_versions, p_copies)
    returning id into tid;
  for v in 1 .. p_versions loop
    items := '[]';
    foreach part in array ps loop
      select * into r from public.qx_part(part, b1, b2, p_lang);
      picks := '{}';
      for pl in select * from public.qx_places(r.subject, r.level, r.lang) loop
        select q.id into qid from public.qb_questions q where q.topic_id = pl.topic_id and q.lang = r.lang and q.status = 'ok'
          order by coalesce(cardinality(array_positions(seen, q.id)), 0), random() limit 1;
        picks := picks || qid; seen := seen || qid;
      end loop;
      n := r.first_n;
      for it in select q.* from public.qb_questions q where q.id = any (picks) order by random() loop
        if it.options::text ~* '(barcha|hamma|yuqorida|javob yo‘q|bárshe|barlıq|joqarıda|juwap joq|все |всё|выше|верного ответа нет|all of|none of|both )' then perm := array[0, 1, 2, 3];
        else select array_agg(x order by random()) into perm from generate_series(0, 3) x; end if;
        items := items || jsonb_build_array(jsonb_build_object('n', n, 'part', part, 'q', it.id, 'p', it.prompt,
          'o', (select jsonb_agg(it.options->u.k order by u.o) from unnest(perm) with ordinality u(k, o)), 'a', array_position(perm, it.answer) - 1));
        n := n + 1;
      end loop;
    end loop;
    insert into public.gx_booklets (test_id, no, items) values (tid, v, items);
  end loop;
  for n in 1 .. p_copies loop
    loop cd := 1000000 + floor(random() * 9000000)::int; exit when not exists (select 1 from public.gx_sheets where code = cd); end loop;
    insert into public.gx_sheets (code, test_id, booklet_no, seat) values (cd, tid, (n - 1) % p_versions + 1, n);
  end loop;
  update public.gx_accounts set credits = credits - p_copies where profile_id = uid;
  insert into public.gx_ledger (profile_id, delta, kind, test_id, done_by) values (uid, -p_copies, 'test', tid, uid);
  return tid;
end $$;

-- 117's gx_get with the guest's logo
create or replace function public.gx_get(p_id bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare t public.gx_tests; a public.gx_accounts;
begin
  select * into t from public.gx_tests where id = p_id;
  if t.id is null or (t.owner is distinct from (select auth.uid()) and not coalesce(public.is_admin(), false)) then raise exception 'no such test'; end if;
  select * into a from public.gx_accounts where profile_id = t.owner;
  return jsonb_build_object('brand', jsonb_build_object('school', a.school, 'logo', a.logo, 'mark', 'kegeyliqm.uz'),
    'exam', jsonb_build_object('id', 'G' || t.id, 'title', t.title, 'held_on', t.held_on, 'created_at', t.created_at, 'parts', t.parts, 'lang', t.lang, 'versions', t.versions, 'copies', t.copies, 'b1', t.b1, 'b2', t.b2),
    'booklets', (select jsonb_agg(jsonb_build_object('no', b.no, 'version', b.no, 'lang', t.lang, 'b1', t.b1, 'b2', t.b2, 'parts', t.parts, 'items', b.items,
                   'students', (select count(*) from public.gx_sheets s where s.test_id = t.id and s.booklet_no = b.no)) order by b.no) from public.gx_booklets b where b.test_id = t.id),
    'sheets', (select jsonb_agg(jsonb_build_object('code', s.code, 'seat', s.seat, 'booklet', s.booklet_no, 'name', coalesce(s.name, ''), 'class', '', 'lang', t.lang, 'b1', t.b1, 'b2', t.b2, 'parts', t.parts, 'certs', '{}'::jsonb) order by s.seat)
                 from public.gx_sheets s where s.test_id = t.id));
end $$;

-- 116's admin functions with a notice to the teacher (Telegram when connected, and the bell)
create or replace function public.gx_admin_set(p_profile uuid, p_status text, p_note text default null)
returns void language plpgsql security definer set search_path = '' as $$
declare tr int := public.gx_set_int('trial'); was text;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if p_status not in ('waiting', 'approved', 'blocked') then raise exception 'unknown status'; end if;
  select status into was from public.gx_accounts where profile_id = p_profile;
  update public.gx_accounts set status = p_status, note = nullif(left(trim(coalesce(p_note, note, '')), 300), ''), decided_at = now(), decided_by = (select auth.uid()) where profile_id = p_profile;
  if not found then raise exception 'no such account'; end if;
  if p_status = 'approved' and tr > 0 and not exists (select 1 from public.gx_ledger where profile_id = p_profile and kind = 'trial') then
    update public.gx_accounts set credits = credits + tr where profile_id = p_profile;
    insert into public.gx_ledger (profile_id, delta, kind, note) values (p_profile, tr, 'trial', 'Free trial');
  end if;
  if p_status = 'approved' and was is distinct from 'approved' then
    insert into public.notifications (user_id, kind, title, body, link) values (p_profile, 'gx_ok', 'DTM testlari: hisobingiz tasdiqlandi · Akkauntıńız tastıyıqlandı',
      'Kitobchalar: ' || (select credits from public.gx_accounts where profile_id = p_profile), 'dtm.html');
  end if;
end $$;
create or replace function public.gx_admin_topup(p_profile uuid, p_booklets int, p_amount int default null, p_note text default null)
returns int language plpgsql security definer set search_path = '' as $$
declare c int;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if p_booklets is null or p_booklets = 0 or abs(p_booklets) > 10000 then raise exception 'booklets 1-10000'; end if;
  if p_amount is not null and (p_amount < 0 or p_booklets < 0) then raise exception 'a payment adds booklets'; end if;
  update public.gx_accounts set credits = credits + p_booklets where profile_id = p_profile and credits + p_booklets >= 0 returning credits into c;
  if c is null then raise exception 'not enough booklets'; end if;
  insert into public.gx_ledger (profile_id, delta, kind, amount, note) values (p_profile, p_booklets, case when p_amount is null then 'fix' else 'topup' end, p_amount, nullif(left(trim(coalesce(p_note, '')), 300), ''));
  if p_booklets > 0 then
    insert into public.notifications (user_id, kind, title, body, link) values (p_profile, 'gx_topup', 'DTM testlari: +' || p_booklets || ' kitobcha · kitapsha',
      'Hozir · Házir: ' || c, 'dtm.html');
  end if;
  return c;
end $$;
drop function if exists public.gx_admin_settings(int, int, int, text);
create or replace function public.gx_admin_settings(p_trial int, p_per_day int, p_max_copies int, p_pay_text text, p_max_versions int default 3)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if p_trial not between 0 and 1000 or p_per_day not between 1 and 100 or p_max_copies not between 1 and 300 or p_max_versions not between 1 and 6 then raise exception 'numbers out of range'; end if;
  insert into public.gx_settings values ('trial', p_trial::text), ('per_day', p_per_day::text), ('max_copies', p_max_copies::text), ('pay_text', left(coalesce(p_pay_text, ''), 1000)), ('max_versions', p_max_versions::text)
    on conflict (key) do update set value = excluded.value;
end $$;

do $$ declare f text; begin
  foreach f in array array['qx_list()', 'qx_set(bigint,boolean,boolean)', 'qx_student_results(uuid)', 'gx_me()', 'gx_set_logo(text)', 'gx_tg_code()', 'gx_tg_off()',
                           'gx_make(text,date,text[],text,text,text,int,int)', 'gx_get(bigint)', 'gx_admin_set(uuid,text,text)', 'gx_admin_topup(uuid,int,int,text)', 'gx_admin_settings(int,int,int,text,int)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;
