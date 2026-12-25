-- 190: Application fee waiver on every university application (portal/universities.js, connector portal-mcp).
--   null = not set, 'requested' = asked for, 'yes' = given (or no fee), 'no' = refused, the fee must be paid
-- Replaces nothing. Needs 27. Safe to run twice. Who may read and write it: the same rules as the rest of the row.
alter table public.uni_applications add column if not exists fee_waiver text;
do $$ begin
  if not exists (select 1 from pg_constraint where conname = 'uni_applications_fee_waiver_check' and conrelid = 'public.uni_applications'::regclass) then
    alter table public.uni_applications add constraint uni_applications_fee_waiver_check check (fee_waiver in ('requested', 'yes', 'no'));
  end if;
end $$;
grant select (fee_waiver), insert (fee_waiver), update (fee_waiver) on public.uni_applications to authenticated;
notify pgrst, 'reload schema';
