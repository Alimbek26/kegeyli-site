# Teachers (from table 5 of "Kegeyli IM ko'rsatgich"). Only surname + first name, subject and category are published.
# Format: (Surname Firstname in Cyrillic, subject key, category key)
# subject keys: see SUBJECTS below; category keys: high, first, second, spec
TEACHERS = [
 ("Айназаров Ажинияз", "math", "high"), ("Айназаров Қурбаназар", "math", "high"),
 ("Айтмуратова Дилфуза", "eng", "high"), ("Аманбаева Қуралай", "eng", "spec"),
 ("Арзибаев Толисбай", "art", "spec"), ("Артикова Шахноза", "phys", "first"),
 ("Аташов Азиз", "chem", "high"), ("Бегалиева Жарқин", "kaa", "high"),
 ("Бердибаев Саламат", "math", "second"), ("Давирханов Женисбай", "math", "first"),
 ("Дилмуратов Дамир", "math", "second"), ("Елмуратова Тоти", "bio", "second"),
 ("Ережепов Зухратдин", "pe", "second"), ("Есбергенов Атабек", "math", "first"),
 ("Жалғасова Оркенай", "eng", "first"), ("Жангабаева Наргиза", "rob", "second"),
 ("Жарилқасинов Айназар", "hist", "high"), ("Жолдасбаев Базарбай", "kaa", "first"),
 ("Зарипбаев Ажиняз", "inf", "first"), ("Исмайлова Гулмира", "uzb", "high"),
 ("Кеунимжаев Абдуғаний", "phys", "first"), ("Мамутова Зинехан", "eng", "high"),
 ("Назбергенова Зияда", "eng", "first"), ("Оразалиева Рисгул", "math", "high"),
 ("Осербаева Зулфия", "eng", "first"), ("Пиримбетов Алписбай", "math", "high"),
 ("Салиева Элмира", "kaa", "high"), ("Сапаров Мансур", "math", "first"),
 ("Сарсенбаев Данияр", "phys", "high"), ("Сейтназаров Темирбек", "cqt", "spec"),
 ("Тажимуратова Зияда", "chem", "first"), ("Темирханова Айнура", "eng", "second"),
 ("Тулепов Султан", "hist", "high"), ("Узақбаева Айсанем", "rus", "high"),
 ("Умирбекова Фатима", "bio", "first"), ("Утениязова Абадан", "chem", "first"),
 ("Утешова Гулбахар", "tarb", "spec"), ("Худайбергенова Қумар", "math", "high"),
 ("Шукириллаев Науризбай", "inf", "first"), ("Қарлибаева Гулшахра", "kaa", "high"),
 ("Қудайбергенов Махмут", "geo", "first"), ("Қурбанбаева Малика", "phys", "first"),
 ("Қутлимуратов Сарманбек", "uzb", "high"),
 ("Бегдуллаев Дастанбек", "rus", "high"),   # added 2026-12-02; Oliy toifa from the 15.12.2026 attestation
]

# Leadership: (Latin name, Cyrillic name, role key). Add deputies here.
LEADERS = [   # shown in this order
 ("Feruza Nizamatdinova", "Феруза Низаматдинова", "director"),
 ("Nurnazar Uteniyazov", "Нурназар Утениязов", "dep_edu"),
 ("Alimbek Jumamuratov", "Алимбек Жумамуратов", "adviser"),
 ("Islam Pirniyazov", "Ислам Пирниязов", "dep_spirit"),
 ("Baxtiyar Perdebaev", "Бахтияр Пердебаев", "psych"),
 ("Azat Utepbergenov", "Азат Утепбергенов", "dep_econ"),
 ("Feruza Seytnazarova", "Феруза Сейтназарова", "librarian"),
 ("Qabil Orazbaev", "Кабыл Оразбаев", "accountant"),
 ("Gulziba Temirxanova", "Гулзиба Темирханова", "hr"),
 ("Temirbek Seytnazarov", "Темирбек Сейтназаров", "cqt_head"),
]

# Extra details shown on a leadership card (Latin name -> list of lines (kaa, en, uz, ru)).
# Alimbek Jumamuratov: from his portfolio (erp.maktab.uz). Not published: birth date, nationality, document numbers.
LEADER_INFO = {
 "Alimbek Jumamuratov": [
  ("Nókis mámleketlik pedagogikalıq institutı, 2022", "Nukus State Pedagogical Institute, 2022", "Nukus davlat pedagogika instituti, 2022", "Нукусский государственный педагогический институт, 2022"),
  ("Mektepte 2023-jıldan beri", "At the school since 2023", "Maktabda 2023-yildan beri", "В школе с 2023 года"),
  ("Joqarı kvalifikaciya kategoriyası (Oliy toifa), inglis tili muǵallimi — attestaciya 2025, 2030-jılǵa shekem", "Highest qualification category (Oliy toifa), English teacher — attestation 2025, valid until 2030", "Oliy toifa, ingliz tili o‘qituvchisi — attestatsiya 2025, 2030-yilgacha amal qiladi", "Высшая квалификационная категория (Oliy toifa), учитель английского языка — аттестация 2025, действует до 2030"),
  ("IELTS Academic 7.0 (C1), 2025 — Listening 9.0", "IELTS Academic 7.0 (C1), 2025 — Listening 9.0", "IELTS Academic 7.0 (C1), 2025 — Listening 9.0", "IELTS Academic 7.0 (C1), 2025 — Listening 9.0"),
  ("Qánigelestirilgen bilim beriw mákemeleri agentligi: mektep másláhátshileri ushın oqıw kursı (26–30 may 2025)", "Agency for Specialized Educational Institutions: training for school counselors (26–30 May 2025)", "Ixtisoslashtirilgan ta’lim muassasalari agentligi: maktab maslahatchilari uchun o‘quv kursi (2025-yil 26–30-may)", "Агентство специализированных образовательных учреждений: курс для школьных консультантов (26–30 мая 2025)"),
  ("British Council: Ullı Britaniya boyınsha sertifikatlanǵan másláhátshi (2026–2028)", "British Council certified UK counsellor (2026–2028)", "British Council: Buyuk Britaniya bo‘yicha sertifikatlangan maslahatchi (2026–2028)", "Сертифицированный консультант British Council по Великобритании (2026–2028)"),
  ("THE Accredited Counsellor 2025–26 (Times Higher Education)", "THE Accredited Counsellor 2025–26 (Times Higher Education)", "THE Accredited Counsellor 2025–26 (Times Higher Education)", "THE Accredited Counsellor 2025–26 (Times Higher Education)"),
  ("Udacity: Front-End Development Track (One Million Uzbek Coders), 2023", "Udacity: Front-End Development Track (One Million Uzbek Coders), 2023", "Udacity: Front-End Development Track (One Million Uzbek Coders), 2023", "Udacity: Front-End Development Track (One Million Uzbek Coders), 2023"),
  ("kegeyliqm.uz saytınıń administratorı (domen 2024-jıl dekabrde dizimge alınǵan)", "Administrator of kegeyliqm.uz (domain registered December 2024)", "kegeyliqm.uz sayti administratori (domen 2024-yil dekabrda ro‘yxatdan o‘tgan)", "Администратор сайта kegeyliqm.uz (домен зарегистрирован в декабре 2024)"),
 ],
}

ROLES = {
 "director": {"kaa": "Mektep direktorı", "en": "School Director", "uz": "Maktab direktori", "ru": "Директор школы"},
 "dep_edu": {"kaa": "Direktordıń oqıw isleri boyınsha orınbasarı", "en": "Deputy Director for Academic Affairs", "uz": "Direktorning o‘quv ishlari bo‘yicha o‘rinbosari", "ru": "Заместитель директора по учебной работе"},
 "dep_econ": {"kaa": "Direktordıń xojalıq isleri boyınsha orınbasarı", "en": "Deputy Director for Facilities", "uz": "Direktorning xo‘jalik ishlari bo‘yicha o‘rinbosari", "ru": "Заместитель директора по хозяйственной части"},
 "adviser": {"kaa": "Mektep másláhátshisi", "en": "School Counselor", "uz": "Maktab maslahatchisi", "ru": "Школьный консультант"},
 "psych": {"kaa": "Psixolog", "en": "Psychologist", "uz": "Psixolog", "ru": "Психолог"},
 "cqt_head": {"kaa": "Shaqırıwǵa shekemgi baslanǵısh tayarlıq basshısı", "en": "Head of Pre-conscription Training", "uz": "Chaqiruvga qadar boshlang‘ich tayyorgarlik rahbari", "ru": "Руководитель допризывной подготовки"},
 "librarian": {"kaa": "Kitapxanashı", "en": "Librarian", "uz": "Kutubxonachi", "ru": "Библиотекарь"},
 "accountant": {"kaa": "Buxgalter", "en": "Accountant", "uz": "Buxgalter", "ru": "Бухгалтер"},
 "hr": {"kaa": "Kadrlar boyınsha qánige", "en": "HR Specialist", "uz": "Kadrlar bo‘yicha mutaxassis", "ru": "Специалист по кадрам"},
 "dep_spirit": {"kaa": "Direktordıń ruwxıylıq hám aǵartıwshılıq isleri boyınsha orınbasarı", "en": "Deputy Director for Spiritual and Educational Affairs", "uz": "Direktorning ma’naviy-ma’rifiy ishlar bo‘yicha o‘rinbosari", "ru": "Заместитель директора по духовно-просветительской работе"},
}

SUBJECTS = {  # order = display order
 "math": {"kaa": "Matematika", "en": "Mathematics", "uz": "Matematika", "ru": "Математика"},
 "eng": {"kaa": "Ingliz tili", "en": "English", "uz": "Ingliz tili", "ru": "Английский язык"},
 "phys": {"kaa": "Fizika", "en": "Physics", "uz": "Fizika", "ru": "Физика"},
 "chem": {"kaa": "Ximiya", "en": "Chemistry", "uz": "Kimyo", "ru": "Химия"},
 "bio": {"kaa": "Biologiya", "en": "Biology", "uz": "Biologiya", "ru": "Биология"},
 "inf": {"kaa": "Informatika", "en": "Computer science", "uz": "Informatika", "ru": "Информатика"},
 "rob": {"kaa": "Robototexnika", "en": "Robotics", "uz": "Robototexnika", "ru": "Робототехника"},
 "kaa": {"kaa": "Qaraqalpaq tili hám ádebiyatı", "en": "Karakalpak language and literature", "uz": "Qoraqalpoq tili va adabiyoti", "ru": "Каракалпакский язык и литература"},
 "uzb": {"kaa": "Ózbek tili (mámleketlik til)", "en": "Uzbek (state language)", "uz": "O‘zbek tili (davlat tili)", "ru": "Узбекский язык (государственный)"},
 "rus": {"kaa": "Rus tili", "en": "Russian", "uz": "Rus tili", "ru": "Русский язык"},
 "hist": {"kaa": "Tariyx", "en": "History", "uz": "Tarix", "ru": "История"},
 "geo": {"kaa": "Geografiya", "en": "Geography", "uz": "Geografiya", "ru": "География"},
 "art": {"kaa": "Súwretlew óneri (ART)", "en": "Art", "uz": "Tasviriy san’at (ART)", "ru": "Изобразительное искусство (ART)"},
 "pe": {"kaa": "Dene tárbiyası", "en": "Physical education", "uz": "Jismoniy tarbiya", "ru": "Физическая культура"},
 "cqt": {"kaa": "Shaqırıwǵa shekemgi baslanǵısh tayarlıq", "en": "Pre-conscription training", "uz": "Chaqiruvga qadar boshlang‘ich tayyorgarlik", "ru": "Допризывная подготовка"},
 "tarb": {"kaa": "Tárbiya", "en": "Character education", "uz": "Tarbiya", "ru": "Воспитание"},
}

CATS = {
 "high": {"kaa": "Joqarı kategoriya", "en": "Highest category", "uz": "Oliy toifa", "ru": "Высшая категория"},
 "first": {"kaa": "Birinshi kategoriya", "en": "First category", "uz": "1-toifa", "ru": "Первая категория"},
 "second": {"kaa": "Ekinshi kategoriya", "en": "Second category", "uz": "2-toifa", "ru": "Вторая категория"},
 "spec": {"kaa": "Qánige", "en": "Specialist", "uz": "Mutaxassis", "ru": "Специалист"},
}

_MAP = {"а":"a","б":"b","в":"v","г":"g","д":"d","е":"e","ё":"yo","ж":"j","з":"z","и":"i","й":"y","к":"k","л":"l","м":"m",
 "н":"n","о":"o","п":"p","р":"r","с":"s","т":"t","у":"u","ф":"f","х":"x","ц":"ts","ч":"ch","ш":"sh","ъ":"’","ь":"",
 "э":"e","ю":"yu","я":"ya","ў":"w","қ":"q","ғ":"ǵ","ҳ":"h"}  # Karakalpak-style Latin spelling of names

# Exact spelling (as in the passport) where the automatic transliteration is not right.
# The keys stay as they are in TEACHERS: web addresses (slugs) and timetable matching keep using
# latin_raw() and the original Cyrillic, so links never change.
LATIN_EXACT = {"Давирханов Женисбай": "Daurxanov Jenisbay Torexan ulı"}
CYR_EXACT = {"Давирханов Женисбай": "Даурханов Женисбай"}      # Russian pages
def latin(name):
    return LATIN_EXACT.get(name) or latin_raw(name)
def cyr(name):
    return CYR_EXACT.get(name, name)
def shown(name, lang):
    """Name as displayed: Cyrillic on Russian pages, Latin otherwise."""
    return cyr(name) if lang == "ru" else latin(name)
def latin_raw(name):
    out = []
    for w in name.split():
        r = ""
        for i, ch in enumerate(w):
            lo = ch.lower(); v = _MAP.get(lo, ch)
            r += v.capitalize() if ch.isupper() and v else v
        out.append(r)
    return " ".join(out)
LEAD_SHOWN = {}   # Latin name of LEADERS -> (Latin, Cyrillic) as corrected in the portal (stafflive.leaders)
def lead_shown(la, cy, lang):
    return LEAD_SHOWN.get(la, (la, cy))[lang == "ru"]

import stafflive as _STF, sys as _sys   # people added, changed or gone in the portal (portal/sitestaff.html, sql/211)
_STF.teachers(_sys.modules[__name__])
