"""Contact details and admission dates changed in the portal (portal/siteinfo.html, sql/208): read once per build from anon si_public().
- PHONE, PHONE_TXT, EMAIL, TG, … and ADM (admission) hold the current values. build.py, upcoming.py and homeplus.py take them from here.
- Many texts carry the phone, the address or the office hours inside a sentence (texts.py, extra.py, policies.py, …). They are typed with the values
  of DEFAULT below; fit() puts the current ones in when a page is written. So: in a new text type the DEFAULT value, or use the names above.
  Not touched (SKIP): the texts of news, "What's new" and the personal pages of the leaders; their header and footer are.
- papers(): the same for the letterheads of the portal's papers. Only on GitHub, in the copy that is published, never in the repository.
- Portal not reached: the copy on the live website (portal/data/site-info.json, written by save()). Neither reached: the build STOPS on GitHub,
  so old contact details never come back. sql/208 not run yet (404): DEFAULT. Tests: KQ_INFO_FILE = a saved answer of si_public()."""
import datetime as _dt, json, os, re, time, urllib.error, urllib.request

SB = ("https://giktgjvhfsijthmogjna.supabase.co", "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp")   # public key, same as in build.py
COPY = "portal/data/site-info.json"
LANGS = ("kaa", "en", "uz", "ru")
# the same values as in portal/sql/208-site-info.sql
DEFAULT = {
 "contact": {"phone": "+998906543398", "email": "ixm013@piima.uz", "tg": "Kegeyliqanigelestirilgenmektebi", "tg2": "mr_successor", "hot": "+998712074048", "form": "a9aa2bb5-5bc2-4b33-a802-1eab51f19597",
  "addr": {"kaa": "9-úy, Kegeyli Gúzarı, Kegeyli qalası, Qaraqalpaqstan Respublikası, 230500", "en": "9 Kegeyli Gúzari, Kegeyli town, Republic of Karakalpakstan, 230500",
           "uz": "9-uy, Kegeyli Gúzari, Kegeyli shahri, Qoraqalpog‘iston Respublikasi, 230500", "ru": "г. Кегейли, Кегейли Гузары, д. 9, Республика Каракалпакстан, 230500"},
  "lat": 42.764889, "lng": 59.623139, "map": "https://maps.app.goo.gl/ZpG2M65NVNU99asAA", "from": "08:30", "to": "17:00", "days": "sat"},
 "admission": {"open": "2027-05-15", "close": "2027-06-04", "official": True, "test": "", "test_to": "", "result": "", "official2": False,
  "apply": "https://ariza.piima.uz", "mygov": "https://my.gov.uz/oz/service/854"}}
# other spellings of the same address in the code, by language
ADDR = {
 "kaa": ("9-úy, Kegeyli Gúzarı, Kegeyli qalası, Qaraqalpaqstan Respublikası", "9-úy, Kegeyli Gúzarı, Kegeyli qalası", "Qaraqalpaqstan Respublikası, Kegeyli qalası, Kegeyli Gúzarı, 9-úy, 230500",
         "Qaraqalpaqstan Respublikası, Kegeyli qalası,<br>Kegeyli Gúzarı, 9-úy, 230500", "230500, Qaraqalpaqstan Respublikası, Kegeyli rayonı, Kegeyli gúzarı kóshesi, 9-úy"),
 "en": ("9 Kegeyli Gúzari, Kegeyli town, Republic of Karakalpakstan, Uzbekistan, 230500", "9 Kegeyli Guzari, Kegeyli town, Republic of Karakalpakstan, Uzbekistan, 230500",
        "9 Kegeyli Gúzari, Kegeyli town, Republic of Karakalpakstan, Uzbekistan", "9 Kegeyli Gúzari, Kegeyli, Republic of Karakalpakstan, Uzbekistan", "9 Kegeyli Gúzari, Kegeyli town"),
 "uz": ("9-uy, Kegeyli Gúzari, Kegeyli shahri, Qoraqalpog‘iston Respublikasi", "9-uy, Kegeyli Gúzari, Kegeyli shahri", "9-uy, Kegeyli guzari, Kegeyli shahri, Qoraqalpog‘iston Respublikasi, 230500",
        "Qoraqalpog‘iston Respublikasi, Kegeyli shahri, Kegeyli guzari, 9-uy, 230500"),
 "ru": ("г. Кегейли, Кегейли Гузары, д. 9, Республика Каракалпакстан", "г. Кегейли, Кегейли Гузары, д. 9", "Республика Каракалпакстан, г. Кегейли, Кегейли гузары, дом 9, 230500",
        "Республика Каракалпакстан, г. Кегейли, гузар Кегейли, дом 9, 230500")}
# office days in the texts: Monday–Saturday -> Monday–Friday (only where the office hours follow)
DAYS = (("úyshembi–shembi", "úyshembi–juma"), ("ushanba–shanba", "ushanba–juma"), ("Monday–Saturday", "Monday–Friday"), ("Monday to Saturday", "Monday to Friday"), ("Mon–Sat", "Mon–Fri"), ("Mo-Sa", "Mo-Fr"),
        ("онедельник–суббота", "онедельник–пятница"), ("понедельника по субботу", "понедельника по пятницу"), ("пн–сб", "пн–пт"), ("Пн–Сб", "Пн–Пт"))
SKIP = ("news/", "leadership/", "whatsnew/")
PAPERS = ("cert-mag-core.js", "cert-one.js", "letters-docs.js", "letters.js", "observe-report.js", "observe-i18n.js", "orders-doc.js")


def _read():
    f = os.environ.get("KQ_INFO_FILE")
    if f:
        with open(f, encoding="utf-8") as h:
            return json.load(h)
    url, key = SB; err = None
    for n in range(3):
        try:
            rq = urllib.request.Request(url + "/rest/v1/rpc/si_public", data=b"{}", method="POST", headers={"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"})
            with urllib.request.urlopen(rq, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:   # sql/208 was not run yet
                return {}
            err = e
        except Exception as e:
            err = e
        time.sleep(2 * n)
    print("contact details from the portal: not reached, using the copy on the live site:", err)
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
        raise SystemExit(f"contact details from the portal: neither the portal nor the copy could be read ({err}). The website online stays as it is; the next build tries again.")
    print("contact details from the portal: the values typed in the code are used:", err)
    return {}


def _txt(p):   # +998 90 654 33 98
    return f"{p[:4]} {p[4:6]} {p[6:9]} {p[9:11]} {p[11:]}"


def _host(u):
    return re.sub(r"^https://|/.*$", "", u)


DATA = _read()
C = {**DEFAULT["contact"], **(DATA.get("contact") or {})}
ADM = {**DEFAULT["admission"], **(DATA.get("admission") or {})}
_D, _DA = DEFAULT["contact"], DEFAULT["admission"]
PHONE, EMAIL, HOT = C["phone"], C["email"], C["hot"]
PHONE_TXT, HOT_TXT = _txt(PHONE), _txt(HOT)
TG_NAME, TG = C["tg"], "https://t.me/" + C["tg"]
TG2_NAME, TG2 = C["tg2"], "https://t.me/" + C["tg2"]        # the counsellor: questions about universities, clubs, partners
LAT, LNG = float(C["lat"]), float(C["lng"])
MAP = C["map"] or f"https://www.google.com/maps?q={LAT},{LNG}"
FORM_KEY = C["form"]   # web3forms.com: the mailbox of this key gets the messages of the forms
HOURS = f'{C["from"]}–{C["to"]}'
_day = _dt.date.fromisoformat
ADM_YEAR = _day(ADM["close"]).year
ADM_STRIP_FROM = (_day(ADM["open"]) - _dt.timedelta(days=30)).isoformat()   # the thin line on every page: 30 days before opening


def _pairs():
    o = []
    for a, b in ((_D["phone"], PHONE), (_D["hot"], HOT)):
        o += [(a, b), (_txt(a), _txt(b))]
    o += [(_D["email"], EMAIL), (_D["tg"], TG_NAME), (_D["tg2"], TG2_NAME), (_D["map"], MAP), (_DA["mygov"], ADM["mygov"]),
          (_DA["apply"], ADM["apply"]), (_host(_DA["apply"]), _host(ADM["apply"]))]
    for l in LANGS:
        if C["addr"][l] != _D["addr"][l]:
            o += [(a, C["addr"][l]) for a in (_D["addr"][l], *ADDR[l])]
    return {a: b for a, b in o if a != b}


_P = _pairs()
# a new value may contain an old one ("… , 9-úy" inside a longer address): it is matched first and left alone
_RX = re.compile("|".join(re.escape(x) for x in sorted({*_P, *_P.values()}, key=len, reverse=True))) if _P else None
_DAY = dict(DAYS)
_HX = re.compile("(?:(" + "|".join(re.escape(a) for a, _ in DAYS) + r")([^<>\d]{0,10}))?" + re.escape(_D["from"]) + "([–-])" + re.escape(_D["to"]))
_HOURS_NEW = any(C[k] != _D[k] for k in ("from", "to", "days"))


def _hours(s):
    if not _HOURS_NEW:
        return s
    return _HX.sub(lambda m: ((m.group(1) if C["days"] == "sat" else _DAY[m.group(1)]) + m.group(2) if m.group(1) else "") + C["from"] + m.group(3) + C["to"], s)


def _all(s):
    return _hours(_RX.sub(lambda m: _P.get(m.group(), m.group()), s) if _RX else s)


def fit(s, sub=""):
    """The text with today's contact details. Nothing was changed in the portal: the text comes back as it is."""
    if sub.startswith(SKIP):   # only the frame of the page (header, footer, data for Google); on people's pages also the school hours
        a, b = s.find("<main"), s.rfind("</main>")
        if a < 0 or b < a:
            return s
        mid = _hours(s[a:b]) if sub.startswith("leadership/") else s[a:b]
        return _all(s[:a]) + mid + _all(s[b:])
    return _all(s)


def papers(root):
    """Letterheads of the portal's papers, in the published copy only."""
    if not os.environ.get("GITHUB_ACTIONS"):
        return
    for f in PAPERS:
        p = os.path.join(root, "portal", f)
        with open(p, encoding="utf-8") as h:
            a = h.read()
        b = fit(a)
        if b != a:
            with open(p, "w", encoding="utf-8") as h:
                h.write(b)


def save(root):
    p = os.path.join(root, *COPY.split("/")); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"contact": C, "admission": ADM}, f, ensure_ascii=False, separators=(",", ":"))
