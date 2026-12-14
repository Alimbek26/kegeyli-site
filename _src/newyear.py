# New Year on the home page (Dec 2026): a night-sky card with a countdown to 1 January (Asia/Tashkent), a garland of
# lights, a decorated tree, swinging bells, snow falling over the whole page and "Jingle Bells" played by the browser.
# Prefix `ny-`, build alias `NYR`. Styles and script live here (home page only), not in style.css.
# Shown only from 1 December to 10 January (Tashkent date); the page is static, so the browser decides and removes the
# card on other days. `?ny=1` shows it on any day (for checking).
# Music: the melody of "Jingle Bells" (J. Pierpont, 1857, public domain) is made with Web Audio, no file. Browsers allow
# sound only after a tap, so it starts with the Music button; that choice is kept in localStorage `kq-ny-music` and then
# the music starts at the first tap of a later visit. Snow on/off is kept in `kq-ny-snow`. With "reduce motion" switched
# on in the device, snow and swinging are off until the visitor turns the snow on.
FROM, TO = (12, 1), (1, 10)   # first and last day (month, day)

T = {"kick": ("Jańa jıl jaqınlap qaldı", "New Year is coming", "Yangi yil yaqinlashmoqda", "Скоро Новый год"),
     "until": ("Jańa {y} jılǵa shekem", "Until New Year {y}", "Yangi {y} yilgacha", "До Нового {y} года"),
     "happy": ("Jańa {y} jıl qutlı bolsın!", "Happy New Year {y}!", "Yangi {y} yil muborak!", "С Новым {y} годом!"),
     "wish": ("Mektep jámáátı barlıq oqıwshılardı, ata-analardı hám ustazlardı Jańa jıl menen qutlıqlaydı!",
              "The school wishes all students, parents and teachers a happy New Year!",
              "Maktab jamoasi barcha o‘quvchilar, ota-onalar va ustozlarni Yangi yil bilan tabriklaydi!",
              "Школа поздравляет всех учеников, родителей и учителей с Новым годом!"),
     "d": ("kún", "days", "kun", "дней"), "h": ("saat", "hours", "soat", "часов"),
     "m": ("minut", "min", "daqiqa", "минут"), "s": ("sekund", "sec", "soniya", "секунд"),
     "music": ("Muzıka", "Music", "Musiqa", "Музыка"), "snow": ("Qar", "Snow", "Qor", "Снег")}

CSS = """<style>
.ny{padding:14px 0}.ny[hidden],.ny-cd[hidden]{display:none!important}
.ny-box{position:relative;overflow:hidden;border-radius:24px;padding:34px 24px 30px;color:#fff;text-align:center;
 background:radial-gradient(120% 90% at 50% 0%,#1d4f7c 0%,#0f2f57 45%,#081a36 100%);box-shadow:0 16px 44px -20px rgba(8,26,54,.9)}
.ny-stars{position:absolute;inset:0;pointer-events:none;opacity:.7;background-image:radial-gradient(circle,#fff 1px,transparent 1.6px),radial-gradient(circle,#cfe6ff 1px,transparent 1.5px),radial-gradient(circle,#fff 1.2px,transparent 1.8px);
 background-size:110px 90px,170px 130px,230px 170px;background-position:10px 20px,60px 70px,120px 30px;animation:ny-tw 4s ease-in-out infinite alternate}
@keyframes ny-tw{from{opacity:.35}to{opacity:.8}}
.ny-gar{position:absolute;left:0;right:0;top:0;height:30px;display:flex;justify-content:space-around;pointer-events:none}
.ny-gar::before{content:"";position:absolute;left:-2%;right:-2%;top:-13px;height:22px;border-bottom:2px solid rgba(255,255,255,.35);border-radius:0 0 50% 50%/0 0 100% 100%}
.ny-gar i{position:relative;width:11px;height:15px;margin-top:9px;border-radius:50% 50% 50% 50%/40% 40% 60% 60%;background:var(--c);box-shadow:0 0 10px 2px var(--c);animation:ny-bulb 1.6s ease-in-out infinite}
.ny-gar i:nth-child(4n+1){--c:#ff5d5d}.ny-gar i:nth-child(4n+2){--c:#ffd34d;animation-delay:.4s}.ny-gar i:nth-child(4n+3){--c:#5fe08a;animation-delay:.8s}.ny-gar i:nth-child(4n){--c:#63b8ff;animation-delay:1.2s}
.ny-gar i:nth-child(2n){margin-top:15px}
@keyframes ny-bulb{0%,100%{opacity:1;filter:brightness(1.25)}50%{opacity:.45;filter:brightness(.8)}}
.ny-in{position:relative;display:grid;grid-template-columns:minmax(70px,150px) 1fr minmax(70px,150px);align-items:center;gap:10px;max-width:980px;margin:0 auto}
.ny-art{width:100%;height:auto;max-height:190px}
.ny-bells{transform-origin:50% 8%;animation:ny-swing 2.4s ease-in-out infinite}
.ny-on .ny-bells{animation-duration:.6s}
@keyframes ny-swing{0%,100%{transform:rotate(-9deg)}50%{transform:rotate(9deg)}}
.ny-orn circle{animation:ny-bulb 1.8s ease-in-out infinite}.ny-orn circle:nth-child(2n){animation-delay:.6s}.ny-orn circle:nth-child(3n){animation-delay:1.1s}
.ny-star{transform-origin:60px 16px;animation:ny-star 2.2s ease-in-out infinite}
@keyframes ny-star{0%,100%{transform:scale(1);filter:drop-shadow(0 0 3px #ffe58a)}50%{transform:scale(1.18);filter:drop-shadow(0 0 9px #ffe58a)}}
.ny-kick{margin:0 0 4px;font-size:13.5px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#ffd98a}
.ny-h{margin:0 0 14px;font-size:clamp(22px,4.2vw,38px);line-height:1.15;font-weight:800;background:linear-gradient(90deg,#fff 0%,#ffe9a8 25%,#fff 50%,#bfe3ff 75%,#fff 100%);background-size:200% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:ny-shine 6s linear infinite}
@keyframes ny-shine{to{background-position:-200% 0}}
.ny-cd{display:flex;justify-content:center;gap:10px;margin:0 0 14px}
.ny-cd span{min-width:68px;padding:10px 6px 8px;border-radius:16px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.22);backdrop-filter:blur(4px)}
.ny-cd b{display:block;font-size:clamp(22px,4vw,32px);line-height:1;font-variant-numeric:tabular-nums}
.ny-cd small{display:block;margin-top:5px;font-size:11.5px;color:#cfe3f7}
.ny-wish{margin:0 auto 16px;max-width:560px;font-size:15px;color:#e6f1fc}
.ny-btns{display:flex;justify-content:center;gap:10px;flex-wrap:wrap}
.ny-b{font:inherit;font-weight:700;font-size:14px;color:#fff;cursor:pointer;padding:9px 16px;border-radius:999px;border:1px solid rgba(255,255,255,.4);background:rgba(255,255,255,.12)}
.ny-b:hover{background:rgba(255,255,255,.22)}.ny-b[aria-pressed="true"]{background:#fff;color:#0f2f57;border-color:#fff}
.ny-b:focus-visible{outline:3px solid #ffd34d;outline-offset:2px}
.ny-drift{position:absolute;left:0;right:0;bottom:-1px;width:100%;height:26px;pointer-events:none}
.ny-cv{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:60;color:light-dark(#7fb0dc,#ffffff)}
@media (max-width:640px){.ny-box{padding:38px 14px 30px}.ny-in{grid-template-columns:1fr;gap:4px}.ny-art{max-height:96px;width:auto;margin:0 auto}.ny-art.ny-tree{order:-1}.ny-bellsw{display:none}.ny-cd{gap:6px}.ny-cd span{min-width:58px}}
@media (prefers-reduced-motion:reduce){.ny-stars,.ny-gar i,.ny-bells,.ny-orn circle,.ny-star,.ny-h{animation:none}}
</style>"""

BELLS = ('<svg class="ny-art ny-bellsw" viewBox="0 0 120 150" aria-hidden="true"><g class="ny-bells">'
         '<path d="M60 6v20" stroke="#ffd98a" stroke-width="3" stroke-linecap="round"/>'
         '<path d="M38 26c14-10 30-10 44 0-10 6-34 6-44 0z" fill="#d9363e"/><circle cx="60" cy="24" r="6" fill="#ff5d5d"/>'
         '<g transform="translate(-9 2) rotate(-22 44 40)"><path d="M44 34c-15 0-21 14-21 34 0 9-3 15-8 20h58c-5-5-8-11-8-20 0-20-6-34-21-34z" fill="#f5b93a"/>'
         '<path d="M15 88h58v7H15z" fill="#d9941c"/><circle cx="44" cy="101" r="7" fill="#d9941c"/><path d="M32 46c-4 6-5 14-5 22" stroke="#fff3c4" stroke-width="3" stroke-linecap="round" fill="none"/></g>'
         '<g transform="translate(9 2) rotate(22 76 40)"><path d="M76 34c-15 0-21 14-21 34 0 9-3 15-8 20h58c-5-5-8-11-8-20 0-20-6-34-21-34z" fill="#ffcf57"/>'
         '<path d="M47 88h58v7H47z" fill="#e0a528"/><circle cx="76" cy="101" r="7" fill="#e0a528"/><path d="M64 46c-4 6-5 14-5 22" stroke="#fff7d6" stroke-width="3" stroke-linecap="round" fill="none"/></g>'
         '</g></svg>')

TREE = ('<svg class="ny-art ny-tree" viewBox="0 0 120 150" aria-hidden="true">'
        '<rect x="53" y="124" width="14" height="18" rx="2" fill="#7a4a21"/>'
        '<path d="M60 22 34 62h14L24 96h16L14 128h92L80 96h16L72 62h14z" fill="#1f9d57"/>'
        '<path d="M60 22 34 62h14L24 96h16L14 128h46z" fill="#27b565"/>'
        '<path d="M30 118c20 6 40 6 60 0M38 86c15 5 29 5 44 0M46 54c9 4 19 4 28 0" stroke="#fff" stroke-opacity=".75" stroke-width="2.5" stroke-linecap="round" fill="none"/>'
        '<g class="ny-orn"><circle cx="44" cy="74" r="4.5" fill="#ff5d5d"/><circle cx="74" cy="78" r="4.5" fill="#ffd34d"/><circle cx="60" cy="48" r="4" fill="#63b8ff"/>'
        '<circle cx="34" cy="108" r="5" fill="#ffd34d"/><circle cx="60" cy="104" r="5" fill="#ff5d5d"/><circle cx="86" cy="110" r="5" fill="#63b8ff"/><circle cx="52" cy="92" r="3.5" fill="#fff"/></g>'
        '<path class="ny-star" d="m60 4 3.600 7.600 8.300 1.100-6.100 5.800 1.500 8.300L60 22.800l-7.300 4 1.500-8.300-6.100-5.800 8.300-1.100z" fill="#ffe58a"/></svg>')

JS = r"""<script>(function(){var S=document.getElementById('ny');if(!S)return;
var P=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tashkent',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date()).split('-'),Y=+P[0],M=+P[1],D=+P[2];
var W=S.dataset.w.split(',').map(Number),on=(M===W[0]&&D>=W[1])||(M===W[2]&&D<=W[3])||/[?&]ny=1/.test(location.search);
if(!on){S.remove();return}
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
var NY=M===12?Y+1:Y,H=S.querySelector('.ny-h'),K=S.querySelector('.ny-kick'),CD=S.querySelector('.ny-cd'),T0=Date.UTC(NY,0,1)-5*3600e3;
function tick(){var left=T0-Date.now();if(M!==12||left<=0){H.textContent=H.dataset.happy.replace('{y}',M===12?NY:Y);K.hidden=true;CD.hidden=true;return false}
 H.textContent=H.dataset.until.replace('{y}',NY);var s=Math.floor(left/1000),v=[Math.floor(s/86400),Math.floor(s%86400/3600),Math.floor(s%3600/60),s%60];
 CD.querySelectorAll('b').forEach(function(b,i){b.textContent=(i&&v[i]<10?'0':'')+v[i]});return true}
if(tick()){var iv=setInterval(function(){if(!tick()){clearInterval(iv);M=1;Y=NY;tick()}},1000)}
S.hidden=false;

/* ---- snow over the whole page ---- */
var RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches,SB=document.getElementById('nySnow'),MB=document.getElementById('nyMusic');
var cv=null,cx=null,fl=[],raf=0,snow=false,w=0,h=0,dpr=1,last=0,col='#fff';
function size(){dpr=Math.min(window.devicePixelRatio||1,2);w=innerWidth;h=innerHeight;cv.width=w*dpr;cv.height=h*dpr;cx.setTransform(dpr,0,0,dpr,0,0);col=getComputedStyle(cv).color}
function mk(top){var big=Math.random()<.16;return{x:Math.random()*w,y:top?-12:Math.random()*h,r:big?5+Math.random()*4:1.2+Math.random()*2.4,big:big,
 v:(big?26:18)+Math.random()*34,sw:.4+Math.random()*1.1,ph:Math.random()*6.28,a:.55+Math.random()*.45,rot:Math.random()*6.28,rv:(Math.random()-.5)*.8}}
function flake(f){cx.globalAlpha=f.a;if(!f.big){cx.beginPath();cx.arc(f.x,f.y,f.r,0,6.283);cx.fill();return}
 cx.save();cx.translate(f.x,f.y);cx.rotate(f.rot);cx.lineWidth=1.3;cx.lineCap='round';cx.beginPath();
 for(var i=0;i<6;i++){cx.rotate(1.0472);cx.moveTo(0,0);cx.lineTo(0,f.r);cx.moveTo(0,f.r*.55);cx.lineTo(f.r*.32,f.r*.8);cx.moveTo(0,f.r*.55);cx.lineTo(-f.r*.32,f.r*.8)}
 cx.stroke();cx.restore()}
function frame(t){raf=requestAnimationFrame(frame);var dt=Math.min((t-last)/1000||0,.05);last=t;cx.clearRect(0,0,w,h);cx.fillStyle=col;cx.strokeStyle=col;
 for(var i=0;i<fl.length;i++){var f=fl[i];f.y+=f.v*dt;f.ph+=f.sw*dt;f.x+=Math.sin(f.ph)*18*dt;f.rot+=f.rv*dt;if(f.y>h+12||f.x<-20||f.x>w+20)fl[i]=f=mk(true);flake(f)}
 cx.globalAlpha=1}
function setSnow(v,keep){snow=v;SB.setAttribute('aria-pressed',v?'true':'false');if(keep)ls('kq-ny-snow',v?'1':'0');
 if(v){if(!cv){cv=document.createElement('canvas');cv.className='ny-cv';cv.setAttribute('aria-hidden','true');document.body.appendChild(cv);cx=cv.getContext('2d');addEventListener('resize',function(){if(cv)size()})}
  cv.hidden=false;size();var n=Math.round(Math.min(110,Math.max(36,w*h/14000)));fl=[];for(var i=0;i<n;i++)fl.push(mk(false));cancelAnimationFrame(raf);last=0;raf=requestAnimationFrame(frame)}
 else{cancelAnimationFrame(raf);if(cv){cx.clearRect(0,0,w,h);cv.hidden=true}}}
document.addEventListener('visibilitychange',function(){if(!snow)return;cancelAnimationFrame(raf);if(!document.hidden){last=0;raf=requestAnimationFrame(frame)}});
var sv=ls('kq-ny-snow');setSnow(sv?sv==='1':!RM);
SB.addEventListener('click',function(){setSnow(!snow,true)});

/* ---- Jingle Bells, made by the browser (Web Audio) ---- */
var AC=null,OUT=null,playing=false,loopT=0,nextAt=0,BEAT=.3;
var N={C:523.25,D:587.33,E:659.25,F:698.46,G:783.99,g:392,c:261.63,f:349.23,d:293.66},
MEL='E1 E1 E2 E1 E1 E2 E1 G1 C1.5 D.5 E4 F1 F1 F1.5 F.5 F1 E1 E1 E.5 E.5 E1 D1 D1 E1 D2 G2 E1 E1 E2 E1 E1 E2 E1 G1 C1.5 D.5 E4 F1 F1 F1.5 F.5 F1 E1 E1 E.5 E.5 G1 G1 F1 D1 C4'.split(' '),
BAS='c c c c f c d g c c c c f c g c'.split(' ');
function bell(f,t,d,g){var o=AC.createOscillator(),o2=AC.createOscillator(),a=AC.createGain(),a2=AC.createGain();o.type='triangle';o.frequency.value=f;o2.type='sine';o2.frequency.value=f*3.01;
 a.gain.setValueAtTime(0,t);a.gain.linearRampToValueAtTime(g,t+.012);a.gain.exponentialRampToValueAtTime(.0008,t+Math.max(.5,d+.45));
 a2.gain.setValueAtTime(0,t);a2.gain.linearRampToValueAtTime(g*.22,t+.008);a2.gain.exponentialRampToValueAtTime(.0005,t+.3);
 o.connect(a);o2.connect(a2);a.connect(OUT);a2.connect(OUT);o.start(t);o2.start(t);o.stop(t+d+.6);o2.stop(t+.4)}
var NZ=null;function jingle(t,g){if(!NZ){NZ=AC.createBuffer(1,AC.sampleRate*.08,AC.sampleRate);var c=NZ.getChannelData(0);for(var i=0;i<c.length;i++)c[i]=(Math.random()*2-1)*Math.pow(1-i/c.length,2)}
 var s=AC.createBufferSource(),fi=AC.createBiquadFilter(),a=AC.createGain();s.buffer=NZ;fi.type='highpass';fi.frequency.value=6500;a.gain.value=g;s.connect(fi);fi.connect(a);a.connect(OUT);s.start(t)}
function schedule(t0){var t=t0,i;for(i=0;i<MEL.length;i++){var m=MEL[i],d=parseFloat(m.slice(1))*BEAT;bell(N[m[0]],t,d,.2);t+=d}
 for(i=0;i<BAS.length;i++){var b=t0+i*4*BEAT,f=N[BAS[i]];bell(f/2,b,2*BEAT,.16);bell(f/2*1.5,b+2*BEAT,2*BEAT,.11);bell(f,b+BEAT,BEAT,.05);bell(f*1.26,b+3*BEAT,BEAT,.05)}
 for(i=0;i<BAS.length*8;i++)jingle(t0+i*BEAT/2,i%2?.035:.075);return t0+BAS.length*4*BEAT}
function pump(){if(!playing)return;while(nextAt<AC.currentTime+1.5)nextAt=schedule(Math.max(nextAt,AC.currentTime+.08))+2*BEAT;loopT=setTimeout(pump,500)}
function setMusic(v,keep){if(keep)ls('kq-ny-music',v?'1':'0');
 if(v){var C=window.AudioContext||window.webkitAudioContext;if(!C)return;if(!AC)AC=new C();if(AC.state==='suspended')AC.resume();
  OUT=AC.createGain();OUT.gain.value=.5;OUT.connect(AC.destination);playing=true;nextAt=0;pump()}
 else{playing=false;clearTimeout(loopT);if(OUT){try{OUT.gain.setTargetAtTime(0,AC.currentTime,.05)}catch(e){}var o=OUT;OUT=null;setTimeout(function(){try{o.disconnect()}catch(e){}},400)}}
 MB.setAttribute('aria-pressed',playing?'true':'false');S.classList.toggle('ny-on',playing)}
MB.addEventListener('click',function(e){e.stopPropagation();setMusic(!playing,true)});
if(ls('kq-ny-music')==='1'){var first=function(e){removeEventListener('pointerdown',first,true);removeEventListener('keydown',first,true);if(e.target&&e.target.closest&&e.target.closest('#nyMusic'))return;if(!playing)setMusic(true)};
 addEventListener('pointerdown',first,true);addEventListener('keydown',first,true)}
document.addEventListener('visibilitychange',function(){if(AC&&playing){if(document.hidden)AC.suspend();else{AC.resume();nextAt=0}}});
window.KQNY={state:function(){return{snow:snow,flakes:fl.length,music:playing,ctx:AC?AC.state:null}}};
})();</script>"""


def band(lang, i):
    bulbs = "<i></i>" * 22
    unit = lambda k: f'<span><b>0</b><small>{T[k][i]}</small></span>'
    return (f'{CSS}<section class="ny" id="ny" hidden data-w="{FROM[0]},{FROM[1]},{TO[0]},{TO[1]}" aria-labelledby="nyH"><div class="wrap"><div class="ny-box">'
            f'<span class="ny-stars" aria-hidden="true"></span><span class="ny-gar" aria-hidden="true">{bulbs}</span>'
            f'<div class="ny-in">{BELLS}<div class="ny-mid"><p class="ny-kick">{T["kick"][i]}</p>'
            f'<h2 class="ny-h" id="nyH" data-until="{T["until"][i]}" data-happy="{T["happy"][i]}">{T["happy"][i].replace(" {y}", "")}</h2>'
            f'<div class="ny-cd" role="timer">{unit("d")}{unit("h")}{unit("m")}{unit("s")}</div>'
            f'<p class="ny-wish">{T["wish"][i]}</p>'
            f'<div class="ny-btns"><button type="button" class="ny-b" id="nyMusic" aria-pressed="false">🎵 {T["music"][i]}</button>'
            f'<button type="button" class="ny-b" id="nySnow" aria-pressed="true">❄️ {T["snow"][i]}</button></div></div>{TREE}</div>'
            f'<svg class="ny-drift" viewBox="0 0 1200 26" preserveAspectRatio="none" aria-hidden="true"><path d="M0 26V14c80-12 160-12 240-2s160 10 240-2 160-12 240-1 160 11 240 1 160-12 240-4v20z" fill="#fff" fill-opacity=".92"/></svg>'
            f'</div></div></section>{JS}')
