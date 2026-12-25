# "Check a maǵlıwmatnama" (verify/spravka/), 4 languages. Reached from the QR code on a proof of study or work (portal/spravka.html).
# The answer comes from spv_verify() (portal/sql/109-spravka.sql): number, date, "studies" or "works", a short name (Surname G.).
# Never shown: the full name, birth date, class, position or where the paper goes. The portal cannot know whether the paper was signed, so the page says what to look for.
import json
from certdesk import supabase
import letterverify as LV

SUB = "verify/spravka/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Maǵlıwmatnamanı tekseriw", "Check a certificate of study or work", "Ma’lumotnomani tekshirish", "Проверка справки")
DESC = L("Mektep bergen maǵlıwmatnama (oqıytuǵını yamasa isleytuǵını haqqında) haqıyqıy ekenin QR kod yamasa 12 belgili kod arqalı tekseriń.", "Check that a certificate of study or work from our school is genuine with its QR code or 12-character code.",
         "Maktab bergan ma’lumotnoma (o‘qishi yoki ishlashi haqida) haqiqiyligini QR kod yoki 12 belgili kod orqali tekshiring.", "Проверьте подлинность справки об учёбе или работе по QR-коду или 12-значному коду.")
T = {
 "h": L("Bul maǵlıwmatnama haqıyqıy ma?", "Is this certificate genuine?", "Bu ma’lumotnoma haqiqiymi?", "Эта справка подлинная?"),
 "p": L("Mektep bergen hár bir maǵlıwmatnamanıń óz kodı bar. Ashılǵan nomer, sáne hám attı qaǵazdaǵı menen salıstırıń.", "Every certificate has its own code. Compare the number, date and name that open with the paper.",
        "Maktab bergan har bir ma’lumotnomaning o‘z kodi bor. Ochilgan raqam, sana va ismni qog‘ozdagi bilan solishtiring.", "У каждой справки свой код. Сравните открывшиеся номер, дату и имя с бумагой."),
 "priv": L("Tolıq atı, tuwılǵan sánesi, klası hám lawazımı bul jerde kórsetilmeydi.", "The full name, birth date, class and position are not shown here.", "To‘liq ism, tug‘ilgan sana, sinf va lavozim bu yerda ko‘rsatilmaydi.", "Полное имя, дата рождения, класс и должность здесь не показываются."),
 "code": LV.T["code"], "code_h": L("12 belgi, qaǵazdıń tómeninde", "12 characters, at the bottom of the paper", "12 ta belgi, qog‘ozning pastida", "12 символов, внизу справки"),
 "check": LV.T["check"], "wait": LV.T["wait"],
 "valid_h": L("Maǵlıwmatnama mektep diziminde bar", "The certificate is in the school’s register", "Ma’lumotnoma maktab ro‘yxatida bor", "Справка есть в реестре школы"),
 "valid_p": L("Maǵlıwmat berilgen sánege durıs. Qaǵazda direktordıń qolı hám mektep móri bolıwı kerek.", "It was correct on the date of issue. The paper must have the director’s signature and the school stamp.",
              "Ma’lumot berilgan sanaga to‘g‘ri. Qog‘ozda direktor imzosi va maktab muhri bo‘lishi kerak.", "Сведения верны на дату выдачи. На бумаге должны быть подпись директора и печать школы."),
 "cancelled_h": L("Maǵlıwmatnama biykarlanǵan", "The certificate was cancelled", "Ma’lumotnoma bekor qilingan", "Справка отменена"),
 "cancelled_p": L("Bul qaǵaz endi kúshinde emes.", "This paper is no longer valid.", "Bu qog‘oz endi kuchda emas.", "Эта справка больше не действует."),
 "notfound_h": LV.T["notfound_h"], "notfound_p": L("Bunday kodlı maǵlıwmatnama joq. Kodtı qaytadan tekseriń yamasa mektep penen baylanısıń.", "There is no certificate with this code. Check the code again or contact the school.",
                "Bunday kodli ma’lumotnoma yo‘q. Kodni qayta tekshiring yoki maktab bilan bog‘laning.", "Справки с таким кодом нет. Проверьте код ещё раз или свяжитесь со школой."),
 "invalid_h": LV.T["invalid_h"], "invalid_p": LV.T["invalid_p"], "error_h": LV.T["error_h"], "error_p": LV.T["error_p"],
 "no": L("Nomeri", "Number", "Raqami", "Номер"), "date": L("Berilgen sánesi", "Issued on", "Berilgan sanasi", "Дата выдачи"), "name": L("Kimge", "Issued to", "Kimga", "Кому"), "kind": L("Mazmunı", "What it says", "Mazmuni", "Содержание"),
 "k_student": L("Mektepte oqıydı", "Studies at the school", "Maktabda o‘qiydi", "Учится в школе"), "k_staff": L("Mektepte isleydi", "Works at the school", "Maktabda ishlaydi", "Работает в школе"),
 "c_on": L("Biykarlanǵan sánesi", "Cancelled on", "Bekor qilingan sana", "Дата отмены"), "ask": L("Sorawıńız bar ma?", "Questions?", "Savolingiz bormi?", "Есть вопросы?"),
}


def body(i, lang, phone, phone_txt, email, tg):
    tx = {k: v[i] for k, v in T.items()}
    url, key = supabase()
    form = (f'<form class="lv-form" id="sv-f" autocomplete="off" novalidate><label for="sv-c">{tx["code"]} <small>· {tx["code_h"]}</small></label>'
            f'<input id="sv-c" name="c" placeholder="K7QM-2XPA-94HT" maxlength="16" spellcheck="false"><button class="btn p" type="submit">{tx["check"]}</button></form>')
    return (LV.CSS + f'<div class="lv-hero"><div><h2>{tx["h"]}</h2><p class="lead2">{tx["p"]}</p><p class="note">{tx["priv"]}</p></div>{form}</div><div class="lv-res" id="sv-res" aria-live="polite"></div>'
            f'<div class="card"><h3>{tx["ask"]}</h3><p class="btns"><a class="btn s" href="mailto:{email}">✉ {email}</a> <a class="btn s" href="tel:{phone}">☎ {phone_txt}</a> <a class="btn s" href="{tg}" rel="noopener">Telegram</a></p></div>'
            f'<script>window.SV={json.dumps({"api": url + "/rest/v1/rpc/spv_verify", "key": key, "t": tx}, ensure_ascii=False)};</script><script>{JS}</script>')


JS = r"""(function(){
var V=window.SV,t=V.t,f=document.getElementById('sv-f'),C=document.getElementById('sv-c'),R=document.getElementById('sv-res');
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function d(s){return String(s||'').slice(0,10).split('-').reverse().join('.')}
function norm(v){return String(v||'').toUpperCase().replace(/[^A-Z0-9]/g,'')}
function fmt(c){return c.replace(/(.{4})(?=.)/g,'$1-')}
var M={valid:['ok','✓'],cancelled:['bad','✕'],notfound:['bad','?'],invalid:['warn','!'],error:['warn','!']};
function show(r){
  var s=M[r.status]?r.status:'error',m=M[s],o=r.paper,h='';
  if(o){h='<div class="lv-body"><dl class="lv-dl">';[[t.no,'№ '+o.no],[t.date,d(o.date)],[t.name,o.name],[t.kind,t['k_'+o.kind]||''],[t.c_on,o.cancelled&&d(o.cancelled)]].forEach(function(x){if(x[1])h+='<dt>'+x[0]+'</dt><dd>'+esc(x[1])+'</dd>'});h+='</dl></div>'}
  R.innerHTML='<div class="lv-card lv-'+m[0]+'"><div class="lv-top"><span class="lv-ic" aria-hidden="true">'+m[1]+'</span><div><h3>'+t[s+'_h']+'</h3><p>'+t[s+'_p']+'</p></div></div>'+h+'</div>';
  R.scrollIntoView({behavior:'smooth',block:'nearest'});
}
function check(c){
  c=norm(c);C.value=c?fmt(c):'';
  if(!/^[A-HJ-NP-Z2-9]{12}$/.test(c))return show({status:'invalid'});
  history.replaceState(null,'',location.pathname+'?c='+c);
  R.innerHTML='<div class="lv-card lv-info"><div class="lv-top"><span class="lv-spin"></span>'+t.wait+'</div></div>';
  var ctl=window.AbortController?new AbortController():null,tm=setTimeout(function(){if(ctl)ctl.abort()},25000);
  fetch(V.api,{method:'POST',headers:{'Content-Type':'application/json',apikey:V.key},body:JSON.stringify({p_code:c}),signal:ctl&&ctl.signal}).then(function(r){return r.json()}).then(function(r){clearTimeout(tm);show(r&&r.ok?r:{status:'error'})}).catch(function(){clearTimeout(tm);show({status:'error'})});
}
f.addEventListener('submit',function(e){e.preventDefault();check(C.value)});
var q=new URLSearchParams(location.search);if(q.get('c'))check(q.get('c'));
})();"""
