# "School logo" page: every official version of the logo in several sizes, free to download. 4 languages.
# Files are made by make_logo_pack.py (from photos/logo-master.png) into files/logo/.
import os
SUB = "logo/"
L = lambda a, b, c, d: (a, b, c, d)
DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "files", "logo")
NAME = L("Mektep logotipi", "School logo", "Maktab logotipi", "Логотип школы")
DESC = L("Kegeyli rayonı qánigelestirilgen mektebiniń rásmiy logotipi: PNG, JPG hám ICO formatlarında túrli ólshemler hám versiyalar, paydalanıw qaǵıydaları menen.",
         "The official logo of Kegeyli District Specialized School: PNG, JPG and ICO files in several sizes and versions, with simple usage rules.",
         "Kegeyli tumani ixtisoslashtirilgan maktabining rasmiy logotipi: PNG, JPG va ICO formatlarida turli o‘lcham va versiyalar, foydalanish qoidalari bilan.",
         "Официальный логотип Кегейлийской специализированной школы: файлы PNG, JPG и ICO разных размеров и версий с простыми правилами использования.")
NAVY = "#353E81"

T = {
 "kicker": L("Brend fayllar", "Brand files", "Brend fayllar", "Фирменные файлы"),
 "lead": L("Mektebimizdiń logotipin hújjetler, prezentaciyalar, plakatlar, sertifikatlar hám social tarmaqlar ushın biypul júklep alıń. Barlıq fayllar joqarı sapalı hám tayar.",
           "Download our school logo for free for documents, presentations, posters, certificates and social media. Every file is high quality and ready to use.",
           "Maktabimiz logotipini hujjatlar, taqdimotlar, plakatlar, sertifikatlar va ijtimoiy tarmoqlar uchun bepul yuklab oling. Barcha fayllar yuqori sifatli va tayyor.",
           "Скачайте логотип нашей школы бесплатно — для документов, презентаций, плакатов, сертификатов и соцсетей. Все файлы в высоком качестве и готовы к использованию."),
 "all": L("Barlıǵın júklew (ZIP)", "Download everything (ZIP)", "Hammasini yuklab olish (ZIP)", "Скачать всё (ZIP)"),
 "files": L("{n} fayl", "{n} files", "{n} ta fayl", "файлов: {n}"),
 "bg": L("Fonda kóriw:", "Preview on:", "Fonda ko‘rish:", "Показать на фоне:"),
 "bgs": [L("Aq", "White", "Oq", "Белый"), L("Qara", "Dark", "Qora", "Тёмный"), L("Kók", "Navy", "Ko‘k", "Синий"), L("Mólder", "Transparent", "Shaffof", "Прозрачный")],
 "need_h": L("Logotip ne ushın kerek?", "What do you need it for?", "Logotip nima uchun kerak?", "Для чего вам логотип?"),
 "need_p": L("Maqsetińizdi tańlań — sizge eń qolaylı fayldı kórsetemiz.", "Pick your purpose and we'll point you to the best file.",
             "Maqsadingizni tanlang — sizga eng mos faylni ko‘rsatamiz.", "Выберите задачу — мы покажем самый подходящий файл."),
 "vers_h": L("Barlıq versiyalar", "All versions", "Barcha versiyalar", "Все версии"),
 "rules_h": L("Paydalanıw qaǵıydaları", "How to use the logo", "Foydalanish qoidalari", "Как использовать логотип"),
 "do": L("Durıs", "Do", "To‘g‘ri", "Правильно"), "dont": L("Nadurıs", "Don’t", "Noto‘g‘ri", "Неправильно"),
 "space_h": L("Bos orın hám eń kishi ólshem", "Clear space and minimum size", "Bo‘sh joy va eng kichik o‘lcham", "Свободное поле и минимальный размер"),
 "space_p": L("Logotip átirapında onıń eniniń keminde ¼ bólegindey bos orın qaldırıń. Basılǵanda logotip 25 mm den, ekranda 64 px den kishi bolmasın — onnan kishi ólshemlerde dóńgelek jazıwsız belgini paydalanıń.",
              "Leave empty space of at least ¼ of the logo’s width all around it. Don’t print the logo smaller than 25 mm or show it smaller than 64 px on screen — below that, use the mark without the ring text.",
              "Logotip atrofida uning enining kamida ¼ qismicha bo‘sh joy qoldiring. Bosmada logotip 25 mm dan, ekranda 64 px dan kichik bo‘lmasin — undan kichik o‘lchamlarda halqa yozuvisiz belgini ishlating.",
              "Оставляйте вокруг логотипа свободное поле не меньше ¼ его ширины. Не печатайте логотип меньше 25 мм и не показывайте меньше 64 px на экране — для меньших размеров используйте знак без надписи по кругу."),
 "col_h": L("Reńler", "Colours", "Ranglar", "Цвета"),
 "copy": L("Nusqalaw", "Copy", "Nusxalash", "Копировать"), "copied": L("Nusqalandı ✓", "Copied ✓", "Nusxalandi ✓", "Скопировано ✓"),
 "navy": L("Mektep kógi", "School navy", "Maktab ko‘ki", "Школьный синий"), "white": L("Aq", "White", "Oq", "Белый"),
 "terms": L("Logotip mektep penen baylanıslı islerde (oqıwshılar, ata-analar, sheriklerimiz hám baspasóz) erkin paydalanıladı. Basqa maqsetler ushın aldın mektep penen baylanısıń.",
            "Students, parents, partners and the press may use the logo freely for anything about the school. For any other use, please ask the school first.",
            "Logotipdan maktab bilan bog‘liq ishlarda (o‘quvchilar, ota-onalar, hamkorlarimiz va matbuot) erkin foydalanish mumkin. Boshqa maqsadlar uchun avval maktab bilan bog‘laning.",
            "Ученики, родители, партнёры и пресса могут свободно использовать логотип во всём, что связано со школой. Для других целей сначала свяжитесь со школой."),
 "ask": L("Basqa ólshem yamasa format kerek pe?", "Need another size or format?", "Boshqa o‘lcham yoki format kerakmi?", "Нужен другой размер или формат?"),
}

# purpose chips → version id
NEEDS = [
 ("doc", L("Word, qaǵaz hújjet", "Word or printed document", "Word, qog‘oz hujjat", "Word, печатный документ"), "whitebg"),
 ("web", L("Sayt, prezentaciya", "Website or slides", "Sayt, taqdimot", "Сайт, презентация"), "color"),
 ("dark", L("Qara fon yamasa súwret", "Dark background or photo", "Qora fon yoki surat", "Тёмный фон или фото"), "white"),
 ("stamp", L("Mór, faks, aq-qara basıw", "Stamp, fax, black & white print", "Muhr, faks, oq-qora bosma", "Печать, факс, ч/б печать"), "black"),
 ("social", L("Telegram, Instagram avatar", "Telegram / Instagram picture", "Telegram, Instagram avatar", "Аватар Telegram, Instagram"), "avatar"),
 ("small", L("Kishi ikonka", "Small icon", "Kichik ikonka", "Маленькая иконка"), "mark"),
 ("banner", L("Atı menen banner", "Banner with the name", "Nomi bilan banner", "Баннер с названием"), "lockup"),
]

# (id, title, text, preview file, preview background, [(file, label)])
VERSIONS = [
 ("color", L("Tolıq reńli", "Full colour", "To‘liq rangli", "Полноцветный"),
  L("Tiykarǵı versiya. Dóńgelek sırtı mólder — hár qanday fonda taza kórinedi.", "The main version. Transparent outside the circle, so it sits cleanly on any background.",
    "Asosiy versiya. Doira tashqarisi shaffof — har qanday fonda toza ko‘rinadi.", "Основная версия. Вокруг круга прозрачный фон — смотрится чисто на любом фоне."),
  "kegeyli-logo-512.png", "chk", [("kegeyli-logo-2048.png", "2048 px"), ("kegeyli-logo-1024.png", "1024 px"), ("kegeyli-logo-512.png", "512 px"), ("kegeyli-logo-256.png", "256 px"), ("kegeyli-logo-128.png", "128 px")]),
 ("whitebg", L("Aq fonda (JPG)", "On white (JPG)", "Oq fonda (JPG)", "На белом (JPG)"),
  L("Word, Excel hám basıw ushın eń ápiwayı fayl.", "The simplest file for Word, Excel and printing.", "Word, Excel va bosma uchun eng oddiy fayl.", "Самый простой файл для Word, Excel и печати."),
  "kegeyli-logo-512.png", "w", [("kegeyli-logo-white-bg-2048.jpg", "2048 px"), ("kegeyli-logo-white-bg-1024.jpg", "1024 px")]),
 ("navy", L("Bir reńli, kók", "One colour, navy", "Bir rangli, ko‘k", "Одноцветный, синий"),
  L("Aq bólekleri mólder. Ashıq fonlar hám reńli fonlar ushın.", "White parts are see-through. For light and coloured backgrounds.", "Oq qismlari shaffof. Och va rangli fonlar uchun.", "Белые части прозрачные. Для светлых и цветных фонов."),
  "kegeyli-logo-navy-512.png", "lt", [("kegeyli-logo-navy-1024.png", "1024 px"), ("kegeyli-logo-navy-512.png", "512 px")]),
 ("black", L("Bir reńli, qara", "One colour, black", "Bir rangli, qora", "Одноцветный, чёрный"),
  L("Mór, faks, gazeta hám aq-qara printer ushın.", "For stamps, fax, newspapers and black-and-white printers.", "Muhr, faks, gazeta va oq-qora printer uchun.", "Для печатей, факса, газет и чёрно-белых принтеров."),
  "kegeyli-logo-black-512.png", "lt", [("kegeyli-logo-black-1024.png", "1024 px"), ("kegeyli-logo-black-512.png", "512 px")]),
 ("white", L("Aq (qara fon ushın)", "White (for dark backgrounds)", "Oq (qora fon uchun)", "Белый (для тёмного фона)"),
  L("Qara fonlar, súwretler hám videolar ústine.", "On dark backgrounds, photos and videos.", "Qora fonlar, suratlar va videolar ustiga.", "На тёмный фон, фото и видео."),
  "kegeyli-logo-white-512.png", "dk", [("kegeyli-logo-white-1024.png", "1024 px"), ("kegeyli-logo-white-512.png", "512 px")]),
 ("mark", L("Belgi (jazıwsız)", "Mark (no ring text)", "Belgi (yozuvsiz)", "Знак (без надписи)"),
  L("Ortadaǵı emblema ǵana. Kishi ólshemler, ikonkalar hám suw belgileri ushın.", "Just the central emblem. For small sizes, icons and watermarks.", "Faqat markaziy emblema. Kichik o‘lchamlar, ikonkalar va suv belgilari uchun.", "Только центральная эмблема. Для маленьких размеров, иконок и водяных знаков."),
  "kegeyli-mark-512.png", "lt", [("kegeyli-mark-1024.png", "1024 px"), ("kegeyli-mark-512.png", "512 px"), ("kegeyli-mark-256.png", "256 px"), ("kegeyli-mark-white-1024.png", L("aq, 1024 px", "white, 1024 px", "oq, 1024 px", "белый, 1024 px"))]),
 ("avatar", L("Avatar hám ikonkalar", "Avatar and icons", "Avatar va ikonkalar", "Аватар и иконки"),
  L("Social tarmaq profili ushın (dóńgelek kesiwge tayar), telefon ikonkası hám sayt favikonı.", "For social media profiles (safe for round crops), phone home-screen icons and website favicons.",
    "Ijtimoiy tarmoq profili uchun (doira qirqimga tayyor), telefon ikonkasi va sayt favikoni.", "Для профилей в соцсетях (подходит под круглую обрезку), иконки на телефоне и фавикона сайта."),
  "kegeyli-app-icon-180.png", "w", [("kegeyli-avatar-1080.jpg", L("avatar 1080 px", "avatar 1080 px", "avatar 1080 px", "аватар 1080 px")), ("kegeyli-app-icon-180.png", L("ikonka 180 px", "icon 180 px", "ikonka 180 px", "иконка 180 px")), ("kegeyli-favicon.ico", "favicon .ico")]),
 ("lockup", L("Atı menen (gorizontal)", "With the name (horizontal)", "Nomi bilan (gorizontal)", "С названием (горизонтальный)"),
  L("Logotip hám mektep atı. Blanklar, bannerler hám sayt ushın.", "Logo plus the school name. For letterheads, banners and websites.", "Logotip va maktab nomi. Blankalar, bannerlar va sayt uchun.", "Логотип и название школы. Для бланков, баннеров и сайтов."),
  "kegeyli-lockup-light.png", "w", [("kegeyli-lockup-light.png", L("ashıq", "light", "och", "светлый")), ("kegeyli-lockup-dark.png", L("qara", "dark", "qora", "тёмный"))]),
]

DOS = [L("Tolıq reńli versiyanı aq yamasa ashıq fonda", "Full colour on white or light backgrounds", "To‘liq rangli versiyani oq yoki och fonda", "Полноцветный — на белом или светлом фоне"),
       L("Aq versiyanı qara fon yamasa súwrette", "White version on dark backgrounds or photos", "Oq versiyani qora fon yoki suratda", "Белая версия — на тёмном фоне или фото")]
DONTS = [("stretch", L("Sozbań yamasa qısıqlamań", "Don’t stretch or squash it", "Cho‘zmang yoki siqmang", "Не растягивайте и не сжимайте")),
         ("rotate", L("Burmań", "Don’t rotate it", "Burmang", "Не поворачивайте")),
         ("recolor", L("Reńin ózgertpeń", "Don’t change its colours", "Rangini o‘zgartirmang", "Не меняйте цвета")),
         ("shadow", L("Kóleńke hám effekt qospań", "Don’t add shadows or effects", "Soya va effekt qo‘shmang", "Не добавляйте тени и эффекты")),
         ("busy", L("Ala-qula súwret ústine qoymań", "Don’t place it on busy pictures", "Ola-chalpoq surat ustiga qo‘ymang", "Не ставьте на пёстрые изображения")),
         ("crop", L("Kesip almań", "Don’t crop it", "Kesib olmang", "Не обрезайте"))]

I_DL = '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>'
I_OK = '<path d="M5 12l5 5 9-10"/>'
I_NO = '<path d="M6 6l12 12M18 6L6 18"/>'


def _kb(f):
    try:
        b = os.path.getsize(os.path.join(DIR, f))
    except OSError:
        return ""
    return f"{b / 1048576:.1f} MB" if b >= 1048576 else f"{max(1, round(b / 1024))} KB"


def _ext(f):
    return f.rsplit(".", 1)[1].upper()


def body(i, root, svg, email, tg):
    up = f"{root}files/logo/"
    t = lambda k: T[k][i]
    lab = lambda x: x if isinstance(x, str) else x[i]
    nfiles = sum(len(v[5]) for v in VERSIONS)
    bgs = "".join(f'<button type="button" class="lgbg{" on" if k == 0 else ""}" data-bg="{c}" aria-pressed="{"true" if k == 0 else "false"}"><span class="lgsw lgsw-{c}"></span>{n[i]}</button>'
                  for k, (c, n) in enumerate(zip(("w", "dk", "nv", "chk"), T["bgs"])))
    hero = (f'<section class="lghero"><div class="lgstage lgst-w" id="lgstage"><img src="{up}kegeyli-logo-1024.png" alt="{NAME[i]}" width="360" height="360" fetchpriority="high"></div>'
            f'<div class="lgintro"><small class="lgkick">{t("kicker")}</small><p class="lglead">{t("lead")}</p>'
            f'<p class="lgcta"><a class="btn p" href="{up}kegeyli-logo-pack.zip" download>{svg(I_DL, 18)} {t("all")}</a><span>{T["files"][i].format(n=nfiles)} · {_kb("kegeyli-logo-pack.zip")}</span></p>'
            f'<div class="lgbgs" role="group" aria-label="{t("bg")}"><small>{t("bg")}</small>{bgs}</div></div></section>')
    needs = "".join(f'<button type="button" class="chip lgneed" data-v="{v}">{n[i]}</button>' for k, n, v in NEEDS)
    need = f'<section class="lgsec"><h2>{t("need_h")}</h2><p class="lgsub">{t("need_p")}</p><div class="lgneeds">{needs}</div></section>'
    cards = ""
    for vid, title, txt, prev, bg, files in VERSIONS:
        btns = "".join(f'<a class="lgdl" href="{up}{f}" download><b>{lab(l)}</b><small>{_ext(f)} · {_kb(f)}</small>{svg(I_DL, 16)}</a>' for f, l in files)
        wide = " lgwide" if vid == "lockup" else ""
        cards += (f'<article class="lgcard{wide}" id="v-{vid}"><div class="lgprev lgst-{bg}"><img src="{up}{prev}" alt="{title[i]}"{' width="2400" height="640"' if vid == "lockup" else ' width="512" height="512"'} loading="lazy"></div>'
                  f'<div class="lgbody"><h3>{title[i]}</h3><p>{txt[i]}</p><div class="lgdls">{btns}</div></div></article>')
    vers = f'<section class="lgsec"><h2>{t("vers_h")}</h2><div class="lggrid">{cards}</div></section>'
    small = f'{up}kegeyli-logo-256.png'
    dos = "".join(f'<figure class="lgrule ok"><div class="lgrp lgst-{"w" if k == 0 else "dk"}"><img src="{up}{"kegeyli-logo-256.png" if k == 0 else "kegeyli-logo-white-512.png"}" alt="" loading="lazy"></div><figcaption>{svg(I_OK, 16)} {d[i]}</figcaption></figure>' for k, d in enumerate(DOS))
    donts = "".join(f'<figure class="lgrule no"><div class="lgrp lgst-w lgx-{k}"><img src="{small}" alt="" loading="lazy"></div><figcaption>{svg(I_NO, 16)} {d[i]}</figcaption></figure>' for k, d in DONTS)
    rules = f'<section class="lgsec"><h2>{t("rules_h")}</h2><div class="lgrules">{dos}{donts}</div></section>'
    space = (f'<section class="lgsec lgtwo"><div><h2>{t("space_h")}</h2><p>{t("space_p")}</p></div>'
             f'<div class="lgspace"><div class="lgsbox"><img src="{small}" alt="" loading="lazy"><span class="lgsx t">¼</span><span class="lgsx r">¼</span><span class="lgsx b">¼</span><span class="lgsx l">¼</span></div>'
             f'<div class="lgmin"><img src="{small}" alt="" width="64" height="64" loading="lazy"><small>64 px · 25 mm</small><img src="{up}kegeyli-mark-256.png" alt="" width="32" height="32" loading="lazy"><small>&lt; 64 px</small></div></div></section>')
    cols = "".join(f'<button type="button" class="lgcol" data-hex="{h}" data-ok="{t("copied")}"><span style="background:{h}"></span><b>{n}</b><code>{h}</code><small>{rgb}</small></button>'
                   for h, n, rgb in ((NAVY, t("navy"), "RGB 53 62 129"), ("#FFFFFF", t("white"), "RGB 255 255 255")))
    colours = f'<section class="lgsec"><h2>{t("col_h")}</h2><div class="lgcols">{cols}</div></section>'
    foot = (f'<section class="lgsec lgterms"><p>{t("terms")}</p><p><b>{t("ask")}</b> <a href="mailto:{email}">{email}</a> · <a href="{tg}" rel="noopener" target="_blank">Telegram</a></p></section>')
    js = ("<script>(function(){var st=document.getElementById('lgstage');document.querySelectorAll('.lgbg').forEach(function(b){b.onclick=function(){document.querySelectorAll('.lgbg').forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b)});"
          "st.className='lgstage lgst-'+b.dataset.bg}});"
          "document.querySelectorAll('.lgneed').forEach(function(b){b.onclick=function(){document.querySelectorAll('.lgneed').forEach(function(x){x.classList.toggle('on',x===b)});var c=document.getElementById('v-'+b.dataset.v);if(!c)return;"
          "document.querySelectorAll('.lgcard').forEach(function(x){x.classList.toggle('hl',x===c)});c.scrollIntoView({behavior:'smooth',block:'center'})}});"
          "document.querySelectorAll('.lgcol').forEach(function(c){c.onclick=function(){var h=c.dataset.hex,o=c.querySelector('code');(navigator.clipboard?navigator.clipboard.writeText(h):Promise.reject()).then(function(){o.textContent=c.dataset.ok;setTimeout(function(){o.textContent=h},1500)},function(){})}})})();</script>")
    return f'<div class="lgpage">{hero}{need}{vers}{rules}{space}{colours}{foot}</div>{js}'


CSS = """
.lgpage{display:grid;gap:34px}
.lghero{display:grid;grid-template-columns:minmax(0,380px) minmax(0,1fr);gap:40px;align-items:center}
.lgstage{aspect-ratio:1;border-radius:28px;display:grid;place-items:center;border:1px solid var(--line);transition:background .3s}
.lgstage img{width:72%;height:auto;filter:drop-shadow(0 10px 30px rgba(20,25,70,.18))}
.lgst-w{background:#fff}.lgst-lt{background:#f1f3f9}.lgst-dk{background:#161b40}.lgst-nv{background:#353E81}
.lgst-chk{background:#fff;background-image:linear-gradient(45deg,#e6e8ef 25%,transparent 25%,transparent 75%,#e6e8ef 75%),linear-gradient(45deg,#e6e8ef 25%,transparent 25%,transparent 75%,#e6e8ef 75%);background-size:22px 22px;background-position:0 0,11px 11px}
.lgkick{display:inline-block;font-size:12px;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:#353E81;background:color-mix(in srgb,#353E81 12%,transparent);padding:5px 12px;border-radius:999px}
.lgintro .lglead{color:var(--soft);font-size:17px;line-height:1.6;margin:14px 0 0}
.lgcta{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin:20px 0}.lgcta .btn.p{background:#353E81}.lgcta span{font-size:14px;color:var(--soft)}
.lgbgs{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.lgbgs small{font-weight:700;color:var(--soft);margin-right:4px}
.lgbg{display:inline-flex;align-items:center;gap:8px;min-height:40px;padding:0 14px 0 8px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:600 14px Inter,sans-serif;cursor:pointer}
.lgbg.on{border-color:#353E81;box-shadow:0 0 0 2px color-mix(in srgb,#353E81 30%,transparent)}
.lgsw{width:24px;height:24px;border-radius:50%;border:1px solid #c9cede}.lgsw-w{background:#fff}.lgsw-dk{background:#161b40}.lgsw-nv{background:#353E81}.lgsw-chk{background:conic-gradient(#e2e5ee 25%,#fff 0 50%,#e2e5ee 0 75%,#fff 0);background-size:12px 12px}
.lgsec h2{margin:0 0 8px}.lgsub{color:var(--soft);margin:0 0 14px}
.lgneeds{display:flex;flex-wrap:wrap;gap:10px}.lgneed.on{background:#353E81;color:#fff;border-color:#353E81}
.lggrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px}
.lgcard{background:var(--card);border:1px solid var(--line);border-radius:20px;overflow:hidden;display:flex;flex-direction:column;transition:box-shadow .3s,transform .3s}
.lgcard.hl{box-shadow:0 0 0 3px #353E81,0 14px 34px rgba(30,40,110,.2);transform:translateY(-3px)}
.lgwide{grid-column:1/-1}.lgwide .lgprev{aspect-ratio:auto;height:200px;overflow:hidden;padding:16px}.lgwide .lgprev img{display:block;width:auto;height:auto;max-width:min(100%,600px);max-height:160px;object-fit:contain}
.lgprev{aspect-ratio:16/11;display:grid;place-items:center;border-bottom:1px solid var(--line);overflow:hidden}.lgprev img{width:52%;height:auto}
.lgbody{padding:16px 18px 18px;display:flex;flex-direction:column;gap:8px;flex:1}.lgbody h3{margin:0;font-size:18px}.lgbody p{margin:0;color:var(--soft);font-size:14px;line-height:1.5}
.lgdls{display:grid;gap:8px;margin-top:auto;padding-top:6px}
.lgdl{display:grid;grid-template-columns:1fr auto 18px;align-items:center;gap:10px;padding:9px 12px;border-radius:12px;border:1px solid var(--line);text-decoration:none;color:var(--ink);background:color-mix(in srgb,#353E81 4%,transparent)}
.lgdl:hover{border-color:#353E81;background:color-mix(in srgb,#353E81 10%,transparent)}.lgdl b{font-size:14px}.lgdl small{color:var(--soft);font-size:12px}.lgdl svg{color:#353E81}
.lgrules{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:14px}
.lgrule{margin:0;border:1px solid var(--line);border-radius:16px;overflow:hidden;background:var(--card)}
.lgrp{height:130px;display:grid;place-items:center;overflow:hidden;position:relative}.lgrp img{width:84px;height:84px}
.lgrule figcaption{display:flex;gap:6px;align-items:flex-start;padding:10px 12px;font-size:13px;font-weight:600;line-height:1.35}
.lgrule.ok figcaption svg{color:#15803d;flex:none;margin-top:1px}.lgrule.no figcaption svg{color:#b91c1c;flex:none;margin-top:1px}
.lgrule.ok{border-top:4px solid #15803d}.lgrule.no{border-top:4px solid #b91c1c}
.lgx-stretch img{transform:scaleX(1.45)}.lgx-rotate img{transform:rotate(-90deg)}.lgx-recolor img{filter:hue-rotate(150deg) saturate(2.2)}.lgx-shadow img{filter:drop-shadow(6px 8px 3px rgba(0,0,0,.55)) blur(.4px)}
.lgx-busy{background:repeating-linear-gradient(45deg,#f59e0b 0 14px,#10b981 14px 28px,#ec4899 28px 42px)!important}.lgx-crop img{width:150px;height:150px;margin:0 0 -70px -70px}
.lgtwo{display:grid;grid-template-columns:1.1fr 1fr;gap:24px;align-items:center}.lgtwo p{color:var(--soft);line-height:1.6}
.lgspace{display:flex;gap:22px;align-items:center;justify-content:center;flex-wrap:wrap}
.lgsbox{position:relative;padding:34px;border:2px dashed #8a92c6;border-radius:6px;background:#fff}.lgsbox img{width:136px;height:136px;display:block;outline:1px solid #c7cce6}
.lgsx{position:absolute;font:700 12px Inter,sans-serif;color:#353E81}.lgsx.t{top:8px;left:50%;transform:translateX(-50%)}.lgsx.b{bottom:8px;left:50%;transform:translateX(-50%)}.lgsx.l{left:10px;top:50%;transform:translateY(-50%)}.lgsx.r{right:10px;top:50%;transform:translateY(-50%)}
.lgmin{display:grid;grid-template-columns:auto auto;gap:8px 10px;align-items:center}.lgmin small{color:var(--soft);font-weight:600}
.lgcols{display:flex;gap:14px;flex-wrap:wrap}
.lgcol{display:grid;grid-template-columns:52px auto;grid-template-rows:auto auto auto;column-gap:14px;align-items:center;text-align:left;padding:12px 18px 12px 12px;border-radius:16px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer;font:inherit}
.lgcol span{grid-row:1/4;width:52px;height:52px;border-radius:12px;border:1px solid #c9cede}.lgcol code{font-size:14px}.lgcol small{color:var(--soft);font-size:12px}
.lgterms{background:color-mix(in srgb,#353E81 7%,transparent);border-radius:18px;padding:18px 20px}.lgterms p{margin:4px 0;color:var(--soft)}.lgterms a{color:#353E81;font-weight:700}
@media (prefers-color-scheme:dark){.lgterms a,.lgkick,.lgdl svg,.lgsx{color:#aab3f0}.lgkick{background:rgba(170,179,240,.14)}}
@media (max-width:820px){.lghero,.lgtwo{grid-template-columns:1fr}.lgstage{max-width:420px;width:100%;margin:0 auto}}
"""
