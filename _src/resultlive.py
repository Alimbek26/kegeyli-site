"""Students, test results, graduates, admissions abroad and homepage figures changed in the portal (portal/siteresults.html, sql/213): read once per build from anon wr_public().
The lists in roster_data.py, results_data.py, graduates.py, offers.py and the figures in texts.py stay as the starting values: each module calls its function here,
which puts the values of the portal in their place. Everything else keeps using the lists.
- Students: whoever is "studying" in the portal, so nobody edits a list. The address of a student's page is made from the FIRST name the website knew (addr), so it survives a corrected name.
- "Not on the website": wr_public() leaves the person out everywhere; a graduate is then only counted (no name).
- Tests: one entry = school year + term + grade. The current school year stands at results/term-N/, older ones at results/2026-2027/term-N/ (results.py).
- Graduates: one entry per year. PLACED, NAMES and UNPLACED are made from it. STORIES (gallery, contact, channel) stay in graduates.py; now, text, advice and photo of the portal go on top.
- Figures: every tile is counted by the build (KINDS) or typed.
- Portal not reached: the copy on the live website (portal/data/site-results.json, written by save()). Neither reached: the build STOPS on GitHub, so old lists never come back.
  sql/213 not run yet (404): the values of the code. Tests: KQ_RESULT_FILE = a saved answer of wr_public().
- python3 _src/resultlive.py        prints the answer of wr_public() with the values of the code (for tests)
- python3 _src/resultlive.py seed   prints the first rows as they stand in portal/sql/213-site-results.sql
- python3 _src/resultlive.py lists > portal/result-lists.js   the lists to choose from, after changing CITY, FIELD, COUNTRY or SUBJ."""
import json, os, re, sys, time, urllib.error, urllib.request

SB = ("https://giktgjvhfsijthmogjna.supabase.co", "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp")   # public key, same as in build.py
COPY = "portal/data/site-results.json"
KINDS = ("uni", "certs", "exams", "teach", "own")


def _read():
    f = os.environ.get("KQ_RESULT_FILE")
    if f:
        with open(f, encoding="utf-8") as h:
            return json.load(h)
    url, key = SB; err = None
    for n in range(3):
        try:
            rq = urllib.request.Request(url + "/rest/v1/rpc/wr_public", data=b"{}", method="POST", headers={"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"})
            with urllib.request.urlopen(rq, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:   # sql/213 was not run yet
                return {}
            err = e
        except Exception as e:
            err = e
        time.sleep(2 * n)
    print("students and results from the portal: not reached, using the copy on the live site:", err)
    try:
        with urllib.request.urlopen("https://kegeyliqm.uz/" + COPY, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 404:   # nothing was ever read from the portal
            return {}
        err = e
    except Exception as e:
        err = e
    if os.environ.get("GITHUB_ACTIONS"):
        raise SystemExit(f"students and results from the portal: neither the portal nor the copy could be read ({err}). The website online stays as it is; the next build tries again.")
    print("students and results from the portal: the values in the code are used:", err)
    return {}


DATA = {} if __name__ == "__main__" else _read()
ON = bool(DATA.get("pupils"))


def _four(v):
    """Text in 4 languages; an empty language shows the Karakalpak text."""
    return tuple((x or v[0]) for x in v) if v and v[0] else None


# ---------- students and tests ----------
def roster(m):
    if ON:
        m.ROSTER[:] = sorted(((c, n) for n, c, _, _ in DATA["pupils"]), key=lambda x: (int(x[0].split("-")[0]), x))
        m.SLUG.clear(); m.SLUG.update({n: a for n, _, a, _ in DATA["pupils"] if a and a != n})
        m.PHOTO.clear(); m.PHOTO.update({(c, n): p for n, c, _, p in DATA["pupils"] if p})


def tests(m):
    if ON:
        m.YEAR = DATA["year"]
        m.TESTS[:] = [dict(y=t["y"], n=t["t"], g=t["g"], date=t["d"], rows=[dict(x, ok=x.get("ok"), qn=x.get("qn")) for x in t["rows"]]) for t in DATA["tests"]]


# ---------- graduates ----------
def graduates(G):
    """G = globals() of graduates.py, before the certificates are counted."""
    if not ON:
        return
    old = {y: dict(zip(G["NAMES"][y], G["CERT_SUBJ"].get(y, []))) for y in G["NAMES"]}   # only used when the certificates of the portal are not reached
    for k in ("PLACED", "NAMES", "UNPLACED", "SECTIONS", "CLASS_INFO", "CERT_SUBJ", "INST", "ABBR"):
        G[k].clear()
    for k, v in DATA["insts"].items():
        G["INST"][k] = (*_four(v[:4]), v[4], v[5]); G["ABBR"][k] = v[6]
    G["YEARS"][:] = [(g["y"], len(g["people"])) for g in DATA["grads"]]
    for g in DATA["grads"]:
        G["CERTS"].setdefault(g["y"], dict(with_=0, top=0, ielts=0, sat=0))   # a new class; counted by certlive.py
        y, P = g["y"], g["people"]; inside = [p for p in P if p.get("inst")]
        G["PLACED"][y] = [(p["inst"], p["f"]) for p in inside]
        G["NAMES"][y] = [p["cy"] or None for p in inside]   # None = counted, but not named on the website
        un = [(i, p["cy"]) for i, p in enumerate(P) if not p.get("inst") and p["cy"]]
        if un:
            G["UNPLACED"][y] = un
        G["CERT_SUBJ"][y] = [old.get(y, {}).get(n, []) for n in G["NAMES"][y]]
        secs = g.get("secs") or {}
        if secs:
            G["SECTIONS"][y] = {s: dict(head=v.get("head") or None, names=[p["cy"] for p in P if p["cy"] and p.get("sec") == s], **{k: x for k, x in (("photos", v.get("photos")), ("about", _four(v.get("about")))) if x})
                                for s, v in sorted(secs.items())}
        else:
            G["CLASS_INFO"][y] = dict(head=None, about=_four(g.get("about")), photos=g.get("photos") or [])
        for p in P:
            if not p["cy"]:
                continue
            c = p["cy"]; G["SLUGS"][c] = p["slug"]
            if p.get("p"):
                G["PORTAL"][c] = p["p"]
            if p["la"] != G["latin_name"](c):
                G["LATIN_EXACT"][c] = p["la"]
            G["GRAD_PHOTOS"].pop(c, None)
            if p.get("photo"):
                G["GRAD_PHOTOS"][c] = p["photo"]
            s = next((x for x in G["STORIES"] if x["cy"] == c), None)
            new = {k: _four(p.get(k)) for k in ("now", "text", "advice")}
            if s is None and any(new.values()):
                s = dict(cy=c, school=[], links=[], ready=True); G["STORIES"].append(s)
            if s is not None:
                s.update(new, year=y[-4:], inst=p.get("inst"), field=p.get("f") or None, photo=p.get("photo"))
    here = {p["cy"] for g in DATA["grads"] for p in g["people"]}
    G["STORIES"][:] = [s for s in G["STORIES"] if s["cy"] in here]


def years(texts, G):
    """Texts in 4 languages that name the first and the last class of graduates."""
    return tuple(x.replace("2022/2023", G.YEARS[0][0]).replace("2025/2026", G.YEARS[-1][0]) for x in texts)


def img(up, p):
    """Address of a photo: from the store of the portal, or a file of the website."""
    return p if p.startswith("https://") else up + p


# ---------- admissions abroad ----------
def abroad(m):
    if not ON:
        return
    A = DATA["abroad"]
    m.UNI.clear(); m.UNI.update({k: (v[0] or None, v[1], v[2] or None) for k, v in A["unis"].items()})
    opt = lambda o, *ks: {k: _four(o.get(k)) for k in ks if _four(o.get(k))}
    m.OFFERS[:] = [dict(student=_four(o["student"]), cls=o.get("cls") or None, grad=o.get("grad") or None, uni=o["uni"], country=o["country"], city=o.get("city") or None, prog=_four(o.get("prog")), term=o.get("term") or None,
                        grant=o.get("grant"), date=o["date"], **opt(o, "award", "via", "status")) for o in A["offers"]]
    m.PROGRAMMES[:] = [dict(student=_four(p["student"]), name=_four(p["name"]), country=p["country"], year=p.get("year") or None, photo=p.get("photo") or None, note=_four(p.get("note")), cls=p.get("cls") or None, grad=p.get("grad") or None) for p in A["progs"]]


# ---------- homepage figures ----------
_YRS = {1: ("sońǵı 1 jılda", "last year", "so‘nggi 1 yilda", "последний год"), 4: ("sońǵı 4 jılda", "last four years", "so‘nggi 4 yilda", "последние четыре года")}
_W = {2: ("two", "два года"), 3: ("three", "три года"), 5: ("five", "пять лет"), 6: ("six", "шесть лет"), 7: ("seven", "семь лет"), 8: ("eight", "восемь лет"), 9: ("nine", "девять лет"), 10: ("ten", "десять лет")}
_UNI = ("pitkeriwshilerimiz joqarı oqıw orınlarında oqıp atır ({w} {t} den {u} i{x})", "of our graduates study at universities ({u} of {t} over the {w}{x})",
        "bitiruvchilarimiz oliygohlarda o‘qimoqda ({w} {t} nafardan {u} nafari{x})", "наших выпускников учатся в вузах ({u} из {t} за {w}{x})")
_COL = ("; taǵı {c} sı texnikumda", "; {c} more at colleges", "; yana {c} nafari texnikumda", "; ещё {c} — в техникумах")
_UNI_S = ("pitkeriwshi joqarı oqıw orınlarında", "of graduates go on to university", "bitiruvchilar oliygohlarda", "выпускников учатся в вузах")
_TEACH_S = ("muǵallim", "teachers", "o‘qituvchi", "учителей")
_EXAM_S = ("pitkeriwshi IELTS tapsırdı", "graduates took the IELTS", "bitiruvchi IELTS topshirdi", "выпускников сдали IELTS")
_dec = lambda v, i: v if i == 1 else v.replace(".", ",")


AUTO = {}   # what was counted, for the portal page: {kind: [[value, text] in 4 languages]}


def _uni(G, i):
    allp = [k for v in G.PLACED.values() for k, _ in v]; t = sum(n for _, n in G.YEARS); u = sum(1 for k in allp if G.INST[k][5] != "college"); c = len(allp) - u; n = len(G.YEARS)
    w = _YRS.get(n) or (f"sońǵı {n} jılda", f"last {_W.get(n, (n,))[0]} years", f"so‘nggi {n} yilda", f"последние {_W[n][1] if n in _W else str(n) + ' лет'}")
    return _dec(f"{100 * u / t:.1f}", i) + "%", _UNI[i].format(w=w[i], t=t, u=u, x=_COL[i].format(c=c) if c else "")


def figures(T, langs, G, short):
    """T = texts.T after build.py has filled the certificates and the exams. results_k = kinds of the tiles, results_s = short names for the first three (the hero).
    The number of teachers is put in where the tiles are drawn (build.py, about.py)."""
    A = DATA.get("figs")
    for i, l in enumerate(langs):
        R = T[l]["results"]; auto = {"uni": _uni(G, i), "certs": R[2], "exams": R[3], "teach": R[4]}
        for k, v in auto.items():
            AUTO.setdefault(k, []).append(list(v))
        if not A:
            R[0] = auto["uni"]; T[l]["results_k"] = ("uni", "own", "certs", "exams", "teach", "own"); T[l]["results_s"] = short[l]; continue
        S = {"uni": _UNI_S[i], "certs": short[l][2], "exams": _EXAM_S[i], "teach": _TEACH_S[i]}
        own = lambda x: (_dec(x["v"].replace(",", "."), i) if re.fullmatch(r"[\d.,]+%?", x["v"]) else _four(x.get("vt") or [x["v"]] * 4)[i], _four(x["t"])[i])
        T[l]["results"] = [auto[x["k"]] if x["k"] != "own" else own(x) for x in A["tiles"]]
        T[l]["results_k"] = tuple(x["k"] for x in A["tiles"])
        T[l]["results_s"] = tuple(S[x["k"]] if x["k"] != "own" else (_four(x.get("s")) or _four(x["t"]))[i] for x in A["tiles"][:3])
        T[l]["results_note"] = _four(A["note"])[i]


def asof(m):
    if ON:
        y, k = DATA["figs"]["asof"].split("-"); n = int(k) - 1
        MON = (["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"],
               ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
               ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"],
               ["январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"])
        m.FIG_ASOF = (f"{y}-jıl {MON[0][n]}", f"{MON[1][n]} {y}", f"{y}-yil {MON[2][n]}", f"{MON[3][n]} {y}")


def save(root):
    """Spare copy for the next build; the portal page looks there whether a change is online."""
    if ON:
        p = os.path.join(root, *COPY.split("/")); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump({**DATA, "auto": AUTO}, f, ensure_ascii=False, separators=(",", ":"))


# ---------- the values of the code ----------
def dump():
    import alumni as AL, graduates as G, offers as OF, results_data as RD, roster_data as RO, texts
    four = lambda v: list(v) if v else None
    clean = lambda d: {k: (list(v) if isinstance(v, tuple) else v) for k, v in d.items() if v not in (None, [], "")}
    st = {s["cy"]: s for s in G.STORIES}; grads = []
    for y, _ in G.YEARS:
        ppl = []
        for p in (p for p in AL.PEOPLE if p["y"] == y):
            s = st.get(p["cy"]) or {}
            ppl.append(clean(dict(cy=p["cy"], la=G.latin_name(p["cy"]), slug=p["slug"], inst=p["inst"], f=p["field"], photo=p["photo"], sec=p["sec"], now=s.get("now"), text=s.get("text"), advice=s.get("advice"))))
        grads.append(dict(y=y, rev=1, people=ppl, secs={k: clean(dict(head=v.get("head"), photos=v.get("photos"), about=v.get("about"))) for k, v in G.SECTIONS.get(y, {}).items()}))
    own = lambda k, s: dict({"s": s} if s else {}, k="own", v=texts.T["kaa"]["results"][k][0], t=[texts.T[l]["results"][k][1] for l in texts.ORDER])
    return dict(
        year=RD.YEAR, pupils=[[n, c, RO.SLUG.get(n), None] for c, n in RO.ROSTER],
        tests=[dict(y=t["y"], t=t["n"], g=t["g"], d=t["date"], rev=1, rows=t["rows"]) for t in RD.TESTS], grads=grads,
        insts={k: [*v[:6], G.ABBR.get(k, k.upper())] for k, v in G.INST.items()},
        abroad=dict(unis={k: list(v) for k, v in OF.UNI.items()}, offers=[clean({k: v for k, v in o.items() if k != "news"}) for o in OF.OFFERS], progs=[clean(p) for p in OF.PROGRAMMES]),
        figs=dict(tiles=[dict(k="uni"), own(1, ["ChSB sapa kórsetkishi", "ChSB quality rate", "ChSB sifat ko‘rsatkichi", "качество знаний по ЧСБ"]), dict(k="certs"), dict(k="exams"), dict(k="teach"),
                         dict(own(5, None), vt=[texts.T[l]["results"][5][0] for l in texts.ORDER])], note=[texts.T[l]["results_note"] for l in texts.ORDER], asof="2026-12"),
        revs={})


def lists():
    import graduates as G, offers as OF, results as RS
    o = dict(city={k: list(v) for k, v in G.CITY.items()}, field={k: list(v) for k, v in G.FIELD.items()}, country={k: [v[0], *v[1]] for k, v in OF.COUNTRY.items()}, subj={k: [*v[0], v[1], v[2]] for k, v in RS.SUBJ.items()})
    return ("// Lists to choose from on the page Students and results (siteresults.html). Made by: python3 _src/resultlive.py lists > portal/result-lists.js. Do not change by hand.\n"
            "const RLS = " + json.dumps(o, ensure_ascii=False, separators=(",", ":")) + ";\n")


if __name__ == "__main__":
    import contextlib
    sys.modules["resultlive"] = sys.modules["__main__"]   # the modules see empty DATA: the values as they are typed
    with contextlib.redirect_stdout(sys.stderr):
        d = lists() if sys.argv[1:] == ["lists"] else dump()
    if sys.argv[1:] == ["lists"]:
        sys.stdout.write(d)
    elif sys.argv[1:] == ["seed"]:
        q = lambda v: "'" + (v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, separators=(",", ":"))).replace("'", "''") + "'"
        no = lambda x, *ks: {k: v for k, v in x.items() if k not in ks}
        rows = [("insts", d["insts"]), ("abroad", d["abroad"]), ("figs", d["figs"])] + [(f'g-{g["y"][-4:]}', no(g, "rev")) for g in d["grads"]] + [(f't-{t["y"][:4]}-{t["t"]}-{t["g"]}', no(t, "rev")) for t in d["tests"]]
        print(",\n".join(f"  ('{k}', {q(v)})" for k, v in rows)); print("--- addresses"); print(",\n".join(f"  ({q(n)}, {q(a)})" for n, _, a, _ in d["pupils"] if a))
    else:
        json.dump(d, sys.stdout, ensure_ascii=False, indent=1)
