# Download buttons for certificate PDFs on the achievements pages: national/, sat/, ielts/ and the certificate search. Prefix cdl-.
# The same rule as on a student's page (classpg.CERT_JS): the files are private. After sign-in teachers and admins see a
# button on every certificate, a student only on their own. What a person may read is decided by the portal database (RLS),
# and the "files" function (cert-download) checks every download again. The page itself holds no file address or number.
# A place for a button = an element with data-cn (full name in the portal), data-cs (subject in the portal), data-cd (date issued).
import html, json

L = lambda *a: a
LOCK = L('Sertifikat faylları jabıq. Júklep alıw ushın <a class="cdl-in" href="/portal/index.html">kiriń</a>: muǵallimler hámmesin, oqıwshı tek óziniń sertifikatların júklep aladı.',
         'Certificate files are private. <a class="cdl-in" href="/portal/index.html">Sign in</a> to download them: teachers can download all, a student only their own.',
         'Sertifikat fayllari yopiq. Yuklab olish uchun <a class="cdl-in" href="/portal/index.html">tizimga kiring</a>: o‘qituvchilar hammasini, o‘quvchi faqat o‘zinikini yuklab oladi.',
         'Файлы сертификатов закрыты. <a class="cdl-in" href="/portal/index.html">Войдите</a>, чтобы скачать: учителя могут скачать все, ученик — только свои.')
UI = {"deny": L("Siz kirgensiz, biraq akkauntıńızda júklep alıwǵa bolatuǵın sertifikat joq: oqıwshı tek óziniń sertifikatların júklep aladı.",
                "You are signed in, but there are no certificates your account can download: a student can download only their own.",
                "Siz tizimdasiz, lekin akkauntingizda yuklab olish mumkin bo‘lgan sertifikat yo‘q: o‘quvchi faqat o‘zinikini yuklab oladi.",
                "Вы вошли, но для вашего аккаунта нет сертификатов для скачивания: ученик может скачать только свои.")}
CSS = """<style>.cdl-note{margin:14px 0}.cdl:empty{display:none}.cdl{display:flex;margin-top:4px}.cdl .scert-dl{width:100%;justify-content:center;margin:0}.cdl .scert-nofile{margin:0 auto}
.csr li.cdl-row{display:grid;gap:6px}@media(min-width:620px){.csr li.cdl-row{grid-template-columns:minmax(0,1fr) auto;align-items:center}}.csr .cdl .scert-dl{margin:0;min-width:170px}.csr .cdl-note{margin:14px 0 0}.csr button[hidden]{display:none}.isks+.cdl{margin-top:12px}</style>"""
JS = r"""<script>(function(){var S=document.getElementById('cdl');if(!S||S.dataset.on)return;S.dataset.on='1';
var U=JSON.parse(S.dataset.ui),N=S.querySelector('span'),M=null;
var SB='https://giktgjvhfsijthmogjna.supabase.co',K='sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp',AK='sb-giktgjvhfsijthmogjna-auth-token';
var A=document.getElementById('acct'),P=(A&&A.dataset.p)||'/portal/',G=['kaa','en','uz','ru'][A?+A.dataset.i||0:0],IN=S.querySelector('.cdl-in');
if(IN)IN.href=P+'index.html?lang='+G+'&next='+encodeURIComponent(location.pathname);
var DL='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>';
function get(){try{return JSON.parse(localStorage.getItem(AK)||'null')}catch(_){return null}}
function token(){var s=get();if(!s||!s.access_token||!s.refresh_token)return Promise.resolve(null);
  if(!s.expires_at||s.expires_at*1e3>Date.now()+6e4)return Promise.resolve(s.access_token);
  return fetch(SB+'/auth/v1/token?grant_type=refresh_token',{method:'POST',headers:{apikey:K,'Content-Type':'application/json'},body:JSON.stringify({refresh_token:s.refresh_token})})
   .then(function(r){return r.ok?r.json():null}).then(function(n){if(!n||!n.access_token)return null;if(!n.expires_at)n.expires_at=Math.floor(Date.now()/1e3)+(n.expires_in||3600);
     try{localStorage.setItem(AK,JSON.stringify(n))}catch(_){}return n.access_token}).catch(function(){return null})}
function toast(m){var t=document.createElement('div');t.className='actoast';t.setAttribute('role','status');t.textContent=m;document.body.appendChild(t);setTimeout(function(){t.remove()},3500)}
function key(n,s,d){return [n,s,d||''].join('|').toLowerCase().replace(/\s+/g,' ')}
// the database answers with at most 1000 rows at a time
function read(tk,from,all){return fetch(SB+'/rest/v1/student_exam_certificates?select=id,subject,valid_from,file_key,file_id,students(full_name)&order=id&limit=1000&offset='+from,{headers:{apikey:K,Authorization:'Bearer '+tk}})
  .then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(a){all=all.concat(a);return a.length===1000?read(tk,from+1000,all):all})}
function scan(){if(!M)return;document.querySelectorAll('.cdl[data-cn]:empty').forEach(function(e){var d=e.dataset,c=M[key(d.cn,d.cs,d.cd)],b;if(!c)return;
  if(c.length===1&&(c[0].file_key||c[0].file_id)){b=document.createElement('button');b.type='button';b.className='scert-dl';b.dataset.id=c[0].id;b.innerHTML=DL+'<span></span>';b.lastChild.textContent=U.dl;b.setAttribute('aria-label',U.dl+': '+d.cn)}
  else if(c.length===1){b=document.createElement('span');b.className='scert-nofile';b.textContent=U.none}else return;
  e.appendChild(b)})}
token().then(function(tk){if(!tk)return;return read(tk,0,[]).then(function(a){
  if(!a.length){N.textContent=U.deny;return}
  M={};a.forEach(function(c){if(!c.students)return;var k=key(c.students.full_name,c.subject,c.valid_from);(M[k]=M[k]||[]).push(c)});scan();
  S.classList.add('ok');S.innerHTML='✅ <span></span>';S.lastChild.textContent=U.ok})}).catch(function(){});
document.addEventListener('cdl-scan',scan);
document.addEventListener('click',function(e){var b=e.target.closest('.cdl .scert-dl');if(!b)return;e.preventDefault();if(b.disabled)return;var sp=b.querySelector('span'),t0=sp.textContent;b.disabled=true;sp.textContent=U.wait;
  token().then(function(tk){if(!tk)throw 0;return fetch(SB+'/functions/v1/files',{method:'POST',headers:{apikey:K,Authorization:'Bearer '+tk,'Content-Type':'application/json'},body:JSON.stringify({action:'cert-download',cert_id:+b.dataset.id,download:true})})})
   .then(function(r){return r.json().then(function(j){if(!r.ok||!j.url)throw 0;location.href=j.url})})
   .catch(function(){toast(U.err)}).then(function(){setTimeout(function(){b.disabled=false;sp.textContent=t0},1200)})})})();</script>"""


def slot(row):
    """Empty place for the button of one certificate (certlive.Row); nothing when the card is not from the portal."""
    if not row:
        return ""
    e = html.escape
    return f'<div class="cdl" data-cn="{e(row.name)}" data-cs="{e(row.subject)}" data-cd="{e(row.issued or "")}"></div>'


def note(i):
    """The line about sign-in, with the script. Once per page, before or after the cards."""
    import certlive as CL
    if not CL.ROWS:
        return ""
    import classpg as KG
    ui = {k: KG.CERT_UI[k][i] for k in ("dl", "wait", "err", "ok", "none")}
    ui["deny"] = UI["deny"][i]
    return (f'{CSS}<p class="scert-lock cdl-note" id="cdl" data-ui="{html.escape(json.dumps(ui, ensure_ascii=False))}">🔒 <span>{LOCK[i]}</span></p>{JS}')
