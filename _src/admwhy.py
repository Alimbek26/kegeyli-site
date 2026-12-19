"""Admission page: "Why choose our school?" (numbers counted from our own lists), the video with opinions and "Come and see the school".
Prefix awy-, styles in style.css. Used by build.py (page block next to the countdown) and extra.py (the rest of the page)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = lambda *a: a
T = {
 "h": L("Nege bizdiń mektep?", "Why choose our school?", "Nega aynan bizning maktab?", "Почему наша школа?"),
 "uni": L("pitkeriwshilerimiz joqarı oqıw orınlarında oqıp atır ({u}/{n})", "of our graduates study at universities ({u} of {n})", "bitiruvchilarimiz oliygohlarda o‘qimoqda ({u}/{n})", "наших выпускников учатся в вузах ({u} из {n})"),
 "ins": L("hár túrli joqarı oqıw ornına pitkeriwshilerimiz kirdi", "different universities have admitted our graduates", "xil oliygohga bitiruvchilarimiz kirgan", "разных вузов приняли наших выпускников"),
 "tch": L("muǵallimimiz joqarı kategoriyalı (jámi {n} muǵallim)", "of our {n} teachers hold the highest category", "nafar o‘qituvchimiz oliy toifali (jami {n} nafar)", "из {n} наших учителей имеют высшую категорию"),
 "free_b": L("Biypul", "Free", "Bepul", "Бесплатно"),
 "free": L("qabıl hám oqıw; mektep heshqanday tólem almaydı", "admission and study; the school takes no payments", "qabul va o‘qish; maktab hech qanday to‘lov olmaydi", "приём и обучение; школа не берёт платежей"),
 "grad": L("Pitkeriwshilerimiz qay jerde oqıydı", "Where our graduates study", "Bitiruvchilarimiz qayerda o‘qiydi", "Где учатся наши выпускники"),
 "vh": L("Mektebimiz haqqında pikirler", "What people say about our school", "Maktabimiz haqida fikrlar", "Что говорят о нашей школе"),
 "vp": L("Videonı kóriw ushın basıń", "Press to watch the video", "Videoni ko‘rish uchun bosing", "Нажмите, чтобы посмотреть видео"),
 "sh": L("Mektepti óz kózińiz benen kóriń", "Come and see the school", "Maktabni o‘z ko‘zingiz bilan ko‘ring", "Приходите посмотреть школу"),
 "sp": L("Perzentińiz benen keliwden aldın qońıraw qılıń: qolaylı waqıttı kelisip alamız. Mekeme dúyshembi–shembi kúnleri 08:30–17:00 de isleydi.",
         "Call us before you come with your child, and we will agree on a good time. The office is open Monday to Saturday, 08:30–17:00.",
         "Farzandingiz bilan kelishdan oldin qo‘ng‘iroq qiling: qulay vaqtni kelishib olamiz. Idora dushanba–shanba kunlari 08:30–17:00 da ishlaydi.",
         "Позвоните перед тем, как прийти с ребёнком, и мы договоримся об удобном времени. Канцелярия работает с понедельника по субботу, 08:30–17:00."),
 "bh": L("Mektep haqqında kitapsha", "School booklet", "Maktab haqida kitobcha", "Буклет о школе"),
 "bp": L("Oqıw, nátiyjeler, klublar, qabıllaw basqıshları hám baylanıs — 8 bette. Telefonda oqıw, Telegramda jiberiw yamasa basıp shıǵarıw ushın qolaylı.",
         "Studies, results, clubs, admission steps and contacts in 8 pages. Easy to read on a phone, send on Telegram or print.",
         "O‘qish, natijalar, to‘garaklar, qabul bosqichlari va aloqa — 8 betda. Telefonda o‘qish, Telegramda yuborish yoki chop etish uchun qulay.",
         "Учёба, результаты, клубы, шаги приёма и контакты — на 8 страницах. Удобно читать с телефона, отправить в Telegram или распечатать."),
 "bb": L("Kitapshanı júklep alıw", "Download the school booklet", "Kitobchani yuklab olish", "Скачать буклет"),
 "call": L("Qońıraw qılıw", "Call", "Qo‘ng‘iroq qilish", "Позвонить"),
 "map": L("Kartada kóriw", "See on the map", "Xaritada ko‘rish", "Показать на карте"),
 "tour": L("Mektep boylap sayaxat (video)", "Video tour of the school", "Maktab bo‘ylab sayohat (video)", "Видеоэкскурсия по школе"),
}


def why(i, c):
    """c: n, u (graduates, at universities), ins (universities), th, tn (highest category, all teachers), grad (address)"""
    pct = f'{c["u"] / c["n"] * 100:.1f}'.replace(".", "." if i == 1 else ",") + "%"
    rows = [(pct, T["uni"][i].format(u=c["u"], n=c["n"])), (c["ins"], T["ins"][i]), (c["th"], T["tch"][i].format(n=c["tn"])), (T["free_b"][i], T["free"][i])]
    return (f'<section class="card awy" aria-labelledby="awyh"><h2 id="awyh">{T["h"][i]}</h2><ul>'
            + "".join(f'<li><b>{b}</b><span>{s}</span></li>' for b, s in rows) + f'</ul><a class="awy-l" href="{c["grad"]}">{T["grad"][i]} →</a></section>')


def booklet(i):
    """PDFs and covers are made by make_booklet.py (see there); size is read from the file."""
    lg = ("kaa", "en", "uz", "ru")[i]
    mb = f'{os.path.getsize(os.path.join(ROOT, "files", "booklet", f"kegeyli-booklet-{lg}.pdf")) / 1e6:.1f}'.replace(".", "." if i == 1 else ",")
    return (f'<section class="card awy-b"><img src="/files/booklet/cover-{lg}.jpg" width="300" height="425" alt="" loading="lazy"><div><h2>{T["bh"][i]}</h2><p>{T["bp"][i]}</p>'
            f'<a class="btn p" href="/files/booklet/kegeyli-booklet-{lg}.pdf" download>{T["bb"][i]} (PDF, {mb} MB)</a></div></section>')


def visit(i, c):
    """The video is fetched from YouTube only after a press. c: PHONE, PHONE_TXT, MAP, VIDEO, tour"""
    return (booklet(i) + f'<div class="awy-2"><section class="card awy-v"><h2>{T["vh"][i]}</h2><button type="button" data-v="{c["VIDEO"]}" data-t="{T["vh"][i]}">'
            f'<svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg><span>{T["vp"][i]}</span></button></section>'
            f'<section class="card awy-s"><h2>{T["sh"][i]}</h2><p>{T["sp"][i]}</p><div class="btns"><a class="btn p" href="tel:{c["PHONE"]}">{T["call"][i]}: {c["PHONE_TXT"]}</a>'
            f'<a class="btn s" href="{c["MAP"]}" rel="noopener">{T["map"][i]}</a><a class="btn s" href="{c["tour"]}">{T["tour"][i]}</a></div></section></div>' + JS)


JS = ("<script>document.querySelectorAll('.awy-v button').forEach(function(b){b.onclick=function(){var f=document.createElement('iframe');"
      "f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.v+'?autoplay=1';f.title=b.dataset.t;f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';"
      "f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';b.replaceWith(f);f.focus()}})</script>")
