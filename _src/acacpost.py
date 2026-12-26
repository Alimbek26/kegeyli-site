# News post of 26 December 2026: guide to International ACAC, the world association of university admission counsellors.
# block() draws the whole guide under the short text: countdown to the dues waiver, map centred on Kegeyli, two ways to join,
# document checklist, letter to copy, grants, calendar, questions (prefix iac-, own styles and script, nothing in style.css).
# Facts were read on 26 Dec 2026 on internationalacac.org (membership, waiver form, conference, institutes, grants). No logo here.
# Map: _src/data/world-from-kegeyli.txt = Natural Earth land (public domain), azimuthal equidistant, centre 42.78 N 59.61 E, edge
# 125 degrees = 300 px, so distances from Kegeyli are true. Picture photos/news/international-acac.jpg: _src/tools/acac_poster.py
import os

L = lambda a, b, c, d: (a, b, c, d)
W = "https://www.internationalacac.org/"
G = "https://internationalassociationforcollegeadmissioncounseling.growthzoneapp.com/ap/"
APPLY, WAIVE, AGREE = "https://members.internationalacac.org/ap/Membership/Application/jpGG6Zpk", G + "Form/FillV2/rZWjAsnp", G + "CloudFile/Download/P1zRo4AL"
LAND = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "world-from-kegeyli.txt")).read()
# id, x, y, km from Kegeyli, place, when, what
PLACES = [
 ("ham", 202, 117, 9650, L("Gamilton, Kanada", "Hamilton, Canada", "Hamilton, Kanada", "Гамильтон, Канада"), L("13–15-iyul 2027", "13–15 July 2027", "2027-yil 13–15-iyul", "13–15 июля 2027"),
  L("Jıllıq konferenciya, MakMaster universiteti. Dizimnen ótiw martta ashıladı.", "Annual conference at McMaster University. Registration opens in March.", "Yillik konferensiya, MakMaster universiteti. Ro‘yxatdan o‘tish martda ochiladi.", "Ежегодная конференция, Университет Макмастера. Регистрация открывается в марте.")),
 ("edi", 225, 235, 4600, L("Edinburg, Shotlandiya", "Edinburgh, Scotland", "Edinburg, Shotlandiya", "Эдинбург, Шотландия"), L("29-aprel – 1-may 2027", "29 April – 1 May 2027", "2027-yil 29-aprel – 1-may", "29 апреля – 1 мая 2027"),
  L("Evropa aymaqlıq institutı. Orınlar tolǵan, tek kútiw dizimi bar.", "Europe Regional Institute. It is full; there is only a wait list.", "Yevropa mintaqaviy instituti. Joylar to‘lgan, faqat kutish ro‘yxati bor.", "Европейский региональный институт. Мест нет, есть только лист ожидания.")),
 ("ind", 337, 345, 2700, L("Indor, Hindstan", "Indore, India", "Indor, Hindiston", "Индор, Индия"), L("18–20-oktyabr 2026 (ótti)", "18–20 October 2026 (over)", "2026-yil 18–20-oktabr (o‘tdi)", "18–20 октября 2026 (прошёл)"),
  L("Biziń aymaqtıń — Qubla hám Oraylıq Aziyanıń — sońǵı institutı.", "The latest institute of our own region, South and Central Asia.", "Bizning mintaqamiz — Janubiy va Markaziy Osiyoning — so‘nggi instituti.", "Последний институт нашего региона — Южной и Центральной Азии.")),
 ("han", 403, 327, 4900, L("Xanoy, Vetnam", "Hanoi, Vietnam", "Xanoy, Vyetnam", "Ханой, Вьетнам"), L("9–11-aprel 2026 (ótti)", "9–11 April 2026 (over)", "2026-yil 9–11-aprel (o‘tdi)", "9–11 апреля 2026 (прошёл)"),
  L("Shıǵıs Aziya, Qubla-Shıǵıs Aziya hám Okeaniya institutı.", "Institute for East Asia, Southeast Asia and Oceania.", "Sharqiy Osiyo, Janubi-Sharqiy Osiyo va Okeaniya instituti.", "Институт Восточной и Юго-Восточной Азии и Океании.")),
 ("san", 114, 87, 13100, L("San-Xose, Kosta-Rika", "San José, Costa Rica", "San-Xose, Kosta-Rika", "Сан-Хосе, Коста-Рика"), L("30-sentyabr – 2-oktyabr 2026 (ótti)", "30 September – 2 October 2026 (over)", "2026-yil 30-sentabr – 2-oktabr (o‘tdi)", "30 сентября – 2 октября 2026 (прошёл)"),
  L("Amerika institutı.", "Institute for the Americas.", "Amerika instituti.", "Институт стран Америки.")),
 ("hal", 185, 149, 8800, L("Galifaks, Kanada", "Halifax, Canada", "Galifaks, Kanada", "Галифакс, Канада"), L("11–13-iyul 2028", "11–13 July 2028", "2028-yil 11–13-iyul", "11–13 июля 2028"),
  L("2028-jılǵı jıllıq konferenciya, eki universitet birge qabıllaydı.", "Annual conference of 2028, hosted by two universities together.", "2028-yilgi yillik konferensiya, uni ikki universitet birga qabul qiladi.", "Ежегодная конференция 2028 года, её принимают сразу два университета.")),
]
MAIL = """Dear [name],

My name is [your name]. I am the school counselor at [school name] in Uzbekistan, where I help students in grades 9 to 11 apply to universities.

I would like to join International ACAC and apply for the 2027 membership dues waiver. The form asks for the name, institution and email of a current member as a reference. You know my work from [how you know each other].

Would you be willing to be my reference? I can send you a short description of my work and our school profile.

The waiver closes on 14 April 2027, so I hope to apply by [date].

Thank you for considering it.

[your name]
[position, school, school website]"""
T = {
 "left": L("kún qaldı", "days left", "kun qoldi", "дней осталось"),
 "over": L("2027-jılǵı arza qabıllaw tamamlandı", "Applications for 2027 are closed", "2027-yilgi ariza qabuli tugadi", "Приём заявок на 2027 год завершён"),
 "dl": L("Tólemsiz aǵzalıqqa arza: 14-aprel 2027-jılǵa shekem", "Free membership: apply by 14 April 2027", "Bepul a’zolikka ariza: 2027-yil 14-aprelgacha", "Бесплатное членство: заявка до 14 апреля 2027"),
 "dl2": L("Arzalar kelgen tártipte kórip shıǵıladı, jılına 50 orınǵa shekem. Erterek jibergen jaqsı.", "Applications are read as they arrive, up to 50 places a year. Earlier is better.", "Arizalar kelgan tartibda ko‘riladi, yiliga 50 o‘ringacha. Ertaroq yuborgan ma’qul.", "Заявки рассматривают по мере поступления, до 50 мест в год. Лучше подать раньше."),
 "f": L([("4 000+", "aǵza"), ("140+", "mámleket"), ("2 600+", "mektep, universitet hám shólkem"), ("$61", "mektep xızmetkeri ushın bir jıllıq tólem")],
        [("4,000+", "members"), ("140+", "countries"), ("2,600+", "schools, universities and organisations"), ("$61", "a year for a school employee")],
        [("4 000+", "a’zo"), ("140+", "mamlakat"), ("2 600+", "maktab, universitet va tashkilot"), ("$61", "maktab xodimi uchun bir yillik to‘lov")],
        [("4 000+", "членов"), ("140+", "стран"), ("2 600+", "школ, вузов и организаций"), ("$61", "в год для сотрудника школы")]),
 "h_what": L("Bul ne?", "What is it?", "Bu nima?", "Что это?"),
 "what": L("International ACAC — oqıwshılarǵa universitetke tapsırıwda járdem beretuǵın adamlardıń xalıqaralıq birlespesi. Bir tárepte mektep másláhátshileri, ekinshi tárepte universitetlerdiń qabıllaw xızmetkerleri: olar bir-birin tabadı, tájiriybe almasadı hám ádep qaǵıydalarına boysınadı. Ol AQSHtaǵı NACAC birlespesi menen baylanıslı.",
           "International ACAC is the worldwide association of people who help students apply to university. School counsellors are on one side and university admissions officers on the other: they find each other, share experience and follow the same ethical rules. It is an affiliate of NACAC, the American association.",
           "International ACAC — o‘quvchilarga universitetga topshirishda yordam beradigan insonlarning xalqaro birlashmasi. Bir tomonda maktab maslahatchilari, ikkinchi tomonda universitetlarning qabul xodimlari: ular bir-birini topadi, tajriba almashadi va odob qoidalariga amal qiladi. U AQSHdagi NACAC birlashmasi bilan bog‘langan.",
           "International ACAC — международная ассоциация тех, кто помогает ученикам поступать в университеты. С одной стороны школьные консультанты, с другой — сотрудники приёмных комиссий: они находят друг друга, делятся опытом и соблюдают общие этические правила. Она связана с американской ассоциацией NACAC."),
 "not": L("Aǵza bolatuǵın — mektep emes, adam. Oqıwshılar aǵza bolmaydı, birlespe olardı oqıwǵa qabıllamaydı hám stipendiya bermeydi. Payda oqıwshıǵa másláhátshiniń bilimi hám tanısları arqalı jetedi.",
          "Membership belongs to a person, not to a school. Students do not join, and the association does not admit them anywhere or give them scholarships. They benefit through what their counsellor learns and whom their counsellor knows.",
          "A’zo bo‘ladigan — maktab emas, inson. O‘quvchilar a’zo bo‘lmaydi, birlashma ularni o‘qishga qabul qilmaydi va stipendiya bermaydi. Foyda o‘quvchiga maslahatchining bilimi va tanishlari orqali yetadi.",
          "Членом становится человек, а не школа. Ученики не вступают, ассоциация никуда их не зачисляет и стипендий не даёт. Польза доходит до них через знания и связи консультанта."),
 "h_map": L("Dúnya Kegeyliden qaraǵanda", "The world seen from Kegeyli", "Dunyo Kegeylidan qaraganda", "Мир, если смотреть из Кегейли"),
 "map_p": L("Kartanıń orayında — biziń mektep. Aralıqlar haqıyqıy. Ushırasıw ótetuǵın qalanı tańlań.", "Our school is at the centre of the map and the distances are true. Choose a city where members meet.", "Xarita markazida — bizning maktab. Masofalar haqiqiy. Uchrashuv o‘tadigan shaharni tanlang.", "В центре карты — наша школа, расстояния настоящие. Выберите город, где встречаются члены ассоциации."),
 "keg": L("Kegeyli", "Kegeyli", "Kegeyli", "Кегейли"), "km": L("km", "km", "km", "км"),
 "from": L("Kegeyliden shama menen", "from Kegeyli, about", "Kegeylidan taxminan", "от Кегейли, примерно"),
 "map_n": L("Konferenciya hám institutlarǵa tek aǵzalar qatnasadı. 2027-jıldıń ekinshi yarımında Jaqın Shıǵıs hám Arqa Afrikada, sonday-aq Saxaradan qubladaǵı Afrikada da institut boladı, orınları ele aytılmaǵan.",
            "Only members can attend the conference and the institutes. Institutes in the Middle East and North Africa and in Sub-Saharan Africa are also planned for the second half of 2027; their places are not announced yet.",
            "Konferensiya va institutlarga faqat a’zolar qatnashadi. 2027-yilning ikkinchi yarmida Yaqin Sharq va Shimoliy Afrikada hamda Sahroi Kabirdan janubdagi Afrikada ham institut bo‘ladi, joylari hali aytilmagan.",
            "На конференцию и институты допускаются только члены. На вторую половину 2027 года намечены институты на Ближнем Востоке и в Северной Африке, а также в Африке южнее Сахары; места пока не объявлены."),
 "h_ben": L("Aǵza ne aladı?", "What does a member get?", "A’zo nima oladi?", "Что получает член ассоциации?"),
 "ben": [
  (L("Aǵzalar dizimi", "Member directory", "A’zolar ro‘yxati", "Справочник членов"), L("Universitettiń qabıllaw xızmetkerin atı boyınsha tawıp, oǵan tikkeley jazıwǵa boladı.", "Find a university’s admissions officer by name and write to them directly.", "Universitetning qabul xodimini ismi bo‘yicha topib, unga to‘g‘ridan-to‘g‘ri yozish mumkin.", "Можно найти сотрудника приёмной комиссии по имени и написать ему напрямую.")),
  (L("Jabıq Facebook toparı", "Closed Facebook group", "Yopiq Facebook guruhi", "Закрытая группа Facebook"), L("Qıyın soraw berseńiz, basqa mámleketlerdegi másláhátshiler juwap beredi.", "Ask a hard question and counsellors in other countries answer.", "Qiyin savol bersangiz, boshqa mamlakatlardagi maslahatchilar javob beradi.", "На трудный вопрос отвечают консультанты из других стран.")),
  (L("Vebinarlar hám jazıwları", "Webinars and recordings", "Vebinarlar va yozuvlari", "Вебинары и записи"), L("Másláhátshiler hám universitetler ótkergen sabaqlardı qálegen waqıtta kóriwge boladı.", "Sessions by counsellors and universities, to watch at any time.", "Maslahatchilar va universitetlar o‘tkazgan darslarni istalgan vaqtda ko‘rish mumkin.", "Занятия консультантов и вузов можно смотреть в любое время.")),
  (L("Tálimger jılı", "Mentor Year", "Ustoz yili", "Год с наставником"), L("Tájiriybeli másláhátshi menen bir jıl jeke islesiw. Aǵza bolǵanıńızǵa bir jıldan asqan bolıwı kerek.", "A year of one-to-one work with an experienced colleague. For people who have been members for at least a year.", "Tajribali hamkasb bilan bir yil yakkama-yakka ishlash. A’zo bo‘lganingizga kamida bir yil bo‘lishi kerak.", "Год личной работы с опытным коллегой. Для тех, кто состоит в ассоциации не меньше года.")),
  (L("Konferenciya", "Conference", "Konferensiya", "Конференция"), L("50 den aslam sabaq, universitetler hám másláhátshiler jármeńkeleri, jańa baslaǵanlar ushın arnawlı kurs.", "More than 50 sessions, fairs of universities and counsellors, and a special course for beginners.", "50 dan ortiq mashg‘ulot, universitetlar va maslahatchilar yarmarkalari, yangi boshlaganlar uchun maxsus kurs.", "Более 50 занятий, ярмарки вузов и консультантов, отдельный курс для начинающих.")),
  (L("Grantlar", "Grants", "Grantlar", "Гранты"), L("Konferenciyaǵa barıw yamasa óz joybarıńızdı ótkeriw ushın qarjı. Tolıǵıraq tómende.", "Money to attend the conference or run your own project. Details below.", "Konferensiyaga borish yoki o‘z loyihangizni o‘tkazish uchun mablag‘. Batafsil quyida.", "Деньги на поездку на конференцию или на свой проект. Подробнее ниже.")),
 ],
 "h_two": L("Aǵza bolıwdıń eki jolı", "Two ways to join", "A’zo bo‘lishning ikki yo‘li", "Два способа вступить"),
 "ways": [
  ("$0", L("Tólemnen azat etiw", "Dues waiver", "To‘lovdan ozod etish", "Освобождение от взноса"),
   L(["Qarjı tosqınlıq bolǵan másláhátshiler ushın", "Házirgi bir aǵzanıń atı, mekemesi hám emailı kerek", "Direktor da qol qoyatuǵın kelisim júkletiledi", "Bir jılǵa beriledi, kóbi menen 3 márte alıwǵa boladı", "14-aprel 2027-jılǵa shekem"],
     ["For counsellors who cannot join because of money", "Needs the name, institution and email of a current member", "Needs an agreement signed by your head teacher too", "Lasts one year; you can get it up to 3 times", "Open until 14 April 2027"],
     ["Mablag‘ to‘sqinlik qilayotgan maslahatchilar uchun", "Hozirgi bir a’zoning ismi, muassasasi va emaili kerak", "Direktor ham imzolaydigan kelishuv yuklanadi", "Bir yilga beriladi, ko‘pi bilan 3 marta olish mumkin", "2027-yil 14-aprelgacha"],
     ["Для консультантов, которым мешают деньги", "Нужны имя, организация и email действующего члена", "Нужно соглашение, подписанное и вами, и директором", "Даётся на год, получить можно до 3 раз", "До 14 апреля 2027 года"]),
   L("Arza formasın ashıw", "Open the waiver form", "Ariza shaklini ochish", "Открыть форму"), WAIVE),
  ("$61", L("Ápiwayı aǵzalıq", "Ordinary membership", "Oddiy a’zolik", "Обычное членство"),
   L(["Mektepte islep, aylıq alatuǵın hárkim ushın", "Tólem arza jiberilgende birden sorap alınadı", "Karta, chek yamasa bank arqalı tólenedi", "Tekseriw 2–4 hápte dawam etedi", "2027-jıl 31-dekabrge shekem jaramlı"],
     ["For anyone who is paid to work at a school", "Payment is asked for as soon as you send the form", "Pay by card, cheque or bank transfer", "The check takes 2 to 4 weeks", "Valid until 31 December 2027"],
     ["Maktabda ishlab, maosh oladigan har kim uchun", "To‘lov ariza yuborilishi bilan so‘raladi", "Karta, chek yoki bank orqali to‘lanadi", "Tekshiruv 2–4 hafta davom etadi", "2027-yil 31-dekabrgacha amal qiladi"],
     ["Для всех, кто работает в школе и получает зарплату", "Оплату просят сразу после отправки формы", "Картой, чеком или банковским переводом", "Проверка занимает 2–4 недели", "Действует до 31 декабря 2027 года"]),
   L("Aǵzalıq formasın ashıw", "Open the membership form", "A’zolik shaklini ochish", "Открыть форму"), APPLY),
 ],
 "h_list": L("Hújjetlerdi tayarlań", "Get your papers ready", "Hujjatlarni tayyorlang", "Подготовьте документы"),
 "list_p": L("Tayar bolǵanların belgileń. Belgiler tek usı brauzerde saqlanadı.", "Tick what is ready. The ticks are kept only in this browser.", "Tayyor bo‘lganlarini belgilang. Belgilar faqat shu brauzerda saqlanadi.", "Отмечайте готовое. Отметки хранятся только в этом браузере."),
 "ready": L("tayar", "ready", "tayyor", "готово"),
 "list": [
  L("Mektep domenindegi email (jeke Gmail tekseriwdi uzaytadı)", "An email address of the school (a personal Gmail slows the check)", "Maktab domenidagi email (shaxsiy Gmail tekshiruvni cho‘zadi)", "Почта на школьном домене (личный Gmail замедляет проверку)"),
  L("Mektep profili: mektep haqqında 1–2 betlik inglisshe hújjet", "School profile: one or two pages in English about the school", "Maktab profili: maktab haqida 1–2 betlik inglizcha hujjat", "Профиль школы: 1–2 страницы о школе на английском"),
  L("Atıńız sol profilde yamasa mektep saytında jazılǵan. Bolmasa — direktordan jumıs ornı haqqında xat", "Your name in that profile or on the school website; if not, a letter from the head confirming your job", "Ismingiz shu profilda yoki maktab saytida yozilgan. Bo‘lmasa — direktordan ish joyi haqida xat", "Ваше имя в этом профиле или на сайте школы; если нет — письмо директора о вашей должности"),
  L("Mektep rásmiy tán alınǵanın kórsetetuǵın inglisshe hújjet (soralıwı múmkin)", "Proof in English that the school is officially recognised (they may ask for it)", "Maktab rasman tan olinganini ko‘rsatadigan inglizcha hujjat (so‘ralishi mumkin)", "Документ на английском об официальном признании школы (могут запросить)"),
  L("Usınıs beretuǵın aǵza (tólemsiz jol ushın)", "A member who will be your reference (for the free way)", "Tavsiya beradigan a’zo (bepul yo‘l uchun)", "Член ассоциации, который вас рекомендует (для бесплатного пути)"),
  L("Siz hám direktor qol qoyǵan kelisim, 20 MB qa shekem (tólemsiz jol ushın)", "The agreement signed by you and the head, up to 20 MB (for the free way)", "Siz va direktor imzolagan kelishuv, 20 MB gacha (bepul yo‘l uchun)", "Соглашение с подписями вашей и директора, до 20 МБ (для бесплатного пути)"),
 ],
 "agree": L("Kelisim blankasın júklep alıw", "Download the agreement form", "Kelishuv blankasini yuklab olish", "Скачать бланк соглашения"),
 "h_step": L("Tólemsiz jol: bes qádem", "The free way in five steps", "Bepul yo‘l: besh qadam", "Бесплатный путь: пять шагов"),
 "steps": [
  (L("Usınıs beretuǵın aǵzanı tabıń", "Find a member to be your reference", "Tavsiya beradigan a’zoni toping", "Найдите члена, который вас рекомендует"), L("Eń kóp waqıt alatuǵın qádem usı, sonlıqtan onnan baslań. Tómende tayar xat bar.", "This step takes the longest, so begin here. There is a ready letter below.", "Eng ko‘p vaqt oladigan qadam shu, shuning uchun undan boshlang. Quyida tayyor xat bor.", "Это самый долгий шаг, начните с него. Ниже есть готовое письмо.")),
  (L("Kelisimge qol qoydırıń", "Have the agreement signed", "Kelishuvni imzolating", "Подпишите соглашение"), L("Blankanı basıp shıǵarıń, ózińiz hám direktor qol qoysın, keyin skaner qılıń.", "Print the form, sign it with your head teacher, then scan it.", "Blankani chop eting, o‘zingiz va direktor imzolasin, keyin skaner qiling.", "Распечатайте бланк, подпишите вместе с директором и отсканируйте.")),
  (L("Juwaplardı aldın ala jazıń", "Write your answers first", "Javoblarni oldindan yozing", "Заранее напишите ответы"), L("Forma sorawları: ne ushın arza beresiz, aldın aǵza bolǵansız ba, ne úyrenbekshisiz, basqa qarjı izledińiz be.", "The form asks why you are applying, whether you were a member before, what you hope to gain, and whether you looked for other funding.", "Shakl savollari: nega ariza berasiz, avval a’zo bo‘lganmisiz, nimani o‘rganmoqchisiz, boshqa mablag‘ izladingizmi.", "В форме спросят: зачем вам членство, состояли ли вы раньше, чему хотите научиться и искали ли другие средства.")),
  (L("Formanı toltırıń", "Fill in the form", "Shaklni to‘ldiring", "Заполните форму"), L("Aymaq qatarında “South & Central Asia” tańlań: Ózbekstan sol jerge kiredi.", "Choose “South & Central Asia” as the region: Uzbekistan belongs there.", "Mintaqa qatorida “South & Central Asia”ni tanlang: O‘zbekiston shu yerga kiradi.", "В поле «регион» выберите South & Central Asia: Узбекистан относится туда.")),
  (L("Juwaptı kútiń", "Wait for the answer", "Javobni kuting", "Ждите ответа"), L("Arzalar 14-aprelge shekem izbe-iz kórip shıǵıladı. Soraw bolsa: Membership@InternationalACAC.org.", "Applications are read one after another until 14 April. Questions: Membership@InternationalACAC.org.", "Arizalar 14-aprelgacha ketma-ket ko‘riladi. Savol bo‘lsa: Membership@InternationalACAC.org.", "Заявки рассматривают по очереди до 14 апреля. Вопросы: Membership@InternationalACAC.org.")),
 ],
 "h_ref": L("Usınıs beretuǵın aǵzanı qalay tabıwǵa boladı?", "How do you find a reference?", "Tavsiya beradigan a’zoni qanday topish mumkin?", "Где найти рекомендателя?"),
 "ref": L(["Siz xat jazısqan universitet qabıllaw xızmetkerlerinen aǵza ekenin sorań.", "Ózbekstan hám qońsı mámleketlerdegi xalıqaralıq mektep másláhátshilerine jazıń.", "Sizdi oqıtqan trenerler hám kurs basshılarınan sorań.", "Hesh kim tabılmasa, birlespeniń ózine jazıp, ne islewdi sorań."],
          ["Ask the university admissions officers you already write to whether they are members.", "Write to counsellors at international schools in Uzbekistan and neighbouring countries.", "Ask the trainers and course leaders who have taught you.", "If you find nobody, write to the association and ask what to do."],
          ["Siz yozishgan universitet qabul xodimlaridan a’zo ekanini so‘rang.", "O‘zbekiston va qo‘shni mamlakatlardagi xalqaro maktab maslahatchilariga yozing.", "Sizni o‘qitgan trenerlar va kurs rahbarlaridan so‘rang.", "Hech kim topilmasa, birlashmaning o‘ziga yozib, nima qilishni so‘rang."],
          ["Спросите сотрудников приёмных комиссий, с которыми вы переписываетесь, состоят ли они в ассоциации.", "Напишите консультантам международных школ в Узбекистане и соседних странах.", "Спросите тренеров и руководителей курсов, у которых вы учились.", "Если никого нет, напишите в саму ассоциацию и спросите, как быть."]),
 "ref_n": L("Usınıs beriwshi siziń jumısıńızdı jaqsı biliwi kerek. Sonlıqtan tanımaytuǵın adamnan birden sorawdan aldın onı jumısıńız benen tanıstırıń.", "A reference should know your work well enough to support you. Let a stranger get to know what you do before you ask.", "Tavsiya beruvchi ishingizni yaxshi bilishi kerak. Shuning uchun notanish odamdan darrov so‘ramay, avval uni ishingiz bilan tanishtiring.", "Рекомендатель должен достаточно знать вашу работу. Незнакомого человека сначала познакомьте с ней, а потом просите."),
 "mail": L("Tayar xat (inglisshe)", "A letter you can use", "Tayyor xat (inglizcha)", "Готовое письмо (на английском)"),
 "copy": L("Kóshirip alıw", "Copy", "Nusxa olish", "Скопировать"), "copied": L("Kóshirildi", "Copied", "Nusxa olindi", "Скопировано"),
 "h_money": L("Aǵzalar ushın qarjı", "Money for members", "A’zolar uchun mablag‘", "Деньги для членов"),
 "money": [
  ("$250–3 000", L("Imkaniyat grantı", "Opportunity Grant", "Imkoniyat granti", "Грант возможностей"), L("Oqıwshılarǵa járdem beretuǵın joybar ushın. Jılına 4–6 joybar. Keminde bir jıl aǵza bolıw kerek.", "For a project that helps students. Four to six projects a year. You must have been a member for at least a year.", "O‘quvchilarga yordam beradigan loyiha uchun. Yiliga 4–6 loyiha. Kamida bir yil a’zo bo‘lish kerak.", "На проект в помощь ученикам. 4–6 проектов в год. Нужно состоять не меньше года.")),
  ("≤ $250", L("Ushırasıw grantı", "Gathering Grant", "Uchrashuv granti", "Грант на встречу"), L("Óz aymaǵıńızda másláhátshiler ushırasıwın ótkeriw ushın. Jılına 12 grant.", "For a meeting of counsellors in your own area. Twelve grants a year.", "O‘z hududingizda maslahatchilar uchrashuvini o‘tkazish uchun. Yiliga 12 grant.", "На встречу консультантов в вашем регионе. 12 грантов в год.")),
  (L("Bursariya", "Bursary", "Bursariya", "Стипендия"), L("Konferenciyaǵa járdem", "Conference bursary", "Konferensiyaga yordam", "Поддержка на конференцию"), L("Qatnasıw tólemi hám kampusta jasaw. Ushaq bileti kirmeydi.", "Covers registration and a room on campus. Flights are not included.", "Qatnashish to‘lovi va kampusda yashash. Aviachipta kirmaydi.", "Регистрация и проживание в кампусе. Перелёт не входит.")),
  (L("Scholar", "Scholar", "Scholar", "Scholar"), L("Scholar baǵdarlaması", "Scholar Program", "Scholar dasturi", "Программа Scholar"), L("Konferenciya, aldınǵı kurs, avtobus sayaxatı hám bir jıllıq tálimger. Arza hár jılı oktyabr–dekabr aylarında, eki jıl aldın beriledi.", "The conference, the course before it, the bus tour and a mentor for a year. Apply between October and December, two years ahead.", "Konferensiya, undan oldingi kurs, avtobus sayohati va bir yillik ustoz. Ariza har yili oktabr–dekabrda, ikki yil oldin beriladi.", "Конференция, курс перед ней, автобусный тур и наставник на год. Заявки с октября по декабрь, за два года вперёд.")),
 ],
 "kz": L("Qońsımızdan mısal: 2025-jılı Qazaqstandaǵı bir joybar usı Imkaniyat grantın aldı hám universitet másláhátshileriniń tájiriybe almasıw forumın ótkerdi.", "An example next door: in 2025 a project in Kazakhstan won an Opportunity Grant for a forum where university counsellors share experience.", "Qo‘shnimizdan misol: 2025-yilda Qozog‘istondagi bir loyiha aynan Imkoniyat grantini universitet maslahatchilarining tajriba almashish forumi uchun oldi.", "Пример у соседей: в 2025 году проект из Казахстана получил грант возможностей на форум, где консультанты по поступлению обмениваются опытом."),
 "h_cal": L("Kalendar", "Calendar", "Taqvim", "Календарь"),
 "cal": [
  (1, L("Yanvar 2027", "January 2027", "2027-yil yanvar", "Январь 2027"), L("Bizdiń másláhátimiz: usınıs beretuǵın aǵzanı izley baslań.", "Our advice: start looking for a reference.", "Bizning maslahatimiz: tavsiya beradigan a’zoni izlay boshlang.", "Наш совет: начните искать рекомендателя.")),
  (0, L("Mart 2027", "March 2027", "2027-yil mart", "Март 2027"), L("Konferenciyaǵa dizimnen ótiw ashıladı.", "Conference registration opens.", "Konferensiyaga ro‘yxatdan o‘tish ochiladi.", "Открывается регистрация на конференцию.")),
  (0, L("14-aprel 2027", "14 April 2027", "2027-yil 14-aprel", "14 апреля 2027"), L("Tólemsiz aǵzalıqqa arzanıń sońǵı kúni.", "Last day to apply for free membership.", "Bepul a’zolikka arizaning oxirgi kuni.", "Последний день заявки на бесплатное членство.")),
  (0, L("13–15-iyul 2027", "13–15 July 2027", "2027-yil 13–15-iyul", "13–15 июля 2027"), L("Jıllıq konferenciya, Gamilton, Kanada.", "Annual conference in Hamilton, Canada.", "Yillik konferensiya, Hamilton, Kanada.", "Ежегодная конференция, Гамильтон, Канада.")),
  (0, L("Oktyabr–dekabr", "October–December", "Oktabr–dekabr", "Октябрь–декабрь"), L("Scholar baǵdarlamasına arza waqtı.", "Time to apply for the Scholar Program.", "Scholar dasturiga ariza vaqti.", "Время заявок на программу Scholar.")),
 ],
 "h_q": L("Sorawlar", "Questions", "Savollar", "Вопросы"),
 "qa": [
  (L("Inglis tili kerek pe?", "Do I need English?", "Ingliz tili kerakmi?", "Нужен ли английский?"), L("Awa. Forma, vebinarlar hám xat jazısıw inglis tilinde.", "Yes. The form, the webinars and the correspondence are in English.", "Ha. Shakl, vebinarlar va yozishmalar ingliz tilida.", "Да. Форма, вебинары и переписка — на английском.")),
  (L("Bir mektepten eki adam aǵza bola ala ma?", "Can two people from one school join?", "Bir maktabdan ikki kishi a’zo bo‘la oladimi?", "Могут ли вступить двое из одной школы?"), L("Awa, biraq hárbiri óz aldına arza beredi: aǵzalıq adamǵa tiyisli.", "Yes, but each one applies separately, because membership belongs to the person.", "Ha, lekin har biri alohida ariza beradi: a’zolik insonga tegishli.", "Да, но каждый подаёт заявку отдельно: членство личное.")),
  (L("Muǵallim aǵza bola ala ma?", "Can a teacher join?", "O‘qituvchi a’zo bo‘la oladimi?", "Может ли вступить учитель?"), L("Aǵzalıq oqıwshılardıń mektepten universitetke ótiwine járdem beretuǵın xızmetkerler ushın. Eger bul jumısıńızdıń bir bólegi bolsa, arza beriwge boladı.", "Membership is for people whose work helps students move from school to university. If that is part of your job, you can apply.", "A’zolik o‘quvchilarning maktabdan universitetga o‘tishiga yordam beradigan xodimlar uchun. Agar bu ishingizning bir qismi bo‘lsa, ariza berish mumkin.", "Членство для тех, чья работа помогает ученикам перейти из школы в вуз. Если это часть ваших обязанностей, подавать можно.")),
  (L("Aǵzalıq mektepke belgi yamasa akkreditaciya bere me?", "Does membership give the school a badge or accreditation?", "A’zolik maktabga belgi yoki akkreditatsiya beradimi?", "Даёт ли членство школе знак или аккредитацию?"), L("Yaq. Bul kásiplik birlespe, sapa sertifikatı emes.", "No. It is a professional association, not a quality certificate.", "Yo‘q. Bu kasbiy birlashma, sifat sertifikati emas.", "Нет. Это профессиональная ассоциация, а не сертификат качества.")),
  (L("Tólemsiz arza ushın aldın aǵza bolıw kerek pe?", "Must I be a member before I ask for the waiver?", "Bepul ariza uchun avval a’zo bo‘lish kerakmi?", "Нужно ли быть членом, чтобы просить освобождение?"), L("Yaq, aǵza bolmaǵanlar da arza bere aladı.", "No. People who are not members yet can apply too.", "Yo‘q, a’zo bo‘lmaganlar ham ariza bera oladi.", "Нет, подать могут и те, кто ещё не вступил.")),
 ],
 "cta": L("Másláhátshi menen sóylesiń", "Talk to our counsellor", "Maslahatchi bilan gaplashing", "Поговорите с нашим консультантом"),
 "cta_p": L("Basqa mektepte másláhátshi bolıp isleseńiz, arza boyınsha tájiriybe almasıwımızǵa boladı. Al oqıwshı hám ata-analar universitetke tapsırıw haqqında soray aladı.", "If you are a counsellor at another school, we can share what we learn about applying. Students and parents can ask about university admission.", "Boshqa maktabda maslahatchi bo‘lib ishlasangiz, ariza bo‘yicha tajriba almashishimiz mumkin. O‘quvchi va ota-onalar esa universitetga topshirish haqida so‘rashi mumkin.", "Если вы консультант в другой школе, можем обменяться опытом подачи заявки. Ученики и родители могут спросить о поступлении."),
 "b1": L("Mektep másláhátshisi", "School counsellor", "Maktab maslahatchisi", "Школьный консультант"), "b2": L("Rásmiy sayt", "Official website", "Rasmiy sayt", "Официальный сайт"),
 "docs": L("Rásmiy betler", "Official pages", "Rasmiy sahifalar", "Официальные страницы"),
 "links": [(L("Aǵzalıq hám tólemler", "Membership and dues", "A’zolik va to‘lovlar", "Членство и взносы"), W + "aboutmembership/"), (L("Aǵzanıń imkaniyatları", "Member benefits", "A’zoning imkoniyatlari", "Преимущества членства"), W + "membership-benefits/"),
  (L("Jıllıq konferenciya", "Annual conference", "Yillik konferensiya", "Ежегодная конференция"), W + "annual-conference/"), (L("Aymaqlıq institutlar", "Regional institutes", "Mintaqaviy institutlar", "Региональные институты"), W + "regional-institutes/"),
  (L("Grantlar", "Grants and bursaries", "Grantlar", "Гранты"), W + "grants-bursaries/"), (L("Scholar baǵdarlaması", "Scholar Program", "Scholar dasturi", "Программа Scholar"), W + "scholar-program/")],
 "srcn": L("Maǵlıwmatlar 26-dekabr 2026-jılı rásmiy sayttan alındı. Tólem hám sáneler ózgeriwi múmkin: arza beriwden aldın rásmiy betti tekseriń. Bul bet mektep tárepinen tayarlanǵan, International ACAC tárepinen emes.",
           "Facts were read on the official website on 26 December 2026. Dues and dates may change, so check the official page before you apply. Our school wrote this page; it is not by International ACAC.",
           "Ma’lumotlar 2026-yil 26-dekabrda rasmiy saytdan olindi. To‘lov va sanalar o‘zgarishi mumkin: ariza berishdan oldin rasmiy sahifani tekshiring. Bu sahifani maktab tayyorlagan, International ACAC emas.",
           "Данные взяты с официального сайта 26 декабря 2026 года. Взносы и даты могут измениться: проверьте официальную страницу перед подачей. Страницу подготовила школа, а не International ACAC."),
}
CSS = """<style>.iac{--r:#b8321a;--d:#2a0f0b;--p:#ffe2c4;--a:light-dark(#a92c15,#ff9d80);margin:28px 0 8px;font-size:16.5px;line-height:1.6}.iac *{min-width:0}
.iac h2{font-size:clamp(21px,3.4vw,27px);line-height:1.2;margin:46px 0 12px}.iac p{margin:0 0 14px}
.iac-top{background:var(--r);color:#fff;border-radius:24px 24px 0 0;padding:26px;display:grid;grid-template-columns:auto 1fr;gap:8px 26px;align-items:center}.iac-top strong{font:800 clamp(56px,12vw,92px)/.95 Inter Tight,Inter,sans-serif;display:block}.iac-top b{font-size:clamp(19px,2.8vw,24px);line-height:1.25;display:block;margin-bottom:6px}.iac-top span,.iac-top small{color:#ffeadb;font-size:16px}
.iac-f{display:grid;grid-template-columns:repeat(4,1fr);background:var(--d);color:#fff;border-radius:0 0 24px 24px;padding:8px 10px}.iac-f div{padding:14px 16px}.iac-f b{display:block;font:800 clamp(24px,3.6vw,32px)/1.1 Inter Tight,Inter,sans-serif;color:var(--p)}.iac-f span{font-size:14.5px;line-height:1.35;display:block;margin-top:5px;color:#f1dcd2}
.iac-note{border-left:0;background:light-dark(#fdeee2,#3a1c14);border-radius:16px;padding:16px 20px;font-weight:600}
.iac-map{background:var(--r);color:#fff;border-radius:24px;padding:18px;display:grid;grid-template-columns:1.25fr 1fr;gap:20px;align-items:center}.iac-map svg{display:block;width:100%;height:auto}.iac-map text{font:700 17px Inter,sans-serif;fill:#fff}
.iac-map .iac-ar{fill:none;stroke:var(--d);stroke-width:2.5;opacity:.45}.iac-map .on .iac-ar{stroke:#fff;stroke-width:4.5;opacity:1}.iac-map .pt{fill:var(--d);stroke:#fff;stroke-width:2.5}.iac-map .on .pt{fill:#fff;stroke:var(--d)}.iac-map g[data-c]{cursor:pointer}
.iac-ch{display:flex;flex-wrap:wrap;gap:7px}.iac-ch button{min-height:44px;border-radius:99px;border:2px solid #f3b9a5;background:transparent;color:#fff;font:600 15px Inter,sans-serif;padding:0 14px;margin:0;cursor:pointer;box-shadow:none}.iac-ch button[aria-pressed=true]{background:#fff;color:var(--d);border-color:#fff}
.iac-pi{margin-top:18px}.iac-pi small{display:block;font-size:15px;color:#ffeadb}.iac-pi strong{display:block;font:800 clamp(34px,5vw,46px)/1.1 Inter Tight,Inter,sans-serif;margin-bottom:8px}.iac-pi b{display:block;font-size:18px}.iac-pi p{margin:4px 0 0;min-height:4.8em}
.iac-sm{font-size:14.5px;color:var(--soft)}
.iac-g{display:grid;grid-template-columns:repeat(3,1fr);gap:0 26px}.iac-g div{border-top:3px solid var(--a);padding:12px 0 20px}.iac-g b{display:block;font-size:18px;line-height:1.3;margin-bottom:4px}.iac-g span{font-size:15.5px;line-height:1.5;display:block}
.iac-w{display:grid;grid-template-columns:1fr 1fr;gap:14px}.iac-w>div{border-radius:22px;padding:22px;background:var(--card);border:2px solid var(--line);display:flex;flex-direction:column}.iac-w>div:first-child{background:var(--r);border-color:var(--r);color:#fff}.iac-w strong{font:800 clamp(46px,8vw,66px)/1 Inter Tight,Inter,sans-serif}.iac-w h3{margin:6px 0 10px;font-size:20px;color:inherit}.iac-w ul{padding-left:20px;margin:0 0 18px;flex:1}.iac-w li{margin:0 0 7px}
.iac a.iac-b{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:6px 20px;border-radius:14px;background:var(--d);color:#fff;font-weight:700;text-decoration:none;text-align:center}.iac a.iac-b.o{background:transparent;color:inherit;border:2px solid currentColor}
.iac-w>div:first-child a.iac-b{background:#fff;color:var(--d)}
.iac-l{border:2px solid var(--line);background:var(--card);border-radius:22px;padding:8px 20px 18px}.iac-l label{display:grid;grid-template-columns:28px 1fr;gap:12px;padding:12px 0;border-bottom:1px solid var(--line);cursor:pointer;align-items:start}.iac-l label{font-weight:500;font-size:16px}.iac-s li{overflow-wrap:anywhere}.iac-l input{width:24px;height:24px;margin:1px 0 0;accent-color:var(--r)}.iac-l input:checked+span{color:var(--soft);text-decoration:line-through}
.iac-pr{display:flex;align-items:center;gap:14px;padding:14px 0}.iac-pr i{flex:1;height:12px;border-radius:9px;background:var(--line);overflow:hidden}.iac-pr i:before{content:"";display:block;height:100%;width:var(--w,0%);background:var(--a);transition:width .25s}.iac-pr b{white-space:nowrap}
.iac-s{list-style:none;counter-reset:s;margin:0;padding:0}.iac-s li{counter-increment:s;position:relative;padding:4px 0 22px 62px}.iac-s li:before{content:counter(s);position:absolute;left:0;top:0;width:44px;height:44px;border-radius:50%;background:var(--r);color:#fff;font:800 21px/44px Inter Tight,Inter,sans-serif;text-align:center}.iac-s li:not(:last-child):after{content:"";position:absolute;left:21px;top:50px;bottom:4px;width:2px;background:var(--line)}.iac-s b{display:block;font-size:18px}
.iac-u{padding-left:22px;margin:0 0 14px}.iac-u li{margin:0 0 8px}
.iac-m{border:2px solid var(--line);background:var(--card);border-radius:22px;overflow:hidden}.iac-m>div{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 20px;background:var(--d);color:#fff}.iac-m button{flex:none;min-height:44px;border:0;border-radius:12px;background:var(--p);color:var(--d);font:700 15px Inter,sans-serif;padding:0 18px;margin:0;cursor:pointer;box-shadow:none}.iac-m pre{margin:0;padding:18px 20px;white-space:pre-wrap;overflow-wrap:anywhere;font:15.5px/1.6 Inter,sans-serif;background:none;color:inherit;border:0}
.iac-d{list-style:none;margin:0 0 16px;padding:0}.iac-d li{display:grid;grid-template-columns:180px 1fr;gap:4px 20px;padding:15px 0;border-bottom:1px solid var(--line);align-items:baseline}.iac-d strong{font:800 25px/1.15 Inter Tight,Inter,sans-serif;color:var(--a)}.iac-d b{display:block}
.iac-t{list-style:none;margin:0;padding:0}.iac-t li{display:grid;grid-template-columns:180px 1fr;gap:4px 20px;padding:11px 0;border-bottom:1px solid var(--line)}.iac-t li.k{background:var(--r);color:#fff;border-radius:14px;padding:14px 16px;margin:0 -16px;border:0}
.iac details{border-bottom:1px solid var(--line);padding:4px 0}.iac summary{cursor:pointer;font-weight:700;padding:11px 0}
.iac-cta{background:var(--p);color:var(--d);border-radius:24px;padding:26px;margin-top:44px}.iac-cta h2{margin:0 0 8px;color:inherit}.iac-cta div{display:flex;flex-wrap:wrap;gap:10px}
.iac-k{display:grid;grid-template-columns:1fr 1fr;gap:4px 20px}.iac-k a{padding:9px 0;color:var(--a);font-weight:600}
@media(max-width:760px){.iac-map{grid-template-columns:1fr}.iac-g{grid-template-columns:1fr 1fr}.iac-map text{font-size:21px}.iac-pi p{min-height:0}}
@media(max-width:640px){.iac-f{grid-template-columns:1fr 1fr}.iac-w{grid-template-columns:1fr}.iac-d li,.iac-t li{grid-template-columns:1fr}}
@media(max-width:430px){.iac-top{grid-template-columns:1fr}.iac-g,.iac-k{grid-template-columns:1fr}.iac-map{padding:14px}.iac-t li.k{margin:0}}
@media(prefers-reduced-motion:reduce){.iac-pr i:before{transition:none}}</style>"""
JS = r"""<script>(function(){var R=document.getElementById('iac');if(!R)return;var q=function(s){return R.querySelector(s)},all=function(s){return [].slice.call(R.querySelectorAll(s))};
var d=(Date.UTC(2027,3,14,18,59,59)-Date.now())/864e5,n=q('#iac-n');if(d>0)n.textContent=d<1?'<1':Math.floor(d);else{n.textContent='✓';q('#iac-dl').textContent=R.dataset.over}
function pick(k){all('g[data-c]').forEach(function(g){g.classList.toggle('on',g.dataset.c===k)});all('.iac-ch button').forEach(function(b){var on=b.dataset.c===k;b.setAttribute('aria-pressed',on);if(on){q('#iac-km').textContent=b.dataset.km;q('#iac-pl').textContent=b.textContent;q('#iac-wh').textContent=b.dataset.w;q('#iac-ds').textContent=b.dataset.d}})}
all('[data-c]').forEach(function(e){e.addEventListener('click',function(){pick(e.dataset.c)})});
var bx=all('.iac-l input'),K='kq-iac',on=[];try{on=JSON.parse(localStorage.getItem(K))||[]}catch(e){}
function bar(){var c=bx.filter(function(b){return b.checked}).length;q('#iac-c').textContent=c+' / '+bx.length;q('.iac-pr i').style.setProperty('--w',c/bx.length*100+'%')}
bx.forEach(function(b,i){b.checked=on.indexOf(i)>=0;b.onchange=function(){bar();try{localStorage.setItem(K,JSON.stringify(bx.map(function(x,j){return x.checked?j:-1}).filter(function(j){return j>=0})))}catch(e){}}});bar();
var c=q('#iac-cp');c.onclick=function(){var p=q('.iac-m pre'),ok=function(){c.textContent=c.dataset.ok;setTimeout(function(){c.textContent=c.dataset.t},2500)},sel=function(){var r=document.createRange();r.selectNodeContents(p);var s=getSelection();s.removeAllRanges();s.addRange(r);try{if(document.execCommand('copy'))ok()}catch(e){}};
if(navigator.clipboard)navigator.clipboard.writeText(p.textContent).then(ok,sel);else sel()}})();</script>"""


def arc(x, y):
    dx, dy = x - 300, y - 300
    return f"M300 300Q{300 + dx * .5 - dy * .18:.0f} {300 + dy * .5 + dx * .18:.0f} {x} {y}"


def block(i, href, up):
    t = {k: (v[i] if isinstance(v, tuple) else v) for k, v in T.items()}
    num = lambda n: f"{n:,}" if i == 1 else f"{n:,}".replace(",", " ")
    tx = lambda v: v[i] if isinstance(v, tuple) else (v.replace("3 000", "3,000") if i == 1 else v)
    li = lambda a: "".join(f"<li>{x}</li>" for x in a)
    h = lambda k: f"<h2>{t[k]}</h2>"
    P = PLACES[0]
    km = lambda p: f"{num(p[3])} {t['km']}"
    svg = (f'<svg viewBox="-6 -6 612 612" role="img" aria-label="{t["h_map"]}"><circle cx="300" cy="300" r="300" fill="#9c2812"/><path d="{LAND}" fill="#f6b48f"/>'
           '<g fill="none" stroke="#fff" stroke-width="1.5" stroke-dasharray="4 7" opacity=".75"><circle cx="300" cy="300" r="108"/><circle cx="300" cy="300" r="216"/></g><circle cx="300" cy="300" r="300" fill="none" stroke="#ffe2c4" stroke-width="3"/>'
           + "".join(f'<text x="300" y="{y}" text-anchor="middle" style="paint-order:stroke;stroke:#9c2812;stroke-width:5px">{num(n)} {t["km"]}</text>' for y, n in ((427, 5000), (535, 10000)))
           + "".join(f'<g data-c="{p[0]}"{" class=" + chr(34) + "on" + chr(34) if p is P else ""}><path class="iac-ar" d="{arc(p[1], p[2])}"/><circle cx="{p[1]}" cy="{p[2]}" r="22" fill="transparent"/><circle class="pt" cx="{p[1]}" cy="{p[2]}" r="8"/></g>' for p in PLACES)
           + f'<circle cx="300" cy="300" r="12" fill="#ffe2c4" stroke="#2a0f0b" stroke-width="4"/><text x="318" y="292" style="paint-order:stroke;stroke:#2a0f0b;stroke-width:6px">{t["keg"]}</text></svg>')
    chips = "".join(f'<button type="button" data-c="{p[0]}" data-km="{km(p)}" data-w="{p[5][i]}" data-d="{p[6][i]}" aria-pressed="{"true" if p is P else "false"}">{p[4][i]}</button>' for p in PLACES)
    ways = "".join(f'<div><strong>{a}</strong><h3>{b[i]}</h3><ul>{li(c[i])}</ul><a class="iac-b{"" if n == 0 else " o"}" href="{u}" target="_blank" rel="noopener">{e[i]} ↗</a></div>' for n, (a, b, c, e, u) in enumerate(t["ways"]))
    return (f'{CSS}<section class="iac" id="iac" data-over="{t["over"]}"><div class="iac-top"><div><strong id="iac-n">14.04</strong><span>{t["left"]}</span></div><div><b id="iac-dl">{t["dl"]}</b><small>{t["dl2"]}</small></div></div>'
            '<div class="iac-f">' + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in t["f"]) + f'</div>{h("h_what")}<p>{t["what"]}</p><p class="iac-note">{t["not"]}</p>'
            f'{h("h_map")}<p>{t["map_p"]}</p><div class="iac-map">{svg}<div><div class="iac-ch">{chips}</div><div class="iac-pi" aria-live="polite"><small>{t["from"]}</small><strong id="iac-km">{km(P)}</strong><b id="iac-pl">{P[4][i]}</b><b id="iac-wh">{P[5][i]}</b><p id="iac-ds">{P[6][i]}</p></div></div></div><p class="iac-sm" style="margin-top:12px">{t["map_n"]}</p>'
            f'{h("h_ben")}<div class="iac-g">' + "".join(f"<div><b>{a[i]}</b><span>{b[i]}</span></div>" for a, b in t["ben"]) + f'</div>{h("h_two")}<div class="iac-w">{ways}</div>'
            f'{h("h_list")}<p>{t["list_p"]}</p><div class="iac-l"><div class="iac-pr"><i></i><b><span id="iac-c">0 / {len(t["list"])}</span> {t["ready"]}</b></div>'
            + "".join(f'<label for="iac-x{n}"><input type="checkbox" id="iac-x{n}"><span>{x[i]}</span></label>' for n, x in enumerate(t["list"]))
            + f'<p style="margin:18px 0 0"><a class="iac-b" href="{AGREE}" target="_blank" rel="noopener">{t["agree"]} ↗</a></p></div>'
            f'{h("h_step")}<ol class="iac-s">' + "".join(f"<li><b>{a[i]}</b>{b[i]}</li>" for a, b in t["steps"]) + f'</ol>{h("h_ref")}<ul class="iac-u">{li(t["ref"])}</ul><p>{t["ref_n"]}</p>'
            f'<div class="iac-m"><div><b>{t["mail"]}</b><button type="button" id="iac-cp" data-t="{t["copy"]}" data-ok="{t["copied"]}">{t["copy"]}</button></div><pre lang="en">{MAIL}</pre></div>'
            f'{h("h_money")}<ul class="iac-d">' + "".join(f"<li><strong>{tx(a)}</strong><div><b>{b[i]}</b>{c[i]}</div></li>" for a, b, c in t["money"]) + f'</ul><p class="iac-note">{t["kz"]}</p>'
            f'{h("h_cal")}<ol class="iac-t">' + "".join(f'<li{" class=k" if n == 2 else ""}><b>{a[i]}</b><span>{b[i]}</span></li>' for n, (_, a, b) in enumerate(t["cal"])) + f'</ol>{h("h_q")}'
            + "".join(f"<details><summary>{a[i]}</summary><p>{b[i]}</p></details>" for a, b in t["qa"])
            + f'<div class="iac-cta"><h2>{t["cta"]}</h2><p>{t["cta_p"]}</p><div><a class="iac-b" href="{href("counseling/")}">{t["b1"]}</a><a class="iac-b o" href="{W}" target="_blank" rel="noopener">{t["b2"]} ↗</a></div></div>'
            f'{h("docs")}<div class="iac-k">' + "".join(f'<a href="{u}" target="_blank" rel="noopener">{a[i]} ↗</a>' for a, u in t["links"]) + f'</div><p class="iac-sm" style="margin-top:12px">{t["srcn"]}</p></section>{JS}')


POST = dict(slug="2026-12-26-international-acac-guide", date="2026-12-26", tag="announce", photo="news/international-acac.jpg", html=lambda i, href, up: block(i, href, up),
 card=L("International ACAC: mektep másláhátshileriniń dúnyalıq birlespesi", "International ACAC: the world association for school counsellors", "International ACAC: maktab maslahatchilarining jahon birlashmasi", "International ACAC: мировая ассоциация школьных консультантов"),
 title=L("International ACAC: mektep másláhátshisi dúnyalıq birlespege qalay aǵza boladı", "International ACAC: how a school counsellor can join the world association", "International ACAC: maktab maslahatchisi jahon birlashmasiga qanday a’zo bo‘ladi", "International ACAC: как школьному консультанту вступить в мировую ассоциацию"),
 text=L("140 tan aslam mámlekettegi mektep másláhátshileri hám universitet xızmetkerleri bir birlespege jıynalǵan. Mektep xızmetkeri ushın aǵzalıq jılına 61 dollar, al qarjısı jetpegenler 14-aprel 2027-jılǵa shekem tólemsiz aǵzalıqqa arza bere aladı. Tómende: aǵzalıq ne beredi, qanday hújjetler kerek hám qalay arza beriledi.",
        "School counsellors and university staff from more than 140 countries belong to one association. Membership costs a school employee 61 dollars a year, and those who cannot afford it can apply for free membership until 14 April 2027. This guide explains what membership gives, which papers you need and how to apply.",
        "140 dan ortiq mamlakatdagi maktab maslahatchilari va universitet xodimlari bir birlashmaga to‘plangan. Maktab xodimi uchun a’zolik yiliga 61 dollar, mablag‘i yetmaganlar esa 2027-yil 14-aprelgacha bepul a’zolikka ariza bera oladi. Quyida: a’zolik nima beradi, qanday hujjatlar kerak va qanday ariza beriladi.",
        "Школьные консультанты и сотрудники вузов более чем из 140 стран состоят в одной ассоциации. Для сотрудника школы членство стоит 61 доллар в год, а те, кому это не по средствам, до 14 апреля 2027 года могут подать заявку на бесплатное членство. Ниже: что даёт членство, какие нужны документы и как подать заявку."))
