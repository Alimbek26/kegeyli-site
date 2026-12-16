# "Check a student portfolio" (verify/portfolio/), 4 languages. Reached from the QR code on a portfolio PDF (portal/portfolio.html).
# The answer comes from portfolio_verify() (portal/sql/93-portfolio.sql): the pupil's name, class, date and the entries the school had
# confirmed when the PDF was made. The PDF itself is drawn in the pupil's browser, so this list is what a reader should compare with.
# Never shown: the text about the pupil, the e-mail, descriptions, links, or the names of entries nobody confirmed (only their number).
import json
from certdesk import supabase
import letterverify as LV

SUB = "verify/portfolio/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Oqıwshı portfoliosın tekseriw", "Check a student portfolio", "O‘quvchi portfoliosini tekshirish", "Проверка портфолио ученика")
DESC = L("Mektebimiz oqıwshısınıń portfoliosı haqıyqıy ekenin hám qaysı jazıwların mektep tastıyıqlaǵanın tekseriń: QR kod yamasa 12 belgili kod.",
         "Check that a portfolio from one of our students is genuine and see which entries the school confirmed: use its QR code or 12-character code.",
         "Maktabimiz o‘quvchisining portfoliosi haqiqiyligini va qaysi yozuvlarini maktab tasdiqlaganini tekshiring: QR kod yoki 12 belgili kod.",
         "Проверьте подлинность портфолио ученика нашей школы и узнайте, какие записи подтвердила школа: по QR-коду или 12-значному коду.")
T = {
 "h": L("Mektep nelerdi tastıyıqlaǵan?", "What has the school confirmed?", "Maktab nimalarni tasdiqlagan?", "Что подтвердила школа?"),
 "p": L("Hár bir portfolio PDF-tiń óz kodı bar. Kod boyınsha mektep bazasındaǵı maǵlıwmat ashıladı. Onı qolıńızdaǵı PDF penen salıstırıń.",
        "Every portfolio PDF has its own code. The code opens the school’s own record of that PDF. Compare it with the PDF you have.",
        "Har bir portfolio PDFning o‘z kodi bor. Kod bo‘yicha maktab bazasidagi ma’lumot ochiladi. Uni qo‘lingizdagi PDF bilan solishtiring.",
        "У каждого PDF портфолио свой код. По нему открывается запись школы об этом PDF. Сравните её с вашим PDF."),
 "code": LV.T["code"], "code_h": L("12 belgi, sońǵı bette", "12 characters, on the last page", "12 ta belgi, oxirgi sahifada", "12 символов, на последней странице"),
 "check": LV.T["check"], "wait": LV.T["wait"],
 "valid_h": L("Bul portfolio mektep portalında jaratılǵan", "This portfolio was made in the school portal", "Bu portfolio maktab portalida yaratilgan", "Это портфолио создано в портале школы"),
 "valid_p": L("Tómende mektep tastıyıqlaǵan jazıwlar. PDF-te belgi menen turǵan, biraq bul dizimde joq jazıwǵa isenbeń.",
              "Below are the entries the school confirmed. Do not rely on an entry that carries the school’s mark in the PDF but is missing here.",
              "Quyida maktab tasdiqlagan yozuvlar. PDFda belgi bilan turgan, lekin bu ro‘yxatda yo‘q yozuvga ishonmang.",
              "Ниже записи, которые подтвердила школа. Не полагайтесь на запись, которая отмечена в PDF, но отсутствует здесь."),
 "revoked_h": L("Portfolio biykarlanǵan", "Portfolio withdrawn", "Portfolio bekor qilingan", "Портфолио отозвано"),
 "revoked_p": L("Bul PDF endi kúshinde emes. Oqıwshıdan jańasın sorań.", "This PDF is no longer valid. Please ask the student for a new one.", "Bu PDF endi kuchda emas. O‘quvchidan yangisini so‘rang.", "Этот PDF больше не действует. Попросите у ученика новый."),
 "notfound_h": LV.T["notfound_h"], "notfound_p": L("Bunday kodlı portfolio joq. Kodtı qaytadan tekseriń yamasa mektep penen baylanısıń.", "There is no portfolio with this code. Check the code again or contact the school.", "Bunday kodli portfolio yo‘q. Kodni qayta tekshiring yoki maktab bilan bog‘laning.", "Портфолио с таким кодом нет. Проверьте код ещё раз или свяжитесь со школой."),
 "invalid_h": LV.T["invalid_h"], "invalid_p": LV.T["invalid_p"], "error_h": LV.T["error_h"], "error_p": LV.T["error_p"],
 "student": LV.T["student"], "cls": L("Klass", "Class", "Sinf", "Класс"), "date": L("PDF sánesi", "PDF made on", "PDF sanasi", "Дата PDF"), "revoked_on": LV.T["revoked_on"],
 "exams": L("Imtixan sertifikatları", "Exam certificates", "Imtihon sertifikatlari", "Экзаменационные сертификаты"), "school": L("Mektep sertifikatları", "School certificates", "Maktab sertifikatlari", "Школьные сертификаты"),
 "nat": L("Milliy sertifikat", "National certificate", "Milliy sertifikat", "Национальный сертификат"),
 "items": L("Tastıyıqlanǵan jazıwlar", "Confirmed entries", "Tasdiqlangan yozuvlar", "Подтверждённые записи"),
 "none": L("Bul PDF-te mektep tastıyıqlaǵan jazıw joq.", "The school has not confirmed any entry in this PDF.", "Bu PDFda maktab tasdiqlagan yozuv yo‘q.", "В этом PDF нет записей, подтверждённых школой."),
 "other": L("PDF-te oqıwshınıń ózi jazǵan, mektep tastıyıqlamaǵan jazıwlar da bar: {n}", "The PDF also has entries written by the student that the school has not confirmed: {n}", "PDFda o‘quvchining o‘zi yozgan, maktab tasdiqlamagan yozuvlar ham bor: {n}", "В PDF есть и записи самого ученика, которые школа не подтверждала: {n}"),
 "l_school": L("mektep", "school", "maktab", "школа"), "l_district": L("rayon", "district", "tuman", "район"), "l_region": L("Qaraqalpaqstan / wálayat", "regional", "Qoraqalpog‘iston / viloyat", "Каракалпакстан / область"),
 "l_republic": L("respublika", "national", "respublika", "республика"), "l_international": L("xalıqaralıq", "international", "xalqaro", "международный"),
 "ask": L("Sorawıńız bar ma?", "Questions?", "Savolingiz bormi?", "Есть вопросы?"),
}
# exam subjects as the database writes them (Uzbek), the same list as SUBJ in portal/portfolio-pdf.js
def subjects(i):
    import os, re
    c = open(os.path.join(os.path.dirname(__file__), "..", "portal", "portfolio-pdf.js"), encoding="utf-8").read()
    c = c[c.index("const SUBJ = {"):c.index("const w = (")]
    d = {k: [a, b, u, ru][i] for k, a, b, u, ru in re.findall(r"'([^']+)': \['([^']+)', '([^']+)', '([^']+)', '([^']+)'\]", c)}
    assert len(d) >= 11, "portfolio-pdf.js: SUBJ not read"
    return d


CSS = """<style>
.pv-g{margin:20px 0 0}.pv-g h4{margin:0 0 4px}
.pv-l{list-style:none;margin:0;padding:0}.pv-l li{display:flex;gap:14px;padding:9px 0;border-top:1px solid var(--line)}
.pv-l time{flex:0 0 74px;color:var(--soft);font-size:.9rem;padding-top:2px}.pv-l b{overflow-wrap:anywhere}.pv-l small{display:block;color:var(--soft);font-size:.9rem}
.pv-o{margin:18px 0 0;color:var(--soft)}
</style>"""


def body(i, lang, phone, phone_txt, email, tg):
    tx = {k: v[i] for k, v in T.items()}
    url, key = supabase()
    form = (f'<form class="lv-form" id="pv-f" autocomplete="off" novalidate><label for="pv-c">{tx["code"]} <small>· {tx["code_h"]}</small></label>'
            f'<input id="pv-c" name="c" placeholder="K7QM-2XPA-94HT" maxlength="16" spellcheck="false"><button class="btn p" type="submit">{tx["check"]}</button></form>')
    return (LV.CSS + CSS + f'<div class="lv-hero"><div><h2>{tx["h"]}</h2><p class="lead2">{tx["p"]}</p></div>{form}</div><div class="lv-res" id="pv-res" aria-live="polite"></div>'
            f'<div class="card"><h3>{tx["ask"]}</h3><p class="btns"><a class="btn s" href="mailto:{email}">✉ {email}</a> <a class="btn s" href="tel:{phone}">☎ {phone_txt}</a> <a class="btn s" href="{tg}" rel="noopener">Telegram</a></p></div>'
            f'<script>window.PV={json.dumps({"api": url + "/rest/v1/rpc/portfolio_verify", "key": key, "t": tx, "s": subjects(i)}, ensure_ascii=False)};</script><script>{JS}</script>')


JS = r"""(function(){
var V=window.PV,t=V.t,f=document.getElementById('pv-f'),C=document.getElementById('pv-c'),R=document.getElementById('pv-res');
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function d(s){var m=String(s||'').match(/^(\d{4})-(\d{2})-(\d{2})/);return m?m[3]+'.'+m[2]+'.'+m[1]:''}
function my(s){var m=String(s||'').match(/^(\d{4})-(\d{2})/);return m?m[2]+'.'+m[1]:''}
function norm(v){return String(v||'').toUpperCase().replace(/[^A-Z0-9]/g,'')}
function fmt(c){return c.replace(/(.{4})(?=.)/g,'$1-')}
function nc(s){s=String(s||'');var l=s.replace(/[^\p{L}]/gu,'');if(!l||l!==l.toLocaleUpperCase())return s;return s.toLocaleLowerCase().replace(/(^|[\s\-‘’'ʻʼ(])(\p{L})/gu,function(m,a,b){return a+b.toLocaleUpperCase()})}
function card(k,ic,h,p,inner){return '<div class="lv-card lv-'+k+'"><div class="lv-top"><span class="lv-ic" aria-hidden="true">'+ic+'</span><div><h3>'+h+'</h3><p>'+p+'</p></div></div>'+(inner?'<div class="lv-body">'+inner+'</div>':'')+'</div>'}
function row(date,title,sub){return '<li><time>'+my(date)+'</time><div><b>'+esc(title)+'</b>'+(sub?'<small>'+esc(sub)+'</small>':'')+'</div></li>'}
function list(h,rows){return rows.length?'<div class="pv-g"><h4>'+h+'</h4><ul class="pv-l">'+rows.join('')+'</ul></div>':''}
function join(a,s){return a.filter(Boolean).join(s)}
function show(r){
  var s=r.status,c=r.doc||{},h;
  if(s==='valid'||s==='revoked'){
    var dl='<dl class="lv-dl"><dt>'+t.student+'</dt><dd class="lv-name">'+esc(nc(c.student))+'</dd>'+(c.cls?'<dt>'+t.cls+'</dt><dd>'+esc(c.cls)+'</dd>':'')+'<dt>'+t.date+'</dt><dd>'+d(c.issued)+'</dd>'+(c.revoked?'<dt>'+t.revoked_on+'</dt><dd>'+d(c.revoked)+'</dd>':'')+'</dl>';
    if(s==='valid'){
      var ex=c.exams||[],sc=c.school||[],it=c.items||[];
      dl+=list(t.exams,ex.map(function(x){return row(x.date,join([/SAT/.test(x.type)?'SAT':/IELTS/.test(x.type)?'IELTS':V.s[x.subject]||x.subject,join([x.level,x.result],' · ')],' – '),/SAT|IELTS/.test(x.type)?'':/milliy/i.test(x.type)?t.nat:x.type)}))+
        list(t.school,sc.map(function(x){return row(x.date,x.reason)}))+
        list(t.items,it.map(function(x){return row(x.end_on||x.start_on,join([x.title,x.result],' – '),join([x.role,x.level&&t['l_'+x.level]],' · '))}))+
        (ex.length+sc.length+it.length?'':'<p class="pv-o">'+t.none+'</p>')+(c.other?'<p class="pv-o">'+t.other.replace('{n}',+c.other)+'</p>':'');
    }
    h=s==='valid'?card('ok','✓',t.valid_h,t.valid_p,dl):card('bad','✕',t.revoked_h,t.revoked_p,dl);
  }else{var m={notfound:['bad','?'],invalid:['warn','!']}[s]||['warn','!'];h=card(m[0],m[1],t[s+'_h']||t.error_h,t[s+'_p']||t.error_p,'')}
  R.innerHTML=h;R.scrollIntoView({behavior:'smooth',block:'nearest'});
}
function check(c){
  c=norm(c);C.value=c?fmt(c):'';
  if(!/^[A-HJ-NP-Z2-9]{12}$/.test(c))return show({status:'invalid'});
  history.replaceState(null,'',location.pathname+'?c='+c);
  R.innerHTML='<div class="lv-card lv-info"><div class="lv-top"><span class="lv-spin"></span>'+t.wait+'</div></div>';
  var ctl=new AbortController(),tm=setTimeout(function(){ctl.abort()},25000);
  fetch(V.api,{method:'POST',headers:{'Content-Type':'application/json',apikey:V.key},body:JSON.stringify({p_code:c}),signal:ctl.signal}).then(function(r){return r.json()}).then(function(r){clearTimeout(tm);show(r&&r.ok?r:{status:'error'})}).catch(function(){clearTimeout(tm);show({status:'error'})});
}
f.addEventListener('submit',function(e){e.preventDefault();check(C.value)});
var q=new URLSearchParams(location.search).get('c');if(q)check(q);
})();"""
