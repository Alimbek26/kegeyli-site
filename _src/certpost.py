# Automatic congratulation posts for new student certificates: one News post in 4 languages every Monday for the results added in the week before.
# What is in a post is decided and frozen in the database (portal/sql/203-auto-cert-posts.sql: rules, class, teachers; Control panel → Avtomat postlar);
# this file only writes the words and draws the picture. Names never get a case ending. Never certificate numbers or codes.
# Portal not reached: the copy on the live site (portal/data/auto-certs.json). Try without the portal: KQ_AUTO_CERT_FILE=<saved answer of auto_cert_public()>.
import datetime as _dt, io, json, os, re, time, urllib.error, urllib.request
import bdaypost as B
import birthdays as BD
import tprofile as TP
from teachers import TEACHERS

KIND = "cert"
COPY = "portal/data/auto-certs.json"
MANY = 6   # faces in one picture
SUBJ = {  # subject in the portal -> words for "certificate in …" and the short name for the picture
 "Matematika": ("matematika páninen", "in mathematics", "matematika fanidan", "по математике", "Matematika"),
 "Fizika": ("fizika páninen", "in physics", "fizika fanidan", "по физике", "Fizika"),
 "Kimyo": ("ximiya páninen", "in chemistry", "kimyo fanidan", "по химии", "Ximiya"),
 "Biologiya": ("biologiya páninen", "in biology", "biologiya fanidan", "по биологии", "Biologiya"),
 "Geografiya": ("geografiya páninen", "in geography", "geografiya fanidan", "по географии", "Geografiya"),
 "Tarix": ("tariyx páninen", "in history", "tarix fanidan", "по истории", "Tariyx"),
 "Qoraqalpoq tili va adabiyoti": ("qaraqalpaq tili hám ádebiyatı páninen", "in Karakalpak language and literature", "qoraqalpoq tili va adabiyoti fanidan", "по каракалпакскому языку и литературе", "Qaraqalpaq tili"),
 "Ona tili va adabiyot (O‘zb)": ("ózbek tili hám ádebiyatı páninen", "in Uzbek language and literature", "ona tili va adabiyot fanidan", "по узбекскому языку и литературе", "Ózbek tili"),
 "Rus tili va adabiyoti (rus)": ("rus tili hám ádebiyatı páninen", "in Russian language and literature", "rus tili va adabiyoti fanidan", "по русскому языку и литературе", "Rus tili"),
}
NAT = ("{s} milliy sertifikat, {l} dárejesi ({r} ball)", "national certificate {s}, level {l} ({r} points)", "{s} milliy sertifikat, {l} darajasi ({r} ball)", "национальный сертификат {s}, уровень {l} ({r} балла)")
SAT = ("SAT: {r} ball", "SAT: {r} points", "SAT: {r} ball", "SAT: {r}")
T1 = ("Qutlıqlaymız, {n}! {h}", "Congratulations, {n}! {h}", "Tabriklaymiz, {n}! {h}", "Поздравляем, {n}! {h}")
TN = ("Qutlıqlaymız! {k} oqıwshımızdıń jańa sertifikatları", "Congratulations! New certificates for {k} of our students", "Tabriklaymiz! {k} nafar o‘quvchimizning yangi sertifikatlari", "Поздравляем! Новые сертификаты наших учеников: {k}")
P1 = ("Mektebimizdiń {c} klass oqıwshısı {n} jańa nátiyjesi menen quwandırdı! 🎉", "{n}, a Class {c} student at our school, has earned a new certificate! 🎉",
      "Maktabimizning {c} sinf o‘quvchisi {n} yangi natijasi bilan quvontirdi! 🎉", "Новый сертификат в нашей школе: {n}, {c} класс! 🎉")
PN = ("Oqıwshılarımız jańa nátiyjeleri menen quwandırdı! 🎉", "Our students have earned new certificates! 🎉", "O‘quvchilarimiz yangi natijalari bilan quvontirdi! 🎉", "Наши ученики получили новые сертификаты! 🎉")
RES = ("Nátiyje", "Result", "Natija", "Результат")
TE = (("Ustazı", "Ustazları"), ("Teacher", "Teachers"), ("Ustozi", "Ustozlari"), ("Учитель", "Учителя"))
END1 = ("Oqıwshımızdı, onıń ustazların hám ata-anasın shın júrekten qutlıqlaymız! Aldaǵı oqıwlarında jańa tabıslar tileymiz! 👏",
        "Warm congratulations to our student, the teachers and the family! We wish you new successes in your studies! 👏",
        "O‘quvchimizni, uning ustozlari va ota-onasini chin qalbdan tabriklaymiz! O‘qishlarida yangi yutuqlar tilaymiz! 👏",
        "Сердечно поздравляем ученика, учителей и родителей! Желаем новых успехов в учёбе! 👏")
ENDN = ("Oqıwshılarımızdı, olardıń ustazların hám ata-anaların shın júrekten qutlıqlaymız! Aldaǵı oqıwlarında jańa tabıslar tileymiz! 👏",
        "Warm congratulations to our students, their teachers and their families! We wish you new successes in your studies! 👏",
        "O‘quvchilarimizni, ularning ustozlari va ota-onalarini chin qalbdan tabriklaymiz! O‘qishlarida yangi yutuqlar tilaymiz! 👏",
        "Сердечно поздравляем учеников, их учителей и родителей! Желаем новых успехов в учёбе! 👏")
LINK = (("Oqıwshı profili", "Student’s profile", "O‘quvchi profili", "Профиль ученика"), ("Barlıq sertifikatlar", "All certificates", "Barcha sertifikatlar", "Все сертификаты"))
_J = {TP.slug(t[0]): j for j, t in enumerate(TEACHERS)}
up = lambda s: s[:1].upper() + s[1:]
_e = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _rows():
    f = os.environ.get("KQ_AUTO_CERT_FILE")
    if f:
        with open(f, encoding="utf-8") as h:
            return json.load(h)
    url, key = BD.SB; err = None
    for n in range(3):
        try:
            rq = urllib.request.Request(url + "/rest/v1/rpc/auto_cert_public", data=b"{}", method="POST", headers={"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"})
            with urllib.request.urlopen(rq, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:   # sql/203 was not run yet
                return []
            err = e
        except Exception as e:
            err = e
        time.sleep(2 * n)
    print("certificate posts: portal not reached, using the copy on the live site:", err)
    try:
        with urllib.request.urlopen("https://kegeyliqm.uz/" + COPY, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print("certificate posts: left out of this build:", e)
        return []


def name(r, i):
    """First name + surname, as on the student pages; English and Russian pages without Karakalpak signs."""
    w = _e(r["n"]).split()[:2]; n = " ".join(reversed(w))
    if i in (1, 3):
        n = B.ascii_name(n)
    return n


def num(v, i):
    x = float(str(v).replace(",", ".")); s = f"{x:.2f}".rstrip("0").rstrip(".")
    return s if i == 1 else s.replace(".", ",")


def label(r, i):
    k = r["k"]
    if k == "nat":
        s = SUBJ.get(r["s"])
        out = NAT[i].format(s=s[i], l=_e(r["l"]), r=num(r["r"], i)) if s else f'{_e(r["s"])}: {_e(r["l"])}'
        return re.sub(r" +", " ", out)
    if k == "sat":
        return SAT[i].format(r=num(r["r"], 1))
    if k == "ielts":
        return "IELTS: " + f"{float(str(r['r']).replace(',', '.')):.1f}".replace(".", "." if i == 1 else ",")
    return f'{_e(r["y"])}: {_e(r["r"] or r["l"])}'


def short(r):
    if r["k"] == "nat":
        return f'{(SUBJ.get(r["s"]) or [r["s"]])[-1]}: {r["l"]}'
    return {"sat": f'SAT {num(r["r"], 1)}'}.get(r["k"]) if r["k"] == "sat" else label(r, 1).replace(":", "").replace("&amp;", "&")


def teachers(r, i):
    n = [" ".join(B.names(_J[t])[i]) for t in r.get("t") or [] if t in _J]
    return f"<b>{TE[i][len(n) > 1]}:</b> {', '.join(n)}" if n else ""


def people(rows):
    """[(row, [its rows])]: a student with two results is named once."""
    d = {}
    for r in rows:
        d.setdefault((r["n"], r["c"]), []).append(r)
    return list(d.values())


def text(pp, i):
    if len(pp) == 1:
        r = pp[0][0]; body = [P1[i].format(n=name(r, i), c=_e(r["c"] or ""))]
        for x in pp[0]:
            body.append("<br>".join(y for y in (f"<b>{RES[i]}:</b> {up(label(x, i))}", teachers(x, i)) if y))
        return "\n\n".join(body + [END1[i]])
    body = [PN[i]]
    for rs in pp:
        body.append("<br>".join([f'<b>{name(rs[0], i)}</b> ({_e(rs[0]["c"] or "")})'] + [z for x in rs for z in (up(label(x, i)), teachers(x, i)) if z]))
    return "\n\n".join(body + [ENDN[i]])


def _page(r):
    """(address of the student's page, slug) when exactly one pupil has this name now."""
    import classpg as CP
    s = [k for k, x in CP.STU.items() if " ".join(x["n"].split()[:2]).lower() == " ".join(r["n"].split()[:2]).lower()]
    return (s[0], s[0].rstrip("/").split("/")[-1]) if len(s) == 1 else (None, None)


def _photo(r):
    from PIL import Image
    import classpg as CP
    sub, s = _page(r)
    if not s:
        return None
    try:
        p = CP.PHOTOS.get(s)
        if p:
            rq = urllib.request.Request(p["s"], headers={"User-Agent": "kegeyliqm-build"})
            with urllib.request.urlopen(rq, timeout=20) as h:
                im = Image.open(io.BytesIO(h.read())).convert("RGB")
        else:
            f = os.path.join(B.ROOT, "photos", "students", s + ".jpg")
            if not os.path.exists(f):
                return None
            im = Image.open(f).convert("RGB")
        q = min(im.size); x = (im.width - q) // 2
        return im.crop((x, 0, x + q, q))
    except Exception as e:
        print("certificate posts: photo left out:", s, repr(e)[:80])
        return None


def picture(pp, day):
    from PIL import ImageDraw, ImageFont
    rel = f"news/auto/{day}-sertifikat.jpg"; seed = "cert" + day
    F = lambda f, z: ImageFont.truetype(os.path.join(B.ROOT, "files", "fonts", "fira-anton", f"FiraSans-{f}.ttf"), z)
    ini = lambda r: "".join(w[0] for w in reversed(r["n"].split()[:2]))
    def fit(d, t, f, z, w):
        while z > 18 and d.textlength(t, font=F(f, z)) > w:
            z -= 2
        return F(f, z)
    if len(pp) == 1:
        cx, cy, R = 1160, 450, 264; r = pp[0][0]
        im = B.scene(seed, lambda x, y: (x - cx) ** 2 + (y - cy) ** 2 < 340 ** 2 or (90 < x < 830 and 180 < y < 780), (cx, cy)); B.medal(im, cx, cy, R, _photo(r), ini(r))
        d = ImageDraw.Draw(im); d.text((120, 290), "Qutlıqlaymız!", font=F("Bold", 78), fill="#ffd166", anchor="ls"); y = 410
        for x in pp[0][:3]:
            t = short(x); f = fit(d, t, "Bold", 104 if len(pp[0]) == 1 else 72, 640); d.text((120, y), t, font=f, fill="#ffffff", anchor="ls"); y += int(f.size * 1.08)
        y = max(y, 490) + 20
        for t in reversed(r["n"].split()[:2]):
            d.text((120, y), t, font=F("Bold", 50), fill="#ffffff", anchor="ls"); y += 58
        d.text((120, y - 4), f'{r["c"] or ""} klass', font=F("Regular", 33), fill="#cfe0ff", anchor="ls")
    else:
        show = pp[:MANY]; n = len(show); per = n if n <= 3 else (n + 1) // 2; rows = -(-n // per)
        im = B.scene(seed, lambda x, y: (100 < y < 850 and 60 < x < 1540) or (500 < x < 1100 and y < 200)); d = ImageDraw.Draw(im)
        d.text((800, 118), "Qutlıqlaymız!", font=F("Bold", 78), fill="#ffd166", anchor="mm")
        R = 150 if rows == 1 else 92; h = 660 if rows == 1 else 345; w = 1440 // per
        for k, rs in enumerate(show):
            row, col = divmod(k, per); inrow = min(per, n - row * per); cx = 800 + int((col - (inrow - 1) / 2) * w); y0 = 200 + row * h + (60 if rows == 1 else 0); r = rs[0]
            B.medal(im, cx, y0 + R, R, _photo(r), ini(r)); d = ImageDraw.Draw(im); y = y0 + 2 * R + (62 if rows == 1 else 46)
            t = " ".join(reversed(r["n"].split()[:2])); d.text((cx, y), t, font=fit(d, t, "Bold", 38 if rows == 1 else 32, w - 24), fill="#ffffff", anchor="ms")
            t = ", ".join(short(x) for x in rs); y += 50 if rows == 1 else 40; d.text((cx, y), t, font=fit(d, t, "Bold", 40 if rows == 1 else 32, w - 24), fill="#ffd166", anchor="ms")
        if len(pp) > MANY:
            d.text((1540, 868), f"+{len(pp) - MANY}", font=F("Bold", 40), fill="#ffffff", anchor="rs")
    out = os.path.join(B.ROOT, "photos", rel); os.makedirs(os.path.dirname(out), exist_ok=True); im.save(out, "JPEG", quality=88, optimize=True, progressive=True)
    return rel


def entries():
    """One post for every Monday with results. One failing post never stops the build."""
    rows = _rows(); out = []; days = {}
    for r in rows:
        days.setdefault(r["d"], []).append(r)
    for day, rs in sorted(days.items()):
        try:
            if _dt.date.fromisoformat(day) > B.today():
                continue
            pp = people(rs); one = len(pp) == 1; page = _page(rs[0])[0] if one else None
            title = tuple(T1[i].format(n=name(rs[0], i), h=up(label(rs[0], i)) if len(rs) == 1 else "").strip() if one else TN[i].format(k=len(pp)) for i in range(4))
            out.append(dict(date=day, tag="result", slug=f"{day}-certificates", photo=picture(pp, day), focus="50% 50%", link=page or "certificates/", link_t=LINK[0 if page else 1],
                            title=title, text=tuple(text(pp, i) for i in range(4)), auto=KIND))
        except Exception as e:
            print(f"certificate post left out: {day}: {e!r}")
    os.makedirs(os.path.join(B.ROOT, "portal", "data"), exist_ok=True)
    with open(os.path.join(B.ROOT, *COPY.split("/")), "w", encoding="utf-8") as f:   # spare copy for a build without the portal: the same facts as the posts
        json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))
    return out
