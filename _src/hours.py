# Hours ranking page (teachers/hours/): teachers ranked by hours worked, overtime, days present, lateness
# or average arrival, for this week / this month / last 30 days / any month. The list is built here; the
# numbers come in the browser from the Telegram attendance bot's read-only month data (see attendance.py).
# Address keeps the state, e.g. #p=30&s=ot&d=asc  or  #p=2026-11
import html as _html, json
from teachers import TEACHERS, SUBJECTS
import tprofile as TP
import attendance as ATT

SUB = "teachers/hours/"
L = lambda a, b, c, d: (a, b, c, d)
esc = _html.escape
NAME = L("Jumıs saatları", "Hours worked", "Ish soatlari", "Отработанные часы")
TAB = L("Saatlar", "Hours", "Soatlar", "Часы")
DESC = L("Kegeyli rayonı qánigelestirilgen mektebi muǵallimleriniń islegen saatları hám qosımsha saatları: hápte, ay hám sońǵı 30 kún boyınsha reyting — Telegram-bot maǵlıwmatı.",
         "Hours worked and overtime of Kegeyli District Specialized School’s teachers, ranked by week, month or the last 30 days — from the Telegram attendance bot.",
         "Kegeyli tumani ixtisoslashtirilgan maktabi o‘qituvchilarining ishlagan va qo‘shimcha soatlari: hafta, oy va so‘nggi 30 kun bo‘yicha reyting — Telegram-bot ma’lumoti.",
         "Отработанные и сверхурочные часы учителей Кегейлийской специализированной школы: рейтинг за неделю, месяц и последние 30 дней — данные Telegram-бота.")
T = {
 "lead": L("Saatlar Telegram-bot arqalı belgilengen keliw hám ketiw waqıtlarınan esaplanadı. Kúnine {n} saattan artıǵı — qosımsha saat. Ketiwin belgilemegen kúnler saatqa qosılmaydı.",
           "Hours are calculated from the check-in and check-out times recorded with the Telegram bot. Anything over {n} hours a day is overtime. Days without a check-out are not counted.",
           "Soatlar Telegram-bot orqali belgilangan kelish va ketish vaqtlaridan hisoblanadi. Kuniga {n} soatdan ortig‘i — qo‘shimcha soat. Ketishni belgilamagan kunlar hisoblanmaydi.",
           "Часы считаются по времени прихода и ухода, отмеченному в Telegram-боте. Всё сверх {n} часов в день — сверхурочно. Дни без отметки ухода не учитываются."),
 "p_week": L("Usı hápte", "This week", "Shu hafta", "Эта неделя"),
 "p_pweek": L("Ótken hápte", "Last week", "O‘tgan hafta", "Прошлая неделя"),
 "p_month": L("Usı ay", "This month", "Shu oy", "Этот месяц"),
 "p_pmonth": L("Ótken ay", "Last month", "O‘tgan oy", "Прошлый месяц"),
 "p_30": L("Sońǵı 30 kún", "Last 30 days", "So‘nggi 30 kun", "Последние 30 дней"),
 "p_pick": L("Aydı saylaw", "Pick a month", "Oyni tanlash", "Выбрать месяц"),
 "sort": L("Tártip", "Sort by", "Saralash", "Сортировка"),
 "s_wh": L("Islegen saatı", "Hours worked", "Ishlagan soati", "Отработано часов"),
 "s_ot": L("Qosımsha saat", "Overtime", "Qo‘shimcha soat", "Сверхурочно"),
 "s_avg": L("Kúnine ortasha", "Average per day", "Kuniga o‘rtacha", "В среднем за день"),
 "s_days": L("Kelgen kúnleri", "Days present", "Kelgan kunlari", "Дней в школе"),
 "s_late": L("Keshigiwler", "Times late", "Kechikishlar", "Опоздания"),
 "s_arr": L("Ortasha keliw waqtı", "Average arrival", "O‘rtacha kelish vaqti", "Среднее время прихода"),
 "s_name": L("Atı boyınsha", "Name", "Ismi bo‘yicha", "По имени"),
 "desc": L("Kóbinen azǵa", "High to low", "Ko‘pdan ozga", "По убыванию"),
 "asc": L("Azdan kópke", "Low to high", "Ozdan ko‘pga", "По возрастанию"),
 "search": L("Muǵallimdi izlew…", "Find a teacher…", "O‘qituvchini qidirish…", "Найти учителя…"),
 "k_total": L("jámi islengen saat", "total hours worked", "jami ishlangan soat", "всего отработано часов"),
 "k_ot": L("jámi qosımsha saat", "total overtime", "jami qo‘shimcha soat", "всего сверхурочно"),
 "k_avg": L("bir muǵallimge ortasha", "average per teacher", "bir o‘qituvchiga o‘rtacha", "в среднем на учителя"),
 "k_top": L("eń kóp islegen", "most hours", "eng ko‘p ishlagan", "больше всех часов"),
 "k_topot": L("eń kóp qosımsha", "most overtime", "eng ko‘p qo‘shimcha", "больше всех сверхурочно"),
 "c_wh": L("saat", "hours", "soat", "часов"),
 "c_ot": L("qosımsha", "overtime", "qo‘shimcha", "сверхур."),
 "c_days": L("kún", "days", "kun", "дней"),
 "c_avg": L("kúnine", "per day", "kuniga", "в день"),
 "c_late": L("keshigiw", "late", "kechikish", "опозд."),
 "c_arr": L("ortasha keliw", "avg arrival", "o‘rtacha kelish", "ср. приход"),
 "none": L("Bul dáwirde saat esaplanbadı.", "No hours recorded in this period yet.", "Bu davrda soat hisoblanmadi.", "За этот период часов пока нет."),
 "nomatch": L("Hesh kim tabılmadı.", "No one matches.", "Hech kim topilmadi.", "Никого не найдено."),
 "nobot": L("Botqa qosılmaǵan {n} muǵallim bul dizimde joq.", "{n} teachers not on the bot yet are not listed.",
            "Botga ulanmagan {n} nafar o‘qituvchi bu ro‘yxatda yo‘q.", "{n} учителей, ещё не подключённых к боту, не показаны."),
 "fail": L("Bot penen baylanıs bolmadı. Bir azdan keyin qayta urınıp kóriń.", "Couldn’t reach the bot. Please try again shortly.",
           "Bot bilan bog‘lanib bo‘lmadi. Birozdan keyin qayta urinib ko‘ring.", "Не удалось связаться с ботом. Попробуйте чуть позже."),
}
SORTS = ["wh", "ot", "avg", "days", "late", "arr", "name"]
I_TROPHY = '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>'
I_SUM = '<path d="M4 20h16M7 16V9M12 16V5M17 16v-4"/>'
I_PLUS = '<path d="M12 5v14M5 12h14"/>'
I_USERS = '<circle cx="9" cy="8" r="3"/><path d="M3 20c.5-3.500 3-5.500 6-5.500s5.500 2 6 5.500"/><path d="M16 6a3 3 0 0 1 0 5.500M18 14.500c1.700.8 2.700 2.500 3 5"/>'
I_FIRE = '<path d="M12 3c1 3 4 4.500 4 9a4 4 0 0 1-8 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-5 0-8z"/>'
I_SORT = '<path d="M7 4v16M3 16l4 4 4-4M17 20V4M13 8l4-4 4 4"/>'

def _svg(p, s=20):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'

def body(lang, h, up):
    i = TP.LANGS.index(lang)
    rows = []
    for j, t in enumerate(TEACHERS):
        sl = TP.slug(t[0]); nm = TP.name(j, lang)
        ini = "".join(w[0] for w in nm.split()[:2])
        n = ATT.BOT.get(sl, "")
        rows.append((nm, f'<li class="hr" data-n="{esc(n)}" data-q="{esc(nm.lower())}" hidden>'
                     f'<span class="hrk"></span>'
                     f'<a class="hrp" href="{h(TP.sub_of(j))}"><span class="mnav">{TP.small(t[0], up, "", ini)}</span>'
                     f'<span class="hrn"><b>{esc(nm)}</b><small>{SUBJECTS[t[1]][lang]}</small></span></a>'
                     f'<span class="hrbar"><i class="b"></i><i class="o"></i></span>'
                     f'<span class="hrv wh"><b></b><small>{T["c_wh"][i]}</small></span>'
                     f'<span class="hrv ot"><b></b><small>{T["c_ot"][i]}</small></span>'
                     f'<span class="hrv avg"><b></b><small>{T["c_avg"][i]}</small></span>'
                     f'<span class="hrv days"><b></b><small>{T["c_days"][i]}</small></span>'
                     f'<span class="hrv late"><b></b><small>{T["c_late"][i]}</small></span>'
                     f'<span class="hrv arr"><b></b><small>{T["c_arr"][i]}</small></span></li>'))
    rows = "".join(r for _, r in sorted(rows))
    periods = [("week", T["p_week"][i]), ("pweek", T["p_pweek"][i]), ("month", T["p_month"][i]), ("pmonth", T["p_pmonth"][i]), ("30", T["p_30"][i])]
    pchips = "".join(f'<button type="button" class="hpp" data-p="{k}" aria-pressed="false">{t}</button>' for k, t in periods)
    sorts = "".join(f'<option value="{k}">{T["s_" + k][i]}</option>' for k in SORTS)
    L_ = {"nobot": T["nobot"][i], "none": T["none"][i], "fail": T["fail"][i], "nomatch": T["nomatch"][i]}
    card = lambda k, lab, ic, c: (f'<div class="hsum" style="--ac:{c}"><span class="hbi">{_svg(ic)}</span>'
                                  f'<b data-k="{k}">—</b><span class="hsl">{lab}</span><em data-k="{k}n"></em></div>')
    return (f'<p>{T["lead"][i].format(n=8)}</p>'
            f'<section class="hrwrap" id="hrs" data-u="{ATT.URL}" data-l="{esc(json.dumps(L_, ensure_ascii=False))}">'
            f'<div class="hptop"><div class="hpps" role="group">{pchips}'
            f'<label class="hpm"><span>{T["p_pick"][i]}</span><input type="month" class="hpmi" aria-label="{T["p_pick"][i]}"></label></div>'
            f'<p class="hrange" role="status"></p></div>'
            f'<div class="hsums">' + card("tot", T["k_total"][i], I_SUM, "#0b5f78") + card("tot_ot", T["k_ot"][i], I_PLUS, "#be185d")
            + card("avg", T["k_avg"][i], I_USERS, "#0e7490") + card("top", T["k_top"][i], I_TROPHY, "#d4a017")
            + card("topot", T["k_topot"][i], I_FIRE, "#c2410c") + '</div>'
            f'<div class="hrbar2"><label class="hrsort">{_svg(I_SORT, 18)}<span>{T["sort"][i]}</span><select class="hrs">{sorts}</select></label>'
            f'<div class="hrdir" role="group"><button type="button" data-d="desc" aria-pressed="true">{T["desc"][i]}</button>'
            f'<button type="button" data-d="asc" aria-pressed="false">{T["asc"][i]}</button></div>'
            f'<input type="search" class="mnq hrq" placeholder="{T["search"][i]}" aria-label="{T["search"][i]}"></div>'
            f'<div class="card hrcard"><ol class="hrl" aria-live="polite">{rows}</ol><p class="hrmsg" hidden></p></div>'
            f'<p class="note hrnb"></p></section>' + JS)

JS = ("<script>(function(){var w=document.getElementById('hrs');if(!w||!window.fetch)return;var L=JSON.parse(w.dataset.l),U=w.dataset.u,"
      "R=[].slice.call(w.querySelectorAll('.hr')),ol=w.querySelector('.hrl'),P='month',S='wh',D='desc',Q='',M={},seq=0,TODAY,mi=w.querySelector('.hpmi'),sel=w.querySelector('.hrs');"
      "function $(s){return w.querySelector(s)}function pad(n){return(n<10?'0':'')+n}"
      "function iso(d){return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())}"
      "function kd(k){return new Date(+k.slice(0,4),+k.slice(5,7)-1,+k.slice(8))}"
      "function add(k,n){var d=kd(k);d.setDate(d.getDate()+n);return iso(d)}"
      "function mon(k){var d=kd(k);d.setDate(d.getDate()-(d.getDay()+6)%7);return iso(d)}"
      "function hm(m){m=Math.round(m);return Math.floor(m/60)+':'+pad(m%60)}"
      "function dm(k){return k.slice(8)+'.'+k.slice(5,7)+'.'+k.slice(0,4)}"
      "function month(m){var c=M[m];if(c&&(m<TODAY.slice(0,7)||c.t0>Date.now()-120000))return Promise.resolve(c.d);"
      "return fetch(U+'?view=month&m='+m,{cache:'no-store'}).then(function(r){return r.json()}).then(function(d){if(!d||!d.t)throw 0;M[m]={d:d,t0:Date.now()};return d})}"
      "function range(){var t=TODAY,a,b;if(P==='week'){a=mon(t);b=t}else if(P==='pweek'){a=add(mon(t),-7);b=add(a,6)}"
      "else if(P==='month'){a=t.slice(0,8)+'01';b=t}else if(P==='pmonth'){var d=kd(t.slice(0,8)+'01');d.setDate(0);b=iso(d);a=b.slice(0,8)+'01'}"
      "else if(P==='30'){a=add(t,-29);b=t}else{a=P+'-01';var e=kd(a);e.setMonth(e.getMonth()+1);e.setDate(0);b=iso(e);if(b>t)b=t}return[a,b]}"
      "function load(){var my=++seq,r=range(),a=r[0],b=r[1],ms=[];for(var k=a;k<=b;k=add(k,1)){var m=k.slice(0,7);if(ms.indexOf(m)<0)ms.push(m)}"
      "w.classList.add('busy');w.querySelectorAll('.hpp').forEach(function(x){x.setAttribute('aria-pressed',x.dataset.p===P?'true':'false')});"
      "mi.value=/^\\d{4}-\\d{2}$/.test(P)?P:'';$('.hpm').classList.toggle('on',/^\\d{4}-\\d{2}$/.test(P));"
      "$('.hrange').textContent=dm(a)+' – '+dm(b);"
      "Promise.all(ms.map(month)).then(function(ds){if(my!==seq)return;var A={},known={},upd='';"
      "ds.forEach(function(d){upd=d.updated;Object.keys(d.t).forEach(function(n){known[n]=1;var s=A[n]=A[n]||{wh:0,ot:0,days:0,wd:0,late:0,am:0};"
      "d.days.forEach(function(k,i){if(k<a||k>b)return;var x=d.t[n][i];if(!x||!x[1])return;s.days++;if(x[3]>0)s.late++;"
      "var p=x[1].split(':');s.am+=+p[0]*60+ +p[1];if(x[6]){s.wh+=x[6];s.ot+=x[7]||0;s.wd++}})})});"
      "R.forEach(function(r){var s=A[r.dataset.n];r.S=s?{wh:s.wh,ot:s.ot,days:s.days,late:s.late,avg:s.wd?s.wh/s.wd:0,arr:s.days?s.am/s.days:0}:null;r.dataset.on=s?'1':''});"
      "var on=R.filter(function(r){return r.S}),mx=Math.max.apply(null,on.map(function(r){return r.S.wh}).concat([1]));"
      "on.forEach(function(r){var s=r.S,q=function(c){return r.querySelector(c+' b')};"
      "q('.wh').textContent=s.wh?hm(s.wh):'—';q('.ot').textContent=s.ot?'+'+hm(s.ot):'—';q('.avg').textContent=s.avg?hm(s.avg):'—';"
      "q('.days').textContent=s.days;q('.late').textContent=s.late;q('.arr').textContent=s.days?hm(s.arr):'—';"
      "r.querySelector('.hrbar .b').style.width=((s.wh-s.ot)/mx*100)+'%';r.querySelector('.hrbar .o').style.width=(s.ot/mx*100)+'%'});"
      "var tot=on.reduce(function(p,r){return p+r.S.wh},0),tot_ot=on.reduce(function(p,r){return p+r.S.ot},0),wk=on.filter(function(r){return r.S.wh});"
      "function best(f){var b=null;wk.forEach(function(r){if(r.S[f]>0&&(!b||r.S[f]>b.S[f]))b=r});return b}"
      "var t1=best('wh'),t2=best('ot');function nm(r){return r?r.querySelector('.hrn b').textContent:''}"
      "$('[data-k=tot]').textContent=hm(tot);$('[data-k=tot_ot]').textContent=(tot_ot?'+':'')+hm(tot_ot);$('[data-k=avg]').textContent=wk.length?hm(tot/wk.length):'—';"
      "$('[data-k=top]').textContent=t1?hm(t1.S.wh):'—';$('[data-k=topn]').textContent=nm(t1);$('[data-k=topot]').textContent=t2?'+'+hm(t2.S.ot):'—';$('[data-k=topotn]').textContent=nm(t2);"
      "var nb=R.filter(function(r){return!known[r.dataset.n]}).length;$('.hrnb').textContent=nb?L.nobot.replace('{n}',nb):'';"
      "$('.hrcard').dataset.empty=tot?'':'1';w.classList.remove('busy');render()}).catch(function(){if(my===seq){w.classList.remove('busy');$('.hrmsg').hidden=false;$('.hrmsg').textContent=L.fail}})}"
      "function render(){var on=R.filter(function(r){return r.S}),f=S;"
      "on.sort(function(p,q){if(f==='name')return D==='asc'?p.dataset.q.localeCompare(q.dataset.q):q.dataset.q.localeCompare(p.dataset.q);"
      "var a=p.S[f],b=q.S[f];if(f==='arr'||f==='avg'){if(!a)a=D==='desc'?-1:1e9;if(!b)b=D==='desc'?-1:1e9}"
      "return(D==='desc'?b-a:a-b)||p.dataset.q.localeCompare(q.dataset.q)});"
      "var n=0;R.forEach(function(r){r.hidden=true});on.forEach(function(r){ol.appendChild(r);var ok=!Q||r.dataset.q.indexOf(Q)>=0;r.hidden=!ok;if(ok){n++;"
      "var k=r.querySelector('.hrk');k.textContent=n;k.className='hrk'+(f!=='name'&&!Q&&n<=3&&r.S[f==='arr'?'days':f]?' m'+n:'')}});"
      "w.querySelectorAll('.hrv').forEach(function(x){x.classList.toggle('act',x.classList.contains(f))});"
      "var msg=$('.hrmsg'),em=$('.hrcard').dataset.empty==='1';msg.hidden=!em&&n>0;msg.textContent=em?L.none:L.nomatch;"
      "var hs='#p='+P+(S!=='wh'?'&s='+S:'')+(D!=='desc'?'&d='+D:'');if(location.hash!==hs)history.replaceState(null,'',hs)}"
      "w.querySelectorAll('.hpp').forEach(function(b){b.addEventListener('click',function(){P=b.dataset.p;load()})});"
      "mi.addEventListener('change',function(){if(mi.value&&mi.value<=TODAY.slice(0,7)){P=mi.value;load()}});"
      "sel.addEventListener('change',function(){S=sel.value;D=S==='arr'||S==='name'?'asc':'desc';syncD();render()});"
      "function syncD(){w.querySelectorAll('.hrdir button').forEach(function(x){x.setAttribute('aria-pressed',x.dataset.d===D?'true':'false')})}"
      "w.querySelectorAll('.hrdir button').forEach(function(b){b.addEventListener('click',function(){D=b.dataset.d;syncD();render()})});"
      "$('.hrq').addEventListener('input',function(e){Q=e.target.value.trim().toLowerCase();render()});"
      "var d=new Date(Date.now()+5*3600000);TODAY=d.getUTCFullYear()+'-'+pad(d.getUTCMonth()+1)+'-'+pad(d.getUTCDate());mi.max=TODAY.slice(0,7);"
      "location.hash.slice(1).split('&').forEach(function(x){var kv=x.split('=');if(kv[0]==='p'&&/^(week|pweek|month|pmonth|30|\\d{4}-\\d{2})$/.test(kv[1]))P=kv[1];"
      "if(kv[0]==='s'&&/^(wh|ot|avg|days|late|arr|name)$/.test(kv[1]))S=kv[1];if(kv[0]==='d'&&/^(asc|desc)$/.test(kv[1]))D=kv[1]});"
      "sel.value=S;syncD();load()})();</script>")
