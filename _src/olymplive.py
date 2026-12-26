# Olympiad results, read from the portal at every build (nightly 00:05 and every push): olymp_public(), portal/sql/206-olympiads.sql.
# Administrators and teachers add them in portal/olympiads.html; achieve.py draws the page achievements/olympiads/ from entries().
# Portal not reached: the copy on the live site (portal/data/olympiads.json, written by write_copy() at the end of build.py), so a result that was
# taken off the website does not come back. Only without both is the list typed in achieve.py used.
# Try without the portal: KQ_OLYMP_FILE=<saved answer of olymp_public()>.
# who() and note() write the same words as the preview in the portal (portal/olympiads-core.js: change both; tests/unit/olympiads_test.js compares them).
import html, json, os, re, time, urllib.error, urllib.request
from certcount import SB_URL, SB_KEY

R2 = "https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/"
COPY = "portal/data/olympiads.json"
LANGS = ("kaa", "en", "uz", "ru")
AND = ("hám", "and", "va", "и")
TEACHER = ("muǵallimi", "teacher", "ustozi", "учитель")
MONTHS = (("yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"),
          ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"),
          ("yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"),
          ("января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"))
CYR = {"A": "А", "B": "Б", "C": "С", "D": "Д", "E": "Е"}


def _read(req):
    with urllib.request.urlopen(req, timeout=20) as r:
        d = json.loads(r.read().decode("utf-8"))
    if not isinstance(d, list):
        raise ValueError("not a list")
    return d


def _load():
    f = os.environ.get("KQ_OLYMP_FILE")
    if f:
        try:
            with open(f, encoding="utf-8") as h:
                return json.load(h)
        except ValueError:   # an empty file: the typed list
            return None
    err = None
    for n in range(3):
        try:
            return _read(urllib.request.Request(SB_URL + "/rest/v1/rpc/olymp_public", data=b"{}", method="POST",
                                                headers={"apikey": SB_KEY, "Authorization": "Bearer " + SB_KEY, "Content-Type": "application/json"}))
        except urllib.error.HTTPError as e:
            err = e
            if e.code == 404:   # sql/206 was not run yet
                break
        except Exception as e:
            err = e
        time.sleep(2 * n)
    print("olympiads: portal not reached, using the copy on the live site:", err)
    try:
        return _read("https://kegeyliqm.uz/" + COPY)
    except Exception as e:
        print("olympiads: no copy either, using the list in achieve.py:", e)
        return None


ROWS = _load()


def _word(o, i):
    return (o or {}).get(LANGS[i]) or (o or {}).get("kaa") or ""


def _cls(p, i):
    g, l = p.get("grade"), p.get("letter")
    if not g:
        return ""
    if l:
        return (f"{g}-«{l}» klass", f"Grade {g}-{l}", f"{g}-«{l}» sinf", f"{g} «{CYR.get(l, l)}» класс")[i]
    return (f"{g}-klass", f"Grade {g}", f"{g}-sinf", f"{g} класс")[i]


def _teacher(r, i):
    t = r.get("teacher") or {}
    if not t.get("slug"):   # typed by hand
        return t.get("name") or r.get("teacher_other") or ""
    ru = (t.get("cyr") or "").translate(str.maketrans("қғўҳәөүңҚҒЎҲӘӨҮҢ", "кгухаоунКГУХАОУН"))
    return " ".join(((i == 3 and ru) or t["name"]).split()[:2])


def who(r, i):
    """The students with their classes, then the teacher. Escaped."""
    a = []
    for p in r.get("people") or []:
        c = _cls(p, i)
        a.append(((i == 3 and p.get("ru")) or p["name"]) + (f" ({c})" if c else ""))
    names = "".join(a) if len(a) < 2 else ", ".join(a[:-1]) + f" {AND[i]} " + a[-1]
    t = _teacher(r, i)
    return html.escape(", ".join(x for x in (names, f"{TEACHER[i]} {t}" if t else "") if x))


def _points(s, i):
    v = str(s).replace(",", ".")
    if i == 1:
        return f"{v} {'point' if float(v) == 1 else 'points'}"
    c = v.replace(".", ",")
    if i < 3:
        return c + " ball"
    if "." in v:
        return c + " балла"
    a, b = int(v) % 10, int(v) % 100
    return c + (" балла" if 2 <= a <= 4 and not 12 <= b <= 14 else " балл" if a == 1 and b != 11 else " баллов")


def _day(d, i):
    y, m, n = (int(x) for x in d.split("-"))
    w = MONTHS[i][m - 1]
    return (f"{y}-jıl {n}-{w}", f"{n} {w} {y}", f"{y}-yil {n}-{w}", f"{n} {w} {y} года")[i]


def note(r, i):
    """The day, the score and the extra note. Escaped."""
    return html.escape(". ".join(x for x in (_day(r["on"], i) if r.get("on") else "", _points(r["score"], i) if r.get("score") else "", _word(r.get("extra"), i)) if x))


def entries(stage, award, subj):
    """The results in the shape of OLYMP in achieve.py. A stage, award or subject the website has no words for never stops the build."""
    out = []
    for r in ROWS or []:
        if r.get("stage") not in stage or r.get("award") not in award:
            print("olympiads: left out, unknown stage or award:", r.get("id"))
            continue
        t4 = lambda f: tuple(f(r, i) for i in range(4))
        o = dict(year=r.get("year"), stage=r["stage"], award=r["award"], subj=r["subj"] if r.get("subj") in subj else None, name=t4(lambda r, i: html.escape(_word(r["name"], i))),
                 news=r.get("news"), pics=[R2 + k for k in r.get("photos") or [] if re.fullmatch(r"[\w./-]+", k)])
        if who(r, 0):
            o["who"] = t4(who)
        if note(r, 0):
            o["extra"] = t4(note)
        out.append(o)
    return out


def write_copy(root):
    if ROWS is None:
        return
    p = os.path.join(root, COPY)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as h:
        json.dump(ROWS, h, ensure_ascii=False)
