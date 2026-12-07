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
 all=L("Barlıq sertifikat toparları", "All certificate groups", "Barcha sertifikat guruhlari", "Все группы по сертификатам"),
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
  if(tn)who='<a class="cqt" href="'+D.th+esc(g[2])+'/">'+(tn[1]?'<img src="'+D.up+'photos/teachers/'+esc(g[2])+'-s.jpg" alt="" width="40" height="40" loading="lazy">':'')+'<span><small>'+esc(T.gteach)+'</small><b>'+esc(tn[0])+'</b></span></a>';
  else if(g[3])who='<div class="cqt"><span><small>'+esc(T.gteach)+'</small><b>'+esc(g[3])+'</b></span></div>';
  var per=(g[12]||g[13])?esc([fmtD(g[12]),fmtD(g[13])].filter(Boolean).join(' – ')):'';
  mem.sort(function(a,b){return a[1].localeCompare(b[1],undefined,{numeric:true})||a[0].localeCompare(b[0])});
  var ml=mem.length?'<ul class="cqm">'+mem.map(function(s){return'<li><b>'+esc(s[0])+'</b><span>'+esc(s[1])+'</span></li>'}).join('')+'</ul>':'<p class="clempty">'+esc(T.nost)+'</p>';
  return'<article class="cqg"><header><h3>'+esc(g[1])+'</h3><span class="cqn">'+esc(fill(T.gmem,{n:mem.length}))+'</span></header>'+who+
   '<div class="cqrs">'+row(IC.t,T.when,esc(sched(g)))+row(IC.p,T.where,place)+row(IC.c,T.period,per)+row(IC.e,T.exam,g[14]?esc(fmtD(g[14])):'')+'</div>'+
   (g[15]?'<p class="cqnote">'+esc(g[15])+'</p>':'')+
   '<details class="cqd"'+(mem.length&&mem.length<=12?' open':'')+'><summary>'+esc(T.stu)+' · '+mem.length+'</summary>'+ml+'</details></article>';
}
fetch(D.sb[0]+'/rest/v1/rpc/cert_matrix',{method:'POST',headers:{apikey:D.sb[1],Authorization:'Bearer '+D.sb[1],'Content-Type':'application/json'},body:'{}'})
 .then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(x){
  var S=x.s||[],gs=[],M={};(x.m||[]).forEach(function(r){var s=S[r[0]];if(s)(M[r[1]]=M[r[1]]||[]).push(s)});
  (x.g||[]).forEach(function(g,i){if(D.subj.indexOf(g[0])>=0)gs.push(card(g,M[i]||[]))});
  box.innerHTML=gs.length?'<div class="cqgs">'+gs.join('')+'</div>':'<p class="clempty">'+esc(T.none)+'</p>';
 }).catch(function(){box.innerHTML='<p class="clempty">'+esc(T.err)+'</p>'});
})();"""


def section(i, up, href, colour, subj, sb_url, sb_key):
    _, _, names = CMX._teacher_index()
    t = {k: v[i] for k, v in T.items()}
    t.update({k: CMX.T[k][i] for k in ("gmem", "when", "where", "gteach", "period", "exam", "room", "school", "outside", "map", "days")})
    data = {"t": t, "mon": MON[i], "subj": list(subj), "sb": [sb_url, sb_key], "up": up, "th": href("teachers/"),
            "tn": {k: [v[0][i], v[1]] for k, v in names.items()}}
    return (f'<section class="clsec" id="prep" style="--c:{colour}"><h2>{T["h"][i]}</h2><p class="cqlead">{T["p"][i]} '
            f'<a href="{href(CMX.SUB)}">{T["all"][i]} →</a></p>'
            f'<div id="clprep" aria-live="polite"><p class="clempty">{T["load"][i]}</p></div>'
            f'<script>var CPD={json.dumps(data, ensure_ascii=False, separators=(",", ":"))};{JS}</script></section>')
