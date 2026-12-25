# Draws the icon of the programme students' page (portal/app/dst-*.png): our own mark, a gold eight-point star between four steps. Not the programme's logo.
# Usage: python3 _src/tools/dst_icon.py portal/app   (needs Playwright's Chromium)
import sys
from playwright.sync_api import sync_playwright
MARK = '<path d="M32 4 41 13H23Z M32 60 23 51H41Z M4 32 13 23V41Z M60 32 51 41V23Z" fill="#8f9bff"/><path d="M32 15 38 26 49 32 38 38 32 49 26 38 15 32 26 26Z" fill="#ffc247"/>'
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page()
    for name, size, r, pad in (('icon-192', 192, .22, .14), ('icon-512', 512, .22, .14), ('icon-maskable-512', 512, 0, .22), ('apple-touch-icon', 180, 0, .16)):
        p.set_viewport_size({'width': size, 'height': size})
        p.set_content(f'<body style="margin:0"><div style="width:{size}px;height:{size}px;box-sizing:border-box;padding:{size*pad}px;border-radius:{size*r}px;background:linear-gradient(150deg,#2b3180,#15183f)"><svg viewBox="0 0 64 64" width="100%" height="100%">{MARK}</svg></div>')
        p.screenshot(path=f'{sys.argv[1]}/dst-{name}.png', omit_background=True)
    b.close()
