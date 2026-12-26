# All certificates of current students and graduates, read from the portal once per build
# (portal/sql/188-cert-public.sql → cert_public()). The website's certificate numbers and lists are worked out from
# these rows, so a certificate imported in the portal is on every page after the next build (nightly 00:05, every push).
# If the portal can't be reached, ROWS is empty and the pages keep the lists written by hand
# (graduates.py, natcert.py, certs_data.py, SAT / IELTS in achieve.py). Those lists also hold what the portal does not know:
# the parts of a result (test and written work, SAT and IELTS sections). They are joined to the portal rows here.
import collections, difflib, os, re
import certcount as CC

NAT = ["C", "C+", "B", "B+", "A", "A+"]
RANK = {l: k for k, l in enumerate(["A1", "A2", "B1", "B2", "C1", "C2"] + NAT)}
# portal subject → (code in graduates.py, key in natcert.py)
SUBJ = {"Matematika": ("M", "math"), "Fizika": ("P", "phys"), "Kimyo": ("C", "chem"), "Biologiya": ("B", "bio"), "Tarix": ("H", "hist"),
        "Geografiya": ("G", "geo"), "Ingliz tili": ("E", "eng"), "Turk tili": ("T", "tur"), "Qoraqalpoq tili va adabiyoti": ("Q", "kaa"),
        "Ona tili va adabiyot (O‘zb)": ("U", "uzb"), "Rus tili va adabiyoti (rus)": ("R", "rus")}
Row = collections.namedtuple("Row", "name grp cls subject type level result issued valid kind teacher")


def _kind(t):
    t = t or ""
    return "ielts" if "IELTS" in t else "sat" if "SAT" in t else "cefr" if "chet til" in t.lower() else "nat"


def _num(v):
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        return None


def _rows(raw):
    return [Row(r[0], r[1], r[2], r[3], r[4], (r[5] or "").strip(), _num(r[6]), r[7], r[8], _kind(r[4]), r[9] if len(r) > 9 else None) for r in raw]


ROWS = _rows(CC.RAW)
_new = sorted({r.subject for r in ROWS if r.kind in ("nat", "cefr") and r.subject not in SUBJ})
if _new:
    print("certlive: subjects without a name on the website, add them to SUBJ:", _new)


def rank(r):
    return (RANK.get(r.level, -1) if r.kind in ("nat", "cefr") else 0, r.result or 0, r.issued or "")


def best(rows):
    """One certificate per student, subject and exam: the best one, if a test was taken again."""
    d = {}
    for r in rows:
        k = (r.grp, r.name, r.kind, r.subject)
        if k not in d or rank(r) > rank(d[k]):
            d[k] = r
    return list(d.values())


# ---------- names: the website writes graduates in Cyrillic, the portal in Latin ----------
def _key(s):
    s = s.lower().translate(str.maketrans("ıáǵġńóúqh-", "iaggnoukx ", "ʻ’'‘")).replace("w", "v").replace("x", "h").replace("yo", "e").replace("y", "i")
    return [re.sub(r"(.)\1", r"\1", re.sub("[^a-z]", "", w)) for w in s.split()][:2]


def alike(a, b):
    """0..1: how close two names are (surname and first name, in either order)."""
    a, b = _key(a), _key(b)
    if len(a) < 2 or len(b) < 2:
        return 0
    q = lambda x, y: difflib.SequenceMatcher(None, x, y).ratio()
    return max(min(q(a[0], b[0]), q(a[1], b[1])), min(q(a[0], b[1]), q(a[1], b[0])))


def pair(ours, portal, least=.7):
    """{our name: portal name}, the closest names first, each used once."""
    out, used = {}, set()
    for q, a, b in sorted(((alike(a, b), a, b) for a in ours for b in portal), reverse=True):
        if q < least:
            break
        if a not in out and b not in used:
            out[a] = b; used.add(b)
    return out


# spellings confirmed by the school (graduates.LATIN_EXACT)
EXACT = {"Ismaylova Xurshida": "Ismailova Khurshida"}


def short(n):
    """The name as the website writes it: surname, first name. The one order and spelling for every list of results."""
    n = " ".join(n.replace("ġ", "ǵ").split()[:2])
    return EXACT.get(n, n)


NAMES = {}      # Cyrillic name in graduates.py → portal name


def graduates(G):
    """New CERTS, CERT_SUBJ, CERT_UNPLACED and BEST_SAT for graduates.py."""
    certs, subj, unpl = {}, {}, {}
    for y, _ in G["YEARS"]:
        rs = [r for r in ROWS if r.grp == "g" and r.cls == y[-4:]]
        who = lambda f: len({r.name for r in rs if f(r)})
        certs[y] = dict(with_=who(lambda r: r.kind != "sat"), top=who(lambda r: r.kind == "nat" and r.level in ("A", "A+")),
                        ielts=who(lambda r: r.kind == "ielts"), sat=who(lambda r: r.kind == "sat"))
        by = collections.defaultdict(list)
        for r in sorted(best(rs), key=lambda r: list(SUBJ).index(r.subject) if r.subject in SUBJ else 99):
            if r.kind in ("nat", "cefr") and r.subject in SUBJ and r.level in RANK:
                by[r.name].append(f"{SUBJ[r.subject][0]}:{r.level}")
        ours = [n for n in G["NAMES"][y] if n] + [n for _, n in G["UNPLACED"].get(y, [])]
        cy = {G["latin_name"](n): n for n in ours}
        have = {r.name for r in rs}
        m = {a: G["PORTAL"][n] for a, n in cy.items() if G["PORTAL"].get(n) in have}   # chosen in the portal; the others by the letters of the name
        m.update(pair([a for a in cy if a not in m and cy[a] not in G["PORTAL"]], have - set(m.values())))
        NAMES.update({cy[a]: b for a, b in m.items()})
        lost = {r.name for r in rs} - set(m.values())
        if lost:
            print("certlive: graduates with certificates who are not in graduates.py", y, sorted(lost))
        subj[y] = [by.get(NAMES.get(n), []) for n in G["NAMES"][y]]
        unpl[y] = {n: by[NAMES[n]] for _, n in G["UNPLACED"].get(y, []) if by.get(NAMES.get(n))}
        unpl[y].update({n: by[n] for n in lost if by.get(n)})
    sat = [int(r.result) for r in ROWS if r.grp == "g" and r.kind == "sat" and r.result]
    return certs, subj, unpl, max(sat, default=G["BEST_SAT"])


def of_graduate(cy):
    """(portal name, all certificates) of a graduate, newest first."""
    n = NAMES.get(cy)
    return n, sorted((r for r in ROWS if r.grp == "g" and r.name == n), key=lambda r: r.issued or "", reverse=True) if n else []


def national(hand, subjects):
    """The list of natcert.py: every student's best certificate in each subject, with the details written by hand where we have them."""
    det = collections.defaultdict(list)
    for c in hand:
        det[(c["subj"], c["issued"], c["total"])].append(c)
    cy = {v: k for k, v in NAMES.items()}
    out = []
    for r in best(r for r in ROWS if r.kind in ("nat", "cefr")):
        if r.subject not in SUBJ or not r.level:
            continue
        k = SUBJ[r.subject][1]; h = next((c for c in det[(k, r.issued, r.result)] if alike(c["name"], r.name) >= .7), None)   # two students can have the same score on one day
        c = {x: h[x] for x in ("pct", "test", "written", "sec", "skills") if x in h} if h else {}
        c.update(subj=k, name=short(r.name), level=r.level, total=r.result, issued=r.issued, valid=r.valid, row=r)
        if r.grp == "g":
            c.update(grad=f"{int(r.cls) - 1}/{r.cls}", cy=cy.get(r.name))
        else:
            c["cls"] = r.cls
        out.append(c)
    return out + [c for c in hand if c.get("left")]


def _exam(kind, hand, name, total):
    """Best result of each student in SAT or IELTS → [(row, entry written by hand or None)]."""
    out = []
    for r in best(r for r in ROWS if r.kind == kind and r.result):
        h = [x for x in hand if total(x) == r.result and alike(name(x), r.name) >= .7]
        out.append((r, h[0] if h else None))
    return out


def sat(hand):
    return [dict(h or {}, name=short(r.name), date=r.issued or (h or {}).get("date"), total=int(r.result), row=r)
            for r, h in _exam("sat", hand, lambda x: x["name"], lambda x: x["total"])]


def ielts(hand):
    return [(short(r.name), r.issued or (h[1] if h else None)) + (h[2:8] if h else (None, None, None, None, r.result, r.level)) + (r,)
            for r, h in _exam("ielts", hand, lambda x: x[0], lambda x: x[6])]


def item(r):
    """(name, subject, kind, level, issued, result, teacher) as in certs_data.py, for the cards on personal pages."""
    show = lambda v: "" if v is None else f"{v:g}"
    if r.kind == "sat":
        return (r.name, r.subject, "Digital SAT", show(r.result), r.issued or "", "", r.teacher)
    return (r.name, r.subject, {"nat": "nat", "cefr": "lang", "ielts": "IELTS (Academic)"}[r.kind], r.level, r.issued or "", show(r.result), r.teacher)


# ---------- the teacher who prepared the student (portal/sql/189) ----------
# Only names a person chose or confirmed in the portal arrive here; a suggestion never leaves the portal.
TEACHER_L = ("Tayarlaǵan muǵallim", "Prepared by", "Tayyorlagan o‘qituvchi", "Подготовил(а)")
# Numbers on teachers' own pages. Off: the school decides first, because numbers next to names can be read as a ranking.
TEACHER_COUNTS = os.environ.get("KQ_TEACHER_COUNTS") == "1"


def teacher(slug, i):
    """Name of a teacher in language i, or None when the slug is not one of our teachers."""
    import teachers as TE, tprofile as TP
    if not slug:
        return None
    j = next((j for j in range(len(TE.TEACHERS)) if TP.sub_of(j) == f"teachers/{slug}/"), None)
    return None if j is None else TP.name(j, ("kaa", "en", "uz", "ru")[i])


def of_teacher(slug):
    """Certificates on which this teacher is named, newest first."""
    return sorted((r for r in ROWS if slug and r.teacher == slug), key=lambda r: r.issued or "", reverse=True)


def students():
    """certs_data.py CERTS of the current students."""
    return [item(r) for r in ROWS if r.grp == "c"]
