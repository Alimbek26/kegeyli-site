"""School booklet for parents: 8 pages A5, one PDF for each language (phones; on paper two folded A4 sheets).
Every number is counted from the website's own data (graduates, teachers, certificates), so a new run each year gives a new booklet.
Run: python3 _src/make_booklet.py <output folder>   (Playwright + internet for the two fonts). The PDFs go to files/booklet/ with a picture of page 1 (cover-<language>.jpg); the admission page links them (admwhy.py)."""
import collections, html, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import achieve as A, certcount as CC, clubs as CL, graduates as G, gallery as GA, partners as PT, profile_data as PD, upcoming as UP
from about import MISSION, VALUES
from teachers import TEACHERS
from texts import T as TX
LG = ("kaa", "en", "uz", "ru"); YEAR = "2026–2027"; e = html.escape
PHONE = "+998 90 654 33 98"; EMAIL = "ixm013@piima.uz"; TG = "t.me/Kegeyliqanigelestirilgenmektebi"; MAP = "https://maps.app.goo.gl/ZpG2M65NVNU99asAA"
W = {
 "name": ("Kegeyli rayonı qánigelestirilgen mektebi", "Kegeyli District Specialized School", "Kegeyli tumani ixtisoslashtirilgan maktabi", "Кегейлийская районная специализированная школа"),
 "what": ("Anıq hám tábiyiy pánler mektebi", "School for exact and natural sciences", "Aniq va tabiiy fanlar maktabi", "Школа точных и естественных наук"),
 "for": ("Ata-analar hám oqıwshılar ushın", "For parents and students", "Ota-onalar va o‘quvchilar uchun", "Для родителей и учеников"),
 "free": ("Qabıl hám oqıw biypul", "Admission and study are free", "Qabul va o‘qish bepul", "Приём и обучение бесплатны"),
 "g511": ("5–11-klasslar", "Grades 5–11", "5–11-sinflar", "5–11 классы"),
 "about": ("Mektebimiz haqqında", "About our school", "Maktabimiz haqida", "О нашей школе"),
 "intro": ("Mektebimiz 2022-jıldan beri isleydi. Ol — Qánigelestirilgen bilimlendiriw mekemeleri agentligi qaramaǵındaǵı mámleketlik mektep. Bul kúndizgi mektep, jataqxana joq; oqıwshılar ushın óz asxanası bar.",
           "Our school has worked since 2022. It is a state school of the Agency for Specialized Educational Institutions. It is a day school without a dormitory, and it has its own canteen.",
           "Maktabimiz 2022-yildan beri ishlaydi. U — Ixtisoslashtirilgan ta’lim muassasalari agentligi tasarrufidagi davlat maktabi. Bu kunduzgi maktab, yotoqxona yo‘q; o‘quvchilar uchun o‘z oshxonasi bor.",
           "Наша школа работает с 2022 года. Это государственная школа Агентства специализированных образовательных учреждений. Школа дневная, общежития нет; для учеников есть своя столовая."),
 "f_st": ("oqıwshı", "students", "o‘quvchi", "учеников"), "f_t": ("muǵallim", "teachers", "o‘qituvchi", "учителя"),
 "f_h": ("joqarı kategoriyalı muǵallim", "teachers of the highest category", "oliy toifali o‘qituvchi", "учителей высшей категории"),
 "f_l": ("oqıtıw tili", "language of teaching", "o‘qitish tili", "язык обучения"), "kaa": ("Qaraqalpaq", "Karakalpak", "Qoraqalpoq", "Каракалпакский"),
 "study": ("Neni oqıydı", "What students learn", "Nimani o‘qiydi", "Что изучают"),
 "study_p": ("Matematika, tábiyiy pánler hám inglis tiline kóp saat beriledi. Ayırım sabaqlar kishi toparlarda ótedi.", "Maths, science and English get the most hours. Some lessons are taught in small groups.", "Matematika, tabiiy fanlar va ingliz tiliga ko‘p soat beriladi. Ayrim darslar kichik guruhlarda o‘tadi.", "Больше всего часов — математика, естественные науки и английский. Часть уроков проходит в малых группах."),
 "base": ("5–6-klass: ulıwma tiykar", "Grades 5–6: common foundation", "5–6-sinf: umumiy poydevor", "5–6 классы: общая основа"),
 "mp": ("7–11-klass: matematika hám fizika", "Grades 7–11: maths and physics", "7–11-sinf: matematika va fizika", "7–11 классы: математика и физика"),
 "cb": ("7, 9 hám 10-klass: ximiya hám biologiya", "Grades 7, 9 and 10: chemistry and biology", "7, 9 va 10-sinf: kimyo va biologiya", "7, 9 и 10 классы: химия и биология"),
 "hw": ("háptesine saat", "hours a week", "haftasiga soat", "часов в неделю"), "upto": ("{n} ge shekem", "up to {n}", "{n} gacha", "до {n}"),
 "m": ("Matematika", "Maths", "Matematika", "Математика"), "en": ("Inglis tili", "English", "Ingliz tili", "Английский"), "ph": ("Fizika", "Physics", "Fizika", "Физика"),
 "ch": ("Ximiya", "Chemistry", "Kimyo", "Химия"), "bi": ("Biologiya", "Biology", "Biologiya", "Биология"),
 "tt": ("Sabaqlar: dúyshembi–juma, 9:00 den", "Lessons: Monday–Friday, from 9:00", "Darslar: dushanba–juma, 9:00 dan", "Уроки: понедельник–пятница, с 9:00"),
 "res": ("Nátiyjelerimiz", "Our results", "Natijalarimiz", "Наши результаты"),
 "r1": ("pitkeriwshilerimiz joqarı oqıw orınlarında oqıydı: {u}/{n} (2023–2026)", "of our graduates study at universities: {u} of {n} (2023–2026)", "bitiruvchilarimiz oliygohlarda o‘qiydi: {u}/{n} (2023–2026)", "наших выпускников учатся в вузах: {u} из {n} (2023–2026)"),
 "r2": ("oqıwshı sertifikatı, milliy hám xalıqaralıq", "student certificates, national and international", "o‘quvchi sertifikati, milliy va xalqaro", "сертификатов учеников, национальных и международных"),
 "r3": ("eń joqarı SAT nátiyjesi", "best SAT score", "eng yuqori SAT natijasi", "лучший результат SAT"), "r4": ("eń joqarı IELTS nátiyjesi", "best IELTS score", "eng yuqori IELTS natijasi", "лучший результат IELTS"),
 "grow": ("Sertifikatı bar pitkeriwshiler", "Graduates with a certificate", "Sertifikatli bitiruvchilar", "Выпускники с сертификатом"),
 "ielts": ("Mektebimiz — British Council menen birge islesetuǵın rásmiy IELTS dizimge alıw punkti.", "Our school is an official IELTS Registration Point in partnership with the British Council.", "Maktabimiz — British Council bilan hamkorlikdagi rasmiy IELTS ro‘yxatga olish nuqtasi.", "Наша школа — официальный пункт регистрации на IELTS в партнёрстве с British Council."),
 "next": ("Mektepten keyin", "After school", "Maktabdan keyin", "После школы"),
 "next_p": ("{k} túrli universitet hám institutqa pitkeriwshilerimiz kirdi. Eń kóp tańlanǵanları:", "Our graduates have entered {k} different universities and institutes. The most popular:", "Bitiruvchilarimiz {k} xil universitet va institutga kirgan. Eng ko‘p tanlanganlari:", "Наши выпускники поступили в {k} разных университетов и институтов. Чаще всего выбирают:"),
 "fld": ("Tańlaǵan baǵdarları", "Fields they chose", "Tanlagan yo‘nalishlari", "Выбранные направления"),
 "couns": ("Mektep másláhátshisi universitet tańlawda, IELTS hám SAT ta, shet elge arza beriwde járdem beredi.", "The school counsellor helps students choose a university, prepare for IELTS and SAT, and apply abroad.", "Maktab maslahatchisi universitet tanlashda, IELTS va SATda, chet elga ariza berishda yordam beradi.", "Школьный консультант помогает выбрать университет, подготовиться к IELTS и SAT и подать заявку за рубеж."),
 "life": ("Klublar hám mektep turmısı", "Clubs and school life", "To‘garaklar va maktab hayoti", "Клубы и школьная жизнь"),
 "part": ("Hámkarlarımız", "Our partners", "Hamkorlarimiz", "Наши партнёры"),
 "adm": ("Qabıllaw 2027", "Admission 2027", "Qabul 2027", "Приём 2027"),
 "a5": ("5-klass", "Grade 5", "5-sinf", "5 класс"), "a5s": ("anıq pánler", "exact sciences", "aniq fanlar", "точные науки"),
 "a7": ("7-klass", "Grade 7", "7-sinf", "7 класс"), "a7s": ("tábiyiy pánler", "natural sciences", "tabiiy fanlar", "естественные науки"),
 "s1": ("Onlayn arza", "Online application", "Onlayn ariza", "Онлайн-заявка"), "s1p": ("15-may – 4-iyun 2027, my.gov.uz yamasa ariza.piima.uz", "15 May – 4 June 2027, my.gov.uz or ariza.piima.uz", "15-may – 4-iyun 2027, my.gov.uz yoki ariza.piima.uz", "15 мая – 4 июня 2027, my.gov.uz или ariza.piima.uz"),
 "s2": ("Kiriw imtihanı", "Entrance exam", "Kirish imtihoni", "Вступительный экзамен"), "s2p": ("Jazba test, ádette iyun aqırı – iyul", "Written test, usually late June – July", "Yozma test, odatda iyun oxiri – iyul", "Письменный тест, обычно конец июня – июль"),
 "s3": ("Nátiyjeler", "Results", "Natijalar", "Результаты"), "s3p": ("Qabıl etilgenler mektepke hújjet tapsıradı", "Admitted students bring their documents to the school", "Qabul qilinganlar maktabga hujjat topshiradi", "Зачисленные сдают документы в школу"),
 "docs": ("Kerekli hújjetler", "Documents you need", "Kerakli hujjatlar", "Необходимые документы"),
 "hot": ("PIIMA isenim telefonı", "PIIMA hotline", "PIIMA ishonch telefoni", "Телефон доверия PIIMA"),
 "come": ("Mektepti kóriwge keliń", "Come and see the school", "Maktabni ko‘rishga keling", "Приходите посмотреть школу"),
 "come_p": ("Aldın qońıraw qılıń: qolaylı waqıttı kelisip alamız.", "Call us first and we will agree on a good time.", "Oldin qo‘ng‘iroq qiling: qulay vaqtni kelishib olamiz.", "Сначала позвоните: мы договоримся об удобном времени."),
 "off": ("Keńse: dúyshembi–shembi, 08:30–17:00", "Office: Monday–Saturday, 08:30–17:00", "Idora: dushanba–shanba, 08:30–17:00", "Канцелярия: понедельник–суббота, 08:30–17:00"),
 "q1": ("Qabıllaw beti", "Admission page", "Qabul sahifasi", "Страница приёма"), "q2": ("Telegram kanal", "Telegram channel", "Telegram kanal", "Telegram-канал"), "q3": ("Kartada", "On the map", "Xaritada", "На карте"),
 "c25": ("2025-jılǵı pitkeriwshiler, 11-B klass", "Graduates of 2025, class 11-B", "2025-yil bitiruvchilari, 11-B sinf", "Выпускники 2025 года, 11-Б класс"),
 "asof": ("Maǵlıwmatlar 2026-jıl dekabr jaǵdayına.", "Figures as of December 2026.", "Ma’lumotlar 2026-yil dekabr holatiga.", "Данные на декабрь 2026 года."),
}
assert (UP.ADM_OPEN, UP.ADM_CLOSE) == ("2027-05-15", "2027-06-04"), "the admission dates changed: correct s1p"
num = lambda x, i: f"{x:.1f}".replace(".", "." if i == 1 else ",")
CSS = """@page{size:148mm 210mm;margin:0}*{box-sizing:border-box;margin:0}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font:9.6pt/1.45 Inter,Arial,sans-serif;color:#13232b;background:#fff}
.p{width:148mm;height:210mm;position:relative;overflow:hidden;page-break-after:always;padding:13mm 12mm 14mm;display:flex;flex-direction:column;gap:4.5mm}.p:last-child{page-break-after:auto}
h1,h2,h3,.big{font-family:Unbounded,Inter,sans-serif;font-weight:700;line-height:1.14;letter-spacing:-.01em}h2{font-size:19pt;color:#0b4d63}h3{font-size:10pt;color:#0b4d63}
.orn{height:5mm;flex:none;background:#a3202e url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 20'%3E%3Cpath d='M20 2l12 8-12 8L8 10z' fill='%23f2b134'/%3E%3Cpath d='M20 6l6 4-6 4-6-4z' fill='%230b4d63'/%3E%3Cpath d='M0 4l6 6-6 6zM40 4l-6 6 6 6z' fill='%23f2b134'/%3E%3C/svg%3E") center/10mm 5mm repeat-x}
.no{position:absolute;left:12mm;right:12mm;bottom:6mm;display:flex;justify-content:space-between;font-size:7.4pt;color:#5a6b73}
img{display:block;width:100%;object-fit:cover}.r{border-radius:3.5mm}
.cv{padding:0;gap:0;background:#0b4d63;color:#fff}.cv>img{height:104mm;object-position:50% 40%}.cv .in{padding:9mm 12mm;display:flex;flex-direction:column;gap:4mm;flex:1}.cv h1{font-size:22pt}.cv .k{display:flex;align-items:center;gap:3mm;font-weight:600}.cv .k img{width:15mm;height:15mm;object-fit:contain}
.cv .w{font-size:12pt;color:#ffd47a;font-weight:600}.cv .b{margin-top:auto;display:flex;justify-content:space-between;align-items:end;font-size:9.6pt}.cv .b b{background:#f2b134;color:#13232b;padding:1.6mm 4mm;border-radius:9mm}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:3.5mm}.f{border-top:.7mm solid #0b7a8f;padding-top:2mm}.f .big{font-size:18pt;color:#0b4d63}.f.s .big{font-size:12.5pt;padding:1.4mm 0 1mm}.f p{font-size:8.8pt;color:#3b4d55;line-height:1.35}
.v{display:grid;grid-template-columns:1fr 1fr;gap:3mm 5mm}.v b{display:block;color:#a3202e}.v p{font-size:8.8pt;line-height:1.38}
.tr{border-radius:3.5mm;background:#eef6f8;padding:4mm 5mm;display:grid;gap:2mm}.tr.o{background:#fdf5e2}.tr.n{background:#e9f5ee}.br{display:grid;grid-template-columns:25mm 1fr 19mm;gap:2.5mm;align-items:center;font-size:8.8pt}.br i{height:3mm;border-radius:2mm;background:linear-gradient(90deg,var(--c) var(--w),#fff 0)}.br b{text-align:right;white-space:nowrap}
.hero{background:#0b4d63;color:#fff;border-radius:4.500mm;padding:6mm 7mm;display:grid;grid-template-columns:auto 1fr;gap:6mm;align-items:center}.hero .big{font-size:33pt;color:#ffd47a}.hero p{font-size:10pt}
.ch{display:grid;grid-template-columns:repeat(4,1fr);gap:4mm;height:38mm;align-items:end}.ch div{display:flex;flex-direction:column;justify-content:end;align-items:center;gap:1mm;height:100%;font-size:8.4pt}.ch i{width:100%;background:#0b7a8f;border-radius:2mm 2mm 0 0;min-height:.6mm}.ch b{font-size:11pt;color:#0b4d63}
.note{border-left:1.2mm solid #f2b134;padding:1mm 0 1mm 4mm;font-size:9.4pt}
.u{list-style:none;padding:0}.u li{display:flex;justify-content:space-between;gap:4mm;padding:1.5mm 0;border-bottom:.25mm solid #d5e1e5;font-size:9.4pt;line-height:1.3}.u b{font-family:Unbounded;color:#0b4d63}
.fl{display:grid;gap:1.500mm}.fl .br{grid-template-columns:62mm 1fr 8mm}.fl .br i{width:var(--w);background:var(--c)}
.cl{display:grid;grid-template-columns:1fr 1fr;gap:2.5mm 5mm}.cl div{border-left:1.2mm solid var(--c);padding-left:3mm}.cl b{display:block;font-size:9.6pt}.cl p{font-size:8.3pt;line-height:1.35;color:#3b4d55}
.ph{display:grid;grid-template-columns:1fr 1fr;gap:3mm;flex:1;min-height:0}.ph figure{position:relative;min-height:0;overflow:hidden;border-radius:3.500mm}.ph img{position:absolute;inset:0;height:100%}.ph figcaption{position:absolute;left:0;right:0;bottom:0;padding:7mm 3mm 2mm;color:#fff;font-size:7.8pt;line-height:1.3;background:linear-gradient(transparent,rgba(5,25,33,.86))}
.en{display:grid;grid-template-columns:1fr 1fr;gap:3.500mm}.en>div{border-radius:3.500mm;padding:4.500mm 5mm;background:#0b4d63;color:#fff}.en>div+div{background:#17663f}.en .big{font-size:16pt}
.st{display:grid;gap:3mm}.st div{display:grid;grid-template-columns:10mm 1fr;gap:3.500mm;align-items:center}.st i{font:700 12pt Unbounded;width:10mm;height:10mm;border-radius:50%;background:#f2b134;display:grid;place-items:center}.st b{display:block}.st p{font-size:9.2pt;line-height:1.35}
.do{columns:2;column-gap:6mm;padding-left:4.500mm;font-size:9.2pt}.do li{break-inside:avoid;margin-bottom:1.500mm}
.end{background:#0b4d63;color:#fff;padding:0;gap:0}.end>img{height:66mm}.end .in{padding:8mm 12mm 8mm;flex:1;display:flex;flex-direction:column;gap:4.500mm}.end h2{color:#fff}.end a{color:#fff;text-decoration:none}.end .big{font-size:17pt;color:#ffd47a}.qr{display:grid;grid-template-columns:repeat(3,1fr);gap:5mm}.qr div{text-align:center;font-size:8.4pt;font-weight:600}.qr svg{display:block;width:100%;height:auto;background:#fff;border-radius:2.500mm;margin-bottom:1.500mm}
.pt{display:grid;grid-template-columns:repeat(3,1fr);gap:1.500mm 4mm;font-size:8.4pt;font-weight:600;color:#3b4d55;line-height:1.3}"""


def pages(i):
    t = lambda k: W[k][i]
    img = lambda n: f"{ROOT}/photos/gallery/events/{n}.jpg"
    allp = [x for v in G.PLACED.values() for x in v]; uni = [k for k, _ in allp if G.INST[k][5] != "college"]; n = sum(c for _, c in G.YEARS)
    top = collections.Counter(uni).most_common(6); fl = collections.Counter(f for _, f in allp).most_common(7); mx = fl[0][1]
    foot = lambda k: f'<div class="no"><span>{e(t("name"))}</span><span>kegeyliqm.uz · {k}</span></div>'
    bar = lambda k, h, c, up=False: f'<div class="br"><span>{t(k)}</span><i style="--c:{c};--w:{h / 7 * 100:.0f}%"></i><b>{t("upto").format(n=h) if up else h}</b></div>'
    fact = lambda b, s, c="": f'<div class="f {c}"><div class="big">{b}</div><p>{s}</p></div>'
    fig = lambda f: f'<figure><img src="file://{img(f)}"><figcaption>{e(CAP[f][i])}</figcaption></figure>'
    P = [f'''<section class="p cv"><img src="file://{img("campus-front")}"><div class="orn"></div><div class="in"><div class="k"><img src="file://{ROOT}/files/logo/kegeyli-logo-white-512.png"><span>{t("for")}<br>{YEAR}</span></div>
      <h1>{t("name")}</h1><div class="w">{t("what")}</div><div class="b"><span>{t("g511")}<br>kegeyliqm.uz</span><b>{t("free")}</b></div></div></section>''',
     f'''<section class="p"><h2>{t("about")}</h2><p>{t("intro")}</p><div class="ph" style="grid-template-columns:1fr"><figure><img src="file://{img("campus-entrance-hall")}"></figure></div><div class="g2">{fact(sum(PD.ENROLMENT.values()), t("f_st") + ", " + t("g511"))}{fact(len(TEACHERS), t("f_t"))}{fact(sum(x[2] == "high" for x in TEACHERS), t("f_h"))}{fact(t("kaa"), t("f_l"), "s")}</div>
      <div class="v">{"".join(f"<div><b>{v[0][i]}</b><p>{v[1][i]}</p></div>" for v in VALUES)}</div>{foot(2)}</section>''',
     f'''<section class="p"><h2>{t("study")}</h2><p>{t("study_p")}</p><div class="tr"><h3>{t("base")}</h3>{bar("m", 7, "#0b5f78")}{bar("en", 5, "#7c3aed")}</div><div class="tr o"><h3>{t("mp")}</h3>{bar("m", 7, "#0b5f78")}{bar("ph", 5, "#b45309", 1)}{bar("en", 4, "#7c3aed")}</div>
      <div class="tr n"><h3>{t("cb")}</h3>{bar("ch", 6, "#17663f", 1)}{bar("bi", 5, "#4d7c0f", 1)}{bar("m", 5, "#0b5f78")}</div><p style="font-size:8.4pt;color:#5a6b73">{t("hw")[0].upper() + t("hw")[1:]}. {t("tt")}.</p><div class="ph" style="grid-template-columns:1fr">{fig("trip-youth-centre")}</div>{foot(3)}</section>''',
     f'''<section class="p"><h2>{t("res")}</h2><div class="hero"><div class="big">{num(len(uni) / n * 100, i)}%</div><p>{t("r1").format(u=len(uni), n=n)}</p></div><div class="g2" style="grid-template-columns:1.3fr 1fr 1fr">{fact(CC.TOTAL, t("r2"))}{fact(max(s["total"] for s in A.SAT), t("r3"))}{fact(num(max(r[6] for r in A.IELTS), i), t("r4"))}</div>
      <h3>{t("grow")}</h3><div class="ch">{"".join(f'<div><b>{G.CERTS[y]["with_"] / c * 100:.0f}%</b><i style="height:{G.CERTS[y]["with_"] / c * 100 * .78:.0f}%"></i>{y[-4:]}</div>' for y, c in G.YEARS)}</div><p class="note">{t("ielts")}</p><div class="ph" style="grid-template-columns:1fr">{fig("hakim-cup-winners")}</div>{foot(4)}</section>''',
     f'''<section class="p"><h2>{t("next")}</h2><p>{t("next_p").format(k=len(set(uni)))}</p><ul class="u">{"".join(f"<li><span>{e(G.INST[k][i])}</span><b>{c}</b></li>" for k, c in top)}</ul><h3>{t("fld")}</h3>
      <div class="fl">{"".join(f'<div class="br"><span>{G.FIELD[f][i]}</span><i style="--c:{G.FIELD[f][4]};--w:{c / mx * 100:.0f}%"></i><b>{c}</b></div>' for f, c in fl)}</div><p class="note">{t("couns")}</p><div class="ph" style="grid-template-columns:1fr"><figure><img style="object-position:50% 32%" src="file://{ROOT}/photos/classes/2025-11b-1.jpg"><figcaption>{t("c25")}</figcaption></figure></div>{foot(5)}</section>''',
     f'''<section class="p"><h2>{t("life")}</h2><div class="cl">{"".join(f'<div style="--c:{c["colour"]}"><b>{c["name"][i]}</b><p>{c["tag"][i]}</p></div>' for c in CL.CLUBS)}</div><div class="ph">{"".join(map(fig, ("navruz-girls-costumes", "trip-savitsky-museum", "karakalpak-language-day-dance", "trip-presidential-school")))}</div>
      <h3>{t("part")}</h3><div class="pt">{"".join(f"<span>{e(PT.shown(p, i))}</span>" for p in PT.PARTNERS)}</div>{foot(6)}</section>''',
     f'''<section class="p"><h2>{t("adm")}</h2><div class="en"><div><div class="big">{t("a5")}</div>{t("a5s")}</div><div><div class="big">{t("a7")}</div>{t("a7s")}</div></div><div class="st">{"".join(f"<div><i>{k}</i><span><b>{t(f's{k}')}</b><p>{t(f's{k}p')}</p></span></div>" for k in (1, 2, 3))}</div>
      <p class="note"><b>{t("free")}.</b></p><h3>{t("docs")}</h3><ul class="do">{"".join(f"<li>{d}</li>" for d in TX[LG[i]]["docs"])}</ul><p>{t("hot")}: <b>+998 71 207 40 48</b></p><div class="ph" style="grid-template-columns:1fr">{fig("morning-assembly-students")}</div>{foot(7)}</section>''',
     f'''<section class="p end"><img src="file://{img("navruz-audience")}"><div class="orn"></div><div class="in"><h2>{t("come")}</h2><p>{t("come_p")}</p><div class="big"><a href="tel:{PHONE.replace(" ", "")}">{PHONE}</a></div><p>{TX[LG[i]]["addr_full"]}<br>{t("off")}<br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <div class="qr" style="margin-top:auto">{"".join(f'<div><span data-q="{u}"></span>{t(k)}</div>' for k, u in (("q1", "https://kegeyliqm.uz/" + ("" if i == 0 else LG[i] + "/") + "admission/"), ("q2", "https://" + TG), ("q3", MAP)))}</div><p style="font-size:7.6pt;opacity:.85">{t("asof")} kegeyliqm.uz</p></div></section>''']
    return "".join(P)


CAP = {}
def _find(o):
    if isinstance(o, dict):
        k = next((v for v in o.values() if isinstance(v, str) and os.path.basename(v).split(".")[0] in NEED), None); c = next((v for v in o.values() if isinstance(v, tuple) and len(v) == 4), None)
        if k and c: CAP[os.path.basename(k).split(".")[0]] = c
        for v in o.values(): _find(v)
    elif isinstance(o, (list, tuple)):
        for v in o: _find(v)
NEED = {"trip-youth-centre", "hakim-cup-winners", "navruz-girls-costumes", "trip-savitsky-museum", "karakalpak-language-day-dance", "trip-presidential-school", "morning-assembly-students"}
for _k in dir(GA):
    if _k.isupper(): _find(getattr(GA, _k))
assert NEED <= set(CAP), NEED - set(CAP)

if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); bad = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for i, lg in enumerate(LG):
            f = os.path.join(out, f"_{lg}.html")
            open(f, "w", encoding="utf-8").write(f'<!doctype html><html lang="{lg}"><meta charset="utf-8"><title>{W["name"][i]} {YEAR}</title><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Unbounded:wght@600;700&family=Inter:wght@400;600;700&display=block&subset=cyrillic,latin-ext"><style>{CSS}</style>{pages(i)}<script>{open(ROOT + "/portal/qr.js", encoding="utf-8").read()};document.querySelectorAll("[data-q]").forEach(s=>s.innerHTML=QR.svg(s.dataset.q,{{border:2}}))</script></html>')
            g = b.new_page(); g.goto("file://" + f); g.evaluate("document.fonts.ready"); g.emulate_media(media="print")
            bad += g.evaluate("""l=>{const o=[];document.querySelectorAll('.p').forEach((p,k)=>{if(p.scrollHeight>p.clientHeight+1||p.scrollWidth>p.clientWidth+1)o.push([l,k+1,'over',p.scrollHeight-p.clientHeight]);p.querySelectorAll('.ph').forEach(x=>x.clientHeight<90&&o.push([l,k+1,'photo small',x.clientHeight]));
              const nb=p.querySelector('.no');if(nb){const y=nb.getBoundingClientRect().top;[...p.children].forEach(c=>c!==nb&&c.getBoundingClientRect().bottom>y+1&&o.push([l,k+1,'on footer',c.className]))}p.querySelectorAll('.big,h1,h2,h3,b').forEach(x=>x.scrollWidth>x.clientWidth+1&&x.clientWidth&&o.push([l,k+1,'cut',x.textContent]))});
              if(!document.fonts.check('700 12px Unbounded')||![...document.images].every(m=>m.naturalWidth))o.push([l,'font or picture missing']);return o}""", lg)
            g.pdf(path=os.path.join(out, f"kegeyli-booklet-{lg}.pdf"), prefer_css_page_size=True, print_background=True); g.close(); os.remove(f)
        b.close()
    print("problems:", bad or "none")
