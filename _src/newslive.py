"""News and announcements written in the portal (portal/sitenews.html, sql/207): read once per build from anon sn_public().
- entries(): posts for news.NEWS, the same shape as the hand-typed ones. notices(): announcements for ann.ANN. Hand-typed ones in news.py / ann.py go on working.
- Portal not reached: the copy on the live website (portal/data/site-news.json, written by save() at the end of build.py) is used, so nothing disappears.
  Neither reached: the build STOPS on GitHub (the old website stays online) instead of publishing a website without the posts.
- sql/207 not run yet (404): no posts, no error. Tests: KQ_NEWS_FILE = a saved answer of sn_public().
Everything typed in the portal is plain text: safe() leaves no character that could become HTML or end an attribute."""
import json, os, re, time, urllib.error, urllib.request

SB = ("https://giktgjvhfsijthmogjna.supabase.co", "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp")   # public key, same as in build.py
COPY = "portal/data/site-news.json"
LANGS = ("kaa", "en", "uz", "ru")
MORE = ("Tolıǵıraq", "More", "Batafsil", "Подробнее")
_SLUG = re.compile(r"\d{4}-\d\d-\d\d-[a-z0-9-]{1,80}")
_DATA = None


def data():
    global _DATA
    if _DATA is None:
        _DATA = _read()
    return _DATA


def _read():
    none = {"news": [], "notices": []}
    f = os.environ.get("KQ_NEWS_FILE")
    if f:
        with open(f, encoding="utf-8") as h:
            return json.load(h)
    url, key = SB; err = None
    for n in range(3):
        try:
            rq = urllib.request.Request(url + "/rest/v1/rpc/sn_public", data=b"{}", method="POST", headers={"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"})
            with urllib.request.urlopen(rq, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:   # sql/207 was not run yet
                return none
            err = e
        except Exception as e:
            err = e
        time.sleep(2 * n)
    print("news from the portal: not reached, using the copy on the live site:", err)
    try:
        with urllib.request.urlopen("https://kegeyliqm.uz/" + COPY, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 404:   # there was never a post from the portal
            return none
        err = e
    except Exception as e:
        err = e
    if os.environ.get("GITHUB_ACTIONS"):
        raise SystemExit(f"news from the portal: neither the portal nor the copy could be read ({err}). The website online stays as it is; the next build tries again.")
    print("news from the portal: left out of this build:", err)
    return none


def safe(s):
    s = re.sub(r'(^|[\s(\[«„])"', r"\1“", str(s or "")).replace('"', "”")
    return s.replace("<", "‹").replace(">", "›").replace("&", "＆" if re.search(r"&#?\w+;", s) else "&")


def _t4(j, f=safe):
    """(kaa, en, uz, ru); an empty language shows the Karakalpak text."""
    j = j or {}
    return tuple(f(j.get(k) or j.get("kaa") or "") for k in LANGS)


def _paras(s):
    out = [re.sub(r"^[-*•]\s+", "• ", x.strip()) for x in safe(s).split("\n")]
    return "\n\n".join(x for x in out if x)


def entries():
    out = []
    for x in data().get("news", []):
        if not _SLUG.fullmatch(x.get("slug") or ""):
            continue
        n = dict(date=x["date"], tag=x["tag"], slug=x["slug"], title=_t4(x["title"]), text=_t4(x["text"], _paras), portal=True)
        ph = [p for p in x.get("photos") or [] if p["u"].startswith("https://") and p["t"].startswith("https://")]
        if ph:
            n.update(photo=ph[0]["u"], photo_t=ph[0]["t"], focus=f'50% {int(ph[0].get("y", 50))}%')
            if len(ph) > 1:
                n.update(gallery=[p["u"] for p in ph], gext="", gallery_t=[p["t"] for p in ph])
        if x.get("video"):
            n["video"] = x["video"]
        if x.get("link", "").startswith("https://"):
            n["url_more"] = x["link"]
        elif x.get("link"):
            n.update(link=x["link"], link_t=MORE)
        out.append(n)
    return out


def notices():
    return [dict(id=f'n{int(x["id"])}', kind=x["look"], start=x["starts"], end=x["ends"], bar=bool(x.get("bar")), link=x.get("link") or None,
                 title=_t4(x["title"], str), text=_t4(x["text"], str)) for x in data().get("notices", [])]   # ann.py escapes these itself


def save(root):
    p = os.path.join(root, *COPY.split("/")); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data(), f, ensure_ascii=False, separators=(",", ":"))
