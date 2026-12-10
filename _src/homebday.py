# Home page birthday band (Dec 2026): on a teacher's birthday (Asia/Tashkent day) the home page shows a
# greeting card with the teacher's photo, plus fireworks with sound. Dates come from birthdays.BDAY.
# The page is static, so every teacher's card is in the HTML (hidden) and the browser picks today's.
# Prefix `hbd-`. Fireworks run once per visit (sessionStorage `kq-hbd-<date>`), the button replays them.
# Sound is made in the browser (Web Audio, no file). Browsers allow sound only after the visitor taps,
# clicks or presses a key, so the bangs start at the first tap; the mute choice is kept in `kq-hbd-mute`.
import html as _html, os
import birthdays as BD
import tprofile as TP
from teachers import TEACHERS, SUBJECTS

T = {"kick": ("Tuwılǵan kúnińiz qutlı bolsın!", "Happy birthday!", "Tug‘ilgan kuningiz muborak!", "С днём рождения!"),
     "one": ("Búgin ustazımızdıń tuwılǵan kúni", "Today is our teacher’s birthday", "Bugun ustozimizning tug‘ilgan kuni", "Сегодня день рождения нашего учителя"),
     "many": ("Búgin ustazlarımızdıń tuwılǵan kúni", "Today is our teachers’ birthday", "Bugun ustozlarimizning tug‘ilgan kuni", "Сегодня день рождения наших учителей"),
     "wish": ("Mektep jámáátı shın júrekten qutlıqlaydı: densawlıq, baxıt hám jańa tabıslar tileymiz!",
              "The whole school congratulates you and wishes you health, happiness and new successes!",
              "Maktab jamoasi chin qalbdan tabriklaydi: sog‘lik, baxt va yangi yutuqlar tilaymiz!",
              "Весь коллектив школы от души поздравляет: здоровья, счастья и новых успехов!"),
     "again": ("Salyut", "Fireworks", "Salyut", "Салют"),
     "sound": ("Dawıs", "Sound", "Ovoz", "Звук"),
     "prof": ("Profili", "Profile", "Profili", "Профиль"),
     "post": ("Qutlıqlaw jańalıǵın oqıw", "Read the birthday post", "Tabrik yangiligini o‘qish", "Читать поздравление")}

def _post(j, bd, link):
    """Newest news post about this teacher (its link is the teacher's profile) dated on the birthday: (year, address)."""
    import news as NW
    md = f"-{bd[0]:02d}-{bd[1]:02d}"
    ps = [n for n in NW.NEWS if n.get("link", "").split("#")[0] == TP.sub_of(j) and n["date"].endswith(md)]
    if not ps:
        return ""
    n = max(ps, key=lambda n: n["date"])
    return f' data-py="{n["date"][:4]}" data-post="{link(NW.psub(n))}"'


SVG_CAKE = ('<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="M4 21h16M5 21v-7a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v7M5 16c1.500 1 3 1 4.500 0s3-1 4.500 0 3 1 4.500 0"/>'
            '<path d="M12 12V8M12 5.500c.8-.8.8-1.700 0-2.500-.8.8-.8 1.700 0 2.500z"/></svg>')

def _photo(cy, up):
    s = TP.slug(cy)
    for f in (s + ".jpg", s + "-s.jpg"):
        if os.path.exists(os.path.join(TP._PH, "teachers", f)):
            return f'<img src="{up}photos/teachers/{f}" alt="" width="200" height="200" loading="lazy" decoding="async">'
    return None

def band(lang, i, up, link=lambda k: k):
    """`link` turns a site address (teachers/x/) into a link from the current page (home: as is)."""
    esc = _html.escape
    cards = ""; zones = ""
    for j, t in enumerate(TEACHERS):
        bd = BD.BDAY.get(t[0])
        if not bd:
            continue
        nm = TP.name(j, lang)
        ph = _photo(t[0], up) or f'<span>{esc("".join(w[0] for w in nm.split()[:2]))}</span>'
        yy = f"-{bd[2]}" if len(bd) > 2 else ""
        age = f'<span class="hbd-age" hidden data-f="{BD.T["turns"][i]}"></span>' if yy else ""
        zones += BD.wish_zone("teacher", TP.slug(t[0]), nm).replace('class="kqw-zone"', f'class="kqw-zone" data-for="{TP.slug(t[0])}"', 1)
        cards += (f'<a class="hbd-p" hidden data-slug="{TP.slug(t[0])}" data-bd="{bd[0]}-{bd[1]}{yy}"{_post(j, bd, link)} data-nm="{esc(nm)}" href="{link(TP.sub_of(j))}">'
                  f'<span class="hbd-ph">{ph}</span><span class="hbd-pt"><b>{esc(nm)}</b>'
                  f'<small>{SUBJECTS[t[1]][lang]}</small>{age}<em>{T["prof"][i]} →</em></span></a>')
    if not cards:
        return ""
    return (f'<section class="hbd" id="hbd" hidden aria-live="polite"><div class="wrap"><div class="hbd-box">'
            f'<span class="hbd-conf" aria-hidden="true"></span>'
            f'<div class="hbd-top"><p class="hbd-kick">{SVG_CAKE} {T["kick"][i]}</p>'
            f'<h2 class="hbd-h" data-one="{T["one"][i]}" data-many="{T["many"][i]}">{T["one"][i]}</h2></div>'
            f'<div class="hbd-list">{cards}</div><p class="hbd-wish">{T["wish"][i]}</p>'
            f'<div class="hbd-btns" data-post="{T["post"][i]}"><button type="button" class="hbd-b" id="hbdGo">🎆 {T["again"][i]}</button>'
            f'<button type="button" class="hbd-b" id="hbdMute" aria-pressed="false" aria-label="{T["sound"][i]}">🔊 {T["sound"][i]}</button></div>'
            f'<div class="kqw-wrap">{zones}</div></div></div></section>{BD.wish_js(i)}{JS}')

JS = BD.FX + r"""<script>(function(){var S=document.getElementById('hbd');if(!S)return;
var f=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tashkent'}).format(new Date()).split('-'),Y=+f[0],M=+f[1],D=+f[2],n=0;
S.querySelectorAll('.hbd-p').forEach(function(c){var p=c.dataset.bd.split('-');if(+p[0]===M&&+p[1]===D){c.hidden=false;n++;
 var g=c.querySelector('.hbd-age');if(g&&p[2]){var a=Y-(+p[2]),m10=a%10,m100=a%100;g.textContent=g.dataset.f.replace('{n}',a).replace('{y}',(m10==1&&m100!=11)?'год':(m10>=2&&m10<=4&&(m100<12||m100>14))?'года':'лет');g.hidden=false}}else c.remove()});
if(!n){S.remove();return}
S.querySelectorAll('.kqw-zone').forEach(function(z){var c=S.querySelector('.hbd-p[data-slug="'+z.dataset.for+'"]');if(!c)z.remove();else if(window.KQW)KQW.mount(z)});
var H=S.querySelector('.hbd-h');if(n>1)H.textContent=H.dataset.many;S.hidden=false;
var BX=S.querySelector('.hbd-btns');S.querySelectorAll('.hbd-p[data-post]').forEach(function(c){if(+c.dataset.py!==Y)return;
 var a=document.createElement('a');a.className='hbd-b hbd-post';a.href=c.dataset.post;a.textContent='📰 '+BX.dataset.post+(n>1?': '+c.dataset.nm:'');BX.insertBefore(a,BX.firstChild)});
var X=window.KQFX,MB=document.getElementById('hbdMute'),lbl=MB.textContent.slice(3);
function ms(){var mute=X.muted();MB.textContent=(mute?'🔇 ':'🔊 ')+lbl;MB.setAttribute('aria-pressed',mute?'true':'false')}ms();
document.getElementById('hbdGo').addEventListener('click',function(){X.unlock();X.show(7)});
MB.addEventListener('click',function(){X.setMute(!X.muted());ms()});
X.auto(location.pathname);
})();</script>"""
