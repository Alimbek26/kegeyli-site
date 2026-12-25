# "Work with us" (jobs) page: open vacancies, why work here, how hiring works, how to apply (4 languages).
# To publish a vacancy: add an entry to VACANCIES below and run  python3 _src/build.py
# To close it: delete the entry (or set "open": False). With no open vacancies the page says so clearly.
# Teachers at specialized schools are selected, assessed and hired by competition (tanlov) under the Agency's
# regulations, so the page explains that and links to the Agency's vacancy announcements.
SUB = "jobs/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Bizde jumıs", "Work with us", "Biz bilan ishlang", "Работа у нас")
DESC = L("Kegeyli qánigelestirilgen mektebinde ashıq jumıs orınları, biz benen islewdiń artıqmashlıqları hám arza beriw tártibi.",
         "Open positions at Kegeyli District Specialized School, why teachers join us and how to apply.",
         "Kegeyli ixtisoslashtirilgan maktabidagi bo‘sh ish o‘rinlari, biz bilan ishlashning afzalliklari va ariza berish tartibi.",
         "Вакансии Кегейлийской специализированной школы, почему у нас интересно работать и как подать заявку.")
AGENCY_JOBS = "https://gov.uz/oz/ima"  # Agency page on the government portal ("Bo‘sh ish o‘rinlari" is in its menu)
I_BAG = '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 12h18"/>'

# Example (copy, fill in, and remove the leading #):
# {"open": True, "subject": L("Matematika muǵallimi", "Mathematics teacher", "Matematika o‘qituvchisi", "Учитель математики"),
#  "type": L("Tolıq stavka", "Full-time", "To‘liq stavka", "Полная ставка"), "deadline": "2027-01-20",
#  "about": L("…", "…", "…", "…"), "needs": [L("…", "…", "…", "…"), L("…", "…", "…", "…")]},
VACANCIES = [
]

T = {
 "hero_h": L("Bilimli jaslardı birge tárbiyalayıq", "Help us raise the next generation of scientists", "Bilimli yoshlarni birga tarbiyalaylik", "Воспитываем увлечённых наукой вместе"),
 "hero_p": L("Biz anıq hám tábiyiy pánlerge qánigelestirilgen mámleketlik mektepmiz. Óz pánin súyetuǵın, úyreniwden tartınbaytuǵın hám oqıwshılarǵa ilham beretuǵın muǵallimlerdi izleymiz.",
             "We are a state school specializing in exact and natural sciences. We look for teachers who love their subject, keep learning and inspire students.",
             "Biz aniq va tabiiy fanlarga ixtisoslashgan davlat maktabimiz. O‘z fanini sevadigan, o‘rganishdan to‘xtamaydigan va o‘quvchilarga ilhom beradigan o‘qituvchilarni izlaymiz.",
             "Мы — государственная школа, специализирующаяся на точных и естественных науках. Мы ищем учителей, которые любят свой предмет, постоянно учатся и вдохновляют учеников."),
 "s_t": L("muǵallim", "teachers", "o‘qituvchi", "учителей"),
 "s_h": L("joqarı kategoriyalı", "highest category", "oliy toifali", "высшей категории"),
 "s_y": L("jıldan beri", "founded", "yildan beri", "год основания"),
 "open_h": L("Ashıq jumıs orınları", "Open positions", "Bo‘sh ish o‘rinlari", "Открытые вакансии"),
 "none_h": L("Házirshe ashıq jumıs orınları joq", "There are no open positions right now", "Hozircha bo‘sh ish o‘rinlari yo‘q", "Сейчас открытых вакансий нет"),
 "none_p": L("Jańa jumıs orınları usı bette hám Telegram kanalımızda járiyalanadı. Rezyumeńizdi aldınnan jiberiwińiz múmkin.",
             "New positions are announced on this page and in our Telegram channel. You are welcome to send your CV in advance.",
             "Yangi ish o‘rinlari shu sahifada va Telegram kanalimizda e’lon qilinadi. Rezyumeingizni oldindan yuborishingiz mumkin.",
             "Новые вакансии публикуются на этой странице и в нашем Telegram-канале. Вы можете заранее отправить резюме."),
 "follow": L("Telegram kanalǵa jazılıw", "Follow on Telegram", "Telegram kanalga obuna", "Подписаться в Telegram"),
 "agency": L("Agentlik saytı", "Agency website", "Agentlik sayti", "Сайт Агентства"),
 "deadline": L("Arza múddeti", "Apply by", "Ariza muddati", "Подать до"),
 "needs": L("Talaplar", "Requirements", "Talablar", "Требования"),
 "apply": L("Arza beriw", "Apply", "Ariza berish", "Откликнуться"),
 "why_h": L("Nege bizde islew kerek?", "Why work with us?", "Nega biz bilan ishlash kerak?", "Почему стоит работать у нас?"),
 "look_h": L("Kimdi izleymiz", "Who we look for", "Kimni izlaymiz", "Кого мы ищем"),
 "how_h": L("Jumısqa qabıllaw qalay ótedi", "How hiring works", "Ishga qabul qanday o‘tadi", "Как проходит отбор"),
 "how_p": L("Qánigelestirilgen mekteplerge muǵallimler Agentlik tártibine muwapıq tańlaw (konkurs) tiykarında tańlanadı, bahalanadı hám jumısqa qabıl etiledi.",
            "Teachers at specialized schools are selected, assessed and hired through a competition run under the Agency’s rules.",
            "Ixtisoslashtirilgan maktablarga o‘qituvchilar Agentlik tartibiga muvofiq tanlov asosida tanlanadi, baholanadi va ishga qabul qilinadi.",
             "Учителя в специализированные школы отбираются, оцениваются и принимаются на работу по конкурсу в соответствии с правилами Агентства."),
 "cv_h": L("Rezyume jiberiń", "Send us your CV", "Rezyume yuboring", "Отправьте резюме"),
 "cv_p": L("Usı waqıtta ashıq orın bolmasa da, rezyumeńizdi jiberiń. Xatqa pánińizdi, tájiriybeńizdi hám sertifikatlarıńızdı kórsetiń.",
           "Even if there is no open position right now, send us your CV. Mention your subject, experience and certificates.",
           "Hozir bo‘sh o‘rin bo‘lmasa ham, rezyumeingizni yuboring. Xatda faningiz, tajribangiz va sertifikatlaringizni ko‘rsating.",
           "Даже если сейчас нет открытой вакансии, отправьте резюме. Укажите предмет, опыт и сертификаты."),
 "mail": L("E-pochta arqalı jiberiw", "Send by e-mail", "E-pochta orqali yuborish", "Отправить по e-mail"),
 "subj": L("Rezyume", "CV", "Rezyume", "Резюме"),
 "faq_h": L("Sorawlar", "Questions", "Savollar", "Вопросы"),
 "teach": L("Muǵallimlerimiz", "Meet our teachers", "O‘qituvchilarimiz", "Наши учителя"),
}

WHY = [  # colour, icon, title, text
 ("#2563eb", '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>', L("Kúshli oqıwshılar", "Motivated students", "Kuchli o‘quvchilar", "Мотивированные ученики"),
  L("Oqıwshılar kiriw imtixanı arqalı qabıl etiledi hám olimpiadalarda, IELTS hám SAT-ta nátiyje kórsetedi.", "Students are admitted by entrance exam and achieve results in olympiads, IELTS and SAT.", "O‘quvchilar kirish imtihoni orqali qabul qilinadi va olimpiadalar, IELTS va SATda natija ko‘rsatadi.", "Учеников принимают по вступительному экзамену; они добиваются результатов на олимпиадах, IELTS и SAT.")),
 ("#047857", '<path d="M4 19V5a2 2 0 0 1 2-2h12v18H6a2 2 0 0 1-2-2z"/><path d="M8 7h6M8 11h6"/>', L("Úzliksiz rawajlanıw", "Continuous growth", "Uzluksiz rivojlanish", "Постоянный рост"),
  L("Hár hápte shembi kúnleri muǵallimler ushın seminarlar hám tájiriybe almasıw ótkeriledi.", "Weekly Saturday seminars where teachers learn from each other and share practice.", "Har hafta shanba kunlari o‘qituvchilar uchun seminarlar va tajriba almashish o‘tkaziladi.", "Еженедельные субботние семинары, где учителя учатся друг у друга и делятся опытом.")),
 ("#7c3aed", '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>', L("Xalıqaralıq baǵdar", "International outlook", "Xalqaro yo‘nalish", "Международный курс"),
  L("Mektep Cognia akkreditaciyasına tayarlanbaqta hám CIS aǵzalıǵına arza bermekte.", "The school is preparing for Cognia accreditation and applying to join CIS.", "Maktab Cognia akkreditatsiyasiga tayyorlanmoqda va CIS a’zoligiga ariza bermoqda.", "Школа готовится к аккредитации Cognia и подаёт заявку на членство в CIS.")),
 ("#d97706", '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.500"/><path d="M3 20c.5-3.500 3-5.500 6-5.500s5.500 2 6 5.500M15 15c2.500 0 4.500 1.500 5 4"/>', L("Kúshli jámáát", "A strong team", "Kuchli jamoa", "Сильная команда"),
  L("Tájiriybeli hám jas muǵallimler birge isleydi; kóbisi joqarı kategoriyaǵa iye.", "Experienced and young teachers work side by side, many in the highest category.", "Tajribali va yosh o‘qituvchilar birga ishlaydi; ko‘pchiligi oliy toifaga ega.", "Опытные и молодые учителя работают вместе, многие — высшей категории.")),
]

LOOK = [
 L("Óz páni boyınsha joqarı bilim", "A university degree in your subject", "O‘z fani bo‘yicha oliy ma’lumot", "Высшее образование по своему предмету"),
 L("Pándi tereń biliw hám olimpiadaǵa tayarlawǵa qızıǵıwshılıq", "Deep subject knowledge and interest in olympiad preparation", "Fanni chuqur bilish va olimpiadaga tayyorlashga qiziqish", "Глубокое знание предмета и интерес к олимпиадной подготовке"),
 L("Milliy yamasa xalıqaralıq sertifikatlar (bar bolsa)", "National or international certificates (if you have them)", "Milliy yoki xalqaro sertifikatlar (bor bo‘lsa)", "Национальные или международные сертификаты (если есть)"),
 L("Inglis tilin biliw — artıqmashlıq", "English is an advantage", "Ingliz tilini bilish — afzallik", "Знание английского — преимущество"),
 L("Jańa usıllardı úyreniwge hám kollegalar menen bólisiwge tayarlıq", "Readiness to learn new methods and share with colleagues", "Yangi usullarni o‘rganish va hamkasblar bilan bo‘lishishga tayyorlik", "Готовность осваивать новые методы и делиться с коллегами"),
]

STEPS = [
 (L("Járiyanı baqlap barıń", "Watch for an announcement", "E’lonni kuzating", "Следите за объявлением"),
  L("Jumıs orınları usı bette, Telegram kanalımızda hám Agentlik saytında járiyalanadı.", "Positions are announced on this page, in our Telegram channel and on the Agency’s website.", "Ish o‘rinlari shu sahifada, Telegram kanalimizda va Agentlik saytida e’lon qilinadi.", "Вакансии публикуются на этой странице, в нашем Telegram-канале и на сайте Агентства.")),
 (L("Hújjetlerdi tapsırıń", "Submit your documents", "Hujjatlarni topshiring", "Подайте документы"),
  L("Járiyada kórsetilgen hújjetlerdi belgilengen múddette tapsırıń.", "Send the documents listed in the announcement before the deadline.", "E’londa ko‘rsatilgan hujjatlarni belgilangan muddatda topshiring.", "Отправьте документы, указанные в объявлении, до установленного срока.")),
 (L("Bahalaw", "Assessment", "Baholash", "Оценка"),
  L("Tańlaw komissiyası kandidatlardı bahalaydı — tártibi járiyada kórsetiledi.", "A selection commission assesses the candidates — the format is given in the announcement.", "Tanlov komissiyasi nomzodlarni baholaydi — tartibi e’londa ko‘rsatiladi.", "Конкурсная комиссия оценивает кандидатов — формат указывается в объявлении.")),
 (L("Nátiyje hám jumıstı baslaw", "Result and start", "Natija va ishni boshlash", "Результат и начало работы"),
  L("Tańlawdan ótken kandidatlar menen baylanısamız hám jumıstı baslaw tártibin kelisemiz.", "We contact successful candidates and agree on the start.", "Tanlovdan o‘tgan nomzodlar bilan bog‘lanamiz va ishni boshlash tartibini kelishamiz.", "Мы связываемся с прошедшими конкурс кандидатами и согласуем начало работы.")),
]

FAQ = [
 (L("Jumıs orınları qay jerde járiyalanadı?", "Where are positions announced?", "Ish o‘rinlari qayerda e’lon qilinadi?", "Где публикуются вакансии?"),
  L("Usı bette, mekteptiń Telegram kanalında hám Qánigelestirilgen bilimlendiriw mekemeleri agentliginiń saytında.", "On this page, in the school’s Telegram channel and on the website of the Agency for Specialized Educational Institutions.", "Shu sahifada, maktabning Telegram kanalida va Ixtisoslashtirilgan ta’lim muassasalari agentligi saytida.", "На этой странице, в Telegram-канале школы и на сайте Агентства специализированных образовательных учреждений.")),
 (L("Ashıq orın bolmasa rezyume jiberiwge bola ma?", "Can I send a CV when nothing is open?", "Bo‘sh o‘rin bo‘lmasa rezyume yuborsa bo‘ladimi?", "Можно ли отправить резюме, если вакансий нет?"),
  L("Awa. Rezyumeńiz saqlanadı, sáykes orın ashılǵanda siz benen baylanısamız.", "Yes. We keep your CV and contact you when a suitable position opens.", "Ha. Rezyumeingiz saqlanadi, mos o‘rin ochilganda siz bilan bog‘lanamiz.", "Да. Мы сохраним резюме и свяжемся с вами, когда откроется подходящая вакансия.")),
 (L("Qanday hújjetler kerek?", "Which documents are needed?", "Qanday hujjatlar kerak?", "Какие документы нужны?"),
  L("Tolıq dizim hár bir járiyada kórsetiledi. Ádette rezyume, diplom hám sertifikatlar kóshirmesi soraladı.", "The full list is given in each announcement. Usually a CV and copies of your diploma and certificates are requested.", "To‘liq ro‘yxat har bir e’londa ko‘rsatiladi. Odatda rezyume, diplom va sertifikatlar nusxasi so‘raladi.", "Полный список указывается в каждом объявлении. Обычно нужны резюме и копии диплома и сертификатов.")),
]


def _open():
    return [v for v in VACANCIES if v.get("open", True)]


def body(i, href, email, tg, svg, n_teach, n_high, fdate):
    stats = "".join(f'<div><b>{n}</b><span>{l[i]}</span></div>' for n, l in ((n_teach, T["s_t"]), (n_high, T["s_h"]), ("2022", T["s_y"])))
    vs = _open()
    if vs:
        cards = ""
        for v in vs:
            subj = f'{T["subj"][i]} — {v["subject"][i]}'
            mail = f'mailto:{email}?subject={subj.replace(" ", "%20")}'
            needs = "".join(f"<li>{n[i]}</li>" for n in v.get("needs", []))
            dl = f'<span class="jbdl">{T["deadline"][i]}: <b>{fdate(v["deadline"])}</b></span>' if v.get("deadline") else ""
            cards += (f'<article class="card jbv"><div class="jbvh"><h3>{v["subject"][i]}</h3><span class="jbtype">{v["type"][i]}</span></div>{dl}'
                      + (f'<p>{v["about"][i]}</p>' if v.get("about") else "")
                      + (f'<h4>{T["needs"][i]}</h4><ul>{needs}</ul>' if needs else "")
                      + f'<a class="btn p" href="{mail}">{T["apply"][i]} →</a></article>')
        vac = f'<div class="jbvs">{cards}</div>'
    else:
        vac = (f'<div class="card jbnone"><span class="jbni">{svg(I_BAG, 28)}</span>'
               f'<div><h3>{T["none_h"][i]}</h3><p>{T["none_p"][i]}</p><div class="btns"><a class="btn p" href="#cv">{T["cv_h"][i]} →</a>'
               f'<a class="btn s" href="{tg}" rel="noopener">{T["follow"][i]}</a><a class="btn s" href="{AGENCY_JOBS}" rel="noopener" target="_blank">{T["agency"][i]} ↗</a></div></div></div>')
    why = "".join(f'<div class="card cgwhy" style="--c:{c}"><span class="cgi">{svg(ic, 26)}</span><h3>{t[i]}</h3><p>{p[i]}</p></div>' for c, ic, t, p in WHY)
    look = "".join(f'<li><span aria-hidden="true">✓</span>{x[i]}</li>' for x in LOOK)
    steps = "".join(f'<li class="jbst"><span class="jbn">{k + 1}</span><h3>{t[i]}</h3><p>{p[i]}</p></li>' for k, (t, p) in enumerate(STEPS))
    faq = "".join(f'<details class="card cgfaq"><summary>{q[i]}</summary><p>{a[i]}</p></details>' for q, a in FAQ)
    cvsubj = T["subj"][i].replace(" ", "%20")
    return (f'<div class="jbhero"><div><h2>{T["hero_h"][i]}</h2><p>{T["hero_p"][i]}</p>'
            f'<p class="btns"><a class="btn p" href="#open">{T["open_h"][i]}{f" ({len(vs)})" if vs else ""}</a><a class="btn s" href="{href("teachers/")}">{T["teach"][i]} →</a></p></div>'
            f'<div class="jbstats">{stats}</div></div>'
            f'<h2 id="open">{T["open_h"][i]}</h2>{vac}'
            f'<h2>{T["why_h"][i]}</h2><div class="cgwhys">{why}</div>'
            f'<div class="jbtwo"><div class="card jblook"><h2>{T["look_h"][i]}</h2><ul>{look}</ul></div>'
            f'<div class="card jbcv" id="cv"><h2>{T["cv_h"][i]}</h2><p>{T["cv_p"][i]}</p><div class="btns">'
            f'<a class="btn p" href="mailto:{email}?subject={cvsubj}">{T["mail"][i]} →</a><a class="btn s" href="{tg}" rel="noopener">Telegram</a></div>'
            f'<p class="note"><a href="mailto:{email}">{email}</a></p></div></div>'
            f'<h2>{T["how_h"][i]}</h2><p>{T["how_p"][i]}</p><ol class="jbsteps">{steps}</ol>'
            f'<h2>{T["faq_h"][i]}</h2><div class="cgfaqs">{faq}</div>')
