# Shared 60-second multiple-choice quiz engine for the games (words, flags & capitals, periodic table).
# Uses the Maths sprint styles (.ms*) plus .qz* for the answer buttons. Leaderboards: portal/sql/11-game-scores.sql.
import json as _j

L = lambda a, b, c, d: (a, b, c, d)

T = {
 "name": L("Atıń", "Your name", "Isming", "Твоё имя"),
 "name_ph": L("Mısalı: Aziz K.", "e.g. Aziz K.", "Masalan: Aziz K.", "Например: Азиз К."),
 "cls": L("Klasıń", "Your class", "Sinfing", "Твой класс"),
 "guest": L("Mehman / ata-ana / muǵallim", "Guest / parent / teacher", "Mehmon / ota-ona / o‘qituvchi", "Гость / родитель / учитель"),
 "guest_s": L("mehman", "guest", "mehmon", "гость"),
 "mode": L("Rejim", "Mode", "Rejim", "Режим"),
 "go": L("Basla!", "Start!", "Boshla!", "Старт!"),
 "as": L("Oynaytuǵın:", "Playing as:", "O‘ynovchi:", "Играет:"),
 "need": L("Atıńdı jaz", "Enter your name", "Ismingni yoz", "Введи имя"),
 "pickcls": L("Klasıńdı tańla (yamasa «Mehman»)", "Choose your class (or “Guest”)", "Sinfingni tanla (yoki «Mehmon»)", "Выбери класс (или «Гость»)"),
 "best": L("Seniń rekordıń", "Your best", "Sening rekording", "Твой рекорд"),
 "games": L("Oynalǵan oyınlar", "Games played", "O‘ynalgan o‘yinlar", "Сыграно игр"),
 "sound": L("Dawıs", "Sound", "Ovoz", "Звук"),
 "stop": L("Toqtatıw", "Stop", "To‘xtatish", "Стоп"),
 "score": L("Ball", "Score", "Ball", "Очки"),
 "streak": L("Qatar", "Streak", "Ketma-ket", "Серия"),
 "keys": L("Klaviatura: 1–4", "Keyboard: 1–4", "Klaviatura: 1–4", "Клавиши: 1–4"),
 "end": L("Waqıt tamam!", "Time’s up!", "Vaqt tugadi!", "Время вышло!"),
 "solved": L("durıs jawap", "correct answers", "to‘g‘ri javob", "верных ответов"),
 "newbest": L("Jańa rekord!", "New personal best!", "Yangi rekord!", "Новый рекорд!"),
 "acc": L("Dállik", "Accuracy", "Aniqlik", "Точность"),
 "avg": L("1 sorawǵa", "Per question", "1 savolga", "На вопрос"),
 "bstreak": L("Eń uzın qatar", "Best streak", "Eng uzun ketma-ket", "Лучшая серия"),
 "review": L("Qátelerdi tallaw", "Review your mistakes", "Xatolarni tahlil qilish", "Разбор ошибок"),
 "perfect": L("Bir de qáte joq — ájayıp!", "No mistakes — excellent!", "Birorta ham xato yo‘q — ajoyib!", "Ни одной ошибки — отлично!"),
 "yours": L("seniń jawabıń", "your answer", "sening javobing", "твой ответ"),
 "place": L("Usı hápte {n}-orın", "#{n} this week", "Shu hafta {n}-o‘rin", "{n}-е место на этой неделе"),
 "saving": L("Reytingke jazılıp atır…", "Saving to the leaderboard…", "Reytingga yozilmoqda…", "Сохраняем в рейтинг…"),
 "nosave": L("Reytingke jazılmadı — ball tek usı qurılmada saqlandı.", "Couldn’t save to the leaderboard — the score is kept on this device only.",
             "Reytingga yozilmadi — ball faqat shu qurilmada saqlandi.", "Не удалось сохранить в рейтинг — результат сохранён только на этом устройстве."),
 "again": L("Jáne oynaw", "Play again", "Yana o‘ynash", "Играть ещё"),
 "share": L("Dosıńa jiber", "Challenge a friend", "Do‘stingga yubor", "Бросить вызов другу"),
 "early": L("Oyın toqtatıldı — nátiyje saqlanbadı.", "Game stopped — the score wasn’t saved.", "O‘yin to‘xtatildi — natija saqlanmadi.", "Игра остановлена — результат не сохранён."),
 "board": L("Reyting", "Leaderboard", "Reyting", "Рейтинг"),
 "day": L("Búgin", "Today", "Bugun", "Сегодня"),
 "week": L("Usı hápte", "This week", "Shu hafta", "Эта неделя"),
 "all": L("Barlıq waqıt", "All time", "Barcha vaqt", "За всё время"),
 "empty": L("Ele heshkim joq — birinshi bol!", "Nobody yet — be the first!", "Hali hech kim yo‘q — birinchi bo‘l!", "Пока никого — будь первым!"),
 "off": L("Reyting tez arada isley baslaydı. Oyın házir de isleydi — rekordıń usı qurılmada saqlanadı.",
          "The leaderboard is coming soon. The game already works — your best score is kept on this device.",
          "Reyting tez orada ishga tushadi. O‘yin hozir ham ishlaydi — rekording shu qurilmada saqlanadi.",
          "Рейтинг скоро заработает. Игра уже работает — рекорд сохраняется на этом устройстве."),
 "sec": L("s", "s", "s", "с"),
 "back": L("Barlıq oyınlar", "All games", "Barcha o‘yinlar", "Все игры"),
}


def tr(i):
    return {k: v[i] for k, v in T.items()}


_JS = r"""<script>(function(){
var T=__T__,G=__G__,LG=__LG__,U=__U__+'/rest/v1/rpc/',KEY=__K__,DATA=__D__;
var H={'Content-Type':'application/json',apikey:KEY,Authorization:'Bearer '+KEY};
function rpc(f,a){return fetch(U+f,{method:'POST',headers:H,body:JSON.stringify(a)}).then(function(r){if(!r.ok)throw r;return r.json()})}
function $(x){return document.getElementById(x)}
function E(x){return String(x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function R(a,b){return a+Math.floor(Math.random()*(b-a+1))}function P(a){return a[Math.floor(Math.random()*a.length)]}
function shuf(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=a[i];a[i]=a[j];a[j]=t}return a}
/* pick n distinct items from list, including item 'x' */
function opts(list,x,n,key){var k=key||function(v){return v},seen={},out=[x];seen[k(x)]=1;var s=shuf(list);for(var i=0;i<s.length&&out.length<n;i++){var kk=k(s[i]);if(!seen[kk]){seen[kk]=1;out.push(s[i])}}return shuf(out)}
function ls(k,v){try{if(v===undefined)return JSON.parse(localStorage.getItem(k)||'null');localStorage.setItem(k,JSON.stringify(v))}catch(e){return null}}
__GEN__
var snd=!!ls('gm:snd'),AC=null;
function beep(f,d){if(!snd)return;try{AC=AC||new(window.AudioContext||window.webkitAudioContext)();var o=AC.createOscillator(),g=AC.createGain();o.frequency.value=f;g.gain.setValueAtTime(.12,AC.currentTime);g.gain.exponentialRampToValueAtTime(.001,AC.currentTime+d);o.connect(g);g.connect(AC.destination);o.start();o.stop(AC.currentTime+d)}catch(e){}}
function sndBtn(){$('msSnd').textContent=(snd?'🔊 ':'🔇 ')+T.sound;$('msSnd').setAttribute('aria-pressed',snd)}
$('msSnd').onclick=function(){snd=!snd;ls('gm:snd',snd);sndBtn();beep(880,.08)};sndBtn();
var me=ls('ms:me')||{},best=ls('gm:best:'+G.id)||{},stats=ls('gm:stats:'+G.id)||{g:0},mode=ls('gm:mode:'+G.id)||G.modes[0].id,run=null,tok=null,score=0,streak=0,bstreak=0,q=0,cur=null,end=0,timer=null,miss=[],tries=0,used={};
if(!G.modes.some(function(m){return m.id==mode}))mode=G.modes[0].id;
var nm=$('msName'),cl=$('msCls');if(me.n)nm.value=me.n;if(me.c)cl.value=me.c;
function mname(id){for(var i=0;i<G.modes.length;i++)if(G.modes[i].id==id)return G.modes[i].s;return id}
function who(){var c=cl.value;return (c?(c=='guest'?T.guest_s:c):'—')+' · '+mname(mode)}
function setMode(id){mode=id;var r=document.querySelector('input[name=qm][value="'+id+'"]');if(r)r.checked=true;var b=best[id];$('msBest').hidden=!b;if(b)$('msBest').textContent='🏆 '+T.best+': '+b;$('msWho').textContent=who()}
setMode(mode);if(stats.g){$('msGames').hidden=false;$('msGames').textContent='🎮 '+T.games+': '+stats.g}
cl.onchange=function(){$('msWho').textContent=who();$('msMsg').textContent=''};
document.querySelectorAll('input[name=qm]').forEach(function(r){r.onchange=function(){setMode(r.value);ls('gm:mode:'+G.id,r.value)}});
function view(id){['msSetup','msPlay','msRes'].forEach(function(x){$(x).hidden=x!=id})}
function setStreak(){$('msStreak').textContent=streak;$('msStk').classList.toggle('fire',streak>=5)}
function next(){q++;var t=0;do{cur=gen(mode,q);t++}while(used[cur.k]&&t<25);used[cur.k]=1;
 $('msQ').innerHTML=cur.p;var o=$('qzOpts');o.innerHTML=cur.html||cur.o.map(function(x,k){return '<button type="button" class="qzo" data-i="'+k+'"><kbd>'+(k+1)+'</kbd><span>'+x+'</span></button>'}).join('');o.className='qzopts'+(cur.cls?' '+cur.cls:'')}
/* answers are found by data-i, so a question may draw its own answers (e.g. parts of a diagram, cur.html) */
function ob(i){return document.querySelector('#qzOpts .qzo[data-i="'+i+'"]')}
function pick(k){if(run!==1||!cur)return;var b=ob(k);if(!b)return;run='w';tries++;
 if(k==cur.a){score++;streak++;if(streak>bstreak)bstreak=streak;$('msScore').textContent=score;setStreak();b.classList.add('ok');beep(streak>=5?1046:784,.09);
  var g=$('msGame');g.classList.remove('bump');void g.offsetWidth;g.classList.add('bump');setTimeout(function(){if(run=='w'){run=1;next()}},260)}
 else{streak=0;setStreak();b.classList.add('bad');ob(cur.a).classList.add('ok');if(cur.reveal){var rv=document.createElement('div');rv.className='qzrev';rv.innerHTML=cur.reveal;$('msQ').appendChild(rv)}miss.push([cur.rq||cur.p,cur.o[cur.a],cur.o[k]]);beep(196,.15);try{navigator.vibrate&&navigator.vibrate(60)}catch(e){}
  setTimeout(function(){if(run=='w'){run=1;next()}},cur.wait||900)}}
$('qzOpts').addEventListener('click',function(e){var b=e.target.closest('.qzo');if(b)pick(+b.dataset.i)});
document.addEventListener('keydown',function(e){if(run!==1)return;if(/^[1-4]$/.test(e.key)&&!(cur&&cur.nokeys)){pick(+e.key-1);e.preventDefault()}else if(e.key=='Escape')stop()});
function tick(){var left=Math.max(0,end-performance.now()),s=Math.ceil(left/1000);$('msTime').textContent=s;$('msArc').style.strokeDashoffset=119.4*(1-left/60000);$('msPlay').classList.toggle('hurry',s<=10);if(left<=0&&run!=='w')finish();else if(left<=0)setTimeout(finish,300)}
$('msGo').onclick=function(){var n=nm.value.trim().replace(/\s+/g,' ');
 if(n.length<2){$('msMsg').textContent=T.need;nm.focus();return}
 if(!cl.value){$('msMsg').textContent=T.pickcls;cl.focus();return}
 $('msMsg').textContent='';me={n:n,c:cl.value,l:me.l};ls('ms:me',me);
 tok=null;rpc('start_game',{p_game:mode}).then(function(x){tok=x}).catch(function(){});
 score=0;streak=0;bstreak=0;q=0;miss=[];tries=0;used={};$('msScore').textContent=0;setStreak();view('msPlay');$('msPlayer').textContent=me.n+' · '+who();
 $('qzOpts').innerHTML='';$('msTime').textContent=60;$('msArc').style.strokeDashoffset=0;$('msPlay').classList.remove('hurry');
 $('msGame').scrollIntoView({behavior:'smooth',block:'start'});
 var c=3;$('msQ').innerHTML='<span class="mscd">3</span>';beep(523,.1);run='cd';
 var iv=setInterval(function(){c--;if(run!=='cd'){clearInterval(iv);return}if(c>0){$('msQ').innerHTML='<span class="mscd">'+c+'</span>';beep(523,.1)}else{clearInterval(iv);beep(1046,.15);run=1;end=performance.now()+60000;next();timer=setInterval(tick,100)}},700)};
function stop(){var was=run;clearInterval(timer);run=null;if(!was)return;view('msSetup');setMode(mode);$('msMsg').textContent=was==='cd'?'':T.early}
$('msStop').onclick=stop;
function finish(){if(run===null)return;clearInterval(timer);run=null;view('msRes');stats.g=(stats.g||0)+1;ls('gm:stats:'+G.id,stats);
 $('msFinal').textContent=score;$('msResWho').textContent=me.n+' · '+who();
 var nb=score>(best[mode]||0);$('msNew').hidden=!nb||!score;if(nb){best[mode]=score;ls('gm:best:'+G.id,best)}
 $('msAcc').textContent=tries?Math.round(100*score/tries)+'%':'—';$('msAvg').textContent=tries?(60/tries).toFixed(1)+' '+T.sec:'—';$('msBs').textContent=bstreak;
 var rv=$('msRev');if(!miss.length){rv.innerHTML=score?'<p class="msok">✅ '+T.perfect+'</p>':''}
 else rv.innerHTML='<h3>'+T.review+'</h3><ul>'+miss.slice(0,10).map(function(m){return '<li><span>'+m[0]+'</span><b>'+m[1]+'</b><small>'+T.yours+': '+m[2]+'</small></li>'}).join('')+'</ul>';
 var pl=$('msPlace');if(!tok||!score){pl.textContent=score?T.nosave:'';return}pl.textContent=T.saving;var tk=tok;
 /* on a slow connection the server's 60 seconds begin later than ours ("bad_time"): try once more, as in the Maths sprint.
    The values are kept here, because a new game may begin while we wait. */
 var sc=score,md=mode,who0={n:me.n,c:me.c};
 function save(again){rpc('add_game_score',{p_token:tk,p_name:who0.n,p_cls:who0.c,p_score:sc,p_lang:LG}).then(function(r){pl.textContent='📊 '+T.place.replace('{n}',r);bm=md;tabs();board()}).catch(function(){if(again)setTimeout(function(){save(false)},6000);else pl.textContent=T.nosave})}
 setTimeout(function(){save(true)},1500)}
$('msAgain').onclick=function(){view('msSetup');setMode(mode);$('msMsg').textContent='';if(stats.g){$('msGames').hidden=false;$('msGames').textContent='🎮 '+T.games+': '+stats.g}};
$('msShare').onclick=function(){var tx=G.share.replace('{n}',score).replace('{m}',mname(mode)),u=location.href.split('#')[0];if(navigator.share){navigator.share({text:tx,url:u}).catch(function(){})}else{open('https://t.me/share/url?url='+encodeURIComponent(u)+'&text='+encodeURIComponent(tx),'_blank')}};
var bm=mode,bp='week';
function tabs(){document.querySelectorAll('#msLv button').forEach(function(x){x.classList.toggle('on',x.dataset.l==bm)})}
function seg(id,attr,cb){var w=$(id);w.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;w.querySelectorAll('button').forEach(function(x){x.classList.toggle('on',x==b)});cb(b.dataset[attr])})}
tabs();seg('msLv','l',function(v){bm=v;board()});seg('msPer','p',function(v){bp=v;board()});
function board(){var Lst=$('msList');rpc('game_top',{p_game:bm,p_period:bp}).then(function(a){if(!a.length){Lst.innerHTML='<li class="msempty">'+T.empty+'</li>';return}
 Lst.innerHTML=a.map(function(r,k){var mine=me.n&&r.name.toLowerCase()==me.n.toLowerCase()&&r.cls==me.c;return '<li class="'+(k<3?'m'+(k+1):'')+(mine?' me':'')+'"><span class="msn">'+(k<3?['🥇','🥈','🥉'][k]:k+1)+'</span><b>'+E(r.name)+'</b><small>'+(r.cls=='guest'?'':E(r.cls))+'</small><em>'+r.score+'</em></li>'}).join('')})
 .catch(function(){var b=best[bm];Lst.innerHTML='<li class="msempty">'+T.off+(b?'<br><b>🏆 '+T.best+': '+b+'</b>':'')+'</li>'})}
board();setInterval(function(){if(!run&&!document.hidden)board()},60000);
})();</script>"""


def body(i, G, classes, sb, gen_js, data, hero, how, back_href):
    """G = dict(id, modes=[(id, label, short, desc)], share=(4 langs))."""
    t = tr(i)
    lang = ("kaa", "en", "uz", "ru")[i]
    opts = f'<option value="">— {t["cls"]} —</option>' + "".join(f'<option value="{c}">{c}</option>' for c in classes) + f'<option value="guest">{t["guest"]}</option>'
    modes = [dict(id=m[0], s=m[2][i]) for m in G["modes"]]
    mv = "".join(f'<label class="mslv"><input type="radio" name="qm" value="{m[0]}"{" checked" if k == 0 else ""}><span><b>{m[1][i]}</b><small>{m[3][i]}</small></span></label>' for k, m in enumerate(G["modes"]))
    setup = (f'<div class="mss" id="msSetup"><div class="msrow"><label><span>{t["name"]}</span><input id="msName" maxlength="40" autocomplete="nickname" placeholder="{t["name_ph"]}"></label>'
             f'<label><span>{t["cls"]}</span><select id="msCls">{opts}</select></label></div>'
             f'<fieldset class="mslvs"><legend>{t["mode"]}</legend>{mv}</fieldset>'
             f'<div class="msgo"><button type="button" class="btn p" id="msGo">⚡ {t["go"]}</button><div class="msgoi"><span class="mswho">{t["as"]} <b id="msWho">—</b></span>'
             f'<span class="msbest" id="msBest" hidden></span><span class="msgames" id="msGames" hidden></span></div></div>'
             f'<p class="msmsg" id="msMsg" role="status"></p><button type="button" class="mssnd" id="msSnd" aria-pressed="false"></button></div>')
    play = (f'<div class="msp" id="msPlay" hidden><div class="msptop"><span id="msPlayer"></span><button type="button" class="msstop" id="msStop">✕ {t["stop"]}</button></div>'
            f'<div class="mshud"><div class="msring"><svg viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="19"/><circle id="msArc" cx="22" cy="22" r="19"/></svg><b id="msTime">60</b></div>'
            f'<div class="msst"><span>{t["score"]}</span><b id="msScore">0</b></div><div class="msst" id="msStk"><span>{t["streak"]}</span><b><i>🔥</i><span id="msStreak">0</span></b></div></div>'
            f'<div class="qzq" aria-live="polite" id="msQ">…</div><div class="qzopts" id="qzOpts"></div><p class="qzkeys">{t["keys"]}</p></div>')
    res = (f'<div class="msr" id="msRes" hidden><p class="msend">{t["end"]}</p><p class="mswho2" id="msResWho"></p><div class="msbig"><b id="msFinal">0</b><span>{t["solved"]}</span></div>'
           f'<p class="msnb" id="msNew" hidden>🏆 {t["newbest"]}</p>'
           f'<div class="msstats"><div><span>{t["acc"]}</span><b id="msAcc">—</b></div><div><span>{t["avg"]}</span><b id="msAvg">—</b></div><div><span>{t["bstreak"]}</span><b id="msBs">0</b></div></div>'
           f'<p class="msplace" id="msPlace"></p>'
           f'<p class="btns"><button type="button" class="btn p" id="msAgain">↻ {t["again"]}</button><button type="button" class="btn s" id="msShare">📣 {t["share"]}</button></p>'
           f'<div class="msrev" id="msRev"></div></div>')
    game = f'<section class="msgame" id="msGame">{setup}{play}{res}</section>'
    tabs = "".join(f'<button type="button" data-l="{m[0]}">{m[2][i]}</button>' for m in G["modes"])
    per = "".join(f'<button type="button" data-p="{p}" class="{"on" if p == "week" else ""}">{t[p]}</button>' for p in ("day", "week", "all"))
    board = (f'<section class="msboard"><div class="mshead"><h2>🏅 {t["board"]}</h2><div class="mstabs" id="msLv">{tabs}</div><div class="mstabs sm" id="msPer">{per}</div></div>'
             f'<ol class="mslist" id="msList"><li class="msload">…</li></ol></section>')
    howh = f'<section class="mshow"><h2>{how[0]}</h2><ol>' + "".join(f"<li>{x}</li>" for x in how[1]) + f'</ol><p class="gmback"><a href="{back_href}">← {t["back"]}</a></p></section>'
    gj = dict(id=G["id"], modes=modes, share=G["share"][i])
    js = (_JS.replace("__T__", _j.dumps(t, ensure_ascii=False)).replace("__G__", _j.dumps(gj, ensure_ascii=False))
          .replace("__LG__", _j.dumps(lang)).replace("__U__", _j.dumps(sb[0])).replace("__K__", _j.dumps(sb[1]))
          .replace("__D__", _j.dumps(data, ensure_ascii=False, separators=(",", ":"))).replace("__GEN__", gen_js))
    return hero + f'<div class="mswrap">{game}{board}</div>' + howh + js


CSS = """
.qzq{text-align:center;margin:18px 0 14px;min-height:120px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px}
.qzq .qzw{font:800 38px/1.15 Inter Tight,Inter,sans-serif;word-break:break-word}.qzq .qzh{color:var(--soft);font-weight:600;font-size:14px}
.qzq .qzflag{width:200px;max-width:70%;aspect-ratio:3/2;object-fit:cover;border-radius:10px;box-shadow:0 6px 22px -8px rgba(0,0,0,.35);border:1px solid var(--line);background:var(--line)}
.qzq .qzel{width:120px;height:120px;border-radius:18px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;box-shadow:0 8px 24px -10px rgba(0,0,0,.4)}
.qzel small{font:700 14px/1 Inter,sans-serif;opacity:.9;align-self:flex-start;margin:-4px 0 0 12px}.qzel b{font:800 46px/1 Inter Tight,Inter,sans-serif}.qzel i{font-style:normal;font-size:12px;opacity:.9;margin-top:4px}
.qzopts{display:grid;grid-template-columns:1fr 1fr;gap:10px}.qzopts.one{grid-template-columns:1fr}
.qzo{display:flex;width:100%;align-items:center;gap:10px;text-align:left;font:600 16px/1.3 Inter,sans-serif;min-height:60px;padding:10px 14px;border:2px solid var(--line);border-radius:14px;background:var(--card);color:var(--ink);cursor:pointer;touch-action:manipulation;transition:border-color .12s,background .12s,transform .08s}
.qzo:hover{border-color:#4338ca}.qzo:active{transform:scale(.98)}.qzo kbd{flex:none;font:700 12px/1 Inter,sans-serif;width:22px;height:22px;display:grid;place-items:center;border-radius:6px;background:var(--line);color:var(--soft)}
.qzo.ok{border-color:#16a34a;background:color-mix(in srgb,#16a34a 14%,var(--card))}.qzo.bad{border-color:#dc2626;background:color-mix(in srgb,#dc2626 12%,var(--card));animation:msshake .26s}
.qzopts.big .qzo{font:800 22px/1 Inter Tight,Inter,sans-serif;justify-content:center}.qzopts.big .qzo kbd{display:none}
.qzkeys{text-align:center;color:var(--soft);font-size:12.5px;margin:10px 0 0}
.gmback{margin:14px 0 0}.gmback a{font-weight:600}
.el-nm{background:#16a34a}.el-ng{background:#7c3aed}.el-am{background:#dc2626}.el-ae{background:#ea580c}.el-tm{background:#2563eb}.el-pm{background:#0891b2}.el-ml{background:#65a30d}.el-ha{background:#db2777}.el-ac{background:#4b5563}
@media(max-width:520px){.qzopts{grid-template-columns:1fr}.qzo{min-height:54px}.qzq{min-height:100px}.qzq .qzw{font-size:30px}.qzopts.big{grid-template-columns:1fr 1fr}.qzkeys{display:none}}
"""
