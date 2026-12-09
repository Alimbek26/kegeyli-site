# Extra sections for the director's profile. SAMPLE sections are shown only with ?preview in the URL
# (e.g. /leadership/feruza-nizamatdinova/?preview) until real content replaces them: set SAMPLE[...] = False after editing.
import json
SAMPLE = {"word": True, "career": True, "awards": True, "goals": True, "hours": True}

WORD = ("Húrmetli ata-analar hám oqıwshılar! Mektebimizdiń saytına xosh keldińiz. Bizdiń maqsetimiz — hár bir oqıwshıǵa sapalı bilim berip, olardı Ózbekstannıń hám dúnyanıń jetekshi universitetlerine tayarlaw. "
        "Tájiriybeli muǵallimlerimiz, zamanagóy klasslarımız hám xalıqaralıq hamkorlıqlarımız usı maqsetke xızmet etedi. Birge islesek, balalarımızdıń keleshegi jarqın boladı.",
        "Dear parents and students, welcome to our school’s website. Our goal is to give every student a quality education and prepare them for leading universities in Uzbekistan and around the world. "
        "Our experienced teachers, modern classrooms and international partnerships all serve this goal. Working together, we can give our children a bright future.",
        "Hurmatli ota-onalar va o‘quvchilar! Maktabimiz saytiga xush kelibsiz. Maqsadimiz — har bir o‘quvchiga sifatli ta’lim berib, ularni O‘zbekiston va dunyoning yetakchi universitetlariga tayyorlash. "
        "Tajribali o‘qituvchilarimiz, zamonaviy sinflarimiz va xalqaro hamkorliklarimiz shu maqsadga xizmat qiladi. Birgalikda ishlasak, farzandlarimizning kelajagi porloq bo‘ladi.",
        "Уважаемые родители и ученики, добро пожаловать на сайт нашей школы. Наша цель — дать каждому ученику качественное образование и подготовить его к ведущим вузам Узбекистана и мира. "
        "Этой цели служат опытные учителя, современные классы и международные партнёрства. Работая вместе, мы обеспечим нашим детям светлое будущее.")
CAREER = [  # (year, text x4) — SAMPLE placeholders
 ("20XX", ("Universitetti pitkerdi", "Graduated from university", "Universitetni tamomladi", "Окончила университет")),
 ("20XX", ("Pán muǵallimi", "Subject teacher", "Fan o‘qituvchisi", "Учитель-предметник")),
 ("20XX", ("Direktordıń oqıw isleri boyınsha orınbasarı", "Deputy Director for Academic Affairs", "Direktorning o‘quv ishlari bo‘yicha o‘rinbosari", "Заместитель директора по учебной работе")),
 ("20XX", ("Kegeyli rayonı qánigelestirilgen mektebiniń direktorı", "Director of Kegeyli District Specialized School", "Kegeyli tumani ixtisoslashtirilgan maktabi direktori", "Директор Кегейлийской районной специализированной школы")),
]
AWARDS = [  # SAMPLE placeholders
 ("20XX", ("Kókirek belgisi (atı)", "Badge of honour (name)", "Ko‘krak nishoni (nomi)", "Нагрудный знак (название)")),
 ("20XX", ("Ministrlik maqtaw jarlıǵı", "Ministry certificate of honour", "Vazirlik faxriy yorlig‘i", "Почётная грамота министерства")),
 ("20XX", ("Hákimiyat minnetdarshılıq xatı", "Letter of thanks from the district administration", "Hokimlik minnatdorchilik xati", "Благодарственное письмо хокимията")),
]
GOALS = [  # SAMPLE
 ("Xalıqaralıq hamkorlıqlardı keńeytiw", "Expand international partnerships", "Xalqaro hamkorliklarni kengaytirish", "Расширить международные партнёрства"),
 ("STEM hám zamanagóy laboratoriyalar", "STEM and modern laboratories", "STEM va zamonaviy laboratoriyalar", "STEM и современные лаборатории"),
 ("Hár jılı kóbirek grant hám sertifikat", "More scholarships and certificates every year", "Har yili ko‘proq grant va sertifikat", "Больше грантов и сертификатов каждый год"),
 ("Ata-analar menen tıǵız baylanıs", "Close partnership with parents", "Ota-onalar bilan yaqin hamkorlik", "Тесное сотрудничество с родителями"),
]
HOURS = ("Shárshembi, 14:00–16:00 (aldın ala jazılıw menen)", "Wednesday, 14:00–16:00 (by appointment)", "Chorshanba, 14:00–16:00 (oldindan yozilish bilan)", "Среда, 14:00–16:00 (по записи)")
T = {
 "sample": ("NAMUNA", "SAMPLE", "NAMUNA", "ОБРАЗЕЦ"),
 "preview": ("Kórip shıǵıw rejimi: «NAMUNA» belgisi bar bólimler tek usı siltemede kórinedi hám haqıyqıy maǵlıwmat penen almastırıladı.",
             "Preview mode: sections marked SAMPLE are visible only on this link and will be replaced with real information.",
             "Ko‘rib chiqish rejimi: «NAMUNA» belgili bo‘limlar faqat shu havolada ko‘rinadi va haqiqiy ma’lumot bilan almashtiriladi.",
             "Режим просмотра: разделы с пометкой «ОБРАЗЕЦ» видны только по этой ссылке и будут заменены реальными данными."),
 "word_h": ("Direktordıń sózi", "A word from the Director", "Direktor so‘zi", "Слово директора"),
 "career_h": ("Miynet jolı", "Career path", "Mehnat yo‘li", "Карьерный путь"),
 "awards_h": ("Sıylıqları", "Awards and honours", "Mukofotlari", "Награды"),
 "goals_h": ("Mektep ushın maqsetler", "Goals for the school", "Maktab uchun maqsadlar", "Цели для школы"),
 "ach_h": ("Basshılıǵı astında mektep jetiskenlikleri", "School achievements under her leadership", "Rahbarligi ostida maktab yutuqlari", "Достижения школы под её руководством"),
 "a_sat": ("eń joqarı SAT ballı", "best SAT score", "eng yuqori SAT bali", "лучший балл SAT"),
 "a_ielts": ("eń joqarı IELTS", "best IELTS band", "eng yuqori IELTS", "лучший IELTS"),
 "a_cert": ("milliy sertifikat imtihanı (2025/2026)", "national certificate exams (2025/2026)", "milliy sertifikat imtihoni (2025/2026)", "экзаменов на нацсертификат (2025/2026)"),
 "a_chsb": ("CHSB I-sherek ortashası", "Term I CHSB average", "CHSB I-chorak o‘rtachasi", "средний CHSB, I четверть"),
 "a_more": ("Barlıq jetiskenlikler", "All achievements", "Barcha yutuqlar", "Все достижения"),
 "hours_h": ("Qabıllaw waqtı", "Reception hours", "Qabul vaqti", "Часы приёма"),
 "form_h": ("Ushırasıwǵa jazılıw", "Request a meeting", "Uchrashuvga yozilish", "Записаться на встречу"),
 "form_p": ("Atıńızdı, telefonıńızdı hám máseleni jazıń — mektep siz benen baylanısadı.", "Leave your name, phone and topic — the school will contact you to arrange a time.",
            "Ismingiz, telefoningiz va masalani yozing — maktab siz bilan bog‘lanadi.", "Оставьте имя, телефон и тему — школа свяжется с вами."),
 "f_name": ("Atıńız", "Your name", "Ismingiz", "Ваше имя"),
 "f_phone": ("Telefon", "Phone", "Telefon", "Телефон"),
 "f_topic": ("Másele", "Topic", "Masala", "Тема"),
 "f_msg": ("Qısqasha jazıń", "Short message", "Qisqacha yozing", "Коротко опишите"),
 "f_send": ("Jiberiw", "Send request", "Yuborish", "Отправить"),
 "f_ok": ("Rahmet! Sorawıńız jiberildi.", "Thank you! Your request has been sent.", "Rahmat! So‘rovingiz yuborildi.", "Спасибо! Заявка отправлена."),
 "f_err": ("Qátelik. Telefon arqalı baylanısıń.", "Something went wrong. Please call the school.", "Xatolik. Telefon orqali bog‘laning.", "Ошибка. Пожалуйста, позвоните в школу."),
 "f_need": ("Atı hám telefondı jazıń.", "Please enter your name and phone.", "Ism va telefonni kiriting.", "Укажите имя и телефон."),
 "topics": (("Qabıllaw", "Oqıw procesi", "Usınıs", "Basqa"), ("Admission", "Studies", "Suggestion", "Other"), ("Qabul", "O‘quv jarayoni", "Taklif", "Boshqa"), ("Приём", "Учёба", "Предложение", "Другое")),
}
def _svg(p, s=20, w=2):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
I_Q = '<path d="M7 7h4v4H8c0 2 1 3 3 3M15 7h4v4h-3c0 2 1 3 3 3"/>'
I_AW = '<circle cx="12" cy="9" r="6"/><path d="M8.500 13.500L7 21l5-3 5 3-1.500-7.500"/>'
I_TG = '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>'
I_CLK = '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'
I_CAL = '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'
I_UP = '<path d="M4 15l4-4 4 3 7-7"/><path d="M15 7h4v4h-3"/>'

def _wrap(key, i, html):
    if not SAMPLE.get(key):
        return html
    return f'<div class="lpsample"><span class="lpstag">{T["sample"][i]}</span>{html}</div>'

def sections(i, href, ctx):
    word = _wrap("word", i, f'<blockquote class="card lpword"><span class="lpq">{_svg(I_Q, 30)}</span><h3>{T["word_h"][i]}</h3><p>{WORD[i]}</p><cite>— {ctx["name"]}</cite></blockquote>')
    car = "".join(f'<li><span>{y}</span><p>{t[i]}</p></li>' for y, t in CAREER)
    career = _wrap("career", i, f'<div class="card lpcar"><h3>{_svg(I_UP)} {T["career_h"][i]}</h3><ol>{car}</ol></div>')
    aw = "".join(f'<li><span>{_svg(I_AW, 22)}</span><div><b>{t[i]}</b><small>{y}</small></div></li>' for y, t in AWARDS)
    awards = _wrap("awards", i, f'<div class="card lpaw"><h3>{_svg(I_AW)} {T["awards_h"][i]}</h3><ul>{aw}</ul></div>')
    gl = "".join(f'<li><b>{n}</b><span>{g[i]}</span></li>' for n, g in enumerate(GOALS, 1))
    goals = _wrap("goals", i, f'<div class="lpgoals"><h2>{T["goals_h"][i]}</h2><ol>{gl}</ol></div>')
    A = ctx["ach"]
    tiles = "".join(f'<div class="actile" style="--ac:{c}"><b>{v}</b><span>{l}</span></div>' for v, l, c in [
        (A["sat"], T["a_sat"][i], "#2a7fd1"), (A["ielts"], T["a_ielts"][i], "#d6452f"), (A["cert"], T["a_cert"][i], "#0b7a8f"), (A["chsb"], T["a_chsb"][i], "#2f8f5b")])
    ach = (f'<h2>{T["ach_h"][i]}</h2><div class="actiles lpach">{tiles}</div>'
           f'<p><a class="btn s" href="{href("achievements/")}">{T["a_more"][i]} →</a></p>')
    hours = _wrap("hours", i, f'<div class="card lphours"><span>{_svg(I_CLK, 26)}</span><div><h3>{T["hours_h"][i]}</h3><p>{HOURS[i]}</p></div></div>')
    opts = "".join(f'<option>{o}</option>' for o in T["topics"][i])
    form = (f'<div class="card lpform"><h3>{_svg(I_CAL)} {T["form_h"][i]}</h3><p>{T["form_p"][i]}</p><form id="mf" novalidate>'
            f'<label for="mn">{T["f_name"][i]}</label><input id="mn" autocomplete="name" required>'
            f'<label for="mp">{T["f_phone"][i]}</label><input id="mp" type="tel" autocomplete="tel" placeholder="+998 90 123 45 67" required>'
            f'<label for="mt">{T["f_topic"][i]}</label><select id="mt">{opts}</select>'
            f'<label for="mm">{T["f_msg"][i]}</label><textarea id="mm" rows="3"></textarea>'
            f'<input type="checkbox" id="mbot" tabindex="-1" style="display:none" aria-hidden="true">'
            f'<button type="submit" class="btn p">{T["f_send"][i]}</button><p id="mok" role="status"></p></form></div>')
    js = ("<script>(function(){if(/[?&]preview/.test(location.search)){document.body.classList.add('lpprev')}"
          "var f=document.getElementById('mf');if(!f)return;var ok=document.getElementById('mok');"
          "f.addEventListener('submit',async function(e){e.preventDefault();if(document.getElementById('mbot').checked)return;var n=f.mn.value.trim(),p=f.mp.value.trim();"
          "if(!n||!p){ok.textContent=" + json.dumps(T["f_need"][i]) + ";return}var b=f.querySelector('button');b.disabled=true;"
          "try{var r=await fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},"
          "body:JSON.stringify({access_key:" + json.dumps(ctx["KEY"]) + ",subject:'Meeting request (Director) — '+n,from_name:'kegeyliqm.uz',name:n,phone:p,topic:f.mt.value,message:f.mm.value})});"
          "var j=await r.json();ok.textContent=j.success?" + json.dumps(T["f_ok"][i]) + ":" + json.dumps(T["f_err"][i]) + ";if(j.success)f.reset()}catch(x){ok.textContent=" + json.dumps(T["f_err"][i]) + "}b.disabled=false})})();</script>")
    note = f'<p class="lpprevnote">{T["preview"][i]}</p>'
    return dict(top=note + word, mid=f'{intensive(i, href, ctx.get("up", ""))}<div class="actwo">{career}{awards}</div>{goals}{ach}', side=hours, bottom=f'{form}{js}')

# ---- Professional development: Educational Intensive 2026 (real content, not SAMPLE) ----
NEWS_SUB = "news/2026-12-09-our-director-completes-the-educational-intensive/"
INT_PH = "news/2026-12-09-intensiv/"
INT = {
 "eb": ("Malaka asırıw · 2026", "Professional development · 2026", "Malaka oshirish · 2026", "Повышение квалификации · 2026"),
 "h": ("Ózbekstan bilim beriw shólkemleri basshıları ushın Bilimlendiriw intensivi", "Educational Intensive for school leaders of Uzbekistan",
       "O‘zbekiston ta’lim tashkilotlari rahbarlari uchun Ta’lim intensivi", "Образовательный интенсив для руководителей образовательных организаций Узбекистана"),
 "p": ("Mektep direktorı Feruza Nizamatdinova TMD mámleketleriniń innovaciyalıq birge islesiw Mámleketleraralıq baǵdarlaması janındaǵı Bilimlendiriw hám akseleraciya kompetenciyalar orayı shólkemlestirgen intensivti tabıslı tamamladı. "
       "Ol «Basshı mektebi: bilim beriw shólkemin rawajlandırıwdı basqarıwdıń zamanagóy ámeliyatları» baǵdarlaması boyınsha oqıp, Rossiya Federaciyasınıń malaka asırıw haqqındaǵı gúwalıǵın aldı.",
       "Our director Feruza Nizamatdinova successfully completed the Intensive run by the CIS Competence Centre for Education and Acceleration of the Interstate Programme for Innovation Cooperation. "
       "She studied on the programme “School of Leadership: modern practices in managing the development of an educational organisation” and received a Russian Federation certificate of professional development.",
       "Maktab direktori Feruza Nizamatdinova MDH davlatlarining innovatsion hamkorlik Davlatlararo dasturi huzuridagi Ta’lim va akseleratsiya kompetensiyalar markazi tashkil etgan intensivni muvaffaqiyatli tamomladi. "
       "U «Rahbar maktabi: ta’lim tashkiloti rivojlanishini boshqarishning zamonaviy amaliyotlari» dasturi bo‘yicha o‘qib, Rossiya Federatsiyasining malaka oshirish to‘g‘risidagi guvohnomasini oldi.",
       "Директор школы Феруза Низаматдинова успешно прошла Образовательный интенсив Центра компетенций в сфере образования и акселерации Межгосударственной программы инновационного сотрудничества СНГ. "
       "Она обучалась по программе «Школа руководителя: современные практики управления развитием образовательной организации» и получила удостоверение о повышении квалификации Российской Федерации."),
 "stats": [("32", ("akademiyalıq saat", "academic hours", "akademik soat", "академических часа")),
           ("19", ("kún oqıw", "days of study", "kun o‘qish", "дней обучения")),
           ("2", ("bólim: onlayn + ámeliy", "parts: online + in person", "qism: onlayn + amaliy", "части: онлайн + очно")),
           ("6", ("Rossiyalı ekspert", "Russian experts", "rossiyalik ekspert", "экспертов из России"))],
 "tl": [("16–29.11", ("Teoriya · onlayn platformada", "Theory · online platform", "Nazariya · onlayn platformada", "Теория · онлайн-платформа"),
                     ("Basqarıw, oqıw hám tárbiya jumısı boyınsha video sabaqlar hám materiallar", "Recorded lectures and materials on management, teaching and upbringing",
                      "Boshqaruv, o‘quv va tarbiya ishi bo‘yicha video darslar va materiallar", "Видеолекции и материалы по управлению, учебной и воспитательной работе")),
        ("2–4.12", ("Ámeliyat · Tashkent", "Practice · Tashkent", "Amaliyot · Toshkent", "Практика · Ташкент"),
                   ("Gercen atındaǵı Rossiya mámleketlik pedagogikalıq universitetiniń Tashkent filialında seminarlar hám toparlıq jumıs",
                    "Workshops and group work at the Tashkent branch of Herzen State Pedagogical University of Russia",
                    "Gersen nomidagi Rossiya davlat pedagogika universitetining Toshkent filialida seminarlar va guruh ishlari",
                    "Семинары и групповая работа в Ташкентском филиале РГПУ им. А. И. Герцена")),
        ("4.12", ("Attestaciya hám gúwalıq", "Assessment and certificate", "Attestatsiya va guvohnoma", "Аттестация и удостоверение"),
                 ("Juwmaqlawshı attestaciya, gúwalıq hám sertifikattıń saltanatlı túrde tapsırılıwı", "Final assessment and the formal presentation of certificates",
                  "Yakuniy attestatsiya, guvohnoma va sertifikatning tantanali topshirilishi", "Итоговая аттестация и торжественное вручение документов"))],
 "org": ("Shólkemlestiriwshiler: TMD Bilimlendiriw hám akseleraciya kompetenciyalar orayı · Rossotrudnichestvo hám onıń Ózbekstandaǵı wákilxanası · Rossiya Federaciyasınıń Ózbekstandaǵı Elshixanası · Gercen atındaǵı RMPU Tashkent filialı",
         "Organisers: CIS Competence Centre for Education and Acceleration · Rossotrudnichestvo and its office in Uzbekistan · Embassy of the Russian Federation in Uzbekistan · Tashkent branch of Herzen University",
         "Tashkilotchilar: MDH Ta’lim va akseleratsiya kompetensiyalar markazi · Rossotrudnichestvo va uning O‘zbekistondagi vakolatxonasi · Rossiya Federatsiyasining O‘zbekistondagi elchixonasi · Gersen nomidagi RDPU Toshkent filiali",
         "Организаторы: Центр компетенций в сфере образования и акселерации СНГ · Россотрудничество и его представительство в Узбекистане · Посольство Российской Федерации в Узбекистане · Ташкентский филиал РГПУ им. Герцена"),
 "docs": ("Alınǵan hújjetler", "Documents received", "Olingan hujjatlar", "Полученные документы"),
 "d1": ("Malaka asırıw haqqında gúwalıq · 32 saat", "Certificate of professional development · 32 h", "Malaka oshirish guvohnomasi · 32 soat", "Удостоверение о повышении квалификации · 32 ч"),
 "d2": ("Intensivke qatnasıw sertifikatı", "Certificate of participation", "Intensivda ishtirok sertifikati", "Сертификат участника интенсива"),
 "ph": ("Intensivten kórinisler", "Moments from the Intensive", "Intensivdan lavhalar", "Моменты интенсива"),
 "cap": [("Gúwalıqtıń tapsırılıwı", "Receiving the certificate", "Guvohnomaning topshirilishi", "Вручение удостоверения"),
         ("Gúwalıq hám sertifikat penen", "With her certificates", "Guvohnoma va sertifikat bilan", "С удостоверением и сертификатом"),
         ("Gercen universiteti filialında", "At the Herzen University branch", "Gersen universiteti filialida", "В филиале университета Герцена"),
         ("Kásiplesler menen", "With fellow school leaders", "Hamkasblar bilan", "С коллегами")],
 "more": ("Tolıq jańalıq hám fotosúwretler", "Full story and photos", "To‘liq yangilik va suratlar", "Полная новость и фото"),
 "nav": ("Malaka asırıw", "Development", "Malaka oshirish", "Повышение квалификации"),
}
I_SPARK = '<path d="M12 3l1.900 5.100L19 10l-5.100 1.900L12 17l-1.900-5.100L5 10l5.100-1.900z"/><path d="M19 15l.800 2.200L22 18l-2.200.800L19 21l-.800-2.200L16 18l2.200-.800z"/>'
I_DOC = '<path d="M7 3h8l4 4v14H7z"/><path d="M15 3v4h4M10 12h6M10 16h6"/>'

def intensive(i, href, up):
    T = INT
    st = "".join(f'<div><b>{n}</b><span>{l[i]}</span></div>' for n, l in T["stats"])
    tl = "".join(f'<li><span class="lpin-d">{d}</span><div><b>{h[i]}</b><small>{t[i]}</small></div></li>' for d, h, t in T["tl"])
    def doc(img, lab):
        return (f'<button type="button" class="lpin-doc" data-lfb="{up}photos/certs/{img}.jpg" data-cap="{lab[i]}" aria-label="{lab[i]}">'
                f'<img src="{up}photos/certs/{img}-t.jpg" alt="" loading="lazy" decoding="async"><span>{_svg(I_DOC, 15)} {lab[i]}</span></button>')
    docs = doc("nizamatdinova-intensiv-udostoverenie-2026", T["d1"]) + doc("nizamatdinova-intensiv-sertifikat-2026", T["d2"])
    phs = "".join(f'<button type="button" class="lpin-ph{" big" if k == 0 else ""}" data-lfb="{up}photos/{INT_PH}{n}.jpg" data-cap="{c[i]}" aria-label="{c[i]}">'
                  f'<img src="{up}photos/{INT_PH}{n}{"" if k == 0 else "-t"}.jpg" alt="" loading="lazy" decoding="async"><span>{c[i]}</span></button>'
                  for k, (n, c) in enumerate(zip((1, 2, 3, 5), T["cap"])))
    return (f'<section class="lpin" id="lp-int"><div class="lpin-top"><div class="lpin-txt"><span class="lpin-eb">{_svg(I_SPARK, 15)} {T["eb"][i]}</span>'
            f'<h2>{T["h"][i]}</h2><p>{T["p"][i]}</p><div class="lpin-st">{st}</div></div>'
            f'<div class="lpin-docs"><h4>{T["docs"][i]}</h4>{docs}</div></div>'
            f'<ol class="lpin-tl">{tl}</ol>'
            f'<h4 class="lpin-h4">{T["ph"][i]}</h4><div class="lpin-phs">{phs}</div>'
            f'<p class="lpin-org">{T["org"][i]}</p>'
            f'<p class="btns"><a class="btn p" href="{href(NEWS_SUB)}">{T["more"][i]} →</a></p></section>')
