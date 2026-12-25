# Site watchdog: looks at the LIVE website twice an hour (.github/workflows/site-watch.yml) and keeps ONE GitHub
# issue with the label "site-watch" listing what is broken. No AI here, only plain checks, so it costs nothing.
# The issue is the mailbox for the Claude "fixer" agent (_src/agents/site-fixer.md): the agent reads it and repairs.
#
# What a run checks:
#   1. key files and pages (home in 4 languages, portal, sitemap, robots, search lists, timetable)
#   2. a rotating slice of the sitemap (PAGES_PER_RUN pages; the whole site about every few hours)
#   3. links, scripts, styles and pictures found on those pages (same site only) that answer 404
#   4. the public database functions the website reads (Supabase)
#   5. the security certificate (days left) and the last "Build site" run on GitHub
# A problem counts only if it fails twice in a row inside one run (a slow network is not a broken page).
#
# Run by hand:  python3 _src/watch.py            (prints the report, changes nothing)
#               python3 _src/watch.py --issue    (also opens / updates / closes the issue; needs GITHUB_TOKEN)
# Settings through the environment: WATCH_SITE (address), WATCH_PAGES (pages per run), GITHUB_REPOSITORY.
import concurrent.futures as cf, datetime, hashlib, json, os, re, socket, ssl, sys, time, urllib.error, urllib.parse, urllib.request

SITE = os.environ.get("WATCH_SITE", "https://kegeyliqm.uz").rstrip("/")
HOST = urllib.parse.urlsplit(SITE).hostname
PAGES_PER_RUN = int(os.environ.get("WATCH_PAGES", "120"))
LINKS_PER_RUN = 250
SLOW_S = 8            # a page slower than this (twice) is reported
CERT_DAYS = 14
SB_URL = "https://giktgjvhfsijthmogjna.supabase.co"
SB_KEY = "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp"   # the public key every page already carries
REPO = os.environ.get("GITHUB_REPOSITORY", "Alimbek26/kegeyli-site")
LABEL = "site-watch"
UA = {"User-Agent": "KegeyliQM-site-watch/1 (+https://kegeyliqm.uz)"}

# (path, words that must be in the answer)
KEY = [("/", "</html>"), ("/en/", "</html>"), ("/uz/", "</html>"), ("/ru/", "</html>"),
       ("/portal/", "</html>"), ("/articles/", "</html>"), ("/news/", "</html>"),
       ("/sitemap.xml", "<urlset"), ("/robots.txt", "Sitemap:"),
       ("/search-kaa.json", None), ("/search-en.json", None), ("/timetable.json", None),
       ("/manifest.webmanifest", None), ("/sw.js", None), ("/favicon.ico", None)]
# public database functions the website reads live: (name, request body)
RPCS = [("art_public_list", {}), ("blog_public_list", {}), ("lib_public_list", {}), ("cert_matrix", {}), ("cert_public", {}), ("sem_public", {}),
        ("forum_public_home", {}), ("portfolio_verify", {"p_code": "x"}),
        ("abs_status", {"p_ref": "AB-0000-0000", "p_key": "x"})]   # parents' absence form (answers found: false)
SKIP_LINK = re.compile(r"^(mailto:|tel:|javascript:|data:|blob:|#|sms:|tg:|viber:|whatsapp:)", re.I)


def get(url, timeout=25, data=None, headers=None, head=False):
    """-> (status, body bytes, seconds, error text). Never raises."""
    t = time.time()
    req = urllib.request.Request(url, data=data, headers=dict(UA, **(headers or {})), method="HEAD" if head else None)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, (b"" if head else r.read()), time.time() - t, ""
    except urllib.error.HTTPError as e:
        return e.code, b"", time.time() - t, "HTTP %d" % e.code
    except Exception as e:
        return 0, b"", time.time() - t, type(e).__name__ + ": " + str(e)[:80]


def twice(fn):
    """Run a check; if it reports a problem, wait and run it once more. Report only what fails both times."""
    p = fn()
    if not p:
        return None
    time.sleep(float(os.environ.get("WATCH_RETRY_S", "15")))
    return fn()


def check_page(path, must=None):
    def one():
        st, body, sec, err = get(SITE + path)
        if st != 200:
            return "does not open (%s)" % (err or "HTTP %d" % st)
        if must and must.encode() not in body:
            return "opens, but is cut short or empty (no %s)" % must
        if path.endswith(".json"):
            try:
                json.loads(body.decode("utf-8"))
            except Exception:
                return "is not valid JSON"
        if must == "</html>":
            if len(body) < 800:
                return "is almost empty (%d bytes)" % len(body)
            m = re.search(rb"<title\b[^>]*>\s*([^<]*)</title>", body, re.I)
            if not m or not m.group(1).strip():
                return "has no title"
        if sec > SLOW_S:
            return "is very slow (%.0f s)" % sec
        return None
    return twice(one)


def page_links(path):
    """Same-site addresses a page points to (links, scripts, styles, pictures). -> set of paths"""
    st, body, _, _ = get(SITE + path)
    out = set()
    if st != 200:
        return out
    text = body.decode("utf-8", "replace")
    text = re.sub(r"<script\b[^>]*>.*?</script>", lambda m: m.group(0).split(">", 1)[0] + "></script>", text, flags=re.S | re.I)
    for u in re.findall(r"""(?:href|src)\s*=\s*["']([^"'<>\s]+)["']""", text):
        if SKIP_LINK.match(u) or "{" in u or "${" in u:
            continue
        full = urllib.parse.urljoin(SITE + path, u)
        sp = urllib.parse.urlsplit(full)
        if sp.hostname != HOST or sp.scheme not in ("http", "https"):
            continue
        out.add(sp.path or "/")
    return out


def check_link(path):
    def one():
        st, _, _, err = get(SITE + urllib.parse.quote(urllib.parse.unquote(path), safe="/%:@"), head=True, timeout=20)
        if st in (405, 501):
            st, _, _, err = get(SITE + path, timeout=20)
        return "HTTP 404" if st == 404 else ("HTTP %d" % st if st >= 500 else None)
    return twice(one)


def check_rpc(name, body):
    def one():
        st, raw, sec, err = get(SB_URL + "/rest/v1/rpc/" + name, data=json.dumps(body).encode(),
                                headers={"apikey": SB_KEY, "Authorization": "Bearer " + SB_KEY, "Content-Type": "application/json"})
        if st != 200:
            return "does not answer (%s)" % (err or "HTTP %d" % st)
        try:
            json.loads(raw.decode("utf-8"))
        except Exception:
            return "answer is not valid JSON"
        return "is very slow (%.0f s)" % sec if sec > 12 else None
    return twice(one)


def check_cert():
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((HOST, 443), timeout=15) as s, ctx.wrap_socket(s, server_hostname=HOST) as t:
            end = ssl.cert_time_to_seconds(t.getpeercert()["notAfter"])
        days = int((end - time.time()) / 86400)
        return "security certificate (https) ends in %d days" % days if days < CERT_DAYS else None
    except ssl.SSLError as e:
        return "security certificate (https) problem: " + str(e)[:80]
    except Exception:
        return None     # network trouble is caught by the page checks


def gh(method, path, body=None):
    tok = os.environ.get("GITHUB_TOKEN", "")
    req = urllib.request.Request("https://api.github.com" + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + tok, "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "kegeyli-site-watch"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
        return json.loads(raw) if raw else None


def check_build():
    if not os.environ.get("GITHUB_TOKEN"):
        return None
    try:
        runs = gh("GET", "/repos/%s/actions/workflows/build.yml/runs?branch=main&status=completed&per_page=1" % REPO)["workflow_runs"]
        if runs and runs[0]["conclusion"] == "failure":
            return "the last website build FAILED, so new changes are not online: " + runs[0]["html_url"]
    except Exception:
        pass
    return None


def sitemap_paths():
    st, body, _, _ = get(SITE + "/sitemap.xml")
    if st != 200:
        return []
    locs = re.findall(r"<loc>([^<]+)</loc>", body.decode("utf-8", "replace"))
    return sorted({urllib.parse.urlsplit(u.strip()).path or "/" for u in locs})


def run(now=None):
    """-> (problems, info). problems = sorted list of (kind, where, what)."""
    now = time.time() if now is None else now
    problems = []
    with cf.ThreadPoolExecutor(10) as ex:
        for (path, must), res in zip(KEY, ex.map(lambda k: check_page(*k), KEY)):
            if res:
                problems.append(("key", path, res))
        paths = sitemap_paths()
        n = len(paths)
        batch = []
        if n:
            slot = int(now // 600)                                  # one slot per 10 minutes
            start = (slot * PAGES_PER_RUN) % n
            batch = [paths[(start + k) % n] for k in range(min(PAGES_PER_RUN, n))]
            for path, res in zip(batch, ex.map(lambda p: check_page(p, "</html>"), batch)):
                if res:
                    problems.append(("page", path, res))
            # links found on this run's pages
            found = {}
            for path, links in zip(batch, ex.map(page_links, batch)):
                for l in links:
                    found.setdefault(l, path)
            known = set(paths)
            todo = sorted(l for l in found if l not in known and l.rstrip("/") + "/" not in known)
            # a different part of a long list each run
            if len(todo) > LINKS_PER_RUN:
                o = (slot * LINKS_PER_RUN) % len(todo)
                todo = (todo + todo)[o:o + LINKS_PER_RUN]
            for l, res in zip(todo, ex.map(check_link, todo)):
                if res:
                    problems.append(("link", l, "%s (linked from %s)" % (res, found[l])))
        for (name, _), res in zip(RPCS, ex.map(lambda r: check_rpc(*r), RPCS)):
            if res:
                problems.append(("data", name, res))
    for extra in (check_cert(), check_build()):
        if extra:
            problems.append(("site", "-", extra))
    info = {"pages_in_sitemap": n, "pages_checked": len(batch) + len(KEY)}
    return sorted(set(problems)), info


TITLES = {"key": "Main pages and files", "page": "Pages", "link": "Broken links, scripts or pictures",
          "data": "Live data (database functions the website reads)", "site": "Whole site"}


def report(problems):
    """Issue text. The first line holds a fingerprint so an unchanged list is not written again."""
    fp = hashlib.sha256(json.dumps(problems).encode()).hexdigest()[:16]
    out = ["<!-- watch:%s -->" % fp,
           "The site watchdog (`_src/watch.py`, twice an hour) found these problems on %s." % SITE,
           "This issue is kept up to date and closes by itself when everything works again.", ""]
    for kind in ("site", "key", "data", "page", "link"):
        rows = [p for p in problems if p[0] == kind]
        if not rows:
            continue
        out.append("### %s (%d)" % (TITLES[kind], len(rows)))
        for _, where, what in rows[:60]:
            out.append("- `%s` %s" % (where, what) if where != "-" else "- " + what)
        if len(rows) > 60:
            out.append("- … and %d more" % (len(rows) - 60))
        out.append("")
    return fp, "\n".join(out)


def sync_issue(problems):
    """One open issue with the label: open / update / close. Problems seen on pages outside this run's slice stay
    listed until a later run sees them working (the list is merged with what the issue already says)."""
    q = "/repos/%s/issues?state=open&labels=%s&per_page=5" % (REPO, LABEL)
    issues = [i for i in gh("GET", q) if "pull_request" not in i]
    cur = issues[0] if issues else None
    if cur:
        m = re.search(r"<!-- keep:(.*?) -->", cur["body"] or "", re.S)
        old = [tuple(x) for x in json.loads(m.group(1))] if m else []
        # an old problem stays unless this run looked at that place and found it fine
        looked = sync_issue.looked
        carry = [p for p in old if p not in problems and not looked(p)]
        problems = sorted(set(problems) | set(carry))
    if not problems:
        if cur:
            gh("POST", "/repos/%s/issues/%d/comments" % (REPO, cur["number"]), {"body": "Everything works again. Closing."})
            gh("PATCH", "/repos/%s/issues/%d" % (REPO, cur["number"]), {"state": "closed"})
            print("issue #%d closed" % cur["number"])
        return
    fp, text = report(problems)
    text += "\n<!-- keep:%s -->\n" % json.dumps(problems, ensure_ascii=False)
    title = "Site watch: %d problem%s" % (len(problems), "" if len(problems) == 1 else "s")
    if cur:
        if ("<!-- watch:%s -->" % fp) in (cur["body"] or ""):
            print("issue #%d unchanged" % cur["number"])
            return
        gh("PATCH", "/repos/%s/issues/%d" % (REPO, cur["number"]), {"title": title, "body": text})
        print("issue #%d updated" % cur["number"])
    else:
        try:
            gh("POST", "/repos/%s/labels" % REPO, {"name": LABEL, "color": "d93f0b", "description": "Found by the site watchdog"})
        except Exception:
            pass
        i = gh("POST", "/repos/%s/issues" % REPO, {"title": title, "body": text, "labels": [LABEL]})
        print("issue #%d opened" % i["number"])


def main():
    problems, info = run()
    print("checked %(pages_checked)d pages (sitemap has %(pages_in_sitemap)d)" % info)
    for p in problems:
        print("PROBLEM", *p)
    if not problems:
        print("all good")
    if "--issue" in sys.argv:
        # what this run really looked at, to decide which older problems may be dropped
        fine = {}

        def looked(p):
            kind, where, what = p
            key = (kind, where)
            if key not in fine:
                if kind in ("key", "page"):
                    fine[key] = check_page(where, "</html>" if kind == "page" else dict(KEY).get(where)) is None
                elif kind == "link":
                    # fine when the address works again, or when the page that had the link does not have it any more
                    src = re.search(r"\(linked from ([^)]+)\)", what)
                    now = page_links(src.group(1)) if src else None
                    fine[key] = check_link(where) is None or (bool(now) and where not in now)
                elif kind == "data":
                    fine[key] = check_rpc(where, dict(RPCS).get(where, {})) is None
                else:
                    fine[key] = True          # site-wide checks run every time
            return fine[key]
        sync_issue.looked = looked
        sync_issue(problems)


if __name__ == "__main__":
    main()
