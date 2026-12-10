# Home page birthday band (Dec 2026): on a teacher's birthday (Asia/Tashkent day) the home page shows a
# greeting card with the teacher's photo, plus fireworks with sound. Dates come from birthdays.BDAY.
# The page is static, so every teacher's card is in the HTML (hidden) and the browser picks today's.
# Prefix `hbd-`. Fireworks run once per visit (sessionStorage `kq-hbd-<date>`), the button replays them.
# Sound is made in the browser (Web Audio, no file). Browsers allow sound only after the visitor taps,
# clicks or presses a key, so the bangs start at the first tap; the mute choice is kept in `kq-hbd-mute`.
import html as _html, os
import birthdays as BD
import tprofile as TP
from teachers import TEACHERS, SUBJECTS

T = {"kick": ("Tuwılǵan kúnińiz qutlı bolsın!", "Happy birthday!", "Tug‘ilgan kuningiz muborak!", "С днём рождения!"),
     "one": ("Búgin ustazımızdıń tuwılǵan kúni", "Today is our teacher’s birthday", "Bugun ustozimizning tug‘ilgan kuni", "Сегодня день рождения нашего учителя"),
     "many": ("Búgin ustazlarımızdıń tuwılǵan kúni", "Today is our teachers’ birthday", "Bugun ustozlarimizning tug‘ilgan kuni", "Сегодня день рождения наших учителей"),
     "wish": ("Mektep jámáátı shın júrekten qutlıqlaydı: densawlıq, baxıt hám jańa tabıslar tileymiz!",
              "The whole school congratulates you and wishes you health, happiness and new successes!",
              "Maktab jamoasi chin qalbdan tabriklaydi: sog‘lik, baxt va yangi yutuqlar tilaymiz!",
              "Весь коллектив школы от души поздравляет: здоровья, счастья и новых успехов!"),
     "again": ("Salyut", "Fireworks", "Salyut", "Салют"),
     "sound": ("Dawıs", "Sound", "Ovoz", "Звук"),
     "prof": ("Profili", "Profile", "Profili", "Профиль"),
     "post": ("Qutlıqlaw jańalıǵın oqıw", "Read the birthday post", "Tabrik yangiligini o‘qish", "Читать поздравление")}

def _post(j, bd):
    """Newest news post about this teacher (its link is the teacher's profile) dated on the birthday: (year, address)."""
    import news as NW
    md = f"-{bd[0]:02d}-{bd[1]:02d}"
    ps = [n for n in NW.NEWS if n.get("link", "").split("#")[0] == TP.sub_of(j) and n["date"].endswith(md)]
    if not ps:
        return ""
    n = max(ps, key=lambda n: n["date"])
    return f' data-py="{n["date"][:4]}" data-post="{NW.psub(n)}"'


SVG_CAKE = ('<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="M4 21h16M5 21v-7a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v7M5 16c1.500 1 3 1 4.500 0s3-1 4.500 0 3 1 4.500 0"/>'
            '<path d="M12 12V8M12 5.500c.8-.8.8-1.700 0-2.500-.8.8-.8 1.700 0 2.500z"/></svg>')

def _photo(cy, up):
    s = TP.slug(cy)
    for f in (s + ".jpg", s + "-s.jpg"):
        if os.path.exists(os.path.join(TP._PH, "teachers", f)):
            return f'<img src="{up}photos/teachers/{f}" alt="" width="200" height="200" loading="lazy" decoding="async">'
    return None

def band(lang, i, up):
    esc = _html.escape
    cards = ""
    for j, t in enumerate(TEACHERS):
        bd = BD.BDAY.get(t[0])
        if not bd:
            continue
        nm = TP.name(j, lang)
        ph = _photo(t[0], up) or f'<span>{esc("".join(w[0] for w in nm.split()[:2]))}</span>'
        yy = f"-{bd[2]}" if len(bd) > 2 else ""
        age = f'<span class="hbd-age" hidden data-f="{BD.T["turns"][i]}"></span>' if yy else ""
        cards += (f'<a class="hbd-p" hidden data-bd="{bd[0]}-{bd[1]}{yy}"{_post(j, bd)} data-nm="{esc(nm)}" href="{TP.sub_of(j)}">'
                  f'<span class="hbd-ph">{ph}</span><span class="hbd-pt"><b>{esc(nm)}</b>'
                  f'<small>{SUBJECTS[t[1]][lang]}</small>{age}<em>{T["prof"][i]} →</em></span></a>')
    if not cards:
        return ""
    return (f'<section class="hbd" id="hbd" hidden aria-live="polite"><div class="wrap"><div class="hbd-box">'
            f'<span class="hbd-conf" aria-hidden="true"></span>'
            f'<div class="hbd-top"><p class="hbd-kick">{SVG_CAKE} {T["kick"][i]}</p>'
            f'<h2 class="hbd-h" data-one="{T["one"][i]}" data-many="{T["many"][i]}">{T["one"][i]}</h2></div>'
            f'<div class="hbd-list">{cards}</div><p class="hbd-wish">{T["wish"][i]}</p>'
            f'<div class="hbd-btns" data-post="{T["post"][i]}"><button type="button" class="hbd-b" id="hbdGo">🎆 {T["again"][i]}</button>'
            f'<button type="button" class="hbd-b" id="hbdMute" aria-pressed="false" aria-label="{T["sound"][i]}">🔊 {T["sound"][i]}</button></div>'
            f'</div></div></section>{JS}')

JS = r"""<script>(function(){var S=document.getElementById('hbd');if(!S)return;
var f=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tashkent'}).format(new Date()).split('-'),Y=+f[0],M=+f[1],D=+f[2],n=0;
S.querySelectorAll('.hbd-p').forEach(function(c){var p=c.dataset.bd.split('-');if(+p[0]===M&&+p[1]===D){c.hidden=false;n++;
 var g=c.querySelector('.hbd-age');if(g&&p[2]){var a=Y-(+p[2]),m10=a%10,m100=a%100;g.textContent=g.dataset.f.replace('{n}',a).replace('{y}',(m10==1&&m100!=11)?'год':(m10>=2&&m10<=4&&(m100<12||m100>14))?'года':'лет');g.hidden=false}}else c.remove()});
if(!n){S.remove();return}
var H=S.querySelector('.hbd-h');if(n>1)H.textContent=H.dataset.many;S.hidden=false;
var BX=S.querySelector('.hbd-btns');S.querySelectorAll('.hbd-p[data-post]').forEach(function(c){if(+c.dataset.py!==Y)return;
 var a=document.createElement('a');a.className='hbd-b hbd-post';a.href=c.dataset.post;a.textContent='📰 '+BX.dataset.post+(n>1?': '+c.dataset.nm:'');BX.insertBefore(a,BX.firstChild)});
function st(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){}}
var mute=st('kq-hbd-mute')==='1',MB=document.getElementById('hbdMute'),lbl=MB.textContent.slice(3);
function ms(){MB.textContent=(mute?'🔇 ':'🔊 ')+lbl;MB.setAttribute('aria-pressed',mute?'true':'false')}ms();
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
document.getElementById('hbdGo').addEventListener('click',function(){unlock();show(7)});
MB.addEventListener('click',function(){mute=!mute;st('kq-hbd-mute',mute?'1':'0');ms();if(!mute)unlock()});
var key='kq-hbd-'+Y+'-'+M+'-'+D,calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
var ss=function(v){try{if(v)sessionStorage.setItem(key,'1');return sessionStorage.getItem(key)}catch(e){return null}};
if(!calm&&!ss()){ss(1);setTimeout(function(){show(9)},400)}
})();</script>"""
