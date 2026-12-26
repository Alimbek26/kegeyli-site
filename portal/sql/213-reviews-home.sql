-- =====================================================================
-- 213: an administrator chooses which published reviews stand on the home page (up to three).
-- Run in Supabase → SQL Editor. Safe to run twice. Needs 204.
-- Replaces rv_public() and rv_desk() of 204: after running 204 again, run this file again.
--
--  · rv_desk('home', {id, on}): only a published review, three at most. Taking a review off the website also takes it off the home page.
--  · rv_public() gets one more key, "home" = the chosen reviews, the first chosen first. Everything else in the answer stays as it was,
--    so the number of reviews and the average still count EVERY published review, also the critical ones.
--  · Nobody chosen → the website shows the newest three, as before.
-- =====================================================================

alter table public.rv_reviews add column if not exists home_at timestamptz;   -- chosen for the home page (when); null = not chosen
do $$ begin
  if not exists (select 1 from pg_constraint where conname = 'rv_home_is_shown' and conrelid = 'public.rv_reviews'::regclass) then
    alter table public.rv_reviews add constraint rv_home_is_shown check (home_at is null or status = 'shown');
  end if;
end $$;

-- ---------- the website: read ----------
create or replace function public.rv_public(p_n int default 300) returns jsonb
language sql stable security definer set search_path = '' as $$
  with s as (select v.*, jsonb_build_object('id', v.id, 'kind', v.kind, 'name', v.name, 'detail', v.detail, 'stars', v.stars, 'body', v.body,
        'lang', v.lang, 'on', (v.created_at at time zone 'Asia/Tashkent')::date, 'reply', nullif(v.reply, '')) as pub
      from public.rv_reviews v where v.status = 'shown')
  select jsonb_build_object(
    'n', (select count(*) from s), 'avg', (select round(avg(stars), 1) from s),
    'dist', (select jsonb_agg((select count(*) from s where s.stars = g) order by g) from generate_series(1, 5) g),
    'home', coalesce((select jsonb_agg(s.pub order by s.home_at, s.id) from s where s.home_at is not null), '[]'::jsonb),
    'items', coalesce((select jsonb_agg(x.pub order by x.id desc)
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
  if p_action = 'home' then perform pg_advisory_xact_lock(2130001); end if;   -- two administrators pressing at once: never four
  if p_action <> 'list' then
    if coalesce(q ->> 'id', '') ~ '^\d{1,15}$' then select * into r from public.rv_reviews where id = (q ->> 'id')::bigint for update; end if;
    if r.id is null then return jsonb_build_object('ok', false, 'error', 'found'); end if;
  end if;
  if p_action = 'show' then
    update public.rv_reviews set status = 'shown', reason = null, decided_at = now(), decided_by = who where id = r.id;
  elsif p_action = 'hide' then
    if coalesce(q ->> 'reason', '') not in ('spam', 'insult', 'private', 'other', 'twice') then return jsonb_build_object('ok', false, 'error', 'reason'); end if;
    update public.rv_reviews set status = 'hidden', reason = q ->> 'reason', home_at = null, decided_at = now(), decided_by = who where id = r.id;
  elsif p_action = 'home' then
    if coalesce(q ->> 'on', '') = 'true' then
      if r.status <> 'shown' then return jsonb_build_object('ok', false, 'error', 'notshown'); end if;
      if r.home_at is null then
        if (select count(*) from public.rv_reviews where home_at is not null) >= 3 then return jsonb_build_object('ok', false, 'error', 'three'); end if;
        update public.rv_reviews set home_at = clock_timestamp() where id = r.id;
      end if;
    else
      update public.rv_reviews set home_at = null where id = r.id;
    end if;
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
      'decided_by', x.decided_by, 'home', x.home_at is not null) order by x.id desc) from public.rv_reviews x), '[]'::jsonb));
end $$;
revoke all on function public.rv_desk(text, jsonb) from public, anon;
grant execute on function public.rv_desk(text, jsonb) to authenticated;
