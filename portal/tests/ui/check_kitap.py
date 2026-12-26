# Kitap page (kitap/): reads an invented double page in a real browser, corrects, reloads, saves, sends lines to a pretend database.
# Needs a build (python3 _src/build.py), playwright, pillow. Run from the repo root: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_kitap.py
# No internet needed (pictures only, so pdf.js is not used). Never put a scan of a real book here: the repository is public.
import functools, http.server, json, os, sys, tempfile, threading
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
L = ["Мектеп бағында үлкен ағашлар өседи.", "Балалар ҳәр күни китап оқыйды.", "Қысқы кеште жулдызлар жақты көринеди."]
R = ["Таңда қуслар сайрайды.", "Оқыўшылар жаңа сабақты түсинди.", "Көл бойында самал еседи."]
f = ImageFont.truetype(ROOT + "/files/fonts/liberation-serif/LiberationSerif-Regular.ttf", 58)
im = Image.new("L", (3200, 2200), 235); d = ImageDraw.Draw(im); d.rectangle((1560, 0, 1640, 2200), fill=120)
for x, ls in ((200, L), (1760, R)):
    for k, t in enumerate(ls): d.text((x, 300 + k * 110), t, font=f, fill=20)
tmp = tempfile.mkdtemp(); pic = tmp + "/Example.jpg"; im.save(pic, quality=88); open(tmp + "/bad.pdf", "w").write("no")


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f"http://127.0.0.1:{srv.server_port}"; sent, bad = [], []


def ok(c, t):
    print(("PASS  " if c else "FAIL  ") + t)
    if not c: bad.append(t)


def net(r):
    u = r.request.url; cors = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
    if u.endswith("/rpc/kt_send"):
        if r.request.method == "OPTIONS": return r.fulfill(status=204, headers=cors)
        j = json.loads(r.request.post_data); sent.append(j); return r.fulfill(json={"ok": True, "added": len(j["p_lines"])}, headers=cors)
    r.continue_() if u.startswith(U) else r.abort()


READ = "KTX.state().B && KTX.state().B.ready && KTX.state().B.state.every(Boolean)"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"])
    c = b.new_context(viewport={"width": 1300, "height": 850}, accept_downloads=True, service_workers="block"); c.route("**/*", net); g = c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)))
    g.goto(U + "/en/kitap/"); g.set_input_files("#ktFile", pic); g.wait_for_function(READ, timeout=120000); g.wait_for_timeout(400)
    ok(g.locator("#ktStrip button").count() == 2, "a double page becomes two pages")
    for n, ls in ((1, L), (2, R)):
        g.click(f"#ktStrip button:nth-child({n})"); g.wait_for_timeout(400); got = g.locator(".kt-t").all_inner_texts(); ok(got == ls, f"page {n} is read exactly: {got}")
    t = g.locator(".kt-t").first; t.click(); g.wait_for_timeout(400); ok(g.locator(".kt-ln.cur .kt-crop").bounding_box()["height"] > 15, "the strip of the scan appears above the line")
    g.keyboard.press("End"); g.keyboard.type(" Сынақ"); g.wait_for_timeout(1000); g.click("#ktCheck"); g.wait_for_timeout(500)
    g.reload(); g.wait_for_timeout(900); ok("1 of 2 pages checked" in g.inner_text("#ktBooks"), "the book is kept after a reload"); g.click(".kt-go"); g.wait_for_timeout(700)
    ok(g.locator(".kt-t").first.inner_text().endswith("Сынақ"), "the correction is kept")
    for k in ("txt", "docx"):
        g.click("#ktSave")
        with g.expect_download() as dl: g.click(f"#ktKinds [data-k={k}]")
        q = tmp + "/o." + k; dl.value.save_as(q); ok(os.path.getsize(q) > 100 and (k != "txt" or "Сынақ" in open(q, encoding="utf-8").read()), "saves " + k)
    g.click("#ktSave"); g.click("#ktKinds [data-k=share]"); g.wait_for_timeout(400); ok("Sign in" in g.inner_text("#ktToast") and not sent, "a visitor cannot send lines")
    g.evaluate("localStorage.setItem('sb-' + JSON.parse(document.getElementById('kt-data').textContent).sb[0].split('//')[1].split('.')[0] + '-auth-token', JSON.stringify({access_token:'x',refresh_token:'y',expires_at:9999999999}))")
    g.click("#ktSave"); g.click("#ktKinds [data-k=share]"); g.wait_for_timeout(400); ok(g.is_disabled("#ktYes"), "nothing is sent before the promise is ticked"); g.check("#ktTick"); g.click("#ktYes"); g.wait_for_timeout(1000)
    ok(len(sent) == 1 and sent[0]["p_lang"] == "kaa_cyrl" and sent[0]["p_lines"][0]["t"].endswith("Сынақ") and len(sent[0]["p_lines"]) == 3, "only the lines of the checked page are sent, the corrected one first")
    g.go_back(); g.wait_for_timeout(500); ok(g.is_hidden("#ktRead"), "the Back button closes the book")
    g.click(".kt-link"); g.click("#ktYes"); g.wait_for_timeout(500); ok(g.is_hidden("#ktShelf"), "a book can be removed")
    ok(not err, f"no script errors {err}"); b.close()
    b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"])
    for lang in ("", "en/", "uz/", "ru/"):
        c = b.new_context(viewport={"width": 360, "height": 740}, is_mobile=True, has_touch=True, service_workers="block"); c.route("**/*", net); g = c.new_page(); g.goto(U + f"/{lang}kitap/"); g.set_input_files("#ktFile", pic); g.wait_for_function(READ, timeout=120000); g.wait_for_timeout(300)
        w = g.evaluate("[...document.querySelectorAll('#ktRead .kt-btn,#ktRead select,#ktTitle,#ktProg')].filter(e=>e.offsetParent!==null||e.getClientRects().length).every(e=>{const r=e.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1&&e.scrollWidth<=e.clientWidth+2||e.id=='ktTitle'})")
        ok(w and g.evaluate("document.documentElement.scrollWidth") <= 361, f"phone, {lang or 'kaa'}: everything fits"); c.close()
    b.close()
print("\n" + (f"{len(bad)} FAILED" if bad else "All fine")); sys.exit(bool(bad))
