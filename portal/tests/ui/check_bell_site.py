"""Lesson bar and bell timer on holidays (needs a build): python3 portal/tests/ui/check_bell_site.py
Opens the built pages with the clock set to different days and prints/checks what they say. CHROME=/path if needed."""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f"http://127.0.0.1:{srv.server_port}/"
bad = 0
# (time in UTC = Tashkent - 5 h, language folder, bar must contain | None = hidden, timer must contain)
CASES = [
    ("2026-12-22T03:40:00Z", "", ["Qısqı kanikul", "18-yanvardan"], ["Qısqı kanikul", "18-yanvardan"]),
    ("2026-12-22T03:40:00Z", "en/", ["Winter holiday", "18 January"], ["Winter holiday", "18 January"]),
    ("2026-12-22T03:40:00Z", "uz/", ["Qishki ta’til", "18-yanvardan"], ["Qishki ta’til"]),
    ("2026-12-22T03:40:00Z", "ru/", ["Зимние каникулы", "18 января"], ["Зимние каникулы"]),
    ("2027-01-17T18:59:00Z", "en/", ["Winter holiday"], ["Winter holiday"]),      # last minute, Sunday 23:59
    ("2027-01-18T03:40:00Z", "en/", ["Lessons start in"], ["Until lessons start"]),  # first morning back
    ("2027-01-18T04:10:00Z", "en/", ["Lesson 1"], ["Lesson 1"]),
    ("2026-12-18T14:00:00Z", "en/", None, ["School day is over", "Winter holiday", "18 January"]),   # Friday before
    ("2027-01-22T14:00:00Z", "en/", None, ["School day is over", "Monday"]),       # an ordinary Friday
    ("2027-01-20T14:00:00Z", "en/", None, ["School day is over", "tomorrow"]),
    ("2027-01-23T05:00:00Z", "en/", None, ["Weekend", "Monday"]),
    ("2027-03-05T14:00:00Z", "en/", None, ["School day is over", "9 March"]),       # Friday before Monday 8 March
    ("2027-03-08T05:00:00Z", "en/", ["Women", "9 March"], ["Women", "9 March"]),
    ("2027-03-22T05:00:00Z", "en/", ["Spring holiday", "29 March"], ["Spring holiday", "29 March"]),
    ("2027-07-01T05:00:00Z", "en/", ["Summer holiday"], ["Summer holiday"]),
]
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"])
    for t, lang, bar, timer in CASES:
        c = br.new_context(viewport={"width": 360, "height": 800}); c.route("**/*", lambda r: r.continue_() if r.request.url.startswith(B) else r.abort())
        pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.clock.install(time=t)
        pg.goto(B + lang + "timetable/")
        got = pg.evaluate("""()=>{const a=document.getElementById('lsn'),b=i=>document.getElementById(i);return{bar:a.hidden?null:a.innerText.replace(/\\s+/g,' '),href:a.getAttribute('href'),
            cut:!a.hidden&&[...a.querySelectorAll('b,span')].some(x=>x.scrollWidth>x.clientWidth+1&&getComputedStyle(x).overflow==='hidden'),
            timer:['bstate','bcount','buntil','bnext'].map(i=>b(i).textContent).join(' | ')}}""")
        ok = (got["bar"] is None if bar is None else got["bar"] is not None and all(x in got["bar"] for x in bar)) and all(x in got["timer"] for x in timer) and "NaN" not in str(got) and not errs
        bad += not ok
        print("ok  " if ok else "FAIL", t, lang or "kaa", got, errs or "")
        c.close()
    br.close()
sys.exit(1 if bad else 0)
