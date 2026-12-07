-- Test only. Columns that exist in the live Supabase database but that no portal/sql file creates
-- (they were added by hand in the dashboard). Run by tests/run.sh right after 08-events.sql.
alter table public.events add column if not exists grades int[];
alter table public.events add column if not exists arrive_by jsonb;
-- Supabase dashboard's "enable RLS automatically" event-trigger function (made by Supabase, not by a portal file)
create or replace function public.rls_auto_enable() returns event_trigger language plpgsql as $$ begin end $$;
