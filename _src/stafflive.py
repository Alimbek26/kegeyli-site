"""Teachers and staff changed in the portal (portal/sitestaff.html, sql/211): read once per build from anon stf_public().
The lists in teachers.py, profiles.py, experience.py, birthdays.py, emails.py, heads.py and lprofile.py stay as the starting values; each of these
modules calls its function here on its last line, which puts the people of the portal in their place. Everything else keeps using the lists.
- key: the name a person is known by in the code (teachers: Cyrillic, staff: Latin). It never changes, also when the name is corrected, so web
  addresses and the notes kept in the code (qa.py, seminars.py, lfeat.py, …) stay with the person. The name shown is data la / cy.
- LEFT: people who left. They are on no list and in no number; their old address leads to the list (redirects()), older seminars keep the name.
- Photos added in the portal lie in R2; photos() makes the three sizes the website uses. No new photo: the file in photos/ stays.
- Portal not reached: the copy on the live website (portal/data/site-staff.json, written by save()). Neither reached: the build STOPS on GitHub, so
  nobody comes back or disappears by accident. sql/211 not run yet (404): the lists of the code. Tests: KQ_STAFF_FILE = a saved answer of stf_public().
- python3 _src/stafflive.py lists > portal/staff-lists.js   the lists of the code (subjects, positions, …) for the portal page; run it after changing one of them
  (and add the new key to stf_clean()/stf_word() of sql/211: tests/unit/staff_lists_test.js compares them).
- python3 _src/stafflive.py seed   prints the rows of the lists as they stand in portal/sql/211-site-staff.sql."""
import io, json, os, re, sys, time, urllib.error, urllib.request

SB = ("https://giktgjvhfsijthmogjna.supabase.co", "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp")   # public key, same as in build.py
COPY = "portal/data/site-staff.json"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ("kaa", "en", "uz", "ru")


def _get(url, tries=2):
    for n in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return r.read()
        except Exception:
            if n + 1 == tries:
                raise
            time.sleep(2)


def _read():
    f = os.environ.get("KQ_STAFF_FILE")
    if f:
        with open(f, encoding="utf-8") as h:
            return json.load(h)
    url, key = SB; err = None
    for n in range(3):
        try:
            rq = urllib.request.Request(url + "/rest/v1/rpc/stf_public", data=b"{}", method="POST", headers={"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"})
            with urllib.request.urlopen(rq, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:   # sql/211 was not run yet
                return {}
            err = e
        except Exception as e:
            err = e
        time.sleep(2 * n)
    print("teachers and staff from the portal: not reached, using the copy on the live site:", err)
    try:
        return json.loads(_get("https://kegeyliqm.uz/" + COPY, 1).decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 404:   # nothing was ever read from the portal
            return {}
        err = e
    except Exception as e:
        err = e
    if os.environ.get("GITHUB_ACTIONS"):
        raise SystemExit(f"teachers and staff from the portal: neither the portal nor the copy could be read ({err}). The website online stays as it is; the next build tries again.")
    print("teachers and staff from the portal: the lists in the code are used:", err)
    return {}


DATA = {} if __name__ == "__main__" else _read()
ON = bool(DATA.get("people"))
_ALL = DATA.get("people") or []
TEACH = [p for p in _ALL if p["kind"] == "teacher"]
STAFF = [p for p in _ALL if p["kind"] == "staff"]
LEFT = {("lead:" if p["kind"] == "staff" else "") + p["key"]: p for p in DATA.get("left") or []}
SLUG = {p["key"]: p["slug"] for p in _ALL + (DATA.get("left") or [])}
_KEY = {p["slug"]: p["key"] for p in TEACH}
ALSO = {p["key"]: _KEY[p["data"]["t"]] for p in STAFF if p["data"].get("t") in _KEY}   # member of staff -> the same person as a teacher


def _four(v):
    """Text in 4 languages; an empty language shows the Karakalpak text."""
    return tuple((x or v[0]) for x in v) if v and v[0] else None


def _own(v, table, pre, make=tuple):
    """A key of a table of the code, or a name typed in the portal (4 languages), which gets its own row in the table."""
    if not isinstance(v, list):
        return v
    v = _four(v); k = pre + re.sub(r"\W+", "-", v[0].lower())
    table.setdefault(k, make(v)); return k


def by_name(cy):
    """The key of a teacher whose name in the portal (Cyrillic) is cy: seminars name people by it."""
    return next((p["key"] for p in TEACH if cy in (p["key"], p["data"]["cy"])), None) or next((p["key"] for k, p in LEFT.items() if p["kind"] == "teacher" and cy in (p["key"], p["cy"])), cy)


def by_lead(cy):
    return next((p["key"] for p in STAFF if p["data"]["cy"] == cy), None) or next((p["key"] for p in LEFT.values() if p["kind"] == "staff" and p["cy"] == cy), None)


# ---------- one function for each module ----------
def teachers(m):
    if not ON:
        return
    lang4 = lambda v: dict(zip(LANGS, v))
    m.TEACHERS[:] = [(p["key"], _own(p["data"]["subj"], m.SUBJECTS, "x-", lang4), p["data"]["cat"] or None) for p in TEACH]
    m.LEADERS[:] = [(p["key"], _cy_key(m, p), _own(p["data"]["role"], m.ROLES, "x-", lang4)) for p in STAFF]
    for p in TEACH + [x for x in LEFT.values() if x["kind"] == "teacher"]:
        d = p.get("data") or p; k = p["key"]
        for new, exact, plain in ((d["la"], m.LATIN_EXACT, m.latin_raw(k)), (d["cy"], m.CYR_EXACT, k)):
            exact.pop(k, None)
            if new != plain:
                exact[k] = new
    m.LEADER_INFO.clear()
    for p in STAFF:
        if p["data"]["info"]:
            m.LEADER_INFO[p["key"]] = [_four(x) for x in p["data"]["info"]]


def _cy_key(m, p):
    return next((cy for la, cy, _ in m.LEADERS if la == p["key"]), p["data"]["cy"])


def profiles(m):
    if not ON:
        return
    m.PROFILES[:] = []
    for p in TEACH:
        d = p["data"]
        o = dict(edu=[(y, _own(u, m.UNI, "x-"), g) for y, u, g in d["edu"]], spec=_own(d["spec"], m.SPEC, "x-") or None, train=d["train"],
                 ach=[_four(a["t"]) + (([(u, tuple(n)) for u, n in a["l"]],) if a.get("l") else ()) for a in d["ach"]])
        for k in ("pos", "prev", "prevwork"):
            if _four(d[k]):
                o[k] = _four(d[k])
        if d["join"] and not d["since"]:   # without the year of the first job only the year is shown
            o["since"] = int(d["join"][:4])
        m.PROFILES.append(o)


def experience(m):
    if ON:
        m.EXP.clear()
        m.EXP.update({p["key"]: (p["data"]["since"], tuple(int(x) for x in p["data"]["join"].split("-")) if p["data"]["join"] else None) for p in TEACH if p["data"]["since"]})


def birthdays(m):
    if not ON:
        return
    m.BDAY.clear()
    for p in TEACH:
        x = [int(v) for v in p["data"]["bd"].split("-")] if p["data"]["bd"] else None   # 1990-05-24, or 05-24 without the year
        if x:
            m.BDAY[p["key"]] = (x[1], x[2], x[0]) if len(x) == 3 else tuple(x)


def emails(m):
    if ON:
        m.EMAIL.clear(); m.EMAIL.update({p["key"]: p["data"]["email"] for p in _ALL if p["data"]["email"]})


def heads(m):
    """Class teachers: the same list as in the portal (teachers.head_classes). A class without a class teacher is left out."""
    if ON:
        h = {c: _KEY[s] for c, s in (DATA.get("heads") or {}).items() if s in _KEY}
        m.HEADS[:] = [(c, h[c]) for c in sorted(h, key=lambda c: (int(c.split("-")[0]), c))]


def leaders(m):
    """lprofile.py: names as shown, phone and Telegram."""
    if not ON:
        return
    m.PERSONAL.clear()
    for p in STAFF:
        d = p["data"]
        if d["phone"] or d["tg"]:
            m.PERSONAL[p["key"]] = (d["phone"] or None, d["tg"] or None)
        if (d["la"], d["cy"]) != tuple(m.full(p["key"], next(l[1] for l in m.LEADERS if l[0] == p["key"]), x) for x in ("kaa", "ru")):
            m.FULL[p["key"]] = sys.modules["teachers"].LEAD_SHOWN[p["key"]] = (d["la"], d["cy"])


def redirects():
    """Old addresses of people who left -> the list."""
    return {("leadership/" if p["kind"] == "staff" else "teachers/") + p["slug"] + "/": "leadership/" if p["kind"] == "staff" else "teachers/" for p in LEFT.values()}


# ---------- photos ----------
def photos():
    """The photos added in the portal, in the sizes of the website. People who left: their photos are not published any more."""
    if not ON:
        return
    from PIL import Image
    for p in _ALL:
        f = p["data"].get("photo"); base = os.path.join(ROOT, "photos", "leaders" if p["kind"] == "staff" else "teachers", p["slug"])
        if not f:
            continue
        if f == "none":
            _gone(base); continue
        try:
            big, face = (Image.open(io.BytesIO(_get(f[k]))).convert("RGB") for k in ("p", "s"))
        except Exception as e:   # the last build has it already
            print("photo from the portal not reached:", p["slug"], e)
            for x in ("", "-p", "-s"):
                try:
                    b = _get(f"https://kegeyliqm.uz/photos/{os.path.basename(os.path.dirname(base))}/{p['slug']}{x}.jpg", 1)
                    with open(f"{base}{x}.jpg", "wb") as h:
                        h.write(b)
                except Exception:
                    pass
            continue
        for x, im, size in (("-p", big, (720, 960)), ("", face, (480, 480)), ("-s", face, (160, 160))):
            im.resize(size, Image.LANCZOS).save(f"{base}{x}.jpg", quality=86, optimize=True, progressive=True)
        if os.path.exists(base + "-full.jpg"):
            os.remove(base + "-full.jpg")
    for p in LEFT.values():
        _gone(os.path.join(ROOT, "photos", "leaders" if p["kind"] == "staff" else "teachers", p["slug"]))


def _gone(base):
    for x in ("", "-p", "-s", "-full"):
        if os.path.exists(f"{base}{x}.jpg"):
            os.remove(f"{base}{x}.jpg")


def save(root):
    """Spare copy for the next build; the portal page looks there which version of a person is online."""
    p = os.path.join(root, *COPY.split("/")); os.makedirs(os.path.dirname(p), exist_ok=True)
    if ON:
        with open(p, "w", encoding="utf-8") as f:
            json.dump(DATA, f, ensure_ascii=False, separators=(",", ":"))


# ---------- the lists of the code as rows of sql/211 ----------
def dump():
    import birthdays as B, emails as E, experience as X, heads as H, lprofile as L, profiles as P, teachers as T, tprofile as TP
    out = []; none = ["", "", "", ""]
    for j, (k, s, c) in enumerate(T.TEACHERS):
        p = P.PROFILES[j]; ex = X.EXP.get(k) or (None, None); b = B.BDAY.get(k)
        join = "-".join(f"{v:02d}" for v in ex[1]) if ex[1] else str(p.get("since") or "")
        out.append(dict(slug=TP.slug(k), kind="teacher", key=k, pos=j + 1, data=dict(
            la=T.latin(k), cy=T.cyr(k), subj=s, cat=c or "", edu=[list(e) for e in p["edu"]], spec=p["spec"] or "", train=p["train"], since=ex[0], join=join,
            bd=(f"{b[2]}-" if len(b) > 2 else "") + f"{b[0]:02d}-{b[1]:02d}" if b else "", email=E.EMAIL.get(k, ""), pos=list(p.get("pos") or none), prev=list(p.get("prev") or none), prevwork=list(p.get("prevwork") or none),
            ach=[dict(t=list(a[:4]), l=[[u, list(n)] for u, n in a[4]] if len(a) > 4 else []) for a in p["ach"]], photo="")))
    for n, (k, cy, r) in enumerate(T.LEADERS):
        ph, tg = L.PERSONAL.get(k) or ("", "")
        out.append(dict(slug=L.slug(k), kind="staff", key=k, pos=n + 1, data=dict(la=L.full(k, cy, "kaa"), cy=L.full(k, cy, "ru"), role=r, email=E.EMAIL.get(k, ""), phone=ph or "", tg=tg or "",
            info=[list(x) for x in T.LEADER_INFO.get(k, [])], t=TP.slug(T.TEACHERS[L.MERGED[n]][0]) if n in L.MERGED else "", photo="")))
    return dict(people=[dict(p, rev=1) for p in out], left=[], heads={c: TP.slug(H.HEAD[c][0]) for c, _ in H.HEADS})


def lists():
    """portal/staff-lists.js: [Karakalpak, English, Uzbek, Russian] of every key that can be chosen in the portal."""
    import profiles as P, teachers as T
    four = lambda t: {k: [v[x] for x in LANGS] if isinstance(v, dict) else list(v) for k, v in t.items() if not k.startswith("x-")}
    d = dict(subj=four(T.SUBJECTS), role=four(T.ROLES), cat=four(T.CATS), uni=four(P.UNI), spec=four(P.SPEC), deg=four(P.DEG))
    row = lambda k, t: f"  {k}: {{\n" + ",\n".join(f"    {n}: {json.dumps(v, ensure_ascii=False)}" for n, v in t.items()) + "\n  }"
    return ("// Made by: python3 _src/stafflive.py lists > portal/staff-lists.js. Do not edit by hand. Order: Karakalpak, English, Uzbek, Russian.\n"
            "const STFL = {\n" + ",\n".join(row(k, t) for k, t in d.items()) + "\n};\n")


if __name__ == "__main__":
    import contextlib
    sys.modules["stafflive"] = sys.modules["__main__"]   # the modules see empty DATA: the lists as they are typed
    with contextlib.redirect_stdout(sys.stderr):
        d = dump(); js = lists()
    q = lambda s: "'" + s.replace("'", "''") + "'"
    if sys.argv[1:] == ["seed"]:
        print(",\n".join(f"  ({q(p['slug'])}, {q(p['kind'])}, {q(p['key'])}, {p['pos']}, {q(json.dumps(p['data'], ensure_ascii=False, separators=(',', ':')))})" for p in d["people"]))
    elif sys.argv[1:] == ["lists"]:
        print(js, end="")
    else:   # an answer of stf_public() with the same people, for tests
        json.dump(d, sys.stdout, ensure_ascii=False, indent=1)
