# Post-build slimming: parts repeated on many pages are moved into shared files
# that the browser downloads once and then keeps in its cache.
#  - inline <script> blocks repeated on 3+ pages  -> js/<hash>.js
#  - inline <svg> icons repeated 10+ times        -> one sprite file icons.<hash>.svg, used with <use href>
#  - whitespace between tags is collapsed
import hashlib, os, re, collections

SCRIPT = re.compile(r"<script>(.*?)</script>", re.S)
SVG = re.compile(r"(<svg\b[^>]*>)(.*?)(</svg>)", re.S)
JS_MIN, JS_MIN_PAGES, SVG_MIN_USES = 250, 3, 10
_VER = {}


def _h(s):
    return hashlib.sha1(s.encode()).hexdigest()[:10]


def _split(html):
    """Yield (is_protected, text) so we never touch <script>/<style>/<pre>/<textarea> contents."""
    pos = 0
    for m in re.finditer(r"<(script|style|pre|textarea)\b.*?</\1>", html, re.S):
        yield False, html[pos:m.start()]
        yield True, m.group(0)
        pos = m.end()
    yield False, html[pos:]


# WebP copies for the hero photo and gallery thumbnails (about a third smaller than JPEG).
# They are made automatically from the JPEGs; browsers without WebP keep using the JPEG.
WEBP_SRC = re.compile(r"photos/(?:school|gallery/.+-t)\.jpg$")
IMG_WEBP = re.compile(r'<img\b[^>]*?\bsrc="((?:\.\./)*photos/(?:school|gallery/[^"?#]+-t)\.jpg)"[^>]*>')

def make_webp(root):
    try:
        from PIL import Image
    except ImportError:
        return 0
    n = 0
    for d, dirs, fs in os.walk(os.path.join(root, "photos")):
        for f in fs:
            jp = os.path.join(d, f); rel = os.path.relpath(jp, root).replace(os.sep, "/")
            if not WEBP_SRC.search(rel):
                continue
            wp = jp[:-4] + ".webp"
            if os.path.exists(wp) and os.path.getmtime(wp) >= os.path.getmtime(jp):
                continue
            with Image.open(jp) as im:
                im.convert("RGB").save(wp, "WEBP", quality=78, method=6)
            n += 1
    # the hero photo once more, 900 px wide, for phones (half the size to download)
    jp = os.path.join(root, "photos", "school.jpg"); ph = os.path.join(root, "photos", "school-phone.webp")
    if os.path.exists(jp) and not (os.path.exists(ph) and os.path.getmtime(ph) >= os.path.getmtime(jp)):
        with Image.open(jp) as im:
            im = im.convert("RGB"); im.resize((900, round(900 * im.height / im.width)), Image.LANCZOS).save(ph, "WEBP", quality=74, method=6)
        n += 1
    return n

def _picture(m, _d):
    jpg = m.group(1); fp = os.path.normpath(os.path.join(_d, jpg))
    if not os.path.isfile(fp[:-4] + ".webp"):
        return m.group(0)
    small = ""
    if jpg.endswith("photos/school.jpg") and os.path.isfile(fp[:-4] + "-phone.webp"):
        small = f'<source media="(max-width:600px)" srcset="{jpg[:-4]}-phone.webp" type="image/webp">'
    return f'<picture class="pwebp">{small}<source srcset="{jpg[:-4]}.webp" type="image/webp">{m.group(0)}</picture>'

import re as _re_mod
_re_tgpost = _re_mod.compile(r"/news/archive/\d+$")


def run(root):
    make_webp(root)
    files = []
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if not x.startswith((".", "_")) and x not in ("js",)]
        if _re_tgpost.search(d.replace(os.sep, "/")):  # small stand-alone Telegram post pages (tgnews.light_page): left as they are
            continue
        files += [os.path.join(d, f) for f in fs if f.endswith(".html")]
    files.sort()  # same order on every computer, so icon and script names stay stable
    pages = {f: open(f, encoding="utf-8").read() for f in files}

    # 1. shared scripts
    jcount = collections.Counter()
    for s in pages.values():
        for body in set(SCRIPT.findall(s)):
            if len(body) >= JS_MIN:
                jcount[body] += 1
    shared = {b: f"js/{_h(b)}.js" for b, n in jcount.items() if n >= JS_MIN_PAGES}

    # 2. icon sprite
    scount = collections.Counter()
    for s in pages.values():
        for prot, part in _split(s):
            if not prot:
                for _, inner, _ in SVG.findall(part):
                    if inner.strip() and " id=" not in inner and "url(#" not in inner and "<use" not in inner:
                        scount[inner] += 1
    icons = {inner: f"i{k}" for k, (inner, n) in enumerate(scount.most_common()) if n >= SVG_MIN_USES}
    sprite = ('<svg xmlns="http://www.w3.org/2000/svg">'
              + "".join(f'<symbol id="{i}" overflow="visible">{inner}</symbol>' for inner, i in icons.items()) + "</svg>")
    sprite_name = f"icons.{_h(sprite)}.svg"

    # clean old generated files, write new ones
    os.makedirs(os.path.join(root, "js"), exist_ok=True)
    keep = {os.path.basename(v) for v in shared.values()}
    for f in os.listdir(os.path.join(root, "js")):
        if re.fullmatch(r"[0-9a-f]{10}\.js", f) and f not in keep:
            os.remove(os.path.join(root, "js", f))
    for b, name in shared.items():
        open(os.path.join(root, name), "w", encoding="utf-8").write(b.strip() + "\n")
    for f in os.listdir(root):
        if re.fullmatch(r"icons\.[0-9a-f]{10}\.svg", f) and f != sprite_name:
            os.remove(os.path.join(root, f))
    open(os.path.join(root, sprite_name), "w", encoding="utf-8").write(sprite)

    before = after = 0
    for f, s in pages.items():
        before += len(s.encode())
        up = os.path.relpath(root, os.path.dirname(f)).replace(os.sep, "/")
        up = "" if up == "." else up + "/"
        s = SCRIPT.sub(lambda m: f'<script src="{up}{shared[m.group(1)]}"></script>' if m.group(1) in shared else m.group(0), s)
        out = []
        for prot, part in _split(s):
            if not prot:
                part = SVG.sub(lambda m: f'{m.group(1)}<use href="{up}{sprite_name}#{icons[m.group(2)]}"/>{m.group(3)}'
                               if m.group(2) in icons else m.group(0), part)
                part = re.sub(r"\n\s+", "\n", part)
            out.append(part)
        s = "".join(out)
        s = IMG_WEBP.sub(lambda m, _d=os.path.dirname(f): _picture(m, _d), s)
        # cache-busting for images: ?v=<content hash>, so a replaced photo shows at once
        def _v(m, _d=os.path.dirname(f)):
            fp = os.path.normpath(os.path.join(_d, m.group(2)))
            if not os.path.isfile(fp):
                return m.group(0)
            h = _VER.get(fp)
            if h is None:
                h = _VER[fp] = hashlib.sha1(open(fp, "rb").read()).hexdigest()[:8]
            return f'{m.group(1)}{m.group(2)}?v={h}"'
        s = re.sub(r'((?:src|srcset|href|content|data-lb|data-src|data-full)=")((?:\.\./)*photos/[^"?#]+\.(?:jpg|jpeg|png|webp))"', _v, s)
        after += len(s.encode())
        open(f, "w", encoding="utf-8").write(s)
    return len(pages), before, after, len(shared), len(icons)
