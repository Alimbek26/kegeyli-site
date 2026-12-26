# "Check a school profile" (verify/profile/), 4 languages. Reached from the QR code on the School Profile PDF for universities (portal/schoolprofile.html).
# The answer comes from spr_verify() (portal/sql/215-school-profile-qr.sql): school year, date, counsellor and a few totals printed on the paper, so a changed paper is recognised.
# The QR code opens the English page: the reader is a university. Styles and common words from letterverify.py (LV).
import json
from certdesk import supabase
import letterverify as LV

SUB = "verify/profile/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Mektep profilin tekseriw", "Check a School Profile", "Maktab profilini tekshirish", "Проверка профиля школы")
DESC = L("Universitetler ushın jiberilgen mektep profiliniń haqıyqıy ekenin QR kod yamasa 12 belgili kod arqalı tekseriń.", "Check that a School Profile sent to a university is genuine with its QR code or 12-character code.",
         "Universitetlarga yuborilgan maktab profilining haqiqiyligini QR kod yoki 12 belgili kod orqali tekshiring.", "Проверьте подлинность профиля школы, отправленного в университет, по QR-коду или 12-значному коду.")
T = {
 "h": L("Bul mektep profili haqıyqıy ma?", "Is this School Profile genuine?", "Bu maktab profili haqiqiymi?", "Этот профиль школы подлинный?"),
 "p": L("Hár bir profildiń óz kodı bar. Ashılǵan sáne hám sanlardı hújjettegi menen salıstırıń.", "Every profile has its own code. Compare the date and the figures that open with the document you received.",
        "Har bir profilning o‘z kodi bor. Ochilgan sana va raqamlarni hujjatdagi bilan solishtiring.", "У каждого профиля свой код. Сравните открывшиеся дату и цифры с полученным документом."),
 "code": LV.T["code"], "code_h": L("12 belgi, QR kod janında", "12 characters, next to the QR code", "12 ta belgi, QR kod yonida", "12 символов, рядом с QR-кодом"),
 "check": LV.T["check"], "wait": LV.T["wait"],
 "valid_h": L("Bul profildi mektep bergen", "This profile was issued by the school", "Bu profilni maktab bergan", "Этот профиль выдан школой"),
 "valid_p": L("Tómendegi sanlar hújjettegi menen birdey bolıwı kerek.", "The figures below should be the same as in your document.", "Quyidagi raqamlar hujjatdagi bilan bir xil bo‘lishi kerak.", "Цифры ниже должны совпадать с вашим документом."),
 "newer": L("{d} sánesinde bul profildiń jańaraq nusqası shıqqan.", "The school has issued a newer version, dated {d}.", "{d} sanasida bu profilning yangiroq nusxasi chiqqan.", "Есть более новая версия профиля от {d}."),
 "notfound_h": LV.T["notfound_h"], "notfound_p": L("Bunday kodlı profil joq. Kodtı qaytadan tekseriń yamasa mektep penen baylanısıń.", "There is no profile with this code. Check the code again or contact the school.",
                "Bunday kodli profil yo‘q. Kodni qayta tekshiring yoki maktab bilan bog‘laning.", "Профиля с таким кодом нет. Проверьте код ещё раз или свяжитесь со школой."),
 "invalid_h": LV.T["invalid_h"], "invalid_p": LV.T["invalid_p"], "error_h": LV.T["error_h"], "error_p": LV.T["error_p"],
 "year": L("Oqıw jılı", "School year", "O‘quv yili", "Учебный год"), "date": L("Berilgen sánesi", "Issued on", "Berilgan sanasi", "Дата выдачи"), "by": L("Másláhátshi", "School counselor", "Maslahatchi", "Школьный консультант"),
 "ceeb": L("College Board kodı", "CEEB code", "College Board kodi", "Код College Board"), "students": L("Oqıwshılar", "Students", "O‘quvchilar", "Ученики"), "classes": L("Klasslar", "Classes", "Sinflar", "Классы"),
 "senior": L("11-klass oqıwshıları", "Students in grade 11", "11-sinf o‘quvchilari", "Ученики 11 класса"), "res": L("{n} oqıwshı, mediana {m}", "{n} students, median {m}", "{n} o‘quvchi, mediana {m}", "{n} учеников, медиана {m}"),
 "page": L("Mektep profili saytta", "School Profile on our website", "Maktab profili saytda", "Профиль школы на сайте"), "ask": L("Sorawıńız bar ma?", "Questions?", "Savolingiz bormi?", "Есть вопросы?"),
}


def body(i, lang, phone, phone_txt, email, tg):
    tx = {k: v[i] for k, v in T.items()}
    url, key = supabase()
    form = (f'<form class="lv-form" id="pf-f" autocomplete="off" novalidate><label for="pf-c">{tx["code"]} <small>· {tx["code_h"]}</small></label>'
            f'<input id="pf-c" name="c" placeholder="K7QM-2XPA-94HT" maxlength="16" spellcheck="false"><button class="btn p" type="submit">{tx["check"]}</button></form>')
    return (LV.CSS + f'<style>.lv-new{{margin:0 0 14px;padding:10px 14px;border-radius:10px;background:#fdf3dc;color:#6b4700;font-weight:600}}</style><div class="lv-hero"><div><h2>{tx["h"]}</h2><p class="lead2">{tx["p"]}</p></div>{form}</div><div class="lv-res" id="pf-res" aria-live="polite"></div>'
            f'<div class="card"><h3>{tx["ask"]}</h3><p class="btns"><a class="btn s" href="mailto:{email}">✉ {email}</a> <a class="btn s" href="tel:{phone}">☎ {phone_txt}</a> <a class="btn s" href="{tg}" rel="noopener">Telegram</a></p></div>'
            f'<script>window.PF={json.dumps({"api": url + "/rest/v1/rpc/spr_verify", "key": key, "page": "/school-profile/", "t": tx}, ensure_ascii=False)};</script><script>{JS}</script>')


JS = r"""(function(){
var V=window.PF,t=V.t,f=document.getElementById('pf-f'),C=document.getElementById('pf-c'),R=document.getElementById('pf-res');
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function d(s){return String(s||'').slice(0,10).split('-').reverse().join('.')}
function norm(v){return String(v||'').toUpperCase().replace(/[^A-Z0-9]/g,'')}
function fmt(c){return c.replace(/(.{4})(?=.)/g,'$1-')}
var M={valid:['ok','✓'],notfound:['bad','?'],invalid:['warn','!'],error:['warn','!']};
function show(r){
  var s=M[r.status]?r.status:'error',m=M[s],o=r.profile,h='';
  if(o){h='<div class="lv-body">'+(o.newer?'<p class="lv-new">'+t.newer.replace('{d}',d(o.newer))+'</p>':'')+'<dl class="lv-dl">';[[t.year,o.year],[t.date,d(o.date)],[t.by,o.counselor],[t.ceeb,o.ceeb],[t.students,o.students],[t.classes,o.classes],[t.senior,o.senior],['SAT',o.sat_n&&t.res.replace('{n}',o.sat_n).replace('{m}',Math.round(o.sat_med))],['IELTS',o.ielts_n&&t.res.replace('{n}',o.ielts_n).replace('{m}',Number(o.ielts_med).toFixed(1))]].forEach(function(x){if(x[1])h+='<dt>'+x[0]+'</dt><dd>'+esc(x[1])+'</dd>'});h+='</dl><p class="btns"><a class="btn s" href="'+V.page+'">'+t.page+'</a></p></div>'}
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
