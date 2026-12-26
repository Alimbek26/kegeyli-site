import json, html as _html
# Teachers' birthdays (month, day, year) — published with the teachers' consent (Nov 2026).
BDAY = {
 "Аманбаева Қуралай": (12, 13, 2004),
 "Артикова Шахноза": (8, 8, 1995),
 "Арзибаев Толисбай": (11, 1, 1999),
 "Айназаров Ажинияз": (12, 10, 1995),
 "Айназаров Қурбаназар": (8, 26, 1992),
 "Айтмуратова Дилфуза": (9, 17, 1993),
 "Бегалиева Жарқин": (2, 21, 1993),
 "Бердибаев Саламат": (2, 19, 2005),
 "Давирханов Женисбай": (5, 2, 1997),
 "Дилмуратов Дамир": (5, 24, 2003),
 "Елмуратова Тоти": (2, 19, 1984),
 "Ережепов Зухратдин": (11, 12, 1996),
 "Есбергенов Атабек": (6, 19, 1999),
 "Исмайлова Гулмира": (7, 27, 1991),
 "Жалғасова Оркенай": (6, 25, 2003),
 "Жангабаева Наргиза": (3, 9, 1999),
 "Жарилқасинов Айназар": (2, 18, 2002),
 "Жолдасбаев Базарбай": (11, 16, 1997),
 "Кеунимжаев Абдуғаний": (12, 26, 2000),
 "Мамутова Зинехан": (5, 10, 1991),
 "Назбергенова Зияда": (7, 15, 1987),
 "Оразалиева Рисгул": (9, 25, 1993),
 "Осербаева Зулфия": (3, 30, 1996),
 "Пиримбетов Алписбай": (2, 23, 1977),
 "Қарлибаева Гулшахра": (1, 12, 1992),
 "Қудайбергенов Махмут": (2, 28, 1999),
 "Қурбанбаева Малика": (8, 30, 1998),
 "Қутлимуратов Сарманбек": (8, 8, 1997),
 "Салиева Элмира": (5, 3, 1996),
 "Сапаров Мансур": (11, 1, 1995),
 "Сарсенбаев Данияр": (2, 13, 1994),
 "Сейтназаров Темирбек": (9, 25, 1980),
 "Шукириллаев Науризбай": (3, 15, 1998),
 "Тажимуратова Зияда": (11, 17, 1974),
 "Темирханова Айнура": (8, 10, 2003),
 "Тулепов Султан": (2, 6, 1993),
 "Умирбекова Фатима": (2, 17, 2000),
 "Утениязова Абадан": (11, 18, 1992),
 "Утешова Гулбахар": (9, 13, 2003),
 "Узақбаева Айсанем": (11, 13, 2001),
 "Худайбергенова Қумар": (10, 6, 1996),
 "Зарипбаев Ажиняз": (6, 12, 1998),
}

MONTHS = {"kaa": ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"],
          "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
          "uz": ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"],
          "ru": ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]}

def fmt(md, lang, year=True):
    mo, d = md[0], md[1]
    y = f" {md[2]}" if year and len(md) > 2 else ""
    if lang == "ru":
        return f"{d} {MONTHS[lang][mo - 1]}{y}" + (" г." if y else "")
    if lang == "en":
        return f"{d} {MONTHS[lang][mo - 1]}{y}"
    return (f"{md[2]}-jıl " if y and lang == "kaa" else f"{md[2]}-yil " if y else "") + f"{d}-{MONTHS[lang][mo - 1]}"

T = {"bd": ("Tuwılǵan kúni", "Birthday", "Tug‘ilgan kuni", "День рождения"),
     "today": ("Búgin {n} tuwılǵan kúni! Qutlıqlaymız! 🎉", "Today is {n}’s birthday! Happy birthday! 🎉", "Bugun {n}ning tug‘ilgan kuni! Tabriklaymiz! 🎉", "Сегодня день рождения у {n}! Поздравляем! 🎉"),
     "tomorrow": ("erteń", "tomorrow", "ertaga", "завтра"),
     "in": ("{n} kúnnen keyin", "in {n} days", "{n} kundan keyin", "через {n} дн."),
     "today_s": ("búgin! 🎉", "today! 🎉", "bugun! 🎉", "сегодня! 🎉"),
     "up_h": ("Jaqın arada tuwılǵan kúnler", "Upcoming birthdays", "Yaqinlashayotgan tug‘ilgan kunlar", "Ближайшие дни рождения"),
     "up_p": ("Ustazlarımızdı tuwılǵan kúni menen qutlıqlawdı umıtpań!", "Don’t forget to congratulate our teachers!", "Ustozlarimizni tabriklashni unutmang!", "Не забудьте поздравить наших учителей!"),
     "age": ("{n} jas", "{n} years old", "{n} yosh", "{n} {y}"),
     "turns": ("Búgin {n} jasqa toldı!", "Turns {n} today!", "Bugun {n} yoshga to‘ldi!", "Сегодня исполняется {n}!"),
     "turns_s": ("{n} jasqa toladı", "turns {n}", "{n} yoshga to‘ladi", "исполнится {n}"),
     "fx": ("🎆 Salyut", "🎆 Fireworks", "🎆 Salyut", "🎆 Салют"),
     "wish": ("Qutlıqlaw", "Send wishes", "Tabriklash", "Поздравить")}

FX = r"""<script>(function(){if(window.KQFX)return;
function st(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){}}
var mute=st('kq-hbd-mute')==='1';
/* sound: Web Audio, made in the browser */
var AC=null,NB=null;function ac(){if(!AC){var C=window.AudioContext||window.webkitAudioContext;if(!C)return null;AC=new C();
 NB=AC.createBuffer(1,AC.sampleRate*2,AC.sampleRate);var d=NB.getChannelData(0);for(var k=0;k<d.length;k++)d[k]=Math.random()*2-1}return AC}
function noise(t,dur,type,f0,f1,vol){var s=AC.createBufferSource(),fl=AC.createBiquadFilter(),g=AC.createGain();s.buffer=NB;fl.type=type;
 fl.frequency.setValueAtTime(f0,t);if(f1)fl.frequency.exponentialRampToValueAtTime(f1,t+dur);g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(vol,t+.01);
 g.gain.exponentialRampToValueAtTime(.0001,t+dur);s.connect(fl);fl.connect(g);g.connect(AC.destination);s.start(t,Math.random());s.stop(t+dur+.05)}
function whoosh(){if(mute||!AC||AC.state!=='running')return;noise(AC.currentTime,.9,'bandpass',500,3200,.08)}
function bang(){if(mute||!AC||AC.state!=='running')return;var t=AC.currentTime;noise(t,1.1,'lowpass',900,120,.9);
 for(var k=0;k<14;k++)noise(t+.15+Math.random()*.9,.04,'highpass',3000,0,.12+Math.random()*.15)}
function unlock(){var c=ac();if(c&&c.state!=='running')c.resume()}
['pointerdown','keydown','touchstart'].forEach(function(e){window.addEventListener(e,unlock,{passive:true})});
/* fireworks on a canvas over the page (clicks pass through) */
var cv,cx,W,Hh,R=[],P=[],run=0,end=0,raf=0,dpr=Math.min(2,window.devicePixelRatio||1);
var COL=['#ff4d6d','#ffd166','#06d6a0','#4cc9f0','#f72585','#ffffff','#b388ff','#ff9f1c'];
function size(){W=innerWidth;Hh=innerHeight;cv.width=W*dpr;cv.height=Hh*dpr;cx.setTransform(dpr,0,0,dpr,0,0)}
function launch(){var x=W*(.15+Math.random()*.7);R.push({x:x,y:Hh,vx:(Math.random()-.5)*2,vy:-(Hh/52+Math.random()*Hh/110),ty:Hh*(.12+Math.random()*.33),c:COL[Math.random()*COL.length|0]});whoosh()}
function burst(r){var k,m=70+(Math.random()*50|0),sp=2.4+Math.random()*2.6,c2=COL[Math.random()*COL.length|0];
 for(k=0;k<m;k++){var a=Math.PI*2*k/m,v=sp*(.55+Math.random()*.6);P.push({x:r.x,y:r.y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,l:1,d:.011+Math.random()*.012,c:k%3?r.c:c2})}bang()}
function frame(t){raf=requestAnimationFrame(frame);cx.globalCompositeOperation='destination-out';cx.fillStyle='rgba(0,0,0,.22)';cx.fillRect(0,0,W,Hh);
 cx.globalCompositeOperation='lighter';if(t<end&&Math.random()<.045)launch();
 for(var k=R.length-1;k>=0;k--){var r=R[k];r.x+=r.vx;r.y+=r.vy;r.vy+=.06;cx.fillStyle=r.c;cx.beginPath();cx.arc(r.x,r.y,2.4,0,7);cx.fill();if(r.y<=r.ty||r.vy>=0){burst(r);R.splice(k,1)}}
 for(k=P.length-1;k>=0;k--){var p=P[k];p.x+=p.vx;p.y+=p.vy;p.vx*=.985;p.vy=p.vy*.985+.045;p.l-=p.d;if(p.l<=0){P.splice(k,1);continue}
  cx.globalAlpha=p.l;cx.fillStyle=p.c;cx.beginPath();cx.arc(p.x,p.y,1.9,0,7);cx.fill()}cx.globalAlpha=1;
 if(t>end&&!R.length&&!P.length){cancelAnimationFrame(raf);run=0;cv.remove();removeEventListener('resize',size)}}
function show(sec){end=performance.now()+sec*1000;if(run)return;run=1;cv=document.createElement('canvas');cv.className='hbd-cv';cv.setAttribute('aria-hidden','true');
 document.body.appendChild(cv);cx=cv.getContext('2d');size();addEventListener('resize',size);for(var k=0;k<3;k++)setTimeout(launch,k*250);raf=requestAnimationFrame(frame)}
var f=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tashkent'}).format(new Date());
window.KQFX={show:show,unlock:unlock,muted:function(){return mute},setMute:function(v){mute=!!v;st('kq-hbd-mute',mute?'1':'0');if(!mute)unlock()},
 auto:function(page){var key='kq-hbd-'+f+'-'+page;try{if(sessionStorage.getItem(key))return;sessionStorage.setItem(key,'1')}catch(e){}
  if(!matchMedia('(prefers-reduced-motion: reduce)').matches)setTimeout(function(){show(9)},400)}};
document.addEventListener('click',function(e){var b=e.target.closest('[data-fx]');if(b){unlock();show(7)}});
})();</script>"""

JS = FX + r"""<script>(function(){var any=0,f=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tashkent'}).format(new Date()).split('-'),Y=+f[0],M=+f[1],D=+f[2];
var t0=Date.UTC(Y,M-1,D);function left(m,d){var t=Date.UTC(Y,m-1,d);if(t<t0)t=Date.UTC(Y+1,m-1,d);return Math.round((t-t0)/864e5)}
window.__bdLeft=left;
document.querySelectorAll('[data-bd]').forEach(function(e){var p=e.dataset.bd.split('-'),n=left(+p[0],+p[1]),o=e.querySelector('.bdleft');
 if(p[2]){var a=Y-(+p[2])-((M<+p[0]||(M==+p[0]&&D<+p[1]))?1:0),g=e.querySelector('.bdage');if(g){var v=n===0?a:(g.dataset.next?a+1:a),m10=v%10,m100=v%100;g.textContent=g.dataset.f.replace('{n}',v).replace('{y}',(m10==1&&m100!=11)?'год':(m10>=2&&m10<=4&&(m100<12||m100>14))?'года':'лет');g.hidden=false}}
 if(o){o.textContent=n===0?o.dataset.t:n===1?o.dataset.tm:o.dataset.in.replace('{n}',n);o.hidden=false}
 if(n===0){any=1;e.classList.add('bdtoday');var b=document.getElementById('bdban');if(b){b.hidden=false;var wz=document.getElementById('bdwish');if(wz&&window.KQW)KQW.mount(wz)}}});
var L=document.getElementById('bdup');if(L){var it=[].slice.call(L.children);it.forEach(function(c){var p=c.dataset.bd.split('-');c.dataset.n=left(+p[0],+p[1])});
 it.sort(function(a,b){return a.dataset.n-b.dataset.n});it.forEach(function(c,k){if(k<6){L.appendChild(c);c.hidden=false}else c.remove()})}
if(any&&window.KQFX)KQFX.auto(location.pathname);
})();</script>"""


# ---- Birthday wishes (Dec 2026, portal/sql/71): a box under each birthday card where anyone writes a wish.
# Put <div class="kqw-zone" hidden data-wk="teacher|student" data-wt="<slug | class|name>" data-wn="<name>"></div>
# on the page and call KQW.mount(zone) when the card is shown. Prefix `kqw-`. Admins (portal login) see ✕ to hide a wish.
SB = ("https://giktgjvhfsijthmogjna.supabase.co", "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp")
WT = {"h": ("Qutlıqlaw tilekleri", "Birthday wishes", "Tabriklar", "Поздравления"),
      "name": ("Atıńız", "Your name", "Ismingiz", "Ваше имя"),
      "body": ("Qutlıqlaw tilegińizdi jazıń…", "Write your birthday wish…", "Tabrigingizni yozing…", "Напишите поздравление…"),
      "send": ("Jiberiw", "Send", "Yuborish", "Отправить"),
      "empty": ("Birinshi bolıp qutlıqlań! 🎉", "Be the first to send a wish! 🎉", "Birinchi bo‘lib tabriklang! 🎉", "Поздравьте первым! 🎉"),
      "ok": ("Rahmet! Tilegińiz qosıldı 🎉", "Thank you! Your wish was added 🎉", "Rahmat! Tabrigingiz qo‘shildi 🎉", "Спасибо! Поздравление добавлено 🎉"),
      "err": ("Jiberilmedi, qaytadan urınıp kóriń", "Could not send, please try again", "Yuborilmadi, qayta urinib ko‘ring", "Не отправлено, попробуйте ещё раз"),
      "polite": ("Iltimas, sıpayı sózler menen jazıń", "Please write politely", "Iltimos, odobli so‘zlar bilan yozing", "Пожалуйста, пишите вежливо"),
      "phone": ("Telefon nomerlerin jazbań", "Please don’t write phone numbers", "Telefon raqamlarini yozmang", "Не пишите номера телефонов"),
      "many": ("Kóp jiberildi, keyinirek urınıp kóriń", "Too many wishes from this device, try later", "Ko‘p yuborildi, keyinroq urinib ko‘ring", "Слишком много, попробуйте позже"),
      "short": ("Atıńızdı hám tilegińizdi jazıń", "Write your name and your wish", "Ismingiz va tabrigingizni yozing", "Напишите имя и поздравление"),
      "del": ("Jasırıw", "Hide", "Yashirish", "Скрыть"),
      "for": ("{n} ushın", "for {n}", "{n} uchun", "для {n}")}

def wish_zone(kind, target, name):
    e = _html.escape
    return f'<div class="kqw-zone" hidden data-wk="{kind}" data-wt="{e(target)}" data-wn="{e(name)}"></div>'

def wish_js(i):
    lab = {k: v[i] for k, v in WT.items()}
    return ("<script>(function(){if(window.KQW)return;"
            f"var SB={json.dumps(SB[0])},K={json.dumps(SB[1])},T={json.dumps(lab, ensure_ascii=False)};"
            r"""var AK='sb-giktgjvhfsijthmogjna-auth-token',tok,adm=null;
function st(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){}}
tok=st('kq-wish-token');if(!tok){tok='';for(var q=0;q<32;q++)tok+='abcdefghijklmnopqrstuvwxyz0123456789'[Math.random()*36|0];st('kq-wish-token',tok)}
function rpc(f,b,bearer){return fetch(SB+'/rest/v1/rpc/'+f,{method:'POST',headers:{apikey:K,Authorization:'Bearer '+(bearer||K),'Content-Type':'application/json'},body:JSON.stringify(b||{})})
 .then(function(r){return r.text().then(function(t){var j=null;try{j=JSON.parse(t)}catch(e){}if(!r.ok)throw new Error((j&&j.message)||'');return j})})}
function bearer(){try{var s=JSON.parse(localStorage.getItem(AK)||'null');return s&&s.access_token}catch(e){return null}}
function isAdm(){if(adm)return adm;var b=bearer();adm=b?rpc('bday_wish_can_hide',{},b).then(function(v){return v===true}).catch(function(){return false}):Promise.resolve(false);return adm}
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function when(s){var d=new Date(s);return d.toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',hour12:false})}
function item(w,L){var li=el('li','kqw-i');li.appendChild(el('b',null,w.name));li.appendChild(el('span','kqw-t',when(w.created_at)));li.appendChild(el('p',null,w.body));
 isAdm().then(function(a){if(!a)return;var x=el('button','kqw-x','✕');x.type='button';x.title=T.del;x.onclick=function(){rpc('bday_wish_hide',{p_id:w.id},bearer()).then(function(){li.remove();cnt(L)})};li.appendChild(x)});return li}
function cnt(L){var z=L.closest('.kqw-zone'),n=L.children.length;z.querySelector('.kqw-n').textContent=n?' · '+n:'';z.querySelector('.kqw-empty').hidden=n>0}
window.KQW={mount:function(z){if(!z||z.dataset.on)return;z.dataset.on=1;z.hidden=false;var k=z.dataset.wk,t=z.dataset.wt;
 var h=el('h3','kqw-h','💬 '+T.h);h.appendChild(el('span','kqw-n',''));h.appendChild(el('small','kqw-for',T['for'].replace('{n}',z.dataset.wn)));z.appendChild(h);
 var f=el('form','kqw-f'),nm=el('input'),tx=el('textarea'),bt=el('button','kqw-send',T.send),ms=el('p','kqw-m');
 nm.placeholder=T.name;nm.maxLength=40;nm.value=st('kq-wish-name')||'';nm.autocomplete='name';tx.placeholder=T.body;tx.maxLength=400;tx.rows=2;bt.type='submit';ms.setAttribute('role','status');
 f.appendChild(nm);f.appendChild(tx);f.appendChild(bt);f.appendChild(ms);z.appendChild(f);
 var L=el('ul','kqw-l'),E=el('p','kqw-empty',T.empty);z.appendChild(E);z.appendChild(L);
 rpc('bday_wishes_list',{p_kind:k,p_target:t}).then(function(a){(a||[]).forEach(function(w){L.appendChild(item(w,L))});cnt(L)}).catch(function(){cnt(L)});
 f.onsubmit=function(e){e.preventDefault();var n=nm.value.trim(),b=tx.value.trim();if(n.length<2||b.length<2){ms.textContent=T.short;return}
  bt.disabled=true;ms.textContent='…';rpc('bday_wish_add',{p_kind:k,p_target:t,p_name:n,p_body:b,p_token:tok}).then(function(a){var w=a&&a[0];if(w){L.insertBefore(item(w,L),L.firstChild);cnt(L)}
   tx.value='';st('kq-wish-name',n);ms.textContent=T.ok;if(window.KQFX)KQFX.show(4)}).catch(function(er){var m=er.message||'';
   ms.textContent=/polite/.test(m)?T.polite:/phone|links/.test(m)?T.phone:/too many/.test(m)?T.many:/name|text/.test(m)?T.short:T.err}).then(function(){bt.disabled=false})}}};
})();</script>""")

import stafflive as _STF, sys as _sys   # people added, changed or gone in the portal (portal/sitestaff.html, sql/211)
_STF.birthdays(_sys.modules[__name__])
