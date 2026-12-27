# Student projects page (projects/): books, research, apps and other things our students have made.
# Add a project to PROJECTS; files go to files/projects/.
import html as _html
import heroplay as HPV

SUB = "projects/"
L = lambda a, b, c, d: (a, b, c, d)
esc = _html.escape
NAME = L("Oqıwshılar joybarları", "Student projects", "O‘quvchilar loyihalari", "Проекты учеников")
DESC = L("Kegeyli rayonı qánigelestirilgen mektebi oqıwshılarınıń joybarları: kitaplar, izertlewler, qosımshalar hám basqa da dóretpeler.",
         "Projects by students of Kegeyli District Specialized School: books, research, apps and other things they have created.",
         "Kegeyli tumani ixtisoslashtirilgan maktabi o‘quvchilarining loyihalari: kitoblar, tadqiqotlar, ilovalar va boshqa ijod namunalari.",
         "Проекты учеников Кегейлийской специализированной школы: книги, исследования, приложения и другие работы.")

KIND = {"book": (L("Kitap", "Book", "Kitob", "Книга"), "#b45309"),
        "research": (L("Izertlew", "Research", "Tadqiqot", "Исследование"), "#0b5f78"),
        "app": (L("Qosımsha", "App", "Ilova", "Приложение"), "#7c3aed")}

import json as _json, os as _os, re as _re
_DIR = _os.path.dirname(_os.path.abspath(__file__))
_BOOK = _json.load(open(_os.path.join(_DIR, "book_komfort.json"), encoding="utf-8"))


def _inl(t):
    t = esc(t, quote=False)
    t = _re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", t)
    t = _re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = _re.sub(r"==(.+?)==", r"<mark>\1</mark>", t)
    return _re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)


def _mini(path):
    """Translated book: '@@@ Title' starts a chapter; '## ' h3, '! ' big line, '- ' list item, [[IMG:x]] picture; **b** ==mark== *em*."""
    out, cur, ul = [], None, False
    for ln in open(_os.path.join(_DIR, path), encoding="utf-8").read().splitlines():
        ln = ln.strip()
        if not ln:
            continue
        if ln.startswith("@@@ "):
            cur = [ln[4:].strip(), []]; out.append(cur); ul = False; continue
        b = cur[1]
        if ln.startswith("- "):
            if not ul:
                b.append("<ul>"); ul = True
            b.append(f"<li>{_inl(ln[2:])}</li>"); continue
        if ul:
            b.append("</ul>"); ul = False
        if ln.startswith("## "):
            b.append(f"<h3>{_inl(ln[3:])}</h3>")
        elif ln.startswith("! "):
            b.append(f'<p class="bkbig">{_inl(ln[2:])}</p>')
        elif _re.fullmatch(r"\[\[IMG:\w+\]\]", ln):
            b.append(ln)
        else:
            b.append(f"<p>{_inl(ln)}</p>")
    for c in out:
        if c[1] and c[1][-1] != "</ul>" and ul:
            pass
    res = []
    for t, b in out:
        h = "\n".join(b)
        if h.count("<ul>") > h.count("</ul>"):
            h += "</ul>"
        res.append([t, h])
    return res


_BOOK_L = [_BOOK] + [_mini(f"book_komfort_{x}.txt") for x in ("en", "uz", "ru")]
assert all(len(b) == len(_BOOK) for b in _BOOK_L), [len(b) for b in _BOOK_L]

PROJECTS = [
 dict(slug="komfort-zonani-joq-etiw", kind="book", date="2026-12-04",
      title="Komfort zonanı joq etiw", sub="Sen vs KOMFORT",
      title_l=L("Komfort zonanı joq etiw", "Destroy Your Comfort Zone", "Komfort zonani yo‘q qilish", "Уничтожь зону комфорта"),
      quote_l=L("Miy ushın tanıs jamanlıq belgisiz jaqsılıqtan abzal.", "For the brain, a familiar bad is better than an unknown good.",
                "Miya uchun tanish yomonlik noma’lum yaxshilikdan afzal.", "Для мозга знакомое плохое лучше неизвестного хорошего."),
      covcap=L("KOMFORT arzıwlardı joq etedi.", "COMFORT destroys dreams.", "KOMFORT orzularni yo‘q qiladi.", "КОМФОРТ убивает мечты."),
      ch_l=_BOOK_L,
      author="Islam Sarsenbaev", profile="classes/8-b/sarsenbayev-islambek/", cls="8-B",
      cover="photos/projects/komfort/image1.jpg", imgdir="photos/projects/komfort/",
      author_t=L("«S | P» joybarınıń dóretiwshisi", "Creator of the S | P project", "«S | P» loyihasi asoschisi", "Создатель проекта «S | P»"),
      lang=L("Qaraqalpaq tilinde", "In English · original in Karakalpak", "O‘zbek tilida · asli qoraqalpoqcha", "На русском · оригинал на каракалпакском"),
      text=L("Komfort zona degen ne, ol qalay payda boladı hám onnan qalay shıǵıwǵa boladı — jaslarǵa arnalǵan motivaciyalıq qollanba. Avtor óz tájiriybesinen, ápiwayı mısallar hám belgili adamlardıń turmısınan alınǵan waqıyalar arqalı túsindiredi.",
             "What the comfort zone is, where it comes from and how to get out of it — a motivational guide for young people. The author explains it through his own experience, simple examples and stories from the lives of well-known people.",
             "Komfort zona nima, u qanday paydo bo‘ladi va undan qanday chiqish mumkin — yoshlar uchun motivatsion qo‘llanma. Muallif o‘z tajribasi, oddiy misollar va mashhur insonlar hayotidan olingan voqealar orqali tushuntiradi.",
             "Что такое зона комфорта, откуда она берётся и как из неё выйти — мотивационное пособие для молодёжи. Автор объясняет это на своём опыте, простых примерах и историях из жизни известных людей."),
      quote="Miy ushın tanıs jamanlıq belgisiz jaqsılıqtan abzal.",
      chapters=_BOOK),
]
for _p in PROJECTS:
    _p["sub_"] = f"{SUB}{_p['slug']}/"
    _p["csubs"] = [f"{_p['sub_']}{n + 1}/" for n in range(len(_p["chapters"]))]
    _p["words"] = [len(_re.sub(r"<[^>]+>", " ", h).split()) for _, h in _p["chapters"]]
SUBS = [SUB] + [x for p in PROJECTS for x in [p["sub_"]] + p["csubs"]]
_BY = {}
for _p in PROJECTS:
    _BY[_p["sub_"]] = (_p, None)
    for _n, _c in enumerate(_p["csubs"]):
        _BY[_c] = (_p, _n)
import tprofile as _TP
_LB = _TP.LB_JS
mins = lambda w: max(1, round(w / 180))
_tt = lambda p, i: p.get("title_l", (p["title"],) * 4)[i]
_ch = lambda p, i: p.get("ch_l", [p["chapters"]] * 4)[i]
LANG = ("kaa", "en", "uz", "ru")


def _cmt(p, i, n=None):
    import news as _NW
    key = f'{p["date"]}-{p["slug"]}' + ("" if n is None else f"-{n + 1}")
    return f'<div class="bkcm">{_NW.comments(None, i, key)}</div>' 

T = {
 "lead": L("Oqıwshılarımız tek sabaq oqımaydı — olar kitap jazadı, izertlew ótkeredi, qosımshalar hám joybarlar dúzedi. Bul jerde olardıń jumısları menen tanısıń.",
           "Our students don’t only study — they write books, do research and build apps and projects. Here you can explore their work.",
           "O‘quvchilarimiz faqat dars o‘qimaydi — ular kitob yozadi, tadqiqot o‘tkazadi, ilovalar va loyihalar yaratadi. Bu yerda ularning ishlari bilan tanishing.",
           "Наши ученики не только учатся — они пишут книги, проводят исследования, создают приложения и проекты. Здесь можно познакомиться с их работами."),
 "all": L("Barlıǵı", "All", "Barchasi", "Все"),
 "read": L("Kitaptı oqıw (PDF)", "Read the book (PDF)", "Kitobni o‘qish (PDF)", "Читать книгу (PDF)"),
 "pages": L("{n} bet", "{n} pages", "{n} bet", "{n} стр."),
 "free": L("Biypul", "Free", "Bepul", "Бесплатно"),
 "toc": L("Mazmunı", "Contents", "Mundarija", "Содержание"),
 "tg": L("Avtordıń Telegram kanalı", "The author’s Telegram channel", "Muallifning Telegram kanali", "Telegram-канал автора"),
 "added": L("Qosıldı", "Added", "Qo‘shildi", "Добавлено"),
 "cta_h": L("Seniń de joybarıń bar ma?", "Do you have a project too?", "Sening ham loyihang bormi?", "У тебя тоже есть проект?"),
 "cta_p": L("Kitap, izertlew, sayt, qosımsha, robot yamasa basqa bir dóretpe — mektep másláhátshisine jiberiń, biz onı usı bette járiyalaymız.",
            "A book, research, a website, an app, a robot or anything else you made — send it to the school counselor and we will publish it on this page.",
            "Kitob, tadqiqot, sayt, ilova, robot yoki boshqa ijod namunasi — maktab maslahatchisiga yuboring, biz uni shu sahifada e’lon qilamiz.",
            "Книга, исследование, сайт, приложение, робот или что-то другое — отправь школьному консультанту, и мы опубликуем это на этой странице."),
 "cta_b": L("Baylanısıw", "Contact us", "Bog‘lanish", "Связаться"),
}


T.update({
 "start": L("Oqıwdı baslaw", "Start reading", "O‘qishni boshlash", "Начать читать"),
 "cont": L("Dawam ettiriw", "Continue reading", "Davom ettirish", "Продолжить"),
 "chap": L("{n} bólim", "{n} chapters", "{n} bo‘lim", "{n} глав"),
 "min": L("{n} min", "{n} min", "{n} daq", "{n} мин"),
 "minread": L("{n} minut oqıw", "{n} min read", "{n} daqiqa o‘qish", "{n} мин чтения"),
 "chn": L("{n}-bólim", "Chapter {n}", "{n}-bo‘lim", "Глава {n}"),
 "of": L("{n} / {t}", "{n} of {t}", "{n} / {t}", "{n} из {t}"),
 "prev": L("Aldıńǵı bólim", "Previous chapter", "Oldingi bo‘lim", "Предыдущая глава"),
 "next": L("Keyingi bólim", "Next chapter", "Keyingi bo‘lim", "Следующая глава"),
 "toc_b": L("Kitaptıń mazmunı", "Table of contents", "Kitob mundarijasi", "Содержание книги"),
 "in": L("Bul bólimde", "In this chapter", "Bu bo‘limda", "В этой главе"),
 "read_d": L("oqıldı", "read", "o‘qildi", "прочитано"),
 "done": L("Kitap tamam! Raxmet, aqırına shekem oqıdıńız.", "You’ve finished the book! Thank you for reading to the end.", "Kitob tugadi! Oxirigacha o‘qiganingiz uchun rahmat.", "Книга прочитана! Спасибо, что дочитали до конца."),
 "by": L("Avtor", "Author", "Muallif", "Автор"),
 "kaa": L("", "Translated from the Karakalpak original by the school. Switch the site language to read it in Karakalpak, Uzbek or Russian.",
          "Qoraqalpoqcha asl nusxadan maktab tomonidan tarjima qilingan. Boshqa tilda o‘qish uchun sayt tilini almashtiring.",
          "Перевод с каракалпакского оригинала выполнен школой. Чтобы читать на другом языке, переключите язык сайта."),
 "font": L("Shrift ólshemi", "Text size", "Shrift o‘lchami", "Размер текста"),
 "share": L("Bólisiw", "Share", "Ulashish", "Поделиться"),
 "copied": L("Silteme kóshirildi", "Link copied", "Havola nusxalandi", "Ссылка скопирована"),
 "about": L("Kitap haqqında", "About the book", "Kitob haqida", "О книге"),
 "edited": L("Tekst mektep tárepinen redakciyalanǵan.", "The text has been proofread by the school.", "Matn maktab tomonidan tahrir qilingan.", "Текст отредактирован школой."),
 "progress": L("Siziń progresińiz", "Your progress", "Sizning yutug‘ingiz", "Ваш прогресс"),
})
T.update({"pdf": L("PDF júklep alıw", "Download PDF", "PDF yuklab olish", "Скачать PDF"),
 "orig": L("Kitaptıń muqabası", "The book’s cover", "Kitob muqovasi", "Обложка книги"),
 "zoom": L("Úlkeytiw ushın basıń", "Tap to enlarge", "Kattalashtirish uchun bosing", "Нажмите, чтобы увеличить")})
I_DL = '<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>'
I_BOOK = '<path d="M4 19V5a2 2 0 0 1 2-2h12v16H6a2 2 0 0 0-2 2zm0 0a2 2 0 0 0 2 2h12"/>'
I_TG = '<path d="M21.500 4.500 2.800 11.700c-1 .4-1 1.800.1 2.100l4.600 1.400 1.800 5.600c.3.900 1.400 1.100 2 .4l2.600-2.700 4.600 3.400c.800.600 1.900.100 2.100-.900L23 5.800c.2-1-.6-1.700-1.500-1.300z"/>'
I_CLK = '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'
I_ARR = '<path d="M5 12h14M13 6l6 6-6 6"/>'
I_SH = '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.600 13.500 6.800 4M15.400 6.500l-6.800 4"/>'


def name(sub, i):
    if sub == SUB:
        return NAME[i]
    p, n = _BY[sub]
    return _tt(p, i) if n is None else _ch(p, i)[n][0]


def desc(sub, i):
    if sub == SUB:
        return DESC[i]
    p, n = _BY[sub]
    if n is None:
        return f'{_tt(p, i)} — {p["author"]}. {p["text"][i]}'
    txt = _re.sub(r"<[^>]+>|\[\[IMG:\w+\]\]", " ", _ch(p, i)[n][1]); txt = " ".join(txt.split())
    return f'{_tt(p, i)} · {T["chn"][i].format(n=n + 1)}: {txt[:150].rsplit(" ", 1)[0]}…'


def crumbs(sub, i, h):
    p, n = _BY[sub]
    c = f'<a href="{h(SUB)}">{NAME[i]}</a> <span aria-hidden="true">›</span> '
    if n is not None:
        c += f'<a href="{h(p["sub_"])}">{esc(_tt(p, i))}</a> <span aria-hidden="true">›</span> '
    return c


def _cover(p, kn, i, big=False):
    return (f'<div class="pjcover{" big" if big else ""}" aria-hidden="true"><span class="pjk">{kn[i]}</span><b>{esc(_tt(p, i))}</b><i>{esc(p.get("sub", ""))}</i>'
            f'<small>{esc(p["author"])} · 2026</small></div>')


def _author(p, i, href=None):
    nm = esc(p["author"]) + (f' ({p["cls"]})' if p.get("cls") else "")
    if href and p.get("profile"):
        nm = f'<a href="{href(p["profile"])}">{nm}</a>'
    return f'{nm} <span>· {p["author_t"][i]}</span>'


# The school's own video "What Our Students Make" (YouTube, English, 1 minute); the picture is a frame of it
VIDEO = "jCwPYkC1dMk"
V_H = L("Oqıwshılarımız ne jaratadı?", "What our students make", "O‘quvchilarimiz nima yaratadi?", "Что создают наши ученики")
V_P = L("Bir minutlıq video: 8-klass oqıwshısınıń kitabı, «Jıldırım» jurnalı hám «Jas akademikler» klubı.", "A one-minute video: a book by a grade 8 student, our magazine Jıldırım and the Young Academicians club.",
        "Bir daqiqalik video: 8-sinf o‘quvchisining kitobi, «Jıldırım» jurnali va «Yosh akademiklar» to‘garagi.", "Минутное видео: книга ученика 8 класса, журнал «Jıldırım» и клуб «Юные академики».")
V_J = L("«Jıldırım» jurnalın oqıw", "Read the magazine Jıldırım", "«Jıldırım» jurnalini o‘qish", "Читать журнал «Jıldırım»")
V_CSS = """<style>.pjvid{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:20px 32px;align-items:center;margin:28px 0}.pjvid h2{margin:0 0 10px}.pjvid p{margin:0 0 12px;font-size:17px;line-height:1.55}.pjvid a:not(.hpv-b){color:var(--teal);font-weight:600}
@media(max-width:760px){.pjvid{grid-template-columns:minmax(0,1fr)}}</style>"""


def body(sub, i, up, href, svg):
    if sub != SUB:
        p, n = _BY[sub]
        return book_page(p, i, up, href, svg) if n is None else chapter_page(p, n, i, up, href, svg)
    K = {"kaa": 0}
    X = {
     "hero_k": L("Oqıwshılar dóretpeleri", "Made by our students", "O‘quvchilar ijodi", "Создано учениками"),
     "hero_h": L("Oqıwshılarımız jaratqan nárseler", "Things our students have created", "O‘quvchilarimiz yaratgan narsalar", "Что создают наши ученики"),
     "s_proj": L("joybar", "projects", "loyiha", "проектов"), "s_auth": L("avtor", "authors", "muallif", "авторов"),
     "s_chap": L("bólim oqıwǵa", "chapters to read", "bo‘lim o‘qish uchun", "глав для чтения"), "s_min": L("minut oqıw", "minutes of reading", "daqiqa o‘qish", "минут чтения"),
     "feat": L("Saylanǵan joybar", "Featured project", "Tanlangan loyiha", "Избранный проект"),
     "chs": L("Bólimler", "Chapters", "Bo‘limlar", "Главы"), "more": L("+ taǵı {n} bólim", "+ {n} more chapters", "+ yana {n} bo‘lim", "+ ещё {n} глав"),
     "soon_h": L("Jaqında bul jerde", "Coming soon", "Tez orada", "Скоро здесь"),
     "soon_p": L("Bul bólimler seniń joybarıńdı kútip tur.", "These sections are waiting for your project.", "Bu bo‘limlar sening loyihangni kutmoqda.", "Эти разделы ждут твой проект."),
     "how_h": L("Joybarıńdı qalay járiyalaw kerek?", "How to publish your project", "Loyihangni qanday e’lon qilish mumkin?", "Как опубликовать свой проект"),
     "st1": (L("Jarat", "Create", "Yarat", "Создай"), L("Kitap, izertlew, sayt, qosımsha, robot yamasa kórkem shıǵarma — óz jumısıń bolsın.", "A book, research, a website, an app, a robot or an artwork — it must be your own work.", "Kitob, tadqiqot, sayt, ilova, robot yoki badiiy asar — o‘z ishing bo‘lsin.", "Книга, исследование, сайт, приложение, робот или творческая работа — главное, чтобы своя.")),
     "st2": (L("Jiber", "Send it", "Yubor", "Отправь"), L("Fayllarıńdı mektep másláhátshisine Telegram arqalı jiber.", "Send your files to the school counselor on Telegram.", "Fayllaringni maktab maslahatchisiga Telegram orqali yubor.", "Отправь файлы школьному консультанту в Telegram.")),
     "st3": (L("Biz tayarlaymız", "We prepare it", "Biz tayyorlaymiz", "Мы подготовим"), L("Teksti redakciyalap, saytqa ádemi bet etip tayarlaymız.", "We proofread it and turn it into a well-designed page on the site.", "Matnni tahrirlab, saytda chiroyli sahifa qilib tayyorlaymiz.", "Мы отредактируем текст и сделаем красивую страницу на сайте.")),
     "st4": (L("Járiyalanadı", "Published", "E’lon qilinadi", "Публикация"), L("Joybarıń usı bette hám profilińde kórinedi.", "Your project appears on this page and on your profile.", "Loyihang shu sahifada va profilingda ko‘rinadi.", "Проект появится на этой странице и в твоём профиле.")),
    }
    kinds = list(KIND)
    have = {p["kind"] for p in PROJECTS}
    nauth = len({p["author"] for p in PROJECTS})
    nch = sum(len(p["chapters"]) for p in PROJECTS); nmin = sum(mins(sum(p["words"])) for p in PROJECTS)
    stats = "".join(f'<div><b>{v}</b><span>{l}</span></div>' for v, l in ((len(PROJECTS), X["s_proj"][i]), (nauth, X["s_auth"][i]), (nch, X["s_chap"][i]), (nmin, X["s_min"][i])))
    hero = (f'<section class="pjhero"><div><span class="pjhk">{X["hero_k"][i]}</span><h2>{X["hero_h"][i]}</h2><p>{T["lead"][i]}</p></div>'
            f'<div class="pjst">{stats}</div></section>')
    chips = f'<button type="button" class="pjf on" data-k="">{T["all"][i]} <em>{len(PROJECTS)}</em></button>' + "".join(
        f'<button type="button" class="pjf" data-k="{k}" style="--ac:{KIND[k][1]}"{"" if k in have else " disabled"}>{KIND[k][0][i]} <em>{sum(1 for p in PROJECTS if p["kind"] == k)}</em></button>' for k in kinds)
    cards = ""
    for p in PROJECTS:
        kn, col = KIND[p["kind"]]
        meta = " · ".join((p["lang"][i], T["chap"][i].format(n=len(p["chapters"])), T["minread"][i].format(n=mins(sum(p["words"])))))
        chl = "".join(f'<li data-n="{n + 1}"><a href="{href(p["csubs"][n])}"><span>{n + 1:02d}</span>{esc(_ch(p, i)[n][0])}</a></li>' for n in range(min(4, len(p["chapters"]))))
        more = len(p["chapters"]) - 4
        cov = (f'<span class="pjphoto"><img src="{up}{p["cover"]}" alt="" loading="lazy"></span>' if p.get("cover") else "")
        cards += (f'<article class="pj pjfeat" data-k="{p["kind"]}" data-slug="{p["slug"]}" data-t="{len(p["chapters"])}" style="--ac:{col}">'
                  f'<a href="{href(p["sub_"])}" class="pjcl" tabindex="-1">{_cover(p, kn, i)}{cov}</a>'
                  f'<div class="pjb"><span class="pjtag">★ {X["feat"][i]} · {svg(I_BOOK, 14)} {kn[i]}</span><h2><a href="{href(p["sub_"])}">{esc(_tt(p, i))}</a></h2>'
                  f'<p class="pja">{_author(p, i, href)}</p><p class="pjm">{meta}</p>'
                  f'<p>{p["text"][i]}</p><blockquote class="pjq">“{esc(p.get("quote_l", (p.get("quote", ""),) * 4)[i])}”</blockquote>'
                  f'<div class="pjch"><b>{X["chs"][i]}</b><ol>{chl}</ol>' + (f'<a class="pjmore" href="{href(p["sub_"])}">{X["more"][i].format(n=more)} →</a>' if more > 0 else "") + '</div>'
                  f'<div class="bkprog" hidden><span>{T["progress"][i]}</span><u><i></i></u><b></b></div>'
                  f'<p class="btns"><a class="btn p pjgo" href="{href(p["sub_"])}" data-cont="{T["cont"][i]}">{svg(I_BOOK, 16)} <span>{T["start"][i]}</span> →</a></p></div></article>')
    soon = "".join(f'<div class="pjsoon" style="--ac:{KIND[k][1]}"><b>{KIND[k][0][i]}</b><span>{X["soon_p"][i]}</span></div>' for k in kinds if k not in have)
    soon = f'<section class="pjsec"><h2>{X["soon_h"][i]}</h2><div class="pjsoons">{soon}</div></section>' if soon else ""
    steps = "".join(f'<li><span>{n}</span><b>{X[k][0][i]}</b><p>{X[k][1][i]}</p></li>' for n, k in enumerate(("st1", "st2", "st3", "st4"), 1))
    how = (f'<section class="pjsec pjhow"><h2>{X["how_h"][i]}</h2><ol class="pjsteps">{steps}</ol>'
           f'<div class="card pjcta"><div><h3>{T["cta_h"][i]}</h3><p>{T["cta_p"][i]}</p></div><a class="btn p" href="{href("contact/")}">{T["cta_b"][i]} →</a></div></section>')
    js = ("<script>(function(){var b=[].slice.call(document.querySelectorAll('.pjf')),c=[].slice.call(document.querySelectorAll('.pj'));"
          "b.forEach(function(x){x.onclick=function(){b.forEach(function(y){y.classList.toggle('on',y===x)});c.forEach(function(a){a.hidden=!!x.dataset.k&&a.dataset.k!==x.dataset.k})}});"
          "c.forEach(function(a){try{var r=JSON.parse(localStorage.getItem('bk:'+a.dataset.slug)||'{}'),d=r.done||[],t=+a.dataset.t;"
          "d.forEach(function(n){var li=a.querySelector('.pjch li[data-n=\"'+n+'\"]');if(li)li.classList.add('rd')});"
          "if(r.last){var g=a.querySelector('.pjgo'),l=a.querySelectorAll('.pjch li a')[r.last-1];g.querySelector('span').textContent=g.dataset.cont+' ('+r.last+'/'+t+')';"
          "var all=a.querySelector('.pjch ol');}"
          "if(d.length){var pb=a.querySelector('.bkprog');pb.hidden=false;pb.querySelector('i').style.width=(100*d.length/t)+'%';pb.querySelector('b').textContent=d.length+' / '+t}}catch(e){}})})();</script>")
    vid = (f'{V_CSS}<section class="pjvid">{HPV.picture(i, up + "photos/projects-video.webp", VIDEO)}<div><h2>{V_H[i]}</h2><p>{V_P[i]}</p><p><a href="{href("jildirim/")}">{V_J[i]} →</a></p></div></section>')
    return hero + vid + f'<div class="pjfs">{chips}</div><div class="pjs">{cards}</div>' + soon + how + js


def book_page(p, i, up, href, svg):
    kn, col = KIND[p["kind"]]
    tot = len(p["chapters"])
    rows = "".join(f'<li data-n="{n + 1}"><a href="{href(c)}"><span class="bkn">{n + 1:02d}</span><span class="bkt"><b>{esc(_ch(p, i)[n][0])}</b>'
                   f'<small>{svg(I_CLK, 13)} {T["min"][i].format(n=mins(p["words"][n]))}</small></span><span class="bkck" aria-hidden="true">✓</span></a></li>'
                   for n, c in enumerate(p["csubs"]))
    note = f'<p class="bknote">{T["kaa"][i]}</p>' if T["kaa"][i] else ""
    tg = (f'<a class="btn s" href="{p["tg"][1]}" rel="noopener" target="_blank">{svg(I_TG, 16)} {T["tg"][i]} ↗</a>') if p.get("tg") else ""
    hero = (f'<section class="bkhero" style="--ac:{col}">{_cover(p, kn, i, True)}<div><span class="pjtag">{svg(I_BOOK, 14)} {kn[i]}</span>'
            f'<h2>{esc(_tt(p, i))}</h2><p class="pja">{T["by"][i]}: {_author(p, i, href)}</p>'
            f'<p class="pjm">{p["lang"][i]} · {T["chap"][i].format(n=tot)} · {T["minread"][i].format(n=mins(sum(p["words"])))}</p>'
            f'<p>{p["text"][i]}</p>{note}<blockquote class="pjq">“{esc(p.get("quote_l", (p.get("quote", ""),) * 4)[i])}”</blockquote>'
            f'<div class="bkprog" hidden><span>{T["progress"][i]}</span><u><i></i></u><b></b></div>'
            f'<p class="btns"><a class="btn p" id="bkgo" href="{href(p["csubs"][0])}" data-start="{T["start"][i]}" data-cont="{T["cont"][i]}">{svg(I_BOOK, 16)} <span>{T["start"][i]}</span> →</a>'
            + (f'<a class="btn s" href="{up}{p["file"]}" download>{svg(I_DL, 16)} {T["pdf"][i]}</a>' if p.get("file") else "") + f'{tg}</p>'
            f'<p class="bked">{T["edited"][i]}</p></div></section>'
            + (f'<figure class="bkcov"><button type="button" data-lb="{up}{p["cover"]}" data-cap="{esc(_tt(p, i))} — {T["orig"][i]}"><img src="{up}{p["cover"]}" alt="{T["orig"][i]}" loading="lazy"></button>'
               f'<figcaption>{esc(p["covcap"][i]) if p.get("covcap") else ""} · Sen vs KOMFORT</figcaption></figure>' if p.get("cover") else ""))
    toc = f'<section class="bktoc"><h2>{T["toc_b"][i]}</h2><ol class="bkl">{rows}</ol></section>'
    js = ("<script>(function(){try{var k='bk:" + p["slug"] + "',r=JSON.parse(localStorage.getItem(k)||'{}'),d=r.done||[],t=" + str(tot) + ";"
          "document.querySelectorAll('.bkl li').forEach(function(li){if(d.indexOf(+li.dataset.n)>=0)li.classList.add('rd')});"
          "if(r.last){var g=document.getElementById('bkgo'),a=document.querySelectorAll('.bkl li a')[r.last-1];if(a){g.href=a.getAttribute('href');g.querySelector('span').textContent=g.dataset.cont+' ('+r.last+'/'+t+')'}}"
          "if(d.length){var pb=document.querySelector('.bkprog');pb.hidden=false;pb.querySelector('i').style.width=(100*d.length/t)+'%';pb.querySelector('b').textContent=d.length+' / '+t}"
          "}catch(e){}})();</script>")
    return hero + toc + _cmt(p, i) + js + _LB


def chapter_page(p, n, i, up, href, svg):
    kn, col = KIND[p["kind"]]
    tot = len(p["chapters"]); title, html = _ch(p, i)[n]
    heads = _re.findall(r"<h3>(.*?)</h3>", html)
    k = [0]
    def hid(m):
        k[0] += 1
        return f'<h3 id="s{k[0]}">{m.group(1)}</h3>'
    html = _re.sub(r"<h3>(.*?)</h3>", hid, html)
    def fig(m):
        src = f'{up}{p["imgdir"]}{m.group(2)}.jpg'
        return (f'<figure class="bkfig"><button type="button" data-lb="{src}" data-cap="{esc(title)}" aria-label="{T["zoom"][i]}"><img src="{src}" alt="" loading="lazy" decoding="async"></button></figure>'
                + ("<p>" if m.group(1) else ""))
    html = _re.sub(r"(<p>)?\s*\[\[IMG:(\w+)\]\]\s*", fig, html)
    intoc = (f'<nav class="bkin" aria-label="{T["in"][i]}"><b>{T["in"][i]}</b><ol>' + "".join(f'<li><a href="#s{j + 1}">{_re.sub("<[^>]+>", "", h)}</a></li>' for j, h in enumerate(heads)) + '</ol></nav>') if len(heads) >= 3 else ""
    dots = "".join(f'<a href="{href(c)}" class="{"on" if j == n else ""}" data-n="{j + 1}" title="{esc(_ch(p, i)[j][0])}" aria-label="{T["chn"][i].format(n=j + 1)}"></a>' for j, c in enumerate(p["csubs"]))
    head = (f'<div class="bkbar" aria-hidden="true"><i id="bkbar"></i></div>'
            f'<header class="bkch" style="--ac:{col}"><a class="bkback" href="{href(p["sub_"])}">{svg(I_BOOK, 15)} {esc(_tt(p, i))}</a>'
            f'<span class="bkchn">{T["of"][i].format(n=n + 1, t=tot)}</span>'
            f'<p class="bkmeta">{_author(p, i, href)} · {svg(I_CLK, 13)} {T["minread"][i].format(n=mins(p["words"][n]))}</p>'
            f'<div class="bktools"><div class="bkdots">{dots}</div><div class="bkbtns"><button type="button" class="bkfs" data-d="-1" aria-label="{T["font"][i]} −">A−</button><button type="button" class="bkfs" data-d="1" aria-label="{T["font"][i]} +">A+</button>'
            f'<button type="button" class="bkfs" id="bksh" aria-label="{T["share"][i]}" data-ok="{T["copied"][i]}">{svg(I_SH, 15)}</button></div></div></header>')
    note = f'<p class="bknote">{T["kaa"][i]}</p>' if T["kaa"][i] and n == 0 else ""
    art = f'<article class="bkart" lang="{LANG[i]}" id="bkart">{note}{intoc}{html}</article>'
    pv = (f'<a class="bknav pv" href="{href(p["csubs"][n - 1])}"><small>← {T["prev"][i]}</small><b>{esc(_ch(p, i)[n - 1][0])}</b></a>') if n > 0 else '<span></span>'
    nx = (f'<a class="bknav nx" href="{href(p["csubs"][n + 1])}"><small>{T["next"][i]} →</small><b>{esc(_ch(p, i)[n + 1][0])}</b></a>') if n + 1 < tot else (
          f'<a class="bknav nx end" href="{href(p["sub_"])}"><small>🎉</small><b>{T["done"][i]}</b></a>')
    foot = f'<nav class="bkpn">{pv}{nx}</nav><p class="btns bkall"><a class="btn s" href="{href(p["sub_"])}">{T["toc_b"][i]}</a>' + (f'<a class="btn s" href="{p["tg"][1]}" rel="noopener" target="_blank">{svg(I_TG, 16)} {T["tg"][i]} ↗</a>' if p.get("tg") else "") + '</p>'
    js = ("<script>(function(){var k='bk:" + p["slug"] + "',N=" + str(n + 1) + ",r={};try{r=JSON.parse(localStorage.getItem(k)||'{}')}catch(e){}"
          "r.done=r.done||[];r.last=N;function sv(){try{localStorage.setItem(k,JSON.stringify(r))}catch(e){}}sv();"
          "r.done.forEach(function(d){var a=document.querySelector('.bkdots a[data-n=\"'+d+'\"]');if(a)a.classList.add('rd')});"
          "var art=document.getElementById('bkart'),bar=document.getElementById('bkbar'),fs=0;try{fs=+(localStorage.getItem('bk:fs')||0)}catch(e){}"
          "function af(){art.style.setProperty('--bkfs',(18+fs*2)+'px')}af();"
          "document.querySelectorAll('.bkfs[data-d]').forEach(function(b){b.onclick=function(){fs=Math.max(-2,Math.min(4,fs+(+b.dataset.d)));af();try{localStorage.setItem('bk:fs',fs)}catch(e){}}});"
          "function sc(){var rc=art.getBoundingClientRect(),h=rc.height-innerHeight*.6,p=h>0?Math.min(1,Math.max(0,-rc.top/h)):1;bar.style.width=(p*100)+'%';"
          "if(p>.92&&r.done.indexOf(N)<0){r.done.push(N);sv();var a=document.querySelector('.bkdots a[data-n=\"'+N+'\"]');if(a)a.classList.add('rd')}}"
          "addEventListener('scroll',sc,{passive:true});sc();"
          "var sh=document.getElementById('bksh');sh.onclick=function(){var u=location.href;if(navigator.share){navigator.share({title:document.title,url:u}).catch(function(){})}else if(navigator.clipboard){navigator.clipboard.writeText(u);sh.title=sh.dataset.ok}};"
          "document.addEventListener('keydown',function(e){if(e.target.closest('input,textarea'))return;var a=e.key=='ArrowRight'?document.querySelector('.bknav.nx:not(.end)'):e.key=='ArrowLeft'?document.querySelector('.bknav.pv'):null;if(a)location.href=a.href})})();</script>")
    return head + art + foot + _cmt(p, i, n) + js + _LB


CSS = """
.pjlead{font-size:17px;color:var(--soft);max-width:760px}
.pjhero{display:grid;grid-template-columns:1.4fr 1fr;gap:24px;align-items:center;padding:28px;border-radius:26px;color:#fff;
 background:radial-gradient(circle at 90% 10%,rgba(253,186,116,.35),transparent 40%),linear-gradient(135deg,#0f3b46,#0b5f78 60%,#9a3412)}
.pjhk{font:700 12px/1 Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#fdba74}.pjhero h2{color:#fff;margin:8px 0;font-size:30px}.pjhero p{color:rgba(255,255,255,.85);margin:0}
.pjst{display:grid;grid-template-columns:1fr 1fr;gap:10px}.pjst div{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:16px;padding:14px}
.pjst b{display:block;font:800 30px/1 Inter Tight,Inter,sans-serif}.pjst span{font-size:13px;opacity:.85}
.pjf:disabled{opacity:.45;cursor:default}
.pjcl{position:relative}.pjphoto{display:block;margin-top:12px;border-radius:14px;overflow:hidden;box-shadow:0 8px 20px rgba(0,0,0,.18)}.pjphoto img{display:block;width:100%;height:auto}
.pjch{margin:14px 0;padding:14px 16px;border:1px solid var(--line);border-radius:16px}.pjch>b{display:block;margin-bottom:6px;font-size:14px}
.pjch ol{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:2px}.pjch a{display:flex;gap:10px;padding:6px 4px;border-radius:8px;color:var(--ink);text-decoration:none;font-size:15px}
.pjch a:hover{background:color-mix(in srgb,#c2410c 7%,transparent)}.pjch a span{font-weight:800;color:#c2410c;min-width:24px}.pjch li.rd a:after{content:"✓";margin-left:auto;color:#15803d;font-weight:800}
.pjmore{display:inline-block;margin-top:6px;font-weight:700;font-size:14px;color:#c2410c;text-decoration:none}
.pjsec{margin-top:40px}.pjsoons{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.pjsoon{border:2px dashed color-mix(in srgb,var(--ac) 45%,transparent);border-radius:18px;padding:18px;display:flex;flex-direction:column;gap:4px}.pjsoon b{color:var(--ac);font-size:17px}.pjsoon span{color:var(--soft);font-size:14px}
.pjsteps{list-style:none;margin:14px 0 18px;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;counter-reset:s}
.pjsteps li{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px}.pjsteps span{width:34px;height:34px;border-radius:50%;display:grid;place-items:center;font-weight:800;color:#fff;background:linear-gradient(135deg,#0b5f78,#c2410c);margin-bottom:8px}
.pjsteps b{font-size:16px}.pjsteps p{margin:4px 0 0;color:var(--soft);font-size:14px}
@media(max-width:820px){.pjhero{grid-template-columns:1fr;padding:22px}.pjhero h2{font-size:24px}}
.pjfs{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
.pjf{font:600 14px/1 Inter,system-ui,sans-serif;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:8px 14px;cursor:pointer}
.pjf em{font-style:normal;color:var(--soft)}.pjf.on{background:var(--ac,var(--teal));border-color:var(--ac,var(--teal));color:#fff}.pjf.on em{color:#fff}
.pjs{display:flex;flex-direction:column;gap:20px;margin:20px 0 28px}.pj[hidden]{display:none}
.pj{display:grid;grid-template-columns:240px 1fr;gap:28px;background:var(--card);border:1px solid var(--line);border-radius:24px;padding:24px;align-items:start}
.pjcover{aspect-ratio:3/4;border-radius:6px 14px 14px 6px;padding:22px 18px;display:flex;flex-direction:column;gap:10px;color:#fff;position:relative;overflow:hidden;
 background:radial-gradient(circle at 80% 15%,rgba(255,255,255,.18),transparent 45%),linear-gradient(160deg,#0f3b46,#0b5f78 55%,#c2410c);box-shadow:inset 8px 0 0 rgba(0,0,0,.25),0 14px 30px rgba(0,0,0,.25)}
.pjcover:after{content:"";position:absolute;left:12px;top:0;bottom:0;width:2px;background:rgba(255,255,255,.18)}
.pjk{font:700 11px/1 Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;opacity:.8}
.pjcover b{font:800 26px/1.1 Inter Tight,Inter,sans-serif;margin-top:auto}.pjcover i{font-style:normal;font-weight:700;color:#fdba74;font-size:15px}
.pjcover small{opacity:.7;font-size:11.5px;margin-top:6px}
.pjtag{display:inline-flex;align-items:center;gap:6px;font:700 12px/1 Inter,sans-serif;text-transform:uppercase;letter-spacing:.06em;color:var(--ac)}
.pjb h2{margin:8px 0 4px;font-size:28px}.pja{margin:0;font-weight:600}.pjm{margin:4px 0 12px;color:var(--soft);font-size:14px}
.pjq{margin:14px 0;padding:12px 16px;border-left:4px solid var(--ac);background:color-mix(in srgb,var(--ac) 8%,transparent);border-radius:0 12px 12px 0;font-style:italic;font-size:17px}
.pjt{margin:12px 0}.pjt summary{cursor:pointer;font-weight:700;list-style:none}.pjt summary::-webkit-details-marker{display:none}.pjt summary:after{content:" ▾";color:var(--soft)}.pjt[open] summary:after{content:" ▴"}.pjt ol{margin:8px 0 0;padding-left:22px;color:var(--soft);line-height:1.7}
.pj .btns .btn svg{vertical-align:-3px}
.pjcta{display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between;padding:22px 24px;border-left:5px solid var(--teal)}
.pjcta h3{margin:0 0 4px}.pjcta p{margin:0;color:var(--soft);max-width:640px}
.pjcl{display:block;text-decoration:none}.pjb h2 a{color:inherit;text-decoration:none}.pja span{font-weight:400;color:var(--soft)}
.pjcover.big{width:260px}
.bkhero{display:grid;grid-template-columns:260px 1fr;gap:32px;align-items:start;background:var(--card);border:1px solid var(--line);border-radius:24px;padding:28px}
.bkhero h2{font-size:32px;margin:8px 0 4px}.bknote{color:var(--soft);font-size:14px;font-style:italic}.bked{font-size:13px;color:var(--soft);margin:10px 0 0}
.bkprog[hidden]{display:none}.bkprog{display:flex;align-items:center;gap:10px;font-size:13.5px;font-weight:600;margin:10px 0}.bkprog u{flex:1;max-width:260px;height:8px;border-radius:99px;background:var(--line);overflow:hidden;text-decoration:none}.bkprog i{display:block;height:100%;background:#15803d;border-radius:99px}
.bktoc{margin-top:32px}.bkl{list-style:none;margin:12px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px}
.bkl a{display:flex;align-items:center;gap:14px;padding:14px 16px;border:1px solid var(--line);border-radius:16px;background:var(--card);color:var(--ink);text-decoration:none;transition:border-color .2s,transform .2s}
.bkl a:hover{border-color:#c2410c;transform:translateY(-2px)}
.bkn{font:800 22px/1 Inter Tight,Inter,sans-serif;color:#c2410c;opacity:.85;flex:none;width:38px}
.bkt{flex:1;display:flex;flex-direction:column;gap:3px}.bkt b{font-size:15.5px;line-height:1.35}.bkt small{color:var(--soft);font-size:12.5px;display:flex;align-items:center;gap:4px}
.bkck{width:24px;height:24px;border-radius:50%;display:grid;place-items:center;font-size:13px;color:#fff;background:var(--line);flex:none}.bkl li.rd .bkck{background:#15803d}
.bkbar{position:fixed;left:0;right:0;top:0;height:4px;z-index:200;background:transparent}.bkbar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#c2410c,#f59e0b);transition:width .1s}
.bkch{max-width:720px;margin:0 auto 18px;padding-bottom:16px;border-bottom:1px solid var(--line)}
.bkback{display:inline-flex;align-items:center;gap:6px;font-weight:700;color:#c2410c;text-decoration:none;font-size:14.5px}
.bkchn{display:block;margin-top:10px;font:700 12.5px/1 Inter,sans-serif;text-transform:uppercase;letter-spacing:.08em;color:var(--soft)}
.bkmeta{margin:8px 0 12px;color:var(--soft);font-size:14px;display:flex;align-items:center;gap:6px;flex-wrap:wrap}.bkmeta span{color:var(--soft)}
.bktools{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.bkdots{display:flex;gap:6px}.bkdots a{width:22px;height:8px;border-radius:99px;background:var(--line);transition:background .2s}.bkdots a.rd{background:#86efac}.bkdots a.on{background:#c2410c;width:34px}
.bkbtns{display:flex;gap:6px}.bkfs{font:700 13px/1 Inter,sans-serif;min-width:38px;height:34px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);cursor:pointer;display:grid;place-items:center}
.bkart{--bkfs:18px;max-width:720px;margin:0 auto;font-size:var(--bkfs);line-height:1.75}
.bkart p{margin:0 0 .5em;max-width:none}.bkart ul,.bkart ol{margin:.4em 0 1em;padding-left:1.3em}.bkart li p{margin:0 0 .3em}
.bkart h3{font:800 1.15em/1.3 Inter Tight,Inter,sans-serif;margin:1.8em 0 .7em;padding-top:.6em;border-top:2px solid color-mix(in srgb,#c2410c 30%,transparent);color:var(--ink);scroll-margin-top:90px}
.bkart mark{background:linear-gradient(transparent 58%,color-mix(in srgb,#f59e0b 38%,transparent) 58%);color:inherit;padding:0 .05em}
.bkart strong{color:var(--ink)}.bkbig{font:800 1.2em/1.4 Inter Tight,Inter,sans-serif;margin:1.2em 0!important;color:#c2410c}
.bkin{background:color-mix(in srgb,#c2410c 6%,transparent);border-radius:16px;padding:14px 18px;margin:0 0 1.4em;font-size:15px;line-height:1.5}
.bkin b{display:block;margin-bottom:6px}.bkin ol{margin:0;padding-left:1.2em}.bkin a{color:var(--ink)}
.bkpn{max-width:720px;margin:34px auto 10px;display:grid;grid-template-columns:1fr 1fr;gap:12px}
.bknav{display:flex;flex-direction:column;gap:4px;padding:16px 18px;border:1px solid var(--line);border-radius:16px;background:var(--card);text-decoration:none;color:var(--ink)}
.bknav:hover{border-color:#c2410c}.bknav small{color:var(--soft);font-weight:600}.bknav b{line-height:1.35}.bknav.nx{text-align:right;grid-column:2}.bknav.end{background:color-mix(in srgb,#15803d 9%,var(--card));border-color:#15803d}
.bkfig{margin:1.4em 0;text-align:center}.bkfig button,.bkcov button{border:0;padding:0;background:none;cursor:zoom-in;display:block;width:100%;border-radius:18px;overflow:hidden;box-shadow:0 10px 28px rgba(0,0,0,.18)}
.bkfig img,.bkcov img{display:block;width:100%;height:auto;max-height:560px;object-fit:contain;background:#0b0f14}
.bkcov{max-width:900px;margin:24px auto 0}.bkcov figcaption{text-align:center;color:var(--soft);font-size:14px;margin-top:10px}.bkcov figcaption b{color:#c2410c}
.pja a{color:inherit}
.bkall{max-width:720px;margin:10px auto;justify-content:center}
.bkcm{max-width:760px;margin:28px auto 0}.bkhero~.bktoc+.bkcm{max-width:none}
@media(max-width:720px){.bkhero{grid-template-columns:1fr;padding:18px}.pjcover.big{width:200px;margin:0 auto}.bkhero h2{font-size:25px}.bkpn{grid-template-columns:1fr}.bknav.nx{grid-column:1}.bkdots a{width:16px}.bkdots a.on{width:26px}}
@media(max-width:720px){.pj{grid-template-columns:1fr;padding:18px}.pjcover{max-width:220px;margin:0 auto}.pjb h2{font-size:23px}}
"""
