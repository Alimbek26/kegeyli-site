# News post of 26 December 2026: guide to EducationUSA, the official free advice service for studying in the United States.
# block() draws the whole guide under the short text (prefix eus-, own styles and script, nothing in style.css): green road sign with
# facts, yellow box with the days left for Tech Youth 2027 (12 January), five steps with dates worked out from the student's grade,
# map of the four centres, letter to copy, programmes, number of students, visa facts, questions.
# Facts were read on 26 Dec 2026: uz.usembassy.gov (centre, new centre, Tech Youth, Nukus expo), techyouthglobal.org, the Telegram channel
# EducationUSA_Tashkent, opendoorsdata.org (2025 country sheet), ais.usvisa-info.com and ice.gov (fees). Months of the steps are from
# EducationUSA's brochure "Your 5 Steps to U.S. Study"; their order is the embassy's. No EducationUSA logo here.
# Map: _src/data/uzbekistan-outline.txt = Natural Earth (public domain). Picture photos/news/educationusa.jpg: _src/tools/edusa_poster.py
import os

L = lambda a, b, c, d: (a, b, c, d)
E = "https://uz.usembassy.gov/"
TG = "https://t.me/EducationUSA_Tashkent"
UZ = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "uzbekistan-outline.txt")).read().strip()
MAIL = """Dear EducationUSA adviser,

My name is [your name]. I am a grade [9 / 10 / 11] student at [school name] in Kegeyli, Karakalpakstan.

I would like to study [subject] in the United States from [year]. I have attended / registered for the group session "Five Steps to U.S. Study".

Could I have an individual appointment online? It is a long way from Karakalpakstan to Tashkent. My main questions are:
1. [question]
2. [question]

My English level: [IELTS or other]. My average grade: [grade].

Thank you for your help.

[your name]
[phone or Telegram]"""
# months before the start of study (from, to), site page to use
STEPS = [
 (18, 12, "abroad/countries/", L("Tańlawdı izertleń", "Research your options", "Variantlarni o‘rganing", "Изучите варианты"),
  L(["Ózińizge ne áhmiyetli ekenin jazıń: qánigelik, qala, bahası.", "8–10 universitetten dizim dúziń.", "IELTS hám SAT testlerine tayarlanıp, oqıw baslanıwınan keminde 12 ay burın tapsırıń."],
    ["Write down what matters to you: subject, place, price.", "Make a list of 8 to 10 universities.", "Prepare for IELTS and the SAT and sit them at least 12 months before you start."],
    ["O‘zingizga nima muhimligini yozing: yo‘nalish, joy, narx.", "8–10 universitetdan ro‘yxat tuzing.", "IELTS va SATga tayyorlanib, o‘qish boshlanishidan kamida 12 oy oldin topshiring."],
    ["Запишите, что для вас важно: специальность, место, цена.", "Составьте список из 8–10 вузов.", "Готовьтесь к IELTS и SAT и сдайте их минимум за 12 месяцев до начала учёбы."]),
  L("Mámleketlerdi salıstırıw", "Compare countries", "Davlatlarni solishtirish", "Сравнить страны")),
 (9, 3, "abroad/calculator/", L("Qarjısın tabıń", "Finance your studies", "Mablag‘ toping", "Найдите деньги"),
  L(["Bir jıllıq xarejetti esaplań: oqıw, jatar jay, awqat, jol.", "Universitettiń xalıqaralıq oqıwshılarǵa járdem beretuǵının tekseriń.", "Járdem formalarınıń múddeti kóbinese arza menen bir waqıtta: keshikpeń."],
    ["Work out the cost of one year: tuition, room, food, travel.", "Check whether the university gives aid to international students.", "Aid forms are often due together with the application, so do not leave them for later."],
    ["Bir yillik xarajatni hisoblang: o‘qish, yotoqxona, ovqat, yo‘l.", "Universitet xalqaro o‘quvchilarga yordam berishini tekshiring.", "Yordam shakllarining muddati ko‘pincha ariza bilan bir vaqtda: kechikmang."],
    ["Посчитайте расходы на год: учёба, жильё, еда, дорога.", "Проверьте, помогает ли вуз иностранным студентам.", "Формы на помощь часто сдают вместе с заявкой: не откладывайте."]),
  L("Xarejet esaplaǵıshı", "Cost calculator", "Xarajat kalkulyatori", "Калькулятор расходов")),
 (12, 6, "abroad/commonapp/", L("Arzanı toltırıń", "Complete your application", "Arizani to‘ldiring", "Подайте заявку"),
  L(["Hár universitettiń talabın bólek jazıp alıń.", "Tabel, usınıs xatları, test ballları hám essedi jıynań.", "Early Decision tańlasańız, qabıllansańız sol jerge barıwǵa wáde beresiz."],
    ["Write down what each university asks for, one by one.", "Collect your transcript, recommendation letters, test scores and essay.", "If you choose Early Decision, you promise to go there if you are accepted."],
    ["Har bir universitet talabini alohida yozib oling.", "Tabel, tavsiya xatlari, test ballari va esseni yig‘ing.", "Early Decision tanlasangiz, qabul qilinsangiz o‘sha yerga borishga va’da berasiz."],
    ["Выпишите требования каждого вуза отдельно.", "Соберите табель, рекомендации, баллы тестов и эссе.", "Выбирая Early Decision, вы обещаете пойти туда, если вас примут."]),
  L("Common App qollanbası", "Common App guide", "Common App qo‘llanmasi", "Гид по Common App")),
 (5, 3, "abroad/checklist/", L("Studentlik viza alıń", "Apply for your student visa", "Talabalik vizasini oling", "Получите студенческую визу"),
  L(["Universitetten I-20 formasın alıń.", "SEVIS hám viza tólemlerin tóleń.", "Elshixanadaǵı intervyuǵa jazılıń."],
    ["Get the I-20 form from your university.", "Pay the SEVIS fee and the visa fee.", "Book the interview at the embassy."],
    ["Universitetdan I-20 shaklini oling.", "SEVIS va viza to‘lovlarini to‘lang.", "Elchixonadagi suhbatga yoziling."],
    ["Получите от вуза форму I-20.", "Оплатите сбор SEVIS и визовый сбор.", "Запишитесь на собеседование в посольство."]),
  L("Hújjetler dizimi", "Document checklist", "Hujjatlar ro‘yxati", "Список документов")),
 (4, 2, None, L("Jolǵa tayarlanıń", "Prepare for your departure", "Yo‘lga tayyorlaning", "Подготовьтесь к отъезду"),
  L(["EducationUSA ótkeretuǵın sapar aldı ushırasıwına qatnasıń.", "Biletti viza qolıńızǵa tiygennen keyin alıń.", "I-20 da jazılǵan kúnnen 30 kúnnen erte kirmeń."],
    ["Go to the pre-departure meeting that EducationUSA holds.", "Buy the ticket only after you have the visa.", "Do not enter the US more than 30 days before the date on your I-20."],
    ["EducationUSA o‘tkazadigan safar oldi uchrashuviga qatnashing.", "Chiptani viza qo‘lingizga tekkandan keyin oling.", "I-20da yozilgan kundan 30 kundan erta kirmang."],
    ["Сходите на встречу перед отъездом, её проводит EducationUSA.", "Билет покупайте только после получения визы.", "Не въезжайте раньше чем за 30 дней до даты в I-20."]), None),
]
T = {
 "sign": L("AQShta oqıw boyınsha rásmiy hám tólemsiz másláhát", "Official, free advice on studying in the United States", "AQSHda o‘qish bo‘yicha rasmiy va bepul maslahat", "Официальные бесплатные консультации об учёбе в США"),
 "sign2": L("AQSh Mámleketlik departamenti tarmaǵı", "A network of the U.S. Department of State", "AQSH Davlat departamenti tarmog‘i", "Сеть Государственного департамента США"),
 "f": L([("400+", "másláhát orayı dúnyada"), ("175+", "mámleket hám aymaq"), ("4", "oray Ózbekstanda"), ("0 sum", "oqıwshı ushın bahası")],
        [("400+", "advice centres in the world"), ("175+", "countries and territories"), ("4", "centres in Uzbekistan"), ("0 soum", "price for a student")],
        [("400+", "maslahat markazi dunyoda"), ("175+", "mamlakat va hudud"), ("4", "markaz O‘zbekistonda"), ("0 so‘m", "o‘quvchi uchun narxi")],
        [("400+", "центров в мире"), ("175+", "стран и территорий"), ("4", "центра в Узбекистане"), ("0 сум", "цена для ученика")]),
 "h_what": L("Bul ne?", "What is it?", "Bu nima?", "Что это?"),
 "what": L("EducationUSA AQShtaǵı akkreditaciyadan ótken barlıq universitetler haqqında tuwrı hám jańa maǵlıwmat beredi. Másláhátshi universitet tańlawda, qarjı izlewde, arza hám viza hújjetlerinde ne islew kerek ekenin túsindiredi.",
           "EducationUSA gives correct, current information about all accredited universities in the US. An adviser explains what to do when you choose a university, look for money, apply and prepare your visa papers.",
           "EducationUSA AQSHdagi akkreditatsiyadan o‘tgan barcha universitetlar haqida to‘g‘ri va yangi ma’lumot beradi. Maslahatchi universitet tanlash, mablag‘ izlash, ariza va viza hujjatlarida nima qilish kerakligini tushuntiradi.",
           "EducationUSA даёт точную и свежую информацию обо всех аккредитованных вузах США. Консультант объясняет, что делать при выборе вуза, поиске денег, подаче заявки и подготовке визовых документов."),
 "not": L("Olar oqıwǵa qabıllawdı da, stipendiyanı da, vizanı da wáde etpeydi. Pulǵa «kepillik» beretuǵın adam EducationUSA emes.",
          "They do not promise admission, a scholarship or a visa. Anyone who sells you a “guarantee” is not EducationUSA.",
          "Ular qabulni ham, stipendiyani ham, vizani ham va’da qilmaydi. Pulga «kafolat» beradigan odam EducationUSA emas.",
          "Они не обещают ни зачисления, ни стипендии, ни визы. Тот, кто продаёт «гарантию», — не EducationUSA."),
 "left": L("kún qaldı", "days left", "kun qoldi", "дней осталось"), "over": L("Arza qabıllaw tamamlandı", "Applications are closed", "Ariza qabuli tugadi", "Приём заявок завершён"),
 "ty": L("Tech Youth 2027: AQShqa tólemsiz sapar", "Tech Youth 2027: a free trip to the US", "Tech Youth 2027: AQSHga bepul safar", "Tech Youth 2027: бесплатная поездка в США"),
 "ty_d": L("Arza 12-yanvar 2027-jıl, 22:00 ge shekem (Tashkent waqtı)", "Apply by 12 January 2027, 22:00 (Tashkent time)", "Ariza 2027-yil 12-yanvar, 22:00 gacha (Toshkent vaqti)", "Заявка до 12 января 2027, 22:00 (по Ташкенту)"),
 "ty_p": L("15–18 jaslılar 12–31-iyul kúnleri Virdjiniya texnologiya universitetinde (Virginia Tech) texnologiya hám jasalma intellekt úyrenedi, amerikalı shańaraqta jasaydı hám Vashingtonǵa baradı. Ózbekstan qatnasatuǵın 12 mámlekettiń biri.",
           "From 12 to 31 July, young people aged 15 to 18 study technology and artificial intelligence at Virginia Tech, live with an American family and visit Washington. Uzbekistan is one of the 12 partner countries.",
           "15–18 yoshlilar 12–31-iyul kunlari Virginia Tech universitetida texnologiya va sun’iy intellektni o‘rganadi, amerikalik oilada yashaydi va Vashingtonga boradi. O‘zbekiston qatnashadigan 12 mamlakatdan biri.",
           "С 12 по 31 июля подростки 15–18 лет изучают технологии и искусственный интеллект в Virginia Tech, живут в американской семье и едут в Вашингтон. Узбекистан — одна из 12 стран-партнёров."),
 "ty_l": L(["12-iyul 2027-jılı 15–18 jasta bolıw (13.07.2008 – 12.07.2012 aralıǵında tuwılǵan)", "Inglis tili ortadan joqarı dárejede", "Programmadan keyin óz mektebinde keminde yarım jıl oqıw, sonlıqtan 9–10-klass ushın qolay", "Ushaq, viza, jatar jay hám awqat tólenedi", "Hár mámleketten 5–6 finalist tańlanadı, juwap 2027-jıl aprelde"],
           ["Be 15 to 18 years old on 12 July 2027 (born between 13.07.2008 and 12.07.2012)", "English above intermediate level", "Study at your school for at least one more semester afterwards, so it suits grades 9 and 10", "Flights, visa, room and meals are paid for", "Each country chooses 5 or 6 finalists; answers come in April 2027"],
           ["2027-yil 12-iyulda 15–18 yoshda bo‘lish (13.07.2008 – 12.07.2012 oralig‘ida tug‘ilgan)", "Ingliz tili o‘rtadan yuqori darajada", "Dasturdan keyin o‘z maktabida kamida yarim yil o‘qish, shuning uchun 9–10-sinfga mos", "Aviachipta, viza, turar joy va ovqat to‘lanadi", "Har mamlakatdan 5–6 finalist tanlanadi, javob 2027-yil aprelda"],
           ["12 июля 2027 года вам должно быть 15–18 лет (рождены с 13.07.2008 по 12.07.2012)", "Английский выше среднего", "После программы учиться в своей школе ещё хотя бы полугодие, поэтому подходит 9–10 классам", "Перелёт, виза, жильё и питание оплачены", "От каждой страны выбирают 5–6 финалистов, ответ в апреле 2027 года"]),
 "ty_b": L("Shártler hám arza", "Rules and application", "Shartlar va ariza", "Условия и заявка"),
 "h_road": L("Bes qádemli jol", "The road in five steps", "Besh qadamli yo‘l", "Дорога из пяти шагов"),
 "road_p": L("Házirgi klasıńızdı tańlań: mektepti pitkergen jılı gúzde oqıw baslaw ushın hár qádemniń waqtı shıǵadı.", "Choose your grade now. You will see when to take each step to start in the autumn after you finish school.", "Hozirgi sinfingizni tanlang: maktabni bitirgan yili kuzda o‘qishni boshlash uchun har qadamning vaqti chiqadi.", "Выберите свой класс: появятся сроки каждого шага, чтобы начать учёбу осенью после выпуска."),
 "gr": L("{}-klass", "Grade {}", "{}-sinf", "{} класс"), "mb": L("oqıwdan {} ay burın", "{} months before you start", "o‘qishdan {} oy oldin", "за {} мес. до учёбы"),
 "start": L("Oqıw baslanadı", "Studies begin", "O‘qish boshlanadi", "Начало учёбы"),
 "st": L(["ótti", "házir", "keyin"], ["passed", "now", "later"], ["o‘tdi", "hozir", "keyin"], ["прошло", "сейчас", "позже"]),
 "mon": L("yanvar,fevral,mart,aprel,may,iyun,iyul,avgust,sentyabr,oktyabr,noyabr,dekabr", "January,February,March,April,May,June,July,August,September,October,November,December", "yanvar,fevral,mart,aprel,may,iyun,iyul,avgust,sentabr,oktabr,noyabr,dekabr", "январь,февраль,март,апрель,май,июнь,июль,август,сентябрь,октябрь,ноябрь,декабрь"),
 "late": L("«Ótti» degen sóz keshiktińiz degeni emes: másláhátshi menen jeke joba dúziń.", "“Passed” does not mean it is too late: make your own plan with a counsellor.", "«O‘tdi» degani kechikdingiz degani emas: maslahatchi bilan shaxsiy reja tuzing.", "«Прошло» не значит «поздно»: составьте личный план с консультантом."),
 "road_n": L("Aylar EducationUSA broshyurasınan alınǵan; anıq múddetlerdi universitettiń óz saytınan qarań.", "The months come from an EducationUSA brochure. Check exact deadlines on each university’s own website.", "Oylar EducationUSA broshyurasidan olingan; aniq muddatlarni universitetning o‘z saytidan qarang.", "Месяцы взяты из брошюры EducationUSA; точные сроки смотрите на сайте вуза."),
 "h_map": L("Oraylar qay jerde?", "Where are the centres?", "Markazlar qayerda?", "Где находятся центры?"),
 "map_p": L("Qaraqalpaqstanda oray joq, biraq kóp ushırasıwlar Zoom arqalı ótedi, yaǵnıy úyden qatnasıwǵa boladı.", "There is no centre in Karakalpakstan, but many sessions are held on Zoom, so you can join from home.", "Qoraqalpog‘istonda markaz yo‘q, lekin ko‘p uchrashuvlar Zoom orqali o‘tadi, ya’ni uydan qatnashish mumkin.", "В Каракалпакстане центра нет, но многие встречи проходят в Zoom, участвовать можно из дома."),
 "keg": L("Kegeyli", "Kegeyli", "Kegeyli", "Кегейли"), "tas": L("Tashkent (2)", "Tashkent (2)", "Toshkent (2)", "Ташкент (2)"), "qar": L("Qarshı", "Qarshi", "Qarshi", "Карши"), "nam": L("Namangan", "Namangan", "Namangan", "Наманган"), "km": L("km", "km", "km", "км"),
 "map_n": L("Aralıqlar Kegeyliden tuwrı sızıq boyınsha, shama menen.", "Distances are from Kegeyli in a straight line, rounded.", "Masofalar Kegeylidan to‘g‘ri chiziq bo‘yicha, taxminan.", "Расстояния от Кегейли по прямой, примерно."),
 "cen": [
  (L("Tashkent, AQSh elshixanası", "Tashkent, U.S. Embassy", "Toshkent, AQSH elchixonasi", "Ташкент, посольство США"), L("Moyqorǵan kóshesi 3, Yunusabad rayonı. Dúyshembi–juma, saatları kúnge qaray ózgeredi, sonlıqtan aldınnan jazılıń.", "3 Moyqorghon Street, Yunusobod district. Monday to Friday; the hours differ by day, so make an appointment.", "Moyqo‘rg‘on ko‘chasi 3, Yunusobod tumani. Dushanba–juma, soatlari kunga qarab farq qiladi, shuning uchun oldindan yoziling.", "Ул. Мойкургон, 3, Юнусабадский район. Понедельник–пятница, часы зависят от дня, поэтому записывайтесь заранее."), "+998 78 140-24-47", "tashkent@educationusa.org"),
  (L("Tashkent, «El-yurt umidi» qorı", "Tashkent, El-Yurt Umidi Foundation", "Toshkent, «El-yurt umidi» jamg‘armasi", "Ташкент, фонд «Эл-юрт умиди»"), L("Jańa oray, 30-noyabr 2026-jılı ashıldı. Ayrıqsha itibar STEM baǵdarlarına.", "The new centre, opened on 30 November 2026, with special attention to STEM subjects.", "Yangi markaz, 2026-yil 30-noyabrda ochildi. Alohida e’tibor STEM yo‘nalishlariga.", "Новый центр, открыт 30 ноября 2026 года. Особое внимание STEM-специальностям."), "", "tashkent@educationusa.org"),
  (L("Qarshı, American Corner", "Qarshi, American Corner", "Qarshi, American Corner", "Карши, American Corner"), L("Abdulla Oripov mektebi imaratı, Islam Karimov kóshesi 219.", "Abdulla Oripov School building, 219 Islam Karimov Street.", "Abdulla Oripov maktabi binosi, Islom Karimov ko‘chasi 219.", "Здание школы имени Абдуллы Арипова, ул. Ислама Каримова, 219."), "", ""),
  (L("Namangan, American Corner", "Namangan, American Corner", "Namangan, American Corner", "Наманган, American Corner"), L("2023-jıldan berli isleydi.", "Open since 2023.", "2023-yildan beri ishlaydi.", "Работает с 2023 года."), "", "namangan@educationusa.org"),
 ],
 "nuk": L("2026-jıl 24-sentyabrde elshixananıń Freedom 250 kórgizbesi birinshi márte Qaraqalpaqstanǵa, Nókiske keldi. Onda EducationUSA da qatnastı, 21 400 den aslam adam keldi.", "On 24 September 2026 the embassy’s Freedom 250 expo came to Karakalpakstan for the first time, to Nukus. EducationUSA took part, and more than 21,400 people came.", "2026-yil 24-sentabrda elchixonaning Freedom 250 ko‘rgazmasi birinchi marta Qoraqalpog‘istonga, Nukusga keldi. Unda EducationUSA ham qatnashdi, 21 400 dan ortiq kishi keldi.", "24 сентября 2026 года выставка посольства Freedom 250 впервые приехала в Каракалпакстан, в Нукус. Участвовала и EducationUSA, пришло более 21 400 человек."),
 "h_how": L("Kegeyliden qalay baslaw kerek?", "How do you begin from Kegeyli?", "Kegeylidan qanday boshlash kerak?", "Как начать из Кегейли?"),
 "how": [
  (L("Telegram kanalına jazılıń", "Join the Telegram channel", "Telegram kanaliga yoziling", "Подпишитесь на Telegram-канал"), L("@EducationUSA_Tashkent kanalında hár háptelik ushırasıwlar, Zoom siltemeleri hám stipendiyalar jazıladı.", "@EducationUSA_Tashkent posts weekly sessions, Zoom links and scholarships.", "@EducationUSA_Tashkent kanalida har haftalik uchrashuvlar, Zoom havolalari va stipendiyalar yoziladi.", "В @EducationUSA_Tashkent пишут о еженедельных встречах, ссылках Zoom и стипендиях.")),
  (L("«Five Steps to U.S. Study» sabaǵına qatnasıń", "Attend “Five Steps to U.S. Study”", "«Five Steps to U.S. Study» darsiga qatnashing", "Посетите «Five Steps to U.S. Study»"), L("Ayına yamasa eki ayda bir márte boladı, ózbek hám rus tillerinde de ótedi.", "It is held every month or two, also in Uzbek and Russian.", "Oyda yoki ikki oyda bir marta bo‘ladi, o‘zbek va rus tillarida ham o‘tadi.", "Проходит раз в один-два месяца, в том числе на узбекском и русском.")),
  (L("Jeke ushırasıwǵa jazılıń", "Book an individual meeting", "Yakka uchrashuvga yoziling", "Запишитесь на личную встречу"), L("Ádette aldın usı sabaqqa qatnasıw shárt, biraq Tashkentke qısqa waqıtqa kelgen wálayat oqıwshıları ushın jeńillik bar.", "You normally have to attend that session first, but there are exceptions for students from the regions who visit Tashkent for a short time.", "Odatda avval shu darsga qatnashish shart, lekin Toshkentga qisqa vaqtga kelgan viloyat o‘quvchilari uchun yengillik bor.", "Обычно сначала нужно посетить это занятие, но для учеников из регионов, приехавших в Ташкент ненадолго, делают исключение.")),
  (L("Sorawlarıńızdı aldın ala jazıń", "Write your questions first", "Savollaringizni oldindan yozing", "Заранее запишите вопросы"), L("Eki-úsh anıq soraw uzın áńgimeden paydalıraq. Tómendegi xattı paydalanıń.", "Two or three clear questions help more than a long talk. Use the letter below.", "Ikki-uch aniq savol uzoq suhbatdan foydaliroq. Quyidagi xatdan foydalaning.", "Два-три точных вопроса полезнее долгой беседы. Возьмите письмо ниже.")),
 ],
 "mail": L("Tayar xat (inglisshe)", "A letter you can use", "Tayyor xat (inglizcha)", "Готовое письмо (на английском)"), "copy": L("Kóshirip alıw", "Copy", "Nusxa olish", "Скопировать"), "copied": L("Kóshirildi", "Copied", "Nusxa olindi", "Скопировано"),
 "h_prog": L("Qanday programmalar bar?", "Which programmes are there?", "Qanday dasturlar bor?", "Какие есть программы?"),
 "prog": [
  ("College Prep Club", L("9–10-klass, tólemsiz", "Grades 9–10, free", "9–10-sinf, bepul", "9–10 классы, бесплатно"), L("AQSh universitetlerine tayarlaytuǵın onlayn klub, háptesine 5 saatqa shekem. IELTS 5.5 kerek. Biz tapqan sońǵı daǵaza 2024-jıl gúzdegi: jańasın kanaldan kútiń.", "An online club that prepares you for US universities, about 5 hours a week. It needs IELTS 5.5. The last notice we found is from autumn 2024, so watch the channel for a new one.", "AQSH universitetlariga tayyorlaydigan onlayn klub, haftasiga 5 soatcha. IELTS 5.5 kerak. Biz topgan so‘nggi e’lon 2024-yil kuzidan: yangisini kanaldan kuting.", "Онлайн-клуб подготовки к вузам США, около 5 часов в неделю. Нужен IELTS 5.5. Последнее объявление, которое мы нашли, — осень 2024 года: следите за каналом.")),
  ("EducationUSA Academy", L("15–17 jas", "Ages 15–17", "15–17 yosh", "15–17 лет"), L("AQSh universitetleri ótkeretuǵın jazǵı kurslar, onlayn túri de bar. Bahasın hám stipendiyasın hár jılı tekseriń.", "Summer courses run by US universities, some of them online. Check the price and scholarships each year.", "AQSH universitetlari o‘tkazadigan yozgi kurslar, onlayn turi ham bor. Narxi va stipendiyasini har yili tekshiring.", "Летние курсы при вузах США, есть и онлайн. Цену и стипендии проверяйте каждый год.")),
  ("Global UGRAD", L("Studentler ushın, 11-yanvar 2027", "For university students, 11 January 2027", "Talabalar uchun, 2027-yil 11-yanvar", "Для студентов, 11 января 2027"), L("Ózbekstan universitetiniń studentleri AQShta bir semestr oqıydı. Pitkeriwshilerimizge aytıń.", "Students of universities in Uzbekistan study for one semester in the US. Tell our graduates.", "O‘zbekiston universitetlari talabalari AQSHda bir semestr o‘qiydi. Bitiruvchilarimizga ayting.", "Студенты вузов Узбекистана учатся семестр в США. Расскажите нашим выпускникам.")),
 ],
 "h_num": L("Ózbekstannan AQShqa barǵan studentler", "Students from Uzbekistan in the US", "O‘zbekistondan AQSHga borgan talabalar", "Студенты из Узбекистана в США"),
 "num_p": L("Jeti jılda olardıń sanı eki esege artıq kóbeydi. 2024/25-oqıw jılında 787 si bakalavriatta oqıǵan.", "In seven years their number more than doubled. In 2024/25, 787 of them were undergraduates.", "Yetti yilda ularning soni ikki baravardan ko‘proq oshdi. 2024/25-o‘quv yilida 787 nafari bakalavriatda o‘qigan.", "За семь лет их стало больше чем вдвое. В 2024/25 году 787 из них учились в бакалавриате."),
 "num_s": L("Derek: Open Doors, 2025-jılǵı mámleket beti.", "Source: Open Doors, country sheet of 2025.", "Manba: Open Doors, 2025-yilgi mamlakat varag‘i.", "Источник: Open Doors, страновой лист 2025 года."),
 "h_visa": L("Viza haqqında ne biliw kerek?", "What should you know about the visa?", "Viza haqida nimani bilish kerak?", "Что нужно знать о визе?"),
 "visa": [("I-20", L("Universitet beretuǵın forma. Onsız studentlik viza (F-1) sorap bolmaydı.", "The form your university gives you. Without it you cannot ask for a student visa (F-1).", "Universitet beradigan shakl. Usiz talabalik vizasi (F-1) so‘rab bo‘lmaydi.", "Форма от вуза. Без неё нельзя просить студенческую визу (F-1).")),
  ("$350 + $185", L("SEVIS tólemi hám viza arzası tólemi. Ekewi bólek tólenedi.", "The SEVIS fee and the visa application fee. You pay them separately.", "SEVIS to‘lovi va viza arizasi to‘lovi. Ikkalasi alohida to‘lanadi.", "Сбор SEVIS и сбор за визовую анкету. Платятся отдельно.")),
  (L("Ashıq akkaunt", "Open accounts", "Ochiq akkaunt", "Открытые аккаунты"), L("Studentlik viza soraǵanlar social tarmaqtaǵı barlıq akkauntların ashıq qılıwı kerek.", "People who ask for a student visa must set all their social media accounts to public.", "Talabalik vizasi so‘raganlar ijtimoiy tarmoqdagi barcha akkauntlarini ochiq qilishi kerak.", "Кто просит студенческую визу, должен сделать все аккаунты в соцсетях открытыми.")),
  (L("39 mámleket", "39 countries", "39 davlat", "39 стран"), L("AQSh viza beriwdi sheklegen mámleketler dizimi bar. Biz kórgen dizimde Ózbekstan joq. Qaǵıydalar ózgerip turadı: arza aldında elshixana saytın qarań.", "There is a list of countries for which the US limits visas. Uzbekistan is not on the list we read. Rules change, so look at the embassy website before you apply.", "AQSH viza berishni cheklagan davlatlar ro‘yxati bor. Biz ko‘rgan ro‘yxatda O‘zbekiston yo‘q. Qoidalar o‘zgarib turadi: ariza oldidan elchixona saytini qarang.", "Есть список стран, для которых США ограничили визы. В списке, который мы читали, Узбекистана нет. Правила меняются: перед подачей проверьте сайт посольства."))],
 "h_q": L("Sorawlar", "Questions", "Savollar", "Вопросы"),
 "qa": [
  (L("Bul haqıyqattan da tólemsiz be?", "Is it really free?", "Bu rostdan ham bepulmi?", "Это правда бесплатно?"), L("Awa, másláhát hám topar ushırasıwları tólemsiz. Testler, universitet arzaları hám viza ushın tólemler bólek.", "Yes, advice and group sessions are free. Tests, university applications and the visa have their own fees.", "Ha, maslahat va guruh uchrashuvlari bepul. Testlar, universitet arizalari va viza to‘lovlari alohida.", "Да, консультации и групповые встречи бесплатны. Тесты, заявки в вузы и виза оплачиваются отдельно.")),
  (L("Inglis tilim ele kúshli emes. Bolama?", "My English is not strong yet. Can I still go?", "Ingliz tilim hali kuchli emas. Bo‘ladimi?", "Мой английский ещё слабый. Можно?"), L("Boladı. Kóp ushırasıwlar inglisshe, biraq «Five Steps» sabaǵı ózbek hám rus tillerinde de ótedi.", "Yes. Most sessions are in English, but “Five Steps” is also held in Uzbek and Russian.", "Bo‘ladi. Ko‘p uchrashuvlar inglizcha, lekin «Five Steps» darsi o‘zbek va rus tillarida ham o‘tadi.", "Можно. Большинство встреч на английском, но «Five Steps» проводят также на узбекском и русском.")),
  (L("Qaysı klastan baslaw kerek?", "Which grade should I start in?", "Qaysi sinfdan boshlash kerak?", "С какого класса начинать?"), L("Eń jaqsısı 9–10-klass: testlerge hám universitet tańlawǵa waqıt jetedi. 11-klasta da másláhát alıwǵa boladı.", "Grade 9 or 10 is best, because there is time for tests and for choosing universities. In grade 11 you can still get advice.", "Eng yaxshisi 9–10-sinf: testlarga va universitet tanlashga vaqt yetadi. 11-sinfda ham maslahat olish mumkin.", "Лучше всего с 9–10 класса: хватит времени на тесты и выбор вузов. В 11 классе консультация тоже возможна.")),
  (L("Ata-anam da qatnasa ala ma?", "Can my parents ask too?", "Ota-onam ham so‘rashi mumkinmi?", "Могут ли спросить родители?"), L("Awa, xat jazıp yamasa qońıraw etip sorawǵa boladı. Qarjı hám viza haqqındaǵı sorawlardı birge talqılaǵan jaqsı.", "Yes, they can write or call. It is a good idea to talk about money and the visa together.", "Ha, xat yozib yoki qo‘ng‘iroq qilib so‘rash mumkin. Mablag‘ va viza haqidagi savollarni birga muhokama qilgan ma’qul.", "Да, можно написать или позвонить. Деньги и визу лучше обсуждать вместе.")),
 ],
 "cta": L("Aldın mektepte sóylesip alayıq", "Talk to us at school first", "Avval maktabda gaplashib olaylik", "Сначала поговорим в школе"),
 "cta_p": L("Mektep másláhátshisi universitetler dizimin dúziwge, sorawlardı tayarlawǵa hám xattı tekseriwge járdem beredi.", "The school counsellor helps you make a list of universities, prepare your questions and check your letter.", "Maktab maslahatchisi universitetlar ro‘yxatini tuzishga, savollarni tayyorlashga va xatni tekshirishga yordam beradi.", "Школьный консультант поможет составить список вузов, подготовить вопросы и проверить письмо."),
 "b1": L("Mektep másláhátshisi", "School counsellor", "Maktab maslahatchisi", "Школьный консультант"), "b2": L("Telegram kanalı", "Telegram channel", "Telegram kanali", "Telegram-канал"),
 "docs": L("Rásmiy betler", "Official pages", "Rasmiy sahifalar", "Официальные страницы"),
 "links": [(L("Elshixananıń EducationUSA beti", "EducationUSA page of the embassy", "Elchixonaning EducationUSA sahifasi", "Страница EducationUSA посольства"), E + "educationusa-advising-center/"), (L("Jańa oray haqqında", "About the new centre", "Yangi markaz haqida", "О новом центре"), E + "new-educationusa-center-tashkent/"),
  ("Tech Youth 2027", E + "techyouth/"), ("Global UGRAD", E + "global-undergraduate-exchange-program/"), (L("Vizalar", "Visas", "Vizalar", "Визы"), E + "visas/"), ("educationusa.state.gov", "https://educationusa.state.gov")],
 "srcn": L("Maǵlıwmatlar 26-dekabr 2026-jılı alındı. Saatlar, tólemler hám múddetler ózgeriwi múmkin: barıwdan yamasa arza beriwden aldın rásmiy betti tekseriń. Bul bet mektep tárepinen tayarlanǵan.", "Facts were read on 26 December 2026. Hours, fees and deadlines may change, so check the official page before you go or apply. Our school wrote this page.", "Ma’lumotlar 2026-yil 26-dekabrda olindi. Soatlar, to‘lovlar va muddatlar o‘zgarishi mumkin: borishdan yoki ariza berishdan oldin rasmiy sahifani tekshiring. Bu sahifani maktab tayyorlagan.", "Данные собраны 26 декабря 2026 года. Часы, сборы и сроки могут измениться: проверьте официальную страницу перед визитом или подачей. Страницу подготовила школа."),
}
NUM = [("17/18", 570), ("18/19", 571), ("19/20", 546), ("20/21", 538), ("21/22", 631), ("22/23", 1089), ("23/24", 1219), ("24/25", 1310)]
CSS = """<style>.eus{--g:#00603f;--y:#ffcb1f;--k:#1d2326;--b:#0a4f9e;--a:light-dark(#00603f,#6fd6a8);margin:28px 0 8px;font-size:16.5px;line-height:1.6}.eus *{min-width:0}
.eus h2{font-size:clamp(21px,3.4vw,27px);line-height:1.2;margin:46px 0 12px}.eus p{margin:0 0 14px}
.eus-sg{background:var(--g);color:#fff;border-radius:20px;padding:7px}.eus-sg>div{border:3px solid #fff;border-radius:14px;padding:22px}.eus-sg strong{display:block;font:800 clamp(25px,4.6vw,38px)/1.15 Inter Tight,Inter,sans-serif}.eus-sg p{margin:8px 0 18px;color:#dff5ea}
.eus-f{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;border-top:3px solid #fff;padding-top:16px}.eus-f b{display:block;font:800 clamp(25px,3.8vw,33px)/1.1 Inter Tight,Inter,sans-serif;color:var(--y)}.eus-f span{display:block;font-size:14.5px;line-height:1.35;margin-top:4px}
.eus-no{background:light-dark(#fff3c4,#3b3211);border-radius:16px;padding:16px 20px;font-weight:600}
.eus-ty{background:var(--y);color:#17130a;border-radius:22px;padding:24px;margin-top:34px;display:grid;grid-template-columns:190px 1fr;gap:10px 26px;align-items:start}.eus-ty h2{margin:0 0 4px;color:inherit}.eus-ty ul{padding-left:20px;margin:0 0 18px}.eus-ty li{margin:0 0 6px}
.eus-di{position:relative;width:170px;height:170px;margin:6px auto;display:grid;place-items:center;text-align:center}.eus-di:before{content:"";position:absolute;inset:25px;transform:rotate(45deg);border:4px solid #17130a;border-radius:14px}.eus-di div{position:relative}.eus-di strong{display:block;font:800 46px/1 Inter Tight,Inter,sans-serif}.eus-di span{font-size:14px;font-weight:700;display:block;line-height:1.2;max-width:84px;margin:3px auto 0}
.eus a.eus-b{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:6px 20px;border-radius:12px;background:#17130a;color:#fff;font-weight:700;text-decoration:none;text-align:center}.eus a.eus-b.o{background:transparent;color:inherit;border:2px solid currentColor}
.eus-ch{display:flex;gap:8px;margin:0 0 14px}.eus-ch button{flex:1;min-height:50px;border-radius:12px;border:3px solid var(--g);background:var(--card);color:inherit;font:700 16px Inter,sans-serif;margin:0;padding:0 8px;cursor:pointer;box-shadow:none}.eus-ch button[aria-pressed=true]{background:var(--g);color:#fff}
.eus-r{list-style:none;margin:0;position:relative;background:var(--k);border-radius:22px;padding:26px 18px 22px 74px}.eus-r:before{content:"";position:absolute;left:34px;top:0;bottom:0;width:6px;background:repeating-linear-gradient(var(--y) 0 26px,transparent 26px 48px)}
.eus-r li{position:relative;background:var(--g);color:#fff;border-radius:14px;padding:5px;margin:0 0 20px}.eus-r li>div{border:2px solid #fff;border-radius:10px;padding:14px 18px 16px}.eus-r li:before{content:attr(data-n);position:absolute;left:-59px;top:18px;width:44px;height:44px;border-radius:50%;background:var(--y);color:#17130a;font:800 21px/44px Inter Tight,Inter,sans-serif;text-align:center;box-shadow:0 0 0 5px var(--k)}
.eus-r h3{margin:0;font-size:clamp(19px,2.8vw,23px);line-height:1.2;color:#fff}.eus-r .w{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:center;margin:7px 0 10px;font-weight:700;color:var(--y)}.eus-r .w small{font-size:14px;color:#dff5ea;font-weight:500}.eus-r em{font-style:normal;font-size:14px;font-weight:700;border-radius:7px;padding:1px 9px;background:#fff;color:var(--g)}.eus-r em[data-s="1"]{background:var(--y);color:#17130a}.eus-r em:empty{display:none}
.eus-r ul{margin:0;padding-left:20px}.eus-r ul li{all:unset;display:list-item;margin:0 0 5px}.eus-r ul li:before{content:none}.eus-r a{display:inline-block;margin-top:8px;color:#fff;font-weight:700;text-underline-offset:4px;padding:5px 0}.eus-r .z{background:transparent;margin:0;color:#fff;font:800 clamp(19px,3vw,24px)/1.3 Inter Tight,Inter,sans-serif;padding:14px 0 6px}.eus-r .z:before{content:"★";top:10px}
.eus-sm{font-size:14.5px;color:var(--soft)}
.eus-mp{background:var(--b);color:#fff;border-radius:22px;padding:16px}.eus-mp svg{display:block;width:100%;height:auto}.eus-mp text{font:700 19px Inter,sans-serif;fill:#fff;paint-order:stroke;stroke:#0a4f9e;stroke-width:6px}.eus-mp .k{font-size:16px;font-weight:600}
.eus-c{display:grid;grid-template-columns:1fr 1fr;gap:0 28px;margin-top:10px}.eus-c div{padding:14px 0;border-bottom:1px solid var(--line)}.eus-c b{display:block;font-size:17.5px}.eus-c span{display:block;font-size:15.5px;line-height:1.5}.eus-c a{display:inline-block;margin-right:16px;padding:5px 0;color:var(--a);font-weight:600;overflow-wrap:anywhere}
.eus-s{list-style:none;counter-reset:s;margin:0 0 22px;padding:0}.eus-s li{counter-increment:s;position:relative;padding:3px 0 18px 58px}.eus-s li:before{content:counter(s);position:absolute;left:0;top:0;width:42px;height:42px;border-radius:10px;background:var(--b);color:#fff;font:800 20px/42px Inter Tight,Inter,sans-serif;text-align:center}.eus-s b{display:block;font-size:17.5px}
.eus-m{border:2px solid var(--line);background:var(--card);border-radius:20px;overflow:hidden}.eus-m>div{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 20px;background:var(--b);color:#fff}.eus-m button{flex:none;min-height:44px;border:0;border-radius:12px;background:#fff;color:var(--b);font:700 15px Inter,sans-serif;padding:0 18px;margin:0;cursor:pointer;box-shadow:none}.eus-m pre{margin:0;padding:18px 20px;white-space:pre-wrap;overflow-wrap:anywhere;font:15.5px/1.6 Inter,sans-serif;background:none;color:inherit;border:0}
.eus-d{list-style:none;margin:0;padding:0}.eus-d li{display:grid;grid-template-columns:210px 1fr;gap:4px 22px;padding:15px 0;border-bottom:1px solid var(--line);align-items:baseline}.eus-d strong{font:800 21px/1.2 Inter Tight,Inter,sans-serif;color:var(--a)}.eus-d b{display:block}
.eus-n{display:grid;grid-template-columns:repeat(8,1fr);gap:clamp(4px,1.4vw,14px);height:250px}.eus-n div{display:flex;flex-direction:column;justify-content:flex-end;text-align:center}.eus-n b{font-size:clamp(13px,2.2vw,17px)}.eus-n i{display:block;background:var(--g);border-radius:7px 7px 0 0;margin:4px 0 6px}.eus-n div:last-child i{background:var(--y)}.eus-n span{font-size:clamp(13px,1.8vw,14.5px);color:var(--soft)}
.eus details{border-bottom:1px solid var(--line);padding:4px 0}.eus summary{cursor:pointer;font-weight:700;padding:11px 0}
.eus-e{background:var(--g);color:#fff;border-radius:22px;padding:26px;margin-top:44px}.eus-e h2{margin:0 0 8px;color:#fff}.eus-e div{display:flex;flex-wrap:wrap;gap:10px}.eus .eus-e a.eus-b:not(.o){background:#fff;color:var(--g)}
.eus-k{display:grid;grid-template-columns:1fr 1fr;gap:4px 20px}.eus-k a{padding:9px 0;color:var(--a);font-weight:600;overflow-wrap:anywhere}
@media(max-width:640px){.eus-f{grid-template-columns:1fr 1fr}.eus-ty{grid-template-columns:1fr}.eus-c,.eus-d li{grid-template-columns:1fr}.eus-mp text{font-size:31px}.eus-mp .k{font-size:27px}.eus-r{padding:22px 12px 18px 56px}.eus-r:before{left:22px}.eus-r li:before{left:-52px;width:38px;height:38px;line-height:38px}.eus-r li>div{padding:12px 13px 14px}}
@media(max-width:430px){.eus-k{grid-template-columns:1fr}}</style>"""
JS = r"""<script>(function(){var R=document.getElementById('eus');if(!R)return;var q=function(s){return R.querySelector(s)},all=function(s){return [].slice.call(R.querySelectorAll(s))};
var d=(Date.UTC(2027,0,12,17,0,0)-Date.now())/864e5,n=q('#eus-n');if(d>0)n.textContent=d<1?'<1':Math.floor(d);else{n.textContent='✓';q('#eus-dl').textContent=R.dataset.over}
var M=R.dataset.mon.split(','),S=R.dataset.st.split(','),t=new Date(Date.now()+5*36e5),y=t.getUTCFullYear(),m=t.getUTCMonth(),now=y*12+m;
function nm(a){return M[a%12]+' '+Math.floor(a/12)}
function pick(g){var s=((m>=8?y+1:y)+11-g)*12+7;all('.eus-ch button').forEach(function(b){b.setAttribute('aria-pressed',+b.dataset.g===g)});
all('.eus-r [data-f]').forEach(function(w){var a=s-w.dataset.f,b=s-w.dataset.t,k=now>b?0:now<a?2:1,e=w.querySelector('em');w.querySelector('span').textContent=nm(a)+' – '+nm(b);e.textContent=S[k];e.dataset.s=k});q('#eus-z').textContent=nm(s)}
all('.eus-ch button').forEach(function(b){b.onclick=function(){pick(+b.dataset.g)}});pick(10);
var c=q('#eus-cp');c.onclick=function(){var p=q('.eus-m pre'),ok=function(){c.textContent=c.dataset.ok;setTimeout(function(){c.textContent=c.dataset.t},2500)},sel=function(){var r=document.createRange();r.selectNodeContents(p);var s=getSelection();s.removeAllRanges();s.addRange(r);try{if(document.execCommand('copy'))ok()}catch(e){}};
if(navigator.clipboard)navigator.clipboard.writeText(p.textContent).then(ok,sel);else sel()}})();</script>"""


def block(i, href, up):
    t = {k: (v[i] if isinstance(v, tuple) else v) for k, v in T.items()}
    tx = lambda v: v[i] if isinstance(v, tuple) else v
    num = lambda n: f"{n:,}" if i == 1 else f"{n:,}".replace(",", " ")
    li = lambda a: "".join(f"<li>{x}</li>" for x in a)
    h = lambda k: f"<h2>{t[k]}</h2>"
    road = "".join(f'<li data-n="{n}"><div><h3>{a[i]}</h3><div class="w" data-f="{f}" data-t="{e}"><span></span><em></em><small>{t["mb"].format(f"{f}–{e}")}</small></div><ul>{li(x[i])}</ul>'
                   + (f'<a href="{href(u)}">{lb[i]} →</a>' if u else "") + "</div></li>" for n, (f, e, u, a, x, lb) in enumerate(STEPS, 1))
    pts = ((524, 223, "tas", 810, 0, -78, "middle"), (396, 348, "qar", 680, -14, 34, "end"), (614, 232, "nam", 1020, 0, 66, "middle"))
    svg = (f'<svg viewBox="0 0 700 440" role="img" aria-label="{t["h_map"]}"><path d="{UZ}" fill="#2f7fd6" stroke="#fff" stroke-width="2.5" stroke-linejoin="round"/>'
           + "".join(f'<path d="M169 150L{x} {y}" stroke="#ffcb1f" stroke-width="3" stroke-dasharray="3 8" stroke-linecap="round"/>' for x, y, *_ in pts)
           + "".join(f'<circle cx="{x}" cy="{y}" r="11" fill="#fff" stroke="#0a4f9e" stroke-width="4"/><text x="{x + dx}" y="{y + dy}" text-anchor="{an}">{t[k]}<tspan class="k" x="{x + dx}" dy="26">{num(d)} {t["km"]}</tspan></text>' for x, y, k, d, dx, dy, an in pts)
           + f'<circle cx="169" cy="150" r="12" fill="#ffcb1f" stroke="#17130a" stroke-width="4"/><text x="169" y="122" text-anchor="middle">{t["keg"]}</text></svg>')
    cen = "".join(f'<div><b>{a[i]}</b><span>{b[i]}</span>' + (f'<a href="tel:{ph.replace(" ", "").replace("-", "")}">{ph}</a>' if ph else "") + (f'<a href="mailto:{em}">{em}</a>' if em else "") + "</div>" for a, b, ph, em in t["cen"])
    bars = "".join(f'<div><b>{num(v)}</b><i style="height:{v / 1310 * 180:.0f}px"></i><span>{a}</span></div>' for a, v in NUM)
    return (f'{CSS}<section class="eus" id="eus" data-over="{t["over"]}" data-mon="{t["mon"]}" data-st="{",".join(t["st"])}"><div class="eus-sg"><div><strong>{t["sign"]}</strong><p>{t["sign2"]}</p><div class="eus-f">'
            + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in t["f"]) + f'</div></div></div>'
            f'<div class="eus-ty"><div class="eus-di"><div><strong id="eus-n">12.01</strong><span>{t["left"]}</span></div></div><div><h2>{t["ty"]}</h2><p><b id="eus-dl">{t["ty_d"]}</b></p><p>{t["ty_p"]}</p><ul>{li(t["ty_l"])}</ul><a class="eus-b" href="{E}techyouth/" target="_blank" rel="noopener">{t["ty_b"]} ↗</a></div></div>'
            f'{h("h_what")}<p>{t["what"]}</p><p class="eus-no">{t["not"]}</p>'
            f'{h("h_road")}<p>{t["road_p"]}</p><div class="eus-ch">' + "".join(f'<button type="button" data-g="{g}" aria-pressed="{"true" if g == 10 else "false"}">{t["gr"].format(g)}</button>' for g in (9, 10, 11))
            + f'</div><ol class="eus-r">{road}<li class="z" data-n="">{t["start"]}: <span id="eus-z"></span></li></ol><p style="margin-top:14px">{t["late"]}</p><p class="eus-sm">{t["road_n"]}</p>'
            f'{h("h_map")}<p>{t["map_p"]}</p><div class="eus-mp">{svg}</div><p class="eus-sm" style="margin-top:8px">{t["map_n"]}</p><div class="eus-c">{cen}</div><p style="margin-top:18px">{t["nuk"]}</p>'
            f'{h("h_how")}<ol class="eus-s">' + "".join(f"<li><b>{a[i]}</b>{b[i]}</li>" for a, b in t["how"]) + "</ol>"
            f'<div class="eus-m"><div><b>{t["mail"]}</b><button type="button" id="eus-cp" data-t="{t["copy"]}" data-ok="{t["copied"]}">{t["copy"]}</button></div><pre lang="en">{MAIL}</pre></div>'
            f'{h("h_prog")}<ul class="eus-d">' + "".join(f"<li><strong>{a}</strong><div><b>{b[i]}</b>{c[i]}</div></li>" for a, b, c in t["prog"]) + "</ul>"
            f'{h("h_num")}<p>{t["num_p"]}</p><div class="eus-n">{bars}</div><p class="eus-sm" style="margin-top:8px">{t["num_s"]}</p>'
            f'{h("h_visa")}<ul class="eus-d">' + "".join(f"<li><strong>{tx(a)}</strong><div>{b[i]}</div></li>" for a, b in t["visa"]) + f'</ul>{h("h_q")}'
            + "".join(f"<details><summary>{a[i]}</summary><p>{b[i]}</p></details>" for a, b in t["qa"])
            + f'<div class="eus-e"><h2>{t["cta"]}</h2><p>{t["cta_p"]}</p><div><a class="eus-b" href="{href("counseling/")}">{t["b1"]}</a><a class="eus-b o" href="{TG}" target="_blank" rel="noopener">{t["b2"]} ↗</a></div></div>'
            f'{h("docs")}<div class="eus-k">' + "".join(f'<a href="{u}" target="_blank" rel="noopener">{tx(a)} ↗</a>' for a, u in t["links"]) + f'</div><p class="eus-sm" style="margin-top:12px">{t["srcn"]}</p></section>{JS}')


POST = dict(slug="2026-12-26-educationusa-guide", date="2026-12-26", tag="announce", photo="news/educationusa.jpg", html=lambda i, href, up: block(i, href, up),
 card=L("EducationUSA: AQShta oqıw boyınsha tólemsiz másláhát", "EducationUSA: free advice on studying in the US", "EducationUSA: AQSHda o‘qish bo‘yicha bepul maslahat", "EducationUSA: бесплатные консультации об учёбе в США"),
 title=L("EducationUSA: AQShta oqıwǵa bes qádem hám tólemsiz másláhát", "EducationUSA: five steps to studying in the US, with free advice", "EducationUSA: AQSHda o‘qishga besh qadam va bepul maslahat", "EducationUSA: пять шагов к учёбе в США и бесплатные консультации"),
 text=L("AQShta oqıǵıńız kelse, birinshi sorawdı agentke emes, EducationUSA ǵa beriń: bul rásmiy hám tólemsiz másláhát xızmeti. Ózbekstanda onıń tórt orayı bar, kóp ushırasıwlar onlayn ótedi. Tómende: óz klasıńızǵa say joba, oraylardıń baylanısları, tayar xat hám 12-yanvarǵa shekem arza qabıllaytuǵın tólemsiz Tech Youth programması.",
        "If you want to study in the US, take your first question to EducationUSA and not to an agent: it is an official, free advice service. It has four centres in Uzbekistan, and many of its sessions are online. Below you will find a plan for your grade, contacts of the centres, a ready letter, and Tech Youth, a free programme that takes applications until 12 January.",
        "AQSHda o‘qimoqchi bo‘lsangiz, birinchi savolni agentga emas, EducationUSAga bering: bu rasmiy va bepul maslahat xizmati. O‘zbekistonda uning to‘rtta markazi bor, ko‘p uchrashuvlar onlayn o‘tadi. Quyida: sinfingizga mos reja, markazlar aloqalari, tayyor xat va 12-yanvargacha ariza qabul qiladigan bepul Tech Youth dasturi.",
        "Если хотите учиться в США, первый вопрос задайте не агенту, а EducationUSA: это официальная бесплатная служба консультаций. В Узбекистане у неё четыре центра, многие встречи проходят онлайн. Ниже: план для вашего класса, контакты центров, готовое письмо и бесплатная программа Tech Youth, куда принимают заявки до 12 января."))
