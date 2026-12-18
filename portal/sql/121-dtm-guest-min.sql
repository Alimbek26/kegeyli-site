-- 121: other schools (dtm.html): a test needs at least N copies for every version (gx_settings.min_per_version, 10). Safe to run twice.
-- Needs 119. Replaces gx_me, gx_make and gx_admin_settings of 119: re-run 121 after 116, 117 or 119.
-- Why: one copy costs one booklet credit, but a test with 1 copy and 3 versions still gave 270 questions with their keys for 1 credit,
-- so the free trial was enough to copy a large part of the bank. Now 3 versions cost at least 30 credits.

insert into public.gx_settings values ('min_per_version', '10') on conflict (key) do nothing;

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
    'per_day', public.gx_set_int('per_day'), 'max_copies', public.gx_set_int('max_copies'), 'max_versions', greatest(1, public.gx_set_int('max_versions')), 'min_per_version', greatest(1, public.gx_set_int('min_per_version')), 'trial', public.gx_set_int('trial'),
    'pay_text', (select value from public.gx_settings where key = 'pay_text'),
    'ledger', case when a.status = 'approved' then coalesce((select jsonb_agg(jsonb_build_object('delta', l.delta, 'kind', l.kind, 'at', l.done_at, 'test', l.test_id) order by l.done_at desc)
        from (select * from public.gx_ledger where profile_id = uid order by done_at desc limit 20) l), '[]') end);
end $$;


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
  if p_copies < p_versions * greatest(1, public.gx_set_int('min_per_version')) then raise exception 'too few copies for the versions'; end if;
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


drop function if exists public.gx_admin_settings(int, int, int, text);
drop function if exists public.gx_admin_settings(int, int, int, text, int);
create or replace function public.gx_admin_settings(p_trial int, p_per_day int, p_max_copies int, p_pay_text text, p_max_versions int default 3, p_min_per_version int default 10)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if p_trial not between 0 and 1000 or p_per_day not between 1 and 100 or p_max_copies not between 1 and 300 or p_max_versions not between 1 and 6 or p_min_per_version not between 1 and 100 then raise exception 'numbers out of range'; end if;
  insert into public.gx_settings values ('trial', p_trial::text), ('per_day', p_per_day::text), ('max_copies', p_max_copies::text), ('pay_text', left(coalesce(p_pay_text, ''), 1000)), ('max_versions', p_max_versions::text), ('min_per_version', p_min_per_version::text)
    on conflict (key) do update set value = excluded.value;
end $$;

do $$ declare f text; begin
  foreach f in array array['gx_me()', 'gx_make(text,date,text[],text,text,text,int,int)', 'gx_admin_settings(int,int,int,text,int,int)'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;
