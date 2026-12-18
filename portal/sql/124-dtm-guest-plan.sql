-- 124: other schools (dtm.html) are offered a subject only when its topic plan is COMPLETE. Safe to run twice.
-- Needs 116. Replaces gx_ready of 116 (gx_options and gx_make read it): re-run 124 after 116.
-- Before: a subject was "ready" as soon as every topic that exists had an approved question, however few topics there were.
-- A Block plan with 12 of 30 topics entered would give a "Block" of 12 questions; more than 30 would run into the numbers of Block II.
-- Now the number of topics must equal the places of the part (10 compulsory, 30 Block), the same rule as qx_check for our school.

create or replace function public.gx_ready(p_lang text)
returns jsonb language sql stable security definer set search_path = '' as $$
  with subj as (select distinct t.subject s from public.qb_topics t where t.level = 'b'),
  ok as (select p, s, not exists (select 1 from public.qx_places(r.subject, r.level, r.lang) x where x.ok = 0)
                      and (select count(*) from public.qx_places(r.subject, r.level, r.lang)) = r.places good
           from (select 'ona' p, null::text s union all select 'mam', null union all select 'tar', null union all select 'b', s from subj) v
           cross join lateral public.qx_part(case when v.p = 'b' then 'b1' else v.p end, v.s, null, p_lang) r)
  select jsonb_build_object('m', coalesce((select jsonb_agg(p order by array_position(array['ona','mam','tar'], p)) from ok where p <> 'b' and good), '[]'),
                            'b', coalesce((select jsonb_agg(s order by s) from ok where p = 'b' and good), '[]'));
$$;
revoke all on function public.gx_ready(text) from public, anon, authenticated;
