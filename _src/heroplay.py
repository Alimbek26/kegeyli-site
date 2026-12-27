"""Play button of the school's promo video on the school photo of the home page and about/ (build alias HPV, prefix `hpv-`, own <style>).
YouTube is loaded only after a press, in a <dialog>; closing removes the player, so the sound stops. Without JS the link opens YouTube.
Another video = VIDEO. admission/ has its own video for parents (ADM), graduates/ its own about the graduates (GRD), history/ its own story (STO), teachers/ the staff (STF). The Aral Sea page (spacearal.py) uses the same window with its own video. The video "Opinions about our school" lower on the page is a different one (VIDEO_ID in build.py)."""
VIDEO = "kq9yR38Ij9s"
BTN = ("Mektebimiz haqqında video", "Watch our school video", "Maktabimiz haqida video", "Видео о нашей школе")
BTN_EN = ("Videonı kóriw (inglis tilinde)", "Watch the video (in English)", "Videoni ko‘rish (ingliz tilida)", "Смотреть видео (на английском)")
CLOSE = ("Jabıw", "Close", "Yopish", "Закрыть")

CSS = """<style>
.hpv-b{position:absolute;left:var(--hx);bottom:var(--hpv,14px);z-index:2;display:inline-flex;align-items:center;gap:12px;min-height:56px;box-sizing:border-box;padding:7px 22px 7px 7px;border-radius:999px;background:rgba(14,27,36,.82);color:#fff;font:700 16px/1.25 Inter,sans-serif;text-decoration:none;transition:background .2s}
.hpv-b span{display:grid;place-items:center;flex:none;width:42px;height:42px;border-radius:50%;background:#f2b230;color:#0e1b24}
.hpv-g{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px 32px;align-items:center;margin:0 0 26px}.hpv-g h2{margin:0 0 10px}.hpv-g p{margin:0;font-size:17px;line-height:1.55}@media(max-width:760px){.hpv-g{grid-template-columns:minmax(0,1fr)}}
.hpv-r,.hpv-t{margin:26px 0}.hpv-r .hpv-b{left:auto;right:14px}.hpv-t .hpv-b{background:#0e1b24}
.hpv-v{position:relative;--hx:14px;border-radius:14px;overflow:hidden}.hpv-v img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover}.ahero{position:relative}.hpv-w{position:relative;margin:0 0 20px;border-radius:20px;overflow:hidden}.hpv-w img{display:block;width:100%;height:clamp(170px,24vw,280px);object-fit:cover;object-position:46% 45%}.hpv-w,.ahero{--hx:16px}
.hpv-b:hover{background:#0e1b24;color:#fff}.hpv-b:focus-visible,.hpv-x:focus-visible{outline:3px solid #f2b230;outline-offset:2px}
/* computers: at the top of the photo (under the weather label), or it falls below the first screen of a laptop */
@media(min-width:900px){.hpic .hpv-b{top:calc(var(--hy) + 46px);bottom:auto}.ahero .hpv-b{top:16px;bottom:auto}}
.hpv-d{width:min(1100px,94vw,142vh);max-width:none;max-height:none;margin:auto;padding:0;border:0;background:none;overflow:visible}
.hpv-d::backdrop{background:rgba(6,13,18,.88)}
.hpv-d iframe{display:block;width:100%;aspect-ratio:16/9;border:0;border-radius:14px;background:#000}
.hpv-x{display:block;margin:0 0 10px auto;min-height:44px;padding:8px 18px;border:0;border-radius:999px;background:#fff;color:#0e1b24;font:700 15px/1.2 Inter,sans-serif;cursor:pointer}
@media print{.hpv-b,.hpv-d{display:none}}
</style>"""

JS = """<script>(function(){var b=document.getElementById('hpv'),d=document.getElementById('hpvd');if(!b||!d||!d.showModal)return;
b.addEventListener('click',function(e){if(e.ctrlKey||e.metaKey||e.shiftKey)return;e.preventDefault();if(d.open)return;var f=document.createElement('iframe');
f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.v+'?autoplay=1&rel=0&playsinline=1';f.title=b.textContent.trim();f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';
d.appendChild(f);d.showModal()});
d.querySelector('button').onclick=function(){d.close()};d.addEventListener('click',function(e){if(e.target===d)d.close()});
d.addEventListener('close',function(){var f=d.querySelector('iframe');if(f)f.remove();b.focus()})})()</script>"""


def button(i, video=VIDEO, text=BTN):
    """Goes inside the box of the photo (.hpic, .ahero, .hpv-w). Another video on another page: video + text (4 languages); one per page."""
    return (f'{CSS}<a class="hpv-b" id="hpv" href="https://www.youtube.com/watch?v={video}" data-v="{video}" rel="noopener"><span aria-hidden="true">'
            f'<svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg></span>{text[i]}</a>')


def dialog(i, text=BTN):
    """Goes after that box, once per page."""
    return f'<dialog class="hpv-d" id="hpvd" aria-label="{text[i]}"><button type="button" class="hpv-x">{CLOSE[i]} ✕</button></dialog>{JS}'


def picture(i, src, video, text=None):
    """A frame of the video (1280 x 720) with the button on it + the window: projects/, the CERN post."""
    text = text or BTN_EN
    return f'<div class="hpv-v"><img src="{src}" alt="" width="1280" height="720">{button(i, video, text)}</div>{dialog(i, text)}'


# Admission page: the school's Karakalpak video for parents, "How to get into our school" (1:50), a frame of it as picture
ADM = "AMzZXp0iX5M"
ADM_B = ("Videonı kóriw", "Watch the video (in Karakalpak)", "Videoni ko‘rish (qoraqalpoq tilida)", "Смотреть видео (на каракалпакском)")
ADM_H = ("Mektebimizge qalay kiriwge boladı?", "How to get into our school", "Maktabimizga qanday kirish mumkin?", "Как поступить в нашу школу?")
ADM_P = ("Arza, hújjetler hám kiriw imtihanı haqqında qısqa video. Eki minutqa jetpeydi.", "A short video about the application, the documents and the entrance test. Less than two minutes, in Karakalpak.",
         "Ariza, hujjatlar va kirish imtihoni haqida qisqa video. Ikki daqiqaga yetmaydi, qoraqalpoq tilida.", "Короткое видео о заявлении, документах и вступительном экзамене. Меньше двух минут, на каракалпакском языке.")


def banner(i, up):
    """First thing on admission/: the video and what it is about."""
    return f'<section class="hpv-g">{picture(i, up + "photos/admission-video.webp", ADM, ADM_B)}<div><h2>{ADM_H[i]}</h2><p>{ADM_P[i]}</p></div></section>'


# Graduate outcomes: "Where Our Graduates Go" (1:04, English). Its figures are fixed (141 graduates, 131 at university, 30 universities),
# so the text names the classes. When the class of 2027 is added: a new video, or take this block away.
GRD = "V3qntfO1pfc"
GRD_H = ("Pitkeriwshilerimiz qayaqta oqıydı?", "Where our graduates go", "Bitiruvchilarimiz qayerda o‘qiydi?", "Где учатся наши выпускники")
GRD_P = ("Bul videoda hár bir jaqtılıq — mektebimizdiń bir pitkeriwshisi. 2023–2026-jıllardaǵı pitkeriwshiler, bir minut, inglis tilinde.",
         "Every light in this film is one graduate of our school. Classes of 2023 to 2026, one minute, in English.",
         "Bu videodagi har bir chiroq — maktabimizning bir bitiruvchisi. 2023–2026-yil bitiruvchilari, bir daqiqa, ingliz tilida.",
         "Каждый огонёк в этом фильме — один выпускник нашей школы. Выпуски 2023–2026 годов, одна минута, на английском языке.")


def graduates(i, up):
    """First thing on graduates/."""
    return f'<section class="hpv-g">{picture(i, up + "photos/graduates-video.webp", GRD)}<div><h2>{GRD_H[i]}</h2><p>{GRD_P[i]}</p></div></section>'


# Our story: "A School, Built Year by Year" (1:09, English), one floor for each year 2022-2026; later years are not in it.
STO = "TqjjBBQKgg4"
STO_H = ("Jıldan-jılǵa qurılǵan mektep", "A school, built year by year", "Yildan-yilga qurilgan maktab", "Школа, которая растёт год за годом")
STO_P = ("Mektebimizdiń 2022–2026-jıllardaǵı tariyxı: hár jıl — bir qabat. Bir minuttan sál kóbirek, inglis tilinde.",
         "Our story from 2022 to 2026, one floor for each year. Just over a minute, in English.",
         "Maktabimizning 2022–2026-yillardagi tarixi: har yil — bir qavat. Bir daqiqadan sal ko‘proq, ingliz tilida.",
         "Наша история с 2022 по 2026 год: каждый год — один этаж. Чуть больше минуты, на английском языке.")


def story(i, up):
    """On history/, under the box with the numbers. The button is on the right: the building is on the left of the picture."""
    return f'<section class="hpv-g hpv-r">{picture(i, up + "photos/history-video.webp", STO)}<div><h2>{STO_H[i]}</h2><p>{STO_P[i]}</p></div></section>'


# Our teachers: "Meet Our Staff" (1:06, English): names and photos of 53 people as of December 2026. The page follows the portal, the video
# does not: when somebody leaves or joins, ask the owner for a new video or take this block away.
STF = "Gl32LUSmCdA"
STF_H = ("Mektebimizdiń jámááti", "Meet our staff", "Maktabimiz jamoasi", "Наш коллектив")
STF_P = ("Basshılıq, xızmetkerler hám muǵallimler bir videoda, 2026-jıl dekabr halatı boyınsha. Bir minuttan sál kóbirek, inglis tilinde.",
         "The leadership, the support staff and the teachers in one video, as of December 2026. Just over a minute, in English.",
         "Rahbariyat, xodimlar va o‘qituvchilar bitta videoda, 2026-yil dekabr holatiga ko‘ra. Bir daqiqadan sal ko‘proq, ingliz tilida.",
         "Руководство, сотрудники и учителя в одном видео, по состоянию на декабрь 2026 года. Чуть больше минуты, на английском языке.")


def staff(i, up):
    """On teachers/, under the row of numbers."""
    return f'<section class="hpv-g hpv-t">{picture(i, up + "photos/staff-video.webp", STF)}<div><h2>{STF_H[i]}</h2><p>{STF_P[i]}</p></div></section>'
