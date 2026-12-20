-- 162: level mix of the test builder. Run in the Supabase SQL Editor; it only reads (it raises its report as an error, nothing is saved).
-- It picks 4 versions the way qx_make / gx_make do and prints easy/medium/hard per version.
-- Expect 30-place parts close to 9/15/6 and 10-place parts close to 3/5/2; a small bank (few questions per place) can come out less even.
do $$
declare r record; pl record; v int; seen bigint[]; picks bigint[]; pas bigint[]; wants smallint[]; lv int; qid bigint; lastp bigint; dl smallint; lft int[]; outp text := ''; pt text[];
begin
  foreach pt slice 1 in array array[['b1','huq','kaa'],['mam','','uz'],['tar','','uz'],['b1','bio','uz']] loop
  seen := '{}';
  for v in 1..4 loop
    select * into r from public.qx_part(pt[1], nullif(pt[2],''), null, pt[3]);
    picks := '{}'; pas := '{}'; lv := 0;
    wants := public.qx_level_plan((select count(*) from public.qx_places(r.subject, r.level, r.lang))::int);
    lft := array[(select count(*) from unnest(wants) w where w = 1), (select count(*) from unnest(wants) w where w = 2), (select count(*) from unnest(wants) w where w = 3)]::int[];
    for pl in select * from public.qx_places(r.subject, r.level, r.lang) loop
      lv := lv + 1;
      select x.id, x.passage_id, x.lvl into qid, lastp, dl from public.qx_pick(pl.topic_id, r.lang, pas, seen, wants[lv], lft, true) x;
      if dl is not null then lft[dl] := lft[dl] - 1; end if;
      picks := picks || qid; seen := seen || qid;
    end loop;
    outp := outp || format('%s/%s v%s %s; ', pt[1]||pt[2], pt[3], v, public.qx_level_mix((select jsonb_agg(jsonb_build_object('q',p)) from unnest(picks) p)));
  end loop; end loop;
  raise exception '%', outp;
end $$;
