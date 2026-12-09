# Student photos inbox → Cloudflare R2 (run by .github/workflows/student-photos.yml, see _src/photo-inbox/README.md).
#   python3 _src/photo_inbox.py plan    prints "<file> <R2 key>" lines for every photo in _src/photo-inbox/
#   python3 _src/photo_inbox.py apply   after the upload: writes the addresses into _src/student_photos.json
# Each student needs two WebP files: <slug>.webp (320×320 square, cropped to the face) and <slug>-p.webp (720×960 portrait).
# <slug> is the last part of the student's page address, e.g. classes/7-c/muxanov-alisher/ → muxanov-alisher.
# The R2 name carries a short hash of the file, so a new photo of the same student gets a new address (no stale caches).
import hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
INBOX = os.path.join(HERE, "photo-inbox")
JSON = os.path.join(HERE, "student_photos.json")
PUBLIC = os.environ.get("R2_PUBLIC_URL", "https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev").rstrip("/")


def pairs():
    sys.path.insert(0, HERE)
    import classpg as CP
    known = {CP._sslug(r) for c in CP.CLASSES for r in CP.roster(c)}
    fs = sorted(f for f in os.listdir(INBOX) if f.endswith(".webp"))
    out, bad = {}, []
    for f in fs:
        slug, kind = (f[:-7], "p") if f.endswith("-p.webp") else (f[:-5], "s")
        if slug not in known:
            bad.append(f + " (no student with this address)")
            continue
        out.setdefault(slug, {})[kind] = f
    for slug, d in out.items():
        if set(d) != {"s", "p"}:
            bad.append(f"{slug}: needs both {slug}.webp and {slug}-p.webp")
    return {s: d for s, d in out.items() if set(d) == {"s", "p"}}, bad


def key(f):
    h = hashlib.sha256(open(os.path.join(INBOX, f), "rb").read()).hexdigest()[:10]
    return f"students/{f[:-5]}-{h}.webp"


if __name__ == "__main__":
    ok, bad = pairs()
    for b in bad:
        print("::warning::skipped " + b, file=sys.stderr)
    if sys.argv[1:] == ["plan"]:
        for d in ok.values():
            for f in d.values():
                print(os.path.join(INBOX, f), key(f))
    elif sys.argv[1:] == ["apply"]:
        P = json.load(open(JSON, encoding="utf-8"))
        for slug, d in ok.items():
            P[slug] = {"p": f"{PUBLIC}/{key(d['p'])}", "s": f"{PUBLIC}/{key(d['s'])}", "f": 1}
            for f in d.values():
                os.remove(os.path.join(INBOX, f))
        with open(JSON, "w", encoding="utf-8") as fh:
            json.dump(dict(sorted(P.items())), fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print(f"{len(ok)} students updated")
    else:
        sys.exit("usage: photo_inbox.py plan|apply")
