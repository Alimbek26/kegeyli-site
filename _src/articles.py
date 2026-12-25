# "Articles" (articles/), 4 languages: a professional learning library, apart from the informal blog (blog/).
# Teachers and the admin write in the portal (portal/articles.html); an article shows here once the admin publishes
# it (portal/sql/66-articles.sql). The page reads them live from Supabase (art_public_list / art_public_get),
# so no rebuild is needed.
#   articles/                 home: search, 10 category tiles, featured article, newest articles
#   articles/?c=<category>    one category (banner in its colour), filter by audience, sort
#   articles/?q=<words>       search        articles/?a=<audience>
#   articles/?p=<slug>        one article: contents, reading progress, author, sources, "was it useful?", share, related
# Categories live in portal/articles-core.js (shared with the portal); Markdown in portal/blog-core.js (escapes all).
# Styles: prefix ax-, in CSS below.
import json, os

SUB = "articles/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Maqalalar", "Articles", "Maqolalar", "Статьи")
DESC = L("Oqıwshılar hám ata-analar ushın qollanbalar: oqıw usılları, imtixanlar, universitetke kiriw, shet elde oqıw, kásip, ilim hám basqa temalar.",
         "Guides for students and parents: study skills, exams, university admission, study abroad, careers, science and more.",
         "O‘quvchilar va ota-onalar uchun qo‘llanmalar: o‘qish usullari, imtihonlar, universitetga kirish, chet elda o‘qish, kasb, fan va boshqalar.",
         "Пособия для учеников и родителей: навыки учёбы, экзамены, поступление, учёба за рубежом, профессии, наука и другое.")

T = {
 "lead": L("Muǵallimlerimiz hám mektep máslahátshisi tayarlaǵan ámeliy qollanbalar. Hár bir maqala tekserilip barıp járiyalanadı.",
           "Practical guides written by our teachers and the school counsellor. Every article is checked before it is published.",
           "O‘qituvchilarimiz va maktab maslahatchisi tayyorlagan amaliy qo‘llanmalar. Har bir maqola tekshirilib, so‘ng chop etiladi.",
           "Практические пособия от наших учителей и школьного консультанта. Каждая статья проверяется перед публикацией."),
 "search": L("Maqala, tema yamasa avtordı izlew…", "Search articles, topics or authors…", "Maqola, mavzu yoki muallifni qidirish…", "Поиск статей, тем или авторов…"),
 "cats_h": L("Temalar", "Topics", "Mavzular", "Темы"),
 "n_art": L("{n} maqala", "{n} articles", "{n} ta maqola", "Статей: {n}"),
 "soon": L("Tez arada", "Coming soon", "Tez orada", "Скоро"),
 "featured": L("Hápte maqalası", "Editor’s pick", "Hafta maqolasi", "Выбор редакции"),
 "latest": L("Eń jańa maqalalar", "Latest articles", "Eng yangi maqolalar", "Новые статьи"),
 "popular": L("Eń kóp oqılǵanlar", "Most read", "Eng ko‘p o‘qilganlar", "Самые читаемые"),
 "all": L("Barlıq maqalalar", "All articles", "Barcha maqolalar", "Все статьи"),
 "aud_all": L("Hámmesi", "All", "Hammasi", "Все"),
 "for": L("Kim ushın", "Who for", "Kim uchun", "Для кого"),
 "sort": L("Tártip", "Sort", "Tartib", "Сортировка"),
 "sort_new": L("Eń jańaları", "Newest", "Eng yangilari", "Новые"),
 "sort_read": L("Eń kóp oqılǵanlar", "Most read", "Eng ko‘p o‘qilganlar", "Самые читаемые"),
 "sort_useful": L("Eń paydalıları", "Most useful", "Eng foydalilari", "Самые полезные"),
 "more": L("Jáne kórsetiw", "Show more", "Yana ko‘rsatish", "Показать ещё"),
 "none_cat": L("Bul temada ele maqala joq. Tez arada qosıladı!", "No articles in this topic yet. Coming soon!", "Bu mavzuda hali maqola yo‘q. Tez orada qo‘shiladi!", "В этой теме пока нет статей. Скоро появятся!"),
 "none_q": L("Hesh nárse tabılmadı. Basqa sóz benen izlep kóriń.", "Nothing found. Try other words.", "Hech narsa topilmadi. Boshqa so‘z bilan qidirib ko‘ring.", "Ничего не найдено. Попробуйте другие слова."),
 "none_yet": L("Birinshi maqalalar tayarlanbaqta. Temalardı kórip shıǵıń — tez arada usı jerde boladı.", "The first articles are being prepared. Browse the topics — they will be here soon.",
               "Birinchi maqolalar tayyorlanmoqda. Mavzularni ko‘rib chiqing — tez orada shu yerda bo‘ladi.", "Первые статьи готовятся. Посмотрите темы — скоро они появятся здесь."),
 "results": L("«{q}» boyınsha {n} nátiyje", "{n} results for “{q}”", "«{q}» bo‘yicha {n} natija", "Результатов по «{q}»: {n}"),
 "clear": L("Tazalaw", "Clear", "Tozalash", "Сбросить"),
 "offline": L("Maqalalardı júklew múmkin bolmadı. Internetti tekserip, betti jańalań.", "Could not load the articles. Check your connection and refresh the page.",
              "Maqolalarni yuklab bo‘lmadi. Internetni tekshirib, sahifani yangilang.", "Не удалось загрузить статьи. Проверьте интернет и обновите страницу."),
 "notfound": L("Bul maqala tabılmadı yamasa endi kórinbeydi.", "This article was not found or is no longer shown.", "Bu maqola topilmadi yoki endi ko‘rinmaydi.", "Статья не найдена или больше не показывается."),
 "back": L("Barlıq maqalalar", "All articles", "Barcha maqolalar", "Все статьи"),
 "min": L("{n} min oqıw", "{n} min read", "{n} daq o‘qish", "{n} мин чтения"),
 "views": L("{n} ret oqıldı", "{n} reads", "{n} marta o‘qildi", "Прочтений: {n}"),
 "toc": L("Mazmunı", "Contents", "Mundarija", "Содержание"),
 "sources": L("Derekler", "Sources", "Manbalar", "Источники"),
 "updated": L("Jańalandı", "Updated", "Yangilandi", "Обновлено"),
 "lang_note": L("Maqala {l} tilinde jazılǵan.", "This article is written in {l}.", "Maqola {l} tilida yozilgan.", "Статья написана на {l} языке."),
 "useful_q": L("Bul maqala paydalı boldı ma?", "Was this article useful?", "Bu maqola foydali bo‘ldimi?", "Была ли статья полезной?"),
 "yes": L("Awa", "Yes", "Ha", "Да"), "no": L("Joq", "No", "Yo‘q", "Нет"),
 "thanks": L("Ráhmet! Pikirińiz avtorǵa járdem beredi.", "Thank you! Your answer helps the author.", "Rahmat! Fikringiz muallifga yordam beradi.", "Спасибо! Ваш ответ поможет автору."),
 "useful_n": L("{p}% oqıwshıǵa paydalı boldı", "{p}% of readers found it useful", "{p}% o‘quvchiga foydali bo‘ldi", "Полезно для {p}% читателей"),
 "share": L("Bólisiw", "Share", "Ulashish", "Поделиться"),
 "copy": L("Siltemeni kóshiriw", "Copy link", "Havolani nusxalash", "Копировать ссылку"),
 "copied": L("Silteme kóshirildi!", "Link copied!", "Havola nusxalandi!", "Ссылка скопирована!"),
 "print": L("Basıp shıǵarıw / PDF", "Print / PDF", "Chop etish / PDF", "Печать / PDF"),
 "related": L("Usı temadan taǵı", "More on this topic", "Shu mavzudan yana", "Ещё по этой теме"),
 "other_cats": L("Basqa temalar", "Other topics", "Boshqa mavzular", "Другие темы"),
 "write_h": L("Muǵallimlerge: óz tájiriybeńiz benen bólisiń", "Teachers: share what you know", "O‘qituvchilarga: tajribangiz bilan bo‘lishing", "Учителям: поделитесь опытом"),
 "write_p": L("Mektep portalında «Maqalalar» bóliminde jazıń. Mektep máslahátshisi tekserip, usı jerde járiyalaydı.",
              "Write in “Articles” in the school portal. The school counsellor checks it and publishes it here.",
              "Maktab portalida «Maqolalar» bo‘limida yozing. Maktab maslahatchisi tekshirib, shu yerda chop etadi.",
              "Напишите статью в разделе «Статьи» школьного портала. Школьный консультант проверит и опубликует её здесь."),
 "write": L("Maqala jazıw", "Write an article", "Maqola yozish", "Написать статью"),
 "blog_note": L("Erkin jazbalar, oy-pikirler hám mektep turmısı — mektep blogında.", "Informal posts, opinions and school life are on the school blog.",
                "Erkin yozuvlar, fikrlar va maktab hayoti — maktab blogida.", "Неформальные записи, мнения и жизнь школы — в школьном блоге."),
 "blog_go": L("Bloqqa ótiw", "Go to the blog", "Blogga o‘tish", "Перейти в блог"),
 "stats_a": L("maqala", "articles", "maqola", "статей"),
 "stats_w": L("avtor", "authors", "muallif", "авторов"),
 "stats_t": L("tema", "topics", "mavzu", "тем"),
 "home_h": L("Paydalı maqalalar", "Useful articles", "Foydali maqolalar", "Полезные статьи"),
 "teacher": L("Muǵallim", "Teacher", "O‘qituvchi", "Учитель"),
}
LANGNAME = {"kaa": L("qaraqalpaq", "Karakalpak", "qoraqalpoq", "каракалпакском"), "en": L("inglis", "English", "ingliz", "английском"),
            "uz": L("ózbek", "Uzbek", "o‘zbek", "узбекском"), "ru": L("orıs", "Russian", "rus", "русском")}
MONTHS = [["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"],
          ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
          ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"],
          ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]]
ROOT = ("", "en/", "uz/", "ru/")
_HERE = os.path.dirname(os.path.abspath(__file__))


def _read(name):
    return open(os.path.join(_HERE, "..", "portal", name), encoding="utf-8").read()


def body(i, lang, sb_url, sb_key, up, blog_href):
    tx = {k: v[i] for k, v in T.items()}
    data = {"t": tx, "lang": lang, "months": MONTHS[i], "sb": [sb_url, sb_key], "portal": up + "portal/articles.html",
            "langname": {k: v[i] for k, v in LANGNAME.items()}, "blog": blog_href,
            "site": "https://kegeyliqm.uz/" + ROOT[i] + SUB}
    return (CSS + '<div id="ax" class="ax-app" aria-live="polite"><div class="ax-skel"><div></div><div></div><div></div></div>'
            f'<noscript><p>{tx["offline"]}</p></noscript></div>'
            f'<script>{_read("blog-core.js")}</script><script>{_read("articles-core.js")}</script>'
            f'<script>var AXD={json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script><script>{JS}</script>')


JS = r"""(function(){
var D=AXD,T=D.t,R=document.getElementById('ax'),U=D.sb[0]+'/rest/v1/rpc/',K=D.sb[1],
H={'Content-Type':'application/json',apikey:K,Authorization:'Bearer '+K},LIST=null,SHOWN=12,BASE=document.title,
DESC0=(document.querySelector('meta[name=description]')||{}).content||'',HEAD=document.querySelector('.pagehead');
function e(x){return BLOG.esc(x)}
function f(s,o){return String(s).replace(/\{(\w+)\}/g,function(_,k){return o[k]})}
function date(ts){var d=new Date(new Date(ts).getTime()+5*3600e3);return D.lang==='en'?D.months[d.getUTCMonth()]+' '+d.getUTCDate()+', '+d.getUTCFullYear():d.getUTCDate()+(D.lang==='ru'?' ':'-')+D.months[d.getUTCMonth()]+' '+d.getUTCFullYear()}
function ini(n){return String(n||'?').split(/\s+/).slice(0,2).map(function(w){return w.charAt(0)}).join('').toUpperCase()}
function rpc(n,b){return fetch(U+n,{method:'POST',headers:H,body:JSON.stringify(b||{})}).then(function(r){return r.text().then(function(t){var j=null;try{j=t?JSON.parse(t):null}catch(_){}if(!r.ok)throw new Error((j&&j.message)||'err');return j})})}
function qs(){var o={};location.search.replace(/^\?/,'').split('&').forEach(function(kv){if(!kv)return;var p=kv.split('=');o[decodeURIComponent(p[0])]=decodeURIComponent((p[1]||'').replace(/\+/g,' '))});return o}
function link(q){var s=Object.keys(q).filter(function(k){return q[k]}).map(function(k){return encodeURIComponent(k)+'='+encodeURIComponent(q[k])}).join('&');return location.pathname+(s?'?'+s:'')}
function go(q){history.pushState(null,'',link(q));route();window.scrollTo(0,0)}
function norm(s){return String(s||'').toLowerCase().replace(/[áà]/g,'a').replace(/[ǵğ]/g,'g').replace(/[ıí]/g,'i').replace(/ń/g,'n').replace(/ó/g,'o').replace(/[úü]/g,'u').replace(/[ʻʼ‘’'`]/g,'')}
/* translations are published in one transaction, so they share the time and category: list one, in the page language */
function oneLang(L){var k={},o=[];L.forEach(function(p){var g=p.at+'|'+p.cat,i=k[g];if(i===undefined){k[g]=o.length;o.push(p)}else if(p.lang===D.lang||(p.lang==='en'&&o[i].lang!==D.lang))o[i]=p});return o}
function load(){if(LIST)return Promise.resolve(LIST);return rpc('art_public_list').then(function(l){LIST=oneLang(l||[]);return LIST})}
function meta(title,desc){document.title=title?title+' · '+BASE:BASE;var m=document.querySelector('meta[name=description]');if(m)m.content=desc||DESC0}
function token(){var t=null;try{t=localStorage.getItem('ax-token')}catch(_){}if(!t){t='';for(var i=0;i<32;i++)t+='abcdefghijklmnopqrstuvwxyz0123456789'.charAt(Math.floor(Math.random()*36));try{localStorage.setItem('ax-token',t)}catch(_){}}return t}
function myVote(id){try{return(JSON.parse(localStorage.getItem('ax-votes')||'{}'))[id]}catch(_){return undefined}}
function setVote(id,v){try{var o=JSON.parse(localStorage.getItem('ax-votes')||'{}');o[id]=v;localStorage.setItem('ax-votes',JSON.stringify(o))}catch(_){}}
var CK=Object.keys(ART.CATS);
function cs(c){return'--c:'+ART.catColor(c)}
function chip(c,tag){tag=tag||'a';return'<'+tag+(tag==='a'?' href="?c='+c+'"':'')+' class="ax-chip" style="'+cs(c)+'"><span aria-hidden="true">'+ART.catIcon(c)+'</span>'+e(ART.catName(c,D.lang))+'</'+tag+'>'}
function pic(p){return p.cover?'<img src="'+e(p.cover)+'" alt="" loading="lazy" decoding="async">':'<span class="ax-ph" aria-hidden="true">'+ART.catIcon(p.cat)+'</span>'}
function useful(p){var n=(p.yes||0)+(p.no||0);return n>=3?Math.round(100*(p.yes||0)/n):null}
function card(p){var u='?p='+encodeURIComponent(p.slug),pc=useful(p);
 return'<article class="ax-card" style="'+cs(p.cat)+'"><a class="ax-cimg" href="'+u+'" tabindex="-1" aria-hidden="true">'+pic(p)+'</a><div class="ax-cb">'+
 '<div class="ax-ctop">'+chip(p.cat)+(p.aud&&p.aud!=='all'?'<span class="ax-aud">'+e(ART.audName(p.aud,D.lang))+'</span>':'')+'</div>'+
 '<h3><a href="'+u+'">'+e(p.title)+'</a></h3>'+(p.summary?'<p>'+e(p.summary)+'</p>':'')+
 '<div class="ax-cf"><span class="ax-av">'+e(ini(p.author))+'</span><span class="ax-who"><b>'+e(p.author||'')+'</b><small>'+e(date(p.at))+' · '+e(f(T.min,{n:p.min}))+'</small></span>'+
 (pc!==null?'<span class="ax-pc" title="'+e(f(T.useful_n,{p:pc}))+'">👍 '+pc+'%</span>':'')+'</div></div></article>'}

/* ---------- home and lists ---------- */
function home(){
 var q=qs();if(HEAD)HEAD.hidden=false;
 load().then(function(L){
  if(qs().p)return;
  var cnt={};L.forEach(function(p){cnt[p.cat]=(cnt[p.cat]||0)+1});
  var words=norm(q.q||'').split(/\s+/).filter(Boolean),cat=ART.CATS[q.c]?q.c:'',aud=q.a||'',sort=q.s||'new';
  var F=L.filter(function(p){if(cat&&p.cat!==cat)return false;if(aud&&p.aud!==aud&&p.aud!=='all')return false;
   if(words.length){var hay=norm([p.title,p.summary,p.author,p.atitle,(p.tags||[]).join(' '),ART.catName(p.cat,D.lang)].join(' '));for(var i=0;i<words.length;i++)if(hay.indexOf(words[i])<0)return false}return true});
  F.sort(function(a,b){return sort==='read'?(b.views-a.views):sort==='useful'?((useful(b)||0)-(useful(a)||0)||b.views-a.views):(new Date(b.at)-new Date(a.at))});
  var authors={};L.forEach(function(p){if(p.author)authors[p.author]=1});
  var search='<form class="ax-search" role="search" id="axF"><span aria-hidden="true">🔎</span><input type="search" id="axQ" value="'+e(q.q||'')+'" placeholder="'+e(T.search)+'" aria-label="'+e(T.search)+'"><button type="submit" class="ax-sbtn" aria-label="'+e(T.search)+'">→</button></form>';
  var filters='<div class="ax-bar"><div class="ax-auds" role="group" aria-label="'+e(T.for)+'">'+['','all','g5_8','g9_11','parents','teachers'].filter(function(a){return a!=='all'}).map(function(a){
    return'<a class="ax-pill'+(aud===a?' on':'')+'" href="'+e(link({c:cat,q:q.q,a:a,s:q.s}))+'">'+e(a?ART.audName(a,D.lang):T.aud_all)+'</a>'}).join('')+'</div>'+
   '<label class="ax-sort"><span class="vh">'+e(T.sort)+'</span><select id="axS" aria-label="'+e(T.sort)+'">'+[['new',T.sort_new],['read',T.sort_read],['useful',T.sort_useful]].map(function(o){return'<option value="'+o[0]+'"'+(sort===o[0]?' selected':'')+'>'+e(o[1])+'</option>'}).join('')+'</select></label></div>';
  var grid=function(A){return A.length?'<div class="ax-grid">'+A.slice(0,SHOWN).map(card).join('')+'</div>'+(A.length>SHOWN?'<p class="ax-more"><button type="button" class="ax-btn" id="axMore">'+e(T.more)+'</button></p>':''):''};
  var out;
  if(cat){
   meta(ART.catName(cat,D.lang),ART.catDesc(cat,D.lang));if(HEAD)HEAD.hidden=true;
   out='<p class="ax-crumb"><a href="'+location.pathname+'">← '+e(T.back)+'</a></p>'+
    '<header class="ax-banner" style="'+cs(cat)+'"><span class="ax-bic" aria-hidden="true">'+ART.catIcon(cat)+'</span><div><h1>'+e(ART.catName(cat,D.lang))+'</h1><p>'+e(ART.catDesc(cat,D.lang))+'</p><span class="ax-bn">'+e(f(T.n_art,{n:cnt[cat]||0}))+'</span></div></header>'+
    search+filters+(grid(F)||'<div class="ax-empty"><span aria-hidden="true">'+ART.catIcon(cat)+'</span><p>'+e(cnt[cat]?T.none_q:T.none_cat)+'</p></div>')+
    '<h2 class="ax-h2">'+e(T.other_cats)+'</h2><div class="ax-rail">'+CK.filter(function(c){return c!==cat}).map(function(c){return'<a class="ax-mini" style="'+cs(c)+'" href="?c='+c+'"><span aria-hidden="true">'+ART.catIcon(c)+'</span><b>'+e(ART.catName(c,D.lang))+'</b><small>'+(cnt[c]?e(f(T.n_art,{n:cnt[c]})):e(T.soon))+'</small></a>'}).join('')+'</div>';
  }else if(words.length||aud){
   meta('',DESC0);
   out='<div class="ax-top">'+search+'</div>'+filters+(words.length?'<p class="ax-res">'+e(f(T.results,{n:F.length,q:q.q}))+' <a href="'+location.pathname+'">✕ '+e(T.clear)+'</a></p>':'')+
    (grid(F)||'<div class="ax-empty"><span aria-hidden="true">🔎</span><p>'+e(T.none_q)+'</p></div>');
  }else{
   meta('',DESC0);
   var feat=L.filter(function(p){return p.featured})[0]||null,newest=L.filter(function(p){return!feat||p.id!==feat.id});
   var pop=L.slice().sort(function(a,b){return b.views-a.views}).slice(0,5);
   out='<div class="ax-top"><p class="ax-lead">'+e(T.lead)+'</p>'+search+
    (L.length?'<div class="ax-stats"><span><b>'+L.length+'</b> '+e(T.stats_a)+'</span><span><b>'+Object.keys(authors).length+'</b> '+e(T.stats_w)+'</span><span><b>'+CK.length+'</b> '+e(T.stats_t)+'</span></div>':'')+'</div>'+
    '<h2 class="ax-h2">'+e(T.cats_h)+'</h2><div class="ax-cats">'+CK.map(function(c){return'<a class="ax-cat" style="'+cs(c)+'" href="?c='+c+'"><span class="ax-cic" aria-hidden="true">'+ART.catIcon(c)+'</span><b>'+e(ART.catName(c,D.lang))+'</b><small>'+e(ART.catDesc(c,D.lang))+'</small><span class="ax-cn">'+(cnt[c]?e(f(T.n_art,{n:cnt[c]})):e(T.soon))+' →</span></a>'}).join('')+'</div>'+
    (feat?'<a class="ax-feat" style="'+cs(feat.cat)+'" href="?p='+encodeURIComponent(feat.slug)+'"><span class="ax-fimg">'+pic(feat)+'</span><span class="ax-fb"><span class="ax-badge">★ '+e(T.featured)+'</span>'+chip(feat.cat,'span')+
      '<b class="ax-ft">'+e(feat.title)+'</b>'+(feat.summary?'<span class="ax-fs">'+e(feat.summary)+'</span>':'')+'<span class="ax-fm"><span class="ax-av">'+e(ini(feat.author))+'</span>'+e(feat.author||'')+' · '+e(f(T.min,{n:feat.min}))+'</span></span></a>':'')+
    (L.length?'<div class="ax-cols"><section><h2 class="ax-h2">'+e(T.latest)+'</h2>'+grid(newest)+'</section>'+
      (L.length>=4?'<aside class="ax-pop"><h2 class="ax-h2">'+e(T.popular)+'</h2><ol>'+pop.map(function(p,n){return'<li><span class="ax-pn">'+(n+1)+'</span><a href="?p='+encodeURIComponent(p.slug)+'"><b>'+e(p.title)+'</b><small>'+e(ART.catName(p.cat,D.lang))+' · '+e(f(T.min,{n:p.min}))+'</small></a></li>'}).join('')+'</ol></aside>':'')+'</div>'
     :'<div class="ax-empty"><span aria-hidden="true">📖</span><p>'+e(T.none_yet)+'</p></div>')+
    '<div class="ax-ctas"><a class="ax-cta" href="'+e(D.portal)+'#write"><span aria-hidden="true">🖋️</span><span><b>'+e(T.write_h)+'</b><small>'+e(T.write_p)+'</small></span><span class="ax-go">'+e(T.write)+' →</span></a>'+
    '<a class="ax-cta ax-cta2" href="'+e(D.blog)+'"><span aria-hidden="true">✍️</span><span><small>'+e(T.blog_note)+'</small></span><span class="ax-go">'+e(T.blog_go)+' →</span></a></div>';
  }
  R.innerHTML=out;wire(F);
 }).catch(function(){R.innerHTML='<div class="ax-empty"><span aria-hidden="true">📡</span><p>'+e(T.offline)+'</p></div>'})}
function wire(F){
 var fm=document.getElementById('axF');if(fm)fm.onsubmit=function(ev){ev.preventDefault();var q=qs();go({c:q.c,a:q.a,s:q.s,q:document.getElementById('axQ').value.trim()})};
 var s=document.getElementById('axS');if(s)s.onchange=function(){var q=qs();q.s=s.value==='new'?'':s.value;go(q)};
 var m=document.getElementById('axMore');if(m)m.onclick=function(){SHOWN+=12;route()};
 R.querySelectorAll('a[href^="?"],.ax-pill,.ax-crumb a,.ax-res a').forEach(function(a){a.addEventListener('click',function(ev){if(ev.ctrlKey||ev.metaKey||ev.shiftKey)return;ev.preventDefault();history.pushState(null,'',a.getAttribute('href'));SHOWN=12;route();window.scrollTo(0,0)})});
}

/* ---------- one article ---------- */
function article(slug){
 if(HEAD)HEAD.hidden=true;
 R.innerHTML='<div class="ax-skel"><div></div><div></div><div></div></div>';
 rpc('art_public_get',{p_slug:slug}).then(function(p){
  if(qs().p!==slug)return; /* the reader has already gone to another page */
  if(!p){R.innerHTML='<div class="ax-empty"><span aria-hidden="true">🔎</span><p>'+e(T.notfound)+'</p><p><a class="ax-btn" href="'+location.pathname+'">'+e(T.back)+'</a></p></div>';return}
  meta(p.title,p.summary||BLOG.plain(p.body).slice(0,160));
  var v=myVote(p.id),pc=useful(p),url=D.site+'?p='+encodeURIComponent(p.slug);
  var src=String(p.sources||'').split(/\n+/).map(function(x){return x.trim().replace(/^[-*•\d.)\s]+/,'')}).filter(Boolean);
  var edited=p.edited&&new Date(p.edited)-new Date(p.at)>864e5;
  R.innerHTML='<div class="ax-prog" aria-hidden="true"><i id="axBar"></i></div>'+
   '<p class="ax-crumb"><a href="'+location.pathname+'">'+e(T.back)+'</a> <span aria-hidden="true">›</span> <a href="?c='+e(p.cat)+'">'+e(ART.catName(p.cat,D.lang))+'</a></p>'+
   '<article class="ax-art" style="'+cs(p.cat)+'"><header class="ax-ah"><div class="ax-ctop">'+chip(p.cat)+(p.aud&&p.aud!=='all'?'<span class="ax-aud">'+e(ART.audName(p.aud,D.lang))+'</span>':'')+'</div>'+
   '<h1>'+e(p.title)+'</h1>'+(p.summary?'<p class="ax-al">'+e(p.summary)+'</p>':'')+
   '<div class="ax-byl"><span class="ax-av big">'+e(ini(p.author))+'</span><span class="ax-who"><b>'+e(p.author||'')+'</b><small>'+e(p.atitle||T.teacher)+'</small></span>'+
   '<span class="ax-am"><span>📅 '+e(date(p.at))+'</span>'+(edited?'<span>↻ '+e(T.updated)+' '+e(date(p.edited))+'</span>':'')+'<span>⏱ '+e(f(T.min,{n:p.min}))+'</span><span>👁 '+e(f(T.views,{n:p.views}))+'</span></span></div></header>'+
   (p.cover?'<figure class="ax-cover"><img src="'+e(p.cover)+'" alt=""></figure>':'')+
   '<div class="ax-lay"><nav class="ax-toc" id="axToc" aria-label="'+e(T.toc)+'" hidden><b>'+e(T.toc)+'</b><ol></ol></nav>'+
   '<div class="ax-main">'+(p.lang!==D.lang&&D.langname[p.lang]?'<p class="ax-ln">🌐 '+e(f(T.lang_note,{l:D.langname[p.lang]}))+'</p>':'')+
   '<div class="ax-body" id="axBody" lang="'+e(p.lang==='kaa'?'kaa':p.lang)+'">'+BLOG.md(p.body)+'</div>'+
   ((p.tags||[]).length?'<p class="ax-tags">'+p.tags.map(function(x){return'<a href="?q='+encodeURIComponent(x)+'">#'+e(x)+'</a>'}).join('')+'</p>':'')+
   (src.length?'<section class="ax-src"><h2>📎 '+e(T.sources)+'</h2><ol>'+src.map(function(x){return'<li>'+BLOG.md(x).replace(/^<p>|<\/p>$/g,'')+'</li>'}).join('')+'</ol></section>':'')+
   '<section class="ax-vote" id="axVote"><b>'+e(T.useful_q)+'</b><span class="ax-vb"><button type="button" data-v="1" class="'+(v===true?'on':'')+'">👍 '+e(T.yes)+'</button><button type="button" data-v="0" class="'+(v===false?'on':'')+'">👎 '+e(T.no)+'</button></span>'+
   '<small id="axVn">'+(v!==undefined?e(T.thanks):pc!==null?e(f(T.useful_n,{p:pc})):'')+'</small></section>'+
   '<div class="ax-share"><b>'+e(T.share)+':</b><a class="ax-btn" target="_blank" rel="noopener" href="https://t.me/share/url?url='+encodeURIComponent(url)+'&text='+encodeURIComponent(p.title)+'">✈️ Telegram</a>'+
   '<button type="button" class="ax-btn" id="axCopy">🔗 '+e(T.copy)+'</button><button type="button" class="ax-btn" id="axPrint">🖨 '+e(T.print)+'</button></div>'+
   '</div></div></article><div id="axRel"></div>';
  // contents from the headings
  var hs=document.querySelectorAll('#axBody h2,#axBody h3'),toc=document.getElementById('axToc');
  if(hs.length>=2){toc.querySelector('ol').innerHTML=[].map.call(hs,function(h,n){h.id='s'+(n+1);return'<li class="'+(h.tagName==='H3'?'sub':'')+'"><a href="#s'+(n+1)+'">'+e(h.textContent)+'</a></li>'}).join('');toc.hidden=false;
   toc.querySelectorAll('a').forEach(function(a){a.onclick=function(ev){ev.preventDefault();var t=document.getElementById(a.getAttribute('href').slice(1));if(t)t.scrollIntoView({behavior:'smooth'})}})}
  else document.querySelector('.ax-lay').classList.add('one');
  var bar=document.getElementById('axBar'),art=document.querySelector('.ax-art');
  var onS=function(){if(!document.body.contains(bar)){window.removeEventListener('scroll',onS);return}var r=art.getBoundingClientRect(),h=r.height-innerHeight;bar.style.width=Math.max(0,Math.min(100,h>0?-r.top/h*100:100))+'%';
   if(toc&&!toc.hidden){var cur=null;hs.forEach(function(h){if(h.getBoundingClientRect().top<120)cur=h.id});toc.querySelectorAll('a').forEach(function(a){a.classList.toggle('on',a.getAttribute('href')==='#'+cur)})}};
  window.addEventListener('scroll',onS,{passive:true});onS();
  document.querySelectorAll('#axVote [data-v]').forEach(function(b){b.onclick=function(){var yes=b.dataset.v==='1';
   document.querySelectorAll('#axVote [data-v]').forEach(function(x){x.classList.toggle('on',x===b)});setVote(p.id,yes);document.getElementById('axVn').textContent=T.thanks;
   rpc('art_vote',{p_id:p.id,p_token:token(),p_useful:yes}).catch(function(){})}});
  document.getElementById('axCopy').onclick=function(){var b=this;(navigator.clipboard?navigator.clipboard.writeText(url):Promise.reject()).then(function(){b.textContent='✓ '+T.copied}).catch(function(){prompt(T.copy,url)})};
  document.getElementById('axPrint').onclick=function(){window.print()};
  R.querySelectorAll('.ax-crumb a,.ax-chip,.ax-tags a').forEach(function(a){a.addEventListener('click',function(ev){if(ev.ctrlKey||ev.metaKey)return;ev.preventDefault();history.pushState(null,'',a.getAttribute('href'));route();window.scrollTo(0,0)})});
  load().then(function(L){var rel=L.filter(function(x){return x.cat===p.cat&&x.id!==p.id}).slice(0,3);
   if(rel.length){var box=document.getElementById('axRel');box.innerHTML='<h2 class="ax-h2">'+e(T.related)+'</h2><div class="ax-grid">'+rel.map(card).join('')+'</div>';
    box.querySelectorAll('a[href^="?"]').forEach(function(a){a.addEventListener('click',function(ev){if(ev.ctrlKey||ev.metaKey)return;ev.preventDefault();history.pushState(null,'',a.getAttribute('href'));route();window.scrollTo(0,0)})})}}).catch(function(){});
 }).catch(function(){if(qs().p===slug)R.innerHTML='<div class="ax-empty"><span aria-hidden="true">📡</span><p>'+e(T.offline)+'</p></div>'})}

function route(){var q=qs();if(q.p)article(q.p);else home()}
window.addEventListener('popstate',route);
route();
})();"""

CSS = """<style>
.ax-app{--r:20px;margin-bottom:40px}
.ax-skel{display:grid;gap:14px}.ax-skel div{height:110px;border-radius:var(--r);background:linear-gradient(90deg,var(--tealbg),var(--line),var(--tealbg));background-size:200% 100%;animation:axSk 1.4s infinite}
@keyframes axSk{to{background-position:-200% 0}}
.ax-top{text-align:center;padding:8px 0 6px}
.ax-lead{margin:0 auto 18px;max-width:60ch;color:var(--soft);font-size:17.5px}
.ax-search{display:flex;align-items:center;gap:10px;max-width:640px;margin:0 auto;padding:6px 6px 6px 18px;border-radius:999px;background:var(--card);border:1.5px solid var(--line);box-shadow:0 10px 30px -18px rgba(10,40,50,.45)}
.ax-search:focus-within{border-color:var(--teal)}
.ax-search input{flex:1;border:0;background:transparent;font:inherit;color:var(--ink);min-height:44px;outline:none}
.ax-sbtn{width:44px;height:44px;border-radius:50%;border:0;background:var(--teal);color:#fff;font-size:20px;cursor:pointer}
.ax-stats{display:flex;justify-content:center;flex-wrap:wrap;gap:8px 26px;margin:16px 0 0;color:var(--soft);font-size:15px}.ax-stats b{color:var(--ink);font:700 20px Inter Tight,Inter,sans-serif;margin-right:4px}
.ax-h2{font-size:clamp(20px,2.4vw,26px);margin:38px 0 16px;color:var(--ink)}
.ax-cats{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px}
.ax-cat{position:relative;display:flex;flex-direction:column;gap:6px;padding:20px 18px 16px;border-radius:var(--r);text-decoration:none;color:var(--ink);background:linear-gradient(160deg,color-mix(in srgb,var(--c) 13%,var(--card)),var(--card) 70%);border:1px solid color-mix(in srgb,var(--c) 26%,var(--line));overflow:hidden;transition:transform .2s,box-shadow .2s}
.ax-cat:hover{transform:translateY(-3px);box-shadow:0 16px 34px -20px color-mix(in srgb,var(--c) 70%,transparent)}
.ax-cic{display:grid;place-items:center;width:50px;height:50px;border-radius:15px;font-size:26px;background:color-mix(in srgb,var(--c) 18%,transparent);margin-bottom:4px}
.ax-cat b{font:600 16.5px/1.25 Inter Tight,Inter,sans-serif}.ax-cat small{color:var(--soft);font-size:14px;line-height:1.45;flex:1}
.ax-cn{font-size:13.5px;font-weight:700;color:var(--c);margin-top:6px}
:root[data-theme=dark] .ax-cn,:root[data-theme=dark] .ax-chip{color:color-mix(in srgb,var(--c) 55%,#fff)}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]) .ax-cn,:root:not([data-theme=light]) .ax-chip{color:color-mix(in srgb,var(--c) 55%,#fff)}}
.ax-chip{display:inline-flex;align-items:center;gap:6px;padding:4px 11px;border-radius:999px;font-size:13px;font-weight:600;text-decoration:none;color:var(--c);background:color-mix(in srgb,var(--c) 12%,transparent)}
.ax-aud{display:inline-flex;padding:4px 10px;border-radius:999px;font-size:12.5px;font-weight:600;color:var(--soft);border:1px solid var(--line)}
.ax-ctop{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.ax-feat{display:grid;grid-template-columns:1.2fr 1fr;margin:34px 0 0;border-radius:24px;overflow:hidden;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);box-shadow:0 18px 50px -30px rgba(10,40,50,.5);transition:transform .2s}
.ax-feat:hover{transform:translateY(-2px)}
.ax-fimg{display:block;min-height:300px;background:linear-gradient(135deg,color-mix(in srgb,var(--c) 30%,var(--card)),color-mix(in srgb,var(--c) 8%,var(--card)))}
.ax-fimg img{width:100%;height:100%;object-fit:cover;display:block}.ax-fimg .ax-ph{font-size:96px}
.ax-fb{display:flex;flex-direction:column;align-items:flex-start;gap:12px;justify-content:center;padding:clamp(22px,3vw,40px)}
.ax-badge{font-size:12.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#8a5a00;background:#fdf1d6;padding:5px 12px;border-radius:999px}
.ax-ft{font:700 clamp(22px,2.6vw,32px)/1.18 Inter Tight,Inter,sans-serif}.ax-fs{color:var(--soft)}
.ax-fm{display:flex;align-items:center;gap:10px;font-size:14px;color:var(--soft)}
.ax-ph{display:grid;place-items:center;width:100%;height:100%;font-size:56px}
.ax-cols{display:grid;grid-template-columns:1fr 300px;gap:30px;align-items:start}
.ax-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:18px}
.ax-cols .ax-grid{grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}
.ax-card{display:flex;flex-direction:column;border-radius:var(--r);overflow:hidden;background:var(--card);border:1px solid var(--line);border-top:4px solid var(--c);transition:transform .2s,box-shadow .2s}
.ax-card:hover{transform:translateY(-3px);box-shadow:0 18px 36px -24px rgba(10,40,50,.55)}
.ax-cimg{display:block;aspect-ratio:16/9;background:linear-gradient(135deg,color-mix(in srgb,var(--c) 22%,var(--card)),color-mix(in srgb,var(--c) 6%,var(--card)));overflow:hidden}
.ax-cimg img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .35s}.ax-card:hover .ax-cimg img{transform:scale(1.04)}
.ax-cb{display:flex;flex-direction:column;gap:10px;padding:16px 18px 18px;flex:1}
.ax-cb h3{font-size:18px;line-height:1.3;margin:0}.ax-cb h3 a{color:var(--ink);text-decoration:none}.ax-cb h3 a:hover{color:var(--teal)}
.ax-cb p{margin:0;color:var(--soft);font-size:15px;line-height:1.5;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.ax-cf{display:flex;align-items:center;gap:10px;margin-top:auto;padding-top:8px;border-top:1px dashed var(--line)}
.ax-av{display:inline-grid;place-items:center;flex:none;width:34px;height:34px;border-radius:50%;font-size:13px;font-weight:700;color:#fff;background:linear-gradient(135deg,var(--c,#0b5f78),color-mix(in srgb,var(--c,#0b5f78) 55%,#000))}
.ax-av.big{width:48px;height:48px;font-size:17px}
.ax-who{display:flex;flex-direction:column;line-height:1.25;flex:1}.ax-who b{font-size:14px}.ax-who small{color:var(--soft);font-size:12.5px}
.ax-pc{font-size:12.5px;font-weight:700;color:#15803d;white-space:nowrap}
.ax-pop{position:sticky;top:90px;padding:4px 20px 14px;border-radius:var(--r);background:var(--tealbg)}
.ax-pop .ax-h2{margin-top:18px}.ax-pop ol{list-style:none;margin:0;padding:0;display:grid;gap:14px}
.ax-pop li{display:flex;gap:12px}.ax-pop a{display:flex;flex-direction:column;text-decoration:none;color:var(--ink)}.ax-pop a:hover b{color:var(--teal)}
.ax-pop b{font-size:15px;line-height:1.35}.ax-pop small{color:var(--soft);font-size:12.5px}
.ax-pn{flex:none;font:700 24px/1 Inter Tight,Inter,sans-serif;color:color-mix(in srgb,var(--teal) 45%,transparent);width:28px}
.ax-ctas{display:grid;grid-template-columns:1.4fr 1fr;gap:14px;margin-top:40px}
.ax-cta{display:flex;align-items:center;gap:16px;padding:20px 22px;border-radius:var(--r);text-decoration:none;color:#fff;background:linear-gradient(120deg,#0b5f78,#0e7490 60%,#15803d)}
.ax-cta>span:first-child{font-size:34px}.ax-cta b{display:block;font-size:17px}.ax-cta small{display:block;opacity:.9;font-size:14px;line-height:1.45}
.ax-cta2{color:var(--ink);background:var(--card);border:1px solid var(--line)}.ax-cta2 small{color:var(--soft);opacity:1}
.ax-go{margin-left:auto;white-space:nowrap;font-weight:700;font-size:14.5px}
.ax-empty{text-align:center;padding:40px 20px;border-radius:var(--r);border:2px dashed var(--line);margin:18px 0;color:var(--soft)}.ax-empty>span{font-size:44px;display:block;margin-bottom:8px}.ax-empty p{margin:0 auto 10px}
.ax-btn{display:inline-flex;align-items:center;gap:6px;min-height:42px;padding:0 16px;border-radius:999px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:600 14.5px Inter,sans-serif;text-decoration:none;cursor:pointer}
.ax-btn:hover{border-color:var(--teal);color:var(--teal)}
.ax-more{text-align:center;margin:22px 0 0}
.ax-bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin:22px 0 18px}
.ax-auds{display:flex;flex-wrap:wrap;gap:6px}
.ax-pill{padding:7px 14px;border-radius:999px;border:1px solid var(--line);text-decoration:none;color:var(--ink);font-size:14px;font-weight:500}
.ax-pill.on{background:var(--teal);border-color:var(--teal);color:#fff}
.ax-sort select{min-height:40px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);padding:0 12px;font:inherit;font-size:14.5px}
.ax-res{color:var(--soft)}.ax-res a{margin-left:8px}
.ax-crumb{margin:0 0 14px;font-size:14.5px;color:var(--soft)}.ax-crumb a{text-decoration:none;font-weight:600}
.ax-banner{display:flex;gap:22px;align-items:center;padding:clamp(22px,4vw,40px);border-radius:26px;margin-bottom:24px;color:#fff;background:linear-gradient(125deg,var(--c),color-mix(in srgb,var(--c) 60%,#0b1a20));box-shadow:0 20px 50px -30px var(--c)}
.ax-banner h1{color:#fff;font-size:clamp(26px,4vw,42px);margin:0 0 6px}.ax-banner p{margin:0 0 10px;opacity:.92;font-size:17px}
.ax-bic{display:grid;place-items:center;flex:none;width:clamp(64px,9vw,92px);aspect-ratio:1;border-radius:24px;font-size:clamp(34px,5vw,50px);background:rgba(255,255,255,.18)}
.ax-bn{display:inline-block;font-size:13.5px;font-weight:700;padding:4px 12px;border-radius:999px;background:rgba(255,255,255,.2)}
.ax-rail{display:flex;gap:10px;overflow-x:auto;padding-bottom:8px;scroll-snap-type:x mandatory}
.ax-mini{flex:none;scroll-snap-align:start;display:flex;flex-direction:column;gap:2px;width:170px;padding:14px;border-radius:16px;text-decoration:none;color:var(--ink);background:color-mix(in srgb,var(--c) 10%,var(--card));border:1px solid color-mix(in srgb,var(--c) 22%,var(--line))}
.ax-mini span{font-size:24px}.ax-mini b{font-size:14px;line-height:1.3}.ax-mini small{color:var(--soft);font-size:12.5px}
.ax-prog{position:fixed;left:0;right:0;top:0;height:4px;z-index:9;background:transparent}.ax-prog i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--gold),var(--red))}
.ax-art{max-width:1080px;margin:0 auto}
.ax-ah{max-width:760px;margin:0 auto;text-align:center}.ax-ah .ax-ctop{justify-content:center;margin-bottom:14px}
.ax-ah h1{font-size:clamp(28px,4.4vw,46px);line-height:1.12;margin:0 0 14px}
.ax-al{font-size:clamp(17px,1.8vw,20px);color:var(--soft);margin:0 auto 22px;max-width:62ch}
.ax-byl{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:12px 14px;padding:14px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);text-align:left}
.ax-byl .ax-who{flex:none}.ax-byl .ax-who b{font-size:15.5px}
.ax-am{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:13.5px;color:var(--soft);margin-left:10px}
.ax-cover{margin:26px auto 0;max-width:1080px;border-radius:24px;overflow:hidden}.ax-cover img{width:100%;max-height:520px;object-fit:cover;display:block}
.ax-lay{display:grid;grid-template-columns:230px minmax(0,1fr);gap:40px;margin-top:30px}.ax-lay.one{grid-template-columns:minmax(0,760px);justify-content:center}
.ax-toc{position:sticky;top:90px;align-self:start;font-size:14px;padding-left:14px;border-left:3px solid color-mix(in srgb,var(--c) 35%,var(--line))}
.ax-toc b{display:block;font-size:12.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--soft);margin-bottom:10px}
.ax-toc ol{list-style:none;margin:0;padding:0;display:grid;gap:8px}.ax-toc li.sub{padding-left:12px;font-size:13.5px}
.ax-toc a{color:var(--soft);text-decoration:none;line-height:1.35;display:block}.ax-toc a:hover,.ax-toc a.on{color:var(--c);font-weight:600}
.ax-main{max-width:760px}
.ax-ln{font-size:14px;color:var(--soft);background:var(--tealbg);padding:8px 14px;border-radius:12px}
.ax-body{font-size:18px;line-height:1.75}
.ax-body p{max-width:none;margin:0 0 1.15em}
.ax-body h2{font-size:clamp(22px,2.6vw,28px);color:var(--ink);margin:1.6em 0 .55em;scroll-margin-top:90px;padding-left:14px;border-left:5px solid var(--c)}
.ax-body h3{font-size:20px;margin:1.4em 0 .5em;scroll-margin-top:90px}
.ax-body ul,.ax-body ol{padding-left:1.4em;margin:0 0 1.15em}.ax-body li{margin:.3em 0}.ax-body li::marker{color:var(--c);font-weight:700}
.ax-body blockquote{margin:1.4em 0;padding:16px 20px;border-radius:0 16px 16px 0;border-left:5px solid var(--c);background:color-mix(in srgb,var(--c) 8%,var(--card));font-size:18.5px}
.ax-body figure{margin:1.6em 0}.ax-body figure img{width:100%;border-radius:16px;display:block}.ax-body figcaption{font-size:14px;color:var(--soft);text-align:center;margin-top:8px}
.ax-body code{background:var(--tealbg);padding:2px 6px;border-radius:6px;font-size:.92em}
.ax-body hr{border:0;height:1px;background:var(--line);margin:2em 0}
.ax-body .bl-video{position:relative;aspect-ratio:16/9;margin:1.6em 0;border-radius:16px;overflow:hidden}.ax-body .bl-video iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.ax-tags{display:flex;flex-wrap:wrap;gap:8px;margin:24px 0}.ax-tags a{font-size:14px;padding:4px 12px;border-radius:999px;background:var(--tealbg);text-decoration:none}
.ax-src{margin:30px 0;padding:18px 22px;border-radius:16px;background:var(--tealbg)}.ax-src h2{font-size:17px;color:var(--ink);margin:0 0 10px}
.ax-src ol{margin:0;padding-left:1.3em;font-size:15px;color:var(--soft)}.ax-src li{margin:4px 0;overflow-wrap:anywhere}
.ax-vote{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;margin:30px 0 16px;padding:18px 22px;border-radius:16px;border:1.5px solid var(--line)}
.ax-vb{display:flex;gap:8px}.ax-vb button{min-height:42px;padding:0 18px;border-radius:999px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:600 15px Inter,sans-serif;cursor:pointer}
.ax-vb button.on{background:var(--teal);border-color:var(--teal);color:#fff}.ax-vote small{color:var(--soft)}
.ax-share{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:0 0 10px}
#axRel{max-width:1080px;margin:20px auto 0}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
@media(max-width:980px){.ax-cols{grid-template-columns:1fr}.ax-pop{position:static}.ax-lay{grid-template-columns:1fr}.ax-toc{position:static;border-left:0;padding:16px 18px;border-radius:16px;background:var(--tealbg)}}
@media(max-width:760px){.ax-feat{grid-template-columns:1fr}.ax-fimg{min-height:0;aspect-ratio:16/9}.ax-ctas{grid-template-columns:1fr}.ax-cta{flex-wrap:wrap}.ax-go{margin-left:0}
 .ax-banner{flex-direction:column;align-items:flex-start;gap:14px}.ax-body{font-size:17px}.ax-cats{grid-template-columns:1fr 1fr;gap:10px}.ax-cat{padding:16px 14px 14px}.ax-cat small{display:none}.ax-am{margin-left:0;justify-content:center}}
@media(prefers-reduced-motion:reduce){.ax-cat,.ax-card,.ax-feat,.ax-cimg img{transition:none}.ax-skel div{animation:none}}
@media print{header.top,footer,.ax-prog,.ax-crumb,.ax-toc,.ax-vote,.ax-share,#axRel,.orn,.pagehead{display:none!important}.ax-lay{display:block}.ax-body{font-size:12pt}}
</style>"""
