# Home page: "New certificates" — the latest certificates of current students, live from the school portal
# (cert_matrix(), shared with the certificates page). Each card links to the student's profile page.
# Hidden when nothing new was issued in the last 45 days.
import json
import certmatrix as CMX
import classpg as CP

L = lambda a, b, c, d: (a, b, c, d)
T = dict(
 h=L("Jańa sertifikatlar", "New certificates", "Yangi sertifikatlar", "Новые сертификаты"),
 p=L("Oqıwshılarımızdıń sońǵı jetiskenlikleri — mektep portalınan janlı.", "Our students’ latest achievements, live from the school portal.",
     "O‘quvchilarimizning so‘nggi yutuqlari — maktab portalidan jonli.", "Последние достижения наших учеников — прямо с портала школы."),
 all=L("Barlıq sertifikatlar", "All certificates", "Barcha sertifikatlar", "Все сертификаты"),
 today=L("búgin", "today", "bugun", "сегодня"), ago=L("{n} kún aldın", "{n} days ago", "{n} kun oldin", "{n} дн. назад"),
 nat=L("Milliy sertifikat", "National certificate", "Milliy sertifikat", "Национальный сертификат"),
)

JS = r"""(function(){var W=document.getElementById('cwall');if(!W)return;var D=CWD,T=D.t;
var esc=function(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
var days=function(d){return Math.floor((Date.now()+18e6)/864e5)-Date.parse(String(d).slice(0,10))/864e5};   // whole days, Tashkent (UTC+5)
cmGet(D.sb[0]+'/rest/v1/rpc/cert_matrix',D.sb[1]).then(function(x){
  var S=x.s||[],L=[];(x.c||[]).forEach(function(c){var s=S[c[0]];if(!s||!c[7])return;var n=days(c[7]);if(n<0||n>45)return;L.push({s:s,c:c,n:n})});
  if(!L.length)return;L.sort(function(a,b){return a.n-b.n||String(a.s[0]).localeCompare(b.s[0])});
  var k=function(c){var t=String(c[3]||'').toLowerCase();return /ielts/.test(t)?'ielts':/sat/.test(t)?'sat':'nat'};
  var col=function(c){var t=k(c);if(t!=='nat')return t==='ielts'?'IELTS':'SAT';var s=(String(c[1])+' '+String(c[3])).toLowerCase(),m=D.re;for(var i=0;i<m.length;i++)if(new RegExp(m[i][0]).test(s))return m[i][1];return c[1]};
  W.querySelector('.cw-l').innerHTML=L.slice(0,6).map(function(e){var c=e.c,s=e.s,t=k(c),u=D.u[s[0]+'|'+s[1]],big=t==='nat'?(c[4]||c[5]||'✓'):(c[5]||c[4]||'✓');
    var inner='<span class="cw-b k-'+t+'"><b>'+esc(big)+'</b>'+(t==='nat'&&c[5]?'<small>'+esc(c[5])+'</small>':'<small>'+(t==='ielts'?'IELTS':'SAT')+'</small>')+'</span>'+
      '<span class="cw-t"><b>'+esc(s[0])+'</b><small>'+esc(s[1])+' · '+esc(col(c))+'</small><em>'+esc(e.n===0?T.today:T.ago.replace('{n}',e.n))+'</em></span>';
    return u?'<a class="cw-c" href="'+esc('classes/'+String(s[1]).toLowerCase()+'/'+u+'/')+'">'+inner+'</a>':'<div class="cw-c">'+inner+'</div>'}).join('');
  W.hidden=false}).catch(function(){});
})();"""

# subject columns found the same way as cert-core.js colOf (order matters)
RE = [("qoraqalpoq|qaraqalpaq", "kaa"), ("ingliz|english|inglis", "en"), ("tarix|tariyx|history", "tar"), ("o[‘'`ʻ’]?zb|ózbek", "uz"),
      ("rus tili|russ", "ru"), ("kimyo|ximiya|chem", "kim"), ("fizika|physics", "fiz"), ("biolog", "bio"), ("geograf", "geo"), ("matem|math", "ma")]


def section(i, up, sb):
    urls = {f'{r["n"]}|{r["c"]}': sub.rstrip("/").split("/")[-1] for sub, r in CP.STU.items()}   # name|class -> page slug
    t = {k: v[i] for k, v in T.items()}
    d = {"t": t, "sb": list(sb), "u": urls, "re": [[a, CMX.COLS[b][0][i]] for a, b in RE] + [["turk tili", L("Túrk tili", "Turkish", "Turk tili", "Турецкий язык")[i]]]}
    return (f'<section id="cwall" class="band cwall" hidden><div class="wrap"><div class="cw-h"><div><h2>{T["h"][i]}</h2><p>{T["p"][i]}</p></div>'
            f'<a class="cw-all" href="{CMX.SUB}">{T["all"][i]} →</a></div><div class="cw-l"></div></div></section>'
            f'<script>var CWD={json.dumps(d, ensure_ascii=False, separators=(",", ":"))};{CMX.CMGET}{JS}</script>')
