-- 97: University finder (needs 27 and 96; run 97 again after re-running 96, it replaces uni_info_guard()).
-- New columns on universities, used by the search in universities.html#find:
--   subjects (fixed ids, names un_sj_* in uni-i18n.js), cost_year + cost_currency (the lowest yearly tuition before any scholarship),
--   scholarship (full | partial | none = the best one a student from abroad can get), scholarship_note, ielts_min, sat_min, study_langs.
-- Empty = "the school does not know yet"; the page never treats empty as "no".
-- Who: as in 96, admins write, members read. Nothing existing is changed or deleted. Safe to run twice: a university that is already
-- there is left alone, and the subjects/city of the Uzbek ones are filled only where they are empty.

alter table public.universities
  add column if not exists subjects text[] check (subjects is null or (cardinality(subjects) <= 11 and subjects <@ array['it','eng','sci','med','biz','law','hum','soc','art','agr','edu'])),
  add column if not exists cost_year numeric(12,0) check (cost_year >= 0),
  add column if not exists cost_currency text check (cost_currency ~ '^[A-Z]{3}$'),
  add column if not exists scholarship text check (scholarship in ('full', 'partial', 'none')),
  add column if not exists scholarship_note text check (char_length(scholarship_note) <= 400),
  add column if not exists ielts_min numeric(2,1) check (ielts_min between 1 and 9),
  add column if not exists sat_min int check (sat_min between 400 and 1600),
  add column if not exists study_langs text[] check (study_langs is null or (cardinality(study_langs) <= 8 and study_langs <@ array['en','ru','uz','kaa','kk','tr','ko','zh','hu','de']));

create or replace function public.uni_info_guard()
returns trigger language plpgsql security definer set search_path = '' as $$
declare me uuid := (select auth.uid());
begin
  if me is not null and not public.is_admin() then
    if tg_op = 'INSERT' then
      new.deadline := null; new.apply_url := null; new.docs := null; new.tests := null; new.fee := null;
      new.info_note := null; new.info_checked_on := null; new.info_by := null;
      new.subjects := null; new.cost_year := null; new.cost_currency := null; new.scholarship := null; new.scholarship_note := null;
      new.ielts_min := null; new.sat_min := null; new.study_langs := null;
    end if;
    return new;
  end if;
  if new.info_checked_on > (now() at time zone 'Asia/Tashkent')::date then raise exception 'The checked day cannot be in the future'; end if;
  if tg_op = 'INSERT' then
    new.info_by := case when new.info_checked_on is null then null else me end;
  elsif new.info_checked_on is distinct from old.info_checked_on then new.info_by := me;
  elsif new.info_by is not null then new.info_by := old.info_by;   -- null = that account is being deleted
  end if;
  return new;
end $$;
revoke all on function public.uni_info_guard() from public, anon, authenticated;

-- Universities in Uzbekistan: subjects from the official list of programmes (portal/data/uni-2026.json)
update public.universities u set subjects = coalesce(u.subjects, v.s), city = coalesce(u.city, v.c)
from (values
  ('%Qoraqalpoq davlat universiteti', 'Nukus', array['it','eng','sci','biz','law','hum','soc','art','agr','edu']),
  ('Qarshi davlat universiteti', 'Qarshi', array['it','eng','sci','med','biz','hum','soc','art','agr','edu']),
  ('Andijon davlat tibbiyot instituti', 'Andijon', array['med']),
  ('Qoraqalpog_iston tibbiyot instituti', 'Nukus', array['med']),
  ('O_zbekiston davlat jahon tillari universiteti', 'Toshkent', array['biz','hum','soc','edu']),
  ('Samarqand davlat veterinariya%Nukus filiali', 'Nukus', array['biz','agr']),
  ('Nukus davlat texnika universiteti', 'Nukus', array['it','eng','sci','biz']),
  ('Samarqand davlat pedagogika instituti', 'Samarqand', array['it','sci','hum','soc','edu']),
  ('Namangan davlat universiteti', 'Namangan', array['it','eng','sci','med','biz','law','hum','soc','art']),
  ('%Nukus davlat pedagogika instituti', 'Nukus', array['it','sci','hum','soc','edu']),
  ('%Urganch davlat universiteti', 'Urganch', array['it','eng','sci','biz','law','hum','soc','art','agr']),
  ('O_zbekiston davlat san_at va madaniyat instituti Nukus filiali', 'Nukus', array['soc','art']),
  ('Toshkent davlat tibbiyot universiteti Chirchiq filiali', 'Chirchiq', array['med']),
  ('%RANCH%Nukus kampusi', 'Nukus', null::text[]),
  ('Urganch davlat tibbiyot instituti', 'Urganch', array['med']),
  ('Termiz davlat universiteti', 'Termiz', array['it','eng','sci','biz','law','hum','soc','art','edu']),
  ('_Cyber university_ davlat universiteti', 'Toshkent', array['it','biz','law'])
) as v(n, c, s) where u.name like v.n and u.country ~* '^[ou].?zbeki?st' and (u.subjects is null or u.city is null);

-- Universities abroad. Facts come from official pages. info_checked_on is set only where the page itself was opened that day;
-- the others show "Not yet checked on the official site". No dates are guessed: an unknown deadline stays empty.
insert into public.universities (name, country, city, website, subjects, study_langs, deadline, apply_url, docs, tests, fee, cost_year, cost_currency, scholarship, scholarship_note, ielts_min, sat_min, info_note, info_checked_on) values
  ('KAIST', 'South Korea', 'Daejeon', 'https://admission.kaist.ac.kr/intl-undergraduate', array['it','eng','sci'], array['en'], '2027-01-14'::date, 'https://univapply.kaist.ac.kr/interapply', null::jsonb, null, null, null, null, 'full', 'KAIST Scholarship: 8 semestr oqıw biypul, ayına 350 000 KRW hám medicinalıq qamsızlandırıw. Bólek arza kerek emes. Birinshi kurstan keyin GPA 2.7/4.3 ten joqarı bolıwı kerek.', null, null, 'Arza 2027-jıl 14-yanvar, saat 18:00 ge shekem (Koreya waqtı). Usınıs xatı 21-yanvarǵa shekem. Nátiyje 25-martta.', '2026-12-16'::date),
  ('UNIST', 'South Korea', 'Ulsan', 'https://admu-intl.unist.ac.kr/', array['it','eng','sci','biz','art'], array['en'], '2027-01-22'::date, 'https://studyinkorea.go.kr/', '[{"k": "form"}, {"k": "transcript"}, {"t": "Attestat yamasa mektep pitkeriw haqqında anıqlama"}, {"k": "tests"}, {"k": "passport"}, {"t": "Ata-ananıń puqaralıǵı hám tuwısqanlıq hújjetleri"}, {"k": "fee"}]'::jsonb, 'TOEFL, IELTS, TEPS yamasa TOEIC (sońǵı 2 jıl ishinde). Minimal ball kórsetilmegen. SAT shárt emes', '50 000 KRW', null, null, 'full', 'Jańa qabıl etilgenlerge oqıw tólemin jabatuǵın grant bar; keyingi semestrlerde bahalarǵa baylanıslı tolıq yamasa yarım. Grantsız baǵdar da bar: arzada grant baǵdarın tańlań.', null, null, 'Arza 2027-jıl 22-yanvar, saat 16:00 ge shekem (Koreya waqtı). Hújjetler inglis tilinde yamasa notarial awdarma menen. Nátiyje 7-mayda.', '2026-12-16'::date),
  ('Nazarbayev University', 'Kazakhstan', 'Astana', 'https://nu.edu.kz/', array['it','eng','sci','med','biz','hum','soc'], array['en'], '2027-02-02'::date, 'https://apply.nu.edu.kz/en/admissions', null::jsonb, 'IELTS 6.0 (Writing 6.0, qalǵanları 5.5) hám SAT 1240 yamasa ACT 26. Tayarlıq kursı (NUFYP): IELTS 5.5, SAT 1140 yamasa ACT 24', null, null, null, 'full', 'Abay Qunanbaev stipendiyası eń kúshli shet elli talabalarǵa: oqıw tólemi, medicinalıq qamsızlandırıw hám aylıq stipendiya.', 6.0, 1240, '2-fevral — grant ushın arza múddeti, IELTS nátiyjesi 28-yanvarǵa shekem. Grant ushın SAT eń keshi 2026-jıl 5-dekabrde tapsırılǵan bolıwı kerek edi. Tólemli oqıwǵa arza keyinirek te qabıl etiledi, sánesin saytta tekseriń.', '2026-12-16'::date),
  ('Al-Farabi Kazakh National University', 'Kazakhstan', 'Almaty', 'https://farabi.university/', array['it','sci','med','biz','law','hum','soc'], array['kk','ru','en'], null::date, 'https://farabi.university/students/inostrannym-studentam?lang=en', null::jsonb, null, null, null, null, null, null, null, null, 'Shet elli talabalar jıl dawamında dizimnen óte aladı.', null::date),
  ('SDU University', 'Kazakhstan', 'Kaskelen', 'https://sdu.edu.kz/', array['it','sci','biz','law','hum','soc','edu'], array['en','kk','ru'], null::date, 'https://admissions.sdu.edu.kz/', null::jsonb, null, null, null, null, null, null, null, null, 'Qabıllaw Qazaqstannıń UNT testi boyınsha. Ózbekstan oqıwshıları ushın qaǵıydanı universitetten sorań.', null::date),
  ('Kazakh University of Technology and Business (KazUTB)', 'Kazakhstan', 'Astana', 'https://www.kaztbu.edu.kz/en/priem-inostrannyh-grazhdan', array['it','eng','biz'], array['kk','ru'], null::date, null, null::jsonb, 'Qabıllaw komissiyası menen sáwbet', null, null, null, null, null, null, null, null, null::date),
  ('Karaganda Technical University (Abylkas Saginov)', 'Kazakhstan', 'Karaganda', 'https://www.kstu.kz/', array['it','eng'], array['kk','ru'], null::date, null, null::jsonb, null, null, null, null, null, null, null, null, 'Shet elli talabalar Qazaqstan húkimetiniń stipendiya baǵdarlamasına tapsıra aladı. Múddetin universitetten sorań.', null::date),
  ('Middle East Technical University (METU / ODTÜ)', 'Turkey', 'Ankara', 'https://iso.metu.edu.tr/en', array['it','eng','sci','biz','soc','edu'], array['en'], null::date, null, null::jsonb, 'SAT, TR-YÖS yamasa dizimdegi basqa imtixan. Dizim saytta; nátiyje 2 jıl jaramlı', null, null, null, null, null, null, null, '2027-jıl múddeti ele járiyalanbaǵan. Aldıńǵı jılı arza 1-iyunnan 12-iyulge shekem qabıl etildi.', '2026-12-16'::date),
  ('Koç University', 'Turkey', 'Istanbul', 'https://international.ku.edu.tr/', array['eng','sci','med','biz','law','hum','soc'], array['en'], null::date, null, null::jsonb, 'SAT/ACT, IB, A-Level, TR-YÖS yamasa basqa tán alınǵan imtixan', null, null, null, 'full', 'Oqıw tóleminiń 25, 50, 75 yamasa 100 procenti (Medicinadan basqa). Bólek arza kerek emes. Jasaw qárejeti kirmeydi.', null, null, null, null::date),
  ('Sabancı University', 'Turkey', 'Istanbul', 'https://iro.sabanciuniv.edu/en', array['it','eng','sci','biz','soc','art'], array['en'], null::date, 'https://iro.sabanciuniv.edu/en/how-apply', null::jsonb, null, null, 36500, 'USD', 'partial', 'Oqıw tóleminiń 25, 40, 50, 60 yamasa 75 procentine shekem jeńillik; jataqxana granti de bar.', null, null, 'Tólem 2026–2027 oqıw jılı ushın. 2027-jıl múddeti saytta tabılmadı.', '2026-12-16'::date),
  ('Tsinghua University', 'China', 'Beijing', 'https://international.join-tsinghua.edu.cn/', array['it','eng','sci','med','biz','law','hum','soc','art'], array['zh','en'], '2027-02-28'::date, 'https://apply.join-tsinghua.edu.cn/international/res/SpecialWsbm/index.html', null::jsonb, 'Inglis tilindegi baǵdarlar: IELTS/TOEFL (minimal ball kórsetilmegen). Qıtay-inglis baǵdarları: HSK 5 hám IELTS/TOEFL', '800 CNY', 26000, 'CNY', null, null, null, null, 'Ekinshi basqısh: 2027-jıl 28-fevral, saat 17:00 ge shekem (Pekin waqtı). Tólem jılına 26 000–40 000 CNY, medicinanıń joqarı kurslarında kóbirek, tolıq inglis tilindegi baǵdarlarda 100 000 CNY. 2027-jıl 1-sentyabrde 18 jasqa tolǵan bolıw kerek.', '2026-12-16'::date),
  ('Xi''an Jiaotong-Liverpool University (XJTLU)', 'China', 'Suzhou', 'https://www.xjtlu.edu.cn/en/admissions/global', array['it','eng','sci','biz','hum','soc','art'], array['en'], '2027-04-30'::date, 'https://www.xjtlu.edu.cn/en/admissions/global/how-to-apply', null::jsonb, null, null, 99000, 'CNY', 'partial', 'Oqıw tóleminiń 50 procentine shekem. Basqıshlar: 15-yanvar, 28-fevral, 31-mart, 30-aprel. 31-martqa shekem tapsırıp, usınıs alǵanlarǵa jáne 10 procent jeńillik.', null, null, '30-aprel — grant ushın eń sońǵı múddet. Erterek tapsırǵan jaqsı.', '2026-12-16'::date),
  ('VIT (Vellore Institute of Technology)', 'India', 'Vellore', 'https://vit.ac.in/', array['it','eng','sci','biz','art','agr'], array['en'], null::date, 'https://vit.ac.in/applications-open-2027-28', null::jsonb, null, null, 3450, 'USD', null, null, null, null, 'Tólem jılına (2026–2027): B.Tech 9 000 USD; BCA, B.Sc, B.Com, BBA 3 450 USD. 2027–28 ushın arzalar ashıq.', '2026-12-16'::date),
  ('Sharda University', 'India', 'Greater Noida', 'https://www.sharda.ac.in/international/admission-faqs', array['it','eng','sci','med','biz','law','hum','soc','art','agr'], array['en'], null::date, null, null::jsonb, null, null, null, null, null, null, null, null, 'Study in India baǵdarlaması arqalı grant bar. Ózbekstan ushın tólem hám jeńillikti universitetten sorań.', null::date)
on conflict do nothing;

-- Hungary: every one through the Stipendium Hungaricum call 2027/2028, so the same deadline, documents and scholarship.
insert into public.universities (name, country, city, website, subjects, study_langs, deadline, apply_url, docs, tests, scholarship, scholarship_note, info_note, info_checked_on)
select v.n, 'Hungary', v.c, v.w, v.s, array['en','hu'], '2027-01-15'::date, 'https://apply.stipendiumhungaricum.hu/', '[{"k": "form"}, {"k": "essay"}, {"k": "transcript"}, {"k": "tests"}, {"k": "passport"}, {"t": "Attestat yamasa onıń ornına qol qoyılǵan bildiriw"}]'::jsonb,
  coalesce(v.t, 'Til dárejesin hár universitet ózi belgileydi'), 'full',
  'Stipendium Hungaricum: oqıw biypul, ayına 43 700 HUF stipendiya, jataqxana yamasa ayına 40 000 HUF, medicinalıq qamsızlandırıw. Bul pul barlıq jasaw qárejetin jappaydı.',
  'Múddet Stipendium Hungaricum ushın: 2027-jıl 15-yanvar, saat 14:00 (Evropa waqtı). Eki baǵdarǵa shekem tańlawǵa boladı. Arza Ózbekstandaǵı juwapker mákemege de tapsırılıwı kerek. Sońǵı klass oqıwshıları da tapsıra aladı: attestat 1-avgustqa shekem júklenedi. Baǵdar usı jıl ashıq ekenin arza sistemasında tekseriń.', '2026-12-16'::date
from (values
  ('University of Debrecen', 'Debrecen', 'https://edu.unideb.hu/', array['it','eng','sci','med','biz','hum','agr','edu'], null),
  ('University of Szeged', 'Szeged', 'https://u-szeged.hu/english', array['it','eng','sci','med','biz','law','hum','soc','agr','art'], 'Medicina ushın inglis tili B2; basqa baǵdarlardı saytta tekseriń'),
  ('University of Pécs', 'Pécs', 'https://international.pte.hu/', array['it','eng','sci','med','biz','law','hum','soc','art'], null),
  ('Eötvös Loránd University (ELTE)', 'Budapest', 'https://www.elte.hu/en', array['it','sci','biz','law','hum','soc','edu'], null),
  ('University of Pannonia', 'Veszprém', 'https://uni-pannon.hu/', array['it','eng','sci','biz','hum'], null),
  ('University of Sopron', 'Sopron', 'https://www.uni-sopron.hu/', array['eng','biz','agr','art','edu'], null)
) as v(n, c, w, s, t)
on conflict do nothing;
