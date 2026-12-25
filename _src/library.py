# "Library" (library/), 4 languages: the school library catalogue on the public website. Read live from Supabase
# with lib_public_list() (portal/sql/42-library.sql): titles, authors, category, language, grade, free copies and covers.
# Never who has a book. Changes made by the librarian in the portal (portal/library.html) show up at once.
# Asking for a book needs a portal account: the button opens the book in the portal.
#   library/            search, category / language / grade filters, "free only", sorting, "show more"
#   library/?b=<id>     one book opened (shareable link)       library/?q=<text>   search
import json

SUB = "library/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Kitapxana", "Library", "Kutubxona", "Библиотека")
DESC = L("Mektep kitapxanasınıń katalogı: qanday kitaplar bar hám házir qaysıları bos. Kitaptı mektep portalı arqalı soraw múmkin.",
         "The school library catalogue: which books we have and which are free right now. Ask for a book through the school portal.",
         "Maktab kutubxonasi katalogi: qanday kitoblar bor va hozir qaysilari bo‘sh. Kitobni maktab portali orqali so‘rash mumkin.",
         "Каталог школьной библиотеки: какие книги есть и какие сейчас свободны. Заказать книгу можно через школьный портал.")
T = {
 "lead": L("Kitaptı izleń, bos nusqası barın kóriń hám portal arqalı sorań — kitapxanashı tayarlap qoyadı.",
           "Find a book, see if a copy is free and ask for it in the portal — the librarian will keep it for you.",
           "Kitobni qidiring, bo‘sh nusxasi borligini ko‘ring va portal orqali so‘rang — kutubxonachi tayyorlab qo‘yadi.",
           "Найдите книгу, проверьте, есть ли свободный экземпляр, и закажите её в портале — библиотекарь отложит."),
 "search": L("Atı, avtorı yamasa ISBN…", "Title, author or ISBN…", "Nomi, muallifi yoki ISBN…", "Название, автор или ISBN…"),
 "all_cats": L("Barlıq bólimler", "All categories", "Barcha bo‘limlar", "Все разделы"),
 "all_langs": L("Barlıq tiller", "All languages", "Barcha tillar", "Все языки"),
 "all_grades": L("Barlıq klasslar", "All grades", "Barcha sinflar", "Все классы"),
 "only_free": L("Tek bosları", "Free only", "Faqat bo‘shlari", "Только свободные"),
 "sort": L("Tártip", "Sort by", "Saralash", "Сортировка"),
 "sort_title": L("Atı boyınsha", "By title", "Nomi bo‘yicha", "По названию"),
 "sort_author": L("Avtor boyınsha", "By author", "Muallif bo‘yicha", "По автору"),
 "sort_new": L("Jańa qosılǵan", "Newest", "Yangi qo‘shilgan", "Новые"),
 "s_titles": L("kitap", "books", "kitob", "книг"),
 "s_copies": L("nusqa", "copies", "nusxa", "экземпляров"),
 "s_free": L("házir bos", "free now", "hozir bo‘sh", "свободно сейчас"),
 "found": L("{n} kitap tabıldı", "{n} books found", "{n} ta kitob topildi", "Найдено книг: {n}"),
 "free": L("Bos: {n} / {m}", "Free: {n} of {m}", "Bo‘sh: {n} / {m}", "Свободно: {n} из {m}"),
 "none_free": L("Házir bári berilgen", "All copies out", "Hozir hammasi berilgan", "Сейчас всё выдано"),
 "grade": L("{n}-klass", "Grade {n}", "{n}-sinf", "{n} класс"),
 "no_author": L("Avtorı kórsetilmegen", "Author not given", "Muallif ko‘rsatilmagan", "Автор не указан"),
 "more": L("Jáne kórsetiw", "Show more", "Yana ko‘rsatish", "Показать ещё"),
 "nothing": L("Hesh nárse tabılmadı. Basqa sóz benen izlep kóriń.", "Nothing found. Try other words.", "Hech narsa topilmadi. Boshqa so‘z bilan qidirib ko‘ring.", "Ничего не найдено. Попробуйте другие слова."),
 "empty": L("Katalog toltırılmaqta — tez arada kitaplar usı jerde payda boladı.", "The catalogue is being filled — books will appear here soon.",
            "Katalog to‘ldirilmoqda — tez orada kitoblar shu yerda paydo bo‘ladi.", "Каталог заполняется — скоро здесь появятся книги."),
 "offline": L("Katalogtı júklew múmkin bolmadı. Internetti tekserip, betti jańalań.", "Could not load the catalogue. Check your connection and refresh the page.",
              "Katalogni yuklab bo‘lmadi. Internetni tekshirib, sahifani yangilang.", "Не удалось загрузить каталог. Проверьте интернет и обновите страницу."),
 "ask": L("Portalda soraw", "Ask in the portal", "Portalda so‘rash", "Заказать в портале"),
 "ask_queue": L("Portalda gezekke turıw", "Join the queue in the portal", "Portalda navbatga turish", "Встать в очередь в портале"),
 "ask_note": L("Portalǵa kirgennen keyin «Maǵan tayarlap qoyıń» basıń. Kitaptı mektep kitapxanasınan alasız.",
               "After signing in, press “Keep it for me”. You pick the book up in the school library.",
               "Portalga kirgach «Menga tayyorlab qo‘ying» tugmasini bosing. Kitobni maktab kutubxonasidan olasiz.",
               "После входа нажмите «Отложить для меня». Книгу заберёте в школьной библиотеке."),
 "close": L("Jabıw", "Close", "Yopish", "Закрыть"),
 "share": L("Siltewdi kóshiriw", "Copy link", "Havolani nusxalash", "Скопировать ссылку"),
 "copied": L("Kóshirildi ✓", "Copied ✓", "Nusxalandi ✓", "Скопировано ✓"),
 "f_cat": L("Bólim", "Category", "Bo‘lim", "Раздел"),
 "f_lang": L("Tili", "Language", "Tili", "Язык"),
 "f_grade": L("Klass", "Grade", "Sinf", "Класс"),
 "f_year": L("Jılı", "Year", "Yili", "Год"),
 "f_copies": L("Nusqalar", "Copies", "Nusxalar", "Экземпляров"),
 "portal": L("Portalǵa kiriw", "Open the portal", "Portalga kirish", "Открыть портал"),
 "how_h": L("Kitaptı qalay alıwǵa boladı?", "How do I borrow a book?", "Kitobni qanday olish mumkin?", "Как взять книгу?"),
 "how": L("1) Usı jerden kitaptı tabıń. 2) «Portalda soraw» basıp, portalǵa kiriń. 3) Kitapxanashı xabar jibergennen keyin kitaptı alıp ketiń. Qaytarıw múddeti ádette 14 kún.",
          "1) Find the book here. 2) Press “Ask in the portal” and sign in. 3) Pick the book up when the librarian tells you it is ready. You usually keep it for 14 days.",
          "1) Kitobni shu yerdan toping. 2) «Portalda so‘rash»ni bosib, portalga kiring. 3) Kutubxonachi xabar bergach, kitobni olib keting. Qaytarish muddati odatda 14 kun.",
          "1) Найдите книгу здесь. 2) Нажмите «Заказать в портале» и войдите. 3) Заберите книгу, когда библиотекарь сообщит, что она готова. Обычно книгу дают на 14 дней."),
}
LANGS = {"kaa": L("Qaraqalpaqsha", "Karakalpak", "Qoraqalpoqcha", "Каракалпакский"), "uz": L("Ózbekshe", "Uzbek", "O‘zbekcha", "Узбекский"),
         "ru": L("Russha", "Russian", "Ruscha", "Русский"), "en": L("Inglisshe", "English", "Inglizcha", "Английский"), "other": L("Basqa til", "Other", "Boshqa til", "Другой")}


def body(i, lang, sb_url, sb_key, up):
    tx = {k: v[i] for k, v in T.items()}
    data = {"t": tx, "langs": {k: v[i] for k, v in LANGS.items()}, "sb": [sb_url, sb_key], "portal": f"{up}portal/library.html?lang={lang}"}
    return (f'<p class="lead2">{tx["lead"]}</p>'
            f'<div id="lbs" class="lbs-app" aria-live="polite"><div class="bl-skel"><div></div><div></div></div><noscript><p>{tx["offline"]}</p></noscript></div>'
            f'<details class="lbs-how card"><summary>{tx["how_h"]}</summary><p>{tx["how"]}</p></details>'
            f'<script>var LBD={json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script><script>{JS}</script>')


JS = r"""(function(){
var D=LBD,T=D.t,R=document.getElementById('lbs'),ALL=[],N=48,
Q={q:'',c:'',l:'',g:'',free:false,s:'title'};
function e(x){return String(x==null?'':x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function f(s,o){return String(s).replace(/\{(\w+)\}/g,function(_,k){return o[k]})}
function norm(s){return String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[‘’ʻʼ'`]/g,'').replace(/ı/g,'i').toLowerCase()}
function hue(n){var h=0;n=String(n||'');for(var i=0;i<n.length;i++)h=(h*31+n.charCodeAt(i))%360;return h}
function ini(t){return String(t||'?').replace(/[^\p{L}\p{N} ]/gu,'').split(/\s+/).filter(Boolean).slice(0,2).map(function(w){return w.charAt(0)}).join('').toUpperCase()||'📖'}
function cover(b,cls){var src=b.cv||(b.i?'https://covers.openlibrary.org/b/isbn/'+encodeURIComponent(b.i)+'-M.jpg?default=false':'');
 return'<span class="lbs-cv '+(cls||'')+'" style="--h:'+hue(b.t)+'"><span>'+e(ini(b.t))+'</span>'+(src?'<img src="'+e(src)+'" alt="" loading="lazy" onerror="this.remove()">':'')+'</span>'}
function badge(b){return b.f>0?'<span class="lbs-b ok">'+e(f(T.free,{n:b.f,m:b.n}))+'</span>':'<span class="lbs-b no">'+e(T.none_free)+'</span>'}
function meta(b){return[b.c,b.g?f(T.grade,{n:b.g}):'',D.langs[b.l]||''].filter(Boolean).map(function(x){return'<span>'+e(x)+'</span>'}).join('')}
function qs(){var o={};location.search.replace(/^\?/,'').split('&').forEach(function(kv){if(!kv)return;var p=kv.split('=');o[decodeURIComponent(p[0])]=decodeURIComponent((p[1]||'').replace(/\+/g,' '))});return o}
function setUrl(b){var o={};if(Q.q)o.q=Q.q;if(b)o.b=b;var s=Object.keys(o).map(function(k){return k+'='+encodeURIComponent(o[k])}).join('&');history.replaceState(null,'',location.pathname+(s?'?'+s:''))}
function opts(list,sel,all){return'<option value="">'+e(all)+'</option>'+list.map(function(x){return'<option value="'+e(x[0])+'"'+(x[0]===sel?' selected':'')+'>'+e(x[1])+'</option>'}).join('')}
function uniq(k){var m={};ALL.forEach(function(b){if(b[k])m[b[k]]=1});return Object.keys(m).sort(function(a,b){return a.localeCompare(b,undefined,{numeric:true})})}
function list(){var w=norm(Q.q).split(/\s+/).filter(Boolean);
 var r=ALL.filter(function(b){return(!Q.c||b.c===Q.c)&&(!Q.l||b.l===Q.l)&&(!Q.g||b.g===Q.g)&&(!Q.free||b.f>0)&&(!w.length||w.every(function(x){return b._s.indexOf(x)>=0}))});
 var by={title:function(a,b){return a.t.localeCompare(b.t)},author:function(a,b){return(a.a||'~').localeCompare(b.a||'~')||a.t.localeCompare(b.t)},new:function(a,b){return b.id-a.id}}[Q.s];
 return r.sort(by)}
function draw(){var r=list(),G=document.getElementById('lbsG'),C=document.getElementById('lbsC'),M=document.getElementById('lbsM');
 C.textContent=f(T.found,{n:r.length});
 G.innerHTML=r.slice(0,N).map(function(b){return'<button type="button" class="lbs-book" data-b="'+b.id+'">'+cover(b)+'<span class="lbs-bi"><b>'+e(b.t)+'</b><span class="lbs-a">'+e(b.a||T.no_author)+'</span><span class="lbs-meta">'+meta(b)+'</span>'+badge(b)+'</span></button>'}).join('')||'<p class="lbs-none">'+e(T.nothing)+'</p>';
 M.innerHTML=r.length>N?'<button type="button" class="chip" id="lbsMore">'+e(T.more)+' ('+(r.length-N)+')</button>':'';
 var mb=document.getElementById('lbsMore');if(mb)mb.onclick=function(){N+=96;draw()};
 G.querySelectorAll('[data-b]').forEach(function(x){x.onclick=function(){open(+x.dataset.b)}})}
function open(id){var b=ALL.filter(function(x){return x.id===id})[0];if(!b)return;setUrl(id);
 var d=document.createElement('dialog');d.className='lbs-dlg';d.setAttribute('aria-label',b.t||'');
 var row=function(k,v){return v?'<div><dt>'+e(T[k])+'</dt><dd>'+e(v)+'</dd></div>':''};
 var link=D.portal+'#b'+b.id;
 d.innerHTML='<div class="lbs-dlg-in"><button type="button" class="lbs-x" aria-label="'+e(T.close)+'">✕</button><div class="lbs-one">'+cover(b,'big')+'<div><h2>'+e(b.t)+'</h2><p class="lbs-a">'+e(b.a||T.no_author)+'</p>'+badge(b)+'</div></div>'+
  '<dl class="lbs-dl">'+row('f_cat',b.c)+row('f_lang',D.langs[b.l])+row('f_grade',b.g)+row('f_year',b.y)+row('f_copies',String(b.n))+(b.i?'<div><dt>ISBN</dt><dd>'+e(b.i)+'</dd></div>':'')+'</dl>'+
  '<p class="lbs-acts"><a class="btn p" href="'+e(link)+'">'+e(b.f>0?T.ask:T.ask_queue)+' →</a> <button type="button" class="chip" id="lbsShare">🔗 '+e(T.share)+'</button></p><p class="lbs-note">'+e(T.ask_note)+'</p></div>';
 document.body.appendChild(d);d.showModal();
 var close=function(){d.close()};d.querySelector('.lbs-x').onclick=close;
 d.addEventListener('click',function(ev){if(ev.target===d)close()});
 d.addEventListener('close',function(){d.remove();setUrl()});
 d.querySelector('#lbsShare').onclick=function(){var u=location.href,btn=this;(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){btn.textContent='✓ '+T.copied}).catch(function(){prompt(T.share,u)})}}
function shell(){var copies=0,freeN=0;ALL.forEach(function(b){copies+=b.n;freeN+=b.f});
 var cats=uniq('c').map(function(c){return[c,c]}),langs=uniq('l').map(function(l){return[l,D.langs[l]||l]}),grades=uniq('g').map(function(g){return[g,f(T.grade,{n:g})]});
 R.innerHTML='<div class="lbs-stats"><div><b>'+ALL.length+'</b><span>'+e(T.s_titles)+'</span></div><div><b>'+copies+'</b><span>'+e(T.s_copies)+'</span></div><div><b>'+freeN+'</b><span>'+e(T.s_free)+'</span></div></div>'+
  '<div class="lbs-bar"><input type="search" id="lbsQ" value="'+e(Q.q)+'" placeholder="'+e(T.search)+'" aria-label="'+e(T.search)+'" autocomplete="off">'+
  (cats.length?'<select id="lbsK" aria-label="'+e(T.f_cat)+'">'+opts(cats,Q.c,T.all_cats)+'</select>':'')+
  (langs.length>1?'<select id="lbsL" aria-label="'+e(T.f_lang)+'">'+opts(langs,Q.l,T.all_langs)+'</select>':'')+
  (grades.length?'<select id="lbsGr" aria-label="'+e(T.f_grade)+'">'+opts(grades,Q.g,T.all_grades)+'</select>':'')+
  '<select id="lbsS" aria-label="'+e(T.sort)+'">'+opts([['author',T.sort_author],['new',T.sort_new]],Q.s==='title'?'':Q.s,T.sort_title)+'</select>'+
  '<button type="button" class="chip'+(Q.free?' on':'')+'" id="lbsF" aria-pressed="'+Q.free+'">'+e(T.only_free)+'</button></div>'+
  '<p class="lbs-count" id="lbsC"></p><div class="lbs-grid" id="lbsG"></div><div class="lbs-more" id="lbsM"></div>';
 var tm,q=document.getElementById('lbsQ');q.oninput=function(){clearTimeout(tm);tm=setTimeout(function(){Q.q=q.value.trim();N=48;setUrl();draw()},150)};
 [['lbsK','c'],['lbsL','l'],['lbsGr','g']].forEach(function(p){var s=document.getElementById(p[0]);if(s)s.onchange=function(){Q[p[1]]=s.value;N=48;draw()}});
 document.getElementById('lbsS').onchange=function(){Q.s=this.value||'title';draw()};
 var F=document.getElementById('lbsF');F.onclick=function(){Q.free=!Q.free;F.classList.toggle('on',Q.free);F.setAttribute('aria-pressed',Q.free);N=48;draw()};
 draw()}
fetch(D.sb[0]+'/rest/v1/rpc/lib_public_list',{method:'POST',headers:{'Content-Type':'application/json',apikey:D.sb[1],Authorization:'Bearer '+D.sb[1]},body:'{}'})
 .then(function(r){if(!r.ok)throw new Error(r.status);return r.json()})
 .then(function(j){ALL=(j||[]).map(function(b){b.f=b.f||0;b.n=b.n||0;b._s=norm([b.t,b.a,b.i,b.c].join(' '));return b});
  if(!ALL.length){R.innerHTML='<p class="lbs-none">📚 '+e(T.empty)+'</p>';return}
  var o=qs();if(o.q)Q.q=o.q;shell();if(o.b)open(+o.b)})
 .catch(function(){R.innerHTML='<p class="lbs-none">'+e(T.offline)+'</p>'});
})();"""
