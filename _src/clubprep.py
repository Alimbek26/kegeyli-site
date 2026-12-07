# "Preparation groups" section for a club page (e.g. clubs/sat-club/), read live from the portal.
# Admins and class teachers manage the groups in the portal (certs.html → Groups). The page asks the
# public cert_matrix() function (sql/30–31) for the groups of one subject and shows them with their
# schedule, place, teacher and students. Nothing to rebuild: a change in the portal shows at once.
import json
import certmatrix as CMX

L = lambda a, b, c, d: (a, b, c, d)
T = dict(
 h=L("Tayarlıq toparları", "Preparation groups", "Tayyorlov guruhlari", "Группы подготовки"),
 p=L("Portaldaǵı maǵlıwmatlar boyınsha avtomat jańalanadı.", "Updated automatically from the school portal.",
     "Portaldagi ma’lumotlar asosida avtomatik yangilanadi.", "Обновляется автоматически по данным школьного портала."),
 load=L("Júklenip atır…", "Loading…", "Yuklanmoqda…", "Загрузка…"),
 none=L("Házirshe topar ashılmaǵan.", "No groups have been opened yet.", "Hozircha guruh ochilmagan.", "Группы пока не открыты."),
 err=L("Toparlardı júklew múmkin bolmadı.", "Could not load the groups.", "Guruhlarni yuklab bo‘lmadi.", "Не удалось загрузить группы."),
 stu=L("Oqıwshılar", "Students", "O‘quvchilar", "Ученики"),
 nost=L("Ele oqıwshı qosılmaǵan.", "No students added yet.", "Hali o‘quvchi qo‘shilmagan.", "Ученики ещё не добавлены."),
 all=L("Barlıq tayarlıq toparları", "All preparation groups", "Barcha tayyorlov guruhlari", "Все группы подготовки"),
)
SUB = "certificates/groups/"
NAME = L("Tayarlıq toparları", "Preparation groups", "Tayyorlov guruhlari", "Группы подготовки")
DESC = L("Sertifikat imtixanlarına tayarlıq toparları: qaysı pán, kim sabaq beredi, qashan hám qay jerde, toparda kimler bar. Portaldan janlı jańalanadı.",
         "Groups preparing for certificate exams: the subject, the teacher, when and where they meet and who is in each group. Live from the school portal.",
         "Sertifikat imtihonlariga tayyorlov guruhlari: qaysi fan, kim dars beradi, qachon va qayerda, guruhda kimlar bor. Portaldan jonli yangilanadi.",
         "Группы подготовки к сертификационным экзаменам: предмет, преподаватель, когда и где занятия и кто в группе. Данные с портала в реальном времени.")
P = dict(
 lead=L("Mektepte sertifikat imtixanlarına tayarlıq toparları. Toparlar hám olardıń oqıwshıları mektep portalında basqarıladı hám bul bette birden kórinedi.",
        "The school’s groups preparing for certificate exams. Groups and their students are managed in the school portal and appear here straight away.",
        "Maktabdagi sertifikat imtihonlariga tayyorlov guruhlari. Guruhlar va ularning o‘quvchilari maktab portalida boshqariladi va bu sahifada darhol ko‘rinadi.",
        "Группы подготовки к сертификационным экзаменам в школе. Группы и их ученики ведутся на школьном портале и сразу появляются здесь."),
 k_g=L("topar", "groups", "guruh", "групп"), k_s=L("oqıwshı toparlarda", "students in groups", "o‘quvchi guruhlarda", "учеников в группах"),
 k_t=L("muǵallim", "teachers", "o‘qituvchi", "преподавателей"), k_p=L("pán", "subjects", "fan", "предметов"),
 alls=L("Barlıq pánler", "All subjects", "Barcha fanlar", "Все предметы"),
 q=L("Oqıwshı yamasa muǵallim izlew", "Search a student or teacher", "O‘quvchi yoki o‘qituvchi qidirish", "Поиск ученика или преподавателя"),
 nores=L("Hesh nárse tabılmadı.", "Nothing found.", "Hech narsa topilmadi.", "Ничего не найдено."),
 matrix=L("Sertifikatlar kestesi", "Certificate table", "Sertifikatlar jadvali", "Таблица сертификатов"),
)
MON = [["yan", "fev", "mar", "apr", "may", "iyun", "iyul", "avg", "sen", "okt", "noy", "dek"],
       ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
       ["yan", "fev", "mar", "apr", "may", "iyun", "iyul", "avg", "sen", "okt", "noy", "dek"],
       ["янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"]]

JS = r"""(function(){var D=CPD,T=D.t,box=document.getElementById('clprep');if(!box)return;
var esc=function(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
var fill=function(s,o){return String(s).replace(/\{(\w+)\}/g,function(_,k){return o[k]})};
var fmtD=function(d){if(!d)return'';var p=String(d).slice(0,10).split('-');return +p[2]+' '+D.mon[+p[1]-1]+' '+p[0]};
var sched=function(g){var d=(g[4]||[]).slice().sort().map(function(n){return T.days[n-1]}).join(', ');
  var t=g[5]?String(g[5]).slice(0,5)+(g[6]?'–'+String(g[6]).slice(0,5):''):'';return[d,t].filter(Boolean).join(' · ')};
var row=function(ic,a,b){return b?'<div class="cqr"><span class="cqi" aria-hidden="true">'+ic+'</span><div><small>'+esc(a)+'</small><b>'+b+'</b></div></div>':''};
var I=function(p){return'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'+p+'</svg>'};
var IC={t:I('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),p:I('<path d="M12 21s-7-6.1-7-11a7 7 0 0 1 14 0c0 4.9-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>'),
 c:I('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'),e:I('<path d="M9 11l3 3 8-8"/><path d="M20 12v7a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h9"/>')};
function card(g,mem){
  var place=g[7]==='outside'?esc([g[9]||T.outside,g[10]].filter(Boolean).join(', ')):(g[8]?esc(fill(T.room,{r:g[8]})):esc(T.school));
  if(g[11]&&/^https:\/\//.test(g[11]))place+=' · <a href="'+esc(g[11])+'" target="_blank" rel="noopener">'+esc(T.map)+' →</a>';
  var tn=g[2]&&D.tn[g[2]],who='';
  if(D.teacher)who='';else if(tn)who='<a class="cqt" href="'+D.th+esc(g[2])+'/">'+(tn[1]?'<img src="'+D.up+'photos/teachers/'+esc(g[2])+'-s.jpg" alt="" width="40" height="40" loading="lazy">':'')+'<span><small>'+esc(T.gteach)+'</small><b>'+esc(tn[0])+'</b></span></a>';
  else if(g[3])who='<div class="cqt"><span><small>'+esc(T.gteach)+'</small><b>'+esc(g[3])+'</b></span></div>';
  var per=(g[12]||g[13])?esc([fmtD(g[12]),fmtD(g[13])].filter(Boolean).join(' – ')):'';
  mem.sort(function(a,b){return a[1].localeCompare(b[1],undefined,{numeric:true})||a[0].localeCompare(b[0])});
  var ml=mem.length?'<ul class="cqm">'+mem.map(function(s){return'<li><b>'+esc(s[0])+'</b><span>'+esc(s[1])+'</span></li>'}).join('')+'</ul>':'<p class="clempty">'+esc(T.nost)+'</p>';
  var sj=D.cols?'<span class="cqs">'+esc(D.cols[g[0]]||g[0])+'</span>':'';
  return'<article class="cqg" data-s="'+esc(g[0])+'" data-q="'+esc([g[1],tn?tn[0]:g[3]||''].concat(mem.map(function(m){return m[0]})).join(' ').toLowerCase())+'"><header><div>'+sj+'<h3>'+esc(g[1])+'</h3></div><span class="cqn">'+esc(fill(T.gmem,{n:mem.length}))+'</span></header>'+who+
   '<div class="cqrs">'+row(IC.t,T.when,esc(sched(g)))+row(IC.p,T.where,place)+row(IC.c,T.period,per)+row(IC.e,T.exam,g[14]?esc(fmtD(g[14])):'')+'</div>'+
   (g[15]?'<p class="cqnote">'+esc(g[15])+'</p>':'')+
   '<details class="cqd"'+(mem.length&&mem.length<=12?' open':'')+'><summary>'+esc(T.stu)+' · '+mem.length+'</summary>'+ml+'</details></article>';
}
fetch(D.sb[0]+'/rest/v1/rpc/cert_matrix',{method:'POST',headers:{apikey:D.sb[1],Authorization:'Bearer '+D.sb[1],'Content-Type':'application/json'},body:'{}'})
 .then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(x){
  var S=x.s||[],gs=[],M={};(x.m||[]).forEach(function(r){var s=S[r[0]];if(s)(M[r[1]]=M[r[1]]||[]).push(s)});
  var GG=[],st={},te={},sj={};(x.g||[]).forEach(function(g,i){if((!D.subj.length||D.subj.indexOf(g[0])>=0)&&(!D.teacher||g[2]===D.teacher)){GG.push([g,M[i]||[]]);(M[i]||[]).forEach(function(m){st[m[0]+'|'+m[1]]=1});if(g[2]||g[3])te[g[2]||g[3]]=1;sj[g[0]]=1}});
  var order=Object.keys(D.cols||{});GG.sort(function(a,b){return (order.indexOf(a[0][0])-order.indexOf(b[0][0]))||String(a[0][1]).localeCompare(String(b[0][1]))});
  GG.forEach(function(p){gs.push(card(p[0],p[1]))});
  if(D.teacher){if(!gs.length)return;var sec=document.getElementById('tp-prep');if(sec)sec.hidden=false;var nl=document.getElementById('tpnprep');if(nl)nl.hidden=false}
  if(!gs.length){box.innerHTML='<p class="clempty">'+esc(T.none)+'</p>';return}
  var h='';
  if(D.page){var k=function(n,l){return'<div class="cqk"><b>'+n+'</b><span>'+esc(l)+'</span></div>'};
   h+='<div class="cqks">'+k(GG.length,T.k_g)+k(Object.keys(st).length,T.k_s)+k(Object.keys(te).length,T.k_t)+k(Object.keys(sj).length,T.k_p)+'</div>';
   h+='<div class="cqf"><input type="search" id="cqq" placeholder="'+esc(T.q)+'" aria-label="'+esc(T.q)+'"><div class="cqc" role="group"><button type="button" class="on" data-s="">'+esc(T.alls)+'</button>'+
    order.filter(function(c){return sj[c]}).map(function(c){return'<button type="button" data-s="'+c+'">'+esc(D.cols[c])+'</button>'}).join('')+'</div></div>';}
  box.innerHTML=h+'<div class="cqgs">'+gs.join('')+'</div><p class="clempty" id="cqnr" hidden>'+esc(T.nores)+'</p>';
  if(D.page){var cur='',q=document.getElementById('cqq'),run=function(){var v=q.value.trim().toLowerCase(),n=0;
    box.querySelectorAll('.cqg').forEach(function(e){var ok=(!cur||e.dataset.s===cur)&&(!v||e.dataset.q.indexOf(v)>=0);e.hidden=!ok;if(ok)n++});
    document.getElementById('cqnr').hidden=n>0};
   q.addEventListener('input',run);
   box.querySelectorAll('.cqc button').forEach(function(b){b.addEventListener('click',function(){cur=b.dataset.s;box.querySelectorAll('.cqc button').forEach(function(x){x.classList.toggle('on',x===b)});run()})});
   var hs=location.hash.slice(1);if(hs&&sj[hs]){var b=box.querySelector('.cqc [data-s="'+hs+'"]');if(b)b.click()}}
 }).catch(function(){if(D.teacher)return;box.innerHTML='<p class="clempty">'+esc(T.err)+'</p>'});
})();"""


def _data(i, up, href, subj, sb_url, sb_key, page=False):
    _, _, names = CMX._teacher_index()
    t = {k: v[i] for k, v in T.items()}
    t.update({k: v[i] for k, v in P.items()})
    t.update({k: CMX.T[k][i] for k in ("gmem", "when", "where", "gteach", "period", "exam", "room", "school", "outside", "map", "days")})
    data = {"t": t, "mon": MON[i], "subj": list(subj), "sb": [sb_url, sb_key], "up": up, "th": href("teachers/"),
            "tn": {k: [v[0][i], v[1]] for k, v in names.items()}}
    if page:
        data.update(page=1, cols={k: v[0][i] for k, v in CMX.COLS.items()})
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def teacher(i, up, href, slug_, sb_url, sb_key, svg_h2):
    """Teacher profile: their preparation groups. Hidden until the portal returns at least one group."""
    d = json.loads(_data(i, up, href, [], sb_url, sb_key, True)); d.pop("page"); d["teacher"] = slug_; d["tn"] = {}
    return (f'<section class="tpsec" id="tp-prep" hidden style="--c:#0f766e"><h2>{svg_h2} {T["h"][i]}</h2>'
            f'<p class="cqlead">{T["p"][i]} <a href="{href(SUB)}">{T["all"][i]} →</a></p><div id="clprep" aria-live="polite"></div>'
            f'<script>var CPD={json.dumps(d, ensure_ascii=False, separators=(",", ":"))};{JS}</script></section>')


def section(i, up, href, colour, subj, sb_url, sb_key):
    return (f'<section class="clsec" id="prep" style="--c:{colour}"><h2>{T["h"][i]}</h2><p class="cqlead">{T["p"][i]} '
            f'<a href="{href(SUB)}">{T["all"][i]} →</a></p>'
            f'<div id="clprep" aria-live="polite"><p class="clempty">{T["load"][i]}</p></div>'
            f'<script>var CPD={_data(i, up, href, subj, sb_url, sb_key)};{JS}</script></section>')


def page(i, up, href, sb_url, sb_key):
    return (f'<p class="lead2">{P["lead"][i]}</p>'
            f'<div id="clprep" class="cqpage" style="--c:#0f766e" aria-live="polite"><p class="clempty">{T["load"][i]}</p></div>'
            f'<p class="btns"><a class="btn s" href="{href(CMX.SUB)}">{P["matrix"][i]} →</a></p>'
            f'<script>var CPD={_data(i, up, href, [], sb_url, sb_key, True)};{JS}</script>')
