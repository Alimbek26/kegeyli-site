"""Timetable, bell times and school calendar changed in the portal (portal/sitetime.html, sql/212): read once per build from anon tc_public().
The values in timetable.json, build.py (TT_SUBJ, BELLS), schoolcal.py (YEAR, TERMS, BREAKS, DAYS_OFF) and changes.py stay as the starting values:
cal() is called in schoolcal.py, the rest at the top of build.py; they put the values of the portal in their place. Everything else keeps using the lists.
- A lesson is [subject key, teacher slug] in the portal and [subject key, short name] on the website ("Example A"): `names` of the answer is the bridge.
- A timetable or a calendar prepared for later becomes the current one by itself on its day: tc_public() already answers with the right one.
- Holidays are not typed: they are the days between the terms (BREAKS), the summer holiday is everything after the last term until 31 August.
- pdf/ holds the timetable of the code as ready files. PDF_OK is False as soon as the portal has another timetable: then the pages print themselves.
- Portal not reached: the copy on the live website (portal/data/site-time.json, written by save()). Neither reached: the build STOPS on GitHub, so an old
  timetable never comes back. sql/212 not run yet (404): the values of the code. Tests: KQ_TIME_FILE = a saved answer of tc_public().
- python3 _src/timelive.py        prints the answer of tc_public() with the values of the code (for tests)
- python3 _src/timelive.py seed   prints the rows of the values of the code as they stand in portal/sql/212-site-time.sql."""
import datetime as _dt, json, os, sys, time, urllib.error, urllib.request

SB = ("https://giktgjvhfsijthmogjna.supabase.co", "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp")   # public key, same as in build.py
COPY = "portal/data/site-time.json"
HERE = os.path.dirname(os.path.abspath(__file__))
DAYS = ("mon", "tue", "wed", "thu", "fri")
_day = _dt.date.fromisoformat


def _read():
    f = os.environ.get("KQ_TIME_FILE")
    if f:
        with open(f, encoding="utf-8") as h:
            return json.load(h)
    url, key = SB; err = None
    for n in range(3):
        try:
            rq = urllib.request.Request(url + "/rest/v1/rpc/tc_public", data=b"{}", method="POST", headers={"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"})
            with urllib.request.urlopen(rq, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:   # sql/212 was not run yet
                return {}
            err = e
        except Exception as e:
            err = e
        time.sleep(2 * n)
    print("timetable and calendar from the portal: not reached, using the copy on the live site:", err)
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
        raise SystemExit(f"timetable and calendar from the portal: neither the portal nor the copy could be read ({err}). The website online stays as it is; the next build tries again.")
    print("timetable and calendar from the portal: the values in the code are used:", err)
    return {}


DATA = {} if __name__ == "__main__" else _read()
ON = bool(DATA.get("table"))
PDF_OK = True


def code_table():
    with open(os.path.join(HERE, "timetable.json"), encoding="utf-8") as f:
        return json.load(f)


def table():
    """The timetable in the shape of timetable.json."""
    if not ON:
        return code_table()
    n = DATA["names"]; t = DATA["table"]; d = _day(t["from"])
    out = {c: {k: {p: [[s, n.get(sl, "")] for s, sl in w[k][p]] for p in sorted(w[k], key=int)} for k in DAYS if w.get(k)} for c, w in t["classes"].items()}
    return {"date": f"{d:%d.%m.%Y}", "classes": {c: out[c] for c in sorted(out, key=lambda c: (int(c.split("-")[0]), c))}}


def teachers(tt, by_name):
    """Short name -> number in TEACHERS. With the portal it comes from the teacher's page, without it from the letters of the name (tprofile.tt_index)."""
    if not ON:
        return by_name(tt)
    import heads, tprofile as TP
    from teachers import TEACHERS
    at = {TP.slug(x[0]): j for j, x in enumerate(TEACHERS)}
    used = {x[1] for c in tt["classes"].values() for d in c.values() for p in d.values() for x in p} | {x.get(k) for x in DATA.get("changes") or [] for k in ("t", "o")}
    head = {v[0] for v in heads.HEAD.values()}   # "Future Hour" on Monday belongs to the class teacher, also one without other lessons
    return {short: at[sl] for sl, short in DATA["names"].items() if sl in at and (short in used or TEACHERS[at[sl]][0] in head)}


def subjects(t):
    """TT_SUBJ of build.py: names in 4 languages and the colour; an empty language shows the Karakalpak name."""
    if ON:
        t.clear(); t.update({k: (a, b or a, c or a, d or a, col) for k, a, b, c, d, col in DATA["subj"]["list"]})


def bells(b):
    if ON:
        b[:] = [tuple(x.lstrip("0") for x in y) for y in DATA["bells"]["list"]]   # 09:00 -> 9:00


def changes(m):
    if ON:
        m.CH[:] = DATA.get("changes") or []


def ready(subj, times, was_subj, was_times):
    """Called once when everything is read: are the ready PDF files still right?"""
    global PDF_OK
    PDF_OK = not ON or (table()["classes"], subj, times) == (code_table()["classes"], was_subj, was_times)


def cal(m):
    """schoolcal.py: the school year, terms, holidays and days off."""
    if not ON:
        return
    c = DATA["cal"]; one = _dt.timedelta(1); T = c["terms"]
    m.YEAR = c["year"]
    m.TERMS[:] = [(str(n + 1), a, b) for n, (a, b) in enumerate(T)]
    m.BREAKS[:] = [(k, (_day(T[n][1]) + one).isoformat(), (_day(T[n + 1][0]) - one).isoformat() if n < 3 else T[3][1][:4] + "-08-31") for n, k in enumerate(("autumn", "winter", "spring", "summer"))]
    m.BREAKS[:] = [x for x in m.BREAKS if x[1] <= x[2]]
    off = []
    for x in c["off"]:
        k = x.get("k")
        if k not in m.OFF:   # a name typed in the portal
            k = "x-" + x["d"]; n = x["n"]; m.OFF[k] = tuple(v or n[0] for v in n)
        off.append((x["d"], k))
    m.DAYS_OFF[:] = off


def save(root):
    """Spare copy for the next build; the portal page looks there whether a change is online."""
    if ON:
        p = os.path.join(root, *COPY.split("/")); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(DATA, f, ensure_ascii=False, separators=(",", ":"))


def dump():
    """The values of the code in the shape of tc_public()."""
    import ast, re, schoolcal as C, tprofile as TP
    from teachers import TEACHERS
    src = open(os.path.join(HERE, "build.py"), encoding="utf-8").read()
    lit = lambda name: ast.literal_eval(re.search(r"^" + name + r" = ([{\[].*?^ *[^\n]*[}\]])(?: *#[^\n]*)?\n(?=\S)", src, re.S | re.M).group(1))
    tt = code_table(); d = tt["date"].split("."); M = TP.tt_index(tt); sl = {t: TP.slug(TEACHERS[j][0]) for t, j in M.items()}
    return dict(
        table=dict(rev=1, **{"from": "-".join(reversed(d))}, classes={c: {k: {p: [[s, sl.get(t, "")] for s, t in x] for p, x in w.items()} for k, w in v.items()} for c, v in tt["classes"].items()}),
        subj=dict(rev=1, list=[[k, *v] for k, v in lit("TT_SUBJ").items()]), bells=dict(rev=1, list=[[x.zfill(5) for x in b] for b in lit("BELLS")]),
        cal=dict(rev=1, year=C.YEAR, terms=[[a, b] for _, a, b in C.TERMS], off=[dict(d=d, k=k) for d, k in C.DAYS_OFF]),
        names={v: k for k, v in sorted(sl.items(), key=lambda x: x[1])}, changes=[])


if __name__ == "__main__":
    import contextlib
    sys.modules["timelive"] = sys.modules["__main__"]   # schoolcal.py sees empty DATA: the values as they are typed
    with contextlib.redirect_stdout(sys.stderr):
        d = dump()
    if sys.argv[1:] == ["seed"]:
        q = lambda v: "'" + json.dumps(v, ensure_ascii=False, separators=(",", ":")).replace("'", "''") + "'"
        rows = [(s, {k: v for k, v in d[s].items() if k != "rev"}) for s in ("subj", "bells", "cal", "table")]
        print(",\n".join(f"  ('{s}', {q(v)})" for s, v in rows)); print("--- names"); print(",\n".join(f"  ('{k}', {q(v)[1:-1].strip(chr(34)).join(chr(39) * 2)})" for k, v in d["names"].items()))
    else:
        json.dump(d, sys.stdout, ensure_ascii=False, indent=1)
