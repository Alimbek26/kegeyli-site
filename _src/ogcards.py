# Share cards (Open Graph images, 1200x630) for every page in every language.
# Shown by Telegram, Facebook, WhatsApp, X, LinkedIn and Google when a link is shared.
# Cards are cached by content hash in og/ — only changed pages are re-drawn; unused cards are deleted at the end.
import hashlib, os
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

VERSION = "7"
OW, OH = 800, 420   # saved size (drawn at 1200x630, then reduced to keep the site small)
W, H = 1200, 630
_SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(_SRC)
OUT = os.path.join(ROOT, "og")
_FD = "/usr/share/fonts/opentype/inter/"
def _font(name, size):
    return ImageFont.truetype(os.path.join(_FD, name), size)
USED = set()
_cache = {}


def _grad():
    if "bg" in _cache:
        return _cache["bg"].copy()
    import numpy as np
    xx, yy = np.meshgrid(np.arange(W) / W, np.arange(H) / H)
    t = xx * .65 + yy * .35
    a, b, c = np.array((11, 47, 74)), np.array((11, 95, 120)), np.array((15, 118, 110))
    k1 = np.clip(t / .55, 0, 1)[..., None]; k2 = np.clip((t - .55) / .45, 0, 1)[..., None]
    arr = np.where((t < .55)[..., None], a + (b - a) * k1, b + (c - b) * k2)
    glow = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(glow)
    d.ellipse((-260, -320, 520, 360), fill=(150, 40, 95)); d.ellipse((820, 380, 1500, 900), fill=(20, 80, 170))
    glow = np.asarray(glow.filter(ImageFilter.GaussianBlur(140)), dtype="float")
    g = Image.fromarray(np.clip(arr + glow / 3, 0, 255).astype("uint8"))
    # ring decoration
    d = ImageDraw.Draw(g, "RGBA")
    d.ellipse((960, -180, 1380, 240), outline=(255, 255, 255, 18), width=46)
    # ornament band (like the site's stripe)
    y0 = H - 22
    d.rectangle((0, y0, W, H), fill=(166, 32, 44))
    for x in range(-11, W + 22, 22):
        d.polygon([(x + 11, y0 + 2), (x + 20, y0 + 11), (x + 11, y0 + 20), (x + 2, y0 + 11)], fill=(244, 196, 48))
        d.polygon([(x + 11, y0 + 7), (x + 15, y0 + 11), (x + 11, y0 + 15), (x + 7, y0 + 11)], fill=(166, 32, 44))
    _cache["bg"] = g
    return g.copy()


def _logo(size):
    k = ("logo", size)
    if k not in _cache:
        im = Image.open(os.path.join(ROOT, "files", "logo", "kegeyli-logo-1024.png")).convert("RGBA").resize((size, size), Image.LANCZOS)
        _cache[k] = im
    return _cache[k]


def _wrap(draw, text, font, width, max_lines):
    words = text.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
            while draw.textlength(cur, font=font) > width and len(cur) > 1:  # very long word
                cut = len(cur)
                while cut > 1 and draw.textlength(cur[:cut] + "…", font=font) > width:
                    cut -= 1
                lines.append(cur[:cut] + "…"); cur = ""
                break
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while draw.textlength(last + "…", font=font) > width and " " in last:
            last = last.rsplit(" ", 1)[0]
        lines[-1] = last.rstrip(",.;:—-") + "…"
    return lines


def _photo_box(path, w, h, radius=34):
    im = Image.open(path).convert("RGB")
    im = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(.5, .3))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    return im, m


def render(brand, kicker, title, sub, photo=None, accent=(244, 196, 48)):
    img = _grad(); d = ImageDraw.Draw(img, "RGBA")
    # photo or watermark
    text_w = 1060
    if photo and os.path.exists(photo):
        pw, ph = 380, 470; px, py = W - pw - 60, 70
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((px + 10, py + 18, px + pw + 10, py + ph + 18), radius=40, fill=(0, 0, 0, 110))
        img.paste(sh.filter(ImageFilter.GaussianBlur(18)), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle((px - 8, py - 8, px + pw + 8, py + ph + 8), radius=42, fill=(255, 255, 255, 235))
        im, m = _photo_box(photo, pw, ph)
        img.paste(im, (px, py), m)
        text_w = px - 60 - 50
    else:
        if "wm" not in _cache:
            lg = _logo(420); L = lg.convert("L")
            wm = Image.new("RGBA", lg.size, (255, 255, 255, 0)); wm.putalpha(ImageChops.multiply(L.point(lambda v: 34 if v > 140 else 0), lg.getchannel('A').point(lambda a: 255 if a > 128 else 0)))
            _cache["wm"] = wm
        img.paste(_cache["wm"], (W - 360, H - 400), _cache["wm"])
        text_w = 900
    d = ImageDraw.Draw(img, "RGBA")
    # header: logo + brand
    lg = _logo(64); img.paste(lg, (60, 52), lg)
    fb = _font("Inter-SemiBold.otf", 25)
    bl = _wrap(d, brand, fb, text_w - 90, 2)
    by = 52 + 32 - (len(bl) * 31) // 2
    for k, l in enumerate(bl):
        d.text((140, by + k * 31), l, font=fb, fill=(255, 255, 255, 235))
    # kicker pill
    y = 160
    if kicker:
        fk = _font("Inter-ExtraBold.otf", 21); kt = kicker.upper()
        tw = d.textlength(kt, font=fk)
        if tw > text_w - 40:
            kt = _wrap(d, kt, fk, text_w - 60, 1)[0]; tw = d.textlength(kt, font=fk)
        d.rounded_rectangle((60, y, 60 + tw + 36, y + 42), radius=21, fill=accent + (255,))
        d.text((78, y + 9), kt, font=fk, fill=(16, 35, 43))
        y += 66
    # title: biggest size that fits in 3 lines
    for size in (68, 62, 56, 50, 45, 40):
        ft = _font("InterDisplay-Bold.otf", size)
        lines = _wrap(d, title, ft, text_w, 3 if size > 45 else 4)
        if not lines[-1].endswith("…") or size == 40:
            break
    lh = int(size * 1.12)
    for k, l in enumerate(lines):
        d.text((60, y + k * lh), l, font=ft, fill=(255, 255, 255))
    y += len(lines) * lh + 18
    # subtitle
    if sub:
        fs = _font("Inter-Regular.otf", 26)
        room = max(0, (H - 110 - y) // 36)
        for k, l in enumerate(_wrap(d, sub, fs, text_w, min(3, room))):
            d.text((60, y + k * 36), l, font=fs, fill=(214, 236, 240))
    # footer
    ff = _font("Inter-Bold.otf", 26)
    d.ellipse((60, H - 84, 76, H - 68), fill=accent)
    d.text((88, H - 92), "kegeyliqm.uz", font=ff, fill=(255, 255, 255))
    return img


def card(brand, kicker, title, sub, photo=None):
    """Returns the card's path from the site root (og/<hash>.jpg); draws it only if it does not exist yet."""
    ph = os.path.join(ROOT, photo) if photo else None
    pst = ""
    if ph and os.path.exists(ph):
        pst = hashlib.sha1(open(ph, "rb").read()).hexdigest()[:12]  # by content, so the same on every computer
    else:
        ph = None
    key = "|".join([VERSION, brand, kicker or "", title, sub or "", photo or "", pst])
    name = hashlib.sha1(key.encode()).hexdigest()[:16] + ".jpg"
    USED.add(name)
    fp = os.path.join(OUT, name)
    if not os.path.exists(fp):
        os.makedirs(OUT, exist_ok=True)
        render(brand, kicker, title, sub, ph).resize((OW, OH), Image.LANCZOS).save(fp, quality=70, optimize=True, progressive=True, subsampling=2)
    return "og/" + name


def cleanup():
    """Delete cards no page uses any more."""
    if not os.path.isdir(OUT):
        return 0
    n = 0
    for f in os.listdir(OUT):
        if f.endswith(".jpg") and f not in USED:
            os.remove(os.path.join(OUT, f)); n += 1
    return n
