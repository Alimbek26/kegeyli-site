-- 186: other schools in one place (portal/guests.html) and approval in one step. Safe to run twice. Needs 116, 119, 146, 182.
-- Replaces gx_register() of 116 (new last argument p_match; the old version is dropped), gx_admin_set() of 119, gx_admin() of 182 and
-- menu_counts() of 146 (+ "guests" = accounts of other schools waiting for approval): run 186 again after any of them.
-- match_asked = the account was made on match.html (university match), not on dtm.html (DTM tests). Its first approval switches the match on.
alter table public.gx_accounts add column if not exists match_asked boolean not null default false;
update public.gx_accounts a set match_asked = true from auth.users u
 where u.id = a.profile_id and not a.match_asked and u.raw_user_meta_data->>'gm_match' = 'true';

drop function if exists public.gx_register(text, text, text, text);
create or replace function public.gx_register(p_name text, p_school text, p_region text default null, p_phone text default null, p_match boolean default false)
returns void language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); p public.profiles; nm text := left(trim(coalesce(p_name, '')), 120); sc text := left(trim(coalesce(p_school, '')), 160); is_new boolean;
begin
  if uid is null then raise exception 'sign in first'; end if;
  select * into p from public.profiles where id = uid for update;
  if not found or not (p.role = 'guest' or (p.role = 'pending' and p.requested_role is null)) then raise exception 'school accounts use the question bank'; end if;
  if exists (select 1 from public.students where profile_id = uid) or exists (select 1 from public.teachers where profile_id = uid) then raise exception 'school accounts use the question bank'; end if;
  if char_length(nm) < 3 or char_length(sc) < 3 then raise exception 'name and school are needed'; end if;
  is_new := not exists (select 1 from public.gx_accounts where profile_id = uid);
  update public.profiles set role = 'guest', full_name = nm, phone = coalesce(nullif(left(trim(coalesce(p_phone, '')), 30), ''), phone) where id = uid;
  insert into public.gx_accounts (profile_id, full_name, school, region, phone, match_asked) values (uid, nm, sc, nullif(left(trim(coalesce(p_region, '')), 120), ''), nullif(left(trim(coalesce(p_phone, '')), 30), ''), coalesce(p_match, false))
    on conflict (profile_id) do update set full_name = excluded.full_name, school = excluded.school, region = excluded.region, phone = excluded.phone, match_asked = public.gx_accounts.match_asked or excluded.match_asked
      where public.gx_accounts.status = 'waiting';
  if is_new then perform public.reg_notify_admins('reg_guest', nm || ' · ' || sc, case when p_match then 'Universitetlerdi saralaw: jańa másláhátshi · Universitet saralash: yangi maslahatchi'
    else 'DTM testleri: jańa muǵallim · DTM testlari: yangi o‘qituvchi' end, 'guests.html'); end if;
end $$;

create or replace function public.gx_admin_set(p_profile uuid, p_status text, p_note text default null)
returns void language plpgsql security definer set search_path = '' as $$
declare tr int := public.gx_set_int('trial'); was text; ask boolean;
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  if p_status not in ('waiting', 'approved', 'blocked') then raise exception 'unknown status'; end if;
  select status, match_asked into was, ask from public.gx_accounts where profile_id = p_profile;
  update public.gx_accounts set status = p_status, note = nullif(left(trim(coalesce(p_note, note, '')), 300), ''), decided_at = now(), decided_by = (select auth.uid()) where profile_id = p_profile;
  if not found then raise exception 'no such account'; end if;
  -- signed up on match.html: the first approval switches the university match on too
  if p_status = 'approved' and was = 'waiting' and ask then update public.gx_accounts set match_on = true where profile_id = p_profile; end if;
  if p_status = 'approved' and tr > 0 and not exists (select 1 from public.gx_ledger where profile_id = p_profile and kind = 'trial') then
    update public.gx_accounts set credits = credits + tr where profile_id = p_profile;
    insert into public.gx_ledger (profile_id, delta, kind, note) values (p_profile, tr, 'trial', 'Free trial');
  end if;
  if p_status = 'approved' and was is distinct from 'approved' then
    insert into public.notifications (user_id, kind, title, body, link) values (p_profile, 'gx_ok', case when ask then 'Universitetlerdi saralaw: akkauntıńız tastıyıqlandı · Hisobingiz tasdiqlandi' else 'DTM testlari: hisobingiz tasdiqlandi · Akkauntıńız tastıyıqlandı' end,
      case when ask then null else 'Kitobchalar: ' || (select credits from public.gx_accounts where profile_id = p_profile) end, case when ask then 'match.html' else 'dtm.html' end);
  end if;
end $$;

create or replace function public.gx_admin()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  if not coalesce(public.is_admin(), false) then raise exception 'only an admin'; end if;
  return jsonb_build_object('settings', (select jsonb_object_agg(key, value) from public.gx_settings),
    'accounts', coalesce((select jsonb_agg(jsonb_build_object('id', a.profile_id, 'full_name', a.full_name, 'school', a.school, 'region', a.region, 'phone', a.phone,
        'email', (select u.email from auth.users u where u.id = a.profile_id), 'status', a.status, 'credits', a.credits, 'note', a.note, 'created_at', a.created_at,
        'tests', (select count(*) from public.gx_tests t where t.owner = a.profile_id), 'used', (select coalesce(-sum(delta), 0) from public.gx_ledger l where l.profile_id = a.profile_id and l.kind = 'test'),
        'paid', (select coalesce(sum(amount), 0) from public.gx_ledger l where l.profile_id = a.profile_id and l.kind = 'topup'),
        'last', (select max(created_at) from public.gx_tests t where t.owner = a.profile_id),
        'match_on', a.match_on, 'match_asked', a.match_asked,
        'match_students', (select count(*) from public.gm_students s where s.owner = a.profile_id),
        'match_runs', (select count(*) from public.um_runs r where r.created_by = a.profile_id and r.status = 'done'
                          and r.created_at >= date_trunc('month', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent'),
        'match_cost', (select coalesce(sum(cost), 0) from public.um_runs r where r.created_by = a.profile_id
                          and r.created_at >= date_trunc('month', now() at time zone 'Asia/Tashkent') at time zone 'Asia/Tashkent')) order by a.status = 'waiting' desc, a.created_at desc) from public.gx_accounts a), '[]'));
end $$;

create or replace function public.menu_counts() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); adm boolean; desk boolean; mine text[]; res jsonb;
begin
  if me is null or not coalesce(public.is_staff(), false) then return '{}'::jsonb; end if;
  adm := coalesce(public.is_admin(), false); desk := coalesce(public.cert_desk_admin(), false); mine := public.abs_my_classes();
  select jsonb_build_object(
    'absence', (select count(*) from public.abs_requests a where a.status = 'New' and (public.abs_admin() or a.class = any (mine))),
    'portfolio', (select count(*) from public.portfolio_items i where i.status = 'waiting'
                   and (i.confirmer_id = me or public.portfolio_staff(i.student_id))),
    'certs', case when desk then (select count(*) from public.issued_certs c
                   where c.status = 'Draft' and c.deleted_at is null and c.stamp_req_at is not null) else 0 end,
    'tests', (select count(*) from public.tp_questions q where q.status = 'draft'
                   and (adm or exists (select 1 from public.tp_reviewers r where r.profile_id = me and r.subject = q.subject))),
    'reports', (select count(*) from public.staff_reports r where r.status = 'submitted'
                   and r.author_id is distinct from me and (r.reviewer_id = me or adm)),
    'accounts', case when adm then (select count(*) from public.profiles p where p.role = 'pending') else 0 end,
    'admission', case when adm then (select count(*) from public.ik_requests k where k.status = 'new') else 0 end,
    'guests', case when adm then (select count(*) from public.gx_accounts g where g.status = 'waiting') else 0 end) into res;
  return res;
end $$;

do $$ declare f text; begin
  foreach f in array array['gx_register(text,text,text,text,boolean)', 'gx_admin_set(uuid,text,text)', 'gx_admin()', 'menu_counts()'] loop
    execute format('revoke all on function public.%s from public, anon', f); execute format('grant execute on function public.%s to authenticated', f); end loop;
end $$;
