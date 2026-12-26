# "Kásiplik rawajlanıw kúni" (Professional Development Day): one teacher runs a seminar for colleagues at 10:00.
_SITE = lambda rel: _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), rel)  # path from the site root, wherever the build is started
# Usually on Saturdays; during pupils' holidays teachers still work (except Sunday), so seminars can be on any day Mon-Sat then.
# Source: Google Sheet "Kásiplik rawajlanıw seminar waqıtları 2026-2027".
#
# Since 17 Dec 2026 the schedule, trainers, topics and descriptions are written in the PORTAL (Seminarlar) and read from there (see _merge below).
# Edit SEMINARS here only for photos, the attendance list, downloads and "done"; keep date and who as in the portal.
#   date    : "YYYY-MM-DD"
#   who     : list of trainers - a teacher's name exactly as in teachers.TEACHERS (Cyrillic),
#             or "lead:<Latin name>" for someone in teachers.LEADERS. Empty list = name not published.
#   subj    : a key of teachers.SUBJECTS, or "lead" for school leadership
#   done    : True once the seminar has taken place (moves it to "held" on the same day)
#   topic   : the topic as a 4-tuple ("kaa", "en", "uz", "ru"), or a plain string (leave "" if not decided yet - shown as "topic to be announced")
# Past/upcoming is worked out from today's date automatically (also in the visitor's browser).
import datetime as _dt, html as _html, json, os as _os
from teachers import TEACHERS, LEADERS, SUBJECTS, ROLES, latin, lead_shown, shown

TIME = "10:00"
# attended: only people who SIGNED the attendance sheet (Latin, as written on the sheet)
ATT_2026_11_28 = ['Jumamuratov Alimbek', 'Perdebaev Baxtiyar', 'Seytnazarova Feruza', 'Salieva Elmira', 'Qarlıbaeva Gulshexra', 'Óserbaeva Zulfiya', 'Temirxanova Aynur', 'Amanbaeva Quralay', 'Jalǵasova Orkenay', 'Uzakbaeva Aysanem', 'Aynazarov Kurbanazar', 'Aynazarov Ajiniyaz', 'Sarsenbaev Daniyar', 'Artıkova Shaxnoza', 'Kurbanbaeva Malika', 'Zarıpbaev Ajınyaz', 'Elmuratova Totı', 'Uteshova Gulbahar', 'Qudaybergenov Maxmud', 'Arzıbaev Tolısbay', 'Ótebaeva Gulbahar']
SEMINARS = [
 dict(date="2026-09-19", who=["Давирханов Женисбай"], subj="math", topic=("Anıq pánlerdi oqıtıwda gamifikaciya elementlerinen paydalanıw", "Using gamification in teaching the exact sciences", "Aniq fanlarni o‘qitishda gamifikatsiya elementlaridan foydalanish", "Использование элементов геймификации в преподавании точных наук")),
 dict(date="2026-09-26", who=["Арзибаев Толисбай"], subj="art", topic=("Xudojnik Leonardo da Vinci ómiri hám dóretiwshiligi", "The life and work of the artist Leonardo da Vinci", "Rassom Leonardo da Vinchi hayoti va ijodi", "Жизнь и творчество художника Леонардо да Винчи")),
 dict(date="2026-10-03", who=["Жангабаева Наргиза"], subj="rob", topic=("VARK modeli hám robotlar haqqında", "The VARK model and robots", "VARK modeli va robotlar haqida", "Модель VARK и роботы")),
 dict(date="2026-10-10", who=["Исмайлова Гулмира", "Қутлимуратов Сарманбек"], subj="uzb", topic=("«Ózbek tiline mámleketlik til biyligi berilgenine 32 jıl» tolıwı múnásibeti menen", "Marking 32 years since Uzbek was given state language status", "«O‘zbek tiliga davlat tili maqomi berilganiga 32 yil» munosabati bilan", "К 32-летию придания узбекскому языку статуса государственного")),
 dict(date="2026-10-17", who=["Қудайбергенов Махмут"], subj="geo", topic=("Racional awqatlanıw", "Healthy, balanced nutrition", "Ratsional ovqatlanish", "Рациональное питание")),
 dict(date="2026-10-24", who=["Жарилқасинов Айназар"], subj="hist", topic=("Tariyx pániniń rawajlanıw basqıshları: dáslepki jazıwdan jasalma intellektke shekem", "Stages in the development of history: from the first writing to artificial intelligence", "Tarix fanining rivojlanish bosqichlari: dastlabki yozuvdan sun’iy intellektgacha", "Этапы развития истории: от первой письменности до искусственного интеллекта")),
 dict(date="2026-10-31", who=["Елмуратова Тоти"], subj="bio", topic=("Qızıqlı biologiya", "Fascinating biology", "Qiziqarli biologiya", "Занимательная биология")),
 dict(date="2026-11-07", who=["Сейтназаров Темирбек"], subj="cqt", topic=("AK-47 avtomatı, F-1 hám RGD-5 qol granataları", "The AK-47 rifle and the F-1 and RGD-5 hand grenades", "AK-47 avtomati, F-1 va RGD-5 qo‘l granatalari", "Автомат АК-47, ручные гранаты Ф-1 и РГД-5")),
 dict(date="2026-11-14", who=["lead:Islam Pirniyazov"], subj="lead", topic=("«Pedagog statusı»: qarar hám hújjetler menen tanısıw", "“Teacher status”: an introduction to the decree and documents", "«Pedagog maqomi»: qaror va hujjatlar bilan tanishtiruv", "«Статус педагога»: знакомство с постановлением и документами")),
 dict(date="2026-11-28", who=["Қарлибаева Гулшахра"], subj="kaa", topic=("Ana tilimiz imkaniyatları", "The possibilities of our native language", "Ona tilimiz imkoniyatlari", "Возможности родного языка"), done=True,
      photos=['2026-11-28-1.jpg', '2026-11-28-2.jpg', '2026-11-28-3.jpg', '2026-11-28-4.jpg', '2026-11-28-5.jpg', '2026-11-28-6.jpg', '2026-11-28-7.jpg', '2026-11-28-8.jpg'],
      about=("Seminar 1-dekabr — qaraqalpaq tiline mámleketlik til biyligi berilgen kúnge (1989-jıl) baǵıshlandı; bıyıl bul waqıyaǵa 37 jıl. Muǵallimler toparlarǵa bólinip, ana tilimizdiń imkaniyatları boyınsha tapsırmalar orınladı hám óz jumısların tanıstırdı.", "The seminar was dedicated to 1 December, the day the Karakalpak language was given state language status (1989); this year marks 37 years. Teachers worked in groups on tasks about the possibilities of our native language and presented their work.", "Seminar 1-dekabr — qoraqalpoq tiliga davlat tili maqomi berilgan kunga (1989-yil) bag‘ishlandi; bu yil ushbu voqeaga 37 yil to‘ladi. O‘qituvchilar guruhlarga bo‘linib, ona tilimiz imkoniyatlari bo‘yicha topshiriqlarni bajarishdi va o‘z ishlarini taqdim etishdi.", "Семинар был посвящён 1 декабря — дню, когда каракалпакскому языку был придан статус государственного (1989); в этом году исполняется 37 лет. Учителя работали в группах над заданиями о возможностях родного языка и представили свои работы."),
      attended=ATT_2026_11_28),
 dict(date="2026-12-05", who=["Жалғасова Оркенай"], subj="eng", done=True,
      topic=("«COMPASS» joybarı: Evropa universitetlerine hám 100% grantlarǵa jol", "Project COMPASS: the path to European universities and 100% scholarships", "«COMPASS» loyihasi: Yevropa universitetlari va 100% grantlarga yo‘l", "Проект «COMPASS»: путь в европейские университеты и к 100% стипендиям"),
      photos=['2026-12-05-1.jpg', '2026-12-05-2.jpg', '2026-12-05-3.jpg', '2026-12-05-4.jpg'],
      about=("Inglis tili muǵallimi Órkenay Jalǵasova «COMPASS» joybarın — 10–11-klass oqıwshılarına shet elde, ásirese Evropada grant penen oqıwǵa tayarlanıwda biypul járdem beretuǵın mentorlıq baǵdarlamasın tanıstırdı. Ol óz tájiriybesi menen bólisti: bakalavriattı Slovakiyada tolıq qarjılandırıw menen, magistraturanı Italiyadaǵı Bolonya universitetinde 100% grant penen oqıǵan. Seminarda Evropa universitetleriniń artıqmashlıqları, tiykarǵı elleri (Italiya — ER.GO grantı, jılına 7 000 evroǵa shekem; Slovakiya; Túrkiya; AQSh; Malayziya), mútajlikke hám tabısqa tiykarlanǵan grantlar, tabıslı hújjettiń 4 tiykarı (IELTS 6.0–6.5, joqarı GPA, motivaciya xatı, Europass CV), 10-klasstan baslap tayarlıq kestesi hám kerekli hújjetler dizimi, «El-yurt umidi» qorı haqqında aytıldı. Muǵallimler toparlarda interaktiv tapsırmalar orınladı.",
             "English teacher Orkenay Jalgasova presented Project COMPASS, a free mentorship programme that helps 10th and 11th graders prepare to study abroad on scholarships, especially in Europe. She shared her own path: a fully funded bachelor’s degree in Slovakia and a master’s at the University of Bologna in Italy on a 100% scholarship. The seminar covered why European universities are worth it, the main destinations (Italy with ER.GO grants of up to €7,000 a year, Slovakia, Turkey, the USA and Malaysia), need-based and merit-based grants, the four pillars of a strong application (IELTS 6.0–6.5, a strong GPA, a motivation letter and a Europass CV), a timeline starting in 10th grade, the documents students need, and the El-yurt umidi foundation. Teachers also worked in groups on interactive tasks.",
             "Ingliz tili o‘qituvchisi O‘rkenay Jalg‘asova «COMPASS» loyihasini — 10–11-sinf o‘quvchilariga chet elda, ayniqsa Yevropada grant asosida o‘qishga tayyorlanishda bepul yordam beradigan mentorlik dasturini taqdim etdi. U o‘z tajribasi bilan o‘rtoqlashdi: bakalavriatni Slovakiyada to‘liq moliyalashtirish bilan, magistraturani Italiyadagi Boloniya universitetida 100% grant bilan o‘qigan. Seminarda Yevropa universitetlarining afzalliklari, asosiy davlatlar (Italiya — ER.GO granti, yiliga 7 000 yevrogacha; Slovakiya; Turkiya; AQSh; Malayziya), ehtiyojga va yutuqqa asoslangan grantlar, muvaffaqiyatli hujjatning 4 asosi (IELTS 6.0–6.5, yuqori GPA, motivatsion xat, Europass CV), 10-sinfdan boshlanadigan tayyorgarlik jadvali va kerakli hujjatlar ro‘yxati, «El-yurt umidi» jamg‘armasi haqida so‘z bordi. O‘qituvchilar guruhlarda interaktiv topshiriqlarni bajarishdi.",
             "Учитель английского языка Оркенай Жалгасова представила проект «COMPASS» — бесплатную программу наставничества, которая помогает ученикам 10–11 классов готовиться к учёбе за рубежом по грантам, прежде всего в Европе. Она поделилась своим опытом: бакалавриат в Словакии с полным финансированием и магистратура в Болонском университете (Италия) со 100% стипендией. На семинаре говорили о преимуществах европейских вузов, основных странах (Италия — грант ER.GO до 7 000 евро в год, Словакия, Турция, США, Малайзия), грантах по нуждаемости и по успеваемости, четырёх основах сильной заявки (IELTS 6.0–6.5, высокий GPA, мотивационное письмо, Europass CV), графике подготовки начиная с 10 класса, необходимых документах и фонде «El-yurt umidi». Учителя также выполняли интерактивные задания в группах."),
      files=[(("«COMPASS» prezentaciyası (inglis tilinde)", "COMPASS presentation (English)", "«COMPASS» taqdimoti (ingliz tilida)", "Презентация «COMPASS» (на английском)"), "https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/general/2026/12/4eb5ba7c-7120-45bf-8f25-fea2f48fc069-2026-12-05-compass-en.pdf", 3158),
             (("«COMPASS» tayarlıq kursı (qaraqalpaqsha)", "COMPASS preparation course (Karakalpak)", "«COMPASS» tayyorlov kursi (qoraqalpoqcha)", "Подготовительный курс «COMPASS» (на каракалпакском)"), "https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/general/2026/12/ca1b288f-d819-4068-a25e-6b88d49d2256-2026-12-05-compass-kaa.pdf", 528)]),
 dict(date="2026-12-12", who=["Узақбаева Айсанем"], subj="rus", topic="", done=True,   # topic and description: in the portal
      photos=['2026-12-12-1.jpg', '2026-12-12-2.jpg', '2026-12-12-3.jpg', '2026-12-12-4.jpg', '2026-12-12-5.jpg']),
 dict(date="2026-12-19", who=["Айназаров Қурбаназар"], subj="math", topic=""),
 dict(date="2026-12-26", who=["Бегалиева Жарқин"], subj="kaa", topic=""),
 dict(date="2026-12-29", who=["Қурбанбаева Малика"], subj="phys", topic=""),
 dict(date="2027-01-04", who=["Тулепов Султан"], subj="hist", topic=""),
 dict(date="2027-01-05", who=["Аташов Азиз"], subj="chem", topic=""),
 dict(date="2027-01-07", who=["Бердибаев Саламат"], subj="math", topic=""),
 dict(date="2027-01-09", who=["Умирбекова Фатима"], subj="bio", topic=""),
 dict(date="2027-01-16", who=["Артикова Шахноза"], subj="phys", topic=""),
 dict(date="2027-01-23", who=["Зарипбаев Ажиняз"], subj="inf", topic=""),
 dict(date="2027-01-30", who=["Айтмуратова Дилфуза"], subj="eng", topic=""),
 dict(date="2027-02-06", who=["Тажимуратова Зияда"], subj="chem", topic=""),
 dict(date="2027-02-13", who=["Жолдасбаев Базарбай"], subj="kaa", topic=""),
 dict(date="2027-02-20", who=["Кеунимжаев Абдуғаний"], subj="phys", topic=""),
 dict(date="2027-02-27", who=["Есбергенов Атабек"], subj="math", topic=""),
 dict(date="2027-03-06", who=["Мамутова Зинехан"], subj="eng", topic=""),
 dict(date="2027-03-13", who=["Шукириллаев Науризбай"], subj="inf", topic=""),
 dict(date="2027-03-20", who=["Дилмуратов Дамир"], subj="math", topic=""),
 dict(date="2027-03-23", who=["Ережепов Зухратдин"], subj="pe", topic=""),
 dict(date="2027-03-24", who=["Утениязова Абадан"], subj="chem", topic=""),
 dict(date="2027-03-25", who=["Утешова Гулбахар"], subj="tarb", topic=""),
 dict(date="2027-03-27", who=["Сарсенбаев Данияр"], subj="phys", topic=""),
 dict(date="2027-04-03", who=["Худайбергенова Қумар"], subj="math", topic=""),
 dict(date="2027-04-10", who=["Темирханова Айнура"], subj="eng", topic=""),
 dict(date="2027-04-17", who=["Сапаров Мансур"], subj="math", topic=""),
 dict(date="2027-04-24", who=["Салиева Элмира"], subj="kaa", topic=("Zamanagóy muǵallimniń 7 sırı", "7 secrets of a modern teacher", "Zamonaviy o‘qituvchining 7 siri", "7 секретов современного учителя")),
 dict(date="2027-05-01", who=["Айназаров Ажинияз"], subj="math", topic=""),
 dict(date="2027-05-08", who=["Аманбаева Қуралай"], subj="eng", topic=""),
 dict(date="2027-05-15", who=["Оразалиева Рисгул"], subj="math", topic=""),
 dict(date="2027-05-22", who=["Назбергенова Зияда"], subj="eng", topic=""),
 dict(date="2027-05-29", who=["Пиримбетов Алписбай"], subj="math", topic=""),
 dict(date="2027-06-05", who=["Осербаева Зулфия"], subj="eng", topic=""),
]

# ---------- The portal is the source of the schedule (portal/seminars.html, sql/101 and 102) ----------
# Read once per build (every push and every night): date, time, trainers, topic and description come from the portal; photos, the signed
# attendance list, downloads and "done" stay in SEMINARS above and are joined by date. A seminar cancelled or deleted in the portal
# leaves the website. If the portal cannot be reached, the last saved copy (data/seminars.json) is used, then the list above.
# Between builds, live() below puts new topics and descriptions on the open page.
SB_URL = "https://giktgjvhfsijthmogjna.supabase.co"
SB_KEY = "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp"   # public key, same as in build.py
_CACHE = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "data", "seminars.json")

def _fetch():
    import time, urllib.request
    if _os.environ.get("SEM_JSON"):   # tests: a file instead of the portal
        with open(_os.environ["SEM_JSON"], encoding="utf-8") as f:
            return json.load(f)
    err = None
    for n in range(3):
        try:
            req = urllib.request.Request(SB_URL + "/rest/v1/rpc/sem_public", data=b"{}", method="POST",
                                         headers={"apikey": SB_KEY, "Authorization": "Bearer " + SB_KEY, "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as r:
                d = json.loads(r.read().decode("utf-8"))
            if isinstance(d, list) and d:
                try:
                    with open(_CACHE, "w", encoding="utf-8") as f:
                        json.dump(d, f, ensure_ascii=False, indent=0)
                except OSError:
                    pass
                return d
            err = "empty answer"; break
        except Exception as e:
            err = e; time.sleep(n)
    print("seminars: portal not reached, using the saved schedule:", err)
    with open(_CACHE, encoding="utf-8") as f:
        return json.load(f)

def _text4(text, tr):
    """(kaa, en, uz, ru); a text without translations is shown as it was written, in every language."""
    text = (text or "").strip(); tr = tr or {}
    return (text, *((tr.get(k) or text) for k in ("en", "uz", "ru"))) if text else ""

def _merge(rows, code):
    import stafflive as ST
    subj = {t[0]: t[1] for t in TEACHERS}; lead = {l[1]: l[0] for l in LEADERS}
    subj.update({p["key"]: "" for k, p in ST.LEFT.items() if p["kind"] == "teacher"})   # people who left keep their old seminars
    rows = [dict(r, who=[ST.by_name(w) for w in r["who"]]) for r in rows]
    lead.update({w: ST.by_lead(w) for r in rows for w in r["who"] if w not in subj and ST.by_lead(w)})
    old = {}
    for s in code:
        old.setdefault(s["date"], s)
    out, seen = [], {}
    for r in rows:
        day = r["d"]
        if _dt.date.fromisoformat(day).weekday() == 6:
            continue
        who = [w if w in subj else "lead:" + lead[w] for w in r["who"] if w in subj or w in lead]
        c = old.get(day, {}) if day not in seen else {}
        seen[day] = seen.get(day, 0) + 1
        same = bool(c) and sorted(who) == sorted(c["who"])
        s = {k: v for k, v in c.items() if k in ("photos", "files", "attended", "done")} if same else {}
        s.update(date=day, time=r.get("at") or TIME, who=c["who"] if same else who, topic=_text4(r.get("topic"), r.get("topic_tr")),
                 subj=c["subj"] if same else ((subj.get(who[0], "lead") or c.get("subj") or "lead") if who else "lead"))
        if r.get("about"):
            s["about"] = _text4(r["about"], r.get("about_tr"))
        if seen[day] > 1:
            s["n"] = seen[day]   # a second seminar on one day: its own address
        out.append(s)
    return out

try:
    SEMINARS = _merge(_fetch(), SEMINARS) or SEMINARS
except Exception as _e:   # never stop the whole website because of this list
    print("seminars: using the list in seminars.py:", repr(_e))

LANGS = ["kaa", "en", "uz", "ru"]
SUB = "teachers/seminars/"
NAME = ("Kásiplik rawajlanıw kúni", "Professional Development Day", "Kasbiy rivojlanish kuni", "День профессионального развития")
TAB = ("Seminarlar", "Seminars", "Seminarlar", "Семинары")
DESC = ("Kásiplik rawajlanıw kúni: saat 10:00 de bir muǵallim kásipleslerine seminar ótkeredi — sabaq ótiw metodları hám paydalı usıllar. Seminarlar dizimi hám sáneleri.",
        "Professional Development Day: at 10:00 one of our teachers runs a seminar for colleagues on teaching methods and useful techniques. Schedule and topics.",
        "Kasbiy rivojlanish kuni: soat 10:00 da bir o‘qituvchi hamkasblariga seminar o‘tkazadi — dars o‘tish metodlari va foydali usullar. Seminarlar jadvali va mavzulari.",
        "День профессионального развития: в 10:00 один из учителей проводит семинар для коллег о методиках преподавания и полезных приёмах. Расписание и темы.")
T = {
 "lead": ("Mektebimizde hár hápte Kásiplik rawajlanıw kúni ótkeriledi: bir muǵallim seminar-trener bolıp, kásipleslerine sabaq ótiw metodların, paydalı usılların hám jańa ideyaların úyretedi. Seminarlar saat 10:00 de, ádette shembi kúni baslanadı; oqıwshılardıń kanikulı waqtında muǵallimler isleydi, sonlıqtan seminarlar hápte kúnleri de bolıwı múmkin.",
          "Every week our school holds a Professional Development Day: one teacher leads a seminar and shares teaching methods, useful techniques and new ideas with colleagues. Seminars start at 10:00, usually on Saturday. During the pupils’ holidays teachers still work, so seminars can also be on weekdays.",
          "Maktabimizda har hafta Kasbiy rivojlanish kuni o‘tkaziladi: bir o‘qituvchi seminar-trener bo‘lib, hamkasblariga dars o‘tish metodlari, foydali usullar va yangi g‘oyalarni o‘rgatadi. Seminarlar soat 10:00 da, odatda shanba kuni boshlanadi; o‘quvchilar ta’tilida o‘qituvchilar ishlaydi, shuning uchun seminarlar hafta kunlarida ham bo‘lishi mumkin.",
          "Каждую неделю в нашей школе проходит День профессионального развития: один учитель проводит семинар и делится с коллегами методиками преподавания, полезными приёмами и новыми идеями. Семинары начинаются в 10:00, обычно в субботу. Во время каникул учеников учителя работают, поэтому семинары могут проходить и в будни."),
 "s_held": ("seminar ótkerildi (2026/2027)", "seminars held (2026/2027)", "seminar o‘tkazildi (2026/2027)", "семинаров проведено (2026/2027)"),
 "s_next": ("seminar rejelestirilgen", "seminars planned", "seminar rejalashtirilgan", "семинаров запланировано"),
 "s_who": ("seminar-trener usı oqıw jılında", "seminar trainers this school year", "seminar-trener shu o‘quv yilida", "ведущих семинаров в этом учебном году"),
 "s_when": ("seminar baslanıwı", "seminars start", "seminar boshlanishi", "начало семинара"),
 "next_h": ("Keyingi seminar", "Next seminar", "Navbatdagi seminar", "Следующий семинар"),
 "today": ("Búgin", "Today", "Bugun", "Сегодня"),
 "tba": ("Tema keyinirek belgilenedi", "Topic to be announced", "Mavzu keyinroq e’lon qilinadi", "Тема будет объявлена позже"),
 "up_h": ("Aldaǵı seminarlar", "Upcoming seminars", "Kelgusi seminarlar", "Предстоящие семинары"),
 "att": ("{n} qatnasıwshı", "{n} participants", "{n} nafar ishtirokchi", "Участников: {n}"),
 "past_h": ("Ótkerilgen seminarlar", "Seminars held", "O‘tkazilgan seminarlar", "Проведённые семинары"),
 "all": ("Barlıǵı", "All", "Barchasi", "Все"),
 "lead_s": ("Basshılıq", "Leadership", "Rahbariyat", "Руководство"),
 "nobody": ("Muǵallim", "Teacher", "O‘qituvchi", "Учитель"),
 "none": ("Bul pán boyınsha seminar joq", "No seminars for this subject", "Bu fan bo‘yicha seminar yo‘q", "По этому предмету семинаров нет"),
 "lang_note": ("Seminar temaları seminar ótkerilgen tilde berilgen.", "Seminar topics are given in the language the seminar was held in.", "Seminar mavzulari seminar o‘tkazilgan tilda berilgan.", "Темы семинаров приведены на языке, на котором проходил семинар."),
 "prof_h": ("Kásiplik rawajlanıw kúni seminarları", "Professional Development Day seminars", "Kasbiy rivojlanish kuni seminarlari", "Семинары Дня профессионального развития"),
 "p_pdf": ("Seminar esabatın júklew", "Download seminar report", "Seminar hisobotini yuklab olish", "Скачать отчёт о семинаре"),
 "p_files": ("Seminar materialları", "Seminar materials", "Seminar materiallari", "Материалы семинара"),
 "p_photos": ("Seminar súwretleri", "Seminar photos", "Seminar suratlari", "Фотографии семинара"),
 "p_nophotos": ("Súwretler seminardan keyin qosıladı.", "Photos will be added after the seminar.", "Suratlar seminardan keyin qo‘shiladi.", "Фотографии будут добавлены после семинара."),
 "p_trainer": ("Seminar-trener", "Seminar trainer", "Seminar-trener", "Ведущий семинара"),
 "p_att_h": ("Qatnasıwshılar", "Participants", "Ishtirokchilar", "Участники"),
 "p_held": ("Ótkerildi", "Held", "O‘tkazildi", "Проведён"),
 "p_upc": ("Aldaǵı", "Upcoming", "Kelgusi", "Предстоящий"),
 "p_prev": ("Aldıńǵı seminar", "Previous seminar", "Oldingi seminar", "Предыдущий семинар"),
 "p_next": ("Keyingi seminar", "Next seminar", "Keyingi seminar", "Следующий семинар"),
 "p_title": ("Seminar · {d}", "Seminar · {d}", "Seminar · {d}", "Семинар · {d}"),
 "p_about": ("Seminar haqqında", "About the seminar", "Seminar haqida", "О семинаре"),
 "all_link": ("Barlıq seminarlar", "All seminars", "Barcha seminarlar", "Все семинары"),
}
MON = {"kaa": ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"],
       "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
       "uz": ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"],
       "ru": ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]}
MON_S = {"kaa": ["yan", "fev", "mar", "apr", "may", "iyun", "iyul", "avg", "sen", "okt", "noy", "dek"],
         "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
         "uz": ["yan", "fev", "mar", "apr", "may", "iyun", "iyul", "avg", "sen", "okt", "noy", "dek"],
         "ru": ["янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"]}
WDAY = {"kaa": ["dúyshembi", "siyshembi", "sárshembi", "piyshembi", "juma", "shembi", "ekshembi"],
        "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        "uz": ["dushanba", "seshanba", "chorshanba", "payshanba", "juma", "shanba", "yakshanba"],
        "ru": ["понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье"]}
SUBJ_COL = {"math": "#0b5f78", "eng": "#7c3aed", "phys": "#1d4ed8", "chem": "#0e7490", "bio": "#047857", "inf": "#2a7fd1", "rob": "#b45309",
            "kaa": "#a3202c", "uzb": "#be185d", "rus": "#92400e", "hist": "#7c2d12", "geo": "#15803d", "art": "#d97706", "pe": "#0b7a8f",
            "cqt": "#475569", "tarb": "#b23a48", "lead": "#5b6472"}

import stafflive as _STF
_TIDX = {t[0]: j for j, t in enumerate(TEACHERS)}
_LIDX = {l[0]: n for n, l in enumerate(LEADERS)}
for _s in SEMINARS:  # catch typos early
    for _w in _s["who"]:
        if _w in _STF.LEFT:
            continue
        assert (_w[5:] in _LIDX) if _w.startswith("lead:") else (_w in _TIDX), "unknown trainer in seminars.py: " + _w
    assert _dt.date.fromisoformat(_s["date"]).weekday() != 6, "seminar on a Sunday in seminars.py: " + _s["date"]
    assert _s["subj"] in SUBJECTS or _s["subj"] == "lead", "unknown subject in seminars.py: " + _s["subj"]

def topic(s, i):
    """Topic in language i: topic may be a 4-tuple (kaa, en, uz, ru) or a single string."""
    t = s["topic"]
    return (t[i] if isinstance(t, tuple) else t) or ""
_topic = topic
def stime(s):
    return s.get("time") or TIME
def live(lang):
    """Topics and descriptions written in the portal after the last build: put on the open page at once.
    New, moved and cancelled seminars follow with the next build. Text only (textContent), never HTML."""
    return ("<script>(function(){var G=" + json.dumps(lang) + ",U=" + json.dumps(SB_URL + "/rest/v1/rpc/sem_public") + ",K=" + json.dumps(SB_KEY) + """;
fetch(U,{method:'POST',headers:{'Content-Type':'application/json',apikey:K,Authorization:'Bearer '+K},body:'{}'}).then(function(r){return r.ok?r.json():[]}).then(function(l){
var M={};l.forEach(function(s){M[s.d]=M[s.d]?{}:s});
var tx=function(s,k){return (G!=='kaa'&&s[k+'_tr']&&s[k+'_tr'][G])||s[k]||''};
var put=function(e,v){if(e&&v&&e.textContent!==v){e.textContent=v;e.classList.remove('tba');var p=e.parentNode;if(p&&p.classList)p.classList.remove('tba')}};
document.querySelectorAll('.smrow').forEach(function(r){var s=M[r.dataset.d];if(s)put(r.querySelector('.smtopic a'),tx(s,'topic'))});
document.querySelectorAll('.smnext').forEach(function(r){var s=M[r.dataset.d];if(s)put(r.querySelector('h2'),tx(s,'topic'))});
var h=document.querySelector('.sphero'),c=h&&h.querySelector('.spcal'),one=h&&/\\/\\d{4}-\\d\\d-\\d\\d\\/(index\\.html)?$/.test(location.pathname),s=one&&M[c.getAttribute('datetime').slice(0,10)];
if(s){put(h.querySelector('h2'),tx(s,'topic'));var a=document.getElementById('spabout'),v=tx(s,'about');if(a&&v){put(a.querySelector('p'),v);a.hidden=false}}
}).catch(function(){})})();</script>""")
def _date(s):
    return _dt.date.fromisoformat(s)
def fmt_long(s, lang):
    d = _date(s); i = LANGS.index(lang)
    if lang == "en":
        return f"{WDAY[lang][d.weekday()]}, {d.day} {MON[lang][d.month - 1]} {d.year}"
    if lang == "ru":
        return f"{d.day} {MON[lang][d.month - 1]} {d.year}, {WDAY[lang][d.weekday()]}"
    return f"{d.day}-{MON[lang][d.month - 1]}, {d.year}, {WDAY[lang][d.weekday()]}"
def subj_name(k, i):
    return T["lead_s"][i] if k == "lead" else SUBJECTS[k][LANGS[i]]
def person(w, lang, href, tp_sub, lp_sub):
    """(display name, link); people who left keep their name, the link leads to the list."""
    g = _STF.LEFT.get(w)
    if g:
        return g["cy"] if lang == "ru" else g["la"], href("leadership/" if g["kind"] == "staff" else "teachers/")
    if w.startswith("lead:"):
        n = _LIDX[w[5:]]; la, cy, r = LEADERS[n]
        return lead_shown(la, cy, lang), href(lp_sub(n))
    j = _TIDX[w]
    return shown(w, lang), href(tp_sub(j))
def today():
    return _dt.date.today().isoformat()
def counts():
    t = today(); held = [s for s in SEMINARS if s["date"] < t or s.get("done")]
    who = {w for s in SEMINARS for w in s["who"]}
    return len(held), len(SEMINARS) - len(held), len(who)

def _row(s, lang, href, tp, lp, cls=""):
    i = LANGS.index(lang); esc = _html.escape; d = _date(s["date"])
    names = []
    for w in s["who"]:
        nm, link = person(w, lang, href, tp, lp)
        names.append(f'<a href="{link}">{esc(nm)}</a>')
    who = ", ".join(names) or f'<span class="smuted">{T["nobody"][i]}</span>'
    col = SUBJ_COL.get(s["subj"], "#5b6472")
    topic = (f'<p class="smtopic"><a href="{href(psub(s))}">{esc(_topic(s, i))}</a></p>' if _topic(s, i) else f'<p class="smtopic tba"><a href="{href(psub(s))}">{T["tba"][i]}</a></p>')
    return (f'<li class="smrow{cls}" data-d="{s["date"]}"{" data-done=1" if s.get("done") else ""} data-s="{s["subj"]}" style="--sc:{col}">'
            f'<time class="smdate" datetime="{s["date"]}T{stime(s)}"><b>{d.day}</b><span>{MON_S[lang][d.month - 1]}</span><small>{d.year}</small></time>'
            f'<div class="smbody"><div class="smmeta"><span class="smsubj">{esc(subj_name(s["subj"], i))}</span>'
            f'<span class="smtoday" hidden>{T["today"][i]}</span></div>{topic}<p class="smwho">{who}</p>'
            + (f'<details class="smatt"><summary>{T["att"][i].format(n=len(s["attended"]))}</summary><p>{esc(", ".join(s["attended"]))}</p></details>' if s.get("attended") else "")
            + '</div></li>')

def _next_card(s, lang, href, tp, lp, shown):
    i = LANGS.index(lang); esc = _html.escape
    names = ", ".join(f'<a href="{l}">{esc(n)}</a>' for n, l in (person(w, lang, href, tp, lp) for w in s["who"])) or T["nobody"][i]
    topic = esc(_topic(s, i)) if _topic(s, i) else f'<span class="tba">{T["tba"][i]}</span>'
    col = SUBJ_COL.get(s["subj"], "#5b6472")
    return (f'<div class="smnext card" data-d="{s["date"]}"{" data-done=1" if s.get("done") else ""} style="--sc:{col}"{"" if shown else " hidden"}>'
            f'<p class="smkick">{T["next_h"][i]} · <span class="smtoday" hidden>{T["today"][i]} · </span>{fmt_long(s["date"], lang)}, {stime(s)}</p>'
            f'<h2>{topic}</h2><p class="smwho"><span class="smsubj">{esc(subj_name(s["subj"], i))}</span> {names}</p></div>')

def body(lang, href, tp, lp):
    """Page body. href(sub) -> relative link; tp(j) / lp(n) -> sub of teacher / leader profile."""
    i = LANGS.index(lang); t = today()
    held, up, who = counts()
    past = sorted((s for s in SEMINARS if s["date"] < t or s.get("done")), key=lambda s: s["date"], reverse=True)
    fut = sorted((s for s in SEMINARS if s["date"] >= t and not s.get("done")), key=lambda s: s["date"])
    stats = "".join(f'<div class="stat"><b{(" id=" + q) if q else ""}>{v}</b><span>{l}</span></div>' for v, l, q in [
        (held, T["s_held"][i], "smh"), (up, T["s_next"][i], "smu"), (who, T["s_who"][i], ""), (TIME, T["s_when"][i], "")])
    nexts = "".join(_next_card(s, lang, href, tp, lp, k == 0) for k, s in enumerate(fut))
    used = [k for k in list(SUBJECTS) + ["lead"] if any(s["subj"] == k for s in SEMINARS)]
    chips = (f'<button type="button" class="chip on" data-s="all">{T["all"][i]}</button>'
             + "".join(f'<button type="button" class="chip" data-s="{k}" style="--sc:{SUBJ_COL.get(k, "#5b6472")}">{_html.escape(subj_name(k, i))}</button>' for k in used))
    js = """<script>(function(){var t=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tashkent'}).format(new Date());
var up=document.getElementById('smup'),pa=document.getElementById('smpast');
[].slice.call(up.children).forEach(function(r){if(r.dataset.d<t||r.dataset.done){pa.insertBefore(r,pa.firstChild)}});
document.querySelectorAll('.smrow,.smnext').forEach(function(r){if(r.dataset.d===t)r.querySelectorAll('.smtoday').forEach(function(x){x.hidden=false})});
var n=null;document.querySelectorAll('.smnext').forEach(function(c){var ok=!n&&c.dataset.d>=t&&!c.dataset.done;if(ok)n=c;c.hidden=!ok});
document.getElementById('smh').textContent=pa.children.length;document.getElementById('smu').textContent=up.children.length;
document.getElementById('smuph').hidden=!up.children.length;document.getElementById('smpasth').hidden=!pa.children.length;
var cs=document.querySelectorAll('.smchips .chip'),run=function(k){var v=0;document.querySelectorAll('.smrow').forEach(function(r){var ok=k==='all'||r.dataset.s===k;r.hidden=!ok;if(ok)v++});document.getElementById('smnone').hidden=v>0};
cs.forEach(function(b){b.addEventListener('click',function(){cs.forEach(function(x){x.classList.toggle('on',x===b)});run(b.dataset.s)})})})();</script>"""
    return (f'<p class="lead2">{T["lead"][i]}</p><div class="stats gstats smstats">{stats}</div>{nexts}'
            f'<div class="chips smchips" role="group">{chips}</div><p class="note" id="smnone" hidden>{T["none"][i]}</p>'
            f'<h2 id="smuph"{"" if fut else " hidden"}>{T["up_h"][i]}</h2><ol class="smlist" id="smup">{"".join(_row(s, lang, href, tp, lp) for s in fut)}</ol>'
            f'<h2 id="smpasth"{"" if past else " hidden"}>{T["past_h"][i]}</h2><ol class="smlist past" id="smpast">{"".join(_row(s, lang, href, tp, lp) for s in past)}</ol>'
            f'{js}{live(lang)}')

def for_person(key, lang, href, tp, lp):
    """Section for a teacher / leader profile. key = Cyrillic teacher name or 'lead:<Latin name>'."""
    i = LANGS.index(lang)
    mine = sorted((s for s in SEMINARS if key in s["who"]), key=lambda s: s["date"], reverse=True)
    if not mine:
        return ""
    rows = "".join(_row(s, lang, href, tp, lp, " past" if (s["date"] < today() or s.get("done")) else "") for s in mine)
    return (f'<h2>{T["prof_h"][i]}</h2><ol class="smlist">{rows}</ol>'
            f'<p><a class="btn s" href="{href(SUB)}">{T["all_link"][i]} →</a></p>')



# ---------- One page per seminar: teachers/seminars/<date>/
#   photos : list of files in photos/seminars/ (each "<name>.jpg" plus "<name>-t.jpg" thumbnail)
#   about  : optional (kaa, en, uz, ru) short description of what happened
#   files  : optional downloads (presentations), list of ((kaa, en, uz, ru) label, public URL of the file in Cloudflare R2 (upload it in Portal → Files as public), size in KB)
import os as _os
def psub(s):
    return f"{SUB}{s['date']}{'-' + str(s['n']) if s.get('n') else ''}/"
_ORDER = sorted(SEMINARS, key=lambda s: s["date"])
PSUBS = {psub(s): s for s in _ORDER}

def pname(sub, i):
    s = PSUBS[sub]
    return topic(s, i) or T["p_title"][i].format(d=fmt_long(s["date"], LANGS[i]))

def pdesc(sub):
    s = PSUBS[sub]
    return tuple(f'{fmt_long(s["date"], L)}, {stime(s)} · {subj_name(s["subj"], k)}' + (f' · {topic(s, k)}' if topic(s, k) else "") for k, L in enumerate(LANGS))

def _avatar(w, tp, lp):
    if w in _STF.LEFT:
        return None
    if w.startswith("lead:"):
        sub = lp(_LIDX[w[5:]]); folder = "leaders"
    else:
        sub = tp(_TIDX[w]); folder = "teachers"
    sl = sub.rstrip("/").split("/")[-1]
    f = f"photos/{folder}/{sl}-s.jpg"
    return f if _os.path.exists(_SITE(f)) else None

def page(sub, lang, href, tp, lp, up):
    i = LANGS.index(lang); esc = _html.escape; s = PSUBS[sub]
    col = SUBJ_COL.get(s["subj"], "#5b6472"); d = _date(s["date"])
    trainers = ""
    for w in s["who"]:
        nm, link = person(w, lang, href, tp, lp); av = _avatar(w, tp, lp)
        img = f'<img src="{up}{av}" alt="" width="56" height="56" loading="lazy">' if av else '<span class="spav"></span>'
        trainers += f'<a class="sptr" href="{link}">{img}<span><small>{T["p_trainer"][i]}</small><b>{esc(nm)}</b></span></a>'
    topic = esc(_topic(s, i)) if _topic(s, i) else f'<span class="tba">{T["tba"][i]}</span>'
    hero = (f'<div class="sphero" style="--sc:{col}"><time class="spcal" datetime="{s["date"]}T{stime(s)}"><b>{d.day}</b><span>{MON_S[lang][d.month - 1]}</span><small>{d.year}</small></time>'
            f'<div class="sphx"><p class="spmeta"><span class="smsubj">{esc(subj_name(s["subj"], i))}</span>'
            f'<span class="spst" data-d="{"0000-00-00" if s.get("done") else s["date"]}" data-h="{T["p_held"][i]}" data-u="{T["p_upc"][i]}" data-t="{T["today"][i]}"></span></p>'
            f'<h2>{topic}</h2><p class="spwhen">{fmt_long(s["date"], lang)} · {stime(s)}</p><div class="sptrs">{trainers}</div></div></div>')
    about = f'<div id="spabout"{"" if s.get("about") else " hidden"}><h2>{T["p_about"][i]}</h2><p class="lead2" style="white-space:pre-line">{esc(s["about"][i]) if s.get("about") else ""}</p></div>'
    att = ""
    if s.get("attended"):
        att = (f'<h2>{T["p_att_h"][i]} <span class="spn">{len(s["attended"])}</span></h2><ul class="spatt" style="--sc:{col}">'
               + "".join(f"<li>{esc(n)}</li>" for n in s["attended"]) + "</ul>")
    ph = s.get("photos", [])
    if ph:
        gal = (f'<div class="spgal">' + "".join(
            f'<button type="button" class="spimg" data-full="{up}photos/seminars/{f}"><img src="{up}photos/seminars/{f[:-4]}-t.jpg" alt="{esc(pname(sub, i))}" loading="lazy"></button>' for f in ph)
            + f'</div><dialog class="splb" id="splb"><img alt=""><form method="dialog"><button class="splbx" aria-label="{("Jabıw", "Close", "Yopish", "Закрыть")[i]}">×</button></form></dialog>'
            '<script>(function(){var d=document.getElementById("splb"),im=d.querySelector("img");document.querySelectorAll(".spimg").forEach(function(b){b.onclick=function(){im.src=b.dataset.full;d.showModal()}});d.onclick=function(e){if(e.target===d)d.close()}})();</script>')
    else:
        gal = f'<p class="spempty">{T["p_nophotos"][i]}</p>'
    k = _ORDER.index(s); prv = _ORDER[k - 1] if k else None; nxt = _ORDER[k + 1] if k + 1 < len(_ORDER) else None
    nav = '<nav class="spnav">' + (f'<a href="{href(psub(prv))}"><small>← {T["p_prev"][i]}</small><b>{esc(pname(psub(prv), i))}</b></a>' if prv else "<span></span>") \
          + (f'<a class="r" href="{href(psub(nxt))}"><small>{T["p_next"][i]} →</small><b>{esc(pname(psub(nxt), i))}</b></a>' if nxt else "<span></span>") + '</nav>'
    js = ('<script>(function(){var e=document.querySelector(".spst"),t=new Date(),y=t.getFullYear()+"-"+("0"+(t.getMonth()+1)).slice(-2)+"-"+("0"+t.getDate()).slice(-2);'
          'e.textContent=e.dataset.d<y?e.dataset.h:e.dataset.d==y?e.dataset.t:e.dataset.u;e.className+=" "+(e.dataset.d<y?"h":e.dataset.d==y?"t":"u")})();</script>')
    pdf = f'files/seminars/{s["date"]}-{lang}.pdf'
    dl = (f'<a class="btn p spdl" href="{up}{pdf}" download><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12M7 10l5 5 5-5M5 21h14"/></svg>'
          f'{T["p_pdf"][i]} <small>PDF · {_os.path.getsize(_SITE(pdf)) // 1024} KB</small></a>') if _os.path.exists(_SITE(pdf)) else ""
    fl = ""
    if s.get("files"):
        fl = (f'<h2>{T["p_files"][i]}</h2><ul class="spfiles">' + "".join(
            f'<li><a href="{esc(u)}" target="_blank" rel="noopener"><span class="spfi">PDF</span><span><b>{esc(lb[i])}</b><small>PDF · {f"{kb:,}".replace(",", " ")} KB</small></span>'
            f'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12M7 10l5 5 5-5M5 21h14"/></svg></a></li>'
            for lb, u, kb in s["files"]) + "</ul>")
    import news as _NW  # same comment system as news posts; key "<date>-seminar" (moderated in Portal → Admin → Comments)
    cm = "" if s.get("n") else f'<div class="spcm">{_NW.comments(None, i, s["date"] + "-seminar")}</div>'
    return (hero + (f'<p class="btns">{dl}</p>' if dl else "") + about + fl + f'<h2>{T["p_photos"][i]}</h2>{gal}' + att + cm + nav
            + f'<p class="btns"><a class="btn s" href="{href(SUB)}">← {T["all_link"][i]}</a></p>' + js + live(lang))
