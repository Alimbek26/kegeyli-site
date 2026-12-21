# "Rate us on Google" card on the home page, under the contact block with the map (Dec 2026). Prefix `grv-`, own styles + script.
#   PLACE : Google's id of the school's listing on Google Maps ("Kegeyli Qánigelestirilgen mektebi").
#   URL   : opens Google's own "write a review" window for that listing. The same link for everybody and for every opinion:
#           never ask for a number of stars first and never offer anything for a review (Google removes such reviews).
#   QR    : the same address as a QR code (shown on wide screens only), made with portal/qr.js, level M. When PLACE changes, make it again:
#           QR.matrix(URL, "M") -> one "M x y h w v1 h-w z" piece for each run of dark squares.
# No rating or number of reviews is shown: the site has no live figure from Google, so none is claimed.
import html as _html

L = lambda a, b, c, d: (a, b, c, d)
PLACE = "ChIJ54TuLvSJ50ERIXoWX-6EhhA"
URL = "https://search.google.com/local/writereview?placeid=" + PLACE
QR_N = 37
QR = "M0 0h7v1h-7zM8 0h3v1h-3zM13 0h2v1h-2zM16 0h1v1h-1zM18 0h3v1h-3zM22 0h1v1h-1zM26 0h3v1h-3zM30 0h7v1h-7zM0 1h1v1h-1zM6 1h1v1h-1zM8 1h1v1h-1zM10 1h4v1h-4zM16 1h1v1h-1zM22 1h4v1h-4zM30 1h1v1h-1zM36 1h1v1h-1zM0 2h1v1h-1zM2 2h3v1h-3zM6 2h1v1h-1zM9 2h1v1h-1zM12 2h1v1h-1zM14 2h1v1h-1zM16 2h1v1h-1zM19 2h2v1h-2zM24 2h3v1h-3zM30 2h1v1h-1zM32 2h3v1h-3zM36 2h1v1h-1zM0 3h1v1h-1zM2 3h3v1h-3zM6 3h1v1h-1zM8 3h4v1h-4zM13 3h1v1h-1zM15 3h3v1h-3zM20 3h1v1h-1zM24 3h4v1h-4zM30 3h1v1h-1zM32 3h3v1h-3zM36 3h1v1h-1zM0 4h1v1h-1zM2 4h3v1h-3zM6 4h1v1h-1zM10 4h1v1h-1zM12 4h1v1h-1zM14 4h2v1h-2zM19 4h1v1h-1zM24 4h1v1h-1zM26 4h3v1h-3zM30 4h1v1h-1zM32 4h3v1h-3zM36 4h1v1h-1zM0 5h1v1h-1zM6 5h1v1h-1zM9 5h5v1h-5zM16 5h1v1h-1zM19 5h4v1h-4zM24 5h3v1h-3zM28 5h1v1h-1zM30 5h1v1h-1zM36 5h1v1h-1zM0 6h7v1h-7zM8 6h1v1h-1zM10 6h1v1h-1zM12 6h1v1h-1zM14 6h1v1h-1zM16 6h1v1h-1zM18 6h1v1h-1zM20 6h1v1h-1zM22 6h1v1h-1zM24 6h1v1h-1zM26 6h1v1h-1zM28 6h1v1h-1zM30 6h7v1h-7zM8 7h3v1h-3zM13 7h2v1h-2zM17 7h1v1h-1zM19 7h1v1h-1zM24 7h1v1h-1zM26 7h3v1h-3zM0 8h1v1h-1zM2 8h2v1h-2zM5 8h3v1h-3zM9 8h2v1h-2zM13 8h2v1h-2zM16 8h4v1h-4zM23 8h1v1h-1zM26 8h2v1h-2zM30 8h1v1h-1zM33 8h1v1h-1zM35 8h2v1h-2zM0 9h2v1h-2zM3 9h1v1h-1zM5 9h1v1h-1zM7 9h1v1h-1zM10 9h2v1h-2zM13 9h1v1h-1zM15 9h4v1h-4zM20 9h1v1h-1zM25 9h2v1h-2zM29 9h1v1h-1zM33 9h1v1h-1zM35 9h1v1h-1zM1 10h1v1h-1zM5 10h2v1h-2zM8 10h2v1h-2zM11 10h5v1h-5zM17 10h1v1h-1zM20 10h4v1h-4zM25 10h1v1h-1zM28 10h2v1h-2zM32 10h1v1h-1zM0 11h2v1h-2zM3 11h3v1h-3zM7 11h1v1h-1zM12 11h2v1h-2zM15 11h1v1h-1zM18 11h1v1h-1zM20 11h1v1h-1zM25 11h2v1h-2zM29 11h2v1h-2zM33 11h2v1h-2zM1 12h1v1h-1zM3 12h1v1h-1zM5 12h2v1h-2zM8 12h1v1h-1zM10 12h1v1h-1zM17 12h1v1h-1zM20 12h1v1h-1zM22 12h1v1h-1zM24 12h4v1h-4zM29 12h8v1h-8zM2 13h3v1h-3zM8 13h1v1h-1zM11 13h6v1h-6zM18 13h2v1h-2zM21 13h1v1h-1zM24 13h1v1h-1zM26 13h2v1h-2zM29 13h5v1h-5zM36 13h1v1h-1zM2 14h1v1h-1zM5 14h2v1h-2zM8 14h1v1h-1zM10 14h3v1h-3zM19 14h2v1h-2zM22 14h1v1h-1zM24 14h3v1h-3zM28 14h3v1h-3zM32 14h1v1h-1zM34 14h2v1h-2zM2 15h1v1h-1zM4 15h2v1h-2zM8 15h1v1h-1zM10 15h2v1h-2zM13 15h3v1h-3zM18 15h7v1h-7zM26 15h2v1h-2zM29 15h4v1h-4zM35 15h1v1h-1zM2 16h1v1h-1zM5 16h2v1h-2zM8 16h1v1h-1zM12 16h1v1h-1zM15 16h5v1h-5zM22 16h3v1h-3zM27 16h2v1h-2zM33 16h2v1h-2zM36 16h1v1h-1zM1 17h1v1h-1zM3 17h3v1h-3zM7 17h2v1h-2zM12 17h1v1h-1zM14 17h1v1h-1zM16 17h1v1h-1zM21 17h1v1h-1zM23 17h1v1h-1zM27 17h2v1h-2zM33 17h1v1h-1zM35 17h2v1h-2zM0 18h1v1h-1zM2 18h1v1h-1zM5 18h3v1h-3zM9 18h2v1h-2zM12 18h1v1h-1zM15 18h2v1h-2zM20 18h3v1h-3zM25 18h3v1h-3zM29 18h3v1h-3zM33 18h1v1h-1zM35 18h2v1h-2zM0 19h1v1h-1zM3 19h2v1h-2zM7 19h2v1h-2zM12 19h1v1h-1zM17 19h1v1h-1zM23 19h2v1h-2zM27 19h1v1h-1zM33 19h1v1h-1zM35 19h1v1h-1zM3 20h2v1h-2zM6 20h4v1h-4zM14 20h1v1h-1zM16 20h3v1h-3zM21 20h1v1h-1zM26 20h4v1h-4zM31 20h2v1h-2zM36 20h1v1h-1zM0 21h1v1h-1zM2 21h3v1h-3zM8 21h3v1h-3zM13 21h2v1h-2zM16 21h1v1h-1zM18 21h2v1h-2zM23 21h1v1h-1zM25 21h1v1h-1zM28 21h1v1h-1zM33 21h1v1h-1zM35 21h1v1h-1zM1 22h1v1h-1zM4 22h4v1h-4zM10 22h3v1h-3zM17 22h1v1h-1zM20 22h1v1h-1zM23 22h1v1h-1zM28 22h2v1h-2zM31 22h1v1h-1zM35 22h1v1h-1zM2 23h2v1h-2zM5 23h1v1h-1zM7 23h1v1h-1zM12 23h1v1h-1zM14 23h2v1h-2zM18 23h3v1h-3zM22 23h4v1h-4zM27 23h4v1h-4zM32 23h5v1h-5zM0 24h1v1h-1zM2 24h6v1h-6zM14 24h2v1h-2zM18 24h2v1h-2zM22 24h2v1h-2zM25 24h3v1h-3zM29 24h2v1h-2zM32 24h1v1h-1zM34 24h3v1h-3zM3 25h3v1h-3zM8 25h1v1h-1zM10 25h1v1h-1zM14 25h1v1h-1zM16 25h2v1h-2zM19 25h3v1h-3zM28 25h5v1h-5zM35 25h2v1h-2zM1 26h6v1h-6zM9 26h2v1h-2zM13 26h1v1h-1zM15 26h2v1h-2zM18 26h2v1h-2zM21 26h1v1h-1zM26 26h1v1h-1zM33 26h3v1h-3zM0 27h1v1h-1zM2 27h3v1h-3zM9 27h2v1h-2zM12 27h1v1h-1zM14 27h1v1h-1zM16 27h1v1h-1zM21 27h4v1h-4zM26 27h2v1h-2zM29 27h3v1h-3zM35 27h1v1h-1zM4 28h4v1h-4zM14 28h3v1h-3zM18 28h5v1h-5zM25 28h1v1h-1zM27 28h6v1h-6zM34 28h1v1h-1zM36 28h1v1h-1zM8 29h1v1h-1zM11 29h1v1h-1zM14 29h2v1h-2zM17 29h2v1h-2zM20 29h4v1h-4zM25 29h1v1h-1zM28 29h1v1h-1zM32 29h1v1h-1zM34 29h3v1h-3zM0 30h7v1h-7zM8 30h1v1h-1zM12 30h1v1h-1zM15 30h3v1h-3zM20 30h1v1h-1zM22 30h1v1h-1zM25 30h2v1h-2zM28 30h1v1h-1zM30 30h1v1h-1zM32 30h1v1h-1zM34 30h3v1h-3zM0 31h1v1h-1zM6 31h1v1h-1zM8 31h3v1h-3zM13 31h1v1h-1zM16 31h1v1h-1zM20 31h1v1h-1zM22 31h3v1h-3zM26 31h3v1h-3zM32 31h1v1h-1zM0 32h1v1h-1zM2 32h3v1h-3zM6 32h1v1h-1zM11 32h1v1h-1zM14 32h1v1h-1zM18 32h3v1h-3zM25 32h2v1h-2zM28 32h6v1h-6zM35 32h1v1h-1zM0 33h1v1h-1zM2 33h3v1h-3zM6 33h1v1h-1zM8 33h4v1h-4zM13 33h3v1h-3zM18 33h1v1h-1zM20 33h3v1h-3zM25 33h6v1h-6zM32 33h2v1h-2zM36 33h1v1h-1zM0 34h1v1h-1zM2 34h3v1h-3zM6 34h1v1h-1zM8 34h1v1h-1zM10 34h2v1h-2zM13 34h1v1h-1zM16 34h1v1h-1zM21 34h1v1h-1zM23 34h2v1h-2zM30 34h1v1h-1zM32 34h3v1h-3zM0 35h1v1h-1zM6 35h1v1h-1zM9 35h2v1h-2zM12 35h1v1h-1zM14 35h1v1h-1zM16 35h1v1h-1zM20 35h1v1h-1zM23 35h1v1h-1zM25 35h1v1h-1zM28 35h1v1h-1zM30 35h5v1h-5zM0 36h7v1h-7zM8 36h1v1h-1zM10 36h1v1h-1zM13 36h3v1h-3zM17 36h1v1h-1zM22 36h1v1h-1zM24 36h3v1h-3zM30 36h1v1h-1zM32 36h5v1h-5z"

T = {
 "k": L("Google Maps", "Google Maps", "Google Maps", "Google Карты"),
 "h": L("Mektebimizdi Google’da bahalań", "Rate our school on Google", "Maktabimizni Google’da baholang", "Оцените нашу школу в Google"),
 "p": L("Ne unaydı, neni jaqsılaw kerek? Hár bir shın pikir bizge hám mektep tańlap atırǵan ata-analarǵa járdem beredi.",
        "What do you like, and what could we do better? Every honest opinion helps us and the parents who are choosing a school.",
        "Nima yoqadi, nimani yaxshilash kerak? Har bir samimiy fikr bizga va maktab tanlayotgan ota-onalarga yordam beradi.",
        "Что вам нравится, а что стоит улучшить? Каждый честный отзыв помогает нам и родителям, которые выбирают школу."),
 "b": L("Pikir jazıw", "Write a review", "Fikr yozish", "Написать отзыв"),
 "s": L("Siltemeni bólisiw", "Share the link", "Havolani ulashish", "Поделиться ссылкой"),
 "c": L("Silteme kóshirildi", "Link copied", "Havola nusxalandi", "Ссылка скопирована"),
 "q": L("Telefon kamerasın qaratıń", "Scan with your phone", "Telefon kamerasini qarating", "Наведите камеру телефона"),
 "qa": L("Google’da pikir jazıw ushın QR kod", "QR code for writing a Google review", "Google’da fikr yozish uchun QR kod", "QR-код для отзыва в Google"),
 "n": L("Google akkauntı kerek", "You need a Google account", "Google hisobi kerak", "Нужен аккаунт Google"),
}
e = _html.escape
STAR = "M12 2.600l2.900 5.900 6.500.950-4.700 4.600 1.100 6.450L12 17.450 6.200 20.500l1.100-6.450-4.700-4.600 6.500-.950z"


def card(i):
    stars = "".join(f'<svg viewBox="0 0 24 24" style="--k:{k}"><path d="{STAR}"/></svg>' for k in range(5))
    return (f'<div class="wrap"><aside id="google-review" class="grv" aria-labelledby="grv-h"><div class="grv-tx">'
            f'<p class="grv-top"><span class="grv-st" aria-hidden="true">{stars}</span><small>{e(T["k"][i])}</small></p>'
            f'<h3 id="grv-h">{e(T["h"][i])}</h3><p class="grv-p">{e(T["p"][i])}</p>'
            f'<p class="grv-b"><a class="grv-go" href="{URL}" target="_blank" rel="noopener">{e(T["b"][i])} <span aria-hidden="true">→</span></a>'
            f'<button type="button" class="grv-sh" data-ok="{e(T["c"][i])}" data-t="{e(T["h"][i])}" hidden>{e(T["s"][i])}</button></p>'
            f'<p class="grv-n" role="status">{e(T["n"][i])}</p></div>'
            f'<figure class="grv-qr"><svg viewBox="-3 -3 {QR_N + 6} {QR_N + 6}" role="img" aria-label="{e(T["qa"][i])}" shape-rendering="crispEdges"><path d="{QR}"/></svg>'
            f'<figcaption>{e(T["q"][i])}</figcaption></figure></aside></div>{JS}')


# Stars fill once when the card comes into view; "Share" = the phone's share sheet, else the link is copied.
JS = """<script>(function(){var c=document.getElementById("google-review");if(!c)return;
if("IntersectionObserver" in window){c.classList.add("grv-w");var o=new IntersectionObserver(function(x){if(x.some(function(y){return y.isIntersecting})){c.classList.remove("grv-w");o.disconnect()}},{threshold:.35});o.observe(c)}
var b=c.querySelector(".grv-sh"),n=c.querySelector(".grv-n"),u=c.querySelector(".grv-go").href,n0=n.textContent,tm;
var copy=navigator.clipboard&&navigator.clipboard.writeText,touch=window.matchMedia&&matchMedia("(pointer:coarse)").matches;
if(!copy&&!navigator.share)return;b.hidden=false;
function doCopy(){if(!copy)return;navigator.clipboard.writeText(u).then(function(){n.textContent="✓ "+b.dataset.ok;clearTimeout(tm);tm=setTimeout(function(){n.textContent=n0},2500)},function(){})}
b.addEventListener("click",function(){if(navigator.share&&(touch||!copy))navigator.share({title:b.dataset.t,url:u}).catch(function(x){if(x&&x.name!=="AbortError")doCopy()});else doCopy()})})();</script>"""

CSS = """<style>
.grv{display:grid;grid-template-columns:1fr auto;gap:20px 36px;align-items:center;margin-top:28px;padding:28px 32px;border-radius:22px;border:1px solid light-dark(#f0d48a,#5a4716);background:light-dark(#fff8e6,#1d1a10);color:light-dark(#0e1b24,#f4f1e8)}
.grv p,.grv h3{margin:0}.grv-top{display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px}.grv-top small{font-size:13px;font-weight:700;color:light-dark(#7a5000,#f2c55c)}
.grv-st{display:inline-flex;gap:3px}.grv-st svg{width:30px;height:30px;fill:#f2b230;stroke:light-dark(#c98a10,#f2b230);stroke-width:1.2;stroke-linejoin:round;transition:fill .35s,transform .35s;transition-delay:calc(var(--k)*110ms)}
.grv-w .grv-st svg{fill:transparent;transform:scale(.8)}
.grv h3{font-size:clamp(22px,2.6vw,28px);line-height:1.2;margin:10px 0 6px}.grv-p{max-width:56ch;font-size:16px;line-height:1.55}
.grv .grv-b{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 10px}
.grv-go,.grv-sh{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:10px 22px;border-radius:999px;font:inherit;font-weight:700;font-size:16px;text-decoration:none;cursor:pointer}
.grv-go{background:#f2b230;color:#0e1b24;border:1px solid #f2b230}.grv-go:hover{background:#ffc64f}.grv-go span{transition:transform .2s}.grv-go:hover span{transform:translateX(3px)}
.grv-sh{background:transparent;color:inherit;border:1px solid light-dark(#b99236,#8a7032)}.grv-sh:hover{background:light-dark(#fdeec4,#2c2614)}.grv-sh[hidden]{display:none}
.grv-go:focus-visible,.grv-sh:focus-visible{outline:3px solid light-dark(#0e1b24,#fff);outline-offset:3px}
.grv-n{font-size:13.5px;color:light-dark(#5b5440,#c9c1a6)}
.grv-qr{margin:0;width:168px;text-align:center}.grv-qr svg{display:block;width:168px;height:168px;background:#fff;border-radius:14px;fill:#0e1b24}.grv-qr figcaption{margin-top:8px;font-size:13px;line-height:1.35}
@media(max-width:760px){.grv{grid-template-columns:1fr;padding:22px 20px}.grv-qr{display:none}.grv-go,.grv-sh{flex:1 1 auto}}
@media(prefers-reduced-motion:reduce){.grv-st svg,.grv-go span{transition:none}}
@media print{.grv-b{display:none}}
</style>"""
