-- 202: Control panel tab "Avtomat postlar" (automatic website posts): a switch for each kind of post and for each person.
-- Needs 153. Replaces cp_tools() of 153 (new tool 'auto'): re-run 202 after 153. Safe to run twice. No existing data is changed.
-- One line per change in auto_post_log; the newest line decides. The website build (_src/bdaypost.py) asks auto_post_rules() and uses the state
-- at the START of the post's day (Tashkent), so a later change never adds or removes an older post.
-- A new kind of post = one word in auto_post_kinds() + a row in KINDS of portal/control-auto.js + the build.
create table if not exists public.auto_post_log (
  id bigint generated always as identity primary key,
  kind text not null,
  who text not null default '',      -- '' = the whole kind, else the teacher's slug
  is_on boolean not null,
  at timestamptz not null default now(),
  by_id uuid,
  by_name text
);
create index if not exists auto_post_log_last on public.auto_post_log (kind, who, id desc);
alter table public.auto_post_log enable row level security;
revoke all on public.auto_post_log from public, anon, authenticated;

create or replace function public.auto_post_kinds()
returns text[] language sql immutable set search_path = '' as $$ select array['teacher_bday'] $$;
revoke all on function public.auto_post_kinds() from public, anon, authenticated;

create or replace function public.cp_tools()
returns text[] language sql immutable set search_path = '' as $$
  select array['storage', 'jobs', 'backups', 'errors', 'notices', 'changes', 'alerts', 'team', 'auto']
$$;
revoke all on function public.cp_tools() from public, anon, authenticated;

-- for the website build (public key): switches only, never who pressed them
create or replace function public.auto_post_rules()
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('k', kind, 'w', who, 'on', is_on, 'at', at) order by id), '[]'::jsonb) from public.auto_post_log
$$;
revoke all on function public.auto_post_rules() from public;
grant execute on function public.auto_post_rules() to anon, authenticated;

create or replace function public.auto_post_home()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
begin
  perform public.cp_need('auto');
  return jsonb_build_object(
    'now', (select coalesce(jsonb_agg(jsonb_build_object('k', s.kind, 'w', s.who, 'on', s.is_on)), '[]'::jsonb)
              from (select distinct on (kind, who) kind, who, is_on from public.auto_post_log order by kind, who, id desc) s),
    'log', (select coalesce(jsonb_agg(jsonb_build_object('k', l.kind, 'w', l.who, 'on', l.is_on, 'at', l.at, 'by', l.by_name) order by l.id desc), '[]'::jsonb)
              from (select * from public.auto_post_log order by id desc limit 20) l));
end $$;
revoke all on function public.auto_post_home() from public, anon;
grant execute on function public.auto_post_home() to authenticated;

create or replace function public.auto_post_set(p_kind text, p_who text, p_on boolean)
returns void language plpgsql security definer set search_path = '' as $$
declare v_who text := coalesce(p_who, ''); v_old boolean;
begin
  perform public.cp_need('auto');
  if p_on is null or p_kind is null or not (p_kind = any(public.auto_post_kinds())) then raise exception 'auto: unknown kind'; end if;
  if v_who <> '' and v_who !~ '^[a-z0-9-]{2,80}$' then raise exception 'auto: unknown person'; end if;
  perform pg_advisory_xact_lock(hashtext('auto_post_log'));
  select is_on into v_old from public.auto_post_log where kind = p_kind and who = v_who order by id desc limit 1;
  if coalesce(v_old, true) = p_on then return; end if;   -- no line = on
  insert into public.auto_post_log (kind, who, is_on, by_id, by_name)
  values (p_kind, v_who, p_on, (select auth.uid()), (select full_name from public.profiles where id = (select auth.uid())));
end $$;
revoke all on function public.auto_post_set(text, text, boolean) from public, anon;
grant execute on function public.auto_post_set(text, text, boolean) to authenticated;
