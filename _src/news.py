# News posts, newest first. To add a post: copy one block, set date (YYYY-MM-DD) and write the title/text in
# the order Karakalpak, English, Uzbek, Russian. Optional: photo="news/file.jpg" (file in photos/news/), tag="olympiad".
# tag is one of: event, result, project, announce
# Optional card=(4 short titles) is shown on the News list when the full title is long (over ~75 characters).
# Optional featured=True puts a post in the big box at the top of the News page (otherwise the newest post).
# Optional focus="50% 20%" moves the visible part of the photo on the card (default: centre).
MONTHS = [
 ("Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun", "Iyul", "Avgust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"),
 ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"),
 ("yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"),
 ("января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"),
]
NAME = ("Jańalıqlar", "News", "Yangiliklar", "Новости")
DESC = ("Kegeyli rayonı qánigelestirilgen mektebiniń jańalıqları: ushırasıwlar, nátiyjeler, joybarlar.",
        "News from Kegeyli District Specialized School: events, results and projects.",
        "Kegeli tumani ixtisoslashtirilgan maktabi yangiliklari: uchrashuvlar, natijalar, loyihalar.",
        "Новости Кегейлийской районной специализированной школы: события, результаты, проекты.")
TAGS = {"event": ("Waqıya", "Event", "Tadbir", "Событие"), "result": ("Nátiyje", "Result", "Natija", "Результат"),
        "project": ("Joybar", "Project", "Loyiha", "Проект"), "announce": ("Xabarlama", "Announcement", "E’lon", "Объявление")}
TAGCOL = {"event": "#2a7fd1", "result": "#d97706", "project": "#7c3aed", "announce": "#0b7a8f"}
TAGICON = {"event": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
           "result": '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0zM17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>',
           "project": '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.600 10.800c.6.500 1.100 1.300 1.100 2.200h5c0-.9.5-1.700 1.100-2.200A6 6 0 0 0 12 3z"/>',
           "announce": '<path d="M4 10v4h3l7 4V6l-7 4zM17 9a4 4 0 0 1 0 6"/>'}
READ = ("Tolıq oqıw", "Read more", "Batafsil", "Читать далее")
EMPTY = ("Jańalıqlar tez arada.", "News coming soon.", "Yangiliklar tez orada.", "Новости скоро появятся.")
TG_BTN = ("Telegram kanalımız", "Our Telegram channel", "Telegram kanalimiz", "Наш Telegram-канал")
ALL = ("Barlıq jańalıqlar", "All news", "Barcha yangiliklar", "Все новости")
import newscerts as _NC24
import cernpost as _CBL
import acacpost as _IAC
import edusapost as _EUS
import kitappost as _KPO
import ytpost as _YTP
NEWS = [
 _YTP.POST,
 _KPO.POST,
 dict(date="2026-12-26", tag="announce", photo="news/2026-12-26-tuwilgan-kun/hero.jpg", focus="50% 50%",
  link="teachers/keunimjaev-abduganiy/", link_t=("Muǵallim profili", "Teacher’s profile", "O‘qituvchi profili", "Профиль учителя"),
  card=("Abduǵaniy Keunimjaevtı tuwılǵan kúni menen qutlıqlaymız!", "Happy birthday, Abduganiy Keunimjaev!", "Abdug‘aniy Keunimjaevni tug‘ilgan kuni bilan tabriklaymiz!", "Поздравляем Абдугания Кеунимжаева с днём рождения!"),
  title=("Fizika muǵallimimiz Abduǵaniy Keunimjaevtı tuwılǵan kúni menen qutlıqlaymız!",
         "Happy birthday to our physics teacher Abduganiy Keunimjaev!",
         "Fizika o‘qituvchimiz Abdug‘aniy Keunimjaevni tug‘ilgan kuni bilan tabriklaymiz!",
         "Поздравляем нашего учителя физики Абдугания Кеунимжаева с днём рождения!"),
  text=("Búgin, 26-dekabr kúni mektebimizdiń birinshi kategoriyalı fizika muǵallimi Abduǵaniy Keunimjaevtıń tuwılǵan kúni! 🎂\n\n"
        "Abduǵaniy Keunimjaev 2023-jılı Ózbekstan milliy universitetin tamamlaǵan hám sol jıldıń sentyabrinen beri mektebimizde fizika páninen sabaq berip kiyatır. Ol fizika páninen A+ dárejeli milliy sertifikat iyesi, al 2025-jılı muǵallimler ortasındaǵı Al-Xorezmiy olimpiadasınıń rayonlıq basqıshında 2-orındı iyelegen.\n\n"
        "Mektep jámáátı atınan ustazımızdı shın júrekten qutlıqlaymız! Sizge bekkem densawlıq, shańaraǵıńızǵa baxıt, jumısıńızda jańa tabıslar hám talantlı oqıwshılar tileymiz! 🎉",
        "Today, 26 December, is the birthday of Abduganiy Keunimjaev, our first-category physics teacher! 🎂\n\n"
        "Abduganiy Keunimjaev graduated from the National University of Uzbekistan in 2023 and has taught physics at our school since September of that year. He holds a national certificate in physics at the A+ level, and in 2025 he took 2nd place at the district stage of the Al-Khorezmi Olympiad for teachers.\n\n"
        "On behalf of the whole school, warm congratulations to our teacher! We wish you good health, happiness for your family, new successes in your work and many talented students! 🎉",
        "Bugun, 26-dekabr kuni maktabimizning birinchi toifali fizika o‘qituvchisi Abdug‘aniy Keunimjaevning tug‘ilgan kuni! 🎂\n\n"
        "Abdug‘aniy Keunimjaev 2023-yilda O‘zbekiston milliy universitetini tamomlagan va shu yilning sentabridan beri maktabimizda fizika fanidan dars berib kelmoqda. U fizika fanidan A+ darajali milliy sertifikat sohibi, 2025-yilda esa o‘qituvchilar o‘rtasidagi Al-Xorazmiy olimpiadasining tuman bosqichida 2-o‘rinni egallagan.\n\n"
        "Maktab jamoasi nomidan ustozimizni chin qalbdan tabriklaymiz! Sizga mustahkam sog‘lik, oilangizga baxt, ishingizda yangi yutuqlar va iqtidorli o‘quvchilar tilaymiz! 🎉",
        "Сегодня, 26 декабря, день рождения у учителя физики первой категории нашей школы Абдугания Кеунимжаева! 🎂\n\n"
        "Абдуганий Кеунимжаев окончил Национальный университет Узбекистана в 2023 году и с сентября того же года преподаёт физику в нашей школе. У него национальный сертификат по физике уровня A+, а в 2025 году он занял 2-е место на районном этапе олимпиады Аль-Хорезми среди учителей.\n\n"
        "От имени всего коллектива школы сердечно поздравляем нашего учителя! Желаем крепкого здоровья, счастья вашей семье, новых успехов в работе и талантливых учеников! 🎉")),
 _EUS.POST,
 _IAC.POST,
 _CBL.POST,
 _NC24.POST,
 dict(date="2026-12-17", tag="event", photo="news/2026-12-17-mektep-chempionlari/hero.jpg",
  gallery=[f"news/2026-12-17-mektep-chempionlari/{k}" for k in (1, 2, 3)],
  html=lambda i, href, up: _champions_block(i, href, up),
  link="teachers/nazbergenova-ziyada/", link_t=("Ziyada Nazbergenovanıń profili", "Ziyada Nazbergenova’s profile", "Ziyada Nazbergenova profili", "Профиль Зияды Назбергеновой"),
  link2="teachers/amanbaeva-quralay/", link2_t=("Quralay Amanbaevanıń profili", "Kuralay Amanbaeva’s profile", "Quralay Amanbaeva profili", "Профиль Куралай Аманбаевой"),
  card=("«Mektep chempionları»: muǵallimlerimiz Tashkentte seminarda", "“School Champions”: our teachers at a workshop in Tashkent", "«Maktab chempionlari»: o‘qituvchilarimiz Toshkentda seminarda", "«Школьные чемпионы»: наши учителя на семинаре в Ташкенте"),
  title=("«Mektep chempionları» joybarınıń 6-basqıshı: muǵallimlerimiz Tashkenttegi eki kúnlik seminarda qatnastı",
         "“School Champions” project, stage 6: our teachers take part in a two-day workshop in Tashkent",
         "«Maktab chempionlari» loyihasining 6-bosqichi: o‘qituvchilarimiz Toshkentdagi ikki kunlik seminarda ishtirok etdi",
         "6-й этап проекта «Школьные чемпионы»: наши учителя приняли участие в двухдневном семинаре в Ташкенте"),
  text=("🌟 16–17-dekabr kúnleri mektebimizdiń inglis tili muǵallimleri Ziyada Nazbergenova hám Quralay Amanbaeva A. Avloniy atındaǵı Pedagogikalıq sheberlik milliy institutı Britaniya Keńesi menen birgelikte shólkemlestirgen «Mektep chempionları» joybarınıń 6-basqıshı sheńberindegi eki kúnlik seminarda qatnastı. Seminar Tashkent qalasında ótti.\n\n"
        "Seminar Britaniya Keńesiniń «Oraylıq Aziyada inglis tilin úyreniwdi tezletiw» (Accelerating English Language Learning in Central Asia) joybarınıń bir bólimi. Onıń rásmiy atı — «Ózbekstannıń mámleketlik mekteplerindegi muǵallimlerdiń úzliksiz kásiplik rawajlanıwı: pútkil mektep ushın kirispe seminar».\n\n"
        "Seminar dawamında muǵallimlerimiz ustazlardıń kásiplik rawajlanıwı, tájiriybe almasıw, oqıtıwshılardıń kásiplik sheberligin jetilistiriw hám mektep dárejesinde rawajlanıw rejelerin dúziw boyınsha bilim hám tájiriybelerin arttırdı. Olar basqa mekteplerden kelgen kásiplesleri menen toparlarda islesip, pikir almastı. Seminar sońında ekewine de qatnasıw sertifikatları tapsırıldı.\n\n"
        "<b>«Pútkil mektep» jantasıwı neni ańlatadı?</b> Bunda kásiplik rawajlanıw tek bir muǵallimniń jeke isi emes, al pútkil mektep jámááti ushın ulıwma maqset boladı: muǵallimler bir-birinen úyrenedi, tájiriybe almasadı hám mekteptiń rawajlanıw rejesin birgelikte dúzedi.\n\n"
        "Mektebimizde muǵallimler ushın turaqlı túrde «Kásiplik rawajlanıw kúni» seminarları ótkeriledi. Ziyada Nazbergenova hám Quralay Amanbaeva seminarda alǵan bilimlerin kásiplesleri menen bólisedi dep isenemiz.\n\n"
        "👏 Qatnasıwshılarǵa keleshektegi jumıslarında tabıslar tileymiz!",
        "🌟 On 16–17 December, our English teachers Ziyada Nazbergenova and Kuralay Amanbaeva took part in a two-day workshop of stage 6 of the “School Champions” project, organised by the A. Avloniy National Institute of Pedagogical Excellence together with the British Council. The workshop was held in Tashkent.\n\n"
        "The workshop is part of the British Council’s Accelerating English Language Learning in Central Asia project. Its full title is “Continuing Professional Development for Teachers in Public Schools in Uzbekistan: Whole School Introduction Workshop”.\n\n"
        "During the two days our teachers deepened their knowledge and skills in teachers’ professional development, sharing experience, improving teaching skills and drawing up development plans at school level. They worked in groups with colleagues from other schools and exchanged ideas. At the end, both received certificates of participation.\n\n"
        "<b>What does a “whole school” approach mean?</b> Professional development is not one teacher’s private matter but a shared goal for the whole staff: teachers learn from each other, share experience and draw up the school’s development plan together.\n\n"
        "Our school holds regular Professional Development Day seminars for teachers. We are sure Ziyada Nazbergenova and Kuralay Amanbaeva will share what they learned with their colleagues.\n\n"
        "👏 We wish them every success in their future work!",
        "🌟 16–17-dekabr kunlari maktabimizning ingliz tili o‘qituvchilari Ziyada Nazbergenova va Quralay Amanbaeva A. Avloniy nomidagi Pedagogik mahorat milliy instituti Britaniya Kengashi bilan hamkorlikda tashkil etgan «Maktab chempionlari» loyihasining 6-bosqichi doirasidagi ikki kunlik seminarda ishtirok etdi. Seminar Toshkent shahrida bo‘lib o‘tdi.\n\n"
        "Seminar Britaniya Kengashining «Markaziy Osiyoda ingliz tilini o‘rganishni jadallashtirish» (Accelerating English Language Learning in Central Asia) loyihasining bir qismi. Uning rasmiy nomi — «O‘zbekiston davlat maktablarida o‘qituvchilarning uzluksiz kasbiy rivojlanishi: butun maktab uchun kirish seminari».\n\n"
        "Seminar davomida o‘qituvchilarimiz ustozlarning kasbiy rivojlanishi, tajriba almashish, o‘qituvchilarning kasbiy mahoratini oshirish va maktab darajasida rivojlanish rejalarini tuzish bo‘yicha bilim va tajribalarini oshirdi. Ular boshqa maktablardan kelgan hamkasblari bilan guruhlarda ishlab, fikr almashdi. Seminar so‘ngida ikkalasiga ham ishtirok sertifikatlari topshirildi.\n\n"
        "<b>«Butun maktab» yondashuvi nimani anglatadi?</b> Bunda kasbiy rivojlanish faqat bitta o‘qituvchining shaxsiy ishi emas, balki butun maktab jamoasi uchun umumiy maqsad bo‘ladi: o‘qituvchilar bir-biridan o‘rganadi, tajriba almashadi va maktabning rivojlanish rejasini birgalikda tuzadi.\n\n"
        "Maktabimizda o‘qituvchilar uchun muntazam ravishda «Kasbiy rivojlanish kuni» seminarlari o‘tkaziladi. Ziyada Nazbergenova va Quralay Amanbaeva seminarda olgan bilimlarini hamkasblari bilan baham ko‘rishiga ishonamiz.\n\n"
        "👏 Ishtirokchilarga kelgusi ishlarida muvaffaqiyatlar tilaymiz!",
        "🌟 16–17 декабря учителя английского языка нашей школы Зияда Назбергенова и Куралай Аманбаева приняли участие в двухдневном семинаре 6-го этапа проекта «Школьные чемпионы», организованном Национальным институтом педагогического мастерства имени А. Авлони совместно с Британским Советом. Семинар прошёл в Ташкенте.\n\n"
        "Семинар — часть проекта Британского Совета «Ускорение изучения английского языка в Центральной Азии» (Accelerating English Language Learning in Central Asia). Его официальное название — «Непрерывное профессиональное развитие учителей государственных школ Узбекистана: вводный семинар для всей школы».\n\n"
        "За два дня наши учителя расширили знания и опыт в области профессионального развития педагогов, обмена опытом, повышения педагогического мастерства и составления планов развития на уровне школы. Они работали в группах с коллегами из других школ и обменивались идеями. В конце семинара обе получили сертификаты участника.\n\n"
        "<b>Что означает подход «вся школа»?</b> Профессиональное развитие — не личное дело одного учителя, а общая цель всего коллектива: учителя учатся друг у друга, делятся опытом и вместе составляют план развития школы.\n\n"
        "В нашей школе регулярно проходят семинары «День профессионального развития» для учителей. Мы уверены, что Зияда Назбергенова и Куралай Аманбаева поделятся полученными знаниями с коллегами.\n\n"
        "👏 Желаем участницам успехов в дальнейшей работе!")),
 dict(date="2026-12-21", tag="result",
  title=("Paraxatova Xurliman — SAT 1320 ball", "Xurliman Paraxatova scores 1320 on the SAT", "Xurliman Paraxatova — SAT 1320 ball", "Хурлиман Парахатова — 1320 баллов на SAT"),
  text=("Mektebimizdiń 10-«A» klass oqıwshısı Paraxatova Xurliman 5-dekabr kúni xalıqaralıq Digital SAT imtixanın tapsırıp, 1600 balldan 1320 ball topladı. Matematika bóliminen 800 balldan 770 ball aldı: imtixan tapsırǵanlardıń 97 procenti usınday yamasa onnan tómen nátiyje kórsetti. Oqıw hám jazıw bóliminen 550 ball aldı. Ulıwma ball boyınsha bul kórsetkish 87 procent.\n\n"
        "Bul nátiyje tınımsız miynettiń, ustazlarınıń bergen bilimi menen qollap-quwatlawınıń hám ata-ana iseniminiń jemisi. Xurlimandı shın kewilden qutlıqlaymız hám aldaǵı oqıwlarında tabıslar tileymiz!",
        "Xurliman Paraxatova, a Grade 10-A student at our school, took the international Digital SAT on 5 December and scored 1320 out of 1600. She scored 770 out of 800 in Math (97th percentile) and 550 in Reading and Writing. Her total score is in the 87th percentile: as high as or higher than 87% of test takers.\n\n"
        "This result reflects her hard work, her teachers’ knowledge and support, and her parents’ trust. Congratulations, Xurliman, and every success in your studies!",
        "Maktabimizning 10-«A» sinf o‘quvchisi Xurliman Paraxatova 5-dekabr kuni xalqaro Digital SAT imtihonini topshirib, 1600 balldan 1320 ball to‘pladi. Matematika bo‘limidan 800 balldan 770 ball oldi: imtihon topshirganlarning 97 foizi shunday yoki undan past natija ko‘rsatdi. O‘qish va yozish bo‘limidan 550 ball oldi. Umumiy ball bo‘yicha bu ko‘rsatkich 87 foiz.\n\n"
        "Bu natija tinimsiz mehnat, ustozlarning bergan bilimi va qo‘llab-quvvatlashi hamda ota-ona ishonchining samarasidir. Xurlimanni chin qalbdan tabriklaymiz va o‘qishlarida omad tilaymiz!",
        "Ученица 10 «А» класса нашей школы Хурлиман Парахатова 5 декабря сдала международный экзамен Digital SAT и набрала 1320 баллов из 1600. По математике она получила 770 баллов из 800: у 97% сдававших такой же или более низкий результат. По разделу «Чтение и письмо» — 550 баллов. По общему баллу это 87-й процентиль.\n\n"
        "Этот результат — плод упорного труда, знаний и поддержки учителей и доверия родителей. Поздравляем Хурлиман и желаем успехов в учёбе!")),
 dict(date="2026-12-12", tag="event", photo="news/seminar-2026-12-12.jpg", link="teachers/seminars/2026-12-12/",
  link_t=("Seminar betine ótiw", "Seminar page and photos", "Seminar sahifasi va suratlari", "Страница и фотографии семинара"),
  card=("Seminar: rus tilin oqıtıwdıń standart emes usılları", "Seminar: non-standard methods of teaching Russian", "Seminar: rus tilini o‘qitishning nostandart usullari", "Семинар: нестандартные методы обучения русскому языку"),
  title=("Kásiplik rawajlanıw kúni: «Rus tilin oqıtıwdıń standart emes usılları»", "Professional Development Day: “Non-standard methods of teaching Russian”", "Kasbiy rivojlanish kuni: «Rus tilini o‘qitishning nostandart usullari»", "День профессионального развития: «Нестандартные методы обучения русскому языку»"),
  text=("12-dekabr kúni Kásiplik rawajlanıw kúni sheńberinde rus tili muǵallimi Aysanem Uzaqbaeva «Rus tilin oqıtıwdıń standart emes usılları» temasında seminar-praktikum ótkerdi. Seminardıń uranı — «Ádettegi sabaqtan — janlı qarım-qatnasqa, oyınǵa hám jańalıqlarǵa».\n\n"
        "Ol kásipleslerine rus tilin úyreniwdi qızıqlı hám túsinikli etetuǵın ámeliy usıllardı kórsetti. Muǵallimler ámeliy tapsırmalardı orınlap, jumısların taxtaǵa ildi. Seminar súwretlerin onıń betinen kóriwge boladı.",
        "On 12 December, as part of our Professional Development Day, Russian teacher Aysanem Uzaqbaeva led a hands-on workshop on “Non-standard methods of teaching Russian”. Its motto was “From the usual lesson to live communication, play and discovery”.\n\n"
        "She showed colleagues practical techniques that make learning Russian engaging and accessible. Teachers did practical tasks and put their work up on the board. Photos are on the seminar page.",
        "12-dekabr kuni Kasbiy rivojlanish kuni doirasida rus tili o‘qituvchisi Aysanem Uzaqbaeva «Rus tilini o‘qitishning nostandart usullari» mavzusida seminar-praktikum o‘tkazdi. Seminar shiori — «Odatiy darsdan — jonli muloqot, o‘yin va kashfiyotlarga».\n\n"
        "U hamkasblariga rus tilini o‘rganishni qiziqarli va tushunarli qiladigan amaliy usullarni ko‘rsatdi. O‘qituvchilar amaliy topshiriqlarni bajarib, ishlarini doskaga ilishdi. Seminar suratlarini uning sahifasida ko‘rish mumkin.",
        "12 декабря в рамках Дня профессионального развития учитель русского языка Айсанем Узакбаева провела семинар-практикум «Нестандартные методы обучения русскому языку». Девиз семинара — «От привычного урока — к живому общению, игре и открытиям».\n\n"
        "Она показала коллегам практические приёмы, которые делают изучение русского языка увлекательным и доступным. Учителя выполняли практические задания и вывесили свои работы на доске. Фотографии можно посмотреть на странице семинара.")),
 dict(date="2026-12-10", tag="event", photo="news/2026-12-10-vengriya/hero.jpg", focus="75% 55%",
  link="abroad/hungary/", link_t=("Stipendium Hungaricum qollanbası", "Stipendium Hungaricum guide", "Stipendium Hungaricum qo‘llanmasi", "Гид по Stipendium Hungaricum"),
  link2="events/speakers/jozsef-rozsa/", link2_t=("Elshiniń profili", "Ambassador’s profile", "Elchi profili", "Профиль посла"),
  card=("Vengriya Elshisi menen ushırasıw: Stipendium Hungaricum", "Meeting with the Ambassador of Hungary: Stipendium Hungaricum", "Vengriya elchisi bilan uchrashuv: Stipendium Hungaricum", "Встреча с Послом Венгрии: Stipendium Hungaricum"),
  title=('Vengriya Elshisi oqıwshılarımızǵa Stipendium Hungaricum stipendiyası haqqında aytıp berdi', 'The Ambassador of Hungary told our students about the Stipendium Hungaricum scholarship', 'Vengriya elchisi o‘quvchilarimizga Stipendium Hungaricum stipendiyasi haqida so‘zlab berdi', 'Посол Венгрии рассказал нашим ученикам о стипендии Stipendium Hungaricum'),
  text=('10-dekabr kúni mektebimiz Vengriyanıń Ózbekstandaǵı Elshisi Jójef Rója menen onlayn ushırasıw ótkerdi. Elshi Stipendium Hungaricum stipendiya baǵdarlaması haqqında tolıq aytıp berdi hám oqıwshılarımızdıń sorawlarına juwap berdi. Tómende ushırasıwda aytılǵanlardıń hámmesi.\n\n<b>Stipendiya neni qamtıydı.</b> Bul birden-bir stipendiya: oqıw tólemin Vengriya húkimeti tóleydi. Bunnan tısqarı húkimet turaq jay hám eń zárúr jasaw ǵárejetleri ushın qosımsha stipendiya beredi. Onıń muǵdarı student oqıytuǵın qalaǵa hám baǵdarlamaǵa baylanıslı. Ayına beriletuǵın stipendiya kóp emes, biraq tiykarǵı ǵárejetlerge jetedi.\n\n<b>Jataqxana.</b> Universitetler bos orın bolsa jataqxanadan orın tabıwǵa járdem beredi, biraq turaq jayǵa 100% kepillik joq — bári universitettegi bos orınlarǵa baylanıslı. Elshiniń keńesi: eger sizge kepilli turaq jay mindetli túrde kerek bolsa, basqa stipendiya baǵdarlamaların qarap shıǵıń.\n\n<b>Baǵdarlamalar.</b> Sport baǵdarlamaları da bar: Budapeshttegi dene tárbiyası universiteti hám túrli universitetlerdegi sport menejmenti baǵdarlamaları. Ótken jılı Vengriya stipendiya menen 300 ge jaqın baǵdarlama usındı; olardı stipendiumhungaricum.hu saytınan izlep tabıwǵa boladı.\n\n<b>Qalay tapsırıladı.</b> 1) Portalda onlayn dizimnen ótesiz. 2) Milliy saralaw: Vengriya menen Ózbekstan arasındaǵı húkimetleraralıq kelisim boyınsha Ózbekstan Joqarı bilimlendiriw, ilim hám innovaciyalar ministrligi dáslepki saralaw ótkerip, 200 ge shekem talapkerdi usınadı. 3) Vengriya tárepi tek usı usınılǵan kandidatlar menen isleydi: hújjetlerdi texnikalıq tekseredi, kerek bolsa universitetler intervyu aladı. Bunday saralaw barlıq hámkar ellerde bar, sebebi Vengriya húkimetiniń hár jılı 80 000 ǵa jaqın talapkerdi ózi bahalawǵa imkaniyatı hám jergilikli tájiriybesi joq.\n\n<b>San hám básekilik.</b> 200 — Ózbekstan húkimeti usına alatuǵın kandidatlardıń eń kóp sanı, stipendiyalardıń sanı emes. Vengriya bul kandidatlardı 91 hámkar elden kelgen talapkerler menen birge, byudjet múmkinshiliklerine qaray bahalaydı. Ózbekstannıń kvotası ózgerip turadı: aldın 170, sońǵı waqıtları 200 boldı. Nátiyjede hár jılı Ózbekstannan 60–100 student qabıl etiledi, házir Vengriyada 400 den aslam ózbekstanlı student oqıp atır. Vengriya tárepi belgili bir GPA talap etpeydi, biraq básekilik kúshli: ótken jılı 2 000 ǵa jaqın talapker tapsırdı.\n\n<b>Tek haqıyqıy niyet penen tapsırıń.</b> Saralanǵan kandidatlardıń kópshiligi aprel–may aylarında basqa universitetlerdi tańlap, baǵdarlamadan bas tartadı. Ózbekstan tárepi olardıń ornına basqa adamdı qoya almaydı, sonlıqtan orın bos qaladı. Elshi tek haqıyqıy niyet penen tapsırıwdı qattı usındı.\n\n<b>Til.</b> Rus tilin biliw pútkilley shárt emes. Vengr tilinde bir jıllıq tayarlıq kursı bar, biraq ol tiykarınan keyin inglis tilinde emes, vengr tilinde oqıytuǵın studentler ushın.\n\n<b>Viza.</b> Qabıl etilgen studentler informaciyalıq xat hám Vengriya húkimetinen usınıs xatın aladı, bul Schengen vizasın ańsat alıwǵa járdem beredi. Tashkenttegi elshixana stipendiatlarǵa VIP xızmet hám vizanı tezletilgen tártipte rásmiylestiriwdi kepillikleydi. Óz esabınan oqıytuǵınlar bolsa vizaǵa ádettegidey tártipte, qarjı jaǵdayı haqqındaǵı hújjetler menen tapsıradı.\n\n<b>Óz esabınan oqıw.</b> Ózbekstan saralawınan ótpegen oqıwshılar universitetlerge jeke, óz esabınan tapsıra aladı — bunday arzalar qabıl etiledi. Vengriyada óz esabınan oqıw Evropanıń kóp elleri menen salıstırǵanda ádewir arzan.\n\n<b>Elshiniń keńesleri.</b> Saytta baǵdarlamalardı dıqqat penen qarap shıǵıń hám Ózbekstan tárepiniń intervyularında jaqsı kórinis beriń. Vengriya húkimeti geografiyalıq túrlilik ushın Tashkentten tısqarı aymaqlardan oqıwshılardı saralawdı ashıq qollap-quwatlaydı — bul Qaraqalpaqstan oqıwshıları ushın jaqsı múmkinshilik.\n\nUshırasıw sońında Elshi mektebimizdiń saytında elshixana logotipin jaylastırıwǵa ruqsat berdi — bul oqıwshılarımız shet elge tapsırǵanda mektebimizge bolǵan isenimdi arttıradı. Jójef Rójaǵa mektebimiz atınan úlken raxmet! Sorawlar bolsa, mektep másláhátshisi Alimbek Jumamuratovqa xabarlasıń.', 'On 10 December our school held an online meeting with József Rózsa, Ambassador of Hungary to Uzbekistan. The Ambassador explained the Stipendium Hungaricum scholarship in detail and answered our students’ questions. Here is everything that was said.\n\n<b>What the scholarship covers.</b> It is a single, unified scholarship: the Hungarian government pays the tuition fees. On top of that, the government gives an extra scholarship for accommodation and minimal living costs. The amount depends on the city and the programme. The monthly stipend is not especially high, but it is enough for basic living expenses.\n\n<b>Housing.</b> Universities help students find a dormitory place when one is available, but housing is not 100% guaranteed — it depends entirely on the university. The Ambassador’s advice: if guaranteed housing is a must for you, look at other scholarship programmes.\n\n<b>Programmes.</b> There are sports programmes too: a physical education university in Budapest and sports management programmes at several universities. Last year Hungary offered about 300 programmes with the scholarship; you can search them on stipendiumhungaricum.hu.\n\n<b>How to apply.</b> 1) Register online on the portal. 2) National selection: under an intergovernmental agreement between Hungary and Uzbekistan, Uzbekistan’s Ministry of Higher Education, Science and Innovation screens the applicants and nominates up to 200 of them. 3) Hungary works only with these nominees: it carries out technical checks of the documents, and universities may hold interviews. Every partner country has a similar shortlisting step, because the Hungarian government does not have the capacity or local knowledge to assess around 80,000 applicants a year by itself.\n\n<b>Numbers and competition.</b> 200 is the most candidates the Uzbek government can nominate — not the number of scholarships. Hungary assesses these candidates together with applicants from 91 partner countries, depending on its budget. Uzbekistan’s quota has changed over the years: 170 before, 200 recently. As a result, 60–100 students from Uzbekistan are accepted each year, and more than 400 Uzbek students are studying in Hungary now. Hungary sets no specific GPA requirement, but competition is strong: about 2,000 people applied last year.\n\n<b>Apply only if you are committed.</b> Many shortlisted candidates withdraw in April or May because they have chosen other universities. The Uzbek side cannot replace them, so their places are lost. The Ambassador strongly recommended applying only if you really mean it.\n\n<b>Language.</b> You do not need Russian at all. There is a one-year Hungarian language preparatory course, but it is mainly for students who will then study in Hungarian rather than in English.\n\n<b>Visa.</b> Accepted students receive an information e-mail and a recommendation letter from the Hungarian government, which makes the Schengen visa process smoother. The Embassy in Tashkent guarantees scholarship holders VIP treatment and fast-tracked visa processing. Self-funded students apply for a visa in the usual way and must provide financial statements.\n\n<b>Studying at your own cost.</b> Students who are not selected by the Uzbek side can apply to universities individually and pay for themselves — such applications are welcome. Studying in Hungary at your own cost is much cheaper than in most other European countries.\n\n<b>The Ambassador’s advice.</b> Study the programme options on the website carefully and do well in the Uzbek interviews. The Hungarian government openly encourages shortlisting students from regions outside Tashkent to keep geographic diversity — a real chance for students from Karakalpakstan.\n\nAt the end of the meeting the Ambassador allowed our school to show the Embassy’s logo on our website, which will add credibility when our students apply abroad. Many thanks to József Rózsa from our whole school! For questions, contact our school counsellor, Alimbek Jumamuratov.', '10-dekabr kuni maktabimiz Vengriyaning O‘zbekistondagi elchisi Jojef Roja bilan onlayn uchrashuv o‘tkazdi. Elchi Stipendium Hungaricum stipendiya dasturi haqida batafsil so‘zlab berdi va o‘quvchilarimizning savollariga javob berdi. Quyida uchrashuvda aytilganlarning barchasi.\n\n<b>Stipendiya nimalarni qamrab oladi.</b> Bu yagona stipendiya: o‘qish to‘lovini Vengriya hukumati to‘laydi. Bundan tashqari, hukumat turar joy va eng zarur yashash xarajatlari uchun qo‘shimcha stipendiya beradi. Uning miqdori talaba o‘qiydigan shahar va dasturga bog‘liq. Oylik stipendiya unchalik katta emas, lekin asosiy xarajatlarga yetadi.\n\n<b>Yotoqxona.</b> Universitetlar bo‘sh joy bo‘lsa yotoqxonadan joy topishga yordam beradi, ammo turar joyga 100% kafolat yo‘q — hammasi universitetdagi bo‘sh joylarga bog‘liq. Elchining maslahati: agar sizga kafolatlangan turar joy albatta kerak bo‘lsa, boshqa stipendiya dasturlarini ko‘rib chiqing.\n\n<b>Dasturlar.</b> Sport dasturlari ham bor: Budapeshtdagi jismoniy tarbiya universiteti va turli universitetlardagi sport menejmenti dasturlari. O‘tgan yili Vengriya stipendiya bilan 300 ga yaqin dastur taklif qildi; ularni stipendiumhungaricum.hu saytidan qidirib topish mumkin.\n\n<b>Qanday topshiriladi.</b> 1) Portalda onlayn ro‘yxatdan o‘tasiz. 2) Milliy saralash: Vengriya va O‘zbekiston o‘rtasidagi hukumatlararo kelishuvga ko‘ra, O‘zbekiston Oliy ta’lim, fan va innovatsiyalar vazirligi dastlabki saralash o‘tkazib, 200 tagacha nomzodni tavsiya qiladi. 3) Vengriya tomoni faqat shu tavsiya etilgan nomzodlar bilan ishlaydi: hujjatlarni texnik tekshiradi, kerak bo‘lsa universitetlar suhbat o‘tkazadi. Bunday saralash barcha hamkor davlatlarda bor, chunki Vengriya hukumatining har yili 80 000 ga yaqin nomzodni o‘zi baholashga imkoniyati va mahalliy tajribasi yo‘q.\n\n<b>Raqamlar va raqobat.</b> 200 — O‘zbekiston hukumati tavsiya qila oladigan nomzodlarning eng ko‘p soni, stipendiyalar soni emas. Vengriya bu nomzodlarni 91 hamkor davlatdan kelgan nomzodlar bilan birga, byudjet imkoniyatlariga qarab baholaydi. O‘zbekiston kvotasi o‘zgarib turadi: avval 170, so‘nggi paytlarda 200 bo‘ldi. Natijada har yili O‘zbekistondan 60–100 talaba qabul qilinadi, hozir Vengriyada 400 dan ortiq o‘zbekistonlik talaba o‘qimoqda. Vengriya tomoni muayyan GPA talab qilmaydi, lekin raqobat kuchli: o‘tgan yili 2 000 ga yaqin nomzod topshirdi.\n\n<b>Faqat chin niyat bilan topshiring.</b> Saralangan nomzodlarning ko‘pchiligi aprel–may oylarida boshqa universitetlarni tanlab, dasturdan voz kechadi. O‘zbekiston tomoni ularning o‘rniga boshqa odamni qo‘ya olmaydi, shuning uchun o‘rin bo‘sh qoladi. Elchi faqat chin niyat bilan topshirishni qat’iy tavsiya qildi.\n\n<b>Til.</b> Rus tilini bilish umuman shart emas. Venger tilida bir yillik tayyorlov kursi bor, lekin u asosan keyin ingliz tilida emas, venger tilida o‘qiydigan talabalar uchun.\n\n<b>Viza.</b> Qabul qilingan talabalar axborot xati va Vengriya hukumatidan tavsiyanoma oladi, bu Shengen vizasini oson olishga yordam beradi. Toshkentdagi elchixona stipendiatlarga VIP xizmat va vizani tezlashtirilgan tartibda rasmiylashtirishni kafolatlaydi. O‘z hisobidan o‘qiydiganlar esa vizaga odatiy tartibda, moliyaviy holat haqidagi hujjatlar bilan topshiradi.\n\n<b>O‘z hisobidan o‘qish.</b> O‘zbekiston saralashidan o‘tmagan o‘quvchilar universitetlarga mustaqil, o‘z hisobidan topshirishi mumkin — bunday arizalar qabul qilinadi. Vengriyada o‘z hisobidan o‘qish Yevropaning ko‘p davlatlariga nisbatan ancha arzon.\n\n<b>Elchining maslahatlari.</b> Saytda dasturlarni diqqat bilan ko‘rib chiqing va O‘zbekiston tomonining suhbatlarida yaxshi natija ko‘rsating. Vengriya hukumati geografik xilma-xillik uchun Toshkentdan tashqaridagi hududlardan o‘quvchilarni saralashni ochiq qo‘llab-quvvatlaydi — bu Qoraqalpog‘iston o‘quvchilari uchun yaxshi imkoniyat.\n\nUchrashuv so‘ngida elchi maktabimiz saytida elchixona logotipini joylashtirishga ruxsat berdi — bu o‘quvchilarimiz xorijga topshirganda maktabimizga bo‘lgan ishonchni oshiradi. Jojef Rojaga maktabimiz nomidan katta rahmat! Savollar bo‘lsa, maktab maslahatchisi Alimbek Jumamuratovga murojaat qiling.', '10 декабря наша школа провела онлайн-встречу с Послом Венгрии в Узбекистане Йожефом Рожей. Посол подробно рассказал о стипендиальной программе Stipendium Hungaricum и ответил на вопросы наших учеников. Ниже — всё, что было сказано на встрече.\n\n<b>Что покрывает стипендия.</b> Это единая стипендия: обучение оплачивает правительство Венгрии. Кроме того, правительство выплачивает дополнительную стипендию на жильё и минимальные расходы на проживание. Её размер зависит от города и программы. Ежемесячная стипендия не очень большая, но её хватает на основные расходы.\n\n<b>Жильё.</b> Университеты помогают с местом в общежитии, если оно есть, но жильё не гарантировано на 100% — всё зависит от свободных мест в университете. Совет Посла: если гарантированное жильё для вас обязательно, рассмотрите другие стипендиальные программы.\n\n<b>Программы.</b> Есть и спортивные программы: университет физического воспитания в Будапеште и программы спортивного менеджмента в разных университетах. В прошлом году Венгрия предложила со стипендией около 300 программ; их можно найти на сайте stipendiumhungaricum.hu.\n\n<b>Как подать заявку.</b> 1) Зарегистрируйтесь онлайн на портале. 2) Национальный отбор: по межправительственному соглашению между Венгрией и Узбекистаном Министерство высшего образования, науки и инноваций Узбекистана проводит предварительный отбор и рекомендует до 200 кандидатов. 3) Венгерская сторона работает только с этими кандидатами: проводит техническую проверку документов, а университеты могут провести собеседование. Такой отбор есть во всех странах-партнёрах, потому что у правительства Венгрии нет возможностей и местного опыта, чтобы самостоятельно оценивать около 80 000 заявок в год.\n\n<b>Цифры и конкурс.</b> 200 — это максимальное число кандидатов, которых может рекомендовать правительство Узбекистана, а не число стипендий. Венгрия оценивает этих кандидатов вместе с заявителями из 91 страны-партнёра, исходя из бюджетных возможностей. Квота Узбекистана менялась: раньше 170, в последнее время 200. В итоге каждый год из Узбекистана принимают 60–100 студентов, а сейчас в Венгрии учатся более 400 студентов из Узбекистана. Определённого требования к GPA венгерская сторона не устанавливает, но конкуренция высокая: в прошлом году подали заявки около 2 000 человек.\n\n<b>Подавайте заявку, только если твёрдо решили.</b> Многие отобранные кандидаты в апреле–мае отказываются, потому что выбирают другие университеты. Узбекская сторона не может их заменить, и места пропадают. Посол настоятельно рекомендовал подавать заявку только при твёрдом намерении учиться.\n\n<b>Язык.</b> Знание русского языка совсем не требуется. Есть годичный подготовительный курс венгерского языка, но он в основном для тех, кто затем будет учиться на венгерском, а не на английском.\n\n<b>Виза.</b> Принятые студенты получают информационное письмо и рекомендательное письмо от правительства Венгрии, что упрощает получение шенгенской визы. Посольство в Ташкенте гарантирует стипендиатам VIP-обслуживание и ускоренное оформление визы. Те, кто учится за свой счёт, подают на визу в обычном порядке и предоставляют финансовые документы.\n\n<b>Учёба за свой счёт.</b> Ученики, не прошедшие узбекский отбор, могут самостоятельно поступить в университеты за свой счёт — такие заявки принимаются. Учёба в Венгрии за свой счёт намного дешевле, чем в большинстве других стран Европы.\n\n<b>Советы Посла.</b> Внимательно изучите программы на сайте и хорошо покажите себя на собеседованиях узбекской стороны. Правительство Венгрии открыто поддерживает отбор учеников из регионов за пределами Ташкента ради географического разнообразия — это хороший шанс для учеников Каракалпакстана.\n\nВ конце встречи Посол разрешил разместить логотип посольства на сайте нашей школы — это повысит доверие к школе, когда наши ученики подают документы за рубеж. Большое спасибо Йожефу Роже от всей школы! По вопросам обращайтесь к школьному консультанту Алимбеку Жумамуратову.')),
 dict(date="2026-12-10", tag="announce", photo="news/2026-12-10-tuwilgan-kun/hero.jpg", focus="50% 25%",
  link="teachers/aynazarov-ajiniyaz/", link_t=("Muǵallim profili", "Teacher’s profile", "O‘qituvchi profili", "Профиль учителя"),
  card=("Ajiniyaz Aynazarovtı tuwılǵan kúni menen qutlıqlaymız!", "Happy birthday, Ajiniyaz Aynazarov!", "Ajiniyaz Aynazarovni tug‘ilgan kuni bilan tabriklaymiz!", "Поздравляем Ажинияза Айназарова с днём рождения!"),
  title=("Matematika muǵallimimiz Ajiniyaz Aynazarovtı tuwılǵan kúni menen qutlıqlaymız!",
         "Happy birthday to our mathematics teacher Ajiniyaz Aynazarov!",
         "Matematika o‘qituvchimiz Ajiniyaz Aynazarovni tug‘ilgan kuni bilan tabriklaymiz!",
         "Поздравляем нашего учителя математики Ажинияза Айназарова с днём рождения!"),
  text=("Búgin, 10-dekabr kúni mektebimizdiń joqarı kategoriyalı matematika muǵallimi Ajiniyaz Aynazarovtıń tuwılǵan kúni! 🎂\n\n"
        "Ajiniyaz Aynazarov 2018-jılı Qaraqalpaq mámleketlik universitetin tamamlaǵan hám sonnan beri muǵallim bolıp islep kiyatır. Ol oqıwshılarına matematikanı súyiwdi úyretip, xalıqaralıq SAT hám milliy sertifikatları menen ózi de olarǵa úlgi bolıp kiyatır.\n\n"
        "Mektep jámáátı atınan ustazımızdı shın júrekten qutlıqlaymız! Sizge bekkem densawlıq, shańaraǵıńızǵa baxıt, jumısıńızda jańa tabıslar hám talantlı oqıwshılar tileymiz! 🎉",
        "Today, 10 December, is the birthday of Ajiniyaz Aynazarov, our higher-category mathematics teacher! 🎂\n\n"
        "Ajiniyaz Aynazarov graduated from Karakalpak State University in 2018 and has been teaching ever since. He teaches his students to love mathematics and sets an example himself, holding an international SAT certificate and a national certificate.\n\n"
        "On behalf of the whole school, warm congratulations to our teacher! We wish you good health, happiness for your family, new successes in your work and many talented students! 🎉",
        "Bugun, 10-dekabr kuni maktabimizning oliy toifali matematika o‘qituvchisi Ajiniyaz Aynazarovning tug‘ilgan kuni! 🎂\n\n"
        "Ajiniyaz Aynazarov 2018-yilda Qoraqalpoq davlat universitetini tamomlagan va shundan beri o‘qituvchi bo‘lib ishlab kelmoqda. U o‘quvchilariga matematikani sevishni o‘rgatib, xalqaro SAT va milliy sertifikatlari bilan o‘zi ham ularga namuna bo‘lib kelmoqda.\n\n"
        "Maktab jamoasi nomidan ustozimizni chin qalbdan tabriklaymiz! Sizga mustahkam sog‘lik, oilangizga baxt, ishingizda yangi yutuqlar va iqtidorli o‘quvchilar tilaymiz! 🎉",
        "Сегодня, 10 декабря, день рождения у учителя математики высшей категории нашей школы Ажинияза Айназарова! 🎂\n\n"
        "Ажинияз Айназаров окончил Каракалпакский государственный университет в 2018 году и с тех пор работает учителем. Он учит учеников любить математику и сам служит им примером: у него международный сертификат SAT и национальный сертификат.\n\n"
        "От имени всего коллектива школы сердечно поздравляем нашего учителя! Желаем крепкого здоровья, счастья вашей семье, новых успехов в работе и талантливых учеников! 🎉")),
 dict(date="2026-12-09", tag="result", photo="news/2026-12-09-intensiv/hero.jpg",
  gallery=[f"news/2026-12-09-intensiv/{k}" for k in (1, 2, 3, 4, 5, 6, 8)] + ["certs/nizamatdinova-intensiv-udostoverenie-2026", "certs/nizamatdinova-intensiv-sertifikat-2026"],
  link="leadership/feruza-nizamatdinova/#lp-int", link_t=("Direktordıń profili", "Director’s profile", "Direktor profili", "Профиль директора"),
  card=("Direktorımız Bilimlendiriw intensivin tamamladı", "Our director completes the Educational Intensive", "Direktorimiz Ta’lim intensivini tamomladi", "Наш директор прошла Образовательный интенсив"),
  title=("Mektep direktorımız Tashkentte basshılar ushın Bilimlendiriw intensivin tabıslı tamamladı",
         "Our director completes the Educational Intensive for school leaders in Tashkent",
         "Maktab direktorimiz Toshkentda rahbarlar uchun Ta’lim intensivini muvaffaqiyatli tamomladi",
         "Директор нашей школы успешно прошла Образовательный интенсив для руководителей в Ташкенте"),
  text=("Mektebimiz direktorı Feruza Nizamatdinova Ózbekstan Respublikası bilim beriw shólkemleriniń basshıları hám olardıń orınbasarları ushın ótkerilgen Bilimlendiriw intensivine qatnasıp, malaka asırıw kursın tabıslı tamamladı.\n\n"
        "Intensivti TMD qatnasıwshı mámleketleriniń 2030-jılǵa shekemgi innovaciyalıq birge islesiw Mámleketleraralıq baǵdarlaması janındaǵı Bilimlendiriw hám akseleraciya kompetenciyalar orayı shólkemlestirdi. Oǵan Rossotrudnichestvo, onıń Ózbekstandaǵı wákilxanası hám Rossiya Federaciyasınıń Ózbekstan Respublikasındaǵı Elshixanası qollap-quwatlaw kórsetti.\n\n"
        "Oqıw eki basqıshtan ibarat boldı. 16–29-noyabr kúnleri qatnasıwshılar onlayn platformada teoriyalıq sabaqlardı úyrendi. 2–4-dekabr kúnleri bolsa Tashkenttegi Gercen atındaǵı Rossiya mámleketlik pedagogikalıq universitetiniń filialında ámeliy seminarlar, toparlıq jumıslar hám juwmaqlawshı attestaciya bolıp ótti. Sabaqlardı Rossiya mektepleriniń tájiriybeli direktorları, orınbasarları hám bilim beriw ekspertleri alıp bardı.\n\n"
        "Feruza Nizamatdinova «Basshı mektebi: bilim beriw shólkemin rawajlandırıwdı basqarıwdıń zamanagóy ámeliyatları» baǵdarlaması boyınsha 32 akademiyalıq saat kólemindegi oqıwdı tamamladı. 4-dekabr kúni oǵan Rossiya Federaciyasınıń malaka asırıw haqqındaǵı gúwalıǵı hám intensivke qatnasıwshı sertifikatı saltanatlı túrde tapsırıldı.\n\n"
        "Intensivte alınǵan bilim hám tájiriybe mektebimizdi basqarıw sapasın jáne de arttırıwǵa, muǵallimlerdiń metodikalıq jumısın rawajlandırıwǵa hám mektebimizdiń xalıqaralıq dárejede tanılıwına xızmet etedi. Direktorımızdı bul jetiskenlik penen shın júrekten qutlıqlaymız!",
        "Our school director, Feruza Nizamatdinova, has successfully completed a professional development course at the Educational Intensive for heads of educational organisations of the Republic of Uzbekistan and their deputies.\n\n"
        "The Intensive was organised by the Competence Centre for Education and Acceleration of the CIS Interstate Programme for Innovation Cooperation to 2030, with the support of Rossotrudnichestvo, its office in Uzbekistan and the Embassy of the Russian Federation in the Republic of Uzbekistan.\n\n"
        "The course had two parts. From 16 to 29 November, participants studied the theory on an online platform. From 2 to 4 December, the Tashkent branch of Herzen State Pedagogical University of Russia hosted practical workshops, group work and the final assessment. Sessions were led by experienced directors and deputy directors of Russian schools and by education experts.\n\n"
        "Feruza Nizamatdinova completed 32 academic hours on the programme “School of Leadership: modern practices in managing the development of an educational organisation”. On 4 December she was formally presented with a Russian Federation certificate of professional development and a certificate of participation in the Intensive.\n\n"
        "The knowledge and experience gained at the Intensive will help us further improve how our school is run, strengthen our teachers’ methodological work and build our school’s international reputation. Warm congratulations to our director on this achievement!",
        "Maktabimiz direktori Feruza Nizamatdinova O‘zbekiston Respublikasi ta’lim tashkilotlari rahbarlari va ularning o‘rinbosarlari uchun o‘tkazilgan Ta’lim intensivida ishtirok etib, malaka oshirish kursini muvaffaqiyatli tamomladi.\n\n"
        "Intensivni MDH ishtirokchi davlatlarining 2030-yilgacha bo‘lgan innovatsion hamkorlik Davlatlararo dasturi huzuridagi Ta’lim va akseleratsiya kompetensiyalar markazi tashkil etdi. Unga Rossotrudnichestvo, uning O‘zbekistondagi vakolatxonasi hamda Rossiya Federatsiyasining O‘zbekiston Respublikasidagi elchixonasi ko‘mak ko‘rsatdi.\n\n"
        "O‘qish ikki bosqichdan iborat bo‘ldi. 16–29-noyabr kunlari ishtirokchilar onlayn platformada nazariy darslarni o‘rgandi. 2–4-dekabr kunlari esa Toshkentdagi Gersen nomidagi Rossiya davlat pedagogika universiteti filialida amaliy seminarlar, guruh ishlari va yakuniy attestatsiya bo‘lib o‘tdi. Mashg‘ulotlarni Rossiya maktablarining tajribali direktorlari, o‘rinbosarlari va ta’lim ekspertlari olib bordi.\n\n"
        "Feruza Nizamatdinova «Rahbar maktabi: ta’lim tashkiloti rivojlanishini boshqarishning zamonaviy amaliyotlari» dasturi bo‘yicha 32 akademik soat hajmidagi o‘qishni tamomladi. 4-dekabr kuni unga Rossiya Federatsiyasining malaka oshirish to‘g‘risidagi guvohnomasi va intensiv ishtirokchisi sertifikati tantanali ravishda topshirildi.\n\n"
        "Intensivda olingan bilim va tajriba maktabimiz boshqaruvi sifatini yanada oshirishga, o‘qituvchilarning metodik ishini rivojlantirishga va maktabimizning xalqaro miqyosda tanilishiga xizmat qiladi. Direktorimizni ushbu yutuq bilan chin qalbdan tabriklaymiz!",
        "Директор нашей школы Феруза Низаматдинова приняла участие в Образовательном интенсиве для руководителей образовательных организаций Республики Узбекистан и их заместителей и успешно прошла курс повышения квалификации.\n\n"
        "Интенсив организовал Центр компетенций в сфере образования и акселерации Межгосударственной программы инновационного сотрудничества государств — участников СНГ на период до 2030 года при поддержке Россотрудничества, Представительства Россотрудничества в Республике Узбекистан и Посольства Российской Федерации в Республике Узбекистан.\n\n"
        "Обучение состояло из двух частей. С 16 по 29 ноября участники изучали теорию на онлайн-платформе. Со 2 по 4 декабря в Ташкентском филиале РГПУ им. А. И. Герцена прошли практические семинары, групповая работа и итоговая аттестация. Занятия вели опытные директора и заместители директоров российских школ и эксперты в сфере образования.\n\n"
        "Феруза Низаматдинова прошла обучение по программе «Школа руководителя: современные практики управления развитием образовательной организации» в объёме 32 академических часов. 4 декабря ей торжественно вручили удостоверение о повышении квалификации Российской Федерации и сертификат участника интенсива.\n\n"
        "Знания и опыт, полученные на интенсиве, помогут ещё больше повысить качество управления школой, развить методическую работу учителей и укрепить международное признание нашей школы. От всей души поздравляем нашего директора с этим достижением!")),
 dict(date="2026-12-07", tag="event", photo="news/2026-12-07-saplaniw/1.jpg",
  gallery=[f"news/2026-12-07-saplaniw/{k}" for k in range(1, 6)],
  link="teachers/jarilqasinov-aynazar/", link_t=("Muǵallim profili", "Teacher’s profile", "O‘qituvchi profili", "Профиль учителя"),
  title=("Mektep oqıwshıları azanǵı saplanıwǵa toplandı: Konstituciyanıń 34 jıllıǵı", "Morning assembly: 34 years of the Constitution of Uzbekistan", "Maktab o‘quvchilari ertalabki safga yig‘ildi: Konstitutsiyaning 34 yilligi", "Утренняя линейка: 34 года Конституции Узбекистана"),
  text=("Kegeyli rayonı qánigelestirilgen mektebinde Ózbekstan Respublikası Konstituciyasınıń qabıl etilgenliginiń 34 jıllıǵına baǵıshlanǵan oqıwshılardıń azanǵı saplanıw ilajı bolıp ótti.\n\n"
        "Ilaj Ózbekstan hám Qaraqalpaqstan Respublikalarınıń mámleketlik gimnleri menen baslandı. Mekteptiń tariyx-huqıq páni muǵallimi Aynazar Jarılqasınov kórgizbeli materiallar menen oqıwshılarǵa Konstituciya haqqında keń túsinik berdi.\n\n"
        "Saplanıwda ótken hápte dawamında erisilgen jetiskenlikler hám mektebimiz tabıslarına toqtaldı. Máselen, pánler olimpiadasınıń rayonlıq basqıshında jeńimpaz bolıp, Qaraqalpaqstan Respublikalıq basqıshında sıylı orın alǵan oqıwshılar óz aldına atap ótildi.\n\n"
        "Saplanıwdan soń klass basshıları oqıwshılarǵa «Keleshek saatları»n ótkerdi.",
        "Kegeyli District Specialized School held a morning assembly dedicated to the 34th anniversary of the adoption of the Constitution of the Republic of Uzbekistan.\n\n"
        "The assembly opened with the state anthems of Uzbekistan and Karakalpakstan. History and law teacher Aynazar Jarılqasınov used visual materials to give students a detailed explanation of the Constitution.\n\n"
        "The assembly also looked back at the past week’s achievements and the school’s successes. Students who won the district stage of the subject olympiads and then took prize places at the Karakalpakstan republican stage received special recognition.\n\n"
        "After the assembly, class teachers held “Future Hour” lessons with their classes.",
        "Kegeyli tumani ixtisoslashtirilgan maktabida O‘zbekiston Respublikasi Konstitutsiyasi qabul qilinganining 34 yilligiga bag‘ishlangan o‘quvchilarning ertalabki saf tadbiri bo‘lib o‘tdi.\n\n"
        "Tadbir O‘zbekiston va Qoraqalpog‘iston Respublikalarining davlat madhiyalari bilan boshlandi. Maktabning tarix-huquq fani o‘qituvchisi Aynazar Jarilqasinov ko‘rgazmali materiallar yordamida o‘quvchilarga Konstitutsiya haqida keng tushuncha berdi.\n\n"
        "Safda o‘tgan hafta davomida erishilgan yutuqlar va maktabimiz muvaffaqiyatlari haqida so‘z bordi. Xususan, fan olimpiadasining tuman bosqichida g‘olib bo‘lib, Qoraqalpog‘iston Respublikasi bosqichida sovrinli o‘rin olgan o‘quvchilar alohida e’tirof etildi.\n\n"
        "Safdan so‘ng sinf rahbarlari o‘quvchilarga «Kelajak soatlari»ni o‘tkazdi.",
        "В Кегейлийской районной специализированной школе прошла утренняя линейка, посвящённая 34-летию принятия Конституции Республики Узбекистан.\n\n"
        "Линейка открылась государственными гимнами Узбекистана и Каракалпакстана. Учитель истории и права Айназар Жарылкасынов с помощью наглядных материалов подробно рассказал ученикам о Конституции.\n\n"
        "На линейке также подвели итоги прошедшей недели и рассказали об успехах школы. Особо отметили учеников, которые победили на районном этапе предметных олимпиад и заняли призовые места на республиканском этапе в Каракалпакстане.\n\n"
        "После линейки классные руководители провели с учениками «Уроки будущего».")),
 dict(date="2026-12-04", tag="announce", photo="news/hungary-embassy-meeting-2026.jpg", html=__import__("hungary").news_block,
  link="abroad/hungary/", link_t=("Stipendium Hungaricum qollanbası", "Stipendium Hungaricum guide", "Stipendium Hungaricum qo‘llanmasi", "Гид по Stipendium Hungaricum"),
  link2="news/2026-12-10-the-ambassador-of-hungary-told-our/", link2_t=("Ushırasıwda aytılǵanlar", "What was said at the meeting", "Uchrashuvda aytilganlar", "Что сказали на встрече"),
  title=("Vengriya Elshisi mektebimiz oqıwshıları menen onlayn ushırasadı", "The Ambassador of Hungary will hold an online meeting with our students", "Vengriya elchisi maktabimiz o‘quvchilari bilan onlayn uchrashadi", "Посол Венгрии проведёт онлайн-встречу с нашими учениками"),
  text=("Quwanıshlı xabar! Oqıwshılarımızdıń Vengriya húkimetiniń Stipendium Hungaricum grantına qızıǵıwshılıǵın esapqa alıp, mektep másláhátshisi Álimbek Jumamuratov Vengriyanıń Tashkenttegi Elshixanasına xat jazdı. Elshixana juwap qaytardı: Elshi Jójef Rója oqıwshılarımız benen onlayn ushırasıw ótkeriwge quwanıshı menen razı.\n\n"
        "Elshixana ushırasıw waqtın tastıyıqladı: ol 10-dekabr kúni saat 14:00–15:00 de (Tashkent waqtı) bolıp ótedi. Ushırasıw mektebimizdiń 2-qabatındaǵı konferenc-zalda shólkemlestiriledi — onı mektep másláhátshisi Álimbek Jumamuratov ótkeredi. Barlıq klass oqıwshıları hám sırttan kelgen miymanlar shaqırıladı — miymanlar saytımızda jazılıwı kerek. Sol kúni saat 13:30 ǵa shekem zalǵa keliń. Klass basshıları oqıwshılardıń qatnasıwın qadaǵalaydı hám olardıń waqtında keliwin támiyinleydi.\n\n"
        "Elshixana atap ótkenindey, Elshi Vengriyadaǵı studentlik turmısı, bul eldiń nege oqıw ushın jaqsı ekeni haqqında aytıp beredi hám ulıwma sorawlarǵa juwap beredi. Belgili bir universitettiń baǵdarlaması haqqındaǵı anıq sorawlardı bolsa universitettiń ózine beriw kerek.\n\n"
        "Elshixana grant boyınsha tańlaw qalay ótetuǵının da qısqasha túsindirip berdi — tómende kóriń. Ushırasıwǵa deyin sorawlarıńızdı tayarlap qoyıń: buǵan arnalǵan qural hám tolıq qollanba saytımızda bar.",
        "Good news! Our students have been showing real interest in the Hungarian Government's Stipendium Hungaricum scholarship, so our college counsellor Alimbek Jumamuratov wrote to the Embassy of Hungary in Tashkent. The embassy replied that Ambassador József Rózsa will gladly hold an online session with our students.\n\n"
        "Update: the embassy has confirmed the date. The meeting will take place on 10 December, from 14:00 to 15:00 Tashkent time, in our school’s conference hall on the 2nd floor, organised by our college counsellor Alimbek Jumamuratov. Students from every class are welcome, and so are guests from outside the school, who can sign up on our website. Everyone should be in the hall by 13:30 that day. Class teachers will take attendance and make sure their students arrive on time.\n\n"
        "As the embassy pointed out, the Ambassador is the right person to talk about student life in Hungary and why it is a good country to study in, and to answer general questions. Detailed questions about a particular university's programme should go to that university directly.\n\n"
        "The embassy also gave a short overview of how selection works; you can see it below. Prepare your questions before the meeting: our website has a question builder and a full guide to help you.",
        "Quvonchli xabar! O‘quvchilarimizning Vengriya hukumatining Stipendium Hungaricum grantiga qiziqishini hisobga olib, maktabimiz karyera maslahatchisi Alimbek Jumamuratov Vengriyaning Toshkentdagi elchixonasiga xat yozdi. Elchixona javob qaytardi: elchi Jojef Roja o‘quvchilarimiz bilan onlayn uchrashuv o‘tkazishga mamnuniyat bilan rozi.\n\n"
        "Elchixona uchrashuv vaqtini tasdiqladi: u 10-dekabr kuni soat 14:00–15:00 da (Toshkent vaqti) bo‘lib o‘tadi. Uchrashuv maktabimizning 2-qavatidagi konferens-zalda tashkil etiladi — uni maktab karyera maslahatchisi Alimbek Jumamuratov o‘tkazadi. Barcha sinf o‘quvchilari va tashqaridan kelgan mehmonlar taklif etiladi — mehmonlar saytimizda ro‘yxatdan o‘tishi kerak. O‘sha kuni soat 13:30 gacha zalga keling. Sinf rahbarlari o‘quvchilarning qatnashishini nazorat qiladi va ularning o‘z vaqtida kelishini ta’minlaydi.\n\n"
        "Elchixona ta’kidlaganidek, elchi Vengriyadagi talabalik hayoti, bu davlat nega o‘qish uchun yaxshi ekani haqida gapirib beradi va umumiy savollarga javob beradi. Muayyan universitet dasturi bo‘yicha aniq savollarni esa universitetning o‘ziga berish kerak.\n\n"
        "Elchixona grant bo‘yicha tanlov qanday o‘tishini ham qisqacha tushuntirib berdi — quyida ko‘ring. Uchrashuvgacha savollaringizni tayyorlab qo‘ying: buning uchun saytimizda vosita va to‘liq qo‘llanma bor.",
        "Хорошая новость! Учитывая интерес наших учеников к стипендии правительства Венгрии Stipendium Hungaricum, карьерный консультант школы Алимбек Жумамуратов написал в Посольство Венгрии в Ташкенте. Посольство ответило: посол Йожеф Рожа с радостью проведёт онлайн-встречу с нашими учениками.\n\n"
        "Посольство подтвердило время: встреча состоится 10 декабря с 14:00 до 15:00 по ташкентскому времени в конференц-зале нашей школы на 2-м этаже. Её организует карьерный консультант школы Алимбек Жумамуратов. Приглашаются ученики всех классов, а также гости извне — им нужно записаться на нашем сайте. В этот день нужно прийти в зал к 13:30. Классные руководители отмечают присутствие и следят, чтобы ученики пришли вовремя.\n\n"
        "Как отметило посольство, посол расскажет о студенческой жизни в Венгрии, о том, почему это хорошая страна для учёбы, и ответит на общие вопросы. Конкретные вопросы о программе определённого университета нужно задавать самому университету.\n\n"
        "Посольство также кратко объяснило, как проходит отбор, — смотрите ниже. Подготовьте вопросы заранее: на нашем сайте есть конструктор вопросов и полный гид.")),
 dict(date="2026-12-01", tag="event", photo="news/ana-tili-kuni-2026.jpg", card=("Mektebimizde Qaraqalpaq tili kúni bayramlandı", "Karakalpak State Language Day at our school", "Maktabimizda Qoraqalpoq tili kuni nishonlandi", "В школе отметили День каракалпакского языка"), video="FGw_iNVDOvU", short=True,
  gallery=[f"news/2026-12-01-ana-tili/{k}" for k in range(1, 10)],
  link="teachers/qarlibaeva-gulshaxra/", link_t=("Muǵallim profili", "Teacher’s profile", "O‘qituvchi profili", "Профиль учителя"),
  link2="news/2026-11-28-professional-development-day-the-possibilities-of/", link2_t=("28-noyabr seminarı", "Seminar of 28 November", "28-noyabr seminari", "Семинар 28 ноября"),
  title=("«Til — bir dárya, kewil — onıń saǵası»: Qaraqalpaq tiline mámleketlik til biyligi berilgen kún", "“Language is a river, the heart its source”: Karakalpak State Language Day", "«Til — bir daryo, ko‘ngil — uning sohili»: Qoraqalpoq tiliga davlat tili maqomi berilgan kun", "«Язык — река, а сердце — её исток»: День предоставления каракалпакскому языку статуса государственного"),
  text=("1-dekabr — qıs máwsiminiń birinshi kúni. Hawa suwıtıp baslaǵanı menen kewillerimizde jıllı sezimler bar, sebebi bul kúni Qaraqalpaq tiline mámleketlik til biyligi berilgen sáne (1989-jıl) elimiz boylap keń túrde bayramlanadı. Bıyıl bul tariyxıy waqıyaǵa 37 jıl.\n\n"
        "Bayram sánesi Kegeyli rayonı qánigelestirilgen mektebinde de keń túrde belgilep ótildi. Ilajdı ana tili hám ádebiyatı pán muǵallimi Gúlshexra Qarlıbaeva shólkemlestirdi. Shıǵıp sóylegenler ana tilimizdiń bay tariyxı hám ózine tán ózgeshelikleri haqqında aytıp ótti, mekteptiń talantlı oqıwshıları tayarlaǵan saxna kórinisleri hám milliy biyler miymanlarǵa joqarı keypiyat baǵıshladı. Belsendi qatnasqan oqıwshılar Maqtaw jarlıqları menen sıylıqlandı.\n\n"
        "«Ana tili — milletimizdiń aynası, keleshegimizdiń tayanıshı, xalqımızdıń ruwxıy kúshi. Ásirler dawamında ata-babalarımızdan miyras bolıp kiyatırǵan ana tilimizdi keleshek áwladlarǵa jetkerip, onı texnologiyalar tili menen baylanıstırıp, tilimiz múmkinshiliklerinen tolıq paydalanıwımız zárúr», — dedi Gúlshexra Qarlıbaeva.\n\n"
        "Bayramıń qutlı-múbárek bolsın, ana tilim! Ana tilimiz mángi jasasın!",
        "1 December is the first day of winter. The weather is turning cold, but our hearts are warm: on this day the whole country celebrates the anniversary of the Karakalpak language being given state language status in 1989. This year marks 37 years since that historic event.\n\n"
        "Our school marked the day with a celebration organised by Gulshexra Qarlıbaeva, our teacher of native language and literature. Speakers talked about the rich history of our language and what makes it unique, and our talented students performed stage scenes and national dances that delighted the guests. The most active students received certificates of commendation.\n\n"
        "“Our native language is the mirror of our nation, the foundation of our future and the spiritual strength of our people. We must pass on the language our ancestors left us to future generations, connect it with the language of technology and use all of its possibilities,” said Gulshexra Qarlıbaeva.\n\n"
        "Happy holiday to our native language — may it live forever!",
        "1-dekabr — qishning birinchi kuni. Havo sovib borayotgan bo‘lsa-da, ko‘nglimizda iliq tuyg‘ular bor, chunki bu kuni qoraqalpoq tiliga davlat tili maqomi berilgan sana (1989-yil) butun mamlakat bo‘ylab keng nishonlanadi. Bu yil ushbu tarixiy voqeaga 37 yil to‘ldi.\n\n"
        "Bayram sanasi Kegeyli tumani ixtisoslashtirilgan maktabida ham keng nishonlandi. Tadbirni ona tili va adabiyoti fani o‘qituvchisi Gulshexra Qarlıbaeva tashkil etdi. Nutq so‘zlaganlar ona tilimizning boy tarixi va o‘ziga xos jihatlari haqida gapirdi, maktabning iqtidorli o‘quvchilari tayyorlagan sahna ko‘rinishlari va milliy raqslar mehmonlarga yuqori kayfiyat ulashdi. Faol ishtirok etgan o‘quvchilar Maqtov yorliqlari bilan taqdirlandi.\n\n"
        "«Ona tili — millatimizning ko‘zgusi, kelajagimiz tayanchi, xalqimizning ma’naviy kuchi. Asrlar davomida ota-bobolarimizdan meros bo‘lib kelayotgan ona tilimizni kelajak avlodlarga yetkazib, uni texnologiyalar tili bilan bog‘lab, tilimiz imkoniyatlaridan to‘liq foydalanishimiz zarur», — dedi Gulshexra Qarlıbaeva.\n\n"
        "Bayraming qutlug‘ bo‘lsin, ona tilim! Ona tilimiz abadiy yashasin!",
        "1 декабря — первый день зимы. Погода становится холоднее, но на душе тепло: в этот день по всей стране отмечают дату предоставления каракалпакскому языку статуса государственного (1989 год). В этом году этому историческому событию исполнилось 37 лет.\n\n"
        "В нашей школе праздник отметили торжественным мероприятием, которое организовала учитель родного языка и литературы Гульшехра Карлыбаева. Выступавшие рассказали о богатой истории родного языка и его особенностях, а сценки и национальные танцы наших талантливых учеников подарили гостям прекрасное настроение. Самые активные ученики получили похвальные грамоты.\n\n"
        "«Родной язык — зеркало нашего народа, опора нашего будущего и его духовная сила. Мы должны передать язык, доставшийся нам от предков, будущим поколениям, связать его с языком технологий и полностью использовать его возможности», — сказала Гульшехра Карлыбаева.\n\n"
        "С праздником, родной язык! Пусть он живёт вечно!")),
 dict(date="2026-12-04", tag="result", photo="news/nietbaeva-natcert-photo-2026.jpg", card=("Gulnura Nietbaeva qaraqalpaq tilinen B+ sertifikat aldı", "Gulnura Nietbaeva earns a B+ national certificate in Karakalpak", "Gulnura Nietbaeva qoraqalpoq tilidan B+ sertifikat oldi", "Гульнура Ниетбаева — сертификат B+ по каракалпакскому языку"), link="classes/9-b/nietbaeva-gulnura/",
  link_t=("Oqıwshı profili", "Student profile", "O‘quvchi profili", "Профиль ученика"),
  html=lambda i, href, up: _natcert_block(i, href, up),
  title=("Gulnura Nietbaeva 9-klassta qaraqalpaq tilinen B+ milliy sertifikatın aldı", "Gulnura Nietbaeva earns a B+ national certificate in Karakalpak in Grade 9", "Gulnura Nietbaeva 9-sinfda qoraqalpoq tilidan B+ milliy sertifikat oldi", "Гульнура Ниетбаева получила национальный сертификат B+ по каракалпакскому языку в 9 классе"),
  text=("Mektebimizdiń 9-«B» klass oqıwshısı Gulnura Nietbaeva qaraqalpaq tili hám ádebiyatı páninen milliy sertifikat imtixanın tapsırıp, B+ dárejesindegi sertifikatqa iye boldı. Ol ulıwma 60,45 ball (93%) toplaǵan: test sınawınan 51,89, jazba jumıstan 69 ball.\n\n"
        "9-klass oqıwshısınıń bunday joqarı nátiyje kórsetiwi — úlken jetiskenlik. Gulnuranı qutlıqlaymız hám aldaǵı oqıwlarında jańa tabıslar tileymiz!",
        "Gulnura Nietbaeva, a Grade 9-B student at our school, has earned a national certificate at level B+ in Karakalpak language and literature. She scored 60.45 points in total (93%): 51.89 in the test and 69 in the written work.\n\n"
        "Reaching this level while still in Grade 9 is a strong result. Congratulations, Gulnura, and we wish you many more successes in your studies!",
        "Maktabimizning 9-«B» sinf o‘quvchisi Gulnura Nietbaeva qoraqalpoq tili va adabiyoti fanidan milliy sertifikat imtihonini topshirib, B+ darajadagi sertifikatga ega bo‘ldi. U jami 60,45 ball (93%) to‘pladi: test sinovidan 51,89, yozma ishdan 69 ball.\n\n"
        "9-sinf o‘quvchisining bunday yuqori natija ko‘rsatishi — katta yutuq. Gulnurani tabriklaymiz va kelgusi o‘qishlarida yangi muvaffaqiyatlar tilaymiz!",
        "Ученица 9 «Б» класса нашей школы Гульнура Ниетбаева получила национальный сертификат уровня B+ по каракалпакскому языку и литературе. Она набрала 60,45 балла (93%): 51,89 за тест и 69 за письменную работу.\n\n"
        "Такой результат уже в 9 классе — большое достижение. Поздравляем Гульнуру и желаем ей новых успехов в учёбе!")),
 dict(date="2026-12-03", tag="result", photo="news/razatdinov-history-olympiad-2026.jpg", card=("Sultanbek Razatdinov tariyx olimpiadasında 3-orındı iyeledi", "Sultanbek Razatdinov wins 3rd place in the History Olympiad", "Sultanbek Razatdinov tarix olimpiadasida 3-o‘rinni egalladi", "Султанбек Разатдинов — 3-е место на олимпиаде по истории"), link="classes/10-b/razatdinov-sultanbek/",
  link_t=("Oqıwshı profili", "Student profile", "O‘quvchi profili", "Профиль ученика"),
  link2="teachers/jarilqasinov-aynazar/", link2_t=("Muǵalliminiń profili", "Teacher’s profile", "Ustozining profili", "Профиль учителя"),
  title=("Sultanbek Razatdinov tariyx páninen olimpiadanıń Qaraqalpaqstan basqıshında 3-orındı iyeledi", "Sultanbek Razatdinov wins 3rd place at the Karakalpakstan stage of the History Olympiad", "Sultanbek Razatdinov tarix fanidan olimpiadaning Qoraqalpog‘iston bosqichida 3-o‘rinni egalladi", "Султанбек Разатдинов занял 3-е место на этапе Каракалпакстана олимпиады по истории"),
  text=("Quwanıshlı xabar! Kegeyli rayonı qánigelestirilgen mektebiniń 10-«B» klass oqıwshısı Sultanbek Razatdinov Bilimlendiriw hám ilim-pán ministrligine qaraslı ulıwma bilim beriw mektepleriniń 9, 10, 11-klass oqıwshıları arasında ótkerilgen «Tiykarǵı pán olimpiadası»nıń Qaraqalpaqstan Respublikalıq basqıshında tariyx páninen qatnasıp, 96,6 ball toplap 3-orındı qolǵa kirgizdi.\n\n"
        "Sultanbektiń ustazı — tariyx muǵallimi Aynazar Jarılqasınov. Bul jetiskenlik oqıwshınıń tınımsız miyneti, muǵalliminiń bilimi hám qollap-quwatlawı hám ata-analarınıń isenimi nátiyjesi.\n\n"
        "Mektebimiz jámááti atınan Sultanbekke hám ustazı Aynazar Jarılqasınovqa áwmet hám aldaǵı oqıwlarda, tańlawlarda tasqın tabıslar tileymiz!",
        "Great news! Sultanbek Razatdinov, a Grade 10-B student at Kegeyli District Specialized School, has won 3rd place in History at the Republic of Karakalpakstan stage of the Core Subject Olympiad, held for students in grades 9, 10 and 11 of general secondary schools under the Ministry of Education and Science. He scored 96.6 points.\n\n"
        "Sultanbek’s teacher is our History teacher Aynazar Jarilqasinov. This result reflects the student’s hard work, his teacher’s knowledge and support, and his parents’ trust.\n\n"
        "On behalf of our whole school, we congratulate Sultanbek and his teacher Aynazar Jarilqasinov and wish them every success in their studies and future competitions!",
        "Quvonchli xabar! Kegeyli tumani ixtisoslashtirilgan maktabining 10-«B» sinf o‘quvchisi Sultanbek Razatdinov Ta’lim va fan vazirligiga qarashli umumta’lim maktablarining 9, 10, 11-sinf o‘quvchilari o‘rtasida o‘tkazilgan «Asosiy fan olimpiadasi»ning Qoraqalpog‘iston Respublikasi bosqichida tarix fanidan qatnashib, 96,6 ball to‘plab 3-o‘rinni qo‘lga kiritdi.\n\n"
        "Sultanbekning ustozi — tarix o‘qituvchisi Aynazar Jarilqasinov. Bu yutuq o‘quvchining tinimsiz mehnati, ustozining bilimi va qo‘llab-quvvatlashi hamda ota-onasining ishonchi samarasidir.\n\n"
        "Maktabimiz jamoasi nomidan Sultanbek va ustozi Aynazar Jarilqasinovga omad hamda kelgusi o‘qishlarida va tanlovlarda ulkan muvaffaqiyatlar tilaymiz!",
        "Радостная новость! Ученик 10 «Б» класса Кегейлийской районной специализированной школы Султанбек Разатдинов занял 3-е место по истории на этапе Республики Каракалпакстан «Олимпиады по основным предметам» среди учеников 9, 10 и 11 классов общеобразовательных школ Министерства образования и науки, набрав 96,6 балла.\n\n"
        "Учитель Султанбека — учитель истории Айназар Жарылкасынов. Этот результат — плод упорного труда ученика, знаний и поддержки учителя и доверия родителей.\n\n"
        "От имени всего коллектива школы поздравляем Султанбека и его учителя Айназара Жарылкасынова и желаем им успехов в учёбе и будущих конкурсах!")),
 dict(date="2026-11-28", tag="result", photo="news/begalieva-attestation-2026.jpg", link="teachers/begalieva-jarqin/",
  link_t=("Muǵallim profili", "Teacher profile", "O‘qituvchi profili", "Профиль учителя"),
  title=("Jarqin Begalieva attestaciyadan 98 ball toplap, rekord qoydı", "Jarqin Begalieva sets a record with 98 points at attestation", "Jarqin Begalieva attestatsiyadan 98 ball to‘plab, rekord o‘rnatdi", "Жаркин Бегалиева установила рекорд, набрав 98 баллов на аттестации"),
  text=("Mektebimizdiń qaraqalpaq tili hám ádebiyatı muǵallimi Jarqin Begalieva 28-noyabr kúni attestaciyadan 98 ball toplap, rekord nátiyje kórsetti. Jarqin Begalieva Qaraqalpaq mámleketlik universitetin tamamlaǵan, 2016-jıldan berli muǵallim bolıp isleydi. Qaraqalpaq tili boyınsha milliy A sertifikatına iye, eki xalıqaralıq ilimiy-ámeliy konferenciya toplamında maqalaları jarıq kórgen. Jarqin Begalievanı bul joqarı nátiyje menen qutlıqlaymız hám jańa tabıslar tileymiz! Oń bolsın! 🌺",
        "Our Karakalpak language and literature teacher Jarqin Begalieva set a record at her attestation on 28 November, scoring 98 points. Jarqin graduated from Karakalpak State University and has been teaching since 2016. She holds a national A certificate in Karakalpak and has published articles in the proceedings of two international research conferences. Congratulations, Jarqin, on this outstanding result — we wish you many more successes! 🌺",
        "Maktabimizning qoraqalpoq tili va adabiyoti o‘qituvchisi Jarqin Begalieva 28-noyabr kuni attestatsiyadan 98 ball to‘plab, rekord natija ko‘rsatdi. Jarqin Begalieva Qoraqalpoq davlat universitetini tamomlagan, 2016-yildan buyon o‘qituvchi bo‘lib ishlaydi. Qoraqalpoq tili bo‘yicha milliy A sertifikatiga ega, ikki xalqaro ilmiy-amaliy konferensiya to‘plamida maqolalari chop etilgan. Jarqin Begalievani ushbu yuksak natija bilan tabriklaymiz va yangi muvaffaqiyatlar tilaymiz! 🌺",
        "Учитель каракалпакского языка и литературы нашей школы Жаркин Бегалиева 28 ноября прошла аттестацию с рекордным результатом — 98 баллов. Жаркин окончила Каракалпакский государственный университет и работает учителем с 2016 года. Она имеет национальный сертификат уровня A по каракалпакскому языку, её статьи опубликованы в сборниках двух международных научно-практических конференций. Поздравляем Жаркин Бегалиеву с этим высоким результатом и желаем новых успехов! 🌺")),
 dict(date="2026-12-03", tag="result", photo="news/jalgasova-attestation-2026.jpg", link="teachers/jalgasova-orkenay/",
  link_t=("Muǵallim profili", "Teacher profile", "O‘qituvchi profili", "Профиль учителя"),
  title=("Orkenay Jalǵasova attestaciyadan 82 ball toplap, 1-kategoriyaǵa ótti", "Orkenay Jalǵasova earns the first qualification category with 82 points", "Orkenay Jalǵasova attestatsiyadan 82 ball to‘plab, 1-toifaga o‘tdi", "Оркенай Жалгасова получила первую категорию, набрав 82 балла"),
  text=("Mektebimizdiń inglis tili muǵallimi Orkenay Jalǵasova 3-dekabr kúni attestaciyadan tabıslı ótip, 82 ball toplap, birinshi kvalifikaciya kategoriyasına iye boldı. Orkenay Jalǵasova Nókis mámleketlik pedagogikalıq institutın tamamlaǵan, Slovakiyadaǵı Pavol Jozef Šafárik universitetinde almasıw baǵdarlaması boyınsha hám Italiyadaǵı Bolonya universitetiniń magistraturasında oqıǵan. IELTS 6.5 hám milliy C1 sertifikatlarına iye, mektepte SAT klubın basqaradı. Orkenay Jalǵasovanı bul jetiskenlik penen qutlıqlaymız hám jańa tabıslar tileymiz!",
        "Our English teacher Orkenay Jalǵasova passed her attestation today, 3 December, with 82 points and was awarded the first qualification category. Orkenay graduated from Nukus State Pedagogical Institute, studied on an exchange semester at Pavol Jozef Šafárik University in Slovakia and did her master’s studies at the University of Bologna in Italy. She holds IELTS 6.5 and a national C1 certificate, and leads the school’s SAT club. Congratulations, Orkenay, and we wish you many more successes!",
        "Maktabimizning ingliz tili o‘qituvchisi Orkenay Jalǵasova 3-dekabr kuni attestatsiyadan muvaffaqiyatli o‘tib, 82 ball to‘pladi va birinchi malaka toifasiga ega bo‘ldi. Orkenay Jalǵasova Nukus davlat pedagogika institutini tamomlagan, Slovakiyadagi Pavol Jozef Šafárik universitetida almashinuv dasturi bo‘yicha va Italiyadagi Boloniya universiteti magistraturasida o‘qigan. IELTS 6.5 va milliy C1 sertifikatlariga ega, maktabda SAT klubiga rahbarlik qiladi. Orkenay Jalǵasovani ushbu yutuq bilan tabriklaymiz va yangi muvaffaqiyatlar tilaymiz!",
        "Учитель английского языка нашей школы Оркенай Жалгасова 3 декабря успешно прошла аттестацию, набрав 82 балла, и получила первую квалификационную категорию. Оркенай окончила Нукусский государственный педагогический институт, училась по программе обмена в Университете Павла Йозефа Шафарика (Словакия) и в магистратуре Болонского университета (Италия). У неё IELTS 6.5 и национальный сертификат C1, она руководит школьным SAT-клубом. Поздравляем Оркенай и желаем новых успехов!")),
 dict(date="2026-12-02", tag="project", photo="news/certificates-online-2026.jpg", link="verify/",
  link_t=("Sertifikattı tekseriw", "Verify a certificate", "Sertifikatni tekshirish", "Проверить сертификат"),
  title=("Mektep sertifikatları endi onlayn beriledi hám tekseriledi", "School certificates are now issued and verified online", "Maktab sertifikatlari endi onlayn beriladi va tekshiriladi", "Сертификаты школы теперь выдаются и проверяются онлайн"),
  text=("Mektebimiz sertifikat, maqtaw qaǵazı hám diplomlardı beriwdiń jańa sanlı tártibin iske qostı. Endi hár bir sertifikat mekteptiń rásmiy reestrine jazıladı hám onıń haqıyqıy ekenin hár kim bir neshe sekundta tekserip kóre aladı.\n\n"
        "<b>Sertifikat qalay tayarlanadı.</b> Muǵallimler hám administraciya sertifikattı mektep saytındaǵı «Sertifikat beriw» betinde (tek xızmetkerler ushın) tayarlaydı. Oqıwshını klass diziminen tańlaydı yamasa pútkil klass dizimin bir ret qoyadı, sertifikat túrin (jetiskenlik, qatnasıw, test nátiyjesi, olimpiada, universitetke kiriw, liderlik) hám sebebin jazadı. 5 dizayn bar: klassik, zamanagóy, «altın sıylıq», universitet hám vertikal. Sertifikat qaraqalpaq, inglis, ózbek yamasa rus tilinde shıǵadı.\n\n"
        "<b>Hár bir sertifikattıń qorǵawı bar.</b> Oǵan bólek nomer (mısalı, KQM-2026-0004), 4 belgili tekseriw kodı hám QR kod beriledi. Sertifikat A4 qaǵazǵa basıp shıǵarıladı, mektep direktorı qol qoyıp, móhir basadı. Sonnan keyin ǵana ol reestrde «haqıyqıy» dep tastıyıqlanadı. Nomerler qaytalanbaydı; qátelik tabılsa, sertifikat biykarlanadı hám saytta «haqıyqıy emes» dep kórsetiledi.\n\n"
        "<b>Qalay tekseriw kerek.</b> Telefon kamerası menen sertifikattaǵı QR kodtı skanerlań yamasa kegeyliqm.uz/verify betine nomer menen kodtı kirgiziń. Bette tek ashıq maǵlıwmatlar shıǵadı: nomeri, iyesiniń atı, túri, sebebi hám sánesi. Bul ata-analarǵa, universitetlerge, tańlaw shólkemlestiriwshilerine hám jumıs beriwshilerge sertifikattıń jasalma emes ekenine isenim beredi.",
        "Our school has launched a new digital way to issue certificates, awards and diplomas. Every certificate is now recorded in the school’s official register, and anyone can check in a few seconds that it is genuine.\n\n"
        "<b>How certificates are made.</b> Teachers and the administration prepare certificates on the “Issue certificates” page of the school website (staff only). They pick a student from the class list, or paste a whole class at once, choose the type (achievement, participation, test result, olympiad, university admission or leadership) and write the reason. There are 5 designs: classic, modern, gold award, university and portrait. Certificates can be issued in Karakalpak, English, Uzbek or Russian.\n\n"
        "<b>Every certificate is protected.</b> Each one gets its own number (for example KQM-2026-0004), a 4-character check code and a QR code. It is printed on A4 paper, then signed and stamped by the school director. Only then is it confirmed as “valid” in the register. Numbers are never reused, and if a mistake is found the certificate is revoked and shown online as not valid.\n\n"
        "<b>How to check one.</b> Scan the QR code on the certificate with a phone camera, or type the number and check code at kegeyliqm.uz/verify. The page shows only public details: the number, the holder’s name, the type, the reason and the date. This gives parents, universities, competition organisers and employers confidence that a certificate from our school is real.",
        "Maktabimiz sertifikat, maqtov yorlig‘i va diplomlarni berishning yangi raqamli tartibini ishga tushirdi. Endi har bir sertifikat maktabning rasmiy reyestriga yoziladi va uning haqiqiyligini har kim bir necha soniyada tekshira oladi.\n\n"
        "<b>Sertifikat qanday tayyorlanadi.</b> O‘qituvchilar va ma’muriyat sertifikatni maktab saytidagi «Sertifikat berish» sahifasida (faqat xodimlar uchun) tayyorlaydi. O‘quvchini sinf ro‘yxatidan tanlaydi yoki butun sinf ro‘yxatini bir yo‘la qo‘yadi, sertifikat turini (yutuq, ishtirok, test natijasi, olimpiada, universitetga kirish, yetakchilik) va sababini yozadi. 5 ta dizayn bor: klassik, zamonaviy, «oltin mukofot», universitet va vertikal. Sertifikat qoraqalpoq, ingliz, o‘zbek yoki rus tilida chiqadi.\n\n"
        "<b>Har bir sertifikat himoyalangan.</b> Unga alohida raqam (masalan, KQM-2026-0004), 4 belgili tekshirish kodi va QR kod beriladi. Sertifikat A4 qog‘ozga chop etiladi, maktab direktori imzo qo‘yib, muhr bosadi. Shundan keyingina u reyestrda «haqiqiy» deb tasdiqlanadi. Raqamlar takrorlanmaydi; xato topilsa, sertifikat bekor qilinadi va saytda «haqiqiy emas» deb ko‘rsatiladi.\n\n"
        "<b>Qanday tekshirish mumkin.</b> Telefon kamerasi bilan sertifikatdagi QR kodni skanerlang yoki kegeyliqm.uz/verify sahifasiga raqam va kodni kiriting. Sahifada faqat ochiq ma’lumotlar chiqadi: raqami, egasining ismi, turi, sababi va sanasi. Bu ota-onalar, universitetlar, tanlov tashkilotchilari va ish beruvchilarga sertifikat soxta emasligiga ishonch beradi.",
        "Наша школа запустила новый цифровой порядок выдачи сертификатов, грамот и дипломов. Теперь каждый сертификат заносится в официальный реестр школы, и любой может за несколько секунд проверить его подлинность.\n\n"
        "<b>Как оформляется сертификат.</b> Учителя и администрация оформляют сертификаты на странице «Выдача сертификатов» школьного сайта (только для сотрудников). Они выбирают ученика из списка класса или вставляют весь класс сразу, указывают вид (достижение, участие, результат теста, олимпиада, поступление в университет, лидерство) и причину. Есть 5 дизайнов: классический, современный, «золотая награда», университетский и вертикальный. Сертификат выдаётся на каракалпакском, английском, узбекском или русском языке.\n\n"
        "<b>Каждый сертификат защищён.</b> Он получает собственный номер (например, KQM-2026-0004), 4-символьный код проверки и QR-код. Сертификат печатается на бумаге A4, директор школы ставит подпись и печать. Только после этого он подтверждается в реестре как «действительный». Номера не повторяются; если найдена ошибка, сертификат аннулируется и на сайте показывается как недействительный.\n\n"
        "<b>Как проверить.</b> Отсканируйте QR-код на сертификате камерой телефона или введите номер и код на странице kegeyliqm.uz/verify. Там показываются только открытые данные: номер, имя владельца, вид, причина и дата. Это даёт родителям, университетам, организаторам конкурсов и работодателям уверенность, что сертификат нашей школы настоящий.")),
 dict(date="2026-11-28", tag="result", photo="news/the-counsellor-2025-26.jpg", link="counseling/",
  link_t=("Universitetke kiriw boyınsha másláhát", "College counselling", "Universitetga kirish bo‘yicha maslahat", "Консультирование по поступлению"),
  title=("Mektebimiz — «THE Accredited Counsellor 2025–26» statusında", "Our school employs a THE Accredited Counsellor 2025–26", "Maktabimiz — «THE Accredited Counsellor 2025–26» maqomida", "В нашей школе работает аккредитованный консультант THE 2025–26"),
  text=("Mektep másláhátshimiz Alimbek Jumamuratov Times Higher Education (THE) tárepinen «THE Accredited Counsellor 2025–26» sertifikatı menen sıylıqlandı. Mektebimiz de «THE Accredited Counsellor jumıs isleytuǵın mektep» sertifikatın aldı. Programmanı THE hám Common Purpose shólkemlestiredi. Bul — oqıwshılarımızǵa shet el hám Ózbekstan universitetlerine kiriw boyınsha xalıqaralıq standartlarǵa sáykes másláhát beriletuǵınınıń tastıyıǵı.",
        "Our school counselor Alimbek Jumamuratov has been certified as a THE Accredited Counsellor 2025–26 by Times Higher Education (THE). Our school has also received a certificate confirming that it employs a THE Accredited Counsellor. The programme is run by THE together with Common Purpose. It confirms that our students receive university admissions guidance — for study in Uzbekistan and abroad — that meets international standards.",
        "Maktab maslahatchimiz Alimbek Jumamuratov Times Higher Education (THE) tomonidan «THE Accredited Counsellor 2025–26» sertifikati bilan taqdirlandi. Maktabimiz ham «THE Accredited Counsellor ishlaydigan maktab» sertifikatini oldi. Dasturni THE va Common Purpose tashkil etadi. Bu — o‘quvchilarimizga xorijiy va O‘zbekiston universitetlariga kirish bo‘yicha xalqaro standartlarga mos maslahat berilayotganining tasdig‘i.",
        "Школьный консультант Алимбек Жумамуратов получил сертификат «THE Accredited Counsellor 2025–26» от Times Higher Education (THE). Школа также получила сертификат о том, что в ней работает аккредитованный консультант THE. Программу проводят THE и Common Purpose. Это подтверждает, что наши ученики получают консультации по поступлению в вузы Узбекистана и зарубежья в соответствии с международными стандартами.")),
 dict(date="2026-12-05", tag="event", photo="news/seminar-2026-12-05.jpg", link="teachers/seminars/2026-12-05/",
  link_t=("Seminar betine ótiw", "Seminar page and materials", "Seminar sahifasi va materiallari", "Страница семинара и материалы"),
  title=("Kásiplik rawajlanıw kúni: «COMPASS» — shet elde grant penen oqıwǵa jol", "Professional Development Day: Project COMPASS — the path to studying abroad on scholarships", "Kasbiy rivojlanish kuni: «COMPASS» — chet elda grant bilan o‘qishga yo‘l", "День профессионального развития: «COMPASS» — путь к учёбе за рубежом по грантам"),
  text=("5-dekabr kúni Kásiplik rawajlanıw kúni múnásibeti menen inglis tili páni oqıtıwshısı Órkenay Jalǵasova tárepinen seminar-trening shólkemlestirildi. Ilajdıń tiykarǵı maqseti — oqıtıwshılardıń kásiplik sheberligin jáne de arttırıw, metodikalıq bilim hám kónlikpelerin bekkemlew hám sabaqta nátiyjeli usıllardı qollanıwǵa sharayat jaratıw.\n\n"
        "Órkenay Jalǵasova «COMPASS» joybarın — 10–11-klass oqıwshılarına Evropa universitetlerine 100% grant penen túsiwge biypul járdem beretuǵın mentorlıq baǵdarlamasın tanıstırdı. Ol bakalavriattı Slovakiyada, magistraturanı Italiyadaǵı Bolonya universitetinde tolıq grant penen oqıǵan tájiriybesi menen bólisti: qaysı ellerde qanday grantlar bar, tabıslı hújjettiń 4 tiykarı (IELTS 6.0–6.5, GPA, motivaciya xatı, Europass CV) hám tayarlıqtı 10-klasstan qalay baslaw kerek. Seminar dawamında interaktiv metodlardan nátiyjeli paydalanıldı. Prezentaciyalardı seminar betinen júklep alıwǵa boladı.",
        "On 5 December, for our Professional Development Day, English teacher Orkenay Jalgasova led a seminar and training for colleagues. The aim was to further develop teachers’ professional skills, strengthen their teaching methods and help them use effective techniques in lessons.\n\n"
        "She presented Project COMPASS, a free mentorship programme that helps 10th and 11th graders win 100% scholarships at European universities. Drawing on her own path — a bachelor’s degree in Slovakia and a master’s at the University of Bologna in Italy, both fully funded — she explained which countries offer which grants, the four pillars of a strong application (IELTS 6.0–6.5, GPA, a motivation letter and a Europass CV) and how to start preparing in 10th grade. Interactive methods were used throughout. The presentations can be downloaded from the seminar page.",
        "5-dekabr kuni Kasbiy rivojlanish kuni munosabati bilan ingliz tili fani o‘qituvchisi O‘rkenay Jalg‘asova tomonidan seminar-trening tashkil etildi. Tadbirning asosiy maqsadi — o‘qituvchilarning kasbiy mahoratini yanada oshirish, metodik bilim va ko‘nikmalarini mustahkamlash hamda darsda samarali usullarni qo‘llash uchun sharoit yaratish.\n\n"
        "O‘rkenay Jalg‘asova «COMPASS» loyihasini — 10–11-sinf o‘quvchilariga Yevropa universitetlariga 100% grant bilan kirishda bepul yordam beradigan mentorlik dasturini taqdim etdi. U bakalavriatni Slovakiyada, magistraturani Italiyadagi Boloniya universitetida to‘liq grant bilan o‘qigan tajribasi bilan o‘rtoqlashdi: qaysi davlatlarda qanday grantlar bor, muvaffaqiyatli hujjatning 4 asosi (IELTS 6.0–6.5, GPA, motivatsion xat, Europass CV) va tayyorgarlikni 10-sinfdan qanday boshlash kerak. Seminar davomida interaktiv metodlardan samarali foydalanildi. Taqdimotlarni seminar sahifasidan yuklab olish mumkin.",
        "5 декабря в рамках Дня профессионального развития учитель английского языка Оркенай Жалгасова провела семинар-тренинг для коллег. Главная цель — повысить профессиональное мастерство учителей, укрепить их методические знания и навыки и создать условия для применения эффективных методов на уроках.\n\n"
        "Она представила проект «COMPASS» — бесплатную программу наставничества, которая помогает ученикам 10–11 классов поступать в европейские университеты со 100% стипендией. На основе своего опыта — бакалавриат в Словакии и магистратура в Болонском университете (Италия), оба с полным финансированием — она рассказала, какие гранты есть в разных странах, о четырёх основах сильной заявки (IELTS 6.0–6.5, GPA, мотивационное письмо, Europass CV) и о том, как начинать подготовку с 10 класса. На семинаре активно использовались интерактивные методы. Презентации можно скачать на странице семинара.")),
 dict(date="2026-11-28", tag="event", photo="news/seminar-2026-11-28.jpg", link="teachers/seminars/2026-11-28/",
  link_t=("Seminar súwretleri", "Seminar photos", "Seminar suratlari", "Фотографии семинара"),
  title=("Kásiplik rawajlanıw kúni: «Ana tilimiz imkaniyatları»", "Professional Development Day: “The possibilities of our native language”", "Kasbiy rivojlanish kuni: «Ona tilimiz imkoniyatlari»", "День профессионального развития: «Возможности родного языка»"),
  text=("28-noyabr kúni Kásiplik rawajlanıw kúni sheńberinde qaraqalpaq tili hám ádebiyatı muǵallimi Gulshexra Qarlıbaeva «Ana tilimiz imkaniyatları» temasında seminar ótkerdi. Seminar 1-dekabr — qaraqalpaq tiline mámleketlik til biyligi berilgen kúnge (1989-jıl) baǵıshlandı; bıyıl bul waqıyaǵa 37 jıl. 21 muǵallim qatnastı: olar toparlarǵa bólinip tapsırmalar orınladı hám óz jumısların tanıstırdı.",
        "On 28 November, as part of our Professional Development Day, Karakalpak language and literature teacher Gulshexra Qarlıbaeva led a seminar on “The possibilities of our native language”. It was dedicated to 1 December, the day the Karakalpak language was given state language status in 1989, 37 years ago this year. 21 teachers took part, working in groups on tasks and presenting their work.",
        "28-noyabr kuni Kasbiy rivojlanish kuni doirasida qoraqalpoq tili va adabiyoti o‘qituvchisi Gulshexra Qarlıbaeva «Ona tilimiz imkoniyatlari» mavzusida seminar o‘tkazdi. Seminar 1-dekabr — qoraqalpoq tiliga davlat tili maqomi berilgan kunga (1989-yil) bag‘ishlandi; bu yil ushbu voqeaga 37 yil to‘ladi. 21 nafar o‘qituvchi qatnashdi: ular guruhlarga bo‘linib topshiriqlarni bajarishdi va o‘z ishlarini taqdim etishdi.",
        "28 ноября в рамках Дня профессионального развития учитель каракалпакского языка и литературы Гульшехра Карлыбаева провела семинар «Возможности родного языка». Он был посвящён 1 декабря — дню, когда каракалпакскому языку в 1989 году был придан статус государственного; в этом году исполняется 37 лет. В семинаре участвовали 21 учитель: они работали в группах и представили свои работы.")),
 dict(date="2026-01-28", tag="result", photo="news/british-council-counsellor-2026.jpg", card=("Mektep másláhátshimiz British Council sertifikatın aldı", "Our counselor is certified by the British Council", "Maktab maslahatchimiz British Council sertifikatini oldi", "Школьный консультант получил сертификат British Council"), link="counseling/",
  link_t=("Universitetke kiriw boyınsha másláhát", "College counselling", "Universitetga kirish bo‘yicha maslahat", "Консультирование по поступлению"),
  title=("Mektep másláhátshimiz British Council-dıń Ullı Britaniya boyınsha sertifikatın aldı", "Our school counselor certified by the British Council in UK admissions counselling", "Maktab maslahatchimiz British Councilning Buyuk Britaniya bo‘yicha sertifikatini oldi", "Школьный консультант сертифицирован British Council по поступлению в британские вузы"),
  text=("Alimbek Jumamuratov British Council-dıń «UK agent and counsellor training» oqıwın tabıslı tamamlap, «mektep másláhátshisi» roli boyınsha sertifikat aldı (28.01.2026). Oqıw COBIS (Xalıqaralıq britan mektepleri keńesi) menen birge ótkeriledi. Sertifikat eki jıl ámel etedi. Endi oqıwshılarımız Ullı Britaniya universitetlerine hújjet tapsırıwda sertifikatlanǵan másláhátshiden járdem aladı.",
        "Alimbek Jumamuratov has completed the British Council’s UK agent and counsellor training and was certified in the role of school/education provider counsellor (28 January 2026). The training is run with COBIS, the Council of British International Schools, and the certificate is valid for two years. Our students applying to UK universities are now guided by a certified counsellor.",
        "Alimbek Jumamuratov British Councilning «UK agent and counsellor training» o‘qishini muvaffaqiyatli tugatib, «maktab maslahatchisi» roli bo‘yicha sertifikat oldi (28.01.2026). O‘qish COBIS (Xalqaro britan maktablari kengashi) bilan birga o‘tkaziladi. Sertifikat ikki yil amal qiladi. Endi o‘quvchilarimiz Buyuk Britaniya universitetlariga hujjat topshirishda sertifikatlangan maslahatchidan yordam oladi.",
        "Алимбек Жумамуратов прошёл обучение British Council «UK agent and counsellor training» и получил сертификат в роли школьного консультанта (28.01.2026). Обучение проводится совместно с COBIS — Советом британских международных школ. Сертификат действует два года. Теперь ученики, поступающие в вузы Великобритании, получают помощь сертифицированного консультанта.")),
 dict(date="2026-11", tag="project", photo="news/junior-academy.jpg", card=("Gulnur Abdullaeva — Nyu-York pánler akademiyasınıń programmasında", "Gulnur Abdullaeva joins The Junior Academy of the NY Academy of Sciences", "Gulnur Abdullaeva — Nyu-York fanlar akademiyasi dasturida", "Гульнур Абдуллаева — в программе Нью-Йоркской академии наук"),
  title=("Gulnur Abdullaeva — Nyu-York pánler akademiyasınıń The Junior Academy programmasında", "Gulnur Abdullaeva takes part in The Junior Academy of the New York Academy of Sciences", "Gulnur Abdullaeva — Nyu-York fanlar akademiyasining The Junior Academy dasturida", "Гульнур Абдуллаева — участница The Junior Academy Нью-Йоркской академии наук"),
  text=("Oqıwshımız Gulnur Abdullaeva Nyu-York pánler akademiyası (The New York Academy of Sciences) shólkemlestirgen «The Junior Academy» programmasına qatnastı. Bul — dúnya júzindegi STEM oqıwshıları ushın programma: qatnasıwshılar xalıqaralıq komandalarda haqıyqıy máselelerdi sheshedi. Gulnur komandası menen «Climatizing Infrastructure: Green Retrofit» shaqırıǵı boyınsha «GreenShift Infrastructure» joybarın isledi: bar qala imaratların quyash panelleri, aqıllı energiya basqarıw sistemaları hám vertikal jasıl diywallar járdeminde aqıllı, energiyanı únemleytuǵın hám klimatqa shıdamlı imaratlarǵa aylandırıw. Qatnasıw sertifikatı jazda beriledi.",
        "Our student Gulnur Abdullaeva has taken part in The Junior Academy, a programme of The New York Academy of Sciences for STEM students worldwide, where participants solve real-world problems in international teams. With her team, Gulnur worked on the project GreenShift Infrastructure for the challenge “Climatizing Infrastructure: Green Retrofit”: turning existing city buildings into smart, energy-efficient and climate-resilient structures with solar panels, smart energy management systems and vertical green walls. The participation certificate will be issued in summer.",
        "O‘quvchimiz Gulnur Abdullaeva Nyu-York fanlar akademiyasi (The New York Academy of Sciences) tashkil etgan «The Junior Academy» dasturida qatnashdi. Bu — dunyo bo‘ylab STEM o‘quvchilari uchun dastur: ishtirokchilar xalqaro jamoalarda real muammolarni hal qiladi. Gulnur jamoasi bilan «Climatizing Infrastructure: Green Retrofit» tanlovi bo‘yicha «GreenShift Infrastructure» loyihasi ustida ishladi: mavjud shahar binolarini quyosh panellari, aqlli energiya boshqaruv tizimlari va vertikal yashil devorlar yordamida aqlli, energiya tejamkor va iqlimga chidamli binolarga aylantirish. Ishtirok sertifikati yozda beriladi.",
        "Наша ученица Гульнур Абдуллаева участвовала в программе The Junior Academy Нью-Йоркской академии наук (The New York Academy of Sciences) — программе для STEM-учеников со всего мира, где участники решают реальные задачи в международных командах. Вместе с командой Гульнур работала над проектом GreenShift Infrastructure в рамках задания «Climatizing Infrastructure: Green Retrofit»: превращение существующих городских зданий в умные, энергоэффективные и устойчивые к климату с помощью солнечных панелей, умных систем управления энергией и вертикальных зелёных стен. Сертификат участника будет выдан летом.")),
 dict(date="2026-11", tag="result", photo="news/arislanbaev-certificates.jpg",
  title=("Arıslanbaev Dawıtbek — bes sertifikat iyesi", "Dawitbek Arislanbaev earns five certificates", "Dawitbek Arislanbaev — beshta sertifikat sohibi", "Dawitbek Arislanbaev — обладатель пяти сертификатов"),
  text=("Mektebimizdiń 11-«b» klass oqıwshısı Arıslanbaev Dawıtbek sertifikatlarǵa iye boldı: fizika — A+, matematika — A, rus tili — B+, IELTS — 7.5 (C1), SAT — 1440. Bul nátiyjeler tınımsız izleniwdiń, ustazlarınıń bergen bilimi menen qollap-quwatlawınıń hám ata-ana iseniminiń jemisi. Oqıwshımızdı shın kewilden qutlıqlaymız hám aldaǵı oqıwlarında tabıslar tileymiz!",
        "Dawitbek Arislanbaev, a Grade 11-B student at our school, has earned five certificates: Physics A+, Mathematics A and Russian B+ (national certificates), IELTS 7.5 (C1) and SAT 1440 (95th percentile). These results reflect his hard work, his teachers’ knowledge and support, and his parents’ trust. Congratulations, Dawitbek, and every success in your studies!",
        "Maktabimizning 11-«b» sinf o‘quvchisi Dawitbek Arislanbaev sertifikatlarga ega bo‘ldi: fizika — A+, matematika — A, rus tili — B+, IELTS — 7.5 (C1), SAT — 1440. Bu natijalar tinimsiz izlanish, ustozlarning bergan bilimi va qo‘llab-quvvatlashi hamda ota-ona ishonchining samarasidir. O‘quvchimizni chin qalbdan tabriklaymiz va o‘qishlarida omad tilaymiz!",
        "Ученик 11 «Б» класса нашей школы Dawitbek Arislanbaev получил сертификаты: физика — A+, математика — A, русский язык — B+, IELTS — 7.5 (C1), SAT — 1440 (95-й процентиль). Эти результаты — плод упорного труда, знаний и поддержки учителей и доверия родителей. Поздравляем Dawitbek и желаем успехов в учёбе!")),
 dict(date="2026-06-15", tag="result", photo="news/iaac-2026.jpg", card=("Gulnur Abdullaeva — IAAC 2026 yarım finalistı", "Gulnur Abdullaeva reaches the IAAC 2026 semi-final", "Gulnur Abdullaeva — IAAC 2026 yarim finalchisi", "Гульнур Абдуллаева — полуфиналистка IAAC 2026"),
  title=("Gulnur Abdullaeva — xalıqaralıq astronomiya jarısınıń yarım finalistı", "Gulnur Abdullaeva reaches the semi-final of the International Astronomy and Astrophysics Competition", "Gulnur Abdullaeva — xalqaro astronomiya musobaqasining yarim finalchisi", "Гульнур Абдуллаева — полуфиналистка Международного соревнования по астрономии и астрофизике"),
  text=("10-klass oqıwshısı Gulnur Abdullaeva Xalıqaralıq astronomiya hám astrofizika jarısı (International Astronomy and Astrophysics Competition, IAAC 2026) saralaw basqıshınan tabıslı ótip, yarım final (Pre-Final) basqıshına qatnastı. Bul basqısh bir tiykarǵı, bir quramalı hám bir izertlew máselesinen ibarat bolıp, astronomiya hám astrofizika boyınsha tereń bilimdi talap etedi. IAAC — joqarı klass oqıwshıları hám studentler ushın xalıqaralıq ilimiy jarıs.",
        "Gulnur Abdullaeva, then a Grade 10 student, passed the Qualification Round of the International Astronomy and Astrophysics Competition (IAAC 2026) and took part in the Pre-Final (semi-final) Round. This round consists of one basic, one advanced and one research problem, each requiring comprehensive knowledge of astronomy and astrophysics. IAAC is an international science competition for high school and university students.",
        "10-sinf o‘quvchisi Gulnur Abdullaeva Xalqaro astronomiya va astrofizika musobaqasi (International Astronomy and Astrophysics Competition, IAAC 2026) saralash bosqichidan muvaffaqiyatli o‘tib, yarim final (Pre-Final) bosqichida qatnashdi. Bu bosqich bitta asosiy, bitta murakkab va bitta tadqiqot masalasidan iborat bo‘lib, astronomiya va astrofizika bo‘yicha chuqur bilim talab qiladi. IAAC — yuqori sinf o‘quvchilari va talabalar uchun xalqaro ilmiy musobaqa.",
        "Ученица 10 класса Гульнур Абдуллаева прошла отборочный тур Международного соревнования по астрономии и астрофизике (IAAC 2026) и участвовала в полуфинале (Pre-Final Round). Этот тур включает одну базовую, одну продвинутую и одну исследовательскую задачу, требующие глубоких знаний астрономии и астрофизики. IAAC — международное научное соревнование для старшеклассников и студентов.")),
 dict(date="2026-01-29", tag="announce", photo="gallery/events/ielts-registration-point.jpg",
  title=("Mektebimiz — rásmiy IELTS dizimge alıw punkti", "Our school is now an official IELTS Registration Point", "Maktabimiz — rasmiy IELTS ro‘yxatga olish nuqtasi", "Наша школа — официальный пункт регистрации на IELTS"),
  text=("Kegeyli rayonı qánigelestirilgen mektebi British Council menen sheriklikte rásmiy IELTS dizimge alıw punkti bolıp isley basladı. Mektepte IELTS Academic hám General Training imtixanlarına biypul dizimge alınıw, imtixan sánesi hám tártibi haqqında maǵlıwmat hám hújjetler boyınsha másláhát alıwǵa boladı. Juwapker: Alimbek Jumamuratov, +998 90 654 33 98.",
        "Kegeyli District Specialized School has become an official IELTS Registration Point in partnership with the British Council. At the school you can register for IELTS Academic and General Training free of charge, get reliable information on test dates and procedures, and get help with your documents. Contact: Alimbek Jumamuratov, +998 90 654 33 98.",
        "Kegeyli tumani ixtisoslashtirilgan maktabi British Council bilan hamkorlikda rasmiy IELTS ro‘yxatga olish nuqtasi sifatida faoliyat boshladi. Maktabda IELTS Academic va General Training imtihonlariga bepul ro‘yxatdan o‘tish, imtihon sanalari va tartibi haqida ma’lumot olish hamda hujjatlar bo‘yicha maslahat olish mumkin. Mas’ul shaxs: Alimbek Jumamuratov, +998 90 654 33 98.",
        "Кегейлийская районная специализированная школа стала официальным пунктом регистрации на IELTS в партнёрстве с British Council. В школе можно бесплатно зарегистрироваться на IELTS Academic и General Training, узнать даты и порядок сдачи и получить помощь с документами. Ответственный: Алимбек Жумамуратов, +998 90 654 33 98.")),
 dict(date="2025-08-15", tag="project", photo="news/english-for-it-camp.jpg",
  title=("Gulnur Abdullaeva AQSh elshixanasınıń «English for IT» lagerin tamamladı", "Gulnur Abdullaeva completes the U.S. Embassy’s English for IT Summer Camp", "Gulnur Abdullaeva AQSh elchixonasining «English for IT» lagerini tamomladi", "Гульнур Абдуллаева окончила лагерь English for IT посольства США"),
  text=("Oqıwshımız Gulnur Abdullaeva AQSh-tıń Ózbekstandaǵı elshixanası tárepinen qarjılandırılǵan 3 háptelik «English for IT Summer Camp» programmasın tabıslı tamamladı. Programmanı American Councils hám IT Park University (ITPU) ámelge asırdı. Lager 2025-jıl 28-iyuldan 15-avgustqa shekem Nókiste bolıp ótti: qatnasıwshılar inglis tilin informaciyalıq texnologiyalar tarawı menen baylanıslı úyrendi hám juwmaǵında sertifikat aldı.",
        "Our student Gulnur Abdullaeva has successfully completed the English for IT Summer Camp, a 3-week programme funded by the U.S. Government through the U.S. Embassy in Uzbekistan and run by American Councils and IT Park University (ITPU). The camp took place in Nukus from 28 July to 15 August 2025. Participants studied English for information technology and received certificates of completion.",
        "O‘quvchimiz Gulnur Abdullaeva AQShning O‘zbekistondagi elchixonasi tomonidan moliyalashtirilgan 3 haftalik «English for IT Summer Camp» dasturini muvaffaqiyatli tamomladi. Dasturni American Councils va IT Park University (ITPU) amalga oshirdi. Lager 2025-yil 28-iyuldan 15-avgustgacha Nukusda bo‘lib o‘tdi: ishtirokchilar ingliz tilini axborot texnologiyalari sohasi bilan bog‘liq holda o‘rgandi va yakunda sertifikat oldi.",
        "Наша ученица Гульнур Абдуллаева успешно окончила трёхнедельную программу English for IT Summer Camp, финансируемую правительством США через посольство США в Узбекистане. Программу провели American Councils и IT Park University (ITPU). Лагерь проходил в Нукусе с 28 июля по 15 августа 2025 года: участники изучали английский язык для сферы информационных технологий и получили сертификаты об окончании.")),
 dict(date="2025-05-17", tag="result", photo="news/turganbaeva-arizona.jpg",
  title=("Aynura Turǵanbaeva University of Arizona-nıń 16 000 dollarlıq grantın jeńip aldı", "Aynura Turganbaeva wins a $16,000 grant from the University of Arizona", "Aynura Turg‘anbayeva University of Arizona’ning 16 000 dollarlik grantini yutdi", "Айнура Турганбаева получила грант University of Arizona на $16 000"),
  text=("Mektebimizdiń 11-«a» klass oqıwshısı Aynura Turǵanbaeva AQShtıń University of Arizona universitetiniń 16 000 dollarlıq grantınıń iyesi boldı. Eske salamız, bunnan aldın Aynura IELTS-ten 6.5 ball (B2 dárejesi) alǵan edi. Aynuranı shın júrekten qutlıqlaymız hám aldaǵı oqıwlarında tabıslar tileymiz!",
        "Aynura Turganbaeva, a Grade 11-A student at our school, has won a $16,000 grant from the University of Arizona in the USA. Earlier, Aynura scored 6.5 in IELTS (B2 level). Congratulations, Aynura, and every success in your studies!",
        "Maktabimizning 11-«a» sinf o‘quvchisi Aynura Turg‘anbayeva AQShning University of Arizona universitetidan 16 000 dollarlik grant sohibi bo‘ldi. Eslatib o‘tamiz, bundan oldin Aynura IELTS’dan 6.5 ball (B2 darajasi) olgan edi. Aynurani chin qalbdan tabriklaymiz va o‘qishlarida omad tilaymiz!",
        "Ученица 11 «А» класса нашей школы Айнура Турганбаева получила грант University of Arizona (США) на $16 000. Напомним, ранее Айнура получила 6.5 балла IELTS (уровень B2). Поздравляем Айнуру и желаем успехов в учёбе!")),
 dict(date="2025-04-04", tag="result", photo="news/abdullaeva-uk-offers.jpg",
  title=("Ayjamal Abdullaeva dúnyanıń top-100 universitetlerinen eki usınıs aldı", "Ayjamal Abdullaeva receives offers from two world top-100 universities", "Ayjamal Abdullayeva dunyoning top-100 universitetlaridan ikki taklif oldi", "Айжамал Абдуллаева получила предложения от двух университетов мирового топ-100"),
  text=("Mektebimizdiń 11-«a» klass oqıwshısı Ayjamal Abdullaeva Ullı Britaniyanıń eki universitetinen ekonomika baǵdarı boyınsha usınıs aldı: QS 2025 reytinginde 78-orındaǵı University of Glasgow (Glasgow International College-de foundation, keyin MA (Hons) Economics) hám 80-orındaǵı University of Birmingham (foundation jılı menen BSc (Hons) Economics). Ayjamaldı shın júrekten qutlıqlaymız hám aldaǵı oqıwlarında tabıslar tileymiz!",
        "Ayjamal Abdullaeva, a Grade 11-A student at our school, received offers to study Economics from two UK universities: the University of Glasgow, 78th in the QS World University Rankings 2025 (a foundation year at Glasgow International College leading to an MA (Hons) in Economics), and the University of Birmingham, 80th (a BSc (Hons) in Economics with an integrated foundation year). Congratulations, Ayjamal, and every success in your studies!",
        "Maktabimizning 11-«a» sinf o‘quvchisi Ayjamal Abdullayeva Buyuk Britaniyaning ikki universitetidan iqtisodiyot yo‘nalishi bo‘yicha taklif oldi: QS 2025 reytingida 78-o‘rindagi University of Glasgow (Glasgow International College’da foundation, so‘ng MA (Hons) Economics) va 80-o‘rindagi University of Birmingham (foundation yili bilan BSc (Hons) Economics). Ayjamalni chin qalbdan tabriklaymiz va o‘qishlarida omad tilaymiz!",
        "Ученица 11 «А» класса нашей школы Айжамал Абдуллаева получила предложения на экономику от двух университетов Великобритании: University of Glasgow — 78-е место в рейтинге QS 2025 (подготовительный год в Glasgow International College, затем MA (Hons) Economics) и University of Birmingham — 80-е место (BSc (Hons) Economics с подготовительным годом). Поздравляем Айжамал и желаем успехов в учёбе!")),
 dict(date="2025-01-20", tag="result", photo="news/abdullaeva-csu.jpg",
  title=("Ayjamal Abdullaeva Colorado State University-ge qabıl etildi", "Ayjamal Abdullaeva admitted to Colorado State University", "Ayjamal Abdullayeva Colorado State University’ga qabul qilindi", "Айжамал Абдуллаева принята в Colorado State University"),
  text=("Mektebimizdiń 11-«a» klass oqıwshısı Ayjamal Abdullaeva AQShtıń Colorado State University-diń Economics (ekonomika) baǵdarına oqıwǵa qabıl etildi. Ayjamalǵa áwmet tileymiz hám basqa pitkeriwshilerimizden de jaqsı jańalıqlar kútemiz!",
        "Ayjamal Abdullaeva, a Grade 11-A student at our school, has been admitted to Colorado State University in the USA to study Economics. We wish Ayjamal every success and look forward to more good news from our graduates!",
        "Maktabimizning 11-«a» sinf o‘quvchisi Ayjamal Abdullayeva AQShning Colorado State University’dagi Economics (iqtisodiyot) yo‘nalishiga o‘qishga qabul qilindi. Ayjamalga omad tilaymiz va boshqa bitiruvchilarimizdan ham yaxshi xabarlar kutamiz!",
        "Ученица 11 «А» класса нашей школы Айжамал Абдуллаева принята в Colorado State University (США) на направление Economics (экономика). Желаем Айжамал успехов и ждём хороших новостей от других выпускников!")),
 dict(date="2025-01-05", tag="result", photo="news/ismailova-cambridge-programme.jpg",
  title=("Oqıwshımız altı AQSh universitetine qabıl etildi", "Our student admitted to six US universities", "O‘quvchimiz AQShning oltita universitetiga qabul qilindi", "Наша ученица принята в шесть университетов США"),
  text=("Kegeyli rayonı qánigelestirilgen mektebiniń 11-«a» klass oqıwshısı Khurshida Ismailova AQSh universitetlerinen biri — Pennsylvania Western University-ge oqıwǵa qabıl etildi hám oǵan 7000 dollar muǵdarında grant ajıratıldı. Sonday-aq ol Colorado State University-diń Computer Science (kompyuter ilimleri) baǵdarına 2025-jıl gúzgi semestrine qabıl etildi. 8-yanvarda ol Caldwell University-diń Computer Science baǵdarına da qabıl etilip, Honors Program stipendiyasına ılayıq dep tabıldı. 21-yanvarda ol grant esabında Iowa State University-ge de qabıl etildi. Sonday-aq ol University of Minnesota Twin Cities-tiń College of Science and Engineering kolledjine 2025-jıl gúzgi semestrine qabıl etildi. Altınshı bolıp ol grant esabında University of Cincinnati Clermont College-diń Computer Aided Design sertifikat programmasına qabıl etildi. Fotoda: Khurshida Kembridj universitetiniń programmasında.",
        "Khurshida Ismailova, a Grade 11-A student at Kegeyli District Specialized School, was admitted to Pennsylvania Western University in the USA and awarded a $7,000 grant. She was also admitted to Colorado State University to study Computer Science, starting in fall 2025. On 8 January she was also admitted to Caldwell University’s Computer Science programme and qualified for its Honors Program scholarship. On 21 January her fourth offer, with a grant, came from Iowa State University. She was also admitted to the University of Minnesota Twin Cities, College of Science and Engineering, for fall 2025, and, with a grant, to the University of Cincinnati Clermont College’s Computer Aided Design certificate programme. Photo: Khurshida at a University of Cambridge programme.",
        "Kegeyli tumani ixtisoslashtirilgan maktabining 11-«a» sinf o‘quvchisi Khurshida Ismailova AQSh universitetlaridan biri — Pennsylvania Western University’ga o‘qishga qabul qilindi va unga 7000 dollar miqdorida grant ajratildi. Shuningdek, u Colorado State University’ning Computer Science (kompyuter fanlari) yo‘nalishiga 2025-yil kuzgi semestriga qabul qilindi. 8-yanvarda u Caldwell University’ning Computer Science yo‘nalishiga ham qabul qilinib, Honors Program stipendiyasiga loyiq deb topildi. 21-yanvarda u grant asosida Iowa State University’ga ham qabul qilindi. Shuningdek, u University of Minnesota Twin Cities’ning College of Science and Engineering kollejiga 2025-yil kuzgi semestriga qabul qilindi. Oltinchi bo‘lib u grant asosida University of Cincinnati Clermont College’ning Computer Aided Design sertifikat dasturiga qabul qilindi. Suratda: Khurshida Kembrij universiteti dasturida.",
        "Ученица 11 «А» класса Кегейлийской районной специализированной школы Хуршида Исмайлова принята в Pennsylvania Western University (США) и получила грант в размере $7000. Также она принята в Colorado State University на направление Computer Science (компьютерные науки) с осеннего семестра 2025 года. 8 января она также была принята в Caldwell University на направление Computer Science и получила право на стипендию Honors Program. 21 января она получила четвёртое предложение — от Iowa State University, с грантом. Также она принята в University of Minnesota Twin Cities (College of Science and Engineering) с осеннего семестра 2025 года, а также — с грантом — в University of Cincinnati Clermont College на сертификатную программу Computer Aided Design. На фото: Хуршида на программе Кембриджского университета.")),
 dict(date="2023-02-07", tag="result", photo="news/pdp-grant.jpg",
  title=("Eki oqıwshımız PDP University grantın jeńip aldı", "Two of our students win PDP University grants", "Ikki o‘quvchimiz PDP University grantini yutdi", "Двое наших учеников выиграли гранты PDP University"),
  text=("Kegeyli rayonı qánigelestirilgen mektebiniń oqıwshıları Artıqbay Saparniyazov (10-klass) hám Ádilbek Jumabaev (11-klass) matematikadan Respublika pán olimpiadasınıń saralaw basqıshında joqarı ball alıp, hár biri PDP University tárepinen 12 000 000 swmlıq granttıń iyesi boldı.",
        "Artıqbay Saparniyazov (Grade 10) and Adilbek Jumabaev (Grade 11), students at Kegeyli District Specialized School, scored highly in the qualifying round of the Republican Mathematics Olympiad, and each was awarded a grant of 12,000,000 so‘m by PDP University.",
        "Kegeyli tumani ixtisoslashtirilgan maktabi o‘quvchilari Artiqbay Saparniyazov (10-sinf) va Adilbek Jumabaev (11-sinf) matematika bo‘yicha Respublika fan olimpiadasining saralash bosqichida yuqori ball to‘plab, har biri PDP University tomonidan 12 000 000 so‘mlik grant sohibi bo‘ldi.",
        "Ученики Кегейлийской районной специализированной школы Артыкбай Сапарниязов (10 класс) и Адилбек Жумабаев (11 класс) набрали высокие баллы на отборочном этапе Республиканской олимпиады по математике, и каждый получил грант PDP University на 12 000 000 сумов.")),
]
def fmt(date, i):
    p = date.split("-")
    if len(p) == 1:
        return p[0]
    m = MONTHS[i][int(p[1]) - 1]
    return (f"{int(p[2])} {m} {p[0]}" if len(p) > 2 else f"{m} {p[0]}") if i else (f"{int(p[2])}-{m.lower()}, {p[0]}" if len(p) > 2 else f"{m}, {p[0]}")

ORIG = ("Telegramdaǵı original", "Original on Telegram", "Telegramdagi asl post", "Оригинал в Telegram")

def _src(n, i):
    return f'<a class="nsrc" href="{n["url"]}" rel="noopener" target="_blank">{ORIG[i]} →</a>' if n.get("url") else ""

import re as _re
LP = ("", "en/", "uz/", "ru/")
READ = ("Tolıq oqıw", "Read more", "To‘liq o‘qish", "Читать полностью")
VIEWS = ("ret oqıldı", "views", "marta o‘qildi", "просмотров")
BACK = ("Barlıq jańalıqlar", "All news", "Barcha yangiliklar", "Все новости")
PREV = ("Aldıńǵı jańalıq", "Previous", "Oldingi yangilik", "Предыдущая")
NEXT = ("Keyingi jańalıq", "Next", "Keyingi yangilik", "Следующая")


def slug(n):
    if n.get("slug"):   # a fixed address, for a post whose title changed after it was published
        return n["slug"]
    w = _re.sub(r"[^a-z0-9]+", "-", n["title"][1].lower().replace("’", "")).strip("-").split("-")
    return f'{n["date"]}-' + "-".join(w[:6])


def psub(n):
    return f"news/{slug(n)}/"


import tgfeatured as _TGF  # Telegram posts promoted to this page with 4-language texts (photos in R2)
NEWS += _TGF.entries()
import bdaypost as _BDP  # teachers' birthday posts, made by the nightly build
NEWS += _BDP.entries(NEWS)
import certpost as _CTP  # weekly congratulation posts for new certificates
NEWS += _CTP.entries()
import newslive as _NLV  # posts written in the portal (portal/sitenews.html, sql/207)
NEWS += _NLV.entries()
_ORDER = sorted(NEWS, key=lambda n: n["date"], reverse=True)


def _p(x, up):
    """Photo address: R2 links (http…) as they are, local files under photos/."""
    return x if x.startswith("http") else f"{up}photos/{x}"
PSUBS = {psub(n): n for n in _ORDER}
assert len(PSUBS) == len(NEWS), "duplicate news slugs"


def pname(sub, i):
    return PSUBS[sub]["title"][i]


def pdesc(sub):
    n = PSUBS[sub]
    return tuple((t[:155] + "…") if len(t) > 160 else t for t in n["text"])


def _eye():
    return '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.500-7 10-7 10 7 10 7-3.500 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>'


def views(n, i):
    # filled in by VIEWS_JS from GoatCounter (all 4 languages counted together); shown only from MIN_VIEWS up
    return f'<span class="nviews" data-gcp="/{psub(n)}" hidden>{_eye()}<b>…</b> {VIEWS[i]}</span>'


MIN_VIEWS = 20   # a small number ("0 views") looks bad on a public page, so counts below this stay hidden
VIEWS_JS = ("<script>(function(){if(/^(localhost|127\\.)/.test(location.hostname))return;"
            "document.querySelectorAll('[data-gcp]').forEach(function(e){fetch('https://alimbek26.goatcounter.com/counter/'+encodeURIComponent(e.dataset.gcp)+'.json')"
            ".then(function(r){return r.ok?r.json():{count:'0'}}).then(function(j){var c=parseInt(String(j.count).replace(/\\D/g,''),10)||0;"
            f"if(c<{MIN_VIEWS})return;e.querySelector('b').textContent=c.toLocaleString('ru').replace(/\\u00a0/g,' ');e.hidden=false}}).catch(function(){{}})}})}})();</script>")

# ---------- News list: featured story, filters, search, years, "show more" ----------
import os as _os
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
PAGE = 9   # cards shown before "Show more"
FTAGS = {"result": ("Nátiyjeler", "Results", "Natijalar", "Результаты"), "announce": ("Xabarlamalar", "Announcements", "E’lonlar", "Объявления"),
         "event": ("Waqıyalar", "Events", "Tadbirlar", "События"), "project": ("Joybarlar", "Projects", "Loyihalar", "Проекты")}
L = {
 "intro": ("Mektebimizdegi waqıyalar, oqıwshılar menen muǵallimlerdiń nátiyjeleri hám jańa joybarlar — hámmesi bir jerde. Jańalıqlar hár hápte qosıladı.",
           "Events, student and teacher achievements and new projects at our school — all in one place. New posts every week.",
           "Maktabimizdagi tadbirlar, o‘quvchi va o‘qituvchilar natijalari hamda yangi loyihalar — barchasi bir joyda. Har hafta yangi xabarlar.",
           "События, достижения учеников и учителей и новые проекты школы — всё в одном месте. Новые публикации каждую неделю."),
 "all": ("Barlıǵı", "All", "Barchasi", "Все"),
 "years": ("Barlıq jıllar", "All years", "Barcha yillar", "Все годы"),
 "year_l": ("Jıl", "Year", "Yil", "Год"),
 "filter_l": ("Túri boyınsha saralaw", "Filter by type", "Turi bo‘yicha saralash", "Фильтр по типу"),
 "q": ("Jańalıqlardan izlew…", "Search news…", "Yangiliklardan qidirish…", "Поиск по новостям…"),
 "count": ("Jańalıqlar: {n}", "Posts: {n}", "Yangiliklar: {n}", "Публикаций: {n}"),
 "more": ("Kóbirek kórsetiw", "Show more", "Ko‘proq ko‘rsatish", "Показать ещё"),
 "left": ("{n} qaldı", "{n} more", "yana {n} ta", "ещё {n}"),
 "none": ("Bul filtr boyınsha jańalıq tabılmadı.", "No posts match these filters.", "Bu filtr bo‘yicha yangilik topilmadi.", "По этим фильтрам ничего не найдено."),
 "reset": ("Filtrdi tazalaw", "Clear filters", "Filtrni tozalash", "Сбросить фильтры"),
 "latest": ("Sońǵı jańalıq", "Latest news", "So‘nggi yangilik", "Главная новость"),
 "new": ("Jańa", "New", "Yangi", "Новое"),
 "sub_h": ("Jańalıqlardı birinshi bolıp alıń", "Get our news first", "Yangiliklarni birinchi bo‘lib oling", "Узнавайте новости первыми"),
 "sub_p": ("Hár bir jańalıq dáslep Telegram kanalımızda shıǵadı. Jazılıń — hesh nárseni ótkerip jibermeysiz.",
           "Every post appears first on our Telegram channel. Subscribe and you will never miss one.",
           "Har bir yangilik avval Telegram kanalimizda chiqadi. Obuna bo‘ling — hech narsani o‘tkazib yubormaysiz.",
           "Каждая новость сначала выходит в нашем Telegram-канале. Подпишитесь, чтобы ничего не пропустить."),
 "tg": ("Telegram kanalǵa jazılıw", "Subscribe on Telegram", "Telegram kanalga obuna bo‘lish", "Подписаться в Telegram"),
 "rss": ("RSS lenta", "RSS feed", "RSS lenta", "RSS-лента"),
}
_TAGRX = _re.compile(r"<[^>]+>")


def _plain(t):
    import html as _h
    return " ".join(_h.unescape(_TAGRX.sub("", t)).split())


def _year(n):
    return n["date"][:4]


def thumb(photo):
    """Small copy of a news photo for the cards (640 px wide, about 5x lighter than the original).
    Made once in photos/news/cards/ and remade only when the original photo changes."""
    src = _os.path.join(_ROOT, "photos", photo)
    rel = "news/cards/" + photo.replace("/", "-")
    dst = _os.path.join(_ROOT, "photos", rel)
    try:
        if not (_os.path.exists(dst) and _os.path.getmtime(dst) >= _os.path.getmtime(src)):
            from PIL import Image
            _os.makedirs(_os.path.dirname(dst), exist_ok=True)
            with Image.open(src) as im:
                im = im.convert("RGB")
                if im.width > 640:
                    im = im.resize((640, round(im.height * 640 / im.width)), Image.LANCZOS)
                im.save(dst, "JPEG", quality=80, optimize=True, progressive=True)
        return rel
    except Exception:
        return photo


def _img(n, i, up, big=False):
    if not n.get("photo"):
        return ""
    if n["photo"].startswith("http"):
        src = n["photo"] if big else n.get("photo_t", n["photo"])
    else:
        src = f'{up}photos/{n["photo"] if big else thumb(n["photo"])}'
    style = f' style="object-position:{n["focus"]}"' if n.get("focus") else ""
    return (f'<img class="nph" src="{src}" alt="{_plain(n["title"][i])}" width="{1200 if big else 640}" height="{600 if big else 320}"'
            f'{"" if big else " loading=\"lazy\""} decoding="async"{style}>')


def _tagpill(tg, i):
    return (f'<span class="ntag"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{TAGICON[tg]}</svg>{TAGS[tg][i]}</span>')


def card(n, i, up, cls=""):
    tg = n.get("tag", "announce"); url = f'{up}{LP[i]}{psub(n)}'
    full = n["title"][i]; short = n["card"][i] if n.get("card") else full
    q = _plain(" ".join([full, short, n["text"][i], TAGS[tg][i]])).lower()
    new = f'<span class="nnew" hidden>{L["new"][i]}</span>' if len(n["date"]) == 10 else ""   # shown by NEW_JS for posts under 4 days old
    return (f'<article class="card ncard{cls}" style="--mc:{TAGCOL[tg]}" data-d="{n["date"]}" data-tag="{tg}" data-year="{_year(n)}" data-q="{_hesc(q)}">'
            f'<div class="nphw">{_img(n, i, up)}{new}</div><div class="nbody"><div class="nmeta">{_tagpill(tg, i)}<time datetime="{n["date"]}">{fmt(n["date"], i)}</time></div>'
            f'<h3><a class="nhl" href="{url}"' + (f' title="{_hesc(full)}"' if short != full else "") + f'>{short}</a></h3><p class="nclamp">{_plain(n["text"][i])}</p>'
            f'<div class="nfoot"><span class="nlink" aria-hidden="true">{READ[i]} →</span><span class="nfm">{_mins(n["text"][i])} {MIN[i]}{views(n, i)}</span></div></div></article>')


def _hesc(x):
    return x.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


NEW_JS = ("<script>(function(){var t=Date.now();document.querySelectorAll('.ncard[data-d]').forEach(function(c){var b=c.querySelector('.nnew');"
          "if(b&&t-new Date(c.dataset.d+'T00:00:00+05:00').getTime()<4*864e5)b.hidden=false})})();</script>")


def cards(i, limit=None, up=""):
    return ("".join(card(n, i, up) for n in _ORDER[:limit]) + NEW_JS) if NEWS else f'<p>{EMPTY[i]}</p>'


def featured():
    return next((n for n in _ORDER if n.get("featured")), _ORDER[0])


def _feat(n, i, up):
    tg = n.get("tag", "announce"); url = f'{up}{LP[i]}{psub(n)}'
    paras = n["text"][i].split("\n\n")
    ex = _plain(paras[0]) + ((" " + _plain(paras[1])) if len(paras) > 1 and len(_plain(paras[0])) < 220 else "")
    cta = "".join(f'<a class="btn s" href="{up}{LP[i]}{n[k]}">{n[k + "_t"][i]} →</a>' for k in ("link2", "link") if n.get(k))
    return (f'<article class="nfeat" style="--mc:{TAGCOL[tg]}"><a class="nfimg" href="{url}" tabindex="-1" aria-hidden="true">{_img(n, i, up, big=True)}</a>'
            f'<div class="nfbody"><div class="nmeta"><span class="nflabel">★ {L["latest"][i]}</span>{_tagpill(tg, i)}<time datetime="{n["date"]}">{fmt(n["date"], i)}</time></div>'
            f'<h2><a class="nhl" href="{url}">{n["title"][i]}</a></h2><p class="nfex">{ex}</p>'
            f'<div class="nfacts"><span>{_mins(n["text"][i])} {MIN[i]}</span>{views(n, i)}</div>'
            f'<p class="btns"><a class="btn p" href="{url}">{READ[i]} →</a>{cta}</p></div></article>')


def body(i, up, tg):
    import json as _j
    f = featured()
    counts = {k: sum(1 for n in NEWS if n.get("tag", "announce") == k) for k in FTAGS}
    years = sorted({_year(n) for n in NEWS}, reverse=True)
    chips = (f'<button type="button" class="chip on" data-f="" aria-pressed="true">{L["all"][i]}<em>{len(NEWS)}</em></button>'
             + "".join(f'<button type="button" class="chip" data-f="{k}" aria-pressed="false" style="--sc:{TAGCOL[k]}">{FTAGS[k][i]}<em>{c}</em></button>' for k, c in counts.items() if c))
    yopts = f'<option value="">{L["years"][i]}</option>' + "".join(f'<option value="{y}">{y}</option>' for y in years)
    grid, last = "", None
    for n in _ORDER:
        y = _year(n)
        if y != last:
            grid += f'<h2 class="nyear" data-y="{y}"><span>{y}</span></h2>'; last = y
        grid += card(n, i, up, " nfdup" if n is f else "")
    tools = (f'<div class="ntools" hidden><div class="chips nchips" role="group" aria-label="{L["filter_l"][i]}">{chips}</div>'
             f'<div class="nside"><label class="nsel"><span class="vh">{L["year_l"][i]}</span><select id="nyr">{yopts}</select></label>'
             f'<label class="nsrch"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>'
             f'<span class="vh">{L["q"][i]}</span><input id="nq" type="search" placeholder="{L["q"][i]}" autocomplete="off" enterkeyhint="search"></label></div></div>')
    rss = f'{up}{LP[i]}news/feed.xml'
    sub = (f'<aside class="nsub"><div class="nsubic" aria-hidden="true">{_i("tg", 26)}</div><div><h2>{L["sub_h"][i]}</h2><p>{L["sub_p"][i]}</p></div>'
           f'<p class="btns"><a class="btn p" href="{tg}" rel="noopener" target="_blank">{L["tg"][i]} →</a><a class="btn s" href="{rss}">{L["rss"][i]}</a></p></aside>')
    T = {k: L[k][i] for k in ("count", "more", "left")}
    js = ("<script>(function(){var W=document.getElementById('nwrap');if(!W)return;var G=W.querySelector('.nlist'),F=W.querySelector('.nfeat'),"
          "cards=[].slice.call(G.querySelectorAll('.ncard')),heads=[].slice.call(G.querySelectorAll('.nyear')),chips=[].slice.call(W.querySelectorAll('.nchips .chip')),"
          "Y=document.getElementById('nyr'),Q=document.getElementById('nq'),C=W.querySelector('.ncount'),E=W.querySelector('.nempty'),M=W.querySelector('.nmorew'),B=M.querySelector('button'),"
          f"T={_j.dumps(T, ensure_ascii=False)},PG={PAGE},st={{f:'',y:'',q:'',n:PG}};"
          "W.querySelector('.ntools').hidden=false;W.classList.add('js');"
          "function norm(s){return (s||'').toLowerCase().replace(/[‘’ʻʼ'`]/g,'').replace(/\\s+/g,' ').trim()}"
          "function draw(push){var filt=!!(st.f||st.y||st.q),words=norm(st.q).split(' ').filter(Boolean),m=[];"
          "cards.forEach(function(c){var ok=(!st.f||c.dataset.tag===st.f)&&(!st.y||c.dataset.year===st.y)&&words.every(function(w){return c.dataset.q.indexOf(w)>-1});"
          "if(!filt&&c.classList.contains('nfdup'))ok=false;c.hidden=true;if(ok)m.push(c)});"
          "m.forEach(function(c,k){c.hidden=k>=st.n});"
          "heads.forEach(function(h){var n=h.nextElementSibling,v=false;while(n&&!n.classList.contains('nyear')){if(!n.hidden){v=true;break}n=n.nextElementSibling}h.hidden=!v||(!!st.y)});"
          "if(F)F.hidden=filt;G.classList.toggle('filt',filt);"
          "var tot=m.length+(filt||!F?0:1);C.textContent=T.count.replace('{n}',tot);E.hidden=m.length>0||!filt;"
          "var left=m.length-st.n;M.hidden=left<=0;B.querySelector('small').textContent=T.left.replace('{n}',left);"
          "chips.forEach(function(c){var on=c.dataset.f===st.f;c.classList.toggle('on',on);c.setAttribute('aria-pressed',on)});"
          "if(push!==false){var u=new URLSearchParams();if(st.f)u.set('t',st.f);if(st.y)u.set('y',st.y);if(st.q)u.set('q',st.q);"
          "history.replaceState(null,'',location.pathname+(u.toString()?'?'+u:'')+location.hash)}}"
          "chips.forEach(function(c){c.onclick=function(){st.f=c.dataset.f;st.n=PG;draw()}});"
          "Y.onchange=function(){st.y=Y.value;st.n=PG;draw()};"
          "var tm;Q.oninput=function(){clearTimeout(tm);tm=setTimeout(function(){st.q=Q.value.trim();st.n=PG;draw()},150)};"
          "Q.onkeydown=function(e){if(e.key==='Escape'){Q.value='';st.q='';draw()}};"
          "B.onclick=function(){st.n+=PG;draw(false);"
          "var nx=cards.filter(function(c){return !c.hidden})[st.n-PG];if(nx){var a=nx.querySelector('a');a&&a.focus({preventScroll:true})}};"
          "W.querySelector('.nreset').onclick=function(){st={f:'',y:'',q:'',n:PG};Y.value='';Q.value='';draw()};"
          "var p=new URLSearchParams(location.search);st.f=FT(p.get('t'));st.y=p.get('y')||'';st.q=p.get('q')||'';"
          "if(st.y&&![].some.call(Y.options,function(o){return o.value===st.y}))st.y='';Y.value=st.y;Q.value=st.q;"
          "function FT(x){return chips.some(function(c){return c.dataset.f===x})?x:''}"
          "draw(false)})();</script>")
    ld = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": k + 1, "url": SITE + LP[i] + psub(n), "name": _plain(n["title"][i])} for k, n in enumerate(_ORDER)]}
    return (f'<div id="nwrap" class="nwrap"><p class="nintro">{L["intro"][i]}</p>{tools}{_feat(f, i, up)}'
            f'<p class="ncount" role="status" aria-live="polite">{L["count"][i].format(n=len(NEWS))}</p>'
            f'<div class="ngrid nlist">{grid}</div>'
            f'<div class="nempty" hidden><p>{L["none"][i]}</p><button type="button" class="btn s nreset">{L["reset"][i]}</button></div>'
            f'<p class="nmorew" hidden><button type="button" class="btn s nmore">{L["more"][i]} <small></small></button></p>{sub}</div>'
            + js + NEW_JS + VIEWS_JS + f'<script type="application/ld+json">{_j.dumps(ld, ensure_ascii=False)}</script>')


def feed(i):
    """RSS 2.0 feed of the 30 newest posts in one language (news/feed.xml, en/news/feed.xml, ...)."""
    import datetime as _d
    from email.utils import format_datetime
    def x(s):
        return _hesc(s)
    items = ""
    for n in _ORDER[:30]:
        p = n["date"] + {4: "-01-01", 7: "-01"}.get(len(n["date"]), "")
        dt = format_datetime(_d.datetime(*map(int, p.split("-")), 9, 0, tzinfo=_d.timezone(_d.timedelta(hours=5))))
        url = SITE + LP[i] + psub(n)
        enc = f'<enclosure url="{SITE}photos/{thumb(n["photo"])}" type="image/jpeg" length="{_os.path.getsize(_os.path.join(_ROOT, "photos", thumb(n["photo"])))}"/>' if n.get("photo") and not n["photo"].startswith("http") else ""
        items += (f'<item><title>{x(_plain(n["title"][i]))}</title><link>{url}</link><guid isPermaLink="true">{url}</guid><pubDate>{dt}</pubDate>'
                  f'<category>{x(TAGS[n.get("tag", "announce")][i])}</category><description>{x(_plain(n["text"][i])[:400])}</description>{enc}</item>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
            f'<title>{x(NAME[i])} — {x(SCHOOL[i])}</title><link>{SITE}{LP[i]}news/</link><description>{x(DESC[i])}</description>'
            f'<language>{("kaa", "en", "uz", "ru")[i]}</language><atom:link href="{SITE}{LP[i]}news/feed.xml" rel="self" type="application/rss+xml"/>'
            f'<image><url>{SITE}logo-512.png</url><title>{x(NAME[i])} — {x(SCHOOL[i])}</title><link>{SITE}{LP[i]}news/</link></image>{items}</channel></rss>\n')


def write_feeds(root):
    for i in range(4):
        d = _os.path.join(root, LP[i], "news"); _os.makedirs(d, exist_ok=True)
        with open(_os.path.join(d, "feed.xml"), "w", encoding="utf-8") as fh:
            fh.write(feed(i))


SITE = "https://kegeyliqm.uz/"
SCHOOL = ("Kegeyli rayonı qánigelestirilgen mektebi", "Kegeyli District Specialized School", "Kegeyli tumani ixtisoslashtirilgan maktabi", "Кегейлийская районная специализированная школа")
PRESS = ("Mektep baspasóz xızmeti", "School press office", "Maktab matbuot xizmati", "Пресс-служба школы")
MIN = ("min oqıw", "min read", "daqiqa o‘qish", "мин чтения")
SHARE = ("Bólisiw", "Share", "Ulashish", "Поделиться")
COPY = ("Siltemeni kóshiriw", "Copy link", "Havolani nusxalash", "Копировать ссылку")
COPIED = ("Kóshirildi", "Copied", "Nusxalandi", "Скопировано")
import tprofile as _TPN
_LBJS = _TPN.LB_JS


def _natcert_block(i, href, up, img="news/nietbaeva-natcert-2026", level="B+", total="60.45", pct="93%", test="51.89", written="69.0", valid=("19.11.2029",)*4):
    """Certificate figure for a national-certificate news post (personal code, number and QR are hidden on the image)."""
    H = {"cap": ("Milliy sertifikat (jeke kod, sertifikat nomeri hám QR-kod jasırılǵan). Úlkeytiw ushın basıń.", "National certificate (personal code, certificate number and QR code hidden). Tap to enlarge.",
                 "Milliy sertifikat (shaxsiy kod, sertifikat raqami va QR-kod yashirilgan). Kattalashtirish uchun bosing.", "Национальный сертификат (личный код, номер сертификата и QR-код скрыты). Нажмите, чтобы увеличить."),
         "lvl": ("Dárejesi", "Level", "Darajasi", "Уровень"), "tot": ("Ulıwma ball", "Total score", "Umumiy ball", "Общий балл"),
         "tst": ("Test", "Test", "Test", "Тест"), "wr": ("Jazba jumıs", "Written work", "Yozma ish", "Письменная работа"),
         "val": ("Ámel etiw múddeti", "Valid until", "Amal qilish muddati", "Действует до"), "all": ("Barlıq milliy sertifikatlar", "All national certificates", "Barcha milliy sertifikatlar", "Все национальные сертификаты")}
    facts = "".join(f'<div><small>{H[k][i]}</small><b>{v}</b></div>' for k, v in (("lvl", level), ("tot", f"{total} · {pct}"), ("tst", test), ("wr", written), ("val", valid[i])))
    return (f'<figure class="ncfig"><button type="button" class="ncimg" data-lb="{up}photos/{img}.jpg" data-cap="{H["cap"][i]}" aria-label="{H["cap"][i]}">'
            f'<img src="{up}photos/{img}-t.jpg" alt="{H["cap"][i]}" width="700" height="990" loading="lazy" decoding="async"></button>'
            f'<figcaption>{H["cap"][i]}</figcaption></figure><div class="ncfacts">{facts}</div>'
            f'<p class="btns"><a class="btn s" href="{href("achievements/national/")}">{H["all"][i]} →</a></p>' + _LBJS)

def _champions_block(i, href, up):
    """«Mektep chempionları» (16–17 Dec 2026): key facts, the two teachers with their certificates (tap to enlarge), partners."""
    D = "news/2026-12-17-mektep-chempionlari/"
    H = {"facts": ("Seminar haqqında qısqasha", "The workshop at a glance", "Seminar haqida qisqacha", "Коротко о семинаре"),
         "date": ("Sáne", "Dates", "Sana", "Даты"), "date_v": ("16–17-dekabr 2026", "16–17 December 2026", "2026-yil 16–17-dekabr", "16–17 декабря 2026"),
         "place": ("Orın", "Place", "Joy", "Место"), "place_v": ("Tashkent", "Tashkent", "Toshkent", "Ташкент"),
         "proj": ("Joybar", "Project", "Loyiha", "Проект"), "proj_v": ("«Mektep chempionları», 6-basqısh", "“School Champions”, stage 6", "«Maktab chempionlari», 6-bosqich", "«Школьные чемпионы», 6-й этап"),
         "len": ("Dawamlılıǵı", "Length", "Davomiyligi", "Продолжительность"), "len_v": ("2 kún", "2 days", "2 kun", "2 дня"),
         "who": ("Qatnasıwshılar hám sertifikatlar", "Our participants and their certificates", "Ishtirokchilar va sertifikatlar", "Участницы и их сертификаты"),
         "eng": ("Inglis tili muǵallimi", "English teacher", "Ingliz tili o‘qituvchisi", "Учитель английского языка"),
         "prof": ("Profil", "Profile", "Profil", "Профиль"),
         "cert": ("Sertifikat — úlkeytiw ushın basıń", "Certificate — tap to enlarge", "Sertifikat — kattalashtirish uchun bosing", "Сертификат — нажмите, чтобы увеличить"),
         "org": ("Shólkemlestiriwshiler hám hámkarlar", "Organisers and partners", "Tashkilotchilar va hamkorlar", "Организаторы и партнёры")}
    people = [("nazbergenova-ziyada", ("Ziyada Nazbergenova", "Ziyada Nazbergenova", "Ziyada Nazbergenova", "Зияда Назбергенова"), "cert-nazbergenova"),
              ("amanbaeva-quralay", ("Quralay Amanbaeva", "Kuralay Amanbaeva", "Quralay Amanbaeva", "Куралай Аманбаева"), "cert-amanbaeva")]
    partners = [("Britaniya Keńesi", "British Council", "Britaniya Kengashi", "Британский Совет"),
                ("A. Avloniy atındaǵı Pedagogikalıq sheberlik milliy institutı", "A. Avloniy National Institute of Pedagogical Excellence", "A. Avloniy nomidagi Pedagogik mahorat milliy instituti", "Национальный институт педагогического мастерства имени А. Авлони"),
                ("UK International Development", "UK International Development", "UK International Development", "UK International Development"),
                ("Ózbekstan Respublikası Bilimlendiriw hám ilim-pán ministrligi", "Ministry of Education and Science of Uzbekistan", "O‘zbekiston Respublikasi Ta’lim va ilm-fan vazirligi", "Министерство образования и науки Республики Узбекистан"),
                ("Norvich til bilimlendiriw institutı (NILE)", "Norwich Institute for Language Education (NILE)", "Norvich til ta’limi instituti (NILE)", "Норвичский институт языкового образования (NILE)")]
    ic = {"date": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
          "place": '<path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.500C19 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>',
          "proj": '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0zM17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>',
          "len": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'}
    svg = lambda k: f'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ic[k]}</svg>'
    facts = "".join(f'<div class="mch-f">{svg(k)}<small>{H[k][i]}</small><b>{H[k + "_v"][i]}</b></div>' for k in ("date", "place", "proj", "len"))
    cards = ""
    for s, nm, c in people:
        cap = f'{nm[i]} — {H["cert"][i]}'
        cards += (f'<div class="mch-p"><a class="mch-who" href="{href(f"teachers/{s}/")}"><img src="{up}photos/teachers/{s}-s.jpg" alt="" width="56" height="56" loading="lazy">'
                  f'<span><b>{nm[i]}</b><small>{H["eng"][i]}</small></span><em>{H["prof"][i]} →</em></a>'
                  f'<button type="button" class="mch-c" data-lb="{up}photos/{D}{c}.jpg" data-cap="{cap}" aria-label="{cap}">'
                  f'<img src="{up}photos/{D}{c}-t.jpg" alt="{cap}" width="700" height="496" loading="lazy" decoding="async"><span>{H["cert"][i]}</span></button></div>')
    css = ('<style>.mch{margin:26px 0 8px}.mch h2{font-size:19px;margin:26px 0 12px}'
           '.mch-fs{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}'
           '.mch-f{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--mc,#2a7fd1);border-radius:14px;padding:12px 14px;display:grid;grid-template-columns:auto 1fr;column-gap:10px;align-items:center}'
           '.mch-f svg{grid-row:span 2;color:var(--mc,#2a7fd1)}.mch-f small{color:var(--soft);font-size:12.5px}.mch-f b{font-size:15.5px;line-height:1.3}'
           '.mch-ps{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}'
           '.mch-p{background:var(--card);border:1px solid var(--line);border-radius:18px;overflow:hidden;box-shadow:0 6px 22px rgba(0,0,0,.06)}'
           '.mch-who{display:flex;align-items:center;gap:12px;padding:14px 16px;text-decoration:none;color:var(--ink)}'
           '.mch-who img{width:56px;height:56px;border-radius:50%;object-fit:cover;border:3px solid color-mix(in srgb,var(--mc,#2a7fd1) 35%,transparent)}'
           '.mch-who span{display:flex;flex-direction:column;flex:1;min-width:0}.mch-who small{color:var(--soft)}'
           '.mch-who em{font-style:normal;font-size:14px;color:var(--mc,#2a7fd1);white-space:nowrap}.mch-who:hover b{text-decoration:underline}'
           '.mch-c{display:block;width:100%;border:0;border-top:1px solid var(--line);border-radius:0;padding:0;margin:0;min-height:0;background:none;box-shadow:none;cursor:zoom-in;position:relative;overflow:hidden}'
           '.mch-c img{display:block;width:100%;height:auto;transition:transform .3s}.mch-c:hover img{transform:scale(1.02)}'
           '.mch-c span{position:absolute;left:10px;bottom:10px;background:rgba(0,0,0,.62);color:#fff;font-size:12.5px;padding:4px 10px;border-radius:99px}'
           '.mch-org{display:flex;flex-wrap:wrap;gap:8px;padding:0;margin:0;list-style:none}'
           '.mch-org li{border:1px solid var(--line);background:var(--card);border-radius:99px;padding:6px 14px;font-size:14px}</style>')
    return (f'{css}<section class="mch"><h2>{H["facts"][i]}</h2><div class="mch-fs">{facts}</div>'
            f'<h2>{H["who"][i]}</h2><div class="mch-ps">{cards}</div>'
            f'<h2>{H["org"][i]}</h2><ul class="mch-org">' + "".join(f"<li>{x[i]}</li>" for x in partners) + '</ul></section>')

MORE = ("Basqa jańalıqlar", "More news", "Boshqa yangiliklar", "Другие новости")
PUB = ("Járiyalandı", "Published", "E’lon qilindi", "Опубликовано")

_IC = {
 "tg": '<path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/><path d="M9 13l8-6"/>',
 "fb": '<path d="M15 3h-2.500A3.500 3.500 0 0 0 9 6.500V9H7v3.500h2V21h3.500v-8.500H15l.500-3.500h-3V7a1 1 0 0 1 1-1H15z"/>',
 "wa": '<path d="M20 11.500A8.500 8.500 0 0 1 7.400 19L3.500 20.500 5 16.700A8.500 8.500 0 1 1 20 11.500z"/><path d="M9 8.500c0 3 2.500 5.500 5.500 5.500l1-1.500-2-1-1 .700a4 4 0 0 1-2-2l.700-1-1-2z"/>',
 "x": '<path d="M4 4l16 16M20 4L4 20"/>',
 "ln": '<path d="M10 14a4 4 0 0 0 5.700 0l3-3a4 4 0 0 0-5.700-5.700l-1 1"/><path d="M14 10a4 4 0 0 0-5.700 0l-3 3a4 4 0 0 0 5.700 5.700l1-1"/>',
}
def _i(k, s=18):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_IC[k]}</svg>'


def _mins(t):
    return max(1, round(len(t.split()) / 180))


# ---------- Comments under each post (Supabase). Added to EVERY post automatically; comments appear at once.
# Staff can hide or delete them in portal → Admin → Comments. ----------
_SB = ("https://giktgjvhfsijthmogjna.supabase.co", "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp")
CM = {
 "h": ("Pikirler", "Comments", "Izohlar", "Комментарии"),
 "none": ("Ázirshe pikir joq. Birinshi bolıp jazıń!", "No comments yet. Be the first to write one!", "Hozircha izoh yo‘q. Birinchi bo‘lib yozing!", "Комментариев пока нет. Напишите первым!"),
 "name": ("Atıńız", "Your name", "Ismingiz", "Ваше имя"),
 "body": ("Pikirińiz", "Your comment", "Izohingiz", "Ваш комментарий"),
 "send": ("Jiberiw", "Send", "Yuborish", "Отправить"),
 "note": ("Hújmet penen jazıń. Qaǵıydalarǵa say kelmeytuǵın pikirlerdi mektep óshiriwi múmkin. Siltemeler qabıl etilmeydi.", "Please be respectful. The school may remove comments that break the rules. Links are not allowed.", "Hurmat bilan yozing. Qoidalarga zid izohlarni maktab o‘chirishi mumkin. Havolalar qabul qilinmaydi.", "Пишите уважительно. Школа может удалить комментарии, нарушающие правила. Ссылки не допускаются."),
 "ok": ("Raxmet! Pikirińiz járiyalandı.", "Thank you! Your comment has been published.", "Rahmat! Izohingiz e’lon qilindi.", "Спасибо! Ваш комментарий опубликован."),
 "busy": ("Kóp pikir jiberildi. Birneshe minuttan keyin qaytadan urınıp kóriń.", "Too many comments right now. Please try again in a few minutes.", "Hozir izohlar juda ko‘p. Bir necha daqiqadan keyin qayta urinib ko‘ring.", "Слишком много комментариев. Попробуйте через несколько минут."),
 "err": ("Jiberilmedi. Keyinirek qaytadan urınıp kóriń.", "Could not send. Please try again later.", "Yuborilmadi. Keyinroq qayta urinib ko‘ring.", "Не удалось отправить. Попробуйте позже."),
 "links": ("Pikirde siltemeler bolmawı kerek.", "Please remove links from your comment.", "Izohda havolalar bo‘lmasligi kerak.", "Уберите ссылки из комментария."),
 "school": ("Mektep juwabı", "Answer from the school", "Maktab javobi", "Ответ школы"),
 "reply": ("Juwap beriw", "Reply", "Javob berish", "Ответить"),
 "replying": ("Juwap: {n}", "Replying to {n}", "Javob: {n}", "Ответ: {n}"),
 "reply_ph": ("Juwabıńızdı jazıń…", "Write your reply…", "Javobingizni yozing…", "Напишите ответ…"),
 "cancel": ("Biykar etiw", "Cancel", "Bekor qilish", "Отмена"),
 "like": ("Unadı", "Like", "Yoqdi", "Нравится"),
 "edit": ("Ózgertiw", "Edit", "Tahrirlash", "Изменить"),
 "save": ("Saqlaw", "Save", "Saqlash", "Сохранить"),
 "del": ("Óshiriw", "Delete", "O‘chirish", "Удалить"),
 "del_q": ("Pikirińizdi óshiresiz be?", "Delete your comment?", "Izohingizni o‘chirasizmi?", "Удалить ваш комментарий?"),
 "deleted": ("Bul pikir avtorı tárepinen óshirildi.", "This comment was deleted by its author.", "Bu izoh muallif tomonidan o‘chirildi.", "Комментарий удалён автором."),
 "edited": ("ózgertilgen", "edited", "tahrirlangan", "изменено"),
 "you": ("siz", "you", "siz", "вы"),
 "report": ("Shaǵım etiw", "Report", "Shikoyat qilish", "Пожаловаться"),
 "report_q": ("Bul pikir qaǵıydalarǵa say kelmey me? Mektepke xabar beriledi.", "Report this comment to the school as breaking the rules?", "Bu izoh qoidalarga zidmi? Maktabga xabar beriladi.", "Пожаловаться школе на этот комментарий?"),
 "reported": ("Raxmet, mektepke xabar berildi.", "Thanks, the school has been told.", "Rahmat, maktabga xabar berildi.", "Спасибо, школа уведомлена."),
 "staff": ("Mektep", "School", "Maktab", "Школа"),
 "staff_t": ("Mektep xızmetkeri", "School staff", "Maktab xodimi", "Сотрудник школы"),
 "as_staff": ("Siz mektep atınan jazasız: {n}", "You are writing on behalf of the school: {n}", "Siz maktab nomidan yozasiz: {n}", "Вы пишете от имени школы: {n}"),
 "more_r": ("Taǵı {n} juwaptı kórsetiw", "Show {n} more replies", "Yana {n} ta javobni ko‘rsatish", "Показать ещё ответов: {n}"),
 "sort": ("Tártip", "Sort", "Tartib", "Порядок"),
 "s_old": ("Eski aldın", "Oldest first", "Avval eskilari", "Сначала старые"),
 "s_new": ("Jańa aldın", "Newest first", "Avval yangilari", "Сначала новые"),
 "s_top": ("Eń qızıqlı", "Most popular", "Eng mashhur", "Популярные"),
 "fresh": ("Jańa pikirler bar — kórsetiw", "New comments — show them", "Yangi izohlar bor — ko‘rsatish", "Новые комментарии — показать"),
 "now": ("házir", "just now", "hozir", "только что"),
 "min": ("{n} min aldın", "{n} min ago", "{n} daqiqa oldin", "{n} мин назад"),
 "hour": ("{n} saat aldın", "{n} h ago", "{n} soat oldin", "{n} ч назад"),
 "day": ("{n} kún aldın", "{n} d ago", "{n} kun oldin", "{n} дн. назад"),
 "bad_name": ("Óz atıńızdı jazıń.", "Please use your own name.", "O‘z ismingizni yozing.", "Укажите своё имя."),
 "need_name": ("Atıńızdı jazıń.", "Please write your name.", "Ismingizni yozing.", "Укажите имя."),
 "too_late": ("Pikirdi tek 15 minut ishinde ózgertiw múmkin.", "Comments can only be edited within 15 minutes.", "Izohni faqat 15 daqiqa ichida tahrirlash mumkin.", "Комментарий можно изменить только в течение 15 минут."),
 "kb": ("Ctrl+Enter — jiberiw", "Ctrl+Enter to send", "Ctrl+Enter — yuborish", "Ctrl+Enter — отправить"),
}


_CM_JS = None


def comments(n, i, post=None):
    """Comment section (threads, replies, likes, own edit/delete, reports, staff badge). Logic: _src/comments.js."""
    import json as _j
    global _CM_JS
    if _CM_JS is None:
        _CM_JS = open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "comments.js"), encoding="utf-8").read()
    tx = {k: v[i] for k, v in CM.items()}
    sort = (f'<label class="ncm-sortl" hidden><select class="ncm-sort" aria-label="{tx["sort"]}">'
            f'<option value="old">{tx["s_old"]}</option><option value="new">{tx["s_new"]}</option><option value="top">{tx["s_top"]}</option></select></label>')
    txj = _j.dumps(tx, ensure_ascii=False).replace("</", "<\\/")
    return (f'<section class="ncm" id="comments" data-post="{post or slug(n)}" data-lang="{("kaa", "en", "uz", "ru")[i]}">'
            f'<div class="ncm-top"><h2>{tx["h"]} <span class="ncm-n" hidden></span></h2>{sort}</div>'
            f'<button type="button" class="ncm-fresh" hidden>{tx["fresh"]}</button>'
            f'<div class="ncm-list" aria-live="polite"></div>'
            f'<form class="ncm-f ncm-main-f" novalidate><p class="ncm-me" hidden></p><div class="ncm-row"><label><span>{tx["name"]}</span><input name="n" maxlength="60" required autocomplete="name"></label></div>'
            f'<label><span>{tx["body"]}</span><textarea name="b" rows="4" maxlength="1000" required></textarea></label>'
            f'<input name="w" tabindex="-1" autocomplete="off" aria-hidden="true" class="ncm-hp">'
            f'<div class="ncm-act"><button class="btn p" type="submit">{tx["send"]}</button><small class="ncm-cc"></small><small class="ncm-kb">{tx["kb"]}</small></div>'
            f'<small class="ncm-note">{tx["note"]}</small><p class="ncm-msg" role="status" hidden></p></form></section>'
            f'<script type="application/json" id="ncm-tx">{txj}</script>'
            f'<script>{_CM_JS}</script>')


def page(sub, i, up, href):
    import json as _j
    from urllib.parse import quote
    n = PSUBS[sub]; tg = n.get("tag", "announce")
    url = SITE + LP[i] + psub(n); qt = quote(n["title"][i]); qu = quote(url)
    ph = f'<figure class="npph"><img src="{_p(n["photo"], up)}" alt="{n["title"][i]}"></figure>' if n.get("photo") else ""
    paras = "".join(f"<p>{x}</p>" for x in n["text"][i].split("\n\n"))
    vid = (f'<div class="nvid{" short" if n.get("short") else ""}"><iframe src="https://www.youtube-nocookie.com/embed/{n["video"]}" title="{n["title"][i]}" loading="lazy" '
           f'referrerpolicy="strict-origin-when-cross-origin" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>') if n.get("video") else ""
    gal = ""
    if n.get("gallery"):
        gal = ('<div class="ngal">' + "".join(
            f'<button type="button" class="ngi" data-lb="{_p(g, up)}{n.get("gext", ".jpg")}" data-cap="{n["title"][i]} · {k + 1}/{len(n["gallery"])}" aria-label="{n["title"][i]} — {k + 1}">'
            f'<img src="{n["gallery_t"][k] if n.get("gallery_t") else _p(g, up) + n.get("gext_t", "-t.jpg")}" alt="{n["title"][i]} — {k + 1}" loading="lazy" decoding="async"></button>' for k, g in enumerate(n["gallery"])) + '</div>')
    extra = (f'<a class="btn p" href="{href(n["link"])}">{n["link_t"][i]} →</a>' if n.get("link") else "") + \
            (f'<a class="btn s" href="{href(n["link2"])}">{n["link2_t"][i]} →</a>' if n.get("link2") else "") + \
            (f'<a class="btn p" href="{n["url_more"]}" rel="noopener" target="_blank">{_NLV.MORE[i]} ↗</a>' if n.get("url_more") else "") + \
            (f'<a class="btn s" href="{n["url"]}" rel="noopener" target="_blank">{ORIG[i]} →</a>' if n.get("url") else "")
    byline = (f'<div class="nby"><img src="{up}logo-80.png" alt="" width="44" height="44"><div><b>{PRESS[i]}</b><span>{SCHOOL[i]}</span></div>'
              f'<div class="nbymeta"><span>{PUB[i]}: <time datetime="{n["date"]}">{fmt(n["date"], i)}</time></span><span>{_mins(n["text"][i])} {MIN[i]}</span>{views(n, i)}</div></div>')
    shares = [("tg", "Telegram", f"https://t.me/share/url?url={qu}&text={qt}"), ("fb", "Facebook", f"https://www.facebook.com/sharer/sharer.php?u={qu}"),
              ("wa", "WhatsApp", f"https://wa.me/?text={qt}%20{qu}"), ("x", "X", f"https://twitter.com/intent/tweet?url={qu}&text={qt}")]
    share = (f'<div class="nshare"><span>{SHARE[i]}</span>' + "".join(f'<a class="ns-{k}" href="{h}" target="_blank" rel="noopener" aria-label="{lab}" title="{lab}">{_i(k)}</a>' for k, lab, h in shares)
             + f'<button type="button" class="ns-ln" data-u="{url}" data-ok="{COPIED[i]}" title="{COPY[i]}" aria-label="{COPY[i]}">{_i("ln")}</button></div>')
    k = _ORDER.index(n); newer = _ORDER[k - 1] if k else None; older = _ORDER[k + 1] if k + 1 < len(_ORDER) else None
    nav = ('<nav class="spnav">' + (f'<a href="{href(psub(older))}"><small>← {PREV[i]}</small><b>{older["title"][i]}</b></a>' if older else "<span></span>")
           + (f'<a class="r" href="{href(psub(newer))}"><small>{NEXT[i]} →</small><b>{newer["title"][i]}</b></a>' if newer else "<span></span>") + '</nav>')
    rel = [x for x in _ORDER if x is not n and x.get("tag") == tg][:3]
    rel += [x for x in _ORDER if x is not n and x not in rel][:3 - len(rel)]
    relh = "".join(f'<a class="nrel" href="{href(psub(x))}">' + (f'<img src="{_p(x.get("photo_t", x["photo"]), up)}" alt="" loading="lazy">' if x.get("photo") else "")
                   + f'<span><time>{fmt(x["date"], i)}</time><b>{x["title"][i]}</b></span></a>' for x in rel)
    ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": n["title"][i][:110], "datePublished": n["date"],
          "inLanguage": ("kaa", "en", "uz", "ru")[i], "mainEntityOfPage": url,
          "author": {"@type": "Organization", "name": SCHOOL[i], "url": SITE},
          "publisher": {"@type": "Organization", "name": SCHOOL[i], "logo": {"@type": "ImageObject", "url": SITE + "logo.png"}}}
    if n.get("photo"):
        ld["image"] = n["photo"] if n["photo"].startswith("http") else SITE + "photos/" + n["photo"]
    js = ('<script>(function(){var b=document.querySelector(".ns-ln");if(!b)return;b.onclick=function(){var u=b.dataset.u;'
          '(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){b.classList.add("ok");b.title=b.dataset.ok;setTimeout(function(){b.classList.remove("ok")},1800)}).catch(function(){prompt("",u)})}})();</script>')
    return (f'<article class="npost" style="--mc:{TAGCOL[tg]}"><div class="nmeta"><span class="ntag"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{TAGICON[tg]}</svg>{TAGS[tg][i]}</span></div>'
            f'{byline}{ph}<div class="nptext">{paras}</div>' + ((n["html"](i, href, up) if getattr(n["html"], "__code__", None) and n["html"].__code__.co_argcount == 3 else n["html"](i, href)) if n.get("html") else "") + f'{vid}{gal}' + (f'<p class="btns">{extra}</p>' if extra else "") + share + '</article>'
            + comments(n, i) + nav + (f'<section class="nmore"><h2>{MORE[i]}</h2><div class="nrels">{relh}</div></section>' if relh else "")
            + f'<p class="btns nback"><a class="btn s" href="{href("news/")}">← {BACK[i]}</a></p>'
            + f'<script type="application/ld+json">{_j.dumps(ld, ensure_ascii=False)}</script>' + js + VIEWS_JS + (_LBJS if gal else ""))
