# Featured leadership card + certificate wall (Alimbek Jumamuratov).
# Certificate images are redacted copies: ID numbers, personal codes, birth date and QR codes are covered.
import html as _html

def _svg(d, s=20, w=2):
    return (f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>')

I = {
 "cap": '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c0 1.5 3 3 6 3s6-1.5 6-3v-5"/><path d="M22 9v6"/>',
 "star": '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
 "lang": '<path d="M4 5h9M8.5 3v2M6 5c0 4 3 7 6 8M11 5c-1 4-4 7-7 8"/><path d="M13 21l4-9 4 9M14.5 18h5"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
 "award": '<circle cx="12" cy="9" r="6"/><path d="M8.5 13.5L7 21l5-3 5 3-1.5-7.5"/>',
 "people": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.5-3.5 3.3-6 6.5-6s6 2.5 6.5 6"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14c2 .7 3.3 3 3.5 6"/>',
 "code": '<path d="M8 8l-5 4 5 4M16 8l5 4-5 4M14 4l-4 16"/>',
 "web": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M7 6.5h.01M10 6.5h.01"/>',
 "school": '<path d="M3 21h18M5 21V10l7-5 7 5v11"/><path d="M10 21v-5h4v5"/>',
 "shield": '<path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
 "zoom": '<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5M11 8v6M8 11h6"/>',
}

T = {
 "creds": ("Kvalifikaciya hám sertifikatlar", "Qualifications & certificates", "Malaka va sertifikatlar", "Квалификация и сертификаты"),
 "wall": ("Sertifikatlar", "Certificates", "Sertifikatlar", "Сертификаты"),
 "tap": ("Úlkeytiw ushın basıń", "Tap to enlarge", "Kattalashtirish uchun bosing", "Нажмите, чтобы увеличить"),
 "priv": ("Jeke kodlar, nomerler hám tuwılǵan sáne jasırılǵan.", "Personal codes, numbers and birth date are hidden.",
          "Shaxsiy kodlar, raqamlar va tug‘ilgan sana yashirilgan.", "Личные коды, номера и дата рождения скрыты."),
 "since": ("Mektepte 2023-jıldan", "At the school since 2023", "Maktabda 2023-yildan", "В школе с 2023 года"),
 "priv_t": ("Tek jeke identifikaciya kodı (JShShIR) jasırılǵan.", "Only the personal ID code (PINFL) is hidden.", "Faqat shaxsiy identifikatsiya kodi (JShShIR) yashirilgan.", "Скрыт только личный идентификационный код (ПИНФЛ)."),
 "close": ("Jabıw", "Close", "Yopish", "Закрыть"),
}

# (icon, colour, title x4, detail x4, year, image or None)
_S = lambda s: (s, s, s, s)
CREDS = {
 "Alimbek Jumamuratov": dict(
  chips=[("star", "#d4a017", ("Joqarı kategoriya", "Highest category", "Oliy toifa", "Высшая категория")), ("lang", "#d6452f", _S("IELTS 7.0 · C1")), ("lang", "#0e7490", _S("Multilevel C1")),
         ("globe", "#1f5fbf", ("UK másláhátshi", "UK counsellor", "UK maslahatchi", "Консультант UK")), ("award", "#7c3aed", _S("THE Accredited")),
         ("shield", "#23085a", ("IELTS dizimge alıw agenti", "IELTS registration agent", "IELTS ro‘yxatga olish agenti", "Агент регистрации IELTS"))],
  items=[
   ("star", "#d4a017", ("Joqarı kategoriya — Oliy toifa", "Highest category — Oliy toifa", "Oliy toifa", "Высшая категория — Oliy toifa"),
    ("Inglis tili muǵallimi · attestaciya 88 ball · 2030-jılǵa shekem", "English teacher · attestation 88 points · valid to 2030",
     "Ingliz tili o‘qituvchisi · attestatsiya 88 ball · 2030-yilgacha", "Учитель английского · аттестация 88 баллов · до 2030"), "2025", "certs/alimbek-attestation-2025"),
   ("lang", "#d6452f", _S("IELTS Academic 7.0 · C1"),
    ("Listening 9.0 · British Council", "Listening 9.0 · British Council", "Listening 9.0 · British Council", "Listening 9.0 · British Council"), "2025", "certs/alimbek-ielts-2025"),
   ("lang", "#0e7490", ("CEFR Multilevel: inglis tili C1", "CEFR Multilevel: English C1", "CEFR Multilevel: ingliz tili C1", "CEFR Multilevel: английский C1"),
    ("Ulıwma 65 · L 69 · R 66 · W 63 · S 60 · 2026-jıl iyunge shekem", "Overall 65 · L 69 · R 66 · W 63 · S 60 · valid to June 2026",
     "Umumiy 65 · L 69 · R 66 · W 63 · S 60 · 2026-yil iyungacha", "Общий 65 · L 69 · R 66 · W 63 · S 60 · до июня 2026"), "2024", "certs/alimbek-multilevel-c1-2024"),
   ("lang", "#0e7490", ("CEFR Multilevel: inglis tili C1", "CEFR Multilevel: English C1", "CEFR Multilevel: ingliz tili C1", "CEFR Multilevel: английский C1"),
    ("Ulıwma 67 · L 69 · R 70 · W 65 · S 65 · 2024-jıl mayǵa shekem", "Overall 67 · L 69 · R 70 · W 65 · S 65 · valid to May 2024",
     "Umumiy 67 · L 69 · R 70 · W 65 · S 65 · 2024-yil maygacha", "Общий 67 · L 69 · R 70 · W 65 · S 65 · до мая 2024"), "2022", "certs/alimbek-multilevel-c1-2022"),
   ("globe", "#1f5fbf", ("British Council: UK boyınsha másláhátshi", "British Council certified UK counsellor", "British Council: UK bo‘yicha maslahatchi", "British Council: консультант по Великобритании"),
    ("UK agent hám másláhátshi treningi · 2026–2028", "UK agent & counsellor training · 2026–2028", "UK agent va maslahatchi treningi · 2026–2028", "Тренинг агентов и консультантов UK · 2026–2028"),
    "2026", "gallery/events/british-council-counsellor-2026"),
   ("award", "#7c3aed", _S("THE Accredited Counsellor"),
    _S("Times Higher Education · 2025–26"), "2025", "gallery/events/the-counsellor-2025-26-alimbek"),
   ("people", "#0f8f7a", ("Mektep másláhátshileri ushın kurs", "School counsellor training", "Maktab maslahatchilari kursi", "Курс для школьных консультантов"),
    ("Qánigelestirilgen bilim beriw mákemeleri agentligi · 26–30 may", "Agency for Specialized Educational Institutions · 26–30 May",
     "Ixtisoslashtirilgan ta’lim muassasalari agentligi · 26–30-may", "Агентство специализированных учреждений · 26–30 мая"), "2025", "certs/alimbek-agency-counselor-2025"),
   ("cap", "#0b7a8f", ("Nókis mámleketlik pedagogikalıq institutı", "Nukus State Pedagogical Institute", "Nukus davlat pedagogika instituti", "Нукусский государственный педагогический институт"),
    ("Joqarı bilim", "Higher education", "Oliy ma’lumot", "Высшее образование"), "2022", None),
   ("code", "#2a7fd1", ("Udacity: Front-End Development", "Udacity: Front-End Development", "Udacity: Front-End Development", "Udacity: Front-End Development"),
    _S("One Million Uzbek Coders"), "2023", "certs/alimbek-udacity-frontend-2023"),
   ("web", "#2f8f5b", ("kegeyliqm.uz saytınıń administratorı", "Administrator of kegeyliqm.uz", "kegeyliqm.uz sayti administratori", "Администратор сайта kegeyliqm.uz"),
    ("Domen dizimge alınǵan: dekabr 2024", "Domain registered December 2024", "Domen ro‘yxatdan o‘tgan: 2024-yil dekabr", "Домен зарегистрирован в декабре 2024"), "2024", "certs/kegeyliqm-domain-2024"),
  ]),
 "Feruza Nizamatdinova": dict(agent=False, priv=("Hújjetler túp nusqadan alınǵan, tek kesip alınıp, anıqlıǵı jaqsılanǵan.", "Photographed from the originals; only cropped and sharpened.",
                                                  "Hujjatlar asl nusxadan olingan, faqat kesilib, aniqligi oshirilgan.", "Сняты с оригиналов; только обрезаны и улучшена чёткость."),
  chips=[("award", "#1f5fbf", ("Malaka asırıw · 32 saat", "Professional development · 32 h", "Malaka oshirish · 32 soat", "Повышение квалификации · 32 ч")),
         ("cap", "#a3202c", ("Basshı mektebi · 2026", "School of Leadership · 2026", "Rahbar maktabi · 2026", "Школа руководителя · 2026")),
         ("globe", "#0b7a8f", ("TMD bilimlendiriw intensivi", "CIS Educational Intensive", "MDH ta’lim intensivi", "Образовательный интенсив СНГ"))],
  items=[
   ("award", "#1f5fbf", ("Malaka asırıw haqqında gúwalıq", "Certificate of professional development", "Malaka oshirish to‘g‘risida guvohnoma", "Удостоверение о повышении квалификации"),
    ("«Basshı mektebi: bilim beriw shólkemin rawajlandırıwdı basqarıwdıń zamanagóy ámeliyatları» · 32 akademiyalıq saat · 16.11–04.12.2026",
     "“School of Leadership: modern practices in managing the development of an educational organisation” · 32 academic hours · 16 Nov – 4 Dec 2026",
     "«Rahbar maktabi: ta’lim tashkiloti rivojlanishini boshqarishning zamonaviy amaliyotlari» · 32 akademik soat · 16.11–04.12.2026",
     "«Школа руководителя: современные практики управления развитием образовательной организации» · 32 академических часа · 16.11–04.12.2026"),
    "2026", "certs/nizamatdinova-intensiv-udostoverenie-2026"),
   ("cap", "#a3202c", ("Bilimlendiriw intensivine qatnasıw sertifikatı", "Certificate of participation: Educational Intensive", "Ta’lim intensivida ishtirok sertifikati", "Сертификат участника образовательного интенсива"),
    ("Ózbekstan bilim beriw shólkemleriniń basshıları hám orınbasarları ushın · Tashkent, 4-dekabr 2026", "For heads of educational organisations of Uzbekistan and their deputies · Tashkent, 4 December 2026",
     "O‘zbekiston ta’lim tashkilotlari rahbarlari va o‘rinbosarlari uchun · Toshkent, 4-dekabr 2026", "Для руководителей образовательных организаций Узбекистана и их заместителей · Ташкент, 4 декабря 2026"),
    "2026", "certs/nizamatdinova-intensiv-sertifikat-2026"),
  ]),
}

# Teacher profiles (keyed by the teacher's page slug): same credential tiles + certificate wall, no IELTS agent block.
TCREDS = {
 "jarilqasinov-aynazar": dict(
  chips=[("star", "#d4a017", ("Joqarı kategoriya", "Highest category", "Oliy toifa", "Высшая категория")), ("award", "#15803d", ("70% ústeme", "70% bonus", "70% ustama", "Надбавка 70%")), ("award", "#d6452f", ("Milliy sertifikat A+", "National certificate A+", "Milliy sertifikat A+", "Нац. сертификат A+")),
         ("cap", "#0b7a8f", ("Magistr · tariyx", "Master’s · History", "Magistr · tarix", "Магистр · история")),
         ("lang", "#0e7490", ("Inglis hám túrk tilleri", "English and Turkish", "Ingliz va turk tillari", "Английский и турецкий"))],
  items=[
   ("star", "#d4a017", ("Joqarı kategoriya — Oliy toifa", "Highest category — Oliy toifa", "Oliy toifa", "Высшая категория — Oliy toifa"),
    ("Tariyx muǵallimi · attestaciya 90 ball (72 + 18) · 2031-jılǵa shekem", "History teacher · attestation 90 points (72 + 18) · valid to 2031",
     "Tarix o‘qituvchisi · attestatsiya 90 ball (72 + 18) · 2031-yilgacha", "Учитель истории · аттестация 90 баллов (72 + 18) · до 2031"), "2026", "certs/jarilqasinov-attestation-2026"),
   ("award", "#15803d", ("70% ústeme haqıǵa ılayıq dep tabılǵan", "Qualified for the 70% salary bonus", "70% ustama olishga loyiq deb topilgan", "Признан достойным надбавки 70%"),
    ("Attestaciya nátiyjesi boyınsha (Oliy toifa, 90 ball) · 2028-jılǵa shekem", "Based on attestation (Oliy toifa, 90 points) · valid to 2028", "Attestatsiya natijasi bo‘yicha (Oliy toifa, 90 ball) · 2028-yilgacha", "По итогам аттестации (высшая категория, 90 баллов) · до 2028"), "2026", "certs/jarilqasinov-ustama-70-2026"),
   ("award", "#d6452f", ("Milliy sertifikat A+: tariyx", "National certificate A+: History", "Milliy sertifikat A+: tarix", "Национальный сертификат A+: история"),
    ("72,05 ball · 100% · 2028-jıl iyunge shekem", "72.05 points · 100% · valid to June 2028", "72,05 ball · 100% · 2028-yil iyungacha", "72,05 балла · 100% · до июня 2028"), "2025", "certs/jarilqasinov-national-history-2025"),
   ("cap", "#7c3aed", ("Magistr: tariyx — Qaraqalpaq mámleketlik universiteti", "Master’s in History — Karakalpak State University", "Magistr: tarix — Qoraqalpoq davlat universiteti", "Магистр: история — Каракалпакский госуниверситет"),
    ("Tariyxshı (izertlewshi-pedagog)", "Historian (researcher-teacher)", "Tarixchi (tadqiqotchi-pedagog)", "Историк (исследователь-педагог)"), "2026", "certs/jarilqasinov-master-2026"),
   ("cap", "#0b7a8f", ("Bakalavr: tariyx — Qaraqalpaq mámleketlik universiteti", "Bachelor’s in History — Karakalpak State University", "Bakalavr: tarix — Qoraqalpoq davlat universiteti", "Бакалавр: история — Каракалпакский госуниверситет"),
    ("Tariyxshı-pedagog", "Historian-pedagogue", "Tarixchi-pedagog", "Историк-педагог"), "2024", "certs/jarilqasinov-bachelor-2024"),
   ("lang", "#0e7490", ("Shet tilleri", "Foreign languages", "Chet tillari", "Иностранные языки"),
    ("Inglis hám túrk tilleri", "English and Turkish", "Ingliz va turk tillari", "Английский и турецкий"), "", None),
  ]),
}

def tsection(sl, i, up):
    """Credential block for a teacher profile page (see TCREDS)."""
    if sl not in TCREDS:
        return ""
    CREDS["_t_" + sl] = TCREDS[sl]
    tiles = "".join(_tile(it, i, up) for it in TCREDS[sl]["items"])
    return (f'<section class="card lfprof" id="tp-creds"><h3>{_svg(I["shield"], 20)} {T["creds"][i]}</h3>{chips("_t_" + sl, i)}'
            f'<ul class="lfgrid">{tiles}</ul>{wall("_t_" + sl, i, up)}</section>{lb(i)}')

def has(la):
    return la in CREDS

def _tile(it, i, up):
    ic, col, t, d, y, img = it
    return (f'<li style="--ac:{col}"><span class="lfi">{_svg(I[ic], 20)}</span><div><b>{_html.escape(t[i])}</b><small>{_html.escape(d[i])}</small></div>'
            + (f'<em class="lfy">{y}</em>' if y else '') + '</li>')

def wall(la, i, up, priv=None):
    """Certificate thumbnails that open larger (redacted copies)."""
    c = CREDS[la]; out = ""; priv = priv or c.get("priv")
    for ic, col, t, d, y, img in c["items"]:
        if not img:
            continue
        cap = _html.escape(f"{t[i]} — {d[i]}")
        out += (f'<li><button type="button" class="lfc" data-lfb="{up}photos/{img}.jpg" data-cap="{cap}" aria-label="{_html.escape(t[i])}" style="--ac:{col}">'
                f'<span class="lfcim"><img src="{up}photos/{img}-t.jpg" alt="" loading="lazy" decoding="async"></span>'
                f'<span class="lfct"><span class="lfi s">{_svg(I[ic], 14)}</span>{_html.escape(t[i])}</span><span class="lfz">{_svg(I["zoom"], 16)}</span></button></li>')
    return (f'<div class="lfwall"><h4>{_svg(I["shield"], 18)} {T["wall"][i]} <small>{T["tap"][i]}</small></h4><ul>{out}</ul>'
            f'<p class="lfpriv">{(priv or T["priv"])[i]}</p></div>')

LB = ('<dialog class="lflb" id="lflb"><button type="button" class="lflbx" aria-label="{close}">×</button><img alt=""><p></p></dialog>'
      "<script>(function(){var d=document.getElementById('lflb');if(!d||!d.showModal)return;var im=d.querySelector('img'),p=d.querySelector('p');"
      "document.querySelectorAll('[data-lfb]').forEach(function(b){b.addEventListener('click',function(){im.src=b.dataset.lfb;im.alt=b.getAttribute('aria-label');p.textContent=b.dataset.cap;d.showModal()})});"
      "d.addEventListener('click',function(e){if(e.target===d||e.target.closest('.lflbx'))d.close()})})();</script>")

def lb(i):
    return LB.replace("{close}", T["close"][i])

def card(la, i, name, role_html, avatar, link, prof_txt, up):
    c = CREDS[la]
    chips = "".join(f'<span class="lfchip" style="--ac:{col}">{_svg(I[ic], 14, 2.2)}{t[i]}</span>' for ic, col, t in c["chips"])
    tiles = "".join(_tile(it, i, up) for it in c["items"])
    return (f'<article class="person card lfeat"><div class="lfh"><a class="lfav" href="{link}" aria-hidden="true" tabindex="-1">{avatar}</a>'
            f'<div class="lfht"><h3><a class="plink" href="{link}">{name}</a></h3>{role_html}'
            f'<p class="lfsince">{_svg(I["school"], 15)} {T["since"][i]}</p><div class="lfchips">{chips}</div></div>'
            f'<a class="btn p lfgo" href="{link}">{prof_txt} →</a></div>'
            f'<h4 class="lfsub">{T["creds"][i]}</h4><ul class="lfgrid">{tiles}</ul>{wall(la, i, up)}</article>')

def chips(la, i):
    c = CREDS[la]
    return '<div class="lfchips">' + "".join(f'<span class="lfchip" style="--ac:{col}">{_svg(I[ic], 14, 2.2)}{t[i]}</span>' for ic, col, t in c["chips"]) + '</div>'

AG = dict(
 eb=("British Council sheriki", "British Council partner", "British Council hamkori", "Партнёр British Council"),
 h=("Rásmiy IELTS dizimge alıw agenti", "Official IELTS registration agent", "Rasmiy IELTS ro‘yxatga olish agenti", "Официальный агент по регистрации на IELTS"),
 p=("Oqıwshılardı IELTS imtixanına dizimge alaman — mektepte, biypul. 2026-jıl yanvardan baslap British Council penen sheriklikte rásmiy IELTS dizimge alıw punkti.",
    "I register students for the IELTS test — at school, free of charge. Since January 2026 our school has been an official IELTS Registration Point in partnership with the British Council.",
    "O‘quvchilarni IELTS imtihoniga ro‘yxatdan o‘tkazaman — maktabda, bepul. 2026-yil yanvardan maktabimiz British Council bilan hamkorlikda rasmiy IELTS ro‘yxatga olish nuqtasi.",
    "Регистрирую учеников на экзамен IELTS — в школе, бесплатно. С января 2026 года школа — официальный пункт регистрации IELTS в партнёрстве с British Council."),
 pts=[("Imtixan sánesin tańlawǵa járdem", "Help choosing a test date", "Imtihon sanasini tanlashga yordam", "Помощь с выбором даты"),
      ("Onlayn dizimge alıw hám hújjetler", "Online registration and documents", "Onlayn ro‘yxatdan o‘tish va hujjatlar", "Онлайн-регистрация и документы"),
      ("Tayarlıq boyınsha másláhát", "Advice on preparation", "Tayyorgarlik bo‘yicha maslahat", "Советы по подготовке")],
 reg=("Telegramda dizimge alınıw", "Register on Telegram", "Telegramda ro‘yxatdan o‘tish", "Записаться в Telegram"),
 msg=("Assalawma áleykum! IELTS imtixanına dizimge alınıwım kerek.", "Hello! I would like to register for the IELTS test.", "Assalomu alaykum! IELTS imtihoniga ro‘yxatdan o‘tmoqchiman.", "Здравствуйте! Хочу записаться на экзамен IELTS."),
 more=("IELTS haqqında", "About IELTS", "IELTS haqida", "Об IELTS"),
)
I_OKS = '<path d="M5 12l4 4 10-10"/>'

def agent(i, up, ielts_href, tg="mr_successor"):
    from urllib.parse import quote
    pts = "".join(f'<li>{_svg(I_OKS, 16, 2.6)}{p[i]}</li>' for p in AG["pts"])
    return (f'<div class="lfag"><div class="lfagl"><span class="lfagb"><img src="{up}photos/partners/britishcouncil.png" alt="British Council" width="400" height="115"></span>'
            f'<span class="lfagb"><img src="{up}photos/partners/ielts.png" alt="IELTS" width="268" height="79"></span></div>'
            f'<div class="lfagt"><span class="lfageb">{_svg(I["shield"], 14)} {AG["eb"][i]}</span><h4>{AG["h"][i]}</h4><p>{AG["p"][i]}</p><ul>{pts}</ul>'
            f'<p class="lfagbtn"><a class="btn p" href="https://t.me/{tg}?text={quote(AG["msg"][i])}" rel="noopener" target="_blank">{AG["reg"][i]} →</a>'
            f'<a class="btn s" href="{ielts_href}">{AG["more"][i]}</a></p></div></div>')

def section(la, i, up, href):
    """Full-width block for the person's own profile page: credential tiles + certificate wall."""
    tiles = "".join(_tile(it, i, up) for it in CREDS[la]["items"])
    return (f'<section class="card lfprof" id="lp-about"><h3>{_svg(I["shield"], 20)} {T["creds"][i]}</h3>{chips(la, i)}{agent(i, up, href("ielts/")) if CREDS[la].get("agent", True) else ""}'
            f'<ul class="lfgrid">{tiles}</ul>{wall(la, i, up)}</section>{lb(i)}')
