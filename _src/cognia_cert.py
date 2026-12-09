# "Cognia certification in detail" (cognia/certification/), 4 languages.
# Sources: cognia.org/certification, cognia.org/stem-certification, "Performance Standards for STEM" (2022).
# Honest status: the school is only STUDYING this option.
SUB = "cognia/certification/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Cognia sertifikaciyası", "Cognia certification", "Cognia sertifikatsiyasi", "Сертификация Cognia")
DESC = L("Cognia sertifikaciyası tolıq: akkreditaciyadan parqı, sertifikaciya túrleri hám mektebimizge eń sáykes keletuǵın STEM sertifikaciyası.",
         "Cognia certification in detail: how it differs from accreditation, the types of certification, and STEM Certification — the best fit for our school.",
         "Cognia sertifikatsiyasi batafsil: akkreditatsiyadan farqi, sertifikatsiya turlari va maktabimizga eng mos STEM sertifikatsiyasi.",
         "Подробно о сертификации Cognia: чем она отличается от аккредитации, виды сертификации и STEM-сертификация — лучший выбор для нашей школы.")

T = {
 "badge": L("Úyrenilmekte", "Being explored", "O‘rganilmoqda", "Изучается"),
 "hero_h": L("Cognia sertifikaciyası — arnawlı baǵdarlar ushın sapa belgisi", "Cognia certification — a quality mark for a specific focus", "Cognia sertifikatsiyasi — muayyan yo‘nalish uchun sifat belgisi", "Сертификация Cognia — знак качества для конкретного направления"),
 "hero_p": L("Akkreditaciya pútkil mekteptiń sapasın bahalaydı. Sertifikaciya bolsa mekteptiń belgili bir baǵdarın — mısalı, STEM bilimlendiriwin — tereń tekseredi.",
             "Accreditation looks at the quality of the whole school. Certification looks deeply at one focus area of the school — for example, STEM education.",
             "Akkreditatsiya butun maktab sifatini baholaydi. Sertifikatsiya esa maktabning muayyan yo‘nalishini — masalan, STEM ta’limini — chuqur tekshiradi.",
             "Аккредитация оценивает качество всей школы. Сертификация глубоко проверяет одно направление — например, STEM-образование."),
 "honest": L("Mektebimiz házir bul múmkinshilikti úyrenip atır — sertifikaciya ele alınǵan joq.", "Our school is currently exploring this option — no certification has been earned yet.", "Maktabimiz hozir bu imkoniyatni o‘rganmoqda — sertifikatsiya hali olinmagan.", "Наша школа сейчас изучает эту возможность — сертификация пока не получена."),
 "cmp_h": L("Akkreditaciya hám sertifikaciya: parqı nede?", "Accreditation vs certification", "Akkreditatsiya va sertifikatsiya: farqi nimada?", "Аккредитация и сертификация: в чём разница?"),
 "c_what": L("Neni bahalaydı", "What it evaluates", "Nimani baholaydi", "Что оценивает"),
 "c_who": L("Kimler ushın", "Who it is for", "Kimlar uchun", "Для кого"),
 "c_term": L("Múddeti", "Term", "Muddati", "Срок"),
 "c_result": L("Nátiyje", "Result", "Natija", "Результат"),
 "acc": L("Akkreditaciya", "Accreditation", "Akkreditatsiya", "Аккредитация"),
 "cert": L("Sertifikaciya", "Certification", "Sertifikatsiya", "Сертификация"),
 "types_h": L("Cognia sertifikaciyasınıń túrleri", "Types of Cognia certification", "Cognia sertifikatsiyasi turlari", "Виды сертификации Cognia"),
 "fit": L("Bizge eń sáykes", "Best fit for us", "Bizga eng mos", "Лучше всего подходит"),
 "maybe": L("Keleshekte", "Possible later", "Kelajakda", "Возможно позже"),
 "nofit": L("Bizge sáykes emes", "Not for us", "Bizga mos emas", "Нам не подходит"),
 "stem_h": L("STEM sertifikaciyası — tolıǵıraq", "STEM Certification in detail", "STEM sertifikatsiyasi — batafsil", "STEM-сертификация подробно"),
 "stem_p": L("Mektebimiz anıq hám tábiyiy pánlerge qánigelestirilgen, sonlıqtan STEM sertifikaciyası biz ushın eń tábiyiy tańlaw. Cognia ekspertleri (sonıń ishinde STEM pánleri boyınsha qánigeler) mekteptiń STEM úyreniw ortalıǵın 10 standart boyınsha bahalaydı.",
             "Our school specialises in exact and natural sciences, so STEM Certification is the most natural choice for us. Cognia evaluators — including specialists in STEM subjects — assess the school’s STEM learning environment against 10 standards.",
             "Maktabimiz aniq va tabiiy fanlarga ixtisoslashgan, shuning uchun STEM sertifikatsiyasi biz uchun eng tabiiy tanlov. Cognia ekspertlari (jumladan STEM fanlari bo‘yicha mutaxassislar) maktabning STEM ta’lim muhitini 10 ta standart bo‘yicha baholaydi.",
             "Наша школа специализируется на точных и естественных науках, поэтому STEM-сертификация — самый естественный выбор. Эксперты Cognia, включая специалистов по STEM-предметам, оценивают STEM-среду школы по 10 стандартам."),
 "std_h": L("10 STEM standartı", "The 10 STEM standards", "10 ta STEM standarti", "10 стандартов STEM"),
 "have": L("Bizde bar", "What we already have", "Bizda bor", "Что у нас уже есть"),
 "keys_h": L("Sapalı STEM baǵdarlamasınıń 4 belgisi", "4 keys to a quality STEM programme", "Sifatli STEM dasturining 4 belgisi", "4 признака качественной STEM-программы"),
 "proc_h": L("Sertifikaciya qalay ótedi?", "How does certification work?", "Sertifikatsiya qanday o‘tadi?", "Как проходит сертификация?"),
 "mean_h": L("Bul biz ushın neni ańlatadı?", "What would it mean for us?", "Bu biz uchun nimani anglatadi?", "Что это значит для нас?"),
 "facts_h": L("Tiykarǵı faktler", "Key facts", "Asosiy faktlar", "Ключевые факты"),
 "back": L("Akkreditaciya beti", "Accreditation page", "Akkreditatsiya sahifasi", "Страница об аккредитации"),
 "src": L("Derekler: Cognia rásmiy saytı hám «Performance Standards for STEM» (2022). Qısqasha ózimizdiń sózlerimiz benen berildi.",
          "Sources: Cognia’s official website and “Performance Standards for STEM” (2022), summarised in our own words.",
          "Manbalar: Cognia rasmiy sayti va «Performance Standards for STEM» (2022), o‘z so‘zlarimiz bilan qisqacha berildi.",
          "Источники: официальный сайт Cognia и «Performance Standards for STEM» (2022), кратко своими словами."),
}

CMP = [  # row label key, accreditation, certification
 ("c_what", L("Pútkil mekteptiń sapası hám rawajlanıwı", "Quality and improvement of the whole school", "Butun maktab sifati va rivojlanishi", "Качество и развитие всей школы"),
            L("Bir baǵdar: STEM, kompetenciyaǵa tiykarlanǵan bilim, basqarıw hám t.b.", "One focus: STEM, competency-based learning, governance, etc.", "Bir yo‘nalish: STEM, kompetensiyaga asoslangan ta’lim, boshqaruv va h.k.", "Одно направление: STEM, компетентностное обучение, управление и др.")),
 ("c_who", L("Mektepler hám mektep sistemaları", "Schools and school systems", "Maktablar va maktab tizimlari", "Школы и школьные системы"),
           L("Akkreditaciyalanǵan yamasa akkreditaciyaǵa umtılatuǵın mekteplar", "Accredited schools and schools working towards accreditation", "Akkreditatsiyalangan yoki akkreditatsiyaga intilayotgan maktablar", "Аккредитованные школы и школы на пути к аккредитации")),
 ("c_term", L("Bir neshe jıl, úzliksiz rawajlanıw menen", "Several years, with continuous improvement", "Bir necha yil, uzluksiz rivojlanish bilan", "Несколько лет, с постоянным развитием"),
            L("6 jıl, keyin qayta kórip shıǵıw", "6 years, then a renewal review", "6 yil, so‘ng qayta ko‘rib chiqish", "6 лет, затем повторная проверка")),
 ("c_result", L("Mektep «akkreditaciyalanǵan» dep tán alınadı", "The school is recognised as “accredited”", "Maktab «akkreditatsiyalangan» deb tan olinadi", "Школа признаётся «аккредитованной»"),
              L("Mektep sol baǵdarda «sertifikatlanǵan» dep tán alınadı", "The school is recognised as “certified” in that area", "Maktab o‘sha yo‘nalishda «sertifikatlangan» deb tan olinadi", "Школа признаётся «сертифицированной» в этом направлении")),
]

TYPES = [  # fit: 2 best, 1 later, 0 not for us; icon; name; text
 (2, "🔬", L("STEM sertifikaciyası", "STEM Certification", "STEM sertifikatsiyasi", "STEM-сертификация"),
  L("Mekteptiń ilim, texnologiya, injeneriya hám matematika boyınsha úyreniw ortalıǵın bahalaydı.", "Evaluates the school’s learning environment in science, technology, engineering and mathematics.", "Maktabning fan, texnologiya, muhandislik va matematika bo‘yicha ta’lim muhitini baholaydi.", "Оценивает учебную среду школы в науке, технологиях, инженерии и математике.")),
 (1, "🏛️", L("Basqarıw sertifikaciyası", "Board Governance Certification", "Boshqaruv sertifikatsiyasi", "Сертификация управления"),
  L("Mektep basqarıw organınıń (keńestiń) jumısı hám qarar qabıllawın bahalaydı.", "Evaluates how the school’s governing board works and makes decisions.", "Maktab boshqaruv organining (kengashning) ishi va qaror qabul qilishini baholaydi.", "Оценивает работу и принятие решений управляющего совета школы.")),
 (1, "🎯", L("Kompetenciyaǵa tiykarlanǵan bilim (CBE)", "Competency-Based Education (CBE)", "Kompetensiyaga asoslangan ta’lim (CBE)", "Компетентностное обучение (CBE)"),
  L("Oqıwshılar óz tempinde alǵa jılısıp, bilimin is júzinde kórsetetuǵın baǵdarlamalar ushın.", "For programmes where students progress at their own pace and show mastery in practice.", "O‘quvchilar o‘z sur’atida oldinga siljib, bilimini amalda ko‘rsatadigan dasturlar uchun.", "Для программ, где ученики продвигаются в своём темпе и показывают освоение на практике.")),
 (0, "🇺🇸", L("Amerika mektebi sertifikaciyası", "American School Certification", "Amerika maktabi sertifikatsiyasi", "Сертификация «Американская школа»"),
  L("AQSh oqıw baǵdarlaması menen isleytuǵın shet eldegi mektepler ushın. Biz mámleketlik baǵdarlama boyınsha oqıtamız.", "For schools abroad that teach a US curriculum. We follow the national curriculum.", "AQSh o‘quv dasturi bilan ishlaydigan xorijiy maktablar uchun. Biz davlat dasturi bo‘yicha o‘qitamiz.", "Для зарубежных школ с американской программой. Мы работаем по государственной программе.")),
 (0, "🧸", L("Mektepke shekemgi STEM", "Early Learning STEM", "Maktabgacha STEM", "STEM для дошкольного обучения"),
  L("Balalar baqshaları hám erte bilimlendiriw ushın.", "For kindergartens and early learning.", "Bolalar bog‘chalari va erta ta’lim uchun.", "Для детских садов и раннего обучения.")),
 (0, "🧩", L("STEM provayder hám arnawlı bilimlendiriw", "STEM Provider and Special Education", "STEM provayder va maxsus ta’lim", "STEM-провайдеры и специальное образование"),
  L("STEM xızmetlerin usınatuǵın shólkemler hám arnawlı bilimlendiriw baǵdarlamaları ushın.", "For organisations that provide STEM services and for special education programmes.", "STEM xizmatlarini taklif qiluvchi tashkilotlar va maxsus ta’lim dasturlari uchun.", "Для организаций, предоставляющих STEM-услуги, и программ специального образования.")),
]

STD = [  # standard (paraphrased), what we already have (or None)
 (L("Oqıwshılar barlıq STEM pánlerin biriktiretuǵın, izertlew hám injenerlik processlerine tiykarlanǵan sabaqlarda oqıydı.", "Learners take part in STEM learning that brings all STEM subjects together and focuses on STEM processes and practices.", "O‘quvchilar barcha STEM fanlarini birlashtiradigan, jarayon va amaliyotlarga tayangan darslarda o‘qiydi.", "Ученики участвуют в STEM-обучении, объединяющем все STEM-предметы и сосредоточенном на STEM-процессах и практиках."),
  L("Matematika, fizika, ximiya, biologiya, informatika hám robototexnika", "Mathematics, physics, chemistry, biology, computer science and robotics", "Matematika, fizika, kimyo, biologiya, informatika va robototexnika", "Математика, физика, химия, биология, информатика и робототехника")),
 (L("Muǵallimler tán alınǵan standartlarǵa sáykes, pánler aralıq sapalı STEM baǵdarlamasın alıp baradı.", "Teachers deliver a high-quality STEM curriculum aligned to recognised standards and organised across subjects.", "O‘qituvchilar tan olingan standartlarga mos, fanlararo sifatli STEM dasturini olib boradi.", "Учителя ведут качественную STEM-программу по признанным стандартам с междисциплинарной структурой."),
  L("Anıq hám tábiyiy pánler boyınsha tereńletilgen baǵdarlama", "Advanced curriculum in exact and natural sciences", "Aniq va tabiiy fanlar bo‘yicha chuqurlashtirilgan dastur", "Углублённая программа по точным и естественным наукам")),
 (L("Muǵallimler hám basshılar STEM boyınsha turaqlı kásiplik rawajlanıwdan ótedi.", "Teachers and leaders take part in ongoing STEM-specific professional learning.", "O‘qituvchilar va rahbarlar STEM bo‘yicha doimiy kasbiy rivojlanishdan o‘tadi.", "Учителя и руководители регулярно повышают квалификацию в области STEM."),
  L("Hár shembi kásiplik rawajlanıw seminarları", "Saturday professional development seminars", "Har shanba kasbiy rivojlanish seminarlari", "Субботние семинары профессионального развития")),
 (L("Basshılar STEM-di qollap-quwatlaw ushın sheriklik tarmaǵın dúzedi.", "Leaders build a network of community partners to support and sustain STEM.", "Rahbarlar STEMni qo‘llab-quvvatlash uchun hamkorlar tarmog‘ini tuzadi.", "Руководство выстраивает сеть партнёров для поддержки STEM."),
  L("Sheriklerimiz: universitetler, British Council, Agentlik", "Our partners: universities, the British Council and the Agency", "Hamkorlarimiz: universitetlar, British Council, Agentlik", "Наши партнёры: университеты, British Council, Агентство")),
 (L("STEM boyınsha maǵlıwmatlar barlıq qatnasıwshılarǵa turaqlı ashıq.", "Information about STEM work is regularly available to everyone involved.", "STEM bo‘yicha ma’lumotlar barcha ishtirokchilarga doimiy ochiq.", "Информация о STEM-работе регулярно доступна всем участникам."),
  L("Usı sayt: nátiyjeler, olimpiadalar hám jańalıqlar", "This website: results, olympiads and news", "Ushbu sayt: natijalar, olimpiadalar va yangiliklar", "Этот сайт: результаты, олимпиады и новости")),
 (L("Oqıwshılar uzaq múddetli temalar boyınsha birge haqıyqıy izertlew júrgizedi.", "Learners work together on real inquiry in extended units of study.", "O‘quvchilar uzoq muddatli mavzular bo‘yicha birgalikda haqiqiy tadqiqot olib boradi.", "Ученики вместе ведут настоящие исследования в рамках длительных тем."),
  L("«Jas akademikler» klubı hám The Junior Academy joybarı", "Young Academicians club and The Junior Academy project", "«Yosh akademiklar» klubi va The Junior Academy loyihasi", "Клуб «Юные академики» и проект The Junior Academy")),
 (L("Oqıwshılar óz oqıwın kóbinese ózleri basqaradı, muǵallim baǵdar beredi.", "Learners direct much of their own STEM learning, guided by teachers.", "O‘quvchilar o‘z ta’limini ko‘proq o‘zlari boshqaradi, o‘qituvchi yo‘naltiradi.", "Ученики во многом сами управляют своим обучением, учитель направляет."),
  None),
 (L("Sabaqtan tıs STEM múmkinshilikleriniń anıq dúzilisi bar.", "Learners have a structured set of in-school and out-of-school opportunities to extend STEM.", "Darsdan tashqari STEM imkoniyatlarining aniq tizimi bor.", "Есть чёткая система внеурочных STEM-возможностей."),
  L("Olimpiada toparları, IAAC, yazǵı lagerler, klublar", "Olympiad groups, IAAC, summer camps and clubs", "Olimpiada guruhlari, IAAC, yozgi lagerlar, to‘garaklar", "Олимпиадные группы, IAAC, летние лагеря, клубы")),
 (L("Oqıwshılar bilimin ámeliy tapsırmalar arqalı kórsetedi hám ózin bahalawdı úyrenedi.", "Learners show their learning through performance-based tasks and learn to assess themselves.", "O‘quvchilar bilimini amaliy topshiriqlar orqali ko‘rsatadi va o‘zini baholashni o‘rganadi.", "Ученики показывают знания через практические задания и учатся самооценке."),
  None),
 (L("Oqıwshılardıń STEM sawatlılıǵı olardı keyingi basqıshqa — universitet hám jumısqa tayarlaydı.", "Learners show STEM literacy that prepares them for the next level of study and work.", "O‘quvchilarning STEM savodxonligi ularni keyingi bosqichga — universitet va ishga tayyorlaydi.", "STEM-грамотность готовит учеников к следующему уровню — университету и работе."),
  L("Pitkeriwshilerdiń joqarı oqıw orınlarına kiriwi hám shet el usınısları", "Graduates’ university admissions and offers from abroad", "Bitiruvchilarning oliy o‘quv yurtlariga kirishi va xorijiy takliflar", "Поступление выпускников в вузы и предложения из-за рубежа")),
]

KEYS = [
 L("Mekteptiń kúndelikli turmısına tereń ensirilgen", "Deeply built into the life of the school", "Maktab hayotiga chuqur singdirilgan", "Глубоко встроена в жизнь школы"),
 L("Anıq kútiletuǵın nátiyjelerge baǵdarlanǵan", "Guided by clear learning outcomes", "Aniq kutilgan natijalarga yo‘naltirilgan", "Ориентирована на чёткие результаты"),
 L("Sabaq waqtında hám odan tıs birdey dawam etedi", "Continues within and beyond the school day", "Dars vaqtida ham, undan tashqarida ham davom etadi", "Продолжается и на уроках, и после них"),
 L("Bilimdi ámeliy kórsetiwge tiykarlanadı", "Centred on hands-on demonstrations of learning", "Bilimni amalda ko‘rsatishga asoslanadi", "Основана на практической демонстрации знаний"),
]

PROC = [
 (L("Cognia aǵzalıǵı", "Cognia membership", "Cognia a’zoligi", "Членство в Cognia"), L("Mektep Cognia tarmaǵına qosıladı hám qurallardan paydalanadı.", "The school joins the Cognia network and gets access to its tools.", "Maktab Cognia tarmog‘iga qo‘shiladi va vositalardan foydalanadi.", "Школа вступает в сеть Cognia и получает доступ к инструментам.")),
 (L("Óz-ózin bahalaw", "Self-study", "O‘z-o‘zini baholash", "Самооценка"), L("10 STEM standartı boyınsha mektep ózin bahalaydı hám dálil jıynaydı.", "The school rates itself against the 10 STEM standards and gathers evidence.", "Maktab 10 ta STEM standarti bo‘yicha o‘zini baholaydi va dalil yig‘adi.", "Школа оценивает себя по 10 стандартам и собирает доказательства.")),
 (L("Ekspertler tekseriwi", "Expert review", "Ekspertlar tekshiruvi", "Экспертная проверка"), L("STEM qánigeleri bar komanda sabaqlardı baqlaydı, oqıwshılar hám muǵallimler menen sóylesedi.", "A team including STEM specialists observes lessons and talks with students and teachers.", "STEM mutaxassislari bor jamoa darslarni kuzatadi, o‘quvchi va o‘qituvchilar bilan suhbatlashadi.", "Команда со STEM-специалистами посещает уроки и беседует с учениками и учителями.")),
 (L("Sheshim hám 6 jıllıq múddet", "Decision and 6-year term", "Qaror va 6 yillik muddat", "Решение и срок 6 лет"), L("Sertifikat 6 jılǵa beriledi; múddet sońında qayta tekseriw ótkeriledi.", "Certification is granted for 6 years; a renewal review takes place at the end.", "Sertifikat 6 yilga beriladi; muddat oxirida qayta tekshiruv o‘tkaziladi.", "Сертификат выдаётся на 6 лет; в конце проходит повторная проверка.")),
]

MEAN = [
 L("Oqıwshılar ushın — kóbirek joybarlar, laboratoriya jumısları hám pánler aralıq tapsırmalar", "For students — more projects, lab work and cross-subject tasks", "O‘quvchilar uchun — ko‘proq loyihalar, laboratoriya ishlari va fanlararo topshiriqlar", "Для учеников — больше проектов, лабораторных работ и межпредметных заданий"),
 L("Muǵallimler ushın — STEM boyınsha xalıqaralıq standartlar hám ekspertlerden pikir", "For teachers — international STEM standards and feedback from experts", "O‘qituvchilar uchun — STEM bo‘yicha xalqaro standartlar va ekspertlardan fikr", "Для учителей — международные STEM-стандарты и обратная связь от экспертов"),
 L("Mektep ushın — universitetler hám sheriklar aldında STEM sapasınıń sırttan tastıyıqlanıwı", "For the school — external proof of STEM quality for universities and partners", "Maktab uchun — universitetlar va hamkorlar oldida STEM sifatining tashqaridan tasdiqlanishi", "Для школы — внешнее подтверждение качества STEM для университетов и партнёров"),
]


def body(i, up, href, svg):
    rows = "".join(f'<tr><th>{T[k][i]}</th><td>{a[i]}</td><td>{c[i]}</td></tr>' for k, a, c in CMP)
    lab = {2: ("fit", "best"), 1: ("maybe", "later"), 0: ("nofit", "no")}
    types = "".join(f'<div class="card ccty {lab[f][1]}"><span class="ccem" aria-hidden="true">{em}</span><div><span class="cctag">{T[lab[f][0]][i]}</span>'
                    f'<h3>{n[i]}</h3><p>{p[i]}</p></div></div>' for f, em, n, p in TYPES)
    stds = "".join(f'<li><span class="ccn">{k + 1}</span><div><p>{s[i]}</p>' + (f'<small class="cchave">✓ {T["have"][i]}: {h[i]}</small>' if h else "") + '</div></li>'
                   for k, (s, h) in enumerate(STD))
    have = sum(1 for _, h in STD if h)
    keys = "".join(f'<li><span>{k + 1}</span>{x[i]}</li>' for k, x in enumerate(KEYS))
    proc = "".join(f'<li class="cgstep"><span class="cgn">{k + 1}</span><div><h3>{t[i]}</h3><p>{p[i]}</p></div></li>' for k, (t, p) in enumerate(PROC))
    mean = "".join(f'<li>{x[i]}</li>' for x in MEAN)
    facts = [("6", L("jıllıq múddet", "year term", "yillik muddat", "лет срок")), ("10", L("STEM standartı", "STEM standards", "STEM standarti", "стандартов STEM")),
             (f"{have}/10", L("standart boyınsha tájiriybemiz bar", "standards where we already have practice", "standart bo‘yicha tajribamiz bor", "стандартов, где у нас уже есть практика"))]
    facts = "".join(f'<div class="card anc"><b>{v}</b><span>{l[i]}</span></div>' for v, l in facts)
    return (f'<div class="cghero cchero"><div><span class="cgbadge">{T["badge"][i]}</span><h2>{T["hero_h"][i]}</h2><p>{T["hero_p"][i]}</p></div>'
            f'<div class="cgring" style="--p:{have * 10}"><b>{have}/10</b><small>STEM</small></div></div>'
            f'<p class="cgnote">{T["honest"][i]}</p>'
            f'<h2>{T["cmp_h"][i]}</h2><div class="tablewrap"><table class="cccmp"><thead><tr><th></th><th>{T["acc"][i]}</th><th>{T["cert"][i]}</th></tr></thead><tbody>{rows}</tbody></table></div>'
            f'<h2>{T["types_h"][i]}</h2><div class="cctypes">{types}</div>'
            f'<h2>{T["stem_h"][i]}</h2><p class="lead2">{T["stem_p"][i]}</p><div class="angrid">{facts}</div>'
            f'<h3 class="cch3">{T["std_h"][i]}</h3><ol class="ccstd">{stds}</ol>'
            f'<div class="actwo"><div class="card cckeys"><h3>{T["keys_h"][i]}</h3><ol>{keys}</ol></div>'
            f'<div class="card ccmean"><h3>{T["mean_h"][i]}</h3><ul>{mean}</ul></div></div>'
            f'<h2>{T["proc_h"][i]}</h2><ol class="cgsteps">{proc}</ol>' + all_certs(i) +
            f'<p class="note">{T["src"][i]}</p>'
            f'<p class="btns"><a class="btn p" href="{href("cognia/")}">← {T["back"][i]}</a> '
            f'<a class="btn s" href="https://www.cognia.org/stem-certification/" rel="noopener" target="_blank">cognia.org ↗</a></p>')

# ---------------- All certifications in detail ----------------
T.update({
 "all_h": L("Barlıq sertifikaciyalar tolıq", "Every certification in detail", "Barcha sertifikatsiyalar batafsil", "Все сертификации подробно"),
 "all_p": L("Hár bir kartochkanı basıp, standartları hám talapların kóriń.", "Tap a card to see its standards and requirements.", "Har bir kartochkani bosib, standart va talablarini ko‘ring.", "Нажмите на карточку, чтобы увидеть стандарты и требования."),
 "who": L("Kimler ushın", "Who it is for", "Kimlar uchun", "Для кого"),
 "stds": L("Standartlar / talaplar", "Standards / requirements", "Standartlar / talablar", "Стандарты / требования"),
 "acc_req": L("Akkreditaciya kerek pe?", "Accreditation needed?", "Akkreditatsiya kerakmi?", "Нужна ли аккредитация?"),
 "see_above": L("10 standart joqarıda berilgen.", "The 10 standards are listed above.", "10 ta standart yuqorida berilgan.", "10 стандартов приведены выше."),
 "faq_h": L("Kóp beriletuǵın sorawlar", "Frequently asked questions", "Ko‘p beriladigan savollar", "Частые вопросы"),
 "cost_h": L("Qárejetler haqqında", "About costs", "Xarajatlar haqida", "О стоимости"),
 "cost_p": L("Cognia saytında AQSh-tan tısqarıdaǵı mektepler ushın aǵzalıq bahası bir mekemege 3 000 AQSh dolları dep kórsetilgen; akkreditaciya hám sertifikaciya ushın qosımsha tólemler bar. Anıq baha Cognia menen kelisiledi. Oqıwshılar hám ata-analardan hesh qanday tólem alınbaydı.",
             "Cognia’s website lists membership at US$3,000 per institution for schools outside the US, with additional fees for accreditation and certification. The exact price is agreed with Cognia. Students and parents pay nothing.",
             "Cognia saytida AQShdan tashqaridagi maktablar uchun a’zolik narxi bir muassasaga 3 000 AQSh dollari deb ko‘rsatilgan; akkreditatsiya va sertifikatsiya uchun qo‘shimcha to‘lovlar bor. Aniq narx Cognia bilan kelishiladi. O‘quvchi va ota-onalardan hech qanday to‘lov olinmaydi.",
             "На сайте Cognia членство для школ за пределами США указано как 3 000 долларов США за учреждение; за аккредитацию и сертификацию взимается дополнительная плата. Точная цена согласуется с Cognia. Ученики и родители ничего не платят."),
})
YES, NO, BOTH = (L("Awa", "Yes", "Ha", "Да"), L("Yaq", "No", "Yo‘q", "Нет"),
                 L("Cognia derekleri hár túrli aytadı — Cognia menen anıqlaw kerek", "Cognia’s sources differ — to be confirmed with Cognia", "Cognia manbalari turlicha — Cognia bilan aniqlash kerak", "Источники Cognia расходятся — нужно уточнить у Cognia"))

CERTS = [  # key, emoji, name, what, who, accreditation-needed, list of standards (or None)
 ("stem", "🔬", L("STEM sertifikaciyası", "STEM Certification", "STEM sertifikatsiyasi", "STEM-сертификация"),
  L("Mektep STEM úyreniw ortalıǵın — integraciyalanǵan, izertlewge tiykarlanǵan hám ámeliy STEM bilimlendiriwin — qurǵanın bahalaydı.", "Evaluates whether the school has built a STEM learning environment — integrated, inquiry-based, hands-on STEM education.", "Maktab STEM ta’lim muhitini — integratsiyalashgan, tadqiqotga asoslangan va amaliy STEM ta’limini — qurganini baholaydi.", "Оценивает, создала ли школа STEM-среду — интегрированное, исследовательское, практическое STEM-обучение."),
  L("Baqshalar, mektepler, mektep sistemaları, joqarı oqıw orınları hám programmalar", "Early learning, K–12 schools and systems, postsecondary institutions and programmes", "Bog‘chalar, maktablar, maktab tizimlari, oliy o‘quv yurtlari va dasturlar", "Детские сады, школы, школьные системы, вузы и программы"),
  BOTH, None),
 ("cbe", "🎯", L("Kompetenciyaǵa tiykarlanǵan bilim (CBE)", "Competency-Based Education (CBE)", "Kompetensiyaga asoslangan ta’lim (CBE)", "Компетентностное обучение (CBE)"),
  L("Oqıwshınıń materialdı haqıyqatında meńgergenin ólsheytuǵın hám olardı joqarı oqıw orınlarına hám jumısqa tayarlaytuǵın baǵdarlamalardı bahalaydı.", "Evaluates programmes that measure whether learners have truly mastered content and prepare them for college and careers.", "O‘quvchi materialni haqiqatan o‘zlashtirganini o‘lchaydigan va ularni oliy ta’lim hamda ishga tayyorlaydigan dasturlarni baholaydi.", "Оценивает программы, которые измеряют реальное освоение материала и готовят к вузу и работе."),
  L("CBE modeli boyınsha isleytuǵın mektepler hám programmalar", "Schools and programmes using a competency-based model", "CBE modeli bo‘yicha ishlaydigan maktablar va dasturlar", "Школы и программы, работающие по компетентностной модели"),
  BOTH, [
   L("Basshılar hám muǵallimler CBE-ge izertlew, oqıtıw, xızmetkerlerdi tańlaw arqalı sadıq", "Leaders and staff commit to CBE through research, training, hiring and leadership support", "Rahbar va o‘qituvchilar CBEga tadqiqot, o‘qitish, xodim tanlash orqali sodiq", "Руководство и учителя привержены CBE через исследования, обучение, подбор кадров"),
   L("Basshılar CBE-ni hár dárejede qollaytuǵın dúzilislerdi saqlaydı", "Leaders keep structures that support CBE at every level", "Rahbarlar CBEni har darajada qo‘llab-quvvatlovchi tuzilmalarni saqlaydi", "Руководство поддерживает структуры CBE на всех уровнях"),
   L("Bilim, kónlikpe hám qásiyetler boyınsha anıq, ólshenetuǵın talaplar", "Clear, measurable expectations for knowledge, skills and dispositions", "Bilim, ko‘nikma va fazilatlar bo‘yicha aniq, o‘lchanadigan talablar", "Чёткие измеримые ожидания по знаниям, навыкам и качествам"),
   L("Oqıwshılar óz oqıwı boyınsha áhmiyetli sheshimlerge qatnasadı", "Learners have a real say in key decisions about their learning", "O‘quvchilar o‘z ta’limi bo‘yicha muhim qarorlarda ishtirok etadi", "Ученики участвуют в ключевых решениях о своём обучении"),
   L("Oqıwshılar hár túrli jollar menen hám óz tempinde alǵa jılısadı", "Learners progress through multiple pathways and at varied paces", "O‘quvchilar turli yo‘llar bilan va o‘z sur’atida oldinga siljiydi", "Ученики продвигаются разными путями и в своём темпе"),
   L("Hár bir oqıwshı óz mútajlıǵına say waqtında járdem aladı", "Each learner gets timely support matched to their needs", "Har bir o‘quvchi ehtiyojiga mos o‘z vaqtida yordam oladi", "Каждый ученик своевременно получает поддержку по потребностям"),
   L("Bahalaw — oqıwshını kúshlendiretuǵın, paydalı pikir beretuǵın process", "Assessment is a positive process that gives timely, useful feedback", "Baholash — o‘quvchini kuchlantiruvchi, foydali fikr beruvchi jarayon", "Оценивание — позитивный процесс с полезной обратной связью"),
   L("Oqıwshılar kompetenciyalardı meńgeriw arqalı ósiwin kórsetedi", "Learners show progress by mastering competencies", "O‘quvchilar kompetensiyalarni o‘zlashtirish orqali o‘sishini ko‘rsatadi", "Ученики показывают рост через освоение компетенций")]),
 ("board", "🏛️", L("Basqarıw keńesi sertifikaciyası", "Board Governance Certification", "Boshqaruv kengashi sertifikatsiyasi", "Сертификация управляющего совета"),
  L("Mektep keńesiniń nátiyjeliligin bahalaydı. Process óz-ózin bahalaw, keńes májilisine qatnasıwdı qosatuǵın sırttan tekseriw hám pikir alıwdan ibarat.", "Evaluates how effective the school board is. The process is a self-assessment, an external review including observing a board meeting, then feedback.", "Maktab kengashining samaradorligini baholaydi. Jarayon o‘z-o‘zini baholash, kengash yig‘ilishini kuzatishni o‘z ichiga olgan tashqi tekshiruv va fikr-mulohazadan iborat.", "Оценивает эффективность школьного совета: самооценка, внешняя проверка с наблюдением заседания совета и обратная связь."),
  L("Mámleketlik, jeke hám charter mekteplerdiń keńesleri", "Boards of public, private and charter schools", "Davlat, xususiy va charter maktablar kengashlari", "Советы государственных, частных и чартерных школ"),
  NO, [
   L("Toparlıq jumıs: keńes aǵzaları ózara, xızmetkerler hám jámiyet penen jaqsı isleydi", "Teamwork: members work well together, with staff and the community", "Jamoaviy ish: a’zolar o‘zaro, xodimlar va jamoatchilik bilan yaxshi ishlaydi", "Командная работа: члены совета сотрудничают между собой, с персоналом и сообществом"),
   L("Hadallıq: keńes etikalı is júrgizedi", "Integrity: the board acts ethically", "Halollik: kengash axloqiy ish yuritadi", "Честность: совет действует этично"),
   L("Strategiyalıq maqsetler jámiyet penen birge belgilenedi", "Long-term goals are set with leaders and the community", "Strategik maqsadlar jamoatchilik bilan birga belgilanadi", "Стратегические цели ставятся вместе с руководством и сообществом"),
   L("Óz jumısın anıq kriteriyler boyınsha bahalaydı", "The board evaluates its own performance against criteria", "O‘z ishini aniq mezonlar bo‘yicha baholaydi", "Совет оценивает свою работу по критериям"),
   L("Rejelestiriw hám resurslardı aqılǵa say paydalanıw", "Good planning and wise use of resources", "Rejalashtirish va resurslardan oqilona foydalanish", "Планирование и разумное использование ресурсов"),
   L("Qaǵıydalardı dúziw, kórip shıǵıw hám jańalaw", "Creating, reviewing and updating policies", "Qoidalarni ishlab chiqish, ko‘rib chiqish va yangilash", "Разработка, пересмотр и обновление правил"),
   L("Jámiyet penen baylanıs hám pikirlerdi qabıl etiw", "Engaging the community and welcoming feedback", "Jamoatchilik bilan aloqa va fikrlarni qabul qilish", "Связь с сообществом и приём отзывов"),
   L("Keńes aǵzalarınıń turaqlı oqıwı", "Ongoing training for board members", "Kengash a’zolarining doimiy o‘qishi", "Постоянное обучение членов совета"),
   L("Sheriklik hám mektepti qollap-quwatlaw", "Partnerships and advocacy for the school", "Hamkorlik va maktabni qo‘llab-quvvatlash", "Партнёрства и поддержка школы"),
   L("Oqıwshılar maǵlıwmatlarına tiykarlanǵan sheshimler", "Decisions based on learner data", "O‘quvchilar ma’lumotlariga asoslangan qarorlar", "Решения на основе данных об учениках")]),
 ("american", "🇺🇸", L("Amerika mektebi sertifikaciyası", "American School Certification", "Amerika maktabi sertifikatsiyasi", "Сертификация «Американская школа»"),
  L("AQSh stilindegi bilim beretuǵın shet el mektepleri ushın tańlamalı tán alıw (2025-jıldan).", "A selective recognition (since 2025) for schools abroad that provide an American-style education.", "AQSh uslubidagi ta’lim beradigan xorijiy maktablar uchun tanlab beriladigan e’tirof (2025-yildan).", "Избирательное признание (с 2025 г.) для зарубежных школ с образованием американского типа."),
  L("AQSh-tan tısqarıdaǵı, AQSh oqıw baǵdarlaması menen inglis tilinde oqıtatuǵın mektepler", "Schools outside the US teaching a US-style curriculum in English", "AQShdan tashqarida, AQSh dasturi bo‘yicha ingliz tilida o‘qitadigan maktablar", "Школы вне США с американской программой на английском языке"),
  BOTH, [
   L("Amerika stilindegi bilimlendiriw filosofiyası", "An American-style educational philosophy", "Amerika uslubidagi ta’lim falsafasi", "Образовательная философия американского типа"),
   L("Xızmetkerlerdiń úzliksiz kásiplik rawajlanıwı", "Continuous professional development for staff", "Xodimlarning uzluksiz kasbiy rivojlanishi", "Постоянное профессиональное развитие персонала"),
   L("Xalıqaralıq bilimlendiriw tarmaqlarına aǵzalıq", "Membership in international education networks", "Xalqaro ta’lim tarmoqlariga a’zolik", "Членство в международных образовательных сетях"),
   L("Basshılardıń magistr hám onnan joqarı dárejesi", "Leaders with graduate-level degrees", "Rahbarlarning magistr va undan yuqori darajasi", "Руководители со степенью магистра и выше"),
   L("Xızmetkerler hám oqıwshılardıń inglis tilin biliwi", "English proficiency of staff and students", "Xodimlar va o‘quvchilarning ingliz tilini bilishi", "Владение английским у персонала и учеников"),
   L("AQSh úlgisindegi tolıq oqıw baǵdarlaması", "A full curriculum modelled on US approaches", "AQSh namunasidagi to‘liq o‘quv dasturi", "Полная программа по американской модели"),
   L("Joqarı oqıw orınlarına hám kásipke tayarlıq", "Focus on college and career readiness", "Oliy ta’lim va kasbga tayyorgarlik", "Подготовка к вузу и карьере"),
   L("Inglis tilindegi isenimli bahalaw", "Valid, reliable assessments in English", "Ingliz tilidagi ishonchli baholash", "Надёжное оценивание на английском языке")]),
 ("early", "🧸", L("Mektepke shekemgi STEM", "Early Learning STEM", "Maktabgacha STEM", "STEM для раннего обучения"),
  L("Kishkene balalar ushın integraciyalanǵan, oyın hám izertlewge tiykarlanǵan STEM baǵdarlamaların bahalaydı.", "Evaluates integrated, play- and inquiry-based STEM programmes for young children.", "Kichik bolalar uchun integratsiyalashgan, o‘yin va tadqiqotga asoslangan STEM dasturlarini baholaydi.", "Оценивает интегрированные STEM-программы для малышей, основанные на игре и исследовании."),
  L("Balalar baqshaları hám erte bilimlendiriw orayları", "Kindergartens and early learning centres", "Bolalar bog‘chalari va erta ta’lim markazlari", "Детские сады и центры раннего развития"),
  BOTH, None),
 ("provider", "🧩", L("STEM provayder sertifikaciyası", "STEM Provider Certification", "STEM provayder sertifikatsiyasi", "Сертификация STEM-провайдеров"),
  L("STEM baǵdarlamaların usınatuǵın shólkemlerdi tórt baǵdar boyınsha bahalaydı: STEM jolı, STEM úyreniw, STEM baylanısları hám baǵdarlama nátiyjeliligi.", "Evaluates organisations that provide STEM programmes in four areas: STEM pipeline, STEM learning, STEM connections and programme efficacy.", "STEM dasturlarini taklif etuvchi tashkilotlarni to‘rt yo‘nalishda baholaydi: STEM yo‘li, STEM ta’limi, STEM aloqalari va dastur samaradorligi.", "Оценивает организации-поставщики STEM-программ по четырём областям: STEM-путь, STEM-обучение, STEM-связи и эффективность программы."),
  L("Mektepler emes, STEM xızmetlerin usınatuǵın kompaniyalar hám shólkemler", "Companies and organisations that provide STEM services (not schools)", "Maktablar emas, STEM xizmatlarini taklif qiluvchi kompaniya va tashkilotlar", "Компании и организации, оказывающие STEM-услуги (не школы)"),
  YES, None),
 ("sen", "💙", L("Arnawlı bilimlendiriw sertifikaciyası", "Special Education Certification", "Maxsus ta’lim sertifikatsiyasi", "Сертификация специального образования"),
  L("2026-jıldan berli: arnawlı bilimlendiriw xızmetleriniń sapasın bahalaydı, hár qıylı oqıwshılardıń akademiyalıq, social hám emocional ósiwin qollawdı tekseredi.", "New in 2026: evaluates the quality of special education services and how they support the academic, social and emotional growth of neurodiverse learners.", "2026-yildan: maxsus ta’lim xizmatlari sifatini baholaydi, turli ehtiyojli o‘quvchilarning akademik, ijtimoiy va emotsional o‘sishini qo‘llashni tekshiradi.", "С 2026 г.: оценивает качество специального образования и поддержку академического, социального и эмоционального развития нейроотличных учеников."),
  L("Arnawlı bilimlendiriw baǵdarlamaları bar mektepler", "Schools with special education programmes", "Maxsus ta’lim dasturlari bor maktablar", "Школы с программами специального образования"),
  BOTH, None),
]

FAQ = [
 (L("Akkreditaciya hám sertifikaciyanı bir waqıtta alıwǵa bola ma?", "Can accreditation and certification be earned at the same time?", "Akkreditatsiya va sertifikatsiyani bir vaqtda olish mumkinmi?", "Можно ли получить аккредитацию и сертификацию одновременно?"),
  L("Awa. Cognia mektepler sertifikaciyalardı akkreditaciya menen birge ala alatuǵının aytadı. Aldın akkreditaciyalanǵan mektep keyin bólek «cikldan tıs» tekseriw ótkere aladı.", "Yes. Cognia says schools can pursue certifications alongside accreditation. An already-accredited school can also host a separate “off-cycle” certification review.", "Ha. Cognia maktablar sertifikatsiyalarni akkreditatsiya bilan birga olishi mumkinligini aytadi. Avval akkreditatsiyalangan maktab keyin alohida «sikldan tashqari» tekshiruv o‘tkazishi mumkin.", "Да. Cognia указывает, что сертификации можно проходить вместе с аккредитацией. Уже аккредитованная школа может пройти отдельную проверку «вне цикла».")),
 (L("Sertifikat qansha múddetke beriledi?", "How long does a certification last?", "Sertifikat qancha muddatga beriladi?", "На какой срок выдаётся сертификат?"),
  L("6 jılǵa. Múddet sońında qayta tekseriw arqalı jańalanadı.", "6 years. It is renewed through a review at the end of the term.", "6 yilga. Muddat oxirida qayta tekshiruv orqali yangilanadi.", "На 6 лет. Продлевается через проверку в конце срока.")),
 (L("Bir neshe sertifikat alıwǵa bola ma?", "Can a school hold more than one certification?", "Bir nechta sertifikat olish mumkinmi?", "Можно ли иметь несколько сертификатов?"),
  L("Awa, hár bir sertifikaciya óz baǵdarı boyınsha bólek bahalanadı.", "Yes — each certification is evaluated separately for its own focus area.", "Ha, har bir sertifikatsiya o‘z yo‘nalishi bo‘yicha alohida baholanadi.", "Да, каждая сертификация оценивается отдельно по своему направлению.")),
 (L("Tekseriw qanday tilde ótedi?", "In what language is the review?", "Tekshiruv qaysi tilda o‘tadi?", "На каком языке проходит проверка?"),
  L("Ádette inglis tilinde. Sonlıqtan muǵallimler hám oqıwshılardıń inglis tili áhmiyetli.", "Usually in English — so teachers’ and students’ English matters.", "Odatda ingliz tilida. Shuning uchun o‘qituvchi va o‘quvchilarning ingliz tili muhim.", "Обычно на английском — поэтому важен английский учителей и учеников.")),
 (L("Kim menen baylanısıw kerek?", "Whom do we contact?", "Kim bilan bog‘lanish kerak?", "С кем связаться?"),
  L("Cognia akkreditaciya xızmeti: accreditationservices@cognia.org, +1 678 392 2285 (xalıqaralıq). Mektep atınan direktor yamasa mektep másláhátshisi baylanısadı.", "Cognia Accreditation Services: accreditationservices@cognia.org, +1 678 392 2285 (international). The director or the school counselor contacts them on the school’s behalf.", "Cognia akkreditatsiya xizmati: accreditationservices@cognia.org, +1 678 392 2285 (xalqaro). Maktab nomidan direktor yoki maktab maslahatchisi bog‘lanadi.", "Служба аккредитации Cognia: accreditationservices@cognia.org, +1 678 392 2285 (международный). От имени школы связываются директор или школьный консультант.")),
]


def all_certs(i):
    cards = ""
    for key, em, n, what, who, acc, stds in CERTS:
        lst = ('<ol class="ccl">' + "".join(f"<li>{s[i]}</li>" for s in stds) + "</ol>") if stds else (f'<p class="note">{T["see_above"][i]}</p>' if key == "stem" else "")
        cards += (f'<details class="card cgcd" id="cc-{key}"><summary><span class="ccem" aria-hidden="true">{em}</span><b>{n[i]}</b>'
                  + (f'<em class="ccsn">{len(stds)}</em>' if stds else "") + f'</summary><p>{what[i]}</p>'
                  f'<dl class="ccdl"><div><dt>{T["who"][i]}</dt><dd>{who[i]}</dd></div><div><dt>{T["acc_req"][i]}</dt><dd>{acc[i]}</dd></div>'
                  f'<div><dt>{T["c_term"][i]}</dt><dd>{L("6 jıl", "6 years", "6 yil", "6 лет")[i]}</dd></div></dl>'
                  + (f'<h4>{T["stds"][i]}</h4>{lst}' if lst else "") + '</details>')
    faq = "".join(f'<details class="card cgfaq"><summary>{q[i]}</summary><p>{a[i]}</p></details>' for q, a in FAQ)
    return (f'<h2 id="cc-all">{T["all_h"][i]}</h2><p class="note">{T["all_p"][i]}</p><div class="cgcds">{cards}</div>'
            f'<div class="card cccost"><h3>💵 {T["cost_h"][i]}</h3><p>{T["cost_p"][i]}</p></div>'
            f'<h2>{T["faq_h"][i]}</h2><div class="cgfaqs">{faq}</div>')
