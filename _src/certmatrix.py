# "Student certificates" (certificates/), 4 languages: every current student × every subject with a certificate exam.
# The page reads live data from the portal database (portal/sql/28-cert-tracker.sql → cert_matrix()), so a new
# certificate, a chosen field or a "preparing" mark shows up at once — no rebuild needed.
# The colour rules are shared with the portal page certs.html: portal/cert-core.js (inlined here).
# Default responsible teachers come from the timetable: whoever teaches that subject in the student's class.
# They are also written to portal/data/cert-teachers.json for the portal page.
import json, os

SUB = "certificates/"
L = lambda a, b, c, d: (a, b, c, d)
ORDER = ("kaa", "en", "uz", "ru")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

NAME = L("Oqıwshılar sertifikatları", "Student certificates", "O‘quvchilar sertifikatlari", "Сертификаты учеников")
DESC = L("Hár bir oqıwshınıń hár bir pán boyınsha sertifikatı: kimde bar, kim tayarlanıp atır hám qaysı muǵallim juwapker. Maǵlıwmatlar portaldan janlı jańalanadı.",
         "Every student's certificates in every subject: who has one, who is preparing and which teacher is responsible. Updated live from the school portal.",
         "Har bir o‘quvchining har bir fan bo‘yicha sertifikati: kimda bor, kim tayyorlanmoqda va qaysi o‘qituvchi mas’ul. Ma’lumotlar portaldan jonli yangilanadi.",
         "Сертификаты каждого ученика по каждому предмету: у кого есть, кто готовится и какой учитель отвечает. Данные обновляются из портала в реальном времени.")

# matrix columns (same order as CERT.COLS in portal/cert-core.js): full name, short name
COLS = {
 "ma": (L("Matematika", "Maths", "Matematika", "Математика"), L("Mat", "Math", "Mat", "Мат")),
 "en": (L("Inglis tili", "English", "Ingliz tili", "Английский"), L("Ing", "Eng", "Ing", "Англ")),
 "fiz": (L("Fizika", "Physics", "Fizika", "Физика"), L("Fiz", "Phys", "Fiz", "Физ")),
 "kim": (L("Ximiya", "Chemistry", "Kimyo", "Химия"), L("Xim", "Chem", "Kim", "Хим")),
 "bio": (L("Biologiya", "Biology", "Biologiya", "Биология"), L("Bio", "Bio", "Bio", "Био")),
 "tar": (L("Tariyx", "History", "Tarix", "История"), L("Tar", "Hist", "Tar", "Ист")),
 "geo": (L("Geografiya", "Geography", "Geografiya", "География"), L("Geo", "Geo", "Geo", "Гео")),
 "kaa": (L("Qaraqalpaq tili", "Karakalpak", "Qoraqalpoq tili", "Каракалпакский"), L("QQ", "Kaa", "QQ", "Ккп")),
 "uz": (L("Ózbek tili", "Uzbek", "O‘zbek tili", "Узбекский"), L("Ózb", "Uzb", "O‘zb", "Узб")),
 "ru": (L("Rus tili", "Russian", "Rus tili", "Русский"), L("Rus", "Rus", "Rus", "Рус")),
 "ielts": (L("IELTS", "IELTS", "IELTS", "IELTS"), L("IELTS", "IELTS", "IELTS", "IELTS")),
 "sat": (L("SAT", "SAT", "SAT", "SAT"), L("SAT", "SAT", "SAT", "SAT")),
}
# DTM block subjects (field choice): short labels for the field chip
BLOCKS = {
 "ma": L("Matematika", "Maths", "Matematika", "Математика"), "fiz": L("Fizika", "Physics", "Fizika", "Физика"),
 "kim": L("Ximiya", "Chemistry", "Kimyo", "Химия"), "bio": L("Biologiya", "Biology", "Biologiya", "Биология"),
 "en": L("Shet tili", "Foreign language", "Chet tili", "Иностранный язык"), "tar": L("Tariyx", "History", "Tarix", "История"),
 "geo": L("Geografiya", "Geography", "Geografiya", "География"), "ona": L("Ana tili", "Mother tongue", "Ona tili", "Родной язык"),
 "uzb": L("Ózbek tili", "Uzbek", "O‘zbek tili", "Узбекский"), "rus": L("Rus tili", "Russian", "Rus tili", "Русский"),
 "huq": L("Huqıqtanıw", "Law", "Huquqshunoslik", "Право"),
}
# timetable subject -> column
TT_COL = {"Matematika": "ma", "Inglis til": "en", "Fizika": "fiz", "Ximiya": "kim", "Biologiya": "bio", "Tariyx": "tar",
          "Geografiya": "geo", "Ana til": "kaa", "Ozbek til": "uz", "Russ til": "ru"}

T = {
 "lead": L("Hár bir oqıwshı hám hár bir pán boyınsha: sertifikatı barma, kim tayarlanıp atır hám qaysı muǵallim juwapker. Katakshanı basıń — tolıq maǵlıwmat ashıladı.",
           "For every student and every subject: do they have a certificate, who is preparing and which teacher is responsible. Tap a cell for details.",
           "Har bir o‘quvchi va har bir fan bo‘yicha: sertifikati bormi, kim tayyorlanmoqda va qaysi o‘qituvchi mas’ul. Katakni bosing — batafsil ma’lumot ochiladi.",
           "По каждому ученику и предмету: есть ли сертификат, кто готовится и какой учитель отвечает. Нажмите на ячейку — откроются подробности."),
 "rule": L("Oqıwshı baǵdarın tańlaǵannan keyin tek kerekli pánler qızıl bolıp qaladı: 1-blok, 2-blok hám májbúriy blok (ana tili, matematika, tariyx). Qalǵanları sur bolıp kórinedi.",
           "Once a student chooses a field, only the subjects they need stay red: block 1, block 2 and the mandatory block (mother tongue, maths, history). The rest turn grey.",
           "O‘quvchi yo‘nalishini tanlagandan keyin faqat kerakli fanlar qizil bo‘lib qoladi: 1-blok, 2-blok va majburiy blok (ona tili, matematika, tarix). Qolganlari kulrang bo‘ladi.",
           "Когда ученик выбирает направление, красными остаются только нужные предметы: 1-й блок, 2-й блок и обязательный блок (родной язык, математика, история). Остальные становятся серыми."),
 "k1": L("oqıwshınıń jaramlı sertifikatı bar", "students hold a valid certificate", "o‘quvchida amaldagi sertifikat bor", "учеников с действующим сертификатом"),
 "k2": L("jaramlı sertifikat", "valid certificates", "amaldagi sertifikat", "действующих сертификатов"),
 "k3": L("10–11-klass oqıwshılarında sertifikat bar", "of grade 10–11 students have one", "10–11-sinf o‘quvchilarida sertifikat bor", "учеников 10–11 классов имеют сертификат"),
 "k4": L("oqıwshı baǵdarın tańlaǵan", "students have chosen a field", "o‘quvchi yo‘nalishini tanlagan", "учеников выбрали направление"),
 "q": L("Atı boyınsha izlew", "Search by name", "Ism bo‘yicha qidirish", "Поиск по имени"),
 "allc": L("Barlıq klasslar", "All classes", "Barcha sinflar", "Все классы"),
 "alls": L("Barlıq pánler", "All subjects", "Barcha fanlar", "Все предметы"),
 "allt": L("Barlıq muǵallimler", "All teachers", "Barcha o‘qituvchilar", "Все учителя"),
 "allst": L("Barlıq jaǵdaylar", "All statuses", "Barcha holatlar", "Все статусы"),
 "allf": L("Barlıq oqıwshılar", "All students", "Barcha o‘quvchilar", "Все ученики"),
 "f1": L("Baǵdarı tańlanǵan", "Field chosen", "Yo‘nalishi tanlangan", "Направление выбрано"),
 "f0": L("Baǵdarı tańlanbaǵan", "No field yet", "Yo‘nalishi tanlanmagan", "Направление не выбрано"),
 "so0": L("Kóp sertifikat", "Most certificates", "Ko‘p sertifikat", "Больше сертификатов"),
 "so1": L("Atı boyınsha (A–Z)", "Name (A–Z)", "Ism bo‘yicha (A–Z)", "По имени (A–Z)"),
 "so2": L("Klass boyınsha", "By class", "Sinf bo‘yicha", "По классам"),
 "so3": L("Kerekli sertifikatlar", "Required certificates", "Kerakli sertifikatlar", "Нужные сертификаты"),
 "rst": L("Tazalaw", "Reset", "Tozalash", "Сбросить"),
 "stu": L("Oqıwshı", "Student", "O‘quvchi", "Ученик"),
 "tot": L("Jámi", "Total", "Jami", "Всего"),
 "more": L("Taǵı kórsetiw", "Show more", "Yana ko‘rsatish", "Показать ещё"),
 "count": L("{a} / {b} oqıwshı", "{a} of {b} students", "{a} / {b} o‘quvchi", "{a} из {b} учеников"),
 "none": L("Bul filtrler boyınsha oqıwshı tabılmadı.", "No students match these filters.", "Bu filtrlar bo‘yicha o‘quvchi topilmadi.", "Нет учеников по этим фильтрам."),
 "loading": L("Júklenbekte…", "Loading…", "Yuklanmoqda…", "Загрузка…"),
 "offline": L("Maǵlıwmatlardı júklew múmkin bolmadı. Internetti tekserip, betti jańalań.", "Could not load the data. Check your connection and refresh the page.", "Ma’lumotlarni yuklab bo‘lmadi. Internetni tekshirib, sahifani yangilang.", "Не удалось загрузить данные. Проверьте интернет и обновите страницу."),
 "updated": L("Portaldan jańalandı: {t}", "Updated from the portal: {t}", "Portaldan yangilandi: {t}", "Обновлено из портала: {t}"),
 "pdf": L("Esabattı júklep alıw (PDF)", "Download the report (PDF)", "Hisobotni yuklab olish (PDF)", "Скачать отчёт (PDF)"),
 "pdf_n": L("qaraqalpaq tilinde, {d}, {m} MB", "in Karakalpak, {d}, {m} MB", "qoraqalpoq tilida, {d}, {m} MB", "на каракалпакском языке, {d}, {m} МБ"),
 "privacy": L("Sertifikat nomerleri, fayllar hám jeke maǵlıwmatlar kórsetilmeydi.", "Certificate numbers, files and personal data are not shown.", "Sertifikat raqamlari, fayllar va shaxsiy ma’lumotlar ko‘rsatilmaydi.", "Номера сертификатов, файлы и личные данные не показываются."),
 "s_g": L("Sertifikatı bar", "Has a certificate", "Sertifikati bor", "Есть сертификат"),
 "s_b": L("Imtixanǵa jazılǵan", "Registered for the exam", "Imtihonga yozilgan", "Записан на экзамен"),
 "s_y": L("Tayarlanıp atır", "Preparing", "Tayyorlanmoqda", "Готовится"),
 "s_r": L("Sertifikat kerek", "Certificate needed", "Sertifikat kerak", "Нужен сертификат"),
 "s_o": L("Múddeti ótken", "Expired", "Muddati o‘tgan", "Срок истёк"),
 "s_n": L("Baǵdarına kerek emes", "Not needed for the field", "Yo‘nalishiga kerak emas", "Не нужен для направления"),
 "s_need": L("Astı sızılǵan — baǵdarına kerekli pán", "Underlined — needed for the field", "Tagiga chizilgan — yo‘nalishga kerakli fan", "Подчёркнуто — нужно для направления"),
 "s_x": L("Ixtıyarıy — joq", "Optional — none", "Ixtiyoriy — yo‘q", "Необязательно — нет"),
 "x_x": L("Xalıqaralıq sertifikat — ixtıyarıy, shet el universitetleri ushın. IELTS inglis tili baǵanasında da esapqa alınadı; SAT DTM matematikası ornına ótpeydi.", "International certificate — optional, for universities abroad. IELTS also counts in the English column; SAT does not replace the DTM maths certificate.", "Xalqaro sertifikat — ixtiyoriy, xorijiy universitetlar uchun. IELTS ingliz tili ustunida ham hisoblanadi; SAT DTM matematikasi o‘rniga o‘tmaydi.", "Международный сертификат — необязателен, для зарубежных вузов. IELTS учитывается и в столбце английского; SAT не заменяет сертификат по математике для DTM."),
 "s_e": L("5–7-klass: ele erte", "Grades 5–7: not yet", "5–7-sinf: hali erta", "5–7 классы: пока рано"),
 "x_n": L("Bul pán oqıwshınıń tańlaǵan baǵdarına kerek emes.", "This subject is not needed for the student's chosen field.", "Bu fan o‘quvchining tanlagan yo‘nalishiga kerak emas.", "Этот предмет не нужен для выбранного направления."),
 "x_e": L("5–7-klass oqıwshılarınan sertifikat ele talap etilmeydi.", "Certificates are not expected from grades 5–7 yet.", "5–7-sinf o‘quvchilaridan sertifikat hali talab qilinmaydi.", "От учеников 5–7 классов сертификаты пока не требуются."),
 "nat": L("Milliy sertifikat", "National certificate", "Milliy sertifikat", "Национальный сертификат"),
 "ielts": L("IELTS Academic", "IELTS Academic", "IELTS Academic", "IELTS Academic"),
 "sat": L("Digital SAT", "Digital SAT", "Digital SAT", "Digital SAT"),
 "other": L("Xalıqaralıq sertifikat", "International certificate", "Xalqaro sertifikat", "Международный сертификат"),
 "res": L("Nátiyje", "Score", "Natija", "Результат"),
 "valid": L("{d} shekem jaramlı", "Valid until {d}", "{d} gacha amal qiladi", "Действует до {d}"),
 "exp": L("Múddeti ótken: {d}", "Expired: {d}", "Muddati o‘tgan: {d}", "Срок истёк: {d}"),
 "prep": L("Tayarlaǵan muǵallim", "Prepared by", "Tayyorlagan o‘qituvchi", "Подготовил(а)"),
 "helped": L("Járdem bergen muǵallim", "Teacher who helped", "Yordam bergan o‘qituvchi", "Помог учитель"),
 "resp": L("Juwapker muǵallim", "Responsible teacher", "Mas’ul o‘qituvchi", "Ответственный учитель"),
 "notrec": L("Ele kiritilmegen", "Not recorded yet", "Hali kiritilmagan", "Пока не указан"),
 "notas": L("Belgilenbegen", "Not assigned", "Biriktirilmagan", "Не назначен"),
 "dflt": L("Klassta usı pándi oqıtadı", "Teaches this subject in the class", "Sinfda shu fanni o‘qitadi", "Ведёт этот предмет в классе"),
 "assigned": L("Arnawlı belgilengen", "Specially assigned", "Maxsus biriktirilgan", "Назначен отдельно"),
 "exam": L("Imtixan sánesi", "Exam date", "Imtihon sanasi", "Дата экзамена"),
 "tpage": L("Muǵallim beti", "Teacher page", "O‘qituvchi sahifasi", "Страница учителя"),
 "field": L("Baǵdar", "Field", "Yo‘nalish", "Направление"),
 "nofield": L("Baǵdar ele tańlanbaǵan", "Field not chosen yet", "Yo‘nalish hali tanlanmagan", "Направление ещё не выбрано"),
 "b1": L("1-blok", "Block 1", "1-blok", "1-й блок"), "b2": L("2-blok", "Block 2", "2-blok", "2-й блок"),
 "mand": L("Májbúriy blok", "Mandatory block", "Majburiy blok", "Обязательный блок"),
 "native": L("Ana tili", "Mother tongue", "Ona tili", "Родной язык"),
 "need": L("kerekli", "required", "kerakli", "нужных"),
 "close": L("Jabıw", "Close", "Yopish", "Закрыть"),
 "byclass": L("Klasslar", "Classes", "Sinflar", "Классы"),
 "prog": L("Nátiyjeler dinamikası", "Progress over time", "Natijalar dinamikasi", "Динамика результатов"),
 "prog_go": L("Nátiyjeler dinamikası ↓", "Progress over time ↓", "Natijalar dinamikasi ↓", "Динамика результатов ↓"),
 "prog_lead": L("Mektep oqıwshıları hár ayda neshe sertifikat alǵanı — házirgi oqıwshılar hám pitkeriwshiler (atları kórsetilmeydi). Sertifikat berilgen sánesi boyınsha.",
                "How many certificates our students earned each month — current students and graduates (names not shown). By the date each certificate was issued.",
                "Maktab o‘quvchilari har oyda nechta sertifikat olgani — hozirgi o‘quvchilar va bitiruvchilar (ismlari ko‘rsatilmaydi). Sertifikat berilgan sana bo‘yicha.",
                "Сколько сертификатов наши ученики получали каждый месяц — нынешние ученики и выпускники (без имён). По дате выдачи сертификата."),
 "p_year": L("sertifikat bul oqıw jılında ({y})", "certificates this school year ({y})", "sertifikat shu o‘quv yilida ({y})", "сертификатов в этом учебном году ({y})"),
 "p_vs": L("ótken jıldıń usı waqtında: {n}", "same point last year: {n}", "o‘tgan yilning shu vaqtida: {n}", "к этому же времени в прошлом году: {n}"),
 "p_month": L("sertifikat usı ayda", "certificates this month", "sertifikat shu oyda", "сертификатов в этом месяце"),
 "p_prev": L("ótken ayda: {n}", "last month: {n}", "o‘tgan oyda: {n}", "в прошлом месяце: {n}"),
 "p_all": L("sertifikat barlıq waqıt ishinde", "certificates in total", "sertifikat jami", "сертификатов всего"),
 "p_since": L("{y} jıldan beri", "since {y}", "{y} yildan beri", "с {y} года"),
 "p_monthly": L("Hár ayda alınǵan sertifikatlar, sońǵı 24 ay", "Certificates earned per month, last 24 months", "Har oyda olingan sertifikatlar, so‘nggi 24 oy", "Сертификаты по месяцам, последние 24 месяца"),
 "p_nat": L("Milliy", "National", "Milliy", "Национальные"),
 "p_intl": L("Xalıqaralıq (IELTS, SAT)", "International (IELTS, SAT)", "Xalqaro (IELTS, SAT)", "Международные (IELTS, SAT)"),
 "p_tip": L("{m}: {t} sertifikat · milliy {n} · xalıqaralıq {i}", "{m}: {t} certificates · national {n} · international {i}", "{m}: {t} sertifikat · milliy {n} · xalqaro {i}", "{m}: {t} сертификатов · национальных {n} · международных {i}"),
 "p_subj": L("Pánler boyınsha: bul oqıw jılı hám ótken oqıw jılı", "By subject: this school year and last school year", "Fanlar bo‘yicha: shu o‘quv yili va o‘tgan o‘quv yili", "По предметам: этот и прошлый учебный год"),
 "p_groups": L("Tayarlıq toparlarınıń nátiyjesi", "Preparation group results", "Tayyorlov guruhlari natijasi", "Результаты групп подготовки"),
 "p_groups_note": L("Toparǵa qosılǵannan keyin usı pán boyınsha sertifikat alǵan oqıwshılar.", "Students who earned a certificate in the group's subject after joining it.", "Guruhga qo‘shilgandan keyin shu fan bo‘yicha sertifikat olgan o‘quvchilar.", "Ученики, получившие сертификат по предмету группы после вступления в неё."),
 "p_got": L("Sertifikat alǵanlar", "Earned a certificate", "Sertifikat olganlar", "Получили сертификат"),
 "p_nogroups": L("Tayarlıq toparları dúzilgennen keyin olardıń nátiyjesi usı jerde kórinedi.", "Group results will appear here once preparation groups are created.", "Tayyorlov guruhlari yaratilgandan keyin ularning natijasi shu yerda ko‘rinadi.", "Результаты появятся здесь, когда будут созданы группы подготовки."),
 "p_table": L("Kesteni kórsetiw", "Show as a table", "Jadval ko‘rinishida", "Показать таблицей"),
 "p_mon": L("Ay", "Month", "Oy", "Месяц"),
 "p_tot": L("Jámi", "Total", "Jami", "Всего"),
 "months": L(["Yan", "Fev", "Mar", "Apr", "May", "Iyun", "Iyul", "Avg", "Sen", "Okt", "Noy", "Dek"], ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
             ["Yan", "Fev", "Mar", "Apr", "May", "Iyun", "Iyul", "Avg", "Sen", "Okt", "Noy", "Dek"], ["янв", "фев", "мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"]),
 "subj": L("Pán", "Subject", "Fan", "Предмет"),
 "grp": L("Tayarlıq toparı", "Preparation group", "Tayyorlov guruhi", "Группа подготовки"),
 "allg": L("Barlıq toparlar", "All groups", "Barcha guruhlar", "Все группы"),
 "when": L("Kúnleri hám waqtı", "Days and time", "Kunlari va vaqti", "Дни и время"),
 "where": L("Orın", "Place", "Joyi", "Место"),
 "room": L("Mektepte, {r}-xana", "At school, room {r}", "Maktabda, {r}-xona", "В школе, кабинет {r}"),
 "school": L("Mektepte", "At school", "Maktabda", "В школе"),
 "outside": L("Mektepten sırtta", "Outside school", "Maktabdan tashqarida", "Вне школы"),
 "map": L("Kartada ashıw", "Open on the map", "Xaritada ochish", "Открыть на карте"),
 "period": L("Múddeti", "Period", "Muddati", "Период"),
 "gteach": L("Sabaq beredi", "Taught by", "Dars beradi", "Ведёт"),
 "gmem": L("{n} oqıwshı", "Students: {n}", "{n} o‘quvchi", "учеников: {n}"),
 "ingrp": L("Tayarlıq toparında sabaq beredi", "Teaches the preparation group", "Tayyorlov guruhida dars beradi", "Ведёт группу подготовки"),
 "days": L(["Dú", "Si", "Sá", "Pi", "Ju", "Sh", "Ek"], ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], ["Du", "Se", "Ch", "Pa", "Ju", "Sh", "Ya"], ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]),
 "cls_n": L("{a} / {b} oqıwshıda bar", "{a} of {b} have one", "{a} / {b} o‘quvchida bor", "есть у {a} из {b}"),
}


def _teacher_index():
    """Default responsible teachers per class and column, and the teachers' names (4 languages) and photos."""
    import classpg as CP, tprofile as TP
    from teachers import TEACHERS
    tt = json.load(open(os.path.join(HERE, "timetable.json"), encoding="utf-8"))
    ctx = {"tt": tt, "M": TP.tt_index(tt)}
    slug = lambda j: TP.sub_of(j).rstrip("/").split("/")[-1]
    dflt, names = {}, {}
    for c in CP.CLASSES:
        per = {}
        for (j, s), _n in CP.teachers_of(c, ctx):
            k = TT_COL.get(s)
            if not k:
                continue
            sl = slug(j)
            per.setdefault(k, [])
            if sl not in per[k]:
                per[k].append(sl)
            if sl not in names:
                ph = os.path.exists(os.path.join(ROOT, "photos", "teachers", sl + ".jpg"))
                names[sl] = [[TP.name(j, l) for l in ORDER], ph]
        dflt[c] = per
    import teachers as TE
    for j in range(len(TE.TEACHERS)):   # a certificate may name any teacher (sql/189), also one without lessons in these subjects
        sl = slug(j)
        if sl not in names:
            names[sl] = [[TP.name(j, l) for l in ORDER], os.path.exists(os.path.join(ROOT, "photos", "teachers", sl + ".jpg"))]
    return list(CP.CLASSES), dflt, names


def write_portal(root):
    """portal/data/cert-teachers.json: default responsible teachers for the portal page certs.html."""
    classes, dflt, names = _teacher_index()
    d = os.path.join(root, "portal", "data"); os.makedirs(d, exist_ok=True)
    import dtm
    pairs = {}
    for pr in dtm.PROG:
        pairs[(pr[2], pr[3])] = pairs.get((pr[2], pr[3]), 0) + 1
    pairs = [list(k) for k, _ in sorted(pairs.items(), key=lambda kv: -kv[1])]
    data = {"classes": classes, "dflt": dflt, "teachers": {k: v[0] for k, v in names.items()}, "pairs": pairs,
            "cols": {k: list(v[0]) for k, v in COLS.items()}, "short": {k: list(v[1]) for k, v in COLS.items()},
            "blocks": {k: list(v) for k, v in BLOCKS.items()}}
    with open(os.path.join(d, "cert-teachers.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))


# Reads cert_matrix() once and keeps it for 2 minutes in the browser: the certificates page, groups page, student
# and teacher profiles and the home page share it, so moving between them is instant.
CMGET = r"""window.cmGet=window.cmGet||function(u,k){var KEY='kq-cm',now=Date.now(),c=null;try{c=JSON.parse(localStorage.getItem(KEY)||'null')}catch(e){}
if(c&&c.d&&now-c.t<120000)return Promise.resolve(c.d);
return fetch(u,{method:'POST',headers:{'Content-Type':'application/json',apikey:k,Authorization:'Bearer '+k},body:'{}'}).then(function(r){if(!r.ok)throw new Error(r.status);return r.json()})
.then(function(d){try{localStorage.setItem(KEY,JSON.stringify({t:Date.now(),d:d}))}catch(e){}return d}).catch(function(e){if(c&&c.d)return c.d;throw e})};"""
_CACHE = {}
_CSN = ("Statistika", "Statistics", "Statistika", "Статистика")
_CPN = ("Tayarlıq toparları", "Preparation groups", "Tayyorlov guruhlari", "Группы подготовки")
def body(i, lang, sb_url, sb_key, teachers_href, up):
    if "t" not in _CACHE:
        _CACHE["t"] = _teacher_index()
        _CACHE["core"] = open(os.path.join(ROOT, "portal", "cert-core.js"), encoding="utf-8").read()
    classes, dflt, names = _CACHE["t"]
    data = {"t": {k: v[i] for k, v in T.items()}, "lang": lang, "sb": [sb_url, sb_key],
            "cols": {k: [v[0][i], v[1][i]] for k, v in COLS.items()}, "blocks": {k: v[i] for k, v in BLOCKS.items()},
            "classes": classes, "dflt": dflt, "tn": {k: [v[0][i], v[1]] for k, v in names.items()},
            "th": teachers_href, "up": up}
    tx = data["t"]
    legend = "".join(f'<span><i class="cm-k k-{k}"></i>{tx["s_" + k]}</span>' for k in "gbyrone") + f'<span><i class="cm-k cm-kn"></i>{tx["s_need"]}</span>'
    return (f'<p class="lead2">{tx["lead"]}</p>'
            f'<div class="cm-kpis" id="cm-kpis" aria-live="polite"><div class="cm-kpi skel"></div><div class="cm-kpi skel"></div><div class="cm-kpi skel"></div><div class="cm-kpi skel"></div></div>'
            f'<p class="cm-rule">{tx["rule"]} <a href="#progress">{tx["prog_go"]}</a> · <a href="{teachers_href.replace("teachers/", "")}certificates/groups/">{_CPN[i]} →</a> · <a href="{teachers_href.replace("teachers/", "")}certificates/statistics/">{_CSN[i]} →</a></p>'
            f'<p class="cm-pdf" id="cm-pdf" hidden><a class="btn p" href="/{PDF}" download>{tx["pdf"]}</a> <span></span></p>'
            f'<div class="cm-classes" id="cm-classes" role="group" aria-label="{tx["byclass"]}"></div>'
            f'<div class="cm-bar" id="cm-bar">'
            f'<input id="cm-q" type="search" placeholder="{tx["q"]}" aria-label="{tx["q"]}" autocomplete="off">'
            f'<select id="cm-fc" aria-label="{tx["allc"]}"></select><select id="cm-fs" aria-label="{tx["alls"]}"></select>'
            f'<select id="cm-ft" aria-label="{tx["allt"]}"></select><select id="cm-fst" aria-label="{tx["allst"]}"></select>'
            f'<select id="cm-ff" aria-label="{tx["field"]}"></select><select id="cm-fg" aria-label="{tx["grp"]}" hidden></select><select id="cm-so" aria-label="{tx["so0"]}"></select>'
            f'<button type="button" id="cm-rst">{tx["rst"]}</button></div>'
            f'<div class="cm-legend">{legend}</div>'
            f'<div class="cm-tw"><table class="cm-t"><thead id="cm-th"></thead><tbody id="cm-bd"><tr><td class="cm-load">{tx["loading"]}</td></tr></tbody></table></div>'
            f'<div class="cm-more" id="cm-more"></div>'
            f'<p class="cm-foot"><span id="cm-upd"></span> {tx["privacy"]}</p>'
            f'<section class="cm-prog" id="progress" aria-labelledby="cm-ph"><h2 id="cm-ph">{tx["prog"]}</h2><p class="cm-plead">{tx["prog_lead"]}</p>'
            f'<div class="cm-pk" id="cm-pk"></div>'
            f'<figure class="cm-fig"><figcaption>{tx["p_monthly"]}</figcaption><div class="cm-leg"><span><i class="cm-sw n"></i>{tx["p_nat"]}</span><span><i class="cm-sw i"></i>{tx["p_intl"]}</span></div>'
            f'<div class="cm-mch" id="cm-mch"></div><details class="cm-tv"><summary>{tx["p_table"]}</summary><div id="cm-mtab"></div></details></figure>'
            f'<figure class="cm-fig"><figcaption>{tx["p_subj"]}</figcaption><div class="cm-leg" id="cm-sleg"></div><div id="cm-sch"></div></figure>'
            f'<figure class="cm-fig"><figcaption>{tx["p_groups"]}</figcaption><p class="cm-note">{tx["p_groups_note"]}</p><div id="cm-gch"></div></figure>'
            f'<div class="cm-tip" id="cm-tip" role="tooltip" hidden></div></section>'
            f'<dialog class="cm-dlg" id="cm-dlg"><div class="cm-dh" id="cm-dh"></div><div class="cm-db" id="cm-db"></div></dialog>'
            f'<noscript><p>{tx["offline"]}</p></noscript>'
            f'<script>{_CACHE["core"]}{CMGET}</script>'
            f'<script>var CMD={json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script><script>{JS}</script>')


PDF = SUB + "sertifikatlar-esabati.pdf"   # made after the build by _src/certpdf.py; the button stays hidden when the file is not there
JS = r"""
(function(){var p=document.getElementById('cm-pdf');if(!p)return;fetch(p.querySelector('a').getAttribute('href'),{method:'HEAD'}).then(function(r){
if(!r.ok||!/pdf/.test(r.headers.get('content-type')||''))return;var n=+r.headers.get('content-length')||0,d=new Date(r.headers.get('last-modified')||Date.now());
var z=function(x){return ('0'+x).slice(-2)};p.querySelector('span').textContent=CMD.t.pdf_n.replace('{d}',z(d.getDate())+'.'+z(d.getMonth()+1)+'.'+d.getFullYear()).replace('{m}',(n/1048576).toFixed(1));p.hidden=false}).catch(function(){})})();
(function(){
var D=CMD,T=D.t,C=CERT,$=function(id){return document.getElementById(id)},S=[],PAGE=50,shown=PAGE,AT=null;
var esc=function(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
var fill=function(s,o){return s.replace(/\{(\w+)\}/g,function(_,k){return o[k]})};
var cname=function(k){return D.cols[k][0]},cshort=function(k){return D.cols[k][1]};
var ini=function(n){var w=String(n).split(' ');return (w[1]?w[1][0]:'')+(w[0]?w[0][0]:'')};
var tname=function(sl){return D.tn[sl]?D.tn[sl][0]:sl};
var fmtD=function(d){if(!d)return '';var p=String(d).slice(0,10).split('-');return p[2]+'.'+p[1]+'.'+p[0]};
function respOf(s,k){var tr=s.tracks[k];if(tr&&tr.teacher)return {list:[tr.teacher],own:1};var g=(s.groups[k]||[]).map(function(x){return x.teacher}).filter(Boolean);if(g.length)return {list:g.filter(function(v,i){return g.indexOf(v)===i}),own:2};return {list:(D.dflt[s.cls]||{})[k]||[],own:0}}
var G=[];
var TEACH=[];
function opts(){
  var keep={};['cm-fc','cm-fs','cm-ft','cm-fst','cm-ff','cm-fg','cm-so'].forEach(function(id){keep[id]=$(id).value});
  $('cm-fc').innerHTML='<option value="">'+esc(T.allc)+'</option>'+D.classes.map(function(c){return '<option>'+esc(c)+'</option>'}).join('');
  $('cm-fs').innerHTML='<option value="">'+esc(T.alls)+'</option>'+C.COLS.map(function(k){return '<option value="'+k+'">'+esc(cname(k))+'</option>'}).join('');
  $('cm-ft').innerHTML='<option value="">'+esc(T.allt)+'</option>'+TEACH.map(function(s){return '<option value="'+esc(s)+'">'+esc(tname(s))+'</option>'}).join('');
  $('cm-fst').innerHTML='<option value="">'+esc(T.allst)+'</option>'+'grbyo'.split('').map(function(k){return '<option value="'+k+'">'+esc(T['s_'+k])+'</option>'}).join('');
  $('cm-fg').innerHTML='<option value="">'+esc(T.allg)+'</option>'+G.map(function(g){return '<option value="'+g.i+'">'+esc(cshort(g.subject)+' · '+g.title)+'</option>'}).join('');$('cm-fg').hidden=!G.length;
  $('cm-ff').innerHTML='<option value="">'+esc(T.allf)+'</option><option value="1">'+esc(T.f1)+'</option><option value="0">'+esc(T.f0)+'</option>';
  $('cm-so').innerHTML=['so0','so3','so1','so2'].map(function(k,i){return '<option value="'+['0','3','1','2'][i]+'">'+esc(T[k])+'</option>'}).join('');
  for(var id in keep)$(id).value=keep[id]||(id==='cm-so'?'0':'');
}
function readUrl(){try{var p=new URLSearchParams(location.search);[['q','cm-q'],['c','cm-fc'],['s','cm-fs'],['t','cm-ft'],['st','cm-fst'],['f','cm-ff'],['g','cm-fg'],['o','cm-so']].forEach(function(a){var v=p.get(a[0]);if(v!=null)$(a[1]).value=v})}catch(_){}}
function writeUrl(){try{var p=new URLSearchParams();[['q','cm-q'],['c','cm-fc'],['s','cm-fs'],['t','cm-ft'],['st','cm-fst'],['f','cm-ff'],['g','cm-fg'],['o','cm-so']].forEach(function(a){var v=$(a[1]).value;if(v&&!(a[0]==='o'&&v==='0'))p.set(a[0],v)});history.replaceState(null,'',location.pathname+(p.toString()?'?'+p:'')+location.hash)}catch(_){}}
function kpis(){
  var has=S.filter(function(s){return s.cnt>0}).length,valid=0,now=C.today();
  S.forEach(function(s){s.all.forEach(function(c){if(C.valid(c,now))valid++})});
  var sen=S.filter(function(s){return s.grade>=10}),pct=sen.length?Math.round(sen.filter(function(s){return s.cnt>0}).length/sen.length*100):0;
  var fld=S.filter(function(s){return s.req}).length;
  $('cm-kpis').innerHTML=[[has,T.k1],[valid,T.k2],[pct+'%',T.k3],[fld,T.k4]].map(function(x){return '<div class="cm-kpi"><b>'+x[0]+'</b><span>'+esc(x[1])+'</span></div>'}).join('');
}
function classes(){
  var fc=$('cm-fc').value;
  $('cm-classes').innerHTML=D.classes.map(function(c){
    var st=S.filter(function(s){return s.cls===c}),n=st.filter(function(s){return s.cnt>0}).length,p=st.length?n/st.length*100:0;
    return '<button type="button" class="cm-ch'+(fc===c?' on':'')+'" data-c="'+esc(c)+'" aria-pressed="'+(fc===c)+'" title="'+esc(fill(T.cls_n,{a:n,b:st.length}))+'"><b>'+esc(c)+'</b><i style="--p:'+p.toFixed(0)+'%"></i><small>'+n+'/'+st.length+'</small></button>'}).join('');
}
function filtered(){
  var q=$('cm-q').value.trim().toLowerCase(),fc=$('cm-fc').value,fs=$('cm-fs').value,ft=$('cm-ft').value,fst=$('cm-fst').value,ff=$('cm-ff').value,fg=$('cm-fg').value,so=$('cm-so').value;
  var cols=fs?[fs]:C.COLS;
  var r=S.filter(function(s){
    if(q&&s.name.toLowerCase().indexOf(q)<0)return false;
    if(fc&&s.cls!==fc)return false;
    if(ff&&(!!s.req)!==(ff==='1'))return false;
    if(fg!==''&&G[+fg]&&G[+fg].members.indexOf(s.i)<0)return false;
    if(ft&&!cols.some(function(k){return respOf(s,k).list.indexOf(ft)>=0||(s.tracks[k]&&s.tracks[k].helped===ft)}))return false;
    if(fst&&!cols.some(function(k){return s.st[k]===fst&&(!ft||respOf(s,k).list.indexOf(ft)>=0||(s.tracks[k]&&s.tracks[k].helped===ft))}))return false;
    return true});
  var g=function(s){return s.st[fs]==='g'?1:0};
  r.sort(so==='1'?function(a,b){return a.name.localeCompare(b.name)}:
         so==='2'?function(a,b){return a.grade-b.grade||a.cls.localeCompare(b.cls)||a.name.localeCompare(b.name)}:
         so==='3'?function(a,b){return (b.req?1:0)-(a.req?1:0)||(b.need?b.got/b.need:0)-(a.need?a.got/a.need:0)||b.cnt-a.cnt||a.name.localeCompare(b.name)}:
         function(a,b){return (fs?g(b)-g(a):0)||b.cnt-a.cnt||b.score-a.score||b.grade-a.grade||a.name.localeCompare(b.name)});
  return {r:r,cols:cols,ft:ft};
}
function cellTxt(s,k){
  var st=s.st[k],cs=s.certs[k]||[];
  if(st==='g'||st==='o'){var b=C.best(cs,C.today());return esc(C.label(b))+(cs.length>1?'<sup>×'+cs.length+'</sup>':'')}
  return {r:'—',y:'…',b:'✓',n:'',e:'',x:''}[st];
}
function fieldChip(s){
  if(!s.req)return '';
  var p=s.plan,b=[p.block1,p.block2].filter(Boolean).map(function(x){return D.blocks[x]||x});
  return '<span class="cm-fld" title="'+esc(T.field+': '+b.join(' + '))+'">'+esc(b.join(' + '))+'</span>';
}
function render(){
  var x=filtered(),r=x.r,cols=x.cols,ft=x.ft,narrow=innerWidth<1440&&cols.length>3;
  writeUrl();classes();
  $('cm-th').innerHTML='<tr><th class="cm-rk">#</th><th class="cm-nm">'+esc(T.stu)+'</th>'+cols.map(function(k){return '<th'+(C.EXTRA[k]?' class="cm-xh"':'')+' title="'+esc(cname(k))+'">'+esc(narrow?cshort(k):cname(k))+'</th>'}).join('')+'<th>'+esc(T.tot)+'</th></tr>';
  if(!r.length){$('cm-bd').innerHTML='<tr><td colspan="'+(cols.length+3)+'" class="cm-empty">'+esc(T.none)+'</td></tr>';$('cm-more').innerHTML='';return}
  $('cm-bd').innerHTML=r.slice(0,shown).map(function(s,j){
    return '<tr><td class="cm-rk">'+(j+1)+'</td><td class="cm-nm"><b>'+esc(s.name)+'</b><small>'+esc(s.cls)+fieldChip(s)+'</small></td>'+
      cols.map(function(k){var st=s.st[k],dim=ft&&respOf(s,k).list.indexOf(ft)<0&&!(s.tracks[k]&&s.tracks[k].helped===ft)?' dim':'',
        lab=s.name+', '+cname(k)+': '+T['s_'+st];
        return '<td><button type="button" class="cm-c k-'+st+dim+(s.req&&s.req[k]?' need':'')+'" data-i="'+s.i+'" data-k="'+k+'" aria-label="'+esc(lab)+'" title="'+esc(T['s_'+st])+'">'+cellTxt(s,k)+'</button></td>'}).join('')+
      '<td class="cm-tot"><b>'+s.cnt+'</b>'+(s.req?'<small>'+s.got+'/'+s.need+' '+esc(T.need)+'</small>':'')+'</td></tr>'}).join('');
  $('cm-more').innerHTML='<span>'+esc(fill(T.count,{a:Math.min(shown,r.length),b:r.length}))+'</span>'+(shown<r.length?'<button type="button" id="cm-mb">'+esc(T.more)+'</button>':'');
  if($('cm-mb'))$('cm-mb').onclick=function(){shown+=PAGE;render()};
}
function tcard(title,sl,empty,note){
  var n=sl?tname(sl):null,ph=sl&&D.tn[sl]&&D.tn[sl][1];
  var av=ph?'<img src="'+D.up+'photos/teachers/'+esc(sl)+'.jpg" alt="" loading="lazy">':esc(n?ini(n):'–');
  return '<div class="cm-tch"><span class="cm-av">'+av+'</span><span><small>'+esc(title)+'</small><b>'+esc(n||empty)+'</b>'+(n&&note?'<em>'+esc(note)+'</em>':'')+'</span>'+
    (n?'<a href="'+D.th+esc(sl)+'/" aria-label="'+esc(T.tpage+': '+n)+'">'+esc(T.tpage)+' →</a>':'')+'</div>';
}
function gcard(g){
  var row=function(a,b){return b?'<div class="cm-row"><span>'+esc(a)+'</span><b>'+b+'</b></div>':''};
  var place=g.place==='outside'?esc([g.centre||T.outside,g.address].filter(Boolean).join(', ')):(g.room?esc(fill(T.room,{r:g.room})):esc(T.school));
  if(g.map)place+=' · <a href="'+esc(g.map)+'" target="_blank" rel="noopener">'+esc(T.map)+' →</a>';
  var who=g.teacher?tname(g.teacher):g.tutor;
  var per=(g.starts||g.ends)?esc([fmtD(g.starts),fmtD(g.ends)].filter(Boolean).join(' – ')):'';
  return '<div class="cm-grp"><div class="cm-gh"><small>'+esc(T.grp)+'</small><b>'+esc(g.title)+'</b><em>'+esc(fill(T.gmem,{n:g.members.length}))+'</em></div>'+
    row(T.when,esc(C.schedule(g,T.days)))+row(T.where,place)+row(T.gteach,who?esc(who):'')+row(T.period,per)+row(T.exam,g.exam?esc(fmtD(g.exam)):'')+
    (g.note?'<p class="cm-note">'+esc(g.note)+'</p>':'')+'</div>';
}
function open(i,k){
  var s=S[i],st=s.st[k],now=C.today(),tr=s.tracks[k]||{},h='';
  $('cm-dh').className='cm-dh k-'+st;
  $('cm-dh').innerHTML='<button type="button" class="cm-x" aria-label="'+esc(T.close)+'">×</button><small>'+esc(s.name)+' · '+esc(s.cls)+'</small><h2>'+esc(cname(k))+'</h2><p>'+esc(T['s_'+st])+'</p>';
  var cs=(s.certs[k]||[]).slice().sort(function(a,b){return String(b.valid_to).localeCompare(String(a.valid_to))});
  h+=cs.map(function(c){var ok=C.valid(c,now),kd=C.kind(c);
    return '<div class="cm-cert'+(ok?'':' ex')+'"><div><small>'+esc(T[kd])+'</small><b>'+esc(C.label(c))+(kd==='ielts'&&c.level?' · '+esc(c.level):'')+'</b></div>'+
      '<div class="cm-cr">'+(kd==='nat'&&c.result?'<span>'+esc(T.res)+': <b>'+esc(c.result)+'</b></span>':'')+(c.valid_to?'<span>'+esc(fill(ok?T.valid:T.exp,{d:fmtD(c.valid_to)}))+'</span>':'')+(c.teacher&&D.tn[c.teacher]?'<span>'+esc(T.prep)+': <b>'+esc(tname(c.teacher))+'</b></span>':'')+'</div></div>'}).join('');
  if(st==='b'&&tr.exam_date)h+='<div class="cm-row"><span>'+esc(T.exam)+'</span><b>'+esc(fmtD(tr.exam_date))+'</b></div>';
  if(st==='n')h+='<p class="cm-note">'+esc(T.x_n)+'</p>';
  if(st==='e')h+='<p class="cm-note">'+esc(T.x_e)+'</p>';
  (s.groups[k]||[]).forEach(function(g){h+=gcard(g)});
  if(C.EXTRA[k])h+='<p class="cm-note">'+esc(T.x_x)+'</p>';
  else{if(cs.length&&(tr.helped||!cs.some(function(c){return c.teacher&&D.tn[c.teacher]})))h+=tcard(T.helped,tr.helped||null,T.notrec,'');
  if('rybo'.indexOf(st)>=0){var rp=respOf(s,k);
    h+=rp.list.length?rp.list.map(function(sl){return tcard(T.resp,sl,'',rp.own===1?T.assigned:rp.own===2?T.ingrp:T.dflt)}).join(''):tcard(T.resp,null,T.notas,'')}}
  if(s.req){var p=s.plan;h+='<div class="cm-plan"><small>'+esc(T.field)+'</small><div><span>'+esc(T.b1)+': <b>'+esc(D.blocks[p.block1]||'—')+'</b></span><span>'+esc(T.b2)+': <b>'+esc(D.blocks[p.block2]||'—')+'</b></span><span>'+esc(T.mand)+': <b>'+esc(cname(p.native||'kaa'))+', '+esc(cname('ma'))+', '+esc(cname('tar'))+'</b></span></div></div>'}
  else if(s.grade>=8)h+='<p class="cm-note">'+esc(T.nofield)+'</p>';
  $('cm-db').innerHTML=h;
  $('cm-dh').querySelector('.cm-x').onclick=function(){$('cm-dlg').close()};
  if($('cm-dlg').showModal)$('cm-dlg').showModal();else $('cm-dlg').setAttribute('open','');
}
function pkey(c){var k=c.kind||C.kind(c);return k==='ielts'?'ielts':k==='sat'?'sat':c.col}
function progress(){
  var today=C.today(),Y=+today.slice(0,4),Mo=+today.slice(5,7),sy=Mo>=9?Y:Y-1,MN=T.months;
  var all=[];S.forEach(function(s){s.all.forEach(function(c){if(c.from)all.push({from:String(c.from).slice(0,10),k:pkey(c),intl:c.scope==='international'})})});
  (S.hist||[]).forEach(function(c){if(c.from&&c.col)all.push({from:String(c.from).slice(0,10),k:pkey(c),intl:c.scope==='international'})});
  // no issue dates yet (database not updated with sql/31): hide the section rather than show zeros
  $('progress').hidden=!all.length;if(!all.length)return;
  var syS=sy+'-09-01',lyS=(sy-1)+'-09-01',lySame=(Y-1)+today.slice(4);
  var thisY=all.filter(function(c){return c.from>=syS&&c.from<=today}).length,lastY=all.filter(function(c){return c.from>=lyS&&c.from<=lySame}).length;
  var ym=today.slice(0,7),pm=Mo===1?(Y-1)+'-12':Y+'-'+('0'+(Mo-1)).slice(-2);
  var thisM=all.filter(function(c){return c.from.slice(0,7)===ym}).length,prevM=all.filter(function(c){return c.from.slice(0,7)===pm}).length;
  var first=all.reduce(function(a,c){return c.from<a?c.from:a},today).slice(0,4);
  var syl=sy+'/'+String(sy+1).slice(2);
  $('cm-pk').innerHTML=[[thisY,fill(T.p_year,{y:syl}),fill(T.p_vs,{n:lastY})],[thisM,T.p_month,fill(T.p_prev,{n:prevM})],[S.total||all.length,T.p_all,fill(T.p_since,{y:first})]]
    .map(function(x){return '<div class="cm-pkk"><b>'+x[0]+'</b><span>'+esc(x[1])+'</span><small>'+esc(x[2])+'</small></div>'}).join('');
  // monthly, last 24 months
  var ms=[];for(var i=23;i>=0;i--){var d=new Date(Y,Mo-1-i,1);ms.push(d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2))}
  var cnt=ms.map(function(m){var n=0,t=0;all.forEach(function(c){if(c.from.slice(0,7)===m){if(c.intl)t++;else n++}});return {m:m,n:n,i:t,s:n+t}});
  var mx=Math.max.apply(null,cnt.map(function(c){return c.s}).concat([1])),step=mx<=10?2:mx<=25?5:mx<=60?10:20,top=Math.ceil(mx/step)*step,pk=cnt.reduce(function(a,c){return c.s>a.s?c:a},cnt[0]);
  var lab=function(m){return MN[+m.slice(5)-1]+(m.slice(5)==='01'||m===ms[0]?' '+m.slice(0,4):'')};
  var grid='';for(var v=step;v<=top;v+=step)grid+='<div class="cm-gl" style="bottom:'+(v/top*100)+'%"><span>'+v+'</span></div>';
  $('cm-mch').innerHTML='<div class="cm-plot">'+grid+cnt.map(function(c,j){
      var tip=fill(T.p_tip,{m:MN[+c.m.slice(5)-1]+' '+c.m.slice(0,4),t:c.s,n:c.n,i:c.i}),show=c.s&&(c===pk||j===cnt.length-1);
      return '<div class="cm-mc" tabindex="0" data-tip="'+esc(tip)+'" aria-label="'+esc(tip)+'"><div class="cm-stk" style="height:'+(c.s/top*100)+'%">'+(show?'<em>'+c.s+'</em>':'')+
        (c.i?'<i class="i" style="flex:'+c.i+'"></i>':'')+(c.n?'<i class="n" style="flex:'+c.n+'"></i>':'')+'</div></div>'}).join('')+'</div>'+
    '<div class="cm-xl">'+cnt.map(function(c,j){return '<span>'+((j%3===0||c.m.slice(5)==='01')&&j<cnt.length-1||j===cnt.length-1?esc(lab(c.m)):'')+'</span>'}).join('')+'</div>';
  $('cm-mtab').innerHTML='<table class="cm-st"><thead><tr><th>'+esc(T.p_mon)+'</th><th>'+esc(T.p_nat)+'</th><th>'+esc(T.p_intl)+'</th><th>'+esc(T.p_tot)+'</th></tr></thead><tbody>'+
    cnt.slice().reverse().map(function(c){return '<tr><td>'+esc(MN[+c.m.slice(5)-1]+' '+c.m.slice(0,4))+'</td><td>'+c.n+'</td><td>'+c.i+'</td><td><b>'+c.s+'</b></td></tr>'}).join('')+'</tbody></table>';
  // by subject: this school year vs last school year
  var syE=(sy+1)+'-08-31',lyE=sy+'-08-31',by={};
  all.forEach(function(c){if(!c.k)return;var o=by[c.k]=by[c.k]||{a:0,b:0};if(c.from>=syS&&c.from<=syE)o.a++;else if(c.from>=lyS&&c.from<=lyE)o.b++});
  var keys=C.COLS.filter(function(k){return by[k]&&(by[k].a||by[k].b)}).sort(function(x,y){return by[y].a-by[x].a||by[y].b-by[x].b});
  var smx=Math.max.apply(null,keys.map(function(k){return Math.max(by[k].a,by[k].b)}).concat([1]));
  $('cm-sleg').innerHTML='<span><i class="cm-sw a"></i>'+esc(syl)+'</span><span><i class="cm-sw b"></i>'+esc((sy-1)+'/'+String(sy).slice(2))+'</span>';
  $('cm-sch').innerHTML=keys.map(function(k){var o=by[k];
    return '<div class="cm-sr"><span class="cm-sl">'+esc(cname(k))+'</span><div class="cm-sb"><div class="cm-hb a" style="width:'+(o.a/smx*100)+'%"></div><b>'+o.a+'</b></div><div class="cm-sb thin"><div class="cm-hb b" style="width:'+(o.b/smx*100)+'%"></div><small>'+o.b+'</small></div></div>'}).join('');
  // groups
  if(!G.length){$('cm-gch').innerHTML='<p class="cm-note">'+esc(T.p_nogroups)+'</p>';return}
  var rows=G.map(function(g){var n=g.members.length,got=g.members.filter(function(i){var j=(g.joined||{})[i]||g.starts||'';return S[i].all.some(function(c){return pkey(c)===g.subject&&c.from&&String(c.from).slice(0,10)>=j})}).length;return {g:g,n:n,got:got,r:n?got/n:0}})
    .sort(function(a,b){return b.r-a.r||b.n-a.n});
  $('cm-gch').innerHTML='<table class="cm-st cm-gt"><thead><tr><th>'+esc(T.grp)+'</th><th>'+esc(T.subj)+'</th><th>'+esc(T.p_got)+'</th></tr></thead><tbody>'+rows.map(function(r){
    return '<tr><td><b>'+esc(r.g.title)+'</b></td><td>'+esc(cname(r.g.subject))+'</td><td><div class="cm-meter"><div style="width:'+(r.r*100)+'%"></div></div><span>'+r.got+' / '+r.n+(r.n?' · '+Math.round(r.r*100)+'%':'')+'</span></td></tr>'}).join('')+'</tbody></table>';
}
var tipEl=null;function tip(e){var t=e.target.closest&&e.target.closest('[data-tip]');tipEl=tipEl||$('cm-tip');if(!t){tipEl.hidden=true;return}
  tipEl.textContent=t.getAttribute('data-tip');tipEl.hidden=false;var r=t.getBoundingClientRect(),w=tipEl.offsetWidth;
  tipEl.style.left=Math.max(8,Math.min(innerWidth-w-8,r.left+r.width/2-w/2))+'px';tipEl.style.top=(r.top-tipEl.offsetHeight-8)+'px'}
document.addEventListener('mouseover',tip);document.addEventListener('focusin',tip);addEventListener('scroll',function(){if(tipEl)tipEl.hidden=true},{passive:true});
function load(){
  cmGet(D.sb[0]+'/rest/v1/rpc/cert_matrix',D.sb[1])
  .then(function(raw){
    S=C.build(raw);AT=raw.at;
    // every certificate in the portal, also without an issue date or a column (Turkish): same as cert_count() on the home page
    S.total=(raw.c||[]).length+(raw.h||[]).length;
    var seen={};D.classes.forEach(function(c){var d=D.dflt[c]||{};for(var k in d)d[k].forEach(function(s){seen[s]=1})});
    S.forEach(function(s){for(var k in s.tracks){if(s.tracks[k].teacher)seen[s.tracks[k].teacher]=1;if(s.tracks[k].helped)seen[s.tracks[k].helped]=1}});
    G=S.groups||[];G.forEach(function(g){if(g.teacher)seen[g.teacher]=1});TEACH=Object.keys(seen).sort(function(a,b){return tname(a).localeCompare(tname(b))});
    opts();readUrl();kpis();render();try{progress()}catch(e){console.error(e)}
    if(AT){var d=new Date(AT);$('cm-upd').textContent=fill(T.updated,{t:('0'+d.getDate()).slice(-2)+'.'+('0'+(d.getMonth()+1)).slice(-2)+'.'+d.getFullYear()+' '+('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2)})}
  })
  .catch(function(){$('cm-kpis').innerHTML='';$('cm-bd').innerHTML='<tr><td class="cm-empty">'+esc(T.offline)+'</td></tr>'});
}
$('cm-bd').addEventListener('click',function(e){var b=e.target.closest('button.cm-c');if(b)open(+b.dataset.i,b.dataset.k)});
$('cm-dlg').addEventListener('click',function(e){if(e.target===$('cm-dlg'))$('cm-dlg').close()});
$('cm-classes').addEventListener('click',function(e){var b=e.target.closest('button.cm-ch');if(!b)return;$('cm-fc').value=$('cm-fc').value===b.dataset.c?'':b.dataset.c;shown=PAGE;render()});
['cm-q','cm-fc','cm-fs','cm-ft','cm-fst','cm-ff','cm-fg','cm-so'].forEach(function(id){$(id).addEventListener(id==='cm-q'?'input':'change',function(){shown=PAGE;render()})});
$('cm-rst').onclick=function(){['cm-q','cm-fc','cm-fs','cm-ft','cm-fst','cm-ff','cm-fg'].forEach(function(id){$(id).value=''});$('cm-so').value='0';shown=PAGE;render()};
var rw;addEventListener('resize',function(){clearTimeout(rw);rw=setTimeout(function(){if(S.length)render()},200)});
opts();load();
})();
"""
