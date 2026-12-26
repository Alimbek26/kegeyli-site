# Announcements (announcements/), 4 languages: short notices with a start and an end time.
# They appear on the Announcements page and on the home page while they are active, and disappear by themselves
# when they end (the check runs in the browser, so no rebuild is needed). With bar=True an announcement also
# replaces the lesson bar under the header on every page while it is active.
#
# Normally staff write them in the portal (portal/sitenews.html). By hand, only if the portal cannot be used: copy a block into ANN (newest first). Times are Uzbekistan time, "YYYY-MM-DD HH:MM".
#   kind: "urgent" (red) | "info" (teal) | "event" (purple) | "exam" (amber)
#   link: optional page of this site, e.g. "calendar/" or "news/...", or a full https:// address
import html as _html, json

SUB = "announcements/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Xabarlandırıwlar", "Announcements", "E’lonlar", "Объявления")
DESC = L("Kegeyli rayonı qánigelestirilgen mektebiniń ata-analar hám oqıwshılar ushın qısqa xabarlandırıwları: sabaq waqıtınıń ózgeriwi, jıynalıslar, imtixanlar hám dem alıs kúnleri.",
         "Short notices from Kegeyli District Specialized School for parents and students: changes to lesson times, meetings, exams and days off.",
         "Kegeyli tumani ixtisoslashtirilgan maktabining ota-onalar va o‘quvchilar uchun qisqa e’lonlari: dars vaqti o‘zgarishi, yig‘ilishlar, imtihonlar va dam olish kunlari.",
         "Короткие объявления Кегейлийской районной специализированной школы для родителей и учеников: изменения времени уроков, собрания, экзамены и выходные.")

ANN = [
]

# Weekly seminar notice, made automatically from seminars.py: for each Saturday seminar it shows from Friday
# after the last bell (16:05) until 12:00 on Saturday. Only the next two seminars are included.
SEM_FROM, SEM_TO = "16:05", "12:00"
_WD = L(("Dúyshembi", "Siyshembi", "Sárshembi", "Piyshembi", "Juma", "Shembi", "Ekshembi"),
        ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"),
        ("Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba", "Yakshanba"),
        ("понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье"))
_MONG = [["yanvar","fevral","mart","aprel","may","iyun","iyul","avgust","sentyabr","oktyabr","noyabr","dekabr"],
         ["January","February","March","April","May","June","July","August","September","October","November","December"],
         ["yanvar","fevral","mart","aprel","may","iyun","iyul","avgust","sentabr","oktabr","noyabr","dekabr"],
         ["января","февраля","марта","апреля","мая","июня","июля","августа","сентября","октября","ноября","декабря"]]

def _seminars():
    import datetime as _dt
    import seminars as SM
    from teachers import LEADERS, shown
    now = _dt.datetime.utcnow() + _dt.timedelta(hours=5)
    out = []
    for sm in sorted(SM.SEMINARS, key=lambda x: x["date"]):
        d = _dt.date.fromisoformat(sm["date"])
        if d.weekday() != 5 or _dt.datetime.combine(d, _dt.time(12, 0)) <= now:
            continue
        def who(lg):
            ns = []
            for w in sm["who"]:
                if w.startswith("lead:"):
                    la = w[5:]; ns.append(next((cy if lg == "ru" else l) for l, cy, r in LEADERS if l == la))
                else:
                    ns.append(shown(w, lg))
            return ", ".join(ns)
        tm = SM.stime(sm)
        dd = [f"{_WD[0][5]}, {d.day}-{_MONG[0][d.month-1]}", f"Saturday {d.day} {_MONG[1][d.month-1]}", f"{_WD[2][5]}, {d.day}-{_MONG[2][d.month-1]}", f"Суббота, {d.day} {_MONG[3][d.month-1]}"]
        sj = [SM.subj_name(sm["subj"], k) for k in range(4)]
        tp = [SM.topic(sm, k) for k in range(4)]
        nm = [who(lg) for lg in ("kaa", "en", "uz", "ru")]
        title = tuple(f"{dd[k]}, {tm} — " + ("muǵallimler seminarı", "teachers’ seminar", "o‘qituvchilar seminari", "семинар для учителей")[k] for k in range(4))
        top = [(f" «{tp[k]}»" if tp[k] else "") for k in range(4)]
        text = (f"Kásiplik rawajlanıw kúni: {nm[0]} ({sj[0].lower()}) kásiplesleri ushın seminar ótkeredi{top[0]}. Barlıq muǵallimlerdi {tm} ge shaqıramız.",
                f"Professional Development Day: {nm[1]} ({sj[1]}) will run a seminar for colleagues{(':' + top[1]) if tp[1] else ''}. All teachers are invited at {tm}.",
                f"Kasbiy rivojlanish kuni: {nm[2]} ({sj[2].lower()}) hamkasblari uchun seminar o‘tkazadi{top[2]}. Barcha o‘qituvchilarni soat {tm} ga taklif qilamiz.",
                f"День профессионального развития: {nm[3]} ({sj[3].lower()}) проведёт семинар для коллег{top[3]}. Приглашаем всех учителей к {tm}.")
        fri = d - _dt.timedelta(days=1)
        out.append(dict(id="seminar-" + sm["date"] + (f"-{sm['n']}" if sm.get("n") else ""), kind="event", start=f"{fri.isoformat()} {SEM_FROM}", end=f"{d.isoformat()} {SEM_TO}", bar=True,
                        link=SM.psub(sm), title=title, text=text, nosoon=True))
        if len(out) == 2:
            break
    return out

ANN = ANN + _seminars()
import newslive as _NLV   # written in the portal (portal/sitenews.html, sql/207): baked in here, and read again by the browser (live())
ANN = _NLV.notices() + ANN

KIND = {
 "urgent": (L("Shuǵıl", "Urgent", "Shoshilinch", "Срочно"), "#c62828", '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18h.01"/>'),
 "info": (L("Xabar", "Notice", "Xabar", "Сообщение"), "#0b7a8f", '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5h.01"/>'),
 "event": (L("Is-ilaj", "Event", "Tadbir", "Мероприятие"), "#7c3aed", '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'),
 "exam": (L("Imtixan", "Exam", "Imtihon", "Экзамен"), "#b45309", '<path d="M9 4h6l1 3H8z"/><rect x="5" y="6" width="14" height="15" rx="2"/><path d="M9 12l2 2 4-4"/>'),
}
MON = [["yanvar","fevral","mart","aprel","may","iyun","iyul","avgust","sentyabr","oktyabr","noyabr","dekabr"],
       ["January","February","March","April","May","June","July","August","September","October","November","December"],
       ["yanvar","fevral","mart","aprel","may","iyun","iyul","avgust","sentabr","oktabr","noyabr","dekabr"],
       ["января","февраля","марта","апреля","мая","июня","июля","августа","сентября","октября","ноября","декабря"]]
T = {
 "lead": L("Sabaq waqıtınıń ózgeriwi, jıynalıslar, imtixanlar hám dem alıs kúnleri haqqında qısqa xabarlar. Múddeti pitken xabarlandırıwlar ózi «Ótken» bólimine ótedi.",
           "Short notices about changes to lesson times, meetings, exams and days off. When a notice ends it moves to “Past” by itself.",
           "Dars vaqti o‘zgarishi, yig‘ilishlar, imtihonlar va dam olish kunlari haqida qisqa xabarlar. Muddati tugagan e’lonlar o‘zi «O‘tgan» bo‘limiga o‘tadi.",
           "Короткие сообщения об изменениях времени уроков, собраниях, экзаменах и выходных. Когда срок объявления заканчивается, оно само переходит в «Прошедшие»."),
 "now": L("Házir ámelde", "Active now", "Hozir amalda", "Действуют сейчас"),
 "soon": L("Jaqında", "Coming up", "Yaqinda", "Скоро"),
 "past": L("Ótken xabarlandırıwlar", "Past announcements", "O‘tgan e’lonlar", "Прошедшие объявления"),
 "none": L("Házir ámeldegi xabarlandırıw joq. Jańa xabarlar usı jerde hám saytıń joqarısında shıǵadı.", "There are no announcements right now. New ones will appear here and at the top of the site.",
           "Hozir amaldagi e’lon yo‘q. Yangi e’lonlar shu yerda va sayt tepasida chiqadi.", "Сейчас объявлений нет. Новые появятся здесь и вверху сайта."),
 "until": L("{d} ge shekem", "until {d}", "{d} gacha", "до {d}"),
 "from": L("{d} den baslap", "from {d}", "{d} dan boshlab", "с {d}"),
 "more": L("Tolıǵıraq", "More", "Batafsil", "Подробнее"),
 "all": L("Barlıq xabarlandırıwlar", "All announcements", "Barcha e’lonlar", "Все объявления"),
 "tg": L("Telegram kanalımızǵa jazılıń — xabarlar birinshi sol jerde shıǵadı.", "Follow our Telegram channel — notices appear there first.",
         "Telegram kanalimizga obuna bo‘ling — xabarlar birinchi u yerda chiqadi.", "Подпишитесь на наш Telegram-канал — сообщения появляются там первыми."),
}

def _svg(d, s=20):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'

def _fmt(ts, i):
    d, t = ts.split(" ")
    y, m, dd = d.split("-")
    return f"{int(dd)}-{MON[i][int(m) - 1]}, {t}" if i in (0, 2) else (f"{int(dd)} {MON[i][int(m) - 1]}, {t}")

def _href(a, h):
    ln = a.get("link")
    return None if not ln else (ln if ln.startswith("http") else h(ln))

def _card(a, i, h):
    lab, col, ic = KIND.get(a.get("kind", "info"), KIND["info"])
    ln = _href(a, h)
    more = f'<a class="anmore" href="{ln}"{" rel=noopener target=_blank" if ln.startswith("http") else ""}>{T["more"][i]} →</a>' if ln else ""
    return (f'<li class="anitem" id="{a["id"]}"{' data-ns="1"' if a.get("nosoon") else ""} data-s="{a["start"].replace(" ", "T")}" data-e="{a["end"].replace(" ", "T")}" style="--ac:{col}">'
            f'<span class="anic">{_svg(ic, 22)}</span><div><span class="ankind">{lab[i]}</span><h3>{_html.escape(a["title"][i])}</h3>'
            f'<p class="antx">{_html.escape(a["text"][i])}</p><p class="andate"><span class="anwhen" data-u="{T["until"][i]}" data-f="{T["from"][i]}" '
            f'data-ud="{_fmt(a["end"], i)}" data-fd="{_fmt(a["start"], i)}">{T["until"][i].format(d=_fmt(a["end"], i))}</span>{more}</p></div></li>')

JS = ("<script>(function(){window.KQAN=function(){var n=Date.now();document.querySelectorAll('.anitem').forEach(function(li){"
      "var s=Date.parse(li.dataset.s+':00+05:00'),e=Date.parse(li.dataset.e+':00+05:00'),w=li.querySelector('.anwhen'),st=n<s?'soon':n>=e?'past':'now';li.dataset.st=st;if(st==='soon'&&li.dataset.ns){li.remove();return}"
      "if(st==='soon')w.textContent=w.dataset.f.replace('{d}',w.dataset.fd);"
      "var box=document.querySelector('[data-anbox='+st+']');if(box)box.appendChild(li);else if(st!=='now')li.remove()});"
      "document.querySelectorAll('[data-anwrap]').forEach(function(w){var b=w.querySelector('[data-anbox]');w.hidden=!b||!b.children.length});"
      "var e=document.getElementById('annone');if(e){var b=document.querySelector('[data-anbox=now]');e.hidden=!!(b&&b.children.length)}"
      "var hs=document.getElementById('anhome');if(hs)hs.hidden=!hs.querySelector('.anitem')};KQAN()})();</script>")

def live(i):
    """Announcements published in the portal after the last build appear at once, and those taken off disappear. Text only (textContent), never HTML."""
    d = json.dumps(dict(u=_NLV.SB[0] + "/rest/v1/rpc/sn_public", k=_NLV.SB[1], l=_NLV.LANGS[i], p="/" + ("", "en/", "uz/", "ru/")[i], m=MON[i], dash=i in (0, 2),
                        un=T["until"][i], fr=T["from"][i], more=T["more"][i], kind={k: [v[0][i], v[1], _svg(v[2], 22)] for k, v in KIND.items()}), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return ("<script>(function(){var D=" + d + """,mk=function(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x)e.textContent=x;return e};
var f=function(s){var a=s.split(' '),y=a[0].split('-'),d=+y[2],m=D.m[+y[1]-1];return d+(D.dash?'-':' ')+m+', '+a[1]};
fetch(D.u,{method:'POST',headers:{'Content-Type':'application/json',apikey:D.k,Authorization:'Bearer '+D.k},body:'{"p_kind":"notice"}'}).then(function(r){return r.ok?r.json():null}).then(function(j){
if(!j||!Array.isArray(j.notices))return;var box=document.querySelector('[data-anbox=now]'),first=box&&box.querySelector('.anitem:not([id^=n])');if(!box)return;
document.querySelectorAll('.anitem').forEach(function(e){if(/^n\\d+$/.test(e.id))e.remove()});if(first&&!first.isConnected)first=null;
j.notices.forEach(function(x){var K=D.kind[x.look]||D.kind.info,tx=function(o){return(o&&(o[D.l]||o.kaa))||''},li=mk('li','anitem');li.id='n'+x.id;li.dataset.s=x.starts.replace(' ','T');li.dataset.e=x.ends.replace(' ','T');li.style.setProperty('--ac',K[1]);
var ic=mk('span','anic');ic.innerHTML=K[2];var b=mk('div'),p=mk('p','andate'),w=mk('span','anwhen');w.dataset.u=D.un;w.dataset.f=D.fr;w.dataset.ud=f(x.ends);w.dataset.fd=f(x.starts);w.textContent=D.un.replace('{d}',f(x.ends));p.appendChild(w);
if(x.link&&/^(https:\\/\\/|[a-z0-9])/.test(x.link)&&!/^(?!https:)[a-z]+:/i.test(x.link)){var a=mk('a','anmore',D.more+' →'),o=/^https:/.test(x.link);a.href=o?x.link:D.p+x.link;if(o){a.target='_blank';a.rel='noopener'}p.appendChild(a)}
b.appendChild(mk('span','ankind',K[0]));b.appendChild(mk('h3','',tx(x.title)));b.appendChild(mk('p','antx',tx(x.text)));b.appendChild(p);li.appendChild(ic);li.appendChild(b);box.insertBefore(li,first)});
KQAN();if(window.KQHAP)KQHAP();var h=/^#n\\d+$/.test(location.hash)&&document.querySelector(location.hash);if(h)h.scrollIntoView({block:'center'})}).catch(function(){})})();</script>""")

def body(i, h, tg):
    cards = "".join(_card(a, i, h) for a in ANN)
    return (f'<p class="lead2">{T["lead"][i]}</p>'
            f'<p class="card note annone" id="annone">{T["none"][i]}</p>'
            f'<section data-anwrap><h2 class="anh">{T["now"][i]}</h2><ul class="anlist" data-anbox="now">{cards}</ul></section>'
            f'<section data-anwrap hidden><h2 class="anh">{T["soon"][i]}</h2><ul class="anlist" data-anbox="soon"></ul></section>'
            f'<details class="anpast" data-anwrap hidden><summary>{T["past"][i]}</summary><ul class="anlist" data-anbox="past"></ul></details>'
            f'<p class="note"><a href="{tg}" rel="noopener">Telegram</a> · {T["tg"][i]}</p>{JS}{live(i)}')

def home(i, h):
    """Home page band: only announcements that have not ended at build time; the browser hides the rest."""
    cards = "".join(_card(a, i, h) for a in ANN if not _ended(a))   # none: the section waits hidden for an announcement from the portal
    return (f'<section class="band anband" id="anhome"{"" if cards else " hidden"}><div class="wrap"><div class="anhd"><h2>{_svg(KIND["urgent"][2], 24)} {NAME[i]}</h2>'
            f'<a href="{h(SUB)}">{T["all"][i]} →</a></div><ul class="anlist" data-anbox="now">{cards}</ul></div></section>{JS}{live(i)}')

def _ended(a):
    import datetime as _dt
    now = _dt.datetime.utcnow() + _dt.timedelta(hours=5)
    return _dt.datetime.strptime(a["end"], "%Y-%m-%d %H:%M") <= now

def bar_items(i, h):
    """Announcements for the lesson bar: [start, end, text, link, colour]."""
    out = []
    for a in ANN:
        if a.get("bar") and not _ended(a):
            out.append([a["start"].replace(" ", "T"), a["end"].replace(" ", "T"), a["title"][i], h(SUB) + "#" + a["id"], KIND.get(a.get("kind", "info"), KIND["info"])[1]])
    return out
