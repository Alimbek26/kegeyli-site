# Study timer page (Pomodoro): focus/break timer, subject log, streak and weekly stats. Data stays on the device (localStorage); students who opt in also send finished sessions to the leaderboard (portal/sql/45-study-board.sql). Prefix sl- for leaderboard styles.
import json
NAME = ("Oqıw taymeri", "Study timer", "O‘qish taymeri", "Таймер учёбы")
DESC = ("Oqıw taymeri (Pomodoro): fokus hám dem alıw, pánler boyınsha waqıt, kúnlik seriya hám háptelik statistika.",
        "Study timer (Pomodoro): focus and break sessions, time per subject, daily streak and weekly stats.",
        "O‘qish taymeri (Pomodoro): diqqat va tanaffus, fanlar bo‘yicha vaqt, kunlik seriya va haftalik statistika.",
        "Таймер учёбы (Pomodoro): фокус и перерывы, время по предметам, серия дней и статистика за неделю.")
LEAD = ("Pomodoro usılı: 25 minut dıqqat penen oqıw, 5 minut dem alıw, hár 4 pomodorodan keyin 15 minut uzaq dem alıw. Hár kúni qansha oqıǵanıńız saqlanadı.",
        "The Pomodoro Technique: 25 minutes of focused study, a 5-minute break, and a longer 15-minute break after every 4 pomodoros. Your daily study time is saved on this phone.",
        "Pomodoro usuli: 25 daqiqa diqqat bilan o‘qish, 5 daqiqa dam, har 4 pomodorodan keyin 15 daqiqa uzun tanaffus. Kunlik o‘qish vaqtingiz shu telefonda saqlanadi.",
        "Метод Помодоро: 25 минут сосредоточенной учёбы, 5 минут отдыха и длинный перерыв 15 минут после каждых 4 помидоров. Ваше время учёбы сохраняется на этом телефоне.")
UI = {
 "focus": ("Dıqqat", "Focus", "Diqqat", "Фокус"), "brk": ("Dem alıw", "Break", "Tanaffus", "Перерыв"),
 "long": ("Uzaq dem alıw", "Long break", "Uzun tanaffus", "Длинный перерыв"),
 "cycle": ("Pomodoro {n} / 4", "Pomodoro {n} of 4", "Pomodoro {n} / 4", "Помидор {n} из 4"),
 "doneL": ("4 pomodoro tamamlandı! Endi 15 minut uzaq dem alıń — júriń, suw ishiń.", "4 pomodoros done! Take a long break: walk around, drink some water.", "4 pomodoro tugadi! Endi uzun tanaffus: yuring, suv iching.", "4 помидора готово! Длинный перерыв: пройдитесь, выпейте воды."),
 "start": ("Baslaw", "Start", "Boshlash", "Старт"), "pause": ("Pauza", "Pause", "Pauza", "Пауза"), "resume": ("Dawam etiw", "Resume", "Davom etish", "Продолжить"),
 "reset": ("Qaytadan", "Reset", "Qayta", "Сброс"), "skip": ("Dem alıwdı ótkiziw", "Skip break", "Tanaffusni o‘tkazish", "Пропустить перерыв"),
 "subj": ("Pán", "Subject", "Fan", "Предмет"), "gen": ("Ulıwma", "General", "Umumiy", "Общее"),
 "wake": ("Ekrandı óshirmew", "Keep screen on", "Ekranni o‘chirmaslik", "Не выключать экран"),
 "presets": ("Tayın rejimler", "Presets", "Tayyor rejimlar", "Режимы"),
 "today": ("Búgin", "Today", "Bugun", "Сегодня"), "min": ("min", "min", "daq", "мин"), "sess": ("sessiya", "sessions", "sessiya", "сессий"),
 "streak": ("Seriya", "Streak", "Seriya", "Серия"), "days": ("kún", "days", "kun", "дн."),
 "week": ("Sońǵı 7 kún", "Last 7 days", "So‘nggi 7 kun", "Последние 7 дней"), "bysubj": ("Pánler boyınsha (7 kún)", "By subject (7 days)", "Fanlar bo‘yicha (7 kun)", "По предметам (7 дней)"),
 "none": ("Házirshe jazıw joq. Birinshi sessiyanı baslań!", "Nothing yet. Start your first session!", "Hozircha yozuv yo‘q. Birinchi sessiyani boshlang!", "Пока пусто. Начните первую сессию!"),
 "doneF": ("Sessiya tamamlandı! Endi dem alıń.", "Session complete! Time for a break.", "Sessiya tugadi! Endi dam oling.", "Сессия завершена! Пора отдохнуть."),
 "doneB": ("Dem alıw tamamlandı. Dawam etemiz be?", "Break over. Ready for the next one?", "Tanaffus tugadi. Davom etamizmi?", "Перерыв окончен. Продолжим?"),
 "tip": ("Kúshli usıl: telefondı shetke qoyıń hám tek bir pán ústinde islewge háreket etiń.", "Tip: put your phone aside and work on one subject only.", "Maslahat: telefonni chetga qo‘ying va faqat bitta fan ustida ishlang.", "Совет: отложите телефон и занимайтесь только одним предметом."),
 "clear": ("Statistikanı óshiriw", "Clear stats", "Statistikani o‘chirish", "Очистить статистику"), "sure": ("Barlıq statistika óshiriledi. Dawam etemiz be?", "All stats will be deleted. Continue?", "Barcha statistika o‘chiriladi. Davom etamizmi?", "Вся статистика будет удалена. Продолжить?"),
 "board": ("Reyting", "Leaderboard", "Reyting", "Рейтинг"),
 "board_p": ("Kim kóbirek oqıdı? Tek tolıq tamamlanǵan sessiyalar esaplanadı.", "Who studied the most? Only fully finished focus sessions count.", "Kim ko‘proq o‘qidi? Faqat to‘liq tugagan sessiyalar hisoblanadi.", "Кто учился больше всех? Считаются только полностью завершённые сессии."),
 "join": ("Meni reytingte kórset", "Show me on the leaderboard", "Meni reytingda ko‘rsat", "Показывать меня в рейтинге"),
 "name": ("Atıńız", "Your name", "Ismingiz", "Ваше имя"), "name_ph": ("Mısalı: Aziz K.", "e.g. Aziz K.", "Masalan: Aziz K.", "Например: Азиз К."),
 "cls": ("Klass", "Class", "Sinf", "Класс"), "guest": ("Qonaq", "Guest", "Mehmon", "Гость"),
 "need": ("Reyting ushın atıńızdı (2+ hárip) hám klassıńızdı jazıń.", "Enter your name (2+ letters) and class to join.", "Reyting uchun ismingiz (2+ harf) va sinfingizni kiriting.", "Введите имя (2+ буквы) и класс, чтобы участвовать."),
 "on": ("Reytingte qatnasasız: {n}", "You are on the leaderboard as {n}", "Reytingda qatnashyapsiz: {n}", "Вы в рейтинге как {n}"),
 "off_note": ("Óshirilgen: statistika tek usı telefonda.", "Off: your stats stay on this phone only.", "O‘chiq: statistika faqat shu telefonda.", "Выключено: статистика только на этом телефоне."),
 "added": ("+{m} min reytingke qosıldı · usı háptede {n}-orın", "+{m} min added · you are #{n} this week", "+{m} daq reytingga qo‘shildi · bu hafta {n}-o‘rin", "+{m} мин в рейтинг · №{n} на этой неделе"),
 "nosave": ("Bul sessiya reytingke saqlanbadı.", "This session wasn’t saved to the leaderboard.", "Bu sessiya reytingga saqlanmadi.", "Эта сессия не сохранена в рейтинге."),
 "cap": ("Kúnlik shek (600 min) toldı — dem alıń!", "Daily limit (600 min) reached — take a rest!", "Kunlik chegara (600 daq) to‘ldi — dam oling!", "Дневной лимит (600 мин) — отдохните!"),
 "pday": ("Búgin", "Today", "Bugun", "Сегодня"), "pweek": ("Hápte", "Week", "Hafta", "Неделя"), "pall": ("Barlıǵı", "All time", "Hammasi", "Всё время"),
 "people": ("Oqıwshılar", "Students", "O‘quvchilar", "Ученики"), "classes": ("Klasslar", "Classes", "Sinflar", "Классы"),
 "players": ("oqıwshı", "students", "o‘quvchi", "уч."),
 "empty": ("Házirshe hesh kim joq — birinshi bolıń!", "No one yet — be the first!", "Hozircha hech kim yo‘q — birinchi bo‘ling!", "Пока никого — будьте первым!"),
 "offline": ("Reytingti júklew múmkin bolmadı.", "Couldn’t load the leaderboard.", "Reytingni yuklab bo‘lmadi.", "Не удалось загрузить рейтинг."),
 "w_h": ("Pomodoro usılı degen ne?", "What is the Pomodoro Technique?", "Pomodoro usuli nima?", "Что такое метод Помодоро?"),
 "w_p": ("Bul waqıttı basqarıw usılın 1980-jıllardıń aqırında italiyalı student Francesco Cirillo oylap tapqan. Ol pomidor formasındaǵı as úy taymerin qollanǵan — italyan tilinde «pomodoro» — «pomidor». Jumıs qısqa, tolıq dıqqat penen islenetuǵın bóleklerge bólinedi, olardıń arasında dem alınadı. Hár bir bólek bir «pomodoro» dep ataladı.",
         "This time-management method was created in the late 1980s by Francesco Cirillo, then a university student in Italy, who used a tomato-shaped kitchen timer (“pomodoro” is Italian for tomato). You split work into short blocks of full focus with breaks in between. Each block is called one “pomodoro”.",
         "Bu vaqtni boshqarish usulini 1980-yillar oxirida italiyalik talaba Francesco Cirillo o‘ylab topgan. U pomidor shaklidagi oshxona taymeridan foydalangan — italyan tilida «pomodoro» — «pomidor». Ish qisqa, to‘liq diqqat bilan bajariladigan bo‘laklarga bo‘linadi, ular orasida dam olinadi. Har bir bo‘lak bitta «pomodoro» deyiladi.",
         "Этот метод управления временем придумал в конце 1980-х итальянский студент Франческо Чирилло. Он пользовался кухонным таймером в форме помидора («pomodoro» по-итальянски — «помидор»). Работа делится на короткие отрезки полной сосредоточенности с перерывами между ними. Каждый отрезок называется «помидором»."),
 "how_h": ("Qalay paydalanıw kerek", "How to use it", "Qanday foydalanish kerak", "Как пользоваться"),
 "how": (("Bir wazıypanı tańlań hám joqarıda pándi kórsetiń.", "25 minutlıq rejimdi tańlap, «Baslaw» túymesin basıń.", "Taymer jumıs islep atırǵanda tek sol wazıypa menen shuǵıllanıń. Telefondı basqa tárepke qoyıń.", "Basqa bir oy kelse, qaǵazǵa jazıp qoyıń da, wazıypaǵa qaytıń.", "Qońıraw shalınǵanda 5 minut dem alıń: turıń, suw ishiń, ekranǵa qaramań.", "Hár 4 pomodorodan keyin taymer ózi 15 minut uzaq dem alıwdı baslaydı."),
         ("Choose one task and pick the subject above.", "Choose the 25/5 preset and press Start.", "While the timer runs, work only on that task. Put your phone face down or in another room.", "If another thought or task comes up, write it on paper and go back to work.", "When the bell rings, take a 5-minute break: stand up, drink water, stay away from screens.", "After every 4 pomodoros the timer starts a longer 15-minute break by itself."),
         ("Bitta vazifani tanlang va yuqorida fanni belgilang.", "25/5 rejimini tanlab, «Boshlash» tugmasini bosing.", "Taymer ishlayotganda faqat shu vazifa bilan shug‘ullaning. Telefonni boshqa tomonga qo‘ying.", "Boshqa fikr kelsa, qog‘ozga yozib qo‘ying va vazifaga qayting.", "Qo‘ng‘iroq chalinganda 5 daqiqa dam oling: turing, suv iching, ekranga qaramang.", "Har 4 pomodorodan keyin taymer o‘zi 15 daqiqalik uzun tanaffusni boshlaydi."),
         ("Выберите одно задание и укажите предмет выше.", "Выберите режим 25/5 и нажмите «Старт».", "Пока идёт таймер, занимайтесь только этим заданием. Уберите телефон экраном вниз.", "Если пришла другая мысль, запишите её на бумаге и вернитесь к работе.", "Когда прозвенит сигнал, отдохните 5 минут: встаньте, выпейте воды, не смотрите в экран.", "После каждых 4 помидоров таймер сам начнёт длинный перерыв 15 минут.")),
 "ben_h": ("Paydası", "Benefits", "Foydasi", "Польза"),
 "ben": ((("Dıqqat", "Qısqa waqıt ishinde tek bir is penen shuǵıllanıw ańsat, sonlıqtan dıqqat kúshli boladı."), ("Sharshamaw", "Dúzilgen dem alıwlar miydi tınıqtıradı, uzaq oqıǵanda da kúsh saqlanadı."), ("Baslaw ańsat", "«Tek 25 minut» degen oy úlken wazıypanı qorqınıshsız etedi hám keyinge qaldırıwdı azaytadı."), ("Waqıttı kóriw", "Statistika hám reyting qansha oqıǵanıńızdı anıq kórsetedi."), ("Ádet", "Kún saylı seriya turaqlı oqıw ádetin qáliplestiriwge járdem beredi.")),
         (("Better focus", "It is easier to stay on one task when you know the block is short."), ("Less tiredness", "Planned breaks give your brain a rest, so you keep energy through long study days."), ("Easier to start", "“Just 25 minutes” makes a big task feel smaller and helps you stop putting it off."), ("See your progress", "Stats and the leaderboard show exactly how much you studied."), ("Build a habit", "A daily streak helps you study regularly, not only before exams.")),
         (("Diqqat", "Qisqa vaqt ichida bitta ish bilan shug‘ullanish oson, shuning uchun diqqat kuchli bo‘ladi."), ("Charchamaslik", "Rejali tanaffuslar miyani dam oldiradi, uzoq o‘qiganda ham kuch saqlanadi."), ("Boshlash oson", "«Faqat 25 daqiqa» degan fikr katta vazifani qo‘rqinchsiz qiladi va keyinga qoldirishni kamaytiradi."), ("Vaqtni ko‘rish", "Statistika va reyting qancha o‘qiganingizni aniq ko‘rsatadi."), ("Odat", "Kunlik seriya muntazam o‘qish odatini shakllantirishga yordam beradi.")),
         (("Внимание", "Легче не отвлекаться, когда знаешь, что отрезок короткий."), ("Меньше усталости", "Плановые перерывы дают мозгу отдых, и сил хватает на весь день учёбы."), ("Легче начать", "«Всего 25 минут» делает большую задачу не страшной и помогает не откладывать."), ("Виден прогресс", "Статистика и рейтинг точно показывают, сколько вы учились."), ("Привычка", "Серия дней помогает учиться регулярно, а не только перед экзаменами."))),
 "tips_h": ("Keńesler", "Tips", "Maslahatlar", "Советы"),
 "tips": (("Pomodoro bólinbeydi: toqtatsańız, onı qaytadan baslań.", "Úlken wazıypanı bir neshe pomodoroǵa bólip jazıń.", "25 minut qıyın bolsa, 15/3 rejiminen baslań.", "Imtixanǵa tayarlanǵanda 45/10 yamasa 50/10 rejimin sınap kóriń."),
          ("A pomodoro can’t be split: if you stop, start it again.", "Break a big task into a few pomodoros and write them down.", "If 25 minutes feels too long, start with the 15/3 preset.", "For exam preparation, try the 45/10 or 50/10 preset."),
          ("Pomodoro bo‘linmaydi: to‘xtatsangiz, qaytadan boshlang.", "Katta vazifani bir nechta pomodoroga bo‘lib yozing.", "25 daqiqa qiyin bo‘lsa, 15/3 rejimidan boshlang.", "Imtihonga tayyorlanishda 45/10 yoki 50/10 rejimini sinab ko‘ring."),
          ("Помидор нельзя делить: если прервались, начните заново.", "Разбейте большую задачу на несколько помидоров и запишите их.", "Если 25 минут — много, начните с режима 15/3.", "Для подготовки к экзаменам попробуйте режим 45/10 или 50/10.")),
 "dn": (("Ye", "Du", "Se", "Ch", "Pa", "Ju", "Sh"), ("Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"), ("Ya", "Du", "Se", "Ch", "Pa", "Ju", "Sh"), ("Вс", "Пн", "Вт", "Ср", "Чт", "Пт", "Сб")),
}
PRESETS = [(25, 5, 15), (45, 10, 20), (50, 10, 30), (15, 3, 10)]  # focus, short break, long break (after 4)
JS = r"""
(function(){
  var D=JSON.parse(document.getElementById('stdata').textContent),X=D.t,S=D.subj,U=D.sb[0]+'/rest/v1/rpc/',H={'Content-Type':'application/json',apikey:D.sb[1],Authorization:'Bearer '+D.sb[1]};
  function rpc(f,a){return fetch(U+f,{method:'POST',headers:H,body:JSON.stringify(a)}).then(function(r){if(!r.ok)return r.json().then(function(j){throw j},function(){throw r});return r.json()})}
  var $=function(id){return document.getElementById(id)};
  var KEY='studyTimer',st={log:{},cfg:{f:25,b:5,l:15,s:''},run:null,cyc:0,me:{on:false,n:'',c:''}};
  try{var raw=localStorage.getItem(KEY);if(raw){var o=JSON.parse(raw);if(o&&typeof o==='object')st=Object.assign(st,o)}}catch(e){}
  if(!st.cfg.l)st.cfg.l=15;if(typeof st.cyc!=='number')st.cyc=0;
  if(!st.me||typeof st.me!=='object')st.me={on:false,n:'',c:''};
  function save(){try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}}
  function dk(d){d=d||new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)}
  function esc(s){return String(s).replace(/[&<>"']/g,function(m){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]})}
  function fmt(ms){var s=Math.max(0,Math.ceil(ms/1000)),m=Math.floor(s/60);return ('0'+m).slice(-2)+':'+('0'+(s%60)).slice(-2)}
  var C=2*Math.PI*90,ring=$('string');ring.style.strokeDasharray=C;
  var wl=null;
  function wake(on){try{if(on&&navigator.wakeLock){navigator.wakeLock.request('screen').then(function(l){wl=l}).catch(function(){})}else if(wl){wl.release();wl=null}}catch(e){}}
  function beep(){try{var A=window.AudioContext||window.webkitAudioContext,c=new A();[0,.28,.56].forEach(function(t){var o=c.createOscillator(),g=c.createGain();o.frequency.value=880;o.connect(g);g.connect(c.destination);g.gain.setValueAtTime(.0001,c.currentTime+t);g.gain.exponentialRampToValueAtTime(.25,c.currentTime+t+.02);g.gain.exponentialRampToValueAtTime(.0001,c.currentTime+t+.22);o.start(c.currentTime+t);o.stop(c.currentTime+t+.25)});}catch(e){}
    try{if(navigator.vibrate)navigator.vibrate([200,100,200,100,200])}catch(e){}}
  // subjects select
  var sel=$('stsubj');sel.innerHTML='<option value="">'+esc(X.gen)+'</option>'+S.map(function(s,i){return '<option value="'+i+'">'+esc(s.n)+'</option>'}).join('');sel.value=st.cfg.s;
  sel.onchange=function(){st.cfg.s=sel.value;save()};
  // presets
  var pb=$('stpre');pb.innerHTML=D.p.map(function(p,i){return '<button type="button" data-i="'+i+'"><b>'+p[0]+'</b>/'+p[1]+'</button>'}).join('');
  function markPre(){[].forEach.call(pb.children,function(b){var p=D.p[+b.dataset.i];b.classList.toggle('on',p[0]===st.cfg.f&&p[1]===st.cfg.b)})}
  pb.onclick=function(e){var b=e.target.closest('button');if(!b||st.run)return;var p=D.p[+b.dataset.i];st.cfg.f=p[0];st.cfg.b=p[1];st.cfg.l=p[2];st.cyc=0;save();markPre();draw()};
  function addLog(min){if(min<=0)return;var k=dk(),d=st.log[k]||(st.log[k]={}),key=st.run&&st.run.s!=null?st.run.s:st.cfg.s;key=key===''?'g':key;d[key]=(d[key]||0)+min;d.n=(d.n||0)+1;save()}
  function begin(mode){var dur=(mode==='focus'?st.cfg.f:mode==='long'?st.cfg.l:st.cfg.b)*60000,r={m:mode,end:Date.now()+dur,dur:dur,p:null,s:st.cfg.s};st.run=r;save();wake($('stwake').checked&&mode==='focus');
    if(mode==='focus'&&st.me.on&&st.me.n.length>=2&&st.me.c){rpc('study_start',{p_min:st.cfg.f}).then(function(tk){if(st.run===r){r.tk=tk;save()}}).catch(function(){})}}
  function send(tk,mn){var m=$('slmsg');rpc('study_add',{p_token:tk,p_name:st.me.n,p_cls:st.me.c,p_lang:D.lang}).then(function(n){m.textContent='📊 '+X.added.replace('{m}',mn).replace('{n}',n);board()}).catch(function(e){m.textContent=e&&e.message==='cap'?X.cap:X.nosave})}
  function finish(){var r=st.run;if(!r)return;if(r.m==='focus'){addLog(Math.round(r.dur/60000));if(r.tk)send(r.tk,Math.round(r.dur/60000));st.run=null;beep();st.cyc=(st.cyc||0)+1;if(st.cyc>=4){$('stmsg').textContent=X.doneL;begin('long')}else{$('stmsg').textContent=X.doneF;begin('break')}}else{if(r.m==='long')st.cyc=0;st.run=null;beep();$('stmsg').textContent=X.doneB;wake(false)}save();stats();draw()}
  $('stgo').onclick=function(){var r=st.run;$('stmsg').textContent='';if(!r){begin('focus')}else if(r.p!=null){r.end=Date.now()+r.p;r.p=null;save()}else{r.p=Math.max(0,r.end-Date.now());save()}draw()};
  $('streset').onclick=function(){st.run=null;$('slmsg').textContent='';save();wake(false);$('stmsg').textContent='';draw()};
  $('stskip').onclick=function(){if(st.run&&st.run.m==='long')st.cyc=0;st.run=null;save();$('stmsg').textContent='';draw()};
  $('stwake').checked=!!st.cfg.w;$('stwake').onchange=function(){st.cfg.w=this.checked;save();wake(this.checked&&st.run&&st.run.m==='focus'&&st.run.p==null)};
  document.addEventListener('visibilitychange',function(){if(!document.hidden&&st.run&&st.run.p==null&&$('stwake').checked&&st.run.m==='focus')wake(true)});
  function draw(){
    var r=st.run,left,dur,mode;
    if(r){dur=r.dur;left=r.p!=null?r.p:r.end-Date.now();mode=r.m}else{mode='focus';dur=st.cfg.f*60000;left=dur}
    if(r&&r.p==null&&left<=0){finish();return}
    $('sttime').textContent=fmt(left);$('stmode').textContent=mode==='focus'?X.focus:mode==='long'?X.long:X.brk;
    var cn=Math.min(4,(st.cyc||0)+(mode==='focus'?1:0));$('stcyc').innerHTML='<span>'+[0,1,2,3].map(function(k){return '<i class="'+(k<(st.cyc||0)||mode==='long'?'on':k<cn?'now':'')+'"></i>'}).join('')+'</span><small>'+esc(X.cycle.replace('{n}',mode==='long'?4:Math.max(1,cn)))+'</small>';
    ring.style.strokeDashoffset=C*(1-(dur?left/dur:1));
    $('stcard').className='card stmain '+(mode!=='focus'?'isbreak':'')+(r&&r.p==null?' running':'');
    $('stgo').textContent=!r?X.start:r.p!=null?X.resume:X.pause;
    $('streset').hidden=!r;$('stskip').hidden=!(r&&r.m!=='focus');
    sel.disabled=!!r;pb.classList.toggle('lock',!!r);
    document.title=r&&r.p==null?fmt(left)+' · '+(mode==='focus'?X.focus:mode==='long'?X.long:X.brk):D.title;
  }
  function stats(){
    var t=dk(),td=st.log[t]||{},sum=function(o){var n=0;for(var k in o)if(k!=='n')n+=o[k];return n};
    $('sttod').textContent=sum(td);$('stsess').textContent=td.n||0;
    var sk=0,d=new Date();if(!sum(st.log[dk(d)]||{}))d.setDate(d.getDate()-1);
    while(sum(st.log[dk(d)]||{})>0){sk++;d.setDate(d.getDate()-1)}
    $('stst').textContent=sk;
    var days=[],mx=1,per={},any=false;
    for(var i=6;i>=0;i--){var dd=new Date();dd.setDate(dd.getDate()-i);var l=st.log[dk(dd)]||{},m=sum(l);days.push({d:dd,m:m});if(m>mx)mx=m;if(m)any=true;for(var k in l)if(k!=='n'){per[k]=(per[k]||0)+l[k]}}
    $('stbars').innerHTML=days.map(function(x,i){var h=Math.round(x.m/mx*100);return '<div class="stbar'+(i===6?' tdy':'')+'"><span class="stbv">'+(x.m||'')+'</span><i style="height:'+Math.max(h,x.m?6:2)+'%"></i><small>'+X.dn[x.d.getDay()]+'</small></div>'}).join('');
    var keys=Object.keys(per).sort(function(a,b){return per[b]-per[a]}),tot=keys.reduce(function(a,k){return a+per[k]},0)||1;
    $('stsubjs').innerHTML=any?keys.map(function(k){var s=k==='g'?{n:X.gen,c:'#64748b'}:S[+k]||{n:X.gen,c:'#64748b'};return '<li style="--sc:'+s.c+'"><span>'+esc(s.n)+'</span><div class="stbarh"><i style="width:'+Math.round(per[k]/tot*100)+'%"></i></div><b>'+per[k]+' '+X.min+'</b></li>'}).join(''):'<li class="none">'+esc(X.none)+'</li>';
  }
  $('stclear').onclick=function(){if(confirm(X.sure)){st.log={};save();stats()}};
  // leaderboard
  var nm=$('slname'),cl=$('slcls'),jn=$('sljoin'),per='week',kind='p';
  cl.innerHTML='<option value="">— '+esc(X.cls)+' —</option>'+D.cl.map(function(c){return '<option>'+esc(c)+'</option>'}).join('')+'<option value="guest">'+esc(X.guest)+'</option>';
  nm.value=st.me.n;cl.value=st.me.c;jn.checked=!!st.me.on;
  function meTxt(){var on=st.me.on&&st.me.n.length>=2&&st.me.c;$('slme').textContent=on?X.on.replace('{n}',st.me.n+(st.me.c==='guest'?'':' · '+st.me.c)):X.off_note;$('slform').hidden=!jn.checked}
  function keep(){st.me.n=nm.value.trim().replace(/\s+/g,' ').slice(0,40);st.me.c=cl.value;if(jn.checked&&(st.me.n.length<2||!st.me.c)){st.me.on=false;$('slmsg').textContent=X.need}else{st.me.on=jn.checked;$('slmsg').textContent=''}save();meTxt();board()}
  nm.onchange=keep;cl.onchange=keep;jn.onchange=function(){if(jn.checked&&(nm.value.trim().length<2||!cl.value)){$('slform').hidden=false;$('slmsg').textContent=X.need;(nm.value.trim().length<2?nm:cl).focus();st.me.on=false;save();return}keep()};
  function seg(id,cb){var w=$(id);w.onclick=function(e){var b=e.target.closest('button');if(!b)return;[].forEach.call(w.children,function(x){x.classList.toggle('on',x===b)});cb(b.dataset.v)}}
  seg('slper',function(v){per=v;board()});seg('slkind',function(v){kind=v;board()});
  function medal(k){return k<3?['🥇','🥈','🥉'][k]:k+1}
  function board(){var L=$('sllist');
    if(kind==='p')rpc('study_top',{p_period:per}).then(function(a){if(!a.length){L.innerHTML='<li class="slempty">'+esc(X.empty)+'</li>';return}
      L.innerHTML=a.map(function(r,k){var mine=st.me.on&&r.name.toLowerCase()===st.me.n.toLowerCase()&&r.cls===st.me.c;return '<li class="'+(k<3?'sl'+(k+1):'')+(mine?' slme':'')+'"><span class="sln">'+medal(k)+'</span><b>'+esc(r.name)+'</b><small>'+(r.cls==='guest'?'':esc(r.cls))+'</small><em>'+r.minutes+'<i> '+esc(X.min)+'</i></em></li>'}).join('')}).catch(function(){L.innerHTML='<li class="slempty">'+esc(X.offline)+'</li>'});
    else rpc('study_classes',{p_period:per}).then(function(a){if(!a.length){L.innerHTML='<li class="slempty">'+esc(X.empty)+'</li>';return}var mx=a[0].minutes||1;
      L.innerHTML=a.map(function(r,k){return '<li class="slc'+(k<3?' sl'+(k+1):'')+(st.me.c===r.cls?' slme':'')+'"><span class="sln">'+medal(k)+'</span><b>'+esc(r.cls)+'<small> · '+r.players+' '+esc(X.players)+'</small></b><div class="slbar"><i style="width:'+Math.round(100*r.minutes/mx)+'%"></i></div><em>'+r.minutes+'<i> '+esc(X.min)+'</i></em></li>'}).join('')}).catch(function(){L.innerHTML='<li class="slempty">'+esc(X.offline)+'</li>'})}
  meTxt();board();setInterval(function(){if(!document.hidden&&!(st.run&&st.run.p==null))board()},60000);
  markPre();stats();draw();setInterval(function(){if(st.run&&st.run.p==null)draw()},250);
})();
"""

def body(i, up, subjects, classes=(), sb=("", "")):
    t = {k: (v[i] if k != "dn" else list(v[i])) for k, v in UI.items() if k not in ("how", "ben", "tips", "w_p")}
    data = json.dumps({"t": t, "subj": [{"n": n[i], "c": c} for n, c in subjects], "p": PRESETS, "title": NAME[i], "cl": list(classes), "sb": list(sb), "lang": ("kaa", "en", "uz", "ru")[i]}, ensure_ascii=False)
    ring = '<svg viewBox="0 0 200 200" class="stsvg" aria-hidden="true"><circle cx="100" cy="100" r="90" class="strb"/><circle id="string" cx="100" cy="100" r="90" class="strf" transform="rotate(-90 100 100)"/></svg>'
    html = (f'<p class="lead2">{LEAD[i]}</p><div class="stwrap">'
            f'<div class="card stmain" id="stcard"><div class="stpre" id="stpre" role="group" aria-label="{UI["presets"][i]}"></div>'
            f'<div class="stringw">{ring}<div class="strt"><small id="stmode"></small><b id="sttime">25:00</b></div></div><div class="stcyc" id="stcyc" aria-live="polite"></div>'
            f'<label class="stl" for="stsubj">{UI["subj"][i]}</label><select id="stsubj"></select>'
            f'<div class="stbtns"><button type="button" class="btn p" id="stgo">{UI["start"][i]}</button><button type="button" class="btn s" id="streset" hidden>{UI["reset"][i]}</button><button type="button" class="btn s" id="stskip" hidden>{UI["skip"][i]}</button></div>'
            f'<label class="stwl"><input type="checkbox" id="stwake"> {UI["wake"][i]}</label><p class="stmsg" id="stmsg" role="status"></p><p class="note">{UI["tip"][i]}</p></div>'
            f'<div class="card ststats"><div class="sttiles"><div><b id="sttod">0</b><span>{UI["today"][i]} · {UI["min"][i]}</span></div><div><b id="stsess">0</b><span>{UI["sess"][i]}</span></div><div><b id="stst">0</b><span>{UI["streak"][i]} · {UI["days"][i]}</span></div></div>'
            f'<h3>{UI["week"][i]}</h3><div class="stbars" id="stbars"></div><h3>{UI["bysubj"][i]}</h3><ul class="stsubjs" id="stsubjs"></ul>'
            f'<button type="button" class="stclr" id="stclear">{UI["clear"][i]}</button></div></div>'
            f'<section class="card slboard" aria-labelledby="slh"><div class="slhead"><div><h2 id="slh">🏅 {UI["board"][i]}</h2><p class="note">{UI["board_p"][i]}</p></div>'
            f'<div class="sltabs" id="slkind"><button type="button" class="on" data-v="p">{UI["people"][i]}</button><button type="button" data-v="c">{UI["classes"][i]}</button></div>'
            f'<div class="sltabs" id="slper"><button type="button" data-v="day">{UI["pday"][i]}</button><button type="button" class="on" data-v="week">{UI["pweek"][i]}</button><button type="button" data-v="all">{UI["pall"][i]}</button></div></div>'
            f'<div class="sljoin"><label class="stwl"><input type="checkbox" id="sljoin"> <b>{UI["join"][i]}</b></label><span class="note" id="slme"></span>'
            f'<div class="slform" id="slform" hidden><label><span>{UI["name"][i]}</span><input id="slname" maxlength="40" autocomplete="nickname" placeholder="{UI["name_ph"][i]}"></label>'
            f'<label><span>{UI["cls"][i]}</span><select id="slcls"></select></label></div><p class="stmsg" id="slmsg" role="status"></p></div>'
            f'<ol class="sllist" id="sllist"><li class="slempty">…</li></ol></section>'
            f'<script id="stdata" type="application/json">{data}</script><script>{JS}</script>')
    guide = (f'<section class="card stguide"><h2>🍅 {UI["w_h"][i]}</h2><p>{UI["w_p"][i]}</p><div class="stgcols">'
             f'<div><h3>{UI["how_h"][i]}</h3><ol class="ststeps">' + "".join(f"<li>{x}</li>" for x in UI["how"][i]) + '</ol></div>'
             f'<div><h3>{UI["ben_h"][i]}</h3><ul class="stben">' + "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in UI["ben"][i]) + '</ul></div></div>'
             f'<h3>{UI["tips_h"][i]}</h3><ul class="sttips">' + "".join(f"<li>{x}</li>" for x in UI["tips"][i]) + '</ul></section>')
    return html.replace('<script id="stdata"', guide + '<script id="stdata"', 1)
