# "Check another document" box on the certificate check page verify/ (20 Dec 2026, step 3 of the portal plan; no SQL).
# One code box for every document with a 12-sign code: recommendation letters, orders, maǵlıwmatnama, portfolio.
# The browser asks the four public check functions at once (letter_verify, ord_verify, spv_verify, portfolio_verify)
# and opens the page of the one that knows the code (verify/<kind>/?c=CODE), so each document keeps its own page and
# the QR codes already printed keep working. Nothing new leaves the database: each function answers as it does on its own page.
# A new kind of document = a row in KINDS (sub-folder of verify/, function, names) + its own check page.
# Prefix vh-. Called from certverify.body().
import json
from certdesk import supabase
import letterverify as LV

L = lambda a, b, c, d: (a, b, c, d)

# (sub-folder of verify/, public function, name in 4 languages)
KINDS = [
    ("letter", "letter_verify", L("usınıs xatı", "recommendation letter", "tavsiyanoma", "рекомендательное письмо")),
    ("order", "ord_verify", L("buyrıq", "order", "buyruq", "приказ")),
    ("spravka", "spv_verify", L("maǵlıwmatnama", "certificate of study or work", "ma’lumotnoma", "справка")),
    ("portfolio", "portfolio_verify", L("portfolio", "portfolio", "portfolio", "портфолио")),
    ("profile", "spr_verify", L("mektep profili", "School Profile", "maktab profili", "профиль школы")),
]

T = {
    "h": L("Basqa hújjetti tekseriw", "Check another document", "Boshqa hujjatni tekshirish", "Проверить другой документ"),
    "p": L("Usınıs xatı, buyrıq, maǵlıwmatnama, portfolio yamasa mektep profili bolsa, onıń 12 belgili kodın jazıń. Qaysı hújjet ekenin biz ózimiz tabamız.",
           "For a recommendation letter, an order, a certificate of study or work, a portfolio or a School Profile, type its 12-sign code. We find which document it is.",
           "Tavsiyanoma, buyruq, ma’lumotnoma, portfolio yoki maktab profili bo‘lsa, uning 12 belgili kodini yozing. Qaysi hujjat ekanini o‘zimiz topamiz.",
           "Для рекомендательного письма, приказа, справки, портфолио или профиля школы введите его 12-значный код. Мы сами определим, что это за документ."),
    "found": L("Tabıldı: {k}. Ashılıp atır…", "Found: {k}. Opening…", "Topildi: {k}. Ochilmoqda…", "Найдено: {k}. Открываем…"),
    "none": L("Bul kod penen hújjet tabılmadı. Kodtı qaytadan tekseriń yamasa mektep penen baylanısıń.",
              "No document has this code. Check the code again or contact the school.",
              "Bu kod bilan hujjat topilmadi. Kodni qayta tekshiring yoki maktab bilan bog‘laning.",
              "Документ с таким кодом не найден. Проверьте код ещё раз или свяжитесь со школой."),
    "cert": L("Bul sertifikat nomeri: joqarıdaǵı formanı paydalanıń.", "This is a certificate number: please use the form above.",
              "Bu sertifikat raqami: yuqoridagi shakldan foydalaning.", "Это номер сертификата: воспользуйтесь формой выше."),
}

CSS = """<style>
.vh-box{margin:22px 0 30px;padding:18px 20px;border:1px solid var(--line,#dde3e8);border-radius:16px;background:var(--card,#fff)}
.vh-box h2{margin:0 0 6px;font-size:20px}.vh-box p{margin:0 0 12px}
.vh-f{display:flex;gap:8px;flex-wrap:wrap}.vh-f input{flex:1 1 220px;min-width:0;font:inherit;font-size:17px;letter-spacing:.06em;padding:10px 12px;border:1px solid var(--line,#ccd);border-radius:10px;text-transform:uppercase}
.vh-msg{margin-top:12px;padding:10px 12px;border-radius:10px;font-size:15px}.vh-msg:empty{display:none}
.vh-msg.ok{background:#e7f6ee;color:#14633a}.vh-msg.bad{background:#fdecec;color:#9b1c1c}.vh-msg.info{background:#eef4fb;color:#1d4f8a}
</style>"""

JS = r"""(function(){var V=window.VH,t=V.t,f=document.getElementById('vh-f'),C=document.getElementById('vh-c'),M=document.getElementById('vh-msg');
function say(k,s){M.className='vh-msg '+k;M.textContent=s}
function norm(v){v=String(v||'');var m=v.match(/[?&]c=([A-Za-z0-9-]+)/);if(m)v=m[1];return v.toUpperCase().replace(/[^A-Z0-9]/g,'')}
function ask(k,c){var ctl=window.AbortController?new AbortController():null,tm=setTimeout(function(){if(ctl)ctl.abort()},25000);
  return fetch(V.api+k.fn,{method:'POST',headers:{'Content-Type':'application/json',apikey:V.key},body:JSON.stringify({p_code:c}),signal:ctl&&ctl.signal})
    .then(function(r){return r.json()}).then(function(r){clearTimeout(tm);return r&&r.ok?(r.status==='notfound'?'no':'yes'):'err'})
    .catch(function(){clearTimeout(tm);return 'err'})}
function check(v){var raw=String(v||'').trim(),c=norm(v);
  if(/^KQM\d{8}$/.test(c)||/^KQM-?\d{4}-?\d{4}$/i.test(raw))return say('info',t.cert);
  if(!/^[A-HJ-NP-Z2-9]{12}$/.test(c))return say('bad',t.invalid_p);
  C.value=c.replace(/(.{4})(?=.)/g,'$1-');say('info',t.wait);
  Promise.all(V.kinds.map(function(k){return ask(k,c)})).then(function(res){
    var i=res.indexOf('yes');
    if(i>=0){var k=V.kinds[i];say('ok',t.found.replace('{k}',k.name));location.href=k.sub+'/?c='+c;return}
    say('bad',res.indexOf('err')>=0?t.error_p:t.none)})}
f.addEventListener('submit',function(e){e.preventDefault();check(C.value)});
var q=new URLSearchParams(location.search).get('doc');if(q){C.value=q;check(q)}
})();"""


def block(i):
    tx = {k: v[i] for k, v in T.items()}
    for k in ("check", "wait", "invalid_p", "error_p"):
        tx[k] = LV.T[k][i]
    url, key = supabase()
    data = {"api": url + "/rest/v1/rpc/", "key": key, "t": tx,
            "kinds": [{"sub": s, "fn": fn, "name": n[i]} for s, fn, n in KINDS]}
    return (CSS + f'<section class="vh-box" id="vh"><h2>{tx["h"]}</h2><p>{tx["p"]}</p>'
            f'<form class="vh-f" id="vh-f" autocomplete="off" novalidate>'
            f'<input id="vh-c" name="doc" placeholder="K7QM-2XPA-94HT" maxlength="80" spellcheck="false" aria-label="{tx["h"]}">'
            f'<button class="btn p" type="submit">{tx["check"]}</button></form>'
            f'<div class="vh-msg" id="vh-msg" role="status" aria-live="polite"></div></section>'
            f'<script>window.VH={json.dumps(data, ensure_ascii=False)};</script><script>{JS}</script>')
