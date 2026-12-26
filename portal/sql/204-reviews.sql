-- =====================================================================
-- 204: reviews of the school written on the website (kegeyliqm.uz/reviews/), checked in the portal (reviews.html), administrators only.
-- Run in Supabase → SQL Editor. Safe to run twice. Needs 01, 20 (notifications), 29 (cert_clean), 38 (forum_text_problem), 82 (abs_today), 186.
-- Replaces menu_counts() of 186 (one more number, "reviews"): after running 186 again, run this file again.
-- Edits sd_feature() of 151 in place (tables rv_* belong to "website"): after running 151 again, run this file again.
--
--  · Anybody writes, without an account → rv_add(). Nothing is public before an administrator presses "Publish".
--  · The website reads rv_public(): only published reviews, never the device mark or who decided.
--  · HONESTY RULE: a review is hidden only for one of the fixed reasons below (spam, insult, private, not about the school, twice).
--    "It criticises us" is not a reason and must not be added: the website says so to everybody.
--  · A student gives the first name and the grade only; a name with a space is refused.
--  · The notice (kind reg_rv_new, it also goes to Telegram) carries stars and who writes, never the name or the text.
-- Pages read NO table here: everything goes through the functions below.
-- =====================================================================

create table if not exists public.rv_reviews (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  kind text not null check (kind in ('parent', 'student', 'graduate', 'guest')),
  name text not null check (char_length(name) between 2 and 40),
  detail int check (detail between 5 and 2100),              -- student: grade 5-11, graduate: year
  stars int not null check (stars between 1 and 5),
  body text not null check (char_length(body) between 10 and 1000),
  lang text not null default 'kaa' check (lang in ('kaa', 'en', 'uz', 'ru')),
  status text not null default 'new' check (status in ('new', 'shown', 'hidden')),
  reason text check (reason in ('spam', 'insult', 'private', 'other', 'twice')),
  reply text not null default '' check (char_length(reply) <= 600),
  decided_at timestamptz,
  decided_by text not null default '',
  token_hash text not null default '',
  constraint rv_hidden_needs_reason check ((status = 'hidden') = (reason is not null))
);
create index if not exists rv_reviews_status on public.rv_reviews (status, id desc);
alter table public.rv_reviews enable row level security;
revoke all on public.rv_reviews from public, anon, authenticated;

-- ---------- the website: write ----------
create or replace function public.rv_add(p_form jsonb, p_token text) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare
  f jsonb := coalesce(p_form, '{}'::jsonb); k text := f ->> 'kind'; nm text := public.cert_clean(f ->> 'name', 60);
  bd text := btrim(regexp_replace(coalesce(f ->> 'body', ''), '[ \t\r]+', ' ', 'g')); lg text := coalesce(f ->> 'lang', 'kaa');
  yr int := extract(year from public.abs_today())::int; dt int; st int; pr text; h text; nid bigint;
begin
  if coalesce(f ->> 'website', '') <> '' then return jsonb_build_object('ok', true); end if;   -- filled in by robots only
  if char_length(coalesce(p_token, '')) not between 16 and 100 then return jsonb_build_object('ok', false, 'error', 'form'); end if;
  if coalesce(f ->> 'stars', '') !~ '^[1-5]$' then return jsonb_build_object('ok', false, 'error', 'stars'); end if;
  st := (f ->> 'stars')::int;
  if k is null or k not in ('parent', 'student', 'graduate', 'guest') then return jsonb_build_object('ok', false, 'error', 'kind'); end if;
  if char_length(nm) not between 2 and 40 or nm !~ '[[:alpha:]]' then return jsonb_build_object('ok', false, 'error', 'name'); end if;
  if k = 'student' and nm ~ '\s' then return jsonb_build_object('ok', false, 'error', 'first'); end if;
  if coalesce(f ->> 'detail', '') ~ '^\d{1,4}$' then dt := (f ->> 'detail')::int; end if;
  if k = 'student' and (dt is null or dt not between 5 and 11) then return jsonb_build_object('ok', false, 'error', 'grade'); end if;
  if k = 'graduate' and (dt is null or dt not between 2022 and yr) then dt := null; end if;
  if k in ('parent', 'guest') then dt := null; end if;
  if char_length(bd) < 10 then return jsonb_build_object('ok', false, 'error', 'short'); end if;
  if char_length(bd) > 1000 then return jsonb_build_object('ok', false, 'error', 'long'); end if;
  if lg not in ('kaa', 'en', 'uz', 'ru') then lg := 'kaa'; end if;
  pr := public.forum_text_problem(nm || ' ' || bd);
  if pr = 'phone' then return jsonb_build_object('ok', false, 'error', 'phone'); end if;
  if pr = 'words' then return jsonb_build_object('ok', false, 'error', 'polite'); end if;
  if bd ~* '(https?://|www\.|t\.me/)' then return jsonb_build_object('ok', false, 'error', 'links'); end if;
  h := md5('review:' || p_token);
  -- limits: 3 a day from one device (a family phone), 100 an hour in all (a parents' meeting)
  perform pg_advisory_xact_lock(2030001);
  if exists (select 1 from public.rv_reviews r where r.token_hash = h and r.body = bd) then return jsonb_build_object('ok', true); end if;   -- pressed twice
  if (select count(*) from public.rv_reviews r where r.token_hash = h and r.created_at > now() - interval '1 day') >= 3
     or (select count(*) from public.rv_reviews r where r.created_at > now() - interval '1 hour') >= 100
    then return jsonb_build_object('ok', false, 'error', 'limit'); end if;
  insert into public.rv_reviews (kind, name, detail, stars, body, lang, token_hash) values (k, nm, dt, st, bd, lg, h) returning id into nid;
  -- one unread notice at a time is enough: at a parents' meeting the phone must not ring 60 times
  insert into public.notifications (user_id, kind, title, body, link)
  select p.id, 'reg_rv_new', '⭐ Mektep haqqında jańa pikir · new review: ' || repeat('★', st) || repeat('☆', 5 - st), null, 'reviews.html'
    from public.profiles p where p.role = 'admin'
     and not exists (select 1 from public.notifications n where n.user_id = p.id and n.kind = 'reg_rv_new' and n.read_at is null and n.created_at > now() - interval '3 hours');
  return jsonb_build_object('ok', true);
end $$;
revoke all on function public.rv_add(jsonb, text) from public;
grant execute on function public.rv_add(jsonb, text) to anon, authenticated;

-- ---------- the website: read ----------
create or replace function public.rv_public(p_n int default 300) returns jsonb
language sql stable security definer set search_path = '' as $$
  with s as (select * from public.rv_reviews where status = 'shown')
  select jsonb_build_object(
    'n', (select count(*) from s), 'avg', (select round(avg(stars), 1) from s),
    'dist', (select jsonb_agg((select count(*) from s where s.stars = g) order by g) from generate_series(1, 5) g),
    'items', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'kind', x.kind, 'name', x.name, 'detail', x.detail, 'stars', x.stars, 'body', x.body,
        'lang', x.lang, 'on', (x.created_at at time zone 'Asia/Tashkent')::date, 'reply', nullif(x.reply, '')) order by x.id desc)
      from (select * from s order by id desc limit least(greatest(coalesce(p_n, 300), 1), 300)) x), '[]'::jsonb))
$$;
revoke all on function public.rv_public(int) from public;
grant execute on function public.rv_public(int) to anon, authenticated;

-- ---------- the portal ----------
create or replace function public.rv_desk(p_action text, p_req jsonb default '{}'::jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); q jsonb := coalesce(p_req, '{}'::jsonb); who text; r public.rv_reviews; tx text;
begin
  if me is null or not coalesce(public.is_admin(), false) then raise exception 'rv: no rights' using errcode = '42501'; end if;
  select coalesce(nullif(btrim(full_name), ''), 'admin') into who from public.profiles where id = me;
  if p_action <> 'list' then
    if coalesce(q ->> 'id', '') ~ '^\d{1,15}$' then select * into r from public.rv_reviews where id = (q ->> 'id')::bigint for update; end if;
    if r.id is null then return jsonb_build_object('ok', false, 'error', 'found'); end if;
  end if;
  if p_action = 'show' then
    update public.rv_reviews set status = 'shown', reason = null, decided_at = now(), decided_by = who where id = r.id;
  elsif p_action = 'hide' then
    if coalesce(q ->> 'reason', '') not in ('spam', 'insult', 'private', 'other', 'twice') then return jsonb_build_object('ok', false, 'error', 'reason'); end if;
    update public.rv_reviews set status = 'hidden', reason = q ->> 'reason', decided_at = now(), decided_by = who where id = r.id;
  elsif p_action = 'reply' then
    tx := btrim(coalesce(q ->> 'text', ''));
    if char_length(tx) > 600 then return jsonb_build_object('ok', false, 'error', 'long'); end if;
    update public.rv_reviews set reply = tx where id = r.id;
  elsif p_action = 'delete' then
    if r.status <> 'hidden' then return jsonb_build_object('ok', false, 'error', 'hidefirst'); end if;
    delete from public.rv_reviews where id = r.id;
  elsif p_action <> 'list' then
    return jsonb_build_object('ok', false, 'error', 'action');
  end if;
  return jsonb_build_object('ok', true, 'items', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'at', x.created_at, 'kind', x.kind, 'name', x.name,
      'detail', x.detail, 'stars', x.stars, 'body', x.body, 'lang', x.lang, 'status', x.status, 'reason', x.reason, 'reply', x.reply, 'decided_at', x.decided_at,
      'decided_by', x.decided_by) order by x.id desc) from public.rv_reviews x), '[]'::jsonb));
end $$;
revoke all on function public.rv_desk(text, jsonb) from public, anon;
grant execute on function public.rv_desk(text, jsonb) to authenticated;

-- ---------- the number in the portal menu (186 plus "reviews") ----------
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
    'guests', case when adm then (select count(*) from public.gx_accounts g where g.status = 'waiting') else 0 end,
    'reviews', case when adm then (select count(*) from public.rv_reviews v where v.status = 'new') else 0 end) into res;
  return res;
end $$;
revoke all on function public.menu_counts() from public, anon;
grant execute on function public.menu_counts() to authenticated;

-- ---------- storage dashboard: these tables belong to "website" ----------
do $do$
declare d text;
begin
  if to_regprocedure('public.sd_feature(text,text)') is null then return; end if;
  d := pg_get_functiondef('public.sd_feature(text,text)'::regprocedure);
  if position('^(assistant_|rv_)' in d) = 0 then execute replace(d, '^assistant_', '^(assistant_|rv_)'); end if;
end $do$;
