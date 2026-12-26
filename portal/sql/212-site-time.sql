-- =====================================================================
-- 212: timetable, bell times, one-day changes and the school calendar, changed in the portal (sitetime.html) instead of in the code.
-- Run in Supabase → SQL Editor. Safe to run twice (what was saved in the portal stays). Needs 01 (is_admin), 151 (sd_feature), 211 (stf_people).
-- Edits in place: sd_feature() of 151 and obs_remind() of 81 (lesson times from here). After running 151 or 81 again, run this file again.
--
--  · Administrators only. One row of tc_docs = one part, saved as a whole:
--      subj    the subjects: [[key, Karakalpak, English, Uzbek, Russian, colour], …]
--      bells   the lesson times: [["09:00", "09:45"], …]
--      table   the timetable of today: {from, classes: {"5-A": {"mon": {"2": [[subject key, teacher slug], …]}}}}; two entries = two groups at one time
--      table2  the timetable prepared for later; from = '' while it is only a draft
--      cal     the school year: {year, terms: [[first day, last day] × 4], off: [{d, k} | {d, n: [4 names]}]}; the holidays are the days between the terms
--      cal2    the calendar of the next year, prepared early
--  · table2 becomes table on its day `from`; cal2 becomes cal on the day after the last lesson of the old year. By itself: tc_public() answers with the
--    right one, tc_turn() moves the rows when somebody opens the portal page.
--  · tc_changes_t: substitutes, cancelled, moved and extra lessons, teachers away. The website and the portal read them live from tc_changes().
--    They are public (names of teachers, the note): the page says so.
--  · tc_names: the short name of a teacher in the timetable ("Example A"), made once and then kept.
--  · The website build (_src/timelive.py) reads tc_public(). The first values are the ones of the website today, so running this changes nothing there.
-- Pages read NO table here: everything goes through the functions below.
-- =====================================================================

create table if not exists public.tc_docs (
  id text primary key check (id in ('subj', 'bells', 'table', 'table2', 'cal', 'cal2')),
  data jsonb not null,                                       -- cleaned by tc_clean()
  rev int not null default 1,                                -- goes up at every change: two people cannot overwrite each other
  updated_at timestamptz not null default now(),
  by_name text not null default ''
);
create table if not exists public.tc_log (
  id bigint generated always as identity primary key,
  doc text not null,
  rev int not null,
  at timestamptz not null default now(),
  by_id uuid,
  by_name text not null default '',
  data jsonb not null
);
create index if not exists tc_log_doc on public.tc_log (doc, id desc);
create table if not exists public.tc_names (slug text primary key, short text not null unique);
create table if not exists public.tc_changes_t (
  id bigint generated always as identity primary key,
  d date not null,
  k text not null check (k in ('sub', 'cancel', 'add', 'move', 'away')),
  c text not null default '',                                -- class
  p int,                                                     -- lesson
  q int,                                                     -- move: the new lesson
  t text not null default '',                                -- teacher who comes (sub, add) or is away (away)
  o text not null default '',                                -- teacher who is replaced
  s text not null default '',                                -- subject (add; sub when it changes too)
  n text not null default '',                                -- note, public
  at timestamptz not null default now(),
  by_id uuid,
  by_name text not null default ''
);
create index if not exists tc_changes_day on public.tc_changes_t (d);

do $$ declare x text; begin
  foreach x in array array['tc_docs', 'tc_log', 'tc_names', 'tc_changes_t'] loop
    execute format('alter table public.%I enable row level security', x);
    execute format('revoke all on public.%I from public, anon, authenticated', x);
  end loop;
end $$;

-- the values of the code on 26 Dec 2026 (python3 _src/timelive.py seed)
insert into public.tc_docs (id, data) values
  ('subj', '{"list":[["Ana til","Ana tili","Native language","Ona tili","Родной язык","#a3202c"],["Ozbek til","Ózbek tili","Uzbek","O‘zbek tili","Узбекский язык","#c2410c"],["Russ til","Rus tili","Russian","Rus tili","Русский язык","#b45309"],["Inglis til","Ingliz tili","English","Ingliz tili","Английский язык","#7c3aed"],["Matematika","Matematika","Mathematics","Matematika","Математика","#0b5f78"],["Informatika","Informatika","Computer science","Informatika","Информатика","#0e7490"],["Fizika","Fizika","Physics","Fizika","Физика","#1d4ed8"],["Ximiya","Ximiya","Chemistry","Kimyo","Химия","#047857"],["Biologiya","Biologiya","Biology","Biologiya","Биология","#15803d"],["Geografiya","Geografiya","Geography","Geografiya","География","#4d7c0f"],["Tariyx","Tariyx","History","Tarix","История","#92400e"],["Kelajak soati","Keleshek saatı","Future Hour","Kelajak soati","Час будущего","#0f766e"],["Tarbiya","Tárbiya","Character education","Tarbiya","Воспитание","#be185d"],["Dene tarbiya","Dene tárbiyası","Physical education","Jismoniy tarbiya","Физкультура","#dc2626"],["JSHSHT","Shaqırıwǵa shekemgi tayarlıq","Pre-conscription training","Chaqiruvga qadar tayyorgarlik","Допризывная подготовка","#475569"],["ART","ART","Art","ART","ИЗО (ART)","#db2777"],["Texnologiya","Texnologiya","Technology","Texnologiya","Технология","#6d28d9"]]}'),
  ('bells', '{"list":[["09:00","09:45"],["09:50","10:35"],["10:40","11:25"],["11:35","12:20"],["12:25","13:10"],["13:40","14:25"],["14:30","15:15"],["15:20","16:05"]]}'),
  ('cal', '{"year":"2026/2027","terms":[["2026-09-02","2026-11-03"],["2026-11-10","2026-12-20"],["2027-01-18","2027-03-19"],["2027-03-29","2027-05-25"]],"off":[{"d":"2026-10-01","k":"teachers"},{"d":"2026-12-08","k":"constitution"},{"d":"2026-12-31","k":"ny_extra"},{"d":"2027-01-01","k":"newyear"},{"d":"2027-01-02","k":"ny_off"},{"d":"2027-03-08","k":"women"}]}'),
  ('table', '{"from":"2026-12-17","classes":{"5-A":{"mon":{"2":[["Ana til","joldasbaev-bazarbay"]],"3":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","jalgasova-orkenay"]],"4":[["Matematika","orazalieva-risgul"],["Matematika","dilmuratov-damir"]],"5":[["Matematika","orazalieva-risgul"],["Matematika","dilmuratov-damir"]],"6":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]]},"tue":{"1":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"2":[["ART","arzibaev-tolisbay"]],"3":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","jalgasova-orkenay"]],"4":[["Matematika","orazalieva-risgul"],["Matematika","dilmuratov-damir"]],"5":[["Matematika","orazalieva-risgul"],["Matematika","dilmuratov-damir"]],"6":[["Tariyx","jarilqasinov-aynazar"]],"7":[["Ana til","joldasbaev-bazarbay"]]},"wed":{"1":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"2":[["Ana til","joldasbaev-bazarbay"]],"3":[["Matematika","orazalieva-risgul"],["Matematika","dilmuratov-damir"]],"4":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","jalgasova-orkenay"]],"5":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"6":[["Biologiya","elmuratova-toti"]]},"thu":{"1":[["Dene tarbiya","erejepov-zuxratdin"]],"2":[["Matematika","orazalieva-risgul"],["Matematika","dilmuratov-damir"]],"3":[["Tariyx","jarilqasinov-aynazar"]],"4":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","jalgasova-orkenay"]],"5":[["Tarbiya","uteshova-gulbaxar"]],"6":[["Biologiya","elmuratova-toti"]]},"fri":{"1":[["Ana til","joldasbaev-bazarbay"]],"2":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","jalgasova-orkenay"]],"3":[["Texnologiya","jangabaeva-nargiza"]],"4":[["Matematika","orazalieva-risgul"],["Matematika","dilmuratov-damir"]],"5":[["ART","arzibaev-tolisbay"]],"6":[["Dene tarbiya","erejepov-zuxratdin"]]}},"5-B":{"mon":{"2":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"3":[["Matematika","orazalieva-risgul"],["Matematika","aynazarov-ajiniyaz"]],"4":[["Inglis til","aytmuratova-dilfuza"],["Inglis til","jalgasova-orkenay"]],"5":[["Ana til","joldasbaev-bazarbay"]],"6":[["Ana til","joldasbaev-bazarbay"]]},"tue":{"1":[["Dene tarbiya","erejepov-zuxratdin"]],"2":[["Inglis til","aytmuratova-dilfuza"],["Inglis til","jalgasova-orkenay"]],"3":[["Matematika","orazalieva-risgul"],["Matematika","aynazarov-ajiniyaz"]],"4":[["ART","arzibaev-tolisbay"]],"5":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"6":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]]},"wed":{"1":[["Tariyx","tulepov-sultan"]],"2":[["Inglis til","aytmuratova-dilfuza"],["Inglis til","jalgasova-orkenay"]],"3":[["Biologiya","umirbekova-fatima"]],"4":[["Matematika","orazalieva-risgul"],["Matematika","aynazarov-ajiniyaz"]],"5":[["Matematika","orazalieva-risgul"],["Matematika","aynazarov-ajiniyaz"]],"6":[["Ana til","joldasbaev-bazarbay"]],"7":[["Ana til","joldasbaev-bazarbay"]]},"thu":{"1":[["Matematika","orazalieva-risgul"],["Matematika","aynazarov-ajiniyaz"]],"2":[["Inglis til","aytmuratova-dilfuza"],["Inglis til","jalgasova-orkenay"]],"3":[["Matematika","orazalieva-risgul"],["Matematika","aynazarov-ajiniyaz"]],"4":[["Biologiya","umirbekova-fatima"]],"5":[["Dene tarbiya","erejepov-zuxratdin"]],"6":[["Texnologiya","jangabaeva-nargiza"]]},"fri":{"1":[["Tariyx","tulepov-sultan"]],"2":[["Tarbiya","uteshova-gulbaxar"]],"3":[["Inglis til","aytmuratova-dilfuza"],["Inglis til","jalgasova-orkenay"]],"4":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"5":[["Matematika","orazalieva-risgul"],["Matematika","aynazarov-ajiniyaz"]],"6":[["ART","arzibaev-tolisbay"]]}},"6-A":{"mon":{"2":[["Matematika","aynazarov-qurbanazar"],["Matematika","dilmuratov-damir"]],"3":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"4":[["Geografiya","qudaybergenov-maxmut"]],"5":[["Inglis til","nazbergenova-ziyada"],["Inglis til","jalgasova-orkenay"]],"6":[["Dene tarbiya","erejepov-zuxratdin"]],"7":[["ART","arzibaev-tolisbay"]]},"tue":{"1":[["Inglis til","nazbergenova-ziyada"],["Inglis til","jalgasova-orkenay"]],"2":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"3":[["Matematika","aynazarov-qurbanazar"],["Matematika","dilmuratov-damir"]],"4":[["Texnologiya","jangabaeva-nargiza"]],"5":[["Tariyx","jarilqasinov-aynazar"]],"6":[["Geografiya","qudaybergenov-maxmut"]]},"wed":{"1":[["Matematika","aynazarov-qurbanazar"],["Matematika","dilmuratov-damir"]],"2":[["Matematika","aynazarov-qurbanazar"],["Matematika","dilmuratov-damir"]],"3":[["Inglis til","nazbergenova-ziyada"],["Inglis til","jalgasova-orkenay"]],"4":[["Ana til","qarlibaeva-gulshaxra"]],"5":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"6":[["Ana til","qarlibaeva-gulshaxra"]]},"thu":{"1":[["Matematika","aynazarov-qurbanazar"],["Matematika","dilmuratov-damir"]],"2":[["Geografiya","qudaybergenov-maxmut"]],"3":[["Inglis til","nazbergenova-ziyada"],["Inglis til","jalgasova-orkenay"]],"4":[["Tariyx","jarilqasinov-aynazar"]],"5":[["ART","arzibaev-tolisbay"]],"6":[["Ana til","qarlibaeva-gulshaxra"]]},"fri":{"1":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"2":[["Matematika","aynazarov-qurbanazar"],["Matematika","dilmuratov-damir"]],"3":[["Matematika","aynazarov-qurbanazar"],["Matematika","dilmuratov-damir"]],"4":[["Dene tarbiya","erejepov-zuxratdin"]],"5":[["Inglis til","nazbergenova-ziyada"],["Inglis til","jalgasova-orkenay"]],"6":[["Tarbiya","uteshova-gulbaxar"]],"7":[["Ana til","qarlibaeva-gulshaxra"]]}},"6-B":{"mon":{"2":[["Inglis til","amanbaeva-quralay"],["Inglis til","jalgasova-orkenay"]],"3":[["Dene tarbiya","erejepov-zuxratdin"]],"4":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"5":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"6":[["Texnologiya","jangabaeva-nargiza"]],"7":[["Ana til","qarlibaeva-gulshaxra"]]},"tue":{"1":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"2":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"3":[["Tariyx","jarilqasinov-aynazar"]],"4":[["Inglis til","amanbaeva-quralay"],["Inglis til","jalgasova-orkenay"]],"5":[["Geografiya","qudaybergenov-maxmut"]],"6":[["ART","arzibaev-tolisbay"]]},"wed":{"1":[["Inglis til","amanbaeva-quralay"],["Inglis til","jalgasova-orkenay"]],"2":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"3":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"4":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"5":[["Ana til","qarlibaeva-gulshaxra"]],"6":[["Geografiya","qudaybergenov-maxmut"]],"7":[["Ana til","qarlibaeva-gulshaxra"]]},"thu":{"1":[["Inglis til","amanbaeva-quralay"],["Inglis til","jalgasova-orkenay"]],"2":[["Tariyx","jarilqasinov-aynazar"]],"3":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"4":[["ART","arzibaev-tolisbay"]],"5":[["Ana til","qarlibaeva-gulshaxra"]],"6":[["Tarbiya","uteshova-gulbaxar"]]},"fri":{"1":[["Inglis til","amanbaeva-quralay"],["Inglis til","jalgasova-orkenay"]],"2":[["Dene tarbiya","erejepov-zuxratdin"]],"3":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"4":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"5":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"6":[["Geografiya","qudaybergenov-maxmut"]]}},"7-A":{"mon":{"2":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"3":[["Ana til","salieva-elmira"]],"4":[["Tariyx","jarilqasinov-aynazar"]],"5":[["Matematika","pirimbetov-alpisbay"],["Matematika","aynazarov-ajiniyaz"]],"6":[["Inglis til","amanbaeva-quralay"],["Inglis til","mamutova-zinexan"]],"7":[["Ximiya","tajimuratova-ziyada"]]},"tue":{"1":[["Fizika","sarsenbaev-daniyar"],["Fizika","artikova-shaxnoza"]],"2":[["Inglis til","amanbaeva-quralay"],["Inglis til","mamutova-zinexan"]],"3":[["Dene tarbiya","erejepov-zuxratdin"]],"4":[["Matematika","pirimbetov-alpisbay"],["Matematika","aynazarov-ajiniyaz"]],"5":[["Matematika","pirimbetov-alpisbay"],["Matematika","aynazarov-ajiniyaz"]],"6":[["Ana til","salieva-elmira"]]},"wed":{"1":[["Tarbiya","uteshova-gulbaxar"]],"2":[["Fizika","sarsenbaev-daniyar"],["Fizika","artikova-shaxnoza"]],"3":[["Matematika","pirimbetov-alpisbay"],["Matematika","aynazarov-ajiniyaz"]],"4":[["Biologiya","elmuratova-toti"]],"5":[["Biologiya","elmuratova-toti"]],"6":[["Tariyx","jarilqasinov-aynazar"]],"7":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]]},"thu":{"1":[["Ana til","salieva-elmira"]],"2":[["Inglis til","amanbaeva-quralay"],["Inglis til","mamutova-zinexan"]],"3":[["ART","arzibaev-tolisbay"]],"4":[["Matematika","pirimbetov-alpisbay"],["Matematika","aynazarov-ajiniyaz"]],"5":[["Matematika","pirimbetov-alpisbay"],["Matematika","aynazarov-ajiniyaz"]],"6":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"7":[["Texnologiya","jangabaeva-nargiza"]]},"fri":{"1":[["Dene tarbiya","erejepov-zuxratdin"]],"2":[["Matematika","pirimbetov-alpisbay"],["Matematika","aynazarov-ajiniyaz"]],"3":[["Fizika","sarsenbaev-daniyar"],["Fizika","artikova-shaxnoza"]],"4":[["Inglis til","amanbaeva-quralay"],["Inglis til","mamutova-zinexan"]],"5":[["Ana til","salieva-elmira"]],"6":[["Tariyx","jarilqasinov-aynazar"]],"7":[["Geografiya","qudaybergenov-maxmut"]]}},"7-B":{"mon":{"2":[["Tariyx","jarilqasinov-aynazar"]],"3":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"4":[["Ana til","joldasbaev-bazarbay"]],"5":[["Inglis til","amanbaeva-quralay"],["Inglis til","temirxanova-aynura"]],"6":[["Tariyx","jarilqasinov-aynazar"]],"7":[["Ana til","joldasbaev-bazarbay"]]},"tue":{"1":[["Ana til","joldasbaev-bazarbay"]],"2":[["Fizika","sarsenbaev-daniyar"],["Fizika","artikova-shaxnoza"]],"3":[["ART","arzibaev-tolisbay"]],"4":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"5":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"6":[["Dene tarbiya","erejepov-zuxratdin"]],"7":[["Biologiya","elmuratova-toti"]]},"wed":{"1":[["Fizika","sarsenbaev-daniyar"],["Fizika","artikova-shaxnoza"]],"2":[["Inglis til","amanbaeva-quralay"],["Inglis til","temirxanova-aynura"]],"3":[["Ana til","joldasbaev-bazarbay"]],"4":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"5":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"6":[["Dene tarbiya","erejepov-zuxratdin"]],"7":[["Tarbiya","uteshova-gulbaxar"]]},"thu":{"1":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"2":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"3":[["Inglis til","amanbaeva-quralay"],["Inglis til","temirxanova-aynura"]],"4":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"5":[["Fizika","sarsenbaev-daniyar"],["Fizika","artikova-shaxnoza"]],"6":[["Tariyx","jarilqasinov-aynazar"]]},"fri":{"1":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"2":[["Matematika","xudaybergenova-qumar"],["Matematika","berdibaev-salamat"]],"3":[["Inglis til","amanbaeva-quralay"],["Inglis til","temirxanova-aynura"]],"4":[["Geografiya","qudaybergenov-maxmut"]],"5":[["Ximiya","tajimuratova-ziyada"]],"6":[["Biologiya","elmuratova-toti"]],"7":[["Texnologiya","jangabaeva-nargiza"]]}},"7-C":{"mon":{"2":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"3":[["Ximiya","tajimuratova-ziyada"],["Ximiya","uteniyazova-abadan"]],"4":[["Ximiya","tajimuratova-ziyada"],["Ximiya","uteniyazova-abadan"]],"5":[["Dene tarbiya","erejepov-zuxratdin"]],"6":[["Ana til","salieva-elmira"]],"7":[["Matematika","davirxanov-jenisbay"]]},"tue":{"1":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"2":[["Ana til","salieva-elmira"]],"3":[["Inglis til","amanbaeva-quralay"],["Inglis til","mamutova-zinexan"]],"4":[["Ximiya","tajimuratova-ziyada"],["Ximiya","uteniyazova-abadan"]],"5":[["Ximiya","tajimuratova-ziyada"],["Ximiya","uteniyazova-abadan"]],"6":[["Matematika","davirxanov-jenisbay"]],"7":[["ART","arzibaev-tolisbay"]]},"wed":{"1":[["Matematika","davirxanov-jenisbay"]],"2":[["Matematika","davirxanov-jenisbay"]],"3":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"4":[["Tarbiya","uteshova-gulbaxar"]],"5":[["Inglis til","amanbaeva-quralay"],["Inglis til","mamutova-zinexan"]],"6":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"7":[["Geografiya","qudaybergenov-maxmut"]]},"thu":{"1":[["Tariyx","jarilqasinov-aynazar"]],"2":[["Ana til","salieva-elmira"]],"3":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"4":[["Inglis til","amanbaeva-quralay"],["Inglis til","mamutova-zinexan"]],"5":[["Fizika","keunimjaev-abduganiy"]],"6":[["Dene tarbiya","erejepov-zuxratdin"]],"7":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]]},"fri":{"1":[["Tariyx","jarilqasinov-aynazar"]],"2":[["Tariyx","jarilqasinov-aynazar"]],"3":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"4":[["Texnologiya","jangabaeva-nargiza"]],"5":[["Inglis til","amanbaeva-quralay"],["Inglis til","mamutova-zinexan"]],"6":[["Matematika","davirxanov-jenisbay"]],"7":[["Ana til","salieva-elmira"]]}},"8-A":{"mon":{"2":[["Matematika","orazalieva-risgul"],["Matematika","esbergenov-atabek"]],"3":[["Ana til","qarlibaeva-gulshaxra"]],"4":[["Fizika","keunimjaev-abduganiy"],["Fizika","qurbanbaeva-malika"]],"5":[["Tariyx","tulepov-sultan"]],"6":[["Geografiya","qudaybergenov-maxmut"]],"7":[["Biologiya","umirbekova-fatima"]]},"tue":{"1":[["Ximiya","tajimuratova-ziyada"]],"2":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"3":[["Tariyx","tulepov-sultan"]],"4":[["Inglis til","temirxanova-aynura"],["Inglis til","aytmuratova-dilfuza"]],"5":[["Biologiya","umirbekova-fatima"]],"6":[["Ana til","qarlibaeva-gulshaxra"]],"7":[["Ana til","qarlibaeva-gulshaxra"]]},"wed":{"1":[["Matematika","orazalieva-risgul"],["Matematika","esbergenov-atabek"]],"2":[["Matematika","orazalieva-risgul"],["Matematika","esbergenov-atabek"]],"3":[["Inglis til","temirxanova-aynura"],["Inglis til","aytmuratova-dilfuza"]],"4":[["Dene tarbiya","erejepov-zuxratdin"]],"5":[["Inglis til","temirxanova-aynura"],["Inglis til","aytmuratova-dilfuza"]],"6":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"7":[["Texnologiya","jangabaeva-nargiza"]]},"thu":{"1":[["ART","arzibaev-tolisbay"]],"2":[["Fizika","keunimjaev-abduganiy"],["Fizika","qurbanbaeva-malika"]],"3":[["Dene tarbiya","erejepov-zuxratdin"]],"4":[["Matematika","orazalieva-risgul"],["Matematika","esbergenov-atabek"]],"5":[["Matematika","orazalieva-risgul"],["Matematika","esbergenov-atabek"]],"6":[["Geografiya","qudaybergenov-maxmut"]],"7":[["Tarbiya","uteshova-gulbaxar"]]},"fri":{"1":[["Matematika","orazalieva-risgul"],["Matematika","esbergenov-atabek"]],"2":[["Matematika","orazalieva-risgul"],["Matematika","esbergenov-atabek"]],"3":[["Fizika","keunimjaev-abduganiy"],["Fizika","qurbanbaeva-malika"]],"4":[["Tariyx","tulepov-sultan"]],"5":[["Inglis til","temirxanova-aynura"],["Inglis til","aytmuratova-dilfuza"]],"6":[["Ana til","qarlibaeva-gulshaxra"]],"7":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]]}},"8-B":{"mon":{"2":[["Tariyx","tulepov-sultan"]],"3":[["Fizika","keunimjaev-abduganiy"],["Fizika","artikova-shaxnoza"]],"4":[["Inglis til","temirxanova-aynura"],["Inglis til","mamutova-zinexan"]],"5":[["Matematika","esbergenov-atabek"],["Matematika","davirxanov-jenisbay"]],"6":[["Ana til","qarlibaeva-gulshaxra"]],"7":[["Geografiya","qudaybergenov-maxmut"]]},"tue":{"1":[["Inglis til","temirxanova-aynura"],["Inglis til","mamutova-zinexan"]],"2":[["Dene tarbiya","erejepov-zuxratdin"]],"3":[["Fizika","keunimjaev-abduganiy"],["Fizika","artikova-shaxnoza"]],"4":[["Matematika","esbergenov-atabek"],["Matematika","davirxanov-jenisbay"]],"5":[["Matematika","esbergenov-atabek"],["Matematika","davirxanov-jenisbay"]],"6":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"7":[["Tarbiya","uteshova-gulbaxar"]]},"wed":{"1":[["Dene tarbiya","erejepov-zuxratdin"]],"2":[["Ana til","qarlibaeva-gulshaxra"]],"3":[["Ana til","qarlibaeva-gulshaxra"]],"4":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"5":[["Matematika","esbergenov-atabek"],["Matematika","davirxanov-jenisbay"]],"6":[["Inglis til","temirxanova-aynura"],["Inglis til","mamutova-zinexan"]],"7":[["Biologiya","umirbekova-fatima"]]},"thu":{"1":[["Matematika","esbergenov-atabek"],["Matematika","davirxanov-jenisbay"]],"2":[["Tariyx","tulepov-sultan"]],"3":[["Texnologiya","jangabaeva-nargiza"]],"4":[["Fizika","keunimjaev-abduganiy"],["Fizika","artikova-shaxnoza"]],"5":[["Geografiya","qudaybergenov-maxmut"]],"6":[["Matematika","esbergenov-atabek"],["Matematika","davirxanov-jenisbay"]],"7":[["Ana til","qarlibaeva-gulshaxra"]]},"fri":{"1":[["Inglis til","temirxanova-aynura"],["Inglis til","mamutova-zinexan"]],"2":[["Tariyx","tulepov-sultan"]],"3":[["ART","arzibaev-tolisbay"]],"4":[["Ximiya","tajimuratova-ziyada"]],"5":[["Matematika","esbergenov-atabek"],["Matematika","davirxanov-jenisbay"]],"6":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"7":[["Biologiya","umirbekova-fatima"]]}},"9-A":{"mon":{"2":[["Fizika","sarsenbaev-daniyar"],["Fizika","qurbanbaeva-malika"]],"3":[["Matematika","pirimbetov-alpisbay"],["Matematika","esbergenov-atabek"]],"4":[["Matematika","pirimbetov-alpisbay"],["Matematika","esbergenov-atabek"]],"5":[["Inglis til","mamutova-zinexan"],["Inglis til","aytmuratova-dilfuza"]],"6":[["Biologiya","elmuratova-toti"]],"7":[["Ana til","salieva-elmira"]]},"tue":{"1":[["Geografiya","qudaybergenov-maxmut"]],"2":[["Tariyx","tulepov-sultan"]],"3":[["Fizika","sarsenbaev-daniyar"],["Fizika","qurbanbaeva-malika"]],"4":[["Ana til","salieva-elmira"]],"5":[["Inglis til","mamutova-zinexan"],["Inglis til","aytmuratova-dilfuza"]],"6":[["Texnologiya","jangabaeva-nargiza"]],"7":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]]},"wed":{"1":[["Inglis til","mamutova-zinexan"],["Inglis til","aytmuratova-dilfuza"]],"2":[["Tariyx","tulepov-sultan"]],"3":[["Dene tarbiya","erejepov-zuxratdin"]],"4":[["Matematika","pirimbetov-alpisbay"],["Matematika","esbergenov-atabek"]],"5":[["Ximiya","tajimuratova-ziyada"]],"6":[["Ana til","salieva-elmira"]],"7":[["Matematika","pirimbetov-alpisbay"],["Matematika","esbergenov-atabek"]]},"thu":{"1":[["Inglis til","mamutova-zinexan"],["Inglis til","aytmuratova-dilfuza"]],"2":[["Matematika","pirimbetov-alpisbay"],["Matematika","esbergenov-atabek"]],"3":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"4":[["Dene tarbiya","erejepov-zuxratdin"]],"5":[["Tariyx","tulepov-sultan"]],"6":[["Ana til","salieva-elmira"]],"7":[["ART","arzibaev-tolisbay"]]},"fri":{"1":[["Tarbiya","uteshova-gulbaxar"]],"2":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"3":[["Matematika","pirimbetov-alpisbay"],["Matematika","esbergenov-atabek"]],"4":[["Fizika","sarsenbaev-daniyar"],["Fizika","qurbanbaeva-malika"]],"5":[["Geografiya","qudaybergenov-maxmut"]],"6":[["Matematika","pirimbetov-alpisbay"],["Matematika","esbergenov-atabek"]],"7":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]]}},"9-B":{"mon":{"2":[["Inglis til","temirxanova-aynura"],["Inglis til","aytmuratova-dilfuza"]],"3":[["Tariyx","tulepov-sultan"]],"4":[["Matematika","aynazarov-ajiniyaz"],["Matematika","saparov-mansur"]],"5":[["Ximiya","tajimuratova-ziyada"]],"6":[["Matematika","aynazarov-ajiniyaz"],["Matematika","saparov-mansur"]],"7":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]]},"tue":{"1":[["Matematika","aynazarov-ajiniyaz"],["Matematika","saparov-mansur"]],"2":[["Matematika","aynazarov-ajiniyaz"],["Matematika","saparov-mansur"]],"3":[["Ana til","salieva-elmira"]],"4":[["Tariyx","tulepov-sultan"]],"5":[["Dene tarbiya","erejepov-zuxratdin"]],"6":[["Biologiya","elmuratova-toti"]],"7":[["Inglis til","temirxanova-aynura"],["Inglis til","aytmuratova-dilfuza"]]},"wed":{"1":[["Ana til","salieva-elmira"]],"2":[["Matematika","aynazarov-ajiniyaz"],["Matematika","saparov-mansur"]],"3":[["Tariyx","tulepov-sultan"]],"4":[["Ana til","salieva-elmira"]],"5":[["Tarbiya","uteshova-gulbaxar"]],"6":[["Matematika","aynazarov-ajiniyaz"],["Matematika","saparov-mansur"]],"7":[["Dene tarbiya","erejepov-zuxratdin"]]},"thu":{"1":[["Fizika","keunimjaev-abduganiy"],["Fizika","artikova-shaxnoza"]],"2":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"3":[["Ana til","salieva-elmira"]],"4":[["Texnologiya","jangabaeva-nargiza"]],"5":[["Inglis til","temirxanova-aynura"],["Inglis til","aytmuratova-dilfuza"]],"6":[["ART","arzibaev-tolisbay"]],"7":[["Geografiya","qudaybergenov-maxmut"]]},"fri":{"1":[["Matematika","aynazarov-ajiniyaz"],["Matematika","saparov-mansur"]],"2":[["Fizika","keunimjaev-abduganiy"],["Fizika","artikova-shaxnoza"]],"3":[["Geografiya","qudaybergenov-maxmut"]],"4":[["Fizika","keunimjaev-abduganiy"],["Fizika","artikova-shaxnoza"]],"5":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"6":[["Inglis til","temirxanova-aynura"],["Inglis til","aytmuratova-dilfuza"]],"7":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]]}},"9-C":{"mon":{"2":[["Texnologiya","jangabaeva-nargiza"]],"3":[["Matematika","dilmuratov-damir"]],"4":[["Tariyx","tulepov-sultan"]],"5":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"6":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"7":[["Tarbiya","uteshova-gulbaxar"]]},"tue":{"1":[["Tariyx","tulepov-sultan"]],"2":[["Matematika","dilmuratov-damir"]],"3":[["Ximiya","tajimuratova-ziyada"],["Ximiya","atashov-aziz"]],"4":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"5":[["ART","arzibaev-tolisbay"]],"6":[["Ana til","joldasbaev-bazarbay"]],"7":[["Geografiya","qudaybergenov-maxmut"]]},"wed":{"1":[["Ana til","joldasbaev-bazarbay"]],"2":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"3":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"4":[["Tariyx","tulepov-sultan"]],"5":[["Matematika","dilmuratov-damir"]],"6":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"7":[["Fizika","artikova-shaxnoza"]]},"thu":{"1":[["Ximiya","tajimuratova-ziyada"],["Ximiya","atashov-aziz"]],"2":[["Ximiya","tajimuratova-ziyada"],["Ximiya","atashov-aziz"]],"3":[["Matematika","dilmuratov-damir"]],"4":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"5":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"6":[["Matematika","dilmuratov-damir"]],"7":[["Dene tarbiya","erejepov-zuxratdin"]]},"fri":{"1":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"2":[["Ximiya","tajimuratova-ziyada"],["Ximiya","atashov-aziz"]],"3":[["Ana til","joldasbaev-bazarbay"]],"4":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"5":[["Dene tarbiya","erejepov-zuxratdin"]],"6":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"7":[["Ana til","joldasbaev-bazarbay"]]}},"10-A":{"mon":{"2":[["Matematika","pirimbetov-alpisbay"],["Matematika","xudaybergenova-qumar"]],"3":[["Fizika","sarsenbaev-daniyar"],["Fizika","qurbanbaeva-malika"]],"4":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"5":[["Tariyx","jarilqasinov-aynazar"]],"6":[["Matematika","pirimbetov-alpisbay"],["Matematika","xudaybergenova-qumar"]],"7":[["Dene tarbiya","erejepov-zuxratdin"]]},"tue":{"1":[["Tariyx","jarilqasinov-aynazar"]],"2":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"3":[["Matematika","pirimbetov-alpisbay"],["Matematika","xudaybergenova-qumar"]],"4":[["JSHSHT","seytnazarov-temirbek"]],"5":[["Ana til","begalieva-jarqin"]],"6":[["Fizika","sarsenbaev-daniyar"],["Fizika","qurbanbaeva-malika"]],"7":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]]},"wed":{"1":[["Matematika","pirimbetov-alpisbay"],["Matematika","xudaybergenova-qumar"]],"2":[["Matematika","pirimbetov-alpisbay"],["Matematika","xudaybergenova-qumar"]],"3":[["JSHSHT","seytnazarov-temirbek"]],"4":[["Fizika","sarsenbaev-daniyar"],["Fizika","qurbanbaeva-malika"]],"5":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"6":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]]},"thu":{"1":[["Matematika","pirimbetov-alpisbay"],["Matematika","xudaybergenova-qumar"]],"2":[["Tarbiya","uteshova-gulbaxar"]],"3":[["Ana til","begalieva-jarqin"]],"4":[["Fizika","sarsenbaev-daniyar"],["Fizika","qurbanbaeva-malika"]],"5":[["Tariyx","jarilqasinov-aynazar"]],"6":[["Ana til","begalieva-jarqin"]],"7":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]]},"fri":{"1":[["Matematika","pirimbetov-alpisbay"],["Matematika","xudaybergenova-qumar"]],"2":[["Fizika","sarsenbaev-daniyar"],["Fizika","qurbanbaeva-malika"]],"3":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"4":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"5":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"6":[["Ana til","begalieva-jarqin"]]}},"10-B":{"mon":{"2":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"3":[["Tariyx","jarilqasinov-aynazar"]],"4":[["Matematika","aynazarov-qurbanazar"],["Matematika","davirxanov-jenisbay"]],"5":[["Fizika","sarsenbaev-daniyar"],["Fizika","keunimjaev-abduganiy"]],"6":[["Fizika","sarsenbaev-daniyar"],["Fizika","keunimjaev-abduganiy"]],"7":[["Ana til","begalieva-jarqin"]]},"tue":{"1":[["Matematika","aynazarov-qurbanazar"],["Matematika","davirxanov-jenisbay"]],"2":[["Matematika","aynazarov-qurbanazar"],["Matematika","davirxanov-jenisbay"]],"3":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"4":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"5":[["Fizika","sarsenbaev-daniyar"],["Fizika","keunimjaev-abduganiy"]],"6":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"7":[["JSHSHT","seytnazarov-temirbek"]]},"wed":{"1":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"2":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"3":[["Tariyx","jarilqasinov-aynazar"]],"4":[["Matematika","aynazarov-qurbanazar"],["Matematika","davirxanov-jenisbay"]],"5":[["Fizika","sarsenbaev-daniyar"],["Fizika","keunimjaev-abduganiy"]],"6":[["Ana til","begalieva-jarqin"]]},"thu":{"1":[["Tarbiya","uteshova-gulbaxar"]],"2":[["Matematika","aynazarov-qurbanazar"],["Matematika","davirxanov-jenisbay"]],"3":[["Matematika","aynazarov-qurbanazar"],["Matematika","davirxanov-jenisbay"]],"4":[["Ana til","begalieva-jarqin"]],"5":[["JSHSHT","seytnazarov-temirbek"]],"6":[["Fizika","sarsenbaev-daniyar"],["Fizika","keunimjaev-abduganiy"]],"7":[["Ana til","begalieva-jarqin"]]},"fri":{"1":[["Matematika","aynazarov-qurbanazar"],["Matematika","davirxanov-jenisbay"]],"2":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"3":[["Dene tarbiya","erejepov-zuxratdin"]],"4":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"5":[["Tariyx","jarilqasinov-aynazar"]],"6":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]]}},"10-C":{"mon":{"2":[["Ximiya","tajimuratova-ziyada"],["Ximiya","atashov-aziz"]],"3":[["Inglis til","amanbaeva-quralay"],["Inglis til","aytmuratova-dilfuza"]],"4":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"5":[["JSHSHT","seytnazarov-temirbek"]],"6":[["Matematika","aynazarov-qurbanazar"]],"7":[["Tariyx","jarilqasinov-aynazar"]]},"tue":{"1":[["Inglis til","amanbaeva-quralay"],["Inglis til","aytmuratova-dilfuza"]],"2":[["Ximiya","tajimuratova-ziyada"],["Ximiya","atashov-aziz"]],"3":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"4":[["Matematika","aynazarov-qurbanazar"]],"5":[["Matematika","aynazarov-qurbanazar"]],"6":[["Ana til","begalieva-jarqin"]],"7":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]]},"wed":{"1":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"2":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"3":[["Ximiya","tajimuratova-ziyada"],["Ximiya","atashov-aziz"]],"4":[["Inglis til","amanbaeva-quralay"],["Inglis til","aytmuratova-dilfuza"]],"5":[["Tariyx","jarilqasinov-aynazar"]],"6":[["Matematika","aynazarov-qurbanazar"]]},"thu":{"1":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"2":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"3":[["Ximiya","tajimuratova-ziyada"],["Ximiya","atashov-aziz"]],"4":[["Ximiya","tajimuratova-ziyada"],["Ximiya","atashov-aziz"]],"5":[["Ana til","begalieva-jarqin"]],"6":[["JSHSHT","seytnazarov-temirbek"]],"7":[["Tariyx","jarilqasinov-aynazar"]]},"fri":{"1":[["Ana til","begalieva-jarqin"]],"2":[["Biologiya","umirbekova-fatima"],["Biologiya","elmuratova-toti"]],"3":[["Tarbiya","uteshova-gulbaxar"]],"4":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"5":[["Matematika","aynazarov-qurbanazar"]],"6":[["Ximiya","tajimuratova-ziyada"],["Ximiya","atashov-aziz"]],"7":[["Dene tarbiya","erejepov-zuxratdin"]]}},"11-A":{"mon":{"2":[["Tarbiya","uteshova-gulbaxar"]],"3":[["Inglis til","temirxanova-aynura"],["Inglis til","mamutova-zinexan"]],"4":[["Fizika","sarsenbaev-daniyar"],["Fizika","artikova-shaxnoza"]],"5":[["Matematika","aynazarov-qurbanazar"],["Matematika","saparov-mansur"]],"6":[["JSHSHT","seytnazarov-temirbek"]],"7":[["Inglis til","temirxanova-aynura"],["Inglis til","mamutova-zinexan"]]},"tue":{"1":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"2":[["Ana til","begalieva-jarqin"]],"3":[["Ana til","begalieva-jarqin"]],"4":[["Fizika","sarsenbaev-daniyar"],["Fizika","artikova-shaxnoza"]],"5":[["Tariyx","tulepov-sultan"]],"6":[["Matematika","aynazarov-qurbanazar"],["Matematika","saparov-mansur"]],"7":[["Matematika","aynazarov-qurbanazar"],["Matematika","saparov-mansur"]]},"wed":{"1":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"2":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"3":[["Matematika","aynazarov-qurbanazar"],["Matematika","saparov-mansur"]],"4":[["Inglis til","temirxanova-aynura"],["Inglis til","mamutova-zinexan"]],"5":[["JSHSHT","seytnazarov-temirbek"]],"6":[["Fizika","sarsenbaev-daniyar"],["Fizika","artikova-shaxnoza"]],"7":[["Matematika","aynazarov-qurbanazar"],["Matematika","saparov-mansur"]]},"thu":{"1":[["Ana til","begalieva-jarqin"]],"2":[["Dene tarbiya","erejepov-zuxratdin"]],"3":[["Fizika","sarsenbaev-daniyar"],["Fizika","artikova-shaxnoza"]],"4":[["Tariyx","tulepov-sultan"]],"5":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"6":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]]},"fri":{"1":[["Fizika","sarsenbaev-daniyar"],["Fizika","artikova-shaxnoza"]],"2":[["Inglis til","temirxanova-aynura"],["Inglis til","mamutova-zinexan"]],"3":[["Tariyx","tulepov-sultan"]],"4":[["Matematika","aynazarov-qurbanazar"],["Matematika","saparov-mansur"]],"5":[["Ana til","begalieva-jarqin"]],"6":[["Matematika","aynazarov-qurbanazar"],["Matematika","saparov-mansur"]]}},"11-B":{"mon":{"2":[["Matematika","saparov-mansur"],["Matematika","davirxanov-jenisbay"]],"3":[["Matematika","saparov-mansur"],["Matematika","davirxanov-jenisbay"]],"4":[["Tarbiya","uteshova-gulbaxar"]],"5":[["Ana til","begalieva-jarqin"]],"6":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]],"7":[["JSHSHT","seytnazarov-temirbek"]]},"tue":{"1":[["Ana til","begalieva-jarqin"]],"2":[["Fizika","keunimjaev-abduganiy"],["Fizika","qurbanbaeva-malika"]],"3":[["Matematika","saparov-mansur"],["Matematika","davirxanov-jenisbay"]],"4":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"5":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"6":[["Tariyx","tulepov-sultan"]],"7":[["Dene tarbiya","erejepov-zuxratdin"]]},"wed":{"1":[["Ana til","begalieva-jarqin"]],"2":[["Fizika","keunimjaev-abduganiy"],["Fizika","qurbanbaeva-malika"]],"3":[["Fizika","keunimjaev-abduganiy"],["Fizika","qurbanbaeva-malika"]],"4":[["Ozbek til","ismaylova-gulmira"],["Ozbek til","qutlimuratov-sarmanbek"]],"5":[["Tariyx","tulepov-sultan"]],"6":[["JSHSHT","seytnazarov-temirbek"]],"7":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]]},"thu":{"1":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"2":[["Inglis til","oserbaeva-zulfiya"],["Inglis til","nazbergenova-ziyada"]],"3":[["Fizika","keunimjaev-abduganiy"],["Fizika","qurbanbaeva-malika"]],"4":[["Matematika","saparov-mansur"],["Matematika","davirxanov-jenisbay"]],"5":[["Matematika","saparov-mansur"],["Matematika","davirxanov-jenisbay"]],"6":[["Russ til","begdullaev-dastanbek"],["Russ til","uzaqbaeva-aysanem"]],"7":[["Informatika","zaripbaev-ajinyaz"],["Informatika","shukirillaev-naurizbay"]]},"fri":{"1":[["Fizika","keunimjaev-abduganiy"],["Fizika","qurbanbaeva-malika"]],"2":[["Matematika","saparov-mansur"],["Matematika","davirxanov-jenisbay"]],"3":[["Matematika","saparov-mansur"],["Matematika","davirxanov-jenisbay"]],"4":[["Ana til","begalieva-jarqin"]],"5":[["Tariyx","tulepov-sultan"]]}}}}')
on conflict (id) do nothing;
insert into public.tc_log (doc, rev, by_name, data)
  select i.id, i.rev, i.by_name, i.data from public.tc_docs i where not exists (select 1 from public.tc_log l where l.doc = i.id);
insert into public.tc_names (slug, short) values
  ('amanbaeva-quralay', 'Amanbaeva Q'),
  ('artikova-shaxnoza', 'Artikova Sh'),
  ('arzibaev-tolisbay', 'Arzibaev T'),
  ('atashov-aziz', 'Atashov A'),
  ('aynazarov-ajiniyaz', 'Aynazarov A'),
  ('aynazarov-qurbanazar', 'Aynazarov K'),
  ('aytmuratova-dilfuza', 'Aytmuratova D'),
  ('begalieva-jarqin', 'Begalieva J'),
  ('begdullaev-dastanbek', 'Begdullaev D'),
  ('berdibaev-salamat', 'Berdibaev S'),
  ('davirxanov-jenisbay', 'Daurxanov J'),
  ('dilmuratov-damir', 'Dilmuratov D'),
  ('elmuratova-toti', 'Elmuratova T'),
  ('erejepov-zuxratdin', 'Erejepov Z'),
  ('esbergenov-atabek', 'Esbergenov A'),
  ('ismaylova-gulmira', 'Ismaylova G'),
  ('jalgasova-orkenay', 'Jalgasbaeva O'),
  ('jangabaeva-nargiza', 'Jangabaeva N'),
  ('jarilqasinov-aynazar', 'Jarilkasinov A'),
  ('joldasbaev-bazarbay', 'Joldasbaev B'),
  ('keunimjaev-abduganiy', 'Kewnimjaev A'),
  ('mamutova-zinexan', 'Mamutova Z'),
  ('nazbergenova-ziyada', 'Nazbergenova Z'),
  ('orazalieva-risgul', 'Orazalieva R'),
  ('oserbaeva-zulfiya', 'Oserbaeva Z'),
  ('pirimbetov-alpisbay', 'Pirimbetov A'),
  ('qarlibaeva-gulshaxra', 'Qarlibaeva G'),
  ('qudaybergenov-maxmut', 'Qudaybergenov M'),
  ('qurbanbaeva-malika', 'Qurbanbaeva M'),
  ('qutlimuratov-sarmanbek', 'Qutlimuratov S'),
  ('salieva-elmira', 'Salieva E'),
  ('saparov-mansur', 'Saparov M'),
  ('sarsenbaev-daniyar', 'Sarsenbaev D'),
  ('seytnazarov-temirbek', 'Seytnazarov T'),
  ('shukirillaev-naurizbay', 'Shukirillaev N'),
  ('tajimuratova-ziyada', 'Tajimuratova Z'),
  ('temirxanova-aynura', 'Temirxanova A'),
  ('tulepov-sultan', 'Tulepov S'),
  ('umirbekova-fatima', 'Umirbekova F'),
  ('uteniyazova-abadan', 'Uteniyazova A'),
  ('uteshova-gulbaxar', 'Uteshova G'),
  ('uzaqbaeva-aysanem', 'Uzaqbaeva A'),
  ('xudaybergenova-qumar', 'Xudaybergenova Q'),
  ('zaripbaev-ajinyaz', 'Zaripbaev A')
on conflict do nothing;

-- ---------- small helpers ----------
create or replace function public.tc_bad(c text) returns void
language plpgsql immutable set search_path = '' as $$ begin raise exception 'tc:%', c using errcode = 'P0001'; end $$;

create or replace function public.tc_today() returns date
language sql stable set search_path = '' as $$ select (now() at time zone 'Asia/Tashkent')::date $$;

create or replace function public.tc_date(s text, c text) returns date
language plpgsql stable set search_path = '' as $$
declare d date;
begin
  if coalesce(s, '') !~ '^20\d\d-\d\d-\d\d$' then perform public.tc_bad(c); end if;
  begin d := s::date; exception when others then perform public.tc_bad(c); end;
  return d;
end $$;

-- one line of plain text
create or replace function public.tc_line(s text, p_max int, c text) returns text
language plpgsql immutable set search_path = '' as $$
begin
  s := btrim(regexp_replace(translate(coalesce(s, ''), '''`´', '’’’'), '\s+', ' ', 'g'));
  if length(s) > p_max or s ~ '[<>"{}\\]' then perform public.tc_bad(c); end if;
  return s;
end $$;

-- the short name of a teacher in the timetable: surname and the first letter of the name
create or replace function public.tc_short(p_slug text) returns text
language plpgsql volatile security definer set search_path = '' as $$
declare r text; la text; w text[]; b text; n int := 1;
begin
  select short into r from public.tc_names where slug = p_slug;
  if found then return r; end if;
  select data ->> 'la' into la from public.stf_people where slug = p_slug and kind = 'teacher';
  if la is null then perform public.tc_bad('teacher'); end if;
  w := regexp_split_to_array(btrim(la), '\s+');
  b := w[1] || coalesce(' ' || left(w[2], 1), ''); r := b;
  while exists (select 1 from public.tc_names where short = r) loop
    n := n + 1; r := case when n <= coalesce(length(w[2]), 0) then w[1] || ' ' || left(w[2], n) else b || n end;
  end loop;
  insert into public.tc_names (slug, short) values (p_slug, r);
  return r;
end $$;

-- ---------- checks: known fields only ----------
create or replace function public.tc_clean(p_doc text, f jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare o jsonb := '[]'::jsonb; w jsonb; dd jsonb; ll jsonb; x jsonb; y jsonb; it jsonb; c text; k text; s text; a text; b text; d1 date; d2 date; n int; m int; keys text[]; slugs text[]; seen text[] := '{}';
begin
  if p_doc = 'subj' then
    if jsonb_typeof(f -> 'list') is distinct from 'array' or jsonb_array_length(f -> 'list') not between 1 and 60 then perform public.tc_bad('subj'); end if;
    for x in select value from jsonb_array_elements(f -> 'list') loop
      s := coalesce(x ->> 0, '');
      if s !~ '^[A-Za-z][A-Za-z0-9 -]{1,39}$' or s = any (seen) then perform public.tc_bad('subj'); end if;
      a := public.tc_line(x ->> 1, 60, 'subj');
      if a = '' or coalesce(x ->> 5, '') !~ '^#[0-9a-f]{6}$' then perform public.tc_bad('subj'); end if;
      seen := seen || s;
      o := o || jsonb_build_array(jsonb_build_array(s, a, public.tc_line(x ->> 2, 60, 'subj'), public.tc_line(x ->> 3, 60, 'subj'), public.tc_line(x ->> 4, 60, 'subj'), x ->> 5));
    end loop;
    -- "Future Hour" is put on Monday by the website itself; a subject with lessons stays
    if not 'Kelajak soati' = any (seen) then perform public.tc_bad('used'); end if;
    if exists (select 1 from public.tc_docs t, jsonb_each(t.data -> 'classes') cl, jsonb_each(cl.value) dy, jsonb_each(dy.value) l, jsonb_array_elements(l.value) i
               where t.id in ('table', 'table2') and not (i.value ->> 0) = any (seen)) then perform public.tc_bad('used'); end if;
    return jsonb_build_object('list', o);

  elsif p_doc = 'bells' then
    if jsonb_typeof(f -> 'list') is distinct from 'array' or jsonb_array_length(f -> 'list') not between 4 and 10 then perform public.tc_bad('bells'); end if;
    b := '00:00';
    for x in select value from jsonb_array_elements(f -> 'list') loop
      a := coalesce(x ->> 0, '');
      if a !~ '^([01]\d|2[0-3]):[0-5]\d$' or coalesce(x ->> 1, '') !~ '^([01]\d|2[0-3]):[0-5]\d$' or a < b or x ->> 1 <= a then perform public.tc_bad('bells'); end if;
      b := x ->> 1; o := o || jsonb_build_array(jsonb_build_array(a, b));
    end loop;
    select max(l.key::int) into n from public.tc_docs t, jsonb_each(t.data -> 'classes') cl, jsonb_each(cl.value) dy, jsonb_each(dy.value) l where t.id in ('table', 'table2');
    if n > jsonb_array_length(o) then perform public.tc_bad('few'); end if;      -- there are lessons after the last bell
    return jsonb_build_object('list', o);

  elsif p_doc in ('table', 'table2') then
    select array_agg(value ->> 0) into keys from public.tc_docs, jsonb_array_elements(data -> 'list') where id = 'subj';
    select array_agg(slug) into slugs from public.stf_people where kind = 'teacher';
    select jsonb_array_length(data -> 'list') into m from public.tc_docs where id = 'bells';
    if jsonb_typeof(f -> 'classes') is distinct from 'object' then perform public.tc_bad('table'); end if;
    w := '{}'::jsonb;
    for c, x in select key, value from jsonb_each(f -> 'classes') loop
      if c !~ '^([1-9]|10|11)-[A-Z]$' or jsonb_typeof(x) <> 'object' then perform public.tc_bad('class'); end if;
      dd := '{}'::jsonb;
      foreach k in array array['mon', 'tue', 'wed', 'thu', 'fri'] loop
        ll := '{}'::jsonb;
        for s, y in select key, value from jsonb_each(coalesce(nullif(x -> k, 'null'), '{}'::jsonb)) loop
          if s !~ '^\d{1,2}$' or s::int not between 1 and m then perform public.tc_bad('few'); end if;
          if jsonb_typeof(y) <> 'array' or jsonb_array_length(y) > 4 then perform public.tc_bad('table'); end if;
          o := '[]'::jsonb;
          for it in select value from jsonb_array_elements(y) loop
            if coalesce(not (it ->> 0) = any (keys), true) then perform public.tc_bad('subject'); end if;
            if coalesce(it ->> 1, '') <> '' and not (it ->> 1) = any (slugs) then perform public.tc_bad('teacher'); end if;
            o := o || jsonb_build_array(jsonb_build_array(it ->> 0, coalesce(it ->> 1, '')));
            if coalesce(it ->> 1, '') <> '' then perform public.tc_short(it ->> 1); end if;
          end loop;
          if o <> '[]'::jsonb then ll := ll || jsonb_build_object(s::int::text, o); end if;
        end loop;
        if ll <> '{}'::jsonb then dd := dd || jsonb_build_object(k, ll); end if;
      end loop;
      w := w || jsonb_build_object(c, dd);
    end loop;
    select count(*) into n from jsonb_object_keys(w);
    if n not between 1 and 60 then perform public.tc_bad('class'); end if;
    a := coalesce(f ->> 'from', '');
    if p_doc = 'table' or a <> '' then
      d1 := public.tc_date(a, 'from');
      if p_doc = 'table2' and d1 > public.tc_today() + 400 then perform public.tc_bad('from'); end if;
      if not exists (select 1 from jsonb_each(w) where value <> '{}'::jsonb) then perform public.tc_bad('empty'); end if;
    end if;
    return jsonb_build_object('from', a, 'classes', w);
  end if;

  -- cal, cal2
  s := coalesce(f ->> 'year', '');
  if s !~ '^20\d\d/20\d\d$' or right(s, 4)::int <> left(s, 4)::int + 1 then perform public.tc_bad('year'); end if;
  if jsonb_typeof(f -> 'terms') is distinct from 'array' or jsonb_array_length(f -> 'terms') <> 4 then perform public.tc_bad('terms'); end if;
  d2 := make_date(left(s, 4)::int, 8, 14);
  for x in select value from jsonb_array_elements(f -> 'terms') loop
    d1 := public.tc_date(x ->> 0, 'terms');
    if d1 <= d2 then perform public.tc_bad('terms'); end if;                      -- each term begins after the one before it
    d2 := public.tc_date(x ->> 1, 'terms');
    if d2 <= d1 or d2 > make_date(right(s, 4)::int, 7, 31) then perform public.tc_bad('terms'); end if;
    o := o || jsonb_build_array(jsonb_build_array(d1, d2));
  end loop;
  w := '[]'::jsonb;
  if jsonb_typeof(f -> 'off') is distinct from 'array' or jsonb_array_length(f -> 'off') > 60 then perform public.tc_bad('off'); end if;
  for x in select value from jsonb_array_elements(f -> 'off') order by value ->> 'd' loop
    d1 := public.tc_date(x ->> 'd', 'off');
    if d1 < make_date(left(s, 4)::int, 8, 15) or d1 > make_date(right(s, 4)::int, 8, 31) or d1::text = any (seen) then perform public.tc_bad('off'); end if;
    seen := seen || d1::text;
    if coalesce(x ->> 'k', '') <> '' then
      if x ->> 'k' not in ('teachers', 'constitution', 'ny_extra', 'newyear', 'ny_off', 'women', 'navruz', 'memory', 'ramadan', 'qurban', 'independence', 'defenders', 'extra') then perform public.tc_bad('off'); end if;
      w := w || jsonb_build_array(jsonb_build_object('d', d1, 'k', x ->> 'k'));
    else
      a := public.tc_line(x -> 'n' ->> 0, 80, 'off');
      if a = '' then perform public.tc_bad('off'); end if;
      w := w || jsonb_build_array(jsonb_build_object('d', d1, 'n', jsonb_build_array(a, public.tc_line(x -> 'n' ->> 1, 80, 'off'), public.tc_line(x -> 'n' ->> 2, 80, 'off'), public.tc_line(x -> 'n' ->> 3, 80, 'off'))));
    end if;
  end loop;
  return jsonb_build_object('year', s, 'terms', o, 'off', w);
end $$;

-- ---------- which timetable and which calendar are the ones of today ----------
create or replace function public.tc_now(p_doc text) returns jsonb
language sql stable security definer set search_path = '' as $$
  with a as (select * from public.tc_docs where id = p_doc), b as (select * from public.tc_docs where id = p_doc || '2'),
  turn as (select case when p_doc = 'table' then coalesce(b.data ->> 'from', '') <> '' and (b.data ->> 'from') <= public.tc_today()::text
                       else (a.data #>> '{terms,3,1}') < public.tc_today()::text end as yes from a, b)
  select case when coalesce((select yes from turn), false) then (select b.data from b) || jsonb_build_object('rev', a.rev + 1) else a.data || jsonb_build_object('rev', a.rev) end from a
$$;
-- moves the prepared one to its place
create or replace function public.tc_turn() returns void
language plpgsql volatile security definer set search_path = '' as $$
declare k text; j jsonb; r public.tc_docs;
begin
  perform 1 from public.tc_docs where id in ('table', 'cal') order by id for update;
  foreach k in array array['table', 'cal'] loop
    j := public.tc_now(k); select * into r from public.tc_docs where id = k;
    if (j ->> 'rev')::int > r.rev then
      update public.tc_docs t set data = b.data, rev = r.rev + 1, updated_at = now(), by_name = b.by_name from public.tc_docs b where t.id = k and b.id = k || '2';
      insert into public.tc_log (doc, rev, by_name, data) select k, rev, by_name, data from public.tc_docs where id = k;
      delete from public.tc_docs where id = k || '2';
    end if;
  end loop;
end $$;

-- ---------- the website: read ----------
-- one-day changes of yesterday and later, with the short names of the timetable (the same shape as _src/changes.py)
create or replace function public.tc_changes() returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_strip_nulls(jsonb_build_object('d', x.d, 'k', x.k, 'c', nullif(x.c, ''), 'p', x.p, 'q', x.q, 's', nullif(x.s, ''), 'n', nullif(x.n, ''),
    't', (select short from public.tc_names where slug = x.t), 'o', (select short from public.tc_names where slug = x.o))) order by x.d, x.id), '[]'::jsonb)
  from public.tc_changes_t x where x.d >= public.tc_today() - 1
$$;
create or replace function public.tc_public() returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('table', public.tc_now('table'), 'cal', public.tc_now('cal'),
    'subj', (select data || jsonb_build_object('rev', rev) from public.tc_docs where id = 'subj'),
    'bells', (select data || jsonb_build_object('rev', rev) from public.tc_docs where id = 'bells'),
    'names', (select jsonb_object_agg(slug, short) from public.tc_names), 'changes', public.tc_changes())
$$;

-- ---------- the portal: get | save | drop | version | day | undo ----------
create or replace function public.tc_desk(p_action text, p_req jsonb default '{}'::jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
#variable_conflict use_variable
declare me uuid := (select auth.uid()); q jsonb := coalesce(p_req, '{}'::jsonb); r public.tc_docs; j jsonb; x jsonb; who text; c text; k text; dt date; ids bigint[] := '{}'; i bigint; m int;
begin
  if me is null or not public.is_admin() then return jsonb_build_object('ok', false, 'error', 'rights'); end if;
  select coalesce(full_name, '') into who from public.profiles where id = me;
  perform public.tc_turn();
  begin
    if p_action = 'save' then                                                   -- {doc, rev, data}; rev 0 = begin table2 or cal2
      k := q ->> 'doc';
      if coalesce(k not in ('subj', 'bells', 'table', 'table2', 'cal', 'cal2'), true) then perform public.tc_bad('action'); end if;
      select * into r from public.tc_docs where id = k for update;
      if q ->> 'rev' is distinct from coalesce(r.rev, 0)::text then perform public.tc_bad('changed'); end if;
      j := public.tc_clean(k, q -> 'data');
      if k = 'cal2' and (j ->> 'year') <= (select data ->> 'year' from public.tc_docs where id = 'cal') then perform public.tc_bad('year'); end if;
      if r.id is null then
        select coalesce(max(rev), 0) + 1 into m from public.tc_log where doc = k;  -- the numbers of an older draft are not used again
        insert into public.tc_docs (id, data, rev, by_name) values (k, j, m, who);
        insert into public.tc_log (doc, rev, by_id, by_name, data) values (k, m, me, who, j);
      elsif j is distinct from r.data then
        update public.tc_docs set data = j, rev = rev + 1, updated_at = now(), by_name = who where id = k;
        insert into public.tc_log (doc, rev, by_id, by_name, data) values (k, r.rev + 1, me, who, j);
      end if;
      delete from public.tc_log where doc = k and id not in (select id from public.tc_log where doc = k order by id desc limit 60);
      perform public.tc_turn();                                                 -- "from today": at once
    elsif p_action = 'drop' then                                                -- throw the prepared one away (it stays in the history)
      if coalesce(q ->> 'doc' not in ('table2', 'cal2'), true) then perform public.tc_bad('action'); end if;
      delete from public.tc_docs where id = q ->> 'doc' and rev::text = q ->> 'rev';
      if not found then perform public.tc_bad('changed'); end if;
    elsif p_action = 'version' then                                             -- one old version, to look at or to bring back
      select data into j from public.tc_log where id = (q ->> 'id')::bigint;
      return jsonb_build_object('ok', j is not null, 'error', 'action', 'data', j);
    elsif p_action = 'day' then                                                 -- {items: [{d, k, c, p, q, t, o, s, n}]}: one-day changes
      if jsonb_typeof(q -> 'items') is distinct from 'array' or jsonb_array_length(q -> 'items') not between 1 and 40 then perform public.tc_bad('action'); end if;
      select jsonb_array_length(data -> 'list') into m from public.tc_docs where id = 'bells';
      for x in select value from jsonb_array_elements(q -> 'items') loop
        dt := public.tc_date(x ->> 'd', 'day'); k := coalesce(x ->> 'k', ''); c := coalesce(x ->> 'c', '');
        if dt < public.tc_today() or dt > public.tc_today() + 120 or extract(isodow from dt) > 5 then perform public.tc_bad('day'); end if;
        if k not in ('sub', 'cancel', 'add', 'move', 'away') then perform public.tc_bad('action'); end if;
        if k = 'away' then c := ''; elsif not (public.tc_now('table') -> 'classes') ? c then perform public.tc_bad('class'); end if;
        if k <> 'away' and coalesce(x ->> 'p', '') !~ '^\d{1,2}$' or k = 'move' and coalesce(x ->> 'q', '') !~ '^\d{1,2}$' then perform public.tc_bad('lesson'); end if;
        if k <> 'away' and (x ->> 'p')::int not between 1 and m or k = 'move' and ((x ->> 'q')::int not between 1 and m or x ->> 'q' = x ->> 'p') then perform public.tc_bad('lesson'); end if;
        if k in ('sub', 'away') and coalesce(x ->> 't', '') = '' or k = 'sub' and x ->> 't' = x ->> 'o' then perform public.tc_bad('teacher'); end if;
        if (k = 'add' or coalesce(x ->> 's', '') <> '') and not exists (select 1 from public.tc_docs, jsonb_array_elements(data -> 'list') s where id = 'subj' and s.value ->> 0 = x ->> 's') then perform public.tc_bad('subject'); end if;
        if k in ('sub', 'add', 'away') and coalesce(x ->> 't', '') <> '' then perform public.tc_short(x ->> 't'); end if;
        if k = 'sub' and coalesce(x ->> 'o', '') <> '' then perform public.tc_short(x ->> 'o'); end if;
        -- a newer change of the same lesson takes the place of the older one (two groups: each teacher has an own one)
        delete from public.tc_changes_t z where z.d = dt and (case when k = 'away' then z.k = 'away' and z.t = x ->> 't'
          else z.c = c and z.p = (x ->> 'p')::int and (z.k <> 'sub' or k <> 'sub' or z.o = coalesce(x ->> 'o', '')) and z.k <> 'away' end) and not z.id = any (ids);
        insert into public.tc_changes_t (d, k, c, p, q, t, o, s, n, by_id, by_name) values (dt, k, c, case when k <> 'away' then (x ->> 'p')::int end, case when k = 'move' then (x ->> 'q')::int end,
          case when k in ('sub', 'add', 'away') then coalesce(x ->> 't', '') else '' end, case when k = 'sub' then coalesce(x ->> 'o', '') else '' end,
          case when k in ('sub', 'add') then coalesce(x ->> 's', '') else '' end, public.tc_line(x ->> 'n', 120, 'note'), me, who) returning id into i;
        ids := ids || i;
      end loop;
    elsif p_action = 'undo' then                                                -- {ids: [...]}: take changes away
      delete from public.tc_changes_t where id in (select value::bigint from jsonb_array_elements_text(q -> 'ids')) and d >= public.tc_today();
    elsif p_action <> 'get' then
      perform public.tc_bad('action');
    end if;
  exception when sqlstate 'P0001' then
    get stacked diagnostics c = message_text;
    if c !~ '^tc:' then raise; end if;
    return jsonb_build_object('ok', false, 'error', substr(c, 4));
  end;
  return jsonb_build_object('ok', true,
    'docs', (select jsonb_object_agg(d.id, jsonb_build_object('data', d.data, 'rev', d.rev, 'at', d.updated_at, 'by', d.by_name)) from public.tc_docs d),
    'log', coalesce((select jsonb_agg(jsonb_build_object('id', l.id, 'doc', l.doc, 'rev', l.rev, 'at', l.at, 'by', l.by_name) order by l.id desc)
      from (select id, doc, rev, at, by_name, row_number() over (partition by doc order by id desc) n from public.tc_log) l where l.n <= 30), '[]'::jsonb),
    'changes', coalesce((select jsonb_agg(jsonb_build_object('id', z.id, 'd', z.d, 'k', z.k, 'c', z.c, 'p', z.p, 'q', z.q, 't', z.t, 'o', z.o, 's', z.s, 'n', z.n, 'by', z.by_name) order by z.d, z.c, z.p, z.id)
      from public.tc_changes_t z where z.d >= public.tc_today() - 30), '[]'::jsonb),
    'heads', public.stf_heads(),
    'people', coalesce((select jsonb_agg(jsonb_build_object('slug', p.slug, 'la', p.data ->> 'la', 'cy', p.data ->> 'cy', 'subj', p.data -> 'subj', 'here', p.status = 'here', 'short', n.short) order by p.data ->> 'la')
      from public.stf_people p left join public.tc_names n on n.slug = p.slug where p.kind = 'teacher'), '[]'::jsonb));
end $$;

-- ---------- rights ----------
do $$ declare f text; begin
  for f in select p.oid::regprocedure::text from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname in
    ('tc_bad', 'tc_today', 'tc_date', 'tc_line', 'tc_short', 'tc_clean', 'tc_now', 'tc_turn', 'tc_changes', 'tc_public', 'tc_desk') loop
    execute format('revoke all on function %s from public, anon, authenticated', f);
  end loop;
end $$;
grant execute on function public.tc_changes(), public.tc_public() to anon, authenticated;
grant execute on function public.tc_desk(text, jsonb) to authenticated;

-- ---------- two older functions, changed in place ----------
do $do$
declare d text; n text;
begin
  if to_regprocedure('public.sd_feature(text,text)') is not null then
    d := pg_get_functiondef('public.sd_feature(text,text)'::regprocedure);
    if position('|rv_' in d) > 0 and position('|tc_' in d) = 0 then execute replace(d, '|rv_', '|tc_|rv_'); end if;
  end if;
  -- the 07:30 list of observations shows the lesson times of the portal instead of a typed copy
  if to_regprocedure('public.obs_remind()') is not null then
    d := pg_get_functiondef('public.obs_remind()'::regprocedure);
    n := regexp_replace(d, 'bells text\[\] := array\[[^\]]*\];', 'bells text[] := (select array_agg(ltrim(b.value ->> 0, ''0'') order by b.ordinality) from public.tc_docs, jsonb_array_elements(data -> ''list'') with ordinality b where id = ''bells'');');
    if n <> d then execute n; end if;
  end if;
end $do$;
