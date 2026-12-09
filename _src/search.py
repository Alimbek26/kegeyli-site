# Site-wide search.
# build_index(root) runs after every build: it reads the finished pages and writes one small index per language
# (search-kaa.json, search-en.json, search-uz.json, search-ru.json) with each page's title, section, description,
# headings and the start of its text. The search window (button in the header, Ctrl+K or "/") loads the index
# only when it is first opened, so pages stay as light as before.
import os, re, json, html as _html

LANGS = ["kaa", "en", "uz", "ru"]
PREFIX = {"kaa": "", "en": "en/", "uz": "uz/", "ru": "ru/"}
L = lambda a, b, c, d: {"kaa": a, "en": b, "uz": c, "ru": d}
T = {
 "open": L("Sayttan izlew", "Search the site", "Saytdan qidirish", "Поиск по сайту"),
 "btn": L("Izlew", "Search", "Qidirish", "Поиск"),
 "ph": L("Muǵallim, bet, jańalıq… izleń", "Search teachers, pages, news…", "O‘qituvchi, sahifa, yangilik… qidiring", "Ищите учителей, страницы, новости…"),
 "close": L("Jabıw", "Close", "Yopish", "Закрыть"),
 "quick": L("Tez siltemeler", "Quick links", "Tezkor havolalar", "Быстрые ссылки"),
 "none": L("«{q}» boyınsha hesh nárse tabılmadı", "No results for “{q}”", "«{q}» bo‘yicha hech narsa topilmadi", "По запросу «{q}» ничего не найдено"),
 "tip": L("Basqa sózlerdi jazıp kóriń yamasa tómendegi siltemelerden paydalanıń.", "Try other words, or use one of the links below.", "Boshqa so‘zlarni yozib ko‘ring yoki quyidagi havolalardan foydalaning.", "Попробуйте другие слова или воспользуйтесь ссылками ниже."),
 "count": L("{n} nátiyje", "{n} results", "{n} ta natija", "Найдено: {n}"),
 "one": L("1 nátiyje", "1 result", "1 ta natija", "Найдено: 1"),
 "load": L("Júklenbekte…", "Loading…", "Yuklanmoqda…", "Загрузка…"),
 "err": L("Izlewdi júklew múmkin bolmadı. Internetti tekserip, qaytadan urınıp kóriń.", "Search could not load. Check your connection and try again.", "Qidiruvni yuklab bo‘lmadi. Internetni tekshirib, qayta urinib ko‘ring.", "Не удалось загрузить поиск. Проверьте подключение и попробуйте снова."),
 "k_nav": L("tańlaw", "navigate", "tanlash", "выбор"),
 "k_go": L("ashıw", "open", "ochish", "открыть"),
 "k_esc": L("jabıw", "close", "yopish", "закрыть"),
 "home": L("Bas bet", "Home", "Bosh sahifa", "Главная"),
}
# Quick links shown before typing: (path inside the language folder, page key used to look up its title)
QUICK = ["admission/", "timetable/", "calendar/", "teachers/", "news/", "abroad/", "gallery/", "contact/"]
CONTACT = L("Baylanıs", "Contact", "Aloqa", "Контакты")

ICON = ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.500-3.500"/></svg>')


def button(lang):
    return (f'<button type="button" id="srchbtn" class="tbtn sbtn" aria-label="{T["open"][lang]}" aria-haspopup="dialog" '
            f'aria-keyshortcuts="Control+K Meta+K /">{ICON}<span class="sbl">{T["btn"][lang]}</span><kbd class="skbd">Ctrl K</kbd></button>')


def config(lang):
    cfg = {"lang": lang, "idx": f"/search-{lang}.json", "t": {k: v[lang] for k, v in T.items() if k not in ("open", "btn")}}
    return "<script>window.SRCH=" + json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/") + ";</script>" + JS


# ---------- index ----------
_TAG = re.compile(r"<[^>]+>")
_WS = re.compile(r"\s+")

def _txt(s):
    return _WS.sub(" ", _html.unescape(_TAG.sub(" ", s))).strip()

def _first(rx, s):
    m = rx.search(s)
    return _txt(m.group(1)) if m else ""

RX_H1 = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.S)
RX_TITLE = re.compile(r"<title>(.*?)</title>", re.S)
RX_DESC = re.compile(r'<meta name="description" content="([^"]*)"')
RX_CRUMBS = re.compile(r'<nav class="crumbs"[^>]*>(.*?)</nav>', re.S)
RX_HS = re.compile(r"<h[23]\b[^>]*>(.*?)</h[23]>", re.S)
RX_MAIN = re.compile(r'<main id="main"[^>]*>(.*?)</main>', re.S)
RX_DROP = re.compile(r"<(script|style|svg|nav|template)\b.*?</\1>", re.S)
RX_NOINDEX = re.compile(r'<meta name="robots" content="noindex')


def _page(path, html):
    if 'http-equiv="refresh"' in html:   # redirect pages
        return None
    if "/news/archive/" in path and not path.endswith("/news/archive/"):  # thousands of Telegram posts: kept out of the site search
        return None
    if path.startswith(("/cert-desk/", "/absence-desk/", "/portal/")):      # private staff tools and the login portal
        return None
    main = RX_MAIN.search(html)
    main = main.group(1) if main else html
    title = _first(RX_H1, main) or _first(RX_TITLE, html).split(" — ")[0]
    crumbs = RX_CRUMBS.search(html)
    sec = []
    if crumbs:
        parts = re.findall(r"<a\b[^>]*>(.*?)</a>", crumbs.group(1), re.S)
        sec = [_txt(p) for p in parts[1:]]  # without "Home"
    heads, seen = [], set()
    for h in RX_HS.findall(RX_DROP.sub(" ", main)):
        h = _txt(h)
        if h and h not in seen and len(h) < 140:
            seen.add(h); heads.append(h)
    body = _txt(RX_DROP.sub(" ", main))
    if title and body.startswith(title):
        body = body[len(title):].strip()
    return {"u": path, "t": title, "s": " › ".join(sec), "d": _html.unescape(_first(RX_DESC, html)),
            "h": " · ".join(heads)[:900], "x": body[:700]}


def build_index(root):
    sizes = {}
    for lang in LANGS:
        pre = PREFIX[lang]; base = os.path.join(root, pre) if pre else root
        others = [PREFIX[l].rstrip("/") for l in LANGS if PREFIX[l] and l != lang]
        pages = []
        for d, dirs, fs in os.walk(base):
            rel = os.path.relpath(d, base).replace(os.sep, "/")
            rel = "" if rel == "." else rel + "/"
            if d == base:
                dirs[:] = [x for x in dirs if x not in others and not x.startswith((".", "_")) and x not in ("js", "photos", "files", "pdf", "icons")]
            if "index.html" not in fs:
                continue
            if not pre and rel.startswith(("en/", "uz/", "ru/")):
                continue
            if rel == "school-profile/" and lang != "en":
                continue
            html = open(os.path.join(d, "index.html"), encoding="utf-8").read()
            p = _page("/" + pre + rel, html)
            if p:
                pages.append(p)
        pages.sort(key=lambda p: (p["u"].count("/"), p["u"]))
        qmap = {p["u"]: p["t"] for p in pages}
        quick = []
        for q in QUICK:
            if q == "#contact":
                quick.append({"u": "/" + pre + "#contact", "t": CONTACT[lang]})
            elif "/" + pre + q in qmap:
                quick.append({"u": "/" + pre + q, "t": qmap["/" + pre + q]})
        out = os.path.join(root, f"search-{lang}.json")
        data = json.dumps({"p": [[p["u"], p["t"], p["s"], p["d"], p["h"], p["x"]] for p in pages], "q": quick}, ensure_ascii=False, separators=(",", ":"))
        open(out, "w", encoding="utf-8").write(data)
        sizes[lang] = (len(pages), len(data.encode()) // 1024)
    return sizes


JS = r"""<script>(function(){var C=window.SRCH;if(!C)return;var T=C.t,btn=document.getElementById('srchbtn');if(!btn)return;
var MAP={'ı':'i','İ':'i','ё':'е','Ё':'е','ʻ':'','ʼ':'','‘':'','’':'',"'":'','`':'','´':''};
function nm(s){var n='',m=[];for(var i=0;i<s.length;i++){var c=s[i],k=MAP[c];if(k===undefined){k=c.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase()}for(var j=0;j<k.length;j++){n+=k[j];m.push(i)}}return[n,m]}
function N(s){return nm(s)[0]}
function esc(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
var D=null,loading=null,box,inp,list,info,foot,sel=-1,items=[],prev=null;
function load(){if(D)return Promise.resolve(D);if(loading)return loading;
loading=fetch(C.idx).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){
D={q:j.q,p:j.p.map(function(a){return{u:a[0],t:a[1],s:a[2],d:a[3],h:a[4],x:a[5],nt:N(a[1]),ns:N(a[2]),nd:N(a[3]),nh:N(a[4]),nx:N(a[5])}})};return D})
.catch(function(){loading=null;throw 0});return loading}
function wordAt(s,t){var i=s.indexOf(t);while(i>-1){if(i===0||/[\s\-–—(«"“.,:;/›·]/.test(s[i-1]))return i;i=s.indexOf(t,i+1)}return -1}
function score(p,toks,q){var sc=0;for(var i=0;i<toks.length;i++){var t=toks[i],b=0;
if(wordAt(p.nt,t)>-1)b=12;else if(p.nt.indexOf(t)>-1)b=8;
if(!b&&wordAt(p.ns,t)>-1)b=5;if(!b&&wordAt(p.nh,t)>-1)b=5;else if(b<4&&p.nh.indexOf(t)>-1)b=Math.max(b,3);
if(!b&&wordAt(p.nd,t)>-1)b=4;else if(b<3&&p.nd.indexOf(t)>-1)b=Math.max(b,2);
if(!b&&wordAt(p.nx,t)>-1)b=2;else if(!b&&t.length>2&&p.nx.indexOf(t)>-1)b=1;
if(!b)return 0;sc+=b}
if(toks.length>1&&p.nt.indexOf(q)>-1)sc+=15;if(p.nt.indexOf(q)===0)sc+=6;return sc-p.u.split('/').length*.2}
function hl(s,toks){var a=nm(s),n=a[0],m=a[1],r=[];toks.forEach(function(t){var i=n.indexOf(t);while(i>-1&&t){r.push([m[i],m[i+t.length-1]+1]);i=n.indexOf(t,i+t.length)}});
if(!r.length)return esc(s);r.sort(function(x,y){return x[0]-y[0]});var o='',k=0;r.forEach(function(x){if(x[0]<k)return;o+=esc(s.slice(k,x[0]))+'<mark>'+esc(s.slice(x[0],x[1]))+'</mark>';k=x[1]});return o+esc(s.slice(k))}
function snip(p,toks){var f=[[p.d,p.nd],[p.h,p.nh],[p.x,p.nx]];for(var i=0;i<f.length;i++){var s=f[i][0];if(!s)continue;var a=nm(s),pos=-1;
for(var j=0;j<toks.length;j++){pos=a[0].indexOf(toks[j]);if(pos>-1)break}if(pos<0)continue;var o=a[1][pos],st=Math.max(0,o-60);
if(st>0){var sp=s.indexOf(' ',st);st=sp>-1&&sp<o?sp+1:st}var en=Math.min(s.length,st+170),out=s.slice(st,en);return hl((st>0?'… ':'')+out+(en<s.length?' …':''),toks)}
return esc((p.d||p.x).slice(0,160))}
function build(){box=document.createElement('div');box.className='srch';box.hidden=true;box.setAttribute('role','dialog');box.setAttribute('aria-modal','true');box.setAttribute('aria-label',btn.getAttribute('aria-label'));
box.innerHTML='<div class="srchbg"></div><div class="srchp"><div class="srchbar">'+btn.querySelector('svg').outerHTML+'<input type="search" id="srchq" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="true" aria-controls="srchl" aria-autocomplete="list" placeholder="'+esc(T.ph)+'"><button type="button" class="srchx" aria-label="'+esc(T.close)+'"><span class="srxk">Esc</span><span class="srxt">'+esc(T.close)+'</span></button></div><p class="srchi" aria-live="polite"></p><ul class="srchl" id="srchl" role="listbox"></ul><div class="srchf"><span><kbd>↑</kbd><kbd>↓</kbd> '+esc(T.k_nav)+'</span><span><kbd>Enter</kbd> '+esc(T.k_go)+'</span><span><kbd>Esc</kbd> '+esc(T.k_esc)+'</span></div></div>';
document.body.appendChild(box);inp=box.querySelector('input');list=box.querySelector('.srchl');info=box.querySelector('.srchi');
box.querySelector('.srchbg').onclick=close;box.querySelector('.srchx').onclick=close;
var tm;inp.addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(run,60)});
inp.addEventListener('keydown',function(e){if(e.key==='ArrowDown'){e.preventDefault();mv(1)}else if(e.key==='ArrowUp'){e.preventDefault();mv(-1)}
else if(e.key==='Enter'){var a=items[sel>-1?sel:0];if(a){e.preventDefault();go(a)}}});
box.addEventListener('keydown',function(e){if(e.key==='Escape'){e.preventDefault();close()}else if(e.key==='Tab'){e.preventDefault();inp.focus()}})}
function go(a){close();location.href=a.getAttribute('href')}
function mv(d){if(!items.length)return;sel=(sel+d+items.length)%items.length;items.forEach(function(a,i){a.setAttribute('aria-selected',i===sel)});
inp.setAttribute('aria-activedescendant',items[sel].id);items[sel].scrollIntoView({block:'nearest'})}
function quick(msg){var q=D?D.q:[];list.innerHTML=(msg?'':'<li class="srchh" role="presentation">'+esc(T.quick)+'</li>')+q.map(function(x,i){return'<li role="presentation"><a class="srchr srchq" role="option" id="so'+i+'" href="'+x.u+'"><b>'+esc(x.t)+'</b></a></li>'}).join('');
if(msg)list.insertAdjacentHTML('afterbegin','<li class="srchh" role="presentation">'+esc(T.quick)+'</li>');collect()}
function collect(){items=[].slice.call(list.querySelectorAll('a.srchr'));sel=-1;inp.removeAttribute('aria-activedescendant');
items.forEach(function(a){a.addEventListener('mousemove',function(){var i=items.indexOf(a);if(i!==sel){sel=i;items.forEach(function(b,k){b.setAttribute('aria-selected',k===sel)})}})})}
function run(){var raw=inp.value.trim();if(!D){info.textContent=T.load;return}if(!raw){info.textContent='';quick();return}
var q=N(raw).replace(/\s+/g,' '),toks=q.split(' ').filter(Boolean);
var R=D.p.map(function(p){return[score(p,toks,q),p]}).filter(function(x){return x[0]>0}).sort(function(a,b){return b[0]-a[0]}).slice(0,40);
if(!R.length){info.innerHTML='<b>'+esc(T.none.replace('{q}',raw))+'</b><br>'+esc(T.tip);quick(true);return}
info.textContent=R.length===1?T.one:T.count.replace('{n}',R.length>=40?'40+':R.length);
list.innerHTML=R.map(function(x,i){var p=x[1];return'<li role="presentation"><a class="srchr" role="option" id="so'+i+'" aria-selected="false" href="'+p.u+'">'+(p.s?'<small>'+esc(p.s)+'</small>':'')+'<b>'+hl(p.t,toks)+'</b><span>'+snip(p,toks)+'</span></a></li>'}).join('');
collect();list.scrollTop=0}
function open(e){if(e)e.preventDefault();if(!box)build();prev=document.activeElement;box.hidden=false;document.documentElement.classList.add('srchon');inp.focus();inp.select();
if(!D){info.textContent=T.load;load().then(function(){run()},function(){info.textContent=T.err})}else run()}
function close(){if(!box||box.hidden)return;box.hidden=true;document.documentElement.classList.remove('srchon');if(prev&&prev.focus)prev.focus()}
btn.addEventListener('click',open);btn.addEventListener('mouseenter',function(){load().catch(function(){})},{once:true});
document.addEventListener('keydown',function(e){var t=e.target,typing=t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName));
if((e.key==='k'||e.key==='K')&&(e.ctrlKey||e.metaKey)){open(e)}else if(e.key==='/'&&!typing&&(!box||box.hidden)){open(e)}});
if(/Mac|iPhone|iPad/.test(navigator.platform||''))btn.querySelector('.skbd').textContent='⌘K'})();</script>"""
