# Home page: "Hall of Fame" — the best SAT and IELTS results and the best national certificate (A or A+) in each subject.
# Worked out again at every build (nightly and on every push), never typed by hand, from the certificates of the portal
# (certlive.ROWS → cert_public()), the same rows as achievements/certificates/. If the portal can't be reached, the lists
# written by hand are used (natcert.CERTS, achieve.SAT, achieve.IELTS).
# A record without a score or a date is left out (it has no PDF and may be a copying mistake), and so is a national
# certificate whose score does not fit its level. SAT and IELTS go by the result only: some old SAT records have a level "A+".
# Only name, class or graduation year, and result are shown: never codes or certificate numbers.
import functools, html as _html, re, unicodedata
import achieve as ACH, certlive as CL, certmatrix as CMX, certwall as CWL, classpg as CP, natcert as NC

L = lambda a, b, c, d: (a, b, c, d)
T = dict(
 h=L("Dańq zalı", "Hall of Fame", "Shon-sharaf zali", "Зал славы"),
 p=L("Mektebimizdiń eń joqarı nátiyjeleri: SAT, IELTS hám hár bir pán boyınsha eń jaqsı milliy sertifikat.",
     "Our school’s best results: SAT, IELTS and the top national certificate in each subject.",
     "Maktabimizning eng yuqori natijalari: SAT, IELTS va har bir fan bo‘yicha eng yaxshi milliy sertifikat.",
     "Лучшие результаты нашей школы: SAT, IELTS и лучший национальный сертификат по каждому предмету."),
 nat=L("Milliy sertifikat: pán boyınsha eń jaqsı", "National certificate: best in each subject",
       "Milliy sertifikat: fan bo‘yicha eng yaxshi", "Национальный сертификат: лучший по предмету"),
 cls=L("{c} klass", "Class {c}", "{c} sinf", "{c} класс"),
 grad=L("{y}-jıl pitkeriwshisi", "Graduate of {y}", "{y}-yil bitiruvchisi", "Выпуск {y} года"),
 ball=L("ball", "points", "ball", "балла"),
 all=L("Barlıq nátiyjeler", "All results", "Barcha natijalar", "Все результаты"),
)
NC_COL = {"math": "ma", "phys": "fiz", "chem": "kim", "bio": "bio", "hist": "tar", "geo": "geo", "kaa": "kaa", "uzb": "uz", "rus": "ru"}   # natcert subject -> certmatrix column
ORDER = ("ma", "fiz", "kim", "bio", "tar", "geo", "kaa", "uz", "ru")
FLOOR = dict(NC.SCALE)   # lowest score of each level
TOP = 3                  # places shown for SAT and IELTS


def _key(name):
    """'Dawitbek Arislanbaev' and 'Arıslanbaev Dawıtbek' give the same key."""
    s = unicodedata.normalize("NFD", name.replace("ı", "i").replace("İ", "I").lower())
    return " ".join(sorted(re.sub(r"[^a-z ]", "", s).split()))


def _rows():
    """(list, name, class, graduation year, value, level) of every usable result."""
    if CL.ROWS:
        for r in CL.ROWS:
            if r.result is None or not r.issued:
                continue
            who = (r.name, r.cls if r.grp == "c" else "", r.cls if r.grp == "g" else "")
            if r.kind in ("sat", "ielts"):
                yield (r.kind, *who, r.result, "")
            elif r.kind == "nat" and r.subject in CL.SUBJ:
                yield (NC_COL.get(CL.SUBJ[r.subject][1]), *who, r.result, r.level)
        return
    swap = lambda n: " ".join(reversed(n.split()))   # these two lists have the first name first
    for x in ACH.SAT:
        yield "sat", swap(x["name"]), "", "", x["total"], ""
    for x in ACH.IELTS:
        yield "ielts", swap(x[0]), "", "", x[6], ""
    for c in NC.CERTS:
        yield NC_COL.get(c["subj"]), c["name"], c.get("cls", ""), (c.get("grad") or "")[-4:], c["total"], c["level"]


@functools.lru_cache(None)
def lists():
    """{"sat": [...], "ielts": [...], "ma": [...], ...}: the best result of each student, best first."""
    cur = {}   # pages of current students
    for sub, r in CP.STU.items():
        cur.setdefault(_key(r["n"]), []).append((r["n"], r["c"], sub))
    out = {}
    for k, name, cls, year, v, lv in _rows():
        if k == "sat":
            ok = 400 <= v <= 1600
        elif k == "ielts":
            ok = 0 < v <= 9
        else:
            ok = k and lv in ("A", "A+") and v >= FLOOR[lv]
        if not ok:
            continue
        name = " ".join(name.split()[:2]); key = _key(name)
        same = [] if year else [x for x in cur.get(key, []) if not cls or x[1] == cls]
        n, c, u = same[0] if len(same) == 1 else (name, cls, "")
        row = dict(n=n, c=c, u=u, y=year, v=v, lv=lv)
        d = out.setdefault(k, {}); who = (key, c, year)
        if who not in d or v > d[who]["v"]:
            d[who] = row
    return {k: sorted(d.values(), key=lambda r: (-r["v"], r["n"])) for k, d in out.items()}


def _top(rows, n):
    """The first n rows with their places; equal results share a place and are never cut apart."""
    rows = [(1 + sum(1 for q in rows if q["v"] > r["v"]), r) for r in rows]
    return [(p, r) for p, r in rows if p <= n]


def _who(r, i):
    e = _html.escape
    sub = T["cls"][i].format(c=r["c"]) if r["c"] else T["grad"][i].format(y=r["y"]) if r["y"] else ""
    name = f'<a href="{e(r["u"])}">{e(r["n"])}</a>' if r["u"] else f'<b>{e(r["n"])}</b>'
    return f'<span class="hof-w">{name}{f"<small>{e(sub)}</small>" if sub else ""}</span>'


def section(i, stats):
    D = lists()

    def exam(k, sub, title, of, fmt):
        rows = "".join(f'<li><span class="hof-p hof-p{p}">{p}</span>{_who(r, i)}<span class="hof-v">{fmt(r["v"])}</span></li>' for p, r in _top(D.get(k, []), TOP))
        return (f'<div class="hof-x"><div class="hof-xh"><h3>{title}</h3><span>/ {of}</span></div><ol>{rows}</ol>'
                f'<a class="hof-a" href="{sub}">{T["all"][i]} →</a></div>') if rows else ""

    cards = "".join(
        f'<li><span class="hof-s">{_html.escape(CMX.COLS[k][0][i])}</span>{_who(r, i)}'
        f'<span class="hof-v">{r["lv"]}<small>{NC._num(r["v"], i)} {T["ball"][i]}</small></span></li>'
        for k in ORDER for _, r in _top(D.get(k, []), 1))
    exams = (exam("sat", "achievements/sat/", "SAT", "1600", lambda v: str(int(v)))
             + exam("ielts", "achievements/ielts/", "IELTS", ACH._f(9.0, i), lambda v: ACH._f(v, i)))
    nat = f'<div class="hof-n"><div class="hof-xh"><h3>{T["nat"][i]}</h3></div><ul>{cards}</ul><a class="hof-a" href="achievements/national/">{CWL.T["all"][i]} →</a></div>' if cards else ""
    if not exams and not nat:
        return ""
    return (f'<section id="hall" class="band hof"><div class="wrap"><h2>{T["h"][i]}</h2><p class="hof-i">{T["p"][i]} <a class="hof-st" href="{stats[0]}">{stats[1]} →</a></p>'
            f'<div class="hof-g">{exams}</div>{nat}</div></section>{CSS}')


CSS = """<style>
.hof .hof-i{margin:0 0 20px;color:var(--soft)}
.hof-st{color:var(--hpa);font-weight:700;white-space:nowrap}
.hof-g{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.hof-x,.hof-n{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:20px 22px}
.hof-n{margin-top:16px}
.hof-xh{display:flex;align-items:baseline;gap:8px;margin-bottom:8px}.hof-xh h3{margin:0;font-size:20px}.hof-xh span{color:var(--soft);font-size:14px}
.hof ol,.hof ul{list-style:none;margin:0;padding:0}
.hof-x li{display:grid;grid-template-columns:36px 1fr auto;gap:12px;align-items:center;padding:12px 0;border-top:1px solid var(--line)}
.hof-x li:first-child{border-top:0}
.hof-p{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;font-weight:800;background:var(--hpt);color:var(--hpa)}
.hof-p1{background:#f2b230;color:#0e1b24}
.hof-w{min-width:0;display:grid;gap:2px;overflow-wrap:anywhere}.hof-w a,.hof-w b{color:var(--ink);font-weight:700;text-decoration:none}.hof-w a:hover{text-decoration:underline}
.hof-w small{color:var(--soft);font-size:13px}
.hof-v{font:800 26px/1 Inter Tight,Inter,sans-serif;color:var(--hpa);font-variant-numeric:tabular-nums;text-align:right}
.hof-n ul{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:0 28px}
.hof-n li{display:grid;align-content:start;grid-template-columns:1fr auto;gap:2px 12px;align-items:center;padding:12px 0;border-top:1px solid var(--line)}
.hof-s{grid-column:1/-1;font-size:13px;font-weight:700;color:var(--hpa)}
.hof-n .hof-v{font-size:22px}.hof-v small{display:block;margin-top:4px;font:500 12.5px/1.2 Inter,sans-serif;color:var(--soft)}
.hof-a{display:inline-block;margin-top:12px;font-weight:700;color:var(--hpa)}
@media(max-width:760px){.hof-g{grid-template-columns:1fr}.hof-x,.hof-n{padding:16px}}
</style>"""
