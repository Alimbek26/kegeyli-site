# Small stylesheet for the home page, so that it shows quickly on phones.
# style.css holds the design of the whole website; the home page needs only a small part of it. After slim.py this makes
# home.<hash>.css with only the rules the four home pages can use. They load it first, and the full file in the background.
# A rule is kept when every class and id in its selector is a word somewhere in the home pages or their shared scripts, so
# classes that scripts add later are kept too. If anything is missed, the full file still brings it a moment later.
import hashlib, os, re

WORD = re.compile(r"[A-Za-z_][\w-]*")
NAME = re.compile(r"[.#]([A-Za-z_][\w-]*)")
BLOCKS = ("@media", "@supports", "@layer", "@container")


def _rules(css):
    """Yield (head, body) for each top-level rule; body is None for rules without braces."""
    i = start = depth = 0; quote = ""; head = ""
    while i < len(css):
        c = css[i]
        if c == "\\":
            i += 2; continue
        if quote:
            if c == quote: quote = ""
        elif c in "\"'":
            quote = c
        elif c == "{":
            if depth == 0: head = css[start:i].strip(); start = i + 1
            depth += 1
        elif c == "}":
            depth -= 1
            if depth < 0: raise ValueError("style.css: unexpected }")
            if depth == 0: yield head, css[start:i]; start = i + 1
        elif c == ";" and depth == 0:
            yield css[start:i].strip(), None; start = i + 1
        i += 1
    if depth or quote: raise ValueError("style.css: a bracket or quote is not closed")


def _selectors(head):
    """Split at the commas that are not inside brackets."""
    out, depth, cur = [], 0, ""
    for c in head:
        if c in "([": depth += 1
        elif c in ")]": depth -= 1
        if c == "," and depth == 0: out.append(cur.strip()); cur = ""
        else: cur += c
    return out + [cur.strip()]


def _used(sel, words):
    sel = re.sub(r"\[[^\]]*\]", "", sel)
    if re.search(r":(?:not|is|where|has)\(", sel):   # only names outside the brackets decide
        while re.search(r"\([^()]*\)", sel): sel = re.sub(r"\([^()]*\)", "", sel)
    return all(n in words for n in NAME.findall(sel))


def _pick(css, words):
    out = []
    for head, body in _rules(css):
        if body is None:
            out.append(head + ";")
        elif head.startswith(BLOCKS):
            inner = _pick(body, words)
            if inner: out.append(f"{head}{{{inner}}}")
        elif head.startswith("@"):
            out.append(f"{head}{{{body}}}")
        else:
            keep = [s for s in _selectors(head) if _used(s, words)]
            if keep: out.append(f"{','.join(keep)}{{{body.strip()}}}")
    return "\n".join(out)


def _drop_unused_keyframes(css):
    rules = list(_rules(css))
    rest = " ".join(h + (b or "") for h, b in rules if "keyframes" not in h)
    used = set(WORD.findall(rest))
    return "\n".join(h + ";" if b is None else f"{h}{{{b}}}" for h, b in rules
                     if "keyframes" not in h or h.split()[-1] in used)


def run(root, css, css_file, homes):
    """homes = the home page files. Returns (name, size) of the new stylesheet."""
    pages = {f: open(f, encoding="utf-8").read() for f in homes}
    words = set()
    for f, s in pages.items():
        words |= set(WORD.findall(s))
        for src in re.findall(r'<script\b[^>]*\bsrc="([^":?]+\.js)', s):
            fp = os.path.normpath(os.path.join(os.path.dirname(f), src))
            if os.path.isfile(fp): words |= set(WORD.findall(open(fp, encoding="utf-8").read()))
    small = _drop_unused_keyframes(_pick(css, words))
    name = f"home.{hashlib.sha1(small.encode()).hexdigest()[:10]}.css"
    for f in os.listdir(root):
        if re.fullmatch(r"home\.[0-9a-f]{10}\.css", f) and f != name: os.remove(os.path.join(root, f))
    open(os.path.join(root, name), "w", encoding="utf-8").write(small)
    link = re.compile(r'<link rel="stylesheet" href="((?:\.\./)*)' + re.escape(css_file) + '">')
    for f, s in pages.items():
        s, n = link.subn(lambda m: (
            f'<link rel="stylesheet" href="{m[1]}{name}">\n'
            f'<link rel="stylesheet" href="{m[1]}{css_file}" media="print" onload="this.onload=null;this.media=\'all\'">\n'
            f'<noscript><link rel="stylesheet" href="{m[1]}{css_file}"></noscript>'), s)
        if n != 1: raise SystemExit(f"homecss: stylesheet link not found once in {f}")
        open(f, "w", encoding="utf-8").write(s)
    return name, len(small.encode())
