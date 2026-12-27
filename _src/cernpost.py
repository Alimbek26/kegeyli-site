# News post of 26 December 2026: guide to CERN's Beamline for Schools 2027 (free physics competition, deadline 12 March 2027).
# block() draws the whole guide under the short text: countdown, bending-magnet demo, laboratories, ideas, proposal, plan,
# past winners, questions (prefix cbl-, own styles and script, nothing in style.css). Facts were read on 26 Dec 2026 on
# beamlineforschools.cern (FAQ, prizes, proposal guidelines, terms, beam and detector document) and home.cern (winners of 2026).
# PLAN dates are the school's own suggestion, not CERN's. The CERN, DESY and ELSA logos are protected: never add them.
# Picture photos/news/cern-beamline-2027.jpg is our own drawing: python3 _src/tools/cern_poster.py
import math
import heroplay as HPV

L = lambda a, b, c, d: (a, b, c, d)
B = "https://beamlineforschools.cern/"
VIDEO = "8faGj5TthWs"   # the school's own video (YouTube, English, 1 minute); its picture is a frame of it
T = {
 "left": L("kún qaldı", "days left", "kun qoldi", "дней осталось"),
 "over": L("Arza qabıllaw tamamlandı", "Submissions are closed", "Ariza qabuli tugadi", "Приём заявок завершён"),
 "dl": L("Sońǵı múddet: 12-mart 2027, 23:59 (Jeneva)", "Deadline: 12 March 2027, 23:59 (Geneva)", "Oxirgi muddat: 2027-yil 12-mart, 23:59 (Jeneva)", "Срок: 12 марта 2027, 23:59 (Женева)"),
 "dl2": L("Bizdiń waqıt penen 13-mart, 03:59", "That is 13 March, 03:59 our time", "Bizning vaqt bilan 13-mart, 03:59", "По нашему времени — 13 марта, 03:59"),
 "f": L((("0 swm", "Qatnasıw pútkilley tólemsiz"), ("5+", "oqıwshı hám bir eresek basshı"), ("1000", "sózge shekem inglisshe joybar"), ("5", "jeńimpaz topar laboratoriyaǵa baradı")),
        (("Free", "No fee of any kind"), ("5+", "students and one adult coach"), ("1,000", "words at most, in English"), ("5", "winning teams go to a laboratory")),
        (("0 so‘m", "Qatnashish butunlay bepul"), ("5+", "o‘quvchi va bir katta yoshli rahbar"), ("1000", "so‘zgacha inglizcha loyiha"), ("5", "g‘olib jamoa laboratoriyaga boradi")),
        (("0 сум", "Участие полностью бесплатное"), ("5+", "учеников и один взрослый наставник"), ("1000", "слов максимум, на английском"), ("5", "команд-победителей едут в лабораторию"))),
 "h_what": L("Bul qanday tańlaw?", "What is this competition?", "Bu qanday tanlov?", "Что это за конкурс?"),
 "what": L("CERN — Jenevadaǵı dúnyaǵa belgili fizika laboratoriyası. Ol 2014-jıldan baslap mektep oqıwshıları ushın Beamline for Schools tańlawın ótkeredi. Topar bólekshelerdiń dástesi (beam) menen islenetuǵın tájiriybe oylap tabadı hám onı qısqa joybar etip jazadı. Eń jaqsı bes topar óz tájiriybesin haqıyqıy tezletkishte, ilimpazlar menen birge ótkeredi.",
            "CERN is the world-famous physics laboratory in Geneva. Since 2014 it has run Beamline for Schools for school students. A team invents an experiment that uses a beam of particles and describes it in a short proposal. The five best teams carry out their experiment at a real accelerator, side by side with scientists.",
            "CERN — Jenevadagi dunyoga mashhur fizika laboratoriyasi. U 2014-yildan beri maktab o‘quvchilari uchun Beamline for Schools tanlovini o‘tkazadi. Jamoa zarralar dastasi (beam) bilan bajariladigan tajriba o‘ylab topadi va uni qisqa loyiha qilib yozadi. Eng yaxshi besh jamoa o‘z tajribasini haqiqiy tezlatkichda, olimlar bilan birga o‘tkazadi.",
            "CERN (ЦЕРН) — всемирно известная физическая лаборатория в Женеве. С 2014 года она проводит для школьников конкурс Beamline for Schools. Команда придумывает эксперимент с пучком частиц и описывает его в короткой заявке. Пять лучших команд проводят свой эксперимент на настоящем ускорителе вместе с учёными."),
 "nophys": L("Bólekshe fizikasın aldınnan biliw shárt emes: kóplegen oqıwshılar noldan baslaydı, volontyorlar járdem beredi.", "You do not need to know particle physics: most students start from zero, and volunteers help.", "Zarralar fizikasini oldindan bilish shart emas: ko‘pchilik noldan boshlaydi, ko‘ngillilar yordam beradi.", "Знать физику частиц заранее не нужно: большинство начинает с нуля, а волонтёры помогают."),
 "h_sim": L("Sınap kóriń: magnit bóleksheni buradı", "Try it: a magnet bends the beam", "Sinab ko‘ring: magnit zarrani buradi", "Попробуйте: магнит поворачивает пучок"),
 "sim_p": L("Gamburgtegi DESY laboratoriyasında usınday magnit bar. Energiyanı hám magnit maydanın ózgertiń: bólekshe ekranǵa qay jerde tiyedi?",
            "The DESY laboratory in Hamburg has a magnet like this. Change the energy and the magnetic field: where does the particle hit the screen?",
            "Gamburgdagi DESY laboratoriyasida shunday magnit bor. Energiya va magnit maydonini o‘zgartiring: zarra ekranning qayeriga tushadi?",
            "Такой магнит есть в лаборатории DESY в Гамбурге. Меняйте энергию и магнитное поле: куда частица попадёт на экране?"),
 "en": L("Energiya", "Energy", "Energiya", "Энергия"), "fi": L("Magnit maydanı", "Magnetic field", "Magnit maydoni", "Магнитное поле"),
 "el": L("Elektron", "Electron", "Elektron", "Электрон"), "po": L("Pozitron", "Positron", "Pozitron", "Позитрон"),
 "src": L("dáste", "beam", "dasta", "пучок"), "mag": L("magnit, 1 m", "magnet, 1 m", "magnit, 1 m", "магнит, 1 м"), "scr": L("ekran", "screen", "ekran", "экран"),
 "ang": L("Burılıw múyeshi", "Bending angle", "Burilish burchagi", "Угол поворота"), "sh": L("Ekrandaǵı jıljıw", "Shift on the screen", "Ekrandagi siljish", "Сдвиг на экране"),
 "sim_n": L("Ápiwayılastırılǵan model: sin θ = 0,3 · B · L / p, ekran magnitten 3 metr uzaqlıqta. Energiya qansha joqarı bolsa, bóleksheni burıw sonsha qıyın. Fizikler bóleksheniń impulsın usılay ólsheydi.",
            "Simplified model: sin θ = 0.3 · B · L / p, with the screen 3 metres behind the magnet. The higher the energy, the harder it is to bend the particle. This is how physicists measure momentum.",
            "Soddalashtirilgan model: sin θ = 0,3 · B · L / p, ekran magnitdan 3 metr narida. Energiya qancha yuqori bo‘lsa, zarrani burish shuncha qiyin. Fiziklar zarra impulsini shunday o‘lchaydi.",
            "Упрощённая модель: sin θ = 0,3 · B · L / p, экран в 3 метрах за магнитом. Чем выше энергия, тем труднее повернуть частицу. Так физики измеряют импульс."),
 "h_lab": L("Tájiriybe qay jerde ótedi?", "Where do the experiments take place?", "Tajriba qayerda o‘tadi?", "Где проходят эксперименты?"),
 "labs": [
  ("CERN · CLEAR", L("Jeneva, Shveycariya", "Geneva, Switzerland", "Jeneva, Shveytsariya", "Женева, Швейцария"), L("2 topar", "2 teams", "2 jamoa", "2 команды"), .06, .22, "60–220 MeV",
   L("Tek elektronlar. Dástesi júdá kúshli. Tájiriybe ornı kishi, shama menen 1 × 1 metr.", "Electrons only. A very intense beam. The working area is small, about 1 × 1 metre.", "Faqat elektronlar. Dastasi juda kuchli. Tajriba joyi kichik, taxminan 1 × 1 metr.", "Только электроны. Очень интенсивный пучок. Место небольшое, около 1 × 1 метра.")),
  ("DESY", L("Gamburg, Germaniya", "Hamburg, Germany", "Gamburg, Germaniya", "Гамбург, Германия"), L("2 topar", "2 teams", "2 jamoa", "2 команды"), 1, 6, "1–6 GeV",
   L("Elektronlar hám pozitronlar (antizat). Úlken magnit, bólekshe izin kóretuǵın teleskop hám kalorimetr bar.", "Electrons and positrons (antimatter). Has a big magnet, a telescope that tracks particles, and a calorimeter.", "Elektronlar va pozitronlar (antimodda). Katta magnit, zarra izini ko‘radigan teleskop va kalorimetr bor.", "Электроны и позитроны (антивещество). Есть большой магнит, телескоп для следов частиц и калориметр.")),
  ("ELSA", L("Bonn universiteti, Germaniya", "University of Bonn, Germany", "Bonn universiteti, Germaniya", "Боннский университет, Германия"), L("1 topar", "1 team", "1 jamoa", "1 команда"), .8, 3.2, "0.8–3.2 GeV",
   L("Tek elektronlar. Bólekshe teleskopı hám sezgir kameralar bar, magnit joq.", "Electrons only. Has a particle telescope and sensitive cameras, but no magnet.", "Faqat elektronlar. Zarra teleskopi va sezgir kameralar bor, magnit yo‘q.", "Только электроны. Есть телескоп частиц и чувствительные камеры, магнита нет.")),
 ],
 "ax": L("Dásteniń energiyası (logarifmlik shkala)", "Beam energy (logarithmic scale)", "Dasta energiyasi (logarifmik shkala)", "Энергия пучка (логарифмическая шкала)"),
 "h_idea": L("Qanday tájiriybe oylap tabıwǵa boladı?", "What kind of experiment can you propose?", "Qanday tajriba o‘ylab topish mumkin?", "Какой эксперимент можно предложить?"),
 "idea_p": L("CERN óz mısalların járiyalaǵan. Olardı kóshiriw emes, ideya tabıw ushın oqıń.", "CERN publishes its own examples. Read them for inspiration, not to copy.", "CERN o‘z misollarini e’lon qilgan. Ularni ko‘chirish uchun emas, g‘oya topish uchun o‘qing.", "CERN опубликовал свои примеры. Читайте их ради идей, а не чтобы копировать."),
 "ideas": [
  (L("Materiallar", "Materials", "Materiallar", "Материалы"), L("Hár túrli materiallar elektronlardı qalay jutadı?", "How do different materials absorb electrons?", "Turli materiallar elektronlarni qanday yutadi?", "Как разные материалы поглощают электроны?")),
  (L("Óz detektorıńız", "Your own detector", "O‘z detektoringiz", "Свой детектор"), L("Ápiwayı detektor jasap, onı dástede tekseriw.", "Build a simple detector and test it in the beam.", "Oddiy detektor yasab, uni dastada sinash.", "Собрать простой детектор и проверить его в пучке.")),
  (L("Antizat", "Antimatter", "Antimodda", "Антивещество"), L("Elektron menen pozitron zattan birdey óte me?", "Do electrons and positrons pass through matter the same way?", "Elektron va pozitron moddadan bir xil o‘tadimi?", "Одинаково ли электрон и позитрон проходят через вещество?")),
  (L("Medicina", "Medicine", "Tibbiyot", "Медицина"), L("Emlew ushın qaysı bólekshe qolaylı? Tiri emes toqıma modeli menen.", "Which particle suits treatment best? Tested on a non-living tissue model.", "Davolash uchun qaysi zarra qulay? Tirik bo‘lmagan to‘qima modeli bilan.", "Какая частица лучше для лечения? На модели неживой ткани.")),
  (L("Jaqtılıq", "Light", "Yorug‘lik", "Свет"), L("Dáste nıshanaǵa tiygende payda bolǵan fotonlardı tutıw.", "Catch the photons made when the beam hits a target.", "Dasta nishonga tekkanda hosil bo‘lgan fotonlarni tutish.", "Поймать фотоны, которые рождаются при ударе пучка о мишень.")),
  (L("Kórkem óner hám ilim", "Art and science", "San’at va ilm", "Искусство и наука"), L("Dásteniń izi yamasa jaqtılıǵınan kórkem shıǵarma jaratıw.", "Make a work of art from the traces or light of the beam.", "Dasta izi yoki yorug‘ligidan san’at asari yaratish.", "Создать произведение искусства из следов или света пучка.")),
 ],
 "h_win": L("2026-jıl jeńimpazları ne isledi?", "What did the 2026 winners do?", "2026-yil g‘oliblari nima qildi?", "Что сделали победители 2026 года?"),
 "win_p": L("2026-jılı 89 elden 712 topar (4500 den aslam oqıwshı) joybar jiberdi. Bes topar jeńdi:", "In 2026, 712 teams from 89 countries (more than 4,500 students) sent proposals. Five teams won:", "2026-yili 89 davlatdan 712 jamoa (4500 dan ortiq o‘quvchi) loyiha yubordi. Besh jamoa g‘olib bo‘ldi:", "В 2026 году заявки прислали 712 команд из 89 стран (более 4500 школьников). Победили пять:"),
 "wins": [
  ("Mobile MIPs", L("Ullı Britaniya", "United Kingdom", "Buyuk Britaniya", "Великобритания"), "DESY", L("Telefon kamerasınıń sensorı arzan bólekshe teleskopı bola ala ma?", "Can the sensor of a phone camera work as a cheap particle telescope?", "Telefon kamerasi sensori arzon zarra teleskopi bo‘la oladimi?", "Может ли сенсор камеры телефона стать дешёвым телескопом частиц?")),
  ("POLARIS", L("Bangladesh", "Bangladesh", "Bangladesh", "Бангладеш"), "ELSA", L("Juqa jaqtılanıwshı plastinka dásteniń formasın kórsete me?", "Can a thin glowing sheet show the shape of the beam?", "Yupqa yorishuvchi plastinka dasta shaklini ko‘rsata oladimi?", "Может ли тонкая светящаяся пластина показать форму пучка?")),
  ("Centauri Stars", L("AQSh", "USA", "AQSh", "США"), "DESY", L("Shiyshe sterjendegi Cherenkov jaqtılıǵın tutıw.", "Catching Cherenkov light inside a glass bar.", "Shisha sterjendagi Cherenkov yorug‘ligini tutish.", "Поймать черенковский свет в стеклянном стержне.")),
  ("PionIST 3", L("Túrkiya", "Türkiye", "Turkiya", "Турция"), "CERN", L("Hár túrli nıshanalarda neytral pionlardıń payda bolıwı.", "How neutral pions are made in different targets.", "Turli nishonlarda neytral pionlarning hosil bo‘lishi.", "Как рождаются нейтральные пионы в разных мишенях.")),
  ("attoPION", L("Hindstan", "India", "Hindiston", "Индия"), "CERN", L("Zaryadlı pionlar qanshelli jiyi neytral pionǵa aylanadı?", "How often do charged pions turn into neutral ones?", "Zaryadli pionlar qanchalik tez-tez neytral pionga aylanadi?", "Как часто заряженные пионы превращаются в нейтральные?")),
 ],
 "h_prize": L("Qatnasıwshılar ne aladı?", "What do participants get?", "Qatnashuvchilar nima oladi?", "Что получают участники?"),
 "prizes": [
  (L("Hámme", "Everyone", "Hamma", "Все"), L("Jaramlı joybar jibergen hár bir qatnasıwshıǵa elektron sertifikat", "A digital certificate for every participant with a valid proposal", "Yaroqli loyiha yuborgan har bir qatnashuvchiga elektron sertifikat", "Электронный сертификат каждому участнику с принятой заявкой")),
  (L("15 topar", "15 teams", "15 jamoa", "15 команд"), L("Ilimdi xalıqqa tanıstırıw joybarı ushın teleskop", "A telescope for the best science outreach plans", "Ilmni ommaga tanitish loyihasi uchun teleskop", "Телескоп за лучший проект популяризации науки")),
  (L("3 topar", "3 teams", "3 jamoa", "3 команды"), L("Eń jaqsı video ushın arnawlı sıylıq", "Special prizes for the best videos", "Eng yaxshi video uchun maxsus sovrin", "Специальные призы за лучшее видео")),
  (L("50 ge shekem", "Up to 50", "50 tagacha", "До 50"), L("Finalǵa ótken toparlarǵa sıylıq hám qaǵaz sertifikat", "Shortlisted teams get prizes and printed certificates", "Saralangan jamoalarga sovrin va qog‘oz sertifikat", "Командам из шорт-листа — призы и печатные сертификаты")),
  (L("5 topar", "5 teams", "5 jamoa", "5 команд"), L("Laboratoriyada eki háptege jaqın. Jol, jataqxana hám awqat tólemsiz: 9 oqıwshı hám 2 basshıǵa shekem", "About two weeks at a laboratory. Travel, housing and meals are paid for up to 9 students and 2 coaches", "Laboratoriyada ikki haftaga yaqin. Yo‘l, turar joy va ovqat bepul: 9 o‘quvchi va 2 rahbargacha", "Около двух недель в лаборатории. Дорога, жильё и питание оплачены: до 9 учеников и 2 наставников")),
 ],
 "h_rule": L("Kim qatnasa aladı?", "Who can take part?", "Kim qatnasha oladi?", "Кто может участвовать?"),
 "rules": [
  L("Keminde 5 oqıwshı hám bir eresek basshı. Basshı muǵallim bolıwı shárt emes.", "At least 5 students and one adult coach. The coach does not have to be a teacher.", "Kamida 5 o‘quvchi va bir katta yoshli rahbar. Rahbar o‘qituvchi bo‘lishi shart emas.", "Не меньше 5 учеников и один взрослый наставник. Он не обязан быть учителем."),
  L("Topar aǵzaları hár túrli klasslardan, mekteplerden hám hátte ellerden bolıwı múmkin.", "Members can come from different classes, schools and even countries.", "A’zolar turli sinf, maktab va hatto davlatlardan bo‘lishi mumkin.", "Участники могут быть из разных классов, школ и даже стран."),
  L("16 jasqa tolmaǵanlar ata-ana ruqsatı menen yamasa atın kórsetpey qatnasadı. Biraq jeńgen jaǵdayda sapar baslanǵan kúni 16 jasqa tolǵanlar ǵana bara aladı.", "Students under 16 take part with a parent’s consent or anonymously. But if the team wins, only those aged 16 on the first day of the visit can travel.", "16 yoshga to‘lmaganlar ota-ona roziligi bilan yoki ismini ko‘rsatmay qatnashadi. Ammo g‘olib bo‘lsa, safar boshlangan kuni 16 yoshga to‘lganlargina bora oladi.", "Младше 16 лет — с согласия родителей или анонимно. Но при победе поедут только те, кому к первому дню поездки исполнилось 16."),
  L("Joybardı oqıwshılardıń ózi jazadı. Basshı tek járdem beredi.", "The students write the proposal themselves. The coach only helps.", "Loyihani o‘quvchilarning o‘zi yozadi. Rahbar faqat yordam beradi.", "Заявку пишут сами ученики. Наставник только помогает."),
  L("Jasalma intellektten paydalansańız, joybarda anıq jazıń. Aytılmasa, topar shıǵarıp taslanıwı múmkin.", "If you use AI, say so clearly in the proposal. If you don’t, the team may be disqualified.", "Sun’iy intellektdan foydalansangiz, loyihada aniq yozing. Aytilmasa, jamoa chetlatilishi mumkin.", "Если использовали ИИ, честно укажите это в заявке. Иначе команду могут дисквалифицировать."),
 ],
 "h_prop": L("Joybarda ne jazıladı?", "What goes into the proposal?", "Loyihada nima yoziladi?", "Что писать в заявке?"),
 "prop": [
  (L("Ne ushın?", "Why?", "Nega?", "Зачем?"), L("Ne ushın qatnasıp atırsız hám ne ushın bul temanı tańladıńız.", "Why you want to take part and why you chose this topic.", "Nega qatnashyapsiz va nega bu mavzuni tanladingiz.", "Почему вы участвуете и почему выбрали эту тему.")),
  (L("Qalay?", "How?", "Qanday?", "Как?"), L("Tájiriybe ideyası hám dásteden qalay paydalanasız. Sızılma qosıń.", "Your experiment and how you will use the beam. Add a drawing.", "Tajriba g‘oyasi va dastadan qanday foydalanasiz. Chizma qo‘shing.", "Идея эксперимента и как вы используете пучок. Добавьте схему.")),
  (L("Ne beredi?", "What for?", "Nima beradi?", "Что это даст?"), L("Bul tájiriybeden neni úyrenbekshisiz.", "What you hope to take away from it.", "Bu tajribadan nimani o‘rganmoqchisiz.", "Чему вы хотите научиться.")),
 ],
 "prop_n": L("Format: PDF, inglis tilinde, 1000 sózge shekem (formula hám ádebiyat dizimi esapqa kirmeydi). Qálesesiz: 1 minutlıq video hám 200 sózlik ilimdi tanıstırıw joybarı.",
             "Format: PDF, in English, up to 1,000 words (formulas and references are not counted). Optional: a one-minute video and a 200-word outreach plan.",
             "Format: PDF, ingliz tilida, 1000 so‘zgacha (formula va adabiyotlar hisobga kirmaydi). Ixtiyoriy: 1 daqiqalik video va 200 so‘zlik ilmni tanitish loyihasi.",
             "Формат: PDF, на английском, до 1000 слов (формулы и список литературы не считаются). По желанию: видео на 1 минуту и план популяризации на 200 слов."),
 "judge": L("Neni bahalaydı", "What the judges look at", "Nimani baholaydi", "Что оценивают"),
 "crit": L(("Ámelge asırıw múmkinligi", "Ilimiy usıl", "Tájiriybeniń maqseti", "Toparlıq qızıǵıwshılıq", "Dóretiwshilik"), ("Can it really be done", "Scientific method", "Reason for the experiment", "The team’s motivation", "Creativity"),
           ("Amalga oshirish mumkinligi", "Ilmiy usul", "Tajriba maqsadi", "Jamoaning qiziqishi", "Ijodkorlik"), ("Осуществимость", "Научный метод", "Смысл эксперимента", "Мотивация команды", "Творчество")),
 "h_plan": L("Usınıs etiletuǵın reje", "Suggested plan", "Tavsiya etiladigan reja", "Примерный план"),
 "plan_n": L("Kók — CERN sáneleri, sarı — mektebimizdiń usınısı.", "Blue: CERN’s dates. Yellow: our school’s suggestion.", "Ko‘k — CERN sanalari, sariq — maktabimiz tavsiyasi.", "Синие — даты CERN, жёлтые — совет нашей школы."),
 "plan": [
  ("c", L("13-yanvar", "13 January", "13-yanvar", "13 января"), L("CERN onlayn ushırasıwı: CLEAR tezletkishi menen tanısıw (inglis tilinde)", "CERN online event: introduction to the CLEAR accelerator", "CERN onlayn uchrashuvi: CLEAR tezlatkichi bilan tanishuv", "Онлайн-встреча CERN: знакомство с ускорителем CLEAR")),
  ("s", L("23-yanvarǵa shekem", "By 23 January", "23-yanvargacha", "До 23 января"), L("Basshı tabıw hám 5–9 oqıwshıdan topar dúziw", "Find a coach and form a team of 5–9 students", "Rahbar topish va 5–9 o‘quvchidan jamoa tuzish", "Найти наставника и собрать команду из 5–9 человек")),
  ("c", L("27-yanvar – 15-fevral", "27 January – 15 February", "27-yanvar – 15-fevral", "27 января – 15 февраля"), L("DESY laboratoriyası menen onlayn tanısıw", "Online introductions to DESY", "DESY laboratoriyasi bilan onlayn tanishuv", "Онлайн-знакомство с лабораторией DESY")),
  ("s", L("6-fevralǵa shekem", "By 6 February", "6-fevralgacha", "До 6 февраля"), L("Dáste hám detektorlar hújjetin oqıw, bir ideya tańlaw", "Read the beam and detector document and choose one idea", "Dasta va detektorlar hujjatini o‘qish, bitta g‘oya tanlash", "Прочитать документ о пучках и детекторах, выбрать одну идею")),
  ("s", L("20-fevralǵa shekem", "By 20 February", "20-fevralgacha", "До 20 февраля"), L("Ideya ámelge asama — CERN toparınan soraw", "Ask the CERN team whether the idea can work", "G‘oya amalga oshadimi — CERN jamoasidan so‘rash", "Спросить команду CERN, осуществима ли идея")),
  ("s", L("7-martqa shekem", "By 7 March", "7-martgacha", "До 7 марта"), L("Joybardı pitkeriw, tekseriw hám jiberiw", "Finish, check and send the proposal", "Loyihani tugatish, tekshirish va yuborish", "Закончить, проверить и отправить заявку")),
  ("c", L("12-mart, 23:59", "12 March, 23:59", "12-mart, 23:59", "12 марта, 23:59"), L("Sońǵı múddet (Jeneva waqtı). Keshikken joybar qabıl etilmeydi", "Deadline (Geneva time). Late proposals are not accepted", "Oxirgi muddat (Jeneva vaqti). Kechikkan loyiha qabul qilinmaydi", "Крайний срок (время Женевы). Опоздавшие не принимаются")),
  ("c", L("Iyun", "June", "Iyun", "Июнь"), L("Nátiyjeler járiyalanadı", "Results are announced", "Natijalar e’lon qilinadi", "Объявление результатов")),
  ("c", L("Sentyabr aqırı", "Late September", "Sentabr oxiri", "Конец сентября"), L("Jeńimpazlar laboratoriyaǵa baradı", "Winners travel to the laboratories", "G‘oliblar laboratoriyaga boradi", "Победители едут в лаборатории")),
 ],
 "h_q": L("Kóp beriletuǵın sorawlar", "Common questions", "Ko‘p beriladigan savollar", "Частые вопросы"),
 "qa": [
  (L("Ózbekstannan qatnasıwǵa bola ma?", "Can students from Uzbekistan take part?", "O‘zbekistondan qatnashish mumkinmi?", "Можно ли участвовать из Узбекистана?"),
   L("Awa. Tańlaw dúnyanıń barlıq elleri ushın ashıq. Ózbekstan ushın bólek wákil joq, sonlıqtan sorawlardı tuwrıdan-tuwrı CERN toparına jazasız.", "Yes. It is open to every country. Uzbekistan has no contact person of its own, so write to the CERN team directly.", "Ha. Tanlov dunyoning barcha davlatlari uchun ochiq. O‘zbekiston uchun alohida vakil yo‘q, shuning uchun savollarni to‘g‘ridan-to‘g‘ri CERN jamoasiga yozasiz.", "Да. Конкурс открыт для всех стран. Отдельного представителя по Узбекистану нет, поэтому пишите прямо команде CERN.")),
  (L("5 oqıwshı jıynalmasa she?", "What if we have fewer than 5 students?", "5 o‘quvchi yig‘ilmasa-chi?", "А если нас меньше пяти?"),
   L("Joybar jiberiwge, sertifikat alıwǵa hám finalǵa ótiwge boladı, biraq laboratoriyaǵa sapardı utıp bolmaydı.", "You can still send a proposal, get a certificate and be shortlisted, but you cannot win the trip.", "Loyiha yuborish, sertifikat olish va saralangan ro‘yxatga kirish mumkin, lekin safarni yutib bo‘lmaydi.", "Можно отправить заявку, получить сертификат и попасть в шорт-лист, но выиграть поездку нельзя.")),
  (L("Kompyuterde modellestiriw kerek pe?", "Do we need a computer simulation?", "Kompyuterda modellashtirish kerakmi?", "Нужна ли компьютерная симуляция?"),
   L("Shárt emes. Qálesesiz, tólemsiz GEANT4 baǵdarlamasınan paydalanıń.", "No. If you want one, GEANT4 is free.", "Shart emas. Xohlasangiz, bepul GEANT4 dasturidan foydalaning.", "Не обязательно. Если хотите, есть бесплатная программа GEANT4.")),
  (L("Shet elde oqıwǵa járdem bere me?", "Does it help with studying abroad?", "Chet elda o‘qishga yordam beradimi?", "Поможет ли это при поступлении за рубеж?"),
   L("Qabıl etiwge kepillik bermeydi. Biraq haqıyqıy ilimiy joybar — arzada hám essede aytıp beriwge turarlıq jumıs.", "It does not guarantee admission. But a real research project is something worth describing in an application or essay.", "Qabul qilinishga kafolat bermaydi. Lekin haqiqiy ilmiy loyiha — ariza va esseda aytib berishga arziydigan ish.", "Поступления это не гарантирует. Но о настоящем научном проекте стоит рассказать в заявке и эссе.")),
 ],
 "cta": L("Toparǵa qosılǵıńız kele me?", "Want to join a team?", "Jamoaga qo‘shilmoqchimisiz?", "Хотите в команду?"),
 "cta_p": L("Fizikanı, programmalastırıwdı, sızıwdı yamasa inglisshe jazıwdı jaqsı kóresiz be? Toparda hámmesi kerek. Mektep másláhátshisi Alımbek Jumamuratovqa jazıń.",
            "Do you like physics, coding, drawing or writing in English? A team needs all of them. Contact Alimbek Jumamuratov, the school counsellor.",
            "Fizika, dasturlash, chizish yoki inglizcha yozishni yoqtirasizmi? Jamoaga hammasi kerak. Maktab maslahatchisi Alimbek Jumamuratovga yozing.",
            "Любите физику, программирование, рисование или писать по-английски? Команде нужны все. Напишите школьному консультанту Алимбеку Джумамуратову."),
 "b1": L("Baylanısıw", "Contact us", "Bog‘lanish", "Связаться"), "b2": L("Rásmiy sayt", "Official site", "Rasmiy sayt", "Официальный сайт"),
 "docs": L("Paydalı siltemeler (inglis tilinde)", "Useful links", "Foydali havolalar (ingliz tilida)", "Полезные ссылки (на английском)"),
 "links": [(L("Qalay qatnasıw kerek", "How to take part", "Qanday qatnashish kerak", "Как участвовать"), B + "how-to-take-part/"), (L("Joybar qaǵıydaları", "Proposal guidelines", "Loyiha qoidalari", "Правила заявки"), B + "proposal-submission/"),
           (L("Dáste hám detektorlar", "Beams and detectors", "Dasta va detektorlar", "Пучки и детекторы"), B + "wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf"), (L("Tájiriybe mısalları", "Example experiments", "Tajriba misollari", "Примеры экспериментов"), B + "wp-content/uploads/2026/10/BL4S_Example_Experiments_2027.pdf"),
           (L("Onlayn ushırasıwlar", "Online events", "Onlayn uchrashuvlar", "Онлайн-встречи"), "https://indico.cern.ch/category/22185/"), (L("Sorawlar", "Questions", "Savollar", "Вопросы"), B + "faqs/")],
 "srcn": L("Maǵlıwmatlar 2026-jıl 26-dekabrde CERN saytınan alındı. Jibermesten aldın rásmiy sayttı tekseriń.", "Facts taken from CERN’s website on 26 December 2026. Check the official site before you submit.", "Ma’lumotlar 2026-yil 26-dekabrda CERN saytidan olindi. Yuborishdan oldin rasmiy saytni tekshiring.", "Данные взяты с сайта CERN 26 декабря 2026 года. Перед отправкой проверьте официальный сайт."),
}

CSS = """<style>.cbl{--n:#0b2545;--b:light-dark(#1d6fd8,#7db6ff);--y:#ffc93c;margin:28px 0 8px;font-size:16.5px;line-height:1.6}.cbl *{min-width:0}
.cbl h2{font-size:clamp(21px,3.4vw,27px);line-height:1.2;margin:44px 0 12px}.cbl p{margin:0 0 14px}
.cbl-top{background:var(--n);color:#fff;border-radius:22px;padding:24px;display:grid;grid-template-columns:auto 1fr;gap:8px 24px;align-items:center}
.cbl-top strong{font:800 clamp(52px,11vw,84px)/1 Inter Tight,Inter,sans-serif;color:var(--y);display:block}.cbl-top span,.cbl-top small{color:#d5e3f7}.cbl-top b{font-size:clamp(18px,2.6vw,22px);line-height:1.3;display:block}
.cbl-f{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:12px 0 0}.cbl-f div{border:1px solid var(--line);background:var(--card);border-radius:16px;padding:14px}.cbl-f b{display:block;font:800 28px/1.1 Inter Tight,Inter,sans-serif;color:var(--b)}.cbl-f span{font-size:14.5px;line-height:1.35;display:block;margin-top:6px}
.cbl-note{background:var(--tealbg);border-radius:14px;padding:14px 18px;font-weight:600}
.cbl-sim{background:var(--n);color:#fff;border-radius:22px;padding:18px}.cbl-sim svg{display:block;width:100%;height:auto}.cbl-sim text{font:600 15px Inter,sans-serif;fill:#d5e3f7}
.cbl-c{display:grid;grid-template-columns:1fr 1fr;gap:14px 24px;margin-top:12px}.cbl-c label{display:grid;gap:4px;font-weight:600}.cbl-c output{color:var(--y);float:right}.cbl-c input{width:100%;height:32px;accent-color:var(--y);margin:0}
.cbl-pt{display:flex;gap:8px;grid-column:1/-1}.cbl-pt button{flex:1;min-height:46px;border-radius:12px;border:2px solid #5d7fb0;background:transparent;color:#fff;font:600 16px Inter,sans-serif;cursor:pointer;margin:0;padding:0 10px;box-shadow:none}.cbl-pt button[aria-pressed=true]{background:var(--y);color:#0b2545;border-color:var(--y)}
.cbl-r{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px}.cbl-r div{background:rgba(255,255,255,.09);border-radius:12px;padding:10px 14px}.cbl-r b{display:block;font-size:24px;color:var(--y)}.cbl-sm{font-size:14px;color:var(--soft)}
.cbl-l{display:grid;gap:12px}.cbl-l>div{border:1px solid var(--line);background:var(--card);border-radius:18px;padding:16px 18px}.cbl-l h3{margin:0;font-size:20px}.cbl-l .h{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 14px;align-items:baseline}.cbl-l .h span{color:var(--soft);font-size:14.5px}.cbl-l p{margin:8px 0 0}
.cbl-e{position:relative;height:14px;border-radius:9px;background:color-mix(in srgb,var(--b) 16%,transparent);margin:12px 0 5px}.cbl-e i{position:absolute;top:0;bottom:0;border-radius:9px;background:var(--b)}
.cbl-g{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.cbl-g div{border-radius:16px;padding:16px;background:var(--tealbg)}.cbl-g b{display:block;font-size:17px;margin-bottom:4px}.cbl-g span{font-size:15px;line-height:1.45;display:block}
.cbl-w{list-style:none;padding:0;margin:0}.cbl-w li{display:grid;grid-template-columns:190px 1fr auto;gap:4px 16px;padding:13px 0;border-bottom:1px solid var(--line);align-items:center}.cbl-w b{display:block}.cbl-w small{color:var(--soft);font-size:14px}.cbl-w em{font-style:normal;font-weight:700;color:var(--b)}
.cbl-p{list-style:none;padding:0;margin:0;display:grid;gap:8px}.cbl-p li{display:grid;grid-template-columns:130px 1fr;gap:14px;align-items:center;border-radius:14px;padding:12px 16px;border:1px solid var(--line);background:var(--card)}.cbl-p b{font:800 20px/1.1 Inter Tight,Inter,sans-serif;color:var(--b)}.cbl-p li:last-child{background:var(--n);color:#fff;border-color:var(--n)}.cbl-p li:last-child b{color:var(--y)}
.cbl-u{padding-left:22px;margin:0}.cbl-u li{margin:0 0 9px}.cbl-cr{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 0;padding:0;list-style:none}.cbl-cr li{border:1.5px solid var(--b);border-radius:99px;padding:5px 14px;font-size:15px;font-weight:600}
.cbl-t{list-style:none;margin:0;padding:0 0 0 26px;position:relative}.cbl-t:before{content:"";position:absolute;left:8px;top:10px;bottom:14px;width:3px;background:var(--line)}.cbl-t li{position:relative;padding:0 0 18px}.cbl-t li:before{content:"";position:absolute;left:-26px;top:4px;width:19px;height:19px;border-radius:50%;background:var(--y);border:4px solid var(--bg);box-sizing:border-box;outline:2px solid #b98500}.cbl-t li.c:before{background:#1d6fd8;outline-color:#1d6fd8}.cbl-t b{display:block}
.cbl details{border-bottom:1px solid var(--line);padding:4px 0}.cbl summary{cursor:pointer;font-weight:700;padding:11px 0}.cbl-cta{background:var(--y);color:#0b2545;border-radius:22px;padding:24px;margin-top:40px}.cbl-cta h2{margin:0 0 8px;color:inherit}.cbl-cta .btns{display:flex;flex-wrap:wrap;gap:10px}.cbl-cta .btn,.cbl-cta .btn:hover{background:#0b2545;color:#fff;border:2px solid #0b2545}.cbl-cta .btn+.btn{background:transparent;color:#0b2545}
.cbl-k{display:grid;grid-template-columns:1fr 1fr;gap:4px 20px}.cbl-k a{padding:9px 0;color:var(--b);font-weight:600}
@media(max-width:640px){.cbl-f,.cbl-g{grid-template-columns:1fr 1fr}.cbl-top{grid-template-columns:1fr}.cbl-w li{grid-template-columns:1fr auto}.cbl-w li>span{grid-column:1/-1;grid-row:2}.cbl-sim{padding:14px 12px}.cbl-sim text{font-size:23px}}
@media(max-width:430px){.cbl-g,.cbl-k,.cbl-c{grid-template-columns:1fr}.cbl-p li{grid-template-columns:1fr;gap:4px}}</style>"""

# Bending magnet: r = p / (0.3 B); field region 1 m, screen 3 m behind it. 110 units = 1 m, magnet begins at x = 210, beam at y = 190.
JS = r"""<script>(function(){var R=document.getElementById('cbl');if(!R)return;var q=function(s){return R.querySelector(s)};
var d=(Date.UTC(2027,2,12,22,59,59)-Date.now())/864e5,n=q('#cbl-d');if(d>0)n.textContent=d<1?'<1':Math.floor(d);else{n.textContent='✓';q('#cbl-dl').textContent=R.dataset.over}
var S=110,X=210,Y=190,sg=1,E=q('#cbl-e'),F=q('#cbl-b'),dot=q('#cbl-dot'),path=q('#cbl-path');
function nf(v,k){var s=v.toFixed(k);return R.dataset.c==='1'?s.replace('.',','):s}
function draw(){var p=+E.value,B=+F.value,s=.3*B/p,th=Math.asin(s),r=B?p/(.3*B):0,o=B?r*(1-Math.cos(th)):0,y=o+3*Math.tan(th),a='M0 '+Y+'H'+X,k,x;
for(k=1;k<=20;k++){x=k/20;a+='L'+(X+x*S)+' '+(Y+sg*S*(B?r-Math.sqrt(r*r-x*x):0))}
a+='L'+(X+4*S)+' '+(Y+sg*S*y);path.setAttribute('d',a);dot.setAttribute('cx',X+4*S);dot.setAttribute('cy',Y+sg*S*y);
q('#cbl-eo').textContent=nf(p,1)+' GeV';q('#cbl-bo').textContent=nf(B,2)+' T';q('#cbl-a').textContent=nf(th*180/Math.PI,1)+'°';q('#cbl-s').textContent=nf(y*100,0)+' '+R.dataset.cm}
E.oninput=F.oninput=draw;R.querySelectorAll('.cbl-pt button').forEach(function(b){b.onclick=function(){sg=+b.dataset.s;R.querySelectorAll('.cbl-pt button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});draw()}});draw()})();</script>"""


def block(i, href, up):
    t = {k: (v[i] if isinstance(v, tuple) else v) for k, v in T.items()}
    pos = lambda e: math.log(e / .05) / math.log(200) * 100
    facts = "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in t["f"])
    labs = "".join(f'<div><div class="h"><h3>{n}</h3><span>{pl[i]} · {k[i]}</span></div><div class="cbl-e"><i style="left:{pos(a):.1f}%;width:{pos(b) - pos(a):.1f}%"></i></div>'
                   f'<b>{e if i == 1 else e.replace(".", ",")}</b><p>{x[i]}</p></div>' for n, pl, k, a, b, e, x in t["labs"])
    cards = lambda k: "".join(f"<div><b>{a[i]}</b><span>{b[i]}</span></div>" for a, b in t[k])
    wins = "".join(f"<li><div><b>{n}</b><small>{c[i]}</small></div><span>{x[i]}</span><em>{l}</em></li>" for n, c, l, x in t["wins"])
    sim = (f'<div class="cbl-sim"><svg viewBox="0 0 700 380" role="img" aria-label="{t["h_sim"]}"><rect x="210" y="22" width="110" height="336" rx="8" fill="#c8322b"/><rect x="226" y="38" width="78" height="304" rx="4" fill="#8e1d1a"/>'
           f'<path d="M0 190H700" stroke="#5d7fb0" stroke-width="2" stroke-dasharray="5 8"/><rect x="0" y="176" width="70" height="28" rx="5" fill="#7f99bd"/><rect x="650" y="8" width="9" height="364" rx="4" fill="#d5e3f7"/>'
           f'<path id="cbl-path" d="M0 190H650" fill="none" stroke="#ffc93c" stroke-width="5" stroke-linejoin="round"/><circle id="cbl-dot" cx="650" cy="190" r="11" fill="#ffc93c"/>'
           f'<text x="4" y="164">{t["src"]}</text><text x="334" y="38">{t["mag"]}</text><text x="636" y="366" text-anchor="end">{t["scr"]}</text></svg>'
           f'<div class="cbl-c"><div class="cbl-pt"><button type="button" data-s="1" aria-pressed="true">{t["el"]} e⁻</button><button type="button" data-s="-1" aria-pressed="false">{t["po"]} e⁺</button></div>'
           f'<label for="cbl-e"><span>{t["en"]}<output id="cbl-eo"></output></span><input id="cbl-e" type="range" min="1" max="6" step="0.1" value="2"></label>'
           f'<label for="cbl-b"><span>{t["fi"]}<output id="cbl-bo"></output></span><input id="cbl-b" type="range" min="0" max="1.35" step="0.05" value="1"></label></div>'
           f'<div class="cbl-r"><div>{t["ang"]}<b id="cbl-a"></b></div><div>{t["sh"]}<b id="cbl-s"></b></div></div></div><p class="cbl-sm" style="margin-top:10px">{t["sim_n"]}</p>')
    li = lambda a: "".join(f"<li>{x}</li>" for x in a)
    h = lambda k: f"<h2>{t[k]}</h2>"
    return (f'{CSS}<section class="cbl" id="cbl" data-over="{t["over"]}" data-c="{0 if i == 1 else 1}" data-cm="{("sm", "cm", "sm", "см")[i]}">'
            f'{HPV.picture(i, up + "photos/news/cern-beamline-video.webp", VIDEO)}<div class="cbl-top" style="margin-top:22px"><div><strong id="cbl-d">12.03</strong><span>{t["left"]}</span></div><div><b id="cbl-dl">{t["dl"]}</b><small>{t["dl2"]}</small></div></div><div class="cbl-f">{facts}</div>'
            f'{h("h_what")}<p>{t["what"]}</p><p class="cbl-note">{t["nophys"]}</p>{h("h_sim")}<p>{t["sim_p"]}</p>{sim}'
            f'{h("h_prize")}<ul class="cbl-p">' + "".join(f"<li><b>{a[i]}</b><span>{b[i]}</span></li>" for a, b in t["prizes"]) + f'</ul>{h("h_rule")}<ul class="cbl-u">{li(x[i] for x in t["rules"])}</ul>'
            f'{h("h_lab")}<div class="cbl-l">{labs}</div><p class="cbl-sm" style="margin-top:8px">{t["ax"]}: 0{"." if i == 1 else ","}05 → 10 GeV</p>'
            f'{h("h_idea")}<p>{t["idea_p"]}</p><div class="cbl-g">{cards("ideas")}</div>{h("h_win")}<p>{t["win_p"]}</p><ul class="cbl-w">{wins}</ul>'
            f'{h("h_prop")}<div class="cbl-g">{cards("prop")}</div><p style="margin-top:14px">{t["prop_n"]}</p><b>{t["judge"]}:</b><ul class="cbl-cr">{li(t["crit"])}</ul>'
            f'{h("h_plan")}<p class="cbl-sm">{t["plan_n"]}</p><ol class="cbl-t">' + "".join(f'<li class="{c}"><b>{a[i]}</b>{b[i]}</li>' for c, a, b in t["plan"])
            + f'</ol>{h("h_q")}' + "".join(f"<details><summary>{a[i]}</summary><p>{b[i]}</p></details>" for a, b in t["qa"])
            + f'<div class="cbl-cta"><h2>{t["cta"]}</h2><p>{t["cta_p"]}</p><div class="btns"><a class="btn" href="{href("contact/")}">{t["b1"]}</a><a class="btn" href="{B}" target="_blank" rel="noopener">{t["b2"]}</a></div></div>'
            f'{h("docs")}<div class="cbl-k">' + "".join(f'<a href="{u}" target="_blank" rel="noopener">{a[i]} ↗</a>' for a, u in t["links"]) + f'</div><p class="cbl-sm" style="margin-top:12px">{t["srcn"]}</p></section>{JS}')


POST = dict(slug="2026-12-26-cern-beamline-for-schools-2027", date="2026-12-26", tag="announce", photo="news/cern-beamline-2027.jpg", html=lambda i, href, up: block(i, href, up),
 card=L("CERN tańlawı: óz tájiriybeńizdi haqıyqıy tezletkishte ótkeriń", "CERN competition: run your experiment at a real accelerator", "CERN tanlovi: o‘z tajribangizni haqiqiy tezlatkichda o‘tkazing", "Конкурс CERN: проведите свой эксперимент на ускорителе"),
 title=L("CERN Beamline for Schools 2027: oqıwshılar ushın tólemsiz fizika tańlawı", "CERN Beamline for Schools 2027: a free physics competition for students", "CERN Beamline for Schools 2027: o‘quvchilar uchun bepul fizika tanlovi", "CERN Beamline for Schools 2027: бесплатный конкурс по физике для школьников"),
 text=L("Mektep oqıwshıları óz tájiriybesin haqıyqıy bólekshe tezletkishinde ótkere aladı. Keminde 5 oqıwshıdan ibarat topar inglis tilinde qısqa joybar jazadı hám onı 12-mart 2027-jılǵa shekem CERN ge jiberedi. Bes jeńimpaz topar Shveycariya yamasa Germaniyadaǵı laboratoriyaǵa tólemsiz baradı. Tómende — tolıq qollanba.",
        "School students can run their own experiment at a real particle accelerator. A team of at least 5 students writes a short proposal in English and sends it to CERN by 12 March 2027. Five winning teams travel free of charge to a laboratory in Switzerland or Germany. Here is the full guide.",
        "Maktab o‘quvchilari o‘z tajribasini haqiqiy zarra tezlatkichida o‘tkaza oladi. Kamida 5 o‘quvchidan iborat jamoa ingliz tilida qisqa loyiha yozadi va uni 2027-yil 12-martgacha CERNga yuboradi. Besh g‘olib jamoa Shveytsariya yoki Germaniyadagi laboratoriyaga bepul boradi. Quyida — to‘liq qo‘llanma.",
        "Школьники могут провести собственный эксперимент на настоящем ускорителе частиц. Команда минимум из 5 учеников пишет короткую заявку на английском и отправляет её в CERN до 12 марта 2027 года. Пять команд-победителей бесплатно едут в лабораторию в Швейцарии или Германии. Ниже — полный гид."))
