# Students' birthdays on the website (Dec 2026; parents agreed). Prefix `sbd-`.
# Dates are NOT in this repository: the browser asks the database function student_birthdays_public(30)
# (portal/sql/69-student-birthdays.sql: name, class, day + month only, next 30 days, studying students) and
# matches each row to the student's page and photo with /bd-students.json (written by write_map() at build time
# from the public class lists). Shown on: home page (today only), classes/ (today + next 30 days, all classes) and
# each class page (today + next 30 days, that class). On a birthday the fireworks start (birthdays.FX, once per visit).
import html as _html, json, os
import birthdays as BD
import homebday as HBD

L = lambda a, b, c, d: (a, b, c, d)
T = {"one": L("Búgin oqıwshımızdıń tuwılǵan kúni", "Today is our student’s birthday", "Bugun o‘quvchimizning tug‘ilgan kuni", "Сегодня день рождения нашего ученика"),
     "many": L("Búgin oqıwshılarımızdıń tuwılǵan kúni", "Today is our students’ birthday", "Bugun o‘quvchilarimizning tug‘ilgan kuni", "Сегодня день рождения наших учеников"),
     "wish": L("Mektep jámáátı atınan sizge bilim, densawlıq hám úlken tabıslar tileymiz! 🎉", "The whole school wishes you knowledge, good health and great success! 🎉",
               "Maktab jamoasi nomidan sizga bilim, sog‘lik va katta yutuqlar tilaymiz! 🎉", "Весь коллектив школы желает вам знаний, здоровья и больших успехов! 🎉"),
     "up": L("Oqıwshılardıń jaqın tuwılǵan kúnleri", "Students’ upcoming birthdays", "O‘quvchilarning yaqin tug‘ilgan kunlari", "Ближайшие дни рождения учеников"),
     "up_c": L("Klasstaǵı jaqın tuwılǵan kúnler", "Upcoming birthdays in this class", "Sinfdagi yaqin tug‘ilgan kunlar", "Ближайшие дни рождения в классе"),
     "next": L("keyingi 30 kún", "next 30 days", "keyingi 30 kun", "ближайшие 30 дней"),
     "none": L("Keyingi 30 kúnde tuwılǵan kún joq.", "No birthdays in the next 30 days.", "Keyingi 30 kunda tug‘ilgan kun yo‘q.", "В ближайшие 30 дней дней рождения нет."),
     "cls": L("{c} klass", "Class {c}", "{c} sinf", "{c} класс")}
MAP_FILE = "bd-students.json"


def write_map(root, KG):
    """/bd-students.json: "class|name" -> [page address from the site root, photo ("" = initials)]. Public data only."""
    m = {}
    for r in KG.CUR:
        cf = KG.PHOTOS.get(KG._sslug(r)) if r.get("sub") else None
        ph = cf["s"] if cf else (f'photos/students/{KG._sslug(r)}.jpg' if r.get("sub") and os.path.exists(os.path.join(KG._PHS, KG._sslug(r) + ".jpg")) else "")
        m[f'{r["c"]}|{r["n"]}'] = [r.get("sub", ""), ph]
    with open(os.path.join(root, MAP_FILE), "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, separators=(",", ":"))


def today_band(lang, i, up, root_link, cls=""):
    """Greeting card for students whose birthday is today (hidden until the browser finds one)."""
    return (f'<section class="hbd sbd-today" hidden data-sbd="today" data-cls="{cls}" data-root="{root_link}" data-up="{up}"><div class="wrap"><div class="hbd-box sbd-box">'
            f'<span class="hbd-conf" aria-hidden="true"></span><div class="hbd-top"><p class="hbd-kick">{HBD.SVG_CAKE} {HBD.T["kick"][i]}</p>'
            f'<h2 class="hbd-h" data-one="{T["one"][i]}" data-many="{T["many"][i]}">{T["one"][i]}</h2></div>'
            f'<div class="hbd-list sbd-list"></div><p class="hbd-wish">{T["wish"][i]}</p>'
            f'<div class="hbd-btns"><button type="button" class="hbd-b" data-fx="1">{BD.T["fx"][i]}</button></div><div class="kqw-wrap sbd-wz"></div></div></div></section>')


def upcoming(lang, i, up, root_link, cls=""):
    """Next 30 days (all classes, or one class). Filled by the browser; a class page hides it when empty."""
    h = T["up_c"][i] if cls else T["up"][i]
    return (f'<section class="bdup bdrow sbd-up" hidden data-sbd="up" data-cls="{cls}" data-root="{root_link}" data-up="{up}">'
            f'<h2>{HBD.SVG_CAKE} {h} <small class="sbd-n">· {T["next"][i]}</small></h2><div class="bdgrid sbd-grid"></div>'
            f'<p class="note sbd-none" hidden>{T["none"][i]}</p></section>')


def js(lang, i, sb_url, sb_key):
    lab = {"t": BD.T["today_s"][i], "tm": BD.T["tomorrow"][i], "in": BD.T["in"][i], "cls": T["cls"][i],
           "mon": BD.MONTHS[lang], "lang": lang}
    return BD.FX + BD.wish_js(i) + ("<script>(function(){var S=document.querySelectorAll('[data-sbd]');if(!S.length)return;"
        f"var SB={json.dumps(sb_url)},K={json.dumps(sb_key)},Lb={json.dumps(lab, ensure_ascii=False)},up=S[0].dataset.up;"
        r"""function fmt(m,d){var n=Lb.mon[m-1];return Lb.lang==='en'||Lb.lang==='ru'?d+' '+n:d+'-'+n}
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function ini(n){var w=n.split(' ');return (w[1]?w[1][0]:'')+(w[0]?w[0][0]:'')}
function av(ph,n,k){var s=el('span',k||'bdav');if(ph){var im=el('img');im.alt='';im.loading='lazy';im.src=/^https?:/.test(ph)?ph:up+ph;s.appendChild(im)}else s.textContent=ini(n);return s}
var rq=fetch(SB+'/rest/v1/rpc/student_birthdays_public',{method:'POST',headers:{apikey:K,Authorization:'Bearer '+K,'Content-Type':'application/json'},body:'{"p_days":30}'}).then(function(r){return r.ok?r.json():[]}).catch(function(){return[]});
var mp=fetch(up+'bd-students.json').then(function(r){return r.ok?r.json():{}}).catch(function(){return{}});
Promise.all([rq,mp]).then(function(a){var rows=a[0]||[],M=a[1]||{},fire=0;
 S.forEach(function(s){var cls=s.dataset.cls,root=s.dataset.root,list=rows.filter(function(r){return !cls||r.class_name===cls});
  function link(r){var x=M[r.class_name+'|'+r.full_name];return x&&x[0]?root+x[0]:null}
  function ph(r){var x=M[r.class_name+'|'+r.full_name];return x?x[1]:''}
  if(s.dataset.sbd==='today'){var td=list.filter(function(r){return r.days_left===0});if(!td.length){s.remove();return}
   var L=s.querySelector('.sbd-list');td.forEach(function(r){var h=link(r),c=el(h?'a':'div','hbd-p sbd-p');if(h)c.href=h;
    c.appendChild(av(ph(r),r.full_name,'hbd-ph'));
    var t=el('span','hbd-pt');t.appendChild(el('b',null,r.full_name));t.appendChild(el('small',null,Lb.cls.replace('{c}',r.class_name)));c.appendChild(t);L.appendChild(c);
    var z=document.createElement('div');z.className='kqw-zone';z.hidden=true;z.dataset.wk='student';z.dataset.wt=r.class_name+'|'+r.full_name;z.dataset.wn=r.full_name;
    s.querySelector('.sbd-wz').appendChild(z);if(window.KQW)KQW.mount(z)});
   if(td.length>1){var H=s.querySelector('.hbd-h');H.textContent=H.dataset.many}s.hidden=false;fire=1;return}
  var G=s.querySelector('.sbd-grid');
  if(!list.length){if(cls){s.remove();return}s.querySelector('.sbd-none').hidden=false;s.hidden=false;return}
  list.forEach(function(r){var h=link(r),c=el(h?'a':'div','bdcard'+(r.days_left===0?' bdtoday':''));if(h)c.href=h;c.style.setProperty('--ac','#db2777');
   c.appendChild(av(ph(r),r.full_name));var t=el('span','bdt');t.appendChild(el('b',null,r.full_name));
   t.appendChild(el('small',null,fmt(r.m,r.d)+(cls?'':' · '+Lb.cls.replace('{c}',r.class_name))));
   t.appendChild(el('em','bdleft',r.days_left===0?Lb.t:r.days_left===1?Lb.tm:Lb.in.replace('{n}',r.days_left)));c.appendChild(t);G.appendChild(c)});
  s.hidden=false});
 if(fire&&window.KQFX)KQFX.auto(location.pathname)});
})();</script>""")


def profile(lang, i, cls, name, sb):
    """Student profile: birthday chip (hero), "Birthday" row (facts), and on the day a greeting strip + fireworks.
    Filled by the browser from student_birthday_public(class, name) (portal/sql/70): day + month only, never the year."""
    esc = _html.escape
    cake = HBD.SVG_CAKE.replace('width="22" height="22"', 'width="16" height="16"')
    ban = (f'<div class="bdban" id="sbdBan" hidden><span class="bdconf" aria-hidden="true"></span>{HBD.SVG_CAKE}'
           f'<b>{BD.T["today"][i].format(n=esc(name))}</b><button type="button" class="hbd-b bdfx" data-fx="1">{BD.T["fx"][i]}</button></div>'
           + BD.wish_zone("student", f"{cls}|{name}", name).replace('class="kqw-zone"', 'class="kqw-zone kqw-solo" id="sbdWish"', 1))
    chip = f'<span class="tpchip bday" id="sbdChip" hidden title="{BD.T["bd"][i]}">{cake} <span class="sbd-d"></span><em class="bdleft"></em></span>'
    fact = f'<div class="bdfact" id="sbdFact" hidden><dt>{BD.T["bd"][i]}</dt><dd>{cake} <span class="sbd-d"></span><em class="bdleft"></em></dd></div>'
    lab = {"t": BD.T["today_s"][i], "tm": BD.T["tomorrow"][i], "in": BD.T["in"][i], "mon": BD.MONTHS[lang], "lang": lang}
    js = BD.FX + BD.wish_js(i) + ("<script>(function(){"
        f"var SB={json.dumps(sb[0])},K={json.dumps(sb[1])},Lb={json.dumps(lab, ensure_ascii=False)},C={json.dumps(cls)},N={json.dumps(name, ensure_ascii=False)};"
        r"""fetch(SB+'/rest/v1/rpc/student_birthday_public',{method:'POST',headers:{apikey:K,Authorization:'Bearer '+K,'Content-Type':'application/json'},
 body:JSON.stringify({p_class:C,p_name:N})}).then(function(r){return r.ok?r.json():[]}).then(function(a){var r=a&&a[0];if(!r)return;
 var n=Lb.mon[r.m-1],ds=Lb.lang==='en'||Lb.lang==='ru'?r.d+' '+n:r.d+'-'+n,
  lf=r.days_left===0?Lb.t:r.days_left===1?Lb.tm:r.days_left<=30?Lb.in.replace('{n}',r.days_left):'';
 ['sbdChip','sbdFact'].forEach(function(id){var e=document.getElementById(id);if(!e)return;e.querySelector('.sbd-d').textContent=ds;
  var l=e.querySelector('.bdleft');if(lf)l.textContent=lf;else l.remove();if(r.days_left===0)e.classList.add('bdtoday');e.hidden=false});
 if(r.days_left===0){var b=document.getElementById('sbdBan');if(b)b.hidden=false;var wz=document.getElementById('sbdWish');if(wz&&window.KQW)KQW.mount(wz);if(window.KQFX)KQFX.auto(location.pathname)}}).catch(function(){});
})();</script>""")
    return ban, chip, fact, js
