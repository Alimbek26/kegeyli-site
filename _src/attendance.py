# "Today" attendance card on teacher profiles: live status and check-in / check-out times from the
# Telegram attendance bot (@kegeyliqm_qatnas_bot). The page reads the bot's public read-only endpoint
# (Apps Script ?view=today), which returns only names, times and a status -- no phones, IDs or reasons.
import json, html as _html

URL = "https://script.google.com/macros/s/AKfycbyr2wwVO_RMkL9cbkBr_bGjnM5NrjIpEzQ6NlYfiUrufKR5A9GrHOgQgbcKQqyOwwpwVg/exec"

# site profile slug -> name in the bot's Teachers sheet (column A). Add a line when a teacher joins.
BOT = {
 "begdullaev-dastanbek": "BEGDULLAYEV DASTANBEK ARTIKBAYEVICH",
 "amanbaeva-quralay": "AMANBAEVA QURALAY ORÍNBAY QÍZÍ",
 "artikova-shaxnoza": "ARTIKOVA SHAXNOZA KUANDIK QIZI",
 "arzibaev-tolisbay": "ARZIBAYEV TOLISBAY YERKINBAY ULI",
 "aynazarov-ajiniyaz": "AYNAZAROV AJINIYAZ JALG‘ASBAY ULI",
 "aynazarov-qurbanazar": "AYNAZAROV KURBANAZAR ATANAZAROVICH",
 "aytmuratova-dilfuza": "AYTMURATOVA DILFUZA TURDIMURAT QIZI",
 "begalieva-jarqin": "BEGALIYEVA JARKIN YERALIYEVNA",
 "berdibaev-salamat": "BERDIBAYEV SALAMAT AZATBAYEVICH",
 "davirxanov-jenisbay": "DAURXANOV JENISBAY TOREXAN",
 "dilmuratov-damir": "DILMURATOV DAMIR DAULETMURAT ULI‘",
 "elmuratova-toti": "YELMURATOVA TOTI SIPATDINOVNA",
 "erejepov-zuxratdin": "EREJEPOV ZUXRATDIN PAXRATDIN ULÍ",
 "esbergenov-atabek": "YESBERGENOV ATABEK AZATULI",
 "ismaylova-gulmira": "ISMAILOVA GULMIRA O‘RAZBOY QIZI",
 "jalgasova-orkenay": "JALG‘ASOVA ORKENAY ALLAMURAT QIZI",
 "jangabaeva-nargiza": "JANGABAYEVA NARGIZA SARSENBAYEVNA",
 "jarilqasinov-aynazar": "JARILKASINOV AYNAZAR QAYPNAZAR ULI",
 "joldasbaev-bazarbay": "JOLDASBAYEV BAZARBAY MAKSETOVICH",
 "keunimjaev-abduganiy": "KEUNIMJAEV ABDIGANIY ABDIUALIULI",
 "mamutova-zinexan": "MAMUTOVA ZINEXAN SAPARBAYEVNA",
 "nazbergenova-ziyada": "NAZBERGENOVA ZIYADA IKLASOVNA",
 "orazalieva-risgul": "ORAZALIYEVA RISGUL MAXSET QIZI",
 "oserbaeva-zulfiya": "WOSERBAEVA ZULFIYA KUANI‘SHBAEVNA",
 "pirimbetov-alpisbay": "PIRIMBETOV ALPISBAY OSERBAYEVICH",
 "qarlibaeva-gulshaxra": "QARLIBAYEVA GULSHAXRA KLISHBAYEVNA",
 "qudaybergenov-maxmut": "QUDAYBERGENOV MAXMUT BAQBERGEN ULI",
 "qurbanbaeva-malika": "KURBANBAYEVA MALIKA AMANLIKOVNA",
 "qutlimuratov-sarmanbek": "QUTLÍMURATOV SARMANBEK RUSTEM ULÍ",
 "salieva-elmira": "SALIYEVA ELMIRA BAXTIYAR KIZI",
 "saparov-mansur": "SAPAROV MANSUR IQLASBAYULI",
 "sarsenbaev-daniyar": "SARSENBAYEV DANIYAR RUSTEM ULI",
 "seytnazarov-temirbek": "SEYTNAZAROV TEMIRBEK MAKSETOVICH",
 "shukirillaev-naurizbay": "SHUKIRILLAYEV NAURIZBAY ROMAN ULI",
 "tajimuratova-ziyada": "TAJIMURATOVA ZIYADA ABATBAEVNA",
 "temirxanova-aynura": "TEMIRXANOVA AYNUR BAXADIR-QIZI",
 "tulepov-sultan": "TULEPOV SULTAN POLATOVICH",
 "uteniyazova-abadan": "UTENIYAZOVA ABADAN REIPNAZAROVNA",
 "uteshova-gulbaxar": "UTESHOVA GULBAHAR JAKSIMURAT QIZI",
 "uzaqbaeva-aysanem": "UZAKBAYEVA AYSANEM ABUBAKIR QIZI",
 "xudaybergenova-qumar": "XUDAYBERGENOVA QUMAR AYBERGEN QIZI",
 "zaripbaev-ajinyaz": "ZARIPBAYEV AJINIYAZ JENISBAY ULI"
}

T = {
 "h": ("Búgin", "Today", "Bugun", "Сегодня"),
 "in": ("Keldi", "Arrived", "Keldi", "Пришёл(ла)"),
 "out": ("Ketti", "Left", "Ketdi", "Ушёл(ла)"),
 "hours": ("Jumıs waqtı", "Working hours", "Ish vaqti", "Рабочее время"),
 "worked": ("Isledi", "Worked", "Ishladi", "Отработал(а)"),
 "ot": ("+{t} qosımsha", "+{t} overtime", "+{t} qo‘shimcha", "+{t} сверхурочно"),
 "k_wh": ("jumıs saatı", "hours worked", "ish soati", "часов отработано"),
 "k_ot": ("qosımsha saat", "overtime", "qo‘shimcha soat", "сверхурочно"),
 "k_wd": ("kúnine ortasha", "average per day", "kuniga o‘rtacha", "в среднем за день"),
 "norm": ("Norma: kúnine {t}", "Norm: {t} a day", "Norma: kuniga {t}", "Норма: {t} в день"),
 "late": ("{n} min keshikti", "{n} min late", "{n} daqiqa kechikdi", "опоздание {n} мин"),
 "nw_now": ("Házir sabaqta", "Teaching now", "Hozir darsda", "Сейчас на уроке"),
 "nw_miss": ("Sabaqta bolıwı kerek", "Should be teaching now", "Darsda bo‘lishi kerak", "Должен(на) быть на уроке"),
 "nw_free": ("Házir bos", "Free now", "Hozir bo‘sh", "Сейчас свободен(на)"),
 "nw_p": ("{p}-sabaq", "lesson {p}", "{p}-dars", "{p}-й урок"),
 "nw_next": ("keyingi: {t} · {c}", "next: {t} · {c}", "keyingi: {t} · {c}", "далее: {t} · {c}"),
 "nw_done": ("Búgingi sabaqları tawsıldı", "Lessons done for today", "Bugungi darslari tugadi", "Уроки на сегодня закончились"),
 "nw_none": ("Búgin sabaǵı joq", "No lessons today", "Bugun darsi yo‘q", "Сегодня нет уроков"),
 "upd": ("Telegram-bot maǵlıwmatı · {t}", "From the attendance bot · {t}", "Telegram-bot ma’lumoti · {t}", "Данные Telegram-бота · {t}"),
 "h30": ("Sońǵı 30 kún", "Last 30 days", "So‘nggi 30 kun", "Последние 30 дней"),
 "k_p": ("kún keldi", "days present", "kun keldi", "дней в школе"),
 "k_l": ("ret keshikti", "times late", "marta kechikdi", "опозданий"),
 "k_a": ("kún kelmedi", "days absent", "kun kelmadi", "пропусков"),
 "k_e": ("kún sebepli", "days excused", "kun sababli", "по уважит. причине"),
 "k_avg": ("ortasha keliw waqtı", "average arrival", "o‘rtacha kelish vaqti", "в среднем приходит"),
 "full": ("Tolıq tariyx", "Full history", "To‘liq tarix", "Вся история"),
 "lg": (("Óz waqtında", "Keshikti", "Kelmedi", "Sebepli", "Dem alıs"), ("On time", "Late", "Absent", "Excused", "Day off"),
        ("O‘z vaqtida", "Kechikdi", "Kelmadi", "Sababli", "Dam olish"), ("Вовремя", "Опоздал(а)", "Отсутствовал(а)", "Уважит. причина", "Выходной")),
 "st": {
  "in": ("Mektepte", "At school", "Maktabda", "В школе"),
  "left": ("Jumıstan ketti", "Left for the day", "Ishdan ketdi", "Ушёл(ла) с работы"),
  "waiting": ("Ele kelgen joq", "Not arrived yet", "Hali kelmadi", "Ещё не пришёл(ла)"),
  "late_notice": ("Keshigip keledi", "Running late", "Kechikib keladi", "Задерживается"),
  "absent": ("Búgin kelmedi", "Absent today", "Bugun kelmadi", "Сегодня отсутствует"),
  "excused": ("Sebepli joq", "Away (excused)", "Sababli yo‘q", "Отсутствует по уважительной причине"),
  "off": ("Búgin jumıs kúni emes", "Not working today", "Bugun ish kuni emas", "Сегодня не работает"),
  "noout": ("Ketiwin belgilemedi", "No check-out", "Ketishni belgilamagan", "Не отметил(а) уход"),
 },
}

JS = ("<script>(function(){var b=document.getElementById('tpatt');if(!b||!window.fetch)return;"
      "var L=JSON.parse(b.dataset.l),N=b.dataset.n,q=function(s){return b.querySelector(s)};"
      "function row(k,v,x){var r=q('[data-r='+k+']');r.hidden=!v;if(v){r.querySelector('b').textContent=v;var e=r.querySelector('em');if(e){e.textContent=x||'';e.hidden=!x}}}"
      "function go(){fetch(b.dataset.u+'?view=today',{cache:'no-store'}).then(function(r){return r.json()}).then(function(d){"
      "var x=d&&d.t&&d.t[N];if(!x||!L.st[x.st]){b.hidden=true;return}"
      "b.dataset.st=x.st;q('.atst').textContent=L.st[x.st];"
      "row('in',x.in,x.late>0?L.late.replace('{n}',x.late):'');row('out',x.out);"
      "row('hours',x.from&&x.st!=='off'?x.from+' – '+x.to:'');"
      "function hm(m){return Math.floor(m/60)+':'+(m%60<10?'0':'')+m%60}"
      "row('worked',x.w?hm(x.w):'',x.ot?L.ot.replace('{t}',hm(x.ot)):'');"
      "q('.atupd').textContent=L.upd.replace('{t}',d.updated||'');b.hidden=false;nw()}).catch(function(){})}var Z=b.dataset.z?JSON.parse(b.dataset.z):null,w=q('.atnow');function mn(t){var a=t.split(':');return +a[0]*60+ +a[1]}function nw(){if(!Z||!w)return;var st=b.dataset.st,on=st==='in';if(st==='off'){w.hidden=true;return}var t=new Date(Date.now()+3e5*60),dy=(t.getUTCDay()+6)%7,m=t.getUTCHours()*60+t.getUTCMinutes(),ds=t.toISOString().slice(0,10),D=(Z.o||[]).some(function(x){return ds>=x[0]&&ds<=x[1]})?{}:Z.d[dy]||{},ps=Object.keys(D).map(Number).sort(function(a,c){return a-c}),cur=0,nx=0;ps.forEach(function(p){var bl=Z.b[p-1];if(!bl)return;if(m>=mn(bl[0])&&m<mn(bl[1]))cur=p;else if(mn(bl[0])>m&&!nx)nx=p});if(!on&&!cur){w.hidden=true;return}var a=w.querySelector('a'),s=w.querySelector('span'),sm=w.querySelector('small'),br=w.querySelector('u i');w.dataset.k=cur?'now':(nx?'free':'done');function cls(p){return D[p][0]}if(cur){var bl=Z.b[cur-1];a.textContent=cls(cur);a.href=Z.h+cls(cur).split(',')[0].toLowerCase()+'/';a.hidden=false;s.textContent=(on?L.nw_now:L.nw_miss)+' · '+D[cur][1];w.dataset.k=on?'now':'miss';sm.textContent=L.nw_p.replace('{p}',cur)+' · '+bl[0]+'–'+bl[1];br.parentNode.hidden=false;br.style.width=Math.round((m-mn(bl[0]))/(mn(bl[1])-mn(bl[0]))*100)+'%'}else{a.hidden=true;br.parentNode.hidden=true;s.textContent=!ps.length?L.nw_none:nx?L.nw_free:L.nw_done;sm.textContent=nx?L.nw_next.replace('{t}',Z.b[nx-1][0]).replace('{c}',cls(nx)+' · '+D[nx][1]):''}sm.hidden=!sm.textContent;w.hidden=false}setInterval(nw,30000);"
      "go();setInterval(go,120000)})();</script>")

HJS = ("<script>(function(){var b=document.getElementById('tphist');if(!b||!window.fetch)return;var L=JSON.parse(b.dataset.l),N=b.dataset.n,U=b.dataset.u;"
       "function get(m){return fetch(U+'?view=month&m='+m,{cache:'no-store'}).then(function(r){return r.json()})}"
       "function pm(m){var y=+m.slice(0,4),n=+m.slice(5,7)-1;if(!n){y--;n=12}return y+'-'+(n<10?'0':'')+n}"
       "function hm(m){return Math.floor(m/60)+':'+(m%60<10?'0':'')+m%60}"
       "function q(s){return b.querySelector(s)}"
       "get('').then(function(a){if(!a||!a.t||!a.t[N])return;return get(pm(a.month)).then(function(p){var D=[];"
       "[p,a].forEach(function(m){if(m&&m.days&&m.t&&m.t[N])m.days.forEach(function(k,i){if(k<=a.today)D.push([k,m.t[N][i]])})});"
       "D=D.slice(-30);var c={p:0,l:0,a:0,e:0,w:0,o:0,wd:0},mins=[],norm=0,maxW=0;"
       "D.forEach(function(x){var r=x[1];if(r&&r[7]>0&&!norm)norm=r[6]-r[7];if(r&&r[6]>maxW)maxW=r[6]});norm=norm||480;"
       "var top=Math.max(norm+90,maxW+20),bars=q('.hbars');bars.style.setProperty('--norm',(norm/top*100)+'%');"
       "D.forEach(function(x,j){var k=x[0],r=x[1],cl='nd',t=k.slice(8)+'.'+k.slice(5,7),w=0,o=0;"
       "if(r&&r[0]==='off'){cl='off';t+=' · '+L.lg[4]}else if(r){var st=r[0];"
       "if(st==='absent'){cl='ab';c.a++;t+=' · '+L.lg[2]}else if(st==='excused'){cl='ex';c.e++;t+=' · '+L.lg[3]}"
       "else if(r[1]){c.p++;w=r[6]||0;o=r[7]||0;c.w+=w;c.o+=o;if(w)c.wd++;var mm=r[1].split(':');mins.push(+mm[0]*60+ +mm[1]);if(r[3]>0){cl='lt';c.l++}else cl='ok';"
       "t+=' · '+r[1]+(r[2]?'–'+r[2]:'')+(w?' · '+L.worked+' '+hm(w):'')+(o?' (+'+hm(o)+')':'')+(r[3]>0?' · '+L.late.replace('{n}',r[3]):'')}else{cl='wt';t+=' · '+(L.st[st]||'')}}"
       "var col=document.createElement('div');col.className='hb '+cl;col.title=t;col.setAttribute('aria-label',t);col.tabIndex=0;"
       "var base=document.createElement('i'),ex=document.createElement('u');"
       "base.style.height=(w?Math.min(w,norm)/top*100:(cl==='ok'||cl==='lt'?18:cl==='ab'||cl==='ex'?10:3))+'%';ex.style.height=(o/top*100)+'%';"
       "col.appendChild(ex);col.appendChild(base);"
       "var d=document.createElement('small');d.textContent=(j%5===0||j===D.length-1)?+k.slice(8):'';col.appendChild(d);bars.appendChild(col)});"
       "if(!c.p&&!c.a&&!c.e)return;"
       "q('[data-k=p]').textContent=c.p;q('[data-k=l]').textContent=c.l;q('[data-k=a]').textContent=c.a;q('[data-k=e]').textContent=c.e;"
       "if(mins.length){var v=Math.round(mins.reduce(function(x,y){return x+y},0)/mins.length);q('[data-k=avg]').textContent=(v/60<10?'0':'')+Math.floor(v/60)+':'+(v%60<10?'0':'')+v%60}"
       "q('[data-k=wh]').textContent=hm(c.w);q('[data-k=ot]').textContent=(c.o?'+':'')+hm(c.o);"
       "q('[data-k=wd]').textContent=c.wd?hm(Math.round(c.w/c.wd)):'—';q('.hnorm').textContent=L.norm.replace('{t}',hm(norm));"
       "b.hidden=false})}).catch(function(){})})();</script>")

I_CLOCK = '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'
I_SUN = '<path d="M12 3v2M12 19v2M5 12H3M21 12h-2M6.300 6.300l-1.400-1.400M19.100 19.100l-1.400-1.400M6.300 17.700l-1.400 1.400M19.100 4.900l-1.400 1.400"/><circle cx="12" cy="12" r="4"/>'
I_SUM = '<path d="M4 20h16M7 16V9M12 16V5M17 16v-4"/>'
I_PLUS = '<path d="M12 5v14M5 12h14"/><circle cx="12" cy="12" r="10" stroke-opacity=".35"/>'

def history(slug, i, svg, icon, href):
    """Last 30 days of the teacher: attendance counts, hours / overtime panel and a daily bar chart
    (filled in by the script from the bot's month data)."""
    n = BOT.get(slug)
    if not n:
        return ""
    esc = _html.escape
    L = {"st": {k: v[i] for k, v in T["st"].items()}, "late": T["late"][i], "lg": T["lg"][i], "worked": T["worked"][i], "norm": T["norm"][i]}
    tile = lambda k, lab, c: f'<div style="--ac:{c}"><b data-k="{k}">0</b><span>{lab}</span></div>'
    big = lambda k, lab, ic, c: f'<div class="hbig" style="--ac:{c}"><span class="hbi">{svg(ic, 20)}</span><b data-k="{k}">—</b><span>{lab}</span></div>'
    leg = ("".join(f'<span><i class="{c}"></i>{t}</span>' for c, t in zip(("ok", "lt", "ab", "ex", "off"), T["lg"][i]))
           + f'<span><i class="ot"></i>{T["k_ot"][i].capitalize()}</span>')
    return (f'<section class="card tphist" id="tphist" hidden data-u="{URL}" data-n="{esc(n)}" data-l="{esc(json.dumps(L, ensure_ascii=False))}">'
            f'<h3>{svg(icon, 20)} {T["h30"][i]}</h3>'
            f'<div class="htiles">' + tile("p", T["k_p"][i], "#15803d") + tile("l", T["k_l"][i], "#d97706")
            + tile("a", T["k_a"][i], "#a3202c") + tile("e", T["k_e"][i], "#7c3aed") + '</div>'
            f'<div class="hpanel"><div class="hbigs">'
            + big("avg", T["k_avg"][i], I_SUN, "#2a7fd1") + big("wd", T["k_wd"][i], I_CLOCK, "#0e7490")
            + big("wh", T["k_wh"][i], I_SUM, "#0b5f78") + big("ot", T["k_ot"][i], I_PLUS, "#be185d")
            + f'</div><div class="hchart"><div class="hbars" role="img" aria-label="{T["h30"][i]}"></div><span class="hnorm"></span></div></div>'
            f'<p class="hleg">{leg}</p>'
            f'<p><a class="btn s" href="{href("teachers/today/")}#m">{T["full"][i]} →</a></p></section>' + HJS)

def card(slug, i, svg, icon, lessons=None, chref=""):
    """Hidden card; the script fills it in and shows it when the bot has data for this teacher."""
    n = BOT.get(slug)
    if not n:
        return ""
    L = {"st": {k: v[i] for k, v in T["st"].items()}, "late": T["late"][i], "upd": T["upd"][i], "ot": T["ot"][i]}
    esc = _html.escape
    L.update({k: T[k][i] for k in T if k.startswith("nw_")})
    # lessons = {day 0-4: {period: [classes, subject]}}, bells, o = days without lessons (schoolcal); lets the page show which class they teach right now
    z = f' data-z="{esc(json.dumps(lessons, ensure_ascii=False, separators=(",", ":")))}"' if lessons else ""
    nowp = ('<p class="atnow" hidden><a class="atcls"></a><span></span><small></small><u hidden><i></i></u></p>' if lessons else "")
    esc = _html.escape
    r = lambda k, x="": f'<li data-r="{k}" hidden><span>{T[k][i]}</span><b></b>{x}</li>'
    return (f'<section class="card tpatt" id="tpatt" hidden data-u="{URL}" data-n="{esc(n)}" data-l="{esc(json.dumps(L, ensure_ascii=False))}"{z} aria-live="polite">'
            f'<h3>{svg(icon, 20)} {T["h"][i]} <span class="atst"></span></h3>{nowp}'
            f'<ul>{r("in", "<em hidden></em>")}{r("out")}{r("worked", "<em class=\"ot\" hidden></em>")}{r("hours")}</ul><p class="atupd"></p></section>' + JS)
