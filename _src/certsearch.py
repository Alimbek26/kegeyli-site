# "Find a certificate" on achievements/certificates/: search by a student's name or a subject, current students and graduates.
# Only what the website already shows is in the list (name, class or graduation year, subject, level, result);
# a row opens the person's page; the PDF can be downloaded here too after sign-in (certdl.py). Prefix csr-.
# Shown on achievements/ and achievements/certificates/.
import html, json
import certdl as CDL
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
function k(s){return String(s).toLowerCase().replace(/[ıáǵġńóúў]/g,function(c){return M[c]}).replace(/[ʻ’'‘]/g,'')}
D.r.forEach(function(r){r.k=k(r[0]+' '+D.s[r[1]].join(' ')+' '+r[4]+' '+r[5]+' '+(r[7]||''))});
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function run(){var w=k(q.value).split(/\s+/).filter(Boolean),v=q.value.trim().length>1;U.textContent='';B.hidden=true;N.textContent='';if(!v)return;
 var f=D.r.filter(function(r){return w.every(function(x){return r.k.indexOf(x)>=0})});N.textContent=f.length?D.n.replace('{n}',f.length):D.none;
 f.slice(0,lim).forEach(function(r){var li=el('li'),a=el('a');a.href=r[6];a.appendChild(el('span','csr-l',r[2]));var d=el('span');d.appendChild(el('b','',r[0]));d.appendChild(el('small','',D.s[r[1]][D.i]+(r[5]?' · '+r[5]:'')+(r[3]?' · '+r[3]:'')+' · '+r[4]));if(r[7])d.appendChild(el('small','csr-t',D.t+': '+r[7]));a.appendChild(d);li.appendChild(a);li.className='cdl-row';var c=el('div','cdl');c.dataset.cn=r[8]?r[0]+' '+r[8]:r[0];c.dataset.cs=D.p[r[1]];c.dataset.cd=r[9];li.appendChild(c);U.appendChild(li)});document.dispatchEvent(new Event('cdl-scan'));
 B.hidden=f.length<=lim}
q.addEventListener('input',function(){lim=20;run()});B.addEventListener('click',function(){lim+=40;run()});if(q.value)run()})();</script>"""


_PAGES = {}
def pages():
    """{("c" | "g", portal name): address of the person's page}"""
    if not _PAGES:
        import alumni as ALU
        import classpg as KG
        _PAGES.update({("c", r["n"]): s for s, r in KG.STU.items()})
        _PAGES.update({("g", CL.NAMES[p["cy"]]): f'alumni/{p["slug"]}/' for p in ALU.PEOPLE if p["cy"] in CL.NAMES})
    return _PAGES


def block(i, href):
    if not CL.ROWS:
        return ""
    page = pages()
    subs = []; raw = []; rows = []
    for r in sorted(CL.ROWS, key=lambda r: (r.issued or "", r.name), reverse=True):
        sub = page.get((r.grp, r.name))
        if not sub:
            continue
        nm = CE.SUBJ.get(r.subject, (r.subject,) * 4)
        if r.subject not in raw:
            raw.append(r.subject); subs.append(nm)
        res = "" if r.result is None else f"{r.result:g}"
        ex = {"ielts": "IELTS", "sat": "SAT", "cefr": "CEFR"}.get(r.kind, "")
        big = res if r.kind in ("ielts", "sat") else r.level
        who = T["g"][i].format(y=r.cls) if r.grp == "g" else T["c"][i].format(c=r.cls)
        rows.append([" ".join(r.name.split()[:2]), raw.index(r.subject), big, "" if big == res else res, who, "" if ex == nm[1] else ex, href(sub), CL.teacher(r.teacher, i) or "", " ".join(r.name.split()[2:]), r.issued or ""])
    d = json.dumps(dict(r=rows, s=subs, p=raw, i=i, n=T["n"][i], none=T["none"][i], t=CL.TEACHER_L[i]), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    e = html.escape
    return (f'{CSS}<div class="card csr"><h2>{T["h"][i]}</h2><p>{T["p"][i]}</p><input type="search" id="csr-q" placeholder="{e(T["ph"][i])}" aria-label="{e(T["h"][i])}" autocomplete="off">'
            f'<p class="csr-n" id="csr-n" role="status"></p><ul id="csr-u"></ul><button type="button" class="btn s" id="csr-b" hidden>{T["more"][i]}</button>{CDL.note(i)}</div>' + JS.replace("__D__", d))
