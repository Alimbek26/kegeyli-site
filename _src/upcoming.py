# Home page "Coming up" (next school-calendar events) and the admission countdown (home + admission page).
# Events come from schoolcal.py (TERMS, BREAKS, DAYS_OFF) — update that file each school year.
# Admission dates are changed in the portal (portal/siteinfo.html, sql/208) and arrive through infolive.py. While the Agency has not
# announced the official dates, "official" is off there: the page then says the dates are expected (based on last year).
import datetime as _dt, json, html as _html
import infolive as INFO
import schoolcal as CAL

ADM_YEAR = INFO.ADM_YEAR
ADM_OPEN, ADM_CLOSE, ADM_CONFIRMED = INFO.ADM["open"], INFO.ADM["close"], bool(INFO.ADM["official"])
ADM_TEST, ADM_TEST_TO, ADM_RESULT, ADM_CONFIRMED2 = INFO.ADM["test"], INFO.ADM["test_to"], INFO.ADM["result"], bool(INFO.ADM["official2"])   # "" = not known yet
APPLY, MYGOV = INFO.ADM["apply"], INFO.ADM["mygov"]

L = lambda a, b, c, d: (a, b, c, d)
T = {
 "up_h": L("Jaqın arada", "Coming up", "Yaqin kunlarda", "Ближайшие события"),
 "up_all": L("Tolıq kalendar", "Full calendar", "To‘liq kalendar", "Весь календарь"),
 "begins": L("{t} baslanadı", "{t} begins", "{t} boshlanadi", "{t}: начало"),
 "last": L("Oqıw jılınıń sońǵı kúni", "Last day of the school year", "O‘quv yilining oxirgi kuni", "Последний день учебного года"),
 "today": L("Búgin", "Today", "Bugun", "Сегодня"),
 "tomorrow": L("Erteń", "Tomorrow", "Ertaga", "Завтра"),
 "in": L("{n} kúnnen keyin", "in {n} days", "{n} kundan keyin", "через {n} дн."),
 "now": L("Házir · {d} shekem", "Now · until {d}", "Hozir · {d} gacha", "Сейчас · до {d}"),
 "none": L("Bul oqıw jılında basqa waqıyalar joq.", "No more events this school year.", "Bu o‘quv yilida boshqa tadbirlar yo‘q.", "В этом учебном году событий больше нет."),
 "k_term": L("Sabaqlar", "Lessons", "Darslar", "Уроки"),
 "k_break": L("Kanikul", "Holiday", "Ta’til", "Каникулы"),
 "k_off": L("Dem alıs", "Day off", "Dam olish", "Выходной"),
 "k_ev": L("Ilaj", "Event", "Tadbir", "Мероприятие"),
 "signup": L("Jazılıw", "Sign up", "Yozilish", "Записаться"),
 "k_end": L("Jıl juwmaǵı", "Year end", "Yil yakuni", "Конец года"),
 "adm_h": L(f"Qabıllaw {ADM_YEAR}", f"Admission {ADM_YEAR}", f"Qabul {ADM_YEAR}", f"Приём {ADM_YEAR}"),
 "adm_grades": L("5-klass — anıq pánler · 7-klass — tábiyiy pánler", "Grade 5 — exact sciences · Grade 7 — natural sciences", "5-sinf — aniq fanlar · 7-sinf — tabiiy fanlar", "5 класс — точные науки · 7 класс — естественные науки"),
 "adm_before": L("Onlayn arzalar qabılın kútilip atırǵan baslanıwına", "Until online applications are expected to open", "Onlayn arizalar qabulining kutilayotgan boshlanishigacha", "До ожидаемого начала приёма онлайн-заявок"),
 "adm_before_c": L("Onlayn arzalar qabılı baslanıwına", "Until online applications open", "Onlayn arizalar qabuli boshlanishigacha", "До начала приёма онлайн-заявок"),
 "adm_open": L("Arzalar qabılı dawam etpekte!", "Applications are open!", "Arizalar qabuli davom etmoqda!", "Идёт приём заявок!"),
 "adm_open_p": L("Arza tapsırıw ushın qalǵan waqıt", "Time left to apply", "Ariza topshirish uchun qolgan vaqt", "Осталось времени для подачи заявки"),
 "adm_closed": L(f"{ADM_YEAR}-jılǵı arzalar qabılı juwmaqlandı. Kiriw imtihanları ádette iyun aqırı – iyul aylarında ótedi.",
                 f"Applications for {ADM_YEAR} have closed. Entrance exams usually take place in late June – July.",
                 f"{ADM_YEAR}-yilgi arizalar qabuli yakunlandi. Kirish imtihonlari odatda iyun oxiri – iyul oylarida o‘tadi.",
                 f"Приём заявок {ADM_YEAR} года завершён. Вступительные экзамены обычно проходят в конце июня – июле."),
 "adm_closed_d": L(f"{ADM_YEAR}-jılǵı arzalar qabılı juwmaqlandı.", f"Applications for {ADM_YEAR} have closed.",
                   f"{ADM_YEAR}-yilgi arizalar qabuli yakunlandi.", f"Приём заявок {ADM_YEAR} года завершён."),
 "adm_test": L("Kiriw testi", "Entrance test", "Kirish testi", "Вступительный тест"),
 "adm_result": L("Nátiyjeler", "Results", "Natijalar", "Результаты"),
 "adm_dates": L("Sáneler", "Dates", "Sanalar", "Даты"),
 "adm_exp": L(f"Kútilip atırǵan sáneler ({ADM_YEAR - 1}-jılǵı tártip boyınsha). Rásmiy sánelerdi Qánigelestirilgen bilimlendiriw mekemeleri agentligi járiyalaydı.",
              f"Expected dates, based on the {ADM_YEAR - 1} schedule. The official dates are announced by the Agency for Specialized Educational Institutions.",
              f"Kutilayotgan sanalar ({ADM_YEAR - 1}-yilgi tartib asosida). Rasmiy sanalarni Ixtisoslashtirilgan ta’lim muassasalari agentligi e’lon qiladi.",
              f"Ожидаемые даты (по графику {ADM_YEAR - 1} года). Официальные даты объявляет Агентство специализированных образовательных учреждений."),
 "adm_conf": L("Rásmiy sáneler.", "Official dates.", "Rasmiy sanalar.", "Официальные даты."),
 "d": L("kún", "days", "kun", "дн."), "h": L("saat", "hours", "soat", "ч"), "m": L("minut", "min", "daqiqa", "мин"), "s": L("sek", "sec", "soniya", "сек"),
 "apply": L("Arza beriw", "Apply online", "Ariza berish", "Подать заявку"),
 "how": L("Qabıllaw tártibi", "How admission works", "Qabul tartibi", "Как проходит приём"),
}
KCOL = {"term": "#2f9e5b", "break": "#d97706", "off": "#c0392b", "end": "#7c3aed"}

D = _dt.date.fromisoformat


def events(lang):
    i = CAL.LANGS.index(lang)
    ev = []
    for k, a, b in CAL.TERMS:
        ev.append((a, a, "term", T["begins"][i].format(t=CAL.TERM[k][i])))
    for k, a, b in CAL.BREAKS:
        ev.append((a, b, "break", CAL.BREAK[k][i]))
    for d, k in CAL.DAYS_OFF:
        ev.append((d, d, "off", CAL.OFF[k][i]))
    last = CAL.TERMS[-1][2]
    ev.append((last, last, "end", T["last"][i]))
    ev.sort()
    return [{"a": a, "b": b, "k": k, "t": t, "fa": CAL.fdate(D(a), lang), "fb": CAL.fdate(D(b), lang),
             "dd": str(D(a).day), "mm": CAL.MON[lang][D(a).month - 1][:3], "kl": T["k_" + k][i]} for a, b, k, t in ev]


def _ev_html(e, rel):
    rng = f'{e["fa"]} – {e["fb"]}' if e["b"] != e["a"] else e["fa"]
    return (f'<li class="upev" style="--c:{KCOL[e["k"]]}"><span class="upd"><b>{e["dd"]}</b><small>{e["mm"]}</small></span>'
            f'<div><em class="upk">{e["kl"]}</em><h3>{_html.escape(e["t"])}</h3><p><span>{rng}</span> · <strong class="uprel">{rel}</strong></p></div></li>')


def _rel(e, today, i):
    a, b = D(e["a"]), D(e["b"])
    if a <= today <= b and a != b:
        return T["now"][i].format(d=e["fb"])
    n = (a - today).days
    return T["today"][i] if n == 0 else T["tomorrow"][i] if n == 1 else T["in"][i].format(n=n)


def _adm_dates(lang, i):
    return f'{CAL.fdate(D(ADM_OPEN), lang)} – {CAL.fdate(D(ADM_CLOSE), lang, year=True)}'


def period(a, b, lang, year=True):
    """28 June 2027 | 28–30 June 2027 | 28 June – 2 July 2027"""
    if not b or a == b:
        return CAL.fdate(D(a), lang, year=year)
    x, y = CAL.fdate(D(a), lang), CAL.fdate(D(b), lang, year=year)
    if a[:7] == b[:7]:
        x = str(D(a).day)
        return f"{x}–{y}"
    return f"{x} – {y}"


def later(lang, i):
    """[(label, date, official)] of the entrance test and the results, as far as they were typed in the portal."""
    o = []
    if ADM_TEST:
        o.append((T["adm_test"][i], period(ADM_TEST, ADM_TEST_TO, lang), ADM_CONFIRMED2))
    if ADM_RESULT:
        o.append((T["adm_result"][i], CAL.fdate(D(ADM_RESULT), lang, year=True), ADM_CONFIRMED2))
    return o


def adm_card(lang, i, adm_href=None):
    """Countdown card. Filled live by JS; build-time text as a fallback."""
    unit = lambda k: f'<div><b data-u="{k}">–</b><small>{T[k][i]}</small></div>'
    note = T["adm_conf"][i] if ADM_CONFIRMED else T["adm_exp"][i]
    two = later(lang, i)
    exp = not ADM_CONFIRMED or any(not k for _, _, k in two)
    if exp:
        note = "* " + T["adm_exp"][i]
    more = "".join(f'<p class="admdates"><b>{a}:</b> {b}{"" if k else " *"}</p>' for a, b, k in two)
    closed = T["adm_closed_d" if two else "adm_closed"][i]   # known test and result days stand right below
    how = f'<a class="btn s" href="{adm_href}">{T["how"][i]} →</a>' if adm_href else f'<a class="btn s" href="{MYGOV}" rel="noopener">my.gov.uz</a>'
    return (f'<div class="card admcd" data-open="{ADM_OPEN}T00:00:00+05:00" data-close="{ADM_CLOSE}T23:59:59+05:00">'
            f'<div class="admtop"><span class="admbadge">{T["adm_h"][i]}</span><span class="admgr">{T["adm_grades"][i]}</span></div>'
            f'<h3 class="admopen" hidden>{T["adm_open"][i]}</h3>'
            f'<p class="admlbl" data-before="{T["adm_before_c" if ADM_CONFIRMED else "adm_before"][i]}" data-open="{T["adm_open_p"][i]}">{T["adm_before_c" if ADM_CONFIRMED else "adm_before"][i]}</p>'
            f'<div class="admunits">{unit("d")}{unit("h")}{unit("m")}{unit("s")}</div>'
            f'<p class="admclosed" hidden>{closed}</p>'
            f'<p class="admdates"><b>{T["adm_dates"][i]}:</b> {_adm_dates(lang, i)}{"" if ADM_CONFIRMED else " *"}</p>{more}'
            f'<p class="admnote">{note}</p>'
            f'<div class="btns"><a class="btn p admapply" href="{APPLY}" rel="noopener">{T["apply"][i]} →</a>{how}</div></div>')


SB = ("https://giktgjvhfsijthmogjna.supabase.co", "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp")


def home_band(lang, cal_href, adm_href, ev_href="events/"):
    i = CAL.LANGS.index(lang)
    ev = events(lang)
    today = _dt.date.today()
    nxt = [e for e in ev if D(e["b"]) >= today][:3]
    items = "".join(_ev_html(e, _rel(e, today, i)) for e in nxt) or f'<li class="upnone">{T["none"][i]}</li>'
    cfg = {"ev": ev, "t": {k: T[k][i] for k in ("today", "tomorrow", "in", "now", "none", "k_ev", "signup")},
           "lang": lang, "evh": ev_href, "sb": SB, "fd": [CAL.fdate(_dt.date(2000, m, 10), lang) for m in range(1, 13)],
           "mm": [CAL.MON[lang][m][:3] for m in range(12)]}
    data = json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")
    return (f'<section id="upcoming" class="band upband"><div class="wrap upgrid">'
            f'<div class="card upcard"><div class="uphead"><h2>{T["up_h"][i]}</h2><a href="{cal_href}">{T["up_all"][i]} →</a></div>'
            f'<ul class="uplist" id="uplist">{items}</ul></div>'
            f'{adm_card(lang, i, adm_href)}</div></section>'
            f'<script id="updata" type="application/json">{data}</script>' + UP_JS + ADM_JS)


UP_JS = r"""<script>(function(){var el=document.getElementById('updata'),ul=document.getElementById('uplist');if(!el||!ul)return;
var C=JSON.parse(el.textContent),t=C.t,now=new Date(),td=new Date(now.toLocaleString('en-US',{timeZone:'Asia/Tashkent'}));
td.setHours(0,0,0,0);function P(s){var a=s.split('-');return new Date(+a[0],a[1]-1,+a[2])}
var K={term:'#2f9e5b',"break":'#d97706',off:'#c0392b',end:'#7c3aed'};
function esc(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function tr(o){return o?(o[C.lang]||o.kaa||o.en||''):''}
function draw(X){var cal=C.ev.filter(function(e){return P(e.b)>=td}),L=cal.concat(X||[]).sort(function(x,y){return x.a<y.a?-1:x.a>y.a?1:(x.ev?-1:1)}).slice(0,X&&X.length?4:3);
if(!L.length){ul.innerHTML='<li class="upnone">'+esc(t.none)+'</li>';return}
ul.innerHTML=L.map(function(e){var a=P(e.a),b=P(e.b),n=Math.round((a-td)/864e5),r;
if(a<=td&&td<=b&&e.a!==e.b)r=t.now.replace('{d}',e.fb);else r=n===0?t.today:n===1?t.tomorrow:t["in"].replace('{n}',n);
var rng=e.a!==e.b?e.fa+' – '+e.fb:e.fa;if(e.tm)rng+=', '+e.tm;
var h=e.href?'<a href="'+esc(e.href)+'">'+esc(e.t)+'</a>':esc(e.t);
return '<li class="upev'+(e.ev?' upev-ev':'')+'" style="--c:'+(e.c||K[e.k])+'"><span class="upd"><b>'+e.dd+'</b><small>'+esc(e.mm)+'</small></span><div><em class="upk">'+esc(e.kl)+'</em><h3>'+h+'</h3><p><span>'+esc(rng)+'</span> · <strong class="uprel">'+esc(r)+'</strong></p></div>'+(e.href?'<a class="upgo" href="'+esc(e.href)+'">'+esc(t.signup)+' →</a>':'')+'</li>'}).join('')}
draw();
if(window.fetch)fetch(C.sb[0]+'/rest/v1/rpc/events_public',{method:'POST',headers:{'Content-Type':'application/json',apikey:C.sb[1],Authorization:'Bearer '+C.sb[1]},body:'{}'}).then(function(r){return r.ok?r.json():[]}).then(function(a){
var X=(a||[]).filter(function(e){return e.starts_at&&e.status!=='cancelled'&&e.status!=='draft'&&new Date(e.ends_at||e.starts_at)>now}).map(function(e){
var d=new Date(new Date(e.starts_at).getTime()+5*36e5),ds=d.getUTCFullYear()+'-'+('0'+(d.getUTCMonth()+1)).slice(-2)+'-'+('0'+d.getUTCDate()).slice(-2),
fa=C.fd[d.getUTCMonth()].replace(/^10/,String(d.getUTCDate())),tm=('0'+d.getUTCHours()).slice(-2)+':'+('0'+d.getUTCMinutes()).slice(-2);
return{a:ds,b:ds,ev:1,c:e.color,t:tr(e.title),kl:t.k_ev,fa:fa,fb:fa,tm:tm,dd:String(d.getUTCDate()),mm:C.mm[d.getUTCMonth()],href:C.evh+'#e/'+e.slug}});
if(X.length)draw(X)}).catch(function(){})})();</script>"""

ADM_JS = r"""<script>(function(){document.querySelectorAll('.admcd').forEach(function(c){
var o=new Date(c.dataset.open),x=new Date(c.dataset.close),lbl=c.querySelector('.admlbl'),op=c.querySelector('.admopen'),
us=c.querySelector('.admunits'),cl=c.querySelector('.admclosed'),u={};c.querySelectorAll('[data-u]').forEach(function(b){u[b.dataset.u]=b});
function p(n){return n<10?'0'+n:''+n}
function tick(){var n=new Date(),tg,st;if(n<o){tg=o;st='b'}else if(n<=x){tg=x;st='o'}else st='c';
c.dataset.state=st;op.hidden=st!=='o';cl.hidden=st!=='c';us.hidden=st==='c';lbl.hidden=st==='c';
if(st==='c')return;lbl.textContent=st==='o'?lbl.dataset.open:lbl.dataset.before;
var s=Math.max(0,Math.floor((tg-n)/1e3));u.d.textContent=Math.floor(s/86400);u.h.textContent=p(Math.floor(s%86400/3600));
u.m.textContent=p(Math.floor(s%3600/60));u.s.textContent=p(s%60)}
tick();setInterval(tick,1000)})})();</script>"""


def adm_page_block(lang, side=""):
    i = CAL.LANGS.index(lang)
    return f'<div class="admpage">{adm_card(lang, i)}{side}</div>' + ADM_JS


# Thin admission strip above the header of every website page (Dec 2026, owner's choice). Prefix `ast-`, styles in style.css.
# Shown only in the admission season: from 30 days before the opening to ADM_CLOSE ( `?ast=1` shows it any day
# for checking). The browser picks the text: before opening / open now. "Expected" follows ADM_CONFIRMED.
# Closing it hides it for this visit only (sessionStorage `kq-ast-x`).
ADM_STRIP_FROM = INFO.ADM_STRIP_FROM
ST = {
 "lbl": L(f"Qabıllaw {ADM_YEAR}", f"Admission {ADM_YEAR}", f"Qabul {ADM_YEAR}", f"Приём {ADM_YEAR}"),
 "before": L("arzalar {d} qabıl etiledi", "applications {d}", "arizalar {d} qabul qilinadi", "заявки принимаются {d}"),
 "open": L("arza beriw ashıq, {c} shekem", "applications are open until {c}", "ariza berish ochiq, {c} gacha", "приём заявок открыт до {c}"),
 "exp": L("kútilip atır", "expected", "kutilmoqda", "ожидается"),
 "more": L("Tolıq maǵlıwmat", "How to apply", "Batafsil", "Подробнее"),
 "x": L("Jabıw", "Close", "Yopish", "Закрыть"),
}


def adm_strip(lang, i, adm_href):
    if D(ADM_CLOSE) < _dt.date.today():
        return ""
    e = _html.escape
    dates = _adm_dates(lang, i)
    close = CAL.fdate(D(ADM_CLOSE), lang)
    exp = "" if ADM_CONFIRMED else f' <span class="ast-exp">({e(ST["exp"][i])})</span>'
    before = e(ST["before"][i]).format(d=f"<b>{e(dates)}</b>")
    opn = e(ST["open"][i]).format(c=f"<b>{e(close)}</b>")
    return (f'<div class="ast" id="ast" hidden data-from="{ADM_STRIP_FROM}T00:00:00+05:00" data-open="{ADM_OPEN}T00:00:00+05:00" data-close="{ADM_CLOSE}T23:59:59+05:00">'
            f'<div class="ast-in"><span class="ast-dot" aria-hidden="true"></span>'
            f'<p class="ast-t"><b class="ast-l">{e(ST["lbl"][i])}:</b> <span class="ast-b"><span class="ast-f">{before}</span><span class="ast-s">{e(dates)}</span>{exp}</span>'
            f'<span class="ast-o" hidden>{opn}</span></p>'
            f'<a class="ast-a" href="{adm_href}" aria-label="{e(ST["more"][i])}"><span class="ast-m">{e(ST["more"][i])} </span>→</a>'
            f'<button type="button" class="ast-x" aria-label="{e(ST["x"][i])}">×</button></div>'
            '<script>(function(){var s=document.getElementById("ast");if(!s)return;try{if(sessionStorage.getItem("kq-ast-x")){s.remove();return}}catch(e){}'
            'var n=Date.now(),o=Date.parse(s.dataset.open),c=Date.parse(s.dataset.close),f=/[?&]ast=1/.test(location.search);if(!f&&(n<Date.parse(s.dataset.from)||n>c)){s.remove();return}s.hidden=false;'
            'if(n>=o){s.querySelector(".ast-b").hidden=true;s.querySelector(".ast-o").hidden=false;s.classList.add("ast-on")}'
            's.querySelector(".ast-x").addEventListener("click",function(){try{sessionStorage.setItem("kq-ast-x","1")}catch(e){}s.remove()})})();</script></div>')
