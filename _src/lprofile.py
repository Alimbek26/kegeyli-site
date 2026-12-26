# Leadership & staff profile pages: leadership/<slug>/ (4 languages). Built from teachers.LEADERS / LEADER_INFO / ROLES.
import html as _html, json, os, re
import lfeat as LF
from teachers import LEADERS, LEADER_INFO, ROLES, TEACHERS, latin, latin_raw
import tprofile as TP
import director as DIR
import seminars as _SEM
import stafflive as _STF, sys as _sys

LANGS = ["kaa", "en", "uz", "ru"]
def slug(la):
    if la in _STF.SLUG:   # the address stays when the name is corrected
        return _STF.SLUG[la]
    return re.sub(r"[^a-z0-9]+", "-", la.lower()).strip("-")
SUB = {}  # filled below (leaders who also teach use their teacher profile instead)
def small(n, up, ini=""):
    s = slug(LEADERS[n][0])
    if os.path.exists(os.path.join(TP._PH, "leaders", s + "-s.jpg")):
        return f'<img src="{up}photos/leaders/{s}-s.jpg" alt="" width="160" height="160" loading="lazy" decoding="async">'
    return ini
def sub_of(n):
    t = MERGED.get(n)
    return TP.sub_of(t) if t is not None else f"leadership/{slug(LEADERS[n][0])}/"
FULL = {"Feruza Nizamatdinova": ("Feruza Nizamatdinova Usnatdinovna", "Феруза Низаматдинова Уснатдиновна")}
def full(la, cy, lang):
    f = FULL.get(la)
    return (f[1] if lang == "ru" else f[0]) if f else (cy if lang == "ru" else la)
def name(n, lang):
    la, cy, r = LEADERS[n]
    return full(la, cy, lang)
def teacher_of(n):
    """index in TEACHERS if this person also teaches"""
    if _STF.ON:
        return next((j for j, t in enumerate(TEACHERS) if t[0] == _STF.ALSO.get(LEADERS[n][0])), None)
    la = LEADERS[n][0]; f, s = la.split()[0], la.split()[-1]
    m = [j for j, t in enumerate(TEACHERS) if latin_raw(t[0]).split()[0] == s and latin_raw(t[0]).split()[1] == f]
    return m[0] if m else None

# One profile per person: a leader who also teaches gets a single page (the teacher profile),
# which shows the leadership role and responsibilities. The old leadership address redirects there.
MERGED = {n: teacher_of(n) for n in range(len(LEADERS)) if teacher_of(n) is not None}
LEADER_OF_TEACHER = {t: n for n, t in MERGED.items()}
SUB.update({f"leadership/{slug(l[0])}/": n for n, l in enumerate(LEADERS) if n not in MERGED})
REDIRECTS = {f"leadership/{slug(LEADERS[n][0])}/": TP.sub_of(t) for n, t in MERGED.items()}

def role_block(j, i, svg, ok_icon):
    """Leadership role chip + responsibilities card for a teacher profile."""
    n = LEADER_OF_TEACHER.get(j)
    if n is None:
        return "", ""
    r = LEADERS[n][2]; col = ROLECOL.get(r, "#0b7a8f"); lang = LANGS[i]
    chip = f'<span class="tpchip lead">{ROLES[r][lang]}</span>'
    duties = "".join(f'<li><span>{svg(ok_icon, 16, 3)}</span>{d[i]}</li>' for d in DUTY.get(r, []))
    card = f'<div class="card lpduty" style="--ac:{col}"><h3>{X["duty_h"][i]}</h3><ul>{duties}</ul></div>' if duties else ""
    return chip, card

ROLECOL = {"director": "#a3202c", "dep_edu": "#0b5f78", "dep_spirit": "#7c3aed", "dep_econ": "#b45309", "adviser": "#2a7fd1",
           "psych": "#2f8f5b", "cqt_head": "#5b6472", "librarian": "#d97706", "accountant": "#0b7a8f", "hr": "#b23a48"}
GROUP = {"director": 0, "dep_edu": 1, "dep_spirit": 1, "dep_econ": 1}
# What each role is responsible for (general description of the position) and when to contact them.
DUTY = {
 "director": [("Mekteptiń ulıwma basqarıwı hám rawajlanıw strategiyası", "Overall management and development of the school", "Maktabni umumiy boshqarish va rivojlantirish strategiyasi", "Общее руководство и стратегия развития школы"),
              ("Qabıllaw, xızmetkerler hám hamkorlıq máseleleri", "Admission, staff and partnership decisions", "Qabul, xodimlar va hamkorlik masalalari", "Приём, кадры и партнёрства"),
              ("Ata-analar hám mámleketlik shólkemler menen baylanıs", "Relations with parents and government bodies", "Ota-onalar va davlat tashkilotlari bilan aloqa", "Связь с родителями и госорганами")],
 "dep_edu": [("Oqıw procesi hám sabaq kestesi", "Teaching process and the timetable", "O‘quv jarayoni va dars jadvali", "Учебный процесс и расписание"),
             ("Bahalaw, CHSB testleri hám olimpiadalar", "Assessment, CHSB tests and olympiads", "Baholash, CHSB testlari va olimpiadalar", "Оценивание, тесты CHSB и олимпиады"),
             ("Muǵallimlerdiń metodikalıq jumısı", "Teachers’ methodological work", "O‘qituvchilarning metodik ishi", "Методическая работа учителей")],
 "dep_spirit": [("Tárbiya hám ruwxıy-aǵartıwshılıq ilajlar", "Upbringing and educational events", "Tarbiya va ma’naviy-ma’rifiy tadbirlar", "Воспитательная работа и мероприятия"),
                ("Oqıwshılardıń bos waqtı, dógerekler hám bayramlar", "Clubs, celebrations and students’ free time", "To‘garaklar, bayramlar va o‘quvchilar bo‘sh vaqti", "Кружки, праздники и досуг учеников"),
                ("Ata-analar menen tárbiyalıq jumıs", "Working with parents on student behaviour", "Ota-onalar bilan tarbiyaviy ish", "Работа с родителями по воспитанию")],
 "dep_econ": [("Mektep imaratı, klasslar hám úskeneler", "School building, classrooms and equipment", "Maktab binosi, sinflar va jihozlar", "Здание, классы и оборудование"),
              ("Asxana, tazalıq hám qáwipsizlik", "Canteen, cleanliness and safety", "Oshxona, tozalik va xavfsizlik", "Столовая, чистота и безопасность"),
              ("Xojalıq támiynatı hám remont jumısları", "Supplies and repairs", "Xo‘jalik ta’minoti va ta’mirlash", "Снабжение и ремонт")],
 "adviser": [("Shet elde hám Ózbekstanda oqıwǵa kiriw boyınsha másláhát", "Guidance on university admission abroad and in Uzbekistan", "Xorijda va O‘zbekistonda o‘qishga kirish bo‘yicha maslahat", "Консультации по поступлению за рубежом и в Узбекистане"),
             ("IELTS, SAT hám grantlarǵa tayarlıq", "IELTS, SAT and scholarship preparation", "IELTS, SAT va grantlarga tayyorgarlik", "Подготовка к IELTS, SAT и грантам"),
             ("Kásip tańlaw hám xalıqaralıq hamkorlıq", "Career guidance and international partnerships", "Kasb tanlash va xalqaro hamkorlik", "Профориентация и международное сотрудничество")],
 "psych": [("Oqıwshılardıń psixologiyalıq jaǵdayı hám qollap-quwatlaw", "Students’ wellbeing and psychological support", "O‘quvchilarning psixologik holati va qo‘llab-quvvatlash", "Психологическое благополучие и поддержка учеников"),
           ("Imtihanlar aldınan stress penen islesiw", "Help with exam stress", "Imtihon oldidan stress bilan ishlash", "Помощь со стрессом перед экзаменами"),
           ("Ata-analar ushın jeke másláhátler", "Private consultations for parents", "Ota-onalar uchun shaxsiy maslahatlar", "Личные консультации для родителей")],
 "cqt_head": [("Shaqırıwǵa shekemgi baslanǵısh tayarlıq sabaqları", "Pre-conscription training lessons", "Chaqiruvga qadar boshlang‘ich tayyorgarlik darslari", "Уроки допризывной подготовки"),
              ("Puqaralıq qorǵanıw hám qáwipsizlik", "Civil defence and safety drills", "Fuqaro muhofazasi va xavfsizlik", "Гражданская оборона и безопасность"),
              ("Watanparwarlıq tárbiyası", "Patriotic education", "Vatanparvarlik tarbiyasi", "Патриотическое воспитание")],
 "librarian": [("Mektep kitapxanası hám sabaqlıqlar", "School library and textbooks", "Maktab kutubxonasi va darsliklar", "Школьная библиотека и учебники"),
               ("Kitap oqıw ilajları", "Reading events", "Kitobxonlik tadbirlari", "Читательские мероприятия"),
               ("Elektron resurslar", "Digital resources", "Elektron resurslar", "Электронные ресурсы")],
 "accountant": [("Mekteptiń qarjı esabı", "School finances and accounting", "Maktabning moliyaviy hisobi", "Финансовый учёт школы"),
                ("Is haqı hám tólemler", "Salaries and payments", "Ish haqi va to‘lovlar", "Зарплаты и платежи")],
 "hr": [("Xızmetkerlerdi jumısqa qabıllaw hám hújjetler", "Hiring and staff documents", "Xodimlarni ishga qabul qilish va hujjatlar", "Приём на работу и кадровые документы"),
        ("Malaka asırıw hám attestaciya", "Training and certification of staff", "Malaka oshirish va attestatsiya", "Повышение квалификации и аттестация"),
        ("Bos jumıs orınları", "Job vacancies", "Bo‘sh ish o‘rinlari", "Вакансии")],
}
# Full, grouped responsibilities (official duties of a specialized school counselor). Each item: (kaa, en, uz, ru)
DUTY_GROUPS = {
 "adviser": [
  ("#0b5f78", '<path d="M12 2l3 7h7l-5.5 4.500 2 7L12 16l-6.500 4.500 2-7L2 9h7z"/>',
   ("Kásipke baǵdarlaw", "Career guidance", "Kasbga yo‘naltirish", "Профориентация"), [
   ("Oqıwshılardı kásipke baǵdarlaw hám oqıwın dawam ettiriw boyınsha milliy hám shet el ulıwma orta hám joqarı bilim beriw shólkemleri menen hamkorlıqtı jolǵa qoyıw",
    "Guiding students towards careers and building partnerships with national and foreign schools and universities for their further studies",
    "O‘quvchilarni kasb-hunarga yo‘naltirish va o‘qishni davom ettirish masalalarida milliy va xorijiy umumiy o‘rta va oliy ta’lim tashkilotlari bilan hamkorlikni yo‘lga qo‘yish",
    "Профориентация учеников и налаживание сотрудничества с отечественными и зарубежными школами и вузами для продолжения их обучения"),
   ("Kásipke baǵdarlaw hám oqıwdı dawam ettiriwge járdemniń nátiyjeliligin támiyinlew", "Making career guidance and support for further study effective",
    "Kasbga yo‘naltirish va o‘qishni davom ettirishga ko‘maklashish samaradorligini ta’minlash", "Обеспечение эффективности профориентации и помощи в продолжении обучения"),
   ("Milliy hám xalıqaralıq miynet bazarların úzliksiz analiz etip, oqıwshılardı keleshekte talap etiletuǵın tarawlar hám kásiplerge baǵdarlaw",
    "Regularly analysing national and international job markets and guiding students towards fields and professions that will be in demand",
    "Milliy va xalqaro mehnat bozorlarini muntazam tahlil qilib, o‘quvchilarni kelajakda xaridorgir bo‘ladigan soha va kasblarga yo‘naltirish",
    "Регулярный анализ отечественного и международного рынка труда и ориентация учеников на востребованные в будущем сферы и профессии")]),
  ("#1f5fbf", '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c0 1.500 3 3 6 3s6-1.500 6-3v-5"/><path d="M22 9v6"/>',
   ("Joqarı oqıw orınlarına túsiw", "University admission", "Oliy ta’limga qabul", "Поступление в вузы"), [
   ("Abıroylı shet el joqarı oqıw orınlarına hújjet tapsırıwda oqıwshılarǵa izbe-iz metodikalıq hám shólkemlestiriwshilik járdem",
    "Systematic methodological and organisational support for students applying to leading foreign universities",
    "Nufuzli xorijiy oliy ta’lim muassasalariga hujjat topshirishda o‘quvchilarga tizimli metodik va tashkiliy ko‘mak",
    "Системная методическая и организационная поддержка учеников при подаче документов в ведущие зарубежные вузы"),
   ("Akademiyalıq hújjetler, motivaciya xatları hám usınıs xatların professional dárejede tayarlawǵa járdem",
    "Helping students prepare academic documents, motivation letters and recommendation letters to a professional standard",
    "Akademik hujjatlar, motivatsiya xatlari va tavsiyanomalarni professional darajada tayyorlashga ko‘mak",
    "Помощь в профессиональной подготовке академических документов, мотивационных и рекомендательных писем"),
   ("Joqarı nátiyjege erisken oqıwshılardı milliy hám xalıqaralıq bilim beriw baǵdarlamalarına, jazǵı mekteplerge hám grant joybarlarına tartıw",
    "Involving high-achieving students in national and international programmes, summer schools and grant projects",
    "Yuqori natijaga erishgan o‘quvchilarni milliy va xalqaro ta’lim dasturlari, yozgi maktablar va grant loyihalariga jalb qilish",
    "Привлечение успешных учеников к национальным и международным программам, летним школам и грантовым проектам")]),
  ("#d6452f", '<path d="M4 5h9M8.500 3v2M6 5c0 4 3 7 6 8M11 5c-1 4-4 7-7 8"/><path d="M13 21l4-9 4 9M14.500 18h5"/>',
   ("Sertifikatlar hám ilǵar tájiriybe", "Certificates and best practice", "Sertifikatlar va ilg‘or tajriba", "Сертификаты и передовой опыт"), [
   ("SAT, IELTS sıyaqlı xalıqaralıq hám milliy sertifikatlarǵa tayarlıqtı shólkemlestiriw", "Organising preparation for international and national certificates such as SAT and IELTS",
    "SAT, IELTS kabi xalqaro va mahalliy sertifikatlarga tayyorgarlikni tashkil etish", "Организация подготовки к международным и национальным сертификатам, таким как SAT и IELTS"),
   ("Ilimiy-pedagogikalıq tájiriybeler ótkeriw hám aldıńǵı pedagogikalıq tájiriybeni ámeliyatqa engiziw", "Running teaching experiments and bringing best teaching practice into the classroom",
    "Ilmiy-pedagogik tajribalar o‘tkazish va ilg‘or pedagogik tajribani amaliyotga joriy qilish", "Проведение научно-педагогических экспериментов и внедрение передового педагогического опыта")]),
  ("#0f8f7a", '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/>',
   ("Oqıwshınıń rawajlanıwı", "Student development", "O‘quvchi rivojlanishi", "Развитие учеников"), [
   ("Oqıwshılar ushın jeke rawajlanıw rejeleri hám akademiyalıq portfoliolardı júrgiziw hám jańalap barıw", "Keeping and updating individual development plans and academic portfolios for students",
    "O‘quvchilar uchun individual rivojlanish rejalari va akademik portfoliolarni yuritish va yangilab borish", "Ведение и обновление индивидуальных планов развития и академических портфолио учеников"),
   ("Hár ay hám hár sherek juwmaǵı boyınsha oqıwshılardıń akademiyalıq rawajlanıwın analiz etiw", "Analysing students’ academic progress every month and every term",
    "Har oy va har chorak yakunlari bo‘yicha o‘quvchilarning akademik rivojlanishini tahlil qilish", "Анализ академического прогресса учеников по итогам каждого месяца и четверти"),
   ("Oqıwshılardıń social, dóretiwshilik hám innovaciyalıq joybarlarǵa qatnasıwın shólkemlestiriw hám muwapıqlastırıw", "Organising and coordinating students’ participation in social, creative and innovation projects",
    "O‘quvchilarning ijtimoiy, ijodiy va innovatsion loyihalardagi ishtirokini tashkil etish va muvofiqlashtirish", "Организация и координация участия учеников в социальных, творческих и инновационных проектах")]),
  ("#7c3aed", '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 21V5M9 7h6M9 11h6"/>',
   ("Pán dógerekleri hám metodika", "Subject clubs and methodology", "Fan to‘garaklari va metodika", "Предметные кружки и методика"), [
   ("Qánigelik pánlerinen pán dógerekleriniń jumısın muwapıqlastırıwǵa járdemlesiw", "Helping coordinate the specialist-subject clubs",
    "Ixtisoslik fanlaridan fan to‘garaklari faoliyatini muvofiqlashtirishda ko‘maklashish", "Содействие в координации предметных кружков по профильным дисциплинам"),
   ("Dógerek muǵallimleriniń oqıw reje hám baǵdarlamaların orınlawın muwapıqlastırıwǵa járdemlesiw", "Helping coordinate how club teachers deliver their curricula and programmes",
    "To‘garak o‘qituvchilarining o‘quv reja va dasturlarini bajarishini muvofiqlashtirishda ko‘maklashish", "Содействие в координации выполнения учебных планов и программ преподавателями кружков"),
   ("Zárúr oqıw-metodikalıq hújjetlerdi islep shıǵıwdı shólkemlestiriw hám muwapıqlastırıwǵa járdemlesiw", "Helping organise and coordinate the development of teaching and methodological documents",
    "Zarur o‘quv-uslubiy hujjatlarni ishlab chiqishni tashkil etish va muvofiqlashtirishda ko‘maklashish", "Содействие в организации и координации разработки учебно-методических документов"),
   ("Dógerek basshılarına jańa baǵdarlamalar hám pedagogikalıq texnologiyalardı ózlestiriw hám islep shıǵıwda járdem beriw", "Helping club leaders adopt and develop new programmes and teaching technologies",
    "To‘garak rahbarlariga yangi dasturlar va pedagogik texnologiyalarni o‘zlashtirish va ishlab chiqishda yordam berish", "Помощь руководителям кружков в освоении и разработке новых программ и педагогических технологий")]),
  ("#b45309", '<circle cx="9" cy="8" r="3.500"/><path d="M2.500 20c.500-3.500 3.300-6 6.500-6s6 2.500 6.500 6"/><path d="M16 4.500a3.500 3.500 0 0 1 0 7M18 14c2 .700 3.300 3 3.500 6"/>',
   ("Hamkorlıq hám ata-analar", "Partnerships and parents", "Hamkorlik va ota-onalar", "Партнёрство и родители"), [
   ("Joqarı oqıw orınlarında, ilimiy shólkemlerde hám óndiris kárxanalarında oqıwshılar ushın laboratoriya jumısların shólkemlestiriw",
    "Arranging lab work for students at universities, research institutions and companies, linking learning to industry and services",
    "Oliy ta’lim, ilmiy tashkilotlar va ishlab chiqarish korxonalarida o‘quvchilar uchun laboratoriya ishlarini tashkil etish",
    "Организация лабораторной практики учеников в вузах, научных организациях и на предприятиях"),
   ("Ata-analar menen birge oqıwshılardıń rawajlanıwın qollap-quwatlaw hám keyingi 10–15 jılda áhmiyetli bolatuǵın tarawlar boyınsha prezentaciyalar ótkeriw",
    "Working with parents to support each student’s development, and giving presentations on fields that will matter in the next 10–15 years",
    "Ota-onalar bilan hamkorlikda o‘quvchilar rivojlanishini qo‘llab-quvvatlash va kelgusi 10–15 yilda dolzarb bo‘ladigan sohalar bo‘yicha taqdimotlar o‘tkazish",
    "Поддержка развития учеников вместе с родителями и презентации о сферах, актуальных в ближайшие 10–15 лет")]),
  ("#2f8f5b", '<path d="M12 20V10M18 20V4M6 20v-4"/>',
   ("Kásiplik ósiw", "Professional growth", "Kasbiy o‘sish", "Профессиональный рост"), [
   ("Seminar, trening hám malaka asırıw baǵdarlamalarına qatnasıp, shet el tájiriybesin úyreniw hám nátiyjeli kásipke baǵdarlaw metodları boyınsha direktorǵa usınıslar kirgiziw",
    "Taking part in seminars, training and professional development, studying foreign experience and proposing effective career-guidance methods to the director",
    "Seminar, trening va malaka oshirish dasturlarida ishtirok etib, xorijiy tajribani o‘rganish va samarali kasbga yo‘naltirish metodlari bo‘yicha direktorga takliflar kiritish",
    "Участие в семинарах, тренингах и курсах повышения квалификации, изучение зарубежного опыта и предложения директору по эффективным методам профориентации")]),
 ],
}
DUTY_NOTE = {"adviser": (
  ("Qánigelestirilgen mektep másláhátshisiniń tiykarǵı wazıypaları hám maqsetleri tiykarında. Sonday-aq, nızam hújjetlerinde belgilengen basqa wákilliklerdi ámelge asıradı.",
   "Based on the official duties and goals of a specialized school counselor. Also carries out other duties set by law.",
   "Ixtisoslashtirilgan maktab maslahatchisining asosiy vazifa va maqsadlari asosida. Shuningdek, qonun hujjatlarida belgilangan boshqa vakolatlarni amalga oshiradi.",
   "На основе основных задач и целей консультанта специализированной школы. Также осуществляет иные полномочия, установленные законодательством."))}
# Personal contacts published with the person's consent: Latin name -> (phone, Telegram username)
PERSONAL = {"Nurnazar Uteniyazov": ("+998995833377", None), "Islam Pirniyazov": ("+998990187650", None), "Baxtiyar Perdebaev": ("+998886583234", "dizzy011"), "Azat Utepbergenov": ("+998933699682", None), "Qabil Orazbaev": ("+998944549095", None), "Gulziba Temirxanova": ("+998945970118", None), "Feruza Seytnazarova": ("+998944532628", None), "Alimbek Jumamuratov": (None, "mr_successor")}  # (merged leaders keep their contacts on the teacher profile)
# Extra roles beyond the main one (Latin name -> list of keys in EXTRA_ROLE)
EXTRA = {"Alimbek Jumamuratov": ["webadmin"]}
EXTRA_ROLE = {
 "webadmin": dict(
  name=("kegeyliqm.uz sayt administratorı", "Administrator of kegeyliqm.uz", "kegeyliqm.uz sayti administratori", "Администратор сайта kegeyliqm.uz"),
  duties=[("Mektep saytın 4 tilde islep shıǵıw, dizayn hám jańalaw", "Building, designing and updating the school website in 4 languages", "Maktab saytini 4 tilda ishlab chiqish, dizayn va yangilash", "Создание, дизайн и обновление сайта школы на 4 языках"),
          ("Domen, hosting hám sayttıń texnikalıq jumısı", "Domain, hosting and the technical side of the site", "Domen, hosting va saytning texnik ishi", "Домен, хостинг и техническая работа сайта"),
          ("Sayttaǵı maǵlıwmatlar boyınsha usınıs hám dúzetiwlerdi qabıllaw", "Receiving corrections and suggestions about the site", "Saytdagi ma’lumotlar bo‘yicha taklif va tuzatishlarni qabul qilish", "Приём исправлений и предложений по сайту")],
  card_h=("kegeyliqm.uz saytınıń administratorı", "Administrator of kegeyliqm.uz", "kegeyliqm.uz sayti administratori", "Администратор сайта kegeyliqm.uz"),
  card_p=("Mektep saytın 2024-jıldan beri islep shıǵıp, basqarıp keledi hám onıń domen hám hosting tólemlerin óz qarjısınan qollap-quwatlaydı.",
          "Has built and run the school website since 2024, and supports its domain and hosting costs from his own pocket.",
          "Maktab saytini 2024-yildan beri ishlab chiqib, boshqarib keladi va uning domen hamda hosting to‘lovlarini o‘z mablag‘idan qo‘llab-quvvatlaydi.",
          "С 2024 года создаёт и ведёт сайт школы и поддерживает оплату его домена и хостинга из собственных средств."),
  given=("Saytqa járdem", "Given to the site", "Saytga yordam", "Вклад в сайт"),
  since=("Administrator", "Administrator since", "Administrator", "Администратор с"),
  donate=("Saytımızdı qollap-quwatlaw", "Support our website", "Saytimizni qo‘llab-quvvatlash", "Поддержать сайт"),
  fix=("Saytta qátelik kórdińiz be? Jazıń", "Spotted a mistake on the site? Write", "Saytda xato ko‘rdingizmi? Yozing", "Нашли ошибку на сайте? Напишите"),
 ),
}
LINKEDIN = {"Alimbek Jumamuratov": "https://www.linkedin.com/in/alimbek-jumamuratov-a28072171/"}
X = {
 "direct_p": ("Tikkeley baylanıs ushın telefon yamasa Telegram.", "Call or message directly.", "To‘g‘ridan-to‘g‘ri bog‘lanish uchun telefon yoki Telegram.", "Позвоните или напишите напрямую."),
 "resp_n": ("{n} wazıypa · {g} baǵdar", "{n} duties · {g} areas", "{n} ta vazifa · {g} yo‘nalish", "{n} задач · {g} направлений"),
 "tgmsg": ("Telegramda jazıw", "Message on Telegram", "Telegramda yozish", "Написать в Telegram"),
 "back": ("Basshılıq hám xızmetkerler", "Leadership and staff", "Rahbariyat va xodimlar", "Руководство и сотрудники"),
 "duty_h": ("Juwapkershiligi", "Responsibilities", "Mas’uliyati", "Обязанности"),
 "about_h": ("Maǵlıwmat", "About", "Ma’lumot", "Сведения"),
 "contact_h": ("Baylanıs", "Contact", "Bog‘lanish", "Связаться"),
 "contact_p": ("Mektep arqalı baylanısıń: telefon yamasa Telegram. Jeke másláhát ushın aldın ala waqıt belgileń.",
               "Contact through the school by phone or Telegram. For a personal meeting, please book a time in advance.",
               "Maktab orqali bog‘laning: telefon yoki Telegram. Shaxsiy uchrashuv uchun oldindan vaqt belgilang.",
               "Свяжитесь через школу по телефону или в Telegram. Для личной встречи договоритесь о времени заранее."),
 "call": ("Qońıraw etiw", "Call the school", "Qo‘ng‘iroq qilish", "Позвонить"),
 "teaches": ("Muǵallim sıpatında da sabaq beredi", "Also teaches", "O‘qituvchi sifatida ham dars beradi", "Также преподаёт"),
 "tprof": ("Muǵallim profilin ashıw", "Open teacher profile", "O‘qituvchi profilini ochish", "Открыть профиль учителя"),
 "org_h": ("Mektep basqarıw dúzilisi", "School leadership structure", "Maktab boshqaruv tuzilmasi", "Структура руководства школы"),
 "org_p": ("Kartochkanı basıp, xızmetkerdiń profilin ashıń.", "Tap a card to open that person’s profile.", "Kartochkani bosib, xodim profilini oching.", "Нажмите на карточку, чтобы открыть профиль."),
 "here": ("Usı bet", "This page", "Shu sahifa", "Эта страница"),
 "reports": ("Basshısı", "Reports to", "Rahbari", "Подчиняется"),
 "lvl0": ("Mektep basshısı", "Head of school", "Maktab rahbari", "Руководитель школы"),
 "lvl1": ("Direktor orınbasarı", "Deputy director", "Direktor o‘rinbosari", "Заместитель директора"),
 "lvl2": ("Mektep xızmetkeri", "School staff", "Maktab xodimi", "Сотрудник школы"),
 "meet": ("Ushırasıwǵa jazılıw", "Request a meeting", "Uchrashuvga yozilish", "Записаться на встречу"),
 "meet_p": ("Ushırasıw ushın aldın ala waqıt belgileń.", "Book a time in advance for a personal meeting.", "Shaxsiy uchrashuv uchun oldindan vaqt belgilang.", "Договоритесь о времени личной встречи заранее."),
 "meet_msg": ("Assalawma áleykum, {n}! Men siz benen ushırasıw ushın waqıt belgilegim keledi. Atım: ", "Hello, {n}! I would like to book a time to meet you. My name is ", "Assalomu alaykum, {n}! Siz bilan uchrashish uchun vaqt belgilamoqchiman. Ismim: ", "Здравствуйте, {n}! Хочу договориться о встрече. Меня зовут "),
 "nav_duty": ("Juwapkershiligi", "Responsibilities", "Mas’uliyati", "Обязанности"),
 "nav_about": ("Maǵlıwmat", "About", "Ma’lumot", "Сведения"),
 "nav_org": ("Dúzilis", "Structure", "Tuzilma", "Структура"),
 "nav_sem": ("Seminarlar", "Seminars", "Seminarlar", "Семинары"),
 "team_h": ("Komanda", "The team", "Jamoa", "Команда"),
 "share": ("Bólisiw", "Share", "Ulashish", "Поделиться"),
 "copied": ("Silteme kóshirildi", "Link copied", "Havola nusxalandi", "Ссылка скопирована"),
 "open": ("Profil", "Profile", "Profil", "Профиль"),
 "desc": ("{n} — {r}, Kegeyli rayonı qánigelestirilgen mektebi.", "{n}, {r} at Kegeyli District Specialized School.",
          "{n} — {r}, Kegeyli tumani ixtisoslashtirilgan maktabi.", "{n} — {r}, Кегейлийская районная специализированная школа."),
}
def _svg(p, s=22, w=2):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
I_OK = '<path d="M5 12l5 5L20 7"/>'
I_INFO = '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.500h.01"/>'
I_PHONE = '<path d="M5 4h4l2 5-2.500 1.500a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>'
I_TG = '<path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/><path d="M9 13l8-6"/>'
I_SHARE = '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.600 13.500l6.800 4M15.400 6.500l-6.800 4"/>'
I_BOOK = '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 21V5M9 7h6"/>'

I_ORG = '<rect x="9" y="2" width="6" height="5" rx="1"/><rect x="2" y="16" width="6" height="5" rx="1"/><rect x="16" y="16" width="6" height="5" rx="1"/><path d="M12 7v4M5 16v-2.500h14V16M12 11v2.500"/>'
I_WEB = '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>'
I_CAL = '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M3 9h18M8 2v4M16 2v4M8 14h3"/>'

def level(r):
    return GROUP.get(r, 2)

def who(role, i=0):
    """The first person with this position, or None: {n, key, name, sub, photo (address of the round photo, '' without one)}. Pages that name the
    director or the counsellor ask here, so they follow a change in the portal."""
    n = next((k for k, x in enumerate(LEADERS) if x[2] == role), None)
    if n is None:
        return None
    s = slug(LEADERS[n][0])
    return dict(n=n, key=LEADERS[n][0], name=name(n, LANGS[i]), sub=sub_of(n), photo=f"photos/leaders/{s}-s.jpg" if os.path.exists(os.path.join(TP._PH, "leaders", s + "-s.jpg")) else "")

def org_chart(n, i, lang, up, href):
    """Director → deputies → staff, each a card linking to the profile; the current person is highlighted."""
    rows = {0: [], 1: [], 2: []}
    for k, l in enumerate(LEADERS):
        rows[level(l[2])].append(k)
    def node(k):
        l = LEADERS[k]; c = ROLECOL.get(l[2], "#0b7a8f"); nm_ = _html.escape(name(k, lang))
        ini = "".join(w[0] for w in name(k, lang).split()[:2])
        here = k == n
        inner = (f'<span class="ogav">{small(k, up, ini)}</span><span class="ogt"><b>{nm_}</b><small>{ROLES[l[2]][lang]}</small></span>'
                 + (f'<em>{X["here"][i]}</em>' if here else ""))
        return (f'<div class="ogn here" style="--ac:{c}" aria-current="page">{inner}</div>' if here
                else f'<a class="ogn" style="--ac:{c}" href="{href(sub_of(k))}">{inner}</a>')
    out = ""
    for lv in (0, 1, 2):
        if rows[lv]:
            out += f'<div class="ogrow l{lv}">' + "".join(node(k) for k in rows[lv]) + '</div>'
    return (f'<section class="tpsec" id="lp-org"><h2>{_svg(I_ORG, 26)} {X["org_h"][i]}</h2><p class="note">{X["org_p"][i]}</p>'
            f'<div class="ogchart">{out}</div></section>')

def body(sub, lang, up, href, ctx):
    i = LANGS.index(lang); esc = _html.escape; n = SUB[sub]
    la, cy, r = LEADERS[n]; nm = name(n, lang); col = ROLECOL.get(r, "#0b7a8f")
    ph_slug = slug(la); photo = os.path.exists(os.path.join(ctx["ROOT"], "photos", "leaders", ph_slug + ".jpg"))
    ini = "".join(w[0] for w in nm.split()[:2])
    av = f'<img src="{up}photos/leaders/{ph_slug}.jpg" alt="{esc(nm)}">' if photo else f'<span>{ini}</span>'
    port = TP.portrait("leaders", ph_slug, up, esc(nm), esc(nm + " — " + ROLES[r][lang]))
    # contacts
    from emails import EMAIL as _EM
    pc = PERSONAL.get(la) or (None, None)
    ph, tg = pc; em = _EM.get(la)
    parts = la.split()
    # meeting request: personal Telegram (prefilled), else e-mail, else school Telegram
    msg = X["meet_msg"][i].format(n=nm)
    from urllib.parse import quote
    if r == "director":
        meet = "#mf"
    elif tg:
        meet = f"https://t.me/{tg}?text={quote(msg)}"
    elif em:
        meet = f"mailto:{em}?subject={quote(X['meet'][i])}&body={quote(msg)}"
    else:
        meet = ctx["TG"]
    note = (f'<a class="lpmeet" href="{meet}"{"" if meet.startswith("#") else ' rel="noopener" target="_blank"'}>{_svg(I_CAL, 20)}<span><b>{X["meet"][i]}</b>'
            f'<small>{X["meet_p"][i]}</small></span><i aria-hidden="true">→</i></a>')
    quick, contact = TP.contact_block(i, up, ph, tg, em, (parts[-1], parts[0]), ROLES[r]["en"], sub, "lead-" + ph_slug, ctx, note=note, li=LINKEDIN.get(la))
    # hero chips: role, level, reports-to
    lv = level(r)
    xr = [EXTRA_ROLE[k] for k in EXTRA.get(la, [])]
    chips = f'<span class="tpchip lead">{ROLES[r][lang]}</span>' + "".join(f'<span class="tpchip lead lpx">{_svg(I_WEB, 15)} {e["name"][i]}</span>' for e in xr) + f'<span class="tpchip">{_svg(I_ORG, 16)} {X["lvl" + str(lv)][i]}</span>'
    if lv > 0:
        d = [k for k, l in enumerate(LEADERS) if l[2] == "director"]
        if d:
            chips += f'<a class="tpchip" href="{href(sub_of(d[0]))}">{X["reports"][i]}: {esc(name(d[0], lang))}</a>'
    hero = (f'<p class="rsback"><a href="{href("leadership/")}">← {X["back"][i]}</a></p>'
            f'<div class="tphero{" hasp" if port else ""}" style="--ac:{col}">{port or f'<div class="tpav">{av}</div>'}<div class="tpht"><h2>{esc(nm)}</h2>'
            f'<div class="tpchips">{chips}</div>{quick}</div></div>')
    full = ""
    if os.path.exists(os.path.join(ctx["ROOT"], "photos", "leaders", ph_slug + "-full.jpg")):
        full = (f'<figure class="lpfull"><img src="{up}photos/leaders/{ph_slug}-full.jpg" alt="{esc(nm)} — {ROLES[r][lang]}" width="1400" height="1050" loading="lazy">'
                f'<figcaption><b>{esc(nm)}</b><span>{ROLES[r][lang]}</span></figcaption></figure>')
    duties = "".join(f'<li><span>{_svg(I_OK, 16, 3)}</span>{d[i]}</li>' for d in DUTY.get(r, []) + [d for e in xr for d in e["duties"]])
    xcard = ""
    for e in xr:
        import donate as _DON
        given = sum(d[2] for d in _DON.DONATIONS if d[1] == la)
        _s = _DON.T["sum"][i]
        xcard += (f'<div class="card lpweb" id="lp-web"><div class="lpwh"><span>{_svg(I_WEB, 24)}</span><h3>{e["card_h"][i]}</h3></div><p>{e["card_p"][i]}</p>'
                  f'<div class="lpws"><div><b>2024</b><small>{e["since"][i]}</small></div><div><b>4</b><small>QQ · EN · UZ · RU</small></div>'
                  + (f'<div><b>{_DON._fmt(given)} {_s}</b><small>{e["given"][i]}</small></div>' if given else "") + '</div>'
                  f'<p class="btns"><a class="btn p" href="{href(_DON.SUB)}">♥ {e["donate"][i]} →</a>'
                  + (f'<a class="btn s" href="https://t.me/{tg}" rel="noopener" target="_blank">{e["fix"][i]}</a>' if tg else "") + '</p></div>')
    resp = ""
    if r in DUTY_GROUPS:
        grp = DUTY_GROUPS[r] + [("#0f766e", I_WEB, e["name"], e["duties"]) for e in xr]
        cards = "".join(f'<div class="card lprg" style="--ac:{c}"><div class="lprgh"><span>{_svg(ic, 22)}</span><h3>{t[i]}</h3><em>{len(items)}</em></div>'
                        f'<ul>' + "".join(f'<li><span>{_svg(I_OK, 14, 3)}</span>{esc(it[i])}</li>' for it in items) + '</ul></div>' for c, ic, t, items in grp)
        nn = sum(len(g[3]) for g in grp)
        resp = (f'<section class="tpsec lpresp" id="lp-duty"><h2>{_svg(I_OK, 26)} {X["duty_h"][i]}</h2>'
                f'<p class="lprn"><b>{X["resp_n"][i].format(n=nn, g=len(grp))}</b></p><div class="lprgs">{cards}</div>'
                + (f'<p class="note">{DUTY_NOTE[r][0][i]}</p>' if r in DUTY_NOTE else "") + '</section>')
        duties = ""
    duty = (f'<div class="card lpduty" id="lp-duty" style="--ac:{col}"><h3>{_svg(I_OK, 20)} {X["duty_h"][i]}</h3><ul>{duties}</ul></div>') if duties else ""
    info = LEADER_INFO.get(la, [])
    about = ""
    if info:
        about = f'<div class="card lpabout" id="lp-about"><h3>{_svg(I_INFO, 20)} {X["about_h"][i]}</h3><ul>' + "".join(f'<li>{esc(l[i])}</li>' for l in info) + '</ul></div>'
    certw = LF.section(la, i, up, href) if LF.has(la) else ""
    if certw:
        about = ""
    tj = teacher_of(n)
    tlink = ""
    if tj is not None:
        tlink = (f'<a class="card lpteach" href="{href(TP.sub_of(tj))}"><span>{_svg(I_BOOK, 22)}</span><div><b>{X["teaches"][i]}</b>'
                 f'<small>{X["tprof"][i]} →</small></div></a>')
    D = DIR.sections(i, href, dict(ctx, name=esc(nm), up=up)) if r == "director" else dict(top="", mid="", side="", bottom="")
    own = la == DIR.WHO
    if not own:   # another director: the meeting form and the hours stay, the message, the career and the course belong to the person
        D = dict(D, top="", mid="")
    sem = _SEM.for_person("lead:" + LEADERS[n][0], lang, href, TP.sub_of, sub_of)
    if sem:
        sem = f'<section class="tpsec" id="lp-sem">{sem}</section>'
    nav = [("tp-contact", X["ct_h"][i] if "ct_h" in X else TP.X["ct_h"][i], I_PHONE)] + ([("lp-duty", X["nav_duty"][i], I_OK)] if (duty or resp) else []) + \
          ([("lp-about", X["nav_about"][i], I_INFO)] if (about or certw) else []) + ([("lp-int", DIR.INT["nav"][i], I_BOOK)] if own else []) + ([("lp-sem", X["nav_sem"][i], I_BOOK)] if sem else []) + [("lp-org", X["nav_org"][i], I_ORG)]
    nav = '<nav class="tpnav">' + "".join(f'<a href="#{a_}">{_svg(ic, 16)} {t_}</a>' for a_, t_, ic in nav) + '</nav>'
    side = about + tlink + D["side"]
    if resp:
        return (f'{hero}{full}{nav}{D["top"]}<div class="actwo tprow">{contact}{xcard or side}</div>{resp}'
                + f'{certw}{D["mid"]}{D["bottom"]}{sem}{org_chart(n, i, lang, up, href)}{TP.share_js(i)}' + (TP.LB_JS if port else ''))
    return (f'{hero}{full}{nav}{D["top"]}{xcard}<div class="actwo tprow">{contact}{duty or side}</div>'
            + (f'<div class="actwo tprow">{side}</div>' if duty and side else "")
            + f'{certw}{D["mid"]}{D["bottom"]}{sem}{org_chart(n, i, lang, up, href)}{TP.share_js(i)}' + (TP.LB_JS if port else ''))

def desc(n):
    la, cy, r = LEADERS[n]
    return tuple(X["desc"][k].format(n=name(n, l), r=ROLES[r][l]) for k, l in enumerate(LANGS))
_STF.leaders(_sys.modules[__name__])   # names, phones and Telegram as they are in the portal
