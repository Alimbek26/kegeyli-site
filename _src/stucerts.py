# Certificates on a student's public profile (classes/<class>/<student>/), live from the school portal.
# The page is built with the certificates known at build time (certs_data.py) so it works without JavaScript,
# then asks the public cert_matrix() function (portal sql/28–31) for the current data: a certificate added in
# the portal shows here at once. Also shows the student's field and required certificates, exam registrations
# and preparation groups. Only what the public certificates page already shows is used: no certificate numbers
# and no files. After sign-in, the student and staff get a download button on each certificate with a file.
import hashlib, json, os
import certmatrix as CMX
import certlive as CL

L = lambda a, b, c, d: (a, b, c, d)
T = dict(
 k_valid=L("jaramlı sertifikat", "valid certificates", "amaldagi sertifikat", "действующих сертификатов"),
 k_best=L("eń joqarı nátiyje", "best result", "eng yuqori natija", "лучший результат"),
 k_req=L("kerekli sertifikat bar", "required certificates done", "kerakli sertifikat bor", "нужных сертификатов есть"),
 k_last=L("sońǵı sertifikat", "latest certificate", "oxirgi sertifikat", "последний сертификат"),
 field_h=L("Baǵdarı hám kerekli sertifikatlar", "Field and required certificates", "Yo‘nalishi va kerakli sertifikatlar", "Направление и нужные сертификаты"),
 nofield=L("Baǵdar ele tańlanbaǵan.", "No field chosen yet.", "Yo‘nalish hali tanlanmagan.", "Направление ещё не выбрано."),
 groups_h=L("Tayarlıq toparları", "Preparation groups", "Tayyorlov guruhlari", "Группы подготовки"),
 expired_h=L("Múddeti ótken sertifikatlar ({n})", "Expired certificates ({n})", "Muddati o‘tgan sertifikatlar ({n})", "Истёкшие сертификаты ({n})"),
 soon=L("{n} kúnnen keyin pitedi", "Expires in {n} days", "{n} kundan keyin tugaydi", "Истекает через {n} дн."),
 ok=L("Jaramlı", "Valid", "Amalda", "Действует"),
 new=L("Jańa", "New", "Yangi", "Новый"),
 none=L("Házirshe sertifikat joq.", "No certificates yet.", "Hozircha sertifikat yo‘q.", "Сертификатов пока нет."),
 live=L("Mektep portalınan janlı jańalanadı.", "Updated live from the school portal.", "Maktab portalidan jonli yangilanadi.", "Обновляется в реальном времени с портала школы."),
 issued=L("Berilgen", "Issued", "Berilgan", "Выдан"),
 lang=L("Milliy sertifikat (shet tili)", "National certificate (foreign language)", "Milliy sertifikat (chet tili)", "Национальный сертификат (иностранный язык)"),
 all=L("Barlıq oqıwshılar sertifikatları", "All students’ certificates", "Barcha o‘quvchilar sertifikatlari", "Сертификаты всех учеников"),
 pdf=L("Sertifikatlar esabatı (PDF)", "Certificate report (PDF)", "Sertifikatlar hisoboti (PDF)", "Отчёт о сертификатах (PDF)"),
 pdf_w=L("Tayarlanbaqta…", "Preparing…", "Tayyorlanmoqda…", "Готовим…"),
 pdf_e=L("Esabat ashılmadı. Internetti tekserip, qayta basıń.", "The report could not be made. Check the internet and press again.", "Hisobot ochilmadi. Internetni tekshirib, qayta bosing.", "Не удалось создать отчёт. Проверьте интернет и нажмите ещё раз."),
)
MON = [["yan", "fev", "mar", "apr", "may", "iyun", "iyul", "avg", "sen", "okt", "noy", "dek"],
       ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
       ["yan", "fev", "mar", "apr", "may", "iyun", "iyul", "avg", "sen", "okt", "noy", "dek"],
       ["янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"]]
_CORE = None

JS = r"""(function(){var R=document.getElementById('tp-cert');if(!R||R.dataset.live)return;R.dataset.live='1';
var D=Object.assign({},LCD,JSON.parse(R.dataset.cfg)),T=D.t,C=CERT,now=C.today();
var esc=function(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
var fill=function(s,o){return String(s).replace(/\{(\w+)\}/g,function(_,k){return o[k]})};
var fmtD=function(d){if(!d)return'';var p=String(d).slice(0,10).split('-');return +p[2]+' '+D.mon[+p[1]-1]+' '+p[0]};
var days=function(a,b){return Math.round((Date.parse(b)-Date.parse(a))/864e5)};
var cname=function(k){return D.cols[k]||k};
function kindLab(c){var k=C.kind(c);if(k==='nat')return /chet til/i.test(c.type||'')?T.lang:T.nat;return T.other}
function card(c,isNew){
  var k=C.kind(c),ok=C.valid(c,now),big,sm='';
  if(k==='ielts'){big=c.result||c.level||'—';sm='IELTS'}else if(k==='sat'){big=c.result||'—';sm='SAT'}else{big=c.level||c.result||'✓';sm=c.result?esc(c.result):''}
  var col=k==='ielts'?'ielts':k==='sat'?'sat':c.col,left=c.valid_to?days(now,c.valid_to):null,st;
  if(!ok)st='<span class="lc-st x">'+esc(fill(T.exp,{d:fmtD(c.valid_to)}))+'</span>';
  else if(left!==null&&left<=90)st='<span class="lc-st w">'+esc(fill(T.soon,{n:left}))+'</span>';
  else st='<span class="lc-st g">'+esc(c.valid_to?fill(T.valid,{d:fmtD(c.valid_to)}):T.ok)+'</span>';
  return '<li class="lc'+(ok?'':' ex')+'" data-sj="'+esc(c.subject)+'" data-dt="'+esc(c.from||'')+'" data-lv="'+esc(c.level||'')+'">'+
   '<span class="lc-b k-'+esc(k)+'"><b>'+esc(big)+'</b>'+(sm?'<small>'+sm+'</small>':'')+'</span>'+
   '<div class="lc-t">'+(isNew?'<em class="lc-new">'+esc(T.new)+'</em>':'')+'<b>'+esc(k==='ielts'||k==='sat'?(k==='sat'?'SAT':'IELTS Academic'):cname(c.col))+'</b>'+
   '<small>'+esc(kindLab(c))+(c.from?' · '+esc(T.issued)+' '+esc(fmtD(c.from)):'')+'</small>'+(c.teacher&&D.tn[c.teacher]?'<small>'+esc(T.teacher)+': <b>'+esc(D.tn[c.teacher])+'</b></small>':'')+st+'</div></li>';
}
function stat(n,l,x){return'<div class="lc-k"><b>'+n+'</b><span>'+esc(l)+'</span>'+(x||'')+'</div>'}
function report(list,b,btn){
  var msg=btn.nextSibling;if(btn.disabled)return;btn.disabled=true;btn.textContent=T.pdf_w;msg.textContent='';
  var num=function(x){x=x==null?'':String(x);return D.lang==='en'?x.replace(',','.'):x.replace('.',',')};
  var ttl=function(c){var k=C.kind(c);return k==='ielts'?'IELTS Academic':k==='sat'?(C.satMath(c)?'SAT Math':'SAT'):cname(c.col)};
  var d={lang:D.lang,name:D.n,cls:D.c,url:D.u,photo:D.p,today:now,best:b?num(C.label(b)):'',bestOf:b&&C.kind(b)==='nat'?cname(b.col):'',
    certs:list.map(function(c){var k=C.kind(c),r=c.result;if(k==='ielts'&&r&&!/[.,]/.test(r))r+='.0';
      return{title:ttl(c),type:k==='ielts'||k==='sat'?T[k]:kindLab(c),level:k==='sat'?'':c.level||'',score:num(r),from:c.from,to:c.valid_to,ok:C.valid(c,now)}})};
  (window.CONE?Promise.resolve():new Promise(function(ok,no){var s=document.createElement('script');s.charset='utf-8';s.src=D.js;s.onload=ok;s.onerror=no;document.head.appendChild(s)}))
   .then(function(){return CONE.download(d,D.f+'.pdf')}).catch(function(){msg.textContent=T.pdf_e}).then(function(){btn.disabled=false;btn.textContent=T.pdf});
}
function draw(s,G){
  var all=s.all.slice().sort(function(a,b){return String(b.from||b.valid_to||'').localeCompare(String(a.from||a.valid_to||''))});
  var val=all.filter(function(c){return C.valid(c,now)}),old=all.filter(function(c){return !C.valid(c,now)});
  var h='';
  // headline numbers
  var b=val.length?C.best(val,now):null,last=all[0];
  var k=stat(val.length,T.k_valid);
  if(b)k+=stat(esc(C.label(b)),T.k_best,'<small>'+esc(C.kind(b)==='nat'?cname(b.col):'')+'</small>');
  if(s.req){var need=Object.keys(s.req),got=need.filter(function(x){return s.st[x]==='g'}).length;
    k+=stat(got+'/'+need.length,T.k_req,'<i class="lc-bar"><i style="width:'+Math.round(got/need.length*100)+'%"></i></i>')}
  else if(last&&last.from)k+=stat(esc(fmtD(last.from)),T.k_last);
  if(all.length||s.req)h+='<div class="lc-ks">'+k+'</div>';
  // field
  if(s.grade>=8||s.req){
    var fh='<div class="lc-f"><h3>'+esc(T.field_h)+'</h3>';
    if(s.req){
      fh+='<p class="lc-fn">'+[s.plan.block1,s.plan.block2].filter(Boolean).map(function(x){return esc(D.blocks[x]||x)}).join(' + ')+'</p><ul class="lc-req">';
      Object.keys(s.req).sort(function(a,b){return C.COLS.indexOf(a)-C.COLS.indexOf(b)}).forEach(function(x){var v=s.st[x],tr=s.tracks[x]||{};
        fh+='<li class="k-'+v+'"><i aria-hidden="true"></i><b>'+esc(cname(x))+'</b><span>'+esc(T['s_'+v]||'')+(v==='b'&&tr.exam_date?' · '+esc(fmtD(tr.exam_date)):'')+'</span></li>'});
      fh+='</ul>';
    }else fh+='<p class="lc-fn muted">'+esc(T.nofield)+'</p>';
    h+=fh+'</div>';
  }
  // certificates
  if(val.length)h+='<ul class="lc-l">'+val.map(function(c){return card(c,c.from&&days(c.from,now)<=30)}).join('')+'</ul>';
  else if(!old.length)h+='<p class="lc-none">'+esc(T.none)+'</p>';
  if(old.length)h+='<details class="lc-old"><summary>'+esc(fill(T.expired_h,{n:old.length}))+'</summary><ul class="lc-l">'+old.map(function(c){return card(c,false)}).join('')+'</ul></details>';
  // groups
  var gs=[];Object.keys(s.groups).forEach(function(x){s.groups[x].forEach(function(g){if(gs.indexOf(g)<0)gs.push(g)})});
  if(gs.length)h+='<div class="lc-g"><h3>'+esc(T.groups_h)+'</h3><ul>'+gs.map(function(g){
    var pl=g.place==='outside'?[g.centre||T.outside,g.address].filter(Boolean).join(', '):(g.room?fill(T.room,{r:g.room}):T.school);
    var sc=C.schedule(g,T.days);
    return'<li><span class="lc-gs">'+esc(cname(g.subject))+'</span><b>'+esc(g.title)+'</b><small>'+[sc,pl,g.teacher&&D.tn[g.teacher]?D.tn[g.teacher]:g.tutor].filter(Boolean).map(esc).join(' · ')+'</small>'+
     (g.exam?'<small>'+esc(T.exam)+': '+esc(fmtD(g.exam))+'</small>':'')+'</li>'}).join('')+'</ul><a href="'+D.gh+'">'+esc(T.groups_h)+' →</a></div>';
  // report of this student as a PDF (portal/cert-one.js, drawn here from the data just read)
  if(all.length)h+='<p class="lc-pdf"><button type="button" class="btn s">'+esc(T.pdf)+'</button><span role="status"></span></p>';
  var box=R.querySelector('.lc-live');box.innerHTML=h;
  var pb=box.querySelector('.lc-pdf button');if(pb)pb.addEventListener('click',function(){report(val.concat(old),b,pb)});
  var n=R.querySelector('.kgn');if(n)n.textContent=val.length;var cc=document.getElementById('tpcc');if(cc)cc.textContent=val.length;
  R.hidden=!(all.length||s.req||gs.length);
  var nv=document.getElementById('tpncert');if(nv)nv.hidden=R.hidden;
  R.querySelector('.lc-src').textContent=T.live;
  document.dispatchEvent(new CustomEvent('lc-ready'));
}
cmGet(D.sb[0]+'/rest/v1/rpc/cert_matrix',D.sb[1]).then(function(x){
  var S=C.build(x),s=null;for(var i=0;i<S.length;i++){if(S[i].name===D.n&&S[i].cls===D.c){s=S[i];break}}
  if(!s){for(i=0;i<S.length;i++){if(S[i].name===D.n){s=S[i];break}}}
  if(s)draw(s);else document.dispatchEvent(new CustomEvent('lc-ready'));
 }).catch(function(){document.dispatchEvent(new CustomEvent('lc-ready'))});
})();"""


def _core():
    global _CORE
    if _CORE is None:
        _CORE = open(os.path.join(CMX.ROOT, "portal", "cert-core.js"), encoding="utf-8").read()
    return _CORE


def cfg(r, href, lang="kaa", photo=""):
    """Per-page part: who the student is; u, p, f = page address (QR code), photo and file name for the PDF report."""
    return json.dumps({"n": r["n"], "c": r["c"], "gh": href("certificates/groups/"), "u": "https://kegeyliqm.uz/" + ("" if lang == "kaa" else lang + "/") + r["sub"], "p": photo,
                       "f": "kegeyliqm-" + r["sub"].rstrip("/").split("/")[-1]}, ensure_ascii=False, separators=(",", ":"))


def _ver(p):
    return hashlib.sha256(open(os.path.join(CMX.ROOT, p), "rb").read()).hexdigest()[:8]


_SHARED = {}
def script(i, sb):
    """Same for every student page of one language, so the build stores it once as a shared file."""
    if i not in _SHARED:
        _, _, names = CMX._teacher_index()
        t = dict({k: v[i] for k, v in T.items()}, teacher=CL.TEACHER_L[i])
        t.update({k: CMX.T[k][i] for k in ("s_g", "s_b", "s_y", "s_r", "s_o", "s_n", "s_e", "nat", "ielts", "sat", "other", "valid", "exp",
                                           "exam", "room", "school", "outside", "days")})
        d = {"t": t, "lang": ("kaa", "en", "uz", "ru")[i], "js": "/portal/cert-one.js?v=" + _ver("portal/cert-one.js"), "mon": MON[i], "sb": list(sb), "cols": {k: v[0][i] for k, v in CMX.COLS.items()},
             "blocks": {k: v[i] for k, v in CMX.BLOCKS.items()}, "tn": {k: v[0][i] for k, v in names.items()}}
        _SHARED[i] = ("<script>var LCD=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";</script>"
                      "<script>" + _core() + CMX.CMGET + JS + "</script>")
    return _SHARED[i]
