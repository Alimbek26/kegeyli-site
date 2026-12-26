# "Alumni stories" page. Stories come from graduates.py → STORIES (the same list the Graduates page uses),
# so a story is added in one place. Add a story ONLY with the graduate's permission (and a parent's if under 18):
#   dict(name="Name Surname", year="2025", inst="ksu", field=("kaa","en","uz","ru") or None,
#        photo="photos/graduates/name.jpg" or None, text=("kaa quote", "en quote", "uz quote", "ru quote"))
# Until stories are added, the page shows real graduate figures and an invitation to share a story.
import collections, re
import graduates as G
from resultlive import img, years


# ---------- people, profile pages and class pages ----------
# Every graduate in graduates.py (NAMES + PLACED, via roster) gets a simple profile page: name, class, where they study.
# Graduates who agreed to be featured (STORIES with text or ready=True) get the full profile with their story.
# The school confirmed (2026-11-30) that all graduates agreed to public profiles, visible to search engines,
# including their national certificate results (CERT_SUBJ in graduates.py).
LANGS = ["kaa", "en", "uz", "ru"]
_TR = str.maketrans("áǵıńóúçşğ", "aginoucsg")

def _two(n):
    return " ".join(n.split()[:2])

def _slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower().translate(_TR)).strip("-")

def _yr(y):            # "2024/2025" -> "2025"
    return y.split("/")[1]

def published():
    return [s for s in G.STORIES if s.get("text") or s.get("ready")]

_STORY = {s["cy"]: s for s in published()}

_SEC = {(y, n): (sec, d.get("head")) for y, secs in getattr(G, "SECTIONS", {}).items() for sec, d in secs.items() for n in d["names"]}

PEOPLE = []
for _y, _n in G.YEARS:
    _cert = {n: c for n, c in zip(G.NAMES[_y], G.CERT_SUBJ[_y])} | G.CERT_UNPLACED.get(_y, {})
    for _cy, _pl in G.roster(_y):
        _st = _STORY.get(_cy)
        PEOPLE.append({"cy": _cy, "y": _y, "year": _yr(_y), "inst": (_st or {}).get("inst") or (_pl[0] if _pl else None),
                       "field": (_st or {}).get("field") or (_pl[1] if _pl else None), "story": _st,
                       "certs": [tuple(x.split(":")) for x in _cert.get(_cy, [])],
                       "photo": (_st or {}).get("photo") or getattr(G, "GRAD_PHOTOS", {}).get(_cy),
                       "sec": _SEC.get((_y, _cy), (None, None))[0], "head": _SEC.get((_y, _cy), (None, None))[1]})
_c = collections.Counter(_slugify(_two(G.latin_name(p["cy"]))) for p in PEOPLE)
_used = set()
for p in PEOPLE:
    sl = G.SLUGS.get(p["cy"]) or _slugify(_two(G.latin_name(p["cy"])))
    if p["cy"] not in G.SLUGS and _c[sl] > 1:
        sl = _slugify(G.latin_name(p["cy"]))
    if sl in _used:
        sl += "-" + p["year"]
    _used.add(sl); p["slug"] = sl
_BYCY = {p["cy"]: p for p in PEOPLE}

PSUBS = {f"alumni/{p['slug']}/": p for p in PEOPLE}
CSUBS = {f"alumni/class-of-{_yr(y)}/": y for y, _ in G.YEARS}
SECS = getattr(G, "SECTIONS", {})
SSUBS = {f"alumni/class-of-{_yr(y)}/{sec.lower()}/": (y, sec) for y, secs in SECS.items() for sec in secs}

def shref(y, sec):
    return f"alumni/class-of-{_yr(y)}/{sec.lower()}/"
NOINDEX = set()   # all graduates agreed to be visible on search engines

SUBJ = {"M": ("Matematika", "Mathematics", "Matematika", "Математика"), "P": ("Fizika", "Physics", "Fizika", "Физика"),
        "C": ("Ximiya", "Chemistry", "Kimyo", "Химия"), "B": ("Biologiya", "Biology", "Biologiya", "Биология"),
        "H": ("Tariyx", "History", "Tarix", "История"), "G": ("Geografiya", "Geography", "Geografiya", "География"),
        "L": ("Ana tili hám ádebiyat", "Native language and literature", "Ona tili va adabiyot", "Родной язык и литература"),
        "E": ("Inglis tili", "English", "Ingliz tili", "Английский язык"), "U": ("Ózbek tili", "Uzbek language", "O‘zbek tili", "Узбекский язык"),
        "Q": ("Qaraqalpaq tili", "Karakalpak language", "Qoraqalpoq tili", "Каракалпакский язык"), "T": ("Túrk tili", "Turkish", "Turk tili", "Турецкий язык"),
        "R": ("Rus tili hám ádebiyatı", "Russian language and literature", "Rus tili va adabiyoti", "Русский язык и литература")}
CEFR = {"E", "T"}

def _lvl_col(lv):
    return {"A+": "#047857", "A": "#047857", "C1": "#047857", "B+": "#1d4ed8", "B": "#1d4ed8", "B2": "#1d4ed8", "B1": "#7c3aed", "C+": "#b45309", "C": "#b45309"}.get(lv, "#475569")

def certs_html(p, i):
    import certlive as CL
    name_, rows = CL.of_graduate(p["cy"])
    if rows:
        import classpg as KG
        return KG.cert_section(name_, rows, i)
    if not p["certs"]:
        return ""
    items = "".join(f'<li style="--c:{_lvl_col(lv)}"><span>{SUBJ[k][i]}{" · CEFR" if k in CEFR else ""}</span><b>{lv}</b></li>' for k, lv in p["certs"] if k in SUBJ)
    return f'<div class="card alcert"><h3>{T["certs_h"][i]}</h3><ul>{items}</ul><p class="note">{T["certs_note"][i]}</p></div>'

def TE_shown(cy, lang):
    import teachers as TE
    return TE.shown(cy, lang)

def teacher_card(cy, i, up, href):
    """Class teacher card: photo (or initials), name, subject, category and a link to the teacher's profile."""
    import os, teachers as TE, tprofile as TPR
    lang = LANGS[i]; nm = TE.shown(cy, lang)
    t = next((x for x in TE.TEACHERS if x[0] == cy), None)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sl = TPR.slug(cy); ph = ""
    for suf in ("-p", "", "-s"):
        if os.path.exists(os.path.join(root, "photos", "teachers", sl + suf + ".jpg")):
            ph = f"photos/teachers/{sl}{suf}.jpg"; break
    ini = "".join(w[0] for w in nm.split()[:2])
    pic = f'<img src="{up}{ph}" alt="{nm}" loading="lazy" decoding="async">' if ph else f'<span>{ini}</span>'
    meta = ""
    if t:
        meta = TE.SUBJECTS[t[1]][lang] + (f' · {TE.CATS[t[2]][lang]}' if t[2] else "")
    link = f'<a class="btn p" href="{href("teachers/" + sl + "/")}">{T["t_prof"][i]} →</a>' if t else ""
    return (f'<div class="altch"><div class="altchp">{pic}</div><div class="altchb"><small>{T["sec_head"][i]}</small><b>{nm}</b>'
            + (f'<span>{meta}</span>' if meta else "") + f'{link}</div></div>')

def head_html(cy, lang, href):
    """Class teacher name, linked to the teacher's profile when the teacher is on the staff list."""
    import teachers as TE
    import tprofile as TPR
    nm = TE.shown(cy, lang)
    try:
        if any(t[0] == cy for t in TE.TEACHERS):
            return f'<a href="{href("teachers/" + TPR.slug(cy) + "/")}">{nm}</a>'
    except Exception:
        pass
    return nm

def name(p, lang):
    return _two(p["cy"]) if lang == "ru" else _two(G.latin_name(p["cy"]))

def phref(p):
    return f"alumni/{p['slug']}/"

def chref(y):
    return f"alumni/class-of-{_yr(y)}/"

def pname(sub, i):
    if sub in SSUBS:
        y, sec = SSUBS[sub]
        return T["sec_title"][i].format(s=sec, y=_yr(y))
    if sub in CSUBS:
        return T["cls"][i].format(y=_yr(CSUBS[sub]))
    return name(PSUBS[sub], LANGS[i])

def pdesc(sub):
    if sub in SSUBS:
        y, sec = SSUBS[sub]; n = len(SECS[y][sec]["names"])
        return tuple(T["sec_desc"][k].format(s=sec, y=_yr(y), n=n) for k in range(4))
    if sub in CSUBS:
        y = CSUBS[sub]; n = sum(1 for p in PEOPLE if p["y"] == y)
        return tuple(T["cls_desc"][k].format(y=_yr(y), n=n) for k in range(4))
    p = PSUBS[sub]
    PD = (("{n} — Kegeyli rayonı qánigelestirilgen mektebiniń {y}-jılǵı pitkeriwshisi.", " Házir: {u}, {f}."),
          ("{n}, Class of {y} graduate of Kegeyli District Specialized School.", " Now studies {f} at {u}."),
          ("{n} — Kegeyli tumani ixtisoslashtirilgan maktabining {y}-yilgi bitiruvchisi.", " Hozir: {u}, {f}."),
          ("{n} — выпуск {y} года Кегейлийской районной специализированной школы.", " Сейчас: {u}, {f}."))
    out = []
    for k, l in enumerate(LANGS):
        d = PD[k][0].format(n=name(p, l), y=p["year"])
        if p["inst"]:
            f = G.FIELD[p["field"]][k] if p.get("field") in G.FIELD else ""
            d += PD[k][1].format(u=G.INST[p["inst"]][k], f=(f[:1].lower() + f[1:]) if k == 1 and f else f).replace(", .", ".").replace(" at .", ".")
        out.append(d)
    return tuple(out)

def _avatar(p, up, lang, big=False, photo=None):
    cls = "alava big" if big else "alava"
    photo = photo or p.get("photo")
    if photo:
        return f'<span class="{cls}"><img src="{img(up, photo)}" alt="{name(p, lang)}" loading="lazy" decoding="async"></span>'
    return f'<span class="{cls}">{"".join(w[0] for w in name(p, lang).split()[:2])}</span>'

def card(s, i, up, href):
    """Story card (Alumni stories and Graduates pages)."""
    lang = LANGS[i]; p = _BYCY[s["cy"]]
    fld = f' · {G.FIELD[p["field"]][i]}' if p.get("field") else ""
    body = f'<blockquote>“{s["text"][i]}”</blockquote>' if s.get("text") else f'<p class="alsoonq">{T["soon"][i]}</p>'
    return (f'<a class="card alst" href="{href(phref(p))}">{_avatar(p, up, lang, photo=s.get("photo"))}{body}'
            f'<span class="alcap"><b>{name(p, lang)}</b><span>{G.INST[p["inst"]][i] if p["inst"] else ""}{fld}</span><em>{T["grad"][i].format(y=p["year"])}</em></span>'
            f'<span class="almore">{T["read"][i]} →</span></a>')

SUB = "alumni/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Pitkeriwshilerimiz", "Our alumni", "Bitiruvchilarimiz", "Наши выпускники")
DESC = L("Kegeyli qánigelestirilgen mektebiniń barlıq pitkeriwshileri: klasslar, profiller, sertifikatlar hám tariyxlar.",
         "All graduates of Kegeyli District Specialized School: classes, profiles, certificates and stories.",
         "Kegeyli ixtisoslashtirilgan maktabining barcha bitiruvchilari: sinflar, profillar, sertifikatlar va hikoyalar.",
         "Все выпускники Кегейлийской специализированной школы: выпуски, профили, сертификаты и истории.")

T = {
 "hero_h": L("Olardıń jolı usı jerden baslandı", "Their journey started here", "Ularning yo‘li shu yerdan boshlandi", "Их путь начался здесь"),
 "hero_p": L("Hár bir pitkeriwshi — mektebimizdiń maqtanıshı. Klasstı tańlań, hár bir pitkeriwshiniń profilin, sertifikatların hám tariyxın kóriń.",
             "Every graduate makes us proud. Choose a class to see each graduate’s profile, certificates and story.",
             "Har bir bitiruvchi — maktabimiz faxri. Sinfni tanlang va har bir bitiruvchining profili, sertifikatlari va hikoyasini ko‘ring.",
             "Каждый выпускник — наша гордость. Выберите выпуск, чтобы увидеть профиль, сертификаты и историю каждого выпускника."),
 "s_g": L("pitkeriwshi", "graduates", "bitiruvchi", "выпускников"),
 "s_u": L("universitette oqıydı", "at university", "universitetda o‘qiydi", "учатся в вузах"),
 "s_i": L("oqıw ornı", "institutions", "o‘quv yurti", "учебных заведений"),
 "s_c": L("qala", "cities", "shahar", "городов"),
 "s_note": L("2022/2023 – 2025/2026 oqıw jılları pitkeriwshileri.", "Graduates of 2022/2023 – 2025/2026.", "2022/2023 – 2025/2026 o‘quv yillari bitiruvchilari.", "Выпускники 2022/2023 – 2025/2026 учебных годов."),
 "stories_h": L("Tariyxlar", "Stories", "Hikoyalar", "Истории"),
 "soon_h": L("Birinshi tariyxlar tez arada", "The first stories are coming soon", "Birinchi hikoyalar tez orada", "Первые истории скоро появятся"),
 "soon_p": L("Biz pitkeriwshilerimizden tariyxların jıynap atırmız. Siz pitkeriwshi bolsańız — óz tariyxıńızdı birinshilerden bolıp jiberiń!",
             "We are collecting stories from our graduates. If you are a graduate, be one of the first to share yours!",
             "Biz bitiruvchilarimizdan hikoyalar yig‘moqdamiz. Agar siz bitiruvchi bo‘lsangiz — hikoyangizni birinchilardan bo‘lib yuboring!",
             "Мы собираем истории наших выпускников. Если вы выпускник — станьте одним из первых, кто поделится своей!"),
 "your": L("Sizdiń tariyxıńız usı jerde bolıwı múmkin", "Your story could be here", "Sizning hikoyangiz shu yerda bo‘lishi mumkin", "Здесь может быть ваша история"),
 "where_h": L("Pitkeriwshilerimiz qay jerde oqıydı", "Where our graduates study", "Bitiruvchilarimiz qayerda o‘qiydi", "Где учатся наши выпускники"),
 "where_p": L("Eń kóp pitkeriwshi oqıp atırǵan oqıw orınları.", "The institutions where most of our graduates continue their studies.", "Eng ko‘p bitiruvchilarimiz o‘qiyotgan o‘quv yurtlari.", "Учебные заведения, где учится больше всего наших выпускников."),
 "all": L("Barlıq pitkeriwshiler hám statistika", "All graduates and statistics", "Barcha bitiruvchilar va statistika", "Все выпускники и статистика"),
 "share_h": L("Pitkeriwshisiz be? Tariyxıńızdı aytıp beriń", "Are you a graduate? Share your story", "Bitiruvchimisiz? Hikoyangizni aytib bering", "Вы выпускник? Поделитесь своей историей"),
 "share_p": L("Sizdiń jolıńız házirgi oqıwshılarǵa ilham beredi. Tómendegilerdi e-pochta yamasa Telegram arqalı jiberiń:",
              "Your journey will inspire today’s students. Send us the following by e-mail or Telegram:",
              "Sizning yo‘lingiz hozirgi o‘quvchilarga ilhom beradi. Quyidagilarni e-pochta yoki Telegram orqali yuboring:",
              "Ваш путь вдохновит нынешних учеников. Отправьте нам по e-mail или в Telegram:"),
 "mail": L("E-pochta arqalı jiberiw", "Send by e-mail", "E-pochta orqali yuborish", "Отправить по e-mail"),
 "consent": L("Tariyxıńız tek siziń ruxsatıńız benen járiyalanadı; 18 jasqa tolmaǵanlar ushın ata-ananıń ruxsatı da kerek. Qálegen waqıtta alıp taslawdı sorawıńız múmkin.",
              "Your story is published only with your permission; if you are under 18, a parent’s permission is also needed. You can ask us to remove it at any time.",
              "Hikoyangiz faqat sizning roziligingiz bilan e’lon qilinadi; 18 yoshga to‘lmaganlar uchun ota-onaning roziligi ham kerak. Istalgan vaqtda olib tashlashni so‘rashingiz mumkin.",
              "История публикуется только с вашего согласия; если вам нет 18 лет, нужно и согласие родителей. Вы можете попросить удалить её в любое время."),
 "subj": L("Pitkeriwshi tariyxı", "Alumni story", "Bitiruvchi hikoyasi", "История выпускника"),
 "cls": L("{y}-jılǵı pitkeriwshiler", "Class of {y}", "{y}-yil bitiruvchilari", "Выпуск {y} года"),
 "cls_desc": L("{y}-jılǵı {n} pitkeriwshi: olar qayda hám qaysı qánigelikte oqıydı.", "The {n} graduates of {y}: where they study and in which fields.", "{y}-yilning {n} nafar bitiruvchisi: ular qayerda va qaysi yo‘nalishda o‘qiydi.", "{n} выпускников {y} года: где и по каким направлениям они учатся."),
 "classes_h": L("Pitkeriwshiler klassları", "Graduating classes", "Bitiruvchilar sinflari", "Выпуски по годам"),
 "c_people": L("pitkeriwshi", "graduates", "bitiruvchi", "выпускников"),
 "c_open": L("Klasstı kóriw", "See the class", "Sinfni ko‘rish", "Смотреть выпуск"),
 "c_list": L("Pitkeriwshiler", "Graduates", "Bitiruvchilar", "Выпускники"),
 "c_find": L("Atı yamasa universitet boyınsha izlew…", "Search by name or university…", "Ism yoki universitet bo‘yicha qidirish…", "Поиск по имени или вузу…"),
 "c_none": L("Hesh kim tabılmadı", "No one found", "Hech kim topilmadi", "Никого не найдено"),
 "c_fields": L("Qánigelikler", "Fields of study", "Yo‘nalishlar", "Направления"),
 "c_where": L("Qay jerde oqıydı", "Where they study", "Qayerda o‘qiydi", "Где учатся"),
 "c_stories": L("Usı klasstıń tariyxları", "Stories from this class", "Shu sinf hikoyalari", "Истории этого выпуска"),
 "no_inst": L("Oqıw ornı haqqında maǵlıwmat joq", "No study information on record", "O‘qish joyi haqida ma’lumot yo‘q", "Нет данных о месте учёбы"),
 "certs_h": L("Milliy sertifikatlar", "National certificates", "Milliy sertifikatlar", "Национальные сертификаты"),
 "certs_note": L("Mektepte oqıp júrgende alınǵan milliy sertifikatlar dárejesi (til sertifikatlarında — CEFR).", "Levels of national certificates earned while at school (CEFR for language certificates).", "Maktabda o‘qib yurganda olingan milliy sertifikatlar darajasi (til sertifikatlarida — CEFR).", "Уровни национальных сертификатов, полученных во время учёбы (для языков — CEFR)."),
 "n_cert": L("{n} sertifikat", "{n} certificates", "{n} ta sertifikat", "Сертификатов: {n}"),
 "one_cert": L("1 sertifikat", "1 certificate", "1 ta sertifikat", "1 сертификат"),
 "s_cert": L("sertifikatı bar", "with certificates", "sertifikati bor", "с сертификатами"),
 "sec_title": L("{s}-klass · {y}", "{s} · Class of {y}", "{s}-sinf · {y}", "{s} класс · выпуск {y}"),
 "sec_desc": L("{y}-jılǵı {s}-klass pitkeriwshileri ({n}): klass basshısı, súwretler hám hár bir pitkeriwshiniń profili.", "Section {s} of the Class of {y} ({n} graduates): class teacher, photos and every graduate’s profile.", "{y}-yil {s}-sinf bitiruvchilari ({n}): sinf rahbari, rasmlar va har bir bitiruvchining profili.", "{s} класс выпуска {y} года ({n}): классный руководитель, фото и профили выпускников."),
 "t_prof": L("Profilin kóriw", "View profile", "Profilni ko‘rish", "Открыть профиль"),
 "classes_h2": L("Klasslar", "Sections", "Sinflar", "Классы"),
 "sec_open": L("Klass beti", "Class page", "Sinf sahifasi", "Страница класса"),
 "photos_h": L("Klass súwretleri", "Class photos", "Sinf rasmlari", "Фотографии класса"),
 "photos_soon": L("Bul klasstıń súwretleri tez arada qosıladı.", "Photos of this class will be added soon.", "Bu sinf rasmlari tez orada qo‘shiladi.", "Фотографии этого класса скоро появятся."),
 "about_soon": L("Bul klass haqqında maǵlıwmat tez arada qosıladı.", "Information about this class will be added soon.", "Bu sinf haqida ma’lumot tez orada qo‘shiladi.", "Информация об этом классе скоро появится."),
 "about_h": L("Klass haqqında", "About the class", "Sinf haqida", "О классе"),
 "other_secs": L("Usı jıldıń basqa klassları", "Other sections this year", "Shu yilning boshqa sinflari", "Другие классы этого выпуска"),
 "sec_all": L("Barlıǵı", "All", "Barchasi", "Все"),
 "sec_none": L("Klassı kórsetilmegen", "Section not specified", "Sinfi ko‘rsatilmagan", "Класс не указан"),
 "sec_head": L("Klass basshısı", "Class teacher", "Sinf rahbari", "Классный руководитель"),
 "sec_lbl": L("{s}-klass", "Section {s}", "{s}-sinf", "{s} класс"),
 "classmates": L("Klasslaslar", "Classmates", "Sinfdoshlar", "Одноклассники"),
 "all_cls": L("Barlıq klasstı kóriw", "See the whole class", "Butun sinfni ko‘rish", "Весь выпуск"),
 "isyou_h": L("Bul sizbe?", "Is this you?", "Bu sizmisiz?", "Это вы?"),
 "isyou_p": L("Óz tariyxıńızdı, súwretińizdi qosıwdı yamasa maǵlıwmattı dúzetiw ya alıp taslawdı sorasańız, bizge jazıń.", "Send us your story and photo to complete this page, or ask us to correct or remove it.", "Hikoyangiz va rasmingizni qo‘shish yoki ma’lumotni tuzatish ya olib tashlashni so‘rash uchun bizga yozing.", "Пришлите историю и фото, чтобы дополнить страницу, или попросите исправить либо удалить её."),
 "add_story": L("Tariyx qosıw", "Add my story", "Hikoya qo‘shish", "Добавить историю"),
 "fix": L("Dúzetiw yamasa alıp taslaw", "Correct or remove", "Tuzatish yoki olib tashlash", "Исправить или удалить"),
 "grad": L("{y}-jılǵı pitkeriwshi", "Class of {y}", "{y}-yil bitiruvchisi", "Выпуск {y} года"),
 "soon": L("Tariyx tez arada qosıladı.", "Story coming soon.", "Hikoya tez orada qo‘shiladi.", "История скоро появится."),
 "read": L("Profildi kóriw", "View profile", "Profilni ko‘rish", "Открыть профиль"),
 "p_now": L("Házir", "Now", "Hozir", "Сейчас"),
 "p_path": L("Jolı", "Journey", "Yo‘li", "Путь"),
 "p_school": L("Mekteptegi jetiskenlikleri", "Achievements at school", "Maktabdagi yutuqlari", "Достижения в школе"),
 "p_advice": L("Oqıwshılarǵa másláhátı", "Advice for students", "O‘quvchilarga maslahati", "Совет ученикам"),
 "p_links": L("Siltemeler", "Links", "Havolalar", "Ссылки"),
 "p_grad": L("Kegeyli qánigelestirilgen mektebin pitkerdi", "Graduated from Kegeyli District Specialized School", "Kegeyli ixtisoslashtirilgan maktabini bitirdi", "Окончил(а) Кегейлийскую специализированную школу"),
 "p_uni": L("Oqıwǵa tústi", "Admitted to", "O‘qishga kirdi", "Поступил(а) в"),
 "p_back": L("Barlıq tariyxlar", "All stories", "Barcha hikoyalar", "Все истории"),
 "p_share": L("Siz de pitkeriwshi me? Tariyxıńızdı jiberiń", "Also a graduate? Share your story", "Siz ham bitiruvchimisiz? Hikoyangizni yuboring", "Тоже выпускник? Поделитесь историей"),
 "tmpl": L("Atı-familiya:\nPitkergen jılı:\nUniversitet hám qánigelik:\nTariyxım (2–3 gáp):\n(Súwret qosıp jiberiń)",
           "Name:\nGraduation year:\nUniversity and field of study:\nMy story (2–3 sentences):\n(Please attach a photo)",
           "Ism-familiya:\nBitirgan yili:\nUniversitet va yo‘nalish:\nHikoyam (2–3 gap):\n(Rasm biriktiring)",
           "Имя и фамилия:\nГод выпуска:\nВуз и направление:\nМоя история (2–3 предложения):\n(Прикрепите фото)"),
}
ASK = [  # icon path, text
 ('<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>', L("Atıńız hám pitkergen jılıńız", "Your name and graduation year", "Ismingiz va bitirgan yilingiz", "Имя и год выпуска")),
 ('<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>', L("Universitetińiz hám qánigeligińiz", "Your university and field of study", "Universitetingiz va yo‘nalishingiz", "Вуз и направление обучения")),
 ('<path d="M4 5h16v11H9l-4 4v-4H4z"/>', L("2–3 gáp: mektep sizge ne berdi?", "2–3 sentences: what did the school give you?", "2–3 gap: maktab sizga nima berdi?", "2–3 предложения: что вам дала школа?")),
 ('<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2"/><path d="M21 17l-5-5-9 7"/>', L("Súwretińiz (qálesańız)", "A photo (optional)", "Rasmingiz (ixtiyoriy)", "Фото (по желанию)")),
]


def _stats():
    tot = sum(n for _, n in G.YEARS)
    placed = [k for v in G.PLACED.values() for k, _ in v]
    uni = sum(1 for k in placed if G.INST[k][5] == "uni")
    return tot, uni, len(set(placed)), len({G.INST[k][4] for k in placed}), collections.Counter(placed)


def body(i, href, up, email, tg, svg):
    from urllib.parse import quote
    tot, uni, ninst, ncity, cnt = _stats()
    stats = "".join(f'<div><b>{n}</b><span>{l[i]}</span></div>' for n, l in ((tot, T["s_g"]), (uni, T["s_u"]), (ninst, T["s_i"]), (ncity, T["s_c"])))
    if published():
        cards = "".join(card(st, i, up, href) for st in published())
        stories = f'<div class="alsts">{cards}</div>'
    else:
        stories = (f'<div class="alsoon"><div class="card alsoonc"><span class="cgi" style="--c:#d97706">{svg("<path d=\'M4 5h16v11H9l-4 4v-4H4z\'/><path d=\'M8 9h8M8 12h5\'/>", 26)}</span>'
                   f'<div><h3>{T["soon_h"][i]}</h3><p>{T["soon_p"][i]}</p><a class="btn p" href="#share">{T["share_h"][i].split("?")[0]}? →</a></div></div>'
                   f'<div class="card alghost" aria-hidden="true"><span class="alg1"></span><span class="alg2"></span><span class="alg3"></span><span class="alg4"></span><em>{T["your"][i]}</em></div></div>')
    classes = ""
    for yy, _ in reversed(G.YEARS):
        ppl = [p for p in PEOPLE if p["y"] == yy]
        av = "".join(_avatar(p, up, ["kaa", "en", "uz", "ru"][i]) for p in ppl[:5])
        classes += (f'<a class="card alcc" href="{href(chref(yy))}"><span class="alccy">{_yr(yy)}</span><b>{T["cls"][i].format(y=_yr(yy))}</b>'
                    f'<span class="alccn">{len(ppl)} {T["c_people"][i]}</span><span class="alccav">{av}</span><span class="almore">{T["c_open"][i]} →</span></a>')
    top = cnt.most_common(8); mx = top[0][1]
    where = "".join(f'<li><div><b>{G.INST[k][i]}</b><span class="albar"><i style="width:{max(6, round(100 * n / mx))}%"></i></span></div><em>{n}</em></li>' for k, n in top)
    ask = "".join(f'<li><span class="mi" style="--mc:#0b5f78">{svg(ic, 20)}</span>{t[i]}</li>' for ic, t in ASK)
    mail = f'mailto:{email}?subject={quote(T["subj"][i])}&body={quote(T["tmpl"][i])}'
    return (f'<div class="alhero"><div><h2>{T["hero_h"][i]}</h2><p>{T["hero_p"][i]}</p></div>'
            f'<div class="alstats">{stats}</div><p class="alnote">{years(T["s_note"], G)[i]}</p></div>'
            f'<h2>{T["classes_h"][i]}</h2><div class="alclist">{classes}</div>'
            f'<h2>{T["stories_h"][i]}</h2>{stories}'
            f'<h2>{T["where_h"][i]}</h2><p>{T["where_p"][i]}</p><ol class="alwhere">{where}</ol>'
            f'<p class="btns"><a class="btn s" href="{href("graduates/")}">{T["all"][i]} →</a></p>'
            f'<div class="card alshare" id="share"><div><h2>{T["share_h"][i]}</h2><p>{T["share_p"][i]}</p><ul class="alask">{ask}</ul>'
            f'<div class="btns"><a class="btn p" href="{mail}">{T["mail"][i]} →</a><a class="btn s" href="{tg}" rel="noopener">Telegram</a></div></div>'
            f'<p class="alcons">{T["consent"][i]}</p></div>')


def profile(sub, i, up, href, email, tg, svg):
    from urllib.parse import quote
    p = PSUBS[sub]; lang = LANGS[i]; st = p["story"] or {}
    fld = G.FIELD[p["field"]] if p.get("field") else None
    city = G.CITY[G.INST[p["inst"]][4]][i] if p["inst"] and G.INST[p["inst"]][4] in G.CITY else ""
    chips = ((f'<a class="alchip alsecchip" href="{href(shref(p["y"], p["sec"]))}">{p["sec"]}</a>' if p["sec"] else "") + (f'<span class="alchip" style="--c:{fld[4]}">{fld[i]}</span>' if fld else "")
             + (f'<span class="alchip">{city}</span>' if city else ""))
    uni = G.INST[p["inst"]][i] if p["inst"] else T["no_inst"][i]
    head = (f'<div class="alprof"><div class="alpava">{_avatar(p, up, lang, big=True, photo=st.get("photo"))}</div><div>'
            f'<a class="alyear" href="{href(chref(p["y"]))}">{T["grad"][i].format(y=p["year"])}</a>'
            f'<h2>{name(p, lang)}</h2><p class="aluni">{uni}</p><div class="alchips">{chips}</div></div></div>')
    tl = (f'<li><b>{p["year"]}</b><span>{T["p_grad"][i]}' + (f' · {T["sec_lbl"][i].format(s=p["sec"])}' if p["sec"] else "")
          + (f'<small class="alhd">{T["sec_head"][i]}: {head_html(p["head"], lang, href)}</small>' if p["head"] else "") + '</span></li>')
    if p["inst"]:
        tl += f'<li><b>{p["year"]}</b><span>{T["p_uni"][i]} {G.INST[p["inst"]][i]}</span></li>'
    side = contact_html(st, i, svg)
    if st.get("now"):
        side += f'<div class="card alblk"><h3>{T["p_now"][i]}</h3><p>{st["now"][i]}</p></div>'
    side += f'<div class="card alblk"><h3>{T["p_path"][i]}</h3><ol class="altl">{tl}</ol></div>'
    if st.get("school"):
        side += f'<div class="card alblk"><h3>{T["p_school"][i]}</h3><ul class="alach">' + "".join(f"<li>{x[i]}</li>" for x in st["school"]) + "</ul></div>"
    # classmates (same class, up to 8, people with stories first)
    mates = [q for q in PEOPLE if q["y"] == p["y"] and q is not p]
    mates.sort(key=lambda q: (not (p["sec"] and q["sec"] == p["sec"]), q["story"] is None))
    mlist = "".join(f'<li><a href="{href(phref(q))}">{_avatar(q, up, lang)}<span>{name(q, lang)}</span></a></li>' for q in mates[:8])
    side += (f'<div class="card alblk"><h3>{T["classmates"][i]}</h3><ul class="almates">{mlist}</ul>'
             f'<a class="almore" href="{href(chref(p["y"]))}">{T["all_cls"][i]} ({len(mates) + 1}) →</a></div>')
    if p["story"]:
        main = (f'<blockquote class="alq"><span aria-hidden="true">“</span>{st["text"][i]}</blockquote>' if st.get("text")
                else "" if (st.get("gallery") or st.get("channel")) else f'<div class="card alq alqsoon"><span aria-hidden="true">“</span>{T["soon"][i]}</div>')
        main += channel_html(st, i, up, svg) + gallery_html(st, i, up, svg)
        if st.get("advice"):
            main += f'<div class="card aladv"><h3>{T["p_advice"][i]}</h3><p>{st["advice"][i]}</p></div>'
        if st.get("links"):
            main += "<p class='btns'>" + "".join(f'<a class="btn s" href="{u}" rel="noopener" target="_blank">{l} ↗</a>' for l, u in st["links"]) + "</p>"
    else:
        subj = quote(f'{T["subj"][i]} — {name(p, lang)} ({p["year"]})')
        main = (f'<div class="card alyou"><h3>{T["isyou_h"][i]}</h3><p>{T["isyou_p"][i]}</p><div class="btns">'
                f'<a class="btn p" href="mailto:{email}?subject={subj}&body={quote(T["tmpl"][i])}">{T["add_story"][i]} →</a>'
                f'<a class="btn s" href="mailto:{email}?subject={subj}">{T["fix"][i]}</a><a class="btn s" href="{tg}" rel="noopener">Telegram</a></div></div>')
    main += certs_html(p, i)
    return (head + f'<div class="alpgrid"><div>{main}</div><div class="alside">{side}</div></div>'
            f'<p class="btns" style="margin-top:26px"><a class="btn p" href="{href(SUB)}">← {T["p_back"][i]}</a>'
            f'<a class="btn s" href="{href(chref(p["y"]))}">{T["cls"][i].format(y=p["year"])} →</a></p>')


GT = {
 "gal": ("Turmısınan súwretler", "Photos from his life", "Hayotidan suratlar", "Фото из жизни"),
 "gal_p": ("Súwretti úlkeytiw ushın basıń.", "Tap a photo to open it full size.", "Rasmni kattalashtirish uchun bosing.", "Нажмите на фото, чтобы открыть его."),
 "ch": ("Telegram kanalı", "Telegram channel", "Telegram kanali", "Telegram-канал"),
 "subs": ("jazılıwshı", "subscribers", "obunachi", "подписчиков"),
 "open": ("Kanaldı ashıw", "Open the channel", "Kanalni ochish", "Открыть канал"),
 "res": ("Oqıwshılar nátiyjeleri", "Students’ results", "O‘quvchilar natijalari", "Результаты учеников"),
 "contact": ("Baylanıs", "Contact", "Bog‘lanish", "Связаться"),
 "contact_p": ("SAT boyınsha sorawlar hám sabaqlar ushın.", "For SAT questions and lessons.", "SAT bo‘yicha savollar va darslar uchun.", "По вопросам SAT и занятиям."),
 "write": ("Jazıw", "Message", "Yozish", "Написать"), "phone": ("Telefon", "Phone", "Telefon", "Телефон"), "call": ("Qońıraw", "Call", "Qo‘ng‘iroq", "Позвонить"),
 "close": ("Jabıw", "Close", "Yopish", "Закрыть"), "prev": ("Aldınǵı", "Previous", "Oldingi", "Назад"), "next": ("Keyingi", "Next", "Keyingi", "Вперёд"),
}
_TG = '<path d="M21.500 4.500 2.800 11.700c-1 .4-1 1.800.1 2.100l4.600 1.400 1.800 5.600c.3.900 1.400 1.100 2 .4l2.600-2.700 4.600 3.400c.800.600 1.900.100 2.100-.900L23 5.800c.2-1-.6-1.700-1.500-1.300z"/><path d="m7.500 15.200 10-7.200-7.700 8.600"/>'

_PH = '<path d="M5 3h4l2 5-2.500 1.500a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2"/>'

def contact_html(st, i, svg):
    c = st.get("contact")
    if not c:
        return ""
    rows = ""
    if c.get("tg"):
        rows += (f'<a class="alct tg" href="https://t.me/{c["tg"]}" rel="noopener" target="_blank"><span class="alcti">{svg(_TG, 20)}</span>'
                 f'<span><small>Telegram</small><b>@{c["tg"]}</b></span><em>{GT["write"][i]} ↗</em></a>')
    if c.get("phone"):
        p = c["phone"]; pf = f"{p[:4]} {p[4:6]} {p[6:9]} {p[9:11]} {p[11:]}" if len(p) == 13 else p
        rows += (f'<a class="alct ph" href="tel:{p}"><span class="alcti">{svg(_PH, 20)}</span>'
                 f'<span><small>{GT["phone"][i]}</small><b>{pf}</b></span><em>{GT["call"][i]}</em></a>')
    return f'<div class="card alblk alcts"><h3>{GT["contact"][i]}</h3><p class="alctp">{GT["contact_p"][i]}</p>{rows}</div>'

def channel_html(st, i, up, svg):
    c = st.get("channel")
    if not c:
        return ""
    return (f'<div class="card alch"><div class="alchh"><img src="{up}{c["logo"]}" alt="" width="64" height="64" loading="lazy">'
            f'<div><span class="alchk">{svg(_TG, 14)} {GT["ch"][i]}</span><h3>{c["name"]} 🚀</h3><a href="{c["url"]}" rel="noopener" target="_blank">{c["handle"]}</a></div>'
            f'<div class="alchs"><b>{c["subs"]}</b><small>{GT["subs"][i]}</small></div></div>'
            f'<p>{c["text"][i]}</p><div class="btns"><a class="btn p" href="{c["url"]}" rel="noopener" target="_blank">{svg(_TG, 16)} {GT["open"][i]} ↗</a>'
            f'<a class="btn s" href="{c["url"]}" rel="noopener" target="_blank">{GT["res"][i]} ↗</a></div></div>')

def gallery_html(st, i, up, svg):
    g = st.get("gallery") or []
    if not g:
        return ""
    items = "".join(f'<li class="algi{k}"><button type="button" data-k="{k}" data-src="{up}{f}" data-cap="{cap[i]}">'
                    f'<img src="{up}{f[:-4]}-s.jpg" alt="{cap[i]}" loading="lazy" decoding="async"><span>{cap[i]}</span></button></li>' for k, (f, cap) in enumerate(g))
    return (f'<section class="algsec"><h3>{GT["gal"][i]}</h3><p class="algp">{GT["gal_p"][i]}</p><ul class="algrid n{min(len(g), 5)}">{items}</ul>'
            f'<dialog class="allb" id="allb"><button type="button" class="allbx" aria-label="{GT["close"][i]}">×</button>'
            f'<button type="button" class="allbn p" aria-label="{GT["prev"][i]}">‹</button><figure><img alt=""><figcaption></figcaption></figure>'
            f'<button type="button" class="allbn n" aria-label="{GT["next"][i]}">›</button></dialog>'
            '<script>(function(){var d=document.getElementById("allb"),b=[].slice.call(document.querySelectorAll(".algrid button")),im=d.querySelector("img"),fc=d.querySelector("figcaption"),k=0;'
            'function sh(n){k=(n+b.length)%b.length;im.src=b[k].dataset.src;im.alt=b[k].dataset.cap;fc.textContent=(k+1)+" / "+b.length+" · "+b[k].dataset.cap}'
            'b.forEach(function(x){x.onclick=function(){sh(+x.dataset.k);d.showModal()}});'
            'd.querySelector(".p").onclick=function(){sh(k-1)};d.querySelector(".n").onclick=function(){sh(k+1)};d.querySelector(".allbx").onclick=function(){d.close()};'
            'd.addEventListener("click",function(e){if(e.target===d)d.close()});'
            'd.addEventListener("keydown",function(e){if(e.key=="ArrowLeft")sh(k-1);if(e.key=="ArrowRight")sh(k+1)});'
            'var x0=null;d.addEventListener("touchstart",function(e){x0=e.touches[0].clientX},{passive:true});'
            'd.addEventListener("touchend",function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>40)sh(k+(dx<0?1:-1));x0=null});})();</script></section>')

def _overview(ppl, i):
    uni = sum(1 for p in ppl if p["inst"] and G.INST[p["inst"]][5] == "uni")
    insts = collections.Counter(p["inst"] for p in ppl if p["inst"])
    fields = collections.Counter(p["field"] for p in ppl if p["field"])
    wc = sum(1 for p in ppl if p["certs"])
    stats = "".join(f'<div><b>{n}</b><span>{l[i]}</span></div>' for n, l in ((len(ppl), T["s_g"]), (uni, T["s_u"]), (len(insts), T["s_i"]), (wc, T["s_cert"])) if n or l is not T["s_cert"])
    fbar = "".join(f'<i style="--c:{G.FIELD[f][4]};flex:{n}" title="{G.FIELD[f][i]}: {n}"></i>' for f, n in fields.most_common())
    flegend = "".join(f'<li><span style="--c:{G.FIELD[f][4]}"></span>{G.FIELD[f][i]} <b>{n}</b></li>' for f, n in fields.most_common())
    where = "".join(f'<li><b>{G.INST[k][i]}</b><em>{n}</em></li>' for k, n in insts.most_common(5))
    charts = (f'<div class="alcgrid"><div class="card"><h3>{T["c_fields"][i]}</h3><div class="alfbar">{fbar}</div><ul class="alfleg">{flegend}</ul></div>'
              f'<div class="card"><h3>{T["c_where"][i]}</h3><ol class="alcw">{where}</ol></div></div>')
    return stats, charts

def _pcard(p, i, up, href):
    lang = LANGS[i]; fld = G.FIELD[p["field"]] if p["field"] else None
    return (f'<li data-q="{(name(p, lang) + " " + (G.INST[p["inst"]][i] if p["inst"] else "")).lower()}"><a class="card alpc{" has" if p["story"] else ""}" href="{href(phref(p))}">'
            f'{_avatar(p, up, lang, photo=(p["story"] or {}).get("photo"))}<span><b>{name(p, lang)}</b>'
            f'<small>{G.INST[p["inst"]][i] if p["inst"] else T["no_inst"][i]}</small>'
            + (f'<em style="--c:{fld[4]}">{fld[i]}</em>' if fld else "")
            + (f'<i class="alcn">★ {T["one_cert"][i] if len(p["certs"]) == 1 else T["n_cert"][i].format(n=len(p["certs"]))}</i>' if p["certs"] else "") + '</span></a></li>')

_CAM = '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.500"/>'

def _info_block(info, i, up, svg):
    """About text and photos of a class or section (photos placeholder until they are added)."""
    out = ""
    if info.get("about"):
        out += f'<div class="card alabout"><h3>{T["about_h"][i]}</h3><p>{info["about"][i]}</p></div>'
    else:
        out += f'<div class="card alabout alsoonab"><h3>{T["about_h"][i]}</h3><p>{T["about_soon"][i]}</p></div>'
    ph = info.get("photos") or []
    if ph:
        out += (f'<h2>{T["photos_h"][i]}</h2><div class="alphotos{" one" if len(ph) == 1 else ""}">' + "".join(
            f'<a href="{img(up, f)}" target="_blank" rel="noopener"><img src="{img(up, f)}" alt="{T["photos_h"][i]} {k + 1}" loading="lazy" decoding="async"></a>' for k, f in enumerate(ph)) + "</div>")
    else:
        out += f'<div class="card alphsoon"><span class="cgi" style="--c:#0b5f78">{svg(_CAM, 24)}</span><div><h3>{T["photos_h"][i]}</h3><p>{T["photos_soon"][i]}</p></div></div>'
    return out

_FILTER_JS = ("<script>(function(){var q=document.getElementById('alq'),e=document.getElementById('alqe'),S=[].slice.call(document.querySelectorAll('.alsec')),B=[].slice.call(document.querySelectorAll('.alsecs .chip')),cur='';"
              "function run(){var v=q?q.value.trim().toLowerCase():'',n=0;var G=S.length?S:[document];G.forEach(function(g){var vis=0,on=!cur||!g.dataset||g.dataset.s===cur;"
              "[].slice.call(g.querySelectorAll('.alpcs li')).forEach(function(li){var ok=on&&(!v||li.dataset.q.indexOf(v)>-1);li.hidden=!ok;if(ok){vis++;n++}});if(g.dataset)g.hidden=!vis});if(e)e.hidden=n>0}"
              "B.forEach(function(b){b.onclick=function(){cur=b.dataset.s;B.forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b)});run()}});"
              "if(q)q.addEventListener('input',run)})();</script>")


def pcrumbs(sub, i, href):
    p = PSUBS[sub]; sep = ' <span aria-hidden="true">›</span> '
    out = f'<a href="{href(SUB)}">{NAME[i]}</a>{sep}<a href="{href(chref(p["y"]))}">{T["cls"][i].format(y=p["year"])}</a>{sep}'
    if p["sec"]:
        out += f'<a href="{href(shref(p["y"], p["sec"]))}">{p["sec"]}</a>{sep}'
    return out


def section_page(sub, i, up, href, svg):
    y, sec = SSUBS[sub]; lang = LANGS[i]; info = SECS[y][sec]
    ppl = [p for p in PEOPLE if p["y"] == y and p["sec"] == sec]
    stats, charts = _overview(ppl, i)
    hd = info.get("head")
    head = teacher_card(hd, i, up, href) if hd else ""
    sibs = "".join(f'<a class="chip{" on" if sx == sec else ""}" href="{href(shref(y, sx))}">{sx} <em>{len(SECS[y][sx]["names"])}</em></a>' for sx in sorted(SECS[y]))
    stories = [p for p in ppl if p["story"]]
    sblock = (f'<h2>{T["c_stories"][i]}</h2><div class="alsts">' + "".join(card(p["story"], i, up, href) for p in stories) + "</div>") if stories else ""
    grid = "".join(_pcard(p, i, up, href) for p in sorted(ppl, key=lambda p: name(p, lang)))
    return (f'<div class="chips alcls"><a class="chip" href="{href(chref(y))}">← {T["cls"][i].format(y=_yr(y))}</a>{sibs}</div>'
            f'<div class="alhero alchero alsechero"><div class="alsectop"><div><span class="alsecbig">{sec}</span><h2>{T["cls"][i].format(y=_yr(y))}</h2></div>{head}</div>'
            f'<div class="alstats">{stats}</div></div>'
            + _info_block(info, i, up, svg) + charts + sblock +
            f'<div class="alchead"><h2>{T["c_list"][i]} <span>{len(ppl)}</span></h2><input type="search" id="alq" placeholder="{T["c_find"][i]}" aria-label="{T["c_find"][i]}"></div>'
            f'<ul class="alpcs">{grid}</ul><p id="alqe" class="note" hidden>{T["c_none"][i]}</p>{_FILTER_JS}')


def class_page(sub, i, up, href, svg=None):
    y = CSUBS[sub]; lang = LANGS[i]; ppl = [p for p in PEOPLE if p["y"] == y]
    uni = sum(1 for p in ppl if p["inst"] and G.INST[p["inst"]][5] == "uni")
    insts = collections.Counter(p["inst"] for p in ppl if p["inst"])
    fields = collections.Counter(p["field"] for p in ppl if p["field"])
    wc = sum(1 for p in ppl if p["certs"])
    stats = "".join(f'<div><b>{n}</b><span>{l[i]}</span></div>' for n, l in ((len(ppl), T["s_g"]), (uni, T["s_u"]), (len(insts), T["s_i"]), (wc, T["s_cert"])))
    tot = sum(fields.values()) or 1
    fbar = "".join(f'<i style="--c:{G.FIELD[f][4]};flex:{n}" title="{G.FIELD[f][i]}: {n}"></i>' for f, n in fields.most_common())
    flegend = "".join(f'<li><span style="--c:{G.FIELD[f][4]}"></span>{G.FIELD[f][i]} <b>{n}</b></li>' for f, n in fields.most_common())
    top = insts.most_common(5)
    where = "".join(f'<li><b>{G.INST[k][i]}</b><em>{n}</em></li>' for k, n in top)
    stories = [p for p in ppl if p["story"]]
    sblock = (f'<h2>{T["c_stories"][i]}</h2><div class="alsts">' + "".join(card(p["story"], i, up, href) for p in stories) + "</div>") if stories else ""
    def pcard(p):
        fld = G.FIELD[p["field"]] if p["field"] else None
        return (f'<li data-q="{(name(p, lang) + " " + (G.INST[p["inst"]][i] if p["inst"] else "")).lower()}"><a class="card alpc{" has" if p["story"] else ""}" href="{href(phref(p))}">'
                f'{_avatar(p, up, lang, photo=(p["story"] or {}).get("photo"))}<span><b>{name(p, lang)}</b>'
                f'<small>{G.INST[p["inst"]][i] if p["inst"] else T["no_inst"][i]}</small>'
                + (f'<em style="--c:{fld[4]}">{fld[i]}</em>' if fld else "")
                + (f'<i class="alcn">★ {T["one_cert"][i] if len(p["certs"]) == 1 else T["n_cert"][i].format(n=len(p["certs"]))}</i>' if p["certs"] else "") + '</span></a></li>')
    secs = sorted({p["sec"] for p in ppl if p["sec"]})
    if secs:
        groups = [(sx, [p for p in ppl if p["sec"] == sx]) for sx in secs] + ([(None, [p for p in ppl if not p["sec"]])] if any(not p["sec"] for p in ppl) else [])
        tabs = f'<button type="button" class="chip on" data-s="">{T["sec_all"][i]} <em>{len(ppl)}</em></button>' + "".join(
            f'<button type="button" class="chip" data-s="{sx or "-"}">{sx or T["sec_none"][i]} <em>{len(g)}</em></button>' for sx, g in groups)
        grid = ""
        for sx, g in groups:
            hd = g[0]["head"] if sx else None
            hdr = (f'<div class="alsech"><h3>{T["sec_lbl"][i].format(s=sx) if sx else T["sec_none"][i]} <span>{len(g)}</span></h3>'
                   + (f'<p>{T["sec_head"][i]}: <b>{head_html(hd, lang, href)}</b></p>' if hd else "")
                   + (f'<a class="btn s alsecbtn" href="{href(shref(y, sx))}">{T["sec_open"][i]} →</a>' if sx else "") + '</div>')
            grid += f'<div class="alsec" data-s="{sx or "-"}">{hdr}<ul class="alpcs">' + "".join(pcard(p) for p in sorted(g, key=lambda p: name(p, lang))) + "</ul></div>"
        tabs = f'<div class="chips alsecs" role="group">{tabs}</div>'
    else:
        tabs = ""
        grid = '<ul class="alpcs">' + "".join(pcard(p) for p in sorted(ppl, key=lambda p: name(p, lang))) + "</ul>"
    others = "".join(f'<a class="chip{" on" if yy == y else ""}" href="{href(chref(yy))}" aria-label="{T["cls"][i].format(y=_yr(yy))}">{_yr(yy)}</a>' for yy, _ in G.YEARS)
    js = ("<script>(function(){var q=document.getElementById('alq'),e=document.getElementById('alqe'),S=[].slice.call(document.querySelectorAll('.alsec')),B=[].slice.call(document.querySelectorAll('.alsecs .chip')),cur='';"
          "function run(){var v=q?q.value.trim().toLowerCase():'',n=0;var G=S.length?S:[document];G.forEach(function(g){var vis=0,on=!cur||!g.dataset||g.dataset.s===cur;"
          "[].slice.call(g.querySelectorAll('.alpcs li')).forEach(function(li){var ok=on&&(!v||li.dataset.q.indexOf(v)>-1);li.hidden=!ok;if(ok){vis++;n++}});if(g.dataset)g.hidden=!vis});if(e)e.hidden=n>0}"
          "B.forEach(function(b){b.onclick=function(){cur=b.dataset.s;B.forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b)});run()}});"
          "if(q)q.addEventListener('input',run)})();</script>")
    cinfo = getattr(G, "CLASS_INFO", {}).get(y)
    seccards = ""
    if secs:
        for sx in secs:
            sp = [p for p in ppl if p["sec"] == sx]; h_ = SECS[y][sx].get("head"); ph = SECS[y][sx].get("photos") or []
            cover = f'<img src="{img(up, ph[0])}" alt="" loading="lazy">' if ph else f'<span class="alsccam">{svg(_CAM, 30) if svg else ""}</span>'
            seccards += (f'<a class="card alsc" href="{href(shref(y, sx))}"><span class="alsccov">{cover}<b>{sx}</b></span>'
                         f'<span class="alscb"><b>{T["sec_lbl"][i].format(s=sx)}</b><small>{len(sp)} {T["c_people"][i]}</small>'
                         + (f'<small>{T["sec_head"][i]}: {TE_shown(h_, lang)}</small>' if h_ else "") + f'<span class="almore">{T["sec_open"][i]} →</span></span></a>')
        seccards = f'<h2>{T["classes_h2"][i]}</h2><div class="alscs">{seccards}</div>'
    hd0 = (cinfo or {}).get("head")
    return (f'<div class="chips alcls">{others}</div>'
            f'<div class="alhero alchero"><div><h2>{T["cls"][i].format(y=_yr(y))}</h2><p>{T["cls_desc"][i].format(y=_yr(y), n=len(ppl))}</p>'
            + (f'<p class="alshd">{T["sec_head"][i]}: <b>{head_html(hd0, lang, href)}</b></p>' if hd0 else "") + f'</div>'
            f'<div class="alstats">{stats}</div></div>'
            + seccards + (_info_block(cinfo, i, up, svg) if (cinfo is not None and svg) else "") +
            f'<div class="alcgrid"><div class="card"><h3>{T["c_fields"][i]}</h3><div class="alfbar">{fbar}</div><ul class="alfleg">{flegend}</ul></div>'
            f'<div class="card"><h3>{T["c_where"][i]}</h3><ol class="alcw">{where}</ol></div></div>'
            + sblock +
            f'<div class="alchead"><h2>{T["c_list"][i]} <span>{len(ppl)}</span></h2><input type="search" id="alq" placeholder="{T["c_find"][i]}" aria-label="{T["c_find"][i]}"></div>'
            f'{tabs}{grid}<p id="alqe" class="note" hidden>{T["c_none"][i]}</p>{js}')
