-- =====================================================================
-- 211: teachers and staff of the website, changed in the portal (sitestaff.html) instead of in the code.
-- Run in Supabase → SQL Editor. Safe to run twice (what was saved in the portal stays). Needs 01, 14 (teachers, assign_class_head), 60 (staff_emails), 151.
-- Edits in place: sd_feature() of 151, ord_home() of 105, ix_home() of 180, qx_staff() of 181 (people who left are not offered any more):
-- after running one of those files again, run this file again. Running 60 again puts back the e-mails of the code: then save the changed people once more.
--
--  · Administrators only. stf_people = what the website shows about a person; public.teachers (the portal's own list) is kept in step by stf_sync().
--  · The website build (_src/stafflive.py) reads stf_public(). The first rows below are the lists of the code on 26 Dec 2026, so running this file
--    changes nothing on the website and nobody in public.teachers.
--  · Nobody is ever deleted: "left the school" keeps the row (teachers.kind = 'left'), so journals, certificates and old seminars keep the name.
--  · Class teachers stay in teachers.head_classes (assign_class_head of 14): one place for the portal and the website.
--  · E-mail, phone, Telegram and birthday typed here are shown to everybody on the website. Never add document numbers, addresses or salaries.
-- Pages read NO table here: everything goes through the functions below.
-- =====================================================================

create table if not exists public.stf_people (
  slug text primary key,                                     -- the address on the website and the key of public.teachers; never changes
  kind text not null check (kind in ('teacher', 'staff')),   -- staff = the page "Leadership and staff"; a member of staff who also teaches has two rows (data.t)
  key text not null,                                         -- the name the code knows the person by; never changes, also when the name is corrected
  pos int not null,                                          -- order of the staff page
  status text not null default 'here' check (status in ('here', 'left')),
  left_on date,
  data jsonb not null,                                       -- cleaned by stf_clean(): see there for the fields
  rev int not null default 1,                                -- goes up at every change: two people cannot overwrite each other
  updated_at timestamptz not null default now(),
  by_name text not null default '',
  unique (kind, key)
);
create table if not exists public.stf_log (
  id bigint generated always as identity primary key,
  slug text not null default '',
  act text not null,                                         -- start | add | edit | leave | back | order | heads
  at timestamptz not null default now(),
  by_id uuid,
  by_name text not null default '',
  data jsonb
);
create index if not exists stf_log_slug on public.stf_log (slug, id desc);
alter table public.stf_people enable row level security;
alter table public.stf_log enable row level security;
revoke all on public.stf_people, public.stf_log from public, anon, authenticated;

alter table public.teachers drop constraint if exists teachers_kind_check;
alter table public.teachers add constraint teachers_kind_check check (kind in ('teacher', 'leader', 'left'));

-- made by: python3 _src/stafflive.py seed
insert into public.stf_people (slug, kind, key, pos, data) values
  ('aynazarov-ajiniyaz', 'teacher', 'Айназаров Ажинияз', 1, '{"la":"Aynazarov Ajiniyaz","cy":"Айназаров Ажинияз","subj":"math","cat":"high","edu":[[2018,"ksu","ba"]],"spec":"math","train":2022,"since":2019,"join":"2022","bd":"1995-12-10","email":"aynazarov1095@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Xalıqaralıq SAT sertifikatı","International SAT certificate","Xalqaro SAT sertifikati","Международный сертификат SAT"],"l":[]},{"t":["Milliy sertifikat","National certificate","Milliy sertifikat","Национальный сертификат"],"l":[]}],"photo":""}'),
  ('aynazarov-qurbanazar', 'teacher', 'Айназаров Қурбаназар', 2, '{"la":"Aynazarov Qurbanazar","cy":"Айназаров Қурбаназар","subj":"math","cat":"high","edu":[[2015,"nspi","ba"],[2022,"ksu","ma"]],"spec":"math","train":null,"since":null,"join":"","bd":"1992-08-26","email":"aynazarovkurbanazar@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Xalıqaralıq SAT sertifikatı","International SAT certificate","Xalqaro SAT sertifikati","Международный сертификат SAT"],"l":[]},{"t":["Milliy sertifikat A+ (matematika)","National certificate A+ (mathematics)","Milliy sertifikat A+ (matematika)","Национальный сертификат A+ (математика)"],"l":[]},{"t":["Agentliktiń Húrmet jarlıǵı","Honorary Certificate of the Agency for Specialized Educational Institutions","Agentlik Faxriy yorlig‘i","Почётная грамота Агентства"],"l":[]}],"photo":""}'),
  ('aytmuratova-dilfuza', 'teacher', 'Айтмуратова Дилфуза', 3, '{"la":"Aytmuratova Dilfuza","cy":"Айтмуратова Дилфуза","subj":"eng","cat":"high","edu":[[2017,"nspi","ba"]],"spec":"eng_lit","train":2023,"since":2017,"join":"2023","bd":"1993-09-17","email":"aytmuratovadilfuza061@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Xalıqaralıq TKT sertifikatı (1, 2, 3-modul, Band 3)","International TKT certificate (modules 1–3, Band 3)","Xalqaro TKT sertifikati (1, 2, 3-modul, Band 3)","Международный сертификат TKT (модули 1–3, Band 3)"],"l":[]},{"t":["Multilevel B2 sertifikatı","Multilevel B2 certificate","Multilevel B2 sertifikati","Сертификат Multilevel B2"],"l":[]}],"photo":""}'),
  ('amanbaeva-quralay', 'teacher', 'Аманбаева Қуралай', 4, '{"la":"Amanbaeva Quralay","cy":"Аманбаева Қуралай","subj":"eng","cat":"spec","edu":[[2025,"nspi","ba"]],"spec":"foreign_eng","train":null,"since":2025,"join":"2025","bd":"2004-12-13","email":"quralayamanbaeva4@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Britaniya Keńesiniń «Mektep chempionları» joybarı (6-basqısh) seminarınıń qatnasıwshısı, Tashkent (2026)","Participant of the British Council “School Champions” project workshop (stage 6), Tashkent (2026)","Britaniya Kengashining «Maktab chempionlari» loyihasi (6-bosqich) seminari ishtirokchisi, Toshkent (2026)","Участница семинара проекта Британского Совета «Школьные чемпионы» (6-й этап), Ташкент (2026)"],"l":[]},{"t":["«Classroom management structures» maqalası «Лучшие интеллектуальные исследования» jurnalında jarıq kórdi (2025)","Article “Classroom management structures” published in the journal «Лучшие интеллектуальные исследования» (2025)","«Classroom management structures» maqolasi «Лучшие интеллектуальные исследования» jurnalida chop etilgan (2025)","Статья «Classroom management structures» опубликована в журнале «Лучшие интеллектуальные исследования» (2025)"],"l":[]},{"t":["Milliy B2 hám xalıqaralıq EF SET B2 sertifikatları","National B2 and international EF SET B2 certificates","Milliy B2 va xalqaro EF SET B2 sertifikatlari","Национальный B2 и международный EF SET B2"],"l":[]}],"photo":""}'),
  ('arzibaev-tolisbay', 'teacher', 'Арзибаев Толисбай', 5, '{"la":"Arzibaev Tolisbay","cy":"Арзибаев Толисбай","subj":"art","cat":"spec","edu":[[2022,"nspi","ba"]],"spec":"art_eng","train":2026,"since":2022,"join":"","bd":"1999-11-01","email":"tolisbayarzibaev893@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[],"photo":""}'),
  ('artikova-shaxnoza', 'teacher', 'Артикова Шахноза', 6, '{"la":"Artikova Shaxnoza","cy":"Артикова Шахноза","subj":"phys","cat":"first","edu":[[2018,"ksu","ba"]],"spec":"phys","train":2023,"since":2018,"join":"2026-03-02","bd":"1995-08-08","email":"artikovashakhnoza0808@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Milliy sertifikat B+","National certificate B+","Milliy sertifikat B+","Национальный сертификат B+"],"l":[]}],"photo":""}'),
  ('atashov-aziz', 'teacher', 'Аташов Азиз', 7, '{"la":"Atashov Aziz","cy":"Аташов Азиз","subj":"chem","cat":"high","edu":[[2010,"ksu","ba"],[2012,"ksu","ma"]],"spec":"bioorg","train":null,"since":null,"join":"","bd":"","email":"","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Ximiya pánleri boyınsha filosofiya doktorı (PhD)","Doctor of Philosophy (PhD) in Chemistry","Kimyo fanlari bo‘yicha falsafa doktori (PhD)","Доктор философии (PhD) по химическим наукам"],"l":[]}],"photo":""}'),
  ('begalieva-jarqin', 'teacher', 'Бегалиева Жарқин', 8, '{"la":"Begalieva Jarqin","cy":"Бегалиева Жарқин","subj":"kaa","cat":"high","edu":[[2016,"ksu","ba"]],"spec":"phil_kaa","train":2022,"since":2016,"join":"2023-08-05","bd":"1993-02-21","email":"begalievajarqin1@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Attestaciyadan 98 ball toplap, rekord nátiyje kórsetti (28-noyabr, 2026)","Set a record at attestation with 98 points (28 November 2026)","Attestatsiyadan 98 ball to‘plab, rekord natija ko‘rsatdi (2026-yil 28-noyabr)","Рекордный результат на аттестации — 98 баллов (28 ноября 2026)"],"l":[["news/2026-11-28-jarqin-begalieva-sets-a-record-with/",["Jańalıq","News","Yangilik","Новость"]]]},{"t":["Milliy sertifikat A (qaraqalpaq tili hám ádebiyatı)","National certificate A (Karakalpak language and literature)","Milliy sertifikat A (qoraqalpoq tili va adabiyoti)","Национальный сертификат A (каракалпакский язык и литература)"],"l":[]},{"t":["Eki xalıqaralıq ilimiy-ámeliy konferenciya toplamında maqalaları jarıq kórgen","Articles published in two international research conference proceedings","Ikki xalqaro ilmiy-amaliy konferensiya to‘plamida maqolalari chop etilgan","Статьи в сборниках двух международных научно-практических конференций"],"l":[]}],"photo":""}'),
  ('berdibaev-salamat', 'teacher', 'Бердибаев Саламат', 9, '{"la":"Berdibaev Salamat","cy":"Бердибаев Саламат","subj":"math","cat":"second","edu":[[2026,"nspi","ba"]],"spec":"math_inf","train":null,"since":null,"join":"","bd":"2005-02-19","email":"","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Milliy sertifikat A+ (matematika)","National certificate A+ (mathematics)","Milliy sertifikat A+ (matematika)","Национальный сертификат A+ (математика)"],"l":[]},{"t":["Xalıqaralıq SAT sertifikatı","International SAT certificate","Xalqaro SAT sertifikati","Международный сертификат SAT"],"l":[]},{"t":["CEFR B2 sertifikatı","CEFR B2 certificate","CEFR B2 sertifikati","Сертификат CEFR B2"],"l":[]},{"t":["«Ulıǵbek» atındaǵı mámleketlik stipendiya iyesi (2025/2026)","“Ulugbek” State Scholarship holder (2025/2026)","«Ulug‘bek» nomidagi davlat stipendiyasi sohibi (2025/2026)","Обладатель государственной стипендии имени Улугбека (2025/2026)"],"l":[]}],"photo":""}'),
  ('davirxanov-jenisbay', 'teacher', 'Давирханов Женисбай', 10, '{"la":"Daurxanov Jenisbay Torexan ulı","cy":"Даурханов Женисбай","subj":"math","cat":"first","edu":[[2021,"nspi","ba"],[2023,"nspi","ma"]],"spec":"method_sci","train":2026,"since":2021,"join":"2023","bd":"1997-05-02","email":"dawirxanovjenisbay@gmail.com","pos":["Kásiplik awqam baslıǵı","Chair of the trade union committee","Kasaba uyushmasi raisi","Председатель профсоюзного комитета"],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["«Eurasian Journal of Academic Research» xalıqaralıq jurnalında 1 hám respublikalıq konferenciyalarda 2 maqala","1 article in the international “Eurasian Journal of Academic Research” and 2 at national conferences","«Eurasian Journal of Academic Research» xalqaro jurnalida 1 ta va respublika konferensiyalarida 2 ta maqola","1 статья в международном журнале «Eurasian Journal of Academic Research» и 2 на республиканских конференциях"],"l":[]},{"t":["Ilimiy maqalaǵa avtorlıq gúwalıǵı","Copyright certificate for a research article","Ilmiy maqolaga mualliflik guvohnomasi","Авторское свидетельство на научную статью"],"l":[]}],"photo":""}'),
  ('dilmuratov-damir', 'teacher', 'Дилмуратов Дамир', 11, '{"la":"Dilmuratov Damir","cy":"Дилмуратов Дамир","subj":"math","cat":"second","edu":[[2026,"ksu","ba"]],"spec":"math","train":null,"since":null,"join":"","bd":"2003-05-24","email":"dilmuratovdamir@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Al-Xorezmiy atındaǵı Xalıqaralıq matematika olimpiadasınıń altın medalı","Gold medal, Al-Khwarizmi International Mathematical Olympiad","Al-Xorazmiy nomidagi Xalqaro matematika olimpiadasi oltin medali","Золотая медаль Международной математической олимпиады имени аль-Хорезми"],"l":[]},{"t":["Xalıqaralıq hám respublikalıq matematika olimpiadalarında 6 altın, 9 gúmis, 5 bronza medal","6 gold, 9 silver and 5 bronze medals at international and national maths olympiads","Xalqaro va respublika matematika olimpiadalarida 6 oltin, 9 kumush, 5 bronza medal","6 золотых, 9 серебряных и 5 бронзовых медалей на международных и республиканских олимпиадах по математике"],"l":[]},{"t":["Prezident, Berdaq hám T. Sarımsaqov stipendiyalarınıń iyesi","President’s, Berdakh and T. Sarimsakov scholarships","Prezident, Berdaq va T. Sarimsoqov stipendiyalari sohibi","Стипендиат Президента, стипендий имени Бердаха и Т. Саримсакова"],"l":[]},{"t":["Scopus Q2 jurnalında birge avtorlıqta maqala, jáne 12 maqala hám 3 oqıw-metodikalıq qollanba","Co-authored article in a Scopus Q2 journal, plus 12 articles and 3 teaching manuals","Scopus Q2 jurnalida hammualliflikda maqola, yana 12 ta maqola va 3 ta o‘quv-metodik qo‘llanma","Статья в соавторстве в журнале Scopus Q2, ещё 12 статей и 3 учебно-методических пособия"],"l":[]},{"t":["SAT, Milliy sertifikat A+ hám IELTS 5.5","SAT, National certificate A+ and IELTS 5.5","SAT, Milliy sertifikat A+ va IELTS 5.5","SAT, национальный сертификат A+ и IELTS 5.5"],"l":[]},{"t":["«Úmit ushqını» kókirek belgisi","“Umid uchquni” badge of honour","«Umid uchquni» ko‘krak nishoni","Нагрудный знак «Умид учкуни»"],"l":[]},{"t":["EEM ushın programmanıń mámleketlik dizimnen ótkeriliwi haqqında gúwalıq (DGU 33417, 2024, birge avtor)","State registration certificate for computer software (DGU 33417, 2024, co-author)","EHM uchun dasturning davlat ro‘yxatidan o‘tkazilganligi to‘g‘risida guvohnoma (DGU 33417, 2024, hammuallif)","Свидетельство о государственной регистрации программы для ЭВМ (DGU 33417, 2024, соавтор)"],"l":[]}],"photo":""}'),
  ('elmuratova-toti', 'teacher', 'Елмуратова Тоти', 12, '{"la":"Elmuratova Toti","cy":"Елмуратова Тоти","subj":"bio","cat":"second","edu":[[2005,"ksu","ba"]],"spec":"bio","train":2026,"since":null,"join":"","bd":"1984-02-19","email":"totielmuratova1@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[],"photo":""}'),
  ('erejepov-zuxratdin', 'teacher', 'Ережепов Зухратдин', 13, '{"la":"Erejepov Zuxratdin","cy":"Ережепов Зухратдин","subj":"pe","cat":"second","edu":[[2025,"nspi","ba"]],"spec":"pe","train":null,"since":2026,"join":"2026-09-15","bd":"1996-11-12","email":"","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Oqıwshıları «Basshı kubogı» jarısınıń respublikalıq basqıshında mini-futbol boyınsha 2-orın aldı","His students took 2nd place in mini-football at the national stage of the “Rahbar kubogi” competition","O‘quvchilari «Rahbar kubogi» musobaqasining respublika bosqichida mini-futbol bo‘yicha 2-o‘rinni egalladi","Его ученики заняли 2-е место по мини-футболу на республиканском этапе соревнований «Рахбар кубоги»"],"l":[]}],"photo":""}'),
  ('esbergenov-atabek', 'teacher', 'Есбергенов Атабек', 14, '{"la":"Esbergenov Atabek","cy":"Есбергенов Атабек","subj":"math","cat":"first","edu":[[2021,"nspi","ba"],[2023,"nspi","ma"]],"spec":"method_sci","train":null,"since":2021,"join":"2024-02-16","bd":"1999-06-19","email":"atabekesbergenov1718@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Xalıqaralıq SAT sertifikatı","International SAT certificate","Xalqaro SAT sertifikati","Международный сертификат SAT"],"l":[]},{"t":["Respublikalıq ilimiy-ámeliy konferenciyada maqalası jarıq kórgen (NMPI, 2023)","Article published at a national research conference (NSPI, 2023)","Respublika ilmiy-amaliy konferensiyasida maqolasi chop etilgan (NDPI, 2023)","Статья на республиканской научно-практической конференции (НГПИ, 2023)"],"l":[]}],"photo":""}'),
  ('jalgasova-orkenay', 'teacher', 'Жалғасова Оркенай', 15, '{"la":"Jalǵasova Orkenay","cy":"Жалғасова Оркенай","subj":"eng","cat":"first","edu":[[2023,"nspi","ba"]],"spec":"foreign_eng","train":2023,"since":2023,"join":"2026-09-02","bd":"2003-06-25","email":"jorkenay@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Attestaciyadan 82 ball toplap, birinshi kvalifikaciya kategoriyasına ótti (3-dekabr, 2026)","Passed attestation with 82 points and was awarded the first qualification category (3 December 2026)","Attestatsiyadan 82 ball to‘plab, birinchi malaka toifasiga o‘tdi (2026-yil 3-dekabr)","Прошла аттестацию с 82 баллами и получила первую квалификационную категорию (3 декабря 2026)"],"l":[]},{"t":["Slovakiya Milliy stipendiyası grantı menen Pavol Jozef Šafárik universitetinde 1 semestr almasıw baǵdarlaması (2023)","Slovak National Scholarship: one-semester exchange at Pavol Jozef Šafárik University (2023)","Slovakiya Milliy stipendiyasi granti bilan Pavol Jozef Šafárik universitetida 1 semestr almashinuv dasturi (2023)","Национальная стипендия Словакии: семестр по обмену в Университете Павла Йозефа Шафарика (2023)"],"l":[]},{"t":["Italiyadaǵı Bolonya universitetinde magistraturada oqıǵan (2024–2026)","Master’s studies at the University of Bologna, Italy (2024–2026)","Italiyadagi Boloniya universitetida magistraturada o‘qigan (2024–2026)","Магистратура Болонского университета, Италия (2024–2026)"],"l":[]},{"t":["IELTS 6.5 hám milliy C1 (inglis tili)","IELTS 6.5 and national C1 (English)","IELTS 6.5 va milliy C1 (ingliz tili)","IELTS 6.5 и национальный C1 (английский)"],"l":[]}],"photo":""}'),
  ('jangabaeva-nargiza', 'teacher', 'Жангабаева Наргиза', 16, '{"la":"Jangabaeva Nargiza","cy":"Жангабаева Наргиза","subj":"rob","cat":"second","edu":[[2021,"nspi","ba"],[2023,"nspi","ma"]],"spec":"edu_theory","train":2026,"since":2023,"join":"2023-09-04","bd":"1999-03-09","email":"njangabaeva84@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["IT center «Fundamentals of Robotics» kursınıń sertifikatı","“Fundamentals of Robotics” course certificate (IT Center)","IT center «Fundamentals of Robotics» kursi sertifikati","Сертификат курса «Fundamentals of Robotics» (IT Center)"],"l":[]},{"t":["«ART, robototexnika hám jasalma intellekt» boyınsha sertifikat","Certificate in “ART, robotics and artificial intelligence”","«ART, robototexnika va sun’iy intellekt» bo‘yicha sertifikat","Сертификат «ART, робототехника и искусственный интеллект»"],"l":[]}],"photo":""}'),
  ('jarilqasinov-aynazar', 'teacher', 'Жарилқасинов Айназар', 17, '{"la":"Jarilqasinov Aynazar","cy":"Жарилқасинов Айназар","subj":"hist","cat":"high","edu":[[2024,"ksu","ba"],[2026,"ksu","ma"]],"spec":"hist","train":null,"since":null,"join":"2025","bd":"2002-02-18","email":"jarilqasinovaynazar@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["Kegeyli rayonı 30-sanlı ulıwma orta bilim beriw mektebiniń tariyx muǵallimi (2024–2025)","History teacher, General Secondary School No. 30, Kegeyli district (2024–2025)","Kegeyli tumani 30-son umumiy o‘rta ta’lim maktabi tarix o‘qituvchisi (2024–2025)","Учитель истории общеобразовательной школы № 30 Кегейлийского района (2024–2025)"],"ach":[{"t":["Oqıwshısı Sultanbek Razatdinov (10-«B») «Tiykarǵı pán olimpiadası»nıń Qaraqalpaqstan basqıshında tariyx páninen 3-orın aldı — 96,6 ball (3-dekabr, 2026)","His student Sultanbek Razatdinov (Grade 10-B) won 3rd place in History at the Karakalpakstan stage of the Core Subject Olympiad with 96.6 points (3 December 2026)","O‘quvchisi Sultanbek Razatdinov (10-«B») «Asosiy fan olimpiadasi»ning Qoraqalpog‘iston bosqichida tarix fanidan 3-o‘rinni oldi — 96,6 ball (2026-yil 3-dekabr)","Его ученик Султанбек Разатдинов (10 «Б») занял 3-е место по истории на этапе Каракалпакстана «Олимпиады по основным предметам» — 96,6 балла (3 декабря 2026)"],"l":[["classes/10-b/razatdinov-sultanbek/",["Oqıwshı profili","Student profile","O‘quvchi profili","Профиль ученика"]],["news/2026-12-03-sultanbek-razatdinov-wins-3rd-place-at/",["Jańalıq","News","Yangilik","Новость"]]]},{"t":["Milliy sertifikat A+ (tariyx)","National certificate A+ (history)","Milliy sertifikat A+ (tarix)","Национальный сертификат A+ (история)"],"l":[]}],"photo":""}'),
  ('joldasbaev-bazarbay', 'teacher', 'Жолдасбаев Базарбай', 18, '{"la":"Joldasbaev Bazarbay","cy":"Жолдасбаев Базарбай","subj":"kaa","cat":"first","edu":[[2020,"ksu","ba"],[2022,"ksu","ma"]],"spec":"phil_kaa","train":2025,"since":null,"join":"","bd":"1997-11-16","email":"","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["«Oyanıw» jaslar ádebiy tańlawınıń respublikalıq basqıshında húrmetli 3-orın","Honourable 3rd place at the national stage of the “Uyg‘onish” youth literary contest","«Uyg‘onish» yoshlar adabiy tanlovining respublika bosqichida faxrli 3-o‘rin","Почётное 3-е место на республиканском этапе молодёжного литературного конкурса «Уйгониш»"],"l":[]},{"t":["Milliy sertifikat (ana tili hám ádebiyatı)","National certificate (native language and literature)","Milliy sertifikat (ona tili va adabiyoti)","Национальный сертификат (родной язык и литература)"],"l":[]}],"photo":""}'),
  ('zaripbaev-ajinyaz', 'teacher', 'Зарипбаев Ажиняз', 19, '{"la":"Zaripbaev Ajinyaz","cy":"Зарипбаев Ажиняз","subj":"inf","cat":"first","edu":[[2021,"nspi","ba"]],"spec":"inf_method","train":2026,"since":2022,"join":"2025-10-27","bd":"1998-06-12","email":"ajiniyaz0698@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Microsoft Certified Educator sertifikatı","Microsoft Certified Educator","Microsoft Certified Educator sertifikati","Сертификат Microsoft Certified Educator"],"l":[]}],"photo":""}'),
  ('ismaylova-gulmira', 'teacher', 'Исмайлова Гулмира', 20, '{"la":"Ismaylova Gulmira","cy":"Исмайлова Гулмира","subj":"uzb","cat":"high","edu":[[2013,"nspi","ba"]],"spec":"uzb_lit","train":2022,"since":null,"join":"","bd":"1991-07-27","email":"gulmiraismailova1112@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Xalıq bilimlendiriw aǵlashısı","Excellence in Public Education badge","Xalq ta’limi a’lochisi","Отличник народного образования"],"l":[]},{"t":["«Ilm-pán iftixarı» kókirek belgisi","“Ilm-fan iftixori” badge of honour","«Ilm-fan iftixori» ko‘krak nishoni","Нагрудный знак «Илм-фан ифтихори»"],"l":[]},{"t":["«Jıldıń eń jaqsı ózbek tili muǵallimi» tańlawınıń Qaraqalpaqstan basqıshında 2-orın","2nd place, Karakalpakstan stage of the “Best Uzbek Language Teacher of the Year” contest","«Yilning eng yaxshi o‘zbek tili o‘qituvchisi» tanlovining Qoraqalpog‘iston bosqichida 2-o‘rin","2-е место на этапе Каракалпакстана конкурса «Лучший учитель узбекского языка года»"],"l":[]},{"t":["«Nutqimizda so‘zlar jilosi» respublikalıq tańlawınıń I dárejeli diplomı (2020)","1st-degree diploma, national contest “Nutqimizda so‘zlar jilosi” (2020)","«Nutqimizda so‘zlar jilosi» respublika ko‘rik-tanlovining I darajali diplomi (2020)","Диплом I степени республиканского конкурса «Нуткимизда сўзлар жилоси» (2020)"],"l":[]},{"t":["Agentliktiń Húrmet jarlıǵı","Honorary Certificate of the Agency for Specialized Educational Institutions","Agentlik Faxriy yorlig‘i","Почётная грамота Агентства"],"l":[]},{"t":["Milliy sertifikat (ózbek tili hám ádebiyatı)","National certificate (Uzbek language and literature)","Milliy sertifikat (o‘zbek tili va adabiyoti)","Национальный сертификат (узбекский язык и литература)"],"l":[]}],"photo":""}'),
  ('keunimjaev-abduganiy', 'teacher', 'Кеунимжаев Абдуғаний', 21, '{"la":"Keunimjaev Abduǵaniy","cy":"Кеунимжаев Абдуғаний","subj":"phys","cat":"first","edu":[[2023,"nuu","ba"]],"spec":"phys","train":2026,"since":2023,"join":"2023-09-04","bd":"2000-12-26","email":"abduganiykeunimjayev@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Milliy sertifikat A+","National certificate A+","Milliy sertifikat A+","Национальный сертификат A+"],"l":[]},{"t":["TMU olimpiadasınıń sıylıq iyesi","Prize-winner of the TSU olympiad","TDU olimpiadasi sovrindori","Призёр олимпиады ТГУ"],"l":[]}],"photo":""}'),
  ('mamutova-zinexan', 'teacher', 'Мамутова Зинехан', 22, '{"la":"Mamutova Zinexan","cy":"Мамутова Зинехан","subj":"eng","cat":"high","edu":[[2014,"ksu","ba"]],"spec":"phil_eng","train":2023,"since":null,"join":"","bd":"1991-05-10","email":"zinaxanmamutova@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Britaniya Keńesiniń «School Champions» joybarınıń aǵzası","Member of the British Council “School Champions” project","Britaniya Kengashi «School Champions» loyihasi a’zosi","Участник проекта Британского совета «School Champions»"],"l":[]},{"t":["TESOL Core Certificate Program sertifikatı","TESOL Core Certificate Program","TESOL Core Certificate Program sertifikati","Сертификат TESOL Core Certificate Program"],"l":[]},{"t":["«English Speaking Nation: Silk Road» konferenciyasınıń bayanatshısı (2023)","Speaker at the “English Speaking Nation: Silk Road” conference (2023)","«English Speaking Nation: Silk Road» konferensiyasi ma’ruzachisi (2023)","Докладчик конференции «English Speaking Nation: Silk Road» (2023)"],"l":[]},{"t":["Is tájiriybesi Qaraqalpaqstan kóleminde keń tarqatılǵan","Teaching practice shared across Karakalpakstan as best practice","Ish tajribasi Qoraqalpog‘iston miqyosida ommalashtirilgan","Опыт работы распространён в масштабах Каракалпакстана"],"l":[]}],"photo":""}'),
  ('nazbergenova-ziyada', 'teacher', 'Назбергенова Зияда', 23, '{"la":"Nazbergenova Ziyada","cy":"Назбергенова Зияда","subj":"eng","cat":"first","edu":[[2010,"nspi","ba"]],"spec":"eng_lit","train":2022,"since":2011,"join":"2022-09-05","bd":"1987-07-15","email":"ziyada.nazbergenova.87@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Britaniya Keńesiniń «Mektep chempionları» joybarı (6-basqısh) seminarınıń qatnasıwshısı, Tashkent (2026)","Participant of the British Council “School Champions” project workshop (stage 6), Tashkent (2026)","Britaniya Kengashining «Maktab chempionlari» loyihasi (6-bosqich) seminari ishtirokchisi, Toshkent (2026)","Участница семинара проекта Британского Совета «Школьные чемпионы» (6-й этап), Ташкент (2026)"],"l":[]},{"t":["Qaraqalpaqstan Respublikası Xalıq bilimlendiriw aǵlashısı","Excellence in Public Education badge of the Republic of Karakalpakstan","QR Xalq ta’limi a’lochisi","Отличник народного образования Республики Каракалпакстан"],"l":[]},{"t":["2022-jılı American Councils ESN joybarında inglis tili muǵallimleriniń treneri","Trainer of English teachers in the American Councils ESN project (2022)","2022-yil American Councils ESN loyihasida ingliz tili o‘qituvchilari treneri","Тренер учителей английского языка в проекте American Councils ESN (2022)"],"l":[]},{"t":["TQUK Level 5 TEFL sertifikatı","TQUK Level 5 TEFL certificate","TQUK Level 5 TEFL sertifikati","Сертификат TQUK Level 5 TEFL"],"l":[]},{"t":["TESOL xalıqaralıq konferenciyasınıń qatnasıwshısı","Participant of the international TESOL conference","TESOL xalqaro konferensiyasi ishtirokchisi","Участник международной конференции TESOL"],"l":[]}],"photo":""}'),
  ('orazalieva-risgul', 'teacher', 'Оразалиева Рисгул', 24, '{"la":"Orazalieva Risgul","cy":"Оразалиева Рисгул","subj":"math","cat":"high","edu":[[2016,"ksu","ba"]],"spec":"appl_math","train":null,"since":2016,"join":"2022-09-05","bd":"1993-09-25","email":"orazalievarisgul30@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Oqıwshısı AKHU STEM olimpiadasınıń finalına shıqtı (MAAB akademiyasınıń 25 mln sumlıq vaucheri)","Her student reached the final of the AKHU STEM Olympiad (25 million so‘m MAAB academy voucher)","O‘quvchisi AKHU STEM olimpiadasining finalida qatnashdi (MAAB akademiyasining 25 mln so‘mlik vaucheri)","Её ученик вышел в финал олимпиады AKHU STEM (ваучер академии MAAB на 25 млн сумов)"],"l":[]},{"t":["Oqıwshısı pán olimpiadasınıń rayon basqıshında 3-orın aldı","Her student took 3rd place at the district stage of the subject olympiad","O‘quvchisi fan olimpiadasining tuman bosqichida 3-o‘rinni egalladi","Её ученик занял 3-е место на районном этапе предметной олимпиады"],"l":[]},{"t":["Xalıqaralıq GRE hám milliy B1 (inglis tili) sertifikatları","International GRE and national B1 (English) certificates","Xalqaro GRE va milliy B1 (ingliz tili) sertifikatlari","Международный GRE и национальный B1 (английский)"],"l":[]}],"photo":""}'),
  ('oserbaeva-zulfiya', 'teacher', 'Осербаева Зулфия', 25, '{"la":"Oserbaeva Zulfiya","cy":"Осербаева Зулфия","subj":"eng","cat":"first","edu":[[2019,"ksu","ba"]],"spec":"foreign_eng","train":null,"since":2019,"join":"2022-09-05","bd":"1996-03-30","email":"zulyazulya218@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Xalıqaralıq Highfield Level 5 TEFL hám milliy C1 sertifikatları","International Highfield Level 5 TEFL and national C1 certificates","Xalqaro Highfield Level 5 TEFL va milliy C1 sertifikatlari","Международный Highfield Level 5 TEFL и национальный C1"],"l":[]},{"t":["Ilǵar is tájiriybesi rayon kóleminde tarqatılǵan (2026)","Best practice shared at district level (2026)","Ilg‘or ish tajribasi tuman miqyosida ommalashtirilgan (2026)","Передовой опыт распространён на районном уровне (2026)"],"l":[]}],"photo":""}'),
  ('pirimbetov-alpisbay', 'teacher', 'Пиримбетов Алписбай', 26, '{"la":"Pirimbetov Alpisbay","cy":"Пиримбетов Алписбай","subj":"math","cat":"high","edu":[[1999,"ksu","ba"]],"spec":"math","train":2025,"since":1999,"join":"","bd":"1977-02-23","email":"pirimbetov_77@mail.ru","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Qánigelestirilgen mektepler ushın matematika sabaqlıqlarınıń qaraqalpaq tiline awdarmasınıń redaktorı","Editor of the Karakalpak translation of maths textbooks for specialized schools","Ixtisoslashtirilgan maktablar uchun matematika darsliklarining qoraqalpoq tiliga tarjima muharriri","Редактор перевода учебников математики для специализированных школ на каракалпакский язык"],"l":[]},{"t":["SAT 1140","SAT 1140","SAT 1140","SAT 1140"],"l":[]}],"photo":""}'),
  ('salieva-elmira', 'teacher', 'Салиева Элмира', 27, '{"la":"Salieva Elmira","cy":"Салиева Элмира","subj":"kaa","cat":"high","edu":[[2019,"nspi","ba"]],"spec":"kaa_lit","train":null,"since":null,"join":"","bd":"1996-05-03","email":"elmiratalwas@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["«Óz kásibiniń pidayısı» kókirek belgisi","“Devoted to the Profession” badge of honour","«O‘z kasbining fidoyisi» ko‘krak nishoni","Нагрудный знак «Преданный своей профессии»"],"l":[]},{"t":["Milliy sertifikat A (qaraqalpaq tili hám ádebiyatı)","National certificate A (Karakalpak language and literature)","Milliy sertifikat A (qoraqalpoq tili va adabiyoti)","Национальный сертификат A (каракалпакский язык и литература)"],"l":[]}],"photo":""}'),
  ('saparov-mansur', 'teacher', 'Сапаров Мансур', 28, '{"la":"Saparov Mansur","cy":"Сапаров Мансур","subj":"math","cat":"first","edu":[[2019,"nspi","ba"],[2023,"nspi","ma"]],"spec":"math","train":null,"since":2023,"join":"2023","bd":"1995-11-01","email":"mansur.saparov1195@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Xalıqaralıq SAT sertifikatı","International SAT certificate","Xalqaro SAT sertifikati","Международный сертификат SAT"],"l":[]},{"t":["Milliy sertifikat A","National certificate A","Milliy sertifikat A","Национальный сертификат A"],"l":[]},{"t":["Ilimiy maqala avtorı","Author of a research article","Ilmiy maqola muallifi","Автор научной статьи"],"l":[]}],"photo":""}'),
  ('sarsenbaev-daniyar', 'teacher', 'Сарсенбаев Данияр', 29, '{"la":"Sarsenbaev Daniyar","cy":"Сарсенбаев Данияр","subj":"phys","cat":"high","edu":[[2016,"ksu","ba"]],"spec":"phys","train":2020,"since":null,"join":"","bd":"1994-02-13","email":"daniyarsarsenbaev214@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Milliy sertifikat","National certificate","Milliy sertifikat","Национальный сертификат"],"l":[]}],"photo":""}'),
  ('seytnazarov-temirbek', 'teacher', 'Сейтназаров Темирбек', 30, '{"la":"Seytnazarov Temirbek","cy":"Сейтназаров Темирбек","subj":"cqt","cat":"spec","edu":[[2006,"ksu","ba"]],"spec":"hist","train":2026,"since":null,"join":"","bd":"1980-09-25","email":"","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["«Jaslardı watansúyiwshilik ruwxında tárbiyalaǵanı ushın» medalı","Medal “For Raising Youth in the Spirit of Patriotism”","«Yoshlarni vatanparvarlik ruhida tarbiyalash uchun» medali","Медаль «За воспитание молодёжи в духе патриотизма»"],"l":[]},{"t":["«Pidayı watansúyer» kókirek belgisi","“Devoted Patriot” badge of honour","«Fidoyi vatanparvar» ko‘krak nishoni","Нагрудный знак «Фидойи ватанпарвар»"],"l":[]},{"t":["Milliy gvardiyanıń alǵıs xatı","Letter of gratitude from the National Guard","Milliy gvardiya tashakkurnomasi","Благодарственное письмо Национальной гвардии"],"l":[]}],"photo":""}'),
  ('tajimuratova-ziyada', 'teacher', 'Тажимуратова Зияда', 31, '{"la":"Tajimuratova Ziyada","cy":"Тажимуратова Зияда","subj":"chem","cat":"first","edu":[[1997,"ksu","ba"]],"spec":"chem","train":2025,"since":1997,"join":"2023-09-04","bd":"1974-11-17","email":"tajimuratovaziyada306@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Milliy sertifikat B","National certificate B","Milliy sertifikat B","Национальный сертификат B"],"l":[]}],"photo":""}'),
  ('temirxanova-aynura', 'teacher', 'Темирханова Айнура', 32, '{"la":"Temirxanova Aynura","cy":"Темирханова Айнура","subj":"eng","cat":"second","edu":[[2025,"ksu","ba"]],"spec":"guide_eng","train":null,"since":2025,"join":"2025","bd":"2003-08-10","email":"temirxanovaynur@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Webster universitetiniń magistraturasın pitkergen (MA TESOL, 2026)","Master’s degree from Webster University (MA TESOL, 2026)","Vebster universiteti magistraturasini tamomlagan (MA TESOL, 2026)","Магистратура Университета Вебстера (MA TESOL, 2026)"],"l":[]},{"t":["IELTS 6.5 hám milliy C1","IELTS 6.5 and national C1","IELTS 6.5 va milliy C1","IELTS 6.5 и национальный C1"],"l":[]}],"photo":""}'),
  ('tulepov-sultan', 'teacher', 'Тулепов Султан', 33, '{"la":"Tulepov Sultan","cy":"Тулепов Султан","subj":"hist","cat":"high","edu":[[2016,"ksu","ba"],[2023,"nspi","ma"]],"spec":"hist","train":null,"since":2016,"join":"2022-10","bd":"1993-02-06","email":"sultantulepov9556@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Milliy sertifikat A+ (tariyx)","National certificate A+ (history)","Milliy sertifikat A+ (tarix)","Национальный сертификат A+ (история)"],"l":[]},{"t":["Milliy sertifikat B1 (túrk tili)","National certificate B1 (Turkish)","Milliy sertifikat B1 (turk tili)","Национальный сертификат B1 (турецкий язык)"],"l":[]},{"t":["Ilimiy maqalalar avtorı","Author of research articles","Ilmiy maqolalar muallifi","Автор научных статей"],"l":[]}],"photo":""}'),
  ('uzaqbaeva-aysanem', 'teacher', 'Узақбаева Айсанем', 34, '{"la":"Uzaqbaeva Aysanem","cy":"Узақбаева Айсанем","subj":"rus","cat":"high","edu":[[2023,"uzswlu","ba"]],"spec":"phil_rus","train":null,"since":null,"join":"","bd":"2001-11-13","email":"aysanuzakbaeva@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Milliy C1 hám IELTS sertifikatları","National C1 and IELTS certificates","Milliy C1 va IELTS sertifikatlari","Национальный C1 и сертификат IELTS"],"l":[]},{"t":["TRKI III xalıqaralıq rus tili sertifikatı","TRKI III international Russian language certificate","TRKI III xalqaro rus tili sertifikati","Международный сертификат ТРКИ III"],"l":[]},{"t":["Xalıqaralıq jaslar festivali-2026 qatnasıwshısı (Ekaterinburg)","Participant of the International Youth Festival 2026 (Yekaterinburg)","Xalqaro yoshlar festivali-2026 ishtirokchisi (Yekaterinburg)","Участник Международного молодёжного фестиваля 2026 (Екатеринбург)"],"l":[]}],"photo":""}'),
  ('umirbekova-fatima', 'teacher', 'Умирбекова Фатима', 35, '{"la":"Umirbekova Fatima","cy":"Умирбекова Фатима","subj":"bio","cat":"first","edu":[[2022,"nspi","ba"]],"spec":"bio_method","train":null,"since":2022,"join":"2022-10-24","bd":"2000-02-17","email":"umirbekovafatima4@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[],"photo":""}'),
  ('uteniyazova-abadan', 'teacher', 'Утениязова Абадан', 36, '{"la":"Uteniyazova Abadan","cy":"Утениязова Абадан","subj":"chem","cat":"first","edu":[[2016,"ksu","ba"]],"spec":"chem","train":2025,"since":2017,"join":"2022-09-15","bd":"1992-11-18","email":"abadanuteniazova40@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Milliy sertifikat B+","National certificate B+","Milliy sertifikat B+","Национальный сертификат B+"],"l":[]}],"photo":""}'),
  ('uteshova-gulbaxar', 'teacher', 'Утешова Гулбахар', 37, '{"la":"Uteshova Gulbaxar","cy":"Утешова Гулбахар","subj":"tarb","cat":"spec","edu":[[2025,"ksu","ba"]],"spec":"nat_idea","train":null,"since":2026,"join":"2025","bd":"2003-09-13","email":"gulbaharuteshova@gmail.com","pos":["","","",""],"prev":["Kadrlar bólimi menejeri (2025)","HR manager (2025)","Kadrlar bo‘limi menejeri (2025)","Менеджер по кадрам (2025)"],"prevwork":["","","",""],"ach":[{"t":["Coursera platformasındaǵı ámeliy kurs sertifikatı","Coursera course certificate","Coursera platformasidagi amaliy kurs sertifikati","Сертификат практического курса Coursera"],"l":[]}],"photo":""}'),
  ('xudaybergenova-qumar', 'teacher', 'Худайбергенова Қумар', 38, '{"la":"Xudaybergenova Qumar","cy":"Худайбергенова Қумар","subj":"math","cat":"high","edu":[[2019,"nspi","ba"]],"spec":"math_method","train":null,"since":2019,"join":"2022","bd":"1996-10-06","email":"qudaybergenovaqumar@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Milliy sertifikat B+","National certificate B+","Milliy sertifikat B+","Национальный сертификат B+"],"l":[]},{"t":["Xalıqaralıq SAT sertifikatı","International SAT certificate","Xalqaro SAT sertifikati","Международный сертификат SAT"],"l":[]}],"photo":""}'),
  ('shukirillaev-naurizbay', 'teacher', 'Шукириллаев Науризбай', 39, '{"la":"Shukirillaev Naurizbay","cy":"Шукириллаев Науризбай","subj":"inf","cat":"first","edu":[[2021,"nspi","ba"],[2023,"nspi","ma"]],"spec":"it_edu","train":2025,"since":2021,"join":"2023-09-16","bd":"1998-03-15","email":"shukirillaevnawrizbay@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["IC3 Digital Literacy Master sertifikatı","IC3 Digital Literacy Master certificate","IC3 Digital Literacy Master sertifikati","Сертификат IC3 Digital Literacy Master"],"l":[]}],"photo":""}'),
  ('qarlibaeva-gulshaxra', 'teacher', 'Қарлибаева Гулшахра', 40, '{"la":"Qarlibaeva Gulshaxra","cy":"Қарлибаева Гулшахра","subj":"kaa","cat":"high","edu":[[2015,"ksu","ba"]],"spec":"phil_kaa","train":2022,"since":2015,"join":"2022-09-05","bd":"1992-01-12","email":"gulshexraqarlibaeva6192@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Mektepte «Qaraqalpaq tiline mámleketlik til biyligi berilgen kún» bayramın shólkemlestirdi (1-dekabr, 2026)","Organised the school’s celebration of Karakalpak State Language Day (1 December 2026)","Maktabda «Qoraqalpoq tiliga davlat tili maqomi berilgan kun» bayramini tashkil etdi (2026-yil 1-dekabr)","Организовала в школе праздник «День предоставления каракалпакскому языку статуса государственного» (1 декабря 2026)"],"l":[["news/2026-12-01-language-is-a-river-the-heart/",["Jańalıq · súwretler hám video","News · photos and video","Yangilik · suratlar va video","Новость · фото и видео"]]]},{"t":["Ózbekstan Xalıq bilimlendiriw aǵlashısı","Excellence in Public Education badge of Uzbekistan","O‘zbekiston Xalq ta’limi a’lochisi","Отличник народного образования Узбекистана"],"l":[]},{"t":["Milliy sertifikat B+ (qaraqalpaq tili hám ádebiyatı)","National certificate B+ (Karakalpak language and literature)","Milliy sertifikat B+ (qoraqalpoq tili va adabiyoti)","Национальный сертификат B+ (каракалпакский язык и литература)"],"l":[]}],"photo":""}'),
  ('qudaybergenov-maxmut', 'teacher', 'Қудайбергенов Махмут', 41, '{"la":"Qudaybergenov Maxmut","cy":"Қудайбергенов Махмут","subj":"geo","cat":"first","edu":[[2022,"ksu","ba"]],"spec":"geo","train":2025,"since":2022,"join":"2022","bd":"1999-02-28","email":"maxmudqudaybergenov3@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Milliy sertifikat B+","National certificate B+","Milliy sertifikat B+","Национальный сертификат B+"],"l":[]}],"photo":""}'),
  ('qurbanbaeva-malika', 'teacher', 'Қурбанбаева Малика', 42, '{"la":"Qurbanbaeva Malika","cy":"Қурбанбаева Малика","subj":"phys","cat":"first","edu":[[2020,"ksu","ba"],[2022,"ksu","ma"]],"spec":"phys","train":null,"since":2020,"join":"2022-09-15","bd":"1998-08-30","email":"malikaqurbanbaeva.98@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Milliy sertifikat B+","National certificate B+","Milliy sertifikat B+","Национальный сертификат B+"],"l":[]},{"t":["Milliy sertifikat B1 (inglis tili)","National certificate B1 (English)","Milliy sertifikat B1 (ingliz tili)","Национальный сертификат B1 (английский язык)"],"l":[]}],"photo":""}'),
  ('qutlimuratov-sarmanbek', 'teacher', 'Қутлимуратов Сарманбек', 43, '{"la":"Qutlimuratov Sarmanbek","cy":"Қутлимуратов Сарманбек","subj":"uzb","cat":"high","edu":[[2021,"ksu","ba"],[2023,"ksu","ma"]],"spec":"ling_uzb","train":2023,"since":2020,"join":"2024-08-25","bd":"1997-08-08","email":"sarmanbekqutlimuratov0897@gmail.com","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Milliy sertifikat B+ (ózbek tili hám ádebiyatı)","National certificate B+ (Uzbek language and literature)","Milliy sertifikat B+ (o‘zbek tili va adabiyoti)","Национальный сертификат B+ (узбекский язык и литература)"],"l":[]},{"t":["Bir neshe xalıqaralıq ilimiy-ámeliy konferenciyalardıń qatnasıwshısı","Participant of several international research conferences","Bir nechta xalqaro ilmiy-amaliy anjumanlar ishtirokchisi","Участник нескольких международных научно-практических конференций"],"l":[]}],"photo":""}'),
  ('begdullaev-dastanbek', 'teacher', 'Бегдуллаев Дастанбек', 44, '{"la":"Begdullaev Dastanbek","cy":"Бегдуллаев Дастанбек","subj":"rus","cat":"high","edu":[],"spec":"","train":null,"since":null,"join":"","bd":"","email":"","pos":["","","",""],"prev":["","","",""],"prevwork":["","","",""],"ach":[{"t":["Attestaciyadan 86 ball toplap, joqarı kategoriyaǵa ótti (15-dekabr, 2026)","Passed the attestation with 86 points and received the highest category (15 December 2026)","Attestatsiyadan 86 ball to‘plab, oliy toifaga o‘tdi (15-dekabr, 2026)","Прошёл аттестацию с 86 баллами и получил высшую категорию (15 декабря 2026)"],"l":[]}],"photo":""}'),
  ('feruza-nizamatdinova', 'staff', 'Feruza Nizamatdinova', 1, '{"la":"Feruza Nizamatdinova Usnatdinovna","cy":"Феруза Низаматдинова Уснатдиновна","role":"director","email":"feruzanzamatdinova@gmail.com","phone":"","tg":"","info":[],"t":"","photo":""}'),
  ('nurnazar-uteniyazov', 'staff', 'Nurnazar Uteniyazov', 2, '{"la":"Nurnazar Uteniyazov","cy":"Нурназар Утениязов","role":"dep_edu","email":"uteniyazovnurnazar68@gmail.com","phone":"+998995833377","tg":"","info":[],"t":"","photo":""}'),
  ('alimbek-jumamuratov', 'staff', 'Alimbek Jumamuratov', 3, '{"la":"Alimbek Jumamuratov","cy":"Алимбек Жумамуратов","role":"adviser","email":"jumamurat.alim@gmail.com","phone":"","tg":"mr_successor","info":[["Nókis mámleketlik pedagogikalıq institutı, 2022","Nukus State Pedagogical Institute, 2022","Nukus davlat pedagogika instituti, 2022","Нукусский государственный педагогический институт, 2022"],["Mektepte 2023-jıldan beri","At the school since 2023","Maktabda 2023-yildan beri","В школе с 2023 года"],["Joqarı kvalifikaciya kategoriyası (Oliy toifa), inglis tili muǵallimi — attestaciya 2025, 2030-jılǵa shekem","Highest qualification category (Oliy toifa), English teacher — attestation 2025, valid until 2030","Oliy toifa, ingliz tili o‘qituvchisi — attestatsiya 2025, 2030-yilgacha amal qiladi","Высшая квалификационная категория (Oliy toifa), учитель английского языка — аттестация 2025, действует до 2030"],["IELTS Academic 7.0 (C1), 2025 — Listening 9.0","IELTS Academic 7.0 (C1), 2025 — Listening 9.0","IELTS Academic 7.0 (C1), 2025 — Listening 9.0","IELTS Academic 7.0 (C1), 2025 — Listening 9.0"],["Qánigelestirilgen bilim beriw mákemeleri agentligi: mektep másláhátshileri ushın oqıw kursı (26–30 may 2025)","Agency for Specialized Educational Institutions: training for school counselors (26–30 May 2025)","Ixtisoslashtirilgan ta’lim muassasalari agentligi: maktab maslahatchilari uchun o‘quv kursi (2025-yil 26–30-may)","Агентство специализированных образовательных учреждений: курс для школьных консультантов (26–30 мая 2025)"],["British Council: Ullı Britaniya boyınsha sertifikatlanǵan másláhátshi (2026–2028)","British Council certified UK counsellor (2026–2028)","British Council: Buyuk Britaniya bo‘yicha sertifikatlangan maslahatchi (2026–2028)","Сертифицированный консультант British Council по Великобритании (2026–2028)"],["THE Accredited Counsellor 2025–26 (Times Higher Education)","THE Accredited Counsellor 2025–26 (Times Higher Education)","THE Accredited Counsellor 2025–26 (Times Higher Education)","THE Accredited Counsellor 2025–26 (Times Higher Education)"],["Udacity: Front-End Development Track (One Million Uzbek Coders), 2023","Udacity: Front-End Development Track (One Million Uzbek Coders), 2023","Udacity: Front-End Development Track (One Million Uzbek Coders), 2023","Udacity: Front-End Development Track (One Million Uzbek Coders), 2023"],["kegeyliqm.uz saytınıń administratorı (domen 2024-jıl dekabrde dizimge alınǵan)","Administrator of kegeyliqm.uz (domain registered December 2024)","kegeyliqm.uz sayti administratori (domen 2024-yil dekabrda ro‘yxatdan o‘tgan)","Администратор сайта kegeyliqm.uz (домен зарегистрирован в декабре 2024)"]],"t":"","photo":""}'),
  ('islam-pirniyazov', 'staff', 'Islam Pirniyazov', 4, '{"la":"Islam Pirniyazov","cy":"Ислам Пирниязов","role":"dep_spirit","email":"islampirniyazov7650@gmail.com","phone":"+998990187650","tg":"","info":[],"t":"","photo":""}'),
  ('baxtiyar-perdebaev', 'staff', 'Baxtiyar Perdebaev', 5, '{"la":"Baxtiyar Perdebaev","cy":"Бахтияр Пердебаев","role":"psych","email":"baxtiyarperdebaev330@gmail.com","phone":"+998886583234","tg":"dizzy011","info":[],"t":"","photo":""}'),
  ('azat-utepbergenov', 'staff', 'Azat Utepbergenov', 6, '{"la":"Azat Utepbergenov","cy":"Азат Утепбергенов","role":"dep_econ","email":"","phone":"+998933699682","tg":"","info":[],"t":"","photo":""}'),
  ('feruza-seytnazarova', 'staff', 'Feruza Seytnazarova', 7, '{"la":"Feruza Seytnazarova","cy":"Феруза Сейтназарова","role":"librarian","email":"feruzaseytnazarova8@gmail.com","phone":"+998944532628","tg":"","info":[],"t":"","photo":""}'),
  ('qabil-orazbaev', 'staff', 'Qabil Orazbaev', 8, '{"la":"Qabil Orazbaev","cy":"Кабыл Оразбаев","role":"accountant","email":"qabil_19_95@bk.ru","phone":"+998944549095","tg":"","info":[],"t":"","photo":""}'),
  ('gulziba-temirxanova', 'staff', 'Gulziba Temirxanova', 9, '{"la":"Gulziba Temirxanova","cy":"Гулзиба Темирханова","role":"hr","email":"","phone":"+998945970118","tg":"","info":[],"t":"","photo":""}'),
  ('temirbek-seytnazarov', 'staff', 'Temirbek Seytnazarov', 10, '{"la":"Temirbek Seytnazarov","cy":"Темирбек Сейтназаров","role":"cqt_head","email":"","phone":"","tg":"","info":[],"t":"seytnazarov-temirbek","photo":""}')
on conflict do nothing;
insert into public.stf_log (slug, act, data) select p.slug, 'start', p.data from public.stf_people p where not exists (select 1 from public.stf_log l where l.slug = p.slug);

-- ---------- checks: known fields only ----------
create or replace function public.stf_bad(c text) returns void
language plpgsql immutable set search_path = '' as $$ begin raise exception 'st:%', c using errcode = 'P0001'; end $$;

-- one line of text: straight quotes become curly ones, no HTML
create or replace function public.stf_line(s text, p_max int, c text) returns text
language plpgsql immutable set search_path = '' as $$
begin
  s := btrim(regexp_replace(translate(coalesce(s, ''), '''`´"', '’‘’”'), '\s+', ' ', 'g'));
  if char_length(s) > p_max or s ~ '[<>{}\\]' then perform public.stf_bad(c); end if;
  return s;
end $$;
-- [kaa, en, uz, ru]; Karakalpak is needed as soon as another language is filled
create or replace function public.stf_four(v jsonb, p_max int, p_need boolean, c text) returns jsonb
language plpgsql immutable set search_path = '' as $$
declare o jsonb := '[]'::jsonb; i int; n int := 0; s text;
begin
  if jsonb_typeof(v) is distinct from 'array' then v := '[]'::jsonb; end if;
  for i in 0..3 loop s := public.stf_line(v ->> i, p_max, c); if s <> '' then n := n + 1; end if; o := o || jsonb_build_array(s); end loop;
  if o ->> 0 = '' and (p_need or n > 0) then perform public.stf_bad(c); end if;
  return o;
end $$;
-- a key of a list of the code, or a name typed in 4 languages
create or replace function public.stf_pick(v jsonb, p_keys text[], p_need boolean, c text) returns jsonb
language plpgsql immutable set search_path = '' as $$
begin
  if jsonb_typeof(v) = 'array' then return public.stf_four(v, 160, true, c); end if;
  if coalesce(v #>> '{}', '') = '' and not p_need then return '""'::jsonb; end if;
  if v #>> '{}' = any (p_keys) then return v; end if;
  perform public.stf_bad(c); return null;
end $$;
create or replace function public.stf_year(s text, c text) returns jsonb
language plpgsql stable set search_path = '' as $$
begin
  if coalesce(btrim(s), '') = '' then return 'null'::jsonb; end if;
  if s !~ '^\d{4}$' or s::int not between 1950 and extract(year from current_date)::int + 1 then perform public.stf_bad(c); end if;
  return to_jsonb(s::int);
end $$;

create or replace function public.stf_clean(p_kind text, f jsonb) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare o jsonb := '{}'::jsonb; a jsonb := '[]'::jsonb; x jsonb; y jsonb; l jsonb; s text; k text;
  base constant text := '^https://pub-9aa19e01d0fe440eb38a5a0065748028\.r2\.dev/[A-Za-z0-9_./-]{5,250}$';
begin
  -- names: two to four words, once in Latin and once in Cyrillic letters
  s := public.stf_line(f ->> 'la', 70, 'la');
  if s !~ '^[A-Za-zÁáǴǵÍíŃńÓóÚúıİ’‘ -]+$' or s !~ '^[^ ]{2,}( [^ ]{2,}){1,3}$' then perform public.stf_bad('la'); end if;
  o := o || jsonb_build_object('la', s);
  s := public.stf_line(f ->> 'cy', 70, 'cy');
  if s !~ '^[Ѐ-ӿ’ -]+$' or s !~ '^[^ ]{2,}( [^ ]{2,}){1,3}$' then perform public.stf_bad('cy'); end if;
  o := o || jsonb_build_object('cy', s);
  s := lower(btrim(coalesce(f ->> 'email', '')));
  if s <> '' and (length(s) > 100 or s !~ '^[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,20}$') then perform public.stf_bad('email'); end if;
  o := o || jsonb_build_object('email', s);
  -- photo: '' = the one the website has, 'none' = no photo, or two pictures kept in R2 (files purpose 'site'): p portrait 3:4, s face
  if jsonb_typeof(f -> 'photo') = 'object' then
    if coalesce(f -> 'photo' ->> 'p', '') !~ base or coalesce(f -> 'photo' ->> 's', '') !~ base then perform public.stf_bad('photo'); end if;
    o := o || jsonb_build_object('photo', jsonb_build_object('p', f -> 'photo' ->> 'p', 's', f -> 'photo' ->> 's'));
  else o := o || jsonb_build_object('photo', case when f ->> 'photo' = 'none' then 'none' else '' end); end if;

  if p_kind = 'staff' then
    o := o || jsonb_build_object('role', public.stf_pick(f -> 'role', array['director', 'dep_edu', 'dep_econ', 'adviser', 'psych', 'cqt_head', 'librarian', 'accountant', 'hr', 'dep_spirit'], true, 'role'));
    s := regexp_replace(coalesce(f ->> 'phone', ''), '[^0-9]', '', 'g');
    if length(s) = 9 then s := '998' || s; end if;
    if s <> '' and s !~ '^998\d{9}$' then perform public.stf_bad('phone'); end if;
    o := o || jsonb_build_object('phone', case when s = '' then '' else '+' || s end);
    s := regexp_replace(regexp_replace(btrim(coalesce(f ->> 'tg', '')), '^(https?://)?(t\.me/|telegram\.me/)?@?', ''), '/+$', '');
    if s <> '' and s !~ '^[A-Za-z][A-Za-z0-9_]{3,31}$' then perform public.stf_bad('tg'); end if;
    o := o || jsonb_build_object('tg', s);
    if jsonb_typeof(f -> 'info') = 'array' then
      if jsonb_array_length(f -> 'info') > 20 then perform public.stf_bad('info'); end if;
      for x in select value from jsonb_array_elements(f -> 'info') loop a := a || jsonb_build_array(public.stf_four(x, 300, true, 'info')); end loop;
    end if;
    s := coalesce(f ->> 't', '');   -- the same person in the list of teachers
    if s <> '' and not exists (select 1 from public.stf_people where slug = s and kind = 'teacher' and status = 'here') then perform public.stf_bad('t'); end if;
    return o || jsonb_build_object('info', a, 't', s);
  end if;

  o := o || jsonb_build_object('subj', public.stf_pick(f -> 'subj', array['math', 'eng', 'phys', 'chem', 'bio', 'inf', 'rob', 'kaa', 'uzb', 'rus', 'hist', 'geo', 'art', 'pe', 'cqt', 'tarb'], true, 'subj'));
  if coalesce(f ->> 'cat', '') not in ('', 'high', 'first', 'second', 'spec') then perform public.stf_bad('cat'); end if;
  o := o || jsonb_build_object('cat', coalesce(f ->> 'cat', ''));
  if jsonb_typeof(f -> 'edu') = 'array' then
    if jsonb_array_length(f -> 'edu') > 6 then perform public.stf_bad('edu'); end if;
    for x in select value from jsonb_array_elements(f -> 'edu') loop
      y := public.stf_year(x ->> 0, 'edu');
      if y = 'null'::jsonb or coalesce(x ->> 2, '') not in ('ba', 'ma') then perform public.stf_bad('edu'); end if;
      a := a || jsonb_build_array(jsonb_build_array(y, public.stf_pick(x -> 1, array['ksu', 'nspi', 'nuu', 'uzswlu'], true, 'edu'), x ->> 2));
    end loop;
  end if;
  o := o || jsonb_build_object('edu', a, 'spec', public.stf_pick(f -> 'spec', array['math', 'eng_lit', 'foreign_eng', 'art_eng', 'phys', 'bioorg', 'phil_kaa', 'math_inf', 'method_sci', 'bio', 'pe', 'edu_theory', 'hist', 'inf_method', 'uzb_lit', 'phil_eng', 'appl_math', 'kaa_lit', 'chem', 'guide_eng', 'phil_rus', 'bio_method', 'nat_idea', 'math_method', 'it_edu', 'geo', 'ling_uzb'], false, 'spec'),
    'train', public.stf_year(f ->> 'train', 'train'), 'since', public.stf_year(f ->> 'since', 'since'));
  -- at the school since: 2023, 2023-09 or 2023-09-04
  s := btrim(coalesce(f ->> 'join', ''));
  if s <> '' then
    if s !~ '^20\d\d(-\d\d(-\d\d)?)?$' then perform public.stf_bad('join'); end if;
    begin if (s || substr('0000-01-01', length(s) + 1))::date not between date '2020-01-01' and current_date + 62 then perform public.stf_bad('join'); end if;
    exception when datetime_field_overflow or invalid_datetime_format then perform public.stf_bad('join'); end;
  end if;
  o := o || jsonb_build_object('join', s);
  -- birthday: 05-24, or 1990-05-24 when the age may be shown
  s := btrim(coalesce(f ->> 'bd', ''));
  if s <> '' then
    if s !~ '^((19|20)\d\d-)?\d\d-\d\d$' then perform public.stf_bad('bd'); end if;
    begin if (case when length(s) = 5 then '1996-' || s else s end)::date > current_date - 5800 then perform public.stf_bad('bd'); end if;
    exception when datetime_field_overflow or invalid_datetime_format then perform public.stf_bad('bd'); end;
  end if;
  o := o || jsonb_build_object('bd', s);
  foreach k in array array['pos', 'prev', 'prevwork'] loop o := o || jsonb_build_object(k, public.stf_four(f -> k, 200, false, k)); end loop;
  a := '[]'::jsonb;
  if jsonb_typeof(f -> 'ach') = 'array' then
    if jsonb_array_length(f -> 'ach') > 30 then perform public.stf_bad('ach'); end if;
    for x in select value from jsonb_array_elements(f -> 'ach') loop
      l := '[]'::jsonb;
      if jsonb_typeof(x -> 'l') = 'array' then
        for y in select value from jsonb_array_elements(x -> 'l') limit 6 loop
          s := coalesce(y ->> 0, '');
          if char_length(s) > 300 or s !~ '^(https://[^\s"''<>\\]+|[a-z0-9][A-Za-z0-9_/#.-]*)$' or s ~ '\.\.' then perform public.stf_bad('ach'); end if;
          l := l || jsonb_build_array(jsonb_build_array(s, public.stf_four(y -> 1, 120, true, 'ach')));
        end loop;
      end if;
      a := a || jsonb_build_object('t', public.stf_four(x -> 't', 300, true, 'ach'), 'l', l);
    end loop;
  end if;
  return o || jsonb_build_object('ach', a);
end $$;

-- the address of a new person: the first two words of the Latin name, "Jalǵasova Orkenay" -> jalgasova-orkenay; the same name again gets -2
create or replace function public.stf_slug(p_la text) returns text
language plpgsql stable set search_path = '' as $$
declare b text; s text; n int := 1;
begin
  b := lower(translate(p_la, 'ÁáǴǵÍíŃńÓóÚúıİ’‘', 'AaGgIiNnOoUuiI'));
  b := btrim(regexp_replace(substring(b from '^[^ ]+ [^ ]+'), '[^a-z0-9]+', '-', 'g'), '-'); s := b;
  while exists (select 1 from public.stf_people where slug = s) or exists (select 1 from public.teachers where slug = s) loop n := n + 1; s := b || '-' || n; end loop;
  return s;
end $$;

-- the Karakalpak name of a subject or a position, as public.teachers keeps it
create or replace function public.stf_word(v jsonb) returns text
language sql immutable set search_path = '' as $$
  select case when jsonb_typeof(v) = 'array' then v ->> 0 else case v #>> '{}'
    when 'math' then 'Matematika'
    when 'eng' then 'Ingliz tili'
    when 'phys' then 'Fizika'
    when 'chem' then 'Ximiya'
    when 'bio' then 'Biologiya'
    when 'inf' then 'Informatika'
    when 'rob' then 'Robototexnika'
    when 'kaa' then 'Qaraqalpaq tili hám ádebiyatı'
    when 'uzb' then 'Ózbek tili (mámleketlik til)'
    when 'rus' then 'Rus tili'
    when 'hist' then 'Tariyx'
    when 'geo' then 'Geografiya'
    when 'art' then 'Súwretlew óneri (ART)'
    when 'pe' then 'Dene tárbiyası'
    when 'cqt' then 'Shaqırıwǵa shekemgi baslanǵısh tayarlıq'
    when 'tarb' then 'Tárbiya'
    when 'director' then 'Mektep direktorı'
    when 'dep_edu' then 'Direktordıń oqıw isleri boyınsha orınbasarı'
    when 'dep_econ' then 'Direktordıń xojalıq isleri boyınsha orınbasarı'
    when 'adviser' then 'Mektep másláhátshisi'
    when 'psych' then 'Psixolog'
    when 'cqt_head' then 'Shaqırıwǵa shekemgi baslanǵısh tayarlıq basshısı'
    when 'librarian' then 'Kitapxanashı'
    when 'accountant' then 'Buxgalter'
    when 'hr' then 'Kadrlar boyınsha qánige'
    when 'dep_spirit' then 'Direktordıń ruwxıylıq hám aǵartıwshılıq isleri boyınsha orınbasarı' end end
$$;
create or replace function public.stf_level(v jsonb) returns text
language sql immutable set search_path = '' as $$ select case when v #>> '{}' = 'director' then 'director' when v #>> '{}' in ('dep_edu', 'dep_spirit', 'dep_econ') then 'deputy' end $$;

-- the portal's own list (public.teachers) and the e-mails that open an account by themselves (staff_emails) follow a saved person.
-- p_was = the data before (null: new or came back). Position and rights are written only when the position was changed here.
create or replace function public.stf_sync(p_slug text, p_was jsonb) returns void
language plpgsql set search_path = '' as $$
declare p public.stf_people; own boolean; sl text; new_role boolean;
begin
  select * into p from public.stf_people where slug = p_slug;
  own := p.kind = 'teacher' or p.data ->> 't' = '';                        -- has a row of its own
  sl := case when own then p.slug else p.data ->> 't' end;
  if own then
    delete from public.staff_emails where name_key in (select unnest(array[t.name_cyr, t.full_name]) from public.teachers t where t.slug = sl);
    insert into public.teachers (slug, full_name, name_cyr, subject, kind)
      values (sl, p.data ->> 'la', p.data ->> 'cy', case when p.kind = 'teacher' then public.stf_word(p.data -> 'subj') end, case p.kind when 'teacher' then 'teacher' else 'leader' end)
      on conflict (slug) do update set full_name = excluded.full_name, name_cyr = excluded.name_cyr, subject = excluded.subject, kind = excluded.kind, updated_at = now();
    if p.data ->> 'email' <> '' then
      insert into public.staff_emails (email, name_key) values (p.data ->> 'email', p.data ->> 'cy') on conflict (email) do update set name_key = excluded.name_key;
    end if;
  end if;
  if p.kind = 'staff' then
    new_role := p_was is null or p_was -> 'role' is distinct from p.data -> 'role' or p_was -> 't' is distinct from p.data -> 't';
    if new_role then
      if p_was ->> 't' <> '' and p_was ->> 't' <> sl then update public.teachers set position = null, task_level = null, updated_at = now() where slug = p_was ->> 't'; end if;
      if not own then update public.teachers set kind = 'left', task_level = null, updated_at = now() where slug = p.slug; end if;   -- one row for one person
      update public.teachers set position = public.stf_word(p.data -> 'role'), task_level = public.stf_level(p.data -> 'role'), updated_at = now() where slug = sl;
    end if;
  end if;
end $$;

-- a class gets a class teacher (or none) this school year
create or replace function public.stf_head(p_class text, p_slug text) returns void
language plpgsql set search_path = '' as $$
declare c bigint;
begin
  select cl.id into c from public.classes cl join public.academic_years y on y.id = cl.year_id and y.is_current where cl.name = p_class;
  if c is null or (p_slug <> '' and not exists (select 1 from public.stf_people where slug = p_slug and kind = 'teacher' and status = 'here')) then perform public.stf_bad('heads'); end if;
  if exists (select 1 from public.teachers where slug = p_slug and p_class = any (head_classes)) then return; end if;
  if p_slug = '' and not exists (select 1 from public.teachers where p_class = any (head_classes)) then return; end if;
  perform public.assign_class_head(c, nullif(p_slug, ''));
end $$;
revoke all on function public.stf_bad(text), public.stf_line(text, int, text), public.stf_four(jsonb, int, boolean, text), public.stf_pick(jsonb, text[], boolean, text), public.stf_year(text, text),
  public.stf_clean(text, jsonb), public.stf_slug(text), public.stf_word(jsonb), public.stf_level(jsonb), public.stf_sync(text, jsonb), public.stf_head(text, text) from public, anon, authenticated;

-- ---------- the website: read ----------
create or replace function public.stf_heads() returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_object_agg(c, t.slug), '{}'::jsonb) from public.teachers t cross join unnest(t.head_classes) c where t.kind = 'teacher' and c ~ '^\d{1,2}-[A-Z]$'
$$;
revoke all on function public.stf_heads() from public, anon, authenticated;
create or replace function public.stf_public() returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('n', (select coalesce(max(id), 0) from public.stf_log),
    'people', coalesce((select jsonb_agg(jsonb_build_object('slug', slug, 'kind', kind, 'key', key, 'rev', rev, 'data', data) order by kind desc, pos, slug) from public.stf_people where status = 'here'), '[]'::jsonb),
    'left', coalesce((select jsonb_agg(jsonb_build_object('slug', slug, 'kind', kind, 'key', key, 'rev', rev, 'la', data ->> 'la', 'cy', data ->> 'cy') order by slug) from public.stf_people where status = 'left'), '[]'::jsonb),
    'heads', public.stf_heads())
$$;
revoke all on function public.stf_public() from public;
grant execute on function public.stf_public() to anon, authenticated;

-- ---------- the portal: get | save | leave | back | order | heads | log ----------
create or replace function public.stf_desk(p_action text, p_req jsonb default '{}'::jsonb) returns jsonb
language plpgsql volatile security definer set search_path = '' as $$
declare me uuid := (select auth.uid()); q jsonb := coalesce(p_req, '{}'::jsonb); r public.stf_people; d jsonb; who text; c text; sl text; k text; v text; acc text := ''; pid uuid;
begin
  if me is null or not public.is_admin() then return jsonb_build_object('ok', false, 'error', 'rights'); end if;
  if p_action = 'log' then
    return jsonb_build_object('ok', true, 'log', coalesce((select jsonb_agg(jsonb_build_object('act', l.act, 'at', l.at, 'by', l.by_name, 'data', l.data) order by l.id desc)
      from (select * from public.stf_log where slug = q ->> 'slug' order by id desc limit 40) l), '[]'::jsonb));
  end if;
  if p_action not in ('get', 'save', 'leave', 'back', 'order', 'heads') then return jsonb_build_object('ok', false, 'error', 'action'); end if;
  select coalesce(full_name, '') into who from public.profiles where id = me;

  if p_action <> 'get' then
    perform pg_advisory_xact_lock(211);   -- one change at a time
    begin   -- everything inside is undone together when a check says no
      if q ->> 'slug' <> '' then
        select * into r from public.stf_people where slug = q ->> 'slug';
        if not found then perform public.stf_bad('action'); end if;
        if q ->> 'rev' is distinct from r.rev::text then perform public.stf_bad('changed'); end if;
      elsif p_action in ('leave', 'back') then perform public.stf_bad('action'); end if;

      if p_action = 'save' then
        k := coalesce(r.kind, q ->> 'kind');
        if k is null or k not in ('teacher', 'staff') or r.status = 'left' then perform public.stf_bad('action'); end if;
        d := public.stf_clean(k, q -> 'data');
        if k = 'staff' and d ->> 'role' = 'director' and exists (select 1 from public.stf_people where kind = 'staff' and status = 'here' and data ->> 'role' = 'director' and slug is distinct from r.slug) then perform public.stf_bad('director'); end if;
        if k = 'staff' and d ->> 't' <> '' and exists (select 1 from public.stf_people where kind = 'staff' and status = 'here' and data ->> 't' = d ->> 't' and slug is distinct from r.slug) then perform public.stf_bad('t'); end if;
        sl := r.slug;
        if sl is null then
          v := d ->> case k when 'teacher' then 'cy' else 'la' end;
          if exists (select 1 from public.stf_people where kind = k and (key = v or data ->> 'la' = d ->> 'la' or data ->> 'cy' = d ->> 'cy')) then perform public.stf_bad('twice'); end if;
          sl := public.stf_slug(d ->> 'la');
          insert into public.stf_people (slug, kind, key, pos, data, by_name) values (sl, k, v, (select coalesce(max(pos), 0) + 1 from public.stf_people where kind = k), d, who);
          insert into public.stf_log (slug, act, by_id, by_name, data) values (sl, 'add', me, who, d);
          perform public.stf_sync(sl, null);
        elsif d is distinct from r.data then
          update public.stf_people set data = d, rev = rev + 1, updated_at = now(), by_name = who where slug = sl;
          insert into public.stf_log (slug, act, by_id, by_name, data) values (sl, 'edit', me, who, d);
          perform public.stf_sync(sl, r.data);
        end if;

      elsif p_action = 'leave' then
        if r.status = 'left' then perform public.stf_bad('action'); end if;
        v := coalesce(q ->> 'on', '');
        if v !~ '^20\d\d-\d\d-\d\d$' then perform public.stf_bad('on'); end if;
        begin if v::date not between date '2022-01-01' and current_date + 1 then perform public.stf_bad('on'); end if;
        exception when datetime_field_overflow then perform public.stf_bad('on'); end;
        sl := r.slug;
        if r.kind = 'teacher' then
          for c in select unnest(head_classes) from public.teachers where slug = sl loop perform public.stf_head(c, coalesce(q -> 'heads' ->> c, '')); end loop;
        end if;
        -- a teacher takes their position on the staff page along
        for k in select slug from public.stf_people where status = 'here' and (slug = sl or (r.kind = 'teacher' and kind = 'staff' and data ->> 't' = sl)) loop
          update public.stf_people set status = 'left', left_on = v::date, rev = rev + 1, updated_at = now(), by_name = who where slug = k;
          insert into public.stf_log (slug, act, by_id, by_name, data) values (k, 'leave', me, who, jsonb_build_object('on', v));
        end loop;
        if r.kind = 'staff' and r.data ->> 't' <> '' then          -- only the position ends, the person goes on teaching
          update public.teachers set position = null, task_level = null, updated_at = now() where slug = r.data ->> 't';
        else
          select profile_id into pid from public.teachers where slug = sl;
          delete from public.staff_emails where name_key in (select unnest(array[t.name_cyr, t.full_name]) from public.teachers t where t.slug = sl);
          update public.teachers set kind = 'left', task_level = null, updated_at = now() where slug = sl;
          if pid is not null then
            if q ->> 'close' = 'true' then update public.profiles set role = 'blocked' where id = pid and role = 'teacher' and id <> me; end if;
            select case when role = 'blocked' then 'closed' else 'open' end into acc from public.profiles where id = pid;
          end if;
        end if;

      elsif p_action = 'back' then
        if r.status <> 'left' then perform public.stf_bad('action'); end if;
        if r.kind = 'staff' and r.data ->> 'role' = 'director' and exists (select 1 from public.stf_people where kind = 'staff' and status = 'here' and data ->> 'role' = 'director') then perform public.stf_bad('director'); end if;
        d := r.data;
        if r.kind = 'staff' and d ->> 't' <> '' and not exists (select 1 from public.stf_people where slug = d ->> 't' and status = 'here') then d := d || '{"t":""}'; end if;
        update public.stf_people set status = 'here', left_on = null, data = d, rev = rev + 1, updated_at = now(), by_name = who where slug = r.slug;
        insert into public.stf_log (slug, act, by_id, by_name, data) values (r.slug, 'back', me, who, d);
        perform public.stf_sync(r.slug, null); sl := r.slug;
        select profile_id into pid from public.teachers where slug = sl;
        if pid is not null then select case when role = 'blocked' then 'closed' else 'open' end into acc from public.profiles where id = pid; end if;

      elsif p_action = 'order' then
        if jsonb_typeof(q -> 'slugs') is distinct from 'array' then perform public.stf_bad('action'); end if;
        update public.stf_people p set pos = o.n from (select value #>> '{}' s, ordinality n from jsonb_array_elements(q -> 'slugs') with ordinality) o where p.slug = o.s and p.kind = 'staff';
        insert into public.stf_log (act, by_id, by_name, data) values ('order', me, who, q -> 'slugs');

      else   -- heads: {"5-A": slug, "5-B": ""}
        if jsonb_typeof(q -> 'heads') is distinct from 'object' then perform public.stf_bad('action'); end if;
        for c, v in select key, value from jsonb_each_text(q -> 'heads') loop perform public.stf_head(c, coalesce(v, '')); end loop;
        insert into public.stf_log (act, by_id, by_name, data) values ('heads', me, who, q -> 'heads');
      end if;
    exception when sqlstate 'P0001' then
      get stacked diagnostics c = message_text;
      if c !~ '^st:' then raise; end if;
      return jsonb_build_object('ok', false, 'error', substr(c, 4));
    end;
  end if;

  return jsonb_build_object('ok', true, 'slug', sl, 'account', acc, 'n', (select coalesce(max(id), 0) from public.stf_log), 'heads', public.stf_heads(),
    'classes', coalesce((select jsonb_agg(cl.name order by (substring(cl.name from '^\d+'))::int, cl.name) from public.classes cl join public.academic_years y on y.id = cl.year_id and y.is_current where cl.name ~ '^\d{1,2}-[A-Z]$'), '[]'::jsonb),
    'people', (select jsonb_agg(jsonb_build_object('slug', p.slug, 'kind', p.kind, 'status', p.status, 'left_on', p.left_on, 'data', p.data, 'rev', p.rev, 'at', p.updated_at, 'by', p.by_name,
        'acc', (select f.role from public.teachers t join public.profiles f on f.id = t.profile_id where t.slug = p.slug)) order by p.kind desc, p.pos, p.slug) from public.stf_people p));
end $$;
revoke all on function public.stf_desk(text, jsonb) from public, anon;
grant execute on function public.stf_desk(text, jsonb) to authenticated;

-- ---------- small changes in place ----------
do $do$
declare d text;
begin
  if to_regprocedure('public.sd_feature(text,text)') is not null then
    d := pg_get_functiondef('public.sd_feature(text,text)'::regprocedure);
    if position('|rv_' in d) > 0 and position('|stf_' in d) = 0 then execute replace(d, '|rv_', '|stf_|rv_'); end if;
  end if;
  -- lists to choose a person from: without those who left
  if to_regprocedure('public.qx_staff()') is not null then
    d := pg_get_functiondef('public.qx_staff()'::regprocedure);
    if position('job from public.teachers t' in d) > 0 and position('t.kind <> ''left''' in d) = 0 then execute replace(d, 'job from public.teachers t', 'job from public.teachers t where t.kind <> ''left'''); end if;
  end if;
  if to_regprocedure('public.ix_home()') is not null then
    d := pg_get_functiondef('public.ix_home()'::regprocedure);
    if position('from public.teachers t where t.full_name is not null' in d) > 0 and position('t.kind <> ''left''' in d) = 0 then
      execute replace(d, 'from public.teachers t where t.full_name is not null', 'from public.teachers t where t.full_name is not null and t.kind <> ''left'''); end if;
  end if;
  if to_regprocedure('public.ord_home()') is not null then
    d := pg_get_functiondef('public.ord_home()'::regprocedure);
    if position('order by full_name) from public.teachers), ''[]''' in d) > 0 then
      execute replace(d, 'order by full_name) from public.teachers), ''[]''', 'order by full_name) from public.teachers where kind <> ''left''), ''[]'''); end if;
  end if;
end $do$;
