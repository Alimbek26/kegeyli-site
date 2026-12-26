# Automatic birthday posts on the News page. The nightly build (00:05 Tashkent) adds a post in 4 languages for every
# teacher whose birthday has come, with a picture drawn here from the teacher's own photo. Nothing is typed by hand:
# dates from birthdays.BDAY, facts from teachers.py, profiles.py and experience.py (only what the profile page shows).
# - A post stays on the site: every build makes all posts from FROM until today again, so its address never changes.
# - A post written by hand for the same teacher and day (its `link` is the profile) is used instead of the automatic one.
# - The name never gets a case ending, so the sentences are right for every teacher. No age or birth year.
# - Pictures are drawn at build time into photos/news/auto/ (not in git).
# - Switches: portal → Control panel → Automatic posts (portal/sql/202-auto-posts.sql, all posts or one teacher). The state at the start of the
#   birthday decides, so a later change never touches an older post. Portal not reached: the copy on the live site; neither: no automatic posts.
# - write_panel() (end of build.py) makes portal/data/auto-posts.json + small previews for that tab.
# Try another day: KQ_TODAY=2027-01-12 python3 _src/build.py   ·   Off: ON = False
import datetime as _dt, json, math, os, random, time, unicodedata, urllib.error, urllib.request
import birthdays as BD
import experience as EX
import tprofile as TP
from profiles import PROFILES, UNI
from teachers import TEACHERS

ON = True
KIND = "teacher_bday"
PANEL = "portal/data/auto-posts.json"
FROM = "2026-12-27"   # earlier birthday posts were written by hand
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ("kaa", "en", "uz", "ru")

# Karakalpak spelling with all signs, where the automatic one is not exact: (first name, surname)
KAA = {"Қарлибаева Гулшахра": ("Gúlshexra", "Qarlıbaeva"), "Жарилқасинов Айназар": ("Aynazar", "Jarılqasınov")}

JOB = {  # subject -> "… teacher" in 4 languages (small first letter: it stands inside a sentence)
 "math": ("matematika muǵallimi", "mathematics teacher", "matematika o‘qituvchisi", "учитель математики"),
 "eng": ("inglis tili muǵallimi", "English teacher", "ingliz tili o‘qituvchisi", "учитель английского языка"),
 "phys": ("fizika muǵallimi", "physics teacher", "fizika o‘qituvchisi", "учитель физики"),
 "chem": ("ximiya muǵallimi", "chemistry teacher", "kimyo o‘qituvchisi", "учитель химии"),
 "bio": ("biologiya muǵallimi", "biology teacher", "biologiya o‘qituvchisi", "учитель биологии"),
 "inf": ("informatika muǵallimi", "computer science teacher", "informatika o‘qituvchisi", "учитель информатики"),
 "rob": ("robototexnika muǵallimi", "robotics teacher", "robototexnika o‘qituvchisi", "учитель робототехники"),
 "kaa": ("qaraqalpaq tili hám ádebiyatı muǵallimi", "Karakalpak language and literature teacher", "qoraqalpoq tili va adabiyoti o‘qituvchisi", "учитель каракалпакского языка и литературы"),
 "uzb": ("ózbek tili muǵallimi", "Uzbek language teacher", "o‘zbek tili o‘qituvchisi", "учитель узбекского языка"),
 "rus": ("rus tili muǵallimi", "Russian language teacher", "rus tili o‘qituvchisi", "учитель русского языка"),
 "hist": ("tariyx muǵallimi", "history teacher", "tarix o‘qituvchisi", "учитель истории"),
 "geo": ("geografiya muǵallimi", "geography teacher", "geografiya o‘qituvchisi", "учитель географии"),
 "art": ("súwretlew óneri muǵallimi", "art teacher", "tasviriy san’at o‘qituvchisi", "учитель изобразительного искусства"),
 "pe": ("dene tárbiyası muǵallimi", "physical education teacher", "jismoniy tarbiya o‘qituvchisi", "учитель физической культуры"),
 "cqt": ("shaqırıwǵa shekemgi baslanǵısh tayarlıq muǵallimi", "pre-conscription training teacher", "chaqiruvga qadar boshlang‘ich tayyorgarlik o‘qituvchisi", "учитель допризывной подготовки"),
 "tarb": ("tárbiya páni muǵallimi", "character education teacher", "tarbiya fani o‘qituvchisi", "учитель предмета «Воспитание»"),
}
def job_of(sub):   # a subject typed in the portal (sitestaff.html): its name with the same word
    from teachers import SUBJECTS
    v = SUBJECTS[sub]; return JOB.get(sub) or (f"{v['kaa'].lower()} muǵallimi", f"{v['en']} teacher", f"{v['uz'].lower()} o‘qituvchisi", f"учитель предмета «{v['ru']}»")
CAT = {"high": ("joqarı kategoriyalı ", "highest-category ", "oliy toifali ", " высшей категории"),
       "first": ("birinshi kategoriyalı ", "first-category ", "birinchi toifali ", " первой категории"),
       "second": ("ekinshi kategoriyalı ", "second-category ", "ikkinchi toifali ", " второй категории"),
       "spec": ("", "", "", "")}
TITLE = ("Tuwılǵan kúnińiz qutlı bolsın, {n}!", "Happy birthday, {n}!", "Tug‘ilgan kuningiz muborak, {n}!", "С днём рождения, {n}!")
P1 = ("Búgin, {d} kúni mektebimizdiń {j} {n} tuwılǵan kúnin belgilemekte! 🎂",
      "Today, {d}, {n}, our {j}, celebrates a birthday! 🎂",
      "Bugun, {d} kuni maktabimizning {j} {n} tug‘ilgan kunini nishonlamoqda! 🎂",
      "Сегодня, {d}, свой день рождения отмечает {n}, {j} нашей школы! 🎂")
F_EDU = ("Bilimi", "Education", "Ma’lumoti", "Образование")
F_WORK = ("Muǵallimshilik jumısında", "Teaching", "O‘qituvchilik faoliyatida", "Педагогический стаж")
F_HERE = ("Mektebimizde", "At our school", "Maktabimizda", "В нашей школе")
F_ACH = ("Jetiskenlikleri", "Achievements", "Yutuqlari", "Достижения")
SINCE = ("{y}-jıldan beri", "since {y}", "{y}-yildan beri", "с {y} года")
P3 = ("Mektep jámáátı atınan ustazımızdı shın júrekten qutlıqlaymız! Sizge bekkem densawlıq, shańaraǵıńızǵa baxıt, jumısıńızda jańa tabıslar hám talantlı oqıwshılar tileymiz! 🎉",
      "On behalf of the whole school, warm congratulations to our teacher! We wish you good health, happiness for your family, new successes in your work and many talented students! 🎉",
      "Maktab jamoasi nomidan ustozimizni chin qalbdan tabriklaymiz! Sizga mustahkam sog‘lik, oilangizga baxt, ishingizda yangi yutuqlar va iqtidorli o‘quvchilar tilaymiz! 🎉",
      "От имени всего коллектива школы сердечно поздравляем нашего учителя! Желаем крепкого здоровья, счастья вашей семье, новых успехов в работе и талантливых учеников! 🎉")
LINK_T = ("Muǵallim profili", "Teacher’s profile", "O‘qituvchi profili", "Профиль учителя")


def today():
    t = os.environ.get("KQ_TODAY")
    return _dt.date.fromisoformat(t) if t else (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(hours=5)).date()


def _rules():
    """The switches of the control panel, oldest first; None = could not be read anywhere."""
    f = os.environ.get("KQ_AUTO_FILE")   # a saved answer, for tests
    if f:
        with open(f, encoding="utf-8") as h:
            return json.load(h)
    url, key = BD.SB; err = None
    for n in range(3):
        try:
            rq = urllib.request.Request(url + "/rest/v1/rpc/auto_post_rules", data=b"{}", method="POST",
                                        headers={"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"})
            with urllib.request.urlopen(rq, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:   # sql/202 was not run yet: everything is on
                return []
            err = e
        except Exception as e:
            err = e
        time.sleep(2 * n)
    print("birthday posts: portal not reached, using the copy on the live site:", err)
    try:
        with urllib.request.urlopen("https://kegeyliqm.uz/" + PANEL, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))["rules"]
    except Exception as e:
        print("birthday posts: no switches found, automatic posts are left out of this build:", e)
        return None


RULES = None


def allowed(slug, day, rules):
    """On at the start of that day (Tashkent), for all posts and for this teacher?"""
    t0 = _dt.datetime(day.year, day.month, day.day, tzinfo=_dt.timezone(_dt.timedelta(hours=5)))
    on = {"": True, slug: True}
    for r in rules:
        if r["k"] == KIND and r["w"] in on and _dt.datetime.fromisoformat(r["at"]) < t0:
            on[r["w"]] = r["on"]
    return all(on.values())


def ascii_name(x):
    return unicodedata.normalize("NFKD", x.replace("ı", "i")).encode("ascii", "ignore").decode()


def names(j):
    """(first name, surname) in Karakalpak, English, Uzbek and Russian."""
    cy = TEACHERS[j][0]
    s, f = TP.name(j, "kaa").split()[:2]
    rs, rf = TP.name(j, "ru").translate(str.maketrans("ҚқҒғҲҳЎў", "КкГгХхУу")).split()[:2]
    plain = ascii_name
    uz = lambda x: "".join("g‘" if c == "ǵ" else "G‘" if c == "Ǵ" else plain(c) or c for c in x)
    return KAA.get(cy, (f, s)), (plain(f), plain(s)), (uz(f), uz(s)), (rf, rs)


def text(j, i, day):
    cy, sub, cat = TEACHERS[j]
    n = " ".join(names(j)[i]); p = PROFILES[j]
    job = job_of(sub)[i] + CAT[cat][i] if i == 3 else CAT[cat][i] + job_of(sub)[i]
    facts = []
    if p["edu"]:
        facts.append((F_EDU[i], ", ".join(f"{UNI[u][i]} ({y})" for y, u, _ in p["edu"])))
    began, here = EX.EXP.get(cy, (None, None)); here = here[0] if here else p.get("since")
    if began and (not here or began < here):
        facts.append((F_WORK[i], SINCE[i].format(y=began)))
    if here:
        facts.append((F_HERE[i], SINCE[i].format(y=here)))
    if p["ach"]:
        facts.append((F_ACH[i], "; ".join(a[i] for a in p["ach"][:3])))
    ps = [P1[i].format(d=BD.fmt((day.month, day.day), LANGS[i]), j=job, n=n)]
    if facts:
        ps.append("<br>".join(f"<b>{a}:</b> {b}" for a, b in facts))
    return "\n\n".join(ps + [P3[i]])


def scene(seed, clear, ring=None):
    """Blue background 1600×900 with confetti (not where clear(x, y)) and, round `ring`, two orbits. Also used by certpost.py."""
    from PIL import Image, ImageDraw
    rnd = random.Random(seed); W, H, S = 1600, 900, 2; cx, cy = ring or (800, 380)
    cols = ["#ffd166", "#ff6b6b", "#4cc9f0", "#7ae0b0", "#ffffff"]
    g = Image.radial_gradient("L").resize((2600, 2000)); lay = Image.new("L", (W, H), 255)
    lay.paste(g.crop((1300 - cx, 1000 - cy, 1300 - cx + W, 1000 - cy + H)))
    im = Image.composite(Image.new("RGB", (W, H), "#0b1d42"), Image.new("RGB", (W, H), "#28559b"), lay)
    # drawn twice as large and made smaller for smooth edges
    top = Image.new("RGBA", (W * S, H * S), (11, 29, 66, 0)); d = ImageDraw.Draw(top)
    rx, ry = 400, 150
    for ang, dots in ((-28, ((3.5, cols[2], 17), (.25, cols[1], 14))), (32, ((2.9, cols[3], 15), (6.1, cols[0], 18)))) if ring else ():
        a = math.radians(ang)
        pt = lambda t: (cx + rx * math.cos(t) * math.cos(a) - ry * math.sin(t) * math.sin(a), cy + rx * math.cos(t) * math.sin(a) + ry * math.sin(t) * math.cos(a))
        d.line([(x * S, y * S) for x, y in (pt(k * math.pi / 180) for k in range(361))], fill="#ffd1668c", width=3 * S, joint="curve")
        for t, c, r in dots:
            x, y = pt(t)
            d.ellipse([(x - r - 9) * S, (y - r - 9) * S, (x + r + 9) * S, (y + r + 9) * S], fill=c + "40")
            d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=c)
    k = 0
    while k < 95:
        x, y = rnd.randint(10, W - 10), rnd.randint(10, H - 10)
        if clear(x, y):
            continue
        k += 1; c = rnd.choice(cols) + "d9"
        if rnd.random() < .6:
            a, w = rnd.random() * math.pi, rnd.randint(5, 10); ca, sa = math.cos(a), math.sin(a)
            d.polygon([((x + u * ca - v * sa) * S, (y + u * sa + v * ca) * S) for u, v in ((-w, -3.5), (w, -3.5), (w, 3.5), (-w, 3.5))], fill=c)
        else:
            r = rnd.randint(3, 6); d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=c)
    top = top.resize((W, H), Image.LANCZOS); im.paste(top, (0, 0), top)
    return im


def medal(im, cx, cy, R, photo, ini):
    """A round photo (square PIL picture) or initials in a gold ring with a soft shadow."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).ellipse([cx - R, cy - R + R // 11, cx + R, cy + R + R // 11], fill=120)
    im.paste("#000000", (0, 0), sh.filter(ImageFilter.GaussianBlur(max(6, R // 10))))
    def disc(r, fill, alpha=255):
        m = Image.new("L", (r * 4, r * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, r * 4 - 1, r * 4 - 1], fill=alpha)
        im.paste(fill if isinstance(fill, Image.Image) else Image.new("RGB", (r * 2, r * 2), fill), (cx - r, cy - r), m.resize((r * 2, r * 2), Image.LANCZOS))
    disc(R + max(6, R * 20 // 264), "#ffffff", 31); disc(R + max(3, R * 6 // 264), "#ffd166")
    if photo:
        disc(R, photo.resize((R * 2, R * 2), Image.LANCZOS))
    else:
        disc(R, "#3b6db8")
        ImageDraw.Draw(im).text((cx, cy), ini, font=ImageFont.truetype(os.path.join(ROOT, "files", "fonts", "fira-anton", "FiraSans-Bold.ttf"), R * 200 // 264), fill="#ffffff", anchor="mm")


def picture(j, day, small=None):
    """The festive picture (1600×900): the teacher's photo in a gold ring, greeting in Karakalpak. Returns its address under photos/.
    small = file for a 640 px preview instead."""
    s = TP.slug(TEACHERS[j][0]); rel = f"news/auto/{day.isoformat()}-{s}.jpg"
    from PIL import Image, ImageDraw, ImageFont
    cx, cy, R = 1160, 450, 264; W, H = 1600, 900
    im = scene(s, ring=(cx, cy), clear=lambda x, y: math.hypot(x - cx, y - cy) < 340 or (90 < x < 830 and 195 < y < 800))
    font = lambda f, z: ImageFont.truetype(os.path.join(ROOT, "files", "fonts", "fira-anton", f"FiraSans-{f}.ttf"), z)
    first, sur = names(j)[0]
    src = next((f for f in (f"{s}-p.jpg", f"{s}.jpg") if os.path.exists(os.path.join(ROOT, "photos", "teachers", f))), None)
    ph = None
    if src:
        with Image.open(os.path.join(ROOT, "photos", "teachers", src)) as f0:
            f0 = f0.convert("RGB"); q = int(min(f0.size) * .93); x0 = (f0.width - q) // 2; y0 = int((f0.height - q) * .24)
            ph = f0.crop((x0, y0, x0 + q, y0 + q))
    medal(im, cx, cy, R, ph, first[0] + sur[0])
    d = ImageDraw.Draw(im)
    y = 288
    for t in ("Tuwılǵan", "kúnińiz", "qutlı bolsın!"):
        d.text((120, y), t, font=font("Bold", 84), fill="#ffd166", anchor="ls"); y += 89
    y += 23
    for t in (first, sur):
        d.text((120, y), t, font=font("Bold", 50), fill="#ffffff", anchor="ls"); y += 58
    job = job_of(TEACHERS[j][1])[0]; job = job[0].upper() + job[1:]; dd = BD.fmt((day.month, day.day), "kaa")
    f = font("Regular", 33); one = f"{job} · {dd}"
    lines = [one]
    if d.textlength(one, font=f) > 640:
        ws = job.split(); lines = []; cur = ""
        for w in ws:
            if cur and d.textlength(cur + " " + w, font=f) > 640:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lines += [cur, dd]
    for t in lines:
        d.text((120, y - 4), t, font=f, fill="#cfe0ff", anchor="ls"); y += 42
    if small:
        os.makedirs(os.path.dirname(small), exist_ok=True); im.resize((640, 360), Image.LANCZOS).save(small, "JPEG", quality=80, optimize=True)
        return small
    out = os.path.join(ROOT, "photos", rel); os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, "JPEG", quality=88, optimize=True, progressive=True)
    return rel


def entries(by_hand):
    """News entries for every teacher's birthday from FROM until today. One failing post never stops the build."""
    if not ON:
        return []
    global RULES
    RULES = _rules()
    if RULES is None:
        return []
    out = []; a, b = _dt.date.fromisoformat(FROM), today()
    have = {(n["date"], n.get("link", "").split("#")[0]) for n in by_hand}
    for j, t in enumerate(TEACHERS):
        bd = BD.BDAY.get(t[0])
        for y in range(a.year, b.year + 1) if bd else ():
            try:
                day = _dt.date(y, bd[0], bd[1]) if bd[:2] != (2, 29) or y % 4 == 0 else _dt.date(y, 2, 28)
                if not a <= day <= b or (day.isoformat(), TP.sub_of(j)) in have or not allowed(TP.slug(t[0]), day, RULES):
                    continue
                nm = [" ".join(x) for x in names(j)]
                title = tuple(TITLE[i].format(n=nm[i]) for i in range(4))
                out.append(dict(date=day.isoformat(), tag="announce", photo=picture(j, day), focus="50% 50%", link=TP.sub_of(j), link_t=LINK_T,
                                title=title, text=tuple(text(j, i, day) for i in range(4)), auto=KIND))
            except Exception as e:
                print(f"birthday post left out: {t[0]} {y}: {e!r}")
    return out


def write_panel(news, sub):
    """Data for the control panel tab: every teacher, the text and picture of the next post, the automatic posts made so far. No birth years."""
    b = today(); ppl = []; base = os.path.join(ROOT, "portal", "data")
    for j, t in enumerate(TEACHERS):
        s = TP.slug(t[0]); bd = BD.BDAY.get(t[0]); p = {"s": s, "n": " ".join(names(j)[0]), "j": list(job_of(t[1])), "ph": 0, "md": None}
        p["ph"] = int(os.path.exists(os.path.join(ROOT, "photos", "teachers", s + "-s.jpg")))
        if bd:
            try:
                day = _dt.date(b.year, bd[0], bd[1]) if bd[:2] != (2, 29) else _dt.date(b.year, 2, 28)
                if day < b:
                    day = day.replace(year=b.year + 1)
                p["md"] = f"{bd[0]:02d}-{bd[1]:02d}"
                p["t"] = [TITLE[i].format(n=" ".join(names(j)[i])) for i in range(4)]
                p["x"] = [text(j, i, day) for i in range(4)]
                picture(j, day, os.path.join(base, "auto", s + ".jpg"))
                p["pic"] = 1
            except Exception as e:
                print(f"birthday preview left out: {t[0]}: {e!r}")
        ppl.append(p)
    posts = [{"d": n["date"], "k": n["auto"], "s": n["link"].split("/")[1] if n["auto"] == KIND else "", "n": n["title"][0], "u": "/" + sub(n)} for n in news if n.get("auto")]
    os.makedirs(base, exist_ok=True)
    with open(os.path.join(ROOT, *PANEL.split("/")), "w", encoding="utf-8") as f:
        json.dump({"made": b.isoformat(), "from": FROM, "on": ON, "people": ppl, "posts": sorted(posts, key=lambda x: x["d"], reverse=True), "rules": RULES or []}, f, ensure_ascii=False, separators=(",", ":"))
