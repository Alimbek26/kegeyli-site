# Reviews of the school (reviews/) and the block on the home page under the map (id #reviews-home). Prefix `rvw-`, own <style> + script.
# The empty outlined stars are only a drawing: gold stars mean a real rating, so never fill them for decoration.
# It replaced the "Rate us on Google" card on 26 Dec 2026: Google has switched reviews off for schools that teach children of 6-18.
# Everything is read and sent in the browser: rv_public() / rv_add() (portal/sql/204-reviews.sql). An administrator checks each review in
# the portal (portal/reviews.html) before it appears.
#   · The page says how we check (T["rules"]): only spam, insults, private details, "not about the school" and doubles are left out, never
#     criticism. The same fixed list is in the database (rv_desk, action hide): keep the promise and the list the same.
#   · Never ask for five stars, never offer anything for a review, never write a review ourselves. No star markup for Google (schema.org
#     AggregateRating): Google does not allow it for reviews an organisation shows about itself.
#   · Home page: the invitation is always there. Reviews an administrator chose in the portal (sql/213, `home` in the answer, three at most) appear
#     at once, under the words T["picked"]; nobody chosen → the three NEWEST from MIN published reviews on. The rating always counts EVERY
#     published review and appears from MIN on: never count only the chosen ones.
import html as _html, json, datetime as _dt

L = lambda a, b, c, d: (a, b, c, d)
e = _html.escape
SUB = "reviews/"
MIN = 3
NAME = L("Mektep haqqında pikirler", "Reviews of our school", "Maktab haqida fikrlar", "Отзывы о школе")
DESC = L("Ata-analar, oqıwshılar hám pitkeriwshilerdiń Kegeyli rayonı qánigelestirilgen mektebi haqqındaǵı pikirleri. Siz de óz pikirińizdi jazıń.",
         "What parents, students and graduates say about Kegeyli District Specialized School. You can write your own review too.",
         "Ota-onalar, o‘quvchilar va bitiruvchilarning Kegeyli tumani ixtisoslashtirilgan maktabi haqidagi fikrlari. Siz ham o‘z fikringizni yozing.",
         "Что говорят о Кегейлийской районной специализированной школе родители, ученики и выпускники. Напишите и свой отзыв.")
T = {
 "lead": L("Ata-analar, oqıwshılar hám pitkeriwshiler mektebimiz haqqında ne aytadı. Hár bir shın pikir bizge jaqsılanıwǵa járdem beredi.",
           "What parents, students and graduates say about us. Every honest opinion helps us get better.",
           "Ota-onalar, o‘quvchilar va bitiruvchilar maktabimiz haqida nima deydi. Har bir samimiy fikr yaxshilanishimizga yordam beradi.",
           "Что говорят о нас родители, ученики и выпускники. Каждое честное мнение помогает нам становиться лучше."),
 "write": L("Pikir jazıw", "Write a review", "Fikr yozish", "Написать отзыв"),
 "picked": L("Mektep tańlaǵan pikirler", "Reviews chosen by the school", "Maktab tanlagan fikrlar", "Отзывы, выбранные школой"),
 "all": L("Barlıq pikirler", "All reviews", "Barcha fikrlar", "Все отзывы"),
 "hh": L("Mektebimiz haqqında pikirińiz qanday?", "What do you think of our school?", "Maktabimiz haqida fikringiz qanday?", "Что вы думаете о нашей школе?"),
 "hp": L("Ne unaydı, neni jaqsılaw kerek? Eki minut waqtıńız jetedi, akkaunt kerek emes.",
         "What do you like, and what could we do better? It takes two minutes and you need no account.",
         "Nima yoqadi, nimani yaxshilash kerak? Ikki daqiqa vaqtingiz yetadi, hisob kerak emas.",
         "Что вам нравится, а что стоит улучшить? Это займёт две минуты, аккаунт не нужен."),
 "of": L("{n} pikir", "{n} reviews", "{n} ta fikr", "Отзывов: {n}"),
 "out": L("5 ten {a}", "{a} out of 5", "5 dan {a}", "{a} из 5"),
 "every": L("Hámmesi", "Everyone", "Hammasi", "Все"),
 "none": L("Bul toparda ele pikir joq.", "No reviews from this group yet.", "Bu guruhda hali fikr yo‘q.", "В этой группе отзывов пока нет."),
 "first": L("Ele pikir joq. Birinshi bolıp jazıń!", "No reviews yet. Be the first to write one!", "Hali fikr yo‘q. Birinchi bo‘lib yozing!", "Отзывов пока нет. Напишите первый!"),
 "fail": L("Pikirler júklenbedi. Internetti tekserip, betti jańalań.", "The reviews did not load. Check your internet and reload the page.", "Fikrlar yuklanmadi. Internetni tekshirib, sahifani yangilang.", "Отзывы не загрузились. Проверьте интернет и обновите страницу."),
 "more": L("Jáne kórsetiw", "Show more", "Yana ko‘rsatish", "Показать ещё"),
 "reply": L("Mektep juwabı", "Reply from the school", "Maktab javobi", "Ответ школы"),
 "form": L("Pikirińizdi jazıń", "Write your review", "Fikringizni yozing", "Напишите отзыв"),
 "q1": L("Bahańız", "Your rating", "Bahoyingiz", "Ваша оценка"),
 "q2": L("Siz kimsiz?", "Who are you?", "Siz kimsiz?", "Кто вы?"),
 "q3": L("Atıńız", "Your name", "Ismingiz", "Ваше имя"),
 "q3s": L("Tek atıńız, familiyasız", "First name only, no surname", "Faqat ismingiz, familiyasiz", "Только имя, без фамилии"),
 "q4": L("Klasıńız", "Your grade", "Sinfingiz", "Ваш класс"),
 "q5": L("Pitkergen jılıńız", "Year you graduated", "Bitirgan yilingiz", "Год выпуска"),
 "opt": L("májbúriy emes", "optional", "majburiy emas", "необязательно"),
 "q6": L("Pikirińiz", "Your review", "Fikringiz", "Ваш отзыв"),
 "ph": L("Mısalı: sabaqlar, muǵallimler, dógerekler, mektep ortalıǵı…", "For example: lessons, teachers, clubs, the atmosphere…", "Masalan: darslar, o‘qituvchilar, to‘garaklar, maktab muhiti…", "Например: уроки, учителя, кружки, атмосфера…"),
 "send": L("Jiberiw", "Send", "Yuborish", "Отправить"),
 "wait": L("Jiberilmekte…", "Sending…", "Yuborilmoqda…", "Отправляем…"),
 "ty": L("Raxmet!", "Thank you!", "Rahmat!", "Спасибо!"),
 "typ": L("Pikirińiz bizge keldi. Administrator tekseredi, soń ol usı bette kórinedi.", "We have your review. An administrator will check it, and then it will appear on this page.", "Fikringiz bizga keldi. Administrator tekshiradi, so‘ng u shu sahifada ko‘rinadi.", "Мы получили ваш отзыв. Администратор проверит его, и он появится на этой странице."),
 "rulh": L("Pikirler qalay tekseriledi", "How reviews are checked", "Fikrlar qanday tekshiriladi", "Как проверяются отзывы"),
 "rules": L("Hár bir pikirdi shıǵarmastan aldın administrator oqıydı. Tek spam, haqaret, jeke maǵlıwmat, mektepke baylanıslı emes hám qaytalanǵan jazbalar shıǵarılmaydı. Sın pikir jasırılmaydı.",
            "An administrator reads each review before it is published. We leave out only spam, insults, private details, posts that are not about the school, and repeats. We do not hide criticism.",
            "Har bir fikrni chiqarishdan oldin administrator o‘qiydi. Faqat spam, haqorat, shaxsiy ma’lumot, maktabga aloqasi yo‘q va takroriy yozuvlar chiqarilmaydi. Tanqidiy fikr yashirilmaydi.",
            "Перед публикацией каждый отзыв читает администратор. Мы не публикуем только спам, оскорбления, личные данные, записи не о школе и повторы. Критику мы не скрываем."),
 "priv": L("Atıńız, bahańız hám pikirińiz saytta hámmege kórinedi. Telefon nomerin hám basqalardıń atın jazbań. Óshiriw ushın: ixm013@piima.uz",
           "Your name, rating and review will be visible to everyone. Do not write phone numbers or other people’s names. To have it removed: ixm013@piima.uz",
           "Ismingiz, bahoyingiz va fikringiz saytda hammaga ko‘rinadi. Telefon raqami va boshqalarning ismini yozmang. O‘chirish uchun: ixm013@piima.uz",
           "Ваше имя, оценка и отзыв будут видны всем. Не пишите номера телефонов и имена других людей. Чтобы удалить отзыв: ixm013@piima.uz"),
 "new": L("Jańa pikir jazıw", "Write another one", "Yana fikr yozish", "Написать ещё один"),
}
STARS = L(("Júdá jaman", "Jaman", "Ortasha", "Jaqsı", "Júdá jaqsı"), ("Very poor", "Poor", "Fair", "Good", "Very good"),
          ("Juda yomon", "Yomon", "O‘rtacha", "Yaxshi", "Juda yaxshi"), ("Очень плохо", "Плохо", "Средне", "Хорошо", "Очень хорошо"))
KINDS = {"parent": L("Ata-ana", "Parent", "Ota-ona", "Родитель"), "student": L("Oqıwshı", "Student", "O‘quvchi", "Ученик(ца)"),
         "graduate": L("Pitkeriwshi", "Graduate", "Bitiruvchi", "Выпускник(ца)"), "guest": L("Qonaq", "Visitor", "Mehmon", "Гость")}
GROUPS = {"parent": L("Ata-analar", "Parents", "Ota-onalar", "Родители"), "student": L("Oqıwshılar", "Students", "O‘quvchilar", "Ученики"),
          "graduate": L("Pitkeriwshiler", "Graduates", "Bitiruvchilar", "Выпускники"), "guest": L("Qonaqlar", "Visitors", "Mehmonlar", "Гости")}
WHO = {"student": L("{d}-klass oqıwshısı", "Student, grade {d}", "{d}-sinf o‘quvchisi", "Ученик(ца), {d} класс"),
       "graduate": L("{d}-jılǵı pitkeriwshi", "Graduate of {d}", "{d}-yil bitiruvchisi", "Выпуск {d} года")}
ERR = {
 "stars": L("Juldızlardı tańlań.", "Choose the stars.", "Yulduzlarni tanlang.", "Выберите количество звёзд."),
 "kind": L("Kim ekenińizdi tańlań.", "Choose who you are.", "Kim ekaningizni tanlang.", "Укажите, кто вы."),
 "name": L("Atıńızdı jazıń.", "Write your name.", "Ismingizni yozing.", "Напишите имя."),
 "first": L("Tek atıńızdı jazıń, familiyasız: bir sóz.", "Write only your first name, without the surname: one word.", "Faqat ismingizni yozing, familiyasiz: bitta so‘z.", "Напишите только имя, без фамилии: одно слово."),
 "grade": L("Klasıńızdı tańlań.", "Choose your grade.", "Sinfingizni tanlang.", "Выберите класс."),
 "short": L("Azmaz kóbirek jazıń: keminde 10 hárip.", "Write a little more: at least 10 letters.", "Biroz ko‘proq yozing: kamida 10 ta harf.", "Напишите чуть подробнее: не меньше 10 букв."),
 "long": L("Pikir uzın: 1000 belgige shekem.", "Too long: 1,000 characters at most.", "Fikr uzun: 1000 belgigacha.", "Слишком длинно: не больше 1000 знаков."),
 "phone": L("Telefon nomerin alıp taslań.", "Please take out the phone number.", "Telefon raqamini olib tashlang.", "Уберите номер телефона."),
 "links": L("Siltemelerdi alıp taslań.", "Please take out the links.", "Havolalarni olib tashlang.", "Уберите ссылки."),
 "polite": L("Ádepli sózler menen jazıń.", "Please use polite words.", "Odobli so‘zlar bilan yozing.", "Пожалуйста, без грубых слов."),
 "limit": L("Búgin bul qurılmadan jeterli pikir keldi. Erteń qayta urınıń.", "Enough reviews have come from here today. Please try again tomorrow.", "Bugun bu qurilmadan yetarli fikr keldi. Ertaga qayta urining.", "На сегодня отзывов достаточно. Попробуйте завтра."),
 "form": L("Jiberilmedi. Internetti tekserip, qayta basıń: jazǵanıńız óshpeydi.", "It was not sent. Check your internet and press again: your text stays here.", "Yuborilmadi. Internetni tekshirib, qayta bosing: yozganingiz o‘chmaydi.", "Не отправилось. Проверьте интернет и нажмите ещё раз: текст сохранится."),
}
STAR = "M12 2.6l2.9 5.9 6.5.95-4.7 4.6 1.1 6.45L12 17.45 6.2 20.5l1.1-6.45-4.700-4.600 6.500-.95z"


def _five(cls="rvw-st"):
    return f'<span class="{cls}" aria-hidden="true">' + f'<svg viewBox="0 0 24 24"><path d="{STAR}"/></svg>' * 5 + "</span>"


def _cfg(i, sb, n):
    lang = ("kaa", "en", "uz", "ru")[i]
    t = {k: T[k][i] for k in ("of", "out", "none", "first", "fail", "reply", "wait", "send", "every", "picked")}
    d = {"sb": sb[0], "k": sb[1], "lang": lang, "n": n, "min": MIN, "t": t, "who": {k: v[i] for k, v in WHO.items()}, "kinds": {k: v[i] for k, v in KINDS.items()},
         "err": {k: v[i] for k, v in ERR.items()}, "stars": STARS[i], "star": STAR}
    return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")


# shared by both places: reading, dates, one card. Text from people reaches the page only through esc().
JS = r"""function RVW(C){var esc=function(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return'&#'+c.charCodeAt(0)+';'})};
var dec=function(a){a=Number(a).toFixed(1);return C.lang==='en'?a:a.replace('.',',')},fill=function(s,o){return s.replace(/\{(\w)\}/g,function(_,k){return o[k]})};
return{esc:esc,dec:dec,fill:fill,
rpc:function(f,b){return fetch(C.sb+'/rest/v1/rpc/'+f,{method:'POST',headers:{apikey:C.k,Authorization:'Bearer '+C.k,'Content-Type':'application/json'},body:JSON.stringify(b)}).then(function(r){if(!r.ok)throw Error(r.status);return r.json()})},
stars:function(n,label){var h='';for(var k=1;k<=5;k++)h+='<svg viewBox="0 0 24 24" style="--f:'+Math.round(Math.max(0,Math.min(1,n-k+1))*100)+'%"'+(n>=k?' class="on"':n>k-1?' class="part"':'')+'>'+(n<k&&n>k-1?'<path class="bg" d="'+C.star+'"/>':'')+'<path d="'+C.star+'"/></svg>';
return'<span class="rvw-st" role="img" aria-label="'+esc(label||fill(C.t.out,{a:dec(n).replace(/[.,]0$/,'')}))+'">'+h+'</span>'},
card:function(x){var w=x.detail&&C.who[x.kind]?fill(C.who[x.kind],{d:x.detail}):C.kinds[x.kind]||'',d=String(x.on||'').split('-').reverse().join('.');
return'<article class="rvw-c rvw-k-'+esc(x.kind)+'"><header><span class="rvw-av" aria-hidden="true">'+esc(Array.from(x.name)[0]||'').toLocaleUpperCase()+'</span><span class="rvw-n"><b>'+esc(x.name)+'</b><small>'+esc(w)+'</small></span><time datetime="'+esc(x.on)+'">'+esc(d)+'</time></header>'
+this.stars(x.stars)+'<p class="rvw-b" lang="'+esc(x.lang)+'">'+esc(x.body)+'</p>'+(x.reply?'<div class="rvw-r"><b>'+esc(C.t.reply)+'</b><p>'+esc(x.reply)+'</p></div>':'')+'</article>'}}}"""

HOME_JS = r"""(function(){var B=document.getElementById('reviews-home'),C=JSON.parse(B.querySelector('.rvw-cfg').textContent),R=RVW(C),on=false;
function go(){if(on)return;on=true;R.rpc('rv_public',{p_n:3}).then(function(d){if(!d)return;var P=d.home||[],ok=d.n>=C.min;if(!ok&&!P.length)return;
if(ok)B.querySelector('.rvw-sum').innerHTML='<b class="rvw-big">'+R.dec(d.avg)+'</b><span>'+R.stars(+d.avg)+'<small>'+R.esc(R.fill(C.t.of,{n:d.n}))+'</small></span>';
B.querySelector('.rvw-pk').textContent=P.length?C.t.picked:'';
B.querySelector('.rvw-g').innerHTML=(P.length?P:d.items).map(function(x){return R.card(x)}).join('');B.classList.add('rvw-full')}).catch(function(){})}
if('IntersectionObserver'in window){var o=new IntersectionObserver(function(x){if(x.some(function(y){return y.isIntersecting})){o.disconnect();go()}},{rootMargin:'600px'});o.observe(B)}else go()})();"""


def home(i, sb):
    return (f'<div class="wrap"><aside id="reviews-home" class="rvw-home" aria-labelledby="rvw-hh"><div class="rvw-top"><div>{_five("rvw-st rvw-deco")}'
            f'<h3 id="rvw-hh">{e(T["hh"][i])}</h3><p>{e(T["hp"][i])}</p>'
            f'<p class="rvw-acts"><a class="rvw-go" href="{SUB}#write">{e(T["write"][i])} <span aria-hidden="true">→</span></a><a class="rvw-al" href="{SUB}">{e(T["all"][i])}</a></p></div>'
            f'<div class="rvw-sum"></div></div><div><p class="rvw-pk"></p><div class="rvw-g"></div></div>'
            f'<script type="application/json" class="rvw-cfg">{_cfg(i, sb, 3)}</script></aside></div><script>{JS}\n{HOME_JS}</script>')


PAGE_JS = r"""(function(){var $=function(s){return document.querySelector(s)},all=function(s){return[].slice.call(document.querySelectorAll(s))},C=JSON.parse($('#rvw .rvw-cfg').textContent),R=RVW(C),D=null,K='',N=C.n,F=$('#rvwF'),M=$('#rvwM'),DK='kq-rv-draft';
function get(k){try{return localStorage.getItem(k)}catch(x){return null}}function put(k,v){try{v==null?localStorage.removeItem(k):localStorage.setItem(k,v)}catch(x){}}
var tok=get('kq-rv');if(!tok||tok.length<16){tok=Array.from(crypto.getRandomValues(new Uint8Array(16))).map(function(b){return('0'+b.toString(16)).slice(-2)}).join('');put('kq-rv',tok)}
function list(){var a=D.items.filter(function(x){return!K||x.kind===K}),L=$('#rvwL');L.innerHTML=a.slice(0,N).map(function(x){return R.card(x)}).join('')||'<p class="rvw-0">'+R.esc(D.n?C.t.none:C.t.first)+'</p>';$('#rvwMore').hidden=a.length<=N;
all('#rvwT button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.k===K)})}
function draw(){var S=$('#rvwS');if(D.n){$('#rvwA').innerHTML='<b class="rvw-big">'+R.dec(D.avg)+'</b><span>'+R.stars(+D.avg)+'<small>'+R.esc(R.fill(C.t.of,{n:D.n}))+'</small></span>';
$('#rvwD').innerHTML=[5,4,3,2,1].map(function(s){var n=D.dist[s-1];return'<li><span>'+s+' ★</span><i><em style="width:'+Math.round(n/D.n*100)+'%"></em></i><span>'+n+'</span></li>'}).join('');S.hidden=false}
all('#rvwT button').forEach(function(b){var k=b.dataset.k;b.hidden=k&&!D.items.some(function(x){return x.kind===k})});$('#rvwT').hidden=D.n<4;list()}
R.rpc('rv_public',{p_n:300}).then(function(d){D=d;draw()}).catch(function(){$('#rvwL').innerHTML='<p class="rvw-0">'+R.esc(C.t.fail)+'</p>'});
$('#rvwT').addEventListener('click',function(x){var b=x.target.closest('button');if(!b||!D)return;K=b.dataset.k;N=C.n;list()});$('#rvwMore').onclick=function(){N+=C.n;list()};
function val(n){var x=F.querySelector('[name='+n+']:checked');return x?x.value:''}
function kind(){var k=val('kind');$('#rvwG').hidden=k!=='student';$('#rvwY').hidden=k!=='graduate';$('#rvwNh').hidden=k!=='student'}
function star(){var v=+val('stars');$('#rvwW').textContent=v?C.stars[v-1]:'';all('.rvw-pick label').forEach(function(l,k){l.classList.toggle('on',k<v)})}
function count(){$('#rvwN').textContent=F.body.value.length+' / 1000'}
function say(k){M.textContent=C.err[k]||C.err.form;var at={stars:'[name=stars]',kind:'[name=kind]',name:'[name=name]',first:'[name=name]',grade:'[name=grade]'}[k]||'[name=body]';if(k!=='form'&&k!=='limit')F.querySelector(at).focus()}
F.addEventListener('input',function(){kind();star();count();M.textContent='';put(DK,JSON.stringify({s:val('stars'),k:val('kind'),n:F.elements.name.value,g:F.grade.value,y:F.year.value,b:F.body.value}))});
try{var d0=JSON.parse(get(DK)||'null');if(d0){['stars','kind'].forEach(function(n){var x=F.querySelector('[name='+n+'][value="'+(d0[n[0]]||'')+'"]');if(x)x.checked=true});F.elements.name.value=d0.n||'';F.grade.value=d0.g||'';F.year.value=d0.y||'';F.body.value=d0.b||''}}catch(x){}
kind();star();count();
F.addEventListener('submit',function(x){x.preventDefault();var k=val('kind'),n=F.elements.name.value.trim(),b=F.body.value.trim(),B=$('#rvwB');if(B.disabled)return;
var bad=!val('stars')?'stars':!k?'kind':n.length<2?'name':k==='student'&&/\s/.test(n)?'first':k==='student'&&!F.grade.value?'grade':b.length<10?'short':'';if(bad)return say(bad);
B.disabled=true;B.textContent=C.t.wait;M.textContent='';
R.rpc('rv_add',{p_form:{stars:val('stars'),kind:k,name:n,detail:k==='student'?F.grade.value:k==='graduate'?F.year.value:'',body:b,lang:C.lang,website:F.website.value},p_token:tok}).then(function(r){if(!r||!r.ok)return say(r&&r.error);
put(DK,null);F.reset();kind();star();count();F.hidden=true;$('#rvwOk').hidden=false;$('#rvwOk').focus()}).catch(function(){say('form')}).then(function(){B.disabled=false;B.textContent=C.t.send})});
$('#rvwAgain').onclick=function(){$('#rvwOk').hidden=true;F.hidden=false;F.querySelector('[name=stars]').focus()}})();"""


def body(i, sb):
    yr = _dt.date.today().year
    pick = "".join(f'<label title="{e(STARS[i][k])}"><input type="radio" name="stars" value="{k + 1}" aria-label="{k + 1}: {e(STARS[i][k])}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{STAR}"/></svg></label>' for k in range(5))
    kinds = "".join(f'<label><input type="radio" name="kind" value="{k}"><span>{e(v[i])}</span></label>' for k, v in KINDS.items())
    tabs = f'<button type="button" data-k="" aria-pressed="true">{e(T["every"][i])}</button>' + "".join(f'<button type="button" data-k="{k}" aria-pressed="false">{e(v[i])}</button>' for k, v in GROUPS.items())
    grades = "".join(f"<option>{g}</option>" for g in range(5, 12))
    years = "".join(f"<option>{y}</option>" for y in range(yr, 2021, -1))
    return (f'{CSS}<div id="rvw" class="rvw"><div class="rvw-head"><div><p class="rvw-lead">{e(T["lead"][i])}</p><p class="rvw-acts"><a class="rvw-go" href="#write">{e(T["write"][i])} <span aria-hidden="true">↓</span></a></p></div>'
            f'<div id="rvwS" class="rvw-sb" hidden><div class="rvw-sum" id="rvwA"></div><ul id="rvwD" class="rvw-d"></ul></div></div>'
            f'<div id="rvwT" class="rvw-t" role="group" hidden>{tabs}</div><div id="rvwL" class="rvw-g" aria-live="polite"><p class="rvw-0">…</p></div>'
            f'<p class="rvw-m"><button type="button" id="rvwMore" class="rvw-al" hidden>{e(T["more"][i])}</button></p>'
            f'<section id="write" class="rvw-w"><div class="rvw-wf"><h2>{e(T["form"][i])}</h2>'
            f'<form id="rvwF" novalidate><fieldset><legend>{e(T["q1"][i])}</legend><div class="rvw-pick">{pick}<span id="rvwW" aria-live="polite"></span></div></fieldset>'
            f'<fieldset><legend>{e(T["q2"][i])}</legend><div class="rvw-kinds">{kinds}</div></fieldset>'
            f'<div class="rvw-two"><div><label for="rvwNm">{e(T["q3"][i])}</label><input id="rvwNm" name="name" maxlength="40" autocomplete="given-name" aria-describedby="rvwNh"><small id="rvwNh" hidden>{e(T["q3s"][i])}</small></div>'
            f'<div id="rvwG" hidden><label for="rvwGr">{e(T["q4"][i])}</label><select id="rvwGr" name="grade"><option value=""></option>{grades}</select></div>'
            f'<div id="rvwY" hidden><label for="rvwYr">{e(T["q5"][i])} <small>({e(T["opt"][i])})</small></label><select id="rvwYr" name="year"><option value=""></option>{years}</select></div></div>'
            f'<div><label for="rvwTx">{e(T["q6"][i])}</label><textarea id="rvwTx" name="body" rows="5" maxlength="1000" placeholder="{e(T["ph"][i])}"></textarea><small id="rvwN" class="rvw-cnt">0 / 1000</small></div>'
            f'<input class="rvw-hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">'
            f'<p class="rvw-pv">{e(T["priv"][i])}</p><p id="rvwM" class="rvw-err" role="alert"></p><button id="rvwB" class="rvw-go">{e(T["send"][i])}</button></form>'
            f'<div id="rvwOk" class="rvw-ok" tabindex="-1" role="status" hidden>{_five("rvw-st rvw-deco")}<h3>{e(T["ty"][i])}</h3><p>{e(T["typ"][i])}</p><button type="button" id="rvwAgain" class="rvw-al">{e(T["new"][i])}</button></div></div>'
            f'<aside class="rvw-ru"><h3>{e(T["rulh"][i])}</h3><p>{e(T["rules"][i])}</p></aside></section>'
            f'<script type="application/json" class="rvw-cfg">{_cfg(i, sb, 9)}</script></div><script>{JS}\n{PAGE_JS}</script>')


CSS = """<style>
.rvw,.rvw-home{--rg:#f2b230;--re:light-dark(#d9d2bf,#4a4a3a);--rt:light-dark(#7a5000,#f2c55c)}
.rvw p,.rvw-home p,.rvw h2,.rvw h3,.rvw-home h3{margin:0}
.rvw-st{display:inline-flex;gap:2px;flex:none}.rvw-st svg{width:20px;height:20px;fill:var(--re)}.rvw-st svg.on{fill:var(--rg)}
.rvw-st svg.part{fill:var(--rg)}.rvw-st .bg{fill:var(--re)}.rvw-st svg.part path:last-child{clip-path:inset(0 calc(100% - var(--f)) 0 0)}
.rvw-deco svg{width:28px;height:28px;fill:transparent;stroke:light-dark(#b3862a,#c9a44c);stroke-width:1.5;stroke-linejoin:round}
.rvw-big{font:800 clamp(52px,7vw,76px)/1 Inter Tight,Inter,sans-serif;letter-spacing:-.03em;font-variant-numeric:tabular-nums}
.rvw-sum{display:flex;align-items:center;gap:16px}.rvw-sum:empty{display:none}.rvw-sum>span{display:grid;gap:4px}.rvw-sum small{font-size:14.5px;color:var(--soft)}.rvw-sum .rvw-st svg{width:24px;height:24px}
.rvw-acts{display:flex;flex-wrap:wrap;gap:10px}
.rvw-go,.rvw-al{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:10px 24px;border-radius:999px;font:700 16px Inter,sans-serif;text-decoration:none;cursor:pointer}
.rvw-go{background:var(--rg);color:#0e1b24;border:1px solid var(--rg)}.rvw-go:hover{background:#ffc64f}.rvw-go:disabled{opacity:.6;cursor:wait}
.rvw-al{background:transparent;color:var(--ink);border:1.5px solid light-dark(#b99236,#8a7032)}.rvw-al:hover{background:light-dark(#fdeec4,#2c2614)}.rvw-al[hidden]{display:none}
.rvw-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,310px),1fr));gap:18px;align-items:start}.rvw-g:empty{display:none}
.rvw-c{--kc:light-dark(#0b5f78,#6cc3dc);display:grid;gap:12px;padding:20px 22px;border:1px solid var(--line);border-radius:18px;background:var(--card);color:var(--ink)}
.rvw-k-student{--kc:light-dark(#8a5a00,#f2c55c)}.rvw-k-graduate{--kc:light-dark(#125c2d,#6fd596)}.rvw-k-guest{--kc:light-dark(#5b4a86,#c4b2f0)}
.rvw-c header{display:flex;align-items:center;gap:12px}.rvw-av{flex:none;width:44px;height:44px;border-radius:50%;display:grid;place-items:center;font:700 19px Inter Tight,sans-serif;color:var(--kc);background:color-mix(in srgb,var(--kc) 14%,var(--card))}
.rvw-n{display:grid;line-height:1.3;flex:1}.rvw-n b{overflow-wrap:anywhere}.rvw-n small{color:var(--soft);font-size:13.5px}.rvw-c time{font-size:13px;color:var(--soft);white-space:nowrap}
.rvw-b{white-space:pre-line;overflow-wrap:anywhere;font-size:16px;line-height:1.6}
.rvw-r{padding:12px 14px;border-radius:12px;background:var(--tealbg);font-size:15px;line-height:1.5}.rvw-r b{color:var(--teal);font-size:13.5px}.rvw-r p{white-space:pre-line;overflow-wrap:anywhere}
.rvw-home{margin-top:28px;padding:30px 32px;border-radius:22px;border:1px solid light-dark(#f0d48a,#5a4716);background:light-dark(#fff8e6,#1d1a10);color:light-dark(#0e1b24,#f4f1e8);display:grid;gap:24px}
.rvw-top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:20px 40px}.rvw-top>div:first-child{flex:1 1 380px}
.rvw-home h3{font-size:clamp(22px,2.6vw,28px);line-height:1.2;margin:10px 0 6px}.rvw-home .rvw-top p{font-size:16px;line-height:1.55;max-width:56ch}.rvw-home .rvw-acts{margin-top:18px}
.rvw-home>div:not(.rvw-top):has(.rvw-g:empty){display:none}.rvw-home .rvw-pk{margin-bottom:12px;font-size:14.5px;font-weight:600;color:var(--soft)}.rvw-pk:empty{display:none}
.rvw-full .rvw-deco{display:none}.rvw-full h3{margin-top:0}.rvw-home .rvw-b{display:-webkit-box;-webkit-line-clamp:5;-webkit-box-orient:vertical;overflow:hidden}.rvw-home .rvw-r{display:none}.rvw-home .rvw-c{height:100%;align-content:start}
.rvw{display:grid;gap:26px}.rvw-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:24px 48px}.rvw-head>div:first-child{flex:1 1 340px;display:grid;gap:20px}.rvw-lead{font-size:clamp(17px,1.6vw,20px);line-height:1.55;max-width:46ch}
.rvw-sb{flex:0 1 480px;display:grid;grid-template-columns:auto 1fr;gap:20px 32px;align-items:center;padding:24px 28px;border-radius:20px;border:1px solid light-dark(#f0d48a,#5a4716);background:light-dark(#fff8e6,#1d1a10)}.rvw-sb[hidden]{display:none}
.rvw-sb .rvw-sum{flex-direction:column;align-items:flex-start;gap:8px}
.rvw-d{list-style:none;margin:0;padding:0;display:grid;gap:7px;font-size:14px;font-variant-numeric:tabular-nums}.rvw-d li{display:grid;grid-template-columns:30px 1fr 28px;gap:10px;align-items:center}.rvw-d li span:last-child{text-align:right;color:var(--soft)}
.rvw-d i{height:9px;border-radius:9px;background:light-dark(#f0e4c2,#38331f);overflow:hidden}.rvw-d em{display:block;height:100%;border-radius:9px;background:var(--rg)}
.rvw-t{display:flex;flex-wrap:wrap;gap:8px}.rvw-t[hidden]{display:none}.rvw-t button{min-height:44px;padding:8px 18px;font-size:15px;background:var(--card);color:var(--ink);border:1.5px solid var(--line)}.rvw-t button[hidden]{display:none}.rvw-t button[aria-pressed=true]{background:var(--teal);border-color:var(--teal);color:light-dark(#fff,#06151b)}
.rvw-0{grid-column:1/-1;padding:28px;text-align:center;color:var(--soft);border:1.5px dashed var(--line);border-radius:18px;max-width:none}.rvw-m{text-align:center;max-width:none}.rvw-m:has([hidden]){display:none}
.rvw-w{scroll-margin-top:84px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,320px);gap:24px;align-items:start}
.rvw-wf{padding:clamp(20px,3vw,34px);border:1px solid var(--line);border-radius:22px;background:var(--card)}.rvw-wf h2{margin-bottom:18px}
.rvw form{gap:20px}.rvw form[hidden]{display:none}.rvw fieldset{border:0;margin:0;padding:0}.rvw legend{padding:0;font-weight:600;font-size:15px;margin-bottom:6px}.rvw form small{color:var(--soft);font-weight:400;font-size:13.5px}
.rvw form select{width:100%;font:16px Inter,sans-serif;padding:12px 14px;min-height:49px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink)}
.rvw-pick{display:flex;flex-wrap:wrap;align-items:center;gap:2px}.rvw-pick label{position:relative;display:grid;place-items:center;width:48px;height:48px;cursor:pointer}.rvw-pick label:first-child{margin-left:-6px}
.rvw-pick input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer}.rvw-pick svg{width:38px;height:38px;fill:transparent;stroke:light-dark(#b3862a,#a88a3f);stroke-width:1.4;stroke-linejoin:round;transition:fill .15s,transform .15s}
.rvw-pick label.on svg{fill:var(--rg);stroke:var(--rg)}.rvw-pick label:hover svg{transform:scale(1.12)}.rvw-pick label:has(:focus-visible){outline:3px solid var(--gold);outline-offset:-2px;border-radius:12px}.rvw-pick span{margin-left:10px;font-weight:600;color:var(--rt)}
.rvw-kinds{display:flex;flex-wrap:wrap;gap:8px}.rvw-kinds label{position:relative;cursor:pointer}.rvw-kinds input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer}
.rvw-kinds span{display:inline-flex;align-items:center;min-height:46px;padding:8px 18px;border:1.5px solid var(--line);border-radius:12px;font-weight:600}.rvw-kinds :checked+span{border-color:var(--teal);background:var(--tealbg);color:var(--teal)}.rvw-kinds :focus-visible+span{outline:3px solid var(--gold);outline-offset:2px}
.rvw-two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:16px}.rvw-two [hidden]{display:none}.rvw-wf label+input,.rvw-wf label+select,.rvw-wf label+textarea{margin-top:6px}
.rvw-cnt{display:block;text-align:right}.rvw-hp{position:absolute!important;left:-9999px;width:1px!important;height:1px}.rvw-pv{font-size:14px;line-height:1.5;color:var(--soft)}.rvw-err{font-weight:600;color:var(--red)}.rvw-err:empty{display:none}
.rvw-ok{display:grid;justify-items:center;text-align:center;gap:12px;padding:28px 0;outline:0}.rvw-ok[hidden]{display:none}.rvw-ok h3{font-size:28px}
.rvw-ru{padding:22px 24px;border-radius:18px;background:var(--tealbg)}.rvw-ru h3{margin-bottom:8px}.rvw-ru p{font-size:15px;line-height:1.6}
@media(max-width:860px){.rvw-w{grid-template-columns:minmax(0,1fr)}}
@media(max-width:520px){.rvw-home{padding:22px 18px}.rvw-sb{grid-template-columns:1fr;padding:20px;flex-basis:100%}.rvw-sb .rvw-sum{flex-direction:row;align-items:center}.rvw-home .rvw-go,.rvw-home .rvw-al{flex:1 1 auto}.rvw-c{padding:18px}}
@media(prefers-reduced-motion:reduce){.rvw-pick svg{transition:none}}
@media print{.rvw-acts,.rvw-w{display:none}}
</style>"""
