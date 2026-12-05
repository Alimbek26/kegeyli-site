# Builds the downloadable logo pack in files/logo/ from the 4000 px master (photos/logo-master.png).
# Run: python3 make_logo_pack.py   (re-run only when the master changes)
import os, zipfile
from PIL import Image, ImageDraw, ImageFont, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "files", "logo"); os.makedirs(OUT, exist_ok=True)
M = Image.open(os.path.join(ROOT, "photos", "logo-master.png")).convert("RGB")
N = M.size[0]; NAVY = (53, 62, 129)
FD = "/usr/share/fonts/truetype/google-fonts/ofl/"
def circle_mask(n, r=None, ss=4):
    r = r or n / 2 - 1; m = Image.new("L", (n * ss, n * ss), 0)
    ImageDraw.Draw(m).ellipse([(n / 2 - r) * ss, (n / 2 - r) * ss, (n / 2 + r) * ss, (n / 2 + r) * ss], fill=255)
    return m.resize((n, n), Image.LANCZOS)
# 1. full colour, transparent outside the circle
full = M.copy().convert("RGBA"); full.putalpha(circle_mask(N, N / 2 - 3))
# 2. single-colour versions: navy parts opaque, white parts see-through
ink = M.getchannel("R").point(lambda v: max(0, min(255, round((255 - v) * 255 / (255 - 53)))))
ink = ImageChops.multiply(ink, circle_mask(N, N / 2 - 3))
def mono(col, a=ink): im = Image.new("RGBA", a.size, col + (255,)); im.putalpha(a); return im
# 3. the mark (emblem without the ring), cropped from the centre
box = (930, 760, 3070, 2960); mark_a = ImageChops.multiply(ink, circle_mask(N, 1330)).crop(box)
s = int(max(mark_a.size) * 1.08); sq = Image.new("L", (s, s), 0); sq.paste(mark_a, ((s - mark_a.size[0]) // 2, (s - mark_a.size[1]) // 2)); mark_a = sq
FILES = []
def save(im, name, size, **kw):
    im2 = im.resize((size, size), Image.LANCZOS) if size and im.size[0] != size else im
    p = os.path.join(OUT, name)
    if name.endswith(".jpg"): im2.convert("RGB").save(p, quality=90, optimize=True, progressive=True)
    else:
        if im2.mode == "RGBA" and kw.get("q"): im2 = im2.quantize(colors=kw["q"], method=Image.FASTOCTREE)
        im2.save(p, optimize=True)
    FILES.append(name)
for sz in (2048, 1024, 512, 256, 128): save(full, f"kegeyli-logo-{sz}.png", sz, q=96)
for sz in (2048, 1024): save(Image.alpha_composite(Image.new("RGBA", full.size, "white"), full), f"kegeyli-logo-white-bg-{sz}.jpg", sz)
for nm, col in (("navy", NAVY), ("black", (0, 0, 0)), ("white", (255, 255, 255))):
    for sz in (1024, 512): save(mono(col), f"kegeyli-logo-{nm}-{sz}.png", sz, q=64)
for sz in (1024, 512, 256): save(mono(NAVY, mark_a), f"kegeyli-mark-{sz}.png", sz, q=64)
save(mono((255, 255, 255), mark_a), "kegeyli-mark-white-1024.png", 1024, q=64)
# avatar for Telegram / Instagram / Facebook (round crop safe), app icon, favicon
av = Image.new("RGB", (1080, 1080), "white"); lg = full.resize((960, 960), Image.LANCZOS); av.paste(lg, (60, 60), lg); av.save(os.path.join(OUT, "kegeyli-avatar-1080.jpg"), quality=90, optimize=True); FILES.append("kegeyli-avatar-1080.jpg")
ap = Image.new("RGB", (180, 180), "white"); lg = full.resize((168, 168), Image.LANCZOS); ap.paste(lg, (6, 6), lg); ap.save(os.path.join(OUT, "kegeyli-app-icon-180.png"), optimize=True); FILES.append("kegeyli-app-icon-180.png")
ic = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); ic.alpha_composite(full.resize((256, 256), Image.LANCZOS))
ic.save(os.path.join(OUT, "kegeyli-favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48), (64, 64)]); FILES.append("kegeyli-favicon.ico")
# horizontal lockups (logo + name), light and dark
def lockup(dark):
    W, H = 2400, 640; bg = (22, 27, 64) if dark else (255, 255, 255); fg = (255, 255, 255) if dark else NAVY; sub = (190, 196, 230) if dark else (95, 100, 135)
    im = Image.new("RGBA", (W, H), bg + (255,)); lg = full.resize((520, 520), Image.LANCZOS); im.alpha_composite(lg, (60, 60))
    d = ImageDraw.Draw(im); f1 = ImageFont.truetype(FD + "anton/Anton-Regular.ttf", 96); f2 = ImageFont.truetype(FD + "firasans/FiraSans-SemiBold.ttf", 54); f3 = ImageFont.truetype(FD + "firasans/FiraSans-Regular.ttf", 44)
    d.text((650, 118), "KEGEYLI RAYONÍ", font=f1, fill=fg); d.text((650, 238), "QÁNIGELESTIRILGEN MEKTEBI", font=f1, fill=fg)
    d.line((652, 382, 2300, 382), fill=(184, 146, 42), width=5)
    d.text((650, 410), "Kegeyli District Specialized School", font=f2, fill=fg); d.text((650, 490), "Est. 2022  ·  kegeyliqm.uz", font=f3, fill=sub)
    return im
for nm, dk in (("light", False), ("dark", True)):
    p = os.path.join(OUT, f"kegeyli-lockup-{nm}.png"); lockup(dk).convert("RGB").quantize(colors=96, method=Image.MEDIANCUT).save(p, optimize=True); FILES.append(os.path.basename(p))
with zipfile.ZipFile(os.path.join(OUT, "kegeyli-logo-pack.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for f in FILES: z.write(os.path.join(OUT, f), "kegeyli-logo/" + f)
    z.writestr("kegeyli-logo/README.txt", "Kegeyli District Specialized School - official logo pack\nhttps://kegeyliqm.uz/logo/\n\nColour: navy #353E81 on white.\nkegeyli-logo-*.png       full colour, transparent outside the circle\nkegeyli-logo-white-bg-*  full colour on white (Word, print)\nkegeyli-logo-navy/black  one colour, for light backgrounds, stamps and printing\nkegeyli-logo-white       one colour, for dark backgrounds and photos\nkegeyli-mark-*           the emblem without the ring text, for small sizes\nkegeyli-lockup-*         logo with the school name\nkegeyli-avatar-1080.jpg  profile picture for Telegram, Instagram, Facebook\n\nDo not stretch, recolour, rotate or add effects. Keep clear space around the logo.\n")
for f in FILES + ["kegeyli-logo-pack.zip"]: print(f"{os.path.getsize(os.path.join(OUT, f)) // 1024:>6} KB  {f}")
print("total", sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)) // 1024, "KB")
