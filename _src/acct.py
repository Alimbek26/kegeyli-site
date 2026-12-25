# Account area in the site header: "Log in" + "Sign up" for visitors; "Welcome, <name>" with a menu for logged-in portal users.
# The login itself is the school portal (portal/, Supabase). This only reads the portal's saved session in the browser.
import json

T = {
 "login": ("Kiriw", "Log in", "Kirish", "Войти"),
 "register": ("Dizimnen ótiw", "Sign up", "Ro‘yxatdan o‘tish", "Регистрация"),
 "welcome": ("Xosh kelipsiz", "Welcome", "Xush kelibsiz", "Добро пожаловать"),
 "account": ("Akkaunt", "Account", "Akkaunt", "Аккаунт"),
 "guest_h": ("Mektep portalı", "School portal", "Maktab portali", "Школьный портал"),
 "guest_p": ("Forum, sertifikatlar, muǵallimlerdiń baylanısları hám mektep bazası — bir akkauntta.",
             "The forum, certificates, teachers' contacts and school records — in one account.",
             "Forum, sertifikatlar, o‘qituvchilar kontaktlari va maktab bazasi — bitta akkauntda.",
             "Форум, сертификаты, контакты учителей и школьная база — в одном аккаунте."),
 "new_here": ("Jańa paydalanıwshısız ba?", "New here?", "Yangi foydalanuvchimisiz?", "Впервые здесь?"),
 "dash": ("Meniń kabinetim", "My dashboard", "Mening kabinetim", "Мой кабинет"),
 "profile": ("Meniń profilim", "My profile", "Mening profilim", "Мой профиль"),
 "forum": ("Forum", "Forum", "Forum", "Форум"),
 "students": ("Oqıwshılar bazası", "Student records", "O‘quvchilar bazasi", "База учеников"),
 "admin": ("Admin panel", "Admin panel", "Admin panel", "Админ-панель"),
 "logout": ("Shıǵıw", "Log out", "Chiqish", "Выйти"),
 "pending": ("Akkauntıńız tastıyıqlanıwın kútip tur. Tastıyıqlanǵannan keyin barlıq múmkinshilikler ashıladı.",
             "Your account is waiting for approval. Everything opens once the school approves it.",
             "Akkauntingiz tasdiqlanishini kutmoqda. Tasdiqlangach barcha imkoniyatlar ochiladi.",
             "Аккаунт ожидает подтверждения. После подтверждения откроются все возможности."),
 "blocked": ("Akkauntıńız bloklanǵan. Mektep administratorına múrájat etiń.", "Your account is blocked. Please contact the school administrator.",
             "Akkauntingiz bloklangan. Maktab administratoriga murojaat qiling.", "Аккаунт заблокирован. Обратитесь к администратору школы."),
 "r_student": ("Oqıwshı", "Student", "O‘quvchi", "Ученик"),
 "r_teacher": ("Muǵallim", "Teacher", "O‘qituvchi", "Учитель"),
 "r_parent": ("Ata-ana", "Parent", "Ota-ona", "Родитель"),
 "r_guest": ("Miyman", "Guest", "Mehmon", "Гость"),
 "r_admin": ("Administrator", "Administrator", "Administrator", "Администратор"),
 "r_pending": ("Tastıyıqlanbaǵan", "Not approved yet", "Tasdiqlanmagan", "Не подтверждён"),
 "r_blocked": ("Bloklanǵan", "Blocked", "Bloklangan", "Заблокирован"),
 "morning": ("Qayırlı tań", "Good morning", "Xayrli tong", "Доброе утро"),
 "day": ("Qayırlı kún", "Good afternoon", "Xayrli kun", "Добрый день"),
 "evening": ("Qayırlı kesh", "Good evening", "Xayrli kech", "Добрый вечер"),
 "bye": ("Siz akkaunttan shıqtıńız.", "You have logged out.", "Siz akkauntdan chiqdingiz.", "Вы вышли из аккаунта."),
}

_S = lambda d, z=18, w=2: (f'<svg viewBox="0 0 24 24" width="{z}" height="{z}" fill="none" stroke="currentColor" stroke-width="{w}" '
                           f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>')
I_USER = '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4.500-6 8-6s7 2 8 6"/>'
I_PLUS = '<circle cx="10" cy="8" r="4"/><path d="M2.500 21c.8-3.800 3.900-6 7.500-6 1.300 0 2.500.3 3.600.8M19 14v6M16 17h6"/>'
I_IN = '<path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/><path d="M10 17l5-5-5-5M15 12H3"/>'
ICONS = {
 "dash": '<rect x="3" y="3" width="7" height="9" rx="1.500"/><rect x="14" y="3" width="7" height="5" rx="1.500"/><rect x="14" y="12" width="7" height="9" rx="1.500"/><rect x="3" y="16" width="7" height="5" rx="1.500"/>',
 "profile": I_USER,
 "forum": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
 "students": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.900M16 3.100a4 4 0 0 1 0 7.800"/>',
 "admin": '<path d="M12 2l8 4v6c0 5-3.500 8.500-8 10-4.500-1.500-8-5-8-10V6z"/><path d="M9 12l2 2 4-4"/>',
 "logout": '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="M16 17l5-5-5-5M21 12H9"/>',
}
CHEV = '<path d="M6 9l6 6 6-6"/>'


def html(i, up):
    lang = ("kaa", "en", "uz", "ru")[i]
    tx = {k: v[i] for k, v in T.items()}
    p = f"{up}portal/"
    guest = (f'<div class="acg">'
             f'<a class="acb acb-in" href="{p}index.html?lang={lang}" data-next>{_S(I_IN, 17)}<span>{tx["login"]}</span></a>'
             f'<a class="acb acb-up" href="{p}register.html?lang={lang}">{_S(I_PLUS, 17)}<span>{tx["register"]}</span></a>'
             f'<button type="button" class="acb acb-ico" aria-haspopup="true" aria-expanded="false" aria-label="{tx["account"]}">{_S(I_USER, 19)}</button>'
             f'<div class="acpop acpop-g" hidden><b class="acgh">{tx["guest_h"]}</b><p>{tx["guest_p"]}</p>'
             f'<a class="btn p" href="{p}index.html?lang={lang}" data-next>{_S(I_IN, 17)} {tx["login"]}</a>'
             f'<small>{tx["new_here"]}</small><a class="btn s" href="{p}register.html?lang={lang}">{_S(I_PLUS, 17)} {tx["register"]}</a></div></div>')
    return (f'<div class="acct" id="acct" data-state="guest" data-i="{i}" data-p="{p}">{guest}<div class="acu" hidden></div></div>'
            f'<script>{_js()}</script>')


_JS = None


def _js():
    """Same script on every page (the build shares it as one file): texts of all 4 languages + icons."""
    global _JS
    if _JS is None:
        tx = {k: list(v) for k, v in T.items()}
        ic = {k: _S(v, 18) for k, v in ICONS.items()}
        _JS = JS.replace("__TX__", json.dumps(tx, ensure_ascii=False)).replace("__IC__", json.dumps(ic)).replace("__CHEV__", json.dumps(_S(CHEV, 16, 2.5)))
    return _JS


JS = r"""(function(){
var R=document.getElementById('acct');if(!R)return;var I=+R.dataset.i,X=__TX__,T={};for(var k in X)T[k]=X[k][I];var C={p:R.dataset.p,lang:['kaa','en','uz','ru'][I],ic:__IC__,chev:__CHEV__};
var SB='https://giktgjvhfsijthmogjna.supabase.co',K='sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp',AK='sb-giktgjvhfsijthmogjna-auth-token',MK='kq-me';
function get(k){try{return JSON.parse(localStorage.getItem(k)||'null')}catch(_){return null}}
function put(k,v){try{v==null?localStorage.removeItem(k):localStorage.setItem(k,JSON.stringify(v))}catch(_){}}
function e(x){return String(x==null?'':x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
var next=encodeURIComponent(location.pathname+location.search+location.hash);
R.querySelectorAll('[data-next]').forEach(function(a){a.href+='&next='+next});
var G=R.querySelector('.acg'),U=R.querySelector('.acu');
function initials(n){var w=String(n||'?').trim().split(/\s+/);return ((w[0]||'?')[0]+(w[1]?w[1][0]:'')).toUpperCase()}
function col(n){var h=0;n=n||'';for(var i=0;i<n.length;i++)h=(h*31+n.charCodeAt(i))%360;return 'hsl('+h+' 52% 40%)'}
function first(n){var w=String(n||'').trim().split(/\s+/);return w.length>1&&/(ov|ova|ev|eva|yev|yeva|ova|ovna|ovich|uli|qizi|қизи|ов|ова|ев|ева)$/i.test(w[0])?w[1]:w[0]}   // given name: "Alimbek Jumamuratov" or "Jumamuratov Alimbek" → Alimbek
function hello(){var h=+new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Samarkand',hour:'numeric',hour12:false}).format(new Date());return h<5||h>=18?T.evening:h<12?T.morning:T.day}
function av(me,cls){return '<span class="acav '+(cls||'')+'" style="background:'+col(me.name)+'">'+(me.avu&&me.ave>Date.now()?'<img src="'+e(me.avu)+'" alt="">':e(initials(me.name)))+'</span>'}
// popovers
function close(x){R.querySelectorAll('[aria-expanded="true"]').forEach(function(b){if(b!==x){b.setAttribute('aria-expanded','false');var p=b.parentNode.querySelector('.acpop');if(p)p.hidden=true}})}
// keep the open menu inside the screen: on a narrow phone the button can sit near the left edge,
// and a menu anchored to its right side would stick out to the left. Slide it back, keep the pointer on the button.
function fit(p){p.style.right='';p.style.removeProperty('--ar');var r=p.getBoundingClientRect(),m=12,d=0;
  if(r.left<m)d=m-r.left;else if(r.right>innerWidth-m)d=(innerWidth-m)-r.right;
  if(d){p.style.right=(-d)+'px';p.style.setProperty('--ar',(22+d)+'px')}}
addEventListener('resize',function(){var p=R.querySelector('.acpop:not([hidden])');if(p)fit(p)});
function wire(btn){btn.addEventListener('click',function(ev){ev.stopPropagation();var o=btn.getAttribute('aria-expanded')==='true';close(btn);btn.setAttribute('aria-expanded',!o);var p=btn.parentNode.querySelector('.acpop');p.hidden=o;
  if(!o)fit(p);
  if(!o){var f=p.querySelector('a,button');f&&f.focus({preventScroll:true})}})}
document.addEventListener('click',function(ev){if(!ev.target.closest('#acct'))close()});
document.addEventListener('keydown',function(ev){if(ev.key==='Escape'&&R.querySelector('[aria-expanded="true"]')){var b=R.querySelector('[aria-expanded="true"]');close();b.focus()}});
wire(G.querySelector('.acb-ico'));
function show(me){
  if(!me){R.dataset.state='guest';G.hidden=false;U.hidden=true;U.innerHTML='';return}
  var role=me.role||'pending',L=C.p,q='?lang='+C.lang,mem=role==='student'||role==='teacher'||role==='admin',it=function(k,href){return '<a class="acit" href="'+L+href+q+'">'+C.ic[k]+'<span>'+e(T[k])+'</span></a>'};
  var items=mem?(it('dash','dashboard.html')+it('profile','profile.html')+it('forum','forum.html')
     +(role==='teacher'||role==='admin'?it('students','students.html'):'')+(role==='admin'?it('admin','admin.html'):'')):it('dash','dashboard.html');
  U.innerHTML='<button type="button" class="acchip" aria-haspopup="true" aria-expanded="false" title="'+e(me.name)+'">'+av(me)+'<span class="acwt"><small>'+e(T.welcome)+',</small><b>'+e(first(me.name))+'</b></span>'+C.chev+'</button>'
   +'<div class="acpop acpop-u" hidden role="menu"><div class="acph">'+av(me,'lg')+'<div><small>'+e(hello())+',</small><b>'+e(me.name)+'</b><span class="acrole r-'+e(role)+'">'+e(T['r_'+role]||role)+(me.cls?' · '+e(me.cls):'')+'</span></div></div>'
   +(role==='pending'?'<p class="acnote">'+e(T.pending)+'</p>':role==='blocked'?'<p class="acnote bad">'+e(T.blocked)+'</p>':'')
   +'<nav class="acnav">'+items+'</nav><button type="button" class="acit acout">'+C.ic.logout+'<span>'+e(T.logout)+'</span></button></div>';
  R.dataset.state='user';G.hidden=true;U.hidden=false;wire(U.querySelector('.acchip'));U.querySelector('.acout').onclick=logout;
}
function token(){var s=get(AK);if(!s||!s.access_token||!s.refresh_token)return Promise.resolve(null);
  if(!s.expires_at||s.expires_at*1e3>Date.now()+6e4)return Promise.resolve(s.access_token);
  return fetch(SB+'/auth/v1/token?grant_type=refresh_token',{method:'POST',headers:{apikey:K,'Content-Type':'application/json'},body:JSON.stringify({refresh_token:s.refresh_token})})
   .then(function(r){if(r.status===400||r.status===401){put(AK,null);return null}return r.ok?r.json():'keep'}).then(function(n){if(n==='keep')return s.access_token;if(!n)return null;if(!n.expires_at)n.expires_at=Math.floor(Date.now()/1e3)+(n.expires_in||3600);put(AK,n);return n.access_token})
   .catch(function(){return s.access_token})}
function sub(tk){try{return JSON.parse(atob(tk.split('.')[1].replace(/-/g,'+').replace(/_/g,'/'))).sub}catch(_){return null}}
function refresh(force){
  var s=get(AK);if(!s||!s.access_token){put(MK,null);show(null);return}
  var me=get(MK);if(me&&!force&&me.at>Date.now()-10*6e4&&me.id===sub(s.access_token))return;
  token().then(function(tk){if(!tk){put(MK,null);show(null);return}var id=sub(tk),H={apikey:K,Authorization:'Bearer '+tk};
    return fetch(SB+'/rest/v1/profiles?select=full_name,role,avatar_path,class_name&id=eq.'+id,{headers:H}).then(function(r){return r.ok?r.json():null}).then(function(a){
      if(!a)return;var p=a[0]||{},old=get(MK)||{},n={id:id,name:p.full_name||(s.user&&s.user.email)||'—',role:p.role||'pending',cls:p.class_name||'',av:p.avatar_path||'',at:Date.now()};
      if(n.av&&old.av===n.av&&old.ave>Date.now()){n.avu=old.avu;n.ave=old.ave;put(MK,n);show(n);return}
      put(MK,n);show(n);if(!n.av)return;
      return fetch(SB+'/storage/v1/object/sign/portal/'+n.av.split('/').map(encodeURIComponent).join('/'),{method:'POST',headers:{apikey:K,Authorization:'Bearer '+tk,'Content-Type':'application/json'},body:JSON.stringify({expiresIn:3600})})
        .then(function(r){return r.ok?r.json():null}).then(function(j){if(j&&(j.signedURL||j.signedUrl)){n.avu=SB+'/storage/v1'+(j.signedURL||j.signedUrl);n.ave=Date.now()+50*6e4;put(MK,n);show(n)}})})}).catch(function(){})}
function logout(){var s=get(AK);close();
  (s&&s.access_token?fetch(SB+'/auth/v1/logout',{method:'POST',headers:{apikey:K,Authorization:'Bearer '+s.access_token}}).catch(function(){}):Promise.resolve()).then(function(){
    put(AK,null);put(MK,null);try{sessionStorage.removeItem('kq-av')}catch(_){}show(null);
    var t=document.createElement('div');t.className='actoast';t.setAttribute('role','status');t.textContent=T.bye;document.body.appendChild(t);setTimeout(function(){t.remove()},3000)})}
// instant: show the saved name at once (no flicker), then check in the background
var s0=get(AK),m0=get(MK);show(s0&&s0.access_token&&m0&&m0.id===sub(s0.access_token)?m0:null);refresh();
window.addEventListener('storage',function(ev){if(ev.key===AK||ev.key===MK){if(ev.key===AK)refresh(true);else show(get(MK))}});
document.addEventListener('visibilitychange',function(){if(!document.hidden)refresh()});
})();"""
