# Maths sprint (sprint/): a 60-second mental maths game with leaderboards and a class battle.
# Scores are kept in Supabase (portal/sql/10-math-sprint.sql). Without the database the game still works
# and keeps the player's best score in the browser.
import json as _j

SUB = "games/sprint/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Matematika sprinti", "Maths sprint", "Matematika sprinti", "Математический спринт")
DESC = L("60 sekund — neshe mısaldı sheshe alasań? Matematikalıq oyın: reyting, klasslar jarısı hám 3 dáreje.",
         "60 seconds — how many can you solve? A mental maths game with leaderboards, a class battle and 3 levels.",
         "60 soniya — nechta misol yecha olasan? Matematik o‘yin: reyting, sinflar bellashuvi va 3 daraja.",
         "60 секунд — сколько примеров ты решишь? Математическая игра с рейтингом, битвой классов и 3 уровнями.")

T = {
 "kick": L("Oyın", "Game", "O‘yin", "Игра"),
 "h": L("60 sekund. Neshe mısal?", "60 seconds. How many can you solve?", "60 soniya. Nechta misol?", "60 секунд. Сколько решишь?"),
 "p": L("Jawaptı jaz — durıs bolsa, keyingi mısal ózi shıǵadı. Klasıń ushın ball jıyna hám reytingke kir!",
        "Type the answer — when it’s right, the next one appears by itself. Score points for your class and get on the leaderboard!",
        "Javobni yoz — to‘g‘ri bo‘lsa, keyingi misol o‘zi chiqadi. Sinfing uchun ball to‘pla va reytingga kir!",
        "Вводи ответ — если он верный, следующий пример появится сам. Набирай очки для своего класса и попади в рейтинг!"),
 "name": L("Atıń", "Your name", "Isming", "Твоё имя"),
 "name_ph": L("Mısalı: Aziz K.", "e.g. Aziz K.", "Masalan: Aziz K.", "Например: Азиз К."),
 "cls": L("Klasıń", "Your class", "Sinfing", "Твой класс"),
 "guest": L("Mehman / ata-ana / muǵallim", "Guest / parent / teacher", "Mehmon / ota-ona / o‘qituvchi", "Гость / родитель / учитель"),
 "lvl": L("Dáreje", "Level", "Daraja", "Уровень"),
 "l1": L("1 · 5–6-klass", "1 · Grades 5–6", "1 · 5–6-sinf", "1 · 5–6 класс"),
 "l2": L("2 · 7–8-klass", "2 · Grades 7–8", "2 · 7–8-sinf", "2 · 7–8 класс"),
 "l3": L("3 · 9–11-klass", "3 · Grades 9–11", "3 · 9–11-sinf", "3 · 9–11 класс"),
 "l1d": L("Qosıw, alıw, kóbeytiw kestesi, bóliw", "Adding, subtracting, times tables, division", "Qo‘shish, ayirish, karra jadvali, bo‘lish", "Сложение, вычитание, таблица умножения, деление"),
 "l2d": L("Teris sanlar, kvadratlar, procentler, teńlemeler", "Negative numbers, squares, percentages, equations", "Manfiy sonlar, kvadratlar, foizlar, tenglamalar", "Отрицательные числа, квадраты, проценты, уравнения"),
 "l3d": L("Eki xanalı kóbeytiw, túbirler, dárejeler, teńlemeler", "Two-digit multiplication, roots, powers, equations", "Ikki xonali ko‘paytirish, ildizlar, darajalar, tenglamalar", "Умножение двузначных, корни, степени, уравнения"),
 "go": L("Basla!", "Start!", "Boshla!", "Старт!"),
 "best": L("Seniń rekordıń", "Your best", "Sening rekording", "Твой рекорд"),
 "score": L("Ball", "Score", "Ball", "Очки"),
 "streak": L("Qatar", "Streak", "Ketma-ket", "Серия"),
 "skip": L("Ótkeriw (−3 s)", "Skip (−3 s)", "O‘tkazish (−3 s)", "Пропуск (−3 с)"),
 "ready": L("Tayar bol…", "Get ready…", "Tayyorlan…", "Приготовься…"),
 "end": L("Waqıt tamam!", "Time’s up!", "Vaqt tugadi!", "Время вышло!"),
 "solved": L("durıs jawap", "correct answers", "to‘g‘ri javob", "верных ответов"),
 "newbest": L("Jańa rekord!", "New personal best!", "Yangi rekord!", "Новый рекорд!"),
 "place": L("Usı hápte {l}-dárejede {n}-orın", "#{n} this week at level {l}", "Shu hafta {l}-darajada {n}-o‘rin", "{n}-е место на этой неделе (уровень {l})"),
 "saving": L("Reytingke jazılıp atır…", "Saving to the leaderboard…", "Reytingga yozilmoqda…", "Сохраняем в рейтинг…"),
 "nosave": L("Reytingke jazılmadı — ball tek usı qurılmada saqlandı.", "Couldn’t save to the leaderboard — the score is kept on this device only.",
             "Reytingga yozilmadi — ball faqat shu qurilmada saqlandi.", "Не удалось сохранить в рейтинг — результат сохранён только на этом устройстве."),
 "again": L("Jáne oynaw", "Play again", "Yana o‘ynash", "Играть ещё"),
 "share": L("Dosıńa jiber", "Challenge a friend", "Do‘stingga yubor", "Бросить вызов другу"),
 "share_t": L("Men Matematika sprintinde 60 sekundta {n} mısal sheshtim ({l}-dáreje). Sen meni ozdıra alasań ba?",
              "I solved {n} problems in 60 seconds in the Maths sprint (level {l}). Can you beat me?",
              "Men Matematika sprintida 60 soniyada {n} ta misol yechdim ({l}-daraja). Sen meni o‘zib keta olasanmi?",
              "Я решил {n} примеров за 60 секунд в Математическом спринте (уровень {l}). Сможешь обогнать?"),
 "board": L("Reyting", "Leaderboard", "Reyting", "Рейтинг"),
 "day": L("Búgin", "Today", "Bugun", "Сегодня"),
 "week": L("Usı hápte", "This week", "Shu hafta", "Эта неделя"),
 "all": L("Barlıq waqıt", "All time", "Barcha vaqt", "За всё время"),
 "empty": L("Ele heshkim joq — birinshi bol!", "Nobody yet — be the first!", "Hali hech kim yo‘q — birinchi bo‘l!", "Пока никого — будь первым!"),
 "off": L("Reyting házir júklenbedi. Oyın isleydi, keyinirek qaytıp kóriń.", "The leaderboard couldn’t load right now. The game still works — check back later.",
          "Reyting hozir yuklanmadi. O‘yin ishlaydi, keyinroq qaytib ko‘ring.", "Рейтинг сейчас не загрузился. Игра работает — загляните позже."),
 "battle": L("Klasslar jarısı", "Class battle", "Sinflar bellashuvi", "Битва классов"),
 "battle_p": L("Komanda balı = klastıń eń jaqsı 5 oyınshısınıń ortasha balı (óz dárejesinde). Kóbirek oqıwshı oynasa — klass kúshlirek!",
               "Team score = average of the class’s 5 best players (at their own level). The more classmates play, the stronger the class!",
               "Jamoa bali = sinfning eng yaxshi 5 o‘yinchisining o‘rtacha bali (o‘z darajasida). Ko‘proq o‘quvchi o‘ynasa — sinf kuchliroq!",
               "Очки команды = среднее 5 лучших игроков класса (на своём уровне). Чем больше одноклассников играет, тем сильнее класс!"),
 "players": L("oyınshı", "players", "o‘yinchi", "игроков"),
 "top": L("eń jaqsı", "best", "eng yaxshi", "лучший"),
 "how": L("Qalay oynaladı?", "How to play", "Qanday o‘ynaladi?", "Как играть"),
 "r1": L("Atıńdı hám klasıńdı tańla — dáreje ózi tańlanadı (ózgertiwge de boladı).", "Enter your name and class — the level is picked for you (you can change it).",
         "Isming va sinfingni tanla — daraja o‘zi tanlanadi (o‘zgartirsa ham bo‘ladi).", "Введи имя и класс — уровень выберется сам (его можно изменить)."),
 "r2": L("Jawaptı klaviaturada yamasa ekrandaǵı túymelerde jaz. Enter kerek emes.", "Type the answer on your keyboard or the on-screen keypad. No need to press Enter.",
         "Javobni klaviaturada yoki ekrandagi tugmalarda yoz. Enter shart emas.", "Вводи ответ с клавиатуры или на экранных кнопках. Enter не нужен."),
 "r3": L("Qıyın mısaldı ótkerip jiberiwge boladı, biraq 3 sekund ketedi.", "You can skip a hard one, but it costs 3 seconds.",
         "Qiyin misolni o‘tkazib yuborish mumkin, lekin 3 soniya ketadi.", "Сложный пример можно пропустить, но это стоит 3 секунды."),
 "r4": L("Atıńdı ádep penen jaz: jaman atlar reytingten óshiriledi.", "Use a polite name: rude names are removed from the leaderboard.",
         "Ismingni odob bilan yoz: yomon ismlar reytingdan o‘chiriladi.", "Пиши вежливое имя: грубые имена удаляются из рейтинга."),
 "need": L("Atıńdı jaz", "Enter your name", "Ismingni yoz", "Введи имя"),
 "pts": L("ball", "pts", "ball", "очк."),
}
K = {k: v for k, v in T.items()}


T.update({
 "battle_p": L("Klass balı = klastıń eń jaqsı 5 oyınshısınıń balları qosındısı (óz dárejesinde). Kóbirek oqıwshı oynasa — klass kúshlirek!",
               "Class score = the 5 best players’ scores added up (at the class’s own level). The more classmates play, the stronger the class!",
               "Sinf bali = sinfning eng yaxshi 5 o‘yinchisi ballari yig‘indisi (o‘z darajasida). Ko‘proq o‘quvchi o‘ynasa — sinf kuchliroq!",
               "Очки класса = сумма очков 5 лучших игроков (на уровне класса). Чем больше одноклассников играет, тем сильнее класс!"),
 "pickcls": L("Klasıńdı tańla (yamasa «Mehman»)", "Choose your class (or “Guest”)", "Sinfingni tanla (yoki «Mehmon»)", "Выбери класс (или «Гость»)"),
 "as": L("Oynaytuǵın:", "Playing as:", "O‘ynovchi:", "Играет:"),
 "guest_s": L("mehman", "guest", "mehmon", "гость"),
 "lv_s": L("{l}-dáreje", "level {l}", "{l}-daraja", "уровень {l}"),
 "stop": L("Toqtatıw", "Stop", "To‘xtatish", "Стоп"),
 "acc": L("Dállik", "Accuracy", "Aniqlik", "Точность"),
 "avg": L("1 mısalǵa", "Per problem", "1 misolga", "На пример"),
 "bstreak": L("Eń uzın qatar", "Best streak", "Eng uzun ketma-ket", "Лучшая серия"),
 "review": L("Qátelerdi tallaw", "Review your mistakes", "Xatolarni tahlil qilish", "Разбор ошибок"),
 "skipped": L("ótkerildi", "skipped", "o‘tkazildi", "пропущен"),
 "yours": L("seniń jawabıń", "your answer", "sening javobing", "твой ответ"),
 "perfect": L("Bir de qáte joq — ájayıp!", "No mistakes — excellent!", "Birorta ham xato yo‘q — ajoyib!", "Ни одной ошибки — отлично!"),
 "sound": L("Dawıs", "Sound", "Ovoz", "Звук"),
 "games": L("Oynalǵan oyınlar", "Games played", "O‘ynalgan o‘yinlar", "Сыграно игр"),
 "need5": L("Taǵı {n} klaslas oynasa, klass balı tolıq boladı", "{n} more classmates needed for a full class score", "Yana {n} sinfdosh o‘ynasa, sinf bali to‘liq bo‘ladi", "Ещё {n} одноклассника — и счёт класса будет полным"),
 "early": L("Oyın toqtatıldı — nátiyje saqlanbadı.", "Game stopped — the score wasn’t saved.", "O‘yin to‘xtatildi — natija saqlanmadi.", "Игра остановлена — результат не сохранён."),
 "sec": L("s", "s", "s", "с"),
})


_JS = r"""<script>(function(){
var T=__T__,LG=__LG__,U=__U__+'/rest/v1/rpc/',KEY=__K__;
var H={'Content-Type':'application/json',apikey:KEY,Authorization:'Bearer '+KEY};
function rpc(f,a){return fetch(U+f,{method:'POST',headers:H,body:JSON.stringify(a)}).then(function(r){if(!r.ok)throw r;return r.json()})}
function $(x){return document.getElementById(x)}
function E(x){return String(x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function R(a,b){return a+Math.floor(Math.random()*(b-a+1))}function P(a){return a[Math.floor(Math.random()*a.length)]}
function ls(k,v){try{if(v===undefined)return JSON.parse(localStorage.getItem(k)||'null');localStorage.setItem(k,JSON.stringify(v))}catch(e){return null}}
function neg(n){return n<0?'(−'+(-n)+')':''+n}
function show(s){return s.replace(/-(\d)/g,'−$1')}
/* problems: [text, answer]; first problems of each game are a warm-up from the level below */
function gen(l,q){
 if(l>1&&q<=4)return gen(l-1,13);
 var h=q>=12,t,a,b,c,x;
 if(l==1){t=P(h?['a','s','m','d','m2','a3']:['a','s','m','d']);
  if(t=='a'){a=R(11,89);b=R(11,99-a+10);return[a+' + '+b,a+b]}
  if(t=='s'){a=R(20,99);b=R(5,a-1);return[a+' − '+b,a-b]}
  if(t=='m'){a=R(2,10);b=R(2,10);return[a+' × '+b,a*b]}
  if(t=='d'){b=R(2,10);c=R(2,12);return[(b*c)+' ÷ '+b,c]}
  if(t=='m2'){a=R(11,15);b=R(2,9);return[a+' × '+b,a*b]}
  a=R(100,499);b=R(100,499);return[a+' + '+b,a+b]}
 if(l==2){t=P(h?['m','n','sq','pc','eq','eq2','m','n']:['m','n','sq','pc','eq']);
  if(t=='m'){a=R(12,h?49:29);b=R(3,9);return[a+' × '+b,a*b]}
  if(t=='n'){a=R(-20,20);b=R(-20,20);if(Math.random()<.5)return[neg(a)+' + '+neg(b),a+b];return[neg(a)+' − '+neg(b),a-b]}
  if(t=='sq'){a=R(11,h?20:15);return[a+'²',a*a]}
  if(t=='pc'){c=P([10,20,25,50,75]);b=c==75||c==25?4*R(2,25):c==20?5*R(2,30):c==10?10*R(2,40):2*R(5,60);return[c+'% · '+b,b*c/100]}
  if(t=='eq'){x=R(-15,25);a=R(2,30);return['x + '+a+' = '+(x+a)+',  x = ?',x]}
  a=R(2,9);x=R(-9,12);return[a+'x = '+(a*x)+',  x = ?',x]}
 t=P(h?['mm','rt','pw','eq','pc','mm','eq']:['mm','rt','pw','eq','pc']);
 if(t=='mm'){a=R(11,h?39:25);b=R(11,19);return[a+' × '+b,a*b]}
 if(t=='rt'){a=R(11,h?30:25);return['√'+(a*a),a]}
 if(t=='pw'){if(Math.random()<.6){a=R(4,12);return['2<sup>'+a+'</sup>',Math.pow(2,a)]}a=P([3,5]);b=R(2,a==3?6:4);return[a+'<sup>'+b+'</sup>',Math.pow(a,b)]}
 if(t=='pc'){c=P([15,30,40,60,120]);b=20*R(1,25);return[c+'% · '+b,b*c/100]}
 a=R(2,9);x=R(-12,15);b=R(-30,30);return[a+'x '+(b<0?'− '+(-b):'+ '+b)+' = '+(a*x+b)+',  x = ?',x]}

/* sound (off by default) */
var snd=!!ls('ms:snd'),AC=null;
function beep(f,d){if(!snd)return;try{AC=AC||new(window.AudioContext||window.webkitAudioContext)();var o=AC.createOscillator(),g=AC.createGain();o.frequency.value=f;o.type='sine';g.gain.setValueAtTime(.12,AC.currentTime);g.gain.exponentialRampToValueAtTime(.001,AC.currentTime+d);o.connect(g);g.connect(AC.destination);o.start();o.stop(AC.currentTime+d)}catch(e){}}
function sndBtn(){$('msSnd').textContent=(snd?'🔊 ':'🔇 ')+T.sound;$('msSnd').setAttribute('aria-pressed',snd)}
$('msSnd').onclick=function(){snd=!snd;ls('ms:snd',snd);sndBtn();beep(880,.08)};sndBtn();

/* state */
var me=ls('ms:me')||{},best=ls('ms:best')||{},stats=ls('ms:stats')||{g:0},lvl=1,run=null,tok=null,score=0,streak=0,bstreak=0,q=0,cur=null,typed='',wrongOnCur=false,end=0,timer=null,last=null,miss=[],tries=0,t0=0;
var nm=$('msName'),cl=$('msCls');if(me.n)nm.value=me.n;if(me.c)cl.value=me.c;
function lvFor(c){return /^(5|6)-/.test(c)?1:/^(7|8)-/.test(c)?2:/^(9|10|11)-/.test(c)?3:0}
function who(){var c=cl.value;return (c?(c=='guest'?T.guest_s:c):'—')+' · '+T.lv_s.replace('{l}',lvl)}
function setLv(n){lvl=n;document.querySelector('input[name=lv][value="'+n+'"]').checked=true;var b=best[n];$('msBest').hidden=!b;if(b)$('msBest').textContent='🏆 '+T.best+': '+b;$('msWho').textContent=who()}
setLv(me.l||lvFor(cl.value)||1);
if(stats.g){$('msGames').hidden=false;$('msGames').textContent='🎮 '+T.games+': '+stats.g}
cl.onchange=function(){var n=lvFor(cl.value);if(n)setLv(n);else $('msWho').textContent=who();$('msMsg').textContent=''};
document.querySelectorAll('input[name=lv]').forEach(function(r){r.onchange=function(){setLv(+r.value)}});
function view(id){['msSetup','msPlay','msRes'].forEach(function(x){$(x).hidden=x!=id})}
function next(){q++;cur=gen(lvl,q);if(last&&cur[0]==last)cur=gen(lvl,q);last=cur[0];typed='';wrongOnCur=false;$('msQ').innerHTML=show(cur[0]);paint()}
function paint(){$('msA').innerHTML=typed?E(typed.replace('-','−')):'&nbsp;';$('msA').className='msa'}
function setStreak(){$('msStreak').textContent=streak;$('msStk').classList.toggle('fire',streak>=5)}
function key(k){if(run!==1)return;
 if(k=='b'){typed=typed.slice(0,-1);paint();return}
 var ans=String(cur[1]);
 if(k=='-'){typed=typed.charAt(0)=='-'?typed.slice(1):'-'+typed;paint();if(typed!=ans)return}
 else{if(typed.replace('-','').length>=6)return;typed+=k;paint()}
 if(typed==ans){score++;streak++;if(streak>bstreak)bstreak=streak;tries++;$('msScore').textContent=score;setStreak();
  var a=$('msA');a.className='msa ok';var g=$('msGame');g.classList.remove('bump');void g.offsetWidth;g.classList.add('bump');
  beep(streak>=5?1046:784,.09);run='w';setTimeout(function(){if(run=='w'){run=1;next()}},140)}
 else if(typed.length>=ans.length&&ans.indexOf(typed)!==0){
  streak=0;setStreak();if(!wrongOnCur){tries++;miss.push([cur[0],cur[1],typed]);wrongOnCur=true}
  var b=$('msA');b.className='msa bad';beep(196,.15);try{navigator.vibrate&&navigator.vibrate(60)}catch(e){}
  setTimeout(function(){typed='';paint()},260)}}
document.querySelectorAll('.mskeys button').forEach(function(b){b.addEventListener('pointerdown',function(e){e.preventDefault();key(b.dataset.k)})});
document.addEventListener('keydown',function(e){if(run!==1)return;if(/^[0-9]$/.test(e.key)){key(e.key);e.preventDefault()}else if(e.key=='Backspace'){key('b');e.preventDefault()}else if(e.key=='-'||e.key=='Subtract'){key('-');e.preventDefault()}else if(e.key=='Escape'){stop()}});
$('msSkip').onclick=function(){if(run!==1)return;end-=3000;streak=0;setStreak();if(!wrongOnCur){tries++;miss.push([cur[0],cur[1],null])}next()};
function tick(){var left=Math.max(0,end-performance.now()),s=Math.ceil(left/1000);$('msTime').textContent=s;$('msArc').style.strokeDashoffset=119.4*(1-left/60000);$('msPlay').classList.toggle('hurry',s<=10);if(left<=0)finish()}
$('msGo').onclick=function(){var n=nm.value.trim().replace(/\s+/g,' ');
 if(n.length<2){$('msMsg').textContent=T.need;nm.focus();return}
 if(!cl.value){$('msMsg').textContent=T.pickcls;cl.focus();return}
 $('msMsg').textContent='';me={n:n,c:cl.value,l:lvl};ls('ms:me',me);
 tok=null;rpc('start_sprint',{p_level:lvl}).then(function(x){tok=x}).catch(function(){});
 score=0;streak=0;bstreak=0;q=0;miss=[];tries=0;$('msScore').textContent=0;setStreak();view('msPlay');$('msPlayer').textContent=me.n+' · '+who();
 $('msA').innerHTML='&nbsp;';$('msTime').textContent=60;$('msArc').style.strokeDashoffset=0;$('msPlay').classList.remove('hurry');
 $('msGame').scrollIntoView({behavior:'smooth',block:'start'});
 var c=3;$('msQ').innerHTML='<span class="mscd">3</span>';beep(523,.1);run='cd';
 var iv=setInterval(function(){c--;if(run!=='cd'){clearInterval(iv);return}if(c>0){$('msQ').innerHTML='<span class="mscd">'+c+'</span>';beep(523,.1)}else{clearInterval(iv);beep(1046,.15);run=1;t0=performance.now();end=t0+60000;next();timer=setInterval(tick,100)}},700)};
function stop(){var was=run;clearInterval(timer);run=null;if(!was)return;view('msSetup');setLv(lvl);$('msMsg').textContent=was==='cd'?'':T.early}
$('msStop').onclick=stop;
function finish(){clearInterval(timer);run=null;view('msRes');stats.g=(stats.g||0)+1;ls('ms:stats',stats);
 $('msFinal').textContent=score;$('msResWho').textContent=me.n+' · '+who();
 var nb=score>(best[lvl]||0);$('msNew').hidden=!nb||!score;if(nb){best[lvl]=score;ls('ms:best',best)}
 $('msAcc').textContent=tries?Math.round(100*score/tries)+'%':'—';$('msAvg').textContent=score?(60/score).toFixed(1)+' '+T.sec:'—';$('msBs').textContent=bstreak;
 var rv=$('msRev');if(!miss.length){rv.innerHTML=score?'<p class="msok">✅ '+T.perfect+'</p>':''}
 else rv.innerHTML='<h3>'+T.review+'</h3><ul>'+miss.slice(0,8).map(function(m){return '<li><span>'+show(m[0])+'</span><b>= '+String(m[1]).replace('-','−')+'</b><small>'+(m[2]===null?T.skipped:T.yours+': '+E(m[2].replace('-','−')))+'</small></li>'}).join('')+'</ul>';
 var pl=$('msPlace');if(!tok||!score){pl.textContent=score?T.nosave:'';return}pl.textContent=T.saving;var tk=tok;
 /* The server counts the 60 seconds from the moment the "start" request reached it. On a slow connection that is a few
    seconds after the game began here, so the first save can come too early ("bad_time"): wait and try once more. */
 var sc=score,lv=lvl,who0={n:me.n,c:me.c};
 function save(again){rpc('add_sprint_score',{p_token:tk,p_name:who0.n,p_cls:who0.c,p_score:sc,p_lang:LG}).then(function(r){pl.textContent='📊 '+T.place.replace('{n}',r).replace('{l}',lv);board();classes()}).catch(function(){if(again)setTimeout(function(){save(false)},6000);else pl.textContent=T.nosave})}
 setTimeout(function(){save(true)},1500)}
$('msAgain').onclick=function(){view('msSetup');setLv(lvl);$('msMsg').textContent='';if(stats.g){$('msGames').hidden=false;$('msGames').textContent='🎮 '+T.games+': '+stats.g}};
$('msShare').onclick=function(){var tx=T.share_t.replace('{n}',score).replace('{l}',lvl),u=location.href.split('#')[0];if(navigator.share){navigator.share({text:tx,url:u}).catch(function(){})}else{open('https://t.me/share/url?url='+encodeURIComponent(u)+'&text='+encodeURIComponent(tx),'_blank')}};

/* leaderboard + class battle */
var bl=lvFor(me.c)||me.l||1,bp='week';
function seg(id,attr,cb){var w=$(id);w.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;w.querySelectorAll('button').forEach(function(x){x.classList.toggle('on',x==b)});cb(b.dataset[attr])})}
document.querySelectorAll('#msLv button').forEach(function(x){x.classList.toggle('on',+x.dataset.l==bl)});
seg('msLv','l',function(v){bl=+v;board()});seg('msPer','p',function(v){bp=v;board();classes()});
function board(){var L=$('msList');rpc('sprint_top',{p_level:bl,p_period:bp}).then(function(a){if(!a.length){L.innerHTML='<li class="msempty">'+T.empty+'</li>';return}
 L.innerHTML=a.map(function(r,k){var mine=me.n&&r.name.toLowerCase()==me.n.toLowerCase()&&r.cls==me.c;return '<li class="'+(k<3?'m'+(k+1):'')+(mine?' me':'')+'"><span class="msn">'+(k<3?['🥇','🥈','🥉'][k]:k+1)+'</span><b>'+E(r.name)+'</b><small>'+(r.cls=='guest'?'':E(r.cls))+'</small><em>'+r.score+'</em></li>'}).join('')})
 .catch(function(){L.innerHTML='<li class="msempty">'+T.off+'</li>'})}
function classes(){var C=$('msCl');rpc('sprint_classes',{p_period:bp}).then(function(a){if(!a.length){C.innerHTML='<p class="msempty">'+T.empty+'</p>';return}
 a.forEach(function(r){r.sum=Math.round(r.team*5)});var mx=Math.max.apply(null,a.map(function(r){return r.sum}))||1;
 C.innerHTML=a.map(function(r,k){var need=Math.max(0,5-r.players);return '<div class="msc'+(me.c==r.cls?' me':'')+'"><span class="msn">'+(k<3?['🥇','🥈','🥉'][k]:k+1)+'</span><b>'+E(r.cls)+'</b><div class="msbar"><i style="width:'+(100*r.sum/mx)+'%"></i></div><em>'+r.sum+'</em><small>'+r.players+' '+T.players+' · '+T.top+' '+r.best+(need?' · '+T.need5.replace('{n}',need):'')+'</small></div>'}).join('')})
 .catch(function(){C.innerHTML='<p class="msempty">'+T.off+'</p>'})}
board();classes();
setInterval(function(){if(!run&&!document.hidden){board();classes()}},60000);
})();</script>"""


def body(i, classes, sb):
    t = {k: v[i] for k, v in T.items()}
    lang = ("kaa", "en", "uz", "ru")[i]
    opts = f'<option value="">— {t["cls"]} —</option>' + "".join(f'<option value="{c}">{c}</option>' for c in classes) + f'<option value="guest">{t["guest"]}</option>'
    lv = "".join(f'<label class="mslv"><input type="radio" name="lv" value="{n}"{" checked" if n == 1 else ""}><span><b>{t["l" + str(n)]}</b><small>{t["l" + str(n) + "d"]}</small></span></label>' for n in (1, 2, 3))
    keys = "".join(f'<button type="button" data-k="{k}" aria-label="{"⌫" if k == "b" else "−" if k == "-" else k}">{"⌫" if k == "b" else "−" if k == "-" else k}</button>' for k in "789456123-0b")
    setup = (f'<div class="mss" id="msSetup"><div class="msrow"><label><span>{t["name"]}</span><input id="msName" maxlength="40" autocomplete="nickname" placeholder="{t["name_ph"]}"></label>'
             f'<label><span>{t["cls"]}</span><select id="msCls">{opts}</select></label></div>'
             f'<fieldset class="mslvs"><legend>{t["lvl"]}</legend>{lv}</fieldset>'
             f'<div class="msgo"><button type="button" class="btn p" id="msGo">⚡ {t["go"]}</button><div class="msgoi"><span class="mswho">{t["as"]} <b id="msWho">—</b></span>'
             f'<span class="msbest" id="msBest" hidden></span><span class="msgames" id="msGames" hidden></span></div></div>'
             f'<p class="msmsg" id="msMsg" role="status"></p><button type="button" class="mssnd" id="msSnd" aria-pressed="false"></button></div>')
    play = (f'<div class="msp" id="msPlay" hidden><div class="msptop"><span id="msPlayer"></span><button type="button" class="msstop" id="msStop">✕ {t["stop"]}</button></div>'
            f'<div class="mshud"><div class="msring"><svg viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="19"/><circle id="msArc" cx="22" cy="22" r="19"/></svg><b id="msTime">60</b></div>'
            f'<div class="msst"><span>{t["score"]}</span><b id="msScore">0</b></div><div class="msst" id="msStk"><span>{t["streak"]}</span><b><i>🔥</i><span id="msStreak">0</span></b></div></div>'
            f'<div class="msq" aria-live="polite"><div id="msQ">…</div><div class="msa" id="msA">&nbsp;</div></div>'
            f'<div class="mskeys">{keys}</div><button type="button" class="btn s msskip" id="msSkip">{t["skip"]}</button></div>')
    res = (f'<div class="msr" id="msRes" hidden><p class="msend">{t["end"]}</p><p class="mswho2" id="msResWho"></p><div class="msbig"><b id="msFinal">0</b><span>{t["solved"]}</span></div>'
           f'<p class="msnb" id="msNew" hidden>🏆 {t["newbest"]}</p>'
           f'<div class="msstats"><div><span>{t["acc"]}</span><b id="msAcc">—</b></div><div><span>{t["avg"]}</span><b id="msAvg">—</b></div><div><span>{t["bstreak"]}</span><b id="msBs">0</b></div></div>'
           f'<p class="msplace" id="msPlace"></p>'
           f'<p class="btns"><button type="button" class="btn p" id="msAgain">↻ {t["again"]}</button><button type="button" class="btn s" id="msShare">📣 {t["share"]}</button></p>'
           f'<div class="msrev" id="msRev"></div></div>')
    game = f'<section class="msgame" id="msGame">{setup}{play}{res}</section>'
    tabs = "".join(f'<button type="button" data-l="{n}" class="{"on" if n == 1 else ""}">{t["l" + str(n)].split(" · ")[1]}</button>' for n in (1, 2, 3))
    per = "".join(f'<button type="button" data-p="{p}" class="{"on" if p == "week" else ""}">{t[p]}</button>' for p in ("day", "week", "all"))
    board = (f'<section class="msboard"><div class="mshead"><h2>🏅 {t["board"]}</h2><div class="mstabs" id="msLv">{tabs}</div><div class="mstabs sm" id="msPer">{per}</div></div>'
             f'<ol class="mslist" id="msList"><li class="msload">…</li></ol></section>')
    battle = (f'<section class="msbattle"><h2>⚔️ {t["battle"]}</h2><p class="mssub">{t["battle_p"]}</p><div id="msCl" class="mscl"><p class="msload">…</p></div></section>')
    how = f'<section class="mshow"><h2>{t["how"]}</h2><ol>' + "".join(f"<li>{t['r' + str(n)]}</li>" for n in (1, 2, 3, 4)) + '</ol></section>'
    head = f'<div class="mshero"><span class="mskick">⚡ {t["kick"]}</span><h2>{t["h"]}</h2><p>{t["p"]}</p></div>'
    js = (_JS.replace("__T__", _j.dumps(t, ensure_ascii=False)).replace("__LG__", _j.dumps(lang))
          .replace("__U__", _j.dumps(sb[0])).replace("__K__", _j.dumps(sb[1])))
    return head + f'<div class="mswrap">{game}{board}</div>' + battle + how + js


CSS = """
.mshero{padding:26px 28px;border-radius:24px;color:#fff;background:radial-gradient(circle at 85% 20%,rgba(250,204,21,.35),transparent 42%),linear-gradient(135deg,#1e1b4b,#4338ca 55%,#0b5f78)}
.mshero h2{color:#fff;margin:8px 0 6px;font-size:30px}.mshero p{margin:0;color:rgba(255,255,255,.88);max-width:720px}
.mskick{font:700 12px/1 Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#fde047}
.mswrap{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:20px;margin:20px 0;align-items:start}
.msgame{background:var(--card);border:1px solid var(--line);border-radius:24px;padding:22px;scroll-margin-top:90px;min-height:420px}
.msgame.bump{animation:msbump .25s}@keyframes msbump{50%{box-shadow:0 0 0 4px rgba(34,197,94,.35)}}
.msrow{display:grid;grid-template-columns:1fr 1fr;gap:12px}.msrow label,.mss label{display:flex;flex-direction:column;gap:6px;font-weight:600;font-size:14px}
.msrow input,.msrow select{font:inherit;font-weight:500;padding:11px 12px;border:1px solid var(--line);border-radius:12px;background:var(--bg,#fff);color:var(--ink)}
.mslvs{border:0;padding:0;margin:16px 0 0;display:flex;flex-direction:column;gap:8px}.mslvs legend{font-weight:700;font-size:14px;margin-bottom:8px}
.mslv{cursor:pointer;position:relative}.mslv input{position:absolute;opacity:0;left:8px;top:8px;width:1px;height:1px}.mslv span{display:flex;flex-direction:column;gap:2px;padding:12px 14px;border:2px solid var(--line);border-radius:14px;transition:border-color .15s,background .15s}
.mslv b{font-size:15px}.mslv small{color:var(--soft);font-size:13px;font-weight:400}.mslv input:checked+span{border-color:#4338ca;background:color-mix(in srgb,#4338ca 8%,transparent)}.mslv input:focus-visible+span{outline:2px solid #4338ca;outline-offset:2px}
.msgo{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin:18px 0 0}.msgo .btn{font-size:18px;padding:14px 30px}.msbest{font-weight:700;color:#b45309}.msmsg{color:#b91c1c;font-weight:600;margin:8px 0 0;min-height:1em}
.mshud{display:flex;align-items:center;gap:12px}.msring{position:relative;width:64px;height:64px;flex:none}.msring svg{width:100%;height:100%;transform:rotate(-90deg)}
.msring circle{fill:none;stroke-width:4;stroke:var(--line)}.msring circle+circle{stroke:#4338ca;stroke-linecap:round;stroke-dasharray:119.4;transition:stroke-dashoffset .1s linear}
.msring b{position:absolute;inset:0;display:grid;place-items:center;font:800 20px/1 Inter Tight,Inter,sans-serif}.msp.hurry .msring circle+circle{stroke:#dc2626}.msp.hurry .msring b{color:#dc2626}
.msst{flex:1;background:color-mix(in srgb,#4338ca 7%,transparent);border-radius:14px;padding:8px 12px}.msst span{display:block;font-size:12px;color:var(--soft);font-weight:600}.msst b{font:800 22px/1.2 Inter Tight,Inter,sans-serif}
.msq{text-align:center;margin:18px 0 12px}#msQ{font:800 40px/1.2 Inter Tight,Inter,sans-serif;min-height:52px;word-spacing:2px}#msQ sup{font-size:.55em}
.msa{margin:10px auto 0;max-width:240px;min-height:56px;border-bottom:3px solid #4338ca;font:800 38px/1.4 Inter Tight,Inter,sans-serif;color:#4338ca}
.msa.ok{color:#16a34a;border-color:#16a34a}.msa.bad{color:#dc2626;border-color:#dc2626;animation:msshake .26s}@keyframes msshake{25%{transform:translateX(-8px)}75%{transform:translateX(8px)}}
.mskeys{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;max-width:340px;margin:0 auto}
.mskeys button{font:700 24px/1 Inter,sans-serif;height:58px;border:1px solid var(--line);border-radius:14px;background:var(--card);color:var(--ink);cursor:pointer;touch-action:manipulation;user-select:none}
.mskeys button:active{background:color-mix(in srgb,#4338ca 15%,var(--card));transform:scale(.97)}
.msskip{display:block;margin:12px auto 0}
.msr{text-align:center;padding:10px 0}.msend{font-weight:700;color:var(--soft);text-transform:uppercase;letter-spacing:.08em;font-size:13px}
.msbig b{display:block;font:800 76px/1 Inter Tight,Inter,sans-serif;color:#4338ca}.msbig span{color:var(--soft);font-weight:600}
.msnb{font-weight:800;color:#b45309;font-size:18px}.msplace{font-weight:600;min-height:1.4em}.msr .btns{justify-content:center}
.msboard,.msbattle,.mshow{background:var(--card);border:1px solid var(--line);border-radius:24px;padding:20px 22px}.msbattle,.mshow{margin-top:20px}
.mshead h2,.msbattle h2,.mshow h2{margin:0 0 10px;font-size:22px}
.mstabs{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px}.mstabs button{font:600 13.5px/1 Inter,sans-serif;padding:8px 12px;border-radius:99px;border:1px solid var(--line);background:none;color:var(--ink);cursor:pointer}
.mstabs button.on{background:#4338ca;border-color:#4338ca;color:#fff}.mstabs.sm button{font-size:12.5px;padding:6px 10px}
.mslist{list-style:none;margin:8px 0 0;padding:0;display:flex;flex-direction:column;gap:4px}
.mslist li{display:grid;grid-template-columns:34px 1fr auto auto;gap:10px;align-items:center;padding:8px 10px;border-radius:12px}
.mslist li:nth-child(odd){background:color-mix(in srgb,var(--ink) 3%,transparent)}.mslist li.me{outline:2px solid #4338ca}
.mslist .msn{font-weight:800;text-align:center;color:var(--soft)}.mslist b{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.mslist small{color:var(--soft);font-weight:600}
.mslist em{font:800 18px/1 Inter Tight,Inter,sans-serif;font-style:normal;color:#4338ca;min-width:34px;text-align:right}
.mslist li.m1{background:color-mix(in srgb,#facc15 22%,transparent)}.mslist li.m2{background:color-mix(in srgb,#94a3b8 20%,transparent)}.mslist li.m3{background:color-mix(in srgb,#d97706 16%,transparent)}
.msempty,.msload{color:var(--soft);display:block!important;text-align:center;padding:18px!important}
.mssub{color:var(--soft);margin:0 0 12px;font-size:14.5px}
.mscl{display:flex;flex-direction:column;gap:6px}.msc{display:grid;grid-template-columns:30px 56px 1fr 52px;gap:10px;align-items:center;padding:8px 10px;border-radius:12px}
.msc.me{background:color-mix(in srgb,#4338ca 8%,transparent)}.msc .msn{font-weight:800;color:var(--soft);text-align:center}.msc b{font-size:16px}
.msbar{height:12px;border-radius:99px;background:var(--line);overflow:hidden}.msbar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#4338ca,#0b5f78)}
.msc em{font:800 17px/1 Inter Tight,Inter,sans-serif;font-style:normal;text-align:right}.msc small{grid-column:3/5;color:var(--soft);font-size:12.5px;margin-top:-4px}
.mshow ol{margin:0;padding-left:1.3em;line-height:1.7}
.msgoi{display:flex;flex-direction:column;gap:3px;font-size:14px}.mswho{color:var(--soft)}.mswho b{color:var(--ink)}.msgames{color:var(--soft);font-size:13px}
.mssnd{margin-top:10px;font:600 13px/1 Inter,sans-serif;background:none;border:1px solid var(--line);border-radius:99px;padding:7px 12px;color:var(--soft);cursor:pointer}
.msptop{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:-4px 0 12px;font-size:13.5px;color:var(--soft);font-weight:600}
.msstop{font:600 13px/1 Inter,sans-serif;background:none;border:1px solid var(--line);border-radius:99px;padding:7px 12px;color:var(--soft);cursor:pointer;flex:none}
#msStk b i{font-style:normal;display:none;margin-right:2px}#msStk.fire{background:color-mix(in srgb,#f97316 16%,transparent)}#msStk.fire b i{display:inline}#msStk.fire b{color:#ea580c}
.mscd{display:inline-block;color:#4338ca;font-size:64px;animation:mscd .7s ease-out}@keyframes mscd{from{transform:scale(1.8);opacity:0}to{transform:scale(1);opacity:1}}
.mswho2{color:var(--soft);font-weight:600;margin:-4px 0 8px}
.msstats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:14px 0 6px}.msstats div{background:color-mix(in srgb,#4338ca 7%,transparent);border-radius:14px;padding:10px 6px}
.msstats span{display:block;font-size:12px;color:var(--soft);font-weight:600}.msstats b{font:800 20px/1.3 Inter Tight,Inter,sans-serif}
.msrev{text-align:left;margin-top:14px}.msrev h3{font-size:16px;margin:0 0 8px}.msrev ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px}
.msrev li{display:grid;grid-template-columns:1fr auto;gap:2px 10px;padding:9px 12px;border-radius:12px;background:color-mix(in srgb,#dc2626 7%,transparent)}
.msrev li span{font-weight:700}.msrev li b{color:#16a34a;white-space:nowrap}.msrev li small{grid-column:1/3;color:var(--soft)}.msrev sup{font-size:.7em}.msok{font-weight:700;color:#16a34a;text-align:center}
@media(max-width:860px){.mswrap{grid-template-columns:1fr}}
@media(max-width:520px){.msgame{scroll-margin-top:205px}.mshero{padding:20px}.mshero h2{font-size:23px}.msgame{padding:16px}.msrow{grid-template-columns:1fr}#msQ{font-size:32px}.msa{font-size:32px}.mskeys button{height:54px}}
"""
