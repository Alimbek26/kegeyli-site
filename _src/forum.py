# "Forum" (forum/), 4 languages: the school forum on the public website. Same topics and answers as the portal forum
# (portal/forum.html), read live from Supabase (portal/sql/38-forum-public.sql). Anyone can read; anyone can start a
# topic, answer, like and report without signing in (name + class), unless the admin switched that off in the portal.
#   forum/            categories, search, active / new / most answered, "show more"
#   forum/?c=<slug>   one category          forum/?t=<id>   one topic          forum/?new=1   new topic form
import json

SUB = "forum/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Oqıwshılar forumı", "Student forum", "O‘quvchilar forumi", "Форум учеников")
DESC = L("Sorań, járdem beriń hám pikir almasıń: sabaqlar, universitetler, olimpiadalar hám mektep turmısı. Portalǵa kirmey-aq jazıwǵa boladı.",
         "Ask, help and share ideas: lessons, universities, olympiads and school life. You can write without signing in.",
         "So‘rang, yordam bering va fikr almashing: darslar, universitetlar, olimpiadalar va maktab hayoti. Portalga kirmasdan yozish mumkin.",
         "Спрашивайте, помогайте и делитесь идеями: уроки, вузы, олимпиады и жизнь школы. Писать можно без входа.")
T = {
 "lead": L("Sorawıńız bar ma? Bul jerde sorań — oqıwshılar hám muǵallimler juwap beredi. Portalǵa kirmey-aq jaza alasız.",
           "Got a question? Ask here — students and teachers answer. You can write without signing in.",
           "Savolingiz bormi? Shu yerda so‘rang — o‘quvchilar va o‘qituvchilar javob beradi. Portalga kirmasdan yoza olasiz.",
           "Есть вопрос? Спросите здесь — ответят ученики и учителя. Писать можно без входа."),
 "new": L("Jańa tema", "New topic", "Yangi mavzu", "Новая тема"),
 "all": L("Barlıq temalar", "All topics", "Barcha mavzular", "Все темы"),
 "search": L("Temalardı izlew…", "Search topics…", "Mavzularni qidirish…", "Поиск тем…"),
 "s_active": L("Belsendi", "Active", "Faol", "Активные"), "s_new": L("Jańa", "New", "Yangi", "Новые"), "s_top": L("Kóp juwaplı", "Most answers", "Ko‘p javobli", "Больше ответов"),
 "topics_n": L("{n} tema", "{n} topics", "{n} ta mavzu", "Тем: {n}"),
 "posts_n": L("{n} jazba", "{n} posts", "{n} ta xabar", "Сообщений: {n}"),
 "solved_n": L("{n} sheshildi", "{n} solved", "{n} ta hal qilindi", "Решено: {n}"),
 "replies": L("{n} juwap", "{n} answers", "{n} ta javob", "Ответов: {n}"),
 "ans": L("juwap", "answers", "javob", "ответов"),
 "no_replies": L("Ele juwap joq", "No answers yet", "Hali javob yo‘q", "Пока нет ответов"),
 "solved": L("Sheshildi", "Solved", "Hal qilindi", "Решено"),
 "pinned": L("Bekitilgen", "Pinned", "Mahkamlangan", "Закреплено"),
 "locked": L("Jabıq", "Closed", "Yopiq", "Закрыто"),
 "best": L("Eń jaqsı juwap", "Best answer", "Eng yaxshi javob", "Лучший ответ"),
 "teacher": L("Muǵallim", "Teacher", "O‘qituvchi", "Учитель"),
 "guest": L("sayt qonaǵı", "website guest", "sayt mehmoni", "гость сайта"),
 "more": L("Jáne kórsetiw", "Show more", "Yana ko‘rsatish", "Показать ещё"),
 "none": L("Bul jerde ele tema joq. Birinshi bolıp soraw beriń!", "No topics here yet. Be the first to ask!", "Bu yerda hali mavzu yo‘q. Birinchi bo‘lib savol bering!", "Здесь пока нет тем. Задайте вопрос первым!"),
 "none_q": L("Hesh nárse tabılmadı.", "Nothing found.", "Hech narsa topilmadi.", "Ничего не найдено."),
 "back": L("Forum", "Forum", "Forum", "Форум"),
 "offline": L("Forumdı júklew múmkin bolmadı. Internetti tekserip, betti jańalań.", "Could not load the forum. Check your connection and refresh the page.",
              "Forumni yuklab bo‘lmadi. Internetni tekshirib, sahifani yangilang.", "Не удалось загрузить форум. Проверьте интернет и обновите страницу."),
 "notfound": L("Bul tema tabılmadı yamasa jasırılǵan.", "This topic was not found or is hidden.", "Bu mavzu topilmadi yoki yashirilgan.", "Тема не найдена или скрыта."),
 "answer": L("Juwap jazıw", "Write an answer", "Javob yozish", "Написать ответ"),
 "name": L("Atıńız", "Your name", "Ismingiz", "Ваше имя"),
 "cls": L("Klass (qálese)", "Class (optional)", "Sinf (ixtiyoriy)", "Класс (необязательно)"),
 "cls_ph": L("mısalı 10-A yamasa ata-ana", "e.g. 10-A or parent", "masalan 10-A yoki ota-ona", "напр. 10-A или родитель"),
 "body": L("Tekst", "Text", "Matn", "Текст"),
 "title": L("Ataması (soraw)", "Title (your question)", "Sarlavha (savol)", "Заголовок (вопрос)"),
 "category": L("Bólim", "Category", "Bo‘lim", "Раздел"),
 "send": L("Jiberiw", "Send", "Yuborish", "Отправить"),
 "publish": L("Temanı ashıw", "Post the topic", "Mavzuni ochish", "Создать тему"),
 "rules": L("Húrmet penen jazıń · Telefon, mekenjay hám basqa jeke maǵlıwmatlardı jazbań · Bir temaǵa bir soraw · Juwap járdem berse ♥ basıń",
            "Be respectful · No phone numbers, addresses or other personal details · One question per topic · Tap ♥ when an answer helped",
            "Hurmat bilan yozing · Telefon, manzil va boshqa shaxsiy ma’lumotlarni yozmang · Bitta mavzuga bitta savol · Javob yordam bersa ♥ bosing",
            "Пишите уважительно · Без телефонов, адресов и других личных данных · Один вопрос — одна тема · Помог ответ — нажмите ♥"),
 "sent": L("Jiberildi!", "Sent!", "Yuborildi!", "Отправлено!"),
 "sent_wait": L("Jiberildi! Muǵallim tekserip bolǵannan keyin kórinedi.", "Sent! It will appear after a teacher checks it.", "Yuborildi! O‘qituvchi tekshirgach ko‘rinadi.", "Отправлено! Появится после проверки учителем."),
 "need": L("Atıńızdı hám tekstti jazıń.", "Write your name and the text.", "Ismingiz va matnni yozing.", "Напишите имя и текст."),
 "need_title": L("Ataması keminde 3 hárip bolsın.", "The title needs at least 3 letters.", "Sarlavha kamida 3 harf bo‘lsin.", "В заголовке не меньше 3 букв."),
 "err": L("Jiberiw múmkin bolmadı", "Could not send", "Yuborib bo‘lmadi", "Не удалось отправить"),
 "err_phone": L("Telefon nomerin jazbań — bul hámmege kórinedi.", "Please do not write phone numbers — everyone can see this.", "Telefon raqamini yozmang — buni hamma ko‘radi.", "Не пишите номера телефонов — это видят все."),
 "err_words": L("Iltimas, húrmet penen jazıń.", "Please write politely.", "Iltimos, hurmat bilan yozing.", "Пожалуйста, пишите вежливо."),
 "err_links": L("Eń kóbi 2 silteme.", "At most 2 links.", "Ko‘pi bilan 2 ta havola.", "Не больше 2 ссылок."),
 "err_many": L("Bul qurılmadan júdá kóp jazba. Keyinirek urınıp kóriń.", "Too many posts from this device. Please try later.", "Bu qurilmadan juda ko‘p xabar. Keyinroq urinib ko‘ring.", "Слишком много сообщений с этого устройства. Попробуйте позже."),
 "off": L("Házir saytta jazıw óshirilgen. Mektep portalı arqalı jaza alasız.", "Writing on the website is switched off right now. You can write through the school portal.",
          "Hozir saytda yozish o‘chirilgan. Maktab portali orqali yozishingiz mumkin.", "Сейчас писать на сайте нельзя. Можно написать через школьный портал."),
 "approve_note": L("Jazbańız muǵallim tekserip bolǵannan keyin kórinedi.", "Your post will appear after a teacher checks it.", "Xabaringiz o‘qituvchi tekshirgach ko‘rinadi.", "Ваше сообщение появится после проверки учителем."),
 "closed_note": L("Bul tema jabıq — jańa juwap jazıwǵa bolmaydı.", "This topic is closed — no new answers.", "Bu mavzu yopiq — yangi javob yozib bo‘lmaydi.", "Тема закрыта — новые ответы нельзя."),
 "staff_only": L("Bul bólimde tek muǵallimler tema ashadı.", "Only teachers start topics in this category.", "Bu bo‘limda faqat o‘qituvchilar mavzu ochadi.", "В этом разделе темы создают только учителя."),
 "like": L("Járdem berdi", "Helpful", "Yordam berdi", "Полезно"),
 "report": L("Shaǵım", "Report", "Shikoyat", "Пожаловаться"),
 "report_q": L("Bul jazbada ne qáte? (spam, qopal sóz…)", "What is wrong with this post? (spam, rude words…)", "Bu xabarda nima noto‘g‘ri? (spam, qo‘pol so‘z…)", "Что не так с сообщением? (спам, грубость…)"),
 "reported": L("Ráhmet! Muǵallimler kóredi.", "Thank you! Teachers will look at it.", "Rahmat! O‘qituvchilar ko‘rib chiqadi.", "Спасибо! Учителя посмотрят."),
 "portal": L("Portal arqalı kiriw", "Sign in to the portal", "Portal orqali kirish", "Войти в портал"),
 "just": L("házir", "just now", "hozir", "только что"),
 "min_ago": L("{n} min aldın", "{n} min ago", "{n} daqiqa oldin", "{n} мин назад"),
 "h_ago": L("{n} saat aldın", "{n} h ago", "{n} soat oldin", "{n} ч назад"),
 "d_ago": L("{n} kún aldın", "{n} days ago", "{n} kun oldin", "{n} дн. назад"),
 "edited": L("ózgertildi", "edited", "tahrirlangan", "изменено"),
}
MONTHS = [["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"],
          ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
          ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"],
          ["янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"]]
CAT_EMOJI = {"megaphone": "📢", "book": "📚", "grad": "🎓", "award": "🏆", "users": "🏫", "star": "💡"}


def body(i, lang, sb_url, sb_key, up):
    tx = {k: v[i] for k, v in T.items()}
    data = {"t": tx, "lang": lang, "months": MONTHS[i], "sb": [sb_url, sb_key], "portal": f"{up}portal/forum.html?lang={lang}", "emoji": CAT_EMOJI}
    return (f'<div class="fo-top" id="foTop"><p class="lead2">{tx["lead"]}</p></div>'
            f'<div id="fo" class="fo-app" aria-live="polite"><div class="bl-skel"><div></div><div></div><div></div></div><noscript><p>{tx["offline"]}</p></noscript></div>'
            f'<script>var FOD={json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script><script>{JS}</script>')


JS = r"""(function(){
var D=FOD,T=D.t,R=document.getElementById('fo'),TOP=document.getElementById('foTop'),U=D.sb[0]+'/rest/v1/rpc/',K=D.sb[1],
H={'Content-Type':'application/json',apikey:K,Authorization:'Bearer '+K},HOME=null,PAGE=0,BASE=document.title;
function rpc(n,b){return fetch(U+n,{method:'POST',headers:H,body:JSON.stringify(b||{})}).then(function(r){return r.text().then(function(t){var j=null;try{j=t?JSON.parse(t):null}catch(_){}if(!r.ok)throw new Error((j&&j.message)||'err');return j})})}
function e(x){return String(x==null?'':x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function f(s,o){return String(s).replace(/\{(\w+)\}/g,function(_,k){return o[k]})}
function lk(u,t){var own=/^https:\/\/([a-z0-9-]+\.)*kegeyliqm\.uz(\/|$)/i.test(u);return'<a href="'+u+'"'+(own?'':' target="_blank" rel="noopener nofollow ugc"')+'>'+t+'</a>'}
function txt(s){return e(s).split(/\n{2,}/).map(function(p){return'<p>'+p.replace(/(^|[\s(])(https?:\/\/[^\s<)"]+)/g,function(_,a,u){var tail=(u.match(/[.,!?:;]+$/)||[''])[0];u=u.slice(0,u.length-tail.length);return a+lk(u,u.replace(/^https?:\/\/(www\.)?/,'').replace(/\/$/,''))+tail}).replace(/\n/g,'<br>')+'</p>'}).join('')}
function ago(ts){var s=(Date.now()-new Date(ts))/1e3;if(s<60)return T.just;if(s<3600)return f(T.min_ago,{n:Math.floor(s/60)});if(s<86400)return f(T.h_ago,{n:Math.floor(s/3600)});if(s<7*86400)return f(T.d_ago,{n:Math.floor(s/86400)});var d=new Date(new Date(ts).getTime()+5*3600e3);return d.getUTCDate()+' '+D.months[d.getUTCMonth()]+' '+d.getUTCFullYear()}
function hue(n){var h=0;n=String(n||'');for(var i=0;i<n.length;i++)h=(h*31+n.charCodeAt(i))%360;return h}
function ini(n){return String(n||'?').split(/\s+/).slice(0,2).map(function(w){return w.charAt(0)}).join('').toUpperCase()}
function av(w){return'<span class="fo-av" style="--h:'+hue(w.name)+'">'+e(ini(w.name))+'</span>'}
function tag(w){return w.role==='teacher'||w.role==='admin'?'<span class="fo-tag t">🎓 '+e(T.teacher)+'</span>':w.role==='guest'?'<span class="fo-tag g">🌐 '+e(T.guest)+'</span>':''}
function whoLine(w){return'<b>'+e(w.name)+'</b>'+(w.cls?' <span class="fo-cls">'+e(w.cls)+'</span>':'')+tag(w)}
function token(k){var t=null;try{t=localStorage.getItem(k)}catch(_){}if(!t){t='';for(var i=0;i<32;i++)t+='abcdefghijklmnopqrstuvwxyz0123456789'.charAt(Math.floor(Math.random()*36));try{localStorage.setItem(k,t)}catch(_){}}return t}
function liked(id){try{return(localStorage.getItem('fo-liked')||'').split(',').indexOf(String(id))>=0}catch(_){return false}}
function setLiked(id,on){try{var a=(localStorage.getItem('fo-liked')||'').split(',').filter(function(x){return x&&x!==String(id)});if(on)a.push(String(id));localStorage.setItem('fo-liked',a.join(','))}catch(_){}}
function me(){try{return JSON.parse(localStorage.getItem('fo-me')||'{}')}catch(_){return{}}}
function saveMe(n,c){try{localStorage.setItem('fo-me',JSON.stringify({n:n,c:c}))}catch(_){}}
function qs(){var o={};location.search.replace(/^\?/,'').split('&').forEach(function(kv){if(!kv)return;var p=kv.split('=');o[decodeURIComponent(p[0])]=decodeURIComponent((p[1]||'').replace(/\+/g,' '))});return o}
function go(q){var s=Object.keys(q).filter(function(k){return q[k]}).map(function(k){return encodeURIComponent(k)+'='+encodeURIComponent(q[k])}).join('&');history.pushState(null,'',location.pathname+(s?'?'+s:''));route();window.scrollTo(0,0)}
function errMsg(x){var m=String(x&&x.message||'');return/phone/i.test(m)?T.err_phone:/polite/i.test(m)?T.err_words:/link/i.test(m)?T.err_links:/too many|busy/i.test(m)?T.err_many:/switched off/i.test(m)?T.off:/closed/i.test(m)?T.closed_note:T.err+(m&&m.length<90?': '+m:'')}
function catName(c){return c?(c.name[D.lang]||c.name.en):''}
function cat(slug){return(HOME&&HOME.cats||[]).filter(function(c){return c.slug===slug})[0]}
function home(){return HOME?Promise.resolve(HOME):rpc('forum_public_home').then(function(h){HOME=h||{cats:[],stats:{},mode:'off'};return HOME})}
function fail(m){R.innerHTML='<div class="bl-empty"><p>'+e(m)+'</p><p><a class="btn p" href="'+location.pathname+'">'+e(T.back)+'</a></p></div>'}
function nameFields(){var m=me();return'<div class="fo-who"><label><span>'+e(T.name)+'</span><input id="foN" maxlength="40" autocomplete="name" value="'+e(m.n||'')+'" required></label><label><span>'+e(T.cls)+'</span><input id="foC" maxlength="20" placeholder="'+e(T.cls_ph)+'" value="'+e(m.c||'')+'"></label></div>'}
function rules(){return'<ul class="fo-rules">'+T.rules.split(' · ').map(function(r){return'<li>'+e(r)+'</li>'}).join('')+'</ul>'}

/* ----- list ----- */
function list(){
 var q=qs();TOP.hidden=false;document.title=BASE;
 home().then(function(Hm){
  var st=Hm.stats||{},sort=q.s||'active';
  var cats='<div class="fo-cats">'+Hm.cats.map(function(c){return'<a class="fo-catc'+(q.c===c.slug?' on':'')+'" href="?c='+e(c.slug)+'"><span class="fo-ce" aria-hidden="true">'+(D.emoji[c.icon]||'💬')+'</span><span><b>'+e(catName(c))+'</b><small>'+e(f(T.topics_n,{n:c.threads}))+'</small></span></a>'}).join('')+'</div>';
  var stats='<p class="fo-stats">'+e(f(T.topics_n,{n:st.threads||0}))+' · '+e(f(T.posts_n,{n:st.posts||0}))+' · ✅ '+e(f(T.solved_n,{n:st.solved||0}))+'</p>';
  var head='<div class="fo-bar">'+(Hm.mode!=='off'?'<a class="btn p" href="?new=1'+(q.c?'&c='+e(q.c):'')+'">＋ '+e(T.new)+'</a>':'<a class="btn s" href="'+e(D.portal)+'">'+e(T.portal)+'</a>')+
   '<label class="bl-search"><span aria-hidden="true">🔎</span><input type="search" id="foQ" value="'+e(q.q||'')+'" placeholder="'+e(T.search)+'" aria-label="'+e(T.search)+'"></label></div>'+
   '<div class="fo-sorts" role="tablist">'+[['active',T.s_active],['new',T.s_new],['top',T.s_top]].map(function(s){return'<button type="button" role="tab" aria-selected="'+(sort===s[0])+'" class="'+(sort===s[0]?'on':'')+'" data-s="'+s[0]+'">'+e(s[1])+'</button>'}).join('')+'</div>';
  R.innerHTML=stats+cats+(q.c?'<p class="fo-on">'+(D.emoji[(cat(q.c)||{}).icon]||'💬')+' <b>'+e(catName(cat(q.c)))+'</b> <a href="?">✕ '+e(T.all)+'</a></p>':'')+head+'<div id="foList" class="fo-list"><div class="bl-skel"><div></div></div></div>';
  PAGE=0;loadList(q,sort,false);
  var qi=document.getElementById('foQ'),tm=null;
  qi.addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(function(){var o=qs();o.q=qi.value.trim();var s=Object.keys(o).filter(function(k){return o[k]}).map(function(k){return k+'='+encodeURIComponent(o[k])}).join('&');history.replaceState(null,'',location.pathname+(s?'?'+s:''));PAGE=0;loadList(qs(),sort,false)},300)});
  R.querySelectorAll('[data-s]').forEach(function(b){b.onclick=function(){var o=qs();o.s=b.dataset.s==='active'?'':b.dataset.s;go(o)}});
 }).catch(function(){fail(T.offline)});
}
function row(t){return'<a class="fo-row" href="?t='+t.id+'">'+av(t.who)+'<span class="fo-rb"><span class="fo-rt">'+(t.pinned?'<span class="fo-tag p">📌 '+e(T.pinned)+'</span>':'')+(t.solved?'<span class="fo-tag s">✅ '+e(T.solved)+'</span>':'')+(t.locked?'<span class="fo-tag">🔒</span>':'')+e(t.title)+'</span>'+
 (t.excerpt?'<span class="fo-ex">'+e(t.excerpt)+'</span>':'')+'<span class="fo-meta">'+whoLine(t.who)+' · '+(D.emoji[(cat(t.cat)||{}).icon]||'')+' '+e(catName(cat(t.cat)))+' · '+e(ago(t.last))+'</span></span>'+
 '<span class="fo-num'+(t.replies?'':' zero')+'"><b>'+t.replies+'</b><small>'+e(T.ans)+'</small>'+(t.likes?'<small class="fo-lk">♥ '+t.likes+'</small>':'')+'</span></a>'}
var LSEQ=0;   /* a slow answer to an earlier search must not replace a newer one */
function loadList(q,sort,more){var my=++LSEQ;
 rpc('forum_public_threads',{p_cat:q.c||null,p_q:q.q||null,p_sort:sort,p_limit:31,p_offset:PAGE*30}).then(function(L){
  var box=document.getElementById('foList');if(!box||my!==LSEQ)return;L=L||[];var has=L.length>30;L=L.slice(0,30);
  var html=L.map(row).join('');
  if(!more)box.innerHTML=html||'<div class="bl-empty"><p>'+e(q.q?T.none_q:T.none)+'</p></div>';else{var mb=document.getElementById('foMore');if(mb)mb.remove();box.insertAdjacentHTML('beforeend',html)}
  if(has){box.insertAdjacentHTML('beforeend','<p class="bl-more" id="foMore"><button class="btn p" type="button">'+e(T.more)+'</button></p>');document.querySelector('#foMore button').onclick=function(){PAGE++;loadList(q,sort,true)}}
 }).catch(function(){var box=document.getElementById('foList');if(box&&my===LSEQ)box.innerHTML='<div class="bl-empty"><p>'+e(T.offline)+'</p></div>'});
}

/* ----- one topic ----- */
function topic(id){
 TOP.hidden=true;R.innerHTML='<div class="bl-skel"><div></div><div></div></div>';
 Promise.all([rpc('forum_public_thread',{p_id:+id}),home().catch(function(){return{cats:[],mode:'off'}})]).then(function(r){
  var th=r[0],Hm=r[1];if(!th){document.title=BASE;return fail(T.notfound)}
  document.title=th.title+' · '+BASE;
  var first=th.posts.filter(function(p){return p.first})[0],rest=th.posts.filter(function(p){return!p.first}),best=rest.filter(function(p){return p.id===th.best})[0];
  if(best)rest=[best].concat(rest.filter(function(p){return p!==best}));
  function post(p,isFirst){var on=liked(p.id),isBest=p.id===th.best;
   return'<article class="fo-post'+(isFirst?' first':'')+(isBest?' best':'')+'" id="p'+p.id+'">'+av(p.who)+'<div class="fo-pb"><div class="fo-ph">'+whoLine(p.who)+'<span class="fo-when">'+e(ago(p.at))+(p.edited?' · '+e(T.edited):'')+'</span>'+(isBest?'<span class="fo-bestl">✅ '+e(T.best)+'</span>':'')+'</div>'+
   '<div class="fo-txt">'+txt(p.body)+'</div><div class="fo-acts"><button type="button" class="fo-like'+(on?' on':'')+'" data-like="'+p.id+'" aria-pressed="'+on+'">♥ <span>'+e(T.like)+'</span> <b>'+(p.likes||0)+'</b></button>'+
   '<button type="button" class="fo-rep" data-rep="'+p.id+'">🚩 '+e(T.report)+'</button></div></div></article>'}
  var form=Hm.mode==='off'?'<p class="fo-note">'+e(T.off)+' <a href="'+e(D.portal)+'">'+e(T.portal)+' →</a></p>':th.locked?'<p class="fo-note">🔒 '+e(T.closed_note)+'</p>':
   '<form class="fo-form" id="foF" novalidate><h3>'+e(T.answer)+'</h3>'+nameFields()+'<label class="fo-full"><span class="vh">'+e(T.body)+'</span><textarea id="foB" rows="4" maxlength="5000" placeholder="'+e(T.body)+'"></textarea></label>'+
   (Hm.mode==='approve'?'<p class="fo-note small">'+e(T.approve_note)+'</p>':'')+rules()+'<p class="fo-msg" id="foM" role="status"></p><button class="btn p" type="submit">'+e(T.send)+'</button></form>';
  R.innerHTML='<p class="bl-back"><a href="?'+(th.cat?'c='+e(th.cat):'')+'">← '+e(catName(cat(th.cat))||T.back)+'</a></p>'+
   '<div class="fo-thread"><h1 class="fo-h1">'+(th.pinned?'📌 ':'')+e(th.title)+(th.best?' <span class="fo-tag s">✅ '+e(T.solved)+'</span>':'')+'</h1>'+
   (first?post(first,true):'')+'<h2 class="fo-rh">'+e(rest.length?f(T.replies,{n:rest.length}):T.no_replies)+'</h2>'+rest.map(function(p){return post(p,false)}).join('')+form+'</div>';
  R.querySelectorAll('[data-like]').forEach(function(b){b.onclick=function(){var pid=+b.dataset.like,want=!liked(pid);b.disabled=true;
   rpc('forum_guest_like',{p_post:pid,p_token:token('fo-tok'),p_on:want}).then(function(n){setLiked(pid,want);b.classList.toggle('on',want);b.setAttribute('aria-pressed',want);b.querySelector('b').textContent=n}).catch(function(){}).then(function(){b.disabled=false})}});
  R.querySelectorAll('[data-rep]').forEach(function(b){b.onclick=function(){var why=prompt(T.report_q);if(why===null)return;b.disabled=true;
   rpc('forum_guest_report',{p_post:+b.dataset.rep,p_reason:why,p_token:token('fo-tok')}).then(function(){b.textContent='✓ '+T.reported}).catch(function(){b.disabled=false})}});
  var F=document.getElementById('foF');if(F)F.onsubmit=function(ev){ev.preventDefault();var n=document.getElementById('foN').value.trim(),c=document.getElementById('foC').value.trim(),bd=document.getElementById('foB').value.trim(),m=document.getElementById('foM'),btn=F.querySelector('button[type=submit]');
   if(n.length<2||bd.length<2){m.textContent=T.need;m.className='fo-msg err';return}
   btn.disabled=true;rpc('forum_guest_reply',{p_thread:th.id,p_body:bd,p_name:n,p_class:c||null,p_token:token('fo-tok')}).then(function(res){saveMe(n,c);
    if(res&&res.shown){topic(th.id);setTimeout(function(){var el=document.getElementById('p'+res.id);if(el){el.scrollIntoView({block:'center'});el.classList.add('fresh')}},400)}else{m.textContent=T.sent_wait;m.className='fo-msg ok';document.getElementById('foB').value=''}})
   .catch(function(x){m.textContent=errMsg(x);m.className='fo-msg err'}).then(function(){btn.disabled=false})};
 }).catch(function(){fail(T.offline)});
}

/* ----- new topic ----- */
function newTopic(){
 var q=qs();TOP.hidden=true;document.title=T.new+' · '+BASE;
 home().then(function(Hm){
  if(Hm.mode==='off')return fail(T.off);
  var open=Hm.cats.filter(function(c){return!c.staff_only});
  R.innerHTML='<p class="bl-back"><a href="?">← '+e(T.back)+'</a></p><form class="fo-form big" id="foNF" novalidate><h1 class="fo-h1">'+e(T.new)+'</h1>'+
   '<label class="fo-full"><span>'+e(T.category)+'</span><select id="foK">'+open.map(function(c){return'<option value="'+e(c.slug)+'"'+(q.c===c.slug?' selected':'')+'>'+(D.emoji[c.icon]||'')+' '+e(catName(c))+'</option>'}).join('')+'</select></label>'+
   '<label class="fo-full"><span>'+e(T.title)+'</span><input id="foT" maxlength="160" required></label>'+
   '<label class="fo-full"><span>'+e(T.body)+'</span><textarea id="foB" rows="7" maxlength="5000"></textarea></label>'+nameFields()+
   (Hm.mode==='approve'?'<p class="fo-note small">'+e(T.approve_note)+'</p>':'')+rules()+'<p class="fo-msg" id="foM" role="status"></p><button class="btn p" type="submit">'+e(T.publish)+'</button></form>';
  document.getElementById('foT').focus();
  document.getElementById('foNF').onsubmit=function(ev){ev.preventDefault();var n=document.getElementById('foN').value.trim(),c=document.getElementById('foC').value.trim(),ti=document.getElementById('foT').value.trim(),bd=document.getElementById('foB').value.trim(),m=document.getElementById('foM'),btn=this.querySelector('button[type=submit]');
   if(ti.length<3){m.textContent=T.need_title;m.className='fo-msg err';return}
   if(n.length<2||bd.length<2){m.textContent=T.need;m.className='fo-msg err';return}
   btn.disabled=true;rpc('forum_guest_thread',{p_cat:document.getElementById('foK').value,p_title:ti,p_body:bd,p_name:n,p_class:c||null,p_token:token('fo-tok')}).then(function(res){saveMe(n,c);HOME=null;
    if(res&&res.shown)go({t:String(res.id)});else{m.textContent=T.sent_wait;m.className='fo-msg ok';btn.hidden=true}})
   .catch(function(x){m.textContent=errMsg(x);m.className='fo-msg err'}).then(function(){btn.disabled=false})};
 }).catch(function(){fail(T.offline)});
}
function route(){var q=qs();if(q.t)topic(q.t);else if(q.new)newTopic();else list()}
window.addEventListener('popstate',route);
R.addEventListener('click',function(ev){var a=ev.target.closest&&ev.target.closest('a[href^="?"]');if(!a||ev.ctrlKey||ev.metaKey||ev.shiftKey)return;ev.preventDefault();var o={};a.getAttribute('href').slice(1).split('&').forEach(function(kv){if(!kv)return;var p=kv.split('=');o[decodeURIComponent(p[0])]=decodeURIComponent(p[1]||'')});go(o)});
route();
})();"""
