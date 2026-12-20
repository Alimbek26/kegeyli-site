-- 163: local AI — what a computer does: topic tagging, answer checks or both in turn (20 Dec 2026). Needs 129 (+145 for num_ctx). Safe to run twice.
-- Replaces qb_ai_clean_settings() (last changed by 145): same keys + 'mix' (both | tag | check) and 'mix_n' (topic jobs between two answer checks, 1–200).
-- Bridge 2.7 reads them; older bridges ignore unknown keys.

create or replace function public.qb_ai_clean_settings(s jsonb)
returns jsonb language sql immutable as $function$
  select jsonb_strip_nulls(jsonb_build_object(
    'workers', case when (s->>'workers') ~ '^[1-8]$' then (s->>'workers')::int end,
    'claim_batch', case when (s->>'claim_batch') ~ '^[0-9]{1,4}$' and (s->>'claim_batch')::int between 1 and 2000 then (s->>'claim_batch')::int end,
    'lease_hours', case when (s->>'lease_hours') ~ '^[0-9]{1,2}$' and (s->>'lease_hours')::int between 1 and 72 then (s->>'lease_hours')::int end,
    'hours', case when (s->>'hours') ~ '^([01][0-9]|2[0-3])-([01][0-9]|2[0-3])$' then s->>'hours' end,
    'num_ctx', case when (s->>'num_ctx') ~ '^[0-9]{4,6}$' and (s->>'num_ctx')::int between 4096 and 65536 then (s->>'num_ctx')::int end,
    'mix', case when s->>'mix' in ('both', 'tag', 'check') then s->>'mix' end,
    'mix_n', case when (s->>'mix_n') ~ '^[0-9]{1,3}$' and (s->>'mix_n')::int between 1 and 200 then (s->>'mix_n')::int end))
$function$;
