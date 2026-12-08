# Careers in space (space/careers/), part of the Space corner, prefix cr-, styles in style.css.
# Seven space careers with a "which career fits you?" quiz, a subject filter, and the real university programmes in
# Uzbekistan for each one, read at build time from portal/data/uni-<year>.json (the official pass-score data the
# certificate tracker's Universities tab uses; refresh that file each August and this page follows).
# Facts about Uzbekistan's space sector come from Uzbekcosmos (gov.uz/uzspace) press releases; check FACTS each year.
import glob, json, os

SUB = "space/careers/"
L = lambda a, b, c, d: (a, b, c, d)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# programme codes (first 8 digits of the official code) -> careers that use them
PROGS = {
 "60711500": ["aero"], "60711700": ["aero"], "60711000": ["aero", "tel"],
 "60711600": ["sat"], "60610600": ["sat", "tel"],
 "60721500": ["rs"], "60530700": ["astro"], "60530500": ["astro"],
 "60610500": ["data"], "60520100": ["met"],
}
SUBJ = {"ma": L("Matematika", "Maths", "Matematika", "Математика"), "fiz": L("Fizika", "Physics", "Fizika", "Физика"),
        "inf": L("Informatika", "Computer science", "Informatika", "Информатика"), "geo": L("Geografiya", "Geography", "Geografiya", "География"),
        "en": L("Inglis tili", "English", "Ingliz tili", "Английский"), "kim": L("Ximiya", "Chemistry", "Kimyo", "Химия")}
# key, icon, colour, name, one line, what they do, school subjects, skills, majors abroad, page on our site to try it
CAREERS = [
 ("aero", "🚀", "#c2410c", L("Aerokosmos injeneri", "Aerospace engineer", "Aerokosmik muhandis", "Инженер аэрокосмической техники"),
  L("Raketalar, samoletlar hám dvigatellerdi joybarlaydı.", "Designs rockets, aircraft and their engines.", "Raketalar, samolyotlar va dvigatellarni loyihalaydi.", "Проектирует ракеты, самолёты и двигатели."),
  L("Dvigateldiń tartıw kúshin esaplaydı, kompyuterde modellerdi sınaydı, detallardı ıssılıq hám terbeliske shıdamlı etip dúzedi.",
    "Works out engine thrust, tests designs in computer simulations and makes parts that survive heat and shaking.",
    "Dvigatelning tortish kuchini hisoblaydi, kompyuterda modellarni sinaydi, detallarni issiqlik va tebranishga chidamli qiladi.",
    "Рассчитывает тягу двигателей, испытывает модели на компьютере, делает детали, которые выдерживают жар и вибрацию."),
  ["ma", "fiz", "inf"], L("3D-modellestiriw, fizika, komandada islew", "3D design, physics, teamwork", "3D-modellash, fizika, jamoada ishlash", "3D-моделирование, физика, работа в команде"),
  "Aerospace Engineering, Mechanical Engineering", "lab/jet-engine/"),
 ("sat", "🛰️", "#7c3aed", L("Joldas injeneri", "Satellite engineer", "Sun’iy yo‘ldosh muhandisi", "Инженер спутников"),
  L("Joldaslardı quradı, orbitaǵa shıǵaradı hám basqaradı.", "Builds satellites, puts them in orbit and keeps them working.", "Sun’iy yo‘ldoshlarni quradi, orbitaga chiqaradi va boshqaradi.", "Строит спутники, выводит их на орбиту и управляет ими."),
  L("Joldastıń energiya, baylanıs hám basqarıw sistemaların jıynaydı, orbitanı esaplaydı, joldas penen Jerden baylanısta boladı.",
    "Puts together a satellite's power, radio and control systems, plans its orbit and talks to it from the ground.",
    "Yo‘ldoshning energiya, aloqa va boshqaruv tizimlarini yig‘adi, orbitani hisoblaydi, yo‘ldosh bilan Yerdan aloqada bo‘ladi.",
    "Собирает системы питания, связи и управления спутника, рассчитывает орбиту и держит связь с ним с Земли."),
  ["ma", "fiz", "inf"], L("Elektronika, programmalaw, dıqqat", "Electronics, coding, attention to detail", "Elektronika, dasturlash, diqqat", "Электроника, программирование, внимательность"),
  "Space Systems Engineering, Aerospace / Electrical Engineering", "space/iss/"),
 ("rs", "🌍", "#0369a1", L("Kosmostan Jerdi izertlewshi (GIS)", "Earth observation & GIS specialist", "Kosmosdan Yerni o‘rganuvchi (GIS)", "Специалист по снимкам Земли и ГИС"),
  L("Joldas súwretlerinen kartalar dúzedi: suw, egis, shól.", "Turns satellite pictures into maps of water, crops and deserts.", "Yo‘ldosh suratlaridan xaritalar tuzadi: suv, ekin, cho‘l.", "Превращает спутниковые снимки в карты воды, посевов и пустынь."),
  L("Aral, egislik hám suw qorların kosmos súwretlerinen baqlaydı, ózgerislerdi ólsheydi, kartalar menen esabatlar tayarlaydı.",
    "Watches the Aral Sea, fields and water reserves from space pictures, measures what changes and makes maps and reports.",
    "Orol, ekinzorlar va suv zaxiralarini kosmos suratlaridan kuzatadi, o‘zgarishlarni o‘lchaydi, xarita va hisobotlar tayyorlaydi.",
    "Следит по снимкам за Аралом, полями и запасами воды, измеряет изменения, готовит карты и отчёты."),
  ["geo", "ma", "inf"], L("Kartalar, maǵlıwmat analizi, sabır", "Maps, data analysis, patience", "Xaritalar, ma’lumot tahlili, sabr", "Карты, анализ данных, терпение"),
  "Geoinformatics, Remote Sensing, Geography (GIS)", "space/aral/"),
 ("astro", "🔭", "#4338ca", L("Astronom", "Astronomer", "Astronom", "Астроном"),
  L("Juldızlardı, planetalardı hám galaktikalardı izertleydi.", "Studies stars, planets and galaxies.", "Yulduzlar, sayyoralar va galaktikalarni o‘rganadi.", "Изучает звёзды, планеты и галактики."),
  L("Teleskop maǵlıwmatların analizleydi, aspan deneleriniń qozǵalısın esaplaydı, ilimiy maqalalar jazadı. Ózbekstanda — Ulıǵbek atındaǵı Astronomiya institutı hám Maydanak observatoriyası.",
    "Analyses telescope data, calculates how objects move in the sky and writes research papers. In Uzbekistan: the Ulugh Beg Astronomical Institute and Maidanak Observatory.",
    "Teleskop ma’lumotlarini tahlil qiladi, osmon jismlarining harakatini hisoblaydi, ilmiy maqolalar yozadi. O‘zbekistonda — Ulug‘bek nomidagi Astronomiya instituti va Maydanak observatoriyasi.",
    "Анализирует данные телескопов, рассчитывает движение небесных тел, пишет научные статьи. В Узбекистане — Астрономический институт имени Улугбека и обсерватория Майданак."),
  ["fiz", "ma", "en"], L("Fizika, programmalaw, qızıǵıwshılıq", "Physics, coding, curiosity", "Fizika, dasturlash, qiziquvchanlik", "Физика, программирование, любопытство"),
  "Astronomy, Astrophysics, Physics", "space/tonight/"),
 ("data", "🤖", "#0f766e", L("Kosmos programmistı / JI", "Space software & AI developer", "Kosmos dasturchisi / SI", "Программист и разработчик ИИ для космоса"),
  L("Joldaslar hám kosmos maǵlıwmatları ushın programmalar jazadı.", "Writes the software for satellites and space data.", "Yo‘ldoshlar va kosmos ma’lumotlari uchun dasturlar yozadi.", "Пишет программы для спутников и космических данных."),
  L("Joldas bortındaǵı programmalardı, kosmos súwretlerin tanıytuǵın jasalma intellektti dúzedi. Mısalı, «Samarqand-2028» joldasınıń JI moduli Ózbekkosmos injenerleri tárepinen islengen.",
    "Builds on-board software and AI that recognises things in space pictures. For example, Uzbekcosmos engineers made the AI module of the Samarkand-2028 satellite.",
    "Yo‘ldosh bortidagi dasturlarni, kosmos suratlarini taniydigan sun’iy intellektni yaratadi. Masalan, «Samarqand-2028» yo‘ldoshining SI moduli O‘zbekkosmos muhandislari tomonidan ishlangan.",
    "Создаёт бортовые программы и ИИ, который распознаёт объекты на снимках. Например, модуль ИИ спутника «Самарканд-2028» сделали инженеры «Узбеккосмоса»."),
  ["inf", "ma", "en"], L("Python, matematika, logika", "Python, maths, logic", "Python, matematika, mantiq", "Python, математика, логика"),
  "Computer Science, Artificial Intelligence, Software Engineering", "space/picture/"),
 ("met", "🌦️", "#0e7490", L("Meteorolog hám klimat qánigesi", "Meteorologist & climate scientist", "Meteorolog va iqlimshunos", "Метеоролог и климатолог"),
  L("Hawa rayı joldasları arqalı hawa hám klimattı boljaydı.", "Forecasts weather and climate using weather satellites.", "Ob-havo yo‘ldoshlari orqali ob-havo va iqlimni bashorat qiladi.", "Прогнозирует погоду и климат по метеоспутникам."),
  L("Bult, shań boranı hám temperatura kartaların oqıydı, hawa rayın boljaydı, Aral boyı klimatınıń ózgeriwin izertleydi.",
    "Reads cloud, dust-storm and temperature maps, makes forecasts and studies how the climate around the Aral is changing.",
    "Bulut, chang bo‘roni va harorat xaritalarini o‘qiydi, ob-havoni bashorat qiladi, Orolbo‘yi iqlimining o‘zgarishini o‘rganadi.",
    "Читает карты облаков, пыльных бурь и температуры, делает прогнозы, изучает изменение климата Приаралья."),
  ["geo", "ma", "fiz"], L("Geografiya, maǵlıwmat, tabiyatqa qızıǵıw", "Geography, data, love of nature", "Geografiya, ma’lumot, tabiatga qiziqish", "География, данные, интерес к природе"),
  "Meteorology, Atmospheric Science, Climate Science", "space/aral/"),
 ("tel", "📡", "#b45309", L("Kosmos baylanısı hám elektronika injeneri", "Space electronics & comms engineer", "Kosmik aloqa va elektronika muhandisi", "Инженер космической связи и электроники"),
  L("Joldas penen Jer arasındaǵı radio baylanısın hám elektronikasın dúzedi.", "Builds the radios and electronics that link satellites and Earth.", "Yo‘ldosh va Yer orasidagi radioaloqa va elektronikani yaratadi.", "Создаёт радиосвязь и электронику между спутником и Землёй."),
  L("Antennalar, datchikler hám robotlardı joybarlaydı, signaldı ólsheydi, Jerdegi stanciyalardı sazlaydı.",
    "Designs antennas, sensors and robots, measures signals and sets up ground stations.",
    "Antennalar, datchiklar va robotlarni loyihalaydi, signalni o‘lchaydi, Yerdagi stansiyalarni sozlaydi.",
    "Проектирует антенны, датчики и роботов, измеряет сигналы, настраивает наземные станции."),
  ["fiz", "ma", "inf"], L("Elektronika, Arduino, fizika", "Electronics, Arduino, physics", "Elektronika, Arduino, fizika", "Электроника, Arduino, физика"),
  "Electrical & Electronic Engineering, Telecommunications, Robotics", "lab/circuit/"),
]
# quiz: question, answers (text, {career: points})
QUIZ = [
 (L("Bos waqtıńda ne isleyseń?", "What do you do in your free time?", "Bo‘sh vaqtingda nima qilasan?", "Чем ты занимаешься в свободное время?"),
  [(L("Bir nárse jasayman yamasa sókpelep qarayman", "Build or take things apart", "Biror narsa yasayman yoki ochib qarayman", "Что-то мастерю или разбираю"), {"aero": 2, "tel": 2, "sat": 1}),
   (L("Kompyuterde programma yamasa oyın jazaman", "Write code or make games", "Kompyuterda dastur yoki o‘yin yozaman", "Пишу программы или игры"), {"data": 3, "sat": 1}),
   (L("Túnde aspanǵa qarayman", "Look at the night sky", "Kechasi osmonga qarayman", "Смотрю на ночное небо"), {"astro": 3, "met": 1}),
   (L("Kartalar hám saparlar haqqında oqıyman", "Read about maps and travel", "Xaritalar va sayohatlar haqida o‘qiyman", "Читаю о картах и путешествиях"), {"rs": 3, "met": 1})]),
 (L("Qaysı pán saǵan eń unaydı?", "Which school subject do you like most?", "Qaysi fan senga eng yoqadi?", "Какой предмет тебе нравится больше всего?"),
  [(L("Fizika", "Physics", "Fizika", "Физика"), {"astro": 2, "aero": 2, "tel": 1}), (L("Matematika", "Maths", "Matematika", "Математика"), {"data": 1, "aero": 1, "sat": 2}),
   (L("Informatika", "Computer science", "Informatika", "Информатика"), {"data": 3, "tel": 1}), (L("Geografiya", "Geography", "Geografiya", "География"), {"rs": 2, "met": 2})]),
 (L("Qaysı jumıs saǵan qızıqlıraq?", "Which task sounds most fun?", "Qaysi ish senga qiziqroq?", "Какое задание интереснее?"),
  [(L("Raketa dvigatelin sınaw", "Test a rocket engine", "Raketa dvigatelini sinash", "Испытать ракетный двигатель"), {"aero": 3}),
   (L("Jańa galaktikanı tabıw", "Discover a new galaxy", "Yangi galaktikani topish", "Открыть новую галактику"), {"astro": 3}),
   (L("Aral qalay ózgerip atırǵanın ólshew", "Measure how the Aral is changing", "Orol qanday o‘zgarayotganini o‘lchash", "Измерить, как меняется Арал"), {"rs": 2, "met": 2}),
   (L("Joldas penen baylanıs ornatıw", "Make contact with a satellite", "Yo‘ldosh bilan aloqa o‘rnatish", "Связаться со спутником"), {"sat": 2, "tel": 2})]),
 (L("Qay jerde islegiń keledi?", "Where would you like to work?", "Qayerda ishlashni xohlaysan?", "Где бы ты хотел работать?"),
  [(L("Laboratoriya yamasa ustaxanada", "In a lab or workshop", "Laboratoriya yoki ustaxonada", "В лаборатории или мастерской"), {"aero": 2, "tel": 2}),
   (L("Kompyuter aldında, komanda menen", "At a computer, with a team", "Kompyuter oldida, jamoa bilan", "За компьютером, в команде"), {"data": 2, "rs": 1, "sat": 1}),
   (L("Taw basındaǵı observatoriyada", "At a mountain observatory", "Tog‘dagi observatoriyada", "В горной обсерватории"), {"astro": 3}),
   (L("Tabiyatta hám ekspediciyalarda", "Outdoors, on field trips", "Tabiatda va ekspeditsiyalarda", "На природе, в экспедициях"), {"met": 2, "rs": 2})]),
 (L("Qaysı soraw seni kóbirek oylandıradı?", "Which question makes you think most?", "Qaysi savol seni ko‘proq o‘ylantiradi?", "Какой вопрос интереснее?"),
  [(L("Álemniń shegi bar ma?", "Does the universe have an edge?", "Olamning chegarasi bormi?", "Есть ли у Вселенной край?"), {"astro": 3}),
   (L("Ertege jawın jawa ma?", "Will it rain tomorrow?", "Ertaga yomg‘ir yog‘adimi?", "Будет ли завтра дождь?"), {"met": 3}),
   (L("Kompyuter súwretten nárseni qalay tanıydı?", "How does a computer recognise a picture?", "Kompyuter suratdan narsani qanday taniydi?", "Как компьютер узнаёт картинку?"), {"data": 3, "rs": 1}),
   (L("Ushaq qalay ushadı?", "How does a plane stay up?", "Samolyot qanday uchadi?", "Как летает самолёт?"), {"aero": 3, "tel": 1})]),
 (L("Komandada sen kimseń?", "In a team, you are the one who…", "Jamoada sen kimsan?", "В команде ты тот, кто…"),
  [(L("…sızadı hám jasaydı", "…draws and builds", "…chizadi va yasaydi", "…чертит и строит"), {"aero": 2, "tel": 2}),
   (L("…maǵlıwmattı analizleydi", "…analyses the data", "…ma’lumotni tahlil qiladi", "…анализирует данные"), {"rs": 2, "data": 1, "met": 1}),
   (L("…programmanı jazadı", "…writes the code", "…dasturni yozadi", "…пишет код"), {"data": 2, "sat": 1}),
   (L("…jańa ideya tabadı", "…comes up with ideas", "…yangi g‘oya topadi", "…придумывает идеи"), {"astro": 2, "sat": 1})]),
]
FORMS = L(["kúndizgi", "keshki", "sırttan", "dual", "basqa"], ["full-time", "evening", "distance", "dual", "other"],
          ["kunduzgi", "kechki", "sirtqi", "dual", "boshqa"], ["очная", "вечерняя", "заочная", "дуальная", "другая"])
LANGS = L(["ózbek", "rus", "qaraqalpaq", "inglis", "basqa"], ["Uzbek", "Russian", "Karakalpak", "English", "other"],
          ["o‘zbek", "rus", "qoraqalpoq", "ingliz", "boshqa"], ["узбекский", "русский", "каракалпакский", "английский", "другой"])
T = {
 "kick": L("Kosmosta kim bolıp isleyseń?", "What could you do in space?", "Kosmosda kim bo‘lib ishlaysan?", "Кем работать в космосе?"),
 "h": L("Kosmos kásipleri", "Careers in space", "Kosmos kasblari", "Космические профессии"),
 "p": L("Kosmos — tek kosmonavtlar emes. Injenerler, programmistler, kartograflar, meteorologlar… Ózińe say kásipti tap hám oǵan qalay jetiwdi bil.",
        "Space isn't only astronauts. Engineers, coders, map-makers, weather scientists… Find the career that suits you and how to get there.",
        "Kosmos — faqat kosmonavtlar emas. Muhandislar, dasturchilar, kartograflar, meteorologlar… O‘zingga mos kasbni top va unga qanday erishishni bil.",
        "Космос — это не только космонавты. Инженеры, программисты, картографы, метеорологи… Найди свою профессию и узнай, как к ней прийти."),
 "uz_h": L("Ózbekstanda kosmos tarawı ósip atır", "Uzbekistan's space sector is growing", "O‘zbekistonda kosmos sohasi o‘smoqda", "Космическая отрасль Узбекистана растёт"),
 "f1": L("2028-jılı Samarqand Xalıqaralıq astronavtika kongressin ótkeredi.", "In 2028 Samarkand hosts the International Astronautical Congress.", "2028-yilda Samarqand Xalqaro astronavtika kongressini o‘tkazadi.", "В 2028 году Самарканд примет Международный астронавтический конгресс."),
 "f2": L("2026-jıl 5-avgustta «Samarqand-2028» joldası ushırıldı — onıń JI modulin Ózbekkosmos injenerleri dúzgen.", "On 5 August 2026 the Samarkand-2028 satellite was launched — its AI module was made by Uzbekcosmos engineers.",
         "2026-yil 5-avgustda «Samarqand-2028» yo‘ldoshi uchirildi — uning SI modulini O‘zbekkosmos muhandislari yaratgan.", "5 августа 2026 года запущен спутник «Самарканд-2028» — его модуль ИИ сделали инженеры «Узбеккосмоса»."),
 "f3": L("NASA Space Apps Challenge hakatonı hár oktyabrde Ózbekstanda ótedi (2026: Tashkent, Ferǵana, Qarshı).", "The NASA Space Apps Challenge hackathon runs in Uzbekistan every October (2026: Tashkent, Fergana, Karshi).",
         "NASA Space Apps Challenge hakatoni har oktabrda O‘zbekistonda o‘tadi (2026: Toshkent, Farg‘ona, Qarshi).", "Хакатон NASA Space Apps Challenge каждый октябрь проходит в Узбекистане (2026: Ташкент, Фергана, Карши)."),
 "f4": L("Ózbekkosmos jas injenerlerdi Yaponiyaǵa (Kyushu texnologiya institutı) grant penen magistraturaǵa jiberedi.", "Uzbekcosmos sends young engineers to Japan (Kyushu Institute of Technology) for master's degrees on grants.",
         "O‘zbekkosmos yosh muhandislarni Yaponiyaga (Kyushu texnologiya instituti) grant asosida magistraturaga yuboradi.", "«Узбеккосмос» отправляет молодых инженеров в Японию (Технологический институт Кюсю) в магистратуру по гранту."),
 "src": L("Derek: Ózbekkosmos agentligi (gov.uz/uzspace).", "Source: Uzbekcosmos Agency (gov.uz/uzspace).", "Manba: O‘zbekkosmos agentligi (gov.uz/uzspace).", "Источник: агентство «Узбеккосмос» (gov.uz/uzspace)."),
 "quiz_h": L("Qaysı kosmos kásibi saǵan say?", "Which space career fits you?", "Qaysi kosmos kasbi senga mos?", "Какая космическая профессия тебе подходит?"),
 "quiz_p": L("6 soraw, 1 minut. Shın juwap ber — durıs yamasa qáte joq.", "6 questions, 1 minute. Answer honestly — there are no wrong answers.", "6 savol, 1 daqiqa. Rostini javob ber — to‘g‘ri yoki noto‘g‘ri yo‘q.", "6 вопросов, 1 минута. Отвечай честно — неправильных ответов нет."),
 "start": L("Baslaw", "Start", "Boshlash", "Начать"), "back": L("Artqa", "Back", "Orqaga", "Назад"),
 "q_of": L("Soraw {n} / {m}", "Question {n} of {m}", "Savol {n} / {m}", "Вопрос {n} из {m}"),
 "res_h": L("Saǵan eń say kásipler", "Your best matches", "Senga eng mos kasblar", "Тебе больше всего подходят"),
 "again": L("Qaytadan", "Try again", "Qaytadan", "Ещё раз"), "see": L("Kásipti kóriw", "See this career", "Kasbni ko‘rish", "Смотреть профессию"),
 "match": L("say", "match", "mos", "совпадение"),
 "all_h": L("7 kosmos kásibi", "7 space careers", "7 ta kosmos kasbi", "7 космических профессий"),
 "filter": L("Saǵan unaytuǵın pán:", "Subject you like:", "Senga yoqadigan fan:", "Любимый предмет:"), "any": L("Hámmesi", "All", "Hammasi", "Все"),
 "does": L("Ne isleydi", "What they do", "Nima qiladi", "Чем занимается"), "subj": L("Mektepte kerekli pánler", "School subjects", "Maktabda kerakli fanlar", "Школьные предметы"),
 "skills": L("Kónlikpeler", "Skills", "Ko‘nikmalar", "Навыки"), "abroad": L("Shet elde qánigelik", "Majors abroad", "Xorijda mutaxassislik", "Специальности за рубежом"),
 "uzb": L("Ózbekstanda qayerde oqıw", "Where to study in Uzbekistan", "O‘zbekistonda qayerda o‘qish", "Где учиться в Узбекистане"),
 "try": L("Házir bizdiń saytta sınap kór", "Try it now on our site", "Hozir saytimizda sinab ko‘r", "Попробуй прямо сейчас на нашем сайте"),
 "more": L("Tolıǵıraq", "More", "Batafsil", "Подробнее"), "less": L("Jıynaw", "Less", "Yig‘ish", "Свернуть"),
 "progs": L("JOO baǵdarı", "university programmes", "OTM yo‘nalishi", "программ в вузах"),
 "fin_h": L("Ózbekstandaǵı baǵdarlar hám ótiw balları", "Programmes in Uzbekistan and pass scores", "O‘zbekistondagi yo‘nalishlar va o‘tish ballari", "Направления в Узбекистане и проходные баллы"),
 "fin_p": L("Rásmiy maǵlıwmat: Bilim hám uqıplılıqlardı bahalaw agentligi, {y}-jıl. Ball — 189 balldan. Sızıqsha — bul túrde orın joq.",
            "Official data: Agency for Assessment of Knowledge and Skills, {y}. Scores are out of 189. A dash means no places of that kind.",
            "Rasmiy ma’lumot: Bilim va malakalarni baholash agentligi, {y}-yil. Ball — 189 balldan. Chiziqcha — bunday o‘rin yo‘q.",
            "Официальные данные: Агентство по оценке знаний и навыков, {y} г. Баллы из 189. Прочерк — таких мест нет."),
 "prog": L("Baǵdar", "Programme", "Yo‘nalish", "Направление"), "kaa_only": L("Tek Qaraqalpaqstan", "Karakalpakstan only", "Faqat Qoraqalpog‘iston", "Только Каракалпакстан"),
 "uni": L("JOO", "University", "OTM", "Вуз"), "form": L("Oqıw túri, tili", "Mode, language", "Ta’lim shakli, tili", "Форма, язык"),
 "grant": L("Grant", "Grant", "Grant", "Грант"), "contract": L("Kontrakt", "Contract", "Kontrakt", "Контракт"),
 "places": L("orın", "places", "o‘rin", "мест"), "exams": L("Imtixan pánleri", "Exam subjects", "Imtihon fanlari", "Предметы экзамена"),
 "none": L("Bul saylawda baǵdar joq.", "No programmes for this choice.", "Bu tanlovda yo‘nalish yo‘q.", "По этому выбору направлений нет."),
 "calc": L("Óz ballıńdı esapla", "Work out your own score", "O‘z balingni hisobla", "Посчитай свой балл"),
 "road_h": L("Kosmosqa jol: 9-klasstan baslap", "Your path to space, starting in grade 9", "Kosmosga yo‘l: 9-sinfdan boshlab", "Путь в космос — с 9 класса"),
 "r1": L("9–10-klass: tiykar", "Grades 9–10: the basics", "9–10-sinf: poydevor", "9–10 класс: основа"),
 "r1p": L("Matematika menen fizikanı kúsheyt, programmalawdı basla (Python), inglis tilin úyren. Olimpiadalarǵa qatnas.",
          "Get strong at maths and physics, start coding (Python), learn English. Take part in olympiads.",
          "Matematika va fizikani kuchaytir, dasturlashni boshla (Python), ingliz tilini o‘rgan. Olimpiadalarda qatnash.",
          "Подтяни математику и физику, начни программировать (Python), учи английский. Участвуй в олимпиадах."),
 "r2": L("10–11-klass: tájiriybe", "Grades 10–11: experience", "10–11-sinf: tajriba", "10–11 класс: опыт"),
 "r2p": L("STEM laboratoriyasında joybar isle, NASA Space Apps Challenge hakatonına komanda menen qatnas, sertifikatlar al (IELTS, SAT, milliy sertifikatlar).",
          "Do a project in our STEM lab, join the NASA Space Apps Challenge with a team, earn certificates (IELTS, SAT, national certificates).",
          "STEM laboratoriyasida loyiha qil, NASA Space Apps Challenge hakatoniga jamoa bilan qatnash, sertifikatlar ol (IELTS, SAT, milliy sertifikatlar).",
          "Сделай проект в STEM-лаборатории, участвуй в NASA Space Apps Challenge командой, получи сертификаты (IELTS, SAT, национальные)."),
 "r3": L("11-klass: tańlaw", "Grade 11: choose", "11-sinf: tanlash", "11 класс: выбор"),
 "r3p": L("Baǵdardı tańla, DTM ballıńdı esapla yamasa shet el grantlarına hújjet tapsır. Mektep máslahátshisi járdem beredi.",
          "Pick your programme, work out your DTM score or apply for scholarships abroad. The school counsellor will help.",
          "Yo‘nalishni tanla, DTM balingni hisobla yoki xorijiy grantlarga hujjat topshir. Maktab maslahatchisi yordam beradi.",
          "Выбери направление, посчитай балл DTM или подавай на зарубежные гранты. Школьный консультант поможет."),
 "r4": L("Universitet hám keyin", "University and beyond", "Universitet va undan keyin", "Университет и дальше"),
 "r4p": L("Bakalavriat (4 jıl), keyin magistratura — Ózbekstanda yamasa shet elde. Ózbekkosmos, Astronomiya institutı, IT kompaniyalar — jumıs orınları.",
          "A bachelor's (4 years), then a master's — at home or abroad. Then jobs at Uzbekcosmos, the Astronomical Institute, IT companies and more.",
          "Bakalavriat (4 yil), keyin magistratura — O‘zbekistonda yoki xorijda. O‘zbekkosmos, Astronomiya instituti, IT kompaniyalar — ish o‘rinlari.",
          "Бакалавриат (4 года), затем магистратура — дома или за рубежом. Работа: «Узбеккосмос», Астрономический институт, IT-компании и другие."),
 "l_dtm": L("DTM kalkulyatorı", "DTM calculator", "DTM kalkulyatori", "Калькулятор DTM"), "l_sch": L("Shet el grantları", "Scholarships abroad", "Xorijiy grantlar", "Зарубежные гранты"),
 "l_gpa": L("GPA kalkulyatorı", "GPA calculator", "GPA kalkulyatori", "Калькулятор GPA"), "l_cert": L("Sertifikatlar", "Certificates", "Sertifikatlar", "Сертификаты"),
 "l_oly": L("Olimpiadalar", "Olympiads", "Olimpiadalar", "Олимпиады"),
 "l_lab": L("STEM laboratoriya", "STEM lab", "STEM laboratoriya", "STEM-лаборатория"), "l_csl": L("Máslahátshi", "Counsellor", "Maslahatchi", "Консультант"),
 "learn_h": L("Házirden úyreniwdi basla", "Start learning now", "Hozirdan o‘rganishni boshla", "Начни учиться уже сейчас"),
 "nojs": L("Bul bet JavaScript penen isleydi.", "This page needs JavaScript.", "Bu sahifa JavaScript bilan ishlaydi.", "Для этой страницы нужен JavaScript."),
}
LEARN = [
 ("https://www.spaceappschallenge.org/", "🏆", "NASA Space Apps Challenge", L("Hár oktyabrde, 48 saatlıq hakaton", "Every October, a 48-hour hackathon", "Har oktabrda, 48 soatlik hakaton", "Каждый октябрь, хакатон на 48 часов")),
 ("https://gov.uz/uzspace", "🇺🇿", "Uzbekcosmos", L("Ózbekkosmos agentliginiń jańalıqları", "News from Uzbekistan's space agency", "O‘zbekkosmos agentligi yangiliklari", "Новости агентства «Узбеккосмос»")),
 ("https://www.esa.int/Education", "🇪🇺", "ESA Education", L("Evropa kosmos agentligi — oqıwshılarǵa", "European Space Agency — for students", "Yevropa kosmik agentligi — o‘quvchilarga", "Европейское космическое агентство — школьникам")),
 ("https://www.nasa.gov/learning-resources/", "🚀", "NASA Learning Resources", L("NASA oqıw materialları (inglis tilinde)", "NASA lessons and activities", "NASA o‘quv materiallari (ingliz tilida)", "Учебные материалы NASA (на английском)")),
]


def _rows():
    fs = sorted(glob.glob(os.path.join(ROOT, "portal", "data", "uni-*.json")))
    if not fs:
        return 0, [], []
    d = json.load(open(fs[-1], encoding="utf-8"))
    rows = [r for r in d["d"] if len(r[1]) == 8 and r[1] in PROGS]
    used = sorted({r[0] for r in rows})
    idx = {u: k for k, u in enumerate(used)}
    unis = [d["u"][u] for u in used]
    # [uni, code, name, form, lang, grant places, contract places, grant score, contract score, subj1, subj2]
    return d["year"], unis, [[idx[r[0]]] + r[1:] for r in rows]


def body(i, lang, up, href, more):
    import dtm as DTM
    t = {k: v[i] for k, v in T.items()}
    year, unis, rows = _rows()
    count = {c[0]: len({(r[0], r[1]) for r in rows if c[0] in PROGS[r[1]]}) for c in CAREERS}
    names = {}
    for r in rows:
        names.setdefault(r[1], r[2])
    head = f'<div class="gmhero cr-hero"><span class="gmkick">👩‍🚀 {t["kick"]}</span><h2>{t["h"]}</h2><p>{t["p"]}</p></div>'
    facts = (f'<section class="cr-uz"><h2>🇺🇿 {t["uz_h"]}</h2><div class="cr-facts">'
             + "".join(f'<div><span>{ic}</span><p>{t[k]}</p></div>' for ic, k in (("🛰️", "f2"), ("🏛️", "f1"), ("💻", "f3"), ("🎓", "f4")))
             + f'</div><p class="cr-src">{t["src"]}</p></section>')
    quiz = (f'<section class="spc-sec"><h2>🧭 {t["quiz_h"]}</h2><div class="cr-quiz" id="crQuiz">'
            f'<noscript><p>{t["nojs"]}</p></noscript>'
            f'<div class="cr-qs" id="crIntro"><p>{t["quiz_p"]}</p><button type="button" class="btn p" id="crStart">▶ {t["start"]}</button></div>'
            f'<div class="cr-qs" id="crQ" hidden><div class="cr-qtop"><span id="crQn"></span><div class="cr-qbar"><i id="crQb"></i></div></div>'
            f'<h3 id="crQt"></h3><div class="cr-qa" id="crQa"></div><button type="button" class="spc-b" id="crBack">← {t["back"]}</button></div>'
            f'<div class="cr-qs" id="crRes" hidden><h3>🎉 {t["res_h"]}</h3><div id="crRl"></div><button type="button" class="spc-b" id="crAgain">↺ {t["again"]}</button></div>'
            f'</div></section>')
    chips = (f'<div class="cr-flt" role="group" aria-label="{t["filter"]}"><span>{t["filter"]}</span><button type="button" class="cr-ch on" data-s="">{t["any"]}</button>'
             + "".join(f'<button type="button" class="cr-ch" data-s="{k}">{v[i]}</button>' for k, v in SUBJ.items()) + '</div>')
    cards = []
    for key, ic, col, nm, one, does, subj, skills, abroad, tryit in CAREERS:
        codes = [c for c, cs in PROGS.items() if key in cs and c in names]
        progs = "".join(f'<button type="button" class="cr-pg" data-code="{c}">{names[c]} →</button>' for c in codes)
        cards.append(
            f'<article class="cr-card" id="c-{key}" data-subj="{" ".join(subj)}" style="--c:{col}">'
            f'<div class="cr-ct"><span class="cr-ic">{ic}</span><div><h3>{nm[i]}</h3><p>{one[i]}</p></div></div>'
            f'<div class="cr-tags">{"".join(f"<span>{SUBJ[s][i]}</span>" for s in subj)}<span class="cr-n">🎓 {count[key]} {t["progs"]}</span></div>'
            f'<details><summary><span class="o">{t["more"]}</span><span class="c">{t["less"]}</span></summary>'
            f'<dl><dt>{t["does"]}</dt><dd>{does[i]}</dd><dt>{t["skills"]}</dt><dd>{skills[i]}</dd>'
            f'<dt>{t["uzb"]}</dt><dd class="cr-pgs">{progs}</dd><dt>{t["abroad"]}</dt><dd>{abroad}</dd></dl>'
            f'<a class="btn p cr-try" href="{href(tryit)}">🧪 {t["try"]} →</a></details></article>')
    cards = f'<section class="spc-sec"><h2>🪐 {t["all_h"]}</h2>{chips}<div class="cr-grid" id="crGrid">{"".join(cards)}</div></section>'
    popts = "".join(f'<option value="{c}">{names[c]}</option>' for c in PROGS if c in names)
    finder = (f'<section class="spc-sec" id="finder"><h2>🎓 {t["fin_h"]}</h2><p class="spc-soft">{t["fin_p"].replace("{y}", str(year))}</p>'
              f'<div class="cr-fbar"><label>{t["prog"]} <select id="crProg">{popts}</select></label>'
              f'<label class="cr-tg"><input type="checkbox" id="crKaa"> {t["kaa_only"]}</label>'
              f'<a class="spc-b cr-calc" href="{href("dtm/")}">🧮 {t["calc"]}</a></div>'
              f'<p class="cr-ex" id="crEx"></p><div class="cr-tw"><table class="cr-tb"><thead><tr><th>{t["uni"]}</th><th>{t["form"]}</th>'
              f'<th>{t["grant"]}</th><th>{t["contract"]}</th></tr></thead><tbody id="crTb"></tbody></table></div></section>')
    steps = [("r1", "📘", [("achievements/olympiads/", "🏅", "l_oly")]), ("r2", "🛠️", [("lab/", "🔬", "l_lab"), ("certificates/", "📜", "l_cert")]),
             ("r3", "🎯", [("dtm/", "🧮", "l_dtm"), ("abroad/scholarships/", "✈️", "l_sch"), ("abroad/gpa/", "📊", "l_gpa"), ("counseling/", "🧑‍🏫", "l_csl")]),
             ("r4", "🚀", [])]
    road = "".join(f'<li><span class="cr-ri">{ic}</span><div><h3>{t[k]}</h3><p>{t[k + "p"]}</p>'
                   + "".join(f'<a class="cr-rl" href="{href(u)}">{e} {t[lk]}</a>' for u, e, lk in links if lk) + '</div></li>' for k, ic, links in steps)
    road = f'<section class="spc-sec"><h2>🗺️ {t["road_h"]}</h2><ol class="cr-road">{road}</ol></section>'
    learn = "".join(f'<a class="spc-ln" href="{u}" target="_blank" rel="noopener"><span>{ic}</span><div><b>{n}</b><small>{d[i]}</small></div></a>' for u, ic, n, d in LEARN)
    learn = f'<section class="spc-sec"><h2>📚 {t["learn_h"]}</h2><div class="spc-links">{learn}</div></section>'
    data = json.dumps({
        "careers": [{"k": c[0], "ic": c[1], "c": c[2], "n": c[3][i], "o": c[4][i]} for c in CAREERS],
        "quiz": [{"q": q[i], "a": [{"t": a[0][i], "s": a[1]} for a in ans]} for q, ans in QUIZ],
        "unis": unis, "rows": rows, "progs": PROGS, "forms": FORMS[i], "langs": LANGS[i],
        "subj": {k: v[i] for k, v in DTM.SUBJ.items()},
        "t": {k: t[k] for k in ("q_of", "match", "see", "places", "exams", "none", "more", "less")}}, ensure_ascii=False, separators=(",", ":"))
    return (head + facts + quiz + cards + finder + road + learn + more
            + f'<script>var CRD={data};</script><script>{APP}</script>')


APP = r"""
(function () {
  var D = CRD, t = D.t;
  function $(id) { return document.getElementById(id); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  var byKey = {}; D.careers.forEach(function (c) { byKey[c.k] = c; });

  // ---- quiz
  var ans = [], qi = 0, KEY = "cr_quiz_v1";
  function show(id) { ["crIntro", "crQ", "crRes"].forEach(function (x) { $(x).hidden = x !== id; }); }
  function ask() {
    var q = D.quiz[qi];
    $("crQn").textContent = t.q_of.replace("{n}", qi + 1).replace("{m}", D.quiz.length);
    $("crQb").style.width = (qi / D.quiz.length * 100) + "%";
    $("crQt").textContent = q.q; $("crBack").hidden = qi === 0;
    $("crQa").innerHTML = q.a.map(function (a, k) { return '<button type="button" class="cr-an" data-k="' + k + '">' + esc(a.t) + '</button>'; }).join("");
    Array.prototype.forEach.call($("crQa").children, function (b) {
      b.onclick = function () { ans[qi] = +b.dataset.k; qi++; if (qi < D.quiz.length) ask(); else result(); };
    });
    var f = $("crQa").firstChild; if (f && document.activeElement && document.activeElement.classList.contains("cr-an")) f.focus();
  }
  function result(saved) {
    var sc = {}, max = {};
    D.careers.forEach(function (c) { sc[c.k] = 0; max[c.k] = 0; });
    D.quiz.forEach(function (q, k) {
      D.careers.forEach(function (c) { max[c.k] += Math.max.apply(null, q.a.map(function (a) { return a.s[c.k] || 0; })); });
      var a = q.a[ans[k]]; if (a) Object.keys(a.s).forEach(function (c) { sc[c] += a.s[c]; });
    });
    var list = D.careers.map(function (c) { return { c: c, p: max[c.k] ? Math.round(sc[c.k] / max[c.k] * 100) : 0 }; })
      .sort(function (a, b) { return b.p - a.p; }).slice(0, 3);
    $("crRl").innerHTML = list.map(function (x, n) {
      return '<a class="cr-rc' + (n === 0 ? " top" : "") + '" href="#c-' + x.c.k + '" data-k="' + x.c.k + '" style="--c:' + x.c.c + '"><span class="cr-ic">' + x.c.ic + '</span>' +
        '<div><b>' + esc(x.c.n) + '</b><small>' + esc(x.c.o) + '</small><span class="cr-mb"><i style="width:' + x.p + '%"></i></span></div>' +
        '<span class="cr-pc">' + x.p + '%<small>' + t.match + '</small></span></a>';
    }).join("");
    Array.prototype.forEach.call($("crRl").querySelectorAll("a"), function (a) {
      a.onclick = function () { setTimeout(function () { var c = $("c-" + a.dataset.k); if (c) { c.querySelector("details").open = true; c.classList.add("hl"); setTimeout(function () { c.classList.remove("hl"); }, 1800); } }, 50); };
    });
    $("crQb").style.width = "100%"; show("crRes");
    if (!saved) try { localStorage.setItem(KEY, JSON.stringify(ans)); } catch (e) {}
  }
  $("crStart").onclick = function () { ans = []; qi = 0; show("crQ"); ask(); $("crQa").firstChild.focus(); };
  $("crBack").onclick = function () { if (qi > 0) { qi--; ask(); } };
  $("crAgain").onclick = function () { try { localStorage.removeItem(KEY); } catch (e) {} ans = []; qi = 0; show("crQ"); ask(); };
  try { var sv = JSON.parse(localStorage.getItem(KEY) || "null"); if (sv && sv.length === D.quiz.length) { ans = sv; result(true); } } catch (e) {}

  // ---- subject filter
  Array.prototype.forEach.call(document.querySelectorAll(".cr-ch"), function (b) {
    b.onclick = function () {
      Array.prototype.forEach.call(document.querySelectorAll(".cr-ch"), function (x) { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", x === b); });
      var s = b.dataset.s;
      Array.prototype.forEach.call(document.querySelectorAll(".cr-card"), function (c) { c.hidden = !!s && c.dataset.subj.split(" ").indexOf(s) < 0; });
    };
  });

  // ---- programme finder
  function fmt(n, s) { return n ? '<b>' + (s ? s.toFixed(1) : "—") + '</b><small>' + n + ' ' + t.places + '</small>' : '<span class="cr-no">—</span>'; }
  function table() {
    var code = $("crProg").value, kaa = $("crKaa").checked;
    var rs = D.rows.filter(function (r) { return r[1] === code && (!kaa || /Qoraqalpo/.test(D.unis[r[0]][1])); });
    rs.sort(function (a, b) { return (b[7] || 0) - (a[7] || 0) || (b[8] || 0) - (a[8] || 0); });
    var r0 = D.rows.filter(function (r) { return r[1] === code; })[0];
    $("crEx").innerHTML = r0 ? "📝 " + t.exams + ": <b>" + esc(D.subj[r0[9]] || r0[9]) + "</b> + <b>" + esc(D.subj[r0[10]] || r0[10]) + "</b>" : "";
    $("crTb").innerHTML = rs.length ? rs.map(function (r) {
      var u = D.unis[r[0]], home = /Qoraqalpo/.test(u[1]);
      return '<tr' + (home ? ' class="home"' : '') + '><td><b>' + esc(u[0]) + '</b><small>' + (home ? "📍 " : "") + esc(u[1]) + '</small></td>' +
        '<td>' + esc(D.forms[r[3]] || "") + '<small>' + esc(D.langs[r[4]] || "") + '</small></td><td>' + fmt(r[5], r[7]) + '</td><td>' + fmt(r[6], r[8]) + '</td></tr>';
    }).join("") : '<tr><td colspan="4">' + t.none + '</td></tr>';
  }
  $("crProg").onchange = table; $("crKaa").onchange = table;
  Array.prototype.forEach.call(document.querySelectorAll(".cr-pg"), function (b) {
    b.onclick = function () { $("crProg").value = b.dataset.code; table(); $("finder").scrollIntoView({ behavior: "smooth", block: "start" }); };
  });
  var first = D.rows.filter(function (r) { return r[1] === "60711600"; }).length ? "60711600" : $("crProg").value;
  $("crProg").value = first; table();
})();
"""
