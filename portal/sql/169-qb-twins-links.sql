-- 169: twins part 2 (20 Dec 2026). Needs 168. Safe to run twice. Replaces nothing of 168.
-- 168 joins versions by twin_key = import_key without -kaa/-uz. Translations are named 'tr-kaa:<source id>' /
-- 'tr-uz:<source id>', so they never matched: here they take the twin_key of the question they were translated from.
--   * trigger qb_twin_tr (BEFORE insert or update of import_key; runs after qb_twin_fill because of its name)
--   * qb_link_twins() (SQL Editor, no grants): the same for old translations, plus maths questions from different
--     booklets with the same numbers/formulas and the same options (one to one, lowest ids first; the Uzbek row takes the
--     Karakalpak key, as the hand-matched pairs of 168). Rows whose
--     twin_key is already shared with the other language are never touched.
--   * qb_twins(ids): for the bank cards, the twin in the other language (only what qb_can lets the user see).

create or replace function public.qb_twin_tr()
returns trigger language plpgsql security definer set search_path = '' as $$
declare k text;
begin
  if new.import_key ~ '^tr-(kaa|uz):\d+$' then
    select s.twin_key into k from public.qb_questions s
     where s.id = substring(new.import_key from '^tr-(?:kaa|uz):(\d+)$')::bigint and s.lang <> new.lang;
    if k is not null then new.twin_key := k; end if;
  end if;
  return new;
end $$;
revoke all on function public.qb_twin_tr() from public, anon, authenticated;
drop trigger if exists qb_twin_tr on public.qb_questions;
create trigger qb_twin_tr before insert or update of import_key on public.qb_questions
  for each row execute function public.qb_twin_tr();

create or replace function public.qb_link_twins() returns int language plpgsql set search_path = '' as $$
declare n int := 0; c int;
begin
  -- translations take the key of their source (unless the source already has a twin in that language)
  update public.qb_questions t set twin_key = s.twin_key
    from public.qb_questions s
   where t.import_key ~ '^tr-(kaa|uz):\d+$' and s.id = substring(t.import_key from '^tr-(?:kaa|uz):(\d+)$')::bigint
     and s.lang <> t.lang and s.twin_key is not null and t.twin_key is distinct from s.twin_key
     and not exists (select 1 from public.qb_questions o where o.twin_key = s.twin_key and o.lang = t.lang)
     and not exists (select 1 from public.qb_questions o where o.twin_key = t.twin_key and o.lang <> t.lang);
  get diagnostics c = row_count; n := n + c;
  -- maths from different booklets: same numbers/formulas + same options; the uz row takes the kaa key (as the hand-matched pairs of 168)
  with m as (
    select q.id, q.lang, q.twin_key,
      regexp_replace(q.prompt, '[^0-9−\-+₀-₉⁰-⁹²³√=<>]', '', 'g') || '|' || (select string_agg(lower(regexp_replace(o, '\s', '', 'g')), '§' order by lower(regexp_replace(o, '\s', '', 'g'))) from jsonb_array_elements_text(q.options) o) sg
    from public.qb_questions q join public.qb_topics t on t.id = q.topic_id
    where t.subject = 'ma' and q.lang in ('uz', 'kaa') and q.status <> 'out' and q.twin_key is not null
      and not exists (select 1 from public.qb_questions o where o.twin_key = q.twin_key and o.lang <> q.lang)),
  k as (select twin_key, sg, row_number() over (partition by sg order by id) r from m where lang = 'kaa' and length(sg) > 3),
  z as (select id, sg, row_number() over (partition by sg order by id) r from m where lang = 'uz' and length(sg) > 3)
  update public.qb_questions q set twin_key = k.twin_key from z join k on k.sg = z.sg and k.r = z.r where q.id = z.id;
  get diagnostics c = row_count; n := n + c;
  return n;
end $$;
revoke all on function public.qb_link_twins() from public, anon, authenticated;

create or replace function public.qb_twins(p_ids bigint[])
returns table (id bigint, twin bigint, lang text, status text)
language sql stable security definer set search_path = '' as $$
  select distinct on (q.id) q.id, o.id, o.lang, o.status
    from public.qb_questions q join public.qb_questions o on o.twin_key = q.twin_key and o.lang <> q.lang
    join public.qb_topics t on t.id = o.topic_id
   where q.id = any (p_ids[1:200]) and q.lang in ('kaa', 'uz') and o.lang in ('kaa', 'uz') and o.status <> 'out'
     and public.qb_can(t.subject, o.lang)
   order by q.id, (o.status = 'ok') desc, o.id;
$$;
revoke all on function public.qb_twins(bigint[]) from public, anon;
grant execute on function public.qb_twins(bigint[]) to authenticated;
