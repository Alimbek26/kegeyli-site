# Draws photos/news/international-acac.jpg (1200x600): our own picture (map centred on Kegeyli), no logos.
import os, sys
from playwright.sync_api import sync_playwright
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, ".."))
from acacpost import LAND, PLACES, arc
pts = "".join(f'<path d="{arc(p[1], p[2])}" fill="none" stroke="#fff" stroke-width="3"/><circle cx="{p[1]}" cy="{p[2]}" r="7" fill="#2a0f0b" stroke="#fff" stroke-width="3"/>' for p in PLACES)
html = f"""<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="1200" height="600" viewBox="0 0 1200 600" font-family="Inter Display,Inter,sans-serif">
<rect width="1200" height="600" fill="#b8321a"/><g transform="translate(520 -90) scale(1.3)"><circle cx="300" cy="300" r="300" fill="#9c2812"/><path d="{LAND}" fill="#f6b48f"/>
<g fill="none" stroke="#ffe2c4" stroke-width="1.5" stroke-dasharray="4 7"><circle cx="300" cy="300" r="108"/><circle cx="300" cy="300" r="216"/></g>{pts}<circle cx="300" cy="300" r="12" fill="#ffe2c4" stroke="#2a0f0b" stroke-width="5"/></g>
<text x="56" y="222" font-size="70" font-weight="800" fill="#fff" letter-spacing="-2">International</text><text x="52" y="350" font-size="142" font-weight="800" fill="#fff" letter-spacing="-5">ACAC</text>
<rect x="56" y="410" width="290" height="76" rx="14" fill="#ffe2c4"/><text x="201" y="462" font-size="40" font-weight="800" fill="#2a0f0b" text-anchor="middle">14.04.2027</text></svg></body>"""
out = os.path.join(H, "..", "..", "photos", "news", "international-acac")
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 600}); pg.set_content(html); pg.wait_for_timeout(300)
    pg.screenshot(path=out + ".png"); b.close()
im = Image.open(out + ".png").convert("RGB"); im.save(out + ".jpg", quality=88, optimize=True)
os.remove(out + ".png")
