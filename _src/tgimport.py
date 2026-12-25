#!/usr/bin/env python3
"""Copies the school's Telegram channel posts to the website's news archive (news/archive/).

Runs on GitHub Actions (.github/workflows/tg-news.yml), not on a school computer:
  python3 _src/tgimport.py            nightly: new posts + the newest ~60 posts again (to catch edits)
  python3 _src/tgimport.py --backfill also walks back to the very first post of the channel (resumes where it stopped)

What it does
  1. Reads the public web view of the channel, https://t.me/s/<channel>?before=<id>, 20 posts per page.
  2. Keeps posts the school wrote itself; forwarded posts and service lines ("channel created", "pinned") are skipped.
  3. Saves the exact date and time (Tashkent time, UTC+5) and the text (cleaned to a few safe tags).
  4. Photos are downloaded, shrunk to WebP (1080 px + 320 px thumbnail, ~100 KB together) and written to
     out/r2/tg/<post id>/… ; the workflow then copies that folder to Cloudflare R2 (bucket kegeyli-public,
     served at https://files.kegeyliqm.uz/tg/…). This script never sees the R2 keys.
  5. Posts are stored per year in _src/data/tg/<year>.json, progress in _src/data/tg/state.json.

Needs: pip install beautifulsoup4 pillow
"""
import argparse, http.client, io, json, os, re, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup
from PIL import Image, ImageOps

sys.path.insert(0, os.path.dirname(__file__))
import tgnews as TG  # noqa: E402  (shared: channel name, text cleaner, data folder)

TZ = ZoneInfo("Asia/Tashkent")
UA = "Mozilla/5.0 (compatible; KegeyliQM-news-archive/1.0; +https://kegeyliqm.uz/news/archive/)"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "r2")
BIG, SMALL = 1080, 320  # kept small on purpose: R2 space is limited (about 100 KB per photo in total)


def get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read()
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError, ConnectionError) as e:  # HTTPException: answer cut off half-way
            code = getattr(e, "code", None)
            if code == 404:
                return None
            wait = 30 if code == 429 else 3 * (k + 1)
            print(f"  retry {k + 1} after {wait}s: …{url.split('?')[0][-40:]} ({code or e})")
            time.sleep(wait)
    raise RuntimeError(f"could not download {url}")


_BG = re.compile(r"background-image:\s*url\(['\"]?([^'\")]+)")


def _bg(el):
    m = _BG.search(el.get("style", "") if el else "")
    return m.group(1) if m else None


def parse_page(raw):
    """Returns the posts on one t.me/s page, oldest first: dicts with id, dt (aware datetime), html, media, kind."""
    soup = BeautifulSoup(raw, "html.parser")
    posts = []
    for m in soup.select("div.tgme_widget_message[data-post]"):
        pid = int(m["data-post"].rsplit("/", 1)[1])
        cls = m.get("class", [])
        t = m.select_one("a.tgme_widget_message_date time[datetime]") or m.select_one("time[datetime]")
        if not t:
            continue
        dt = datetime.fromisoformat(t["datetime"].replace("Z", "+00:00"))
        p = {"id": pid, "dt": dt}
        if "service_message" in cls:
            p["skip"] = "service"
        elif m.select_one(".tgme_widget_message_forwarded_from"):
            p["skip"] = "forwarded"
        body = m.select_one(".tgme_widget_message_text")
        p["html"] = TG.clean(str(body)) if body else ""
        media = []
        for a in m.select("a.tgme_widget_message_photo_wrap"):
            u = _bg(a)
            if u:
                media.append({"kind": "photo", "src": u})
        for v in m.select(".tgme_widget_message_video_player, .tgme_widget_message_roundvideo_player"):
            u = _bg(v.select_one(".tgme_widget_message_video_thumb, .tgme_widget_message_roundvideo_thumb"))
            dur = v.select_one(".message_video_duration")
            media.append({"kind": "video", "src": u, "dur": dur.get_text(strip=True) if dur else ""})
        if m.select_one(".tgme_widget_message_document"):
            media.append({"kind": "file", "name": (m.select_one(".tgme_widget_message_document_title") or m).get_text(" ", strip=True)[:120]})
        p["media"] = media
        if not p["html"] and not media and "skip" not in p:
            p["skip"] = "empty"
        posts.append(p)
    posts.sort(key=lambda x: x["id"])
    return posts


def shrink(raw, dest_big, dest_small):
    im = Image.open(io.BytesIO(raw))
    im = ImageOps.exif_transpose(im).convert("RGB")
    w, h = im.size
    for size, dest, q in ((BIG, dest_big, 62), (SMALL, dest_small, 50)):
        c = im.copy()
        c.thumbnail((size, size), Image.LANCZOS)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        c.save(dest, "WEBP", quality=q, method=6)
    return w, h


def store_media(p):
    """Downloads and shrinks the pictures of one post. Returns the list saved in the JSON."""
    out = []
    for k, md in enumerate(p["media"], 1):
        item = {"t": md["kind"][0]}  # p = photo, v = video, f = file
        if md["kind"] == "file":
            item["n"] = md["name"]
        elif md["kind"] == "photo" and md.get("src"):  # video previews are not stored (saves space); the page shows a play box
            key = f"tg/{p['id']}/{k}"
            try:
                raw = get(md["src"], tries=3)
            except RuntimeError as e:  # Telegram sometimes cannot serve one picture (HTTP 500): skip it, keep going
                print(f"  picture {key} skipped: {e.__class__.__name__}")
                raw = None
            if raw:
                try:
                    w, h = shrink(raw, os.path.join(OUT, key + ".webp"), os.path.join(OUT, key + "-t.webp"))
                    item.update(k=key, w=w, h=h)
                except Exception as e:  # a broken picture must not stop the import
                    print(f"  picture {key} skipped: {e}")
        if md["kind"] == "video" and md.get("dur"):
            item["d"] = md["dur"]
        out.append(item)
    return out


def record(p):
    local = p["dt"].astimezone(TZ)
    return {"id": p["id"], "date": local.strftime("%Y-%m-%d"), "time": local.strftime("%H:%M"), "html": p["html"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backfill", action="store_true", help="also walk back to the first post of the channel")
    ap.add_argument("--minutes", type=float, default=150, help="stop (and save) after this many minutes")
    ap.add_argument("--max-new", type=int, default=0, help="stop after this many new posts (0 = no limit), so they can be published in batches")
    ap.add_argument("--recheck", type=int, default=3, help="pages of newest posts to read again for edits")
    a = ap.parse_args()
    t0 = time.time()
    posts, state = TG.load_all(), TG.load_state()
    known = {p["id"]: p for p in posts}
    skipped = set(state.get("skipped", []))
    hide = TG.hidden()
    for h in hide:
        known.pop(h, None)
    added = changed = 0

    def take(page_posts):
        nonlocal added, changed
        for p in page_posts:
            if p["id"] in hide:
                continue
            if p.get("skip"):
                skipped.add(p["id"]); known.pop(p["id"], None)
                continue
            r = record(p)
            old = known.get(p["id"])
            if old is None:
                r["media"] = store_media(p); known[p["id"]] = r; added += 1
                print(f"  + {r['id']} {r['date']} {r['time']} ({len(r['media'])} media)")
            elif old["html"] != r["html"] or old["date"] != r["date"]:
                old.update(html=r["html"], date=r["date"], time=r["time"]); changed += 1
                print(f"  ~ {r['id']} text changed")

    def walk(before, stop_at=None, pages=None):
        """Reads pages going back in time. Returns the oldest id seen (None when the start of the channel was reached)."""
        n = 0
        while True:
            url = f"https://t.me/s/{TG.CHANNEL}" + (f"?before={before}" if before else "")
            got = parse_page(get(url) or b"")
            if not got:
                return None
            take(got)
            if a.max_new and added >= a.max_new:
                print(f"Batch of {added} new posts done, saving.")
                return got[0]["id"]
            oldest = got[0]["id"]; n += 1
            if oldest <= 1 or (stop_at is not None and oldest <= stop_at) or (pages and n >= pages):
                return oldest if oldest > 1 else None
            if time.time() - t0 > a.minutes * 60:
                print("Time budget used up, saving what we have.")
                return oldest
            before = oldest
            time.sleep(1.2)  # be polite to Telegram

    # 1) newest posts: until we reach what we already have, then a few extra pages for edits
    newest_known = max(known) if known else None
    print(f"Channel {TG.CHANNEL}: {len(known)} posts saved so far.")
    try:
        first = walk(None, stop_at=newest_known)
    except Exception as e:  # never lose a whole night's work: save what we have, the next run continues
        print(f"::warning::Import stopped early ({e.__class__.__name__}: {str(e)[:120]}); saving what was copied.")
        first, a.backfill = -1, False
    if newest_known is None and first is None:
        state["complete"] = True
    if newest_known:
        try:
            walk(None, pages=a.recheck)
        except Exception as e:
            print(f"::warning::Re-check of newest posts stopped ({e.__class__.__name__}).")
    # 2) backfill: continue from the oldest post we have
    if a.backfill and not state.get("complete"):
        start = state.get("oldest") or (min(known) if known else None)
        print(f"Backfill from before post {start} …")
        try:
            res = walk(start)
        except Exception as e:
            print(f"::warning::Backfill stopped early ({e.__class__.__name__}: {str(e)[:120]}); saving what was copied.")
            res = -1
        if res is None:
            state["complete"] = True
            print("Reached the first post of the channel.")
    if known:
        state["oldest"] = min(known)
    state["skipped"] = sorted(skipped)
    TG.save_all(list(known.values()))
    TG.save_state(state)
    print(f"Done: {added} new, {changed} edited, {len(known)} posts in the archive, {len(skipped)} skipped "
          f"(forwarded/service/empty), {round((time.time() - t0) / 60, 1)} min.")
    out_dir = os.path.dirname(OUT)
    os.makedirs(out_dir, exist_ok=True)  # out/ exists only after a photo was saved: a night with text-only news has none
    with open(os.path.join(out_dir, "hidden-keys.txt"), "w") as f:  # photos of hidden posts: the workflow deletes them from R2
        f.write("".join(f"tg/{h}/\n" for h in sorted(hide)))
    more = bool(a.backfill and not state.get("complete") and added)
    for dest in (os.environ.get("GITHUB_OUTPUT", os.devnull), os.path.join(out_dir, "result.env")):
        os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
        with open(dest, "a") as f:
            f.write(f"changed={'true' if added or changed else 'false'}\nmore={'true' if more else 'false'}\nadded={added}\n")


if __name__ == "__main__":
    main()
