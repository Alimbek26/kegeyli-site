# AI assistant: a chat bubble on every website page (4 languages).
# The answers come from the Supabase Edge Function portal/functions/assistant (Claude Haiku), which uses ONLY the
# public website: its search index and pages. Limits and the on/off switch: portal/sql/68-assistant.sql.
# ON = False hides the bubble for everyone; you can still try it on your own phone/computer by opening any page
# with ?ai=1 at the end of the address (remembered in that browser; ?ai=0 forgets it).
# The conversation is kept only in the visitor's browser tab (sessionStorage), never on the server.
import json

ON = True
FN = "https://giktgjvhfsijthmogjna.supabase.co/functions/v1/assistant"
KEY = "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp"
L = lambda a, b, c, d: {"kaa": a, "en": b, "uz": c, "ru": d}
T = {
 "btn": L("Mektep járdemshisi", "School assistant", "Maktab yordamchisi", "Помощник школы"),
 "title": L("Mektep járdemshisi", "School assistant", "Maktab yordamchisi", "Помощник школы"),
 "sub": L("AI · sayttaǵı maǵlıwmatlar boyınsha", "AI · answers from this website", "AI · sayt ma’lumotlari asosida", "ИИ · отвечает по данным сайта"),
 "hello": L("Sálem! Men mektep haqqındaǵı sorawlarıńızǵa usı sayttaǵı maǵlıwmatlar tiykarında juwap beremen. Ne bilgińiz keledi?",
            "Hi! I answer questions about the school using the information on this website. What would you like to know?",
            "Salom! Men maktab haqidagi savollaringizga shu saytdagi ma’lumotlar asosida javob beraman. Nimani bilmoqchisiz?",
            "Здравствуйте! Я отвечаю на вопросы о школе по информации с этого сайта. Что вы хотите узнать?"),
 "ph": L("Sorawıńızdı jazıń…", "Type your question…", "Savolingizni yozing…", "Напишите вопрос…"),
 "send": L("Jiberiw", "Send", "Yuborish", "Отправить"),
 "close": L("Jabıw", "Close", "Yopish", "Закрыть"),
 "new": L("Jańa sáwbet", "New chat", "Yangi suhbat", "Новый чат"),
 "note": L("AI qátelesiwi múmkin — siltemelerdegi betlerdi tekseriń.", "AI can make mistakes — check the linked pages.",
           "AI xato qilishi mumkin — havoladagi sahifalarni tekshiring.", "ИИ может ошибаться — проверяйте страницы по ссылкам."),
 "think": L("Saytta izlep atırman…", "Looking it up on the site…", "Saytdan qidiryapman…", "Ищу на сайте…"),
 "pages": L("Betler:", "Pages:", "Sahifalar:", "Страницы:"),
 "e_visitor": L("Búgingi sorawlar limiti tawsıldı. Erteń qaytadan jazıń yamasa mektep penen baylanısıń.",
                "You've reached today's question limit. Try again tomorrow or contact the school.",
                "Bugungi savollar limiti tugadi. Ertaga qayta yozing yoki maktab bilan bog‘laning.",
                "Лимит вопросов на сегодня исчерпан. Попробуйте завтра или свяжитесь со школой."),
 "e_total": L("Járdemshi búgin júdá kóp soraw aldı. Erteń qaytadan urınıp kóriń.",
              "The assistant has had too many questions today. Please try again tomorrow.",
              "Yordamchi bugun juda ko‘p savol oldi. Ertaga qayta urinib ko‘ring.",
              "Сегодня помощник получил слишком много вопросов. Попробуйте завтра."),
 "e_busy": L("Házir bánt. Bir minuttan soń qaytadan urınıp kóriń.", "Busy right now. Please try again in a minute.",
             "Hozir band. Bir daqiqadan so‘ng qayta urinib ko‘ring.", "Сейчас занято. Попробуйте через минуту."),
 "e_off": L("Járdemshi házir óshirilgen.", "The assistant is switched off right now.", "Yordamchi hozir o‘chirilgan.", "Помощник сейчас выключен."),
 "e_err": L("Juwap alıw múmkin bolmadı. Internetti tekserip, qaytadan urınıp kóriń.", "Couldn't get an answer. Check your connection and try again.",
            "Javob olib bo‘lmadi. Internetni tekshirib, qayta urinib ko‘ring.", "Не удалось получить ответ. Проверьте подключение и попробуйте снова."),
 "contact": L("Mektep: +998 90 654 33 98", "School: +998 90 654 33 98", "Maktab: +998 90 654 33 98", "Школа: +998 90 654 33 98"),
 "left": L("Búgin jáne {n} soraw beriwińiz múmkin.", "{n} questions left today.", "Bugun yana {n} ta savol berishingiz mumkin.", "Сегодня осталось вопросов: {n}."),
}
SUGGEST = L(
 ["Mektepke qalay oqıwǵa túsiwge boladı?", "Qońıraw kestesi qanday?", "Shet elde oqıw ushın ne kerek?"],
 ["How can I get admitted to the school?", "What is the bell schedule?", "What do I need to study abroad?"],
 ["Maktabga qanday qabul qilinadi?", "Qo‘ng‘iroq jadvali qanday?", "Chet elda o‘qish uchun nima kerak?"],
 ["Как поступить в школу?", "Какое расписание звонков?", "Что нужно для учёбы за рубежом?"],
)

ICON = ('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.500l1.400-4.600A8 8 0 1 1 21 12z"/><path d="M9 10h.01M12 10h.01M15 10h.01"/></svg>')


def config(lang):
    cfg = {"lang": lang, "on": ON, "fn": FN, "k": KEY, "s": SUGGEST[lang], "t": {k: v[lang] for k, v in T.items()}}
    return ("<script>window.KQAI=" + json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/") + ";</script>"
            + "<script>window.KQAI_ICON=" + json.dumps(ICON) .replace("</", "<\\/") + ";</script>" + JS)


# count() = statistics (GoatCounter, window.kqCount in build.py): only that the chat was used, never the words.
JS = r"""<script>(function(){var C=window.KQAI;if(!C||!window.fetch)return;var T=C.t;
try{var qs=location.search;if(/[?&]ai=1\b/.test(qs))localStorage.setItem('kai-test','1');if(/[?&]ai=0\b/.test(qs))localStorage.removeItem('kai-test')}catch(e){}
var test=false;try{test=localStorage.getItem('kai-test')==='1'}catch(e){}
if(!C.on&&!test)return;
var SK='kai-h',H=[];try{H=JSON.parse(sessionStorage.getItem(SK)||'[]')}catch(e){H=[]}
function save(){try{sessionStorage.setItem(SK,JSON.stringify(H.slice(-20)))}catch(e){}}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function inl(s){return s.replace(/\[([^\]]+)\]\(((?:\/|https:\/\/)[^)\s]*)\)/g,function(m,t,u){var ext=u.charAt(0)!=='/';return '<a href="'+u+'"'+(ext?' target="_blank" rel="noopener"':'')+'>'+t+'</a>'})
.replace(/\*\*([^*]+)\*\*/g,'<b>$1</b>').replace(/(^|[\s(])\*([^*\n]+)\*(?=[\s).,!?:;]|$)/g,'$1<i>$2</i>')}
function md(s){var out='',list=null;esc(s).split(/\n/).forEach(function(l){var m=l.match(/^\s*(?:[-*•]|\d+[.)])\s+(.*)$/);
if(m){var tag=/^\s*\d/.test(l)?'ol':'ul';if(list!==tag){if(list)out+='</'+list+'>';out+='<'+tag+'>';list=tag}out+='<li>'+inl(m[1])+'</li>';return}
if(list){out+='</'+list+'>';list=null}l=l.replace(/^#+\s*/,'');if(l.trim())out+='<p>'+inl(l)+'</p>'});if(list)out+='</'+list+'>';return out}
var btn=document.createElement('button');btn.type='button';btn.className='kai-fab';btn.setAttribute('aria-label',T.btn);btn.setAttribute('aria-expanded','false');btn.setAttribute('aria-controls','kai-p');
btn.innerHTML=window.KQAI_ICON+'<span class="kai-fabt">'+esc(T.btn)+'</span>';
var p=document.createElement('section');p.id='kai-p';p.className='kai-p';p.hidden=true;p.setAttribute('role','dialog');p.setAttribute('aria-label',T.title);
p.innerHTML='<header class="kai-hd"><div><b>'+esc(T.title)+'</b><small>'+esc(T.sub)+'</small></div><button type="button" class="kai-new" title="'+esc(T['new'])+'" aria-label="'+esc(T['new'])+'">↺</button><button type="button" class="kai-x" aria-label="'+esc(T.close)+'">✕</button></header>'+
'<div class="kai-log" aria-live="polite"></div><form class="kai-f"><textarea rows="1" maxlength="600" placeholder="'+esc(T.ph)+'" aria-label="'+esc(T.ph)+'"></textarea><button type="submit" aria-label="'+esc(T.send)+'"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button></form><p class="kai-note">'+esc(T.note)+'</p>';
document.body.appendChild(btn);document.body.appendChild(p);
var log=p.querySelector('.kai-log'),f=p.querySelector('form'),ta=f.querySelector('textarea'),sb=f.querySelector('button'),busy=false;
function add(r,html,cls){var d=document.createElement('div');d.className='kai-m kai-'+r+(cls?' '+cls:'');d.innerHTML=html;log.appendChild(d);log.scrollTop=log.scrollHeight;return d}
function links(ls){if(!ls||!ls.length)return '';return '<div class="kai-src"><span>'+esc(T.pages)+'</span>'+ls.map(function(x){return '<a href="'+esc(x.u)+'">'+esc(x.t||x.u)+'</a>'}).join('')+'</div>'}
function render(){log.innerHTML='';add('a','<p>'+esc(T.hello)+'</p>');
H.forEach(function(m){add(m.r,m.r==='a'?md(m.t)+links(m.l):'<p>'+esc(m.t)+'</p>')});
if(!H.length){var s=document.createElement('div');s.className='kai-sug';C.s.forEach(function(q){var b=document.createElement('button');b.type='button';b.textContent=q;b.onclick=function(){ask(q)};s.appendChild(b)});log.appendChild(s)}}
var cnt={};function count(k,t){if(cnt[k]||!window.kqCount)return;cnt[k]=1;window.kqCount(k,t)}
function open(o){p.hidden=!o;if(o)count('chat-open','School assistant: chat opened');btn.setAttribute('aria-expanded',o);document.documentElement.classList.toggle('kai-open',o);if(o){if(!log.childNodes.length)render();setTimeout(function(){ta.focus()},50)}else btn.focus()}
btn.onclick=function(){open(p.hidden)};p.querySelector('.kai-x').onclick=function(){open(false)};
p.querySelector('.kai-new').onclick=function(){if(busy)return;H=[];save();render();ta.focus()};
p.addEventListener('keydown',function(e){if(e.key==='Escape'){e.stopPropagation();open(false)}});
function grow(){ta.style.height='auto';ta.style.height=Math.min(ta.scrollHeight,120)+'px'}
ta.addEventListener('input',grow);ta.addEventListener('keydown',function(e){if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();f.requestSubmit?f.requestSubmit():f.onsubmit(e)}});
f.onsubmit=function(e){e&&e.preventDefault&&e.preventDefault();var q=ta.value.trim();if(q)ask(q)};
function ask(q){if(busy)return;busy=true;sb.disabled=true;ta.value='';grow();var s=log.querySelector('.kai-sug');if(s)s.remove();
count('chat-question','School assistant: question asked');add('u','<p>'+esc(q)+'</p>');var w=add('a','<p class="kai-dots"><i></i><i></i><i></i> '+esc(T.think)+'</p>','kai-wait');
var hist=H.map(function(m){return{r:m.r,t:m.t}}).slice(-8);
fetch(C.fn,{method:'POST',headers:{'Content-Type':'application/json',apikey:C.k},body:JSON.stringify({q:q,lang:C.lang,page:location.pathname,history:hist})})
.then(function(r){return r.json().catch(function(){return{ok:false,reason:'error'}})})
.then(function(j){w.remove();if(j&&j.ok){H.push({r:'u',t:q});H.push({r:'a',t:j.text,l:j.links||[]});save();add('a',md(j.text)+links(j.links)+(j.left!=null&&j.left<=3?'<p class="kai-left">'+esc(T.left.replace('{n}',j.left))+'</p>':''))}
else{var k={visitor:'e_visitor',total:'e_total',busy:'e_busy',off:'e_off'}[j&&j.reason]||'e_err';add('a','<p>'+esc(T[k])+'</p><p class="kai-left"><a href="tel:+998906543398">'+esc(T.contact)+'</a></p>','kai-err')}})
.catch(function(){w.remove();add('a','<p>'+esc(T.e_err)+'</p>','kai-err')})
.then(function(){busy=false;sb.disabled=false;ta.focus()})}
})();</script>"""
