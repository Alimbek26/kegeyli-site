# "Find a certificate" on achievements/certificates/: search by a student's name or a subject, current students and graduates.
# Only what the website already shows is in the list (name, class or graduation year, subject, level, result);
# a row opens the person's page, where the PDF can be downloaded after sign-in. Prefix csr-.
import html, json
import certlive as CL
import certs_data as CE

L = lambda *a: a
T = dict(
 h=L("Sertifikattı izlew", "Find a certificate", "Sertifikatni qidirish", "Найти сертификат"),
 p=L("Oqıwshınıń atın yamasa pándi jazıń.", "Type a student’s name or a subject.", "O‘quvchi ismini yoki fanni yozing.", "Введите имя ученика или предмет."),
 ph=L("Mısalı: tariyx yamasa Aynura", "For example: history or Aynura", "Masalan: tarix yoki Aynura", "Например: история или Айнура"),
 n=L("{n} sertifikat tabıldı", "{n} certificates found", "{n} ta sertifikat topildi", "Найдено сертификатов: {n}"),
 none=L("Hesh nárse tabılmadı.", "Nothing found.", "Hech narsa topilmadi.", "Ничего не найдено."),
 more=L("Jáne kórsetiw", "Show more", "Yana ko‘rsatish", "Показать ещё"),
 g=L("{y}-jıl pitkeriwshisi", "Class of {y}", "{y}-yil bitiruvchisi", "Выпуск {y}"),
 c=L("{c}-klass", "Class {c}", "{c}-sinf", "{c} класс"),
)
CSS = """<style>.csr .csr-t{display:block}.csr{margin:18px 0}.csr h2{margin:0 0 4px}.csr p{margin:0 0 10px}.csr input{width:100%;min-height:48px;padding:0 16px;border:1px solid var(--line);border-radius:14px;background:var(--card);color:var(--ink);font:inherit}
.csr-n{margin:10px 0 0!important;color:var(--soft);font-size:14px}.csr ul{list-style:none;margin:10px 0 0;padding:0;display:grid;gap:8px}
.csr li a{display:grid;grid-template-columns:58px minmax(0,1fr);gap:12px;align-items:center;padding:9px 12px;border:1px solid var(--line);border-radius:12px;color:var(--ink);text-decoration:none}.csr li a:hover{border-color:#0b7a8f}
.csr-l{display:grid;place-items:center;height:40px;border-radius:10px;background:#0b7a8f;color:#fff;font-weight:800}.csr li b{display:block}.csr li small{color:var(--soft);font-size:13.5px}.csr button{margin-top:10px}</style>"""
JS = r"""<script>(function(){var D=__D__,q=document.getElementById('csr-q'),U=document.getElementById('csr-u'),N=document.getElementById('csr-n'),B=document.getElementById('csr-b'),lim=20;
var M={'ı':'i','á':'a','ǵ':'g','ġ':'g','ń':'n','ó':'o','ú':'u','ў':'u'};
// names are kept in Latin letters: a name typed in Cyrillic ("Айнура") is turned into Latin first
var Y='а a б b в v г g ғ g д d е e ё yo ж j з z и i й y к k қ q л l м m н n ң n о o ө o п p р r с s т t у u ү u ў w ф f х x ҳ h ц ts ч ch ш sh щ sh ъ  ы i ь  э e ю yu я ya ә a'.split(' '),R={};
for(var y=0;y<Y.length;y+=2)R[Y[y]]=Y[y+1];
function k(s){return String(s).toLowerCase().replace(/[ıáǵġńóú]/g,function(c){return M[c]}).replace(/[ʻ’'‘]/g,'').replace(/[а-яёғқңөўүҳә]/g,function(c){return R[c]||''})}
D.r.forEach(function(r){r.k=k(r[0]+' '+D.s[r[1]].join(' ')+' '+r[4]+' '+r[5]+' '+(r[7]||''))});
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function run(){var w=k(q.value).split(/\s+/).filter(Boolean),v=q.value.trim().length>1;U.textContent='';B.hidden=true;N.textContent='';if(!v)return;
 var f=D.r.filter(function(r){return w.every(function(x){return r.k.indexOf(x)>=0})});N.textContent=f.length?D.n.replace('{n}',f.length):D.none;
 f.slice(0,lim).forEach(function(r){var li=el('li'),a=el('a');a.href=r[6];a.appendChild(el('span','csr-l',r[2]));var d=el('span');d.appendChild(el('b','',r[0]));d.appendChild(el('small','',D.s[r[1]][D.i]+(r[5]?' · '+r[5]:'')+(r[3]?' · '+r[3]:'')+' · '+r[4]));if(r[7])d.appendChild(el('small','csr-t',D.t+': '+r[7]));a.appendChild(d);li.appendChild(a);U.appendChild(li)});
 B.hidden=f.length<=lim}
q.addEventListener('input',function(){lim=20;run()});B.addEventListener('click',function(){lim+=40;run()});if(q.value)run()})();</script>"""


def block(i, href):
    if not CL.ROWS:
        return ""
    import alumni as ALU
    import classpg as KG
    page = {("c", r["n"]): s for s, r in KG.STU.items()}
    page.update({("g", CL.NAMES[p["cy"]]): f'alumni/{p["slug"]}/' for p in ALU.PEOPLE if p["cy"] in CL.NAMES})
    subs = []; rows = []
    for r in sorted(CL.ROWS, key=lambda r: (r.issued or "", r.name), reverse=True):
        sub = page.get((r.grp, r.name))
        if not sub:
            continue
        nm = CE.SUBJ.get(r.subject, (r.subject,) * 4)
        if nm not in subs:
            subs.append(nm)
        res = "" if r.result is None else f"{r.result:g}"
        ex = {"ielts": "IELTS", "sat": "SAT", "cefr": "CEFR"}.get(r.kind, "")
        big = res if r.kind in ("ielts", "sat") else r.level
        who = T["g"][i].format(y=r.cls) if r.grp == "g" else T["c"][i].format(c=r.cls)
        rows.append([" ".join(r.name.split()[:2]), subs.index(nm), big, "" if big == res else res, who, "" if ex == nm[1] else ex, href(sub), CL.teacher(r.teacher, i) or ""])
    d = json.dumps(dict(r=rows, s=subs, i=i, n=T["n"][i], none=T["none"][i], t=CL.TEACHER_L[i]), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    e = html.escape
    return (f'{CSS}<div class="card csr"><h2>{T["h"][i]}</h2><p>{T["p"][i]}</p><input type="search" id="csr-q" placeholder="{e(T["ph"][i])}" aria-label="{e(T["h"][i])}" autocomplete="off">'
            f'<p class="csr-n" id="csr-n" role="status"></p><ul id="csr-u"></ul><button type="button" class="btn s" id="csr-b" hidden>{T["more"][i]}</button></div>' + JS.replace("__D__", d))
