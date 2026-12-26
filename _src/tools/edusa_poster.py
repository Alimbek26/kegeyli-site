# Draws photos/news/educationusa.jpg (1200x600): our own picture, a green road sign over a road; no logos.
import os
from playwright.sync_api import sync_playwright
from PIL import Image
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "photos", "news", "educationusa")
dash = "".join(f'<path d="M{600 - w} {y}L{600 + w} {y}L{600 + w * 1.5:.0f} {y + h}L{600 - w * 1.5:.0f} {y + h}z"/>' for y, h, w in ((436, 12, 2.5), (462, 22, 4.5), (500, 34, 8), (552, 48, 13)))
html = f"""<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="1200" height="600" viewBox="0 0 1200 600" font-family="Inter Display,Inter,sans-serif">
<defs><linearGradient id="s" x2="0" y2="1"><stop stop-color="#3b8fd9"/><stop offset="1" stop-color="#ffe0a3"/></linearGradient></defs>
<rect width="1200" height="600" fill="url(#s)"/><circle cx="1010" cy="372" r="58" fill="#fff3cf"/>
<path d="M0 392L150 330 270 366 420 306 560 360 700 318 860 372 1010 326 1200 384V440H0z" fill="#7d8fb0"/><path d="M0 418Q300 380 600 412T1200 402V600H0z" fill="#c79a53"/><path d="M0 470Q260 430 560 418H640Q940 430 1200 462V600H0z" fill="#b28443"/>
<path d="M588 418H612L980 600H220z" fill="#2a3135"/><path d="M588 418L220 600H244L591 418zM612 418L980 600H956L609 418z" fill="#fff"/><g fill="#ffcb1f">{dash}</g>
<path d="M150 600V52H172V600zM1028 600V52H1050V600z" fill="#6b757b"/><path d="M165 600V52H172V600zM1043 600V52H1050V600z" fill="#4d565b"/><path d="M130 66H1070V84H130zM130 116H1070V134H130z" fill="#6b757b"/>
<rect x="205" y="38" width="790" height="300" rx="24" fill="#00603f"/><rect x="215" y="48" width="770" height="280" rx="17" fill="none" stroke="#fff" stroke-width="6"/>
<text x="258" y="156" font-size="94" font-weight="800" fill="#fff" letter-spacing="-3">EducationUSA</text><path d="M258 190H942" stroke="#fff" stroke-width="5"/>
<g fill="#ffcb1f" stroke="none">{"".join(f'<circle cx="{292 + k * 108}" cy="258" r="34"/>' for k in range(5))}</g><g font-size="40" font-weight="800" fill="#17130a" text-anchor="middle">{"".join(f'<text x="{292 + k * 108}" y="272">{k + 1}</text>' for k in range(5))}</g>
<path d="M326 258H366M434 258H474M542 258H582M650 258H690M770 258H905M868 222L908 258 868 294" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/></svg></body>"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 600}); pg.set_content(html); pg.wait_for_timeout(300)
    pg.screenshot(path=out + ".png"); b.close()
im = Image.open(out + ".png").convert("RGB"); im.save(out + ".jpg", quality=88, optimize=True)
os.remove(out + ".png")
