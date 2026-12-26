# "Opportunities" (opportunities/), 4 languages: a feed of things our students can apply for or join:
# scholarships, summer programmes, competitions, exams and free online courses. Prefix opp- (op- is taken in portal/certs.css).
# Plain data in ITEMS, newest first. The page works out "open / opens soon / closing soon / closed" in the browser from the
# dates, so an item disappears by itself after its deadline (no rebuild needed). Closed items stay under "Show closed".
# To add an opportunity: copy one dict at the top of ITEMS and fill in:
#   id: short unique word (used in links: opportunities/#<id>)    added: "YYYY-MM-DD" (shows "New" for 14 days)
#   c: category key in CATS    f: flag emoji    org: who runs it (as they write it)
#   t / n / who: title, 1–2 sentences, who can apply — each in 4 languages (kaa, en, uz, ru)
#   g: grades that can apply, e.g. (10, 11)    cost: "free" | "aid" (costs money, but aid/waiver exists) | "paid"
#   d: deadline "YYYY-MM-DD" or None (no deadline / not announced)    o: date it opens, or None (already open)
#   s: "c" = date confirmed on the official page for this cycle, "e" = expected (based on last year)
#   u: official link    local: page on our site with more help (e.g. "ielts/"), or None
import json

SUB = "opportunities/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Múmkinshilikler", "Opportunities", "Imkoniyatlar", "Возможности")
DESC = L("Oqıwshılar ushın stipendiyalar, jazǵı programmalar, tańlawlar hám onlayn kurslar: kim arza bere aladı, qashanǵa shekem hám qalay.",
         "Scholarships, summer programmes, competitions and online courses for our students: who can apply, by when and how.",
         "O‘quvchilar uchun stipendiyalar, yozgi dasturlar, tanlovlar va onlayn kurslar: kim ariza bera oladi, qachongacha va qanday.",
         "Стипендии, летние программы, конкурсы и онлайн-курсы для наших учеников: кто может подать, до какого срока и как.")
UI = {
 "lead": L("Mektep másláhátshisi tańlaǵan hám tekserilgen múmkinshilikler. Klassıńızdı tańlań — sizge sáykes keletuǵınları qaladı. Hár hápte jańalanadı.",
           "Opportunities picked and checked by the school counselor. Choose your grade to see what fits you. Updated every week.",
           "Maktab maslahatchisi tanlagan va tekshirgan imkoniyatlar. Sinfingizni tanlang — sizga mosi qoladi. Har hafta yangilanadi.",
           "Возможности, которые отобрал и проверил школьный консультант. Выберите класс — останутся подходящие. Обновляется каждую неделю."),
 "all": L("Hámmesi", "All", "Hammasi", "Все"),
 "grade": L("Klass", "Grade", "Sinf", "Класс"), "anyg": L("Hár qanday klass", "Any grade", "Istalgan sinf", "Любой класс"),
 "gn": L("{n}-klass", "Grade {n}", "{n}-sinf", "{n} класс"), "gr": L("{a}–{b}-klasslar", "Grades {a}–{b}", "{a}–{b}-sinflar", "{a}–{b} классы"),
 "freeonly": L("Tek tólemsiz", "Free only", "Faqat bepul", "Только бесплатные"),
 "past": L("Jabılǵanlardı kórsetiw", "Show closed", "Yopilganlarni ko‘rsatish", "Показать закрытые"),
 "free": L("Tólemsiz", "Free", "Bepul", "Бесплатно"), "aid": L("Járdem bar", "Aid available", "Yordam bor", "Есть помощь"), "paid": L("Tólemli", "Paid", "Pullik", "Платно"),
 "new": L("Jańa", "New", "Yangi", "Новое"),
 "open": L("Ashıq", "Open", "Ochiq", "Открыто"), "soon": L("Tez arada ashıladı", "Opens soon", "Tez orada ochiladi", "Скоро откроется"),
 "closing": L("Muddet jaqın", "Closing soon", "Muddat yaqin", "Скоро закрывается"), "closed": L("Jabıldı", "Closed", "Yopildi", "Закрыто"),
 "always": L("Hár waqıt ashıq", "Always open", "Doim ochiq", "Открыто всегда"),
 "dl": L("Muddet", "Deadline", "Muddat", "Срок"), "opens": L("Ashıladı", "Opens", "Ochiladi", "Открывается"),
 "tba": L("Sanası ele járiyalanbaǵan", "Date not announced yet", "Sanasi hali e’lon qilinmagan", "Дата ещё не объявлена"),
 "est": L("shama menen", "expected", "taxminan", "ожидается"),
 "left": L("{n} kún qaldı", "{n} days left", "{n} kun qoldi", "осталось {n} дн."), "today": L("Búgin sońǵı kún!", "Last day today!", "Bugun oxirgi kun!", "Сегодня последний день!"),
 "in": L("{n} kúnnen keyin", "in {n} days", "{n} kundan keyin", "через {n} дн."),
 "who": L("Kim qatnasa aladı", "Who can apply", "Kim qatnasha oladi", "Кто может участвовать"),
 "go": L("Rásmiy bet →", "Official page →", "Rasmiy sahifa →", "Официальная страница →"),
 "help": L("Bizdiń saytta járdem", "Help on our site", "Saytimizda yordam", "Помощь на нашем сайте"),
 "cal": L("Kalendarǵa", "Add to calendar", "Kalendarga", "В календарь"), "share": L("Bólisiw", "Share", "Ulashish", "Поделиться"),
 "copied": L("Siltew kóshirildi", "Link copied", "Havola nusxalandi", "Ссылка скопирована"),
 "found": L("{n} múmkinshilik", "{n} opportunities", "{n} ta imkoniyat", "Возможностей: {n}"),
 "nothing": L("Bul filtr boyınsha házir hesh nárse joq. Basqa klass yamasa bólimdi tańlań.", "Nothing for this filter right now. Try another grade or category.",
              "Bu filtr bo‘yicha hozir hech narsa yo‘q. Boshqa sinf yoki bo‘limni tanlang.", "По этому фильтру сейчас ничего нет. Выберите другой класс или раздел."),
 "next": L("Eń jaqın muddetler", "Closing next", "Eng yaqin muddatlar", "Ближайшие сроки"),
 "months": (["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"],
            ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
            ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"],
            ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]),
}
TEXT = {
 "more_h": L("Usınısıńız bar ma?", "Know an opportunity?", "Taklifingiz bormi?", "Знаете возможность?"),
 "more": L("Oqıwshılarǵa paydalı múmkinshilik tapsańız, mektep másláhátshisine jiberiń — tekserip, usı betke qosamız. Universitetlerdiń arza muddetleri bolsa, <a href=\"{cal}\">Muddetler kalendarı</a>n qarań.",
           "If you find something useful for our students, send it to the school counselor — we check it and add it here. For university application dates, see the <a href=\"{cal}\">Deadline calendar</a>.",
           "O‘quvchilarga foydali imkoniyat topsangiz, maktab maslahatchisiga yuboring — tekshirib, shu sahifaga qo‘shamiz. Universitetlarning ariza muddatlari uchun <a href=\"{cal}\">Muddatlar kalendari</a>ni ko‘ring.",
           "Нашли что-то полезное для учеников — отправьте школьному консультанту: мы проверим и добавим сюда. Сроки подачи в университеты — в <a href=\"{cal}\">Календаре дедлайнов</a>."),
 "contact": L("Mektep másláhátshisi menen baylanısıw", "Contact the school counselor", "Maktab maslahatchisi bilan bog‘lanish", "Связаться со школьным консультантом"),
 "foot": L("Sanalar hár jılı ózgeredi. Arza beriwden aldın rásmiy betti tekseriń. «Shama menen» — aldınǵı jıl tiykarında.",
           "Dates change every year: always check the official page before you apply. “Expected” dates are based on last year.",
           "Sanalar har yili o‘zgaradi. Ariza topshirishdan oldin rasmiy sahifani tekshiring. «Taxminan» — o‘tgan yil asosida.",
           "Даты меняются каждый год: перед подачей проверяйте официальную страницу. «Ожидается» — по прошлому году."),
}
CATS = [
 ("schol", "🎓", L("Stipendiyalar", "Scholarships", "Stipendiyalar", "Стипендии")),
 ("summer", "☀️", L("Jazǵı programmalar", "Summer programmes", "Yozgi dasturlar", "Летние программы")),
 ("comp", "🏆", L("Tańlawlar", "Competitions", "Tanlovlar", "Конкурсы")),
 ("exam", "📝", L("Imtixanlar", "Exams", "Imtihonlar", "Экзамены")),
 ("online", "💻", L("Onlayn kurslar", "Online courses", "Onlayn kurslar", "Онлайн-курсы")),
]
ITEMS = [
 dict(id="techyouth27", added="2026-12-26", c="summer", f="🇺🇸", org="U.S. Department of State, Legacy International", g=(9, 10), cost="free", d="2027-01-12", o=None, s="c",
      t=L("Tech Youth 2027: AQShta 20 kúnlik texnologiya programması", "Tech Youth 2027: a 20-day technology programme in the US", "Tech Youth 2027: AQSHda 20 kunlik texnologiya dasturi", "Tech Youth 2027: 20-дневная программа о технологиях в США"),
      n=L("12–31-iyul kúnleri Virginia Tech universitetinde texnologiya hám jasalma intellekt sabaqları, amerikalı shańaraqta jasaw hám Vashingtonǵa sapar. Ushaq, viza, jatar jay hám awqat tólenedi. Arza 12-yanvar 22:00 ge shekem (Tashkent waqtı).",
          "From 12 to 31 July: classes on technology and artificial intelligence at Virginia Tech, a stay with an American family and a trip to Washington. Flights, visa, room and meals are paid for. Apply by 12 January, 22:00 Tashkent time.",
          "12–31-iyul kunlari Virginia Tech universitetida texnologiya va sun’iy intellekt darslari, amerikalik oilada yashash va Vashingtonga safar. Aviachipta, viza, turar joy va ovqat to‘lanadi. Ariza 12-yanvar 22:00 gacha (Toshkent vaqti).",
          "С 12 по 31 июля: занятия по технологиям и искусственному интеллекту в Virginia Tech, жизнь в американской семье и поездка в Вашингтон. Перелёт, виза, жильё и питание оплачены. Заявка до 12 января, 22:00 по Ташкенту."),
      who=L("12-iyul 2027-jılı 15–18 jas; inglis tili ortadan joqarı; programmadan keyin mektepte jáne yarım jıl oqıw", "Aged 15–18 on 12 July 2027; English above intermediate; at least one more semester at school afterwards", "2027-yil 12-iyulda 15–18 yosh; ingliz tili o‘rtadan yuqori; dasturdan keyin maktabda yana yarim yil o‘qish", "15–18 лет на 12 июля 2027 года; английский выше среднего; после программы ещё полугодие в школе"),
      u="https://uz.usembassy.gov/techyouth/", local="news/2026-12-26-educationusa-guide/"),
 dict(id="cernbl4s", added="2026-12-26", c="comp", f="⚛️", org="CERN", g=(9, 10, 11), cost="free", d="2027-03-12", o=None, s="c",
      t=L("CERN Beamline for Schools 2027: fizika tájiriybesi tańlawı", "CERN Beamline for Schools 2027: physics experiment competition", "CERN Beamline for Schools 2027: fizika tajribasi tanlovi", "CERN Beamline for Schools 2027: конкурс физических экспериментов"),
      n=L("Topar bólekshe tezletkishi ushın tájiriybe oylap tabadı hám inglis tilinde 1000 sózge shekem joybar jazadı. Bes jeńimpaz topar Shveycariya yamasa Germaniyadaǵı laboratoriyaǵa tólemsiz baradı, jaramlı joybar jibergen hámme sertifikat aladı. Saytımızda tolıq qollanba bar.",
          "A team invents an experiment for a particle accelerator and writes a proposal of up to 1,000 words in English. Five winning teams travel free to a laboratory in Switzerland or Germany, and everyone with a valid proposal gets a certificate. There is a full guide on our site.",
          "Jamoa zarra tezlatkichi uchun tajriba o‘ylab topadi va ingliz tilida 1000 so‘zgacha loyiha yozadi. Besh g‘olib jamoa Shveytsariya yoki Germaniyadagi laboratoriyaga bepul boradi, yaroqli loyiha yuborgan hamma sertifikat oladi. Saytimizda to‘liq qo‘llanma bor.",
          "Команда придумывает эксперимент для ускорителя частиц и пишет заявку до 1000 слов на английском. Пять команд-победителей бесплатно едут в лабораторию в Швейцарии или Германии, сертификат получают все с принятой заявкой. На нашем сайте есть полный гид."),
      who=L("Keminde 5 oqıwshı hám bir eresek basshı; sapar ushın 16 jasqa tolıw kerek", "At least 5 students and one adult coach; you must be 16 to travel", "Kamida 5 o‘quvchi va bir katta yoshli rahbar; safar uchun 16 yoshga to‘lish kerak", "Минимум 5 учеников и один взрослый наставник; для поездки нужно 16 лет"),
      u="https://beamlineforschools.cern/", local="news/2026-12-26-cern-beamline-for-schools-2027/"),
 dict(id="usaco", added="2026-12-14", c="comp", f="💻", org="USA Computing Olympiad (USACO)", g=(8, 9, 10, 11), cost="free", d="2027-02-22", o="2027-01-08", s="c",
      t=L("USACO 2026–2027: onlayn programmalastırıw olimpiadası", "USACO 2026–2027: online programming olympiad", "USACO 2026–2027: onlayn dasturlash olimpiadasi", "USACO 2026–2027: онлайн-олимпиада по программированию"),
      n=L("Tólemsiz onlayn jarıs, hár kim qatnasa aladı. Bul jılı úsh tur bar: 8–11-yanvar, 29-yanvar – 1-fevral hám 19–22-fevral. Hár tur — juma–dúyshembi kúnleri óziń tańlaǵan waqıtta úzliksiz 4 saat. Bronze dárejesinen baslaysań, jaqsı nátiyje menen Silver, Gold, Platinum dárejelerine ótesiń. Tiller: C, C++, Java, Python. Tek óziń islewiń kerek, jasalma intellekt (ChatGPT h.t.b.) qadaǵan.",
          "A free online contest that anyone can join. This season has three rounds: 8–11 January, 29 January – 1 February and 19–22 February. Each round is 4 hours in one go, at any time you choose from Friday to Monday. Everyone starts in Bronze and moves up to Silver, Gold and Platinum with good scores. Languages: C, C++, Java, Python. You must work alone; AI tools such as ChatGPT are not allowed.",
          "Bepul onlayn musobaqa, istalgan kishi qatnasha oladi. Bu mavsumda uch bosqich bor: 8–11-yanvar, 29-yanvar – 1-fevral va 19–22-fevral. Har bosqich — juma–dushanba kunlari o‘zingiz tanlagan vaqtda uzluksiz 4 soat. Hamma Bronze darajasidan boshlaydi, yaxshi natija bilan Silver, Gold, Platinum darajalariga o‘tadi. Tillar: C, C++, Java, Python. Faqat o‘zingiz ishlashingiz kerak, sun’iy intellekt (ChatGPT va h.k.) taqiqlangan.",
          "Бесплатная онлайн-олимпиада, участвовать может любой. В этом сезоне три тура: 8–11 января, 29 января – 1 февраля и 19–22 февраля. Каждый тур — 4 часа подряд в любое удобное время с пятницы по понедельник. Все начинают с уровня Bronze и с хорошими баллами переходят в Silver, Gold и Platinum. Языки: C, C++, Java, Python. Работать нужно самостоятельно, ИИ (ChatGPT и т. п.) запрещён."),
      who=L("Programmalastırıwdı biletuǵın 8–11-klass oqıwshıları; usaco.org saytında óz atıńız benen akkaunt ashıw jetkilikli (AQSh finalına tek AQSh oqıwshıları ótedi)", "Students in grades 8–11 who can code; you only need an account on usaco.org under your real name (the US finals are for US students only)", "Dasturlashni biladigan 8–11-sinf o‘quvchilari; usaco.org saytida o‘z ismingiz bilan akkaunt ochish kifoya (AQSh finaliga faqat AQSh o‘quvchilari o‘tadi)", "Ученики 8–11 классов, умеющие программировать; достаточно аккаунта на usaco.org под настоящим именем (в финал США проходят только ученики из США)"),
      u="https://usaco.org/", local=None),
 dict(id="kaist", added="2026-12-14", c="schol", f="🇰🇷", org="KAIST (Korea Advanced Institute of Science and Technology)", g=(11,), cost="aid", d="2027-01-14", o=None, s="c",
      t=L("KAIST (Koreya): bakalavriatqa arza, 2027-jıl gúzi (Regular track)", "KAIST (Korea): bachelor's admission, autumn 2027 (Regular track)", "KAIST (Koreya): bakalavriatga ariza, 2027-yil kuzi (Regular track)", "KAIST (Корея): приём на бакалавриат, осень 2027 (Regular track)"),
      n=L("Koreyanıń eń kúshli texnika universitetlerinen biri. Arza 14-yanvar, Koreya waqtı menen saat 18:00 ge shekem (Tashkent waqtı menen 14:00); usınıs xatları — 21-yanvarǵa shekem, nátiyjeler — 25-mart. Kerek: bir standart test nátiyjesi (SAT, ACT, A-Level yamasa milliy imtixan) hám inglis tili sertifikatı (IELTS 6.5 yamasa TOEFL). Arza tólemi $80, bizdiń mámleket ushın biykar etilmeydi. Qabıl etilgenlerge KAIST stipendiyası: 8 semestr oqıw tólemsiz, ayına 350 000 von hám medicinalıq qamsızlandırıw.",
          "One of Korea's strongest science and engineering universities. Applications close on 14 January at 18:00 Korea time (14:00 Tashkent); recommendation letters by 21 January, results on 25 March. You need one standardized result (SAT, ACT, A-Level or a national exam) and an English certificate (IELTS 6.5 or TOEFL). The application fee is $80 and cannot be waived for Uzbekistan. Admitted students can get the KAIST scholarship: free tuition for 8 semesters, 350,000 won a month and health insurance.",
          "Koreyaning eng kuchli texnika universitetlaridan biri. Ariza 14-yanvar, Koreya vaqti bilan soat 18:00 gacha (Toshkent vaqti bilan 14:00); tavsiyanomalar — 21-yanvargacha, natijalar — 25-mart. Kerak: bitta standart test natijasi (SAT, ACT, A-Level yoki milliy imtihon) va ingliz tili sertifikati (IELTS 6.5 yoki TOEFL). Ariza to‘lovi $80, O‘zbekiston uchun bekor qilinmaydi. Qabul qilinganlarga KAIST stipendiyasi: 8 semestr o‘qish bepul, oyiga 350 000 von va tibbiy sug‘urta.",
          "Один из сильнейших технических университетов Кореи. Заявки — до 14 января, 18:00 по корейскому времени (14:00 по Ташкенту); рекомендации — до 21 января, результаты — 25 марта. Нужны один стандартизированный результат (SAT, ACT, A-Level или национальный экзамен) и сертификат по английскому (IELTS 6.5 или TOEFL). Сбор за заявку $80, для Узбекистана не отменяется. Принятые могут получить стипендию KAIST: бесплатное обучение 8 семестров, 350 000 вон в месяц и медицинская страховка."),
      who=L("11-klass — 2027-jılı mektepti pitkeretuǵınlar (Koreya puqarası emes, ata-anası da Koreya puqarası emes)", "Grade 11 — students finishing school in 2027 (not Korean citizens, with non-Korean parents)", "11-sinf — 2027-yilda maktabni bitiradiganlar (Koreya fuqarosi emas, ota-onasi ham Koreya fuqarosi emas)", "11 класс — оканчивающие школу в 2027 году (не граждане Кореи, родители тоже не граждане Кореи)"),
      u="https://admission.kaist.ac.kr/intl-undergraduate/application/ApplicationGuide/ApplicationTimeline", local="ielts/"),
 dict(id="nssspace", added="2026-12-14", c="comp", f="🚀", org="National Space Society (NSS)", g=(8, 9, 10, 11), cost="aid", d="2027-02-15", o=None, s="e",
      t=L("NSS Space Settlement Contest: kosmos qalashasın joybarlaw tańlawı", "NSS Space Settlement Contest: design a settlement in space", "NSS Space Settlement Contest: koinot shaharchasini loyihalash tanlovi", "NSS Space Settlement Contest: конкурс проектов поселения в космосе"),
      n=L("Planetada emes, ashıq kosmosta (orbitada) jasaw ushın qalasha oylap tabasız: joybar, izertlew, shıǵarma, model yamasa suwret jiberiw múmkin (bir PDF, eń kóbi 50 bet). Hár jılı dekabrde ashıladı, sońǵı muddet — 15-fevral (Tashkent waqtı menen saat 15:00 ge shekem); sáne aldınǵı jıllar tiykarında. Qatnasıw tólemi $15, qıyın jaǵdayda biykar etiledi. Eń jaqsı jumısqa $5 000 lıq Herman Rubin stipendiyası (konferenciyaǵa barsa) hám $500 lıq sıylıqlar bar; hár qatnasıwshı sertifikat aladı. Qaǵıydalar hám sayt inglis tilinde.",
          "Invent a settlement for people to live in open space (in orbit, not on a planet or moon): you may send a design, research, an essay or story, a model or artwork (one PDF, at most 50 pages). It opens every December and closes on 15 February (02:00 US Pacific time = 15:00 Tashkent); the date is based on earlier years. The entry fee is $15 and can be waived in hardship cases. There is a $5,000 Herman Rubin scholarship for the best entry whose students attend the conference, plus $500 prizes; every participant gets a certificate. The rules and site are in English.",
          "Sayyorada emas, ochiq koinotda (orbitada) yashash uchun shaharcha o‘ylab topasiz: loyiha, tadqiqot, asar, model yoki rasm yuborish mumkin (bitta PDF, ko‘pi bilan 50 bet). Har yili dekabrda ochiladi, oxirgi muddat — 15-fevral (Toshkent vaqti bilan soat 15:00 gacha); sana o‘tgan yillar asosida. Ishtirok to‘lovi $15, qiyin vaziyatda bekor qilinadi. Eng yaxshi ishga $5 000 lik Herman Rubin stipendiyasi (konferensiyaga borsa) va $500 lik mukofotlar bor; har bir ishtirokchi sertifikat oladi. Qoidalar va sayt ingliz tilida.",
          "Придумайте поселение для жизни в открытом космосе (на орбите, не на планете или луне): можно прислать проект, исследование, эссе или рассказ, модель или рисунок (один PDF, не больше 50 страниц). Приём открывается каждый декабрь и закрывается 15 февраля (02:00 по тихоокеанскому времени США = 15:00 по Ташкенту); дата — по прошлым годам. Взнос $15, в трудной ситуации его отменяют. Лучшей работе, авторы которой приедут на конференцию, — стипендия Herman Rubin $5 000, есть и призы по $500; каждый участник получает сертификат. Правила и сайт на английском."),
      who=L("Dúnyanıń hár qanday elinen 12-klassqa shekemgi oqıwshılar (11–18 jas); jalǵız, 2–5 yamasa 6–12 adamlıq topar menen", "Students up to grade 12 from anywhere in the world (ages 11–18); alone, or in teams of 2–5 or 6–12",
            "Dunyoning istalgan davlatidan 12-sinfgacha o‘quvchilar (11–18 yosh); yakka, 2–5 yoki 6–12 kishilik jamoa bilan", "Школьники до 12 класса из любой страны (11–18 лет); индивидуально или командой из 2–5 или 6–12 человек"),
      u="https://nss.org/nss-space-settlement-contest/about-the-contest/", local="space/"),
 dict(id="bowseat", added="2026-12-14", c="comp", f="🌊", org="Bow Seat Ocean Awareness Programs", g=(8, 9, 10, 11), cost="free", d="2027-06-07", o=None, s="c",
      t=L("Blue Planet Awareness Contest 2027: okean hám tábiyat haqqında dóretiwshilik tańlawı", "Blue Planet Awareness Contest 2027: creative contest about the ocean and nature", "Blue Planet Awareness Contest 2027: okean va tabiat haqida ijodiy tanlov", "Blue Planet Awareness Contest 2027: творческий конкурс об океане и природе"),
      n=L("2027-jılǵı tema: «Nature of Truth» — dezinformaciya dáwirinde tábiyattı qorǵaw. Suwret, shıǵarma, qosıq, film, muzıka sıyaqlı bólimlerde jumıs jiberesiz (hár bólimge bir jumıs). Qatnasıw tólemsiz; jeńimpazlar $50 den $1 000 ǵa shekem sıylıq aladı. Jumıs inglis tilinde yamasa inglisshe awdarması menen bolıwı kerek (video — inglisshe subtitr menen).",
          "The 2027 theme is “Nature of Truth: Environmentalism in an Age of Disinformation”. You send work in categories such as art, writing, poetry, film and music (one entry per category). Entry is free; winners get prizes from $50 to $1,000. Entries must be in English or have an English translation (videos with English subtitles).",
          "2027-yilgi mavzu: «Nature of Truth» — dezinformatsiya davrida tabiatni asrash. Rasm, asar, she’r, film, musiqa kabi bo‘limlarda ish yuborasiz (har bo‘limga bitta ish). Qatnashish bepul; g‘oliblar $50 dan $1 000 gacha mukofot oladi. Ish ingliz tilida yoki inglizcha tarjimasi bilan bo‘lishi kerak (video — inglizcha subtitr bilan).",
          "Тема 2027 года: «Nature of Truth» — защита природы в эпоху дезинформации. Вы отправляете работу в разделах вроде рисунка, прозы, поэзии, фильма и музыки (одна работа на раздел). Участие бесплатное; победители получают призы от $50 до $1 000. Работа должна быть на английском или с английским переводом (видео — с английскими субтитрами)."),
      who=L("11–18 jas, dúnyanıń hár qanday elinen mektep oqıwshıları; jalǵız yamasa topar menen (11–14 jas — kishiler, 15–18 jas — úlkenler bólimi)", "Ages 11–18, school students from any country; alone or in a group (Junior division 11–14, Senior 15–18)",
            "11–18 yosh, dunyoning istalgan davlatidan maktab o‘quvchilari; yakka yoki guruh bilan (11–14 yosh — kichiklar, 15–18 yosh — kattalar bo‘limi)", "11–18 лет, школьники из любой страны; индивидуально или группой (младшая группа 11–14, старшая 15–18)"),
      u="https://bowseat.org/programs/blue-planet-awareness-contest/rules-eligibility/", local=None),
 dict(id="sumac", added="2026-12-14", c="summer", f="🇺🇸", org="Stanford University Mathematics Camp (SUMaC)", g=(10, 11), cost="aid", d="2027-01-07", o=None, s="c",
      t=L("Stanford SUMaC 2027: jazǵı matematika lagerı (onlayn yamasa Stanfordta)", "Stanford SUMaC 2027: summer maths camp (online or at Stanford)", "Stanford SUMaC 2027: yozgi matematika lageri (onlayn yoki Stanfordda)", "Stanford SUMaC 2027: летний математический лагерь (онлайн или в Стэнфорде)"),
      n=L("Joqarı matematika boyınsha dálillewge tiykarlanǵan programma: onlayn 3 hápte (iyun–iyul, $3 865) yamasa Stanfordta 4 hápte (20-iyun – 16-iyul, $9 220). Arzaǵa úyde sheshiletuǵın qabıl etiw imtixanı, matematika muǵalliminiń usınısı, bahalar hám esseler kiredi; arza tólemi $65 (biykar etiwdi soraw múmkin). Shet elliklerge de mútájlik boyınsha járdem beriledi (járdem arzası 14-yanvarǵa shekem).",
          "Proof-based advanced maths: 3 weeks online (June–July, $3,865) or 4 weeks at Stanford (20 June – 16 July, $9,220). You apply with a take-home admission exam, a maths teacher's recommendation, your grades and essays; the application fee is $65 (a waiver can be requested). Need-based aid is open to international students too (aid form by 14 January).",
          "Oliy matematika bo‘yicha isbotga asoslangan dastur: onlayn 3 hafta (iyun–iyul, $3 865) yoki Stanfordda 4 hafta (20-iyun – 16-iyul, $9 220). Arizaga uyda yechiladigan qabul imtihoni, matematika o‘qituvchisining tavsiyasi, baholar va esselar kiradi; ariza to‘lovi $65 (bekor qilishni so‘rash mumkin). Xorijliklarga ham ehtiyojga ko‘ra yordam beriladi (yordam arizasi 14-yanvargacha).",
          "Углублённая математика с доказательствами: 3 недели онлайн (июнь–июль, $3 865) или 4 недели в Стэнфорде (20 июня – 16 июля, $9 220). В заявку входят домашний вступительный экзамен, рекомендация учителя математики, оценки и эссе; сбор за заявку $65 (можно попросить освобождение). Помощь по нуждаемости дают и иностранцам (заявка на помощь до 14 января)."),
      who=L("Dálillew jaza alatuǵın, inglis tilin erkin biletuǵın 10–11-klass oqıwshıları", "Grades 10–11 who can write proofs; fluent English needed", "Isbot yoza oladigan, ingliz tilini erkin biladigan 10–11-sinf o‘quvchilari", "Ученики 10–11 классов, умеющие писать доказательства; нужен свободный английский"),
      u="https://sumac.spcs.stanford.edu/sumac-admissions", local=None),
 dict(id="purplecomet", added="2026-12-14", c="comp", f="🌍", org="Purple Comet! Math Meet", g=(8, 9, 10, 11), cost="free", d="2027-04-15", o="2027-02-01", s="c",
      t=L("Purple Comet! 2027: xalıqaralıq onlayn matematika jarısı (topar menen)", "Purple Comet! 2027: international online team maths contest", "Purple Comet! 2027: xalqaro onlayn matematika musobaqasi (jamoaviy)", "Purple Comet! 2027: международная онлайн-олимпиада по математике (командная)"),
      n=L("Tólemsiz onlayn jarıs: topar mektepte, muǵallimniń baqlawında máseleler sheshedi (8-klass: 20 másele, 60 minut; 9–11-klass: 30 másele, 90 minut). 2027-jılı 6–15-aprel kúnleri ótedi, dizimnen ótiw 1-fevraldan ashıladı. Máseleler basqa tillerge de awdarılǵan.",
          "A free online contest: a team solves problems at school with a teacher watching (grade 8: 20 problems in 60 minutes; grades 9–11: 30 problems in 90 minutes). It runs 6–15 April 2027, and team registration opens on 1 February. Problems are also given in translation.",
          "Bepul onlayn musobaqa: jamoa maktabda, o‘qituvchi kuzatuvida masalalar yechadi (8-sinf: 20 masala, 60 daqiqa; 9–11-sinf: 30 masala, 90 daqiqa). 2027-yil 6–15-aprel kunlari o‘tadi, ro‘yxatdan o‘tish 1-fevraldan ochiladi. Masalalar boshqa tillarga ham tarjima qilingan.",
          "Бесплатная онлайн-олимпиада: команда решает задачи в школе под присмотром учителя (8 класс: 20 задач за 60 минут; 9–11 классы: 30 задач за 90 минут). Проходит 6–15 апреля 2027 года, регистрация команд открывается 1 февраля. Задачи есть и в переводе."),
      who=L("8–11-klass oqıwshıları; toparda 1–6 oqıwshı hám 21 jastan úlken baqlawshı (muǵallim)", "Students in grades 8–11; teams of 1–6 students with an adult supervisor aged 21+ (a teacher)", "8–11-sinf o‘quvchilari; jamoada 1–6 o‘quvchi va 21 yoshdan katta nazoratchi (o‘qituvchi)", "Ученики 8–11 классов; команда из 1–6 учеников и взрослый наблюдатель от 21 года (учитель)"),
      u="https://purplecomet.org/", local=None),
 dict(id="rusquota", added="2026-12-14", c="schol", f="🇷🇺", org="Rossotrudnichestvo (Education in Russia)", g=(11,), cost="free", d="2027-01-15", o=None, s="e",
      t=L("Rossiya húkimetiniń kvotası: tólemsiz bakalavriat (2027/2028)", "Russian Government quota: free bachelor's study (2027/2028)", "Rossiya hukumati kvotasi: bepul bakalavriat (2027/2028)", "Квота Правительства России: бесплатный бакалавриат (2027/2028)"),
      n=L("Kvota oqıw tólemin, kerek bolsa rus tili boyınsha tayarlıq kursın hám aylıq stipendiyanı jabadı; jataq, jol hám saqlandırıw óz esabıńızdan. Arza education-in-russia.com portalında beriledi. Ótken jılı muddet 15-yanvar edi; 2027/2028 qaǵıydaları 20-yanvardan keshiktirmey járiyalanadı.",
          "The quota covers tuition, a Russian-language preparatory year if you need it, and a monthly stipend; housing, travel and insurance are your own cost. You apply on the education-in-russia.com portal. Last year's deadline was 15 January; the 2027/2028 rules are due by 20 January.",
          "Kvota o‘qish to‘lovini, kerak bo‘lsa rus tili bo‘yicha tayyorlov kursini va oylik stipendiyani qoplaydi; yotoqxona, yo‘l va sug‘urta o‘z hisobingizdan. Ariza education-in-russia.com portalida beriladi. O‘tgan yili muddat 15-yanvar edi; 2027/2028 qoidalari 20-yanvardan kechiktirmay e’lon qilinadi.",
          "Квота покрывает обучение, подготовительный год по русскому языку (если нужен) и ежемесячную стипендию; жильё, дорога и страховка — за свой счёт. Заявка подаётся на портале education-in-russia.com. В прошлом году срок был 15 января; правила на 2027/2028 опубликуют не позднее 20 января."),
      who=L("11-klass — 2027-jılı mektepti pitkeretuǵınlar", "Grade 11 — students finishing school in 2027", "11-sinf — 2027-yilda maktabni bitiradiganlar", "11 класс — оканчивающие школу в 2027 году"),
      u="https://education-in-russia.com/", local=None),
 dict(id="ross", added="2026-12-14", c="summer", f="🇺🇸", org="Ross Mathematics Program", g=(9, 10, 11), cost="aid", d="2027-03-08", o="2027-01-15", s="e",
      t=L("Ross 2027: matematika boyınsha jazǵı programma", "Ross 2027: summer mathematics programme", "Ross 2027: matematika bo‘yicha yozgi dastur", "Ross 2027: летняя математическая программа"),
      n=L("AQSHta 6 hápte san teoriyası boyınsha dálillew jazıwdı úyreniw. Arzaǵa qıyın máselelerdiń sheshimleri, qısqa esseler, video, muǵallimniń usınısı hám bahalar kiredi. Tólemi $7 500, qabıl etilgenlerge mútájlik boyınsha járdem soraw múmkin. Ótken jılı arza yanvarda ashılıp, 8-mart jabıldı.",
          "Six weeks in the USA learning to write proofs in number theory. You apply with solutions to hard problems, short essays, a video, a teacher's recommendation and your grades. The fee is $7,500; admitted students can ask for need-based aid. Last year applications opened in January and closed on 8 March.",
          "AQShda 6 hafta sonlar nazariyasi bo‘yicha isbot yozishni o‘rganish. Arizaga qiyin masalalar yechimlari, qisqa esselar, video, o‘qituvchi tavsiyasi va baholar kiradi. To‘lov $7 500, qabul qilinganlar ehtiyojga ko‘ra yordam so‘rashi mumkin. O‘tgan yili ariza yanvarda ochilib, 8-martda yopilgan.",
          "Шесть недель в США: учимся писать доказательства в теории чисел. В заявку входят решения трудных задач, короткие эссе, видео, рекомендация учителя и оценки. Стоимость $7 500, принятые могут попросить помощь по нуждаемости. В прошлом году приём открылся в январе и закрылся 8 марта."),
      who=L("Matematikanı jaqsı kóretuǵın, inglis tilin biletuǵın 9–11-klass oqıwshıları", "Grades 9–11 who love maths; good English needed", "Matematikani yaxshi ko‘radigan, ingliz tilini biladigan 9–11-sinf o‘quvchilari", "Ученики 9–11 классов, любящие математику; нужен хороший английский"),
      u="https://rossprogram.org/participants/application/", local=None),
 dict(id="earthprize", added="2026-12-14", c="comp", f="🌍", org="The Earth Prize", g=(8, 9, 10, 11), cost="free", d="2027-01-10", o=None, s="c",
      t=L("The Earth Prize 2027: ekologiya ideyaları tańlawı", "The Earth Prize 2027: environmental ideas competition", "The Earth Prize 2027: ekologik g‘oyalar tanlovi", "The Earth Prize 2027: конкурс экологических идей"),
      n=L("Tábiyattı qorǵaw boyınsha óz ideyańızdı islep, joybar retinde jiberesiz; 7 regionnıń jeńimpazları ideyasın ámelge asırıw ushın $10 000 aladı. Dizimnen ótiw tólemsiz hám 10-yanvarǵa shekem, joybar 31-yanvarǵa shekem jiberiledi.",
          "You develop your own idea for protecting the planet and submit it as a project; the winners of 7 world regions get $10,000 each to put their idea into practice. Registration is free and closes on 10 January; projects are due by 31 January.",
          "Tabiatni asrash bo‘yicha o‘z g‘oyangizni ishlab chiqib, loyiha sifatida yuborasiz; 7 mintaqa g‘oliblari g‘oyasini amalga oshirish uchun $10 000 oladi. Ro‘yxatdan o‘tish bepul va 10-yanvargacha, loyiha 31-yanvargacha yuboriladi.",
          "Вы разрабатываете свою идею по защите планеты и отправляете её как проект; победители 7 регионов мира получают по $10 000 на воплощение идеи. Регистрация бесплатная, до 10 января; проект — до 31 января."),
      who=L("13–19 jas, mektep oqıwshıları; jalǵız yamasa 5 adamǵa shekemgi topar menen", "Ages 13–19, secondary school students; alone or in a team of up to 5", "13–19 yosh, maktab o‘quvchilari; yakka yoki 5 kishigacha jamoa bilan", "13–19 лет, школьники; индивидуально или командой до 5 человек"),
      u="https://www.theearthprize.org/competition", local=None),
 dict(id="mit", added="2026-12-14", c="schol", f="🇺🇸", org="Massachusetts Institute of Technology (MIT)", g=(11,), cost="aid", d="2027-01-04", o=None, s="c",
      t=L("MIT: bakalavriatqa arza (Regular Action)", "MIT: bachelor's admission (Regular Action)", "MIT: bakalavriatga ariza (Regular Action)", "MIT: приём на бакалавриат (Regular Action)"),
      n=L("MIT xalıqaralıq studentlerdiń finanslıq mútájligin 100% jabadı. Regular Action arzası 4-yanvarǵa shekem, finanslıq járdem hújjetleri (CSS Profile) 15-fevralǵa shekem; arza tólemi $75, onnan azat etiw múmkin.",
          "MIT covers 100% of the demonstrated financial need of international students. Regular Action applications close on 4 January and the aid forms (CSS Profile) on 15 February; the $75 application fee can be waived.",
          "MIT xalqaro talabalarning moliyaviy ehtiyojini 100% qoplaydi. Regular Action arizasi 4-yanvargacha, moliyaviy yordam hujjatlari (CSS Profile) 15-fevralgacha; ariza to‘lovi $75, undan ozod qilinish mumkin.",
          "MIT покрывает 100% подтверждённой финансовой потребности иностранных студентов. Заявки Regular Action — до 4 января, документы на помощь (CSS Profile) — до 15 февраля; сбор $75, от него можно освободиться."),
      who=L("11-klass — 2027-jılı mektepti pitkeretuǵınlar", "Grade 11 — students finishing school in 2027", "11-sinf — 2027-yilda maktabni bitiradiganlar", "11 класс — оканчивающие школу в 2027 году"),
      u="https://mitadmissions.org/apply/firstyear/deadlines-requirements/", local="abroad/applications/"),
 dict(id="dartmouth", added="2026-12-14", c="schol", f="🇺🇸", org="Dartmouth College", g=(11,), cost="aid", d="2027-01-01", o=None, s="c",
      t=L("Dartmouth College: bakalavriatqa arza (Regular Decision)", "Dartmouth College: bachelor's admission (Regular Decision)", "Dartmouth College: bakalavriatga ariza (Regular Decision)", "Dartmouth College: приём на бакалавриат (Regular Decision)"),
      n=L("Dartmouth xalıqaralıq abituriyentlerdi olardıń tólew múmkinshiligine qaramay tańlaydı hám qabıl etilgenlerdiń finanslıq mútájligin tolıq jabadı. Regular Decision muddeti — 1-yanvar, Common App arqalı.",
          "Dartmouth chooses international applicants without looking at whether they can pay (need-blind) and meets the full financial need of everyone it admits. Regular Decision closes on 1 January, through the Common App.",
          "Dartmouth xalqaro abituriyentlarni to‘lov imkoniyatiga qaramasdan tanlaydi va qabul qilinganlarning moliyaviy ehtiyojini to‘liq qoplaydi. Regular Decision muddati — 1-yanvar, Common App orqali.",
          "Dartmouth отбирает иностранных абитуриентов, не учитывая их платёжеспособность (need-blind), и полностью покрывает финансовую потребность всех принятых. Срок Regular Decision — 1 января, через Common App."),
      who=L("11-klass — 2027-jılı mektepti pitkeretuǵınlar", "Grade 11 — students finishing school in 2027", "11-sinf — 2027-yilda maktabni bitiradiganlar", "11 класс — оканчивающие школу в 2027 году"),
      u="https://admissions.dartmouth.edu/apply-dartmouth", local="abroad/commonapp/"),
 dict(id="promys", added="2026-12-14", c="summer", f="🇺🇸", org="PROMYS (Boston University)", g=(9, 10, 11), cost="aid", d="2027-02-28", o=None, s="e",
      t=L("PROMYS 2027: matematika boyınsha jazǵı programma", "PROMYS 2027: summer mathematics programme", "PROMYS 2027: matematika bo‘yicha yozgi dastur", "PROMYS 2027: летняя математическая программа"),
      n=L("Boston universitetinde 27-iyun — 7-avgust aralıǵında 6 hápte san teoriyası boyınsha óz betinshe máseleler sheshiw. Arzaǵa máseleler toplamı, usınıs xatı hám bahalar kiredi; xalıqaralıq oqıwshılarǵa járdem hár bir jaǵday boyınsha beriledi. Muddet fevral aqırında (anıq sanası keyin járiyalanadı).",
          "Six weeks of solving number theory problems on your own at Boston University, 27 June – 7 August. You apply with a problem set, a recommendation and your grades; aid for international students is decided case by case. The deadline is at the end of February (exact date to be announced).",
          "Boston universitetida 27-iyun — 7-avgust oralig‘ida 6 hafta sonlar nazariyasi bo‘yicha mustaqil masalalar yechish. Arizaga masalalar to‘plami, tavsiyanoma va baholar kiradi; xalqaro o‘quvchilarga yordam har bir holat bo‘yicha beriladi. Muddat fevral oxirida (aniq sanasi keyin e’lon qilinadi).",
          "Шесть недель самостоятельного решения задач по теории чисел в Бостонском университете, 27 июня — 7 августа. В заявку входят решённый набор задач, рекомендация и оценки; помощь иностранцам решается индивидуально. Срок — конец февраля (точная дата будет объявлена)."),
      who=L("14–18 jas, 9-klasstı pitkergen oqıwshılar; inglis tilin biliw kerek", "Ages 14–18, having finished grade 9; good English needed", "14–18 yosh, 9-sinfni bitirgan o‘quvchilar; ingliz tilini bilish kerak", "14–18 лет, окончившие 9 класс; нужен хороший английский"),
      u="https://promys.org/programs/promys/for-students/", local=None),
 dict(id="elementsai", added="2026-12-14", c="online", f="🇫🇮", org="University of Helsinki & MinnaLearn", g=(8, 9, 10, 11), cost="free", d=None, o=None, s="c",
      t=L("Elements of AI: jasalma intellekt tiykarları", "Elements of AI: the basics of artificial intelligence", "Elements of AI: sun’iy intellekt asoslari", "Elements of AI: основы искусственного интеллекта"),
      n=L("Xelsinki universitetiniń jasalma intellekt ne ekenin hám qalay islewin ápiwayı tilde túsindiretuǵın onlayn kursı. Ózińizge qolaylı tempte ótesiz; tapsırmalardı orınlasańız, sertifikat tólemsiz beriledi.",
          "An online course from the University of Helsinki that explains in plain words what AI is and how it works. You study at your own pace; finish the exercises and the certificate is free.",
          "Xelsinki universitetining sun’iy intellekt nima ekani va qanday ishlashini sodda tilda tushuntiradigan onlayn kursi. O‘zingizga qulay sur’atda o‘tasiz; topshiriqlarni bajarsangiz, sertifikat bepul beriladi.",
          "Онлайн-курс Хельсинкского университета, простыми словами объясняющий, что такое ИИ и как он работает. Учитесь в своём темпе; выполните задания — сертификат бесплатный."),
      who=L("Hár kim; inglis tilinde (basqa tillerde de bar)", "Anyone; in English (other languages available too)", "Har kim; ingliz tilida (boshqa tillarda ham bor)", "Все желающие; на английском (есть и другие языки)"),
      u="https://www.elementsofai.com/", local="ai/"),
 dict(id="nyuad", added="2026-12-09", c="schol", f="🇦🇪", org="NYU Abu Dhabi", g=(11,), cost="aid", d="2027-01-05", o=None, s="c",
      t=L("NYU Abu Dhabi: bakalavriatqa arza (2027-jıl gúzi)", "NYU Abu Dhabi: bachelor's admission (autumn 2027)", "NYU Abu Dhabi: bakalavriatga ariza (2027-yil kuzi)", "NYU Abu Dhabi: приём на бакалавриат (осень 2027)"),
      n=L("Nyu-York universitetiniń Abu-Dabidegi kampusı hámme mámleketlerden studentler qabıllaydı, finanslıq járdemge puqaralıǵına qaramastan arza beriw múmkin. Regular Decision muddeti — 5-yanvar, járdem forması CSS Profile — 1-fevralǵa shekem.",
          "New York University's campus in Abu Dhabi admits students from every country, and anyone can apply for need-based financial aid whatever their citizenship. Regular Decision closes on 5 January; the CSS Profile aid form is due by 1 February.",
          "Nyu-York universitetining Abu-Dabidagi kampusi barcha davlatlardan talabalar qabul qiladi, moliyaviy yordamga fuqarolikdan qat’i nazar ariza berish mumkin. Regular Decision muddati — 5-yanvar, yordam shakli CSS Profile — 1-fevralgacha.",
          "Кампус Нью-Йоркского университета в Абу-Даби принимает студентов из всех стран; на финансовую помощь можно подать независимо от гражданства. Срок Regular Decision — 5 января, форма помощи CSS Profile — до 1 февраля."),
      who=L("11-klass — 2027-jılı mektepti pitkeretuǵınlar", "Grade 11 — students finishing school in 2027", "11-sinf — 2027-yilda maktabni bitiradiganlar", "11 класс — оканчивающие школу в 2027 году"),
      u="https://nyuad.nyu.edu/en/apply/undergraduate/apply/key-dates-and-deadlines.html", local="abroad/commonapp/"),
 dict(id="diamond", added="2026-12-09", c="comp", f="🇺🇸", org="University of Delaware (Horn Entrepreneurship)", g=(9, 10, 11), cost="free", d="2027-01-14", o=None, s="c",
      t=L("Diamond Challenge 2027: jas kásipkerler tańlawı", "Diamond Challenge 2027: young entrepreneurs' competition", "Diamond Challenge 2027: yosh tadbirkorlar tanlovi", "Diamond Challenge 2027: конкурс юных предпринимателей"),
      n=L("2–4 oqıwshıdan ibarat topar biznes yamasa social ideyasın usınadı; eń jaqsı toparlar AQSh-taǵı juwmaqlawshı sammitke shaqırıladı. Sıylıq fondı $100 000 (hár baǵdarda 1-orın $12 000). Ideya 14-yanvarǵa shekem (Nyu-York waqtı menen 17:00) jiberiledi.",
          "Teams of 2–4 students pitch a business or social-impact idea; the best teams are invited to the final summit in Delaware, USA. The prize pool is $100,000 ($12,000 for first place in each track). Submit your concept by 14 January, 5 pm New York time.",
          "2–4 o‘quvchidan iborat jamoa biznes yoki ijtimoiy g‘oyasini taqdim etadi; eng yaxshi jamoalar AQShdagi yakuniy sammitga taklif qilinadi. Mukofot jamg‘armasi $100 000 (har yo‘nalishda 1-o‘rin $12 000). G‘oya 14-yanvargacha (Nyu-York vaqti bilan 17:00) yuboriladi.",
          "Команда из 2–4 школьников представляет бизнес- или социальную идею; лучшие команды приглашают на финальный саммит в Делавэр (США). Призовой фонд $100 000 ($12 000 за 1-е место в каждом направлении). Идею нужно отправить до 14 января, 17:00 по Нью-Йорку."),
      who=L("14–18 jas; 2–4 oqıwshılıq topar hám 21 jastan úlken basshı (mısalı, muǵallim)", "Ages 14–18; a team of 2–4 students plus an adult advisor aged 21+ (for example a teacher)",
            "14–18 yosh; 2–4 o‘quvchilik jamoa va 21 yoshdan katta rahbar (masalan, o‘qituvchi)", "14–18 лет; команда из 2–4 школьников и взрослый наставник от 21 года (например, учитель)"),
      u="https://diamondchallenge.org/", local=None),
 dict(id="mathcamp", added="2026-12-09", c="summer", f="🇺🇸", org="Canada/USA Mathcamp", g=(8, 9, 10, 11), cost="aid", d="2027-02-23", o="2027-01-12", s="e",
      t=L("Canada/USA Mathcamp 2027", "Canada/USA Mathcamp 2027", "Canada/USA Mathcamp 2027", "Canada/USA Mathcamp 2027"),
      n=L("Matematikanı jaqsı kóretuǵınlar ushın 5 háptelik jazǵı lager: universitet dárejesindegi sabaqlar hám máseleler. Arza — úyde sheshiletuǵın «Qualifying Quiz» máseleleri, arza tólemi joq; xalıqaralıq oqıwshılarǵa tolıq stipendiyaǵa shekem járdem beriledi.",
          "A five-week summer camp for students who love maths: university-level classes and problem solving. The application is the Qualifying Quiz, a set of hard problems solved at home; there is no application fee, and international students can get need-based aid up to a full scholarship.",
          "Matematikani yaxshi ko‘radiganlar uchun 5 haftalik yozgi lager: universitet darajasidagi darslar va masalalar. Ariza — uyda yechiladigan «Qualifying Quiz» masalalari, ariza to‘lovi yo‘q; xalqaro o‘quvchilarga to‘liq stipendiyagacha yordam beriladi.",
          "Пятинедельный летний лагерь для тех, кто любит математику: занятия университетского уровня и задачи. Заявка — это Qualifying Quiz, трудные задачи, которые решают дома; сбора за заявку нет, иностранным школьникам дают помощь вплоть до полной стипендии."),
      who=L("13–18 jas, inglis tilinde erkin sóylesetuǵın oqıwshılar", "Ages 13–18, comfortable doing maths and living in English", "13–18 yosh, ingliz tilida erkin muloqot qiladigan o‘quvchilar", "13–18 лет, свободно общающиеся на английском"),
      u="https://www.mathcamp.org/apply", local=None),
 dict(id="satmar27", added="2026-12-09", c="exam", f="🇺🇸", org="College Board", g=(10, 11), cost="paid", d="2027-02-19", o=None, s="c",
      t=L("SAT — 2027-jıl 6-mart", "SAT — 6 March 2027", "SAT — 2027-yil 6-mart", "SAT — 6 марта 2027"),
      n=L("AQSh hám basqa kóp universitetlerge kiriw ushın cifrlı SAT. Keyingi imtixan kúni — 6-mart; 19-fevralǵa shekem dizimnen ótiń (qosımsha tólem menen 23-fevralǵa shekem). Keyingi sanalar: 1-may hám 5-iyun.",
          "The digital SAT used for university admission in the US and many other countries. The next test day is 6 March; register by 19 February (late registration with an extra fee until 23 February). Later dates: 1 May and 5 June.",
          "AQSh va boshqa ko‘plab universitetlarga kirish uchun raqamli SAT. Keyingi imtihon kuni — 6-mart; 19-fevralgacha ro‘yxatdan o‘ting (qo‘shimcha to‘lov bilan 23-fevralgacha). Keyingi sanalar: 1-may va 5-iyun.",
          "Цифровой SAT для поступления в университеты США и многих других стран. Ближайший экзамен — 6 марта; регистрация до 19 февраля (поздняя, с доплатой, — до 23 февраля). Следующие даты: 1 мая и 5 июня."),
      who=L("Shet elde oqıwdı rejelestiretuǵın 10–11-klasslar", "Grades 10–11 planning to study abroad", "Chet elda o‘qishni rejalashtirayotgan 10–11-sinflar", "10–11 классы, которые планируют учёбу за рубежом"),
      u="https://satsuite.collegeboard.org/sat/dates-deadlines", local="abroad/sat/"),
 dict(id="det", added="2026-12-09", c="exam", f="🌍", org="Duolingo", g=(9, 10, 11), cost="paid", d=None, o=None, s="c",
      t=L("Duolingo English Test", "Duolingo English Test", "Duolingo English Test", "Duolingo English Test"),
      n=L("Qálegen waqıtta kompyuterde onlayn tapsırılatuǵın inglis tili imtixanı, nátiyjesi shama menen 2 kúnde shıǵadı. Kóp universitetler onı IELTS yamasa TOEFL ornına qabıllaydı — aldın hár universitettiń talapların tekseriń.",
          "An online English test you can take at any time on a computer, with results in about two days. Many universities accept it instead of IELTS or TOEFL — check each university's requirements first.",
          "Istalgan vaqtda kompyuterda onlayn topshiriladigan ingliz tili imtihoni, natijasi taxminan 2 kunda chiqadi. Ko‘p universitetlar uni IELTS yoki TOEFL o‘rniga qabul qiladi — avval har bir universitet talablarini tekshiring.",
          "Онлайн-экзамен по английскому, который можно сдать в любое время на компьютере; результаты примерно через 2 дня. Многие университеты принимают его вместо IELTS или TOEFL — сначала проверьте требования каждого вуза."),
      who=L("Inglis tili sertifikatı kerek bolǵan oqıwshılar (kóbinese 10–11-klasslar)", "Students who need an English certificate (mostly grades 10–11)", "Ingliz tili sertifikati kerak bo‘lgan o‘quvchilar (asosan 10–11-sinflar)", "Ученики, которым нужен сертификат по английскому (чаще 10–11 классы)"),
      u="https://englishtest.duolingo.com/", local=None),
 dict(id="yygs", added="2026-12-09", c="summer", f="🇺🇸", org="Yale University", g=(10, 11), cost="aid", d="2027-01-06", o=None, s="c",
      t=L("Yale Young Global Scholars 2027", "Yale Young Global Scholars 2027", "Yale Young Global Scholars 2027", "Yale Young Global Scholars 2027"),
      n=L("Yale universitetinde 2 hápte: dúnyanıń 150-den aslam mámleketinen kelgen oqıwshılar menen lekciyalar, seminarlar hám jobalar. Arza tólemi $100 (mútáj bolsa, mektep arqalı biykarlanadı); oqıw haqısınıń 100%-ine shekem járdem beriledi.",
          "Two weeks at Yale University with students from 150+ countries: lectures, seminars and projects. The application fee is $100 (a school official can request a waiver), and need-based aid can cover up to 100% of tuition.",
          "Yale universitetida 2 hafta: 150 dan ortiq davlatdan kelgan o‘quvchilar bilan ma’ruzalar, seminarlar va loyihalar. Ariza to‘lovi $100 (ehtiyoj bo‘lsa, maktab orqali bekor qilinadi); o‘qish haqining 100% gacha yordam beriladi.",
          "Две недели в Йельском университете со школьниками из 150+ стран: лекции, семинары, проекты. Сбор за заявку $100 (школа может запросить освобождение); помощь покрывает до 100% стоимости обучения."),
      who=L("16–18 jas (2027-jıl 18-iyulge shekem), házirgi 10–11-klasslar", "Ages 16–18 by 18 July 2027 — our current grades 10–11", "16–18 yosh (2027-yil 18-iyulgacha), hozirgi 10–11-sinflar", "16–18 лет на 18 июля 2027 — наши нынешние 10–11 классы"),
      u="https://globalscholars.yale.edu/how-apply/application-deadlines", local=None),
 dict(id="ssp", added="2026-12-09", c="summer", f="🇺🇸", org="Summer Science Program", g=(10,), cost="aid", d=None, o="2027-01-04", s="c",
      t=L("Summer Science Program 2027", "Summer Science Program 2027", "Summer Science Program 2027", "Summer Science Program 2027"),
      n=L("AQSh universitetlerinde 5 háptelik ilimiy izertlew: astrofizika, bioximiya, genomika. Arza tólemsiz, qabıllaw qarjıǵa qaramaydı; tabısı az shańaraqlarǵa tolıq járdem. Arzalar 4-yanvarda ashıladı, xalıqaralıq muddet yanvarda (anıq sanası dekabrde járiyalanadı).",
          "Five weeks of real research at US universities: astrophysics, biochemistry, genomics. The application is free and admission is need-blind; families with lower incomes often get full aid. Applications open on 4 January; the international deadline is in January (exact date to be announced in December).",
          "AQSh universitetlarida 5 haftalik ilmiy tadqiqot: astrofizika, biokimyo, genomika. Ariza bepul, qabul moliyaga qaramaydi; daromadi past oilalarga to‘liq yordam. Arizalar 4-yanvarda ochiladi, xalqaro muddat yanvarda (aniq sanasi dekabrda e’lon qilinadi).",
          "Пять недель настоящих исследований в университетах США: астрофизика, биохимия, геномика. Заявка бесплатная, приём не зависит от финансов; семьям с низким доходом часто дают полную помощь. Приём открывается 4 января, срок для иностранцев — в январе (точная дата будет в декабре)."),
      who=L("2028-jılı mektepti pitkeretuǵınlar — házirgi 10-klass", "Students finishing school in 2028 — our current grade 10", "2028-yilda maktabni bitiradiganlar — hozirgi 10-sinf", "Окончание школы в 2028 году — наш нынешний 10 класс"),
      u="https://ssp.org/application/", local=None),
 dict(id="hungaricum", added="2026-12-09", c="schol", f="🇭🇺", org="Tempus Public Foundation", g=(11,), cost="free", d="2027-01-15", o=None, s="e",
      t=L("Stipendium Hungaricum 2027/28", "Stipendium Hungaricum 2027/28", "Stipendium Hungaricum 2027/28", "Stipendium Hungaricum 2027/28"),
      n=L("Vengriya húkimetiniń tolıq stipendiyası: oqıw tólemsiz, ayına stipendiya, jataqxana hám saqlıq qamsızlandırıwı. 2027/28 arzaları «tez arada» ashıladı; aldınǵı jılı muddet 15-yanvar, 14:00 (CET) edi.",
          "A full Hungarian government scholarship: free tuition, a monthly stipend, housing support and health insurance. Applications for 2027/28 open “soon”; last year the deadline was 15 January, 14:00 CET.",
          "Vengriya hukumatining to‘liq stipendiyasi: o‘qish bepul, oylik stipendiya, yotoqxona va tibbiy sug‘urta. 2027/28 arizalari «tez orada» ochiladi; o‘tgan yili muddat 15-yanvar, 14:00 (CET) edi.",
          "Полная стипендия правительства Венгрии: бесплатное обучение, ежемесячная стипендия, жильё и медстраховка. Приём на 2027/28 откроется «скоро»; в прошлом году срок был 15 января, 14:00 CET."),
      who=L("11-klass (bakalavriatqa)", "Grade 11 (for a bachelor’s degree)", "11-sinf (bakalavriatga)", "11 класс (бакалавриат)"),
      u="https://stipendiumhungaricum.hu/apply/", local="abroad/hungary/"),
 dict(id="turkiye", added="2026-12-09", c="schol", f="🇹🇷", org="Türkiye Bursları (YTB)", g=(11,), cost="free", d="2027-02-20", o="2027-01-10", s="e",
      t=L("Türkiye Bursları 2027", "Türkiye Scholarships 2027", "Türkiye Bursları 2027", "Türkiye Bursları 2027"),
      n=L("Túrkiya húkimetiniń tolıq stipendiyası: oqıw, jataqxana, ayına stipendiya, saqlıq qamsızlandırıwı, ushaq bileti hám 1 jıl túrk tili kursı. Arza onlayn hám tólemsiz, jılına bir ret beriledi.",
          "A full Turkish government scholarship: tuition, housing, a monthly stipend, health insurance, a flight ticket and a one-year Turkish course. The application is online, free and once a year.",
          "Turkiya hukumatining to‘liq stipendiyasi: o‘qish, yotoqxona, oylik stipendiya, tibbiy sug‘urta, aviachipta va 1 yillik turk tili kursi. Ariza onlayn va bepul, yiliga bir marta.",
          "Полная стипендия правительства Турции: обучение, общежитие, ежемесячная стипендия, страховка, авиабилет и годовой курс турецкого. Заявка онлайн, бесплатно, раз в год."),
      who=L("11-klass (bakalavriatqa)", "Grade 11 (for a bachelor’s degree)", "11-sinf (bakalavriatga)", "11 класс (бакалавриат)"),
      u="https://www.turkiyeburslari.gov.tr", local=None),
 dict(id="technovation", added="2026-12-09", c="comp", f="🌍", org="Technovation", g=(8, 9, 10, 11), cost="free", d="2027-03-11", o=None, s="c",
      t=L("Technovation Girls 2027", "Technovation Girls 2027", "Technovation Girls 2027", "Technovation Girls 2027"),
      n=L("Qızlar komandası jámiyettegi bir mashqalanı sheshetuǵın mobil yamasa veb-qosımsha hám biznes-joba dúzedi. Tólemsiz, barlıq materiallar onlayn. Dizimnen ótiw 11-martqa shekem, jobanı tapsırıw 5-mayǵa shekem.",
          "A team of girls builds a mobile or web app that solves a problem in their community, plus a business plan. Free, with all materials online. Register by 11 March; projects are due 5 May.",
          "Qizlar jamoasi jamiyatdagi muammoni hal qiladigan mobil yoki veb-ilova va biznes-reja tuzadi. Bepul, barcha materiallar onlayn. Ro‘yxatdan o‘tish 11-martgacha, loyihani topshirish 5-maygacha.",
          "Команда девушек создаёт мобильное или веб-приложение, решающее проблему их сообщества, и бизнес-план. Бесплатно, все материалы онлайн. Регистрация до 11 марта, проекты — до 5 мая."),
      who=L("Qızlar, 8–18 jas", "Girls aged 8–18", "Qizlar, 8–18 yosh", "Девушки 8–18 лет"),
      u="https://technovationchallenge.org/get-involved/students", local=None),
 dict(id="johnlocke", added="2026-12-09", c="comp", f="🇬🇧", org="John Locke Institute", g=(9, 10, 11), cost="free", d="2027-03-31", o="2027-02-01", s="e",
      t=L("John Locke esse tańlawı 2027", "John Locke Global Essay Prize 2027", "John Locke esse tanlovi 2027", "Конкурс эссе John Locke 2027"),
      n=L("Ekonomika, tariyx, filosofiya, siyasat, psixologiya hám basqa bólimler boyınsha inglis tilinde esse. Qatnasıw tólemsiz. 2026-jılı sorawlar 2-fevralda shıqtı, dizimnen ótiw 31-martqa, esse 31-mayǵa shekem edi.",
          "An English essay on economics, history, philosophy, politics, psychology and more. Entry is free. In 2026 the questions came out on 2 February, registration closed on 31 March and essays were due on 31 May.",
          "Iqtisodiyot, tarix, falsafa, siyosat, psixologiya va boshqa bo‘limlar bo‘yicha ingliz tilida esse. Qatnashish bepul. 2026-yilda savollar 2-fevralda chiqdi, ro‘yxatdan o‘tish 31-martgacha, esse 31-maygacha edi.",
          "Эссе на английском по экономике, истории, философии, политике, психологии и др. Участие бесплатное. В 2026 вопросы вышли 2 февраля, регистрация — до 31 марта, эссе — до 31 мая."),
      who=L("19 jasqa shekemgi oqıwshılar, hár qanday mámleketten", "Students under 19, from any country", "19 yoshgacha bo‘lgan o‘quvchilar, istalgan davlatdan", "Школьники до 19 лет из любой страны"),
      u="https://www.johnlockeinstitute.com/essay-competition", local=None),
 dict(id="ielts", added="2026-12-09", c="exam", f="🇬🇧", org="British Council", g=(9, 10, 11), cost="paid", d=None, o=None, s="c",
      t=L("IELTS — mektebimizde dizimge alıw", "IELTS — register at our school", "IELTS — maktabimizda ro‘yxatdan o‘tish", "IELTS — регистрация в нашей школе"),
      n=L("Mektebimiz British Council-dıń rásmiy IELTS dizimge alıw punkti. Imtixan sanasın tańlaw hám dizimge alıw ushın mektep másláhátshisine keliń.",
          "Our school is an official British Council IELTS Registration Point. Come to the school counselor to pick a test date and register.",
          "Maktabimiz British Council’ning rasmiy IELTS ro‘yxatdan o‘tkazish punkti. Imtihon sanasini tanlash va ro‘yxatdan o‘tish uchun maktab maslahatchisiga keling.",
          "Наша школа — официальный пункт регистрации на IELTS British Council. Чтобы выбрать дату и зарегистрироваться, приходите к школьному консультанту."),
      who=L("Hár kim; universitetke kiriw ushın ádette 10–11-klass", "Anyone; for university entry usually grades 10–11", "Hamma; universitetga kirish uchun odatda 10–11-sinf", "Все; для поступления обычно 10–11 классы"),
      u="https://www.britishcouncil.org/exam/ielts", local="ielts/"),
 dict(id="cs50", added="2026-12-09", c="online", f="🇺🇸", org="Harvard University", g=(8, 9, 10, 11), cost="free", d=None, o=None, s="c",
      t=L("CS50x: Harvard programmalastırıw kursı", "CS50x: Harvard’s intro to computer science", "CS50x: Harvard dasturlash kursi", "CS50x: курс программирования Гарварда"),
      n=L("Programmalastırıwdı nolden úyreniw: C, Python, SQL, veb. Tólemsiz, óz tempıńızda, inglis tilinde. Barlıq tapsırmalardı orınlasańız, Harvard-tan tólemsiz sertifikat alasız — universitetke arza ushın jaqsı dálil.",
          "Learn programming from zero: C, Python, SQL and the web. Free, at your own pace, in English. Finish all the problem sets to get a free certificate from Harvard — good evidence for university applications.",
          "Dasturlashni noldan o‘rganish: C, Python, SQL, veb. Bepul, o‘z tempingizda, ingliz tilida. Barcha topshiriqlarni bajarsangiz, Harvard’dan bepul sertifikat olasiz — universitetga ariza uchun yaxshi dalil.",
          "Программирование с нуля: C, Python, SQL, веб. Бесплатно, в своём темпе, на английском. Выполните все задания — получите бесплатный сертификат Гарварда: хороший аргумент для поступления."),
      who=L("Hár kim, inglis tili ortasha dárejede", "Anyone with intermediate English", "Hamma, ingliz tili o‘rta darajada", "Все, английский средний уровень"),
      u="https://cs50.harvard.edu/x/", local=None),
]


def body(i, h):
    ui = {k: v[i] for k, v in UI.items()}
    items = [dict(id=x["id"], a=x["added"], c=x["c"], f=x["f"], org=x["org"], g=list(x["g"]), cost=x["cost"], d=x["d"], o=x["o"], s=x["s"],
                  t=x["t"][i], n=x["n"][i], who=x["who"][i], u=x["u"], loc=h(x["local"]) if x.get("local") else None) for x in ITEMS]
    data = {"ui": ui, "cats": [[k, e, n[i]] for k, e, n in CATS], "items": items}
    js = JS.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
    noscript = "".join('<li><a href="%s">%s</a> — %s</li>' % (x["u"], x["t"][i], x["n"][i]) for x in ITEMS)
    more = TEXT["more"][i].replace("{cal}", h("abroad/calendar/"))
    return (f'<p class="lead2">{ui["lead"]}</p>'
            f'<section class="opp" id="opp"><div id="oppTop"></div>'
            f'<div class="opp-bar"><div class="fchips" id="oppCat" role="group"></div>'
            f'<div class="opp-row"><div class="fchips" id="oppG" role="group" aria-label="{ui["grade"]}"></div>'
            f'<label class="opp-ck"><input type="checkbox" id="oppFree"> {ui["freeonly"]}</label>'
            f'<label class="opp-ck"><input type="checkbox" id="oppPast"> {ui["past"]}</label></div></div>'
            f'<p class="fcount" id="oppN" aria-live="polite"></p><div id="oppList" class="opp-list"></div>'
            f'<noscript><ul>{noscript}</ul></noscript></section>'
            f'<div class="card opp-more"><h3>{TEXT["more_h"][i]}</h3><p>{more}</p><p><a class="btn s" href="{h("counseling/")}">{TEXT["contact"][i]}</a></p></div>'
            f'<p class="note">{TEXT["foot"][i]}</p><script>{js}</script>')


JS = r"""(function(){var D=__DATA__,U=D.ui,$=function(i){return document.getElementById(i)};
var cat='all',gr=0,free=false,past=false;
function e(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function P(s){var a=s.split('-');return new Date(+a[0],a[1]-1,+(a[2]||1))}
var now=new Date(),today=new Date(now.getFullYear(),now.getMonth(),now.getDate());
function diff(d){return Math.round((P(d)-today)/864e5)}
function fmt(d){var x=P(d);return x.getDate()+' '+U.months[x.getMonth()]+' '+x.getFullYear()}
function st(x){if(x.d&&diff(x.d)<0)return'closed';if(x.o&&diff(x.o)>0)return'soon';if(x.d&&diff(x.d)<=14)return'closing';return x.d?'open':'always'}
function gtxt(g){return g.length==1?U.gn.replace('{n}',g[0]):U.gr.replace('{a}',g[0]).replace('{b}',g[g.length-1])}
function vis(x){return(cat=='all'||x.c==cat)&&(!gr||x.g.indexOf(gr)>-1)&&(!free||x.cost=='free')&&(past||st(x)!='closed')}
var ORD={closing:0,open:1,soon:2,always:3,closed:4};
function key(x){return x.d||x.o||'9999'}
function ics(x){var p=function(n){return(n<10?'0':'')+n},d8=function(s){return s.replace(/-/g,'')},nx=function(s){var y=P(s);y.setDate(y.getDate()+1);return y.getFullYear()+p(y.getMonth()+1)+p(y.getDate())},cl=function(s){return s.replace(/[,;\\]/g,' ').replace(/\n/g,' ')};
var d=x.d||x.o,t=(x.s=='e'?'('+U.est+') ':'')+U.dl+': '+x.t;
var o=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//kegeyliqm.uz//opportunities//EN','BEGIN:VEVENT','UID:opp-'+x.id+'@kegeyliqm.uz','DTSTAMP:'+now.getFullYear()+p(now.getMonth()+1)+p(now.getDate())+'T000000Z','DTSTART;VALUE=DATE:'+d8(d),'DTEND;VALUE=DATE:'+nx(d),'SUMMARY:'+cl(t),'DESCRIPTION:'+cl(x.n)+' '+x.u,'URL:'+x.u,
'BEGIN:VALARM','TRIGGER:-P7D','ACTION:DISPLAY','DESCRIPTION:'+cl(t),'END:VALARM','BEGIN:VALARM','TRIGGER:-P1D','ACTION:DISPLAY','DESCRIPTION:'+cl(t),'END:VALARM','END:VEVENT','END:VCALENDAR'];
var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([o.join('\r\n')],{type:'text/calendar'}));a.download='kegeyli-'+x.id+'.ics';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500)}
function when(x,s){var est=x.s=='e'?' <i>('+U.est+')</i>':'',h='';
 if(s=='soon')h+='<span>'+U.opens+': <b>'+fmt(x.o)+'</b>'+est+' · '+U['in'].replace('{n}',diff(x.o))+'</span>';
 if(x.d){var n=diff(x.d);h+='<span>'+U.dl+': <b>'+fmt(x.d)+'</b>'+est+(n>0&&s!='soon'?' · <b class="opp-left">'+U.left.replace('{n}',n)+'</b>':n==0?' · <b class="opp-left">'+U.today+'</b>':'')+'</span>'}
 else if(s!='always')h+='<span>'+U.dl+': '+U.tba+'</span>';
 return h}
function card(x){var s=st(x),c=D.cats.filter(function(k){return k[0]==x.c})[0],isNew=diff(x.a)>=-14;
 return'<article class="opp-c s-'+s+'" id="'+e(x.id)+'"><div class="opp-h"><span class="opp-f" aria-hidden="true">'+x.f+'</span><div><h3>'+e(x.t)+'</h3><p class="opp-org">'+e(x.org)+' · '+c[1]+' '+e(c[2])+'</p></div></div>'
 +'<div class="opp-tags"><span class="opp-t st-'+s+'">'+U[s]+'</span><span class="opp-t c-'+x.cost+'">'+U[x.cost]+'</span><span class="opp-t">'+gtxt(x.g)+'</span>'+(isNew?'<span class="opp-t nw">'+U['new']+'</span>':'')+'</div>'
 +'<p class="opp-n">'+e(x.n)+'</p><p class="opp-who"><b>'+U.who+':</b> '+e(x.who)+'</p><p class="opp-w">'+when(x,s)+'</p>'
 +'<div class="opp-a"><a class="btn p" href="'+e(x.u)+'" rel="noopener" target="_blank">'+U.go+'</a>'+(x.loc?'<a class="fc" href="'+e(x.loc)+'">'+U.help+'</a>':'')
 +((x.d||x.o)&&s!='closed'?'<button type="button" class="fc" data-a="cal" data-id="'+e(x.id)+'">📅 '+U.cal+'</button>':'')+'<button type="button" class="fc" data-a="sh" data-id="'+e(x.id)+'">'+U.share+'</button></div></article>'}
function top(){var up=D.items.filter(function(x){return x.d&&diff(x.d)>=0&&(!gr||x.g.indexOf(gr)>-1)}).sort(function(a,b){return a.d<b.d?-1:1}).slice(0,3);
 $('oppTop').innerHTML=up.length?'<h2 class="opp-th">'+U.next+'</h2><div class="opp-top">'+up.map(function(x){var n=diff(x.d);return'<a class="opp-tc" href="#'+e(x.id)+'"><b>'+n+'</b><small>'+U.left.replace('{n}','').trim()+'</small><span>'+x.f+' '+e(x.t)+'</span></a>'}).join('')+'</div>':''}
function render(){var L=D.items.filter(vis).sort(function(a,b){return ORD[st(a)]-ORD[st(b)]||(key(a)<key(b)?-1:key(a)>key(b)?1:0)});
 $('oppN').textContent=U.found.replace('{n}',L.length);$('oppList').innerHTML=L.length?L.map(card).join(''):'<p class="opp-empty">'+U.nothing+'</p>';top()}
function chips(){var n=function(k){return D.items.filter(function(x){return(k=='all'||x.c==k)&&st(x)!='closed'}).length};
 $('oppCat').innerHTML=[['all','',U.all]].concat(D.cats).map(function(k){return'<button type="button" class="fc'+(k[0]==cat?' on':'')+'" data-v="'+k[0]+'" aria-pressed="'+(k[0]==cat)+'">'+(k[1]?k[1]+' ':'')+e(k[2])+' <small>'+n(k[0])+'</small></button>'}).join('');
 $('oppG').innerHTML=[0,8,9,10,11].map(function(g){return'<button type="button" class="fc'+(g==gr?' on':'')+'" data-g="'+g+'" aria-pressed="'+(g==gr)+'">'+(g?U.gn.replace('{n}',g):U.anyg)+'</button>'}).join('')}
function remember(){try{localStorage.setItem('oppGrade',String(gr))}catch(_){}}
try{gr=+(localStorage.getItem('oppGrade')||0)||0}catch(_){}
$('oppCat').addEventListener('click',function(ev){var b=ev.target.closest('.fc');if(!b)return;cat=b.dataset.v;chips();render()});
$('oppG').addEventListener('click',function(ev){var b=ev.target.closest('.fc');if(!b)return;gr=+b.dataset.g;remember();chips();render()});
$('oppFree').addEventListener('change',function(){free=this.checked;render()});
$('oppPast').addEventListener('change',function(){past=this.checked;chips();render()});
$('oppList').addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;var x=D.items.filter(function(y){return y.id==b.dataset.id})[0];if(!x)return;
 if(b.dataset.a=='cal')ics(x);else{var url=location.origin+location.pathname+'#'+x.id;if(navigator.share)navigator.share({title:x.t,url:url}).catch(function(){});
 else if(navigator.clipboard)navigator.clipboard.writeText(url).then(function(){b.textContent=U.copied})}});
chips();render();
if(location.hash){var t=document.getElementById(location.hash.slice(1));if(t&&t.classList.contains('opp-c')){t.classList.add('hl');t.scrollIntoView()}else if(location.hash.length>1){past=true;gr=0;cat='all';$('oppPast').checked=true;chips();render();t=document.getElementById(location.hash.slice(1));if(t){t.classList.add('hl');t.scrollIntoView()}}}
})();"""
