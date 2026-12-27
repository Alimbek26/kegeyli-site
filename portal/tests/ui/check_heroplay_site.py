"""Promo video button on the home, about and admission pages, and the videos of space/aral/, school-profile/ and the Berdaq story in adebiyat/. Needs a build (python3 _src/build.py). CHROME=<path> if Playwright's browser is missing. SHOTS=<folder> saves pictures."""
import functools, http.server, os, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}/"
shots = os.environ.get("SHOTS")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
    for lang, page, box in [(l, g, x) for l in ("", "en/", "uz/", "ru/") for g, x in (("", ".hpic"), ("about/", ".ahero"), ("admission/", ".hpv-v"), ("graduates/", ".hpv-v"), ("history/", ".hpv-v"), ("teachers/", ".hpv-v"), ("space/aral/", ".ar-vid"), ("projects/", ".hpv-v"), ("news/2026-12-26-cern-beamline-for-schools-2027/", ".hpv-v"), ("adebiyat/berdaq-apsanalar/", ".lt2-vid>div"), ("adebiyat/berdaq-apsanalar/qulen/", ".lt2-vid>div"))] + [("", "school-profile/", ".hpv-w")]:
        for w, h in ((1280, 800), (375, 740)):
            for theme in ("light", "dark"):
                vid = "Gl32LUSmCdA" if page == "teachers/" else "TqjjBBQKgg4" if page == "history/" else "V3qntfO1pfc" if page == "graduates/" else "AMzZXp0iX5M" if page == "admission/" else "jCwPYkC1dMk" if page == "projects/" else "8faGj5TthWs" if "cern" in page else "pGk78RL5Ea0" if "adebiyat" in page else "wXw-b7ghkUk" if "aral" in page else "PLDJfs2VA3A" if "profile" in page else "kq9yR38Ij9s"
                pg = b.new_page(viewport={"width": w, "height": h})
                pg.add_init_script(f"document.documentElement&&document.documentElement.setAttribute('data-theme','{theme}');try{{localStorage.setItem('theme','{theme}')}}catch(e){{}}")
                yt = []
                pg.route(lambda u: not u.startswith(base), lambda r: (yt.append(r.request.url) if vid in r.request.url else None, r.fulfill(body="", content_type="text/html")))
                pg.goto(base + lang + page, wait_until="load")
                pg.evaluate(f"document.documentElement.setAttribute('data-theme','{theme}')")
                img, btn = pg.locator(box + ("" if "aral" in page else " img")).bounding_box(), pg.locator("#hpv").bounding_box()
                assert btn["x"] >= img["x"] and btn["x"] + btn["width"] <= img["x"] + img["width"] and btn["y"] + btn["height"] <= img["y"] + img["height"], (lang, w, theme, img, btn)
                assert "aral" in page or "adebiyat" in page or box == ".hpv-v" or btn["y"] + btn["height"] <= h, "below the first screen"
                assert not yt, "YouTube before the press"
                if shots: pg.screenshot(path=f"{shots}/{lang[:2] or 'kaa'}-{page[:-1].replace('/', '-') or 'home'}-{w}-{theme}.png")
                pg.click("#hpv"); pg.wait_for_selector("#hpvd[open] iframe")
                assert vid in pg.get_attribute("#hpvd iframe", "src")
                f = pg.locator("#hpvd iframe").bounding_box(); assert f["y"] >= 0 and f["y"] + f["height"] <= h
                if shots: pg.screenshot(path=f"{shots}/{lang[:2] or 'kaa'}-{page[:-1].replace('/', '-') or 'home'}-{w}-{theme}-open.png")
                pg.click("#hpvd button"); pg.wait_for_function("!document.querySelector('#hpvd iframe')")
                pg.click("#hpv"); pg.keyboard.press("Escape"); pg.wait_for_function("!document.querySelector('#hpvd iframe')")
                pg.close()
    pg = b.new_page(); pg.goto(base + "school-profile/")   # the two-page paper is the PDF, not the print of this page
    pg.emulate_media(media="print"); assert not pg.is_visible("#hpv"), "the video button is printed"
    b.close()
print("ok")
