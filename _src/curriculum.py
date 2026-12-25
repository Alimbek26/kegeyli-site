# Curriculum page (curriculum/): what every class studies and for how many hours a week.
# Everything is computed from the timetable (timetable.json, plus the Monday "Kelajak soati" added in build.py),
# so a new timetable updates this page by itself. Term dates come from schoolcal.py.
import html as _html, json
import tprofile as TP
import results as RS
import schoolcal as CAL
from teachers import TEACHERS

SUB = "curriculum/"
L = lambda a, b, c, d: (a, b, c, d)
LANGS = ("kaa", "en", "uz", "ru")
esc = _html.escape
NAME = L("Oqıw rejesi", "Curriculum", "O‘quv reja", "Учебный план")
DESC = L("Kegeyli rayonı qánigelestirilgen mektebiniń oqıw rejesi: 5–11-klasslarda qaysı pánler hám háptesine neshe saat oqıtıladı, eki baǵdar, kishi toparlar hám muǵallimler.",
         "The curriculum of Kegeyli District Specialized School: which subjects each class in grades 5–11 studies and for how many hours a week, our two tracks, small groups and teachers.",
         "Kegeyli tumani ixtisoslashtirilgan maktabi o‘quv rejasi: 5–11-sinflarda qaysi fanlar va haftasiga necha soat o‘qitiladi, ikki yo‘nalish, kichik guruhlar va o‘qituvchilar.",
         "Учебный план Кегейлийской районной специализированной школы: какие предметы и сколько часов в неделю изучает каждый класс 5–11, два профиля, малые группы и учителя.")

CATS = [  # key, names, colour, timetable subjects
 ("lang", L("Tiller", "Languages", "Tillar", "Языки"), "#7c3aed", ["Ana til", "Ozbek til", "Russ til", "Inglis til"]),
 ("math", L("Matematika hám IT", "Maths & IT", "Matematika va IT", "Математика и IT"), "#0b5f78", ["Matematika", "Informatika"]),
 ("sci", L("Tábiyiy pánler", "Sciences", "Tabiiy fanlar", "Естественные науки"), "#15803d", ["Fizika", "Ximiya", "Biologiya", "Geografiya"]),
 ("hum", L("Tariyx hám tárbiya", "History & character", "Tarix va tarbiya", "История и воспитание"), "#b45309", ["Tariyx", "Tarbiya", "Kelajak soati", "JSHSHT"]),
 ("act", L("Óner, sport hám texnologiya", "Arts, PE & technology", "San’at, sport va texnologiya", "Искусство, спорт и технология"), "#db2777", ["ART", "Dene tarbiya", "Texnologiya"]),
]
CAT_OF = {s: k for k, _, _, ss in CATS for s in ss}
ORDER = [s for _, _, _, ss in CATS for s in ss]
TRACKS = {
 "base": (L("Ulıwma tiykar", "Common foundation", "Umumiy poydevor", "Общая база"), "#7c3aed",
          L("5–6-klasslarda barlıq oqıwshılar bir baǵdarda oqıydı: matematika — háptesine {m} saat, inglis tili — {e} saat.",
            "In grades 5–6 everyone follows one programme: {m} hours of maths and {e} hours of English a week.",
            "5–6-sinflarda barcha o‘quvchilar bitta dastur bo‘yicha o‘qiydi: haftasiga {m} soat matematika va {e} soat ingliz tili.",
            "В 5–6 классах все учатся по одной программе: {m} ч математики и {e} ч английского в неделю.")),
 "exact": (L("Anıq pánler baǵdarı", "Maths & Physics track", "Aniq fanlar yo‘nalishi", "Физико-математический профиль"), "#0b5f78",
           L("Matematika — háptesine {m} saatqa shekem, fizika — {p} saatqa shekem.",
             "Up to {m} hours of maths and {p} hours of physics a week.",
             "Haftasiga {m} soatgacha matematika va {p} soatgacha fizika.",
             "До {m} ч математики и до {p} ч физики в неделю.")),
 "bio": (L("Tábiyiy pánler baǵdarı", "Chemistry & Biology track", "Tabiiy fanlar yo‘nalishi", "Химико-биологический профиль"), "#15803d",
         L("Ximiya — háptesine {x} saatqa shekem, biologiya — {b} saatqa shekem, matematika — {m} saat.",
           "Up to {x} hours of chemistry and {b} hours of biology a week, plus {m} hours of maths.",
           "Haftasiga {x} soatgacha kimyo, {b} soatgacha biologiya va {m} soat matematika.",
           "До {x} ч химии и до {b} ч биологии в неделю, плюс {m} ч математики.")),
}
T = {
 "lead": L("Bul bette hár bir klass qaysı pánlerdi hám háptesine neshe saat oqıytuǵını kórsetilgen. Barlıq maǵlıwmatlar sabaq kestesinen avtomat túrde alınadı.",
           "See what every class studies and for how many hours a week. All figures come straight from the timetable, so they are always up to date.",
           "Har bir sinf qaysi fanlarni va haftasiga necha soat o‘qishini ko‘ring. Barcha raqamlar dars jadvalidan avtomatik olinadi.",
           "Что изучает каждый класс и сколько часов в неделю. Все цифры берутся прямо из расписания и всегда актуальны."),
 "k_subj": L("pán", "subjects", "ta fan", "предметов"),
 "k_week": L("sabaq háptesine", "lessons a week", "dars haftasiga", "уроков в неделю"),
 "k_stem": L("waqıttıń bólegi — matematika, IT hám tábiyiy pánler", "of lesson time is maths, IT and science", "vaqtning ulushi — matematika, IT va tabiiy fanlar", "времени — математика, IT и естественные науки"),
 "k_math": L("saat matematika háptesine", "hours of maths a week", "soat matematika haftasiga", "ч математики в неделю"),
 "k_split": L("pán kishi toparlarda", "subjects taught in small groups", "ta fan kichik guruhlarda", "предметов в малых группах"),
 "k_len": L("minutlıq sabaq", "minute lessons", "daqiqalik dars", "минут — урок"),
 "tr_h": L("Baǵdarlar", "Our tracks", "Yo‘nalishlar", "Профили"),
 "tr_p": L("7-klasstan baslap ayırım klasslar tábiyiy pánlerge qánigelesedi.", "From grade 7, some classes specialise in chemistry and biology.", "7-sinfdan boshlab ayrim sinflar tabiiy fanlarga ixtisoslashadi.", "С 7 класса часть классов углублённо изучает химию и биологию."),
 "ex_h": L("Klass boyınsha oqıw rejesi", "Explore a class", "Sinf bo‘yicha o‘quv reja", "Учебный план класса"),
 "ex_p": L("Klasstı tańlań — onıń háptelik rejesin, muǵallimlerin hám basqa klass penen salıstırıwdı kóresiz.", "Pick a class to see its weekly plan and teachers, and compare it with another class.", "Sinfni tanlang — uning haftalik rejasi, o‘qituvchilari va boshqa sinf bilan solishtirishni ko‘rasiz.", "Выберите класс — увидите его недельный план, учителей и сравнение с другим классом."),
 "grade": L("{g}-klass", "Grade {g}", "{g}-sinf", "{g} класс"),
 "cmp": L("Salıstırıw", "Compare with", "Solishtirish", "Сравнить с"),
 "none": L("— joq —", "— none —", "— yo‘q —", "— нет —"),
 "total": L("háptesine sabaq", "lessons a week", "haftasiga dars", "уроков в неделю"),
 "h": L("saat", "h", "soat", "ч"),
 "hw": L("saat/hápte", "h/week", "soat/hafta", "ч/нед"),
 "split": L("2 topar", "2 groups", "2 guruh", "2 группы"),
 "split_t": L("Klass eki toparǵa bólinip oqıydı", "The class is split into two groups", "Sinf ikki guruhga bo‘linib o‘qiydi", "Класс делится на две группы"),
 "new": L("jańa", "new", "yangi", "новый"),
 "new_t": L("Bul pán usı klassta baslanadı", "This subject starts in this grade", "Bu fan shu sinfda boshlanadi", "Предмет начинается в этом классе"),
 "last": L("sońǵı jıl", "last year", "oxirgi yil", "последний год"),
 "days": L("Kúnlerge bólistiriliwi", "Lessons per day", "Kunlar bo‘yicha", "Уроков по дням"),
 "dn": L(("Du", "Se", "Sá", "Pi", "Ju", "Sh"), ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat"), ("Du", "Se", "Chor", "Pay", "Ju", "Sha"), ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб")),
 "open_tt": L("Sabaq keste", "Timetable", "Dars jadvali", "Расписание"),
 "open_cls": L("Klass beti", "Class page", "Sinf sahifasi", "Страница класса"),
 "map_h": L("Oqıw rejesi kartası", "Curriculum map", "O‘quv reja xaritasi", "Карта учебного плана"),
 "map_p": L("Hár bir kletka — háptesine saat. Klass atına basıń — sol klasstıń rejesi ashıladı.", "Each cell shows hours a week. Tap a class to open its plan above.", "Har bir katak — haftasiga soat. Sinf nomini bosing — uning rejasi ochiladi.", "В каждой клетке — часов в неделю. Нажмите на класс, чтобы открыть его план."),
 "subj": L("Pán", "Subject", "Fan", "Предмет"),
 "sum": L("Jámi", "Total", "Jami", "Всего"),
 "jr_h": L("5-klasstan 11-klassqa shekem", "From grade 5 to grade 11", "5-sinfdan 11-sinfgacha", "С 5 по 11 класс"),
 "jr_p": L("Qaysı pánler qashan baslanadı hám juwmaqlanadı.", "When each subject starts and ends.", "Qaysi fanlar qachon boshlanadi va tugaydi.", "Когда начинается и заканчивается каждый предмет."),
 "starts": L("Baslanadı", "Starts", "Boshlanadi", "Начинается"),
 "ends": L("Juwmaqlanadı", "Last year of", "Tugaydi", "Последний год"),
 "classes": L("klass", "classes", "sinf", "классы"),
 "lpw": L("sabaq/hápte", "lessons/week", "dars/hafta", "уроков/нед"),
 "sj_h": L("Pánler", "Subjects", "Fanlar", "Предметы"),
 "sj_p": L("Hár bir pán: qaysı klasslarda, neshe saat hám kim sabaq beredi.", "Every subject: which grades, how many hours and who teaches it.", "Har bir fan: qaysi sinflarda, necha soat va kim dars beradi.", "Каждый предмет: в каких классах, сколько часов и кто ведёт."),
 "all": L("Barlıǵı", "All", "Barchasi", "Все"),
 "search": L("Pándi izlew", "Search subjects", "Fanni qidirish", "Поиск предмета"),
 "nf": L("Hesh nárse tabılmadı.", "Nothing found.", "Hech narsa topilmadi.", "Ничего не найдено."),
 "grades": L("{a}–{b}-klasslar", "Grades {a}–{b}", "{a}–{b}-sinflar", "{a}–{b} классы"),
 "grade1": L("{a}-klass", "Grade {a}", "{a}-sinf", "{a} класс"),
 "perweek": L("saat háptesine (barlıq klasslarda)", "hours a week across the school", "soat haftasiga (barcha sinflarda)", "часов в неделю по школе"),
 "groups_in": L("Kishi toparlarda: {c}", "Small groups in: {c}", "Kichik guruhlarda: {c}", "Малые группы: {c}"),
 "groups_all": L("Barlıq klasslarda eki toparǵa bólinip oqıtıladı", "Taught in two groups in every class", "Barcha sinflarda ikki guruhga bo‘linib o‘qitiladi", "Во всех классах — в двух группах"),
 "teachers": L("Muǵallimler", "Teachers", "O‘qituvchilar", "Учителя"),
 "byg": L("Klasslar boyınsha saat (eń kóp)", "Hours by grade (max)", "Sinflar bo‘yicha soat (eng ko‘p)", "Часы по классам (макс.)"),
 "yr_h": L("Oqıw jılı hám bahalaw", "School year and assessment", "O‘quv yili va baholash", "Учебный год и оценивание"),
 "now": L("házir", "now", "hozir", "сейчас"),
 "cal": L("Tolıq kalendar", "Full calendar", "To‘liq kalendar", "Полный календарь"),
 "as": [
   (L("5 ballıq baha", "5-point grades", "5 ballik baho", "5-балльная система"), L("Sabaqlarda bilim 5 ballıq sistemada bahalanadı; hár sherek aqırında sherek bahası qoyıladı.", "Classwork is graded on a 5-point scale, with a final grade at the end of each term.", "Darslarda bilim 5 ballik tizimda baholanadi; har chorak oxirida chorak bahosi qo‘yiladi.", "Знания оцениваются по 5-балльной системе, в конце четверти выставляется итоговая оценка."), None, "#0b5f78"),
   (L("CHSB testleri", "CHSB tests", "CHSB testlari", "Тесты CHSB"), L("Hár sherekte barlıq pánler boyınsha test. Nátiyjeler klass hám oqıwshı betlerinde.", "A test in every subject each term. Results are on the class and student pages.", "Har chorakda barcha fanlar bo‘yicha test. Natijalar sinf va o‘quvchi sahifalarida.", "Тест по всем предметам каждую четверть. Результаты — на страницах классов и учеников."), "results/", "#7c3aed"),
   (L("Olimpiadalar", "Olympiads", "Olimpiadalar", "Олимпиады"), L("Pán olimpiadalarınıń rayon, wálayat hám respublika basqıshları.", "District, regional and national subject olympiads.", "Fan olimpiadalarining tuman, viloyat va respublika bosqichlari.", "Районный, областной и республиканский этапы предметных олимпиад."), "achievements/olympiads/", "#d4a017"),
   (L("SAT hám IELTS", "SAT and IELTS", "SAT va IELTS", "SAT и IELTS"), L("Xalıqaralıq imtixanlarǵa tayarlıq: SAT klubı hám IELTS.", "Preparation for international exams: the SAT club and IELTS.", "Xalqaro imtihonlarga tayyorlov: SAT klubi va IELTS.", "Подготовка к международным экзаменам: SAT-клуб и IELTS."), "clubs/sat-club/", "#2f8f5b"),
 ],
 "src": L("Maǵlıwmat: sabaq keste, {d} jaǵdayına. Bir saat — 45 minutlıq bir sabaq.", "Source: the timetable as of {d}. One hour = one 45-minute lesson.", "Manba: dars jadvali, {d} holatiga. Bir soat — 45 daqiqalik bitta dars.", "Источник: расписание на {d}. Один час — один урок 45 минут."),
 "home_btn": L("Tolıq oqıw rejesi", "Full curriculum", "To‘liq o‘quv reja", "Полный учебный план"),
}
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat"]


def _ini(n):
    p = n.split()
    return (p[0][:1] + (p[1][:1] if len(p) > 1 else "")).upper()


def data(tt, M):
    """Per class: hours per subject, split groups, teachers, lessons per day, track."""
    C = {}
    for c, days in tt["classes"].items():
        g = int(c.split("-")[0]); h = {}; sp = set(); te = {}; pd = []
        for d in DAYS:
            ls = days.get(d, {})
            if d == "sat" and not ls:
                continue
            pd.append(len(ls))
            for p, xs in ls.items():
                ss = {s for s, _ in xs}
                for s in ss:
                    h[s] = h.get(s, 0) + 1 / len(ss)
                    if sum(1 for s2, _ in xs if s2 == s) > 1:
                        sp.add(s)
                for s, t in xs:
                    if t in M:
                        te.setdefault(s, [])
                        if M[t] not in te[s]:
                            te[s].append(M[t])
        h = {s: round(v, 1) for s, v in h.items()}
        if g < 7:
            tr = "base"
        else:
            tr = "bio" if h.get("Ximiya", 0) + h.get("Biologiya", 0) > h.get("Matematika", 0) + h.get("Fizika", 0) else "exact"
        C[c] = {"g": g, "h": h, "sp": sp, "te": te, "pd": pd, "tot": round(sum(h.values())), "tr": tr}
    return C


def _fmt(v):
    return str(int(v)) if float(v).is_integer() else f"{v:.1f}"


def kpis(C):
    subs = {s for x in C.values() for s in x["h"]}
    tots = [x["tot"] for x in C.values()]
    allh = sum(x["tot"] for x in C.values())
    stem = sum(v for x in C.values() for s, v in x["h"].items() if CAT_OF.get(s) in ("math", "sci"))
    sp = {s for x in C.values() for s in x["sp"]}
    mx = max(x["h"].get("Matematika", 0) for x in C.values())
    return {"subj": len(subs), "lo": min(tots), "hi": max(tots), "stem": round(100 * stem / allh), "split": len(sp), "math": mx}


def body(lang, h, up, tt, M, TT_SUBJ, TT_ICON, svg):
    i = LANGS.index(lang); C = data(tt, M); K = kpis(C)
    cls = sorted(C, key=lambda c: (C[c]["g"], c))
    grades = sorted({C[c]["g"] for c in C})
    sname = lambda s: TT_SUBJ[s][i] if s in TT_SUBJ else s
    scol = lambda s: TT_SUBJ[s][4] if s in TT_SUBJ else "#475569"
    sico = lambda s, w=20: svg(TT_ICON.get(s, '<circle cx="12" cy="12" r="8"/>'), w)
    subs = [s for s in ORDER if any(s in C[c]["h"] for c in C)] + sorted({s for c in C for s in C[c]["h"]} - set(ORDER))
    first = {s: min(C[c]["g"] for c in C if s in C[c]["h"]) for s in subs}
    lastg = {s: max(C[c]["g"] for c in C if s in C[c]["h"]) for s in subs}
    trk = {g: {C[c]["tr"] for c in C if C[c]["g"] == g} for g in grades}
    def _obs(s, g, nb):   # is the absence of s in the neighbouring grade nb meaningful for every track that has s in grade g?
        if nb not in trk:
            return False
        ts = {C[c]["tr"] for c in C if C[c]["g"] == g and s in C[c]["h"]}
        return all(t in trk[nb] or "base" in trk[nb] for t in ts)
    first = {s: (g if g != grades[0] and _obs(s, g, g - 1) else 0) for s, g in first.items()}
    lastg = {s: (g if g != grades[-1] and _obs(s, g, g + 1) else 0) for s, g in lastg.items()}
    catname = {k: n[i] for k, n, _, _ in CATS}; catcol = {k: col for k, _, col, _ in CATS}

    # ---- KPIs
    ic = {
     "subj": '<path d="M4 19V5a2 2 0 0 1 2-2h12v16H6a2 2 0 0 0-2 2zm0 0a2 2 0 0 0 2 2h12"/>',
     "week": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
     "stem": '<path d="M9 3h6M10 3v6L4.500 19a1.500 1.500 0 0 0 1.300 2.200h12.400a1.500 1.500 0 0 0 1.300-2.200L14 9V3"/><path d="M7.500 15h9"/>',
     "math": '<path d="M5 8h6M8 5v6M14 5.500l5 5M19 5.500l-5 5M5 18h6M14 18h5"/>',
     "split": '<circle cx="8" cy="8" r="3"/><circle cx="16" cy="8" r="3"/><path d="M3 20c0-3 2.200-5 5-5s5 2 5 5M11 20c0-3 2.200-5 5-5s5 2 5 5"/>',
    }
    tiles = [("subj", K["subj"], T["k_subj"][i], "#0b5f78"), ("week", f'{K["lo"]}–{K["hi"]}', T["k_week"][i], "#2a7fd1"),
             ("stem", f'{K["stem"]}%', T["k_stem"][i], "#15803d"), ("math", _fmt(K["math"]), T["k_math"][i], "#7c3aed"),
             ("split", K["split"], T["k_split"][i], "#d97706")]
    kp = '<div class="cuk">' + "".join(f'<div style="--ac:{c_}"><span class="aci">{svg(ic[k], 20)}</span><b>{v}</b><span>{l}</span></div>' for k, v, l, c_ in tiles) + '</div>'

    # ---- tracks
    def mxs(cl, s):
        return _fmt(max([C[c]["h"].get(s, 0) for c in cl] or [0]))
    trs = ""
    for k in ("base", "exact", "bio"):
        cl = [c for c in cls if C[c]["tr"] == k]
        if not cl:
            continue
        nm, col, tx = TRACKS[k]
        txt = tx[i].format(m=mxs(cl, "Matematika"), e=mxs(cl, "Inglis til"), p=mxs(cl, "Fizika"), x=mxs(cl, "Ximiya"), b=mxs(cl, "Biologiya"))
        key = {"base": ["Matematika", "Inglis til"], "exact": ["Matematika", "Fizika"], "bio": ["Ximiya", "Biologiya"]}[k]
        ics = "".join(f'<span class="cutri" style="--ac:{scol(s)}">{sico(s, 18)}</span>' for s in key)
        chips = "".join(f'<button type="button" class="cuchip" data-go="{c}">{c}</button>' for c in cl)
        trs += f'<article class="cutr" style="--ac:{col}"><div class="cutrh">{ics}<h3>{nm[i]}</h3></div><p>{txt}</p><div class="cuchips">{chips}</div></article>'
    tracks = f'<section class="cusec"><h2>{T["tr_h"][i]}</h2><p class="cusub">{T["tr_p"][i]}</p><div class="cutrs">{trs}</div></section>'

    # ---- explorer (rendered by JS from data)
    tdata = {}
    for c in cls:
        for s, js in C[c]["te"].items():
            for j in js:
                if j not in tdata:
                    nm = TP.name(j, lang); im = TP.small(TEACHERS[j][0], up, "", "")
                    src = im.split('src="')[1].split('"')[0] if im else ""
                    tdata[j] = [nm, h(TP.sub_of(j)), src, _ini(nm)]
    D = {"c": {c: {"g": C[c]["g"], "tot": C[c]["tot"], "tr": C[c]["tr"], "pd": C[c]["pd"],
                   "s": [[s, C[c]["h"][s], 1 if s in C[c]["sp"] else 0, C[c]["te"].get(s, [])] for s in sorted(C[c]["h"], key=lambda s: (-C[c]["h"][s], subs.index(s)))],
                   "tt": h("timetable/") + "#" + c, "cp": h(f"classes/{c.lower()}/")} for c in cls},
         "S": {s: [sname(s), scol(s), CAT_OF.get(s, "hum"), first[s], lastg[s], sico(s, 18)] for s in subs},
         "cat": [[k, n[i], col] for k, n, col, _ in CATS], "T": {str(j): v for j, v in tdata.items()},
         "t": {k: T[k][i] for k in ("h", "hw", "split", "split_t", "new", "new_t", "last", "total", "days", "open_tt", "open_cls", "none", "cmp", "grade")},
         "dn": list(T["dn"][i]), "tn": {k: v[0][i] for k, v in TRACKS.items()}, "tc": {k: v[1] for k, v in TRACKS.items()},
         "gc": {str(g): RS.gcol(g) for g in grades}}
    DJ = json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    gtabs = "".join(f'<button type="button" role="tab" class="cugt" data-g="{g}" style="--ac:{RS.gcol(g)}">{T["grade"][i].format(g=g)}</button>' for g in grades)
    opts = f'<option value="">{T["none"][i]}</option>' + "".join(f'<option value="{c}">{c}</option>' for c in cls)
    explorer = (f'<section class="cusec" id="explore"><h2>{T["ex_h"][i]}</h2><p class="cusub">{T["ex_p"][i]}</p>'
                f'<div class="cuex"><div class="cugts" role="tablist">{gtabs}</div><div class="cucls" id="cucls"></div>'
                f'<div class="cutool"><label>{T["cmp"][i]} <select id="cucmp">{opts}</select></label></div>'
                f'<div id="cupanel" class="cupanel" aria-live="polite"></div></div>'
                f'<script type="application/json" id="cudata">{DJ}</script></section>')

    # ---- curriculum map (heatmap)
    mxh = max(v for c in C for v in C[c]["h"].values())
    head = "".join(f'<th scope="col" style="--ac:{RS.gcol(C[c]["g"])}"><button type="button" data-go="{c}">{c}</button></th>' for c in cls)
    rows = ""
    for s in subs:
        cells = ""
        for c in cls:
            v = C[c]["h"].get(s, 0)
            if v:
                a = round(14 + 70 * v / mxh)
                cells += f'<td style="--a:{a}%;--sc:{scol(s)}" class="on{" sp" if s in C[c]["sp"] else ""}" title="{c} · {esc(sname(s))}: {_fmt(v)} {T["h"][i]}">{_fmt(v)}</td>'
            else:
                cells += '<td></td>'
        rows += f'<tr data-cat="{CAT_OF.get(s, "hum")}"><th scope="row"><span class="cumi" style="--ac:{scol(s)}">{sico(s, 16)}</span>{esc(sname(s))}</th>{cells}</tr>'
    rows += f'<tr class="cusum"><th scope="row">{T["sum"][i]}</th>' + "".join(f'<td>{C[c]["tot"]}</td>' for c in cls) + '</tr>'
    legend = "".join(f'<span><i style="--ac:{col}"></i>{n[i]}</span>' for k, n, col, _ in CATS) + f'<span><i class="sp"></i>{T["split"][i]}</span>'
    hmap = (f'<section class="cusec"><h2>{T["map_h"][i]}</h2><p class="cusub">{T["map_p"][i]}</p>'
            f'<div class="cumapw" tabindex="0"><table class="cumap"><thead><tr><th scope="col">{T["subj"][i]}</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
            f'<div class="culeg">{legend}</div></section>')

    # ---- journey 5 -> 11
    jr = ""
    for g in grades:
        cg = [c for c in cls if C[c]["g"] == g]
        st = [s for s in subs if first[s] == g]
        en = [s for s in subs if lastg[s] == g]
        tl = sorted({C[c]["tot"] for c in cg}); tl = f"{tl[0]}" if len(tl) == 1 else f"{tl[0]}–{tl[-1]}"
        trn = sorted({C[c]["tr"] for c in cg}, key=["base", "exact", "bio"].index)
        chip = lambda s, cl: f'<span class="cujc {cl}" style="--ac:{scol(s)}">{sico(s, 14)}{esc(sname(s))}</span>'
        tags = "".join(f'<span class="cujt" style="--ac:{TRACKS[k][1]}">{TRACKS[k][0][i]}</span>' for k in trn)
        jr += (f'<li style="--ac:{RS.gcol(g)}"><span class="cujg">{g}</span><div><div class="cujh"><b>{T["grade"][i].format(g=g)}</b><small>{", ".join(cg)} · {tl} {T["lpw"][i]}</small></div><div class="cujtags">{tags}</div>'
               + (f'<div class="cujr"><em>{T["starts"][i]}</em>{"".join(chip(s, "st") for s in st)}</div>' if st else "")
               + (f'<div class="cujr"><em>{T["ends"][i]}</em>{"".join(chip(s, "en") for s in en)}</div>' if en else "")
               + '</div></li>')
    journey = f'<section class="cusec"><h2>{T["jr_h"][i]}</h2><p class="cusub">{T["jr_p"][i]}</p><ol class="cujr0">{jr}</ol></section>'

    # ---- subject cards
    fchips = f'<button type="button" class="cuf on" data-cat="">{T["all"][i]}</button>' + "".join(f'<button type="button" class="cuf" data-cat="{k}" style="--ac:{col}">{n[i]}</button>' for k, n, col, _ in CATS)
    cards = ""
    for s in subs:
        cl = [c for c in cls if s in C[c]["h"]]
        tot = sum(C[c]["h"][s] for c in cl)
        a, b = min(C[c]["g"] for c in cl), max(C[c]["g"] for c in cl)
        rng = T["grade1"][i].format(a=a) if a == b else T["grades"][i].format(a=a, b=b)
        gmax = {g: max([C[c]["h"].get(s, 0) for c in cls if C[c]["g"] == g] or [0]) for g in grades}
        gmin = {g: min([C[c]["h"].get(s, 0) for c in cls if C[c]["g"] == g] or [0]) for g in grades}
        top = max(gmax.values()) or 1
        bars = "".join(f'<span title="{T["grade"][i].format(g=g)}: {_fmt(gmin[g]) + "–" if gmin[g] != gmax[g] else ""}{_fmt(gmax[g])} {T["h"][i]}"><i style="height:{max(4, round(100 * gmax[g] / top)) if gmax[g] else 0}%"></i><b>{_fmt(gmax[g]) if gmax[g] else ""}</b><small>{g}</small></span>' for g in grades)
        js = []
        for c in cl:
            for j in C[c]["te"].get(s, []):
                if j not in js:
                    js.append(j)
        spc = [c for c in cl if s in C[c]["sp"]]
        av = "".join(f'<a class="cuav" href="{tdata[j][1]}" title="{esc(tdata[j][0])}">' + (f'<img src="{tdata[j][2]}" alt="" width="160" height="160" loading="lazy" decoding="async">' if tdata[j][2] else f'<span>{tdata[j][3]}</span>') + '</a>' for j in js[:6]) + (f'<span class="cuav more">+{len(js) - 6}</span>' if len(js) > 6 else "")
        tl = "".join(f'<li><a href="{tdata[j][1]}">{esc(tdata[j][0])}</a><small>{", ".join(c for c in cl if j in C[c]["te"].get(s, []))}</small></li>' for j in js)
        cards += (f'<article class="cusj" data-cat="{CAT_OF.get(s, "hum")}" data-q="{esc((sname(s) + " " + " ".join(tdata[j][0] for j in js)).lower())}" style="--ac:{scol(s)}">'
                  f'<div class="cusjh"><span class="cusji">{sico(s, 22)}</span><div><h3>{esc(sname(s))}</h3><small>{catname.get(CAT_OF.get(s, "hum"))} · {rng}</small></div><b class="cusjn">{_fmt(tot)}<small>{T["hw"][i]}</small></b></div>'
                  f'<div class="cusjb" aria-label="{T["byg"][i]}">{bars}</div>'
                  + (f'<p class="cusjs"><span class="cusplit">{T["split"][i]}</span>{T["groups_all"][i] if spc == cl else T["groups_in"][i].format(c=", ".join(spc))}</p>' if spc else "")
                  + (f'<details class="cusjt"><summary><span class="cuavs">{av}</span><span>{T["teachers"][i]} · {len(js)}</span></summary><ul>{tl}</ul></details>' if js else "")
                  + '</article>')
    subjects = (f'<section class="cusec"><h2>{T["sj_h"][i]}</h2><p class="cusub">{T["sj_p"][i]}</p>'
                f'<div class="cufbar"><div class="cufs">{fchips}</div><input type="search" id="cuq" placeholder="{T["search"][i]}" aria-label="{T["search"][i]}"></div>'
                f'<div class="cusjs0" id="cusjs">{cards}</div><p class="cunf" id="cunf" hidden>{T["nf"][i]}</p></section>')

    # ---- year & assessment
    terms = "".join(f'<li data-a="{a}" data-b="{b}"><b>{CAL.TERM[k][i]}</b><span>{CAL.fdate(CAL.D(a), lang)} – {CAL.fdate(CAL.D(b), lang)}</span><em hidden>{T["now"][i]}</em></li>' for k, a, b in CAL.TERMS)
    asc = "".join((f'<a class="cuas" href="{h(u)}" style="--ac:{col}">' if u else f'<div class="cuas" style="--ac:{col}">') + f'<b>{hh[i]}</b><p>{pp[i]}</p>' + ('<span>→</span></a>' if u else '</div>') for hh, pp, u, col in T["as"])
    year = (f'<section class="cusec"><h2>{T["yr_h"][i]}</h2><div class="cuyr"><div><ol class="cuterms" id="cuterms">{terms}</ol><p><a class="btn s" href="{h(CAL.SUB)}">{T["cal"][i]} →</a></p></div>'
            f'<div class="cuass">{asc}</div></div></section>')

    d = tt.get("date", "")
    src = f'<p class="cusrc">{T["src"][i].format(d=esc(d))} <a href="{h("timetable/")}">{T["open_tt"][i]} →</a></p>'
    return f'<p class="cuLead">{T["lead"][i]}</p>{kp}{tracks}{explorer}{hmap}{journey}{subjects}{year}{src}<script>{JS}</script>'


JS = r"""
(function(){
var el=document.getElementById('cudata');if(!el)return;var D=JSON.parse(el.textContent),X=D.t;
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var P=$('#cupanel'),CL=$('#cucls'),CMP=$('#cucmp'),cur=null;
function f(v){return (Math.round(v*10)/10).toString()}
function esc(s){return String(s).replace(/[&<>"]/g,function(m){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]})}
function av(j){var t=D.T[j];if(!t)return '';return '<a class="cuav" href="'+t[1]+'" title="'+esc(t[0])+'">'+(t[2]?'<img src="'+t[2]+'" alt="" width="160" height="160" loading="lazy">':'<span>'+t[3]+'</span>')+'</a>'}
function cls(g){return Object.keys(D.c).filter(function(c){return D.c[c].g==g})}
function pickG(g,c){
  $$('.cugt').forEach(function(b){var on=b.dataset.g==g;b.classList.toggle('on',on);b.setAttribute('aria-selected',on)});
  var cs=cls(g);CL.innerHTML=cs.map(function(x){return '<button type="button" class="cuc" data-c="'+x+'">'+x+'<small style="--ac:'+D.tc[D.c[x].tr]+'">'+esc(D.tn[D.c[x].tr])+'</small></button>'}).join('');
  $$('.cuc',CL).forEach(function(b){b.onclick=function(){show(b.dataset.c)}});
  show(c&&cs.indexOf(c)>=0?c:cs[0]);
}
function show(c){
  cur=c;var A=D.c[c],B=CMP.value&&CMP.value!=c?D.c[CMP.value]:null;
  $$('.cuc',CL).forEach(function(b){b.classList.toggle('on',b.dataset.c==c)});
  try{history.replaceState(null,'','#'+c)}catch(e){}
  var hb={};if(B)B.s.forEach(function(r){hb[r[0]]=r});
  var rows=A.s.slice();if(B)B.s.forEach(function(r){if(!A.s.some(function(x){return x[0]==r[0]}))rows.push([r[0],0,0,[]])});
  var mx=Math.max.apply(null,rows.map(function(r){return Math.max(r[1],hb[r[0]]?hb[r[0]][1]:0)}).concat([1]));
  var cats={};A.s.forEach(function(r){var k=D.S[r[0]][2];cats[k]=(cats[k]||0)+r[1]});
  var stack=D.cat.filter(function(k){return cats[k[0]]}).map(function(k){return '<span style="--ac:'+k[2]+';flex:'+cats[k[0]]+'" title="'+esc(k[1])+': '+f(cats[k[0]])+' '+X.h+'"></span>'}).join('');
  var leg=D.cat.filter(function(k){return cats[k[0]]}).map(function(k){return '<span><i style="--ac:'+k[2]+'"></i>'+esc(k[1])+' <b>'+f(cats[k[0]])+'</b></span>'}).join('');
  var mxd=Math.max.apply(null,A.pd.concat([1]));
  var days=A.pd.map(function(n,k){return '<span><i style="height:'+Math.round(100*n/mxd)+'%"></i><b>'+n+'</b><small>'+D.dn[k]+'</small></span>'}).join('');
  var list=rows.map(function(r){var S=D.S[r[0]],b=hb[r[0]],bv=b?b[1]:0,dl=B?r[1]-bv:0;
    var tags=(S[3]==A.g?'<em class="cunew" title="'+esc(X.new_t)+'">'+X.new+'</em>':'')+(S[4]==A.g&&r[1]?'<em class="culast">'+X.last+'</em>':'')+(r[2]?'<em class="cusplit" title="'+esc(X.split_t)+'">'+X.split+'</em>':'');
    return '<li style="--ac:'+S[1]+'"'+(r[1]?'':' class="off"')+'><span class="cumi">'+S[5]+'</span><div class="curn"><b>'+esc(S[0])+'</b>'+tags+'</div>'
      +'<div class="curb"><span class="a" style="width:'+(100*r[1]/mx)+'%"></span>'+(B?'<span class="b" style="width:'+(100*bv/mx)+'%"></span>':'')+'</div>'
      +'<span class="curv">'+f(r[1])+'<small> '+X.h+'</small>'+(B&&dl?'<i class="'+(dl>0?'cuup':'cudn')+'">'+(dl>0?'+':'')+f(dl)+'</i>':'')+'</span>'
      +'<span class="curt">'+r[3].map(av).join('')+'</span></li>'}).join('');
  var gc=D.gc[A.g];
  P.innerHTML='<div class="cuph" style="--ac:'+gc+'"><div class="cupb"><b>'+c+'</b><span style="--ac:'+D.tc[A.tr]+'">'+esc(D.tn[A.tr])+'</span></div>'
    +'<div class="cupt"><b>'+A.tot+'</b><span>'+X.total+(B?' <i class="cuvs">'+CMP.value+': '+B.tot+'</i>':'')+'</span></div>'
    +'<div class="cupd" aria-label="'+esc(X.days)+'">'+days+'</div>'
    +'<p class="btns"><a class="btn s" href="'+A.tt+'">'+X.open_tt+' →</a><a class="btn s" href="'+A.cp+'">'+X.open_cls+' →</a></p></div>'
    +'<div class="custack">'+stack+'</div><div class="culeg sm">'+leg+'</div>'
    +(B?'<div class="culeg sm cucmpl"><span><i class="a"></i>'+c+'</span><span><i class="b"></i>'+CMP.value+'</span></div>':'')
    +'<ul class="curows">'+list+'</ul>';
}
$$('.cugt').forEach(function(b){b.onclick=function(){pickG(b.dataset.g)}});
CMP.onchange=function(){if(cur)show(cur)};
function go(c){if(!D.c[c])return;pickG(D.c[c].g,c);var s=document.getElementById('explore');if(s)s.scrollIntoView({behavior:'smooth',block:'start'})}
$$('[data-go]').forEach(function(b){b.onclick=function(){go(b.dataset.go)}});
var h=decodeURIComponent(location.hash.slice(1)).toUpperCase();
if(D.c[h])pickG(D.c[h].g,h);else pickG(Object.keys(D.c).map(function(c){return D.c[c].g})[0]);
// subject filter
var fc='',q=$('#cuq'),N=$('#cunf');
function flt(){var t=(q.value||'').trim().toLowerCase(),n=0;$$('.cusj').forEach(function(a){var ok=(!fc||a.dataset.cat==fc)&&(!t||a.dataset.q.indexOf(t)>=0);a.hidden=!ok;if(ok)n++});N.hidden=n>0}
$$('.cuf').forEach(function(b){b.onclick=function(){fc=b.dataset.cat;$$('.cuf').forEach(function(x){x.classList.toggle('on',x==b)});flt()}});
q.oninput=flt;
// current term
var d=new Date(),k=d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);
$$('#cuterms li').forEach(function(li){if(k>=li.dataset.a&&k<=li.dataset.b){li.classList.add('on');li.querySelector('em').hidden=false}else if(k>li.dataset.b)li.classList.add('past')});
})();
"""

CSS = """
.cuLead{font-size:17px;max-width:780px;color:var(--soft)}
.cuk{display:grid;grid-template-columns:repeat(auto-fill,minmax(165px,1fr));gap:14px;margin:18px 0 8px}
.cuk>div{background:var(--card);border:1px solid var(--line);border-top:4px solid var(--ac);border-radius:18px;padding:16px;display:flex;flex-direction:column;gap:2px}
.cuk .aci{width:36px;height:36px;border-radius:10px;display:grid;place-items:center;color:var(--ac);background:color-mix(in srgb,var(--ac) 12%,transparent);margin-bottom:6px}
.cuk b{font-size:32px;line-height:1.05;color:var(--ac);font-weight:800}.cuk span{font-weight:600;font-size:14px;line-height:1.35}
.cusec{margin-top:44px}.cusec>h2{margin:0 0 4px}.cusub{color:var(--soft);margin:0 0 16px}
.cutrs{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}
.cutr{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:18px;position:relative;overflow:hidden}
.cutr:before{content:"";position:absolute;inset:0 0 auto 0;height:5px;background:var(--ac)}
.cutrh{display:flex;align-items:center;gap:8px}.cutrh h3{margin:0;font-size:18px;margin-left:4px}
.cutri{width:34px;height:34px;border-radius:50%;display:grid;place-items:center;color:var(--ac);background:color-mix(in srgb,var(--ac) 13%,transparent)}
.cutr p{margin:10px 0 12px;color:var(--soft);font-size:15px}
.cuchips{display:flex;flex-wrap:wrap;gap:6px}
.cuchip,.cuc,.cugt,.cuf{font:inherit;cursor:pointer;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:6px 13px;font-weight:700;font-size:14px}
.cuchip:hover,.cuc:hover,.cugt:hover,.cuf:hover{border-color:var(--ac,var(--teal))}
.cuex{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:16px}
.cugts{display:flex;gap:6px;overflow-x:auto;padding-bottom:4px;scrollbar-width:thin}
.cugt{white-space:nowrap;flex:none}.cugt.on{background:var(--ac);border-color:var(--ac);color:#fff}
.cucls{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 4px}
.cuc{display:flex;flex-direction:column;align-items:flex-start;border-radius:14px;padding:8px 14px;font-size:17px;line-height:1.2}
.cuc small{font-size:11.5px;font-weight:700;color:var(--ac)}
.cuc.on{border-color:var(--teal);box-shadow:0 0 0 2px var(--teal) inset;background:var(--tealbg)}
.cutool{display:flex;justify-content:flex-end;margin:6px 0 8px}.cutool label{font-size:14px;color:var(--soft);font-weight:600;display:flex;gap:8px;align-items:center}
.cutool select{font:inherit;font-weight:700;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:5px 8px}
.cuph{display:grid;grid-template-columns:auto auto 1fr auto;gap:18px;align-items:center;padding:14px 0 12px;border-top:1px solid var(--line)}
.cupb{display:flex;flex-direction:column;align-items:flex-start}.cupb b{font-size:40px;line-height:1;color:var(--ac);font-weight:800}
.cupb span{font-size:12px;font-weight:700;color:var(--ac);margin-top:4px}
.cupt{display:flex;flex-direction:column}.cupt b{font-size:30px;line-height:1;font-weight:800}.cupt span{font-size:13px;color:var(--soft);font-weight:600}.cuvs{font-style:normal;display:block;color:var(--soft)}
.cupd{display:flex;gap:6px;align-items:flex-end;height:64px;justify-self:center}
.cupd span{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;width:30px;position:relative}
.cupd i{display:block;width:100%;background:color-mix(in srgb,var(--ac) 35%,transparent);border-radius:6px 6px 2px 2px;min-height:4px;max-height:38px}
.cupd span i{height:auto}.cupd b{font-size:12px;order:-1}.cupd small{font-size:11px;color:var(--soft)}
.cuph .btns{margin:0;display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end}
.custack{display:flex;height:14px;border-radius:999px;overflow:hidden;gap:2px;margin:4px 0 8px}.custack span{background:var(--ac)}
.culeg{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px;color:var(--soft);margin-top:10px}.culeg.sm{margin:0 0 10px}
.culeg span{display:inline-flex;align-items:center;gap:6px}.culeg b{color:var(--ink)}
.culeg i{width:12px;height:12px;border-radius:4px;background:var(--ac);display:inline-block}
.culeg i.sp{background:linear-gradient(225deg,var(--ink) 0 5px,transparent 5px),color-mix(in srgb,var(--line) 60%,transparent)}
.culeg i.a{background:var(--teal)}.culeg i.b{background:repeating-linear-gradient(135deg,#d97706 0 3px,color-mix(in srgb,#d97706 35%,transparent) 3px 6px)}
.curows{list-style:none;margin:0;padding:0;display:flex;flex-direction:column}
.curows li{display:grid;grid-template-columns:34px minmax(150px,1.3fr) 2fr 92px 76px;gap:12px;align-items:center;padding:9px 0;border-top:1px dashed var(--line)}
.curows li.off{opacity:.6}
.cumi{width:30px;height:30px;border-radius:9px;display:grid;place-items:center;color:var(--ac);background:color-mix(in srgb,var(--ac) 13%,transparent);flex:none}
.curn{display:flex;flex-wrap:wrap;gap:4px 6px;align-items:center}.curn b{font-size:15px;margin-right:2px}
.curn em,.cusplit{font-style:normal;font-size:11px;font-weight:800;border-radius:999px;padding:1px 7px;text-transform:uppercase;letter-spacing:.3px}
.cunew{background:color-mix(in srgb,#15803d 14%,transparent);color:#15803d}
.culast{background:color-mix(in srgb,#b45309 14%,transparent);color:#b45309}
.cusplit{background:color-mix(in srgb,#d97706 15%,transparent);color:#b45309}
:root[data-theme=dark] .cunew{color:#4ade80}:root[data-theme=dark] .culast,:root[data-theme=dark] .cusplit{color:#fbbf24}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]) .cunew{color:#4ade80}:root:not([data-theme=light]) .culast,:root:not([data-theme=light]) .cusplit{color:#fbbf24}}
.curb{display:flex;flex-direction:column;gap:3px}.curb span{display:block;height:12px;border-radius:999px;background:var(--ac);transition:width .35s}
.curb span.b{height:7px;background:repeating-linear-gradient(135deg,#d97706 0 3px,color-mix(in srgb,#d97706 35%,transparent) 3px 6px)}
.curv{font-weight:800;font-size:17px;white-space:nowrap}.curv small{font-weight:600;color:var(--soft);font-size:12px}
.curv i{font-style:normal;font-size:12px;margin-left:4px;padding:1px 5px;border-radius:6px}.curv i.cuup{background:color-mix(in srgb,#15803d 15%,transparent)}.curv i.cudn{background:color-mix(in srgb,#b23a48 15%,transparent)}
.curt{justify-content:flex-end}.curt,.cuavs{display:flex;flex-wrap:wrap;row-gap:4px}.cuavs{flex:none}.cuav.more{background:var(--line);color:var(--soft)}
.cuav{width:30px;height:30px;border-radius:50%;overflow:hidden;border:2px solid var(--card);margin-left:-8px;background:var(--tealbg);display:grid;place-items:center;font-size:11px;font-weight:800;color:var(--teal);text-decoration:none;flex:none}
.cuav:first-child{margin-left:0}.cuav img{width:100%;height:100%;object-fit:cover}
.cumapw{overflow-x:auto;border:1px solid var(--line);border-radius:18px;background:var(--card)}
.cumap{border-collapse:separate;border-spacing:3px;font-size:14px;min-width:100%}
.cumap th,.cumap td{padding:0}
.cumap thead th{font-size:12.5px;position:sticky;top:0;background:var(--card)}
.cumap thead button{font:inherit;font-weight:800;cursor:pointer;border:0;border-bottom:3px solid var(--ac);background:none;color:var(--ink);padding:6px 4px;width:100%;min-width:40px}
.cumap thead button:hover{background:var(--tealbg)}
.cumap tbody th{text-align:left;white-space:nowrap;font-weight:600;position:sticky;left:0;background:var(--card);padding:2px 10px 2px 6px;display:flex;align-items:center;gap:8px;z-index:1}
.cumap thead th:first-child{position:sticky;left:0;z-index:2;text-align:left;padding-left:8px;color:var(--soft)}
.cumap tbody th .cumi{width:24px;height:24px;border-radius:7px}
.cumap td{text-align:center;height:30px;border-radius:7px;font-weight:800;font-size:13px;background:color-mix(in srgb,var(--line) 35%,transparent)}
.cumap td.on{background:color-mix(in srgb,var(--sc) var(--a),var(--card));color:var(--ink)}
.cumap td.sp{background-image:linear-gradient(225deg,color-mix(in srgb,var(--ink) 55%,transparent) 0 6px,transparent 6px)}
.cumap tr:hover td.on{outline:2px solid var(--sc)}
.cumap .cusum th,.cumap .cusum td{background:none;font-weight:800;border-top:2px solid var(--line);color:var(--soft)}
.cujr0{list-style:none;margin:0;padding:0;position:relative}
.cujr0:before{content:"";position:absolute;left:21px;top:20px;bottom:20px;width:3px;background:var(--line);border-radius:3px}
.cujr0>li{display:grid;grid-template-columns:46px 1fr;gap:14px;padding:8px 0;position:relative}
.cujg{width:44px;height:44px;border-radius:50%;display:grid;place-items:center;font-weight:800;font-size:18px;color:#fff;background:var(--ac);box-shadow:0 0 0 4px var(--bg)}
.cujr0>li>div{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px 14px}
.cujh{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline}.cujh b{font-size:17px}.cujh small{color:var(--soft);font-size:13px}
.cujtags{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
.cujt{font-size:12px;font-weight:700;color:var(--ac);border:1px solid color-mix(in srgb,var(--ac) 40%,transparent);border-radius:999px;padding:1px 9px}
.cujr{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:8px}.cujr em{font-style:normal;font-size:12px;font-weight:800;color:var(--soft);text-transform:uppercase;letter-spacing:.3px;margin-right:2px}
.cujc{display:inline-flex;align-items:center;gap:5px;font-size:13px;font-weight:700;border-radius:999px;padding:3px 10px 3px 7px;color:var(--ac);background:color-mix(in srgb,var(--ac) 11%,transparent)}
.cujc.en{background:none;border:1px dashed color-mix(in srgb,var(--ac) 50%,transparent)}
.cufbar{display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center;margin-bottom:14px}
.cufs{display:flex;flex-wrap:wrap;gap:6px}.cuf.on{background:var(--ac,var(--teal));border-color:var(--ac,var(--teal));color:#fff}
#cuq{font:inherit;padding:8px 14px;border:1px solid var(--line);border-radius:999px;background:var(--card);color:var(--ink);min-width:220px}
.cusjs0{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
.cusj{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:16px;display:flex;flex-direction:column;gap:12px;border-top:4px solid var(--ac)}
.cusj[hidden]{display:none}
.cusjh{display:flex;gap:12px;align-items:center}.cusjh>div{flex:1}.cusjh h3{margin:0;font-size:17px}.cusjh small{color:var(--soft);font-size:12.5px}
.cusji{width:44px;height:44px;border-radius:13px;display:grid;place-items:center;color:var(--ac);background:color-mix(in srgb,var(--ac) 13%,transparent);flex:none}
.cusjn{font-size:24px;font-weight:800;color:var(--ac);display:flex;flex-direction:column;align-items:flex-end;line-height:1}.cusjn small{font-size:11px;color:var(--soft);font-weight:600;margin-top:3px}
.cusjb{display:grid;grid-template-columns:repeat(7,1fr);gap:5px;height:84px;align-items:end}
.cusjb span{display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;gap:2px}
.cusjb i{display:block;width:100%;max-width:30px;background:var(--ac);border-radius:6px 6px 2px 2px;opacity:.85}
.cusjb b{font-size:11.5px;order:-1}.cusjb small{font-size:11px;color:var(--soft);border-top:1px solid var(--line);width:100%;text-align:center}
.cusjs{margin:0;font-size:13px;color:var(--soft);display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.cusjt summary{cursor:pointer;display:flex;gap:10px;align-items:center;font-size:13.5px;font-weight:700;color:var(--soft);list-style:none}
.cusjt summary::-webkit-details-marker{display:none}.cusjt summary:after{content:"▾";margin-left:auto}.cusjt[open] summary:after{content:"▴"}
.cusjt ul{list-style:none;margin:10px 0 0;padding:0;display:flex;flex-direction:column;gap:6px;font-size:14px}
.cusjt li{display:flex;justify-content:space-between;gap:10px;border-top:1px dashed var(--line);padding-top:6px}.cusjt li small{color:var(--soft);text-align:right}
.cunf{color:var(--soft)}
.cuyr{display:grid;grid-template-columns:minmax(260px,1fr) 2fr;gap:18px;align-items:start}
.cuterms{list-style:none;margin:0 0 14px;padding:0;display:flex;flex-direction:column;gap:8px}
.cuterms li{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;background:var(--card);border:1px solid var(--line);border-left:5px solid var(--teal);border-radius:14px;padding:10px 14px}
.cuterms li span{color:var(--soft);font-size:14px}.cuterms li.past{opacity:.55}
.cuterms li.on{border-color:var(--teal);background:var(--tealbg)}.cuterms li em{font-style:normal;margin-left:auto;font-size:11px;font-weight:800;text-transform:uppercase;background:var(--teal);color:#fff;border-radius:999px;padding:2px 8px}
.cuass{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.cuas{position:relative;display:block;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:18px;padding:14px 16px;border-top:4px solid var(--ac)}
a.cuas:hover{border-color:var(--ac)}.cuas b{font-size:16px;color:var(--ac)}.cuas p{margin:4px 0 0;font-size:14px;color:var(--soft)}.cuas>span{position:absolute;top:12px;right:14px;color:var(--ac);font-weight:800}
.cusrc{margin-top:30px;font-size:13.5px;color:var(--soft)}
.sjall{margin-top:18px}
@media(max-width:820px){.cuph{grid-template-columns:auto 1fr}.cupd{justify-self:start;grid-column:1/-1}.cuph .btns{grid-column:1/-1;justify-content:flex-start}.cuyr{grid-template-columns:1fr}
 .curows li{grid-template-columns:30px 1fr 92px;row-gap:6px}.curows .curb{grid-column:2/4;grid-row:2}.curows .curt{grid-column:2/4;grid-row:3}.curows .curt:empty{display:none}
 .curows .cumi{grid-row:1}.curows .curn{grid-column:2;grid-row:1}.curows .curv{grid-column:3;grid-row:1;text-align:right}}
"""
