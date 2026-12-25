# Attendance monitor page (teachers/today/): live status of every teacher today, any past day (date
# picker), and a month grid like the tabel. The list of teachers is built here; statuses and times are
# fetched in the browser from the Telegram attendance bot's read-only endpoint (see attendance.py):
# ?view=today (refreshes every minute) and ?view=month&m=YYYY-MM (past days and the month grid).
# Address: #2026-12-01 opens a day, #m=2026-12 (or #m) opens a month.
import html as _html, json
from teachers import TEACHERS, SUBJECTS
import tprofile as TP
import attendance as ATT

SUB = "teachers/today/"
L = lambda a, b, c, d: (a, b, c, d)
esc = _html.escape
NAME = L("Muǵallimler qatnası", "Teacher attendance", "O‘qituvchilar davomati", "Посещаемость учителей")
TAB = L("Qatnas", "Attendance", "Davomat", "Посещаемость")
DESC = L("Kegeyli rayonı qánigelestirilgen mektebi muǵallimleriniń qatnası: búgin kim mektepte, keliw hám ketiw waqıtları, kúnlik hám aylıq tariyx — Telegram-bot maǵlıwmatı.",
         "Attendance of Kegeyli District Specialized School’s teachers: who is at school today, arrival and leaving times, daily and monthly history — from the Telegram attendance bot.",
         "Kegeyli tumani ixtisoslashtirilgan maktabi o‘qituvchilari davomati: bugun kim maktabda, kelish va ketish vaqtlari, kunlik va oylik tarix — Telegram-bot ma’lumoti.",
         "Посещаемость учителей Кегейлийской специализированной школы: кто сегодня в школе, время прихода и ухода, история по дням и месяцам — данные Telegram-бота.")
T = {
 "lead": L("Muǵallimler Telegram-bot arqalı mektepke kelgende hám ketkende belgi qaldıradı. Búgingi dizim hár minutta ózi jańalanadı; ótken kúnlerdi hám aylardı da kóriwge boladı.",
           "Teachers check in and out with the school’s Telegram bot. Today’s list updates itself every minute, and you can look back at any past day or month.",
           "O‘qituvchilar maktabga kelganda va ketganda Telegram-bot orqali belgi qo‘yadi. Bugungi ro‘yxat har daqiqada yangilanadi, o‘tgan kunlar va oylarni ham ko‘rish mumkin.",
           "Учителя отмечают приход и уход через Telegram-бот школы. Сегодняшний список обновляется каждую минуту; можно посмотреть любой прошедший день или месяц."),
 "day": L("Kún", "Day", "Kun", "День"),
 "month": L("Ay", "Month", "Oy", "Месяц"),
 "week": L("Hápte", "Week", "Hafta", "Неделя"),
 "avg": L("Ortasha keliw", "Avg arrival", "O‘rtacha kelish", "Ср. приход"),
 "th_w": L("Isledi", "Worked", "Ishladi", "Отработано"),
 "t_h": L("Jámi saat", "Hours", "Jami soat", "Часы"),
 "t_ot": L("Qosımsha", "Overtime", "Qo‘shimcha", "Сверхур."),
 "today": L("Búgin", "Today", "Bugun", "Сегодня"),
 "prev": L("Aldınǵı", "Previous", "Oldingi", "Назад"),
 "next": L("Keyingi", "Next", "Keyingi", "Вперёд"),
 "all": L("Barlıǵı", "All", "Barchasi", "Все"),
 "late_k": L("Keshikkenler", "Late", "Kechikkanlar", "Опоздали"),
 "nobot": L("Botqa qosılmaǵan", "Not on the bot yet", "Botga ulanmagan", "Не подключены к боту"),
 "nodata": L("Maǵlıwmat joq", "No data", "Ma’lumot yo‘q", "Нет данных"),
 "offd": L("Dem alıs kúni", "Day off", "Dam olish kuni", "Выходной"),
 "search": L("Muǵallimdi izlew…", "Find a teacher…", "O‘qituvchini qidirish…", "Найти учителя…"),
 "th_t": L("Muǵallim", "Teacher", "O‘qituvchi", "Учитель"),
 "th_s": L("Jaǵdayı", "Status", "Holati", "Статус"),
 "th_in": L("Keldi", "Arrived", "Keldi", "Пришёл"),
 "th_out": L("Ketti", "Left", "Ketdi", "Ушёл"),
 "th_h": L("Jumıs waqtı", "Hours", "Ish vaqti", "Часы"),
 "tot": L(("Keldi", "Keshikti", "Kelmedi", "Sebepli"), ("Present", "Late", "Absent", "Excused"),
          ("Keldi", "Kechikdi", "Kelmadi", "Sababli"), ("Был(а)", "Опозд.", "Отсут.", "Уваж.")),
 "m_note": L("Kúnge basıń — sol kúnniń tolıq dizimi ashıladı.", "Tap a day to open that day’s full list.",
             "Kunni bosing — o‘sha kunning to‘liq ro‘yxati ochiladi.", "Нажмите на день — откроется полный список за этот день."),
 "m_nobot": L("Botqa qosılmaǵan {n} muǵallim bul kestede kórsetilmeydi.", "{n} teachers not on the bot yet are not shown in this grid.",
              "Botga ulanmagan {n} nafar o‘qituvchi bu jadvalda ko‘rsatilmaydi.", "{n} учителей, ещё не подключённых к боту, в таблице не показаны."),
 "loading": L("Bot maǵlıwmatı júklenbekte…", "Loading data from the bot…", "Bot ma’lumoti yuklanmoqda…", "Загружаем данные бота…"),
 "fail": L("Bot penen baylanıs bolmadı. Bir azdan keyin qayta urınıp kóriń.", "Couldn’t reach the bot. Please try again shortly.",
           "Bot bilan bog‘lanib bo‘lmadi. Birozdan keyin qayta urinib ko‘ring.", "Не удалось связаться с ботом. Попробуйте чуть позже."),
 "none": L("Hesh kim tabılmadı.", "No one matches.", "Hech kim topilmadi.", "Никого не найдено."),
 "dshort": L(("Dú", "Si", "Sá", "Pi", "Ju", "Sh", "Ek"), ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"),
             ("Du", "Se", "Ch", "Pa", "Ju", "Sh", "Ya"), ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс")),
}
ORDER = ["in", "late_notice", "waiting", "absent", "excused", "left", "noout", "off", "nodata"]
COL = {"in": "#15803d", "left": "#2a7fd1", "noout": "#0e7490", "waiting": "#d97706", "late_notice": "#d97706", "absent": "#a3202c",
       "excused": "#7c3aed", "off": "#5b6472", "nodata": "#94a3b8", "nobot": "#94a3b8"}
I_L = '<path d="M15 6l-6 6 6 6"/>'
I_R = '<path d="M9 6l6 6-6 6"/>'

def _svg(p):
    return f'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'

def body(lang, h, up):
    i = TP.LANGS.index(lang)
    rows = []
    for j, t in enumerate(TEACHERS):
        sl = TP.slug(t[0]); nm = TP.name(j, lang)
        ini = "".join(w[0] for w in nm.split()[:2])
        rows.append((nm, f'<tr data-n="{esc(ATT.BOT.get(sl, ""))}" data-q="{esc(nm.lower())}" data-st="nobot" data-h="{h(TP.sub_of(j))}">'
                     f'<td><a class="mnp" href="{h(TP.sub_of(j))}"><span class="mnav">{TP.small(t[0], up, "", ini)}</span>'
                     f'<span><b>{esc(nm)}</b><small>{SUBJECTS[t[1]][lang]}</small></span></a></td>'
                     f'<td><span class="mnst">{T["nobot"][i]}</span></td><td class="mnin" data-h="{T["th_in"][i]}"></td>'
                     f'<td class="mnout" data-h="{T["th_out"][i]}"></td><td class="mnw" data-h="{T["th_w"][i]}"></td><td class="mnh"></td></tr>'))
    rows = "".join(r for _, r in sorted(rows))
    st = {k: v[i] for k, v in ATT.T["st"].items()}
    st.update(nobot=T["nobot"][i], nodata=T["nodata"][i])
    L_ = {"st": st, "offd": T["offd"][i], "late": ATT.T["late"][i], "upd": ATT.T["upd"][i], "fail": T["fail"][i], "order": ORDER + ["nobot"],
          "tot": T["tot"][i], "lg": ATT.T["lg"][i], "ds": T["dshort"][i], "mnobot": T["m_nobot"][i], "th": T["th_t"][i], "loading": T["loading"][i], "avg": T["avg"][i], "th_h2": T["t_h"][i], "th_ot": T["t_ot"][i], "ot": ATT.T["ot"][i]}
    keys = ORDER + ["nobot"]
    chips = (f'<button type="button" class="mnf" data-f="" aria-pressed="true">{T["all"][i]} <em>{len(TEACHERS)}</em></button>'
             + "".join(f'<button type="button" class="mnf" data-f="{k}" aria-pressed="false" style="--ac:{COL[k]}" hidden><i></i><span>{st[k]}</span> <em>0</em></button>' for k in keys)
             + f'<button type="button" class="mnf" data-f="late" aria-pressed="false" style="--ac:#a3202c" hidden><i></i>{T["late_k"][i]} <em>0</em></button>')
    leg = "".join(f'<span><i class="{c}"></i>{t}</span>' for c, t in zip(("ok", "lt", "ab", "ex", "off"), ATT.T["lg"][i]))
    return (f'<p>{T["lead"][i]}</p>'
            f'<section class="mnwrap" id="mn" data-u="{ATT.URL}" data-l="{esc(json.dumps(L_, ensure_ascii=False))}">'
            f'<div class="mnnav"><div class="mnmode" role="group"><button type="button" data-m="day" aria-pressed="true">{T["day"][i]}</button>'
            f'<button type="button" data-m="week" aria-pressed="false">{T["week"][i]}</button><button type="button" data-m="month" aria-pressed="false">{T["month"][i]}</button></div>'
            f'<div class="mnpick"><button type="button" class="mnarr" data-d="-1" aria-label="{T["prev"][i]}">{_svg(I_L)}</button>'
            f'<input type="date" class="mndate" aria-label="{T["day"][i]}"><input type="month" class="mnmonth" aria-label="{T["month"][i]}" hidden>'
            f'<button type="button" class="mnarr" data-d="1" aria-label="{T["next"][i]}">{_svg(I_R)}</button>'
            f'<button type="button" class="mntoday">{T["today"][i]}</button></div></div>'
            f'<div class="mnday"><div class="mnbar"><div class="mnchips">{chips}</div>'
            f'<input type="search" class="mnq" placeholder="{T["search"][i]}" aria-label="{T["search"][i]}"></div>'
            f'<p class="mnupd" role="status">{T["loading"][i]}</p>'
            f'<div class="card mntbl"><table><thead><tr><th>{T["th_t"][i]}</th><th>{T["th_s"][i]}</th><th>{T["th_in"][i]}</th><th>{T["th_out"][i]}</th><th>{T["th_w"][i]}</th><th>{T["th_h"][i]}</th></tr></thead>'
            f'<tbody>{rows}</tbody></table><p class="mnnone" hidden>{T["none"][i]}</p></div></div>'
            f'<div class="mnwk" hidden><p class="mnupd3" role="status"></p><div class="card mnweek"></div>'
            f'<p class="hleg">{leg}</p><p class="note">{T["m_note"][i]}</p></div>'
            f'<div class="mnmon" hidden><p class="mnupd2" role="status"></p><div class="card mngrid"></div>'
            f'<p class="hleg">{leg}</p><p class="note">{T["m_note"][i]} <span class="mnnb"></span></p></div>'
            f'</section>' + JS)

JS = ("<script>(function(){var w=document.getElementById('mn');if(!w||!window.fetch)return;var L=JSON.parse(w.dataset.l),U=w.dataset.u,"
      "R=[].slice.call(w.querySelectorAll('tbody tr')),tb=w.querySelector('tbody'),F='',Q='',up=w.querySelector('.mnupd'),"
      "di=w.querySelector('.mndate'),mi=w.querySelector('.mnmonth'),MODE='day',DAY='',WK='',MON='',TODAY='',M={},timer=null,seq=0;"
      "function $(s){return w.querySelector(s)}"
      "function pad(n){return(n<10?'0':'')+n}"
      "function iso(d){return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())}"
      "function local(){var d=new Date(Date.now()+5*3600000);return d.getUTCFullYear()+'-'+pad(d.getUTCMonth()+1)+'-'+pad(d.getUTCDate())}"
      "function addDay(k,n){return iso(new Date(+k.slice(0,4),+k.slice(5,7)-1,+k.slice(8)+n))}"
      "function addMon(m,n){var d=new Date(+m.slice(0,4),+m.slice(5,7)-1+n,1);return d.getFullYear()+'-'+pad(d.getMonth()+1)}"
      "function month(m){var c=M[m];if(c&&(m<TODAY.slice(0,7)||c.t0>Date.now()-120000))return Promise.resolve(c.d);"
      "return fetch(U+'?view=month&m='+m,{cache:'no-store'}).then(function(r){return r.json()}).then(function(d){if(!d||!d.t)throw 0;M[m]={d:d,t0:Date.now()};return d})}"
      "function rec(a){return!a?null:a[0]==='off'?{st:'off'}:{st:a[0],in:a[1],out:a[2],late:a[3],from:a[4],to:a[5],w:a[6]||0,ot:a[7]||0}}"
      "function hm(m){return Math.floor(m/60)+':'+pad(m%60)}"
      "function show(){var n=0;R.forEach(function(r){var ok=(!F||(F==='late'?r.dataset.late==='1':r.dataset.st===F))&&(!Q||r.dataset.q.indexOf(Q)>=0);r.hidden=!ok;if(ok)n++});"
      "$('.mnnone').hidden=n>0}"
      "w.querySelectorAll('.mnf').forEach(function(b){b.addEventListener('click',function(){F=b.dataset.f;"
      "w.querySelectorAll('.mnf').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});show()})});"
      "$('.mnq').addEventListener('input',function(e){Q=e.target.value.trim().toLowerCase();show()});"
      "function fill(t,isToday,known,upd){var c={},late=0;R.forEach(function(r){var n=r.dataset.n,x=n?t[n]||null:null,s=!n||!(n in known)?'nobot':x&&L.st[x.st]?x.st:'nodata';"
      "r.dataset.st=s;c[s]=(c[s]||0)+1;r.dataset.late=x&&x.late>0?'1':'';if(x&&x.late>0)late++;"
      "r.querySelector('.mnst').textContent=!isToday&&s==='off'?L.offd:!isToday&&s==='absent'?L.lg[2]:L.st[s];"
      "var a=r.querySelector('.mnin');a.textContent=x&&x.in||'';if(x&&x.late>0){var e=document.createElement('small');e.textContent=L.late.replace('{n}',x.late);a.appendChild(e)}"
      "r.querySelector('.mnout').textContent=x&&x.out||'';var wk=r.querySelector('.mnw');wk.textContent=x&&x.w?hm(x.w):'';"
      "if(x&&x.ot){var o=document.createElement('small');o.className='ot';o.textContent=L.ot.replace('{t}',hm(x.ot));wk.appendChild(o)}"
      "r.querySelector('.mnh').textContent=x&&x.from&&s!=='off'?x.from+'–'+x.to:''});"
      "R.slice().sort(function(p,q){return L.order.indexOf(p.dataset.st)-L.order.indexOf(q.dataset.st)||p.dataset.q.localeCompare(q.dataset.q)}).forEach(function(r){tb.appendChild(r)});"
      "var act=w.querySelector('.mnf[aria-pressed=true]');if(act&&act.dataset.f&&(act.dataset.f==='nodata'&&!c.nodata||!isToday&&/^(in|waiting|late_notice)$/.test(act.dataset.f))){F='';act=w.querySelector('.mnf[data-f=\"\"]');"
      "w.querySelectorAll('.mnf').forEach(function(x){x.setAttribute('aria-pressed',x===act?'true':'false')})}"
      "w.querySelectorAll('.mnf').forEach(function(b){var f=b.dataset.f;if(!f)return;var v=f==='late'?late:(c[f]||0);b.querySelector('em').textContent=v;"
      "var sp=b.querySelector('span');if(sp&&f==='off')sp.textContent=isToday?L.st.off:L.offd;if(sp&&f==='absent')sp.textContent=isToday?L.st.absent:L.lg[2];b.hidden=f==='nodata'?!v:!isToday&&(f==='in'||f==='waiting'||f==='late_notice')});"
      "up.textContent=upd;show()}"
      "function loadDay(){var my=++seq;clearInterval(timer);up.textContent=L.loading;var isToday=DAY===TODAY;"
      "var p=isToday?fetch(U+'?view=today',{cache:'no-store'}).then(function(r){return r.json()}).then(function(d){if(!d||!d.t)throw 0;return{t:d.t,u:d.updated,k:d.t}})"
      ":month(DAY.slice(0,7)).then(function(d){var i=d.days.indexOf(DAY),t={};Object.keys(d.t).forEach(function(n){var x=rec(d.t[n][i]);if(x)t[n]=x});return{t:t,u:d.updated,k:d.t}});"
      "p.then(function(x){if(my!==seq)return;fill(x.t,isToday,x.k,isToday?L.upd.replace('{t}',x.u||''):DAY.slice(8)+'.'+DAY.slice(5,7)+'.'+DAY.slice(0,4))})"
      ".catch(function(){if(my===seq)up.textContent=L.fail});if(isToday)timer=setInterval(function(){if(DAY===TODAY&&MODE==='day'){var n=local();if(n!==TODAY){TODAY=DAY=n;sync()}loadDay()}},60000)}"
      "function cls(a){if(!a)return'nd';if(a[0]==='off')return'off';if(a[0]==='absent')return'ab';if(a[0]==='excused')return'ex';if(a[1])return a[3]>0?'lt':'ok';return'wt'}"
      "function e_(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/\"/g,'&quot;')}"
      "function loadMonth(){var my=++seq;clearInterval(timer);var g=$('.mngrid'),u2=$('.mnupd2');u2.textContent=L.loading;"
      "month(MON).then(function(d){if(my!==seq)return;"
      "var nb=R.filter(function(r){return!r.dataset.n||!d.t[r.dataset.n]}).length;$('.mnnb').textContent=nb?L.mnobot.replace('{n}',nb):'';"
      "var h='<table><thead><tr><th class=\"nm\">'+e_(L.th)+'</th>';d.days.forEach(function(k){var wd=(new Date(+k.slice(0,4),+k.slice(5,7)-1,+k.slice(8)).getDay()+6)%7;"
      "h+='<th class=\"'+(wd>5?'we':'')+(k===TODAY?' td':'')+'\"><b>'+(+k.slice(8))+'</b><small>'+L.ds[wd]+'</small></th>'});"
      "L.tot.forEach(function(t){h+='<th class=\"tt\">'+e_(t)+'</th>'});h+='<th class=\"tt\">'+e_(L.th_h2)+'</th><th class=\"tt\">'+e_(L.th_ot)+'</th></tr></thead><tbody>';"
      "R.filter(function(r){return r.dataset.n&&d.t[r.dataset.n]}).sort(function(p,q){return p.dataset.q.localeCompare(q.dataset.q)}).forEach(function(r){"
      "var a=d.t[r.dataset.n],c=[0,0,0,0],W=0,O=0;h+='<tr><th class=\"nm\"><a href=\"'+e_(r.dataset.h)+'\">'+e_(r.querySelector('.mnp b').textContent)+'</a></th>';"
      "a.forEach(function(x,i){var k=d.days[i],cl=cls(x),t=k.slice(8)+'.'+k.slice(5,7);"
      "if(cl==='ok'||cl==='lt'){c[0]++;W+=x[6]||0;O+=x[7]||0;if(cl==='lt')c[1]++;t+=' · '+x[1]+(x[2]?'–'+x[2]:'')+(x[3]>0?' · '+L.late.replace('{n}',x[3]):'')}"
      "else if(cl==='ab'){c[2]++;t+=' · '+L.lg[2]}else if(cl==='ex'){c[3]++;t+=' · '+L.lg[3]}else if(cl==='off')t+=' · '+L.lg[4];else if(cl==='wt')t+=' · '+(L.st[x[0]]||'');"
      "h+='<td class=\"'+cl+(k===TODAY?' td':'')+'\"><button type=\"button\" data-k=\"'+k+'\" title=\"'+e_(t)+'\" aria-label=\"'+e_(t)+'\"'+(k>TODAY?' disabled':'')+'></button></td>'});"
      "c.forEach(function(v,i){h+='<td class=\"tt t'+i+'\">'+(v||'')+'</td>'});h+='<td class=\"tt tw\">'+(W?hm(W):'')+'</td><td class=\"tt to\">'+(O?'+'+hm(O):'')+'</td></tr>'});"
      "g.innerHTML=h+'</tbody></table>';u2.textContent=L.upd.replace('{t}',d.updated||'')}).catch(function(){if(my===seq)u2.textContent=L.fail})}"
      "$('.mngrid').addEventListener('click',function(e){var b=e.target.closest('button[data-k]');if(b){DAY=b.dataset.k;setMode('day');w.scrollIntoView({behavior:'smooth'})}});"
      "function monday(k){var d=new Date(+k.slice(0,4),+k.slice(5,7)-1,+k.slice(8));d.setDate(d.getDate()-(d.getDay()+6)%7);return iso(d)}"
      "function dm(k){return k.slice(8)+'.'+k.slice(5,7)}"
      "function loadWeek(){var my=++seq;clearInterval(timer);var g=$('.mnweek'),u3=$('.mnupd3'),K=[],i;for(i=0;i<6;i++)K.push(addDay(WK,i));"
      "u3.textContent=L.loading;var ms=[];K.forEach(function(k){var m=k.slice(0,7);if(ms.indexOf(m)<0&&m<=TODAY.slice(0,7))ms.push(m)});"
      "Promise.all(ms.map(month)).then(function(ds){if(my!==seq)return;var by={},upd='';ds.forEach(function(d){upd=d.updated;Object.keys(d.t).forEach(function(n){by[n]=by[n]||{};d.days.forEach(function(k,j){by[n][k]=d.t[n][j]})})});"
      "var h='<table><thead><tr><th class=\"nm\">'+e_(L.th)+'</th>';K.forEach(function(k,j){h+='<th class=\"'+(k===TODAY?'td':'')+'\"><b>'+L.ds[j]+'</b><small>'+dm(k)+'</small></th>'});"
      "L.tot.forEach(function(t){h+='<th class=\"tt\">'+e_(t)+'</th>'});h+='<th class=\"tt\">'+e_(L.avg)+'</th><th class=\"tt\">'+e_(L.th_h2)+'</th><th class=\"tt\">'+e_(L.th_ot)+'</th></tr></thead><tbody>';"
      "R.filter(function(r){return r.dataset.n&&by[r.dataset.n]}).sort(function(p,q){return p.dataset.q.localeCompare(q.dataset.q)}).forEach(function(r){"
      "var a=by[r.dataset.n],c=[0,0,0,0],mins=[],W=0,O=0;h+='<tr><th class=\"nm\"><a href=\"'+e_(r.dataset.h)+'\">'+e_(r.querySelector('.mnp b').textContent)+'</a></th>';"
      "K.forEach(function(k){var x=a[k]||0,cl=cls(x),v='';"
      "if(cl==='ok'||cl==='lt'){c[0]++;W+=x[6]||0;O+=x[7]||0;var mm=x[1].split(':');mins.push(+mm[0]*60+ +mm[1]);if(cl==='lt')c[1]++;"
      "v='<b>'+x[1]+(x[3]>0?' <em>+'+x[3]+'</em>':'')+'</b><small>'+(x[2]||'—')+'</small>'}"
      "else if(cl==='ab'){c[2]++;v='<span>'+e_(L.lg[2])+'</span>'}else if(cl==='ex'){c[3]++;v='<span>'+e_(L.lg[3])+'</span>'}"
      "else if(cl==='off')v='<span>'+e_(L.lg[4])+'</span>';else if(cl==='wt')v='<span>'+e_(L.st[x[0]]||'')+'</span>';"
      "h+='<td class=\"'+cl+(k===TODAY?' td':'')+'\"><button type=\"button\" data-k=\"'+k+'\"'+(k>TODAY?' disabled':'')+'>'+v+'</button></td>'});"
      "c.forEach(function(v,j){h+='<td class=\"tt t'+j+'\">'+(v||'')+'</td>'});"
      "var av='';if(mins.length){var m=Math.round(mins.reduce(function(p,q){return p+q},0)/mins.length);av=pad(Math.floor(m/60))+':'+pad(m%60)}"
      "h+='<td class=\"tt\">'+av+'</td><td class=\"tt tw\">'+(W?hm(W):'')+'</td><td class=\"tt to\">'+(O?'+'+hm(O):'')+'</td></tr>'});"
      "g.innerHTML=h+'</tbody></table>';u3.textContent=dm(K[0])+' – '+dm(K[5])+'.'+K[5].slice(0,4)+' · '+L.upd.replace('{t}',upd)})"
      ".catch(function(){if(my===seq)u3.textContent=L.fail})}"
      "$('.mnweek').addEventListener('click',function(e){var b=e.target.closest('button[data-k]');if(b){DAY=b.dataset.k;setMode('day');w.scrollIntoView({behavior:'smooth'})}});"
      "function sync(){di.value=MODE==='week'?WK:DAY;mi.value=MON;di.max=TODAY;mi.max=TODAY.slice(0,7);"
      "w.querySelectorAll('.mnmode button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.m===MODE?'true':'false')});"
      "$('.mnday').hidden=MODE!=='day';$('.mnwk').hidden=MODE!=='week';$('.mnmon').hidden=MODE!=='month';di.hidden=MODE==='month';mi.hidden=MODE!=='month';"
      "w.querySelector('.mnarr[data-d=\"1\"]').disabled=MODE==='day'?DAY>=TODAY:MODE==='week'?WK>=monday(TODAY):MON>=TODAY.slice(0,7);"
      "$('.mntoday').hidden=MODE==='day'?DAY===TODAY:MODE==='week'?WK===monday(TODAY):MON===TODAY.slice(0,7);"
      "var hs=MODE==='month'?'#m='+MON:MODE==='week'?'#w='+WK:DAY===TODAY?'':'#'+DAY;if(location.hash!==hs)history.replaceState(null,'',hs||location.pathname)}"
      "function setMode(m){MODE=m;sync();if(m==='day')loadDay();else if(m==='week')loadWeek();else loadMonth()}"
      "w.querySelectorAll('.mnmode button').forEach(function(b){b.addEventListener('click',function(){if(b.dataset.m==='month')MON=DAY.slice(0,7);if(b.dataset.m==='week')WK=monday(DAY);setMode(b.dataset.m)})});"
      "w.querySelectorAll('.mnarr').forEach(function(b){b.addEventListener('click',function(){var n=+b.dataset.d;"
      "if(MODE==='day'){var k=addDay(DAY,n);if(k<=TODAY)DAY=k}else if(MODE==='week'){var q=addDay(WK,7*n);if(q<=TODAY)WK=q}else{var m=addMon(MON,n);if(m<=TODAY.slice(0,7))MON=m}setMode(MODE)})});"
      "di.addEventListener('change',function(){if(di.value&&di.value<=TODAY){if(MODE==='week'){WK=monday(di.value);setMode('week')}else{DAY=di.value;setMode('day')}}});"
      "mi.addEventListener('change',function(){if(mi.value&&mi.value<=TODAY.slice(0,7)){MON=mi.value;setMode('month')}});"
      "$('.mntoday').addEventListener('click',function(){DAY=TODAY;WK=monday(TODAY);MON=TODAY.slice(0,7);setMode(MODE)});"
      "TODAY=local();DAY=TODAY;WK=monday(TODAY);MON=TODAY.slice(0,7);var hs=location.hash.slice(1);"
      "if(/^\\d{4}-\\d{2}-\\d{2}$/.test(hs)&&hs<=TODAY)DAY=hs;"
      "if(/^w(=\\d{4}-\\d{2}-\\d{2})?$/.test(hs)){if(hs.length>1&&hs.slice(2)<=TODAY)WK=monday(hs.slice(2));setMode('week')}else "
      "if(/^m(=\\d{4}-\\d{2})?$/.test(hs)){if(hs.length>1&&hs.slice(2)<=TODAY.slice(0,7))MON=hs.slice(2);setMode('month')}else setMode('day')"
      "})();</script>")
