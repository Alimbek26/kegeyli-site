-- 159: DTM question bank — places ↔ curriculum topics (20 Dec 2026). Needs 110 and 158. Safe to run twice. Replaces nothing.
--
-- Step 2 of "Topics": every place of a test (qb_topics: 1–10 compulsory, 1–30 block) is linked to the curriculum
-- topics (qb_curriculum, sql/158) that its questions may come from.
--   * a link is a proposal ('ai', loaded from the SQL Editor) until a subject teacher or an admin confirms it ('ok');
--   * teachers and admins confirm, add and remove links only through qb_mz_link_* below, limited by qb_can;
--   * both sides must be the same subject; removing a place or a topic removes its links.
-- Later step (asked for first): a topic on every question, chosen among the topics of its place.

create table if not exists public.qb_topic_mz (
  topic_id bigint not null references public.qb_topics(id) on delete cascade,
  mz_id bigint not null references public.qb_curriculum(id) on delete cascade,
  status text not null default 'ai' check (status in ('ai', 'ok')),
  checked_by uuid references public.profiles(id) on delete set null,
  checked_at timestamptz,
  created_at timestamptz not null default now(),
  primary key (topic_id, mz_id)
);
create index if not exists qb_topic_mz_mz on public.qb_topic_mz (mz_id);
comment on table public.qb_topic_mz is 'Place of a test (qb_topics) ↔ curriculum topic (qb_curriculum). ai = proposal, ok = confirmed by a person.';
alter table public.qb_topic_mz enable row level security;
revoke all on public.qb_topic_mz from anon, authenticated;

-- same subject on both sides (a link from Maths place to a Physics topic is refused)
create or replace function public.qb_topic_mz_guard() returns trigger
language plpgsql set search_path = '' as $$
begin
  if (select subject from public.qb_topics where id = new.topic_id) is distinct from
     (select subject from public.qb_curriculum where id = new.mz_id) then
    raise exception 'topic of another subject';
  end if;
  return new;
end $$;
drop trigger if exists qb_topic_mz_guard on public.qb_topic_mz;
create trigger qb_topic_mz_guard before insert or update on public.qb_topic_mz for each row execute function public.qb_topic_mz_guard();

-- ===== reading: all links of one subject =====
create or replace function public.qb_mz_links(p_subject text)
returns table (topic_id bigint, level text, pos int, place text, mz_id bigint, status text)
language sql stable security definer set search_path = '' as $$
  select l.topic_id, t.level, t.pos, t.name, l.mz_id, l.status
    from public.qb_topic_mz l join public.qb_topics t on t.id = l.topic_id
   where t.subject = p_subject and public.qb_can(p_subject, null)
   order by t.level desc, t.pos, l.mz_id;
$$;

-- ===== the places of one subject (both levels), for the "by place" view =====
create or replace function public.qb_mz_places(p_subject text)
returns table (topic_id bigint, level text, pos int, place text, lang text)
language sql stable security definer set search_path = '' as $$
  select t.id, t.level, t.pos, t.name, t.lang from public.qb_topics t
   where t.subject = p_subject and public.qb_can(p_subject, null)
   order by t.level desc, t.pos, t.lang;
$$;

-- ===== writing =====
-- add (as confirmed) or remove one link
create or replace function public.qb_mz_link_set(p_topic bigint, p_mz bigint, p_on boolean)
returns boolean language plpgsql security definer set search_path = '' as $$
declare sj text;
begin
  select subject into sj from public.qb_topics where id = p_topic;
  if sj is null or not public.qb_can(sj, null) then raise exception 'no rights for this subject'; end if;
  if p_on then
    insert into public.qb_topic_mz (topic_id, mz_id, status, checked_by, checked_at) values (p_topic, p_mz, 'ok', (select auth.uid()), now())
      on conflict (topic_id, mz_id) do update set status = 'ok', checked_by = excluded.checked_by, checked_at = excluded.checked_at;
  else
    delete from public.qb_topic_mz where topic_id = p_topic and mz_id = p_mz;
  end if;
  return found;
end $$;

-- confirm every proposal of one place
create or replace function public.qb_mz_link_confirm(p_topic bigint)
returns int language plpgsql security definer set search_path = '' as $$
declare sj text; n int;
begin
  select subject into sj from public.qb_topics where id = p_topic;
  if sj is null or not public.qb_can(sj, null) then raise exception 'no rights for this subject'; end if;
  update public.qb_topic_mz set status = 'ok', checked_by = (select auth.uid()), checked_at = now() where topic_id = p_topic and status = 'ai';
  get diagnostics n = row_count; return n;
end $$;

revoke all on function public.qb_topic_mz_guard() from public, anon, authenticated;
do $$ declare f text; begin
  foreach f in array array['qb_mz_links(text)', 'qb_mz_places(text)', 'qb_mz_link_set(bigint,bigint,boolean)', 'qb_mz_link_confirm(bigint)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
