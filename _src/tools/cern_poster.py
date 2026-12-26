# Draws photos/news/cern-beamline-2027.jpg (1200x600): our own picture, no logos.
import math, os, random
from playwright.sync_api import sync_playwright
from PIL import Image
random.seed(7)
cx, cy = 850, 300
rays = []
for k in range(46):
    a = random.uniform(0, 2 * math.pi); r = random.uniform(130, 330); c = random.uniform(-.9, .9)
    x, y = cx + r * math.cos(a), cy + r * math.sin(a)
    mx, my = cx + r * .55 * math.cos(a + c * .6), cy + r * .55 * math.sin(a + c * .6)
    col = random.choice(["#ffc93c", "#ffc93c", "#ff6b4a", "#62b6ff", "#ffffff"])
    rays.append(f'<path d="M{cx} {cy}Q{mx:.0f} {my:.0f} {x:.0f} {y:.0f}" stroke="{col}" stroke-width="{random.choice([2, 3, 4])}" fill="none" stroke-linecap="round"/>')
rings = ""
for r, n, w, col in ((335, 28, 46, "#174a8c"), (275, 24, 30, "#1d6fd8"), (228, 20, 18, "#c8322b")):
    for k in range(n):
        a, b = 2 * math.pi * k / n + .02, 2 * math.pi * (k + 1) / n - .02
        rings += f'<path d="M{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}A{r} {r} 0 0 1 {cx + r * math.cos(b):.1f} {cy + r * math.sin(b):.1f}" stroke="{col}" stroke-width="{w}" fill="none"/>'
html = f"""<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="1200" height="600" viewBox="0 0 1200 600" font-family="Inter Display,Inter,sans-serif">
<defs><radialGradient id="g" cx="{cx}" cy="{cy}" r="620" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#1b4f93"/><stop offset="1" stop-color="#081b35"/></radialGradient>
<linearGradient id="s" x1="0" x2="1"><stop offset=".55" stop-color="#081b35"/><stop offset="1" stop-color="#081b35" stop-opacity="0"/></linearGradient></defs>
<rect width="1200" height="600" fill="url(#g)"/>{rings}{''.join(rays)}<circle cx="{cx}" cy="{cy}" r="15" fill="#fff"/>
<rect width="640" height="600" fill="url(#s)"/>
<text x="60" y="190" font-size="92" font-weight="800" fill="#fff" letter-spacing="-3">Beamline</text><text x="60" y="284" font-size="92" font-weight="800" fill="#fff" letter-spacing="-3">for Schools</text>
<text x="60" y="378" font-size="92" font-weight="800" fill="#ffc93c" letter-spacing="-3">2027</text>
<text x="62" y="86" font-size="30" font-weight="600" fill="#a9c8f2">CERN · DESY · ELSA</text>
<rect x="60" y="430" width="300" height="76" rx="14" fill="#ffc93c"/><text x="210" y="482" font-size="40" font-weight="800" fill="#081b35" text-anchor="middle">12.03.2027</text></svg></body>"""
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "photos", "news", "cern-beamline-2027")
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 600}); pg.set_content(html); pg.wait_for_timeout(300)
    pg.screenshot(path=out + ".png"); b.close()
im = Image.open(out + ".png").convert("RGB"); im.save(out + ".jpg", quality=88, optimize=True)
os.remove(out + ".png")
