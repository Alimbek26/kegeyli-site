# Karakalpak literature (adebiyat/): list, book page, chapters, Latin/Cyrillic switch. Needs a build and playwright. Run: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_adebiyat.py
import functools, http.server, os, re, sys, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")); sys.path.insert(0, ROOT + "/_src")
import adebiyat as A


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f"http://127.0.0.1:{srv.server_port}/"; bad = []; shot = os.environ.get("SHOTS")


def ok(c, t):
    print(("PASS  " if c else "FAIL  ") + t)
    if not c: bad.append(t)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"]); err = []
    def new(w, h):
        c = b.new_context(viewport={"width": w, "height": h}, service_workers="block", color_scheme="light"); c.route("**/*", lambda r: r.continue_() if r.request.url.startswith(U) else r.abort()); c.add_init_script("try{localStorage.setItem('kq-ny-snow','0')}catch(e){}"); g = c.new_page(); g.on("pageerror", lambda e: err.append(str(e))); return g
    g = new(1200, 900); g.goto(U + A.SUB); B = A.BOOKS[0]; first, sec = B["ch"][0], B["ch"][1]
    if shot: g.screenshot(path=shot + "/lit_hub.png")
    g.click(".lt2-books a"); g.wait_for_timeout(500); ok(g.locator(".lt2-toc li").count() == len(B["ch"]), "the book lists every chapter"); shot and g.screenshot(path=shot + "/lit_book.png", full_page=True)
    g.click(".lt2-go"); g.wait_for_timeout(500); ok(g.inner_text("h1") == A.latin(first["t"]), "Start opens the first chapter"); g.click(".lt2-nav .next"); g.wait_for_timeout(500)
    t = g.inner_text(".lt2-text"); ok(g.inner_text("h1") == A.latin(sec["t"]) and not re.search("[а-яәғқңөүўҳ]", t), "the chapter is in Latin letters"); shot and g.screenshot(path=shot + "/lit_ch.png")
    g.click("[data-abc=cy]"); c = g.inner_text(".lt2-text"); ok(g.inner_text("h1") == sec["t"] and A.latin(c) == t, "Cyrillic shows the same text"); shot and g.screenshot(path=shot + "/lit_cy.png")
    g.reload(); g.wait_for_timeout(400); ok(g.inner_text("h1") == sec["t"], "the choice of letters is kept"); g.click(".lt2-nav .all"); g.wait_for_timeout(500)
    ok(g.get_attribute(".lt2-go", "href").rstrip("/").endswith(sec["id"]) and g.locator(".lt2-toc [aria-current]").count() == 1, "Continue opens the chapter read last")
    F = A.BOOKS[1]; g.goto(U + F["sub"]); g.wait_for_timeout(300); ok(g.locator(".lt2-toc img").count() == len(F["ch"]) == 32 and not g.locator("[data-abc]").count(), "the folk tales: 32 pictures, no Cyrillic switch"); shot and g.screenshot(path=shot + "/lit_tales.png")
    for c in F["ch"]:
        g.goto(U + F["sub"] + c["id"] + "/"); w = g.evaluate("(async()=>{const i=document.querySelector('.lt2-fig img');await i.decode();return i.naturalWidth})()")
        if w != 1280 or g.inner_text("h1") != c["t"] or not g.is_visible(".lt2-text"): ok(False, c["id"])
    for lg, i in (("en", 1), ("uz", 2), ("ru", 3)):   # translated tales: a page of its own in each language, known to search engines
        for X, c in [(x, c) for x in A.BOOKS for c in x["ch"] if c["tr"]]:
            s = X["sub"] + c["id"] + "/"; g.goto(U + lg + "/" + s); y = c["tr"][i]; tx = g.inner_text(".lt2-text")
            last = [x for x in y["b"] if not isinstance(x, dict)][-1]; last = last if isinstance(last, str) else last[-1]
            good = g.inner_text("h1") == y["t"] and last in tx and g.locator("link[hreflang]").count() >= 5 and g.get_attribute(".lt2-text", "lang") == lg and g.get_attribute("link[rel=canonical]", "href").endswith(f"/{lg}/{s}") and y["t"] in g.title()
            g.click(".lt2-bar a"); g.wait_for_timeout(200); ok(good and g.url == U + s and g.inner_text("h1") in (c["t"], A.latin(c["t"])), f"{lg}: {y['t']}, and the way to the original")
        g.goto(U + lg + "/" + A.SUB); ti = g.locator(".lt2-books b").all_inner_texts(); un = g.locator(".lt2-books i").all_inner_texts()
        ok(ti == [x["tt"][i] for x in A.BOOKS] and un == [A.latin(x["t"]) for x in A.BOOKS], f"{lg}: book titles in the language of the page, the Karakalpak ones under them")
        if shot: g.screenshot(path=shot + f"/lit_hub_{lg}.png", full_page=True)
        for x in A.BOOKS: g.goto(U + lg + "/" + x["sub"]); ok(g.inner_text("h1") == x["tt"][i] and A.latin(x["t"]) in g.inner_text(".lt2-by").replace("\n", " ") or "cy" == g.evaluate("localStorage.getItem('kq-lit-abc')") and g.inner_text("h1") == x["tt"][i], f"{lg}: heading of {x['slug']}")
    J = A.BOOKS[2]; bad2 = []
    for c in J["ch"]:
        g.goto(U + J["sub"] + c["id"] + "/")
        h = g.text_content("h1"); n = g.evaluate("[...document.querySelectorAll('.lt2-text')].map(x=>x.querySelectorAll('p').length)")
        if A.latin(c["t"]) not in h and c["t"] not in h or set(n) != {len(c["b"])}: bad2.append((c["id"], n))   # the letters chosen above are still on
    ok(len(J["ch"]) == 16 and not bad2, "Berdaq's Shejire: 16 chapters are whole " + str(bad2))
    for lg in ("", "en/", "uz/", "ru/"):
        g = new(360, 740)
        for s in A.SUBS:
            g.goto(U + lg + s); g.wait_for_timeout(60); w = g.evaluate("document.documentElement.scrollWidth"); noi = "noindex" in g.get_attribute("meta[name=robots]", "content")
            if w > 361 or noi != (bool(lg) and s in A.SAME): ok(False, f"{lg}{s}: width {w}, noindex {noi}")
        if shot and lg in ("", "ru/"): g.goto(U + lg + B["sub"] + "megzer/"); g.wait_for_timeout(300); g.screenshot(path=shot + f"/lit_ph{lg[:2]}.png")
        ok(True, f"phone, {lg or 'kaa'}: every page fits")
    for lg in ("", "en/", "uz/", "ru/"):   # the block on the home page
        for w in (360, 1200):
            g = new(w, 800); g.goto(U + lg); z = g.locator("#" + A.HOME_ID); z.scroll_into_view_if_needed(); g.wait_for_timeout(700)
            r = g.evaluate("""async id => { const s = document.getElementById(id), i = s.querySelector('img'); await i.decode(); const l = [...s.querySelectorAll('a')].map(a => a.href);
              return [i.naturalWidth, (await Promise.all(l.map(u => fetch(u).then(x => x.status)))).join(), l.length, document.documentElement.scrollWidth, s.previousElementSibling.previousElementSibling.id + '|' + s.nextElementSibling.id, s.querySelectorAll('li').length] }""", A.HOME_ID)
            n = min(A.HOME_MAX, len(A.BOOKS)); ok(r[0] == 880 and set(r[1].split(",")) == {"200"} and r[2] == n + 2 and r[3] <= w + 1 and r[4] == "life|faq" and r[5] == n, f"home page block, {lg or 'kaa'} at {w}: {r}")
            if shot: z.screenshot(path=shot + f"/lit_home_{lg[:2] or 'ka'}_{w}.png")
    ok(not err, f"no script errors {err}"); b.close()
print("\n" + (f"{len(bad)} FAILED" if bad else "All fine")); sys.exit(bool(bad))
