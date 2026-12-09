# Telegram news archive (news/archive/): every post of the school's Telegram channel, with its exact date and time.
# Posts are copied every night by _src/tgimport.py (workflow .github/workflows/tg-news.yml) into _src/data/tg/<year>.json.
# Photos live in Cloudflare R2: https://files.kegeyliqm.uz/tg/<post id>/<n>.webp (+ "-t.webp" thumbnail).
# Pages: news/archive/ (years, months, newest posts) and news/archive/YYYY-MM/ (all posts of one month).
# Post text stays in the language it was written in; only the page around it is in 4 languages. Styles: prefix tga-.
import hashlib as _hashlib
import html as _html
import json as _json
import os as _os
from html.parser import HTMLParser as _HP

CHANNEL = "Kegeyliqanigelestirilgenmektebi"
# files.kegeyliqm.uz does not exist yet (kegeyliqm.uz DNS is at ahost.uz, not Cloudflare), so photos use the bucket's
# public r2.dev address. When the domain moves to Cloudflare and files.kegeyliqm.uz is connected, change it back here.
FILES = "https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/"
DIR = _os.path.join(_os.path.dirname(__file__), "data", "tg")
SUB = "news/archive/"


def L(a, b, c, d):
    return (a, b, c, d)


# ---------- data ----------
def load_all():
    out = []
    if _os.path.isdir(DIR):
        for f in sorted(_os.listdir(DIR)):
            if f[:4].isdigit() and f.endswith(".json"):
                with open(_os.path.join(DIR, f), encoding="utf-8") as fh:
                    out += _json.load(fh)
    return out


def save_all(posts):
    _os.makedirs(DIR, exist_ok=True)
    by = {}
    for p in sorted(posts, key=lambda x: x["id"]):
        by.setdefault(p["date"][:4], []).append(p)
    for f in _os.listdir(DIR):
        if f[:4].isdigit() and f.endswith(".json") and f[:4] not in by:
            _os.remove(_os.path.join(DIR, f))
    for y, ps in by.items():
        with open(_os.path.join(DIR, f"{y}.json"), "w", encoding="utf-8") as fh:
            fh.write("[\n" + ",\n".join(_json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in ps) + "\n]\n")


def load_state():
    try:
        with open(_os.path.join(DIR, "state.json"), encoding="utf-8") as fh:
            return _json.load(fh)
    except FileNotFoundError:
        return {}


def save_state(s):
    _os.makedirs(DIR, exist_ok=True)
    with open(_os.path.join(DIR, "state.json"), "w", encoding="utf-8") as fh:
        _json.dump(s, fh, ensure_ascii=False, indent=1)
        fh.write("\n")


# ---------- text cleaner: keeps only a few harmless tags (used by the importer AND again at build time) ----------
_KEEP = {"b": "b", "strong": "b", "i": "i", "em": "i", "u": "u", "s": "s", "del": "s", "code": "code", "pre": "pre", "blockquote": "blockquote"}


class _Clean(_HP):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.stack, self.emoji, self.hide = [], [], 0, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.hide += 1; return
        if self.emoji:
            self.emoji += tag not in ("br",)
            return
        if tag == "i" and "emoji" in (a.get("class") or ""):
            self.emoji = 1; return
        if tag == "br":
            self.out.append("<br>"); return
        if tag == "a":
            h = (a.get("href") or "").strip()
            if h.startswith(("https://", "http://", "tg://", "mailto:")):
                self.out.append(f'<a href="{_html.escape(h, quote=True)}" rel="noopener nofollow" target="_blank">'); self.stack.append("a")
            else:
                self.stack.append(None)
            return
        t = _KEEP.get(tag)
        self.stack.append(t)
        if t:
            self.out.append(f"<{t}>")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hide = max(0, self.hide - 1); return
        if self.emoji:
            self.emoji -= 1; return
        if tag == "br" or not self.stack:
            return
        t = self.stack.pop()
        if t:
            self.out.append(f"</{t}>")

    def handle_startendtag(self, tag, attrs):
        if tag == "br" and not self.emoji:
            self.out.append("<br>")

    def handle_data(self, d):
        if self.hide:
            return
        self.out.append(_html.escape(d, quote=False))


def clean(raw):
    """Telegram's message HTML → safe HTML (b, i, u, s, code, pre, blockquote, br, links). Outer div is dropped."""
    c = _Clean()
    c.feed(raw or "")
    c.close()
    while c.stack:
        t = c.stack.pop()
        if t:
            c.out.append(f"</{t}>")
    s = "".join(c.out).strip()
    while s.endswith("<br>"):
        s = s[:-4].rstrip()
    return s


def plain(h):
    import re
    return _html.unescape(re.sub(r"<[^>]+>", " ", (h or "").replace("<br>", "\n"))).strip()


def hidden():
    """Post numbers listed in _src/data/tg/hidden.txt (one per line, # = comment) are never shown and never imported again."""
    try:
        with open(_os.path.join(DIR, "hidden.txt"), encoding="utf-8") as fh:
            return {int(x.split("#")[0].strip().rsplit("/", 1)[-1]) for x in fh if x.split("#")[0].strip()}
    except FileNotFoundError:
        return set()


def load_ai():
    """AI-improved versions (_src/data/tg/ai.json): {id: {kind, title, summary, text, tags, checked}}.
    kind: school | greeting | agency | general | unclear. The original post is always kept and shown too.
    Only entries with "checked": true are shown (olympiad/graduate posts wait for a person's OK)."""
    try:
        with open(_os.path.join(DIR, "ai.json"), encoding="utf-8") as fh:
            return {int(k): v for k, v in _json.load(fh).items() if v.get("checked")}
    except FileNotFoundError:
        return {}


AI = load_ai()
KINDS = {"agency": L("Agentlik xabarı", "Agency news", "Agentlik xabari", "Новость агентства"),
         "general": L("Qızıqlı", "Interesting", "Qiziqarli", "Интересное"),
         "greeting": L("Qutlıqlaw", "Greeting", "Tabrik", "Поздравление")}


# ---------- pages ----------
_HID = hidden()
POSTS = sorted((p for p in load_all() if p["id"] not in _HID), key=lambda p: (p["date"], p.get("time", ""), p["id"]), reverse=True)
MONTHS_DATA = {}
for _p in POSTS:
    MONTHS_DATA.setdefault(_p["date"][:7], []).append(_p)
SEARCH = f"{SUB}search/"
INDEX = "news/archive/posts.json"  # written by build.py: every post as [id, date, time, plain text, first photo key]
SUBS = [SUB, SEARCH] + [f"{SUB}{m}/" for m in sorted(MONTHS_DATA, reverse=True)]
PSUBS = {f"{SUB}{p['id']}/": p for p in POSTS}  # one page per post, built in Karakalpak only
_PORDER = list(PSUBS)


_PROPER = ("Kegeyli", "Qaraqalpaqstan", "Ózbekstan", "Respublikası", "Respublikasınıń", "Prezident", "Nókis", "Tashkent", "QM")


def _soft_caps(line):
    """An ALL-CAPS heading → sentence case for display (Karakalpak Í → ı), keeping a few proper names."""
    letters = [ch for ch in line if ch.isalpha()]
    if len(letters) < 8 or sum(ch.isupper() for ch in letters) / len(letters) < 0.8:
        return line
    low = line.replace("Í", "ı").lower()
    for w in _PROPER:
        low = low.replace(w.lower(), w)
    for k, ch in enumerate(low):
        if ch.isalpha():
            return low[:k] + ch.upper() + low[k + 1:]
    return low


def _first_line(p):
    """The post's first real line of text (no hashtags, emoji or link rows), unshortened, or ""."""
    import re
    body, _ = tidy(clean(p.get("html", "")))
    for line in plain(body).split("\n"):
        line = re.sub(r"^[^\w«\"(]+", "", " ".join(line.split())).strip(" .,:;-–—•*")  # leading emoji
        if sum(ch.isalpha() for ch in line) >= 8:
            return line
    return ""


def title(p):
    """Title for a post: the AI title if there is one, else its first real line of text (shortened, calmer caps)."""
    if p["id"] in AI and AI[p["id"]].get("title"):
        return AI[p["id"]]["title"]
    line = _soft_caps(_first_line(p))
    if not line:
        return None
    return line if len(line) <= 110 else line[:107].rsplit(" ", 1)[0] + "…"


def photo(sub):
    p = PSUBS.get(sub)
    m = next((m for m in (p or {}).get("media", []) if m.get("k")), None)
    return f"{FILES}{m['k']}.webp" if m else None


def lang_target(sub):
    """Language switcher on a post page (which exists only in Karakalpak) goes to that month's page."""
    return f"{SUB}{PSUBS[sub]['date'][:7]}/" if sub in PSUBS else sub

T = {
 "name": L("Telegram jańalıqlar arxivi", "Telegram news archive", "Telegram yangiliklar arxivi", "Архив новостей из Telegram"),
 "desc": L("Mektebimizdiń Telegram kanalındaǵı barlıq jańalıqlar anıq sánesi menen, jıllar hám aylar boyınsha.",
           "Every post from our school's Telegram channel with its exact date, by year and month.",
           "Maktabimiz Telegram kanalidagi barcha yangiliklar aniq sanasi bilan, yillar va oylar bo‘yicha.",
           "Все публикации Telegram-канала школы с точной датой, по годам и месяцам."),
 "intro": L("Bul jerde mekteptiń rásmiy Telegram kanalındaǵı barlıq jańalıqlar jıynalǵan. Arxiv hár túni avtomat túrde jańalanadı. Tekstler kanalda jazılǵan tilinde berilgen.",
            "This page collects every post from the school's official Telegram channel. It updates automatically every night. Posts are shown in the language they were written in.",
            "Bu yerda maktabning rasmiy Telegram kanalidagi barcha yangiliklar jamlangan. Arxiv har tunda avtomatik yangilanadi. Matnlar kanalda yozilgan tilida berilgan.",
            "Здесь собраны все публикации официального Telegram-канала школы. Архив обновляется автоматически каждую ночь. Тексты даны на языке оригинала."),
 "latest": L("Sońǵı jańalıqlar", "Latest posts", "So‘nggi yangiliklar", "Последние публикации"),
 "by_month": L("Aylar boyınsha", "By month", "Oylar bo‘yicha", "По месяцам"),
 "posts": L("jańalıq", "posts", "ta yangilik", "публ."),
 "empty": L("Arxiv tayarlanbaqta: jańalıqlar Telegramnan kóshirilip atır.", "The archive is being prepared: posts are being copied from Telegram.",
            "Arxiv tayyorlanmoqda: yangiliklar Telegramdan ko‘chirilmoqda.", "Архив готовится: публикации копируются из Telegram."),
 "open": L("Telegramda ashıw", "Open in Telegram", "Telegramda ochish", "Открыть в Telegram"),
 "video": L("Videonı Telegramda kóriw", "Watch the video on Telegram", "Videoni Telegramda ko‘rish", "Смотреть видео в Telegram"),
 "file": L("Fayl", "File", "Fayl", "Файл"),
 "back": L("Arxivke qaytıw", "Back to the archive", "Arxivga qaytish", "Назад в архив"),
 "news": L("Tańlanǵan jańalıqlar", "Featured news", "Tanlangan yangiliklar", "Избранные новости"),
 "older": L("Aldıńǵı ay", "Previous month", "Oldingi oy", "Предыдущий месяц"),
 "newer": L("Keyingi ay", "Next month", "Keyingi oy", "Следующий месяц"),
 "search": L("Arxivten izlew", "Search the archive", "Arxivdan qidirish", "Поиск по архиву"),
 "search_d": L("Mektep Telegram kanalınıń barlıq jańalıqlarınan izlew: atı, sóz yamasa hashtag boyınsha.",
               "Search every post of the school's Telegram channel by name, word or hashtag.",
               "Maktab Telegram kanalining barcha yangiliklaridan ism, so‘z yoki hashtag bo‘yicha qidirish.",
               "Поиск по всем публикациям Telegram-канала школы: по имени, слову или хештегу."),
 "s_ph": L("Mısalı: olimpiada, IELTS, oqıwshınıń atı…", "e.g. olympiad, IELTS, a student's name…", "Masalan: olimpiada, IELTS, o‘quvchi ismi…", "Например: олимпиада, IELTS, имя ученика…"),
 "s_all": L("Barlıq jıllar", "All years", "Barcha yillar", "Все годы"),
 "s_found": L("{n} jańalıq tabıldı", "{n} posts found", "{n} ta yangilik topildi", "Найдено: {n}"),
 "s_none": L("Hesh nárse tabılmadı. Basqa sózdi sınap kóriń.", "Nothing found. Try another word.", "Hech narsa topilmadi. Boshqa so‘zni sinab ko‘ring.", "Ничего не найдено. Попробуйте другое слово."),
 "s_load": L("Arxiv júklenbekte…", "Loading the archive…", "Arxiv yuklanmoqda…", "Загрузка архива…"),
 "s_ai": L("Tek jaqsılanǵanlar", "Improved only", "Faqat yaxshilanganlar", "Только улучшенные"),
 "s_more": L("Jáne kórsetiw", "Show more", "Yana ko‘rsatish", "Показать ещё"),
 "s_tip": L("Bir neshe sóz jazsańız, hámmesi bar jańalıqlar shıǵadı. Arnawlı hárıpler (á, ı, ń, ǵ…) shárt emes.",
            "Several words find posts containing all of them. Special letters (á, ı, ń, ǵ…) are optional.",
            "Bir nechta so‘z yozsangiz, hammasi bor yangiliklar chiqadi. Maxsus harflar (á, ı, ń, ǵ…) shart emas.",
            "Несколько слов — найдутся публикации со всеми ними. Особые буквы (á, ı, ń, ǵ…) не обязательны."),
 "more": L("Tolıq oqıw", "Read more", "To‘liq o‘qish", "Читать полностью"),
 "orig": L("Telegramdaǵı originalı", "Original Telegram post", "Telegramdagi asl matn", "Оригинал в Telegram"),
 "post": L("Jańalıq", "Post", "Yangilik", "Публикация"),
 "prev_p": L("Aldıńǵı jańalıq", "Previous post", "Oldingi yangilik", "Предыдущая"),
 "next_p": L("Keyingi jańalıq", "Next post", "Keyingi yangilik", "Следующая"),
 "month_all": L("Usı aydıń barlıq jańalıqları", "All posts of this month", "Shu oyning barcha yangiliklari", "Все публикации месяца"),
 "find": L("Usı aydan izlew", "Search this month", "Shu oydan qidirish", "Поиск в этом месяце"),
 "teaser_h": L("Telegram kanalımızdıń barlıq jańalıqları", "All posts from our Telegram channel", "Telegram kanalimizning barcha yangiliklari", "Все публикации нашего Telegram-канала"),
 "teaser_p": L("{n} jańalıq anıq sánesi menen, jıllar hám aylar boyınsha.", "{n} posts with exact dates, by year and month.",
               "{n} ta yangilik aniq sanasi bilan, yillar va oylar bo‘yicha.", "{n} публикаций с точными датами, по годам и месяцам."),
}

_MON = (
 ("Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun", "Iyul", "Avgust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"),
 ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"),
 ("Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun", "Iyul", "Avgust", "Sentabr", "Oktabr", "Noyabr", "Dekabr"),
 ("Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"),
)


def month_name(ym, i):
    y, m = ym.split("-")
    return f"{_MON[i][int(m) - 1]} {y}"


def name(sub, i):
    if sub in PSUBS:
        p = PSUBS[sub]
        return title(p) or f'{T["post"][i]} · {p["date"]}'
    if sub == SEARCH:
        return T["search"][i]
    return T["name"][i] if sub == SUB else f'{month_name(sub[len(SUB):-1], i)} · {T["name"][i]}'


def desc(sub):
    if sub == SEARCH:
        return T["search_d"]
    if sub in PSUBS:
        a = AI.get(PSUBS[sub]["id"])
        t = a["summary"] if a and a.get("summary") else " ".join(plain(PSUBS[sub].get("html", "")).split())
        t = t if len(t) <= 160 else t[:155].rsplit(" ", 1)[0] + "…"
        return (t or T["desc"][0],) * 4
    if sub == SUB:
        return T["desc"]
    ym = sub[len(SUB):-1]
    n = len(MONTHS_DATA.get(ym, []))
    return tuple(f'{month_name(ym, i)}: {n} {T["posts"][i]}. {T["desc"][i]}' for i in range(4))


def crumbs(sub, i, href, news_name):
    a = f'<a href="{href("news/")}">{news_name}</a> <span aria-hidden="true">›</span> '
    if sub in PSUBS:
        ym = PSUBS[sub]["date"][:7]
        return (a + f'<a href="{href(SUB)}">{T["name"][i]}</a> <span aria-hidden="true">›</span> '
                f'<a href="{href(f"{SUB}{ym}/")}">{month_name(ym, i)}</a> <span aria-hidden="true">›</span> ')
    return a if sub == SUB else a + f'<a href="{href(SUB)}">{T["name"][i]}</a> <span aria-hidden="true">›</span> '


def _date(p, i, fmt):
    return f'<time datetime="{p["date"]}T{p.get("time", "00:00")}+05:00">{fmt(p["date"], i)}, {p.get("time", "")}</time>'


_SOCIAL = ("telegram", "instagram", "facebook", "youtube", "you tube", "portal")
_FOLLOW = ("bizge aǵza bolıń", "bizni kuzating", "biz bilan kuzating", "bizga obuna", "kanalımızǵa aǵza")


def tidy(text_html):
    """Display-only tidy-up of a cleaned post (the saved post is never changed).
    Returns (html, hashtags): hashtag-only lines become tags, "Telegram · Instagram · Facebook" rows,
    "follow us" lines, bare channel links and ____ rules are dropped, all-caps lines become small headings."""
    import re
    tags, out = [], []
    for line in (text_html or "").split("<br>"):
        txt = _html.unescape(re.sub(r"<[^>]+>", "", line)).strip()
        low = txt.lower()
        words = re.findall(r"[#\w’'‘ʻ-]+", txt)
        if words and all(w.startswith("#") for w in words):
            tags += [w[1:].replace("_", " ") for w in words if len(w) > 1]
            continue
        if sum(s in low for s in _SOCIAL) >= 2 and sum(ch.isalpha() for ch in re.sub("|".join(_SOCIAL), "", low)) < 8:
            continue
        if any(f in low for f in _FOLLOW) and len(txt) < 70:
            continue
        if re.fullmatch(r"(https?://)?t\.me/\S+", txt) or re.fullmatch(r"[_\-–—=\s]{3,}", txt):
            continue
        letters = [ch for ch in txt if ch.isalpha()]
        if len(letters) >= 12 and sum(ch.isupper() for ch in letters) / len(letters) > 0.8:
            out.append(f'<strong class="tga-cap">{line.strip()}</strong>')
            continue
        out.append(line)
    s = "<br>".join(out)
    s = re.sub(r"(\s*<br>\s*){3,}", "<br><br>", s)
    s = re.sub(r"^(\s*<br>)+|(<br>\s*)+$", "", s.strip())
    seen = []
    for t in tags:
        if t.lower() not in [x.lower() for x in seen]:
            seen.append(t)
    return s, seen


def post(p, i, fmt, up="", href=None):
    """A post. With href (month and archive lists): a short card that opens the post page.
    Without href (the post's own page): everything, with all photos."""
    E = _html.escape
    tg = f"https://t.me/{CHANNEL}/{p['id']}"
    card = bool(href)
    own = f"{up}{SUB}{p['id']}/" if card else None  # post pages exist only in Karakalpak, at the site root
    media = p.get("media", [])
    pics = [m for m in media if m.get("k")]
    vids = [m for m in media if m["t"] == "v"]
    text, tags = tidy(clean(p.get("html", "")))
    a = AI.get(p["id"])
    if a:
        tags = list(a.get("tags", [])) or tags
    badge = f'<span class="tga-kind {a["kind"]}">{KINDS[a["kind"]][i]}</span>' if a and a.get("kind") in KINDS else ""
    head = (f'<header class="tga-meta">{_date(p, i, fmt)}{badge}'
            + ("" if card else f'<a class="tga-tg" href="{tg}" target="_blank" rel="noopener">{T["open"][i]} ↗</a>') + '</header>')
    tagline = ('<p class="tga-tags">' + "".join(f'<span>#{E(t)}</span>' for t in tags[:6]) + '</p>') if tags else ""
    if card:
        ttl = E(title(p) or fmt(p["date"], i))
        if a:
            ex = E(a.get("text") or a.get("summary", ""))
        else:
            import re
            first = _first_line(p)
            lines = [re.sub(r"^[^\w«\"(]+", "", " ".join(l.split())) for l in plain(text).split("\n")]
            lines = [l for l in lines if l]
            if lines and first and first in lines[0]:
                lines = lines[1:]
            ex = E(" ".join(lines))
        thumb = ""
        if pics:
            m = pics[0]
            thumb = (f'<a class="tga-thumb" href="{own}" tabindex="-1" aria-hidden="true"><img src="{FILES}{m["k"]}-t.webp" alt="" loading="lazy" decoding="async">'
                     + (f'<span>+{len(pics) - 1}</span>' if len(pics) > 1 else "") + '</a>')
        elif vids:
            thumb = f'<a class="tga-thumb tga-vt" href="{own}" tabindex="-1" aria-hidden="true">▶</a>'
        return (f'<article class="tga-post tga-card" id="p{p["id"]}">{thumb}<div class="tga-cbody">{head}'
                f'<h3 class="tga-title"><a href="{own}">{ttl}</a></h3>'
                + (f'<p class="tga-ex">{ex}</p>' if ex else "") + tagline
                + f'<a class="tga-more" href="{own}">{T["more"][i]} →</a></div></article>')
    gal = ""
    if pics:
        gal = f'<div class="tga-gal n{min(len(pics), 4)}">' + "".join(
            f'<button type="button" class="tga-ph" data-lb="{FILES}{m["k"]}.webp" data-cap="{fmt(p["date"], i)} · {k + 1}/{len(pics)}" aria-label="{k + 1}/{len(pics)}">'
            f'<img src="{FILES}{m["k"]}-t.webp" alt="" loading="lazy" decoding="async"'
            + (f' width="{min(320, m["w"])}" height="{round(m["h"] * min(320, m["w"]) / m["w"])}"' if m.get("w") else "") + '></button>'
            for k, m in enumerate(pics)) + '</div>'
    extra = "".join(f'<a class="tga-vbox" href="{tg}" target="_blank" rel="noopener"><span class="tga-play" aria-hidden="true">▶{(" " + E(m["d"])) if m.get("d") else ""}</span>{T["video"][i]}</a>' for m in vids)
    extra += "".join(f'<p class="tga-file">📎 {T["file"][i]}: {E(m.get("n", ""))}</p>' for m in media if m["t"] == "f")
    if a:
        body = (f'<div class="tga-text"><p>{E(a.get("text") or a.get("summary", ""))}</p></div>' + tagline
                + (f'<details class="tga-orig"><summary>{T["orig"][i]}</summary><div class="tga-text">{text}</div></details>' if text else ""))
    else:
        body = (f'<div class="tga-text">{text}</div>' if text else "") + tagline
    return f'<article class="tga-post" id="p{p["id"]}">{head}{body}{gal}{extra}</article>'


def teaser(i, href):
    if not POSTS:
        return ""
    return (f'<aside class="tga-teaser"><div><h2>{T["teaser_h"][i]}</h2><p>{T["teaser_p"][i].format(n=len(POSTS))}</p></div>'
            f'<a class="btn p" href="{href(SUB)}">{T["name"][i]} →</a></aside>')


def _months(i, href):
    years = {}
    for ym in sorted(MONTHS_DATA, reverse=True):
        years.setdefault(ym[:4], []).append(ym)
    return "".join(
        f'<section class="tga-year"><h2>{y} <small>{sum(len(MONTHS_DATA[m]) for m in ms)} {T["posts"][i]}</small></h2><div class="tga-months">'
        + "".join(f'<a href="{href(f"{SUB}{m}/")}"><b>{_MON[i][int(m[5:]) - 1]}</b><span>{len(MONTHS_DATA[m])}</span></a>' for m in ms)
        + '</div></section>' for y, ms in years.items())


def body(sub, i, up, href, fmt, lbjs=""):
    if sub == SEARCH:
        return search_page(i, up, href)
    if sub == SUB:
        if not POSTS:
            return f'<p class="tga-intro">{T["intro"][i]}</p><p class="tga-empty">{T["empty"][i]}</p>'
        latest = "".join(post(p, i, fmt, up, href) for p in POSTS[:12])
        return (f'<p class="tga-intro">{T["intro"][i]}</p><p class="btns"><a class="btn p" href="{href(SEARCH)}">🔍 {T["search"][i]}</a><a class="btn s" href="{href("news/")}">← {T["news"][i]}</a>'
                f'<a class="btn s" href="https://t.me/{CHANNEL}" target="_blank" rel="noopener">Telegram ↗</a></p>'
                f'<h2 class="tga-h">{T["by_month"][i]}</h2>{_months(i, href)}'
                f'<h2 class="tga-h">{T["latest"][i]}</h2><div class="tga-list">{latest}</div>{lbjs}')
    ym = sub[len(SUB):-1]
    keys = sorted(MONTHS_DATA, reverse=True)
    k = keys.index(ym)
    newer, older = (keys[k - 1] if k else None), (keys[k + 1] if k + 1 < len(keys) else None)
    nav = ('<nav class="spnav">' + (f'<a href="{href(f"{SUB}{older}/")}"><small>← {T["older"][i]}</small><b>{month_name(older, i)}</b></a>' if older else "<span></span>")
           + (f'<a class="r" href="{href(f"{SUB}{newer}/")}"><small>{T["newer"][i]} →</small><b>{month_name(newer, i)}</b></a>' if newer else "<span></span>") + '</nav>')
    items = MONTHS_DATA[ym]
    search = (f'<label class="tga-find"><span class="vh">{T["find"][i]}</span><input id="tgaQ" type="search" placeholder="{T["find"][i]}" autocomplete="off"></label>'
              '<script>(function(){var q=document.getElementById("tgaQ");if(!q)return;q.oninput=function(){var v=q.value.trim().toLowerCase();'
              'document.querySelectorAll(".tga-post").forEach(function(a){a.hidden=!!v&&a.textContent.toLowerCase().indexOf(v)<0})}})()</script>') if len(items) > 8 else ""
    return (f'<p class="tga-count">{len(items)} {T["posts"][i]}</p>{search}<div class="tga-list">'
            + "".join(post(p, i, fmt, up, href) for p in items) + f'</div>{nav}'
            f'<p class="btns nback"><a class="btn s" href="{href(SUB)}">← {T["back"][i]}</a></p>{lbjs}')


def post_page(sub, i, up, href, fmt, lbjs=""):
    import json
    p = PSUBS[sub]
    k = _PORDER.index(sub)
    newer = PSUBS[_PORDER[k - 1]] if k else None
    older = PSUBS[_PORDER[k + 1]] if k + 1 < len(_PORDER) else None
    lab = lambda x: _html.escape(title(x) or fmt(x["date"], i))
    nav = ('<nav class="spnav">' + (f'<a href="{href(f"{SUB}{older["id"]}/")}"><small>← {T["prev_p"][i]}</small><b>{lab(older)}</b></a>' if older else "<span></span>")
           + (f'<a class="r" href="{href(f"{SUB}{newer["id"]}/")}"><small>{T["next_p"][i]} →</small><b>{lab(newer)}</b></a>' if newer else "<span></span>") + '</nav>')
    ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": (title(p) or p["date"])[:110],
          "datePublished": f'{p["date"]}T{p.get("time", "00:00")}:00+05:00', "inLanguage": "kaa",
          "mainEntityOfPage": f"https://kegeyliqm.uz/{sub}", "isBasedOn": f"https://t.me/{CHANNEL}/{p['id']}",
          "author": {"@type": "Organization", "name": "Kegeyli rayonı qánigelestirilgen mektebi", "url": "https://kegeyliqm.uz/"},
          "publisher": {"@type": "Organization", "name": "Kegeyli rayonı qánigelestirilgen mektebi", "logo": {"@type": "ImageObject", "url": "https://kegeyliqm.uz/logo.png"}}}
    if photo(sub):
        ld["image"] = photo(sub)
    ym = p["date"][:7]
    return (post(p, i, fmt, up) + nav
            + f'<p class="btns nback"><a class="btn s" href="{href(f"{SUB}{ym}/")}">← {T["month_all"][i]}: {month_name(ym, i)}</a>'
            f'<a class="btn s" href="{href(SUB)}">{T["name"][i]}</a></p>'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>{lbjs}')


def light_page(sub, css, fmt, lbjs=""):
    """A small stand-alone page for one post (about 5 KB instead of ~120 KB for a full site page),
    so ~9,000 posts stay well inside GitHub Pages' size limit. Shares the site stylesheet."""
    p = PSUBS[sub]
    E = _html.escape
    ttl = E(name(sub, 0)); d = E(desc(sub)[0]); url = f"https://kegeyliqm.uz/{sub}"
    img = photo(sub) or "https://kegeyliqm.uz/logo-512.png"
    up = "../../../"
    h = lambda k: up + k
    ym = p["date"][:7]
    top = (f'<header class="tga-top"><a class="tga-brand" href="{up}"><img src="{up}logo-80.png" alt="" width="36" height="36">'
           f'<span>Kegeyli rayonı qánigelestirilgen mektebi</span></a>'
           f'<nav><a href="{h("news/")}">Jańalıqlar</a><a href="{h(SUB)}">Arxiv</a><a href="{h(f"{SUB}{ym}/")}">{month_name(ym, 0)}</a></nav></header>')
    return (f'<!DOCTYPE html><html lang="kaa"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{ttl} — Kegeyli QM</title><meta name="description" content="{d}"><link rel="canonical" href="{url}">'
            f'<meta name="robots" content="index, follow"><meta property="og:type" content="article"><meta property="og:title" content="{ttl}">'
            f'<meta property="og:description" content="{d}"><meta property="og:url" content="{url}"><meta property="og:image" content="{img}">'
            f'<meta name="twitter:card" content="summary_large_image"><link rel="icon" href="{up}favicon.ico">'
            f'<link rel="stylesheet" href="{up}{css}"></head><body class="tga-light">{top}'
            f'<main class="wrap tga-main"><h1>{ttl}</h1>{post_page(sub, 0, up, h, fmt, lbjs)}</main></body></html>')


def index_json():
    """All posts for the archive search page: [id, date, time, plain text, first photo key or ""]."""
    rows = []
    for p in POSTS:
        k = next((m["k"] for m in p.get("media", []) if m.get("k")), "")
        a = AI.get(p["id"])
        body, htags = tidy(clean(p.get("html", "")))
        txt = " ".join(plain(body).split()) + (" " + " ".join("#" + t.replace(" ", "_") for t in htags) if htags else "")
        if a:  # search finds the improved words too; the result shows the AI title first
            txt = f'{a.get("title", "")}. {a.get("text", "")} {" ".join("#" + t for t in a.get("tags", []))} — {txt}'
        rows.append([p["id"], p["date"], p.get("time", ""), txt, k, 1 if a else 0])
    return _json.dumps({"files": FILES, "posts": rows}, ensure_ascii=False, separators=(",", ":"))


def search_page(i, up, href):
    years = sorted({p["date"][:4] for p in POSTS}, reverse=True)
    lab = {k: T[k][i] for k in ("s_found", "s_none", "s_load", "s_more", "open")}
    lab["months"] = list(_MON[i])
    return (f'<p class="tga-intro">{T["s_tip"][i]}</p>'
            f'<div class="tga-sbar"><label class="vh" for="tgaS">{T["search"][i]}</label>'
            f'<input id="tgaS" type="search" placeholder="{T["s_ph"][i]}" autocomplete="off">'
            f'<select id="tgaY" aria-label="{T["s_all"][i]}"><option value="">{T["s_all"][i]}</option>'
            + "".join(f'<option>{y}</option>' for y in years) + '</select>'
            f'<label class="tga-aion"><input type="checkbox" id="tgaA"> ✨ {T["s_ai"][i]} ({len(AI)})</label></div>'
            f'<p id="tgaN" class="tga-count" aria-live="polite">{T["s_load"][i]}</p><div id="tgaR" class="tga-sres"></div>'
            f'<p class="btns"><button type="button" id="tgaM" class="btn s" hidden>{T["s_more"][i]}</button>'
            f'<a class="btn s" href="{href(SUB)}">← {T["back"][i]}</a></p>'
            '<script>(function(){var L=' + _json.dumps(lab, ensure_ascii=False) + ',IDX="' + up + INDEX + '?v=' + _hashlib.md5(index_json().encode()).hexdigest()[:10] + '",POST="' + up + SUB + '";'
            + _SEARCH_JS + '})()</script>')


# Plain JS, no libraries. norm() folds case and Karakalpak/Uzbek letters: "ashiq" finds "Ashıq", "oquvchi" finds "o‘quvchi".
_SEARCH_JS = r"""
var q=document.getElementById("tgaS"),yr=document.getElementById("tgaY"),ai=document.getElementById("tgaA"),out=document.getElementById("tgaR"),
 num=document.getElementById("tgaN"),more=document.getElementById("tgaM"),DATA=null,FILES="",hits=[],shown=0,STEP=30;
function norm(s){return (s||"").toLowerCase().replace(/ı/g,"i").replace(/[ʻʼ'‘’`]/g,"").normalize("NFD").replace(/[̀-ͯ]/g,"")}
function esc(s){return s.replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function day(d){var m=+d.slice(5,7);return (+d.slice(8,10))+" "+L.months[m-1].toLowerCase()+" "+d.slice(0,4)}
function snip(t,words){var n=norm(t),pos=words.length?n.indexOf(words[0]):0;if(pos<0)pos=0;
 var a=Math.max(0,pos-80),b=Math.min(t.length,a+240),s=(a?"…":"")+esc(t.slice(a,b))+(b<t.length?"…":"");
 words.forEach(function(w){if(w.length<2)return;var r=new RegExp("("+w.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")+")","gi");
  s=s.replace(r,"<mark>$1</mark>")});return s}
function draw(){var words=norm(q.value).split(/\s+/).filter(Boolean),end=Math.min(hits.length,shown+STEP),h="";
 for(var i=shown;i<end;i++){var p=hits[i];h+='<a class="tga-hit" href="'+POST+p[0]+'/">'+(p[4]?'<img src="'+FILES+p[4]+'-t.webp" alt="" loading="lazy">':'<span class="tga-noimg">📰</span>')
  +'<span><small>'+day(p[1])+(p[2]?", "+p[2]:"")+'</small><span>'+snip(p[3],words)+'</span></span></a>'}
 out.insertAdjacentHTML("beforeend",h);shown=end;more.hidden=shown>=hits.length}
function run(){if(!DATA)return;var words=norm(q.value).split(/\s+/).filter(Boolean),y=yr.value;
 hits=DATA.filter(function(p){if(y&&p[1].slice(0,4)!==y)return false;if(ai.checked&&!p[5])return false;for(var i=0;i<words.length;i++)if(p._n.indexOf(words[i])<0)return false;return true});
 out.innerHTML="";shown=0;num.textContent=hits.length?L.s_found.replace("{n}",hits.length):L.s_none;draw();
 try{history.replaceState(null,"","?q="+encodeURIComponent(q.value)+(y?"&y="+y:"")+(ai.checked?"&ai=1":""))}catch(e){}}
var t;q.oninput=function(){clearTimeout(t);t=setTimeout(run,200)};yr.onchange=run;ai.onchange=run;more.onclick=draw;
var u=new URLSearchParams(location.search);if(u.get("q"))q.value=u.get("q");if(u.get("y"))yr.value=u.get("y");if(u.get("ai"))ai.checked=true;
fetch(IDX).then(function(r){return r.json()}).then(function(j){FILES=j.files;DATA=j.posts;DATA.forEach(function(p){p._n=norm(p[3])});run()})
 .catch(function(){num.textContent="⚠"});
"""
