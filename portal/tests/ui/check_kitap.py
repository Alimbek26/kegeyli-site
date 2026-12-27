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


shot = os.environ.get("SHOTS")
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
    c.grant_permissions(["clipboard-read", "clipboard-write"]); clip = lambda: g.evaluate("navigator.clipboard.readText()"); g.click("#ktStrip button:nth-child(2)"); g.wait_for_timeout(400)
    g.click("#ktCopy"); g.wait_for_timeout(400); ok("Сынақ" in clip() and L[0] not in clip() and "copied" in g.inner_text("#ktToast"), "Copy page puts this page on the clipboard, with the correction")
    g.click("#ktSave"); g.click("#ktKinds [data-k=copy]"); g.wait_for_timeout(600); ok("Сынақ" in clip() and L[2] in clip() and R[2] in clip(), "Copy all the text takes every page")
    F = [["Бул узын қатар бет жийегине шекем бара-", 100, 900], ["ды ҳәм келеси қатарда даўам етеди екен", 100, 900], ["усылай тамам.", 100, 300], ["Жаңа абзац усы жерден басланады да", 160, 840], ["даўам етеди.", 100, 300]]
    ok(g.evaluate("F => KTX.flow(F.map(([t, x, w], i) => ({ t, box: [x, i * 60, w, 40] })))", F) == "Бул узын қатар бет жийегине шекем барады ҳәм келеси қатарда даўам етеди екен усылай тамам.\nЖаңа абзац усы жерден басланады да даўам етеди.", "lines become paragraphs, cut words become whole")
    for k in ("txt", "docx"):
        g.click("#ktSave")
        with g.expect_download() as dl: g.click(f"#ktKinds [data-k={k}]")
        q = tmp + "/o." + k; dl.value.save_as(q); ok(os.path.getsize(q) > 100 and (k != "txt" or "Сынақ" in open(q, encoding="utf-8").read()), "saves " + k)
    # the same book in Latin letters
    LA = ["Tańda quslar sayraydı. Sınaq", "Oqıwshılar jańa sabaqtı túsindi.", "Kól boyında samal esedi."]; g.click("#ktStrip button:nth-child(2)"); g.wait_for_timeout(300); cy = g.locator(".kt-t").all_inner_texts(); shot and g.screenshot(path=shot + "/cyr.png")
    g.click("#ktLa"); g.wait_for_timeout(500); la = g.locator(".kt-t").all_inner_texts(); ok([x.replace(" Sınaq", "") for x in la] == [x.replace(" Sınaq", "") for x in LA], f"Latin shows the page in Latin letters {la}"); shot and g.screenshot(path=shot + "/lat.png")
    g.locator(".kt-t").first.click(); g.keyboard.type("zz"); g.wait_for_timeout(900); ok(g.locator(".kt-t").all_inner_texts() == la and g.locator(".kt-ln.cur .kt-crop").bounding_box()["height"] > 15 and g.is_hidden("#ktNext"), "Latin text is not typed into, the strip of the scan still opens")
    g.click("#ktCopy"); g.wait_for_timeout(400); ok("sayraydı" in clip() and "сайрайды" not in clip(), "Copy page gives Latin")
    g.click("#ktSave"); g.click("#ktKinds [data-k=copy]"); g.wait_for_timeout(600); ok("Mektep baǵında" in clip() and not any("а" <= x <= "я" for x in clip().lower()), "Copy all the text gives Latin")
    for k in ("txt", "docx"):
        g.click("#ktSave")
        with g.expect_download() as dl: g.click(f"#ktKinds [data-k={k}]")
        q = tmp + "/l." + k; dl.value.save_as(q); x = open(q, encoding="utf-8").read() if k == "txt" else __import__("zipfile").ZipFile(q).read("word/document.xml").decode(); ok("latin" in dl.value.suggested_filename and "sayraydı" in x and "сайрайды" not in x, "saves Latin " + k)
    g.reload(); g.wait_for_timeout(900); g.click(".kt-go"); g.wait_for_timeout(700); ok(g.locator(".kt-t").first.inner_text() == la[0], "the choice is kept after a reload")
    g.click("#ktCy"); g.wait_for_timeout(500); ok(g.locator(".kt-t").all_inner_texts() == cy and g.is_visible("#ktNext"), "Cyrillic comes back unchanged"); g.click("#ktLa"); g.wait_for_timeout(400)
    g.click("#ktSave"); g.click("#ktKinds [data-k=share]"); g.wait_for_timeout(400); ok("Sign in" in g.inner_text("#ktToast") and not sent, "a visitor cannot send lines")
    g.evaluate("localStorage.setItem('sb-' + JSON.parse(document.getElementById('kt-data').textContent).sb[0].split('//')[1].split('.')[0] + '-auth-token', JSON.stringify({access_token:'x',refresh_token:'y',expires_at:9999999999}))")
    g.click("#ktSave"); g.click("#ktKinds [data-k=share]"); g.wait_for_timeout(400); ok(g.is_disabled("#ktYes"), "nothing is sent before the promise is ticked"); g.check("#ktTick"); g.click("#ktYes"); g.wait_for_timeout(1000)
    ok(len(sent) == 1 and sent[0]["p_lang"] == "kaa_cyrl" and sent[0]["p_lines"][0]["t"].endswith("Сынақ") and len(sent[0]["p_lines"]) == 3, "only the lines of the checked page are sent, the corrected one first")
    g.go_back(); g.wait_for_timeout(500); ok(g.is_hidden("#ktRead"), "the Back button closes the book")
    g.click(".kt-link"); g.click("#ktYes"); g.wait_for_timeout(500); ok(g.is_hidden("#ktShelf"), "a book can be removed")
    # a page with two columns, in Latin letters: the left column first, then the right one
    CL = ["ash", "ashıq", "bárhama", "báhár", "gúl", "ǵaz", "ǵárezsiz", "kitap", "kóshe"]; CR = ["mektep", "nárse", "óner", "oqıwshı", "qáde", "shıraq", "sıǵım", "úlken", "ıqlas"]
    two = Image.new("L", (1700, 2300), 238); q = ImageDraw.Draw(two)
    for x, ls in ((200, CL), (1000, CR)):
        for k, t in enumerate(ls): q.text((x, 300 + k * 95), t, font=f, fill=20)
    two.save(tmp + "/cols.jpg", quality=90); g.check("#ktLangs input[value=kaa]"); g.set_input_files("#ktFile", tmp + "/cols.jpg"); g.wait_for_function(READ, timeout=120000); g.wait_for_timeout(500)
    got = g.locator(".kt-t").all_inner_texts(); ok(got == CL + CR, f"two columns are read one after the other {got}"); shot and g.screenshot(path=shot + "/cols.png")
    F2 = [["Birinshi baǵana usı jerden baslanadı da", 100, 100], ["tómende dawam etedi hám ekinshi baǵa-", 100, 160], ["naǵa ótip ketedi. Ol da tap usınday bo-", 1000, 100], ["lıp dawam etedi.", 1000, 160]]
    ok(g.is_hidden("#ktAbc"), "a Latin book has no letter switch"); ok(g.evaluate("F => KTX.flow(F.map(([t, x, y], i) => ({ t, box: [x, y, i === 3 ? 300 : 800, 40] })))", F2) == "Birinshi baǵana usı jerden baslanadı da tómende dawam etedi hám ekinshi baǵanaǵa ótip ketedi. Ol da tap usınday bolıp dawam etedi.", "copied text runs on from one column to the next")
    g.go_back(); g.wait_for_timeout(500); g.click(".kt-link"); g.click("#ktYes"); g.wait_for_timeout(600); g.check("#ktLangs input[value=kaa_cyrl]")
    # a phone photo with a dark side: every line is read
    sh = Image.new("L", (1500, 2100), 238); q = ImageDraw.Draw(sh); TX = (L + R) * 3
    for k, t in enumerate(TX): q.text((130, 160 + k * 105), t, font=f, fill=60)
    sh = Image.composite(sh, Image.new("L", sh.size, 0), Image.linear_gradient("L").rotate(90).resize(sh.size).point(lambda v: 95 + v * 160 // 255)); sh.save(tmp + "/dark.jpg", quality=80)
    g.set_input_files("#ktFile", tmp + "/dark.jpg"); g.wait_for_function(READ, timeout=120000); g.wait_for_timeout(500); got = g.locator(".kt-t").all_inner_texts(); ok(got == TX, f"a page with a dark side is read whole ({len(got)} of {len(TX)} lines)"); shot and g.screenshot(path=shot + "/dark.png")
    g.go_back(); g.wait_for_timeout(500); g.click(".kt-link"); g.click("#ktYes"); g.wait_for_timeout(700)
    # a wide photo of ONE page is cut in two by mistake; the page after it holds a correction that must survive
    W = ["Мектеп бағында үлкен ағашлар өседи ҳәм балалар ойнайды.", "Оқыўшылар жаңа сабақты түсинди ҳәм үйге қайтты."]
    wide = Image.new("L", (2100, 1300), 238); q = ImageDraw.Draw(wide)
    for k, t in enumerate(W): q.text((160, 260 + k * 110), t, font=f, fill=20)
    tall = Image.new("L", (1500, 2100), 238); q = ImageDraw.Draw(tall)
    for k, t in enumerate(R): q.text((160, 260 + k * 110), t, font=f, fill=20)
    wide.save(tmp + "/a1.jpg", quality=90); tall.save(tmp + "/a2.jpg", quality=90)
    # Pause in the middle, close, come back, resume: nothing twice, nothing missing
    many = []
    for k in range(8): m = tall.copy(); ImageDraw.Draw(m).text((160, 1500), f"Бет саны {k + 1}", font=f, fill=20); many.append(tmp + f"/m{k}.jpg"); m.save(many[-1], quality=90)
    g.set_input_files("#ktFile", many); g.wait_for_function("KTX.state().B && KTX.state().B.state.length >= 2", timeout=120000); g.click("#ktPause"); g.wait_for_timeout(2500)
    st = lambda: g.evaluate("(b => [b.state.length, b.state.filter(Boolean).length, b.cut])(KTX.state().B)"); a1 = st(); g.wait_for_timeout(5000); a2 = st()
    ok(a1 == a2 and a1[1] < 8 and g.evaluate("KTX.state().job === null") and "Paused" in g.inner_text("#ktProg") and g.inner_text("#ktPause") == "Resume", f"Pause stops the reading {a1} {a2}"); shot and g.screenshot(path=shot + "/pause.png")
    g.reload(); g.wait_for_timeout(900); g.click(".kt-go"); g.wait_for_timeout(2500); ok(st() == a2 and g.is_visible("#ktPause"), "it stays paused after closing the page")
    for _ in range(5): g.click("#ktPause"); g.wait_for_timeout(180)   # ends running
    g.wait_for_function(READ, timeout=120000); g.wait_for_timeout(500); tx = [g.evaluate(f"new Promise(r=>{{const q=indexedDB.open('kitap');q.onsuccess=()=>{{q.result.transaction('pages').objectStore('pages').getAll().onsuccess=e=>r(e.target.result.map(p=>(p.lines||[]).map(l=>l.t).join(' ')))}}}})")][0]
    ok(st() == [8, 8, 8] and len(tx) == 8 and all(f"саны {k + 1}" in t for k, t in enumerate(tx)) and g.is_hidden("#ktPause"), f"Resume finishes the book, every page once {st()} {len(tx)}")
    g.go_back(); g.wait_for_timeout(500); g.click(".kt-link"); g.click("#ktYes"); g.wait_for_timeout(700)
    g.set_input_files("#ktFile", [tmp + "/a1.jpg", tmp + "/a2.jpg"]); g.wait_for_function(READ + " && KTX.state().B.state.length === 3", timeout=120000); g.wait_for_timeout(500)
    n = lambda: g.locator("#ktStrip button").count(); lines = lambda: g.locator(".kt-t").all_inner_texts()
    g.click("#ktStrip button:nth-child(3)"); g.wait_for_timeout(500); ok(g.input_value("#ktTwo") == "1", "a tall photo counts as one page")
    g.locator(".kt-t").first.click(); g.keyboard.press("End"); g.keyboard.type(" Сынақ"); g.wait_for_timeout(900); g.click("#ktCheck"); g.wait_for_timeout(400)
    g.click("#ktStrip button:nth-child(2)"); g.wait_for_timeout(400); ok(g.input_value("#ktTwo") == "2", "the wide photo was cut in two"); shot and g.screenshot(path=shot + "/two.png")
    g.select_option("#ktTwo", "1"); g.wait_for_function(READ + " && KTX.state().B.state.length === 2", timeout=60000); g.wait_for_timeout(500)
    ok(n() == 2 and lines() == W, f"one page: whole lines {lines()}"); shot and g.screenshot(path=shot + "/one.png")
    g.click("#ktStrip button:nth-child(2)"); g.wait_for_timeout(500); ok(lines()[0].endswith("Сынақ") and lines()[1:] == R[1:] and g.locator("#ktStrip button:nth-child(2).ok").count() == 1, "the page after it keeps its correction and its tick")
    g.select_option("#ktTwo", "2"); g.wait_for_timeout(400); ok(g.is_visible("#ktAsk"), "a corrected page is asked about first"); g.click("#ktNo"); g.wait_for_timeout(300); ok(g.input_value("#ktTwo") == "1" and n() == 2, "Cancel changes nothing")
    g.click("#ktStrip button:nth-child(1)"); g.wait_for_timeout(400); g.select_option("#ktTwo", "2"); g.wait_for_function(READ + " && KTX.state().B.state.length === 3", timeout=60000); g.wait_for_timeout(400); ok(n() == 3, "back to two pages")
    g.select_option("#ktTwo", "1"); g.wait_for_function("KTX.state().B.state.length === 2", timeout=60000); g.reload(); g.wait_for_timeout(900); g.click(".kt-go"); g.wait_for_function(READ, timeout=60000); g.wait_for_timeout(600)
    g.click("#ktStrip button:nth-child(1)"); g.wait_for_timeout(500); first = lines(); g.click("#ktStrip button:nth-child(2)"); g.wait_for_timeout(500); ok(first == W and lines()[0].endswith("Сынақ"), "the choice is kept after a reload in the middle of reading")
    g.go_back(); g.wait_for_timeout(500); g.click(".kt-link"); g.click("#ktYes"); g.wait_for_timeout(700)
    ok(g.evaluate("new Promise(r=>{const q=indexedDB.open('kitap');q.onsuccess=()=>{const t=q.result.transaction(['pages','src','books']);let k=0;for(const s of ['pages','src','books'])t.objectStore(s).count().onsuccess=e=>k+=e.target.result;t.oncomplete=()=>r(k)}})") == 0, "removing a book leaves nothing behind on the device")
    ok(not err, f"no script errors {err}"); b.close()
    b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"])
    for lang in ("", "en/", "uz/", "ru/"):
        c = b.new_context(viewport={"width": 360, "height": 740}, is_mobile=True, has_touch=True, service_workers="block"); c.route("**/*", net); g = c.new_page(); g.goto(U + f"/{lang}kitap/"); g.set_input_files("#ktFile", pic); g.wait_for_function(READ, timeout=120000); g.wait_for_timeout(300)
        g.click("#ktLa"); g.wait_for_timeout(300); shot and g.screenshot(path=shot + f"/ph{lang[:2]}.png")
        w = g.evaluate("[...document.querySelectorAll('#ktRead .kt-btn,#ktAbc button,#ktRead select,#ktTitle,#ktProg')].filter(e=>e.offsetParent!==null||e.getClientRects().length).every(e=>{const r=e.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1&&e.scrollWidth<=e.clientWidth+2||e.id=='ktTitle'})")
        ok(w and g.evaluate("document.documentElement.scrollWidth") <= 361, f"phone, {lang or 'kaa'}: everything fits"); c.close()
    b.close()
print("\n" + (f"{len(bad)} FAILED" if bad else "All fine")); sys.exit(bool(bad))
