# New Year on the website (Dec 2026). Prefix `ny-`, build alias `NYR`.
# Shown only from 1 December to 10 January (Tashkent date); the pages are static, so the browser decides and does
# nothing on other days. `?ny=1` shows everything on any day (for checking).
#
# Two parts:
# 1. `site(i)`: on EVERY website page (page template in build.py). The snow engine `window.KQSNOW`: falling snow on a
#    canvas over the page (`.ny-cv`), wind from the pointer, snow settling on "ledges" (cards), sparkles, and Santa's sleigh
#    flying across now and then and dropping presents. Pages other than the home page get a lighter snowfall and a small
#    round switch (`.ny-tg`, bottom left). One switch for all of it: localStorage `kq-ny-snow`. With "reduce motion" on in
#    the device, everything starts switched off.
# 2. `band(lang, i)`: the card at the top of the HOME page: countdown to 1 January (Asia/Tashkent), northern lights, a
#    garland, a tree, bells, music, fireworks at midnight, and the wish tree.
#    Music: three old melodies, all public domain, played by the browser with Web Audio (no file): "Jingle Bells"
#    (J. Pierpont, 1857), "We Wish You a Merry Christmas" (English traditional), "Deck the Halls" (Welsh traditional).
#    `SONGS` holds the notes. Browsers allow sound only after a tap, so it starts with the Music button; that choice is
#    kept in `kq-ny-music` (and the song in `kq-ny-song`) and then the music starts at the first tap of a later visit.
#    Fireworks: the birthday engine `birthdays.FX` (`KQFX`), when the countdown reaches zero and once per visit on 1 January.
#    Wish tree: visitors hang a wish on the tree as an ornament (`portal/sql/78-newyear-wishes.sql`: anon
#    `ny_wishes_list` / `ny_wish_add`, admin `ny_wish_hide`; same text filter and limits as the birthday wishes). If the
#    database part is not installed, the wish button simply does not appear.
import json
import birthdays as BD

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
     "music": ("Muzıka", "Music", "Musiqa", "Музыка"), "snow": ("Qar", "Snow", "Qor", "Снег"),
     "next": ("Keyingi qosıq", "Next song", "Keyingi qo‘shiq", "Следующая песня"),
     "fire": ("Salyut", "Fireworks", "Salyut", "Салют"),
     "tree": ("Tilekler shırshası", "Wish tree", "Tilaklar archasi", "Ёлка желаний"),
     "tree_p": ("Jańa jıl tilegińizdi jazıń — ol shırshaǵa oyınshıq bolıp ilinedi. Oyınshıqtı bassańız, tilekti oqıysız.",
                "Write your New Year wish and it hangs on the tree as an ornament. Tap an ornament to read its wish.",
                "Yangi yil tilagingizni yozing — u archaga o‘yinchoq bo‘lib ilinadi. O‘yinchoqni bossangiz, tilakni o‘qiysiz.",
                "Напишите новогоднее желание — оно повиснет на ёлке игрушкой. Нажмите на игрушку, чтобы прочитать."),
     "w_name": ("Atıńız", "Your name", "Ismingiz", "Ваше имя"),
     "w_body": ("Jańa jıl tilegińiz…", "Your New Year wish…", "Yangi yil tilagingiz…", "Ваше новогоднее желание…"),
     "w_send": ("Shırshaǵa iliw", "Hang on the tree", "Archaga ilish", "Повесить на ёлку"),
     "w_ok": ("Rahmet! Tilegińiz shırshaǵa ilindi ✨", "Thank you! Your wish is on the tree ✨", "Rahmat! Tilagingiz archaga ilindi ✨", "Спасибо! Желание уже на ёлке ✨"),
     "w_empty": ("Shırsha ele bos. Birinshi tilekti siz jazıń!", "The tree is still empty. Be the first to hang a wish!",
                 "Archa hali bo‘sh. Birinchi tilakni siz yozing!", "Ёлка пока пустая. Повесьте первое желание!"),
     "w_all": ("Barlıq tilekler", "All wishes", "Barcha tilaklar", "Все желания"),
     "w_closed": ("Tilekler qabıllaw jabıq", "Wishes are closed for now", "Tilaklar qabul qilinmayapti", "Приём желаний закрыт"),
     "snow_tip": ("Qar hám Ayaz ata", "Snow and Santa", "Qor va Qorbobo", "Снег и Дед Мороз")}

# ---------------------------------------------------------------- the songs (public domain melodies)
# melody: "note/beats" (R = rest); chords: one per bar (m = minor); bpb = beats per bar; pick = pick-up beats before
# bar 1; up = octaves to raise the melody; b = seconds per beat.
SONGS = [
    {"n": "Jingle Bells", "b": .3, "bpb": 4, "pick": 0, "up": 0,
     "m": "E5/1 E5/1 E5/2 E5/1 E5/1 E5/2 E5/1 G5/1 C5/1.5 D5/.5 E5/4 F5/1 F5/1 F5/1.5 F5/.5 F5/1 E5/1 E5/1 E5/.5 E5/.5 E5/1 D5/1 D5/1 E5/1 D5/2 G5/2 "
          "E5/1 E5/1 E5/2 E5/1 E5/1 E5/2 E5/1 G5/1 C5/1.5 D5/.5 E5/4 F5/1 F5/1 F5/1.5 F5/.5 F5/1 E5/1 E5/1 E5/.5 E5/.5 G5/1 G5/1 F5/1 D5/1 C5/4",
     "c": "C C C C F C D G C C C C F C G C"},
    {"n": "We Wish You a Merry Christmas", "b": .34, "bpb": 3, "pick": 1, "up": 1,
     "m": "D4/1 G4/1 G4/.5 A4/.5 G4/.5 F#4/.5 E4/1 E4/1 E4/1 A4/1 A4/.5 B4/.5 A4/.5 G4/.5 F#4/1 D4/1 D4/1 B4/1 B4/.5 C5/.5 B4/.5 A4/.5 G4/1 E4/1 D4/.5 D4/.5 E4/1 A4/1 F#4/1 G4/2 "
          "D4/1 G4/1 G4/1 G4/1 F#4/2 F#4/1 G4/1 F#4/1 E4/1 D4/2 A4/1 B4/1 A4/1 G4/1 D5/1 D4/1 D4/.5 D4/.5 E4/1 A4/1 F#4/1 G4/2 R/1",
     "c": "G C A D B Em D G G D Em D G G D G"},
    {"n": "Deck the Halls", "b": .3, "bpb": 4, "pick": 0, "up": 1,
     "m": "G4/1.5 F4/.5 E4/1 D4/1 C4/1 D4/1 E4/1 C4/1 D4/.5 E4/.5 F4/.5 D4/.5 E4/1.5 D4/.5 C4/1 B3/1 C4/2 "
          "G4/1.5 F4/.5 E4/1 D4/1 C4/1 D4/1 E4/1 C4/1 D4/.5 E4/.5 F4/.5 D4/.5 E4/1.5 D4/.5 C4/1 B3/1 C4/2 "
          "D4/1.5 E4/.5 F4/1 D4/1 E4/1.5 F4/.5 G4/1 D4/1 E4/.5 F#4/.5 G4/1 A4/.5 B4/.5 C5/1 B4/1 A4/1 G4/2 "
          "G4/1.5 F4/.5 E4/1 D4/1 C4/1 D4/1 E4/1 C4/1 A4/.5 A4/.5 A4/.5 A4/.5 G4/1.5 F4/.5 E4/1 D4/1 C4/2",
     "c": "C C G C C C G C G C D G C C F C"},
]

# ---------------------------------------------------------------- Santa's sleigh (drawn once, flown on the canvas)
SANTA = ('<svg xmlns="http://www.w3.org/2000/svg" width="300" height="100" viewBox="0 0 300 100">'
         '<path d="M96 50C130 44 150 46 176 50M96 50c50-4 90-6 142-2" stroke="#ffd34d" stroke-width="1.6" fill="none"/>'
         # sleigh
         '<path d="M26 84h80q14 0 16-12" stroke="#ffd34d" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
         '<path d="M40 76v8M92 76v8" stroke="#ffd34d" stroke-width="3"/>'
         '<path d="M24 46c-4 20 4 30 18 30h54c14 0 22-10 24-26h-12c-2 8-8 12-16 12H50c-8 0-12-6-12-16z" fill="#c62828"/>'
         '<path d="M24 46c-2-8 4-14 10-12 6 2 6 10 0 12" fill="none" stroke="#ffd34d" stroke-width="3" stroke-linecap="round"/>'
         # sack and Santa
         '<circle cx="50" cy="46" r="15" fill="#8d5a2b"/><path d="M42 33q8-8 16 0" stroke="#6b4320" stroke-width="3" fill="none"/>'
         '<circle cx="80" cy="50" r="14" fill="#e53935"/><rect x="68" y="56" width="26" height="5" fill="#222"/>'
         '<circle cx="86" cy="32" r="8" fill="#ffd7b5"/><path d="M79 34q7 14 15 0q-1 10-8 11q-6-1-7-11z" fill="#fff"/>'
         '<path d="M78 29q6-14 20-8l-18 10z" fill="#e53935"/><circle cx="99" cy="21" r="3.5" fill="#fff"/><rect x="77" y="27" width="17" height="4" rx="2" fill="#fff"/>'
         # two reindeer
         + "".join(
             f'<g transform="translate({x} 0)"><ellipse cx="0" cy="52" rx="21" ry="9" fill="#8d5a2b"/>'
             '<path d="M14 48l14-14 9 3-3 8-9 2-4 8z" fill="#8d5a2b"/>'
             '<path d="M30 33l-2-10m0 4l-5-4m5 0l4-5M34 34l3-9m0 4l5-3" stroke="#6b4320" stroke-width="2" fill="none" stroke-linecap="round"/>'
             '<path d="M-14 56l-12 16M-8 58l-4 18M10 58l10 16M16 55l14 10" stroke="#8d5a2b" stroke-width="4" stroke-linecap="round"/>'
             '<path d="M-20 50l-7-5" stroke="#8d5a2b" stroke-width="4" stroke-linecap="round"/>'
             f'<circle cx="37" cy="38" r="2.6" fill="{nose}"/><circle cx="29" cy="37" r="1.3" fill="#fff"/></g>'
             for x, nose in ((176, "#3b2412"), (238, "#ff3b3b")))
         + '</svg>')

# ---------------------------------------------------------------- 1. every page: snow engine
ENGINE = r"""<script>(function(){if(window.KQSNOW)return;
var CFG=__CFG__,P=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tashkent',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date()).split('-'),M=+P[1],D=+P[2];
var W=CFG.w,ON=(M===W[0]&&D>=W[1])||(M===W[2]&&D<=W[3])||/[?&]ny=1/.test(location.search);
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
var RM=!!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);
var cv=null,cx=null,fl=[],sp=[],gifts=[],raf=0,snow=false,w=0,h=0,dpr=1,last=0,col='#fff',pile='#fff',edge='#9cc4e6';
var home=false,ledgeSel='',ledges=[],px=-999,py=-999,pt=0,cbs=[],santa=null,simg=null,stimer=0,scount=0;
if(!ON){window.KQSNOW={on:false,enabled:function(){return false},set:function(){},onChange:function(){},ledges:function(){},spark:function(){},santa:function(){},state:function(){return{on:false}}};return}
var st=document.createElement('style');st.textContent='.ny-cv{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:60;color:light-dark(#7fb0dc,#ffffff)}'
 +'.ny-cv[hidden],.ny-tg[hidden]{display:none!important}'
 +'.ny-tg{position:fixed;left:14px;bottom:14px;z-index:61;width:42px;height:42px;border-radius:50%;border:1px solid light-dark(#c9dbe8,#35505e);background:light-dark(#fff,#132a36);font-size:19px;line-height:1;cursor:pointer;box-shadow:0 6px 18px -8px rgba(0,0,0,.45);opacity:.55;transition:opacity .2s,transform .2s}'
 +'.ny-tg:hover,.ny-tg:focus-visible{opacity:1;transform:scale(1.06)}.ny-tg[aria-pressed="true"]{opacity:.95}.ny-tg:focus-visible{outline:3px solid #ffd34d;outline-offset:2px}'
 +'@media print{.ny-cv,.ny-tg{display:none!important}}';
document.head.appendChild(st);
function size(){dpr=Math.min(window.devicePixelRatio||1,2);w=innerWidth;h=innerHeight;cv.width=w*dpr;cv.height=h*dpr;cx.setTransform(dpr,0,0,dpr,0,0);
 col=getComputedStyle(cv).color;var dark=/255,\s*255,\s*255/.test(col);pile=dark?'#ffffff':'#f3f9ff';edge=dark?'rgba(255,255,255,.0)':'rgba(127,176,220,.95)'}
function mk(top){var big=Math.random()<.16;return{x:Math.random()*w,y:top?-12:Math.random()*h,r:big?5+Math.random()*4:1.2+Math.random()*2.4,big:big,
 v:(big?26:18)+Math.random()*34,sw:.4+Math.random()*1.1,ph:Math.random()*6.28,a:.55+Math.random()*.45,rot:Math.random()*6.28,rv:(Math.random()-.5)*.8,vx:0,vy:0}}
function flake(f){cx.globalAlpha=f.a;if(!f.big){cx.beginPath();cx.arc(f.x,f.y,f.r,0,6.283);cx.fill();return}
 cx.save();cx.translate(f.x,f.y);cx.rotate(f.rot);cx.lineWidth=1.3;cx.lineCap='round';cx.beginPath();
 for(var i=0;i<6;i++){cx.rotate(1.0472);cx.moveTo(0,0);cx.lineTo(0,f.r);cx.moveTo(0,f.r*.55);cx.lineTo(f.r*.32,f.r*.8);cx.moveTo(0,f.r*.55);cx.lineTo(-f.r*.32,f.r*.8)}
 cx.stroke();cx.restore()}
/* snow settling on the top edge of cards */
var COLW=6,PMAX=13;
function findLedges(){ledges=[];if(!ledgeSel)return;document.querySelectorAll(ledgeSel).forEach(function(el){ledges.push({el:el,hh:null,x:0,y:0,n:0})})}
function placeLedges(){var hd=document.querySelector('header.top'),hb=40;if(hd){var hr=hd.getBoundingClientRect();if(hr.bottom>0&&hr.top<=0)hb=hr.bottom+3}
 for(var i=0;i<ledges.length;i++){var L=ledges[i],r=L.el.getBoundingClientRect(),rad=parseFloat(getComputedStyle(L.el).borderTopLeftRadius)||0,x0=r.left+rad*.6,x1=r.right-rad*.6,n=Math.max(0,Math.floor((x1-x0)/COLW));
 L.vis=r.width>0&&r.top>hb&&r.top<h-10;L.x=x0;L.y=r.top;if(!L.hh||L.n!==n){L.hh=new Float32Array(n);L.n=n}}}
function settle(f){for(var i=0;i<ledges.length;i++){var L=ledges[i];if(!L.vis||!L.n)continue;var c=Math.floor((f.x-L.x)/COLW);if(c<0||c>=L.n)continue;
 if(f.y>=L.y-L.hh[c]-1&&f.y<=L.y+8){if(L.hh[c]<PMAX){var add=f.big?1.6:.9;L.hh[c]=Math.min(PMAX,L.hh[c]+add);if(c>0)L.hh[c-1]=Math.min(PMAX,L.hh[c-1]+add*.5);if(c<L.n-1)L.hh[c+1]=Math.min(PMAX,L.hh[c+1]+add*.5)}return true}}return false}
function drawLedges(){cx.globalAlpha=1;for(var i=0;i<ledges.length;i++){var L=ledges[i];if(!L.vis||!L.n)continue;var any=false,k;for(k=0;k<L.n;k++)if(L.hh[k]>.4){any=true;break}if(!any)continue;
 cx.beginPath();cx.moveTo(L.x,L.y+1);for(k=0;k<L.n;k++){var xx=L.x+k*COLW+COLW/2;cx.lineTo(xx,L.y+1-L.hh[k])}cx.lineTo(L.x+L.n*COLW,L.y+1);cx.closePath();cx.fillStyle=pile;cx.fill();
 cx.beginPath();cx.moveTo(L.x,L.y+1);for(k=0;k<L.n;k++)cx.lineTo(L.x+k*COLW+COLW/2,L.y+1-L.hh[k]);cx.lineTo(L.x+L.n*COLW,L.y+1);cx.strokeStyle=edge;cx.lineWidth=1;cx.stroke()}}
function melt(q){for(var i=0;i<ledges.length;i++){var L=ledges[i];if(L.hh)for(var k=0;k<L.n;k++)L.hh[k]*=q}}
/* sparkles (star, new wishes, Santa's trail) */
var SC=['#ffe58a','#ffffff','#ffd34d','#bfe3ff','#ff9ec4'];
function spark(x,y,n,cols,pow){if(!cv||!snow)return;cols=cols||SC;pow=pow||1;for(var i=0;i<(n||18);i++){var a=Math.random()*6.283,v=(30+Math.random()*110)*pow;sp.push({x:x,y:y,vx:Math.cos(a)*v,vy:Math.sin(a)*v-30*pow,l:1,d:.9+Math.random()*.9,r:1+Math.random()*2.2,c:cols[Math.random()*cols.length|0]})}}
function drawSparks(dt){if(!sp.length)return;cx.globalCompositeOperation='lighter';for(var i=sp.length-1;i>=0;i--){var s=sp[i];s.l-=s.d*dt;if(s.l<=0){sp.splice(i,1);continue}s.vy+=120*dt;s.x+=s.vx*dt;s.y+=s.vy*dt;s.vx*=.985;
 cx.globalAlpha=s.l;cx.fillStyle=s.c;cx.beginPath();var r=s.r*(.6+s.l);cx.moveTo(s.x,s.y-r*2);cx.quadraticCurveTo(s.x,s.y,s.x+r*2,s.y);cx.quadraticCurveTo(s.x,s.y,s.x,s.y+r*2);cx.quadraticCurveTo(s.x,s.y,s.x-r*2,s.y);cx.quadraticCurveTo(s.x,s.y,s.x,s.y-r*2);cx.fill()}
 cx.globalCompositeOperation='source-over';cx.globalAlpha=1}
/* Santa's sleigh: flies across and drops presents */
var GC=['#e53935','#43a047','#1e88e5','#fdd835','#8e24aa'];
function fly(force){if(!snow||santa||(!force&&document.hidden))return;if(!simg){simg=new Image();simg.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(CFG.santa)}
 var sc=w<600?.55:w<1000?.75:.95,dir=scount++%2?-1:1,dur=w<600?6.5:9;santa={t:0,dur:dur,sc:sc,dir:dir,y0:h*(.1+Math.random()*.12)+30,drops:[.28+Math.random()*.08,.5+Math.random()*.08,.72+Math.random()*.08],tr:0}}
function drawSanta(dt){if(!santa)return;var s=santa;s.t+=dt;var k=s.t/s.dur,W2=300*s.sc,x=(s.dir>0?-W2+(w+W2*2)*k:w+W2-(w+W2*2)*k),y=s.y0+Math.sin(s.t*2.1)*12-Math.sin(k*3.1416)*26;
 if(k>=1){santa=null;return}
 if(simg&&simg.complete&&simg.naturalWidth){cx.save();cx.globalAlpha=1;cx.translate(x,y);if(s.dir<0)cx.scale(-1,1);cx.rotate(Math.cos(s.t*2.1)*.05);cx.drawImage(simg,s.dir<0?-W2:0,0,W2,100*s.sc);cx.restore()}
 s.tr+=dt;if(s.tr>.045){s.tr=0;var tx=s.dir>0?x+10*s.sc:x-10*s.sc;spark(tx,y+78*s.sc,2,['#ffe58a','#fff','#ffd34d'],.35)}
 while(s.drops.length&&k>=s.drops[0]){s.drops.shift();gifts.push({x:(s.dir>0?x+60*s.sc:x-60*s.sc),y:y+60*s.sc,vx:s.dir*40,vy:10,rot:0,rv:(Math.random()-.5)*5,c:GC[Math.random()*GC.length|0],s:(10+Math.random()*5)*(s.sc+.25),l:1})}}
function drawGifts(dt){for(var i=gifts.length-1;i>=0;i--){var g=gifts[i];g.vy+=150*dt;if(g.vy>170)g.vy=170;g.x+=g.vx*dt;g.vx*=.99;g.y+=g.vy*dt;g.rot+=g.rv*dt;
 if(g.y>h*.72){g.l-=dt*2.2;if(g.l<=0){spark(g.x,g.y,14,null,.7);gifts.splice(i,1);continue}}
 cx.save();cx.globalAlpha=Math.max(0,g.l);cx.translate(g.x,g.y);cx.rotate(g.rot);cx.fillStyle=g.c;cx.fillRect(-g.s/2,-g.s/2,g.s,g.s);cx.fillStyle='#fff8d6';cx.fillRect(-g.s*.1,-g.s/2,g.s*.2,g.s);cx.fillRect(-g.s/2,-g.s*.1,g.s,g.s*.2);
 cx.beginPath();cx.arc(-g.s*.16,-g.s*.6,g.s*.16,0,6.283);cx.arc(g.s*.16,-g.s*.6,g.s*.16,0,6.283);cx.fill();cx.restore()}cx.globalAlpha=1}
function frame(t){raf=requestAnimationFrame(frame);var dt=Math.min((t-last)/1000||0,.05);last=t;cx.clearRect(0,0,w,h);placeLedges();cx.fillStyle=col;cx.strokeStyle=col;
 var wind=t-pt<700;
 for(var i=0;i<fl.length;i++){var f=fl[i];if(wind){var dx=f.x-px,dy=f.y-py,d2=dx*dx+dy*dy;if(d2<12100&&d2>1){var d=Math.sqrt(d2),q=(110-d)/110*900*dt;f.vx+=dx/d*q;f.vy+=dy/d*q*.6}}
  f.vx*=.94;f.vy*=.94;f.y+=(f.v+f.vy)*dt;f.ph+=f.sw*dt;f.x+=(Math.sin(f.ph)*18+f.vx)*dt;f.rot+=f.rv*dt;
  if(ledges.length&&f.vy<30&&settle(f)){fl[i]=f=mk(true);continue}
  if(f.y>h+12||f.x<-30||f.x>w+30)fl[i]=f=mk(true);flake(f)}
 drawLedges();cx.fillStyle=col;drawSanta(dt);drawGifts(dt);drawSparks(dt);cx.globalAlpha=1}
function plan(first){clearTimeout(stimer);if(!snow||RM)return;stimer=setTimeout(function(){fly();plan()},first||(55000+Math.random()*30000))}
function start(){if(!cv){cv=document.createElement('canvas');cv.className='ny-cv';cv.setAttribute('aria-hidden','true');document.body.appendChild(cv);cx=cv.getContext('2d');
  addEventListener('resize',function(){if(cv&&snow)size()});addEventListener('scroll',function(){melt(.965)},{passive:true});
  addEventListener('pointermove',function(e){px=e.clientX;py=e.clientY;pt=performance.now()},{passive:true})}
 cv.hidden=false;size();findLedges();var cap=home?110:55,n=Math.round(Math.min(cap,Math.max(home?36:22,w*h/(home?14000:26000))));fl=[];for(var i=0;i<n;i++)fl.push(mk(false));
 cancelAnimationFrame(raf);last=0;raf=requestAnimationFrame(frame);plan(home?7000:22000)}
function stop(){cancelAnimationFrame(raf);clearTimeout(stimer);santa=null;gifts=[];sp=[];if(cv){cx.clearRect(0,0,w,h);cv.hidden=true}}
function set(v,keep){v=!!v;if(keep)ls('kq-ny-snow',v?'1':'0');if(v===snow)return;snow=v;if(v)start();else stop();for(var i=0;i<cbs.length;i++)cbs[i](v)}
document.addEventListener('visibilitychange',function(){if(!snow)return;cancelAnimationFrame(raf);if(!document.hidden){last=0;raf=requestAnimationFrame(frame)}});
function boot(){home=!!document.getElementById('ny');var sv=ls('kq-ny-snow'),want=sv?sv==='1':!RM;
 if(!home){var b=document.createElement('button');b.type='button';b.className='ny-tg';b.textContent='❄️';b.title=CFG.tip;b.setAttribute('aria-label',CFG.tip);b.setAttribute('aria-pressed',want?'true':'false');
  b.onclick=function(){set(!snow,true);b.setAttribute('aria-pressed',snow?'true':'false')};document.body.appendChild(b)}
 set(want)}
window.KQSNOW={on:true,rm:RM,enabled:function(){return snow},set:set,onChange:function(f){cbs.push(f)},ledges:function(s){ledgeSel=s;if(snow)findLedges()},spark:spark,
 santa:function(){fly(true)},state:function(){var p=0;ledges.forEach(function(L){if(L.hh)for(var k=0;k<L.n;k++)p+=L.hh[k]});return{on:true,snow:snow,home:home,flakes:fl.length,sparks:sp.length,santa:!!santa,gifts:gifts.length,ledges:ledges.length,pile:Math.round(p)}}};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();</script>"""


def site(i):
    """Snow engine for every website page (the same text on every page, so the build shares it as one file per language)."""
    cfg = {"w": [FROM[0], FROM[1], TO[0], TO[1]], "tip": T["snow_tip"][i], "santa": SANTA}
    return ENGINE.replace("__CFG__", json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/"))


# ---------------------------------------------------------------- 2. the home page card
CSS = """<style>
.ny{padding:14px 0}.ny[hidden],.ny [hidden]{display:none!important}
.ny-box{position:relative;overflow:hidden;border-radius:24px;padding:34px 24px 30px;color:#fff;text-align:center;
 background:radial-gradient(120% 90% at 50% 0%,#1d4f7c 0%,#0f2f57 45%,#081a36 100%);box-shadow:0 16px 44px -20px rgba(8,26,54,.9)}
.ny-aur{position:absolute;left:-10%;right:-10%;top:-40%;height:260px;pointer-events:none;filter:blur(30px);opacity:.36;mix-blend-mode:screen}
.ny-aur i{position:absolute;inset:0;border-radius:50%;background:linear-gradient(100deg,transparent 5%,#38f2a4 28%,#35c8ff 46%,transparent 60%,#a36bff 78%,transparent 95%);transform-origin:50% 0;animation:ny-aur 16s ease-in-out infinite alternate}
.ny-aur i+i{background:linear-gradient(80deg,transparent 10%,#7dffb9 30%,transparent 48%,#62a8ff 66%,#d08bff 80%,transparent 96%);opacity:.7;animation-duration:23s;animation-direction:alternate-reverse}
@keyframes ny-aur{0%{transform:translateX(-9%) skewX(-14deg) scaleY(.75)}50%{transform:translateX(5%) skewX(8deg) scaleY(1.08)}100%{transform:translateX(10%) skewX(-6deg) scaleY(.86)}}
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
.ny-star{transform-box:fill-box;transform-origin:50% 50%;animation:ny-star 2.2s ease-in-out infinite;cursor:pointer;pointer-events:auto}
@keyframes ny-star{0%,100%{transform:scale(1);filter:drop-shadow(0 0 3px #ffe58a)}50%{transform:scale(1.18);filter:drop-shadow(0 0 9px #ffe58a)}}
.ny-kick{margin:0 0 4px;font-size:13.5px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#ffd98a}
.ny-h{margin:0 0 14px;font-size:clamp(22px,4.2vw,38px);line-height:1.15;font-weight:800;background:linear-gradient(90deg,#fff 0%,#ffe9a8 25%,#fff 50%,#bfe3ff 75%,#fff 100%);background-size:200% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:ny-shine 6s linear infinite}
@keyframes ny-shine{to{background-position:-200% 0}}
.ny-cd{display:flex;justify-content:center;gap:10px;margin:0 0 14px}
.ny-cd span{min-width:68px;padding:10px 6px 8px;border-radius:16px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.22);backdrop-filter:blur(4px)}
.ny-cd b{display:block;font-size:clamp(22px,4vw,32px);line-height:1;font-variant-numeric:tabular-nums}
.ny-cd b.ny-flip{animation:ny-flip .35s ease-out}
@keyframes ny-flip{from{transform:translateY(-35%);opacity:.2}to{transform:none;opacity:1}}
.ny-cd small{display:block;margin-top:5px;font-size:11.5px;color:#cfe3f7}
.ny-wish{margin:0 auto 16px;max-width:560px;font-size:15px;color:#e6f1fc}
.ny-btns{display:flex;justify-content:center;gap:10px;flex-wrap:wrap}
.ny-b{font:inherit;font-weight:700;font-size:14px;color:#fff;cursor:pointer;padding:9px 16px;border-radius:999px;border:1px solid rgba(255,255,255,.4);background:rgba(255,255,255,.12)}
.ny-b:hover{background:rgba(255,255,255,.22)}.ny-b[aria-pressed="true"],.ny-b[aria-expanded="true"]{background:#fff;color:#0f2f57;border-color:#fff}
.ny-b:focus-visible,.ny-o:focus-visible{outline:3px solid #ffd34d;outline-offset:2px}
.ny-now{margin:10px 0 0;font-size:13px;color:#cfe3f7;min-height:18px}
.ny-drift{position:absolute;left:0;right:0;bottom:-1px;width:100%;height:26px;pointer-events:none}
/* wish tree */
.ny-wt{position:relative;max-width:900px;margin:18px auto 6px;padding:18px;border-radius:20px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18);display:grid;grid-template-columns:minmax(220px,340px) 1fr;gap:18px;text-align:left;align-items:start}
.ny-wt-tree{position:relative;width:100%;aspect-ratio:300/330;margin:0 auto;container-type:inline-size}
.ny-wt-tree>svg{position:absolute;inset:0;width:100%;height:100%}
.ny-o{position:absolute;box-sizing:border-box;width:8.6cqw;height:8.6cqw;min-width:0;min-height:0;font-size:0;line-height:0;transform:translate(-50%,-50%);border-radius:50%;border:0;padding:0;cursor:pointer;background:radial-gradient(circle at 32% 28%,#fff 0 12%,var(--c) 38%,color-mix(in srgb,var(--c) 55%,#000) 100%);box-shadow:0 0 9px 1px color-mix(in srgb,var(--c) 70%,transparent);animation:ny-sway 3.2s ease-in-out infinite;transform-origin:50% -60%}
.ny-o::before{content:"";position:absolute;left:38%;top:-22%;width:24%;height:26%;border-radius:2px 2px 0 0;background:#ffd34d}
.ny-o:nth-child(2n){animation-delay:-1.1s}.ny-o:nth-child(3n){animation-delay:-2s}
.ny-o.ny-new{animation:ny-drop .7s cubic-bezier(.2,1.4,.4,1) 1,ny-sway 3.2s ease-in-out .7s infinite}
.ny-o.ny-sel{outline:3px solid #fff;outline-offset:2px}
@keyframes ny-sway{0%,100%{transform:translate(-50%,-50%) rotate(-7deg)}50%{transform:translate(-50%,-50%) rotate(7deg)}}
@keyframes ny-drop{from{transform:translate(-50%,-260%) scale(.4);opacity:0}to{transform:translate(-50%,-50%) scale(1);opacity:1}}
.ny-wt h3{margin:0 0 6px;font-size:19px;color:#fff}.ny-wt-p{margin:0 0 12px;font-size:13.5px;color:#d5e6f7}
.ny-wt form{display:grid;gap:8px;margin:0 0 12px}
.ny-wt input,.ny-wt textarea{font:inherit;font-size:15px;width:100%;box-sizing:border-box;padding:10px 12px;border-radius:12px;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.95);color:#10283c}
.ny-wt textarea{resize:vertical;min-height:62px}
.ny-wt-send{justify-self:start;font:inherit;font-weight:800;font-size:14.5px;cursor:pointer;padding:10px 18px;border-radius:999px;border:0;color:#0f2f57;background:linear-gradient(90deg,#ffe58a,#ffd34d)}
.ny-wt-send:disabled{opacity:.6;cursor:default}.ny-wt-send:focus-visible{outline:3px solid #fff;outline-offset:2px}
.ny-wt-m{margin:0;font-size:13.5px;color:#ffe9a8;min-height:18px}
.ny-wt-bub{margin:0 0 12px;padding:12px 14px;border-radius:14px;background:#fff;color:#10283c;position:relative}
.ny-wt-bub p{margin:0 0 4px;font-size:15px;overflow-wrap:anywhere}.ny-wt-bub b{font-size:13px;color:#3a5a78}
.ny-wt-x{position:absolute;right:8px;top:6px;border:0;background:none;cursor:pointer;font-size:14px;color:#a3202c}
.ny-wt-all summary{cursor:pointer;font-weight:700;font-size:13.5px;color:#fff}
.ny-wt-list{list-style:none;margin:8px 0 0;padding:0;max-height:190px;overflow:auto;display:grid;gap:6px}
.ny-wt-list li{padding:8px 10px;border-radius:10px;background:rgba(255,255,255,.1);font-size:13.5px;color:#eef6ff;overflow-wrap:anywhere;cursor:pointer}
.ny-wt-list li b{color:#ffe9a8;margin-right:6px}
@media (max-width:760px){.ny-wt{grid-template-columns:1fr;padding:14px}.ny-wt-tree{max-width:300px}}
@media (max-width:640px){.ny-box{padding:38px 14px 30px}.ny-in{grid-template-columns:1fr;gap:4px}.ny-art{max-height:96px;width:auto;margin:0 auto}.ny-art.ny-tree{order:-1}.ny-bellsw{display:none}.ny-cd{gap:6px}.ny-cd span{min-width:58px}}
@media (prefers-reduced-motion:reduce){.ny-stars,.ny-gar i,.ny-bells,.ny-orn circle,.ny-star,.ny-h,.ny-aur i,.ny-o,.ny-cd b.ny-flip{animation:none}}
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
        '<path class="ny-star" data-star d="m60 4 3.600 7.600 8.300 1.100-6.100 5.800 1.500 8.300L60 22.800l-7.300 4 1.500-8.300-6.100-5.800 8.300-1.100z" fill="#ffe58a"/></svg>')

# the big tree of the wish panel (300 x 330) and the places where ornaments hang
BIGTREE = ('<svg viewBox="0 0 300 330" aria-hidden="true"><rect x="134" y="292" width="32" height="32" rx="4" fill="#7a4a21"/>'
           '<path d="M150 30 88 120h26L58 205h30L22 295h256l-66-90h30l-56-85h26z" fill="#178a4b"/>'
           '<path d="M150 30 88 120h26L58 205h30L22 295h128z" fill="#22a85c"/>'
           '<path d="M70 268c50 16 110 16 160 0M92 182c36 12 80 12 116 0M112 104c24 9 52 9 76 0" stroke="#fff" stroke-opacity=".55" stroke-width="4" stroke-linecap="round" fill="none"/>'
           '<path class="ny-star" data-star d="m150 4 7.500 15.800 17.300 2.300-12.700 12 3.100 17.200L150 43l-15.200 8.300 3.100-17.200-12.700-12 17.300-2.300z" fill="#ffe58a"/></svg>')


def _slots():
    tiers = ((30, 120, 62), (70, 205, 92), (130, 295, 128))   # apex y, base y, half width at the base
    rows = ((84, 2), (110, 3), (142, 3), (170, 4), (198, 4), (228, 4), (256, 5), (282, 5))
    out = []
    for r, (y, n) in enumerate(rows):
        hw = max(b * (y - a) / (base - a) for a, base, b in tiers if a < y <= base) - 16
        for k in range(n):
            x = 150 + (0 if n == 1 else (-hw + 2 * hw * k / (n - 1))) + (5 if r % 2 else -5)
            out.append((round(x / 300 * 100, 1), round(y / 330 * 100, 1)))
    order = sorted(range(len(out)), key=lambda k: (k * 11) % len(out))   # fill the tree evenly, not row by row
    return [out[k] for k in order]


SLOTS = _slots()

JS = r"""<script>(function(){var S=document.getElementById('ny');if(!S)return;var X=window.KQSNOW;
if(!X||!X.on){S.remove();return}
var C=__CFG__,TX=C.t;
var P=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tashkent',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date()).split('-'),Y=+P[0],M=+P[1],D=+P[2];
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
function ss(k,v){try{if(v===undefined)return sessionStorage.getItem(k);sessionStorage.setItem(k,v)}catch(e){return null}}
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
var NY=M===12?Y+1:Y,H=S.querySelector('.ny-h'),K=S.querySelector('.ny-kick'),CD=S.querySelector('.ny-cd'),FB=document.getElementById('nyFire'),T0=Date.UTC(NY,0,1)-5*3600e3;

/* ---- countdown, and fireworks when it reaches zero ---- */
function fireworks(sec){if(window.KQFX){KQFX.unlock();KQFX.show(sec||12)}var r=S.getBoundingClientRect();for(var i=0;i<5;i++)X.spark(r.left+r.width*(.15+Math.random()*.7),r.top+r.height*(.2+Math.random()*.5),22)}
function happy(y){H.textContent=H.dataset.happy.replace('{y}',y);K.hidden=true;CD.hidden=true;FB.hidden=false}
function tick(){var left=T0-Date.now();if(M!==12||left<=0)return false;
 H.textContent=H.dataset.until.replace('{y}',NY);var s=Math.floor(left/1000),v=[Math.floor(s/86400),Math.floor(s%86400/3600),Math.floor(s%3600/60),s%60];
 CD.querySelectorAll('b').forEach(function(b,i){var x=(i&&v[i]<10?'0':'')+v[i];if(b.textContent!==x){b.textContent=x;if(i<3&&b.dataset.on){b.classList.remove('ny-flip');void b.offsetWidth;b.classList.add('ny-flip')}b.dataset.on=1}});return true}
if(tick()){var iv=setInterval(function(){if(!tick()){clearInterval(iv);happy(NY);if(!X.rm)fireworks(25)}},1000)}
else{happy(M===12?NY:Y);if(M===1&&D===1&&!X.rm&&!ss('kq-ny-fw')){ss('kq-ny-fw','1');setTimeout(function(){fireworks(10)},700)}}
FB.addEventListener('click',function(){fireworks(9)});
S.hidden=false;

/* ---- snow switch (the engine is on every page) + snow settling on the cards ---- */
var SB=document.getElementById('nySnow'),MB=document.getElementById('nyMusic'),NB=document.getElementById('nyNext'),NOW=document.getElementById('nyNow');
X.ledges('.ny-box,.hbd-box');
X.onChange(function(v){SB.setAttribute('aria-pressed',v?'true':'false')});
var sv=ls('kq-ny-snow');SB.setAttribute('aria-pressed',(sv?sv==='1':!X.rm)?'true':'false');
SB.addEventListener('click',function(){X.set(!X.enabled(),true)});

/* ---- music made by the browser (Web Audio): three public-domain melodies ---- */
var SONGS=C.songs,si=Math.min(SONGS.length-1,Math.max(0,+(ls('kq-ny-song')||0)||0)),AC=null,OUT=null,playing=false,loopT=0,nextAt=0,NZ=null;
var SEMI={C:0,D:2,E:4,F:5,G:7,A:9,B:11};
function fq(n,up){var m=/^([A-G])(#?)(\d)$/.exec(n);return 440*Math.pow(2,((+m[3]+1+(up||0))*12+SEMI[m[1]]+(m[2]?1:0)-69)/12)}
function bell(f,t,d,g){var o=AC.createOscillator(),o2=AC.createOscillator(),a=AC.createGain(),a2=AC.createGain();o.type='triangle';o.frequency.value=f;o2.type='sine';o2.frequency.value=f*3.01;
 a.gain.setValueAtTime(0,t);a.gain.linearRampToValueAtTime(g,t+.012);a.gain.exponentialRampToValueAtTime(.0008,t+Math.max(.5,d+.45));
 a2.gain.setValueAtTime(0,t);a2.gain.linearRampToValueAtTime(g*.22,t+.008);a2.gain.exponentialRampToValueAtTime(.0005,t+.3);
 o.connect(a);o2.connect(a2);a.connect(OUT);a2.connect(OUT);o.start(t);o2.start(t);o.stop(t+Math.max(.5,d+.45)+.05);o2.stop(t+.4)}
function jingle(t,g){if(!NZ){NZ=AC.createBuffer(1,AC.sampleRate*.08,AC.sampleRate);var c=NZ.getChannelData(0);for(var i=0;i<c.length;i++)c[i]=(Math.random()*2-1)*Math.pow(1-i/c.length,2)}
 var s=AC.createBufferSource(),fi=AC.createBiquadFilter(),a=AC.createGain();s.buffer=NZ;fi.type='highpass';fi.frequency.value=6500;a.gain.value=g;s.connect(fi);fi.connect(a);a.connect(OUT);s.start(t)}
function schedule(t0){var G=SONGS[si],B=G.b,t=t0,i,mel=G.m.split(' '),ch=G.c.split(' ');
 for(i=0;i<mel.length;i++){var p=mel[i].split('/'),d=parseFloat(p[1])*B;if(p[0]!=='R')bell(fq(p[0],G.up),t,d,.2);t+=d}
 for(i=0;i<ch.length;i++){var b=t0+(G.pick+i*G.bpb)*B,c=ch[i],min=c.length>1,root=fq(c[0]+('GAB'.indexOf(c[0])>=0?'2':'3')),third=root*2*(min?1.1892:1.2599),fifth=root*1.4983;
  if(G.bpb===4){bell(root,b,2*B,.16);bell(fifth,b+2*B,2*B,.11);bell(third,b+B,B,.05);bell(third,b+3*B,B,.05)}
  else{bell(root,b,3*B,.17);bell(third,b+B,B,.05);bell(fifth*2,b+B,B,.04);bell(third,b+2*B,B,.05);bell(fifth*2,b+2*B,B,.04)}
  for(var k=0;k<G.bpb*2;k++)jingle(b+k*B/2,k%2?.03:(k===0?.085:.06))}
 return t0+(G.pick+ch.length*G.bpb)*B}
function label(){NOW.textContent=playing?'♪ '+SONGS[si].n:''}
function pump(){if(!playing)return;if(nextAt&&AC.currentTime>nextAt-.25){si=(si+1)%SONGS.length;ls('kq-ny-song',si);nextAt=0;label()}   /* the next song follows by itself */
 if(!nextAt)nextAt=schedule(AC.currentTime+.12)+SONGS[si].b*3;loopT=setTimeout(pump,200)}
function quiet(){clearTimeout(loopT);if(OUT){try{OUT.gain.setTargetAtTime(0,AC.currentTime,.04)}catch(e){}var o=OUT;OUT=null;setTimeout(function(){try{o.disconnect()}catch(e){}},350)}}
function begin(){OUT=AC.createGain();OUT.gain.value=.5;OUT.connect(AC.destination);nextAt=0;pump()}
function setMusic(v,keep){if(keep)ls('kq-ny-music',v?'1':'0');
 if(v){var A=window.AudioContext||window.webkitAudioContext;if(!A)return;if(!AC)AC=new A();if(AC.state==='suspended')AC.resume();quiet();playing=true;begin()}
 else{playing=false;quiet()}
 MB.setAttribute('aria-pressed',playing?'true':'false');NB.hidden=!playing;S.classList.toggle('ny-on',playing);label()}
function chime(){if(!playing||!AC||!OUT)return;var t=AC.currentTime+.02;[1568,2093,2637,3136].forEach(function(f,i){bell(f,t+i*.07,.25,.09)})}
MB.addEventListener('click',function(){setMusic(!playing,true)});
NB.addEventListener('click',function(){if(!playing)return;si=(si+1)%SONGS.length;ls('kq-ny-song',si);quiet();begin();label()});
if(ls('kq-ny-music')==='1'){var first=function(e){removeEventListener('pointerdown',first,true);removeEventListener('keydown',first,true);if(e.target&&e.target.closest&&e.target.closest('#nyMusic'))return;if(!playing)setMusic(true)};
 addEventListener('pointerdown',first,true);addEventListener('keydown',first,true)}
document.addEventListener('visibilitychange',function(){if(AC&&playing){if(document.hidden){quiet();AC.suspend()}else{AC.resume();begin()}}});

/* ---- tap a star: sparkles ---- */
S.addEventListener('click',function(e){var s=e.target.closest&&e.target.closest('[data-star]');if(!s)return;var r=s.getBoundingClientRect();X.spark(r.left+r.width/2,r.top+r.height/2,34,null,1.3);chime()});

/* ---- wish tree ---- */
var WB=document.getElementById('nyWishB'),WP=document.getElementById('nyWt'),TR=WP.querySelector('.ny-wt-tree'),BUB=WP.querySelector('.ny-wt-bub'),LIST=WP.querySelector('.ny-wt-list'),ALL=WP.querySelector('.ny-wt-all'),
 EM=WP.querySelector('.ny-wt-empty'),F=WP.querySelector('form'),NM=F.querySelector('input'),TA=F.querySelector('textarea'),BT=F.querySelector('button'),MS=WP.querySelector('.ny-wt-m');
var COL=['#ff5d5d','#ffd34d','#63b8ff','#ff8ad1','#b388ff','#5fe08a','#ffa64d'],wishes=[],AK='sb-giktgjvhfsijthmogjna-auth-token',adm=null,tok=ls('kq-wish-token');
if(!tok){tok='';for(var q=0;q<32;q++)tok+='abcdefghijklmnopqrstuvwxyz0123456789'[Math.random()*36|0];ls('kq-wish-token',tok)}
function rpc(f,b,bearer){return fetch(C.sb+'/rest/v1/rpc/'+f,{method:'POST',headers:{apikey:C.k,Authorization:'Bearer '+(bearer||C.k),'Content-Type':'application/json'},body:JSON.stringify(b||{})})
 .then(function(r){return r.text().then(function(t){var j=null;try{j=JSON.parse(t)}catch(e){}if(!r.ok)throw new Error((j&&j.message)||'');return j})})}
function bearer(){try{var s=JSON.parse(localStorage.getItem(AK)||'null');return s&&s.access_token}catch(e){return null}}
function isAdm(){if(adm)return adm;var b=bearer();adm=b?rpc('ny_wish_can_hide',{},b).then(function(v){return v===true}).catch(function(){return false}):Promise.resolve(false);return adm}
function show(w,btn){TR.querySelectorAll('.ny-sel').forEach(function(o){o.classList.remove('ny-sel')});if(btn)btn.classList.add('ny-sel');
 BUB.textContent='';BUB.appendChild(el('p',null,w.body));BUB.appendChild(el('b',null,'— '+w.name));BUB.hidden=false;
 isAdm().then(function(a){if(!a||BUB.querySelector('.ny-wt-x'))return;var x=el('button','ny-wt-x','✕');x.type='button';x.title=TX.del;x.setAttribute('aria-label',TX.del);
  x.onclick=function(){rpc('ny_wish_hide',{p_id:w.id},bearer()).then(function(){wishes=wishes.filter(function(z){return z.id!==w.id});BUB.hidden=true;draw()})};BUB.appendChild(x)})}
function draw(fresh){TR.querySelectorAll('.ny-o').forEach(function(o){o.remove()});LIST.textContent='';
 var top=wishes.slice(0,C.slots.length);top.forEach(function(w,i){var s=C.slots[(top.length-1-i)%C.slots.length],o=el('button','ny-o'+(fresh&&w.id===fresh?' ny-new':''));o.type='button';
  o.style.left=s[0]+'%';o.style.top=s[1]+'%';o.style.setProperty('--c',COL[w.id%COL.length]);o.setAttribute('aria-label',w.name+': '+w.body);o.onclick=function(){show(w,o)};TR.appendChild(o);
  if(fresh&&w.id===fresh)setTimeout(function(){var r=o.getBoundingClientRect();X.spark(r.left+r.width/2,r.top+r.height/2,30,null,1.1)},650)});
 wishes.forEach(function(w){var li=el('li');li.appendChild(el('b',null,w.name));li.appendChild(document.createTextNode(w.body));li.onclick=function(){show(w,null)};LIST.appendChild(li)});
 EM.hidden=wishes.length>0;ALL.hidden=wishes.length===0;ALL.querySelector('summary').textContent=TX.w_all+' ('+wishes.length+')';WB.querySelector('span').textContent=wishes.length?' · '+wishes.length:''}
rpc('ny_wishes_list',{}).then(function(a){wishes=a||[];WB.hidden=false;draw()}).catch(function(){});   /* no database part: no wish button */
WB.addEventListener('click',function(){var o=WP.hidden;WP.hidden=!o;WB.setAttribute('aria-expanded',o?'true':'false');if(o)WP.scrollIntoView({block:'nearest',behavior:X.rm?'auto':'smooth'})});
NM.value=ls('kq-wish-name')||'';
F.addEventListener('submit',function(e){e.preventDefault();var n=NM.value.trim(),b=TA.value.trim();if(n.length<2||b.length<2){MS.textContent=TX.short;return}
 BT.disabled=true;MS.textContent='…';rpc('ny_wish_add',{p_name:n,p_body:b,p_token:tok}).then(function(a){var w=a&&a[0];if(w){wishes.unshift(w);draw(w.id);show(w,TR.querySelector('.ny-new'));chime()}
  TA.value='';ls('kq-wish-name',n);MS.textContent=TX.w_ok}).catch(function(er){var m=er.message||'';
  MS.textContent=/polite/.test(m)?TX.polite:/phone|links/.test(m)?TX.phone:/too many/.test(m)?TX.many:/closed/.test(m)?TX.w_closed:/name|text/.test(m)?TX.short:TX.err}).then(function(){BT.disabled=false})});

window.KQNY={state:function(){var s=X.state();s.music=playing;s.ctx=AC?AC.state:null;s.song=SONGS[si].n;s.wishes=wishes.length;return s},fireworks:fireworks};
})();</script>"""


def band(lang, i):
    bulbs = "<i></i>" * 22
    unit = lambda k: f'<span><b>0</b><small>{T[k][i]}</small></span>'
    tx = {k: BD.WT[k][i] for k in ("short", "polite", "phone", "many", "err", "del")}
    tx.update({k: T[k][i] for k in ("w_ok", "w_all", "w_closed")})
    cfg = {"t": tx, "songs": SONGS, "slots": SLOTS, "sb": BD.SB[0], "k": BD.SB[1]}
    js = JS.replace("__CFG__", json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/"))
    wt = (f'<div class="ny-wt" id="nyWt" hidden><div class="ny-wt-tree">{BIGTREE}</div>'
          f'<div><h3>🎄 {T["tree"][i]}</h3><p class="ny-wt-p">{T["tree_p"][i]}</p>'
          f'<div class="ny-wt-bub" hidden aria-live="polite"></div>'
          f'<form novalidate><input maxlength="40" autocomplete="name" placeholder="{T["w_name"][i]}" aria-label="{T["w_name"][i]}">'
          f'<textarea maxlength="140" rows="2" placeholder="{T["w_body"][i]}" aria-label="{T["w_body"][i]}"></textarea>'
          f'<button type="submit" class="ny-wt-send">✨ {T["w_send"][i]}</button><p class="ny-wt-m" role="status"></p></form>'
          f'<p class="ny-wt-p ny-wt-empty">{T["w_empty"][i]}</p>'
          f'<details class="ny-wt-all" hidden><summary>{T["w_all"][i]}</summary><ul class="ny-wt-list"></ul></details></div></div>')
    return (f'{CSS}<section class="ny" id="ny" hidden aria-labelledby="nyH"><div class="wrap"><div class="ny-box">'
            f'<span class="ny-aur" aria-hidden="true"><i></i><i></i></span>'
            f'<span class="ny-stars" aria-hidden="true"></span><span class="ny-gar" aria-hidden="true">{bulbs}</span>'
            f'<div class="ny-in">{BELLS}<div class="ny-mid"><p class="ny-kick">{T["kick"][i]}</p>'
            f'<h2 class="ny-h" id="nyH" data-until="{T["until"][i]}" data-happy="{T["happy"][i]}">{T["happy"][i].replace(" {y}", "")}</h2>'
            f'<div class="ny-cd" role="timer">{unit("d")}{unit("h")}{unit("m")}{unit("s")}</div>'
            f'<p class="ny-wish">{T["wish"][i]}</p>'
            f'<div class="ny-btns"><button type="button" class="ny-b" id="nyMusic" aria-pressed="false">🎵 {T["music"][i]}</button>'
            f'<button type="button" class="ny-b" id="nyNext" hidden aria-label="{T["next"][i]}" title="{T["next"][i]}">⏭</button>'
            f'<button type="button" class="ny-b" id="nySnow" aria-pressed="true">❄️ {T["snow"][i]}</button>'
            f'<button type="button" class="ny-b" id="nyFire" hidden>🎆 {T["fire"][i]}</button>'
            f'<button type="button" class="ny-b" id="nyWishB" hidden aria-expanded="false" aria-controls="nyWt">🎄 {T["tree"][i]}<span></span></button></div>'
            f'<p class="ny-now" id="nyNow" aria-live="polite"></p></div>{TREE}</div>{wt}'
            f'<svg class="ny-drift" viewBox="0 0 1200 26" preserveAspectRatio="none" aria-hidden="true"><path d="M0 26V14c80-12 160-12 240-2s160 10 240-2 160-12 240-1 160 11 240 1 160-12 240-4v20z" fill="#fff" fill-opacity=".92"/></svg>'
            f'</div></div></section>{BD.FX}{js}')
