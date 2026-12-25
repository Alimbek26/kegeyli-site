# Stipendium Hungaricum: a preparation page for the online meeting with the Ambassador of Hungary
# (József Rózsa, Embassy of Hungary in Tashkent) and a guide to the scholarship for grade 10–11 students.
#
# Facts checked on 4 December 2026 against:
#   stipendiumhungaricum.hu (about, news), apply.stipendiumhungaricum.hu (institutions),
#   the 2026/27 Application Guide (Tempus Public Foundation), gov.uz/edu (ministry news 18.08.2026 and 10.12.2025),
#   taskent.mfa.gov.hu (embassy contacts) and the embassy's e-mail to the school (December 2026).
# When the meeting date is confirmed, put it in MEET (ISO time with +05:00) and rebuild.
# When the 2027/28 call is published, update DEADLINE and set DEADLINE_OK = True.
import json

SUB = "abroad/hungary/"
L = lambda a, b, c, d: (a, b, c, d)

MEET = "2026-12-10T14:00:00+05:00"   # confirmed by the embassy on 4 Dec 2026 (14:00–15:00)
MEET_DONE = True       # the meeting took place on 10 Dec 2026: sign-up parts are hidden, the page reads as a guide
MEET_LINK = None       # the Zoom / Meet link is shared with students privately, not here
DEADLINE = "2027-02-01T13:00:00Z"   # was 15 Jan 14:00 CET; extended to 1 Feb on 22 Dec 2026 (stipendiumhungaricum.hu/news; no hour given, 14:00 CET as in the call)
DEADLINE_OK = True     # confirmed by the official 2027/28 call and the news about the extension
# News post about the meeting (news.py builds the address from the English title; update this if that title changes).
RECAP = "news/2026-12-10-the-ambassador-of-hungary-told-our/"

NAME = L("Vengriya: Stipendium Hungaricum", "Hungary: Stipendium Hungaricum", "Vengriya: Stipendium Hungaricum", "Венгрия: Stipendium Hungaricum")
DESC = L("Vengriya húkimetiniń Stipendium Hungaricum granti haqqında tolıq qollanba: ne beredi, Ózbekstan oqıwshıları qalay tańlanadı, qaysı universitetler bar, hújjetler dizimi hám universitetke sorawlar tayarlaw.",
         "A full guide to Hungary's Stipendium Hungaricum scholarship: what it covers, how Uzbek students are selected, which universities take part, a document checklist and a builder for your questions to universities.",
         "Vengriya hukumatining Stipendium Hungaricum granti bo‘yicha to‘liq qo‘llanma: nimalarni qoplaydi, O‘zbekiston o‘quvchilari qanday tanlanadi, qaysi universitetlar ishtirok etadi, hujjatlar ro‘yxati va universitetga savollar tayyorlash.",
         "Полный гид по стипендии Stipendium Hungaricum правительства Венгрии: что покрывает, как отбирают студентов из Узбекистана, какие университеты участвуют, чек-лист документов и конструктор вопросов для университета.")

WM = "https://commons.wikimedia.org/wiki/Special:FilePath/"
PH = {  # file on Wikimedia Commons, author, licence
 "parl": ("Hungarian_Parliament_Building_2023-9.jpg", "Pierre Blaché", "CC0"),
 "bridge": ("Széchenyi_Chain_Bridge_in_Budapest_at_night.jpg", "Wilfredo Rodríguez", "CC0"),
 "bme": ("Budapest_University_of_Technology_and_Economics_K_building,_University_191003.jpg", "Grigorius m", "CC BY-SA 4.0"),
 "semm": ("Semmelweis_University,_main_building.jpg", "Attila Kovacs", "CC BY-SA 4.0"),
 "deb": ("University_of_Debrecen_-_Main_building.jpg", "Wikimedia Commons", "CC BY-SA 2.0"),
 "szeg": ("Szeged,_Dóm_tér_2021_01.jpg", "Attila Terbócs", "CC BY-SA 4.0"),
 "pecs": ("Medival_University_of_Pecs.JPG", "Mrszantogabor", "CC BY-SA 3.0"),
 "bal": ("Tihany_Abbey_Balaton_panorama_at_sunset.jpg", "Lukke", "CC BY-SA 3.0"),
 "mkt": ("Light_streaming_into_the_interior_of_Budapest_Great_Market_Hall,_Winter_2010.jpg", "Erudy", "Public domain"),
}
def img(k, w=900):
    return WM + PH[k][0] + "?width=" + str(w)

STATS = [
 ("200", L("kandidatqa shekem Ózbekstan ministrligi usına aladı (kvota; grant orınları emes)", "candidates at most that Uzbekistan’s ministry can nominate (quota, not scholarship places)", "nafargacha nomzodni O‘zbekiston vazirligi tavsiya qila oladi (kvota; grant o‘rinlari emas)", "кандидатов максимум может рекомендовать министерство Узбекистана (квота, не число стипендий)")),
 ("60–100", L("ózbekstanlı oqıwshı hár jılı qabıl etiledi (Elshi, 10.12.2026)", "students from Uzbekistan accepted each year (Ambassador, 10 Dec 2026)", "nafar o‘zbekistonlik har yili qabul qilinadi (elchi, 10.12.2026)", "студентов из Узбекистана принимают ежегодно (посол, 10.12.2026)")),
 ("110", L("ózbekstanlı 2026/27 oqıw jılında grant aldı", "Uzbek students won the scholarship in 2026/27", "nafar o‘zbekistonlik 2026/27 o‘quv yilida grant oldi", "граждан Узбекистана получили стипендию в 2026/27")),
 ("533", L("ózbekstanlı stipendiat 2019/20 dan beri", "Uzbek scholarship holders since 2019/20", "nafar o‘zbekistonlik stipendiat 2019/20 dan beri", "стипендиатов из Узбекистана с 2019/20")),
 ("~900", L("inglis tilindegi hám basqa baǵdarlamalar", "degree programmes, most taught in English", "dastur, asosan ingliz tilida", "программ, в основном на английском")),
]

U = {
 "kick": L("Onlayn ushırasıw · Vengriya elshisi", "Online meeting · Ambassador of Hungary", "Onlayn uchrashuv · Vengriya elchisi", "Онлайн-встреча · посол Венгрии"),
 "h": L("Vengriyada biypul oqıw: tayarlanıń hám sorawlarıńızdı jazıń", "Study in Hungary for free: get ready and write your questions", "Vengriyada bepul o‘qish: tayyorlaning va savollaringizni yozing", "Учёба в Венгрии бесплатно: подготовьтесь и запишите вопросы"),
 "lead": L("Vengriyanıń Ózbekstandaǵı Elshisi Jójef Rója mektebimiz oqıwshıları menen onlayn ushırasıwǵa razı boldı. Bul bette — Stipendium Hungaricum granti haqqında bilip alıwıńız kerek bolǵan hámme nárse hám ushırasıwǵa sorawlar tayarlaw quralı.",
           "József Rózsa, Ambassador of Hungary to Uzbekistan, has agreed to hold an online meeting with our students. This page has everything you need to know about the Stipendium Hungaricum scholarship, and a tool to prepare your questions for the meeting.",
           "Vengriyaning O‘zbekistondagi elchisi Jojef Roja maktabimiz o‘quvchilari bilan onlayn uchrashuv o‘tkazishga rozi bo‘ldi. Bu sahifada Stipendium Hungaricum granti haqida bilishingiz kerak bo‘lgan hamma narsa va uchrashuvga savollar tayyorlash vositasi bor.",
           "Посол Венгрии в Узбекистане Йожеф Рожа согласился провести онлайн-встречу с нашими учениками. На этой странице — всё, что нужно знать о стипендии Stipendium Hungaricum, и инструмент для подготовки вопросов к встрече."),
 "meet_tba": L("Sánesi anıqlanbaqta — 18-dekabrǵa shekem, dúysembi–juma", "Date being arranged: before 18 December, Monday–Friday", "Sanasi aniqlanmoqda — 18-dekabrgacha, dushanba–juma", "Дата согласуется: до 18 декабря, пн–пт"),
 "recap_k": L("Ushırasıw bolıp ótti · 10-dekabr", "The meeting took place · 10 December", "Uchrashuv bo‘lib o‘tdi · 10-dekabr", "Встреча состоялась · 10 декабря"),
 "recap_t": L("Elshi aytqanlardıń hámmesin oqıń", "Read everything the Ambassador said", "Elchi aytganlarning barchasini o‘qing", "Читайте всё, что сказал Посол"),
 "recap_p": L("Kvota, saralaw, jataqxana, viza hám keńesler — jańalıqlar bóliminde.", "Quota, selection, housing, visas and advice — in our News.", "Kvota, saralash, yotoqxona, viza va maslahatlar — yangiliklar bo‘limida.", "Квота, отбор, жильё, визы и советы — в разделе новостей."),
 "kick_done": L("Vengriya húkimetiniń granti", "Hungarian Government Scholarship", "Vengriya hukumati granti", "Стипендия правительства Венгрии"),
 "h_done": L("Vengriyada biypul oqıw: Stipendium Hungaricum qollanbası", "Study in Hungary for free: a Stipendium Hungaricum guide", "Vengriyada bepul o‘qish: Stipendium Hungaricum qo‘llanmasi", "Учёба в Венгрии бесплатно: гид по Stipendium Hungaricum"),
 "lead_done": L("Stipendium Hungaricum granti haqqında bilip alıwıńız kerek bolǵan hámme nárse: ne beredi, Ózbekstan oqıwshıları qalay saralanadı, qaysı universitetler bar hám hújjetler dizimi. 10-dekabr kúni Vengriya Elshisi Jójef Rója oqıwshılarımız benen onlayn ushırastı.",
                 "Everything you need to know about the Stipendium Hungaricum scholarship: what it covers, how Uzbek students are selected, which universities take part and which documents you need. On 10 December Ambassador of Hungary József Rózsa met our students online.",
                 "Stipendium Hungaricum granti haqida bilishingiz kerak bo‘lgan hamma narsa: nima beradi, O‘zbekiston o‘quvchilari qanday saralanadi, qaysi universitetlar bor va hujjatlar ro‘yxati. 10-dekabr kuni Vengriya elchisi Jojef Roja o‘quvchilarimiz bilan onlayn uchrashdi.",
                 "Всё, что нужно знать о стипендии Stipendium Hungaricum: что она даёт, как отбирают учеников из Узбекистана, какие университеты участвуют и какие нужны документы. 10 декабря Посол Венгрии Йожеф Рожа провёл онлайн-встречу с нашими учениками."),
 "meet_h_done": L("Elshi menen ushırasıw (10-dekabr)", "Meeting with the Ambassador (10 December)", "Elchi bilan uchrashuv (10-dekabr)", "Встреча с Послом (10 декабря)"),
 "q_h_done": L("Sorawlarımdı tayarlayman", "Prepare my questions", "Savollarimni tayyorlayman", "Готовлю свои вопросы"),
 "q_p_done": L("Universitetke yamasa mektep másláhátshisine beretuǵın sorawlarıńızdı belgileń yamasa óz sorawıńızdı jazıń. Dizim usı qurılmada saqlanadı.", "Tick the questions you want to ask a university or our school counsellor, or write your own. The list is saved on this device.", "Universitetga yoki maktab maslahatchisiga beradigan savollaringizni belgilang yoki o‘zingiz yozing. Ro‘yxat shu qurilmada saqlanadi.", "Отметьте вопросы, которые хотите задать университету или школьному консультанту, или напишите свой. Список сохраняется на этом устройстве."),
 "meet_on": L("Ushırasıw", "Meeting", "Uchrashuv", "Встреча"),
 "meet_link": L("Konferenc-zal, 2-qabat · 13:30 ǵa shekem keliń", "Conference hall, 2nd floor · arrive by 13:30", "Konferens-zal, 2-qavat · 13:30 gacha keling", "Конференц-зал, 2-й этаж · приходите к 13:30"),
 "reg_kick": L("Orın bronlaw", "Reserve your seat", "Joy band qilish", "Забронируйте место"),
 "reg_h": L("Ushırasıwǵa jazılıń hám biletińizdi alıń", "Sign up for the meeting and get your ticket", "Uchrashuvga yoziling va chiptangizni oling", "Запишитесь на встречу и получите билет"),
 "reg_p": L("Bir minut — QR-kodlı bilet birden payda boladı. Barlıq klass oqıwshıları, muǵallimler, ata-analar hám sırttan kelgen miymanlar jazıla aladı.",
            "It takes a minute, and your ticket with a QR code appears at once. Students from every class, teachers, parents and guests from outside the school can all sign up.",
            "Bir daqiqa — QR-kodli chipta darhol paydo bo‘ladi. Barcha sinf o‘quvchilari, o‘qituvchilar, ota-onalar va tashqaridan kelgan mehmonlar yozila oladi.",
            "Это займёт минуту — билет с QR-кодом появится сразу. Записаться могут ученики всех классов, учителя, родители и гости извне."),
 "reg_when": L("10-dekabr, 14:00–15:00", "10 December, 14:00–15:00", "10-dekabr, 14:00–15:00", "10 декабря, 14:00–15:00"),
 "reg_where": L("Konferenc-zal, 2-qabat", "Conference hall, 2nd floor", "Konferens-zal, 2-qavat", "Конференц-зал, 2-й этаж"),
 "reg_arr": L("13:30 ǵa shekem keliń", "Arrive by 13:30", "13:30 gacha keling", "Приходите к 13:30"),
 "reg_mon": L("DEK", "DEC", "DEK", "ДЕК"),
 "reg_btn": L("Jazılıw", "Sign up now", "Yozilish", "Записаться"),
 "reg_ask": L("Elshige soraw beriw", "Ask the Ambassador", "Elchiga savol berish", "Задать вопрос послу"),
 "reg_n": L("adam jazıldı", "signed up", "kishi yozildi", "записались"),
 "reg_q": L("soraw jiberildi", "questions sent", "savol yuborildi", "вопросов отправлено"),
 "reg_mine": L("Siz jazılǵansız — biletti ashıw", "You’re signed up — open your ticket", "Siz yozilgansiz — chiptani ochish", "Вы записаны — открыть билет"),
 "q_send_h": L("Sorawlarıńızdı elshixanaǵa jiberiń", "Send your questions to the embassy", "Savollaringizni elchixonaga yuboring", "Отправьте вопросы в посольство"),
 "q_send_p": L("Eń jaqsı sorawıńızdı ilaj betine jazıń: basqalar oǵan ▲ dawıs beredi, al eń kóp dawıs alǵan sorawlar Elshige aldınnan jiberiledi.",
               "Post your best question on the event page: others can vote it up ▲, and the most popular questions are sent to the Ambassador in advance.",
               "Eng yaxshi savolingizni tadbir sahifasiga yozing: boshqalar unga ▲ ovoz beradi, eng ko‘p ovoz olgan savollar elchiga oldindan yuboriladi.",
               "Напишите лучший вопрос на странице мероприятия: другие могут проголосовать за него ▲, а самые популярные вопросы заранее отправят послу."),
 "q_send_b": L("Soraw jiberiw hám dawıs beriw", "Send & vote on questions", "Savol yuborish va ovoz berish", "Отправить и голосовать"),
 "in_d": L("{d} kún {h} saat qaldı", "in {d} days {h} hours", "{d} kun {h} soat qoldi", "через {d} дн. {h} ч"),
 "dl_h": L("Arza tapsırıw múddeti", "Application deadline", "Ariza topshirish muddati", "Срок подачи заявок"),
 "dl_exp": L("kútilip atır · 15-yanvar, 14:00 CET = Tashkent 18:00", "expected · 15 January, 14:00 CET = 18:00 Tashkent", "kutilmoqda · 15-yanvar, 14:00 CET = Toshkent 18:00", "ожидается · 15 января, 14:00 CET = 18:00 Ташкент"),
 "dl_ok": L("2027-jıl 1-fevral (15-yanvardan uzaytıldı)", "1 February 2027 (extended from 15 January)", "2027-yil 1-fevral (15-yanvardan uzaytirildi)", "1 февраля 2027 (продлён с 15 января)"),
 "dl_days": L("kún qaldı", "days left", "kun qoldi", "дн. осталось"),
 "dl_news": L("Rásmiy sayt, 22-dekabr 2026: 2027/28 ushın arza múddeti 2027-jıl 1-fevralǵa shekem uzaytıldı. Rásmiy sayt 23-dekabrden 4-yanvarǵa shekem waqıtsha islemeydi, biraq arza platforması (apply.stipendiumhungaricum.hu) ashıq.", "Official site, 22 December 2026: the 2027/28 deadline is now 1 February 2027. The main site is down from 23 December to 4 January, but the application platform (apply.stipendiumhungaricum.hu) stays open.", "Rasmiy sayt, 22-dekabr 2026: 2027/28 uchun ariza muddati 2027-yil 1-fevralgacha uzaytirildi. Rasmiy sayt 23-dekabrdan 4-yanvargacha vaqtincha ishlamaydi, lekin ariza platformasi (apply.stipendiumhungaricum.hu) ochiq.", "Официальный сайт, 22 декабря 2026: срок подачи на 2027/28 продлён до 1 февраля 2027. Основной сайт не работает с 23 декабря по 4 января, но платформа для заявок (apply.stipendiumhungaricum.hu) открыта."),
 "nav": L(("Ushırasıw", "Grant", "Basqıshlar", "Baǵdarlar", "Universitetler", "Turmıs", "Sorawlar", "Hújjetler", "Baylanıs"),
          ("Meeting", "Scholarship", "Steps", "Fields", "Universities", "Life", "Questions", "Documents", "Contacts"),
          ("Uchrashuv", "Grant", "Bosqichlar", "Yo‘nalishlar", "Universitetlar", "Hayot", "Savollar", "Hujjatlar", "Aloqa"),
          ("Встреча", "Стипендия", "Этапы", "Направления", "Университеты", "Жизнь", "Вопросы", "Документы", "Контакты")),

 "meet_h": L("Ushırasıw haqqında", "About the meeting", "Uchrashuv haqida", "О встрече"),
 "meet_who": L("Elshi kim?", "Who is the Ambassador?", "Elchi kim?", "Кто посол?"),
 "meet_who_p": L("Jójef Rója — Vengriyanıń Ózbekstandaǵı Tóteninshe hám Tolıq huqıqlı Elshisi (2023-jıl sentyabrden), Túrkmenstanda da elshi. Elshixana Tashkentte 2016-jılı ashılǵan.",
                 "József Rózsa is Hungary's Ambassador Extraordinary and Plenipotentiary to Uzbekistan (since September 2023) and also to Turkmenistan. The embassy in Tashkent opened in 2016.",
                 "Jojef Roja — Vengriyaning O‘zbekistondagi Favqulodda va Muxtor elchisi (2023-yil sentyabrdan), Turkmanistonda ham elchi. Elchixona Toshkentda 2016-yilda ochilgan.",
                 "Йожеф Рожа — Чрезвычайный и Полномочный посол Венгрии в Узбекистане (с сентября 2023 года), также посол в Туркменистане. Посольство в Ташкенте открылось в 2016 году."),
 "ask_amb": L("Elshiden soraw kerek", "Ask the Ambassador", "Elchidan so‘rang", "Спрашивайте посла"),
 "ask_amb_l": L(("Vengriyada studentlik turmısı qanday", "Nege Vengriyada oqıw kerek", "Grant hám tańlaw haqqında ulıwma sorawlar", "Viza, qawipsizlik, mádeniyat"),
                ("What student life in Hungary is like", "Why Hungary is a good place to study", "General questions about the scholarship and selection", "Visas, safety, culture"),
                ("Vengriyada talabalik hayoti qanday", "Nega Vengriyada o‘qish kerak", "Grant va tanlov haqida umumiy savollar", "Viza, xavfsizlik, madaniyat"),
                ("Какая студенческая жизнь в Венгрии", "Почему стоит учиться именно в Венгрии", "Общие вопросы о стипендии и отборе", "Визы, безопасность, культура")),
 "ask_uni": L("Universitetten soraw kerek", "Ask the university", "Universitetdan so‘rang", "Спрашивайте университет"),
 "ask_uni_l": L(("Belgili bir baǵdarlamanıń mazmunı", "Kiriw imtixanınıń túri hám temaları", "Til sertifikatına talap (IELTS balı)", "Pánler, praktika, laboratoriyalar"),
                ("What a particular programme includes", "The entrance exam format and topics", "The language certificate needed (IELTS score)", "Courses, internships, labs"),
                ("Muayyan dastur nimalardan iborat", "Kirish imtihoni turi va mavzulari", "Til sertifikatiga talab (IELTS bali)", "Fanlar, amaliyot, laboratoriyalar"),
                ("Что входит в конкретную программу", "Формат и темы вступительного экзамена", "Требования к языковому сертификату (балл IELTS)", "Предметы, практика, лаборатории")),
 "ask_note": L("Bul bólistiriw elshixananıń ózi jazǵan xatınan alındı: programma boyınsha anıq sorawlar — universitetke, onıń saytında kórsetilgen baylanıslar arqalı.",
               "This split comes from the embassy's own letter: specific questions about a programme go to the university, through the contacts on its website.",
               "Bu taqsimot elchixonaning o‘z xatidan olindi: dastur bo‘yicha aniq savollar — universitetga, uning saytidagi aloqalar orqali.",
               "Это разделение — из письма самого посольства: конкретные вопросы о программе задают университету через контакты на его сайте."),

 "what_h": L("Grant ne beredi?", "What does the scholarship cover?", "Grant nimalarni qoplaydi?", "Что покрывает стипендия?"),
 "what_p": L("Stipendium Hungaricum — Vengriya húkimetiniń 2013-jıldan berli islep kiyatırǵan granti. Onı Tempus Public Foundation basqaradı. Ózbekstan tárepinen koordinator — Joqarı bilimlendiriw, ilim hám innovaciyalar ministrligi.",
             "Stipendium Hungaricum is the Hungarian Government's scholarship, running since 2013 and managed by the Tempus Public Foundation. The coordinator on the Uzbek side is the Ministry of Higher Education, Science and Innovation.",
             "Stipendium Hungaricum — Vengriya hukumatining 2013-yildan beri ishlab kelayotgan granti. Uni Tempus Public Foundation boshqaradi. O‘zbekiston tomonidan koordinator — Oliy ta’lim, fan va innovatsiyalar vazirligi.",
             "Stipendium Hungaricum — стипендия правительства Венгрии, действует с 2013 года, её администрирует Tempus Public Foundation. Координатор с узбекской стороны — Министерство высшего образования, науки и инноваций."),
 "ben": [
  ("🎓", L("Oqıw haqı — 0", "Tuition: free", "O‘qish to‘lovi — 0", "Обучение — бесплатно"),
   L("Oqıw tólemi tolıq kesiledi, oqıw juwmaqlanǵansha.", "Full exemption from tuition fees until you finish.", "O‘qish to‘lovidan to‘liq ozod qilinasiz, o‘qish tugaguncha.", "Полное освобождение от платы за обучение до конца учёбы.")),
  ("💶", L("Aylıq 43 700 forint", "HUF 43,700 a month", "Oyiga 43 700 forint", "43 700 форинтов в месяц"),
   L("≈ 120 evro, jılına 12 ay (bakalavr, magistr). PhD: 140 000–180 000 forint.", "≈ EUR 120, 12 months a year (bachelor's, master's). PhD: HUF 140,000–180,000.", "≈ 120 yevro, yiliga 12 oy (bakalavr, magistr). PhD: 140 000–180 000 forint.", "≈ 120 евро, 12 месяцев в году (бакалавриат, магистратура). PhD: 140 000–180 000 форинтов.")),
  ("🏠", L("Jataqxana yamasa 40 000 forint", "Dorm place or HUF 40,000", "Yotoqxona yoki 40 000 forint", "Общежитие или 40 000 форинтов"),
   L("Biypul jataqxana orını yamasa turaq-jay ushın ayına ≈ 110 evro.", "A free dormitory place, or ≈ EUR 110 a month towards rent.", "Bepul yotoqxona o‘rni yoki uy-joy uchun oyiga ≈ 110 yevro.", "Бесплатное место в общежитии или ≈ 110 евро в месяц на жильё.")),
  ("🩺", L("Medicinalıq qamsızlandırıw", "Health insurance", "Tibbiy sug‘urta", "Медицинская страховка"),
   L("Vengriya mámleketlik medicinası + jılına 65 000 forintqa shekem qosımsha qamsızlandırıw.", "Hungarian public healthcare plus extra insurance up to HUF 65,000 a year.", "Vengriya davlat tibbiyoti + yiliga 65 000 forintgacha qo‘shimcha sug‘urta.", "Государственная медицина Венгрии + доп. страховка до 65 000 форинтов в год.")),
 ],
 "ben_note": L("Bul tólemler turmıs xarajatlarına járdem ǵana — hámmesin qaplamaydı. Úlken qalalarda, ásirese Budapeshtte, 40 000 forint ijara haqın tolıq jappaydı. Jol haqı (aviabilet) grantqa kirmeydi.",
               "These payments only help with living costs; they don't cover everything. In big cities, especially Budapest, HUF 40,000 won't pay the full rent. Flights are not included.",
               "Bu to‘lovlar faqat yashash xarajatlariga yordam — hammasini qoplamaydi. Katta shaharlarda, ayniqsa Budapeshtda, 40 000 forint ijarani to‘liq qoplamaydi. Aviachipta grantga kirmaydi.",
               "Эти выплаты лишь помогают с расходами и не покрывают всё. В крупных городах, особенно в Будапеште, 40 000 форинтов не хватит на полную аренду. Перелёт не входит."),
 "lvl_h": L("Dárejeler", "Levels", "Darajalar", "Уровни"),
 "lvl": L("Bakalavr · Magistr · Bir basqıshlı magistr (medicina, 5–6 jıl) · PhD · Qısqa kurslar · Venger tili tayarlıq jılı",
          "Bachelor's · Master's · One-tier master's (medicine, 5–6 years) · PhD · Short courses · Hungarian-language preparatory year",
          "Bakalavr · Magistratura · Yagona magistratura (tibbiyot, 5–6 yil) · PhD · Qisqa kurslar · Venger tili tayyorlov yili",
          "Бакалавриат · Магистратура · Единая магистратура (медицина, 5–6 лет) · PhD · Короткие курсы · Подготовительный год венгерского"),

 "st_h": L("Ózbekstan oqıwshıları qalay tańlanadı", "How Uzbek students are selected", "O‘zbekiston o‘quvchilari qanday tanlanadi", "Как отбирают студентов из Узбекистана"),
 "steps": [
  (L("Dekabr – 1-fevral", "December – 1 February", "Dekabr – 1-fevral", "Декабрь – 1 февраля"),
   L("Onlayn arza", "Apply online", "Onlayn ariza", "Онлайн-заявка"),
   L("Hár kim arzanı ózi apply.stipendiumhungaricum.hu saytında tapsıradı. 2 baǵdarlamaǵa shekem tańlawǵa boladı. Ministrlikke qaǵaz hújjet kerek emes.",
     "Each person applies on apply.stipendiumhungaricum.hu. You can choose up to 2 programmes. No paper documents go to the ministry.",
     "Har kim arizani o‘zi apply.stipendiumhungaricum.hu saytida topshiradi. 2 tagacha dastur tanlash mumkin. Vazirlikka qog‘oz hujjat kerak emas.",
     "Каждый подаёт заявку сам на apply.stipendiumhungaricum.hu. Можно выбрать до 2 программ. В министерство бумажные документы не нужны.")),
  (L("Yanvar–fevral", "January–February", "Yanvar–fevral", "Январь–февраль"),
   L("Vengriya tárepi tekseredi", "The Hungarian side reviews", "Vengriya tomoni tekshiradi", "Проверка венгерской стороной"),
   L("Arzalar aldın ala qaralıp, dizim Ózbekstan Joqarı bilimlendiriw ministrligine jiberiledi.",
     "Applications get a first review, then the list goes to Uzbekistan's Ministry of Higher Education.",
     "Arizalar dastlab ko‘rib chiqiladi va ro‘yxat O‘zbekiston Oliy ta’lim vazirligiga yuboriladi.",
     "Заявки проходят предварительную проверку, затем список отправляют в Министерство высшего образования Узбекистана.")),
  (L("Fevral", "February", "Fevral", "Февраль"),
   L("Ministrlik reytingi", "Ministry ranking", "Vazirlik reytingi", "Рейтинг министерства"),
   L("Ministrlik kandidatlardı Ózbekstannıń ustın baǵdarlarına qaray tártipke saladı. Shet til bilimi de esapqa alınadı. Onlayn sáwbet bolıwı múmkin.",
     "The ministry ranks candidates by Uzbekistan's priority fields. Foreign-language skills also count. There may be an online interview.",
     "Vazirlik nomzodlarni O‘zbekistonning ustuvor yo‘nalishlariga qarab tartiblaydi. Chet til bilimi ham hisobga olinadi. Onlayn suhbat bo‘lishi mumkin.",
     "Министерство ранжирует кандидатов по приоритетным для Узбекистана направлениям. Учитывается и знание иностранного языка. Возможно онлайн-собеседование.")),
  (L("Mart–may", "March–May", "Mart–may", "Март–май"),
   L("Universitet imtixanı", "University exams", "Universitet imtihoni", "Экзамены в университет"),
   L("Kandidatlar Vengriya universitetleriniń onlayn imtixanların tapsıradı. Kiriw haqqında sheshimdi universitettiń ózi qabıl etedi.",
     "Candidates sit online exams set by the Hungarian universities. The university itself makes the admission decision.",
     "Nomzodlar Vengriya universitetlarining onlayn imtihonlarini topshiradi. Qabul haqida qarorni universitetning o‘zi chiqaradi.",
     "Кандидаты сдают онлайн-экзамены венгерских университетов. Решение о зачислении принимает сам университет.")),
  (L("Iyun–sentyabr", "June–September", "Iyun–sentyabr", "Июнь–сентябрь"),
   L("Nátiyje hám jolǵa shıǵıw", "Results and travel", "Natija va yo‘lga chiqish", "Результаты и отъезд"),
   L("Nátiyjeler jaz basında járiyalanadı (2026-jılı — 30-iyun). Keyin viza, medicinalıq anıqlama hám sentyabrde oqıw baslanadı.",
     "Results come in early summer (30 June in 2026). Then the visa, the medical certificate, and studies start in September.",
     "Natijalar yoz boshida e’lon qilinadi (2026-yilda — 30-iyun). Keyin viza, tibbiy ma’lumotnoma va sentyabrda o‘qish boshlanadi.",
     "Результаты — в начале лета (в 2026 году — 30 июня). Затем виза, медсправка, а в сентябре начинается учёба.")),
 ],
 "st_note": L("Sáneler 2027/28 rásmiy shaqırıwı boyınsha. Arza múddeti 1-fevralǵa uzaytıldı, sonlıqtan keyingi basqıshlar da jılısıwı múmkin — portaldan tekserip barıń. Arzanı 18 jasqa tolatuǵın (31-avgustqa shekem) hár bir puqara bere aladı — 11-klass oqıwshıları da.",
              "Dates follow the official 2027/28 call. The application deadline was moved to 1 February, so later stages may move too: keep checking the portal. You must turn 18 by 31 August of the start year, so grade 11 students can apply.",
              "Sanalar 2027/28 rasmiy e’loni bo‘yicha. Ariza muddati 1-fevralga uzaytirildi, shuning uchun keyingi bosqichlar ham surilishi mumkin — portaldan tekshirib boring. 31-avgustgacha 18 yoshga to‘ladigan har bir fuqaro ariza bera oladi — 11-sinf o‘quvchilari ham.",
              "Даты — по официальному объявлению на 2027/28. Срок подачи перенесён на 1 февраля, поэтому следующие этапы тоже могут сдвинуться — следите за порталом. К 31 августа года начала учёбы нужно достичь 18 лет, так что ученики 11 класса могут подавать."),

 "f_h": L("Ózbekstan ushın ustın baǵdarlar", "Priority fields for Uzbekistan", "O‘zbekiston uchun ustuvor yo‘nalishlar", "Приоритетные направления для Узбекистана"),
 "f_p": L("Ministrlik reyting dúzgende usı baǵdarlarǵa ústinlik beredi. Mektebimiz anıq hám tábiyiy pánlerge qánigelesken — bul siz ushın úlken imkaniyat.",
          "The ministry gives these fields priority when it ranks candidates. Our school specialises in exact and natural sciences, which is a real advantage for you.",
          "Vazirlik reyting tuzishda shu yo‘nalishlarga ustunlik beradi. Maktabimiz aniq va tabiiy fanlarga ixtisoslashgan — bu siz uchun katta imkoniyat.",
          "Министерство отдаёт приоритет этим направлениям при ранжировании. Наша школа специализируется на точных и естественных науках — это ваше преимущество."),
 "finder_h": L("Qaysı baǵdar sizge say? Súyikli pánlerińizdi tańlań", "Which field suits you? Pick your favourite subjects", "Qaysi yo‘nalish sizga mos? Sevimli fanlaringizni tanlang", "Какое направление вам подходит? Выберите любимые предметы"),
 "finder_res": L("Usınıs etilgen baǵdarlar", "Suggested fields", "Tavsiya etilgan yo‘nalishlar", "Подходящие направления"),
 "finder_none": L("Joqarıdan keminde bir pán tańlań.", "Pick at least one subject above.", "Yuqoridan kamida bitta fan tanlang.", "Выберите хотя бы один предмет выше."),
 "finder_go": L("Usı baǵdarlardaǵı universitetler ↓", "Universities for these fields ↓", "Shu yo‘nalishdagi universitetlar ↓", "Университеты по этим направлениям ↓"),

 "u_h": L("Qatnasıwshı universitetler", "Participating universities", "Ishtirokchi universitetlar", "Университеты-участники"),
 "u_p": L("Arza portalında {n} oqıw orını bar. Qala yamasa baǵdar boyınsha súzgiń, kartadaǵı noqatqa basıń.", "The application portal lists {n} institutions. Filter by city or field, or tap a dot on the map.", "Ariza portalida {n} ta o‘quv muassasasi bor. Shahar yoki yo‘nalish bo‘yicha saralang, xaritadagi nuqtaga bosing.", "На портале заявок {n} учебных заведений. Фильтруйте по городу или направлению, или нажмите точку на карте."),
 "u_all": L("Hámmesi", "All", "Hammasi", "Все"),
 "u_city": L("Qala", "City", "Shahar", "Город"),
 "u_search": L("Universitet atı…", "University name…", "Universitet nomi…", "Название университета…"),
 "u_cnt": L("{n} universitet", "{n} universities", "{n} ta universitet", "Университетов: {n}"),
 "u_site": L("Sayt", "Website", "Sayt", "Сайт"),
 "u_portal": L("Baǵdarlamalar", "Programmes", "Dasturlar", "Программы"),
 "u_note": L("Baǵdar belgileri ulıwma baǵdar ushın. Anıq baǵdarlamalar hám olardıń Ózbekstan ushın ashıq ekenin portalda tekseriń.", "Field tags are a general guide. Check the exact programmes, and whether they are open to Uzbek citizens, on the portal.", "Yo‘nalish belgilari umumiy yo‘l-yo‘riq uchun. Aniq dasturlar va ular O‘zbekiston uchun ochiqligini portalda tekshiring.", "Метки направлений — ориентир. Точные программы и их доступность для граждан Узбекистана проверяйте на портале."),
 "map_cap": L("Vengriya: qatnasıwshı universitetler bar qalalar", "Hungary: cities with participating universities", "Vengriya: ishtirokchi universitetlar joylashgan shaharlar", "Венгрия: города с университетами-участниками"),

 "life_h": L("Vengriyada turmıs", "Life in Hungary", "Vengriyada hayot", "Жизнь в Венгрии"),
 "facts": [
  (L("Paytaxt", "Capital", "Poytaxt", "Столица"), L("Budapesht", "Budapest", "Budapesht", "Будапешт")),
  (L("Til", "Language", "Til", "Язык"), L("Venger tili; oqıw — inglis tilinde", "Hungarian; studies in English", "Venger tili; o‘qish — ingliz tilida", "Венгерский; учёба — на английском")),
  (L("Pul", "Currency", "Pul", "Валюта"), L("Forint (HUF)", "Forint (HUF)", "Forint (HUF)", "Форинт (HUF)")),
  (L("Waqıt", "Time", "Vaqt", "Время"), L("Tashkentten 4 saat artta (jazda 3)", "4 hours behind Tashkent (3 in summer)", "Toshkentdan 4 soat orqada (yozda 3)", "На 4 часа меньше Ташкента (летом на 3)")),
  (L("Viza", "Visa", "Viza", "Виза"), L("ES hám Shengen eli — studentlik turaq ruqsatı", "EU and Schengen member: student residence permit", "YeI va Shengen a’zosi — talabalik yashash ruxsatnomasi", "Член ЕС и Шенгена — студенческий вид на жительство")),
  (L("Elshixana", "Embassy", "Elchixona", "Посольство"), L("Tashkentte, 2016-jıldan", "In Tashkent since 2016", "Toshkentda, 2016-yildan", "В Ташкенте с 2016 года")),
 ],
 "life_p": L("Birinshi jılı inglis tilinde oqıytuǵın bakalavr hám magistr studentleri venger tili hám mádeniyatı kursın májbúriy oqıydı. Oǵan qatnaspasa, stipendiya azayadı.",
             "In the first year, every bachelor's and master's student taught in English must take a Hungarian language and culture course. Skipping it reduces the stipend.",
             "Birinchi yili ingliz tilida o‘qiydigan bakalavr va magistr talabalari venger tili va madaniyati kursini majburiy o‘qiydi. Qatnashmasa, stipendiya kamayadi.",
             "На первом курсе все студенты бакалавриата и магистратуры на английском обязательно проходят курс венгерского языка и культуры. Пропуск уменьшает стипендию."),
 "gal": [
  ("parl", L("Budapesht, Parlament úyi — Dunay boyında", "Budapest: the Parliament on the Danube", "Budapesht, Parlament binosi — Dunay bo‘yida", "Будапешт: здание Парламента на Дунае")),
  ("bme", L("BME — Budapesht texnologiya hám ekonomika universiteti", "BME, Budapest University of Technology and Economics", "BME — Budapesht texnologiya va iqtisodiyot universiteti", "BME — Будапештский университет технологии и экономики")),
  ("semm", L("Semmelweis — medicina universiteti, Budapesht", "Semmelweis University of medicine, Budapest", "Semmelweis — tibbiyot universiteti, Budapesht", "Медицинский университет Земмельвайса, Будапешт")),
  ("deb", L("Debrecen universitetiniń bas imaratı", "University of Debrecen, main building", "Debrecen universiteti bosh binosi", "Главное здание Дебреценского университета")),
  ("szeg", L("Segedtegi Dom maydanı — universitet qalası", "Dóm Square in Szeged, a university city", "Segeddagi Dom maydoni — universitet shahri", "Соборная площадь в Сегеде — университетском городе")),
  ("pecs", L("Pech — Vengriyanıń eń áyyemgi universitet qalası", "Pécs, home of Hungary's first university", "Pech — Vengriyaning eng qadimgi universitet shahri", "Печ — город первого университета Венгрии")),
  ("bal", L("Balaton kóli — Oraylıq Evropanıń eń úlken kóli", "Lake Balaton, Central Europe's largest lake", "Balaton ko‘li — Markaziy Yevropaning eng katta ko‘li", "Озеро Балатон — крупнейшее в Центральной Европе")),
  ("mkt", L("Budapeshttiń Úlken bazarı", "Budapest's Great Market Hall", "Budapeshtning Katta bozori", "Центральный рынок Будапешта")),
 ],

 "q_h": L("Ushırasıwǵa sorawlarımdı tayarlayman", "Prepare my questions for the meeting", "Uchrashuvga savollarimni tayyorlayman", "Готовлю вопросы к встрече"),
 "q_p": L("Unaǵan sorawlarıńızdı belgileń yamasa óz sorawıńızdı jazıń. Dizim usı qurılmada saqlanadı — keyin kóshirip alıń yamasa Telegram arqalı klass basshıǵa jiberiń.",
          "Tick the questions you like or write your own. Your list is saved on this device: copy it or send it to your class teacher on Telegram.",
          "Yoqqan savollaringizni belgilang yoki o‘z savolingizni yozing. Ro‘yxat shu qurilmada saqlanadi — keyin nusxa oling yoki Telegram orqali sinf rahbariga yuboring.",
          "Отметьте понравившиеся вопросы или напишите свой. Список сохраняется на этом устройстве — скопируйте его или отправьте классному руководителю в Telegram."),
 "q_own": L("Óz sorawım…", "My own question…", "O‘z savolim…", "Мой вопрос…"),
 "q_add": L("Qosıw", "Add", "Qo‘shish", "Добавить"),
 "q_mine": L("Meniń sorawlarım", "My questions", "Mening savollarim", "Мои вопросы"),
 "q_empty": L("Ele soraw tańlanbadı.", "No questions yet.", "Hali savol tanlanmadi.", "Пока нет вопросов."),
 "q_copy": L("Kóshiriw", "Copy", "Nusxa olish", "Копировать"),
 "q_copied": L("Kóshirildi ✓", "Copied ✓", "Nusxa olindi ✓", "Скопировано ✓"),
 "q_tg": L("Telegramda jiberiw", "Send on Telegram", "Telegramda yuborish", "Отправить в Telegram"),
 "q_clear": L("Tazalaw", "Clear", "Tozalash", "Очистить"),
 "q_uni": L("universitetke", "for the university", "universitetga", "университету"),
 "q_uni_t": L("Bul sorawdı universitetke bergen jaqsı", "Better to ask the university this one", "Bu savolni universitetga bergan ma’qul", "Этот вопрос лучше задать университету"),
 "q_title": L("Stipendium Hungaricum: sorawlarım", "Stipendium Hungaricum: my questions", "Stipendium Hungaricum: savollarim", "Stipendium Hungaricum: мои вопросы"),
 "q_tip": L("Keńes: soraw qısqa bolsın, atıńız hám klassıńızdı aytıń, bir adam 1–2 soraw beredi. Ushırasıw inglis tilinde bolıwı múmkin — sorawıńızdı inglisshe de tayarlań.",
            "Tip: keep it short, say your name and class, and ask 1–2 questions each. The meeting may be in English, so prepare your question in English too.",
            "Maslahat: savol qisqa bo‘lsin, ismingiz va sinfingizni ayting, har kim 1–2 savol bersin. Uchrashuv ingliz tilida bo‘lishi mumkin — savolingizni inglizchada ham tayyorlang.",
            "Совет: вопрос — коротко, назовите имя и класс, по 1–2 вопроса на человека. Встреча может быть на английском — подготовьте вопрос и на английском."),

 "q_tip_done": L("Keńes: soraw qısqa bolsın, atıńız hám klassıńızdı jazıń. Universitetke jazǵanda sorawıńızdı inglisshe tayarlań.",
                 "Tip: keep it short and give your name and class. When you write to a university, prepare your question in English.",
                 "Maslahat: savol qisqa bo‘lsin, ismingiz va sinfingizni yozing. Universitetga yozganda savolingizni inglizcha tayyorlang.",
                 "Совет: пишите коротко, укажите имя и класс. Для университета подготовьте вопрос на английском."),

 "d_h": L("Hújjetler tayarlıǵı", "Document checklist", "Hujjatlar tayyorgarligi", "Чек-лист документов"),
 "d_p": L("Arza múddetke shekem tolıq bolıwı kerek. Tayar bolǵanların belgileń — progress usı qurılmada saqlanadı.", "Your application must be complete by the deadline. Tick what is ready; progress is saved on this device.", "Ariza muddatgacha to‘liq bo‘lishi kerak. Tayyorlarini belgilang — progress shu qurilmada saqlanadi.", "Заявка должна быть полной к сроку. Отмечайте готовое — прогресс сохраняется на этом устройстве."),
 "d_ready": L("tayar", "ready", "tayyor", "готово"),
 "docs": [
  ("pass", L("Pasport (yamasa ID-karta) skanı", "Passport (or ID card) scan", "Pasport (yoki ID-karta) skani", "Скан паспорта (или ID-карты)"), L("Atıńızdı pasporttaǵıday latın háriplerinde jazıń", "Type your name exactly as in the passport, in Latin letters", "Ismingizni pasportdagidek lotin harflarida yozing", "Имя — точно как в паспорте, латиницей")),
  ("cert", L("Mektep attestatı + notarial awdarma", "School certificate + notarised translation", "Maktab attestati + notarial tarjima", "Аттестат + нотариальный перевод"), L("Inglisshe awdarma kerek; bitirmegen bolsańız — deklaraciya, 1-avgustqa shekem júkleysiz", "An English translation is needed; if you haven't graduated yet, upload a declaration and the certificate by 1 August", "Inglizcha tarjima kerak; hali bitirmagan bo‘lsangiz — deklaratsiya, attestatni 1-avgustgacha yuklaysiz", "Нужен перевод на английский; если ещё не окончили — декларация, аттестат загрузить до 1 августа")),
  ("tran", L("Bahalar vedomostı (transcript)", "Transcript of grades", "Baholar vedomosti (transcript)", "Выписка оценок (transcript)"), L("Barlıq tamamlanǵan jıllar ushın; múddetten keyin júklep bolmaydı", "For all completed years; cannot be uploaded after the deadline", "Barcha tugallangan yillar uchun; muddatdan keyin yuklab bo‘lmaydi", "За все оконченные годы; после срока загрузить нельзя")),
  ("lang", L("Til sertifikatı (IELTS hám t.b.)", "Language certificate (IELTS etc.)", "Til sertifikati (IELTS va b.)", "Языковой сертификат (IELTS и др.)"), L("Minimal ball universitetke baylanıslı — baǵdarlama betinen tekseriń", "The minimum score depends on the university; check the programme page", "Minimal ball universitetga bog‘liq — dastur sahifasidan tekshiring", "Минимальный балл зависит от университета — смотрите страницу программы")),
  ("moti", L("Motivaciya xatı", "Motivation letter", "Motivatsiya xati", "Мотивационное письмо"), L("Universitetke qaratıp jazıń, sáne hám qolıńızdı qoyıń, belgi sheginen aspań", "Address it to the Hungarian university, date and sign it, respect the character limit", "Universitetga qaratib yozing, sana va imzo qo‘ying, belgi chegarasidan oshmang", "Адресуйте университету, поставьте дату и подпись, соблюдайте лимит знаков")),
  ("photo", L("Rásmiy foto", "Formal photo", "Rasmiy foto", "Официальное фото"), L("Júzińiz anıq kóriniwi kerek", "Your face must be clearly visible", "Yuzingiz aniq ko‘rinishi kerak", "Лицо должно быть хорошо видно")),
  ("mail", L("Turaqlı Gmail pochta", "A Gmail address you will keep", "Doimiy Gmail pochta", "Постоянная почта Gmail"), L("Universitetler sizge tikkeley jazadı — «Messages» bólimin úzliksiz tekseriń", "Universities will write to you directly; check the Messages section often", "Universitetlar sizga to‘g‘ridan-to‘g‘ri yozadi — «Messages» bo‘limini doim tekshiring", "Университеты пишут напрямую — регулярно проверяйте раздел Messages")),
  ("med", L("Medicinalıq anıqlama (keyin)", "Medical certificate (later)", "Tibbiy ma’lumotnoma (keyinroq)", "Медсправка (позже)"), L("Tek grant alǵanlarǵa kerek, Vengriyaǵa alıp barasız", "Only for those who win the scholarship; you bring it to Hungary", "Faqat grant olganlarga kerak, Vengriyaga olib borasiz", "Нужна только стипендиатам, её привозят в Венгрию")),
 ],

 "t_h": L("Etiw kerek / Etpew kerek", "Do's and don'ts", "Qilish kerak / Qilmaslik kerak", "Что делать и чего не делать"),
 "do": L(("Arzanı «Submit» túymesi menen jiberiń — saqlanǵan arza esapqa alınbaydı", "Birinshi tańlawıńızdı oylap qoyıń — ol birinshi qaraladı", "Usınıs xatı soraytuǵın muǵallimlerge aldın ala eskertiń", "Múddetti Tashkent waqtı menen esaplań: 14:00 CET = 18:00"),
          ("Press Submit: a saved application is not considered", "Choose your first choice carefully: it is processed first", "Warn teachers before asking for references (requests can land in spam)", "Count the deadline in Tashkent time: 14:00 CET = 18:00"),
          ("Arizani «Submit» tugmasi bilan yuboring — saqlangan ariza hisobga olinmaydi", "Birinchi tanlovingizni o‘ylab qo‘ying — u birinchi ko‘riladi", "Tavsiyanoma so‘raydigan o‘qituvchilarni oldindan ogohlantiring", "Muddatni Toshkent vaqti bilan hisoblang: 14:00 CET = 18:00"),
          ("Нажмите Submit — сохранённая заявка не рассматривается", "Первый выбор продумайте: его рассматривают первым", "Предупредите учителей перед запросом рекомендаций (письма попадают в спам)", "Считайте срок по Ташкенту: 14:00 CET = 18:00")),
 "dont": L(("Bir neshe akkaunt ashpań — arza avtomat túrde biykarlanadı", "Ózbekstan ushın ashıq bolmaǵan baǵdarlamanı tańlamań", "Venger tilinde oqıwdı tek tolıq bilseńiz ǵana tańlań", "Múddetten keyin baǵdarlamanı ózgertiwge bolmaydı"),
            ("Don't open several accounts: that means automatic rejection", "Don't pick a programme that isn't open to Uzbek citizens", "Only choose Hungarian-taught study if you are fluent", "You can't change the programme after the deadline"),
            ("Bir nechta akkaunt ochmang — ariza avtomatik rad etiladi", "O‘zbekiston uchun ochiq bo‘lmagan dasturni tanlamang", "Venger tilida o‘qishni faqat to‘liq bilsangiz tanlang", "Muddatdan keyin dasturni o‘zgartirib bo‘lmaydi"),
            ("Не создавайте несколько аккаунтов — автоматический отказ", "Не выбирайте программу, закрытую для граждан Узбекистана", "Обучение на венгерском — только если свободно владеете языком", "После срока программу изменить нельзя")),

 "c_h": L("Baylanıslar hám rásmiy siltemeler", "Contacts and official links", "Aloqa va rasmiy havolalar", "Контакты и официальные ссылки"),
 "c_emb": L("Vengriyanıń Tashkenttegi Elshixanası", "Embassy of Hungary in Tashkent", "Vengriyaning Toshkentdagi elchixonasi", "Посольство Венгрии в Ташкенте"),
 "c_addr": L("100057, Tashkent, Bog‘iravon kóshesi, 63–65", "63–65 Bogiravon Street, Tashkent 100057", "100057, Toshkent, Bog‘iravon ko‘chasi, 63–65", "100057, Ташкент, ул. Богиравон, 63–65"),
 "c_tpf": L("Tempus Public Foundation (Vengriya koordinatorı)", "Tempus Public Foundation (Hungarian coordinator)", "Tempus Public Foundation (Vengriya koordinatori)", "Tempus Public Foundation (венгерский координатор)"),
 "c_min": L("Joqarı bilimlendiriw, ilim hám innovaciyalar ministrligi", "Ministry of Higher Education, Science and Innovation", "Oliy ta’lim, fan va innovatsiyalar vazirligi", "Министерство высшего образования, науки и инноваций"),
 "c_min_p": L("Isenim telefonı: 1006. Ministrlik SH pitkeriwshileriniń baylanısların beriwi múmkin (alumni tarmaǵı ele dúzilmegen).", "Hotline: 1006. The ministry may share contacts of SH graduates (an alumni network doesn't exist yet).", "Ishonch telefoni: 1006. Vazirlik SH bitiruvchilarining kontaktlarini berishi mumkin (alumni tarmog‘i hali tuzilmagan).", "Горячая линия: 1006. Министерство может дать контакты выпускников SH (сети выпускников пока нет)."),
 "c_links": L("Paydalı siltemeler", "Useful links", "Foydali havolalar", "Полезные ссылки"),
 "c_counsel": L("Sorawlar bar bolsa — mektep másláhátshisine jazıń", "Questions? Write to the school's career counsellor", "Savollar bo‘lsa — maktab karyera maslahatchisiga yozing", "Есть вопросы — напишите школьному карьерному консультанту"),
 "src": L("Derekler hám foto avtorları", "Sources and photo credits", "Manbalar va foto mualliflari", "Источники и авторы фото"),
 "checked": L("Maǵlıwmatlar 2026-jıl 4-dekabrde, múddet hám tólemler 25-dekabrde tekserildi. Grant shártleri jıl sayın ózgeriwi múmkin — arza beriwden aldın rásmiy saytta tekseriń.", "Information checked on 4 December 2026; deadline and amounts on 25 December. Terms can change every year, so check the official site before applying.", "Ma’lumotlar 2026-yil 4-dekabrda, muddat va to‘lovlar 25-dekabrda tekshirildi. Grant shartlari yil sayin o‘zgarishi mumkin — ariza berishdan oldin rasmiy saytda tekshiring.", "Информация проверена 4 декабря 2026 года, срок и суммы — 25 декабря. Условия могут меняться каждый год — перед подачей сверьтесь с официальным сайтом."),
}

FIELDS = {  # key: (icon, name x4, priority for Uzbekistan)
 "eng": ("⚙️", L("Injenerlik hám texnika", "Engineering & technology", "Muhandislik va texnika", "Инженерия и технологии"), 1),
 "it": ("💻", L("IT hám jasalma intellekt", "IT & artificial intelligence", "IT va sun’iy intellekt", "IT и искусственный интеллект"), 1),
 "med": ("🩺", L("Medicina hám farmaciya", "Medicine & pharmacy", "Tibbiyot va farmatsevtika", "Медицина и фармация"), 1),
 "sci": ("🧪", L("Ximiya, fizika, biotexnologiya", "Chemistry, physics, biotech", "Kimyo, fizika, biotexnologiya", "Химия, физика, биотехнологии"), 1),
 "ener": ("⚡", L("Energetika, geologiya", "Energy & geology", "Energetika, geologiya", "Энергетика и геология"), 1),
 "agr": ("🌾", L("Awıl xojalıǵı, veterinariya", "Agriculture & veterinary", "Qishloq xo‘jaligi, veterinariya", "Агро и ветеринария"), 0),
 "econ": ("📈", L("Ekonomika hám biznes", "Economics & business", "Iqtisodiyot va biznes", "Экономика и бизнес"), 0),
 "hum": ("📚", L("Gumanitar hám social", "Humanities & social", "Gumanitar va ijtimoiy", "Гуманитарные и социальные"), 0),
 "arts": ("🎨", L("Óner, muzıka, dizayn", "Arts, music, design", "San’at, musiqa, dizayn", "Искусство, музыка, дизайн"), 0),
}
SUBJ = {  # school subject -> fields
 "ma": (L("Matematika", "Maths", "Matematika", "Математика"), ["eng", "it", "econ"]),
 "fiz": (L("Fizika", "Physics", "Fizika", "Физика"), ["eng", "ener", "sci"]),
 "kim": (L("Ximiya", "Chemistry", "Kimyo", "Химия"), ["sci", "med", "ener"]),
 "bio": (L("Biologiya", "Biology", "Biologiya", "Биология"), ["med", "sci", "agr"]),
 "inf": (L("Informatika", "Computer science", "Informatika", "Информатика"), ["it", "eng"]),
 "en": (L("Inglis tili", "English", "Ingliz tili", "Английский"), ["hum", "econ"]),
 "geo": (L("Geografiya", "Geography", "Geografiya", "География"), ["ener", "agr"]),
 "art": (L("Sızılma, muzıka", "Drawing, music", "Chizmachilik, musiqa", "Черчение, музыка"), ["arts", "eng"]),
}

CITIES = {  # name, lat, lon
 "bud": ("Budapest", 47.50, 19.04), "deb": ("Debrecen", 47.53, 21.63), "sze": ("Szeged", 46.25, 20.15),
 "pec": ("Pécs", 46.07, 18.23), "gyo": ("Győr", 47.69, 17.63), "mis": ("Miskolc", 48.10, 20.78),
 "god": ("Gödöllő", 47.60, 19.36), "kec": ("Kecskemét", 46.91, 19.69), "sop": ("Sopron", 47.68, 16.58),
 "ves": ("Veszprém", 47.09, 17.91), "eger": ("Eger", 47.90, 20.37), "nyi": ("Nyíregyháza", 47.95, 21.72),
 "dun": ("Dunaújváros", 46.96, 18.94), "sar": ("Sárospatak", 48.32, 21.57), "tat": ("Tatabánya", 47.58, 18.39), "vac": ("Vác", 47.78, 19.13),
}
# (name, city, fields, website or "")
UNIS = [
 ("Budapest University of Technology and Economics (BME)", "bud", "eng it sci ener econ", "https://www.bme.hu"),
 ("Semmelweis University", "bud", "med sci", "https://semmelweis.hu"),
 ("Eötvös Loránd University (ELTE)", "bud", "sci it hum", "https://www.elte.hu"),
 ("Óbuda University", "bud", "eng it", "https://uni-obuda.hu"),
 ("Corvinus University of Budapest", "bud", "econ hum", "https://www.uni-corvinus.hu"),
 ("Pázmány Péter Catholic University", "bud", "it hum", "https://ppke.hu"),
 ("University of Veterinary Medicine Budapest", "bud", "agr med", "https://univet.hu"),
 ("Budapest University of Economics and Business", "bud", "econ", "https://uni-bge.hu"),
 ("Budapest Metropolitan University", "bud", "econ arts", "https://www.metropolitan.hu"),
 ("Ludovika University of Public Service", "bud", "hum", "https://www.uni-nke.hu"),
 ("Károli Gáspár University of the Reformed Church", "bud", "hum", "https://www.kre.hu"),
 ("Kodolányi János University", "bud", "econ hum", "https://www.kodolanyi.hu"),
 ("Hungarian University of Sports Science", "bud", "hum", "https://tf.hu"),
 ("Liszt Ferenc Academy of Music", "bud", "arts", "https://zeneakademia.hu"),
 ("Moholy-Nagy University of Art and Design", "bud", "arts", "https://mome.hu"),
 ("Hungarian University of Fine Arts", "bud", "arts", "https://mke.hu"),
 ("Hungarian Dance University", "bud", "arts", ""),
 ("Budapest Circus Arts and Contemporary Dance College", "bud", "arts", ""),
 ("John Wesley Theological College", "bud", "hum", ""),
 ("Dharma Gate Buddhist College", "bud", "hum", ""),
 ("MFA Balassi Preparatory Programme (Hungarian language year)", "bud", "hum", ""),
 ("University of Debrecen", "deb", "med eng it sci agr econ hum", "https://unideb.hu"),
 ("University of Szeged", "sze", "med sci it eng econ hum", "https://u-szeged.hu"),
 ("University of Pécs", "pec", "med eng it sci econ hum arts", "https://pte.hu"),
 ("Széchenyi István University", "gyo", "eng it econ", "https://sze.hu"),
 ("University of Miskolc", "mis", "eng it ener sci econ", "https://www.uni-miskolc.hu"),
 ("Hungarian University of Agriculture and Life Sciences (MATE)", "god", "agr sci eng econ", "https://uni-mate.hu"),
 ("John von Neumann University", "kec", "eng it econ", "https://www.nje.hu"),
 ("University of Sopron", "sop", "eng agr econ", "https://uni-sopron.hu"),
 ("University of Pannonia", "ves", "eng sci it econ", "https://uni-pannon.hu"),
 ("Eszterházy Károly Catholic University", "eger", "sci it hum", "https://uni-eszterhazy.hu"),
 ("University of Nyíregyháza", "nyi", "eng sci agr hum", "https://www.nye.hu"),
 ("University of Dunaújváros", "dun", "eng it econ", "https://uniduna.hu"),
 ("Sárospatak Reformed Theological University", "sar", "hum", ""),
 ("University of Tokaj", "sar", "agr hum", ""),
 ("Edutus University", "tat", "econ", ""),
 ("Apor Vilmos Catholic College", "vac", "hum", ""),
]

QS = [  # (category, question x4, for university?)
 ("life", L("Vengriyada studentler bir ayda shama menen qansha pul jumsaydı?", "Roughly how much does a student spend a month in Hungary?", "Vengriyada talaba bir oyda taxminan qancha pul sarflaydi?", "Сколько примерно тратит студент в месяц в Венгрии?"), 0),
 ("life", L("Qaysı qalada oqıw arzanıraq hám qolaylıraq: Budapesht pe yamasa basqa qala ma?", "Is it cheaper and easier to study in Budapest or in another city?", "Qaysi shaharda o‘qish arzonroq va qulayroq: Budapeshtmi yoki boshqa shahar?", "Где учиться дешевле и удобнее: в Будапеште или в другом городе?"), 0),
 ("life", L("Studentler oqıw menen birge jumıs islese bola ma?", "Can students work part-time while studying?", "Talabalar o‘qish bilan birga ishlasa bo‘ladimi?", "Можно ли студентам подрабатывать во время учёбы?"), 0),
 ("life", L("Vengriyada ózbekstanlı studentler kóp pe? Olar bir-birine járdem bere me?", "Are there many Uzbek students in Hungary? Do they help each other?", "Vengriyada o‘zbekistonlik talabalar ko‘pmi? Ular bir-biriga yordam beradimi?", "Много ли студентов из Узбекистана в Венгрии? Помогают ли они друг другу?"), 0),
 ("life", L("Vengriya qawipsiz el me? Jańa kelgen studentke qanday keńes bereseń?", "Is Hungary safe? What advice would you give a newly arrived student?", "Vengriya xavfsiz davlatmi? Yangi kelgan talabaga qanday maslahat berasiz?", "Безопасна ли Венгрия? Что бы вы посоветовали только что приехавшему студенту?"), 0),
 ("why", L("Nege ózbekstanlı jaslar Vengriyanı tańlawı kerek?", "Why should young people from Uzbekistan choose Hungary?", "Nega o‘zbekistonlik yoshlar Vengriyani tanlashi kerak?", "Почему молодёжи из Узбекистана стоит выбрать Венгрию?"), 0),
 ("why", L("Vengriya diplomı Evropa hám Ózbekstanda tanılama?", "Is a Hungarian degree recognised in Europe and in Uzbekistan?", "Vengriya diplomi Yevropa va O‘zbekistonda tan olinadimi?", "Признаётся ли венгерский диплом в Европе и в Узбекистане?"), 0),
 ("why", L("Vengriya hám Ózbekstan arasında bilimlendiriw boyınsha qanday jańa joybarlar bar?", "What new education projects are there between Hungary and Uzbekistan?", "Vengriya va O‘zbekiston o‘rtasida ta’lim bo‘yicha qanday yangi loyihalar bor?", "Какие новые образовательные проекты есть между Венгрией и Узбекистаном?"), 0),
 ("sel", L("Tańlawda neni kóbirek bahalaydı: bahalardı, IELTS ti me yamasa imtixandı ma?", "What matters most in selection: grades, IELTS or the entrance exam?", "Tanlovda nimaga ko‘proq e’tibor beriladi: baholarga, IELTSga yoki imtihonga?", "Что важнее при отборе: оценки, IELTS или вступительный экзамен?"), 0),
 ("sel", L("Mektepti endi pitkerip atırǵan 11-klass oqıwshısı arza bere ala ma?", "Can a grade 11 student who hasn't graduated yet apply?", "Maktabni endi bitirayotgan 11-sinf o‘quvchisi ariza bera oladimi?", "Может ли подать заявку ученик 11 класса, который ещё не окончил школу?"), 0),
 ("sel", L("Jaqsı motivaciya xatı qanday bolıwı kerek?", "What makes a good motivation letter?", "Yaxshi motivatsiya xati qanday bo‘lishi kerak?", "Каким должно быть хорошее мотивационное письмо?"), 0),
 ("sel", L("Olimpiada jeńimpazlarına yamasa awıl mekteplerinen kelgenlerge qosımsha imkaniyat bar ma?", "Is there any extra chance for olympiad winners or students from rural schools?", "Olimpiada g‘oliblari yoki qishloq maktablaridan kelganlarga qo‘shimcha imkoniyat bormi?", "Есть ли дополнительные шансы у призёров олимпиад или учеников сельских школ?"), 0),
 ("after", L("Oqıwdan keyin Vengriyada jumıs islewge bola ma?", "Can graduates stay and work in Hungary?", "O‘qishdan keyin Vengriyada ishlash mumkinmi?", "Можно ли после учёбы остаться работать в Венгрии?"), 0),
 ("after", L("Grant alǵannan keyin Ózbekstanǵa qaytıw shárt pe?", "Do scholarship holders have to return to Uzbekistan afterwards?", "Grant olgandan keyin O‘zbekistonga qaytish shartmi?", "Обязаны ли стипендиаты потом вернуться в Узбекистан?"), 0),
 ("lang", L("Venger tilin úyreniw qanshelli qıyın? Kúndelikli turmısta inglis tili jeter me?", "How hard is Hungarian? Is English enough for daily life?", "Venger tilini o‘rganish qanchalik qiyin? Kundalik hayotda ingliz tili yetadimi?", "Насколько сложен венгерский? Хватает ли английского в быту?"), 0),
 ("uni", L("BME de injenerlik baǵdarlaması ushın qanday IELTS balı kerek?", "What IELTS score does an engineering programme at BME need?", "BMEda muhandislik dasturi uchun qanday IELTS bali kerak?", "Какой балл IELTS нужен на инженерную программу BME?"), 1),
 ("uni", L("Medicina fakultetine kiriw imtixanı qaysı pánlerden?", "Which subjects are on the medical school entrance exam?", "Tibbiyot fakultetiga kirish imtihoni qaysi fanlardan?", "По каким предметам вступительный экзамен на медицинский?"), 1),
]
QCAT = {"life": L("Turmıs", "Life", "Hayot", "Жизнь"), "why": L("Nege Vengriya", "Why Hungary", "Nega Vengriya", "Почему Венгрия"),
        "sel": L("Tańlaw", "Selection", "Tanlov", "Отбор"), "after": L("Oqıwdan keyin", "After studies", "O‘qishdan keyin", "После учёбы"),
        "lang": L("Til", "Language", "Til", "Язык"), "uni": L("Universitetke", "For the university", "Universitetga", "Университету")}

SOURCES = [
 ("Stipendium Hungaricum — scholarship benefits", "https://stipendiumhungaricum.hu/about/"),
 ("Stipendium Hungaricum — deadline extended to 1 February 2027 (22 Dec 2026)", "https://stipendiumhungaricum.hu/news/application-deadline-extended-to-1-february-2027-important-updates-for-applicants/"),
 ("Call for Applications 2027/28 (PDF)", "https://stipendiumhungaricum.hu/wp-content/uploads/2026/12/BA_MA_OTM_Call_for_Applications_2027_28.pdf"),
 ("Application portal and list of institutions", "https://apply.stipendiumhungaricum.hu/institutions"),
 ("Application Guide 2026/27 (PDF)", "https://stipendiumhungaricum.hu/wp-content/uploads/2025/11/Application_Guide_for_the_Stipendium_Hungaricum_Programme_2026_27_final.pdf"),
 ("Ministry of Higher Education: 110 scholarship holders, quota 200 (18 Aug 2026)", "https://gov.uz/en/edu/news/view/207779"),
 ("Ministry of Higher Education: selection procedure and priority fields", "https://gov.uz/en/edu/news/view/109534"),
 ("Embassy of Hungary in Tashkent — contacts", "https://taskent.mfa.gov.hu/eng/contact/generated"),
 ("Kun.uz: József Rózsa appointed Ambassador (Sept 2023)", "https://kun.uz/en/news/2023/09/25/hungary-appoints-new-ambassador-to-uzbekistan"),
]

# rough outline of Hungary (lon, lat) for the stylised map
OUTLINE = [(16.11, 46.87), (16.42, 46.66), (16.85, 46.42), (17.25, 46.2), (17.65, 45.95), (18.4, 45.75), (18.8, 45.9), (19.0, 45.96), (19.5, 46.17),
           (20.25, 46.13), (20.7, 46.17), (21.2, 46.4), (21.6, 46.9), (21.95, 47.4), (22.3, 47.75), (22.9, 47.97), (22.15, 48.4), (21.7, 48.38),
           (21.0, 48.52), (20.5, 48.5), (20.0, 48.2), (19.5, 48.2), (18.85, 48.05), (18.75, 47.82), (18.0, 47.75), (17.5, 47.87), (17.15, 48.0),
           (17.05, 47.85), (16.85, 47.76), (16.62, 47.76), (16.42, 47.67), (16.65, 47.6), (16.45, 47.4), (16.5, 47.1)]
DANUBE = [(17.15, 48.0), (17.5, 47.87), (18.0, 47.76), (18.75, 47.8), (18.97, 47.79), (19.08, 47.72), (19.06, 47.5), (18.98, 47.2), (18.94, 46.96), (18.88, 46.6), (18.9, 46.3), (18.68, 45.99), (18.82, 45.9)]
LBL = {"nyi": "r", "deb": "l", "sar": "t", "mis": "r", "vac": "t", "god": "r", "bud": "b", "tat": "l", "eger": "l", "dun": "l", "kec": "r", "sze": "r", "pec": "l", "sop": "t", "gyo": "t", "ves": "l"}
def _xy(lon, lat):
    return round((lon - 15.9) * 100, 1), round((48.75 - lat) * 148, 1)


def _map(i):
    pts = " ".join("%s,%s" % _xy(a, b) for a, b in OUTLINE)
    dan = " ".join("%s,%s" % _xy(a, b) for a, b in DANUBE)
    cnt = {}
    for u in UNIS:
        cnt[u[1]] = cnt.get(u[1], 0) + 1
    dots = ""
    for k, (n, la, lo) in CITIES.items():
        x, y = _xy(lo, la)
        r = 9 + min(cnt.get(k, 0), 21) * .55
        pos = LBL.get(k, "r")
        lx, ly, anc = {"r": (x + r + 5, y + 4, "start"), "l": (x - r - 5, y + 4, "end"), "t": (x, y - r - 6, "middle"), "b": (x, y + r + 16, "middle")}[pos]
        dots += (f'<g class="hu-city" data-c="{k}" tabindex="0" role="button" aria-label="{n}: {cnt.get(k, 0)}">'
                 f'<circle cx="{x}" cy="{y}" r="{r:.1f}"/><text x="{x}" y="{y + 4}" class="hu-cn">{cnt.get(k, 0)}</text>'
                 f'<text x="{lx}" y="{ly}" text-anchor="{anc}" class="hu-cl">{n}</text></g>')
    return (f'<figure class="hu-map"><svg viewBox="0 0 720 440" role="img" aria-label="{U["map_cap"][i]}">'
            f'<polygon points="{pts}" class="hu-land"/><polyline points="{dan}" class="hu-dan"/>'
            f'<text x="{_xy(18.6, 46.55)[0]}" y="{_xy(18.6, 46.55)[1]}" class="hu-dl" transform="rotate(-82 {_xy(18.6, 46.55)[0]} {_xy(18.6, 46.55)[1]})">Duna</text>{dots}</svg>'
            f'<figcaption>{U["map_cap"][i]}</figcaption></figure>')


def body(i, href, tg=""):
    T = lambda k: U[k][i]
    nav_ids = ("meet", "what", "steps", "fields", "unis", "life", "questions", "docs", "contacts")
    nav = "".join(f'<a href="#hu-{k}">{n}</a>' for k, n in zip(nav_ids, T("nav")))
    stats = "".join(f'<div class="hu-stat"><b>{n}</b><span>{t[i]}</span></div>' for n, t in STATS)
    hero = (f'<div class="huhero" style="--img:url(\'{img("parl", 1600)}\')"><div class="huhero-in">'
            f'<span class="hu-kick">🇭🇺 {T("kick_done" if MEET_DONE else "kick")}</span><h2>{T("h_done" if MEET_DONE else "h")}</h2><p>{T("lead_done" if MEET_DONE else "lead")}</p>'
            f'<a class="hu-recap" href="{href(RECAP)}"><span>📰 {T("recap_k")}</span><b>{T("recap_t")} →</b><small>{T("recap_p")}</small></a>'
            f'<div class="hu-cards">' + ('' if MEET_DONE else f'<div class="hu-meet" id="hu-meetbox"><small>📅 {T("meet_on")}</small><b id="hu-mt">{T("meet_tba")}</b><span id="hu-mc"></span></div>') +
            f'<div class="hu-meet hu-dl"><small>⏳ {T("dl_h")}</small><b><span id="hu-dd">—</span> {T("dl_days")}</b><span>{T("dl_ok") if DEADLINE_OK else T("dl_exp")}</span></div></div>'
            + ('' if MEET_DONE else f'<div class="hu-hbtn"><a class="hu-reg-go" href="{href("events/")}#e/hungary-ambassador">🎟️ <span>{T("reg_btn")}</span></a><a class="hu-reg-ask" href="{href("events/")}#e/hungary-ambassador">💬 {T("reg_ask")}</a></div>') +
            f'</div><p class="hu-credit">Photo: {PH["parl"][1]}, {PH["parl"][2]}, Wikimedia Commons</p></div>'
            f'<nav class="hu-nav" aria-label="{NAME[i]}">{nav}</nav>'
            f'<div class="hu-stats">{stats}</div><p class="note">{T("dl_news")}</p>')

    ev = href("events/") + "#e/hungary-ambassador"
    tk = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8a2 2 0 0 0 2-2h14a2 2 0 0 0 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 0-2 2H5a2 2 0 0 0-2-2v-2a2 2 0 0 0 0-4z"/><path d="M13 6v2M13 11v2M13 16v2"/></svg>'
    reg = (f'<section class="hu-reg" id="hu-reg" data-ev="{ev}"><div class="hu-reg-l"><span class="hu-reg-k">{tk} {T("reg_kick")}</span><h2>{T("reg_h")}</h2><p>{T("reg_p")}</p>'
           f'<ul class="hu-reg-f"><li><span>📅</span>{T("reg_when")}</li><li><span>📍</span>{T("reg_where")}</li><li><span>⏰</span><b>{T("reg_arr")}</b></li></ul>'
           f'<div class="hu-reg-b"><a class="hu-reg-go" href="{ev}" id="hu-reg-go">{tk}<span>{T("reg_btn")}</span></a><a class="hu-reg-ask" href="{ev}">💬 {T("reg_ask")}</a></div></div>'
           f'<div class="hu-reg-r"><div class="hu-reg-d"><small>{T("reg_mon")}</small><b>10</b><small>14:00</small></div>'
           f'<div class="hu-reg-st"><div><b id="hu-rn">—</b><span>{T("reg_n")}</span></div><div><b id="hu-rq">—</b><span>{T("reg_q")}</span></div></div></div></section>'
           + REG_JS.replace("__MINE__", json.dumps(T("reg_mine"), ensure_ascii=False)))
    if MEET_DONE:
        meet = (f'<section class="hu-sec" id="hu-meet"><h2>{T("meet_h_done")}</h2><div class="hu-two">'
                f'<div class="card hu-amb"><h3>{T("meet_who")}</h3><p>{T("meet_who_p")}</p></div>'
                f'<a class="hu-recap" style="align-self:start" href="{href(RECAP)}"><span>📰 {T("recap_k")}</span><b>{T("recap_t")} →</b><small>{T("recap_p")}</small></a></div></section>')
    else:
     meet = (reg + f'<section class="hu-sec" id="hu-meet"><h2>{T("meet_h")}</h2><div class="hu-two">'
            f'<div class="card hu-amb"><h3>{T("meet_who")}</h3><p>{T("meet_who_p")}</p></div>'
            f'<div class="hu-ask"><div class="card hu-yes"><h3>✅ {T("ask_amb")}</h3><ul>{"".join(f"<li>{x}</li>" for x in T("ask_amb_l"))}</ul></div>'
            f'<div class="card hu-no"><h3>🏛️ {T("ask_uni")}</h3><ul>{"".join(f"<li>{x}</li>" for x in T("ask_uni_l"))}</ul></div></div></div>'
            f'<p class="note">{T("ask_note")}</p></section>')

    ben = "".join(f'<div class="card hu-ben"><span class="hu-ic">{ic}</span><h3>{h[i]}</h3><p>{p[i]}</p></div>' for ic, h, p in U["ben"])
    what = (f'<section class="hu-sec" id="hu-what"><h2>{T("what_h")}</h2><p class="lead2">{T("what_p")}</p><div class="hu-bens">{ben}</div>'
            f'<p class="hu-warn">ℹ️ {T("ben_note")}</p><p><b>{T("lvl_h")}:</b> {T("lvl")}</p></section>')

    steps = "".join(f'<li><span class="hu-when">{w[i]}</span><h3>{h[i]}</h3><p>{p[i]}</p></li>' for w, h, p in U["steps"])
    steps = (f'<section class="hu-sec" id="hu-steps"><h2>{T("st_h")}</h2><ol class="hu-tl">{steps}</ol><p class="note">{T("st_note")}</p></section>')

    fchips = "".join(f'<span class="hu-fld{" pri" if p else ""}">{ic} {n[i]}</span>' for k, (ic, n, p) in FIELDS.items() if p)
    subj = "".join(f'<button type="button" class="chip" data-s="{k}" aria-pressed="false">{n[i]}</button>' for k, (n, f) in SUBJ.items())
    fields = (f'<section class="hu-sec" id="hu-fields"><h2>{T("f_h")}</h2><p>{T("f_p")}</p><div class="hu-flds">{fchips}</div>'
              f'<div class="card hu-finder"><h3>{T("finder_h")}</h3><div class="hu-subj" id="hu-subj">{subj}</div>'
              f'<div id="hu-fres" aria-live="polite"></div></div></section>')

    city_opts = "".join(f'<option value="{k}">{n}</option>' for k, (n, a, b) in sorted(CITIES.items(), key=lambda x: x[1][0]))
    fl_chips = f'<button type="button" class="chip on" data-f="">{T("u_all")}</button>' + "".join(f'<button type="button" class="chip" data-f="{k}">{ic} {n[i]}</button>' for k, (ic, n, p) in FIELDS.items())
    unis = (f'<section class="hu-sec" id="hu-unis"><h2>{T("u_h")}</h2><p>{T("u_p").format(n=len(UNIS))}</p>'
            f'<div class="hu-uw"><div>{_map(i)}</div><div><div class="hu-flt"><input type="search" id="hu-q" placeholder="{T("u_search")}" aria-label="{T("u_search")}">'
            f'<select id="hu-city" aria-label="{T("u_city")}"><option value="">{T("u_all")}</option>{city_opts}</select></div>'
            f'<div class="chips hu-fch" id="hu-fch">{fl_chips}</div><p class="hu-cnt" id="hu-cnt"></p><div class="hu-ul" id="hu-ul"></div></div></div>'
            f'<p class="note">{T("u_note")}</p></section>')

    facts = "".join(f'<li><b>{a[i]}</b><span>{b[i]}</span></li>' for a, b in U["facts"])
    gal = "".join(f'<figure class="hu-ph{" big" if j == 0 else " wide" if j == len(U["gal"]) - 1 else ""}"><img src="{img(k, 1200 if j == 0 else 700)}" alt="{c[i]}" loading="lazy" decoding="async" referrerpolicy="no-referrer"><figcaption>{c[i]}<small>{PH[k][1]} · {PH[k][2]}</small></figcaption></figure>' for j, (k, c) in enumerate(U["gal"]))
    life = (f'<section class="hu-sec" id="hu-life"><h2>{T("life_h")}</h2><div class="hu-two hu-lf"><ul class="hu-facts">{facts}</ul><p class="hu-warn">🗣️ {T("life_p")}</p></div>'
            f'<div class="hu-gal">{gal}</div></section>')

    qcats = {}
    for n, (c, q, u) in enumerate(QS):
        qcats.setdefault(c, []).append(f'<label class="hu-q{" uni" if u else ""}"><input type="checkbox" data-q="{n}"><span>{q[i]}' + (f' <em title="{T("q_uni_t")}">→ {T("q_uni")}</em>' if u else "") + '</span></label>')
    qhtml = "".join(f'<details class="hu-qc"{" open" if j < 2 else ""}><summary>{QCAT[c][i]} <small>{len(v)}</small></summary>{"".join(v)}</details>' for j, (c, v) in enumerate(qcats.items()))
    questions = (f'<section class="hu-sec" id="hu-questions"><h2>{T("q_h_done" if MEET_DONE else "q_h")}</h2><p>{T("q_p_done" if MEET_DONE else "q_p")}</p>'
                 + ('' if MEET_DONE else f'<div class="hu-qsend"><span>🗳️</span><div><b>{T("q_send_h")}</b><p>{T("q_send_p")}</p></div><a class="btn p" href="{href("events/")}#e/hungary-ambassador">{T("q_send_b")} →</a></div>') +
                 f'<div class="hu-qw"><div class="hu-qbank">{qhtml}'
                 f'<form class="hu-own" id="hu-own"><input id="hu-ownq" maxlength="240" placeholder="{T("q_own")}" aria-label="{T("q_own")}"><button type="submit" class="btn p">{T("q_add")}</button></form></div>'
                 f'<aside class="card hu-mine"><h3>📝 {T("q_mine")} <span id="hu-qn">0</span></h3><ol id="hu-ql"></ol><p class="note" id="hu-qe">{T("q_empty")}</p>'
                 f'<div class="hu-qa"><button type="button" class="btn p" id="hu-copy">{T("q_copy")}</button><a class="btn s" id="hu-tg" href="#" target="_blank" rel="noopener">{T("q_tg")}</a><button type="button" class="hu-clr" id="hu-clr">{T("q_clear")}</button></div>'
                 f'<p class="note">💡 {T("q_tip_done" if MEET_DONE else "q_tip")}</p></aside></div></section>')

    docs = "".join(f'<label class="hu-doc"><input type="checkbox" data-d="{k}"><span><b>{n[i]}</b><small>{h[i]}</small></span></label>' for k, n, h in U["docs"])
    docsec = (f'<section class="hu-sec" id="hu-docs"><h2>{T("d_h")}</h2><p>{T("d_p")}</p><div class="hu-prog"><i id="hu-pb"></i></div><p class="hu-pt"><b id="hu-pn">0</b>/{len(U["docs"])} {T("d_ready")}</p>'
              f'<div class="hu-docs">{docs}</div>'
              f'<div class="hu-two hu-dd"><div class="card hu-yes"><h3>✅ {T("t_h").split("/")[0].strip()}</h3><ul>{"".join(f"<li>{x}</li>" for x in T("do"))}</ul></div>'
              f'<div class="card hu-no"><h3>⛔ {T("t_h").split("/")[-1].strip()}</h3><ul>{"".join(f"<li>{x}</li>" for x in T("dont"))}</ul></div></div></section>')

    src = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a></li>' for n, u in SOURCES)
    cred = "".join(f'<li><a href="https://commons.wikimedia.org/wiki/File:{v[0]}" target="_blank" rel="noopener">{v[0].replace("_", " ")}</a> — {v[1]}, {v[2]}</li>' for v in PH.values())
    contacts = (f'<section class="hu-sec" id="hu-contacts"><h2>{T("c_h")}</h2><div class="hu-cg">'
                f'<div class="card"><h3>🇭🇺 {T("c_emb")}</h3><p>{T("c_addr")}<br>☎ <a href="tel:+998712307182">+998 71 230 71 82</a><br>✉ <a href="mailto:mission.tas@mfa.gov.hu">mission.tas@mfa.gov.hu</a><br>🌐 <a href="https://taskent.mfa.gov.hu/eng" target="_blank" rel="noopener">taskent.mfa.gov.hu</a></p></div>'
                f'<div class="card"><h3>🎓 {T("c_tpf")}</h3><p>✉ <a href="mailto:stipendiumhungaricum@tpf.hu">stipendiumhungaricum@tpf.hu</a><br>🌐 <a href="https://stipendiumhungaricum.hu" target="_blank" rel="noopener">stipendiumhungaricum.hu</a><br>📝 <a href="https://apply.stipendiumhungaricum.hu" target="_blank" rel="noopener">apply.stipendiumhungaricum.hu</a></p></div>'
                f'<div class="card"><h3>🇺🇿 {T("c_min")}</h3><p>{T("c_min_p")}<br>🌐 <a href="https://gov.uz/edu" target="_blank" rel="noopener">gov.uz/edu</a></p></div></div>'
                f'<p class="hu-links"><a class="btn p" href="https://apply.stipendiumhungaricum.hu/institutions" target="_blank" rel="noopener">{T("u_portal")} ↗</a> '
                f'<a class="btn s" href="{href("counseling/")}">{T("c_counsel")}</a> <a class="btn s" href="{href("abroad/scholarships/")}">← {__import__("abroad").SUBNAME["abroad/scholarships/"][i]}</a></p>'
                f'<p class="note">{T("checked")}</p><details class="card hu-src"><summary>{T("src")}</summary><ul>{src}</ul><ul class="hu-cred">{cred}</ul></details></section>')

    data = {
        "meet": None if MEET_DONE else MEET, "dl": DEADLINE, "tg": tg,
        "t": {k: T(k) for k in ("in_d", "q_copy", "q_copied", "q_title", "finder_none", "finder_res", "finder_go", "u_cnt", "u_site", "u_portal", "meet_link", "q_uni")},
        "q": [q[i] for c, q, u in QS], "qu": [u for c, q, u in QS],
        "f": {k: [ic, n[i], p] for k, (ic, n, p) in FIELDS.items()},
        "s": {k: f for k, (n, f) in SUBJ.items()},
        "c": {k: v[0] for k, v in CITIES.items()},
        "u": [[n, c, f.split(), w] for n, c, f, w in UNIS],
        "lang": ("kaa", "en", "uz", "ru")[i],
    }
    js = JS.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    return f'<div class="hu">{hero}{meet}{what}{steps}{fields}{unis}{life}{questions}{docsec}{contacts}</div><script>{js}</script>'


JS = r"""(function(){
(function(){var h=document.querySelector('header.top');function f(){document.documentElement.style.setProperty('--hu-top',((h&&h.getBoundingClientRect().height)||64)+'px')}f();addEventListener('resize',f)})();
var D=__DATA__,T=D.t,$=function(s){return document.querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var K='hu-prep-v1',st={};try{st=JSON.parse(localStorage.getItem(K))||{}}catch(e){}
st.q=st.q||[];st.own=st.own||[];st.d=st.d||{};st.s=st.s||[];
function save(){try{localStorage.setItem(K,JSON.stringify(st))}catch(e){}}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
/* countdowns */
function tick(){var now=Date.now(),dl=new Date(D.dl).getTime(),dd=Math.ceil((dl-now)/864e5);$('#hu-dd').textContent=dd>0?dd:'0';
 if(D.meet){var m=new Date(D.meet),ms=m-now;$('#hu-mt').textContent=m.toLocaleString(D.lang=='kaa'?'uz':D.lang,{day:'numeric',month:'long',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Tashkent'})+' (Tashkent)';
  $('#hu-mc').textContent=ms>0?T.in_d.replace('{d}',Math.floor(ms/864e5)).replace('{h}',Math.floor(ms%864e5/36e5))+' · '+T.meet_link:''}}
tick();setInterval(tick,60000);
/* field finder */
function finder(){var sc={};st.s.forEach(function(s){(D.s[s]||[]).forEach(function(f,j){sc[f]=(sc[f]||0)+3-j})});
 $$('#hu-subj .chip').forEach(function(b){var on=st.s.indexOf(b.dataset.s)>=0;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
 var ks=Object.keys(sc).sort(function(a,b){return sc[b]-sc[a]||D.f[b][2]-D.f[a][2]}).slice(0,4),o=$('#hu-fres');
 if(!ks.length){o.innerHTML='<p class="note">'+T.finder_none+'</p>';return}
 o.innerHTML='<h4>'+T.finder_res+'</h4><div class="hu-flds">'+ks.map(function(k){var f=D.f[k],n=D.u.filter(function(u){return u[2].indexOf(k)>=0}).length;return '<button type="button" class="hu-fld'+(f[2]?' pri':'')+'" data-go="'+k+'">'+f[0]+' '+esc(f[1])+' <small>'+n+'</small></button>'}).join('')+'</div><p class="note">'+T.finder_go+'</p>'}
$('#hu-subj').addEventListener('click',function(e){var b=e.target.closest('.chip');if(!b)return;var s=b.dataset.s,i=st.s.indexOf(s);if(i>=0)st.s.splice(i,1);else st.s.push(s);save();finder()});
$('#hu-fres').addEventListener('click',function(e){var b=e.target.closest('[data-go]');if(!b)return;fl.f=b.dataset.go;drawU();document.getElementById('hu-unis').scrollIntoView({behavior:'smooth'})});
finder();
/* universities */
var fl={f:'',c:'',q:''};
function drawU(){var q=fl.q.toLowerCase();
 var L=D.u.filter(function(u){return (!fl.f||u[2].indexOf(fl.f)>=0)&&(!fl.c||u[1]==fl.c)&&(!q||u[0].toLowerCase().indexOf(q)>=0)});
 $$('#hu-fch .chip').forEach(function(b){b.classList.toggle('on',b.dataset.f==fl.f)});$('#hu-city').value=fl.c;
 $$('.hu-city').forEach(function(g){var c=g.dataset.c;g.classList.toggle('on',fl.c==c);g.classList.toggle('dim',!D.u.some(function(u){return u[1]==c&&(!fl.f||u[2].indexOf(fl.f)>=0)}))});
 $('#hu-cnt').textContent=T.u_cnt.replace('{n}',L.length);
 $('#hu-ul').innerHTML=L.map(function(u){var pri=u[2].some(function(f){return D.f[f]&&D.f[f][2]});
  return '<article class="hu-uni'+(pri?' pri':'')+'"><div><b>'+esc(u[0])+'</b><small>📍 '+esc(D.c[u[1]])+'</small></div><div class="hu-tags">'+u[2].map(function(f){return '<span title="'+esc(D.f[f][1])+'" class="'+(D.f[f][2]?'p':'')+'">'+D.f[f][0]+'</span>'}).join('')+'</div>'
  +'<div class="hu-ua">'+(u[3]?'<a href="'+u[3]+'" target="_blank" rel="noopener">'+T.u_site+' ↗</a>':'')+'<a href="https://apply.stipendiumhungaricum.hu/institutions" target="_blank" rel="noopener">'+T.u_portal+' ↗</a></div></article>'}).join('')}
$('#hu-fch').addEventListener('click',function(e){var b=e.target.closest('.chip');if(b){fl.f=b.dataset.f;drawU()}});
$('#hu-city').addEventListener('change',function(e){fl.c=e.target.value;drawU()});
$('#hu-q').addEventListener('input',function(e){fl.q=e.target.value;drawU()});
$$('.hu-city').forEach(function(g){function go(){fl.c=fl.c==g.dataset.c?'':g.dataset.c;drawU()}g.addEventListener('click',go);g.addEventListener('keydown',function(e){if(e.key=='Enter'||e.key==' '){e.preventDefault();go()}})});
drawU();
/* questions */
function qtext(){var a=st.q.map(function(n){return D.q[n]+(D.qu[n]?' ('+T.q_uni+')':'')}).concat(st.own);return a}
function drawQ(){$$('.hu-q input').forEach(function(c){c.checked=st.q.indexOf(+c.dataset.q)>=0});
 var a=qtext();$('#hu-qn').textContent=a.length;$('#hu-qe').hidden=a.length>0;
 $('#hu-ql').innerHTML=st.q.map(function(n){return '<li>'+esc(D.q[n])+'<button type="button" aria-label="×" data-rq="'+n+'">×</button></li>'}).join('')+st.own.map(function(s,j){return '<li class="own">'+esc(s)+'<button type="button" aria-label="×" data-ro="'+j+'">×</button></li>'}).join('');
 var txt=T.q_title+':\n'+a.map(function(s,j){return (j+1)+'. '+s}).join('\n');
 $('#hu-tg').href='https://t.me/share/url?url='+encodeURIComponent(location.href.split('#')[0])+'&text='+encodeURIComponent(txt)}
$$('.hu-q input').forEach(function(c){c.addEventListener('change',function(){var n=+c.dataset.q,i=st.q.indexOf(n);if(c.checked&&i<0)st.q.push(n);if(!c.checked&&i>=0)st.q.splice(i,1);save();drawQ()})});
$('#hu-ql').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;if(b.dataset.rq!=null)st.q.splice(st.q.indexOf(+b.dataset.rq),1);else st.own.splice(+b.dataset.ro,1);save();drawQ()});
$('#hu-own').addEventListener('submit',function(e){e.preventDefault();var v=$('#hu-ownq').value.trim();if(v){st.own.push(v);$('#hu-ownq').value='';save();drawQ()}});
$('#hu-clr').addEventListener('click',function(){st.q=[];st.own=[];save();drawQ()});
$('#hu-copy').addEventListener('click',function(){var b=this,a=qtext(),txt=T.q_title+':\n'+a.map(function(s,j){return (j+1)+'. '+s}).join('\n');
 function ok(){b.textContent=T.q_copied;setTimeout(function(){b.textContent=T.q_copy},1800)}
 if(navigator.clipboard){navigator.clipboard.writeText(txt).then(ok,function(){})}else{var t=document.createElement('textarea');t.value=txt;document.body.appendChild(t);t.select();try{document.execCommand('copy');ok()}catch(e){}t.remove()}});
drawQ();
/* documents */
function drawD(){var b=$$('.hu-doc input'),n=0;b.forEach(function(c){c.checked=!!st.d[c.dataset.d];c.closest('.hu-doc').classList.toggle('ok',c.checked);if(c.checked)n++});
 $('#hu-pn').textContent=n;$('#hu-pb').style.width=(n/b.length*100)+'%'}
$$('.hu-doc input').forEach(function(c){c.addEventListener('change',function(){st.d[c.dataset.d]=c.checked;save();drawD()})});
drawD();
/* sticky section nav highlight */
if('IntersectionObserver' in window){var links=$$('.hu-nav a'),io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){links.forEach(function(a){var on=a.getAttribute('href')=='#'+e.target.id;a.classList.toggle('on',on);if(on){var n=a.parentNode;n.scrollLeft=a.offsetLeft-n.clientWidth/2+a.offsetWidth/2}})}})},{rootMargin:'-45% 0px -50% 0px'});$$('.hu-sec').forEach(function(x){io.observe(x)})}
})();"""

CSS = """
/* Hungary / Stipendium Hungaricum page */
.hu{display:grid;gap:0}
.huhero{position:relative;border-radius:24px;overflow:hidden;color:#fff;background:#0b2f3c var(--img) center 40%/cover no-repeat;min-height:440px;display:flex;flex-direction:column;justify-content:flex-end}
.huhero::before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,24,32,.15) 0%,rgba(6,24,32,.55) 45%,rgba(6,24,32,.92) 100%)}
.huhero-in{position:relative;padding:clamp(22px,4vw,44px);max-width:900px}
.huhero h2{color:#fff;font-size:clamp(26px,4vw,42px);margin:10px 0 12px}
.huhero p{color:#e8f1f3;font-size:clamp(16px,1.6vw,18.5px);max-width:62ch}
.hu-kick{display:inline-block;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.3);backdrop-filter:blur(6px);padding:6px 14px;border-radius:999px;font-weight:600;font-size:14px}
.hu-cards{display:flex;flex-wrap:wrap;gap:12px;margin-top:16px}
.hu-meet{display:grid;gap:2px;padding:14px 18px;border-radius:16px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.25);backdrop-filter:blur(8px);min-width:min(100%,260px);flex:1}
.hu-meet small{color:#cfe6ec;font-size:13px}.hu-meet b{font:700 18px/1.25 Inter Tight,Inter,sans-serif;color:#fff}.hu-meet span{font-size:13px;color:#e8f1f3}
.hu-meet.hu-dl b span{color:#f2b134;font-size:26px}
.huhero .hu-credit{position:relative;margin:0;padding:0 16px 10px;text-align:right;max-width:none;font-size:11px;color:rgba(255,255,255,.7)}
.hu-nav{position:sticky;top:var(--hu-top,64px);z-index:3;display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding:10px 4px;margin:14px 0 4px;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px)}
.hu-nav::-webkit-scrollbar{display:none}
.hu-nav a{flex:none;padding:8px 14px;border-radius:999px;border:1px solid var(--line);text-decoration:none;color:var(--ink);font-size:14px;font-weight:600;background:var(--card)}
.hu-nav a.on,.hu-nav a:hover{background:var(--teal);border-color:var(--teal);color:#fff}
.hu-recap{display:grid;gap:2px;margin:14px 0 4px;padding:12px 16px;border-radius:14px;background:#fff;color:#1b2440;text-decoration:none;border-left:5px solid #c8102e;box-shadow:0 6px 18px rgba(0,0,0,.18);max-width:560px}
.hu-recap span{font-size:.8rem;font-weight:700;color:#c8102e;text-transform:uppercase;letter-spacing:.03em}
.hu-recap b{font-size:1.05rem}
.hu-recap small{color:#55607a}
.hu-recap:hover b{text-decoration:underline}
.hu-stats{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));margin-top:10px}
.hu-stat{padding:18px;border-radius:16px;background:var(--tealbg);border-left:5px solid #ce2939}
.hu-stat b{display:block;font:700 clamp(28px,3.4vw,38px)/1 Inter Tight,Inter,sans-serif;color:var(--teal);margin-bottom:6px}
.hu-stat span{font-size:14.5px;color:var(--ink)}
.hu-sec{margin-top:clamp(36px,5vw,64px);scroll-margin-top:calc(var(--hu-top,64px) + 70px)}
.hu-sec>h2{display:flex;align-items:center;gap:12px}.hu-sec>h2::before{content:"";width:8px;height:1em;border-radius:4px;background:linear-gradient(#ce2939 33%,#fff 33% 66%,#477050 66%);box-shadow:0 0 0 1px var(--line);flex:none}
.hu-two{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));align-items:start}
.hu-ask{display:grid;gap:12px}
.hu-amb{border-top:5px solid #477050}
.hu-yes{border-left:5px solid #2f8f5b}.hu-no{border-left:5px solid #d99a00}
.hu-yes ul,.hu-no ul{margin:0;padding-left:20px;display:grid;gap:6px}.hu-yes h3,.hu-no h3{font-size:16.5px}
.hu-bens{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr))}
.hu-ben{position:relative;padding-top:26px}.hu-ben h3{font-size:17px;margin:8px 0 6px}
.hu-ic{display:grid;place-items:center;width:52px;height:52px;border-radius:16px;background:var(--tealbg);font-size:26px}
.hu-warn{margin-top:16px;padding:14px 18px;border-radius:14px;background:light-dark(#fff7e3,#2a2414);border:1px solid light-dark(#f3dc9c,#4a3c17);max-width:none}
.hu-tl{list-style:none;margin:0;padding:0;display:grid;gap:0;counter-reset:t}
.hu-tl li{counter-increment:t;position:relative;padding:4px 0 22px 64px;border-left:3px solid var(--line);margin-left:22px}
.hu-tl li:last-child{border-left-color:transparent}
.hu-tl li::before{content:counter(t);position:absolute;left:-24px;top:0;width:44px;height:44px;border-radius:50%;display:grid;place-items:center;background:var(--teal);color:#fff;font:700 18px Inter Tight,Inter,sans-serif;box-shadow:0 0 0 5px var(--bg)}
.hu-tl li:nth-child(3)::before{background:#ce2939}
.hu-when{display:inline-block;font-size:13px;font-weight:700;color:var(--red);text-transform:uppercase;letter-spacing:.03em}
.hu-tl h3{margin:2px 0 4px;font-size:18px}.hu-tl p{margin:0;color:var(--soft)}
.hu-flds{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.hu-fld{display:inline-flex;align-items:center;gap:6px;padding:8px 14px;border-radius:999px;background:var(--card);border:1px solid var(--line);font:600 14.5px Inter,sans-serif;color:var(--ink);min-height:40px;justify-self:auto}
.hu-fld.pri{background:light-dark(#e8f5ee,#12291d);border-color:light-dark(#9fd2b4,#2b5a3e);color:light-dark(#1e6a40,#8fd8ad)}
button.hu-fld{cursor:pointer}button.hu-fld:hover{border-color:var(--teal)}
.hu-fld small{font-weight:700;background:var(--tealbg);color:var(--teal);border-radius:99px;padding:0 7px}
.hu-finder{margin-top:16px;background:linear-gradient(135deg,var(--tealbg),var(--card))}
.hu-finder h3{font-size:17px}.hu-finder h4{margin:14px 0 4px;font-size:14px;color:var(--soft)}
.hu-subj{display:flex;flex-wrap:wrap;gap:8px}
.hu-uw{display:grid;gap:20px;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);align-items:start}
@media(max-width:960px){.hu-uw{grid-template-columns:minmax(0,1fr)}}
.hu-map{margin:0;position:sticky;top:calc(var(--hu-top,64px) + 70px);background:var(--tealbg);border-radius:20px;padding:10px}
@media(max-width:960px){.hu-map{position:static}}
.hu-map svg{width:100%;height:auto;display:block}
.hu-map figcaption{font-size:13px;color:var(--soft);text-align:center;padding:4px}
.hu-land{fill:light-dark(#dfeee6,#173a2c);stroke:light-dark(#7aa98b,#3f7a58);stroke-width:2.5;stroke-linejoin:round}
.hu-dan{fill:none;stroke:light-dark(#5aa9d6,#3b88b5);stroke-width:5;stroke-linecap:round;stroke-linejoin:round;opacity:.8}
.hu-dl{font:italic 600 13px Inter,sans-serif;fill:light-dark(#2f7fae,#7fc0e6)}
.hu-city{cursor:pointer;outline:none}
.hu-city circle{fill:#ce2939;stroke:#fff;stroke-width:2.5;transition:transform .2s;transform-box:fill-box;transform-origin:center}
.hu-city:hover circle,.hu-city:focus-visible circle{transform:scale(1.15)}
.hu-city.on circle{fill:var(--teal)}.hu-city.dim{opacity:.3}
.hu-cn{font:700 11px Inter,sans-serif;fill:#fff;text-anchor:middle;pointer-events:none}
.hu-cl{font:600 13.5px Inter,sans-serif;fill:light-dark(#13232b,#e9f1f3);paint-order:stroke;stroke:light-dark(#eef5ef,#173a2c);stroke-width:4px;stroke-linejoin:round}
.hu-flt{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,190px);gap:10px}
.hu-flt select{font:16px Inter,sans-serif;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);min-height:48px}
.hu-fch{margin-top:10px;flex-wrap:wrap}
.hu-cnt{font:700 16px Inter Tight,Inter,sans-serif;color:var(--teal);margin:12px 0 8px}
.hu-ul{display:grid;gap:8px;max-height:620px;overflow:auto;padding-right:4px}
.hu-uni{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px 12px;align-items:center;padding:12px 14px;border-radius:14px;border:1px solid var(--line);background:var(--card);border-left:5px solid var(--line)}
.hu-uni.pri{border-left-color:#2f8f5b}
.hu-uni b{display:block;font-size:15px;line-height:1.3}.hu-uni small{color:var(--soft);font-size:13px}
.hu-tags{display:flex;gap:3px;flex-wrap:wrap;justify-content:flex-end}.hu-tags span{width:28px;height:28px;display:grid;place-items:center;border-radius:8px;background:var(--tealbg);font-size:15px}
.hu-tags span.p{background:light-dark(#e8f5ee,#12291d)}
.hu-ua{grid-column:1/-1;display:flex;gap:16px;font-size:13.5px;font-weight:600}.hu-ua a{text-decoration:none}
.hu-lf{margin-bottom:18px}
.hu-facts{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:10px}
.hu-facts li{padding:12px 14px;border-radius:14px;background:var(--tealbg);display:grid;gap:2px}.hu-facts b{font-size:12.5px;color:var(--soft);text-transform:uppercase;letter-spacing:.04em}.hu-facts span{font-weight:600}
.hu-gal{display:grid;gap:12px;grid-template-columns:repeat(4,minmax(0,1fr));grid-auto-rows:190px}
.hu-ph{margin:0;position:relative;border-radius:16px;overflow:hidden;background:var(--tealbg)}
.hu-ph.big{grid-column:span 2;grid-row:span 2}.hu-ph.wide{grid-column:span 2}
.hu-ph img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .5s}
.hu-ph:hover img{transform:scale(1.05)}
.hu-ph figcaption{position:absolute;inset:auto 0 0;padding:28px 12px 10px;background:linear-gradient(transparent,rgba(0,0,0,.78));color:#fff;font-size:13.5px;font-weight:600;line-height:1.3}
.hu-ph figcaption small{display:block;font-weight:400;font-size:10.5px;opacity:.75;margin-top:2px}
@media(max-width:820px){.hu-gal{grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:150px}}
.hu-qw{display:grid;gap:18px;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);align-items:start}
@media(max-width:900px){.hu-qw{grid-template-columns:minmax(0,1fr)}}
.hu-qc{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:4px 14px;margin-bottom:10px}
.hu-qc summary{font-size:16px}.hu-qc summary small{margin-left:8px;background:var(--tealbg);color:var(--teal);border-radius:99px;padding:0 8px;font-size:12.5px}
.hu-q{display:flex;gap:10px;align-items:flex-start;padding:10px 4px;border-top:1px solid var(--line);font-weight:400;cursor:pointer}
.hu-q input{width:20px;height:20px;flex:none;margin-top:2px;accent-color:var(--teal)}
.hu-q em{font-style:normal;font-size:12px;font-weight:700;color:light-dark(#8a5b00,#f2cb73);background:light-dark(#fdf0d0,#3d2f0c);border-radius:99px;padding:1px 8px;white-space:nowrap}
.hu-own{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;margin-top:6px}.hu-own .btn{min-height:48px}
.hu-mine{position:sticky;top:calc(var(--hu-top,64px) + 70px);border-top:5px solid var(--teal)}
@media(max-width:900px){.hu-mine{position:static}}
.hu-mine h3{display:flex;align-items:center;gap:8px}.hu-mine h3 span{background:var(--teal);color:#fff;border-radius:99px;font:700 13px Inter,sans-serif;padding:2px 10px}
.hu-mine ol{margin:0 0 10px;padding-left:22px;display:grid;gap:8px}
.hu-mine li{font-size:15px}.hu-mine li.own{color:var(--teal)}
.hu-mine li button{min-height:24px;padding:0 8px;margin-left:6px;background:var(--tealbg);color:var(--soft);font-size:14px;border-radius:8px}
.hu-qa{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.hu-qa .btn{min-height:44px;padding:0 18px}
.hu-clr{background:none;color:var(--soft);text-decoration:underline;padding:0 6px;min-height:40px;font-size:14px}
.hu-prog{height:12px;border-radius:99px;background:var(--tealbg);overflow:hidden}.hu-prog i{display:block;height:100%;width:0;background:linear-gradient(90deg,#2f8f5b,#7cc59a);border-radius:99px;transition:width .4s}
.hu-pt{margin:8px 0 14px;color:var(--soft)}.hu-pt b{color:var(--teal);font-size:18px}
.hu-docs{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}
.hu-doc{display:flex;gap:12px;align-items:flex-start;padding:14px;border-radius:14px;border:1px solid var(--line);background:var(--card);cursor:pointer;font-weight:400;transition:background .2s}
.hu-doc input{width:22px;height:22px;flex:none;accent-color:#2f8f5b;margin-top:1px}
.hu-doc b{display:block;font-size:15.5px}.hu-doc small{display:block;color:var(--soft);font-size:13.5px;margin-top:2px}
.hu-doc.ok{background:light-dark(#eef8f2,#12291d);border-color:light-dark(#9fd2b4,#2b5a3e)}.hu-doc.ok b{text-decoration:line-through;text-decoration-color:#2f8f5b}
.hu-dd{margin-top:18px}
.hu-cg{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr))}
.hu-cg h3{font-size:16.5px}.hu-cg p{line-height:1.9;max-width:none}
.hu-links{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.hu-src{margin-top:12px}.hu-src ul{font-size:14px}.hu-cred{font-size:12.5px;color:var(--soft)}
@media(max-width:600px){.hu-bens{grid-template-columns:1fr 1fr;gap:10px}.hu-ben{padding:14px}.hu-ben h3{font-size:15px}.hu-ben p{font-size:13.5px}.hu-ic{width:42px;height:42px;font-size:21px}.huhero{min-height:520px}.hu-flt{grid-template-columns:minmax(0,1fr)}.hu-tl li{padding-left:44px;margin-left:20px}}
@media(prefers-reduced-motion:reduce){.hu-ph img,.hu-city circle,.hu-prog i{transition:none}}
"""


# ---- rich block for the news post about the meeting (news.py calls news_block) ----
NB = {
 "facts": [
  ("🎙️", L("Kim", "Who", "Kim", "Кто"), L("Vengriya Elshisi Jójef Rója", "Ambassador of Hungary József Rózsa", "Vengriya elchisi Jojef Roja", "Посол Венгрии Йожеф Рожа")),
  ("📅", L("Qashan", "When", "Qachon", "Когда"), L("10-dekabr, 14:00–15:00 (Tashkent)", "10 December, 14:00–15:00 (Tashkent)", "10-dekabr, 14:00–15:00 (Toshkent)", "10 декабря, 14:00–15:00 (Ташкент)")),
  ("📍", L("Qayerde", "Where", "Qayerda", "Где"), L("Mektep konferenc-zalı, 2-qabat · 13:30 ǵa shekem keliń", "School conference hall, 2nd floor · arrive by 13:30", "Maktab konferens-zali, 2-qavat · 13:30 gacha keling", "Конференц-зал школы, 2-й этаж · приходите к 13:30")),
  ("🎓", L("Kimler ushın", "For", "Kimlar uchun", "Для кого"), L("Barlıq klass oqıwshıları hám miymanlar", "Students from every class and guests", "Barcha sinf o‘quvchilari va mehmonlar", "Ученики всех классов и гости")),
 ],
 "steps_h": L("Grant qalay beriledi — elshixana túsindirgenindey", "How the scholarship works, as the embassy explained", "Grant qanday beriladi — elchixona tushuntirganidek", "Как устроен отбор — по разъяснению посольства"),
 "steps": [
  L("Hár kim arzanı ózi onlayn tapsıradı", "Each person applies online", "Har kim arizani o‘zi onlayn topshiradi", "Каждый подаёт заявку онлайн сам"),
  L("Vengriya tárepi dizimdi Ózbekstan ministrligine jiberedi", "Hungary sends the list to Uzbekistan's ministry", "Vengriya tomoni ro‘yxatni O‘zbekiston vazirligiga yuboradi", "Венгрия передаёт список в министерство Узбекистана"),
  L("Ministrlik ustın baǵdarlar boyınsha reyting dúzedi", "The ministry ranks by priority fields", "Vazirlik ustuvor yo‘nalishlar bo‘yicha reyting tuzadi", "Министерство ранжирует по приоритетам"),
  L("Universitet onlayn imtixan aladı hám sheshim qabıl etedi", "The university holds an online exam and decides", "Universitet onlayn imtihon oladi va qaror qabul qiladi", "Университет проводит онлайн-экзамен и решает"),
 ],
 "pri": L("Ótken jılları ústinlik berilgen baǵdarlar", "Fields given priority in past years", "O‘tgan yillari ustunlik berilgan yo‘nalishlar", "Приоритетные направления прошлых лет"),
 "pri_l": L(("Injenerlik hám texnika", "Medicina", "Farmaciya", "Biotexnologiya", "Ximiya", "Fizika", "IT"),
            ("Engineering & technical", "Medicine", "Pharmacy", "Biotechnology", "Chemistry", "Physics", "IT"),
            ("Muhandislik va texnika", "Tibbiyot", "Farmatsevtika", "Biotexnologiya", "Kimyo", "Fizika", "IT"),
            ("Инженерия и техника", "Медицина", "Фармация", "Биотехнологии", "Химия", "Физика", "IT")),
 "cta_h": L("Ushırasıwǵa tayarlanıń", "Get ready for the meeting", "Uchrashuvga tayyorlaning", "Подготовьтесь к встрече"),
 "cta_p": L("Biz Stipendium Hungaricum boyınsha tolıq qollanba tayarladıq: universitetler kartası, hújjetler dizimi hám sorawlar dúziwshi.",
            "We've made a full Stipendium Hungaricum guide: a map of universities, a document checklist and a question builder.",
            "Stipendium Hungaricum bo‘yicha to‘liq qo‘llanma tayyorladik: universitetlar xaritasi, hujjatlar ro‘yxati va savollar tuzuvchi.",
            "Мы подготовили полный гид по Stipendium Hungaricum: карта университетов, чек-лист документов и конструктор вопросов."),
 "b_q": L("Sorawımdı jazıw", "Write my question", "Savolimni yozish", "Написать вопрос"),
 "b_u": L("Universitetler", "Universities", "Universitetlar", "Университеты"),
 "b_g": L("Tolıq qollanba", "Full guide", "To‘liq qo‘llanma", "Полный гид"),
 "ph_h": L("Vengriyada oqıw", "Studying in Hungary", "Vengriyada o‘qish", "Учёба в Венгрии"),
}

def news_block(i, href):
    T = lambda k: NB[k][i]
    g = href(SUB)
    facts = "".join(f'<div class="hn-f"><span>{ic}</span><small>{a[i]}</small><b>{b[i]}</b></div>' for ic, a, b in NB["facts"])
    steps = "".join(f'<li>{s[i]}</li>' for s in NB["steps"])
    pri = "".join(f'<span class="hu-fld pri">{x}</span>' for x in T("pri_l"))
    phs = "".join(f'<figure><img src="{img(k, 640)}" alt="{c[i]}" loading="lazy" decoding="async" referrerpolicy="no-referrer"><figcaption>{c[i]}<small>{PH[k][1]} · {PH[k][2]} · Wikimedia Commons</small></figcaption></figure>'
                  for k, c in U["gal"] if k in ("bme", "semm", "szeg"))
    return (f'<div class="hn"><div class="hn-facts">{facts}</div>'
            f'<h3>{T("steps_h")}</h3><ol class="hn-steps">{steps}</ol>'
            f'<h3>{T("pri")}</h3><div class="hu-flds">{pri}</div>'
            f'<h3>{T("ph_h")}</h3><div class="hn-ph">{phs}</div>'
            f'<div class="hn-cta"><div><b>{T("cta_h")}</b><p>{T("cta_p")}</p></div><div class="hn-btns">'
            f'<a class="btn p" href="{g}#hu-questions">✍️ {T("b_q")}</a><a class="btn s" href="{g}#hu-unis">🗺️ {T("b_u")}</a><a class="btn s" href="{g}">📘 {T("b_g")}</a></div></div></div>')

NEWS_CSS = """
.hn{margin:6px 0 22px}.hn h3{margin:26px 0 12px;font-size:18px}
.hn-facts{display:grid;gap:10px;grid-template-columns:repeat(2,minmax(0,1fr))}
.hn-f{display:grid;grid-template-columns:44px minmax(0,1fr);grid-template-rows:auto auto;column-gap:12px;align-items:center;padding:14px;border-radius:16px;background:var(--tealbg)}
.hn-f span{grid-row:span 2;width:44px;height:44px;display:grid;place-items:center;border-radius:12px;background:var(--card);font-size:22px}
.hn-f small{color:var(--soft);font-size:12.5px;text-transform:uppercase;letter-spacing:.04em}.hn-f b{font-size:15.5px;line-height:1.3}
.hn-steps{list-style:none;margin:0;padding:0;display:grid;gap:8px;counter-reset:h}
.hn-steps li{counter-increment:h;display:flex;gap:12px;align-items:center;padding:12px 14px;border-radius:14px;border:1px solid var(--line);background:var(--card);font-weight:600}
.hn-steps li::before{content:counter(h);flex:none;width:34px;height:34px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#ce2939,#a3202c);color:#fff;font:700 15px Inter Tight,Inter,sans-serif}
.hn-steps li:nth-child(even)::before{background:linear-gradient(135deg,#477050,#2f8f5b)}
.hn-ph{display:grid;gap:10px;grid-template-columns:repeat(3,minmax(0,1fr))}
.hn-ph figure{margin:0;position:relative;border-radius:14px;overflow:hidden;aspect-ratio:4/3;background:var(--tealbg)}
.hn-ph img{width:100%;height:100%;object-fit:cover;display:block}
.hn-ph figcaption{position:absolute;inset:auto 0 0;padding:22px 10px 8px;background:linear-gradient(transparent,rgba(0,0,0,.78));color:#fff;font-size:12.5px;font-weight:600;line-height:1.25}
.hn-ph figcaption small{display:block;font-weight:400;font-size:9.5px;opacity:.75}
.hn-cta{margin-top:24px;padding:22px;border-radius:20px;background:linear-gradient(135deg,#0b5f78,#0b2f3c);color:#fff;display:grid;gap:14px}
.hn-cta b{font:700 20px Inter Tight,Inter,sans-serif}.hn-cta p{color:#d6eaef;margin:6px 0 0}
.hn-btns{display:flex;flex-wrap:wrap;gap:8px}.hn-cta .btn.s{background:rgba(255,255,255,.12);color:#fff;border:1.5px solid rgba(255,255,255,.5)}
@media(max-width:600px){.hn-facts{grid-template-columns:minmax(0,1fr)}.hn-ph{grid-template-columns:1fr 1fr}.hn-ph figure:last-child{grid-column:span 2;aspect-ratio:16/9}}
"""


REG_JS = r"""<script>(function(){var S=document.getElementById('hu-reg');if(!S)return;var K='sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp',ev=S.dataset.ev;
try{var t=JSON.parse(localStorage.getItem('kq-tickets')||'{}')['hungary-ambassador'];if(t){var base=ev.split('#')[0];document.querySelectorAll('.hu-reg-go').forEach(function(a){a.href=base+'#t/'+t;a.querySelector('span').textContent=__MINE__})}}catch(e){}
if(!window.fetch)return;fetch('https://giktgjvhfsijthmogjna.supabase.co/rest/v1/rpc/events_public',{method:'POST',headers:{'Content-Type':'application/json',apikey:K,Authorization:'Bearer '+K},body:'{}'})
.then(function(r){return r.ok?r.json():[]}).then(function(a){var e=(a||[]).filter(function(x){return x.slug==='hungary-ambassador'})[0];if(!e)return;
function n(id,v){var b=document.getElementById(id);if(!b)return;var k=0,st=Math.max(1,Math.ceil(v/25));(function g(){k=Math.min(v,k+st);b.textContent=k;if(k<v)requestAnimationFrame(g)})()}
n('hu-rn',e.going);n('hu-rq',e.questions);S.classList.add('live')}).catch(function(){})})();</script>"""
