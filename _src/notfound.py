# "Page not found" screen: /404.html. GitHub Pages shows it at ANY wrong address, so every link and picture here starts with "/".
# One file for the 4 languages: the address (/en/, /uz/, /ru/) decides which one is shown first; without scripts Karakalpak is shown.
import html as _h, json

LP = ("", "en/", "uz/", "ru/")
HL = ("kaa", "en", "uz", "ru")
LN = ("Qaraqalpaqsha", "English", "O‘zbekcha", "Русский")
T = {
 "title": ("Bunday bet tabılmadı", "Page not found", "Bunday sahifa topilmadi", "Страница не найдена"),
 "text": ("Silteme eskirgen yamasa mánzil qáte jazılǵan bolıwı múmkin. Tómendegi betlerden birin ashıp kóriń.",
          "The link may be old, or the address may have a typing mistake. Try one of these pages.",
          "Havola eskirgan yoki manzil xato yozilgan bo‘lishi mumkin. Quyidagi sahifalardan birini ochib ko‘ring.",
          "Возможно, ссылка устарела или в адресе опечатка. Попробуйте одну из этих страниц."),
 "home": ("Bas bet", "Home page", "Bosh sahifa", "Главная страница"),
 "ask": ("Kerekli betti tappadıńız ba? Bizge jazıń:", "Still can’t find it? Contact us:", "Kerakli sahifani topmadingizmi? Bizga yozing:", "Не нашли нужную страницу? Свяжитесь с нами:"),
}
CSS = """*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px 16px;font:400 17px/1.55 Inter,system-ui,-apple-system,"Segoe UI",sans-serif;background:light-dark(#f4f8fa,#0e1d25);color:light-dark(#13232b,#e6f0f4)}
:root{color-scheme:light dark}main{width:100%;max-width:560px;text-align:center}img{border-radius:50%}h1{font-size:clamp(26px,7vw,36px);line-height:1.15;margin:14px 0 10px}p{margin:0 0 20px}
.nf-n{margin:18px 0 0;font-weight:700;letter-spacing:.12em;color:light-dark(#0b6a7d,#6fc7d8)}ul{list-style:none;margin:0 0 24px;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:10px}li:first-child{grid-column:1/-1}
a{color:light-dark(#0b5f78,#8fd6e4)}li a{display:flex;align-items:center;justify-content:center;min-height:52px;padding:10px 12px;border-radius:14px;border:1px solid light-dark(#cfdfe6,#2b4653);background:light-dark(#fff,#15303c);font-weight:600;text-decoration:none}
li:first-child a{background:#0b5f78;border-color:#0b5f78;color:#fff}a:hover{text-decoration:underline}a:focus-visible,button:focus-visible{outline:3px solid #e8b94a;outline-offset:2px}
.nf-c a{display:inline-block;padding:10px 8px}nav{display:flex;flex-wrap:wrap;justify-content:center;gap:4px;margin-top:22px}button{min-height:44px;padding:8px 12px;border:0;border-radius:10px;background:none;color:inherit;font:inherit;font-size:15px;cursor:pointer}button[aria-pressed=true]{font-weight:700;text-decoration:underline;text-underline-offset:5px}"""


def page(links, phone, phone_txt, email, tg):
    """links: [(address without language, (name in 4 languages))]"""
    e = _h.escape
    secs = ""
    for i in range(4):
        li = f'<li><a href="/{LP[i]}">{T["home"][i]}</a></li>' + "".join(f'<li><a href="/{LP[i]}{k}">{n[i]}</a></li>' for k, n in links)
        secs += (f'<section lang="{HL[i]}" data-l="{HL[i]}"{"" if i == 0 else " hidden"}><h1>{T["title"][i]}</h1><p>{T["text"][i]}</p><ul>{li}</ul>'
                 f'<p class="nf-c">{T["ask"][i]}<br><a href="tel:{phone}">{phone_txt}</a> <a href="mailto:{email}">{email}</a> <a href="{e(tg)}" rel="noopener">Telegram</a></p></section>')
    nav = "".join(f'<button type="button" lang="{HL[i]}" data-b="{HL[i]}" aria-pressed="{"true" if i == 0 else "false"}">{LN[i]}</button>' for i in range(4))
    js = ("(function(){var T=" + json.dumps(dict(zip(HL, T["title"])), ensure_ascii=False) + ";function show(l){document.querySelectorAll('[data-l]').forEach(function(s){s.hidden=s.dataset.l!==l});"
          "document.querySelectorAll('[data-b]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.b===l)});document.documentElement.lang=l;document.title=T[l]+' · Kegeyli QM'}"
          "var m=location.pathname.match(/^\\/(en|uz|ru)(\\/|$)/);show(m?m[1]:'kaa');document.querySelectorAll('[data-b]').forEach(function(b){b.addEventListener('click',function(){show(b.dataset.b)})});"
          # a student's page moves when the class changes (11-A next year): printed QR codes and old links still find it
          "var o=location.pathname.match(/^(\\/(?:en|uz|ru))?\\/classes\\/[^\\/]+\\/([^\\/]+)\\/?$/);if(o)fetch('/bd-students.json').then(function(r){return r.ok?r.json():{}}).then(function(d){"
          "var u=Object.keys(d).map(function(k){return d[k][0]}).filter(function(p){return p.split('/')[2]===o[2]});if(u.length===1&&'/'+u[0]!==location.pathname.replace(o[1]||'',''))location.replace((o[1]||'')+'/'+u[0]+location.hash)}).catch(function(){})})()")
    return (f'<!DOCTYPE html>\n<html lang="kaa"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{T["title"][0]} · Kegeyli QM</title>'
            f'<meta name="robots" content="noindex"><link rel="icon" href="/favicon.ico"><style>{CSS}</style></head><body><main><img src="/logo.png" width="84" height="84" alt="Kegeyli QM">'
            f'<p class="nf-n">404</p>{secs}<nav aria-label="Til / Language">{nav}</nav></main><script>{js}</script></body></html>\n')
