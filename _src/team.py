# "Team in numbers" page (teachers/team/), the "Meet our teacher" spotlight on the Teachers page,
# and the "In their own words" Q&A on teacher profiles. All figures are computed from teachers.py,
# profiles.py, experience.py, seminars.py and qa.py at build time — nothing to update by hand.
import datetime as _dt, html as _html, json
from teachers import TEACHERS, SUBJECTS, CATS, shown
from profiles import PROFILES, UNI
import experience as EXP
import seminars as SEM
import tprofile as TP
import qa as QA

SUB = "teachers/team/"
L = lambda a, b, c, d: (a, b, c, d)
esc = _html.escape
NAME = L("Kollektiv sanlarda", "Team in numbers", "Jamoa raqamlarda", "Коллектив в цифрах")
TAB = L("Sanlarda", "In numbers", "Raqamlarda", "В цифрах")
DESC = L("Kegeyli rayonı qánigelestirilgen mektebi muǵallimleri sanlarda: kategoriyalar, tájiriybe, bilim, malaka asırıw hám {a} jetiskenlik.",
         "Kegeyli District Specialized School’s teachers in numbers: categories, experience, education, training and {a} achievements.",
         "Kegeyli tumani ixtisoslashtirilgan maktabi o‘qituvchilari raqamlarda: toifalar, tajriba, ma’lumot, malaka oshirish va {a} ta yutuq.",
         "Учителя Кегейлийской специализированной школы в цифрах: категории, стаж, образование, повышение квалификации и {a} достижений.")
T = {
 "lead": L("Barlıq kórsetkishler muǵallimlerdiń profillerinen avtomat túrde esaplanadı. Qálegen baǵanaǵa basıń — sol toparǵa kiretuǵın muǵallimlerdi kóresiz.",
           "Every figure is calculated from the teachers’ profiles. Tap any bar to see the teachers behind it.",
           "Barcha ko‘rsatkichlar o‘qituvchilar profillaridan avtomatik hisoblanadi. Istalgan ustunni bosing — shu guruhdagi o‘qituvchilarni ko‘rasiz.",
           "Все цифры рассчитаны по профилям учителей. Нажмите на любую полосу — увидите учителей этой группы."),
 "k_total": L("muǵallim", "teachers", "nafar o‘qituvchi", "учителя"),
 "k_exp": L("jıl ortasha tájiriybe", "years’ average experience", "yil o‘rtacha tajriba", "лет — средний стаж"),
 "k_ma": L("magistr yamasa PhD", "master’s or PhD", "magistr yoki PhD", "магистров и PhD"),
 "k_ach": L("jetiskenlik", "achievements", "ta yutuq", "достижений"),
 "k_train": L("2025–2026-jılları malaka asırdı", "trained in 2025–2026", "2025–2026-yillarda malaka oshirgan", "повысили квалификацию в 2025–2026"),
 "k_sem": L("seminar ótkerildi", "seminars held", "ta seminar o‘tkazildi", "семинаров проведено"),
 "of": L("{n} muǵallim maǵlıwmatı boyınsha", "based on {n} teachers", "{n} nafar o‘qituvchi ma’lumoti bo‘yicha", "по данным {n} учителей"),
 "c_cat": L("Kvalifikaciya kategoriyaları", "Qualification categories", "Malaka toifalari", "Квалификационные категории"),
 "c_cat_p": L("Mámleketlik attestaciya nátiyjesi", "From the state attestation", "Davlat attestatsiyasi natijasi", "По итогам государственной аттестации"),
 "c_exp": L("Pedagogikalıq tájiriybe", "Teaching experience", "Pedagogik tajriba", "Педагогический стаж"),
 "c_subj": L("Pánler boyınsha", "By subject", "Fanlar bo‘yicha", "По предметам"),
 "c_edu": L("Bilimi", "Education", "Ma’lumoti", "Образование"),
 "c_uni": L("Pitkergen joqarı oqıw orınları", "Universities they graduated from", "Bitirgan oliy ta’lim muassasalari", "Оконченные вузы"),
 "c_train": L("Sońǵı malaka asırıw jılı", "Latest professional development", "So‘nggi malaka oshirish yili", "Последнее повышение квалификации"),
 "c_ach": L("Jetiskenlikler túrleri", "Achievements by kind", "Yutuqlar turlari", "Достижения по видам"),
 "ba": L("Bakalavr", "Bachelor’s", "Bakalavr", "Бакалавр"), "ma": L("Magistr", "Master’s", "Magistr", "Магистр"), "phd": L("PhD", "PhD", "PhD", "PhD"),
 "nodata": L("Maǵlıwmat joq", "No data yet", "Ma’lumot yo‘q", "Нет данных"),
 "yrs": [L("2 jılǵa shekem", "Up to 2 years", "2 yilgacha", "До 2 лет"), L("3–5 jıl", "3–5 years", "3–5 yil", "3–5 лет"), L("6–10 jıl", "6–10 years", "6–10 yil", "6–10 лет"),
         L("11–20 jıl", "11–20 years", "11–20 yil", "11–20 лет"), L("20 jıldan artıq", "Over 20 years", "20 yildan ortiq", "Более 20 лет")],
 "pick": L("Baǵananı tańlań", "Pick a bar", "Ustunni tanlang", "Выберите полосу"),
 "close": L("Jabıw", "Close", "Yopish", "Закрыть"),
 "hall_h": L("Jetiskenlikler zalı", "Hall of achievements", "Yutuqlar zali", "Зал достижений"),
 "hall_p": L("Muǵallimlerimizdiń {n} jetiskenligi — sertifikatlardan ilimiy maqalalar hám mámleketlik sıylıqlarǵa shekem.",
             "{n} achievements of our teachers — from certificates to research articles and state awards.",
             "O‘qituvchilarimizning {n} ta yutug‘i — sertifikatlardan ilmiy maqolalar va davlat mukofotlarigacha.",
             "{n} достижений наших учителей — от сертификатов до научных статей и государственных наград."),
 "all": L("Barlıǵı", "All", "Barchasi", "Все"),
 "search": L("Muǵallim yamasa jetiskenlik boyınsha izlew", "Search by teacher or achievement", "O‘qituvchi yoki yutuq bo‘yicha qidirish", "Поиск по учителю или достижению"),
 "none": L("Hesh nárse tabılmadı.", "Nothing found.", "Hech narsa topilmadi.", "Ничего не найдено."),
 "back": L("Barlıq muǵallimler", "All teachers", "Barcha o‘qituvchilar", "Все учителя"),
 "more": L("Kollektiv sanlarda", "See the team in numbers", "Jamoa raqamlarda", "Коллектив в цифрах"),
 # spotlight
 "sp_h": L("Muǵallimimiz benen tanısıń", "Meet our teacher", "O‘qituvchimiz bilan tanishing", "Знакомьтесь: наш учитель"),
 "sp_week": L("Hápte muǵallimi", "Teacher of the week", "Hafta o‘qituvchisi", "Учитель недели"),
 "sp_prev": L("Aldınǵı", "Previous", "Oldingi", "Предыдущий"), "sp_next": L("Keyingi", "Next", "Keyingi", "Следующий"),
 "sp_exp": L("{n} jıl tájiriybe", "{n} years’ experience", "{n} yil tajriba", "стаж {n} {w}"),
 "sp_new": L("Jas qánige", "New teacher", "Yosh mutaxassis", "Молодой специалист"),
 "sp_open": L("Profilin ashıw", "Open profile", "Profilini ochish", "Открыть профиль"),
 "sp_ach": L("jetiskenlik", "achievements", "ta yutuq", "достиж."),
}

# ---------- achievement kinds (decided from the English text) ----------
KINDS = {
 "student": (L("Oqıwshılar tabısı", "Students’ successes", "O‘quvchilar muvaffaqiyati", "Успехи учеников"), "#2f8f5b",
             '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0zM17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>'),
 "award": (L("Sıylıqlar hám tanıw", "Awards & recognition", "Mukofotlar va e’tirof", "Награды и признание"), "#d4a017",
           '<circle cx="12" cy="15" r="6"/><path d="M8.500 10.200L5 3h4l3 6 3-6h4l-3.500 7.200"/>'),
 "research": (L("Ilimiy jumıslar", "Research & publications", "Ilmiy ishlar", "Научные работы"), "#7c3aed",
              '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 21V5M9 7h6M9 11h6"/>'),
 "intl": (L("Xalıqaralıq tájiriybe", "International experience", "Xalqaro tajriba", "Международный опыт"), "#0b7a8f",
          '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>'),
 "cert": (L("Sertifikatlar", "Certificates", "Sertifikatlar", "Сертификаты"), "#2a7fd1",
          '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M7 9h10M7 12h6"/><circle cx="16" cy="17" r="3"/>'),
}
def kind(en):
    s = en.lower()
    if "student" in s:
        return "student"
    if any(w in s for w in ("article", "phd", "journal", "copyright", "software", "research", "scopus", "proceedings", "editor", "manual")):
        return "research"
    if any(w in s for w in ("badge", "medal", "honorary", "gratitude", "excellence", "place", "diploma", "prize", "best practice", "scholarship holder",
                            "president", "olympiad")):
        return "award"
    if any(w in s for w in ("exchange", "university of", "webster", "festival", "conference", "british council", "american councils", "slovak")):
        return "intl"
    return "cert"


# ---------- helpers ----------
def exptxt(n, i):
    if n is None:
        return ""
    if n <= 1:
        return T["sp_new"][i] if n == 0 else T["sp_exp"][i].replace("years’", "year’s").format(n=1, w="год")
    w = "год" if n % 10 == 1 and n % 100 != 11 else "года" if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else "лет"
    return T["sp_exp"][i].format(n=n, w=w)

def _year():
    return _dt.date.today().year

def _exp(j):
    e = EXP.EXP.get(TEACHERS[j][0])
    return None if not e else max(_year() - e[0], 0)

def _chip(j, lang, h, up, extra=""):
    nm = shown(TEACHERS[j][0], lang); ini = "".join(w[0] for w in nm.split()[:2])
    return (f'<a class="tmp" href="{h(TP.sub_of(j))}" style="--ac:{TP.CATCOL.get(TEACHERS[j][2], "#5b6472")}"><span class="tmav">{TP.small(TEACHERS[j][0], up, "", ini)}</span>'
            f'<span><b>{esc(nm)}</b><small>{SUBJECTS[TEACHERS[j][1]][lang]}{extra}</small></span></a>')

def _bars(key, title, sub, rows, lang, h, up, total=None, stacked=False):
    """rows: [(label, colour, [teacher indexes] or None, count)] -> a card with clickable bars and a drill-down panel."""
    i = ("kaa", "en", "uz", "ru").index(lang)
    mx = max([r[3] for r in rows] + [1]); tot = total or sum(r[3] for r in rows) or 1
    panels = ""; out = ""
    if stacked:
        segs = ""; leg = ""
        for k, (lab, col, js, n) in enumerate(rows):
            if not n:
                continue
            pid = f"{key}-{k}"
            segs += (f'<button type="button" class="tmseg" data-p="{pid}" style="--ac:{col};flex:{n}" aria-pressed="false" title="{esc(lab)}: {n}">'
                     f'<span>{n}</span></button>')
            leg += f'<button type="button" class="tmleg" data-p="{pid}" style="--ac:{col}" aria-pressed="false"><i></i>{esc(lab)} <b>{n}</b> <small>{round(100 * n / tot)}%</small></button>'
            panels += f'<div class="tmpanel" data-p="{pid}" hidden><h4 style="--ac:{col}">{esc(lab)} <em>{n}</em></h4><div class="tmps">' + "".join(_chip(j, lang, h, up) for j in js) + '</div></div>'
        out = f'<div class="tmstack">{segs}</div><div class="tmlegs">{leg}</div>'
    else:
        for k, (lab, col, js, n) in enumerate(rows):
            pid = f"{key}-{k}"
            dis = "" if js else " disabled"
            out += (f'<button type="button" class="tmbar" data-p="{pid}" style="--ac:{col};--w:{max(n / mx * 100, 2 if n else 0):.1f}%" aria-pressed="false"{dis}>'
                    f'<span class="tml">{esc(lab)}</span><span class="tmt"><i></i></span><b>{n}</b></button>')
            if js:
                extra = (lambda j: "") if key != "exp" else (lambda j: f' · {exptxt(_exp(j), i)}')
                panels += (f'<div class="tmpanel" data-p="{pid}" hidden><h4 style="--ac:{col}">{esc(lab)} <em>{n}</em></h4><div class="tmps">'
                           + "".join(_chip(j, lang, h, up, extra(j)) for j in js) + '</div></div>')
        out = f'<div class="tmbars">{out}</div>'
    return (f'<section class="tmcard" id="tm-{key}"><header><h3>{esc(title)}</h3>' + (f'<p>{esc(sub)}</p>' if sub else "") + f'</header>{out}{panels}</section>')


def stats():
    n = len(TEACHERS)
    exps = [e for e in (_exp(j) for j in range(n)) if e is not None]
    ma = sum(1 for p in PROFILES if any(d == "ma" for _, _, d in p["edu"]) or any("PhD" in a[1] for a in p["ach"]))
    ach = sum(len(p["ach"]) for p in PROFILES)
    tr = sum(1 for p in PROFILES if p.get("train") and int(p["train"]) >= 2025)
    held = SEM.counts()[0]
    return dict(n=n, exp=round(sum(exps) / len(exps), 1) if exps else 0, nexp=len(exps), ma=ma, ach=ach, train=tr, sem=held)


def body(lang, h, up):
    i = ("kaa", "en", "uz", "ru").index(lang); st = stats(); n = st["n"]
    ic = TP._svg
    kpis = [(n, T["k_total"][i], "#0b7a8f", TP.I_TEAM, ""), (st["exp"], T["k_exp"][i], "#7c3aed", TP.I_CLK, T["of"][i].format(n=st["nexp"])),
            (st["ma"], T["k_ma"][i], "#a3202c", TP.I_CAP, ""), (st["ach"], T["k_ach"][i], "#d4a017", TP.I_STAR, ""),
            (f'{round(100 * st["train"] / n)}%', T["k_train"][i], "#2f8f5b", TP.I_BOOK, f'{st["train"]} / {n}'), (st["sem"], T["k_sem"][i], "#2a7fd1", TP.I_GRID, "")]
    kp = '<div class="tmkpis">' + "".join(f'<div class="tmkpi" style="--ac:{c}"><span class="aci">{ic(p)}</span><b data-n="{v}">{v}</b><span>{l}</span>' + (f'<small>{s}</small>' if s else "") + '</div>'
                                          for v, l, c, p, s in kpis) + '</div>'
    # categories (stacked)
    cats = [(CATS[k][lang], TP.CATCOL[k], [j for j in range(n) if TEACHERS[j][2] == k]) for k in CATS]
    c1 = _bars("cat", T["c_cat"][i], T["c_cat_p"][i], [(a, b, c, len(c)) for a, b, c in cats], lang, h, up, total=n, stacked=True)
    # experience buckets
    bk = [(0, 2), (3, 5), (6, 10), (11, 20), (21, 99)]; cols = ["#9fd3c7", "#4fb3a9", "#0b7a8f", "#0b5f78", "#173f5f"]
    rows = []
    for k, (a, b) in enumerate(bk):
        js = sorted((j for j in range(n) if _exp(j) is not None and a <= _exp(j) <= b), key=lambda j: -_exp(j))
        rows.append((T["yrs"][k][i], cols[k], js, len(js)))
    nod = [j for j in range(n) if _exp(j) is None]
    rows.append((T["nodata"][i], "#c4c8d2", nod, len(nod)))
    c2 = _bars("exp", T["c_exp"][i], "", rows, lang, h, up)
    # subjects
    subj = sorted(((SUBJECTS[k][lang], SEM.SUBJ_COL.get(k, "#0b7a8f"), [j for j in range(n) if TEACHERS[j][1] == k]) for k in SUBJECTS), key=lambda r: -len(r[2]))
    c3 = _bars("subj", T["c_subj"][i], "", [(a, c, js, len(js)) for a, c, js in subj if js], lang, h, up)
    # education: highest degree + universities
    phd = [j for j in range(n) if any("PhD" in a[1] for a in PROFILES[j]["ach"])]
    mas = [j for j in range(n) if j not in phd and any(d == "ma" for _, _, d in PROFILES[j]["edu"])]
    bas = [j for j in range(n) if j not in phd and j not in mas]
    c4 = _bars("edu", T["c_edu"][i], "", [(T["phd"][i], "#a3202c", phd, len(phd)), (T["ma"][i], "#7c3aed", mas, len(mas)), (T["ba"][i], "#2a7fd1", bas, len(bas))],
               lang, h, up, total=n, stacked=True)
    unis = {}
    for j in range(n):
        for u in {u for _, u, _ in PROFILES[j]["edu"]}:
            unis.setdefault(u, []).append(j)
    c5 = _bars("uni", T["c_uni"][i], "", [(UNI[u][i], "#7c3aed", js, len(js)) for u, js in sorted(unis.items(), key=lambda kv: -len(kv[1]))], lang, h, up)
    # training years
    yrs = sorted({int(p["train"]) for p in PROFILES if p.get("train")}, reverse=True)
    rows = [(str(y), "#2f8f5b" if y >= _year() - 1 else "#8fb9a0", [j for j in range(n) if PROFILES[j].get("train") and int(PROFILES[j]["train"]) == y], 0) for y in yrs]
    rows = [(a, b, js, len(js)) for a, b, js, _ in rows]
    nt = [j for j in range(n) if not PROFILES[j].get("train")]
    rows.append((T["nodata"][i], "#c4c8d2", nt, len(nt)))
    c6 = _bars("train", T["c_train"][i], "", rows, lang, h, up)
    # achievements by kind
    items = [(kind(a[1]), j, a) for j in range(n) for a in PROFILES[j]["ach"]]
    krows = [(KINDS[k][0][i], KINDS[k][1], sorted({j for kk, j, _ in items if kk == k}), sum(1 for kk, _, _ in items if kk == k)) for k in KINDS]
    c7 = _bars("ach", T["c_ach"][i], "", [r for r in krows if r[3]], lang, h, up)
    grid = f'<div class="tmgrid">{c1}{c4}{c2}{c7}{c3}{c6}{c5}</div>'
    # hall of achievements
    chips = f'<button type="button" class="chip on" data-k="all">{T["all"][i]} <em>{len(items)}</em></button>' + "".join(
        f'<button type="button" class="chip" data-k="{k}" style="--ac:{v[1]}">{v[0][i]} <em>{sum(1 for kk, _, _ in items if kk == k)}</em></button>'
        for k, v in KINDS.items() if any(kk == k for kk, _, _ in items))
    order = list(KINDS)
    cards = ""
    for k, j, a in sorted(items, key=lambda x: (order.index(x[0]), TEACHERS[x[1]][1], shown(TEACHERS[x[1]][0], "en"))):
        nm = shown(TEACHERS[j][0], lang)
        cards += (f'<li class="tmach" data-k="{k}" data-q="{esc((a[i] + " " + nm + " " + SUBJECTS[TEACHERS[j][1]][lang]).lower())}" style="--ac:{KINDS[k][1]}">'
                  f'<span class="tmaci">{ic(KINDS[k][2], 20)}</span><p>{esc(a[i])}</p>{_chip(j, lang, h, up)}</li>')
    hall = (f'<section class="tmhall" id="hall"><h2>{T["hall_h"][i]}</h2><p>{T["hall_p"][i].format(n=len(items))}</p>'
            f'<div class="tbar"><input type="search" id="tmq" placeholder="{T["search"][i]}" aria-label="{T["search"][i]}"><div class="chips" role="group">{chips}</div></div>'
            f'<ul class="tmachs">{cards}</ul><p class="note" id="tmnone" hidden>{T["none"][i]}</p></section>')
    js = ("<script>(function(){"
          "document.querySelectorAll('.tmcard').forEach(function(c){var bs=c.querySelectorAll('[data-p]:not(.tmpanel)'),ps=c.querySelectorAll('.tmpanel');"
          "bs.forEach(function(b){b.addEventListener('click',function(){var id=b.dataset.p,on=b.getAttribute('aria-pressed')!=='true';"
          "bs.forEach(function(x){x.setAttribute('aria-pressed',on&&x.dataset.p===id)});ps.forEach(function(p){p.hidden=!(on&&p.dataset.p===id)})})})});"
          "var q=document.getElementById('tmq'),k='all',ls=document.querySelectorAll('.tmach'),no=document.getElementById('tmnone');"
          "function f(){var t=(q.value||'').toLowerCase().trim(),v=0;ls.forEach(function(l){var s=(k==='all'||l.dataset.k===k)&&(!t||l.dataset.q.indexOf(t)>-1);l.hidden=!s;if(s)v++});no.hidden=v>0}"
          "q.addEventListener('input',f);document.querySelectorAll('.tmhall .chip').forEach(function(c){c.addEventListener('click',function(){k=c.dataset.k;"
          "document.querySelectorAll('.tmhall .chip').forEach(function(x){x.classList.toggle('on',x===c)});f()})});"
          "if(location.hash.indexOf('#hall-')===0){var kk=location.hash.slice(6),cc=document.querySelector('.tmhall .chip[data-k=\"'+kk+'\"]');if(cc)cc.click()}"
          "})();</script>")
    return f'<p class="tmlead">{T["lead"][i]}</p>{kp}{grid}{hall}{js}'


# ---------- spotlight on the Teachers page ----------
def spotlight(lang, h, up):
    i = ("kaa", "en", "uz", "ru").index(lang)
    import os
    cands = [j for j in range(len(TEACHERS)) if os.path.exists(os.path.join(TP._PH, "teachers", TP.slug(TEACHERS[j][0]) + "-p.jpg"))
             and (PROFILES[j]["ach"] or QA.has(TEACHERS[j][0]))]
    if not cands:
        return ""
    cands.sort(key=lambda j: TP.slug(TEACHERS[j][0]))
    slides = ""
    for j in cands:
        cy, sk, ck = TEACHERS[j]; nm = shown(cy, lang); pr = PROFILES[j]; e = _exp(j)
        chips = (f'<span class="badge" style="background:{TP.CATCOL.get(ck, "#5b6472")};color:#fff">{CATS[ck][lang]}</span>' if ck else "") + \
                (f'<span class="spx">{exptxt(e, i)}</span>' if e is not None else "")
        quote = QA.quote(cy, i)
        achs = "".join(f'<li style="--ac:{KINDS[kind(a[1])][1]}">{TP._svg(KINDS[kind(a[1])][2], 16)}<span>{esc(a[i])}</span></li>' for a in pr["ach"][:3])
        slides += (f'<article class="spsl" hidden><a class="spph" href="{h(TP.sub_of(j))}"><img src="{up}photos/teachers/{TP.slug(cy)}-p.jpg" alt="{esc(nm)}" width="720" height="960" loading="lazy" decoding="async"></a>'
                   f'<div class="spbd"><small class="spk">{T["sp_week"][i]}</small><h3><a href="{h(TP.sub_of(j))}">{esc(nm)}</a></h3><p class="spsub">{SUBJECTS[sk][lang]}</p><div class="spch">{chips}</div>'
                   + '</div><div class="spft">'
                   + (f'<blockquote>“{esc(quote)}”</blockquote>' if quote else "")
                   + (f'<ul class="spach">{achs}</ul>' if achs and not quote else "")
                   + f'<a class="btn p" href="{h(TP.sub_of(j))}">{T["sp_open"][i]} →</a></div></article>')
    nav = (f'<div class="spnav"><button type="button" class="spb" data-d="-1" aria-label="{T["sp_prev"][i]}">‹</button><span class="spn"></span>'
           f'<button type="button" class="spb" data-d="1" aria-label="{T["sp_next"][i]}">›</button></div>')
    js = ("<script>(function(){var s=document.querySelectorAll('.spsl'),n=document.querySelector('.spn');if(!s.length)return;"
          "var w=Math.floor((Date.now()/864e5+3)/7),c=w%s.length;function show(k){c=(k+s.length)%s.length;s.forEach(function(x,i){x.hidden=i!==c});"
          "var im=s[c].querySelector('img');if(im)im.loading='eager';n.textContent=(c+1)+' / '+s.length}"
          "document.querySelectorAll('.spb').forEach(function(b){b.addEventListener('click',function(){show(c+ +b.dataset.d)})});show(c)})();</script>")
    return (f'<section class="spot"><div class="sphead"><h2>{T["sp_h"][i]}</h2>{nav}</div>{slides}'
            f'<p class="spmore"><a href="{h(SUB)}">{T["more"][i]} →</a></p></section>{js}')


CSS = """
.tmlead{color:var(--soft);font-size:16px;max-width:780px}
.tmkpis{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:14px;margin:18px 0 26px}
.tmkpi{position:relative;background:var(--card);border:1px solid var(--line);border-top:4px solid var(--ac);border-radius:18px;padding:16px 16px 14px;display:flex;flex-direction:column;gap:2px}
.tmkpi .aci{width:36px;height:36px;border-radius:10px;display:grid;place-items:center;color:var(--ac);background:color-mix(in srgb,var(--ac) 12%,transparent);margin-bottom:6px}
.tmkpi b{font-size:34px;line-height:1.05;color:var(--ac);font-weight:800}.tmkpi span{font-weight:600;font-size:14px}.tmkpi small{color:var(--soft);font-size:12px}
.tmgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;align-items:start}
.spsl[hidden],.tmach[hidden],.tmpanel[hidden]{display:none!important}
.tmcard{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:18px 18px 16px;min-width:0}
.tmcard header h3{margin:0;font-size:18px}.tmcard header p{margin:2px 0 0;color:var(--soft);font-size:13px}.tmcard header{margin-bottom:12px}
.tmbars{display:grid;gap:6px}
.tmbar{display:grid;grid-template-columns:minmax(90px,38%) 1fr 34px;align-items:center;gap:10px;width:100%;padding:6px 8px;border:1px solid transparent;border-radius:10px;background:none;color:var(--ink);font:inherit;text-align:left;cursor:pointer}
.tmbar:hover:not([disabled]){background:color-mix(in srgb,var(--ac) 8%,transparent)}.tmbar[disabled]{cursor:default}
.tmbar[aria-pressed=true]{border-color:var(--ac);background:color-mix(in srgb,var(--ac) 12%,transparent)}
.tml{font-size:13.5px;line-height:1.25}.tmt{height:14px;border-radius:7px;background:color-mix(in srgb,var(--ink) 6%,transparent);overflow:hidden}
.tmt i{display:block;height:100%;width:var(--w);background:var(--ac);border-radius:7px;transition:width .8s cubic-bezier(.2,.8,.2,1)}
.tmbar b{text-align:right;font-size:15px}
.tmstack{display:flex;height:46px;border-radius:12px;overflow:hidden;gap:3px}
.tmseg{border:0;background:var(--ac);color:#fff;font:800 15px Inter,sans-serif;cursor:pointer;min-width:34px;transition:filter .2s,transform .2s}
.tmseg:hover{filter:brightness(1.1)}.tmseg[aria-pressed=true]{box-shadow:inset 0 0 0 3px rgba(255,255,255,.85)}
.tmlegs{display:flex;flex-wrap:wrap;gap:6px 8px;margin-top:12px}
.tmleg{display:inline-flex;align-items:center;gap:7px;padding:6px 10px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:500 13px Inter,sans-serif;cursor:pointer}
.tmleg i{width:12px;height:12px;border-radius:4px;background:var(--ac)}.tmleg small{color:var(--soft)}.tmleg[aria-pressed=true]{border-color:var(--ac);background:color-mix(in srgb,var(--ac) 12%,transparent)}
.tmpanel{margin-top:14px;padding-top:12px;border-top:1px dashed var(--line);animation:tmIn .25s ease}
.tmpanel h4{margin:0 0 10px;font-size:14px;color:var(--ac)}.tmpanel h4 em{font-style:normal;background:var(--ac);color:#fff;border-radius:999px;padding:1px 8px;font-size:12px;margin-left:4px}
@keyframes tmIn{from{opacity:0;transform:translateY(-4px)}}
.tmps{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:8px}
.tmp{display:flex;align-items:center;gap:10px;padding:6px 10px 6px 6px;border-radius:12px;border:1px solid var(--line);text-decoration:none;color:var(--ink);background:var(--card);min-width:0}
.tmp:hover{border-color:var(--ac)}.tmp>span:last-child{min-width:0;display:flex;flex-direction:column}.tmp b{font-size:13.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.tmp small{color:var(--soft);font-size:12px}
.tmav{width:38px;height:38px;flex:none;border-radius:50%;overflow:hidden;display:grid;place-items:center;background:var(--ac);color:#fff;font-weight:700;font-size:13px;box-shadow:0 0 0 2px var(--card),0 0 0 4px color-mix(in srgb,var(--ac) 55%,transparent)}
.tmav img{width:100%;height:100%;object-fit:cover}
.tmhall{margin-top:34px}.tmhall>p{color:var(--soft)}
.tmhall .chip{border-color:color-mix(in srgb,var(--ac,#0b7a8f) 35%,var(--line))}.tmhall .chip.on{background:var(--ac,#0b7a8f);border-color:var(--ac,#0b7a8f);color:#fff}
.tmachs{list-style:none;padding:0;margin:16px 0 0;columns:3 300px;column-gap:14px}
.tmach{break-inside:avoid;margin:0 0 14px;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--ac);border-radius:14px;padding:14px;display:grid;gap:10px}
.tmach p{margin:0;font-weight:600;line-height:1.4}.tmaci{width:34px;height:34px;border-radius:10px;display:grid;place-items:center;color:var(--ac);background:color-mix(in srgb,var(--ac) 13%,transparent)}
.tmach .tmp{border:0;padding:0;background:none}
.spot{margin:26px 0 30px;background:linear-gradient(135deg,color-mix(in srgb,#0b7a8f 9%,var(--card)),var(--card));border:1px solid var(--line);border-radius:24px;padding:20px 22px}
.sphead{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:14px}.sphead h2{margin:0}
.spnav{display:flex;align-items:center;gap:8px}.spn{white-space:nowrap;font-variant-numeric:tabular-nums;color:var(--soft);font-weight:600;min-width:52px;text-align:center}
.spb{width:40px;height:40px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--ink);font-size:22px;line-height:1;cursor:pointer}.spb:hover{border-color:#0b7a8f;color:#0b7a8f}
.spsl{display:grid;grid-template-columns:200px 1fr;grid-template-rows:auto 1fr;column-gap:24px;align-items:start;animation:tmIn .3s ease}
.spph{grid-row:1/3}.spbd{align-self:end}.spft{padding-top:12px}
.spph img{width:200px;height:266px;object-fit:cover;border-radius:18px;display:block;box-shadow:0 14px 30px rgba(10,40,60,.18)}
.spk{display:inline-block;font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#d4a017}
.spbd h3{margin:4px 0 2px;font-size:26px}.spbd h3 a{color:inherit;text-decoration:none}.spsub{margin:0 0 10px;color:var(--soft);font-weight:600}
.spch{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:12px}.spx{font-size:13px;font-weight:600;color:var(--soft)}
.spbd blockquote{margin:0 0 14px;padding:10px 14px;border-left:4px solid #d4a017;background:color-mix(in srgb,#d4a017 8%,transparent);border-radius:0 12px 12px 0;font-size:16px;font-style:italic}
.spach{list-style:none;padding:0;margin:0 0 14px;display:grid;gap:6px}.spach li{display:flex;gap:8px;align-items:flex-start;font-size:14px}.spach svg{color:var(--ac);flex:none;margin-top:2px}
.spmore{margin:14px 0 0;text-align:right}.spmore a{font-weight:700}
.tmmore{display:inline-flex;margin:4px 0 0;font-weight:700}
.tpqa{display:grid;gap:12px}.tpqa div{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 16px}
.tpqa dt{font-weight:700;color:#0b7a8f;margin-bottom:4px}.tpqa dd{margin:0;line-height:1.55}
@media (max-width:860px){.tmgrid{grid-template-columns:1fr}}
@media (max-width:600px){.tmkpis{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.tmkpi b{font-size:28px}.spot{padding:16px 14px;border-radius:20px;margin:20px 0}.sphead{flex-direction:row;align-items:center;margin-bottom:12px}.sphead h2{font-size:21px;line-height:1.2}.sphead h2{flex:1;min-width:0}.spnav{gap:4px;flex:none}.spb{width:34px!important;height:34px!important;min-width:0!important;min-height:0!important;padding:0!important;font-size:18px}.spn{min-width:0;font-size:13px;white-space:nowrap}.spsl{grid-template-columns:104px 1fr;gap:14px;align-items:start}.spph img{width:104px;height:138px;border-radius:14px}.spbd h3{font-size:19px;line-height:1.2;margin:2px 0}.spk{font-size:10.5px}.spsub{font-size:14px;margin:0 0 6px}.spch{gap:6px;margin-bottom:0}.spx{font-size:12px}.spch .badge{font-size:11.5px}.spph{grid-row:auto}.spbd{align-self:center}.spft{grid-column:1/-1;padding-top:4px}.spach li{font-size:13.5px}.tmbar{grid-template-columns:minmax(80px,40%) 1fr 30px}}
"""
