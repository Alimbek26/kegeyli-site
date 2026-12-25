# course/ — the counsellor training course page (4 languages) that keeps its lessons together:
#   Lesson 1.1  International curricula (IB, A-Level, AP)      -> existing page curricula/ (curricula.py)
#   Lesson 1.2  Overseas admissions logic & counselling-office SOP -> course/admissions/ (this file)
#   Lesson 1.4  SOP case study: Student C -> UK G5 Computer Science -> course/sop-case/ (coursesop.py)
# Content of 1.2: the school counsellor's notes from the seminar by Ye Wenbing (Dec 2026),
# plus extra notes for Uzbekistan and dates for the 2026-27 cycle. Prefix for styles: ks-
# (plus the shared curricula styles cu*). Add a new lesson = one entry in LESSONS (+ its own page).
import html as _html
import curricula as CUA
import coursequiz as CQ
import coursesop as SOP

SUB = "course/"
LSUB = "course/admissions/"
SUBS = (SUB, LSUB, SOP.SUB, CQ.SUB_TEST)
L = lambda a, b, c, d: (a, b, c, d)
_svg = CUA._svg

NAME = L("Másláhátshiler ushın kurs", "Counsellor training course", "Maslahatchilar uchun kurs", "Курс для консультантов")
DESC = L("«Xalıqaralıq bilim ekosisteması hám kolledj másláhátshiligi» kursı: barlıq sabaqlar bir jerde — xalıqaralıq baǵdarlamalar, shet el universitetlerine qabıllaw logikası, másláhát bóliminiń SOP hám haqıyqıy SOP keysi.",
         "The “International Education Ecosystem & College Counselling” course: all lessons in one place — international curricula, overseas admissions logic, the counselling-office SOP and a real SOP case study.",
         "«Xalqaro ta’lim ekotizimi va kollej maslahatchiligi» kursi: barcha darslar bir joyda — xalqaro dasturlar, xorijiy universitetlarga qabul mantig‘i, maslahat bo‘limi SOP va haqiqiy SOP keysi.",
         "Курс «Международная образовательная экосистема и школьное консультирование»: все уроки в одном месте — международные программы, логика приёма в зарубежные вузы, SOP консультационного отдела и реальный кейс SOP.")
LNAME = L("Qabıllaw logikası hám másláhát bóliminiń SOP", "Admissions logic & counselling-office SOP", "Qabul mantig‘i va maslahat bo‘limi SOP", "Логика приёма и SOP консультационного отдела")
LDESC = L("AQSh/Kanada, Ullı Britaniya, Singapur, Malayziya hám Qıtay universitetleri arzanı qalay oqıydı hám mektep másláhát bólimi qalay islewi kerek — grafikalar menen túsinikli qollanba.",
          "How universities in the US/Canada, UK, Singapore, Malaysia and China read an application, and how a school counselling office should work — a visual guide.",
          "AQSh/Kanada, Buyuk Britaniya, Singapur, Malayziya va Xitoy universitetlari arizani qanday o‘qiydi va maktab maslahat bo‘limi qanday ishlashi kerak — grafikalar bilan tushunarli qo‘llanma.",
          "Как вузы США/Канады, Великобритании, Сингапура, Малайзии и Китая читают заявку и как должен работать школьный консультационный отдел — наглядное руководство.")
ICON = ('<path d="M3 6l9-3 9 3-9 3z"/><path d="M7 7.5V12c0 1.5 2.2 3 5 3s5-1.5 5-3V7.5"/><path d="M5 20h14M8 20v-3M12 20v-3M16 20v-3"/>', "#353E81")
BLUE = "#353E81"
C = dict(us="#2f6fd6", uk="#c2364a", sg="#d9822b", my="#1f9a7a", cn="#8a3fb8", cnsg="#8a3fb8", uz="#1eb53a")

COURSE = L("Xalıqaralıq bilim ekosisteması hám kolledj másláhátshiligi sistemasın qurıw",
           "International Education Ecosystem & College Counselling System Building",
           "Xalqaro ta’lim ekotizimi va kollej maslahatchiligi tizimini qurish",
           "Международная образовательная экосистема и построение системы школьного консультирования")

# ---- the course page ----------------------------------------------------------
H = dict(
 eb=L("Muǵallimler hám másláhátshiler ushın kurs", "Course for teachers & counsellors", "O‘qituvchilar va maslahatchilar uchun kurs", "Курс для учителей и консультантов"),
 lead=L("Mektep másláhátshisi bul kurstı oqıp atır hám hár bir sabaqtan keyin onıń mazmunın túsinikli qollanbaǵa aylandırıp, usı jerge qosıp baradı. Sabaqlar izbe-iz — birinshisinen baslań.",
        "Our school counsellor is taking this course and turns every lesson into a clear guide on this page. The lessons build on each other — start with the first one.",
        "Maktab maslahatchisi ushbu kursni o‘qimoqda va har bir darsdan keyin uning mazmunini tushunarli qo‘llanmaga aylantirib, shu yerga qo‘shib boradi. Darslar ketma-ket — birinchisidan boshlang.",
        "Наш школьный консультант проходит этот курс и после каждого урока превращает его в понятное руководство на этой странице. Уроки идут по порядку — начните с первого."),
 mod=L("1-modul", "Module 1", "1-modul", "Модуль 1"),
 modh=L("Xalıqaralıq oqıw sistemaları hám universitetke qabıllaw", "International systems and university admissions", "Xalqaro ta’lim tizimlari va universitetga qabul", "Международные системы обучения и поступление в вузы"),
 les=L("Sabaq", "Lesson", "Dars", "Урок"),
 open_=L("Sabaqtı ashıw", "Open the lesson", "Darsni ochish", "Открыть урок"),
 learn=L("Ne úyrenesiz", "What you will learn", "Nimani o‘rganasiz", "Что вы узнаете"),
 who=L("Kim ushın", "For whom", "Kim uchun", "Для кого"),
 who_t=L("Másláhátshiler, klass basshıları, pán muǵallimleri, ata-analar", "Counsellors, class teachers, subject teachers, parents", "Maslahatchilar, sinf rahbarlari, fan o‘qituvchilari, ota-onalar", "Консультанты, классные руководители, учителя-предметники, родители"),
 n_les=L("sabaq", "lessons", "dars", "урока"),
 n_lang=L("til", "languages", "til", "языка"),
 n_sys=L("oqıw sisteması", "education systems", "ta’lim tizimi", "систем образования"),
 path=L("Kurs jolı", "Course path", "Kurs yo‘li", "Путь курса"),
 soon=L("Keyingi sabaqlar kurs dawam etken sayın qosıladı.", "More lessons will be added as the course continues.", "Keyingi darslar kurs davom etgan sari qo‘shiladi.", "Новые уроки будут добавляться по ходу курса."),
 src=L("Derek: mektep másláhátshisiniń kurs boyınsha jazbaları (2026-jıl dekabr). Qaǵıydalar hár jılı ózgeredi — rásmiy saytlardan tekseriń.",
       "Source: the school counsellor's notes from the course (December 2026). Rules change every year — check the official websites.",
       "Manba: maktab maslahatchisining kurs bo‘yicha yozuvlari (2026-yil dekabr). Qoidalar har yili o‘zgaradi — rasmiy saytlardan tekshiring.",
       "Источник: записи школьного консультанта по курсу (декабрь 2026). Правила меняются каждый год — проверяйте на официальных сайтах."),
)

LESSONS = [  # (number, page, title, one-line summary, [what you learn], colour)
 ("1.1", CUA.SUB, L("Xalıqaralıq oqıw baǵdarlamaları: IB, A-Level, AP", "International curricula: IB, A-Level, AP", "Xalqaro o‘quv dasturlari: IB, A-Level, AP", "Международные программы: IB, A-Level, AP"),
  L("Úsh xalıqaralıq baǵdarlamanıń logikası, bahalaw qaǵıydaları hám qaysı oqıwshıǵa qaysısı sáykes ekeni.", "The logic of three international programmes, how they are graded and which student each one suits.", "Uchta xalqaro dasturning mantig‘i, baholash qoidalari va qaysi o‘quvchiga qaysi biri mosligi.", "Логика трёх международных программ, правила оценивания и кому какая подходит."),
  [L("IB, A-Level hám AP filosofiyası", "IB, A-Level and AP philosophy", "IB, A-Level va AP falsafasi", "Философия IB, A-Level и AP"),
   L("IB diplom qaǵıydaları + tekseriwshi", "IB diploma rules + checker", "IB diplom qoidalari + tekshiruvchi", "Правила IB-диплома + проверка"),
   L("Pánler hám qánigelik", "Subjects and majors", "Fanlar va mutaxassislik", "Предметы и специальность"),
   L("8-klasstan jol kartası", "Road map from Grade 8", "8-sinfdan yo‘l xaritasi", "Дорожная карта с 8 класса")], "#4f46e5"),
 ("1.2", LSUB, LNAME,
  L("Bir oqıwshı — bes oqılıw: hár el arzanı ózinshe bahalaydı. Hám bunı mektepte tártipke salatuǵın SOP.", "One student, five readings: every country judges the file its own way — and the SOP that puts this in order at school.", "Bir o‘quvchi — besh xil o‘qilish: har bir davlat arizani o‘zicha baholaydi. Va buni maktabda tartibga soladigan SOP.", "Один ученик — пять прочтений: каждая страна оценивает заявку по-своему. И SOP, который наводит в этом порядок в школе."),
  [L("5 el: AQSh/Kanada, Ullı Britaniya, Singapur, Malayziya, Qıtay", "5 countries: US/CA, UK, Singapore, Malaysia, China", "5 davlat: AQSh/Kanada, Buyuk Britaniya, Singapur, Malayziya, Xitoy", "5 стран: США/Канада, Великобритания, Сингапур, Малайзия, Китай"),
   L("Ózbekstan oqıwshıları ushın eskertpeler", "Notes for students from Uzbekistan", "O‘zbekiston o‘quvchilari uchun eslatmalar", "Заметки для учеников из Узбекистана"),
   L("2026–27 jılǵı tiykarǵı múddetler", "Key dates for 2026–27", "2026–27 yilgi asosiy muddatlar", "Ключевые даты 2026–27"),
   L("Másláhát bóliminiń SOP + 90 kúnlik reje", "Office SOP + 90-day plan", "Maslahat bo‘limi SOP + 90 kunlik reja", "SOP отдела + план на 90 дней")], BLUE),
 (SOP.NUM, SOP.SUB, SOP.NAME, SOP.SUMMARY, SOP.LEARN, SOP.COL),
]
LFLAGS = {LSUB: ("us", "ca", "gb", "sg", "my", "cn"), SOP.SUB: ("gb", "uz")}


def _share(i, sub, title):
    """Same share buttons as the curricula page, for another address."""
    import news as NW
    from urllib.parse import quote
    url = NW.SITE + NW.LP[i] + sub
    qu, qt = quote(url), quote(title)
    links = [("tg", "Telegram", f"https://t.me/share/url?url={qu}&text={qt}", NW._i("tg")),
             ("wa", "WhatsApp", f"https://wa.me/?text={qt}%20{qu}", NW._i("wa")),
             ("fb", "Facebook", f"https://www.facebook.com/sharer/sharer.php?u={qu}", NW._i("fb")),
             ("x", "X", f"https://twitter.com/intent/tweet?url={qu}&text={qt}", NW._i("x")),
             ("li", "LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={qu}", _svg(CUA.I_LI))]
    return (f'<div class="nshare cushare cushb"><span>{NW.SHARE[i]}</span>'
            + "".join(f'<a class="ns-{k}" href="{h}" target="_blank" rel="noopener" aria-label="{lab}" title="{lab}">{ic}</a>' for k, lab, h, ic in links)
            + f'<button type="button" class="ns-ln" data-u="{url}" data-ok="{NW.COPIED[i]}" title="{NW.COPY[i]}" aria-label="{NW.COPY[i]}">{NW._i("ln")}</button>'
            + f'<button type="button" class="ns-more" data-u="{url}" data-t="{_html.escape(title)}" title="{CUA.MORE[i]}" aria-label="{NW.SHARE[i]}: {CUA.MORE[i]}" hidden>{_svg(CUA.I_SH)}</button></div>'
            + "<script>document.querySelectorAll('.cushare').forEach(function(w){var b=w.querySelector('.ns-ln'),m=w.querySelector('.ns-more');"
              "b.onclick=function(){var u=b.dataset.u;(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){b.classList.add('ok');b.title=b.dataset.ok;setTimeout(function(){b.classList.remove('ok')},1800)}).catch(function(){prompt('',u)})};"
              "if(navigator.share){m.hidden=false;m.onclick=function(){navigator.share({title:m.dataset.t,url:m.dataset.u}).catch(function(){})}}})</script>")


def course_badge(i, href, num):
    """Small banner for a lesson page: 'Lesson X of the course' + link to the course page."""
    nxt = [l for l in LESSONS if l[0] > num]
    prv = [l for l in LESSONS if l[0] < num]
    nav = ""
    if prv:
        nav += f'<a class="ks-bn" href="{href(prv[-1][1])}">← {H["les"][i]} {prv[-1][0]}</a>'
    if nxt:
        nav += f'<a class="ks-bn" href="{href(nxt[0][1])}">{H["les"][i]} {nxt[0][0]} →</a>'
    else:
        nav += f'<a class="ks-bn" href="{href(CQ.SUB_TEST)}">{CQ.T["final_h"][i]} →</a>'
    return (f'<div class="ks-badge"><span class="ks-bnum">{num}</span><div><small>{H["les"][i]} {num} · {H["mod"][i]}</small>'
            f'<a href="{href(SUB)}"><b>{COURSE[i]}</b></a></div><div class="ks-bnav">{nav}</div></div>')


def test_badge(i, href):
    """Banner for the final test page (course/test/)."""
    last = LESSONS[-1]
    return (f'<div class="ks-badge"><span class="ks-bnum">✓</span><div><small>{H["mod"][i]}</small>'
            f'<a href="{href(SUB)}"><b>{COURSE[i]}</b></a></div><div class="ks-bnav"><a class="ks-bn" href="{href(last[1])}">← {H["les"][i]} {last[0]}</a></div></div>')


def test_page(i, up, href, sb, verify_sub):
    return CQ.test_page(i, up, href, LESSONS, sb, test_badge(i, href), verify_sub)


def hub(i, up, href):
    path = "".join(f'<li style="--c:{c}"><a href="{href(p)}"><span>{n}</span><b>{t[i]}</b></a></li>' for n, p, t, s, w, c in LESSONS)
    path += f'<li style="--c:#b45309"><a href="{href(CQ.SUB_TEST)}"><span>✓</span><b>{CQ.T["final_h"][i]}</b></a></li>'
    prog, fcard = CQ.hub_progress(i, href)
    cards = ""
    for n, p, t, s, w, c in LESSONS:
        ul = "".join(f'<li>{x[i]}</li>' for x in w)
        cards += (f'<article class="ks-les" style="--c:{c}"><div class="ks-lnum"><small>{H["les"][i]}</small><b>{n}</b></div>'
                  f'<div class="ks-lbody"><h3><a href="{href(p)}">{t[i]}</a></h3>' + ('<p class="ks-lfl">' + "".join(_flag(c, 26) for c in LFLAGS[p]) + '</p>' if p in LFLAGS else "") + f'<p>{s[i]}</p><h4>{H["learn"][i]}</h4><ul>{ul}</ul>'
                  f'{CQ.status(n)}<a class="btn p" href="{href(p)}">{H["open_"][i]} →</a></div></article>')
    stats = (f'<div class="ks-stats"><div><b>{len(LESSONS)}</b><span>{H["n_les"][i]}</span></div><div><b>4</b><span>{H["n_lang"][i]}</span></div>'
             f'<div><b>8</b><span>{H["n_sys"][i]}</span></div></div>')
    hero = (f'<div class="ks-hero"><span class="cueb" style="color:{BLUE};background:color-mix(in srgb,{BLUE} 10%,transparent)">{_svg(ICON[0], 16)} {H["eb"][i]}</span>'
            f'<h2>{COURSE[i]}</h2><p>{H["lead"][i]}</p>{stats}<p class="ks-who"><b>{H["who"][i]}:</b> {H["who_t"][i]}</p></div>')
    mod = (f'<section class="cusec"><h2><span class="cutag" style="--c:{BLUE}">{H["mod"][i]}</span> {H["modh"][i]}</h2>'
           f'{prog}<ol class="ks-path" aria-label="{H["path"][i]}">{path}</ol><div class="ks-lessons">{cards}{fcard}</div><p class="cunote">{H["soon"][i]}</p></section>')
    return hero + mod + CQ.practice(i, LESSONS) + __import__("counseling").match_card(i, up) + _share(i, SUB, COURSE[i]) + f'<p class="note cusrc">{H["src"][i]}</p>' + CQ.JS


# ---- Lesson 1.2 -------------------------------------------------------------
T = dict(
 eb=L("Kurs · 1.2-sabaq", "Course · Lesson 1.2", "Kurs · 1.2-dars", "Курс · урок 1.2"),
 h=L("Bir oqıwshı — bes oqılıw: shet el universitetleri arzanı qalay bahalaydı", "One student, five readings: how universities abroad judge an application", "Bir o‘quvchi — besh xil o‘qilish: xorijiy universitetlar arizani qanday baholaydi", "Один ученик — пять прочтений: как зарубежные вузы оценивают заявку"),
 lead=L("Bir oqıwshı kóbinese bir neshe elge birden arza beredi. Hár el bir attestattı óz «tilinde» oqıydı. Másláhátshi bes tilde birden sóylesiwi kerek. Bul bette bes sistema ápiwayı tilde túsindiriledi hám mektep másláhát bólimi ushın tayın SOP (standart jumıs tártibi) berilgen.",
        "One student often applies to several countries at once, and each country reads the same transcript in its own “language”. A counsellor has to speak all five at once. This page explains the five systems in plain words and gives a ready Standard Operating Procedure (SOP) for a school counselling office.",
        "Bir o‘quvchi ko‘pincha bir necha davlatga birdaniga ariza beradi. Har bir davlat bitta attestatni o‘z «tilida» o‘qiydi. Maslahatchi beshala tilda birdaniga gapirishi kerak. Bu sahifada besh tizim oddiy tilda tushuntiriladi va maktab maslahat bo‘limi uchun tayyor SOP (standart ish tartibi) berilgan.",
        "Ученик часто подаёт документы сразу в несколько стран, и каждая читает один и тот же аттестат на своём «языке». Консультант должен говорить на всех пяти сразу. Здесь пять систем объяснены простыми словами, а также дан готовый SOP (стандартный порядок работы) для школьного консультационного отдела."),
 p1=L("1-bólim · Qabıllaw logikası", "Part 1 · Admissions logic", "1-qism · Qabul mantig‘i", "Часть 1 · Логика приёма"),
 p2=L("2-bólim · Másláhát bóliminiń SOP", "Part 2 · Counselling-office SOP", "2-qism · Maslahat bo‘limi SOP", "Часть 2 · SOP консультационного отдела"),
 s1=L("Bir oqıwshı — bes oqılıw", "One student, five readings", "Bir o‘quvchi — besh xil o‘qilish", "Один ученик — пять прочтений"),
 s1p=L("Bir bahalar hám bir iskerlik hár elde basqa qaǵıyda menen bahalanadı.", "The same grades and activities are judged by different rules in each destination.", "Bir xil baholar va faoliyat har bir davlatda boshqa qoida bilan baholanadi.", "Одни и те же оценки и достижения в каждой стране оцениваются по своим правилам."),
 s2=L("Hár el ne kóredi hám másláhátshi ne isleydi", "What each system looks at — and what the counsellor does", "Har bir tizim nimaga qaraydi va maslahatchi nima qiladi", "На что смотрит каждая система и что делает консультант"),
 s2p=L("Eldi tańlań: logikası, talapları hám másláhátshiniń háreketleri.", "Choose a country to see its logic, requirements and the counsellor's actions.", "Davlatni tanlang: mantig‘i, talablari va maslahatchining harakatlari.", "Выберите страну: её логика, требования и действия консультанта."),
 core=L("Tiykarǵı ideya", "Core idea", "Asosiy g‘oya", "Главная идея"),
 steps=L("Qádemler", "Steps", "Bosqichlar", "Шаги"),
 todo=L("Másláhátshi ne isleydi", "Counsellor actions", "Maslahatchi nima qiladi", "Что делает консультант"),
 s3=L("Bes sistema qatar", "Five tracks side by side", "Besh tizim yonma-yon", "Пять систем рядом"),
 dim=L("Ólshem", "Dimension", "O‘lchov", "Параметр"),
 take=L("Úsh tiykarǵı juwmaq", "Three cross-track takeaways", "Uchta asosiy xulosa", "Три общих вывода"),
 s4=L("Ózbekstan oqıwshıları ushın shınlıq", "Reality check for students from Uzbekistan", "O‘zbekiston o‘quvchilari uchun haqiqat", "Реальность для учеников из Узбекистана"),
 s4p=L("Bizdiń mektep pitkeriw attestatı 11 jıldan keyin beriledi. Kóp shet el universitetleri 12 jıl yamasa joqarı dárejeli sertifikat kútedi. Bul hár bir el ushın neni ańlatadı:",
       "Our school leaving certificate is issued after 11 years. Many universities abroad expect 12 years or an advanced qualification. Here is what that means for each track:",
       "Maktabimiz bitiruv attestati 11 yildan keyin beriladi. Ko‘p xorijiy universitetlar 12 yil yoki yuqori darajali sertifikat kutadi. Bu har bir davlat uchun nimani anglatadi:",
       "Наш аттестат выдаётся после 11 лет обучения. Многие зарубежные вузы ждут 12 лет или продвинутую квалификацию. Что это значит для каждой страны:"),
 s5=L("2026–27 jılǵı tiykarǵı múddetler", "Key dates for the 2026–27 cycle", "2026–27 yilgi asosiy muddatlar", "Ключевые даты цикла 2026–27"),
 s5p=L("Múddetler hár jılı ózgeredi. Oqıwshılarǵa aytıwdan aldın rásmiy saytta tekseriń.", "Dates change every year. Always confirm on the official website before telling students.", "Muddatlar har yili o‘zgaradi. O‘quvchilarga aytishdan oldin rasmiy saytda tekshiring.", "Даты меняются каждый год. Прежде чем сообщать ученикам, проверьте на официальном сайте."),
 when=L("Qashan", "When", "Qachon", "Когда"),
 sys=L("Sistema", "System", "Tizim", "Система"),
 what=L("Ne boladı", "What happens", "Nima bo‘ladi", "Что происходит"),
 us_dl=L("AQSh: kóp universitetlerde Early Decision / Early Action múddeti 1-noyabr átirapında, Regular Decision — yanvar basında. Hár universitetti tekseriń.",
         "US: many universities have Early Decision / Early Action deadlines around 1 November and Regular Decision in early January — check each university.",
         "AQSh: ko‘p universitetlarda Early Decision / Early Action muddati 1-noyabr atrofida, Regular Decision — yanvar boshida. Har bir universitetni tekshiring.",
         "США: у многих вузов сроки Early Decision / Early Action — около 1 ноября, Regular Decision — в начале января. Проверяйте каждый вуз."),
 s6=L("Másláhátshiler ushın tórt keńes", "Four tips for counsellors", "Maslahatchilar uchun to‘rtta maslahat", "Четыре совета консультантам"),
 s7=L("Másláhát bóliminiń standart jumıs tártibi (SOP)", "Standard Operating Procedure for the counselling office", "Maslahat bo‘limining standart ish tartibi (SOP)", "Стандартный порядок работы (SOP) консультационного отдела"),
 s7p=L("SOP bir másláhátshiniń jeke sheberligin pútkil bólimniń jumıs usılına aylandıradı.", "An SOP turns one counsellor's personal skill into the whole office's way of working.", "SOP bitta maslahatchining shaxsiy mahoratini butun bo‘limning ish usuliga aylantiradi.", "SOP превращает личное мастерство одного консультанта в способ работы всего отдела."),
 raci=L("SOP-1 · Kim ne isleydi", "SOP-1 · Who does what", "SOP-1 · Kim nima qiladi", "SOP-1 · Кто что делает"),
 role=L("Lawazım", "Role", "Lavozim", "Роль"),
 duty=L("Tiykarǵı wazıypa", "Core duty", "Asosiy vazifa", "Основная задача"),
 deliv=L("Nátiyje (hújjet)", "Key deliverable", "Natija (hujjat)", "Результат (документ)"),
 raci_n=L("Kishi mektepte bir adam bir neshe lawazımdı atqarıwı múmkin — eń tiykarǵısı, hár wazıypanıń atı belgili iyesi bolıwı.", "In a small school one person may hold several roles — what matters is that every duty has a named owner.", "Kichik maktabda bir kishi bir necha lavozimni bajarishi mumkin — eng muhimi, har bir vazifaning aniq egasi bo‘lishi.", "В небольшой школе один человек может совмещать несколько ролей — главное, чтобы у каждой задачи был конкретный ответственный."),
 one=L("SOP-2 · «Hár oqıwshıǵa bir bet»", "SOP-2 · “One page per student”", "SOP-2 · «Har bir o‘quvchiga bir sahifa»", "SOP-2 · «Одна страница на ученика»"),
 one_p=L("Bir betlik file oqıwshı 9-klassqa kirgende ashıladı hám pitkergenshe júritiledi. Hár shárekte hám áhmiyetli waqıyalarda jańalanadı. Tolıq kóriw huqıqı tek juwapker másláhátshi menen bólim baslıǵında.",
         "A one-page file is opened when the student enters Grade 9 and kept until graduation. It is updated every term and at key moments. Full access only for the responsible counsellor and the Head of Counselling.",
         "Bir sahifalik fayl o‘quvchi 9-sinfga kirganda ochiladi va bitirguncha yuritiladi. Har chorakda va muhim voqealarda yangilanadi. To‘liq ko‘rish huquqi faqat mas’ul maslahatchi va bo‘lim boshlig‘ida.",
         "Файл на одну страницу открывается, когда ученик переходит в 9 класс, и ведётся до выпуска. Обновляется каждую четверть и в ключевые моменты. Полный доступ — только у ответственного консультанта и руководителя отдела."),
 fields=L("Qaysı maǵlıwmatlar bolıwı kerek:", "Fields to include:", "Qaysi ma’lumotlar bo‘lishi kerak:", "Какие поля включить:"),
 sample=L("Úlgi", "Sample layout", "Namuna", "Образец"),
 cards=L("SOP-4 · Bes tiykarǵı process kartası", "SOP-4 · Five key process cards", "SOP-4 · Beshta asosiy jarayon kartasi", "SOP-4 · Пять ключевых процессов"),
 s8=L("SOP-3 · Jıllıq jumıs kalendarı: 9-klasstan 12-klassqa shekem", "SOP-3 · Annual work calendar: Grade 9 to Grade 12", "SOP-3 · Yillik ish kalendari: 9-sinfdan 12-sinfgacha", "SOP-3 · Годовой календарь работы: с 9 по 12 класс"),
 s8p=L("Hár aynada bólim orınlawı kerek bolǵan háreketler. Bizde 11 klass — sonlıqtan hár qádemdi bir basqısh erterek baslań.", "The actions the office must complete in each window. We have 11 grades, so start every step one window earlier.", "Har bir oynada bo‘lim bajarishi kerak bo‘lgan harakatlar. Bizda 11 sinf — shuning uchun har qadamni bir bosqich oldinroq boshlang.", "Действия, которые отдел выполняет в каждом окне. У нас 11 классов, поэтому начинайте каждый шаг на одно окно раньше."),
 qc=L("SOP-5 · Sapa qadaǵalawı", "SOP-5 · Quality control & compliance", "SOP-5 · Sifat nazorati", "SOP-5 · Контроль качества"),
 crisis=L("SOP-6 · Krizis hám shegaralar", "SOP-6 · Crisis & boundaries", "SOP-6 · Inqiroz va chegaralar", "SOP-6 · Кризисы и границы"),
 s9=L("Bólimdi 90 kúnde iske túsiriw", "Office rollout in 90 days", "Bo‘limni 90 kunda ishga tushirish", "Запуск отдела за 90 дней"),
 days=L("Kúnler", "Days", "Kunlar", "Дни"),
 quote=L("«Bar múmkinshilikler ishinde kim ekenińizdi anıq kórsetiń.»", "“Within the options available to you, show clearly who you are.”", "«Mavjud imkoniyatlar ichida kim ekaningizni aniq ko‘rsating.»", "«В рамках доступных возможностей ясно покажите, кто вы.»"),
 quote_p=L("Qabıllawdıń logikası usı. SOP hár bir oqıwshınıń birdey ólshemler menen, óz waqtında hám birdey sapada bes «tilde» de usınılıwın támiyinleydi.",
           "That is the logic of admissions. The SOP makes sure every student is presented by the same standards, at the right time and with the same quality — in all five “languages”.",
           "Qabulning mantig‘i shu. SOP har bir o‘quvchining bir xil mezonlar bilan, o‘z vaqtida va bir xil sifatda beshala «tilda» ham taqdim etilishini ta’minlaydi.",
           "Такова логика приёма. SOP гарантирует, что каждый ученик представлен по одним стандартам, вовремя и одинаково качественно — на всех пяти «языках»."),
 s10=L("Ózińizdi tekseriń: ámeliyattaǵı jaǵdaylar", "Test yourself: case check", "O‘zingizni tekshiring: amaliy holatlar", "Проверьте себя: разбор случаев"),
 s10p=L("Aldın ózińiz oylań, keyin juwaptı ashıń.", "Think about your answer first, then open it.", "Avval o‘zingiz o‘ylang, keyin javobni oching.", "Сначала подумайте сами, затем откройте ответ."),
 task=L("Ámeliy tapsırma", "Practice task", "Amaliy topshiriq", "Практическое задание"),
 task_p=L("Ullı Britaniyada injenerlikti oqıwdı qáleytuǵın 9-klass oqıwshısı ushın SOP rejesin dúziń: pánler, emtixanlar, Foundation yamasa A-Level jolı, kalendar hám hár qádem ushın juwapker.",
          "Write an SOP plan for a Grade 9 student who wants to study Engineering in the UK: subjects, tests, Foundation or A-Level route, calendar and who is responsible for each step.",
          "Buyuk Britaniyada muhandislikni o‘qimoqchi bo‘lgan 9-sinf o‘quvchisi uchun SOP rejasini tuzing: fanlar, imtihonlar, Foundation yoki A-Level yo‘li, kalendar va har bir qadam uchun mas’ul.",
          "Составьте план SOP для ученика 9 класса, который хочет изучать инженерию в Великобритании: предметы, экзамены, путь через Foundation или A-Level, календарь и ответственный за каждый шаг."),
 s11=L("Atamalar sózligi", "Glossary", "Atamalar lug‘ati", "Словарь терминов"),
 s12=L("Eń sońǵı qaǵıydalardı usı jerden tekseriń", "Check the latest rules here", "Eng so‘nggi qoidalarni shu yerdan tekshiring", "Актуальные правила — здесь"),
 ans=L("Juwap", "Answer", "Javob", "Ответ"),
 src=L("Derek: mektep másláhátshisiniń Ye Wenbing seminarı («Overseas University Admissions Logic & Counseling-Office SOP Development», 2026-jıl dekabr) boyınsha jazbaları; Ózbekstan boyınsha eskertpeler hám múddetler másláhátshi tárepinen qosıldı. Qaǵıydalar hár jılı ózgeredi — rásmiy saytlardan tekseriń.",
       "Source: the school counsellor's notes from the seminar by Ye Wenbing (“Overseas University Admissions Logic & Counseling-Office SOP Development”, December 2026); the Uzbekistan notes and dates were added by the counsellor. Rules change every year — check the official websites.",
       "Manba: maktab maslahatchisining Ye Wenbing seminari («Overseas University Admissions Logic & Counseling-Office SOP Development», 2026-yil dekabr) bo‘yicha yozuvlari; O‘zbekiston bo‘yicha eslatmalar va muddatlar maslahatchi tomonidan qo‘shildi. Qoidalar har yili o‘zgaradi — rasmiy saytlardan tekshiring.",
       "Источник: записи школьного консультанта по семинару Ye Wenbing («Overseas University Admissions Logic & Counseling-Office SOP Development», декабрь 2026); заметки по Узбекистану и даты добавлены консультантом. Правила меняются каждый год — проверяйте на официальных сайтах."),
)

# five systems: key, short name, tag, question
SYSTEMS = [
 ("us", L("AQSh / Kanada", "US / Canada", "AQSh / Kanada", "США / Канада"), L("Kompleks bahalaw", "Holistic review", "Kompleks baholash", "Комплексная оценка"),
  L("«Qanshelli jaqsı oqıdıńız — hám siz kimsiz?»", "“How well did you do — and who are you?”", "«Qanchalik yaxshi o‘qidingiz — va siz kimsiz?»", "«Насколько хорошо вы учились — и кто вы?»")),
 ("uk", L("Ullı Britaniya", "United Kingdom", "Buyuk Britaniya", "Великобритания"), L("UCAS · shártli usınıs", "UCAS · conditional offers", "UCAS · shartli taklif", "UCAS · условное предложение"),
  L("«Boljawlı bahalarıńız haqıyqıy bahaǵa aylana ma?»", "“Will your predicted grades turn into real grades?”", "«Bashoratli baholaringiz haqiqiy bahoga aylanadimi?»", "«Превратятся ли прогнозные оценки в реальные?»")),
 ("sg", L("Singapur", "Singapore", "Singapur", "Сингапур"), L("Qatań shegaralar", "Hard thresholds", "Qat’iy chegaralar", "Жёсткие пороги"),
  L("«Talaplardan óte alasız ba, pánlerińiz durıs pa?»", "“Do you pass the gates, with the right subjects?”", "«Talablardan o‘ta olasizmi, fanlaringiz to‘g‘rimi?»", "«Проходите ли вы пороги и те ли у вас предметы?»")),
 ("my", L("Malayziya", "Malaysia", "Malayziya", "Малайзия"), L("Úsh dárwaza", "Three gates", "Uchta darvoza", "Три ворот"),
  L("«12 jıl mektep, til hám hújjetler bar ma?»", "“12 years of school, language and documents?”", "«12 yil maktab, til va hujjatlar bormi?»", "«12 лет школы, язык и документы есть?»")),
 ("cn", L("Qıtay", "China", "Xitoy", "Китай"), L("Arzanı kórip shıǵıw", "Application review", "Arizani ko‘rib chiqish", "Рассмотрение заявки"),
  L("«CSCA, HSK hám legallestirilgen hújjetler tayın ba?»", "“CSCA, HSK and legalised documents — ready?”", "«CSCA, HSK va legallashtirilgan hujjatlar tayyormi?»", "«CSCA, HSK и легализованные документы готовы?»")),
]

# country tabs: key -> (title, core, [gates (title, sub)], [actions], warning, table or None)
TRACKS = {
 "us": (L("AQSh / Kanada · Kompleks bahalaw (holistic review)", "US / Canada · Holistic review", "AQSh / Kanada · Kompleks baholash (holistic review)", "США / Канада · Комплексная оценка (holistic review)"),
  L("Milliy ótiw ballı joq. Qabıllaw xızmetkerleri pútkil arzanı oqıydı: aldın akademiyalıq «filtrler», keyin — oqıwshınıń kim ekeni.",
    "There is no national cut-off score. Admission officers read the whole file: first the academic “hard filters”, then who the student is.",
    "Milliy o‘tish bali yo‘q. Qabul xodimlari butun arizani o‘qiydi: avval akademik «filtrlar», keyin — o‘quvchining kimligi.",
    "Национального проходного балла нет. Сотрудники приёмной комиссии читают всё досье: сначала академические «фильтры», затем — кто этот ученик."),
  [], [],
  L("Mánisi: «neshe A alǵanıńız» emes, al mektebińiz bergen múmkinshilikler ishinde ózińizge qıyın talap qoydıńız ba — usı.",
    "The essence: not “how many A's”, but whether the student challenged themselves within the resources their school offered.",
    "Mohiyati: «nechta A olganingiz» emas, balki maktabingiz bergan imkoniyatlar ichida o‘zingizga qiyin talab qo‘ydingizmi — shu.",
    "Суть: не «сколько пятёрок», а бросал ли ученик себе вызов в рамках возможностей своей школы."),
  ((L("Ólshem", "Dimension", "O‘lchov", "Параметр"), L("Ne oqıladı", "What they read", "Nima o‘qiladi", "Что смотрят"), L("Másláhátshi ne isleydi", "Counsellor action", "Maslahatchi nima qiladi", "Действие консультанта")),
   [(L("Bahalar hám qıyınlıq", "Grades & rigor", "Baholar va qiyinlik", "Оценки и сложность"), L("Bar eń qıyın kurslar alındı ma", "Did the student take the hardest courses available", "Mavjud eng qiyin kurslar olinganmi", "Взял ли ученик самые сложные доступные курсы"), L("Attestat + School Profile menen dálillew", "Prove it with transcript + School Profile", "Attestat + School Profile bilan isbotlash", "Доказать через аттестат + School Profile")),
    (L("Testler", "Testing", "Testlar", "Тесты"), L("SAT/ACT: májbúriy, ıqtıyarlı yamasa esapqa alınbaydı", "SAT/ACT: required, optional or test-blind", "SAT/ACT: majburiy, ixtiyoriy yoki hisobga olinmaydi", "SAT/ACT: обязательно, по желанию или не учитывается"), L("Hár universitet siyasatın hár jılı tekseriw", "Check each university's policy every year", "Har bir universitet siyosatini har yili tekshirish", "Ежегодно проверять политику каждого вуза")),
    (L("Esse", "Essays", "Esse", "Эссе"), L("Anıq detallar hám universitetke sáykeslik", "Specific details and fit", "Aniq tafsilotlar va universitetga moslik", "Конкретика и соответствие вузу"), L("Bir pútin tariyxtı qurıwǵa járdem", "Help build one coherent story", "Yaxlit hikoya qurishga yordam", "Помочь выстроить цельную историю")),
    (L("Usınıs xatları", "Recommendations", "Tavsiya xatlari", "Рекомендации"), L("Ulıwma maqtaw emes, anıq dálil", "Concrete evidence, not general praise", "Umumiy maqtov emas, aniq dalil", "Конкретные факты, а не общие похвалы"), L("Dúzilis: Kontekst → Dálil → Keleshek", "Structure: Context → Evidence → Forward look", "Tuzilma: Kontekst → Dalil → Kelajak", "Структура: Контекст → Факты → Перспектива")),
    (L("Iskerlik", "Activities", "Faoliyat", "Внеучебное"), L("Keńlikten góre tereńlik", "Depth over breadth", "Kenglikdan ko‘ra chuqurlik", "Глубина важнее широты"), L("Dizimdi úles tariyxına aylandırıw", "Turn a list into a story of contribution", "Ro‘yxatni hissa hikoyasiga aylantirish", "Превратить список в историю вклада")),
    (L("Kontekst", "Context", "Kontekst", "Контекст"), L("Shańaraq, mektep, jaǵday", "Family, school, situation", "Oila, maktab, vaziyat", "Семья, школа, обстоятельства"), L("School Profile + «Additional Information»", "School Profile + “Additional Information”", "School Profile + «Additional Information»", "School Profile + «Additional Information»"))])),
 "uk": (L("Ullı Britaniya · UCAS, boljawlı bahalar hám shártli usınıslar", "United Kingdom · UCAS, predicted grades and conditional offers", "Buyuk Britaniya · UCAS, bashoratli baholar va shartli takliflar", "Великобритания · UCAS, прогнозные оценки и условные предложения"),
  L("Mektep boljawlı bahalardı (predicted grades) jiberedi → universitetler shártli usınıs beredi → aqırǵı emtixan nátiyjeleri orındı tastıyıqlaydı.",
    "The school sends predicted grades → universities make conditional offers → final exam results confirm the place.",
    "Maktab bashoratli baholarni (predicted grades) yuboradi → universitetlar shartli taklif beradi → yakuniy imtihon natijalari joyni tasdiqlaydi.",
    "Школа отправляет прогнозные оценки → вузы дают условные предложения → итоговые результаты экзаменов подтверждают место."),
  [(L("Boljawlı bahalar", "Predicted grades", "Bashoratli baholar", "Прогнозные оценки"), L("Mektep + UCAS usınısı", "School + UCAS reference", "Maktab + UCAS tavsiyasi", "Школа + рекомендация UCAS")),
   (L("UCAS arqalı arza", "Apply via UCAS", "UCAS orqali ariza", "Заявка через UCAS"), L("5 tańlawǵa shekem", "Up to 5 choices", "5 tagacha tanlov", "До 5 вариантов")),
   (L("Shártli usınıs", "Conditional offer", "Shartli taklif", "Условное предложение"), L("«AAA alsańız — qabıllanasız»", "“Get AAA and you're in”", "«AAA olsangiz — qabul qilinasiz»", "«Получите AAA — и вы приняты»")),
   (L("Firm + Insurance", "Firm + Insurance", "Firm + Insurance", "Firm + Insurance"), L("2 usınıstı saqlap qalıw", "Keep 2 offers", "2 ta taklifni saqlash", "Оставить 2 предложения")),
   (L("Nátiyjeler", "Results", "Natijalar", "Результаты"), L("Orın tastıyıqlanadı yamasa Extra / Clearing", "Place confirmed, or Extra / Clearing", "Joy tasdiqlanadi yoki Extra / Clearing", "Место подтверждено или Extra / Clearing"))],
  [L("Oxford, Cambridge, Medicina, Stomatologiya, Veterinariya — oktyabr ortasında; basqa kóp qánigelikler — yanvarda.", "Oxford, Cambridge, Medicine, Dentistry, Veterinary — mid-October; most other courses — January.", "Oxford, Cambridge, Tibbiyot, Stomatologiya, Veterinariya — oktyabr o‘rtasida; boshqa ko‘p yo‘nalishlar — yanvarda.", "Оксфорд, Кембридж, медицина, стоматология, ветеринария — середина октября; большинство остальных — январь."),
   L("Ayırım qánigelikler óz testlerin qosadı (injenerlik ushın ESAT, matematika/ekonomika ushın TMUA, medicina ushın UCAT) hám sáwbetlesiw ótkeredi.", "Some courses add their own tests (ESAT for engineering, TMUA for maths/economics, UCAT for medicine) and interviews.", "Ayrim yo‘nalishlar o‘z testlarini qo‘shadi (muhandislik uchun ESAT, matematika/iqtisod uchun TMUA, tibbiyot uchun UCAT) va suhbat o‘tkazadi.", "Некоторые программы добавляют свои тесты (ESAT для инженерии, TMUA для математики/экономики, UCAT для медицины) и собеседования."),
   L("Boljawlı bahalardı ádil qoyıw tártibin jolǵa qoyıń (SOP-4 ti qarań).", "Set up an honest predicted-grade process (see SOP-4).", "Bashoratli baholarni adolatli qo‘yish tartibini yo‘lga qo‘ying (SOP-4 ga qarang).", "Наладьте честный процесс прогнозных оценок (см. SOP-4).")],
  L("Boljawlı bahalar tek arzanı birinshi shegaradan ótkeriwge hám qısqa dizimge/sáwbetlesiwge kiriwge járdem beredi. Oxford hám Cambridge ta talapkerlerdi jazba testler hám sáwbetlesiw ajıratadı. Asırıp qoyılǵan boljawlı baha — járdem emes: ol oqıwshını jeńiliwi anıq bolǵan tańlawǵa iyteredi.",
    "Predicted grades only get an application past the first threshold and onto a shortlist or interview list. For Oxford and Cambridge, written tests and interviews really separate candidates. Inflated predicted grades are no favour — they push a student into a competition they are bound to lose.",
    "Bashoratli baholar faqat arizani birinchi chegaradan o‘tkazishga va qisqa ro‘yxatga/suhbatga kirishga yordam beradi. Oxford va Cambridge’da nomzodlarni yozma testlar va suhbat ajratadi. Oshirib qo‘yilgan bashoratli baho — yordam emas: u o‘quvchini yutqazishi aniq bo‘lgan tanlovga itaradi.",
    "Прогнозные оценки лишь проводят заявку через первый порог и в шорт-лист или на собеседование. В Оксфорде и Кембридже кандидатов разделяют письменные тесты и интервью. Завышенный прогноз — не услуга: он толкает ученика в конкурс, который тот почти наверняка проиграет."), None),
 "sg": (L("Singapur · Qatań shegaralar + pánlerdiń sáykesligi + sáwbetlesiw", "Singapore · Hard thresholds + subject alignment + interviews", "Singapur · Qat’iy chegaralar + fanlar mosligi + suhbat", "Сингапур · Жёсткие пороги + соответствие предметов + собеседования"),
  L("NUS, NTU hám basqa universitetler aldın qatań akademiyalıq shártlerdi, keyin qánigelikke tán pán talapların tekseredi, sońınan tańlaw ótkeredi — kóp qánigeliklerde test yamasa sáwbetlesiw menen.",
    "NUS, NTU and other universities first check hard academic gates, then programme-specific subject prerequisites, then run a competitive selection — often with tests or interviews.",
    "NUS, NTU va boshqa universitetlar avval qat’iy akademik shartlarni, keyin yo‘nalishga xos fan talablarini tekshiradi, so‘ng tanlov o‘tkazadi — ko‘p yo‘nalishlarda test yoki suhbat bilan.",
    "NUS, NTU и другие вузы сначала проверяют жёсткие академические пороги, затем предметные требования программы, после чего проводят конкурс — часто с тестами или собеседованием."),
  [(L("Sertifikat qabıllana ma", "Qualification accepted", "Sertifikat qabul qilinadimi", "Квалификация принимается"), L("Universitet diziminde", "On the university's list", "Universitet ro‘yxatida", "В списке вуза")),
   (L("Kúshli aqırǵı nátiyje", "Strong final results", "Kuchli yakuniy natija", "Высокие итоговые результаты"), L("A-Level / IB / milliy emtixan", "A-Level / IB / national exam", "A-Level / IB / milliy imtihon", "A-Level / IB / нац. экзамен")),
   (L("Pán talapları", "Subject prerequisites", "Fan talablari", "Предметные требования"), L("mısalı injenerlikke matematika/fizika", "e.g. Maths/Physics for engineering", "masalan muhandislikka matematika/fizika", "напр. математика/физика для инженерии")),
   (L("Inglis tili", "English", "Ingliz tili", "Английский"), L("Kerek bolsa IELTS / TOEFL", "IELTS / TOEFL if needed", "Kerak bo‘lsa IELTS / TOEFL", "IELTS / TOEFL при необходимости")),
   (L("Test / sáwbetlesiw", "Test / interview", "Test / suhbat", "Тест / собеседование"), L("Kóp qánigeliklerde", "For many programmes", "Ko‘p yo‘nalishlarda", "Во многих программах"))],
  [L("Bunda ádette boljawlı emes, haqıyqıy aqırǵı nátiyjeler menen arza beriledi.", "Students usually apply with actual final results, not predictions.", "Bu yerda odatda bashoratli emas, haqiqiy yakuniy natijalar bilan ariza beriladi.", "Здесь обычно подают с реальными итоговыми результатами, а не прогнозами."),
   L("Pán talapların 10-klassta — pánler bekitilmesten aldın tekseriń.", "Check programme subject prerequisites in Grade 10 — before subjects are locked.", "Fan talablarini 10-sinfda — fanlar belgilanishidan oldin tekshiring.", "Проверяйте предметные требования в 10 классе — до того, как предметы зафиксированы."),
   L("Arza aynası qısqa: mısalı, NUS ta xalıqaralıq sertifikatlar ushın 2026/27 oqıw jılına ayna 2025-jıl 3-dekabrden 2026-jıl 23-fevralge shekem ashıq boldı.", "Application windows are short: e.g. the NUS window for international qualifications for AY2026/27 ran from 3 December 2025 to 23 February 2026.", "Ariza oynasi qisqa: masalan, NUS’da xalqaro sertifikatlar uchun 2026/27 o‘quv yiliga oyna 2025-yil 3-dekabrdan 2026-yil 23-fevralgacha ochiq bo‘ldi.", "Окна подачи короткие: напр., у NUS для международных квалификаций на 2026/27 окно было с 3 декабря 2025 по 23 февраля 2026."),
   L("Til emtixanların erte tapsırıń hám oqıwshılardı sáwbetlesiwge tayarlań.", "Sit English tests early and prepare students for interviews.", "Til imtihonlarini erta topshiring va o‘quvchilarni suhbatga tayyorlang.", "Сдавайте языковые экзамены заранее и готовьте учеников к собеседованиям.")],
  L("Singapur ushın jiyi aytılatuǵın til ballar (shama menen IELTS 6.5 / TOEFL 92) — ádettegi kórsetkish, rásmiy minimum emes; ayırım qánigelikler (mısalı, Huqıqtanıw) ádewir joqarı talap etedi. Hár qánigeliktiń házirgi talapların oqıń.",
    "Language scores often quoted for Singapore (around IELTS 6.5 / TOEFL 92) are typical, not official minimums; some programmes, such as Law, ask for much higher. Always read the current requirements for each programme.",
    "Singapur uchun ko‘p aytiladigan til ballari (taxminan IELTS 6.5 / TOEFL 92) — odatiy ko‘rsatkich, rasmiy minimum emas; ayrim yo‘nalishlar (masalan, Huquqshunoslik) ancha yuqori talab qiladi. Har bir yo‘nalishning joriy talablarini o‘qing.",
    "Часто называемые для Сингапура баллы (около IELTS 6.5 / TOEFL 92) — типичные, а не официальный минимум; некоторые программы, например право, требуют намного больше. Читайте актуальные требования каждой программы."), None),
 "my": (L("Malayziya · 12 jıllıq bilim + tildi keyin tolıqtırıw + Foundation yamasa tuwrıdan-tuwrı", "Malaysia · 12-year credential + language top-up + Foundation or direct entry", "Malayziya · 12 yillik ta’lim + tilni keyin to‘ldirish + Foundation yoki to‘g‘ridan-to‘g‘ri", "Малайзия · 12 лет обучения + язык позже + Foundation или прямое поступление"),
  L("Mısal — Malaya universiteti (UM): úsh dárwaza — akademiyalıq shárt orınlanǵan + til talabı + hújjetler tolıq. Til balısız da arza berip, shártli usınıs alıwǵa hám tildi keyin tolıqtırıwǵa boladı.",
    "Example — University of Malaya (UM): three gates — academic threshold met + language qualified + documents complete. A student can apply without a language score, get a conditional offer and add the score later.",
    "Misol — Malaya universiteti (UM): uchta darvoza — akademik shart bajarilgan + til talabi + hujjatlar to‘liq. Til balisiz ham ariza berib, shartli taklif olish va tilni keyin to‘ldirish mumkin.",
    "Пример — Университет Малайя (UM): трое ворот — академический порог + язык + полный пакет документов. Можно подать без языкового балла, получить условное предложение и досдать язык позже."),
  [(L("1 · Akademiyalıq", "1 · Academic", "1 · Akademik", "1 · Академика"), L("STPM / A-Level / IB / Foundation / diplom", "STPM / A-Level / IB / Foundation / diploma", "STPM / A-Level / IB / Foundation / diplom", "STPM / A-Level / IB / Foundation / диплом")),
   (L("2 · Til", "2 · Language", "2 · Til", "2 · Язык"), L("Keyin tolıqtırıwǵa boladı", "Can be topped up later", "Keyin to‘ldirish mumkin", "Можно досдать позже")),
   (L("3 · Hújjetler", "3 · Documents", "3 · Hujjatlar", "3 · Документы"), L("Tolıq hám tekserilgen", "Complete and verified", "To‘liq va tekshirilgan", "Полные и проверенные"))],
  [L("A-Level: 3 pán — BBB (gumanitar/social) · ABB–AAB (biznes hám tábiyiy pánler, matematika májbúriy) · AAB (Informatika) · AAA (Medicina, ximiya + biologiya).", "A-Level: 3 subjects — BBB (arts/social) · ABB–AAB (business & sciences, Maths required) · AAB (Computing) · AAA (Medicine, Chemistry + Biology).", "A-Level: 3 fan — BBB (gumanitar/ijtimoiy) · ABB–AAB (biznes va tabiiy fanlar, matematika majburiy) · AAB (Informatika) · AAA (Tibbiyot, kimyo + biologiya).", "A-Level: 3 предмета — BBB (гуманитарные/социальные) · ABB–AAB (бизнес и науки, математика обязательна) · AAB (информатика) · AAA (медицина, химия + биология)."),
   L("IB: jámi ≥ 30, tiyisli HL 5+ / SL 6+.", "IB: total ≥ 30, with relevant HL 5+ / SL 6+.", "IB: jami ≥ 30, tegishli HL 5+ / SL 6+.", "IB: всего ≥ 30, профильные HL 5+ / SL 6+."),
   L("Til: IELTS 5.0 (ayırım qánigeliklerde 6.0) / TOEFL iBT 60 / MUET 3–4; keyin yamasa til orayında tolıqtırıwǵa boladı.", "Language: IELTS 5.0 (6.0 for some programmes) / TOEFL iBT 60 / MUET Band 3–4; can be topped up later or at a language centre.", "Til: IELTS 5.0 (ayrim yo‘nalishlarda 6.0) / TOEFL iBT 60 / MUET 3–4; keyin yoki til markazida to‘ldirish mumkin.", "Язык: IELTS 5.0 (6.0 для некоторых программ) / TOEFL iBT 60 / MUET 3–4; можно досдать позже или в языковом центре.")],
  L("Bizdiń oqıwshılar ushın áhmiyetli: UM keminde 12 jıl mektep oqıwın anıq talap etedi. Ózbekstannıń 11 jıllıq sisteması jetpewi múmkin — eń isenimli kópir Foundation baǵdarlaması. A-Level tán alınıwı onıń qay jerde tapsırılǵanına baylanıslı bolıwı múmkin — hár ret universitetten tekseriń.",
    "Important for our students: UM explicitly requires at least 12 years of schooling. Uzbekistan's 11-year system may fall short, so a Foundation programme is the safest bridge. Recognition of A-Levels can depend on where they were taken — check with each university, every time.",
    "O‘quvchilarimiz uchun muhim: UM kamida 12 yil maktab ta’limini aniq talab qiladi. O‘zbekistonning 11 yillik tizimi yetmasligi mumkin — eng ishonchli ko‘prik Foundation dasturi. A-Level tan olinishi uning qayerda topshirilganiga bog‘liq bo‘lishi mumkin — har safar universitetdan tekshiring.",
    "Важно для наших учеников: UM прямо требует не менее 12 лет школьного обучения. 11-летней системы Узбекистана может не хватить — самый надёжный мост это Foundation. Признание A-Level может зависеть от места сдачи — каждый раз уточняйте в вузе."), None),
 "cn": (L("Qıtay · Arzanı kórip shıǵıw + CSCA + HSK + stipendiyalar", "China · Application review + CSCA + HSK + scholarships", "Xitoy · Arizani ko‘rib chiqish + CSCA + HSK + stipendiyalar", "Китай · Рассмотрение заявки + CSCA + HSK + стипендии"),
  L("Shet el bakalavrları Gaokao tapsırmaydı. Universitetler arzalardı kórip shıǵadı (hújjetler, ayırım qánigeliklerde sáwbetlesiw yamasa test) — izbe-iz bes dárwaza bar.",
    "International undergraduates do not take the Gaokao. Universities review applications (documents, plus interviews or tests for some programmes), with five gates in a row.",
    "Xorijlik bakalavrlar Gaokao topshirmaydi. Universitetlar arizalarni ko‘rib chiqadi (hujjatlar, ayrim yo‘nalishlarda suhbat yoki test) — ketma-ket beshta darvoza bor.",
    "Иностранные бакалавры не сдают Гаокао. Вузы рассматривают заявки (документы, для некоторых программ — интервью или тесты): пять ворот подряд."),
  [(L("Puqaralıq hám jas", "Nationality & age", "Fuqarolik va yosh", "Гражданство и возраст"), L("Shet el pasportı, ádette ≤ 25", "Foreign passport, usually ≤ 25", "Xorijiy pasport, odatda ≤ 25", "Иностранный паспорт, обычно ≤ 25")),
   (L("Akademiyalıq", "Academic", "Akademik", "Академика"), L("Attestat, notarial + legallestiriw", "Certificate, notarised + legalised", "Attestat, notarial + legallashtirish", "Аттестат, нотариально + легализация")),
   ("CSCA", L("Jańa standart test", "New standard test", "Yangi standart test", "Новый стандартный тест")),
   (L("Til", "Language", "Til", "Язык"), L("HSK yamasa IELTS/TOEFL", "HSK or IELTS/TOEFL", "HSK yoki IELTS/TOEFL", "HSK или IELTS/TOEFL")),
   (L("Kórip shıǵıw", "Review", "Ko‘rib chiqish", "Рассмотрение"), L("Reje, xatlar, medicina, qarjı", "Plan, letters, medical, funds", "Reja, xatlar, tibbiyot, mablag‘", "План, письма, медсправка, средства"))],
  [L("CSCA — Qıtay stipendiya keńesi ótkeretuǵın test: kásiplik qıtay tili (gumanitar yamasa STEM), matematika, fizika, ximiya; universitet qaysı pánler kerek ekenin anıqlaydı. Jılına 5 ret: yanvar, mart, aprel, iyun, dekabr.", "CSCA is run by the China Scholarship Council: Professional Chinese (humanities or STEM), Maths, Physics, Chemistry; each university chooses which ones a programme needs. Five sittings a year: January, March, April, June, December.", "CSCA — Xitoy stipendiya kengashi o‘tkazadigan test: kasbiy xitoy tili (gumanitar yoki STEM), matematika, fizika, kimyo; universitet qaysi fanlar kerakligini belgilaydi. Yiliga 5 marta: yanvar, mart, aprel, iyun, dekabr.", "CSCA проводит Китайский стипендиальный совет: профессиональный китайский (гуманитарный или STEM), математика, физика, химия; вуз сам определяет нужные предметы. 5 сессий в год: январь, март, апрель, июнь, декабрь."),
   L("Til: qıtay tilindegi qánigelikler — kóbinese HSK 4 (shama menen 180+); inglis tilindegiler — TOEFL 80 / IELTS 6.0.", "Language: Chinese-taught programmes — often HSK 4 (about 180+); English-taught — TOEFL 80 / IELTS 6.0.", "Til: xitoy tilidagi yo‘nalishlar — ko‘pincha HSK 4 (taxminan 180+); ingliz tilidagilar — TOEFL 80 / IELTS 6.0.", "Язык: программы на китайском — чаще HSK 4 (около 180+); на английском — TOEFL 80 / IELTS 6.0."),
   L("Hújjetler: oqıw rejesi (~400 sóz), 2 usınıs xat, medicinalıq kóriw, sudlanbaǵanlıq haqqında anıqlama, qarjı dálili.", "Documents: study plan (~400 words), 2 recommendation letters, medical check, police clearance, proof of funds.", "Hujjatlar: o‘qish rejasi (~400 so‘z), 2 tavsiya xat, tibbiy ko‘rik, sudlanmaganlik haqida ma’lumotnoma, mablag‘ dalili.", "Документы: учебный план (~400 слов), 2 рекомендательных письма, медосмотр, справка о несудимости, подтверждение средств."),
   L("Arzalar ádette yanvardan may/iyunge shekem (sentyabr ushın); stipendiyalar erterek jabıladı. Qıtay yamasa inglis tilindegi jolın bir jıl aldın tańlań, notarial isti erte baslań.", "Applications usually January to May/June for September; scholarships close earlier. Decide Chinese- or English-taught a year ahead and start notarisation early.", "Arizalar odatda yanvardan may/iyungacha (sentyabr uchun); stipendiyalar ertaroq yopiladi. Xitoy yoki ingliz tilidagi yo‘lni bir yil oldin tanlang, notarial ishni erta boshlang.", "Приём обычно с января по май/июнь (на сентябрь); стипендии закрываются раньше. Выберите обучение на китайском или английском за год и начните нотариальное оформление заранее.")],
  L("CSCA 2026/27 oqıw jılınan baslap Qıtay húkimeti stipendiyası baǵdarlamasındaǵı universitetlerge bakalavrlıqqa arza beretuǵınlar ushın májbúriy; 2028-jılǵa shekem barlıq shet el bakalavr talapkerlerine májbúriy bolatuǵını xabarlanǵan. Hár jılı universitet broshyurasın tekseriń.",
    "From the 2026/27 academic year CSCA is required for undergraduate applicants to universities in the Chinese Government Scholarship programme, and it is reported to become required for all international undergraduate applicants by 2028. Check each university's brochure every year.",
    "CSCA 2026/27 o‘quv yilidan boshlab Xitoy hukumati stipendiyasi dasturidagi universitetlarga bakalavriatga ariza beruvchilar uchun majburiy; 2028-yilgacha barcha xorijiy bakalavr nomzodlari uchun majburiy bo‘lishi xabar qilingan. Har yili universitet broshyurasini tekshiring.",
    "С 2026/27 учебного года CSCA обязателен для поступающих на бакалавриат в вузы программы стипендий правительства Китая; сообщается, что к 2028 году он станет обязательным для всех иностранных абитуриентов бакалавриата. Проверяйте брошюру вуза каждый год."), None),
}

MATRIX = [  # dimension, us, uk, sg, my, cn
 (L("Qalay tańlaydı", "How they select", "Qanday tanlaydi", "Как отбирают"), L("Kompleks bahalaw", "Holistic review", "Kompleks baholash", "Комплексно"), L("UCAS + shártli usınıs", "UCAS + conditional offer", "UCAS + shartli taklif", "UCAS + условное предложение"),
  L("Shegaralar + tańlaw + sáwbetlesiw", "Hard gates + competition + interview", "Chegaralar + tanlov + suhbat", "Пороги + конкурс + интервью"), L("Akademiya + til + hújjetler", "Academic + language + documents", "Akademik + til + hujjatlar", "Академика + язык + документы"), L("Kórip shıǵıw + CSCA + HSK", "Review + CSCA + HSK", "Ko‘rib chiqish + CSCA + HSK", "Рассмотрение + CSCA + HSK")),
 (L("Akademiyalıq dálil", "Academic evidence", "Akademik dalil", "Академические данные"), L("GPA + qıyınlıq + testler", "GPA + rigor + tests (where used)", "GPA + qiyinlik + testlar", "GPA + сложность + тесты"), L("Boljawlı → aqırǵı bahalar", "Predicted → final grades", "Bashoratli → yakuniy baholar", "Прогноз → итоговые оценки"),
  L("A-Level / IB aqırǵı nátiyje + pán sáykesligi", "A-Level / IB final results + subject alignment", "A-Level / IB yakuniy natija + fan mosligi", "Итоги A-Level / IB + соответствие предметов"), L("A-Level / IB / STPM / Foundation", "A-Level / IB / STPM / Foundation", "A-Level / IB / STPM / Foundation", "A-Level / IB / STPM / Foundation"), L("Legallestirilgen attestat + CSCA", "Legalised certificate + CSCA", "Legallashtirilgan attestat + CSCA", "Легализованный аттестат + CSCA")),
 (L("Til", "Language", "Til", "Язык"), L("TOEFL / IELTS / Duolingo", "TOEFL / IELTS / Duolingo", "TOEFL / IELTS / Duolingo", "TOEFL / IELTS / Duolingo"), L("IELTS / TOEFL", "IELTS / TOEFL", "IELTS / TOEFL", "IELTS / TOEFL"),
  L("IELTS / TOEFL (qánigelikke qaray)", "IELTS / TOEFL (by programme)", "IELTS / TOEFL (yo‘nalishga qarab)", "IELTS / TOEFL (по программе)"), L("IELTS 5.0–6.0 (keyin de boladı)", "IELTS 5.0–6.0 (top-up allowed)", "IELTS 5.0–6.0 (keyin ham bo‘ladi)", "IELTS 5.0–6.0 (можно позже)"), L("HSK 4 / IELTS 6.0", "HSK 4 / IELTS 6.0", "HSK 4 / IELTS 6.0", "HSK 4 / IELTS 6.0")),
 (L("Másláhátshiniń tiykarǵı isi", "Key counsellor action", "Maslahatchining asosiy ishi", "Главное для консультанта"), L("Qıyınlıq + kontekstti kórsetiw", "Show rigor + context", "Qiyinlik + kontekstni ko‘rsatish", "Показать сложность + контекст"), L("Boljawlı bahalardı ádil qoyıw", "Keep predicted grades honest", "Bashoratli baholarni adolatli qo‘yish", "Честные прогнозные оценки"),
  L("Pán sáykesligi + erte emtixanlar", "Subject alignment + early tests", "Fan mosligi + erta imtihonlar", "Соответствие предметов + ранние экзамены"), L("12 jıl kópiri (Foundation)", "12-year bridge (Foundation)", "12 yil ko‘prigi (Foundation)", "Мост к 12 годам (Foundation)"), L("Notarial + CSCA + stipendiya waqtı", "Notarisation + CSCA + scholarship timing", "Notarial + CSCA + stipendiya vaqti", "Нотариат + CSCA + сроки стипендий")),
]
TAKE = [
 (L("Bir attestat — bes oqılıw", "One transcript, five readings", "Bitta attestat — besh xil o‘qilish", "Один аттестат — пять прочтений"), L("Singapur pán sáykesligin, Malayziya 12 jıl hám Foundationdı, Qıtay notarial hám CSCA nı tekseredi.", "Singapore checks subject alignment; Malaysia the 12-year credential and Foundation; China notarisation and CSCA.", "Singapur fan mosligini, Malayziya 12 yil va Foundation’ni, Xitoy notarial va CSCA’ni tekshiradi.", "Сингапур проверяет соответствие предметов, Малайзия — 12 лет и Foundation, Китай — нотариат и CSCA.")),
 (L("Til emtixanları waqıt talap etedi", "Language tests need lead time", "Til imtihonlari vaqt talab qiladi", "Языковым экзаменам нужно время"), L("Barlıq bes elde til testi kerek — saatları hár qıylı, biraq hámmesi kalendarda bolıwı kerek.", "Every track needs a language test — different clocks, but all belong on the office calendar.", "Beshala davlatda til testi kerak — soatlari har xil, lekin hammasi kalendarda bo‘lishi kerak.", "Во всех пяти странах нужен языковой тест — сроки разные, но все должны быть в календаре отдела.")),
 (L("Qaǵıydalar tez ózgeredi", "Policies change fast", "Qoidalar tez o‘zgaradi", "Правила быстро меняются"), L("NUS/NTU, UM hám CSCA qaǵıydaları jiyi ózgeredi. Bir adam («siyasat boyınsha juwapker») olardı hár ay baqlap barıwı kerek.", "NUS/NTU, UM and CSCA rules change often. One person (the “Policy Officer”) should track them monthly.", "NUS/NTU, UM va CSCA qoidalari tez-tez o‘zgaradi. Bir kishi («siyosat bo‘yicha mas’ul») ularni har oy kuzatib borishi kerak.", "Правила NUS/NTU, UM и CSCA часто меняются. Один человек («ответственный за политику») должен отслеживать их ежемесячно.")),
]
UZ = [  # key, title, text
 ("uk", L("Ullı Britaniya", "United Kingdom", "Buyuk Britaniya", "Великобритания"),
  L("Kóp universitetler Ózbekstan attestatın tuwrıdan-tuwrı qabıllawǵa jetkilikli dep esaplamaydı: Edinburgh, Cardiff, Exeter, Liverpool aldın bir jıllıq tán alınǵan International Foundation baǵdarlamasın soraydı, LSE attestattı qabıl etpeydi. Basqa jollar: A-Level yamasa IB, tán alınǵan universitette bir jıl oqıw yamasa ayırım fakultetlerde SAT/AP ballları (mısalı, Queen Mary).",
    "Most UK universities do not accept the Uzbek certificate alone for direct entry: Edinburgh, Cardiff, Exeter and Liverpool ask for a recognised one-year International Foundation programme first, and LSE does not accept the certificate. Other routes: A-Levels or IB, one year at a recognised university, or — at some departments — SAT/AP scores (e.g. Queen Mary).",
    "Ko‘p universitetlar O‘zbekiston attestatini to‘g‘ridan-to‘g‘ri qabul uchun yetarli deb hisoblamaydi: Edinburgh, Cardiff, Exeter, Liverpool avval bir yillik tan olingan International Foundation dasturini so‘raydi, LSE attestatni qabul qilmaydi. Boshqa yo‘llar: A-Level yoki IB, tan olingan universitetda bir yil o‘qish yoki ayrim fakultetlarda SAT/AP ballari (masalan, Queen Mary).",
    "Большинство британских вузов не принимает узбекский аттестат для прямого поступления: Эдинбург, Кардифф, Эксетер и Ливерпуль сначала требуют признанную годовую программу International Foundation, а LSE аттестат не принимает. Другие пути: A-Level или IB, год учёбы в признанном вузе или — на некоторых факультетах — баллы SAT/AP (например, Queen Mary).")),
 ("us", L("AQSh / Kanada", "US / Canada", "AQSh / Kanada", "США / Канада"),
  L("AQSh universitetleri ádette milliy mektepti pitkergenlerdi qabıllaydı, sebebi bahalaw kompleks. Arzanı SAT (paydalı bolsa), AP, 11 klasslı sistemamızdı hám bahalaw shkalamızdı túsindiretuǵın anıq School Profile hám inglis tili ballı menen kúsheytiń.",
    "US universities generally accept students who finish their national secondary school, because review is holistic. Strengthen the file with SAT (where useful), AP, a clear School Profile explaining our 11-grade system and grading scale, and English scores.",
    "AQSh universitetlari odatda milliy maktabni bitirganlarni qabul qiladi, chunki baholash kompleks. Arizani SAT (foydali bo‘lsa), AP, 11 sinflik tizimimiz va baholash shkalamizni tushuntiruvchi aniq School Profile hamda ingliz tili bali bilan kuchaytiring.",
    "Вузы США обычно принимают выпускников национальной школы, потому что оценка комплексная. Усильте заявку SAT (если полезно), AP, понятным School Profile с объяснением нашей 11-летней системы и шкалы оценок, а также языковым баллом.")),
 ("my", L("Malayziya", "Malaysia", "Malayziya", "Малайзия"),
  L("UM niń 12 jıl qaǵıydası sebepli bizdiń pitkeriwshilerdiń kópshiligi Foundation jılı arqalı kiredi. Bunı 10-klassta rejelestiriń — shańaraq tolıq múddet hám bahanı aldınnan bilsin.",
    "UM's 12-year rule means most of our graduates will enter through a Foundation year. Plan this in Grade 10 so families know the full duration and cost.",
    "UM’ning 12 yil qoidasi sababli bitiruvchilarimizning ko‘pchiligi Foundation yili orqali kiradi. Buni 10-sinfda rejalashtiring — oila to‘liq muddat va narxni oldindan bilsin.",
    "Из-за правила 12 лет в UM большинство наших выпускников поступит через год Foundation. Планируйте это в 10 классе, чтобы семья заранее знала полный срок и стоимость.")),
 ("cnsg", L("Qıtay hám Singapur", "China & Singapore", "Xitoy va Singapur", "Китай и Сингапур"),
  L("Qıtay orta mektep attestatın qabıllaydı, biraq ol notarial tastıyıqlanıp, legallestiriliwi kerek, kóp qánigeliklerde CSCA endi májbúriy. Singapur ushın attestattıń universitet diziminde bar-joqlıǵın tekseriń; bolmasa, A-Level, IB, SAT yamasa AP nátiyjeleri kerek bolıwı múmkin.",
    "China accepts a senior-secondary certificate, but it must be notarised and legalised, and CSCA is now required for many programmes. For Singapore, check whether the national certificate is on the university's accepted list; if not, A-Level, IB, SAT or AP results may be needed.",
    "Xitoy o‘rta maktab attestatini qabul qiladi, lekin u notarial tasdiqlanib, legallashtirilishi kerak, ko‘p yo‘nalishlarda CSCA endi majburiy. Singapur uchun attestatning universitet ro‘yxatida bor-yo‘qligini tekshiring; bo‘lmasa, A-Level, IB, SAT yoki AP natijalari kerak bo‘lishi mumkin.",
    "Китай принимает аттестат о среднем образовании, но он должен быть нотариально заверен и легализован, а CSCA теперь обязателен для многих программ. Для Сингапура проверьте, есть ли аттестат в списке вуза; если нет, могут понадобиться A-Level, IB, SAT или AP.")),
]
UZ_NOTE = L("Bizdiń 11 klasslı sistemaǵa beyimlew: tómendegi kalendar 9–12-klasslar ushın. Bizde «12-klass» wazıypaları (aqırǵı emtixanlar, usınıstı tastıyıqlaw) 11-klasstıń aqırında yamasa Foundation/gap jılında boladı. Hár qádemdi xalıqaralıq mekteplerge qaraǵanda bir jıl erte baslań.",
            "Our 11-grade adaptation: the calendar below runs from Grade 9 to Grade 12. In our school the “Grade 12” tasks (final exams, confirming offers) happen at the end of Grade 11 or during a Foundation/gap year. Start every step one year earlier than an international school would.",
            "11 sinflik tizimimizga moslash: quyidagi kalendar 9–12-sinflar uchun. Bizda «12-sinf» vazifalari (yakuniy imtihonlar, taklifni tasdiqlash) 11-sinf oxirida yoki Foundation/gap yilida bo‘ladi. Har bir qadamni xalqaro maktablarga qaraganda bir yil erta boshlang.",
            "Адаптация к нашим 11 классам: календарь ниже рассчитан на 9–12 классы. У нас задачи «12 класса» (итоговые экзамены, подтверждение предложений) приходятся на конец 11 класса или на год Foundation/gap. Начинайте каждый шаг на год раньше, чем в международной школе.")

DATES = [  # when, system, text
 (L("15-okt 2026", "15 Oct 2026", "15-okt 2026", "15 окт 2026"), "uk", L("UCAS: Oxford, Cambridge, medicina, stomatologiya, veterinariya múddeti (2027-jılǵa) — ótti", "UCAS deadline for Oxford, Cambridge, Medicine, Dentistry, Veterinary (2027 entry) — passed", "UCAS: Oxford, Cambridge, tibbiyot, stomatologiya, veterinariya muddati (2027-yil uchun) — o‘tdi", "UCAS: срок для Оксфорда, Кембриджа, медицины, стоматологии, ветеринарии (набор 2027) — прошёл")),
 (L("Dekabr 2026", "Dec 2026", "Dekabr 2026", "Дек 2026"), "cn", L("CSCA sessiyası (keyin yanvar, mart, aprel, iyun)", "CSCA sitting (then January, March, April, June)", "CSCA sessiyasi (keyin yanvar, mart, aprel, iyun)", "Сессия CSCA (далее январь, март, апрель, июнь)")),
 (L("Dekabr–fevral", "Dec–Feb", "Dekabr–fevral", "Дек–фев"), "sg", L("NUS xalıqaralıq sertifikatlar aynası ádette dekabr basında ashıladı (ótken jılı: 3-dek – 23-fev). 2027/28 sánelerin tekseriń.", "NUS window for international qualifications usually opens in early December (last cycle: 3 Dec – 23 Feb). Check the AY2027/28 dates.", "NUS xalqaro sertifikatlar oynasi odatda dekabr boshida ochiladi (o‘tgan yili: 3-dek – 23-fev). 2027/28 sanalarini tekshiring.", "Окно NUS для международных квалификаций обычно открывается в начале декабря (в прошлом цикле: 3 дек – 23 фев). Проверьте даты 2027/28.")),
 (L("Yanvar 2027", "Jan 2027", "Yanvar 2027", "Янв 2027"), "uk", L("2027-jılǵa ESAT / TMUA niń ekinshi sessiyası", "Second ESAT / TMUA sitting for 2027 entry", "2027-yil uchun ESAT / TMUA’ning ikkinchi sessiyasi", "Вторая сессия ESAT / TMUA для набора 2027")),
 (L("13-yan 2027", "13 Jan 2027", "13-yan 2027", "13 янв 2027"), "uk", L("UCAS «teń qaraw» múddeti kóp qánigelikler ushın, Ullı Britaniya waqtı menen 18:00", "UCAS “equal consideration” deadline for most courses, 18:00 UK time", "UCAS «teng ko‘rib chiqish» muddati ko‘p yo‘nalishlar uchun, Buyuk Britaniya vaqti bilan 18:00", "UCAS: срок «равного рассмотрения» для большинства программ, 18:00 по времени Великобритании")),
 (L("Yanvar–may 2027", "Jan–May 2027", "Yanvar–may 2027", "Янв–май 2027"), "cn", L("Qıtay universitetleriniń kópshiligi sentyabr ushın arza qabıllaydı (stipendiyalar erterek jabıladı)", "Most Chinese universities accept applications for September (scholarships close earlier)", "Xitoy universitetlarining ko‘pchiligi sentyabr uchun ariza qabul qiladi (stipendiyalar ertaroq yopiladi)", "Большинство китайских вузов принимает заявки на сентябрь (стипендии закрываются раньше)")),
 (L("30-iyun 2027", "30 Jun 2027", "30-iyun 2027", "30 июн 2027"), "uk", L("Keshikken UCAS arzaları ushın sońǵı kún; keyin arzalar Clearing ke ótedi", "Last date for late UCAS applications; after this, applications go to Clearing", "Kechikkan UCAS arizalari uchun so‘nggi kun; keyin arizalar Clearing’ga o‘tadi", "Последний день для поздних заявок UCAS; далее заявки идут в Clearing")),
 (L("Iyul–okt 2027", "Jul–Oct 2027", "Iyul–okt 2027", "Июл–окт 2027"), "uk", L("Clearing (iyul basında ashıladı); 2027-jılǵa sońǵı arza kúni — 23-sentyabr 2027", "Clearing (opens early July); final 2027 application date 23 Sep 2027", "Clearing (iyul boshida ochiladi); 2027-yil uchun so‘nggi ariza kuni — 2027-yil 23-sentyabr", "Clearing (открывается в начале июля); последний срок подачи на 2027 — 23 сентября 2027")),
]

TIPS = [
 (L("10-klass jol tańlaydı, 11-klass tariyx aytadı", "Grade 10 sets the path; Grade 11 tells the story", "10-sinf yo‘lni tanlaydi, 11-sinf hikoya aytadi", "10 класс выбирает путь, 11 класс рассказывает историю"),
  L("Pánler hám test rejeleri 10-klassta bekitiledi. 11-klassta file jazıladı: esse, profil, usınıs xatları.", "Subject choices and test plans are fixed in Grade 10. In Grade 11 the file is written: essays, profile, recommendations.", "Fanlar va test rejalari 10-sinfda belgilanadi. 11-sinfda fayl yoziladi: esse, profil, tavsiya xatlari.", "Предметы и план тестов фиксируются в 10 классе. В 11 классе пишется досье: эссе, профиль, рекомендации.")),
 (L("Hújjetler — «ekinshi usınıs xat»", "Documents are the “second recommendation”", "Hujjatlar — «ikkinchi tavsiya xat»", "Документы — «вторая рекомендация»"),
  L("School Profile hám attestat — universitet mektebimiz haqqında biletuǵın jalǵız kontekst. Olardı anıq hám kásiplik etip tayarlań.", "The School Profile and transcript are the only context a university has about our school. Make them clear and professional.", "School Profile va attestat — universitet maktabimiz haqida biladigan yagona kontekst. Ularni aniq va professional tayyorlang.", "School Profile и аттестат — единственный контекст, который вуз знает о нашей школе. Делайте их чёткими и профессиональными.")),
 (L("Boljawlı baha — kásiplik pikir", "Predicted grades are professional judgement", "Bashoratli baho — professional fikr", "Прогнозная оценка — профессиональное суждение"),
  L("Ata-ana yamasa oqıwshı basım ótkerse de, hesh qashan asırıp qoymań.", "Never inflate them, even under pressure from parents or students.", "Ota-ona yoki o‘quvchi bosim o‘tkazsa ham, hech qachon oshirib qo‘ymang.", "Никогда не завышайте, даже под давлением родителей или учеников.")),
 (L("Kontekst — aqlaw emes, artıqmashılıq", "Context is an asset, not an excuse", "Kontekst — oqlov emas, ustunlik", "Контекст — преимущество, а не оправдание"),
  L("Haqıyqıy jaǵdaylardı «Additional Information» bóliminde hám usınıs xatlarında túsindiriń.", "Explain real circumstances in the Additional Information section and in recommendation letters.", "Haqiqiy vaziyatlarni «Additional Information» bo‘limida va tavsiya xatlarida tushuntiring.", "Объясняйте реальные обстоятельства в разделе Additional Information и в рекомендациях.")),
]

GOALS = [("🗣", L("Birdey xabar", "Consistent messaging", "Bir xil xabar", "Единые сообщения")), ("⏰", L("Múddet ótkerilmeydi", "No missed deadlines", "Muddat o‘tkazilmaydi", "Без пропущенных сроков")),
         ("🔁", L("Xızmetker almassa da jumıs toqtamaydı", "Survives staff changes", "Xodim almashsa ham ish to‘xtamaydi", "Работа не зависит от смены сотрудников")), ("⚖️", L("Hár oqıwshıǵa teń itibar", "Equal coverage for every student", "Har bir o‘quvchiga teng e’tibor", "Равное внимание каждому ученику"))]

RACI = [
 (L("Másláhát bólimi baslıǵı", "Head of Counselling", "Maslahat bo‘limi boshlig‘i", "Руководитель отдела"), L("Mektep siyasatı, boljawlı bahalar sapası, universitetler menen baylanıs, krizis", "School policy, predicted-grade quality check, university relations, crises", "Maktab siyosati, bashoratli baholar sifati, universitetlar bilan aloqa, inqiroz", "Политика школы, контроль прогнозов, связи с вузами, кризисы"), L("School Profile, boljawlı baha tártibi, jıllıq kalendar", "School Profile, predicted-grade process, annual calendar", "School Profile, bashoratli baho tartibi, yillik kalendar", "School Profile, процесс прогнозов, годовой календарь")),
 (L("Klass másláhátshisi", "Grade Counsellor", "Sinf maslahatchisi", "Консультант параллели"), L("Universitet tańlaw, ata-analar menen baylanıs, usınıs xatları, arza jiberiw", "Matching, parent communication, recommendations, submitting applications", "Universitet tanlash, ota-onalar bilan aloqa, tavsiya xatlari, ariza yuborish", "Подбор вузов, связь с родителями, рекомендации, подача заявок"), L("Bir betlik profil, xatlar, arza paketi", "One-page profile, letters, application package", "Bir sahifalik profil, xatlar, ariza paketi", "Профиль на страницу, письма, пакет заявки")),
 (L("IB / A-Level / AP koordinatorı", "IB / A-Level / AP Coordinator", "IB / A-Level / AP koordinatori", "Координатор IB / A-Level / AP"), L("Talaplarǵa sáykeslik, emtixanǵa jazılıw, nátiyjeler", "Compliance, exam registration, results", "Talablarga moslik, imtihonga yozilish, natijalar", "Соответствие правилам, регистрация на экзамены, результаты"), L("Emtixan kalendarı, attestatlar", "Exam calendar, transcripts", "Imtihon kalendari, attestatlar", "Календарь экзаменов, выписки")),
 (L("Maǵlıwmat / kanselyariya", "Data / Registry Office", "Ma’lumot / kanselyariya", "Канцелярия / данные"), L("Attestatlar, anıqlamalar, notarial hújjetler", "Transcripts, certificates, notarisation documents", "Attestatlar, ma’lumotnomalar, notarial hujjatlar", "Выписки, справки, нотариальные документы"), L("Attestat, oqıw anıqlaması, pitkeriwshiler maǵlıwmatı", "Transcripts, enrolment letters, destination data", "Attestat, o‘qish ma’lumotnomasi, bitiruvchilar ma’lumoti", "Выписки, справки об обучении, данные о выпускниках")),
 (L("Psixolog / qollap-quwatlaw", "Wellbeing / Student Support", "Psixolog / qo‘llab-quvvatlash", "Психолог / поддержка"), L("Psixologiyalıq salamatlıq, krizis, ayrıqsha mútajlikler", "Mental health, crisis referral, special needs", "Ruhiy salomatlik, inqiroz, alohida ehtiyojlar", "Психологическое здоровье, кризисы, особые потребности"), L("Qollap-quwatlaw jazbaları, jóneltiw tártibi", "Support records, referral process", "Qo‘llab-quvvatlash yozuvlari, yo‘naltirish tartibi", "Записи поддержки, порядок направления")),
]
FIELDS = [L("Maqset elleri hám qánigelikleri", "Target countries and majors", "Maqsad davlatlari va mutaxassisliklari", "Целевые страны и специальности"),
          L("Pánler hám hár shárektegi bahalar", "Subjects and grades by term", "Fanlar va har chorakdagi baholar", "Предметы и оценки по четвертям"),
          L("Hár el ushın til testi rejesi (IELTS / TOEFL / HSK) sáneleri menen", "Language-test plan per country (IELTS / TOEFL / HSK) with dates", "Har bir davlat uchun til testi rejasi (IELTS / TOEFL / HSK) sanalari bilan", "План языковых тестов по странам (IELTS / TOEFL / HSK) с датами"),
          L("CSCA pánleri (Qıtay) · Foundation niyeti (Malayziya/Ullı Britaniya) · pán sáykesligi (Singapur)", "CSCA subjects (China) · Foundation intention (Malaysia/UK) · subject alignment (Singapore)", "CSCA fanlari (Xitoy) · Foundation niyati (Malayziya/Buyuk Britaniya) · fan mosligi (Singapur)", "Предметы CSCA (Китай) · намерение Foundation (Малайзия/Великобритания) · соответствие предметов (Сингапур)"),
          L("Iskerlik, sıylıqlar, olimpiadalar", "Activities, awards, olympiads", "Faoliyat, mukofotlar, olimpiadalar", "Внеучебная деятельность, награды, олимпиады"),
          L("Ata-analar menen ushırasıwlar (sánesi menen)", "Meetings with parents (dated notes)", "Ota-onalar bilan uchrashuvlar (sanasi bilan)", "Встречи с родителями (с датами)")]
PG_FLOW = [L("Muǵallim usınadı", "Teacher proposes", "O‘qituvchi taklif qiladi", "Учитель предлагает"), L("Kafedra teńlestiredi", "Department aligns", "Kafedra moslashtiradi", "Кафедра сверяет"),
           L("Másláhátshi jıynaydı", "Counsellor collects", "Maslahatchi yig‘adi", "Консультант собирает"), L("Baslıq tekseredi", "Head checks", "Boshliq tekshiradi", "Руководитель проверяет")]
PCARDS = [
 (L("Sistema hám pán tańlaw", "System matching & subject choice", "Tizim va fan tanlash", "Подбор системы и предметов"), L("Maqset qánigelikten keri qaray isleń. Oqıwshı, ata-ana hám másláhátshi «pánler bekitildi» dep qol qoyadı. Singapur pán tekseriwin, Malayziya 12 jıl/Foundation sheshimin, Qıtay oqıw tili sheshimin qosıń.", "Work backwards from the target major. Student, parent and counsellor sign “subjects locked”. Add the Singapore subject check, the Malaysia 12-year/Foundation decision and the China teaching-language decision.", "Maqsad mutaxassislikdan orqaga qarab ishlang. O‘quvchi, ota-ona va maslahatchi «fanlar belgilandi» deb imzo qo‘yadi. Singapur fan tekshiruvini, Malayziya 12 yil/Foundation qarorini, Xitoy o‘qish tili qarorini qo‘shing.", "Идите от целевой специальности назад. Ученик, родитель и консультант подписывают «предметы зафиксированы». Добавьте проверку предметов для Сингапура, решение по 12 годам/Foundation для Малайзии и выбор языка обучения для Китая.")),
 (L("Boljawlı bahalar", "Predicted grades", "Bashoratli baholar", "Прогнозные оценки"), None),
 (L("Profil, attestat, usınıs xatları", "Profile, transcript, recommendations", "Profil, attestat, tavsiya xatlari", "Профиль, выписка, рекомендации"), L("Inglis tilindegi bir betlik School Profile hár jılı jańalanadı; attestat hár sistema ushın túsindirmeler menen; usınıs xatları «Kontekst → Dálil → Keleshek» dúzilisinde.", "A one-page English School Profile updated every year; the transcript annotated for each system; recommendations written as Context → Evidence → Forward look.", "Ingliz tilidagi bir sahifalik School Profile har yili yangilanadi; attestat har bir tizim uchun izohlar bilan; tavsiya xatlari «Kontekst → Dalil → Kelajak» tuzilmasida.", "Профиль школы на английском на одну страницу обновляется ежегодно; выписка с пояснениями для каждой системы; рекомендации по схеме «Контекст → Факты → Перспектива».")),
 (L("Arza jiberiw hám usınıslar", "Submission & offers", "Ariza yuborish va takliflar", "Подача и предложения"), L("Hár universitet hám portal (UCAS, Common App, NUS/NTU, UM, Qıtay portalları) ushın múddet, hújjet hám pánlerdi tekseriń. Usınıslar dápterin júrgiziń.", "Check deadlines, documents and required subjects for each university and portal (UCAS, Common App, NUS/NTU, UM, Chinese portals). Keep an offer ledger.", "Har bir universitet va portal (UCAS, Common App, NUS/NTU, UM, Xitoy portallari) uchun muddat, hujjat va fanlarni tekshiring. Takliflar daftarini yuriting.", "Проверяйте сроки, документы и предметы для каждого вуза и портала (UCAS, Common App, NUS/NTU, UM, китайские порталы). Ведите журнал предложений.")),
 (L("Ata-analar menen baylanıs", "Parent communication", "Ota-onalar bilan aloqa", "Общение с родителями"), L("Tayın túsindirmeler toplamı. Hár shárekte keminde bir rásmiy ushırasıw hám áhmiyetli waqıtlarda xabar. Hámmesin jazıp barıń.", "A library of prepared explanations. At least one formal meeting per term, plus updates at key moments. Keep written records.", "Tayyor tushuntirishlar to‘plami. Har chorakda kamida bitta rasmiy uchrashuv va muhim paytlarda xabar. Hammasini yozib boring.", "Библиотека готовых объяснений. Минимум одна официальная встреча в четверть плюс сообщения в ключевые моменты. Всё фиксируйте письменно.")),
]
PG_NOTE = L("Basım bolsa da hesh qashan asırıp qoymań.", "Never inflate under pressure.", "Bosim bo‘lsa ham hech qachon oshirib qo‘ymang.", "Никогда не завышайте под давлением.")

CAL = [  # label, grade, text, tracks
 ("G9", L("9-klass · báhár", "Grade 9 · Spring", "9-sinf · bahor", "9 класс · весна"), L("Bes jol boyınsha dáslepki baǵdar · pán tańlawınıń birinshi variantı · shańaraq kútiwleri haqqında ushırasıw.", "First direction across the five tracks · first draft of subject choices · meeting about family expectations.", "Besh yo‘l bo‘yicha dastlabki yo‘nalish · fan tanlovining birinchi varianti · oila kutganlari haqida uchrashuv.", "Первое направление по пяти странам · черновик выбора предметов · встреча об ожиданиях семьи."), ()),
 ("G10", L("10-klass · gúz", "Grade 10 · Autumn", "10-sinf · kuz", "10 класс · осень"), L("IB HL/SL tańlaw yamasa 3 A-Level pánin bekitiw · birinshi AP · til testi jolın hám pán sáykesligin bekitiw.", "Choose IB HL/SL or lock 3 A-Level subjects · first AP · lock the language-test route and subject alignment.", "IB HL/SL tanlash yoki 3 ta A-Level fanini belgilash · birinchi AP · til testi yo‘li va fan mosligini belgilash.", "Выбор IB HL/SL или фиксация 3 предметов A-Level · первый AP · фиксация языкового теста и соответствия предметов."), ("sg", "my", "cn")),
 ("G10", L("10-klass · báhár", "Grade 10 · Spring", "10-sinf · bahor", "10 класс · весна"), L("IB Extended Essay teması · AS emtixanları · AP ǵa jazılıw · diplom qáwip tekseriwi · HSK / IELTS tayarlıǵın baslaw.", "IB Extended Essay topic · AS entry · AP registration · diploma risk review · start HSK / IELTS preparation.", "IB Extended Essay mavzusi · AS imtihonlari · AP’ga yozilish · diplom xavf tekshiruvi · HSK / IELTS tayyorgarligini boshlash.", "Тема IB Extended Essay · AS · регистрация на AP · проверка рисков диплома · начать подготовку к HSK / IELTS."), ("uk", "us", "cn")),
 ("G11", L("11-klass · gúz", "Grade 11 · Autumn", "11-sinf · kuz", "11 класс · осень"), L("UCAS boljawlı bahaları · Common App · School Profile tayın · NUS aynası dekabrde ashıladı · Malayziyaǵa 4–6 ay aldın arza.", "UCAS predicted grades · Common App · School Profile finalised · NUS window opens in December · Malaysia applications 4–6 months ahead.", "UCAS bashoratli baholari · Common App · School Profile tayyor · NUS oynasi dekabrda ochiladi · Malayziyaga 4–6 oy oldin ariza.", "Прогнозы UCAS · Common App · School Profile готов · окно NUS открывается в декабре · заявки в Малайзию за 4–6 месяцев."), ("uk", "us", "sg", "my")),
 ("G11", L("11-klass · báhár", "Grade 11 · Spring", "11-sinf · bahor", "11 класс · весна"), L("IB ishki bahalawları · AS emtixanları · AP may sessiyası · usınıs xatlarınıń jobası · Qıtay ushın notarial hám CSCA ǵa jazılıw.", "IB internal assessments · AS exams · AP May sitting · recommendation drafts · China notarisation and CSCA registration.", "IB ichki baholashlari · AS imtihonlari · AP may sessiyasi · tavsiya xatlari loyihasi · Xitoy uchun notarial va CSCA’ga yozilish.", "Внутренние оценки IB · экзамены AS · майская сессия AP · черновики рекомендаций · нотариат и регистрация на CSCA для Китая."), ("cn", "us")),
 ("G12", L("12-klass · gúzden jazǵa shekem", "Grade 12 · Autumn → Summer", "12-sinf · kuzdan yozgacha", "12 класс · с осени до лета"), L("Aqırǵı emtixanlar · usınıstı tastıyıqlaw · Qıtayǵa arzalar yanvar–may · Singapur sáwbetlesiwleri · aqırǵı tańlaw.", "Final exams · confirming offers · China applications January–May · Singapore interview season · final destination confirmed.", "Yakuniy imtihonlar · taklifni tasdiqlash · Xitoyga arizalar yanvar–may · Singapur suhbatlari · yakuniy tanlov.", "Итоговые экзамены · подтверждение предложений · заявки в Китай январь–май · собеседования в Сингапуре · окончательный выбор."), ()),
]

QC = [L("Eki qol: boljawlı bahalar, usınıs xatları hám profil jiberiwden aldın eki adam tárepinen qol qoyıladı.", "Dual sign-off: predicted grades, recommendations and the Profile are signed by two people before sending.", "Ikki imzo: bashoratli baholar, tavsiya xatlari va profil yuborishdan oldin ikki kishi tomonidan imzolanadi.", "Двойная подпись: прогнозы, рекомендации и профиль подписывают двое до отправки."),
      L("Sáykeslik auditi: hár shárekte filelerdiń 10% tekseriledi — barlıq hújjetler bir tariyxtı aytadı ma?", "Consistency audit: check 10% of files each term — do all documents tell the same story?", "Moslik auditi: har chorakda fayllarning 10% tekshiriladi — barcha hujjatlar bir hikoyani aytadimi?", "Аудит согласованности: каждую четверть проверяйте 10% досье — рассказывают ли документы одну историю?"),
      L("Qaǵıyda jańalanıwı: juwapker IB, UCAS, Common App, College Board, NUS/NTU, UM hám CSCA nı hár ay baqlaydı hám shárek sayın qısqasha xabar jazadı.", "Policy updates: a Policy Officer tracks IB, UCAS, Common App, College Board, NUS/NTU, UM and CSCA monthly and writes a termly brief.", "Qoidalar yangilanishi: mas’ul IB, UCAS, Common App, College Board, NUS/NTU, UM va CSCA’ni har oy kuzatadi va har chorakda qisqa xabar yozadi.", "Обновление правил: ответственный ежемесячно отслеживает IB, UCAS, Common App, College Board, NUS/NTU, UM и CSCA и раз в четверть пишет сводку."),
      L("Nátiyjelerdi talqılaw: pitkeriwshilerdiń haqıyqıy nátiyjeleri keleshekte universitet tańlawǵa járdem beredi.", "Outcomes review: real destination data feeds back into how students are matched.", "Natijalarni tahlil qilish: bitiruvchilarning haqiqiy natijalari kelajakda universitet tanlashga yordam beradi.", "Анализ результатов: реальные данные о поступлении помогают точнее подбирать вузы."),
      L("Akademiyalıq hadallıq: JI (AI) paydalanıw hám sitata qaǵıydaları oqıwshı qollanbasına kiritiledi.", "Academic integrity: rules on AI use and citation go into the student handbook.", "Akademik halollik: SI (AI) ishlatish va iqtibos qoidalari o‘quvchi qo‘llanmasiga kiritiladi.", "Академическая честность: правила использования ИИ и цитирования — в справочник ученика.")]
CRISIS_FLOW = [L("Anıqlaw", "Identify", "Aniqlash", "Выявить"), L("Qollaw", "Support", "Qo‘llash", "Поддержать"), L("Jóneltiw", "Refer", "Yo‘naltirish", "Направить"), L("Jazıw", "Record", "Yozish", "Записать"), L("Ata-anaǵa xabar", "Inform parents", "Ota-onaga xabar", "Сообщить родителям")]
CRISIS = [L("Qupıyalıq: kiriw huqıqın sheklew, ne jiberilgeni jazıladı, saqlaw múddeti belgilenedi.", "Confidentiality: access control, a log of what was sent, a fixed retention period.", "Maxfiylik: kirish huquqini cheklash, nima yuborilgani yoziladi, saqlash muddati belgilanadi.", "Конфиденциальность: ограниченный доступ, журнал отправок, установленный срок хранения."),
          L("Notarial hújjetlerde jeke maǵlıwmatlar bar — olardı qáwipsiz saqlań.", "Notarisation files contain sensitive identity data — store them securely.", "Notarial hujjatlarda shaxsiy ma’lumotlar bor — ularni xavfsiz saqlang.", "В нотариальных документах есть личные данные — храните их надёжно."),
          L("Mápdeler qayshılıǵı: haq tólenetuǵın jeke másláhát joq, agentlik yamasa universitetlerden komissiya joq.", "Conflict of interest: no paid private consulting, no commissions from agencies or universities.", "Manfaatlar to‘qnashuvi: pullik shaxsiy maslahat yo‘q, agentlik yoki universitetlardan komissiya yo‘q.", "Конфликт интересов: никаких платных частных консультаций и комиссий от агентств или вузов.")]

ROAD = [("1–30", L("Tiykar", "Foundations", "Poydevor", "Основа"), [L("Lawazımlar (RACI)", "Roles (RACI)", "Lavozimlar (RACI)", "Роли (RACI)"), L("Jıllıq kalendar", "Annual calendar", "Yillik kalendar", "Годовой календарь"), L("Bir betlik oqıwshı úlgisi", "One-page student template", "Bir sahifalik o‘quvchi namunasi", "Шаблон профиля ученика"), L("School Profile jobası", "School Profile draft", "School Profile loyihasi", "Черновик School Profile")]),
        ("31–60", L("Processler", "Processes", "Jarayonlar", "Процессы"), [L("Bes SOP kartası", "Five SOP cards", "Beshta SOP kartasi", "Пять карточек SOP"), L("Boljawlı baha tártibi", "Predicted-grade process", "Bashoratli baho tartibi", "Процесс прогнозов"), L("Usınıs xat úlgisi", "Recommendation template", "Tavsiya xat namunasi", "Шаблон рекомендации"), L("Ata-analar ushın túsindirmeler", "Parent script library", "Ota-onalar uchun tushuntirishlar", "Скрипты для родителей")]),
        ("61–90", L("Sapa", "Quality", "Sifat", "Качество"), [L("Birinshi eki qol hám audit", "First dual sign-off & audit", "Birinchi ikki imzo va audit", "Первая двойная подпись и аудит"), L("Qaǵıyda jańalanıw tártibi", "Policy-update routine", "Qoidalar yangilanish tartibi", "Порядок обновления правил"), L("Nátiyjelerdi talqılaw", "Outcomes review", "Natijalarni tahlil qilish", "Анализ результатов"), L("Krizis tártibi boyınsha mashıq", "Crisis-procedure drill", "Inqiroz tartibi bo‘yicha mashq", "Учения по кризисному порядку")])]

CASES = [
 (L("Oqıwshı A-Level den A*AB aldı. Ol Ullı Britaniyadaǵı injenerlik ushın ádettegi AAA usınısına sáykes pe?", "A student got A*AB at A-Level. Does he meet a typical UK engineering offer of AAA?", "O‘quvchi A-Level’dan A*AB oldi. U Buyuk Britaniyadagi muhandislik uchun odatiy AAA taklifiga mosmi?", "Ученик получил A*AB по A-Level. Подходит ли он под типичное британское предложение AAA на инженерию?"),
  L("Kóbinese joq. UCAS Tariff ballarında A*AB = 56 + 48 + 40 = 144, bul AAA ǵa (48 × 3) teń. Biraq AAA — hár pán boyınsha shárt: hár bir pán keminde A bolıwı kerek, injenerlik usınısları ádette matematikanı (kóbinese fizikanı da) anıq baha menen talap etedi. B shártti orınlamaydı — oqıwshı nátiyje kúni universitettiń iykemliligine qaraydı. A-Level — bólek pán sertifikatları, bir «diplom» emes.",
    "Usually not. In UCAS Tariff points A*AB = 56 + 48 + 40 = 144, the same as AAA (48 × 3). But an AAA offer is a grade-by-grade condition: every subject must be at least an A, and engineering offers normally name Maths (often Physics) at a specific grade. The B fails the condition, so the student depends on the university's flexibility on results day. A-Levels are separate subject certificates, not one “diploma”.",
    "Ko‘pincha yo‘q. UCAS Tariff ballarida A*AB = 56 + 48 + 40 = 144, bu AAA’ga (48 × 3) teng. Lekin AAA — har bir fan bo‘yicha shart: har bir fan kamida A bo‘lishi kerak, muhandislik takliflari odatda matematikani (ko‘pincha fizikani ham) aniq baho bilan talab qiladi. B shartni bajarmaydi — o‘quvchi natija kuni universitetning moslashuvchanligiga qaraydi. A-Level — alohida fan sertifikatlari, bitta «diplom» emas.",
    "Обычно нет. В баллах UCAS Tariff A*AB = 56 + 48 + 40 = 144, столько же, сколько AAA (48 × 3). Но AAA — условие по каждому предмету: каждый должен быть не ниже A, а инженерные предложения обычно называют математику (часто и физику) с конкретной оценкой. B не выполняет условие, и ученик зависит от гибкости вуза в день результатов. A-Level — отдельные сертификаты по предметам, а не один «диплом»."),
  L("Sabaq: usınıstı ballar jıyındısı emes, hár pán bahası sıpatında oqıń.", "Lesson: read offers as grade profiles, not point totals.", "Saboq: taklifni ballar yig‘indisi emas, har bir fan bahosi sifatida o‘qing.", "Вывод: читайте предложения как набор оценок по предметам, а не как сумму баллов.")),
 (L("IB oqıwshısında HL 4 + 4 + 3, barlıq SL 5. Ol IB diplomın ala ma hám Ullı Britaniya injenerlik talaplarına sáykes pe?", "An IB student has HL 4 + 4 + 3 and all SL at 5. Does he get the IB Diploma, and does he meet UK engineering requirements?", "IB o‘quvchisida HL 4 + 4 + 3, barcha SL 5. U IB diplomini oladimi va Buyuk Britaniya muhandislik talablariga mosmi?", "У ученика IB HL 4 + 4 + 3 и все SL по 5. Получит ли он диплом IB и подходит ли под требования британской инженерии?"),
  L("Joq. IB diplomı ushın Higher Level pánlerinde keminde 12 ball kerek (hám jámi 24 ball, TOK, Extended Essay, CAS orınlanǵan). HL 4 + 4 + 3 = 11 — shegaradan tómen, sonlıqtan jámi qansha bolsa da diplom berilmeydi. Ullı Britaniya injenerlik usınısları da joqarı jámi ball hám kúshli HL matematika menen fizikanı soraydı.",
    "No. The IB Diploma requires at least 12 points across the Higher Level subjects (and 24 points in total, plus TOK, Extended Essay and CAS completed). HL 4 + 4 + 3 = 11, below the red line, so the Diploma is not awarded whatever the total. UK engineering offers also ask for high totals and strong HL Maths and Physics.",
    "Yo‘q. IB diplomi uchun Higher Level fanlarida kamida 12 ball kerak (va jami 24 ball, TOK, Extended Essay, CAS bajarilgan). HL 4 + 4 + 3 = 11 — chegaradan past, shuning uchun jami qancha bo‘lsa ham diplom berilmaydi. Buyuk Britaniya muhandislik takliflari ham yuqori jami ball va kuchli HL matematika hamda fizikani so‘raydi.",
    "Нет. Для диплома IB нужно минимум 12 баллов по предметам Higher Level (и 24 балла всего, плюс выполненные TOK, Extended Essay и CAS). HL 4 + 4 + 3 = 11 — ниже красной линии, поэтому диплом не присуждается при любом итоге. Британские инженерные программы к тому же ждут высокий итог и сильные HL математику и физику."),
  L("Sabaq: universitet talaplarınan aldın diplom qaǵıydaların tekseriń.", "Lesson: check the diploma rules before the university rules.", "Saboq: universitet talablaridan oldin diplom qoidalarini tekshiring.", "Вывод: сначала проверьте правила диплома, потом требования вуза.")),
]

GLOSS = [
 ("Holistic review", L("Bir ball emes, pútkil arza boyınsha (bahalar, esse, iskerlik, kontekst) qabıllaw.", "Admission based on the whole application (grades, essays, activities, context), not one score.", "Bitta ball emas, butun ariza bo‘yicha (baholar, esse, faoliyat, kontekst) qabul.", "Приём по всей заявке (оценки, эссе, деятельность, контекст), а не по одному баллу.")),
 ("UCAS", L("Ullı Britaniyada bakalavrlıqqa arza beriwdiń oraylıq sisteması (5 tańlawǵa shekem).", "The UK's central system for undergraduate applications (up to five choices).", "Buyuk Britaniyada bakalavriatga ariza berishning markaziy tizimi (5 tagacha tanlov).", "Центральная система подачи на бакалавриат в Великобритании (до пяти вариантов).")),
 ("Predicted grades", L("Mektep oqıwshı alıwın kútken bahalar; Ullı Britaniya usınısları solarǵa tiykarlanadı.", "Grades the school expects the student to achieve; UK offers are based on them.", "Maktab o‘quvchi olishini kutgan baholar; Buyuk Britaniya takliflari ularga asoslanadi.", "Оценки, которые школа ожидает от ученика; британские предложения строятся на них.")),
 ("Conditional offer", L("Belgilengen bahalar alınǵanda ǵana tolıq bolatuǵın orın.", "A place that becomes final only if the stated grades are achieved.", "Belgilangan baholar olingandagina to‘liq bo‘ladigan joy.", "Место, которое становится окончательным только при получении указанных оценок.")),
 ("Firm / Insurance", L("Talapkerdiń birinshi hám qosımsha (qáwipsizlik) usınısı.", "The applicant's first-choice and back-up offers.", "Nomzodning birinchi va zaxira takliflari.", "Основное и запасное предложения абитуриента.")),
 ("Extra / Clearing", L("Usınısı joq yamasa shártti orınlamaǵan talapkerler ushın Ullı Britaniya jolları.", "UK routes for applicants without an offer or who missed their conditions.", "Taklifi yo‘q yoki shartni bajarmagan nomzodlar uchun Buyuk Britaniya yo‘llari.", "Британские пути для тех, у кого нет предложения или кто не выполнил условия.")),
 ("HL / SL", L("IB diplomındaǵı Higher Level / Standard Level pánler.", "Higher Level / Standard Level subjects in the IB Diploma.", "IB diplomidagi Higher Level / Standard Level fanlar.", "Предметы Higher Level / Standard Level в дипломе IB.")),
 ("Foundation", L("Milliy attestattan bakalavrlıqqa ótiw ushın bir jıllıq tayarlıq kursı.", "A one-year pre-university course that bridges a national certificate to a bachelor's degree.", "Milliy attestatdan bakalavriatga o‘tish uchun bir yillik tayyorlov kursi.", "Годовой подготовительный курс — мост от национального аттестата к бакалавриату.")),
 ("STPM / MUET", L("Malayziyanıń milliy universitetke tayarlıq emtixanı / Malayziya universitetleri inglis tili testi.", "Malaysia's national pre-university exam / Malaysian University English Test.", "Malayziyaning milliy universitetga tayyorlov imtihoni / Malayziya universitetlari ingliz tili testi.", "Национальный доуниверситетский экзамен Малайзии / тест по английскому для малайзийских вузов.")),
 ("CSCA", L("China Scholastic Competency Assessment — shet el bakalavr talapkerleri ushın Qıtaydıń standart testi.", "China Scholastic Competency Assessment — China's standard test for international undergraduate applicants.", "China Scholastic Competency Assessment — xorijiy bakalavr nomzodlari uchun Xitoyning standart testi.", "China Scholastic Competency Assessment — стандартный тест Китая для иностранных абитуриентов бакалавриата.")),
 ("HSK", L("Qıtay tili boyınsha rásmiy test (1–9 dárejeler).", "The official Chinese language proficiency test (levels 1–9).", "Xitoy tili bo‘yicha rasmiy test (1–9 darajalar).", "Официальный тест по китайскому языку (уровни 1–9).")),
 (L("Legallestiriw", "Legalisation", "Legallashtirish", "Легализация"), L("Hújjettiń shet elde paydalanıw ushın haqıyqıy ekenin rásmiy tastıyıqlaw (konsullıq).", "Official certification (consular) that a document is genuine, for use abroad.", "Hujjatning xorijda ishlatish uchun haqiqiyligini rasmiy tasdiqlash (konsullik).", "Официальное (консульское) подтверждение подлинности документа для использования за рубежом.")),
 ("School Profile", L("Universitetler attestatımızdı durıs oqıwı ushın mektep, oqıw baǵdarlaması hám bahalaw haqqında qısqa hújjet.", "A short document about the school, its curriculum and grading so universities can read our transcripts correctly.", "Universitetlar attestatimizni to‘g‘ri o‘qishi uchun maktab, o‘quv dasturi va baholash haqida qisqa hujjat.", "Короткий документ о школе, программе и шкале оценок, чтобы вузы правильно читали наши выписки.")),
 ("RACI", L("Responsible, Accountable, Consulted, Informed — wazıypalardı bólistiriw usılı.", "Responsible, Accountable, Consulted, Informed — a way to assign duties.", "Responsible, Accountable, Consulted, Informed — vazifalarni taqsimlash usuli.", "Responsible, Accountable, Consulted, Informed — способ распределения обязанностей.")),
]
LINKS = [("UCAS", "https://www.ucas.com", L("Ullı Britaniya arzaları", "UK applications", "Buyuk Britaniya arizalari", "Заявки в Великобританию")),
         ("Common App", "https://www.commonapp.org", L("AQSh arzaları", "US applications", "AQSh arizalari", "Заявки в США")),
         ("NUS", "https://www.nus.edu.sg/oam", L("Singapur · qabıllaw", "Singapore · admissions", "Singapur · qabul", "Сингапур · приём")),
         ("NTU", "https://www.ntu.edu.sg/undergraduate", L("Singapur · múddetler", "Singapore · dates", "Singapur · muddatlar", "Сингапур · даты")),
         ("University of Malaya", "https://www.um.edu.my", L("Malayziya", "Malaysia", "Malayziya", "Малайзия")),
         ("CSCA", "https://www.csca.cn", L("Qıtay · test sáneleri", "China · test dates", "Xitoy · test sanalari", "Китай · даты теста"))]


# flags (flagcdn.com, as on games/flags/) and one free-licence campus photo per country (Wikimedia Commons, hotlinked;
# the figure removes itself if a file ever disappears). Keep author + licence shown next to each photo.
FLAGS = dict(us=("us", "ca"), uk=("gb",), sg=("sg",), my=("my",), cn=("cn",), uz=("uz",), cnsg=("cn", "sg"))
_WM = "https://commons.wikimedia.org/wiki/Special:FilePath/"
PHOTOS = {
 "us": (_WM + "Harvard_University_Widener_Library.jpg?width=960", "Harvard_University_Widener_Library.jpg",
        L("Garvard universiteti · Widener kitapxanası (AQSh)", "Harvard University · Widener Library (USA)", "Garvard universiteti · Widener kutubxonasi (AQSh)", "Гарвардский университет · библиотека Уайденера (США)"),
        "Joseph Williams", "CC BY 2.0", "https://creativecommons.org/licenses/by/2.0/"),
 "uk": (_WM + "Radcliffe_Camera%2C_Oxford_-_Oct_2006.jpg?width=960", "Radcliffe_Camera,_Oxford_-_Oct_2006.jpg",
        L("Oksford universiteti · Radcliffe Camera", "University of Oxford · Radcliffe Camera", "Oksford universiteti · Radcliffe Camera", "Оксфордский университет · Рэдклиф-Камера"),
        "David Iliff", "CC BY 2.5", "https://creativecommons.org/licenses/by/2.5/"),
 "sg": (_WM + "NUS_Garden.JPG?width=960", "NUS_Garden.JPG",
        L("Singapur milliy universiteti (NUS) · tábiyiy pánler fakulteti baǵı", "National University of Singapore (NUS) · Faculty of Science garden", "Singapur milliy universiteti (NUS) · tabiiy fanlar fakulteti bog‘i", "Национальный университет Сингапура (NUS) · сад факультета естественных наук"),
        "Kcdtsg", L("Jámiyetlik múlk", "Public domain", "Jamoat mulki", "Общественное достояние"), ""),
 "my": (_WM + "My_um.JPG?width=960", "My_um.JPG",
        L("Malaya universiteti (UM) · kiriw", "University of Malaya (UM) · entrance", "Malaya universiteti (UM) · kirish", "Университет Малайя (UM) · вход"),
        "Eriang87", "CC BY-SA 3.0", "https://creativecommons.org/licenses/by-sa/3.0/"),
 "cn": (_WM + "%E6%B8%85%E5%8D%8E%E5%9B%AD%E5%B9%BF%E5%9C%BA.JPG?width=960", "%E6%B8%85%E5%8D%8E%E5%9B%AD%E5%B9%BF%E5%9C%BA.JPG",
        L("Sinxua universiteti · Úlken auditoriya (Beyjing)", "Tsinghua University · Grand Auditorium (Beijing)", "Tsinghua universiteti · Katta auditoriya (Pekin)", "Университет Цинхуа · Большая аудитория (Пекин)"),
        "Charlie Fong", "CC BY 2.5", "https://creativecommons.org/licenses/by/2.5/"),
}
PH_W = L("Foto", "Photo", "Foto", "Фото")
PH_SRC = L("Fotolar Wikimedia Commons tan, avtorları hám licenziyaları hár fotonıń astında kórsetilgen. Bayraqlar: flagcdn.com.",
           "Photos from Wikimedia Commons; the author and licence are shown under each photo. Flags: flagcdn.com.",
           "Fotolar Wikimedia Commons’dan, mualliflari va litsenziyalari har bir foto ostida ko‘rsatilgan. Bayroqlar: flagcdn.com.",
           "Фото с Wikimedia Commons; автор и лицензия указаны под каждым снимком. Флаги: flagcdn.com.")


def _flag(c, w=28):
    return (f'<img class="ks-fl" src="https://flagcdn.com/w80/{c}.png" width="{w}" height="{round(w * .7)}" alt="{c.upper()}" '
            f'loading="lazy" decoding="async" referrerpolicy="no-referrer">')


def _flags(k, w=28):
    return "".join(_flag(c, w) for c in FLAGS[k])


def _photo(k, i, big=False):
    src, file, cap, who, lic, lurl = PHOTOS[k]
    lic = lic[i] if isinstance(lic, tuple) else lic
    lt = f'<a href="{lurl}" target="_blank" rel="noopener license">{lic}</a>' if lurl else lic
    return (f'<figure class="ks-photo{" big" if big else ""}" style="--c:{C[k]}"><a href="https://commons.wikimedia.org/wiki/File:{file}" target="_blank" rel="noopener">'
            f'<img src="{src}" alt="{_html.escape(cap[i])}" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.closest(\'figure\').remove()"></a>'
            f'<figcaption><span class="ks-pfl">{_flags(k, 22)}</span><b>{cap[i]}</b><small>{PH_W[i]}: {who} · {lt} · Wikimedia Commons</small></figcaption></figure>')


def _chip(k, txt=None):
    return f'<span class="ks-chip" style="--c:{C[k]}">{_flag(FLAGS[k][0], 18)}{txt or k.upper()}</span>'


def _gates(gs, c, i):
    return ('<ol class="ks-gates" style="--c:' + c + '">' + "".join(
        f'<li><span>{n + 1}</span><b>{(t[i] if isinstance(t, tuple) else t)}</b><small>{s[i]}</small></li>' for n, (t, s) in enumerate(gs)) + '</ol>')


def _onepage_svg(i):
    return ('<svg viewBox="0 0 320 220" width="100%" role="img" aria-label="' + _html.escape(T["one"][i]) + '"><rect x="2" y="2" width="316" height="216" rx="10" fill="var(--card)" stroke="#353E81" stroke-width="2"/>'
            '<rect x="2" y="2" width="316" height="34" rx="10" fill="#353E81"/><rect x="16" y="14" width="150" height="10" rx="4" fill="#fff" opacity=".85"/>'
            + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="color-mix(in srgb,#353E81 9%,transparent)"/><rect x="{x + 8}" y="{y + 10}" width="{w * .45:.0f}" height="7" rx="3" fill="#353E81"/>'
                      for x, y, w, h in ((16, 48, 138, 56), (166, 48, 138, 56), (16, 114, 288, 44), (16, 168, 138, 38), (166, 168, 138, 38)))
            + '<rect x="24" y="140" width="40" height="10" rx="3" fill="#2f6fd6"/><rect x="70" y="140" width="60" height="10" rx="3" fill="#1f9a7a"/><rect x="136" y="140" width="80" height="10" rx="3" fill="#d9822b"/>'
            + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="5" rx="2.5" fill="var(--line)"/>' for x, y, w in ((24, 80, 90), (24, 92, 70), (174, 80, 100), (174, 92, 60), (24, 194, 80), (174, 194, 90)))
            + '</svg>')


def lesson(i, up, href, tg="mr_successor"):
    esc = _html.escape
    chips = "".join(f'<div class="cuhs" style="--c:{C[k]}">{_flags(k, 26)}<b>{n[i]}</b></div>' for k, n, tag, q in SYSTEMS)
    mosaic = '<div class="ks-mosaic" aria-hidden="true">' + "".join(
        f'<img src="{PHOTOS[k][0]}" alt="" loading="eager" decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">' for k in ("uk", "us", "cn", "sg", "my")) + '</div>'
    hero = (course_badge(i, href, "1.2")
            + f'<div class="ks-hero"><span class="cueb" style="color:{BLUE};background:color-mix(in srgb,{BLUE} 10%,transparent)">{_svg(ICON[0], 16)} {T["eb"][i]}</span>'
            f'<div class="ks-hgrid"><div><h2>{T["h"][i]}</h2><p>{T["lead"][i]}</p></div>{mosaic}</div><div class="cuhsys">{chips}</div></div>')
    toc_items = [("five", T["s1"]), ("tracks", T["s2"]), ("compare", T["s3"]), ("uzbekistan", T["s4"]), ("dates", T["s5"]), ("tips", T["s6"]),
                 ("sop", T["s7"]), ("calendar", L("Kalendar", "Calendar", "Kalendar", "Календарь")), ("roadmap", T["s9"]), ("cases", T["s10"]), ("glossary", T["s11"])]
    toc = f'<nav class="ks-toc" aria-label="{("Mazmunı", "Contents", "Mundarija", "Содержание")[i]}">' + "".join(f'<a href="#{a}">{n + 1}. {t[i]}</a>' for n, (a, t) in enumerate(toc_items)) + '</nav>'

    cards = "".join(f'<article class="ks-sys" style="--c:{C[k]}"><span class="ks-flags">{_flags(k, 40)}</span><span class="ks-tag">{tag[i]}</span><h3>{n[i]}</h3><p>{q[i]}</p></article>' for k, n, tag, q in SYSTEMS)
    s1 = f'<p class="ks-part">{T["p1"][i]}</p><section class="cusec" id="five"><h2>{T["s1"][i]}</h2><p class="culead">{T["s1p"][i]}</p><div class="ks-syss">{cards}</div></section>'

    tabs = "".join(f'<button type="button" role="tab" class="ks-tab" data-t="{k}" style="--c:{C[k]}" aria-selected="{"true" if k == "us" else "false"}">{_flags(k, 22)}{n[i]}</button>' for k, n, tag, q in SYSTEMS)
    panels = ""
    for k, *_ in SYSTEMS:
        title, core, gates, acts, warn, table = TRACKS[k]
        c = C[k]
        body = f'<div class="ks-core"><b>{T["core"][i]}:</b> {core[i]}</div>'
        if gates:
            body += f'<h3>{T["steps"][i]}</h3>' + _gates(gates, c, i)
        if table:
            hd, rows = table
            body += ('<div class="cutw"><table class="cutab" style="--c:' + c + '"><thead><tr>' + "".join(f'<th scope="col">{h[i]}</th>' for h in hd) + '</tr></thead><tbody>'
                     + "".join('<tr><th scope="row">' + r[0][i] + '</th>' + "".join(f'<td>{x[i]}</td>' for x in r[1:]) + '</tr>' for r in rows) + '</tbody></table></div>')
        if acts:
            body += f'<ul class="cuact" style="--c:{c}">' + "".join(f'<li>{a[i]}</li>' for a in acts) + '</ul>'
        if warn:
            body += f'<p class="cunote">{warn[i]}</p>'
        panels += f'<div class="ks-panel" role="tabpanel" data-t="{k}" style="--c:{c}"{"" if k == "us" else " hidden"}><h3 class="ks-ph">{title[i]}</h3><div class="ks-pgrid"><div>{body}</div>{_photo(k, i)}</div></div>'
    s2 = f'<section class="cusec" id="tracks"><h2>{T["s2"][i]}</h2><p class="culead">{T["s2p"][i]}</p><div class="ks-tabs" role="tablist">{tabs}</div>{panels}</section>'

    th = "".join(f'<th scope="col" style="--c:{C[k]}"><span class="ks-thf">{_flags(k, 24)}</span>{n[i]}</th>' for k, n, tag, q in SYSTEMS)
    tb = "".join(f'<tr><th scope="row">{r[0][i]}</th>' + "".join(f'<td>{x[i]}</td>' for x in r[1:]) + '</tr>' for r in MATRIX)
    tk = "".join(f'<li><b>{h[i]}</b><p>{t[i]}</p></li>' for h, t in TAKE)
    s3 = (f'<section class="cusec" id="compare"><h2>{T["s3"][i]}</h2><div class="cutw"><table class="cutab ks-mx"><thead><tr><th>{T["dim"][i]}</th>{th}</tr></thead><tbody>{tb}</tbody></table></div>'
          f'<h3>{T["take"][i]}</h3><ol class="ks-take">{tk}</ol></section>')

    uz = "".join(f'<article class="ks-uz" style="--c:{C[k]}"><h3>{_flags(k, 26)} {n[i]}</h3><p>{t[i]}</p></article>' for k, n, t in UZ)
    s4 = f'<section class="cusec" id="uzbekistan"><h2>{_flag("uz", 36)} {T["s4"][i]}</h2><p class="culead">{T["s4p"][i]}</p><div class="ks-uzs">{uz}</div><p class="cunote">{UZ_NOTE[i]}</p></section>'

    dr = "".join(f'<tr><th scope="row">{w[i]}</th><td>{_chip(k)}</td><td>{t[i]}</td></tr>' for w, k, t in DATES)
    s5 = (f'<section class="cusec" id="dates"><h2>{T["s5"][i]}</h2><p class="culead">{T["s5p"][i]}</p><div class="cutw"><table class="cutab ks-dt">'
          f'<thead><tr><th>{T["when"][i]}</th><th>{T["sys"][i]}</th><th>{T["what"][i]}</th></tr></thead><tbody>{dr}</tbody></table></div><p class="cunote">{T["us_dl"][i]}</p></section>')

    tp = "".join(f'<li><b>{h[i]}</b><p>{t[i]}</p></li>' for h, t in TIPS)
    s6 = f'<section class="cusec" id="tips"><h2>{T["s6"][i]}</h2><ol class="ks-tips">{tp}</ol></section>'

    gl = "".join(f'<div><span>{e}</span><b>{t[i]}</b></div>' for e, t in GOALS)
    rr = "".join(f'<tr><th scope="row">{a[i]}</th><td>{b[i]}</td><td>{c[i]}</td></tr>' for a, b, c in RACI)
    fl = "".join(f'<li>{f[i]}</li>' for f in FIELDS)
    flow = lambda items, c=BLUE: '<div class="ks-flow">' + '<i>→</i>'.join(f'<span style="--c:{c}">{x[i]}</span>' for x in items) + '</div>'
    pc = ""
    for n, (h, t) in enumerate(PCARDS):
        inner = (flow(PG_FLOW) + f'<p>{PG_NOTE[i]}</p>') if t is None else f'<p>{t[i]}</p>'
        pc += f'<article class="ks-pc"><span>{n + 1}</span><h4>{h[i]}</h4>{inner}</article>'
    s7 = (f'<p class="ks-part">{T["p2"][i]}</p><section class="cusec" id="sop"><h2>{T["s7"][i]}</h2><p class="culead">{T["s7p"][i]}</p><div class="ks-goals">{gl}</div>'
          f'<h3>{T["raci"][i]}</h3><div class="cutw"><table class="cutab" style="--c:{BLUE}"><thead><tr><th>{T["role"][i]}</th><th>{T["duty"][i]}</th><th>{T["deliv"][i]}</th></tr></thead><tbody>{rr}</tbody></table></div>'
          f'<p class="ks-small">{T["raci_n"][i]}</p>'
          f'<h3>{T["one"][i]}</h3><div class="ks-one"><div><p>{T["one_p"][i]}</p><p><b>{T["fields"][i]}</b></p><ul>{fl}</ul></div><figure><figcaption>{T["sample"][i]}</figcaption>{_onepage_svg(i)}</figure></div>'
          f'<h3>{T["cards"][i]}</h3><div class="ks-pcs">{pc}</div></section>')

    cl = "".join(f'<li><span class="ks-dot">{g}</span><div class="ks-tlc"><b>{h[i]}</b><p>{t[i]}</p>'
                 + ('<div class="ks-chips">' + "".join(_chip(k) for k in ks) + '</div>' if ks else "") + '</div></li>' for g, h, t, ks in CAL)
    s8 = f'<section class="cusec" id="calendar"><h2>{T["s8"][i]}</h2><p class="culead">{T["s8p"][i]}</p><ol class="ks-tl">{cl}</ol></section>'

    qc = "".join(f'<li>{x[i]}</li>' for x in QC)
    cr = "".join(f'<li>{x[i]}</li>' for x in CRISIS)
    s9a = (f'<section class="cusec"><div class="ks-two"><article class="ks-box" style="--c:{C["my"]}"><h3>{T["qc"][i]}</h3><ul>{qc}</ul></article>'
           f'<article class="ks-box" style="--c:{C["uk"]}"><h3>{T["crisis"][i]}</h3>{flow(CRISIS_FLOW, C["uk"])}<ul>{cr}</ul></article></div></section>')
    rd = "".join(f'<div class="ks-ph{n}"><small>{T["days"][i]} {d}</small><h4>{h[i]}</h4><ul>' + "".join(f'<li>{x[i]}</li>' for x in xs) + '</ul></div>' for n, (d, h, xs) in enumerate(ROAD))
    s9 = (f'<section class="cusec" id="roadmap"><h2>{T["s9"][i]}</h2><div class="ks-road">{rd}</div>'
          f'<blockquote class="ks-quote"><p>{T["quote"][i]}</p><small>{T["quote_p"][i]}</small></blockquote></section>')

    cs = "".join(f'<details class="ks-case"><summary><span>Q{n + 1}</span>{q[i]}</summary><div><p><b>{T["ans"][i]}:</b> {a[i]}</p><p class="cunote">{l[i]}</p></div></details>' for n, (q, a, l) in enumerate(CASES))
    s10 = (f'<section class="cusec" id="cases"><h2>{T["s10"][i]}</h2><p class="culead">{T["s10p"][i]}</p>{cs}'
           f'<div class="ks-task"><b>{T["task"][i]}</b><p>{T["task_p"][i]}</p></div></section>')

    gs = "".join(f'<div><dt>{(w[i] if isinstance(w, tuple) else w)}</dt><dd>{d[i]}</dd></div>' for w, d in GLOSS)
    lk = "".join(f'<a class="ks-link" href="{u}" target="_blank" rel="noopener"><b>{n}</b><span>{d[i]}</span></a>' for n, u, d in LINKS)
    s11 = (f'<section class="cusec" id="glossary"><h2>{T["s11"][i]}</h2><dl class="ks-gloss">{gs}</dl></section>'
           f'<section class="cusec"><h2>{T["s12"][i]}</h2><div class="ks-links">{lk}</div></section>')

    cta = (f'<div class="cscta"><div><h2>{CUA.T["ask"][i]}</h2><p>{CUA.T["askp"][i]}</p></div><p class="btns">'
           f'<a class="btn p" href="https://t.me/{tg}" rel="noopener" target="_blank">{_svg(CUA.I_TG)} Telegram</a>'
           f'<a class="btn s" href="{href(SUB)}">{NAME[i]} →</a></p></div>'
           + _share(i, LSUB, T["h"][i]) + f'<p class="note cusrc">{T["src"][i]} {PH_SRC[i]}</p>'
           + f'<div class="cucm">{__import__("news").comments(None, i, "2026-12-10-course-admissions")}</div>')

    js = ("<script>(function(){var b=document.querySelectorAll('.ks-tab'),p=document.querySelectorAll('.ks-panel');"
          "b.forEach(function(x){x.addEventListener('click',function(){b.forEach(function(y){y.setAttribute('aria-selected',y===x)});"
          "p.forEach(function(q){q.hidden=q.dataset.t!==x.dataset.t})})})})();</script>")
    return hero + toc + s1 + s2 + s3 + s4 + s5 + s6 + s7 + s8 + s9a + s9 + s10 + s11 + CQ.block(i, "1.2", href, (SOP.SUB, "next_")) + cta + js
