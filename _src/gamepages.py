# The quiz games (English words, flags & capitals, periodic table) and the Word of the day.
import json as _j
import quizkit as QK
import gamedata_words as GW
import gamedata_geo as GG
import gamedata_chem as GC
import gamedata_soz as GS

L = lambda a, b, c, d: (a, b, c, d)


def _hero(kick, h, p, grad):
    return f'<div class="mshero" style="background:{grad}"><span class="mskick">{kick}</span><h2>{h}</h2><p>{p}</p></div>'


# ---------------------------------------------------------------- English word sprint
WORDS = dict(sub="games/words/",
  name=L("Inglis sózleri sprinti", "English word sprint", "Ingliz so‘zlari sprinti", "Спринт английских слов"),
  desc=L("IELTS hám SAT sózleri: 60 sekundta sózdiń mánisin tez tap. Sózlik baylıǵıńdı oyın arqalı ósir.",
         "IELTS and SAT words: find the right meaning fast in 60 seconds. Grow your vocabulary while you play.",
         "IELTS va SAT so‘zlari: 60 soniyada so‘z ma’nosini tez top. Lug‘at boyligingni o‘yin orqali oshir.",
         "Слова IELTS и SAT: за 60 секунд находи правильное значение. Расширяй словарный запас играя."))
_WG = dict(id="words", modes=[
  ("words-ielts", L("IELTS · 100 sóz", "IELTS · 100 words", "IELTS · 100 so‘z", "IELTS · 100 слов"), L("IELTS", "IELTS", "IELTS", "IELTS"),
   L("Akademiyalıq sózler, B1–B2 dárejesi", "Academic words, level B1–B2", "Akademik so‘zlar, B1–B2 darajasi", "Академические слова, уровень B1–B2")),
  ("words-sat", L("SAT · 100 sóz", "SAT · 100 words", "SAT · 100 so‘z", "SAT · 100 слов"), L("SAT", "SAT", "SAT", "SAT"),
   L("Quramalı sózler, joqarı dáreje", "Advanced words, high level", "Murakkab so‘zlar, yuqori daraja", "Сложные слова, высокий уровень"))],
  share=L("Men Inglis sózleri sprintinde 60 sekundta {n} sózdi taptım ({m}). Sen she?", "I got {n} words right in 60 seconds in the English word sprint ({m}). Can you beat me?",
          "Men Ingliz so‘zlari sprintida 60 soniyada {n} ta so‘zni topdim ({m}). Sen-chi?", "Я угадал {n} слов за 60 секунд в Спринте английских слов ({m}). А ты?"))
_WJS = r"""
function gen(m,q){var Lw=m=='words-sat'?DATA.sat:DATA.ielts,x=P(Lw),o=opts(Lw,x,4,function(v){return DATA.near[v[0]]||v[0]}),a=o.indexOf(x);
 if(q%3==0)return{k:'r'+x[0],p:'<div class="qzh">'+DATA.l.which+'</div><div class="qzw" style="font-size:24px">'+E(x[1])+'</div>',o:o.map(function(v){return '<b>'+E(v[0])+'</b>'}),a:a,rq:E(x[1])};
 return{k:x[0],p:'<div class="qzw">'+E(x[0])+'</div><div class="qzh">'+DATA.l.mean+'</div>',o:o.map(function(v){return E(v[1])}),a:a,rq:'<b>'+E(x[0])+'</b>'}}
"""


def words_body(i, classes, sb, href):
    lbl = dict(mean=L("Mánisi qaysı?", "What does it mean?", "Ma’nosi qaysi?", "Что это значит?")[i],
               which=L("Qaysı sóz?", "Which word means…", "Qaysi so‘z?", "Какое слово значит…")[i])
    hero = _hero("🔤 " + L("Oyın · Inglis tili", "Game · English", "O‘yin · Ingliz tili", "Игра · Английский")[i],
                 L("Sózdiń mánisin 60 sekundta tap", "Find the meanings in 60 seconds", "Ma’nolarni 60 soniyada top", "Найди значения за 60 секунд")[i],
                 L("IELTS hám SAT ushın eń kerekli 200 sóz. Hár qáteden keyin durıs juwaptı kóresiń — oynap otırıp yadlaysań.",
                   "200 key words for IELTS and SAT. After every mistake you see the right answer — you learn while you play.",
                   "IELTS va SAT uchun eng kerakli 200 so‘z. Har xatodan keyin to‘g‘ri javobni ko‘rasan — o‘ynab turib yodlaysan.",
                   "200 ключевых слов для IELTS и SAT. После каждой ошибки видишь правильный ответ — учишь, играя.")[i],
                 "radial-gradient(circle at 85% 20%,rgba(56,189,248,.35),transparent 42%),linear-gradient(135deg,#0c4a6e,#0b5f78 50%,#1e1b4b)")
    how = (L("Qalay oynaladı?", "How to play", "Qanday o‘ynaladi?", "Как играть")[i], [
        L("Rejimdi tańla: IELTS yamasa SAT.", "Choose a mode: IELTS or SAT.", "Rejimni tanla: IELTS yoki SAT.", "Выбери режим: IELTS или SAT.")[i],
        L("Sóz shıǵadı — 4 juwaptan durıs mánisin bas. Geyde kerisinshe: mánisi berilip, sózdi tabasań.",
          "A word appears — tap the right meaning of 4. Sometimes it’s reversed: you get the meaning and find the word.",
          "So‘z chiqadi — 4 javobdan to‘g‘ri ma’nosini bos. Ba’zan teskari: ma’nosi berilib, so‘zni topasan.",
          "Появляется слово — выбери правильное значение из 4. Иногда наоборот: дано значение, найди слово.")[i],
        L("Kompyuterde 1–4 túymelerin basıwǵa boladı.", "On a computer you can press keys 1–4.", "Kompyuterda 1–4 tugmalarini bosish mumkin.", "На компьютере можно нажимать клавиши 1–4.")[i],
        L("Aqırında qátelerińdi qayta kórip shıǵıp, yadla.", "At the end, review your mistakes and learn them.", "Oxirida xatolaringni ko‘rib chiqib, yodla.", "В конце просмотри ошибки и выучи их.")[i]])
    data = dict(ielts=GW.IELTS, sat=GW.SAT, near={w: g[0] for g in GW.NEAR for w in g}, l=lbl)
    return QK.body(i, _WG, classes, sb, _WJS, data, hero, how, href("games/"))


# ---------------------------------------------------------------- Flags & capitals
FLAGS = dict(sub="games/flags/",
  name=L("Bayraqlar hám paytaxtlar", "Flags & capitals", "Bayroqlar va poytaxtlar", "Флаги и столицы"),
  desc=L("Dúnya mámleketleriniń bayraǵı hám paytaxtın 60 sekundta tap. 58 mámleket, reyting.",
         "Name the flags and capitals of the world in 60 seconds. 58 countries and a leaderboard.",
         "Dunyo davlatlarining bayrog‘i va poytaxtini 60 soniyada top. 58 davlat, reyting.",
         "Угадай флаги и столицы стран мира за 60 секунд. 58 стран и рейтинг."))
_FG = dict(id="flags", modes=[
  ("flags", L("Bayraqlar", "Flags", "Bayroqlar", "Флаги"), L("Bayraq", "Flags", "Bayroq", "Флаги"),
   L("Bayraqqa qarap mámleketti tap", "See the flag, name the country", "Bayroqqa qarab davlatni top", "Узнай страну по флагу")),
  ("capitals", L("Paytaxtlar", "Capitals", "Poytaxtlar", "Столицы"), L("Paytaxt", "Capitals", "Poytaxt", "Столицы"),
   L("Mámlekettiń paytaxtın tap", "Name the capital city", "Davlat poytaxtini top", "Назови столицу страны"))],
  share=L("Men «Bayraqlar hám paytaxtlar» oyınında 60 sekundta {n} durıs juwap berdim ({m}). Sen she?",
          "I got {n} right in 60 seconds in Flags & capitals ({m}). Can you beat me?",
          "Men «Bayroqlar va poytaxtlar» o‘yinida 60 soniyada {n} ta to‘g‘ri javob berdim ({m}). Sen-chi?",
          "Я дал {n} верных ответов за 60 секунд в игре «Флаги и столицы» ({m}). А ты?"))
_FJS = r"""
function fimg(c,cls){return '<img class="'+(cls||'qzflag')+'" src="https://flagcdn.com/w320/'+c+'.png" alt="" loading="eager" referrerpolicy="no-referrer">'}
(function(){DATA.c.forEach(function(x){var i=new Image();i.src='https://flagcdn.com/w320/'+x[0]+'.png'})})();
function gen(m,q){var x=P(DATA.c);
 if(m=='capitals'){var o=opts(DATA.c,x,4,function(v){return v[2]}),a=o.indexOf(x);
  return{k:x[0],p:fimg(x[0],'qzflag sm')+'<div class="qzw" style="font-size:28px">'+E(x[1])+'</div><div class="qzh">'+DATA.l.cap+'</div>',o:o.map(function(v){return E(v[2])}),a:a,rq:E(x[1])}}
 var o2=opts(DATA.c,x,4,function(v){return v[1]}),a2=o2.indexOf(x);
 return{k:x[0],p:fimg(x[0])+'<div class="qzh">'+DATA.l.which+'</div>',o:o2.map(function(v){return E(v[1])}),a:a2,rq:fimg(x[0],'qzrevflag')}}
"""


def flags_body(i, classes, sb, href):
    data = dict(c=[[c, n[i], k[i]] for c, n, k in GG.C],
                l=dict(which=L("Bul qaysı mámlekettiń bayraǵı?", "Which country’s flag is this?", "Bu qaysi davlatning bayrog‘i?", "Флаг какой страны?")[i],
                       cap=L("Paytaxtı qaysı qala?", "What is its capital?", "Poytaxti qaysi shahar?", "Какая столица?")[i]))
    hero = _hero("🌍 " + L("Oyın · Geografiya", "Game · Geography", "O‘yin · Geografiya", "Игра · География")[i],
                 L("Dúnyanı qanshelli jaqsı bilesiń?", "How well do you know the world?", "Dunyoni qanchalik yaxshi bilasan?", "Насколько хорошо ты знаешь мир?")[i],
                 L("58 mámlekettiń bayraǵı hám paytaxtı. Shet elde oqıwdı arzıw etseń — usınnan basla!",
                   "Flags and capitals of 58 countries. Dreaming of studying abroad? Start here!",
                   "58 davlatning bayrog‘i va poytaxti. Chet elda o‘qishni orzu qilsang — shu yerdan boshla!",
                   "Флаги и столицы 58 стран. Мечтаешь учиться за рубежом? Начни отсюда!")[i],
                 "radial-gradient(circle at 85% 20%,rgba(250,204,21,.35),transparent 42%),linear-gradient(135deg,#7c2d12,#b45309 50%,#0b5f78)")
    how = (L("Qalay oynaladı?", "How to play", "Qanday o‘ynaladi?", "Как играть")[i], [
        L("Rejimdi tańla: bayraqlar yamasa paytaxtlar.", "Choose a mode: flags or capitals.", "Rejimni tanla: bayroqlar yoki poytaxtlar.", "Выбери режим: флаги или столицы.")[i],
        L("4 juwaptıń ishinen durısın bas — 60 sekund ishinde mümkinshe kóp.", "Tap the right one of 4 answers — as many as you can in 60 seconds.",
          "4 javob ichidan to‘g‘risini bos — 60 soniya ichida iloji boricha ko‘p.", "Выбери верный из 4 ответов — как можно больше за 60 секунд.")[i],
        L("Qáte bolsa, durıs juwap jasıl reńde kórsetiledi.", "If you’re wrong, the right answer lights up green.", "Xato bo‘lsa, to‘g‘ri javob yashil rangda ko‘rsatiladi.", "При ошибке верный ответ подсвечивается зелёным.")[i]])
    return QK.body(i, _FG, classes, sb, _FJS, data, hero, how, href("games/"))


# ---------------------------------------------------------------- Periodic table
CHEM = dict(sub="games/elements/",
  name=L("Ximiyalıq elementler", "Periodic table quiz", "Kimyoviy elementlar", "Таблица Менделеева"),
  desc=L("Element belgisi hám atı: Mendeleev kestesin 60 sekundlıq oyın arqalı yadla.",
         "Element symbols and names: learn the periodic table with a 60-second game.",
         "Element belgisi va nomi: Mendeleyev jadvalini 60 soniyalik o‘yin orqali yodla.",
         "Символы и названия элементов: учи таблицу Менделеева в 60-секундной игре."))
_CG = dict(id="elements", modes=[
  ("el-name", L("Belgi → at", "Symbol → name", "Belgi → nom", "Символ → название"), L("Belgi → at", "Symbol → name", "Belgi → nom", "Символ → название"),
   L("Element belgisine qarap atın tap", "See the symbol, pick the name", "Belgiga qarab nomini top", "По символу найди название")),
  ("el-sym", L("At → belgi", "Name → symbol", "Nom → belgi", "Название → символ"), L("At → belgi", "Name → symbol", "Nom → belgi", "Название → символ"),
   L("Element atına qarap belgisin tap", "See the name, pick the symbol", "Nomiga qarab belgisini top", "По названию найди символ"))],
  share=L("Men «Ximiyalıq elementler» oyınında 60 sekundta {n} durıs juwap berdim ({m}). Sen she?",
          "I got {n} right in 60 seconds in the Periodic table quiz ({m}). Can you beat me?",
          "Men «Kimyoviy elementlar» o‘yinida 60 soniyada {n} ta to‘g‘ri javob berdim ({m}). Sen-chi?",
          "Я дал {n} верных ответов за 60 секунд в игре «Таблица Менделеева» ({m}). А ты?"))
_CJS = r"""
function tile(x){return '<div class="qzel el-'+x[3]+'"><small>'+x[0]+'</small><b>'+x[1]+'</b><i>'+DATA.k[x[3]]+'</i></div>'}
function gen(m,q){var pool=q<=8?DATA.e.filter(function(v){return v[0]<=20}):DATA.e,x=P(pool);
 if(m=='el-sym'){var o=opts(DATA.e,x,4,function(v){return v[1]}),a=o.indexOf(x);
  return{k:x[1],p:'<div class="qzw">'+E(x[2])+'</div><div class="qzh">'+DATA.l.sym+'</div>',o:o.map(function(v){return v[1]}),a:a,cls:'big',rq:E(x[2])}}
 var o2=opts(DATA.e,x,4,function(v){return v[2]}),a2=o2.indexOf(x);
 return{k:x[1],p:tile(x)+'<div class="qzh">'+DATA.l.name+'</div>',o:o2.map(function(v){return E(v[2])}),a:a2,rq:'<b>'+x[1]+'</b> ('+x[0]+')'}}
"""
_KIND = dict(nm=L("metall emes", "non-metal", "metallmas", "неметалл"), ng=L("inert gaz", "noble gas", "inert gaz", "благородный газ"),
             am=L("siltili metall", "alkali metal", "ishqoriy metall", "щелочной металл"), ae=L("siltili-jer metalı", "alkaline earth", "ishqoriy-yer metali", "щёлочноземельный"),
             tm=L("ótpeli metall", "transition metal", "o‘tish metali", "переходный металл"), pm=L("metall", "post-transition metal", "metall", "постпереходный металл"),
             ml=L("metalloid", "metalloid", "metalloid", "металлоид"), ha=L("galogen", "halogen", "galogen", "галоген"), ac=L("aktinoid", "actinide", "aktinoid", "актиноид"))


def chem_body(i, classes, sb, href):
    data = dict(e=[[n, s, nm[i], k] for n, s, nm, k in GC.E], k={k: v[i] for k, v in _KIND.items()},
                l=dict(name=L("Bul qaysı element?", "Which element is this?", "Bu qaysi element?", "Что это за элемент?")[i],
                       sym=L("Belgisi qaysı?", "What is its symbol?", "Belgisi qaysi?", "Какой у него символ?")[i]))
    hero = _hero("⚗️ " + L("Oyın · Ximiya", "Game · Chemistry", "O‘yin · Kimyo", "Игра · Химия")[i],
                 L("Mendeleev kestesin oynap yadla", "Learn the periodic table by playing", "Mendeleyev jadvalini o‘ynab yodla", "Учи таблицу Менделеева играя")[i],
                 L("46 element: alǵashqı 36 element hám altın, gúmis, sınap sıyaqlı belgili elementler. Reńler element túrin kórsetedi.",
                   "46 elements: the first 36 plus well-known ones like gold, silver and mercury. Colours show the element type.",
                   "46 element: dastlabki 36 ta va oltin, kumush, simob kabi mashhur elementlar. Ranglar element turini ko‘rsatadi.",
                   "46 элементов: первые 36 и известные — золото, серебро, ртуть. Цвет показывает тип элемента.")[i],
                 "radial-gradient(circle at 85% 20%,rgba(244,114,182,.35),transparent 42%),linear-gradient(135deg,#4c0519,#be123c 50%,#1e1b4b)")
    how = (L("Qalay oynaladı?", "How to play", "Qanday o‘ynaladi?", "Как играть")[i], [
        L("Rejimdi tańla: belgiden atqa yamasa attan belgige.", "Choose a mode: symbol to name, or name to symbol.", "Rejimni tanla: belgidan nomga yoki nomdan belgiga.", "Выбери режим: символ → название или название → символ.")[i],
        L("Alǵashqı sorawlar 1–20 elementlerden — soń qıyınlasadı.", "The first questions use elements 1–20 — then it gets harder.", "Dastlabki savollar 1–20 elementlardan — keyin qiyinlashadi.", "Первые вопросы — элементы 1–20, потом сложнее.")[i],
        L("Element kartochkasındaǵı san — onıń tártip nomeri.", "The number on the tile is the atomic number.", "Kartochkadagi son — uning tartib raqami.", "Число на карточке — порядковый номер.")[i]])
    return QK.body(i, _CG, classes, sb, _CJS, data, hero, how, href("games/"))


# ---------------------------------------------------------------- Word of the day (Karakalpak)
SOZ = dict(sub="games/soz/",
  name=L("Kúnlik sóz", "Word of the day", "Kunlik so‘z", "Слово дня"),
  desc=L("Qaraqalpaqsha 5 háripli sózdi 6 urınıwda tap. Hár kúni jańa sóz — nátiyjeńdi doslarıńa jiber.",
         "Guess the 5-letter Karakalpak word in 6 tries. A new word every day — share your result with friends.",
         "Qoraqalpoqcha 5 harfli so‘zni 6 urinishda top. Har kuni yangi so‘z — natijangni do‘stlaringga yubor.",
         "Угадай каракалпакское слово из 5 букв за 6 попыток. Каждый день новое слово — делись результатом."))
_ST = {
 "kick": L("Oyın · Qaraqalpaq tili", "Game · Karakalpak", "O‘yin · Qoraqalpoq tili", "Игра · Каракалпакский"),
 "h": L("Búgingi sózdi tap!", "Guess today’s word!", "Bugungi so‘zni top!", "Угадай слово дня!"),
 "p": L("5 háripli qaraqalpaqsha sóz, 6 urınıw. Hár kúni hámme ushın birdey sóz — doslarıń menen jarıs!",
        "A 5-letter Karakalpak word, 6 tries. Everyone gets the same word each day — compete with your friends!",
        "5 harfli qoraqalpoqcha so‘z, 6 urinish. Har kuni hamma uchun bir xil so‘z — do‘stlaring bilan bellash!",
        "Каракалпакское слово из 5 букв, 6 попыток. Каждый день у всех одно слово — соревнуйся с друзьями!"),
 "daily": L("Kúnlik", "Daily", "Kunlik", "Дневное"), "practice": L("Mashq", "Practice", "Mashq", "Тренировка"),
 "short": L("5 hárip kerek", "Need 5 letters", "5 harf kerak", "Нужно 5 букв"),
 "win": L("Ájayıp! Sóz tabıldı!", "Brilliant! You got it!", "Ajoyib! So‘z topildi!", "Отлично! Слово найдено!"),
 "lose": L("Bul ret bolmadı. Sóz:", "Not this time. The word was:", "Bu safar bo‘lmadi. So‘z:", "В этот раз не вышло. Слово:"),
 "mean": L("Mánisi", "Meaning", "Ma’nosi", "Значение"),
 "next": L("Keyingi sóz:", "Next word in:", "Keyingi so‘z:", "Следующее слово через:"),
 "share": L("Nátiyjeni jiberiw", "Share result", "Natijani yuborish", "Поделиться"),
 "copied": L("Kóshirildi!", "Copied!", "Nusxa olindi!", "Скопировано!"),
 "more": L("Mashq ushın jańa sóz", "New practice word", "Mashq uchun yangi so‘z", "Новое слово для тренировки"),
 "stats": L("Statistika", "Statistics", "Statistika", "Статистика"),
 "played": L("Oynaldı", "Played", "O‘ynaldi", "Сыграно"), "winp": L("Jeńis %", "Win %", "G‘alaba %", "Побед %"),
 "streak": L("Qatar", "Streak", "Ketma-ket", "Серия"), "maxs": L("Eń uzın", "Best", "Eng uzun", "Лучшая"),
 "dist": L("Neshinshi urınıwda", "Guess distribution", "Nechanchi urinishda", "Распределение попыток"),
 "how": L("Qalay oynaladı?", "How to play", "Qanday o‘ynaladi?", "Как играть"),
 "r1": L("5 háripli sóz jaz hám ↵ bas.", "Type a 5-letter word and press ↵.", "5 harfli so‘z yoz va ↵ bos.", "Введи слово из 5 букв и нажми ↵."),
 "r2": L("🟩 jasıl — hárip durıs hám óz ornında.", "🟩 green — right letter, right place.", "🟩 yashil — harf to‘g‘ri va o‘z joyida.", "🟩 зелёный — буква на своём месте."),
 "r3": L("🟨 sarı — hárip sózde bar, biraq basqa orında.", "🟨 yellow — the letter is in the word, but elsewhere.", "🟨 sariq — harf so‘zda bor, lekin boshqa joyda.", "🟨 жёлтый — буква есть, но в другом месте."),
 "r4": L("⬜ sur — bul hárip sózde joq.", "⬜ grey — the letter is not in the word.", "⬜ kulrang — bu harf so‘zda yo‘q.", "⬜ серый — этой буквы в слове нет."),
 "r5": L("Ádebiy qaraqalpaq álipbesi: á, ó, ú, ı, ǵ, ń háripleri bar. «sh» — eki hárip (s + h).",
         "Karakalpak Latin letters á, ó, ú, ı, ǵ, ń are on the keyboard. “sh” counts as two letters (s + h).",
         "Qoraqalpoq lotin alifbosidagi á, ó, ú, ı, ǵ, ń harflari klaviaturada bor. «sh» — ikki harf (s + h).",
         "Буквы каракалпакской латиницы á, ó, ú, ı, ǵ, ń есть на клавиатуре. «sh» — это две буквы (s + h)."),
 "back": L("Barlıq oyınlar", "All games", "Barcha o‘yinlar", "Все игры"),
}

_SJS = r"""<script>(function(){
var T=__T__,W=__W__,LI=__LI__;
function $(x){return document.getElementById(x)}
function ls(k,v){try{if(v===undefined)return JSON.parse(localStorage.getItem(k)||'null');localStorage.setItem(k,JSON.stringify(v))}catch(e){return null}}
/* same word for everyone each day (school time); order is a fixed shuffle */
function dayNum(){var d=new Date(Date.now()+5*3600e3);return Math.floor(Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate())/864e5)}
var ORD=(function(){var a=W.map(function(_,i){return i}),s=20261205;for(var i=a.length-1;i>0;i--){s=(s*1103515245+12345)%2147483648;var j=s%(i+1),t=a[i];a[i]=a[j];a[j]=t}return a})();
var START=Math.floor(Date.UTC(2026,11,5)/864e5);
function dailyIdx(){return ORD[((dayNum()-START)%W.length+W.length)%W.length]}
var mode='daily',ans,today=0,row=0,cur='',done=false,rows=[],stat=ls('soz:stat')||{p:0,w:0,s:0,m:0,d:[0,0,0,0,0,0],last:-1};
var KB=[['q','w','e','r','t','y','u','i','o','p'],['a','s','d','f','g','h','j','k','l','ı'],['á','ó','ú','ǵ','ń','z','x','c','v','b'],['↵','n','m','⌫']];
function letters(w){return Array.from(w)}
function build(){var g=$('szGrid');g.innerHTML='';for(var r=0;r<6;r++){var d=document.createElement('div');d.className='szrow';for(var c=0;c<5;c++){var t=document.createElement('div');t.className='sztile';d.appendChild(t)}g.appendChild(d)}
 var k=$('szKb');k.innerHTML=KB.map(function(r){return '<div class="szkr">'+r.map(function(x){return '<button type="button" data-k="'+x+'" class="'+(x=='↵'||x=='⌫'?'wide':'')+'">'+x+'</button>'}).join('')+'</div>'}).join('')}
function paintRow(r,w,res){var ts=$('szGrid').children[r].children,l=letters(w);for(var c=0;c<5;c++){ts[c].textContent=l[c]||'';ts[c].className='sztile'+(l[c]?' fill':'')+(res?' '+res[c]:'');if(res)ts[c].style.animationDelay=(c*.12)+'s'}}
function score(g,a){var gl=letters(g),al=letters(a),res=['b','b','b','b','b'],cnt={};
 for(var i=0;i<5;i++){if(gl[i]==al[i])res[i]='g';else cnt[al[i]]=(cnt[al[i]]||0)+1}
 for(i=0;i<5;i++){if(res[i]!='g'&&cnt[gl[i]]){res[i]='y';cnt[gl[i]]--}}return res}
function keyColors(){var best={};rows.forEach(function(x){var l=letters(x[0]);for(var i=0;i<5;i++){var c=x[1][i],o=best[l[i]];if(c=='g'||(c=='y'&&o!='g')||(!o))best[l[i]]=c}});
 document.querySelectorAll('#szKb button').forEach(function(b){var c=best[b.dataset.k];b.className=(b.classList.contains('wide')?'wide ':'')+(c?'k'+c:'')})}
function toast(m){var t=$('szToast');t.textContent=m;t.classList.add('on');clearTimeout(toast.t);toast.t=setTimeout(function(){t.classList.remove('on')},1600)}
function start(m){mode=m;document.querySelectorAll('#szMode button').forEach(function(b){b.classList.toggle('on',b.dataset.m==m)});
 build();row=0;cur='';done=false;rows=[];$('szEnd').hidden=true;
 if(m=='daily'){today=dayNum();ans=W[dailyIdx()];var sv=ls('soz:day');if(sv&&sv.d==dayNum()){rows=sv.rows;rows.forEach(function(x,r){paintRow(r,x[0],x[1])});row=rows.length;keyColors();if(sv.done){done=true;end(sv.win,true)}}}
 else{ans=W[Math.floor(Math.random()*W.length)]}}
function save(win){if(mode!='daily')return;ls('soz:day',{d:dayNum(),rows:rows,done:done,win:win})}
function submit(){if(done)return;if(mode=='daily'&&dayNum()!=today)return start('daily');var l=letters(cur);if(l.length<5){toast(T.short);var rw=$('szGrid').children[row];rw.classList.remove('shake');void rw.offsetWidth;rw.classList.add('shake');return}
 var res=score(cur,ans[0]);rows.push([cur,res]);paintRow(row,cur,res);row++;var win=res.join('')=='ggggg';cur='';
 setTimeout(keyColors,600);if(win||row==6){done=true;if(mode=='daily'){var dn=dayNum();if(stat.last!=dn){stat.p++;if(win){stat.w++;stat.d[row-1]++;stat.s=(stat.last==dn-1?stat.s:0)+1;if(stat.s>stat.m)stat.m=stat.s}else stat.s=0;stat.last=win?dn:-1;ls('soz:stat',stat)}}
  var w0=ans;setTimeout(function(){if(done&&ans===w0)end(win)},5*120+500)}save(win)}
function end(win,silent){var e=$('szEnd');e.hidden=false;$('szRes').innerHTML=(win?'🎉 '+T.win:'😔 '+T.lose+' <b>'+ans[0].toUpperCase()+'</b>');
 $('szMean').innerHTML='📖 <b>'+ans[0]+'</b> — '+ans[LI];$('szShare').hidden=mode!='daily';$('szNext').hidden=mode!='daily';
 var p=stat.p||0;$('szStats').innerHTML='<div><b>'+p+'</b><span>'+T.played+'</span></div><div><b>'+(p?Math.round(100*stat.w/p):0)+'</b><span>'+T.winp+'</span></div><div><b>'+stat.s+'</b><span>'+T.streak+'</span></div><div><b>'+stat.m+'</b><span>'+T.maxs+'</span></div>';
 var mx=Math.max.apply(null,stat.d)||1;$('szDist').innerHTML=stat.d.map(function(v,k){return '<div class="szd"><span>'+(k+1)+'</span><i style="width:'+Math.max(8,100*v/mx)+'%"'+(win&&mode=='daily'&&rows.length==k+1?' class="me"':'')+'>'+v+'</i></div>'}).join('');
 if(!silent)e.scrollIntoView({behavior:'smooth',block:'nearest'})}
function key(k){if(done)return;if(k=='↵')return submit();if(k=='⌫'){var l=letters(cur);l.pop();cur=l.join('')}else{if(letters(cur).length>=5)return;cur+=k}paintRow(row,cur)}
$('szKb').addEventListener('click',function(e){var b=e.target.closest('button');if(b)key(b.dataset.k)});
document.addEventListener('keydown',function(e){if(e.ctrlKey||e.metaKey||e.altKey)return;var k=e.key;if(k=='Enter')k='↵';else if(k=='Backspace')k='⌫';else k=k.toLowerCase();
 if(k=='↵'||k=='⌫'||/^[a-záóúıǵńi]$/.test(k)){var ae=document.activeElement;if(ae&&/INPUT|TEXTAREA|SELECT/.test(ae.tagName))return;
 /* Enter on a focused link or button must still press it (menu, share) */
 if(k=='↵'&&ae&&/^(A|BUTTON|SUMMARY)$/.test(ae.tagName)&&(done||!ae.closest('.szgame')))return;e.preventDefault();key(k)}});
$('szMode').addEventListener('click',function(e){var b=e.target.closest('button');if(b)start(b.dataset.m)});
$('szMore').onclick=function(){start('practice')};
$('szShare').onclick=function(){var n=dayNum()-START+1,tx='Kúnlik sóz #'+n+' '+(rows.length&&rows[rows.length-1][1].join('')=='ggggg'?rows.length:'X')+'/6\n'+rows.map(function(x){return x[1].map(function(c){return c=='g'?'🟩':c=='y'?'🟨':'⬜'}).join('')}).join('\n'),u=location.href.split('#')[0];
 if(navigator.share)navigator.share({text:tx+'\n',url:u}).catch(function(){});else if(navigator.clipboard)navigator.clipboard.writeText(tx+'\n'+u).then(function(){toast(T.copied)})};
setInterval(function(){var d=new Date(Date.now()+5*3600e3),s=86400-(d.getUTCHours()*3600+d.getUTCMinutes()*60+d.getUTCSeconds()),h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;
 $('szNext').textContent='⏳ '+T.next+' '+h+':'+(m<10?'0':'')+m+':'+(x<10?'0':'')+x;if(mode=='daily'&&dayNum()!=today)start('daily')},1000);
start('daily');
})();</script>"""


def soz_body(i, href):
    t = {k: v[i] for k, v in _ST.items()}
    hero = _hero("🟩 " + t["kick"], t["h"], t["p"], "radial-gradient(circle at 85% 20%,rgba(250,204,21,.35),transparent 42%),linear-gradient(135deg,#14532d,#15803d 50%,#0b5f78)")
    game = (f'<section class="szgame"><div class="mstabs szmode" id="szMode"><button type="button" data-m="daily" class="on">📅 {t["daily"]}</button><button type="button" data-m="practice">🎯 {t["practice"]}</button></div>'
            f'<div class="szgrid" id="szGrid" aria-live="polite"></div><div class="sztoast" id="szToast" role="status"></div>'
            f'<div class="szend" id="szEnd" hidden><p class="szres" id="szRes"></p><p class="szmean" id="szMean"></p>'
            f'<p class="btns"><button type="button" class="btn p" id="szShare">📣 {t["share"]}</button><button type="button" class="btn s" id="szMore">🎯 {t["more"]}</button></p><p class="sznext" id="szNext"></p>'
            f'<h3>{t["stats"]}</h3><div class="szstats" id="szStats"></div><h3>{t["dist"]}</h3><div class="szdist" id="szDist"></div></div>'
            f'<div class="szkb" id="szKb"></div></section>')
    how = (f'<section class="mshow szhow"><h2>{t["how"]}</h2><ol>' + "".join(f"<li>{t['r' + str(n)]}</li>" for n in range(1, 6))
           + f'</ol><p class="gmback"><a href="{href("games/")}">← {t["back"]}</a></p></section>')
    js = (_SJS.replace("__T__", _j.dumps(t, ensure_ascii=False)).replace("__W__", _j.dumps([list(w) for w in GS.W], ensure_ascii=False))
          .replace("__LI__", str(i if i else 1)))
    return hero + f'<div class="szwrap">{game}{how}</div>' + js


CSS = """
.szwrap{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.8fr);gap:20px;margin:20px 0;align-items:start}
.szgame{background:var(--card);border:1px solid var(--line);border-radius:24px;padding:20px;position:relative}
.szmode{justify-content:center;margin-bottom:14px}
.szgrid{display:grid;grid-template-rows:repeat(6,1fr);gap:6px;width:min(330px,100%);margin:0 auto}
.szrow{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}.szrow.shake{animation:msshake .3s}
.sztile{aspect-ratio:1;border:2px solid var(--line);border-radius:10px;display:grid;place-items:center;font:800 28px/1 Inter Tight,Inter,sans-serif;text-transform:uppercase;color:var(--ink);user-select:none}
.sztile.fill{border-color:color-mix(in srgb,var(--ink) 45%,var(--line));animation:szpop .1s}
.sztile.g,.sztile.y,.sztile.b{color:#fff;border-color:transparent;animation:szflip .5s both}.sztile.g{background:#16a34a}.sztile.y{background:#d97706}.sztile.b{background:#6b7280}
@keyframes szpop{50%{transform:scale(1.08)}}@keyframes szflip{0%{transform:rotateX(0)}50%{transform:rotateX(90deg)}100%{transform:rotateX(0)}}
.szkb{margin-top:16px;display:flex;flex-direction:column;gap:6px}.szkr{display:flex;gap:5px;justify-content:center}
.szkb button{flex:1;max-width:44px;height:52px;border:0;border-radius:8px;background:color-mix(in srgb,var(--ink) 10%,var(--card));color:var(--ink);font:700 17px/1 Inter,sans-serif;cursor:pointer;touch-action:manipulation;padding:0}
.szkb button.wide{max-width:76px;flex:1.6;font-size:20px}.szkb button.kg{background:#16a34a;color:#fff}.szkb button.ky{background:#d97706;color:#fff}.szkb button.kb{background:#6b7280;color:#fff;opacity:.75}
.sztoast{position:absolute;left:50%;top:70px;transform:translate(-50%,-10px);background:var(--ink);color:var(--card);padding:9px 16px;border-radius:10px;font-weight:700;opacity:0;pointer-events:none;transition:.2s;z-index:3}
.sztoast.on{opacity:1;transform:translate(-50%,0)}
.szend{text-align:center;margin-top:16px;padding-top:14px;border-top:1px dashed var(--line)}.szres{font-size:19px;font-weight:700;margin:0 0 6px}.szmean{color:var(--soft);margin:0 0 10px}
.szend .btns{justify-content:center}.sznext{color:var(--soft);font-weight:600;font-variant-numeric:tabular-nums}.szend h3{font-size:15px;margin:14px 0 8px}
.szstats{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}.szstats div{background:color-mix(in srgb,#15803d 8%,transparent);border-radius:12px;padding:8px 4px}
.szstats b{display:block;font:800 22px/1.2 Inter Tight,Inter,sans-serif}.szstats span{font-size:11.5px;color:var(--soft);font-weight:600}
.szdist{display:flex;flex-direction:column;gap:4px;max-width:320px;margin:0 auto}.szd{display:flex;gap:6px;align-items:center;font-weight:700;font-size:13px}
.szd i{font-style:normal;background:#6b7280;color:#fff;padding:3px 7px;border-radius:5px;text-align:right;min-width:22px}.szd i.me{background:#16a34a}
.szhow ol{line-height:1.8}
.qzq .qzflag.sm{width:110px}.qzrevflag{width:44px;height:30px;object-fit:cover;border-radius:4px;vertical-align:middle;border:1px solid var(--line)}
@media(max-width:860px){.szwrap{grid-template-columns:1fr}}
@media(max-width:420px){.szgame{padding:14px 8px}.szgrid{width:min(270px,100%);gap:5px}.szrow{gap:5px}.szkb button{height:46px;font-size:15px}.szkr{gap:4px}.sztile{font-size:22px}}
"""
