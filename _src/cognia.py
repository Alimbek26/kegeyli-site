# "Our path to Cognia accreditation": explains Cognia accreditation to teachers, students and parents (4 languages).
# Honest status: the school is PREPARING — it is not accredited. Update STAGE when a step is completed.
SUB = "cognia/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Cognia akkreditaciyası", "Cognia accreditation", "Cognia akkreditatsiyasi", "Аккредитация Cognia")
DESC = L("Mektebimizdiń xalıqaralıq Cognia (AQSh) akkreditaciyasına tayarlıǵı: bul ne, ne ushın kerek hám hár birimiz ne isley alamız.",
         "Our school’s path to international Cognia (USA) accreditation: what it is, why it matters and how each of us can help.",
         "Maktabimizning xalqaro Cognia (AQSh) akkreditatsiyasiga tayyorgarligi: bu nima, nima uchun kerak va har birimiz nima qila olamiz.",
         "Путь нашей школы к международной аккредитации Cognia (США): что это, зачем это нужно и чем может помочь каждый.")
ICON = ('<path d="M12 2l3 6.300 6.900 1-5 4.900 1.200 6.800L12 17.800 5.900 21l1.200-6.800-5-4.900 6.900-1z"/><path d="M9 12l2 2 4-4"/>', "#1d4ed8")
STAGE = 0  # index in STEPS of the current step (0-based)

T = {
 "badge": L("Tayarlıq basqıshı", "Stage: preparation", "Tayyorgarlik bosqichi", "Этап: подготовка"),
 "hero_h": L("Xalıqaralıq akkreditaciyaǵa jolımız", "Our path to international accreditation", "Xalqaro akkreditatsiyaga yo‘limiz", "Наш путь к международной аккредитации"),
 "hero_p": L("Mektebimiz AQSh-tıń Cognia shólkeminiń akkreditaciyasına tayarlanbaqta. Bul bet muǵallimlerge, oqıwshılarǵa hám ata-analarǵa bul jol haqqında ápiwayı tilde túsindiredi.",
             "Our school is preparing for accreditation by Cognia, a US organisation. This page explains the journey in plain words for teachers, students and parents.",
             "Maktabimiz AQShning Cognia tashkiloti akkreditatsiyasiga tayyorlanmoqda. Ushbu sahifa o‘qituvchilar, o‘quvchilar va ota-onalarga bu yo‘l haqida sodda tilda tushuntiradi.",
             "Наша школа готовится к аккредитации американской организации Cognia. Эта страница простыми словами объясняет этот путь учителям, ученикам и родителям."),
 "honest": L("Mektebimiz mámleketlik mektep sıpatında Ózbekstan nızamshılıǵı boyınsha akkreditaciyalanǵan dep esaplanadı. Házir xalıqaralıq Cognia akkreditaciyasına tayarlanıp atırmız. Jańalıqlar usı bette járiyalanadı.",
             "As a state school, we count as accredited under the laws of Uzbekistan. We are now preparing for international accreditation by Cognia. Updates will be posted on this page.",
             "Maktabimiz davlat maktabi sifatida O‘zbekiston qonunchiligiga ko‘ra akkreditatsiyalangan deb hisoblanadi. Hozir xalqaro Cognia akkreditatsiyasiga tayyorlanmoqdamiz. Yangiliklar shu sahifada e’lon qilinadi.",
             "Наша школа как государственная считается аккредитованной по законодательству Узбекистана. Сейчас мы готовимся к международной аккредитации Cognia. Новости будут публиковаться на этой странице."),
 "what_h": L("Cognia degen ne?", "What is Cognia?", "Cognia nima?", "Что такое Cognia?"),
 "what_p": L("Cognia (burınǵı atı AdvancED) — AQSh-taǵı kommerciyalıq emes shólkem, ol dúnya júzindegi mekteplerdiń sapasın bahalaydı hám akkreditaciya beredi. Akkreditaciya — mekteptiń xalıqaralıq standartlarǵa sáykes ekenin hám úzliksiz rawajlanıwǵa umtılatuǵının tastıyıqlaytuǵın «sapa belgisi».",
             "Cognia (formerly AdvancED) is a US non-profit organisation that evaluates the quality of schools around the world and grants accreditation. Accreditation is a “quality mark” confirming that a school meets international standards and is committed to continuous improvement.",
             "Cognia (avvalgi nomi AdvancED) — AQShdagi notijorat tashkilot bo‘lib, dunyo bo‘ylab maktablar sifatini baholaydi va akkreditatsiya beradi. Akkreditatsiya — maktab xalqaro standartlarga mos ekani va uzluksiz rivojlanishga intilishini tasdiqlovchi «sifat belgisi».",
             "Cognia (ранее AdvancED) — некоммерческая организация из США, которая оценивает качество школ по всему миру и проводит аккредитацию. Аккредитация — это «знак качества», подтверждающий, что школа соответствует международным стандартам и стремится к постоянному развитию."),
 "not_h": L("Ne ózgermeydi?", "What does not change?", "Nima o‘zgarmaydi?", "Что не меняется?"),
 "not_p": L("Mámleketlik oqıw baǵdarlaması, sabaqlar tili hám imtixanlar sol qáleginde qaladı. Cognia baǵdarlamanı almastırmaydı — ol mekteptiń qalay isleytuǵının, oqıtıw sapasın hám rawajlanıwın bahalaydı. Oqıwshılar hám ata-analar ushın hesh qanday tólem joq.",
             "The national curriculum, the languages of instruction and the exams stay the same. Cognia does not replace the curriculum — it evaluates how the school works, the quality of teaching and how it improves. There is no cost for students or parents.",
             "Davlat o‘quv dasturi, ta’lim tili va imtihonlar o‘zgarishsiz qoladi. Cognia dasturni almashtirmaydi — u maktab qanday ishlashini, o‘qitish sifatini va rivojlanishini baholaydi. O‘quvchilar va ota-onalar uchun hech qanday to‘lov yo‘q.",
             "Государственная программа, языки обучения и экзамены остаются прежними. Cognia не заменяет программу — она оценивает, как работает школа, качество обучения и её развитие. Для учеников и родителей это бесплатно."),
 "why_h": L("Bul ne ushın kerek?", "Why does it matter?", "Bu nima uchun kerak?", "Зачем это нужно?"),
 "steps_h": L("Akkreditaciya jolı", "The accreditation journey", "Akkreditatsiya yo‘li", "Путь к аккредитации"),
 "now": L("Házir usı jerdemiz", "We are here", "Hozir shu yerdamiz", "Мы здесь"),
 "done": L("Orınlandı", "Done", "Bajarildi", "Выполнено"),
 "req_h": L("Tiykarǵı 9 talap hám tayarlıǵımız", "The 9 essential requirements and our readiness", "Asosiy 9 talab va tayyorgarligimiz", "9 основных требований и наша готовность"),
 "req_p": L("Akkreditaciyanıń birinshi basqıshında Cognia 9 tiykarǵı talaptı hújjetler arqalı tekseredi.", "In the first stage, Cognia checks 9 essential requirements through documents.", "Akkreditatsiyaning birinchi bosqichida Cognia 9 ta asosiy talabni hujjatlar orqali tekshiradi.", "На первом этапе Cognia проверяет 9 основных требований по документам."),
 "ready": L("Tayar", "Ready", "Tayyor", "Готово"),
 "prog": L("Islenbekte", "In progress", "Jarayonda", "В процессе"),
 "help_h": L("Hár birimiz ne isley alamız?", "How can each of us help?", "Har birimiz nima qila olamiz?", "Чем может помочь каждый?"),
 "faq_h": L("Kóp beriletuǵın sorawlar", "Frequently asked questions", "Ko‘p beriladigan savollar", "Частые вопросы"),
 "contact_h": L("Sorawlarıńız bar ma?", "Have a question?", "Savollaringiz bormi?", "Есть вопросы?"),
 "contact_p": L("Akkreditaciya boyınsha mektep másláhátshisine jazıń.", "Write to the school counselor about accreditation.", "Akkreditatsiya bo‘yicha maktab maslahatchisiga yozing.", "Пишите школьному консультанту по вопросам аккредитации."),
 "more": L("Cognia rásmiy saytı", "Cognia’s official website", "Cognia rasmiy sayti", "Официальный сайт Cognia"),
 "goals": L("Xalıqaralıq maqsetlerimiz", "Our international goals", "Xalqaro maqsadlarimiz", "Наши международные цели"),
 "pol": L("Mektep qaǵıydaları", "School policies", "Maktab qoidalari", "Правила школы"),
}

WHY = [  # colour, icon, title, text
 ("#2563eb", '<path d="M22 10L12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>', L("Oqıwshılar ushın", "For students", "O‘quvchilar uchun", "Для учеников"),
  L("Shet el universitetlerine hújjet tapsırǵanda mektebimizdiń sapası xalıqaralıq dárejede tastıyıqlanǵan boladı.", "When applying to universities abroad, the quality of our school is confirmed internationally.", "Xorijiy universitetlarga hujjat topshirganda maktabimiz sifati xalqaro darajada tasdiqlangan bo‘ladi.", "При поступлении в зарубежные университеты качество школы подтверждено на международном уровне.")),
 ("#047857", '<path d="M4 19V5a2 2 0 0 1 2-2h12v18H6a2 2 0 0 1-2-2z"/><path d="M8 7h6M8 11h6"/>', L("Muǵallimler ushın", "For teachers", "O‘qituvchilar uchun", "Для учителей"),
  L("Xalıqaralıq standartlar, sabaqtı baqlaw quralları hám kásiplik rawajlanıw imkaniyatları.", "International standards, lesson-observation tools and professional growth.", "Xalqaro standartlar, darsni kuzatish vositalari va kasbiy rivojlanish imkoniyatlari.", "Международные стандарты, инструменты наблюдения за уроками и профессиональный рост.")),
 ("#d97706", '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.500"/><path d="M3 20c.5-3.500 3-5.500 6-5.500s5.500 2 6 5.500M15 15c2.500 0 4.500 1.500 5 4"/>', L("Ata-analar ushın", "For parents", "Ota-onalar uchun", "Для родителей"),
  L("Mektep sırttan tekserilip, ashıq-aydın hám turaqlı túrde rawajlanıp baratırǵanına isenim.", "Confidence that the school is externally reviewed, transparent and steadily improving.", "Maktab tashqaridan tekshirilib, ochiq va barqaror rivojlanayotganiga ishonch.", "Уверенность, что школа проходит внешнюю проверку, открыта и постоянно развивается.")),
 ("#7c3aed", '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.500 2.700 3.800 5.700 3.800 9s-1.300 6.300-3.800 9c-2.500-2.700-3.800-5.700-3.800-9S9.500 5.700 12 3z"/>', L("Mektep ushın", "For the school", "Maktab uchun", "Для школы"),
  L("Dúnya boyınsha akkreditaciyalanǵan mektepler tarmaǵına qosılıw hám xalıqaralıq tán alınıw.", "Joining a worldwide network of accredited schools and international recognition.", "Dunyo bo‘ylab akkreditatsiyalangan maktablar tarmog‘iga qo‘shilish va xalqaro e’tirof.", "Вступление во всемирную сеть аккредитованных школ и международное признание.")),
]

STEPS = [  # title, text
 (L("Sheshim hám baylanıs", "Decision and first contact", "Qaror va aloqa", "Решение и первый контакт"),
  L("Mektep basshılıǵı akkreditaciyaǵa tayarlanıwdı sheshti hám Cognia menen baylanısqa shıǵadı.", "School leadership decides to prepare and contacts Cognia.", "Maktab rahbariyati tayyorlanishga qaror qildi va Cognia bilan bog‘lanadi.", "Руководство школы принимает решение и связывается с Cognia.")),
 (L("Dálillerdi jıynaw", "Collecting evidence", "Dalillarni yig‘ish", "Сбор доказательств"),
  L("9 tiykarǵı talap boyınsha hújjetlerdi (qaǵıydalar, oqıw baǵdarlaması, qáwipsizlik rejeleri) inglis tilinde tayarlaw.", "Preparing documents for the 9 essential requirements (policies, curriculum, safety plans) in English.", "9 ta asosiy talab bo‘yicha hujjatlarni (qoidalar, o‘quv dasturi, xavfsizlik rejalari) ingliz tilida tayyorlash.", "Подготовка документов по 9 требованиям (правила, программа, планы безопасности) на английском языке.")),
 (L("Óz-ózin bahalaw hám sorawnamalar", "Self-assessment and surveys", "O‘z-o‘zini baholash va so‘rovnomalar", "Самооценка и опросы"),
  L("Mektep standartlar boyınsha ózin bahalaydı; muǵallimler, oqıwshılar hám ata-analar Cognia sorawnamaların toltıradı.", "The school rates itself against the standards; teachers, students and parents fill in Cognia surveys.", "Maktab standartlar bo‘yicha o‘zini baholaydi; o‘qituvchilar, o‘quvchilar va ota-onalar Cognia so‘rovnomalarini to‘ldiradi.", "Школа оценивает себя по стандартам; учителя, ученики и родители заполняют опросы Cognia.")),
 (L("Cognia komandasınıń kelip tekseriwi", "Review visit by the Cognia team", "Cognia jamoasining tashrifi", "Визит команды Cognia"),
  L("Ekspertler sabaqlarǵa qatnasadı hám basshılar, muǵallimler, oqıwshılar hám ata-analar menen sóylesedi.", "Reviewers observe lessons and talk with leaders, teachers, students and parents.", "Ekspertlar darslarni kuzatadi va rahbarlar, o‘qituvchilar, o‘quvchilar hamda ota-onalar bilan suhbatlashadi.", "Эксперты посещают уроки и беседуют с руководством, учителями, учениками и родителями.")),
 (L("Akkreditaciya sheshimi", "Accreditation decision", "Akkreditatsiya qarori", "Решение об аккредитации"),
  L("Cognia sheshim qabıl etedi; sońınan mektep úzliksiz rawajlanıw ciklin dawam ettiredi.", "Cognia makes its decision; afterwards the school continues a cycle of continuous improvement.", "Cognia qaror qabul qiladi; so‘ngra maktab uzluksiz rivojlanish siklini davom ettiradi.", "Cognia принимает решение; затем школа продолжает цикл постоянного развития.")),
]

REQS = [  # ready?, icon, title
 (True, "⚖️", L("Nızamlarǵa sáykeslik", "Legal compliance", "Qonunlarga muvofiqlik", "Соответствие законам")),
 (False, "📜", L("Cognia qaǵıydaların qabıl etiw", "Following Cognia’s policies", "Cognia qoidalariga amal qilish", "Соблюдение правил Cognia")),
 (False, "🏛️", L("Basqarıw: etika hám juwapkershilik qaǵıydaları", "Governance: ethics and responsibilities", "Boshqaruv: etika va mas’uliyat qoidalari", "Управление: этика и обязанности")),
 (False, "📊", L("Qarjı: sırtqı auditor esabatı", "Finances: external audit report", "Moliya: tashqi audit hisoboti", "Финансы: отчёт внешнего аудита")),
 (False, "🛡️", L("Qáwipsizlik hám krizislik jaǵdaylar rejeleri", "Safety and crisis plans", "Xavfsizlik va inqiroz rejalari", "Планы безопасности и действий в кризисе")),
 (True, "🧒", L("Balalardı qorǵaw qaǵıydası", "Child protection policy", "Bolalarni himoya qilish qoidasi", "Политика защиты детей")),
 (True, "📚", L("Oqıw baǵdarlaması hám bahalaw", "Curriculum and assessment", "O‘quv dasturi va baholash", "Программа и оценивание")),
 (True, "👩‍🏫", L("Xızmetkerler hám basqarıw dúzilisi", "Staff and structure", "Xodimlar va boshqaruv tuzilmasi", "Кадры и структура")),
 (True, "🏫", L("Imarat, resurslar hám texnologiya", "Facilities and technology", "Bino, resurslar va texnologiya", "Здание, ресурсы и технологии")),
]

HELP = [  # who, items
 (L("Muǵallimler", "Teachers", "O‘qituvchilar", "Учителя"), "#047857", [
   L("Sabaq rejelerin hám oqıwshılardıń jumısların tártipli saqlań", "Keep lesson plans and student work organised", "Dars rejalari va o‘quvchilar ishlarini tartibli saqlang", "Храните планы уроков и работы учеников в порядке"),
   L("Shembi seminarlarına qatnasıń hám tájiriybeńiz benen bólisiń", "Take part in the Saturday seminars and share your practice", "Shanba seminarlarida qatnashing va tajribangiz bilan bo‘lishing", "Участвуйте в субботних семинарах и делитесь опытом"),
   L("Inglis tilin jetilistiriń — ekspertler menen sáwbet inglis tilinde boladı", "Improve your English — reviewer interviews are in English", "Ingliz tilini rivojlantiring — ekspertlar bilan suhbat ingliz tilida bo‘ladi", "Улучшайте английский — беседы с экспертами на английском"),
   L("Sorawnamalarǵa ashıq hám ádil juwap beriń", "Answer surveys openly and honestly", "So‘rovnomalarga ochiq va halol javob bering", "Отвечайте на опросы открыто и честно")]),
 (L("Oqıwshılar", "Students", "O‘quvchilar", "Ученики"), "#2563eb", [
   L("Sorawnamalardı óz pikirińiz benen toltırıń", "Fill in surveys with your own opinion", "So‘rovnomalarni o‘z fikringiz bilan to‘ldiring", "Заполняйте опросы, выражая своё мнение"),
   L("Jetiskenliklerińizdi (sertifikat, olimpiada) portfolioda saqlań", "Keep your achievements (certificates, olympiads) in a portfolio", "Yutuqlaringizni (sertifikat, olimpiada) portfolioda saqlang", "Храните достижения (сертификаты, олимпиады) в портфолио"),
   L("Ekspertler menen inglis tilinde batıl sóylesiwge tayar bolıń", "Be ready to talk confidently with reviewers in English", "Ekspertlar bilan ingliz tilida dadil gaplashishga tayyor bo‘ling", "Будьте готовы уверенно говорить с экспертами по-английски")]),
 (L("Ata-analar", "Parents", "Ota-onalar", "Родители"), "#d97706", [
   L("Ata-analar sorawnamasın toltırıń — pikirińiz júdá áhmiyetli", "Fill in the parent survey — your opinion really matters", "Ota-onalar so‘rovnomasini to‘ldiring — fikringiz juda muhim", "Заполните родительский опрос — ваше мнение очень важно"),
   L("Ekspertler menen ushırasıwǵa qatnasıń", "Join the meeting with reviewers", "Ekspertlar bilan uchrashuvda qatnashing", "Приходите на встречу с экспертами")]),
]

FAQ = [
 (L("Mektep házir akkreditaciyalanǵan ba?", "Is the school accredited now?", "Maktab hozir akkreditatsiyalanganmi?", "Школа уже аккредитована?"),
  L("Mektebimiz mámleketlik mektep sıpatında Ózbekstan nızamshılıǵı boyınsha akkreditaciyalanǵan dep esaplanadı. Házir xalıqaralıq Cognia akkreditaciyasına tayarlanıp atırmız. Akkreditaciya alınǵanda bul bette hám jańalıqlarda xabar beremiz.", "As a state school, we count as accredited under the laws of Uzbekistan. We are now preparing for international accreditation by Cognia. When accreditation is granted we will announce it here and in the news.", "Maktabimiz davlat maktabi sifatida O‘zbekiston qonunchiligiga ko‘ra akkreditatsiyalangan deb hisoblanadi. Hozir xalqaro Cognia akkreditatsiyasiga tayyorlanmoqdamiz. Akkreditatsiya olinganda shu sahifada va yangiliklarda xabar beramiz.", "Наша школа как государственная считается аккредитованной по законодательству Узбекистана. Сейчас мы готовимся к международной аккредитации Cognia. Когда аккредитация будет получена, мы сообщим здесь и в новостях.")),
 (L("Sabaqlar yamasa imtixanlar ózgere me?", "Will lessons or exams change?", "Darslar yoki imtihonlar o‘zgaradimi?", "Изменятся ли уроки или экзамены?"),
  L("Yaq. Mámleketlik baǵdarlama saqlanadı. Akkreditaciya oqıtıw sapasın jaqsılawǵa járdem beredi.", "No. The national curriculum stays. Accreditation helps improve the quality of teaching.", "Yo‘q. Davlat dasturi saqlanadi. Akkreditatsiya o‘qitish sifatini yaxshilashga yordam beradi.", "Нет. Государственная программа сохраняется. Аккредитация помогает повысить качество обучения.")),
 (L("Oqıwshılardan tólem alına ma?", "Do students have to pay?", "O‘quvchilardan to‘lov olinadimi?", "Нужно ли ученикам платить?"),
  L("Yaq, oqıwshılar hám ata-analar ushın hesh qanday tólem joq.", "No, there is no cost for students or parents.", "Yo‘q, o‘quvchilar va ota-onalar uchun hech qanday to‘lov yo‘q.", "Нет, для учеников и родителей это бесплатно.")),
 (L("Bul qansha waqıt aladı?", "How long does it take?", "Bu qancha vaqt oladi?", "Сколько времени это займёт?"),
  L("Ádette tayarlıqtan sheshimge shekem bir neshe ay hám onnan da kóp waqıt kerek. Hár bir basqısh juwmaqlanǵanda bul betti jańalaymız.", "Usually several months or more from preparation to a decision. We will update this page as each step is completed.", "Odatda tayyorgarlikdan qarorgacha bir necha oy va undan ko‘proq vaqt kerak. Har bir bosqich yakunlanganda sahifani yangilaymiz.", "Обычно от подготовки до решения проходит несколько месяцев и больше. Мы будем обновлять страницу после каждого этапа.")),
 (L("Akkreditaciya qansha múddetke beriledi?", "How long does accreditation last?", "Akkreditatsiya qancha muddatga beriladi?", "На какой срок даётся аккредитация?"),
  L("Akkreditaciya birneshe jılǵa beriledi hám mektep bul dáwirde úzliksiz rawajlanıwın kórsetip bariwı kerek.", "Accreditation is granted for several years, and the school keeps showing continuous improvement during that time.", "Akkreditatsiya bir necha yilga beriladi va maktab bu davrda uzluksiz rivojlanishini ko‘rsatib borishi kerak.", "Аккредитация даётся на несколько лет, и в это время школа продолжает показывать постоянное развитие.")),
]


def _cert_card(i, href):
    import cognia_cert as CC
    go = L("Sertifikaciya haqqında tolıq →", "Read about certification →", "Sertifikatsiya haqida batafsil →", "Подробнее о сертификации →")
    return (f'<a class="card cglink" href="{href(CC.SUB)}"><span class="cgi">🔬</span><div><small>{CC.T["badge"][i]}</small>'
            f'<b>{CC.NAME[i]}</b><p>{CC.DESC[i]}</p></div><i aria-hidden="true">→</i></a>')

def body(i, up, href, email, svg):
    why = "".join(f'<div class="card cgwhy" style="--c:{c}"><span class="cgi">{svg(ic, 26)}</span><h3>{t[i]}</h3><p>{p[i]}</p></div>' for c, ic, t, p in WHY)
    steps = ""
    for k, (t, p) in enumerate(STEPS):
        st = "done" if k < STAGE else "now" if k == STAGE else ""
        tag = f'<em class="cgtag now">{T["now"][i]}</em>' if st == "now" else f'<em class="cgtag">{T["done"][i]}</em>' if st == "done" else ""
        steps += f'<li class="cgstep {st}"><span class="cgn">{"✓" if st == "done" else k + 1}</span><div><h3>{t[i]} {tag}</h3><p>{p[i]}</p></div></li>'
    nready = sum(1 for r in REQS if r[0])
    reqs = "".join(f'<li class="{"ok" if ok else "wip"}"><span class="cgem" aria-hidden="true">{em}</span><b>{t[i]}</b><em>{T["ready"][i] if ok else T["prog"][i]}</em></li>' for ok, em, t in REQS)
    helpb = "".join(f'<div class="card cghelp" style="--c:{c}"><h3>{w[i]}</h3><ul>' + "".join(f"<li>{x[i]}</li>" for x in xs) + "</ul></div>" for w, c, xs in HELP)
    faq = "".join(f'<details class="card cgfaq"><summary>{q[i]}</summary><p>{a[i]}</p></details>' for q, a in FAQ)
    pct = round(nready / len(REQS) * 100)
    return (f'<div class="cghero"><div><span class="cgbadge">{T["badge"][i]}</span><h2>{T["hero_h"][i]}</h2><p>{T["hero_p"][i]}</p></div>'
            f'<div class="cgring" style="--p:{pct}"><b>{nready}/{len(REQS)}</b><small>{T["ready"][i]}</small></div></div>'
            f'<p class="cgnote">{T["honest"][i]}</p>'
            f'<div class="actwo"><div class="card cgwhat"><h2>{T["what_h"][i]}</h2><p>{T["what_p"][i]}</p>'
            f'<p><a href="https://www.cognia.org/" rel="noopener" target="_blank">{T["more"][i]} ↗</a></p></div>'
            f'<div class="card cgwhat cgnot"><h2>{T["not_h"][i]}</h2><p>{T["not_p"][i]}</p></div></div>'
            + _cert_card(i, href) +
            f'<h2>{T["why_h"][i]}</h2><div class="cgwhys">{why}</div>'
            f'<h2>{T["steps_h"][i]}</h2><ol class="cgsteps">{steps}</ol>'
            f'<h2>{T["req_h"][i]}</h2><p class="note">{T["req_p"][i]}</p><ul class="cgreqs">{reqs}</ul>'
            f'<h2>{T["help_h"][i]}</h2><div class="cghelps">{helpb}</div>'
            f'<h2>{T["faq_h"][i]}</h2><div class="cgfaqs">{faq}</div>'
            f'<div class="card ofcta cgcta"><div><h3>{T["contact_h"][i]}</h3><p>{T["contact_p"][i]}</p><p><a href="mailto:{email}">{email}</a></p></div>'
            f'<div class="btns"><a class="btn p" href="{href("international/")}">{T["goals"][i]} →</a><a class="btn s" href="{href("policies/")}">{T["pol"][i]} →</a></div></div>')
