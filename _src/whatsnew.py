# "What's new": a strip on the home page + a full timeline page (whatsnew/) + an Atom feed per language.
# Items come from three places:
#   1) UPDATES below — new pages and features of the website (add a line when something new goes live),
#   2) news.NEWS — every news post,
#   3) donate.DONATIONS — new supporters (dated gifts from the previous year onwards).
import html as _html, json, datetime as _dt
import news as NW
import donate as DON

SUB = "whatsnew/"
L = lambda a, b, c, d: (a, b, c, d)
LANGS = ["kaa", "en", "uz", "ru"]
LP = ("", "en/", "uz/", "ru/")
SITE = "https://kegeyliqm.uz/"
NAME = L("Saytta ne jańalıq", "What’s new", "Saytda nima yangi", "Что нового")
DESC = L("Mektep saytındaǵı eń sońǵı jańalıqlar: jańa betler, jańalıqlar hám saytqa járdem bergenler.",
         "The latest on the school website: new pages and features, news and new supporters.",
         "Maktab saytidagi eng so‘nggi yangiliklar: yangi sahifalar, yangiliklar va saytga yordam berganlar.",
         "Последние обновления сайта школы: новые страницы, новости и новые сторонники.")

# (date, link sub ("#search" opens the search), title x4, text x4)
UPDATES = [
 ("2026-12-24", "certificates/statistics/",
  L("Sertifikatlar statistikası", "Certificate statistics", "Sertifikatlar statistikasi", "Статистика сертификатов"),
  L("Hár oqıw jılında alınǵan sertifikatlar, túri hám pánler boyınsha.",
    "Certificates earned each school year, by type and by subject.",
    "Har o‘quv yilida olingan sertifikatlar, turi va fanlar bo‘yicha.",
    "Сертификаты по учебным годам, видам и предметам.")),
 ("2026-12-24", "#hall",
  L("Bas bette «Dańq zalı»", "Hall of Fame on the home page", "Bosh sahifada «Shon-sharaf zali»", "«Зал славы» на главной странице"),
  L("Eń joqarı SAT hám IELTS nátiyjeleri, hár bir pán boyınsha eń jaqsı milliy sertifikat.",
    "The best SAT and IELTS results and the top national certificate in each subject.",
    "Eng yuqori SAT va IELTS natijalari, har bir fan bo‘yicha eng yaxshi milliy sertifikat.",
    "Лучшие результаты SAT и IELTS и лучший национальный сертификат по каждому предмету.")),
 ("2026-12-23", "counseling/",
  L("Basqa mekteplerdiń másláhátshileri ushın universitetlerdi saralaw", "University match for counsellors of other schools", "Boshqa maktablar maslahatchilari uchun universitetlarni saralash", "Подбор университетов для консультантов других школ"),
  L("Basqa mekteptiń másláhátshisi endi akkaunt ashıp, óz oqıwshılarınıń universitetler dizimin saralay aladı. Hár bir akkauntti biz tastıyıqlaymız.",
    "A counsellor at another school can now create an account and sort their own students’ university lists. We approve each account.",
    "Boshqa maktab maslahatchisi endi hisob ochib, o‘z o‘quvchilarining universitetlar ro‘yxatini saralay oladi. Har bir hisobni biz tasdiqlaymiz.",
    "Консультант другой школы теперь может создать аккаунт и разобрать списки университетов своих учеников. Каждый аккаунт подтверждаем мы.")),
 ("2026-12-22", "teachers/",
  L("Eki matematika muǵalliminiń profilinde súwret", "Two maths teachers’ profiles now have photos", "Ikki matematika o‘qituvchisining profilida surat", "В профилях двух учителей математики появились фото"),
  L("Alpisbay Pirimbetov hám Jenisbay Daurxanovtıń profillerinde endi olardıń portretleri bar.",
    "The profiles of Alpisbay Pirimbetov and Jenisbay Daurxanov now show their portraits.",
    "Alpisbay Pirimbetov va Jenisbay Daurxanovning profillarida endi ularning portretlari bor.",
    "В профилях Алписбая Пиримбетова и Женисбая Даурханова теперь есть их портреты.")),
 ("2026-12-22", "leadership/qabil-orazbaev/",
  L("Buxgalterimiz Qabil Orazbaevtıń profilinde súwret", "Our accountant Qabil Orazbaev’s profile now has a photo", "Buxgalterimiz Qabil Orazbaevning profilida surat", "В профиле нашего бухгалтера Кабыла Оразбаева появилось фото"),
  L("Mektep buxgalteriniń profilinde endi onıń portreti bar. Sol bette wazıypaları hám baylanıs maǵlıwmatları da kórsetilgen.",
    "The school accountant’s profile now shows his portrait, next to his responsibilities and contact details.",
    "Maktab buxgalterining profilida endi uning portreti bor. Shu sahifada vazifalari va aloqa ma’lumotlari ham ko‘rsatilgan.",
    "В профиле школьного бухгалтера теперь есть его портрет, а также обязанности и контакты.")),
 ("2026-12-22", "#google-review",
  L("Bas bette: mektebimizdi Google’da bahalań", "Home page: rate our school on Google", "Bosh sahifada: maktabimizni Google’da baholang", "На главной: оцените нашу школу в Google"),
  L("Bas bettiń aqırında, kartanıń astında jańa bólim bar: «Pikir jazıw» túymesi Google’daǵı mektep betin ashadı. Kompyuterde QR kodtı telefon menen skanerlewge boladı.",
    "There is a new card at the end of the home page, under the map: “Write a review” opens the school’s page on Google. On a computer you can scan the QR code with your phone.",
    "Bosh sahifaning oxirida, xarita ostida yangi bo‘lim bor: «Fikr yozish» tugmasi maktabning Google’dagi sahifasini ochadi. Kompyuterda QR kodni telefon bilan skanerlash mumkin.",
    "В конце главной страницы, под картой, появилась новая карточка: кнопка «Написать отзыв» открывает страницу школы в Google. На компьютере можно отсканировать QR-код телефоном.")),
 ("2026-12-16", "/portal/journal.html",
  L("Mektep portalında PIIMA jurnalı", "The PIIMA journal in the school portal", "Maktab portalida PIIMA jurnali", "Журнал PIIMA в школьном портале"),
  L("Portaldaǵı «Jurnal» betinde PIIMA jurnalınıń nusqası: bahalar, NB, sabaq temaları hám úy tapsırmaları. Kúnine 2 ret jańalanadı. Oqıwshı tek óz bahaların, muǵallim óz klası hám jurnalların kóredi. Jurnal júklenbese, betde túsinikli xabar hám «Qayta urınıw» túymesi shıǵadı.",
    "The portal’s “Journal” page has a copy of the PIIMA journal: grades, absences, lesson topics and homework. It is updated twice a day. Students see only their own grades; teachers see their own classes and journals. If the journal does not load, the page shows a clear message and a “Try again” button.",
    "Portaldagi «Jurnal» sahifasida PIIMA jurnalining nusxasi: baholar, NB, dars mavzulari va uy vazifalari. Kuniga 2 marta yangilanadi. O‘quvchi faqat o‘z baholarini, o‘qituvchi o‘z sinfi va jurnallarini ko‘radi. Jurnal yuklanmasa, sahifada tushunarli xabar va «Qayta urinish» tugmasi chiqadi.",
    "На странице «Журнал» в портале — копия журнала PIIMA: оценки, пропуски, темы уроков и домашние задания. Обновляется 2 раза в день. Ученик видит только свои оценки, учитель — свои классы и журналы. Если журнал не загрузился, страница покажет понятное сообщение и кнопку «Повторить».")),
 ("2026-12-15", "absence/",
  L("Kelmew arzasın telefonǵa qosımsha sıpatında ornatıwǵa boladı", "The absence form can be installed on your phone like an app", "Kelmaslik arizasini telefonga ilova sifatida o‘rnatish mumkin", "Форму заявки об отсутствии можно установить на телефон как приложение"),
  L("«Sabaqqa kelmewdi xabarlaw» betinde «Ornatıw» túymesin basıń: bas ekranda óz belgishesi payda boladı hám forma bir basıwda ashıladı. Atıńız, balańız hám aldınǵı arzalarıńız telefonda este qaladı.",
    "On the “Report an absence” page press “Install”: it gets its own icon on the home screen and the form opens in one tap. Your name, your child and your earlier requests are remembered on the phone.",
    "«Darsga kelmaslikni xabar qilish» sahifasida «O‘rnatish» tugmasini bosing: bosh ekranda o‘z belgisi paydo bo‘ladi va shakl bir bosishda ochiladi. Ismingiz, farzandingiz va avvalgi arizalaringiz telefonda eslab qolinadi.",
    "На странице «Сообщить об отсутствии» нажмите «Установить»: на главном экране появится свой значок, и форма будет открываться в одно касание. Ваше имя, ребёнок и прежние заявки запоминаются на телефоне.")),
 ("2026-12-15", "news/archive/",
  L("Jańalıqlar arxivi jańa dizaynda hám 4 tilde", "News archive: new design, now in 4 languages", "Yangiliklar arxivi yangi dizaynda va 4 tilda", "Архив новостей: новый дизайн и 4 языка"),
  L("Telegram kanalımızdaǵı 1900 den aslam jańalıq endi basqa jańalıqlar menen birdey kóriniste: úlken súwret, kategoriya, bólisiw túymeleri, qarańǵı rejim hám til almastırıw. 1100 den aslam mektep jańalıǵı, 2022-jıldan baslap, 4 tilge awdarıldı; qalǵanları originalında turıptı.",
    "More than 1,900 posts from our Telegram channel now look like the rest of our news: a large photo, a category, share buttons, dark mode and a language switcher. More than 1,100 school news posts, going back to 2022, are translated into 4 languages; the rest are still in their original language.",
    "Telegram kanalimizdagi 1900 dan ortiq yangilik endi boshqa yangiliklar bilan bir xil ko‘rinishda: katta surat, kategoriya, ulashish tugmalari, tungi rejim va til almashtirish. 2022-yildan boshlab 1100 dan ortiq maktab yangiligi 4 tilga tarjima qilindi; qolganlari asl tilida.",
    "Более 1900 публикаций нашего Telegram-канала теперь выглядят как остальные новости: большое фото, рубрика, кнопки «Поделиться», тёмный режим и выбор языка. Более 1100 школьных новостей начиная с 2022 года переведены на 4 языка; остальные пока на языке оригинала.")),
 ("2026-12-15", "absence/",
  L("Kelmew arzaları mektep portalına kóshti", "Absence requests moved into the school portal", "Kelmaslik arizalari maktab portaliga ko‘chdi", "Заявки об отсутствии переехали в школьный портал"),
  L("Ata-analar arzanı burınǵıday usı betten jiberedi hám juwaptı jeke silteme arqalı kóredi. Klass basshıları endi arzalarǵa mektep portalında, óz portal akkauntı menen juwap beredi.",
    "Parents send a request from this page as before and follow the answer with their private link. Class teachers now answer requests in the school portal with their own portal account.",
    "Ota-onalar arizani avvalgidek shu sahifadan yuboradi va javobni shaxsiy havola orqali ko‘radi. Sinf rahbarlari endi arizalarga maktab portalida, o‘z portal hisobi bilan javob beradi.",
    "Родители, как и раньше, отправляют заявку с этой страницы и следят за ответом по личной ссылке. Классные руководители теперь отвечают на заявки в школьном портале под своим аккаунтом.")),
 ("2026-12-15", "games/sprint/",
  L("Matematika sprinti: ball endi áste internette de saqlanadı", "Maths sprint: scores now save on slow internet too", "Matematika sprinti: ball endi sekin internetda ham saqlanadi", "Математический спринт: результат сохраняется и при медленном интернете"),
  L("Ayırım oyınlardan soń «Reytingke jazılmadı» degen xabar shıǵatuǵın edi. Endi bet birinshi ret saqlay almasa, bir neshe sekundtan soń jáne bir ret urınıp kóredi.",
    "After some games the page said “Couldn’t save to the leaderboard”. Now, if the first save fails, the page tries once more a few seconds later.",
    "Ayrim o‘yinlardan so‘ng «Reytingga yozilmadi» degan xabar chiqar edi. Endi sahifa birinchi marta saqlay olmasa, bir necha soniyadan so‘ng yana bir marta urinib ko‘radi.",
    "После некоторых игр появлялось сообщение «Не удалось сохранить в рейтинг». Теперь, если первая попытка не удалась, страница через несколько секунд пробует ещё раз.")),
 ("2026-12-14", "",
  L("Jańa jıl: tilekler shırshası, Ayaz ata, salyut hám jáne eki qosıq", "New Year: wish tree, Santa’s sleigh, fireworks and two more songs", "Yangi yil: tilaklar archasi, Qorbobo, salyut va yana ikki qo‘shiq", "Новый год: ёлка желаний, сани Деда Мороза, салют и ещё две песни"),
  L("Bas bettegi Jańa jıl kartasında endi tilekler shırshası bar: tilegińizdi jazıń, ol shırshaǵa oyınshıq bolıp ilinedi. Ayaz atanıń shanası ushıp ótip, sawǵalar taslaydı; qar kartalardıń ústine jıynaladı hám tıshqannan qashadı; shırsha juldızın bassańız ushqınlar shashıladı; 1-yanvar túninde salyut atıladı. Muzıkada endi úsh qosıq. Jeńil qar barlıq betlerde jawadı, onı ❄️ túymesi menen óshiriwge boladı.",
    "The New Year card on the home page now has a wish tree: write a wish and it hangs on the tree as an ornament. Santa’s sleigh flies past and drops presents, snow settles on the cards and moves away from the pointer, the tree star gives off sparkles when tapped, and fireworks go off at midnight on 1 January. The music now has three songs. Light snow falls on every page, with a ❄️ button to switch it off.",
    "Bosh sahifadagi Yangi yil kartasida endi tilaklar archasi bor: tilagingizni yozing, u archaga o‘yinchoq bo‘lib ilinadi. Qorboboning chanasi uchib o‘tib, sovg‘alar tashlaydi; qor kartalar ustiga yig‘iladi va sichqonchadan qochadi; archa yulduzini bossangiz uchqunlar sochiladi; 1-yanvar tunida salyut otiladi. Musiqada endi uchta qo‘shiq. Yengil qor barcha sahifalarda yog‘adi, uni ❄️ tugmasi bilan o‘chirish mumkin.",
    "В новогодней карточке на главной появилась ёлка желаний: напишите желание, и оно повиснет на ёлке игрушкой. Пролетают сани Деда Мороза и сбрасывают подарки, снег ложится на карточки и разлетается от курсора, звезда на ёлке рассыпает искры при нажатии, а в полночь 1 января будет салют. В музыке теперь три песни. Лёгкий снег идёт на всех страницах, его выключает кнопка ❄️.")),
 ("2026-12-14", "",
  L("Bas bette Jańa jıl: qar, shıraqlar hám «Jingle Bells»", "New Year on the home page: snow, lights and “Jingle Bells”", "Bosh sahifada Yangi yil: qor, chiroqlar va «Jingle Bells»", "Новый год на главной: снег, огни и «Jingle Bells»"),
  L("Bas bette Jańa jılǵa shekem sanaw, janıp-óshetuǵın shıraqlar, bezelgen shırsha hám qońırawlar payda boldı; pútkil bette qar jawadı. «Muzıka» túymesin bassańız, «Jingle Bells» oynaydı. Qardı hám muzıkanı óshiriwge boladı. 10-yanvarǵa shekem.",
    "The home page now has a countdown to the New Year, twinkling lights, a decorated tree and bells, with snow falling over the whole page. Press “Music” to hear “Jingle Bells”. Snow and music can be switched off. Until 10 January.",
    "Bosh sahifada Yangi yilgacha sanoq, yonib-o‘chadigan chiroqlar, bezatilgan archa va qo‘ng‘iroqlar paydo bo‘ldi; butun sahifada qor yog‘adi. «Musiqa» tugmasini bossangiz, «Jingle Bells» yangraydi. Qor va musiqani o‘chirish mumkin. 10-yanvargacha.",
    "На главной появились отсчёт до Нового года, мигающие огни, наряженная ёлка и колокольчики, а по всей странице идёт снег. Нажмите «Музыка», чтобы услышать «Jingle Bells». Снег и музыку можно выключить. До 10 января.")),
 ("2026-12-14", "",
  L("Usınıs xatları: jazılǵan tekst endi joǵalmaydı", "Recommendation letters: written text is no longer lost", "Tavsiyanomalar: yozilgan matn endi yo‘qolmaydi", "Рекомендательные письма: написанный текст больше не теряется"),
  L("Portalda xat jazǵanda joybar ózi saqlanadı («Saqlandı 14:32»), aynanı japqanda da saqlanadı. Internet úzilse, tekst usı qurılmada qaladı hám keyingi sapar qaytarıw usınıladı.",
    "When a letter is written in the portal, the draft now saves itself (“Saved 14:32”) and is saved when the window is closed. If the internet drops, the text stays on the device and is offered back next time.",
    "Portalda xat yozilganda qoralama o‘zi saqlanadi («Saqlandi 14:32»), oyna yopilganda ham saqlanadi. Internet uzilsa, matn shu qurilmada qoladi va keyingi safar qaytarish taklif qilinadi.",
    "Когда письмо пишут в портале, черновик теперь сохраняется сам («Сохранено 14:32») и при закрытии окна. Если пропал интернет, текст остаётся на устройстве, и в следующий раз его предложат вернуть.")),
 ("2026-12-14", "",
  L("Usınıs xatları: júklengen PDF te tekseriledi", "Recommendation letters: uploaded PDFs are checked too", "Tavsiyanomalar: yuklangan PDF ham tekshiriladi", "Рекомендательные письма: загруженные PDF тоже проверяются"),
  L("Muǵallim tayar PDF júklegende de portal onıń tekstin oqıp, basqa oqıwshınıń atı yamasa universiteti bar-joǵın tekseredi hám betin kórsetedi. Fayl hesh jerge jiberilmeydi; skaner etilgen PDF ushın eskertiw shıǵadı.",
    "When a teacher uploads a ready PDF, the portal now reads its text too and looks for another student’s name or university, with the page number. The file is not sent anywhere; a scanned PDF gets a note instead.",
    "O‘qituvchi tayyor PDF yuklaganda ham portal uning matnini o‘qib, boshqa o‘quvchining ismi yoki universiteti bor-yo‘qligini tekshiradi va betini ko‘rsatadi. Fayl hech qayerga yuborilmaydi; skaner qilingan PDF uchun eslatma chiqadi.",
    "Когда учитель загружает готовый PDF, портал теперь читает и его текст: ищет имя или университет другого ученика и показывает страницу. Файл никуда не отправляется; для скана PDF выводится заметка.")),
 ("2026-12-14", "",
  L("Usınıs xatları: PDF aldınan qátelerdi tekseriw", "Recommendation letters: a mistake check before the PDF", "Tavsiyanomalar: PDF oldidan xatolarni tekshirish", "Рекомендательные письма: проверка ошибок перед PDF"),
  L("Muǵallim portalda xat jazıp, «PDF jasaw» túymesin basqanda, portal tekstti tekseredi: basqa oqıwshınıń atı yamasa universiteti, toltırılmaǵan orınlar, «he» hám «she» aralasqanı, júdá qısqa yamasa uzın xat. Sheshimdi muǵallim ózi qabıllaydı.",
    "When a teacher writes a letter in the portal and presses “Make PDF”, the portal first checks the text: another student’s name or university, unfinished places, mixed “he” and “she”, a very short or long letter. The teacher always decides.",
    "O‘qituvchi portalda xat yozib, «PDF yasash» tugmasini bosganda, portal matnni tekshiradi: boshqa o‘quvchining ismi yoki universiteti, to‘ldirilmagan joylar, «he» va «she» aralashgani, juda qisqa yoki uzun xat. Qarorni o‘qituvchi o‘zi qabul qiladi.",
    "Когда учитель пишет письмо в портале и нажимает «Сделать PDF», портал сначала проверяет текст: имя или университет другого ученика, незаполненные места, смешение «he» и «she», слишком короткое или длинное письмо. Решение всегда за учителем.")),
 ("2026-12-14", "",
  L("Sertifikatlar sanı endi portaldan ózi jańalanadı", "Certificate count now updates itself from the portal", "Sertifikatlar soni endi portaldan o‘zi yangilanadi", "Число сертификатов теперь обновляется из портала само"),
  L("Bas bettegi, «Mektep haqqında», «Jetiskenlikler» hám direktor betlerindegi sertifikat sanı endi qolda jazılmaydı: portaldaǵı oqıwshılardıń barlıq sertifikatları (milliy hám xalıqaralıq) sanaladı hám sayt hár túni jańalanadı.",
    "The certificate figure on the home, About, Achievements and director pages is no longer typed by hand: it counts all student certificates in the portal (national and international) and the site refreshes it every night.",
    "Bosh sahifa, «Maktab haqida», «Yutuqlar» va direktor sahifalaridagi sertifikatlar soni endi qo‘lda yozilmaydi: portaldagi o‘quvchilarning barcha sertifikatlari (milliy va xalqaro) sanaladi va sayt har kecha yangilanadi.",
    "Число сертификатов на главной, на страницах «О школе», «Достижения» и директора больше не вписывается вручную: считаются все сертификаты учеников в портале (национальные и международные), сайт обновляет его каждую ночь.")),
 ("2026-12-14", "",
  L("Sertifikatlar: jańa «Áskeriy» dizayn hám dúzetiwler", "Certificates: new “Military” design and fixes", "Sertifikatlar: yangi «Harbiy» dizayn va tuzatishlar", "Сертификаты: новый дизайн «Военный» и исправления"),
  L("Sertifikat dizaynlarındaǵı kishi qorǵaw jazıwı endi mektep gerbine hám lentaǵa tiymeydi; barlıq dizaynlar tekserildi. Áskeriy-patriotlıq jarıslar ushın jańa «Áskeriy» dizayn hám tayar shablonlar qosıldı; sertifikat beriw beti endi túngi rejimde de isleydi.",
    "The small security line on certificates no longer touches the school crest and the ribbon; every design was checked. A new “Military” design and ready-made templates were added for military-patriotic competitions, and the certificate desk now has a night mode.",
    "Sertifikat dizaynlaridagi mayda himoya yozuvi endi maktab gerbi va lentaga tegmaydi; barcha dizaynlar tekshirildi. Harbiy-vatanparvarlik musobaqalari uchun yangi «Harbiy» dizayn va tayyor shablonlar qo‘shildi; sertifikat berish sahifasi endi tungi rejimda ham ishlaydi.",
    "Мелкая защитная строка на сертификатах больше не задевает герб школы и ленту; проверены все дизайны. Для военно-патриотических соревнований добавлены новый дизайн «Военный» и готовые шаблоны; страница выдачи сертификатов теперь работает и в ночном режиме.")),
 ("2026-12-09", "",
  L("Qaraqalpaqsha jazıw birdey boldı: «inglis», «anıq»", "Karakalpak spelling made consistent: “inglis”, “anıq”", "Qoraqalpoqcha yozuv bir xil bo‘ldi: «inglis», «anıq»", "Единое написание на каракалпакском: «inglis», «anıq»"),
  L("Saytıń qaraqalpaqsha betlerinde «ingliz» hám «aniq» (ózbekshe jazıw) «inglis» hám «anıq» bolıp dúzetildi — 26 faylda 69 orın. Telegram arxivindegi postlar ózgertilmedi.",
    "On the Karakalpak pages, the Uzbek spellings “ingliz” and “aniq” were changed to Karakalpak “inglis” and “anıq” — 69 places in 26 files. Telegram archive posts were left as written.",
    "Saytning qoraqalpoqcha sahifalarida «ingliz» va «aniq» (o‘zbekcha yozuv) «inglis» va «anıq» deb tuzatildi — 26 faylda 69 joy. Telegram arxividagi postlar o‘zgartirilmadi.",
    "На каракалпакских страницах узбекские написания «ingliz» и «aniq» заменены на каракалпакские «inglis» и «anıq» — 69 мест в 26 файлах. Посты из архива Telegram не менялись.")),
 ("2026-12-09", "",
  L("Google ushın qısqa jazıwlar endi tolıq gáp penen", "Google descriptions now end with a full sentence", "Google uchun qisqa tavsiflar endi to‘liq gap bilan", "Описания для Google теперь — полные предложения"),
  L("Google-da sayt silteme astında kórsetiletuǵın qısqa jazıw endi «…» menen úzilmeydi: múmkin bolsa tolıq gáp penen tamamlanadı. Bas bet hám kóp betlerde.",
    "The short text Google shows under a link to the site is no longer cut off with “…”: where possible it ends with a full sentence. On the home page and many other pages.",
    "Google’da sayt havolasi ostida ko‘rsatiladigan qisqa matn endi «…» bilan uzilmaydi: iloji bo‘lsa to‘liq gap bilan tugaydi. Bosh sahifa va ko‘plab sahifalarda.",
    "Короткий текст, который Google показывает под ссылкой на сайт, больше не обрывается на «…»: где возможно, он заканчивается полным предложением. На главной и многих других страницах.")),
 ("2026-12-09", "",
  L("Jetiskenlikler sanları astındaǵı derek anıǵıraq jazıldı", "Clearer source line under the achievement numbers", "Yutuqlar raqamlari ostidagi manba aniqroq yozildi", "Яснее подпись об источнике под цифрами достижений"),
  L("Bas bettegi jetiskenlikler sanları astında endi: «Maǵlıwmatlar derekleri: mektep esabatları, 2022/2023–2025/2026 oqıw jılları.»",
    "Under the achievement numbers on the home page it now says: “Data sources: school records, 2022/2023–2025/2026 school years.”",
    "Bosh sahifadagi yutuqlar raqamlari ostida endi: «Ma’lumotlar manbalari: maktab hisobotlari, 2022/2023–2025/2026 o‘quv yillari.»",
    "Под цифрами достижений на главной теперь написано: «Источники данных: отчёты школы, 2022/2023–2025/2026 учебные годы.»")),
 ("2026-12-09", "partners/",
  L("Hamkarlar qatarı ekran oqıǵıshlar ushın qolaylı boldı", "Partner logos easier for screen readers", "Hamkorlar qatori ekran o‘quvchilar uchun qulay bo‘ldi", "Логотипы партнёров удобнее для экранных дикторов"),
  L("Bas bettegi aylanıp turatuǵın hamkarlar qatarında hár hamkar endi tek bir ret oqıladı hám Tab penen bir ret ótiledi (burın 2 ret). Kórinisi ózgermedi.",
    "In the scrolling partner strip on the home page, each partner is now read out and reached with Tab only once (before: twice). It looks the same.",
    "Bosh sahifadagi aylanib turuvchi hamkorlar qatorida har bir hamkor endi faqat bir marta o‘qiladi va Tab bilan bir marta o‘tiladi (avval 2 marta). Ko‘rinishi o‘zgarmadi.",
    "В бегущей строке партнёров на главной каждый партнёр теперь озвучивается и выбирается клавишей Tab один раз (раньше дважды). Внешне ничего не изменилось.")),
 ("2026-12-09", "",
  L("Kóriwler sanaǵı dúzetildi", "View counter fixed", "Ko‘rishlar hisoblagichi tuzatildi", "Счётчик просмотров исправлен"),
  L("Saytıń tómenindegi kóriwler sanaǵı endi bos «…» kórsetpeydi: san júklenbese, ol qatar jasırınadı.",
    "The view counter at the bottom of the site no longer shows an empty “…”: if a number can’t load, that line is hidden.",
    "Sayt pastidagi ko‘rishlar hisoblagichi endi bo‘sh «…» ko‘rsatmaydi: son yuklanmasa, u qator yashiriladi.",
    "Счётчик просмотров внизу сайта больше не показывает пустое «…»: если число не загрузилось, строка скрывается.")),
 ("2026-12-09", "contact/",
  L("Jumıs waqtı anıǵıraq jazıldı", "Clearer school hours", "Ish vaqti aniqroq yozildi", "Часы работы указаны точнее"),
  L("Endi saytta eki waqıt bólek kórsetiledi: sabaqlar dúyshembi–juma, administraciya dúyshembi–shembi, 08:30–17:00. Bas bette, baylanıs betinde, saytıń tómeninde hám «Kóp beriletuǵın sorawlar»da.",
    "The site now shows two times separately: lessons Monday–Friday, the school office (administration) Monday–Saturday, 08:30–17:00. On the home page, the contact page, the footer and in the FAQ.",
    "Endi saytda ikki vaqt alohida ko‘rsatiladi: darslar dushanba–juma, ma’muriyat dushanba–shanba, 08:30–17:00. Bosh sahifada, aloqa sahifasida, sayt pastida va «Ko‘p beriladigan savollar»da.",
    "Теперь на сайте два времени показаны отдельно: уроки пн–пт, администрация пн–сб, 08:30–17:00. На главной, на странице контактов, внизу сайта и в разделе «Частые вопросы».")),
 ("2026-12-07", "news/2026-12-07-morning-assembly-34-years-of-the/",
  L("Jańalıq: Konstituciya kúnine azanǵı saplanıw", "News: morning assembly for Constitution Day", "Yangilik: Konstitutsiya kuniga ertalabki saf", "Новость: утренняя линейка ко Дню Конституции"),
  L("Konstituciyanıń 34 jıllıǵına baǵıshlanǵan azanǵı saplanıw haqqında jańalıq 5 súwret penen qosıldı.",
    "A news post with 5 photos about the morning assembly for the 34th anniversary of the Constitution.",
    "Konstitutsiyaning 34 yilligiga bag‘ishlangan ertalabki saf haqida yangilik 5 ta surat bilan qo‘shildi.",
    "Добавлена новость с 5 фотографиями об утренней линейке к 34-летию Конституции.")),
 ("2026-12-05", "games/",
  L("Jańa bet: Oyınlar — 5 oyın", "New page: Games — 5 games", "Yangi sahifa: O‘yinlar — 5 o‘yin", "Новая страница: Игры — 5 игр"),
  L("Matematika sprinti, Inglis sózleri sprinti (IELTS/SAT), Kúnlik sóz (qaraqalpaqsha), Bayraqlar hám paytaxtlar, Ximiyalıq elementler. Oyna hám úyren!",
    "Maths sprint, English word sprint (IELTS/SAT), Word of the day (Karakalpak), Flags & capitals and the Periodic table quiz. Play and learn!",
    "Matematika sprinti, Ingliz so‘zlari sprinti (IELTS/SAT), Kunlik so‘z (qoraqalpoqcha), Bayroqlar va poytaxtlar, Kimyoviy elementlar. O‘yna va o‘rgan!",
    "Математический спринт, Спринт английских слов (IELTS/SAT), Слово дня (каракалпакский), Флаги и столицы и Таблица Менделеева. Играй и учись!")),
 ("2026-12-05", "",
  L("Saytqa kiriw hám dizimnen ótiw — hár bettiń joqarısında", "Log in and sign up — at the top of every page", "Saytga kirish va ro‘yxatdan o‘tish — har sahifa tepasida", "Вход и регистрация — вверху каждой страницы"),
  L("Hár bettiń joqarǵı ońında «Kiriw» hám «Dizimnen ótiw» túymeleri payda boldı. Portalǵa kirgennen keyin «Xosh kelipsiz» hám atıńız kórinedi; menyuda kabinet, profil, úy jumısı, testler, forum hám shıǵıw bar. Kirgennen keyin oqıp atırǵan betińizge qaytasız.",
    "“Log in” and “Sign up” buttons now sit at the top right of every page. Once you log into the portal, you see “Welcome” and your name, with a menu for your dashboard, profile, homework, quizzes, the forum and logging out. After logging in you come back to the page you were reading.",
    "Har sahifaning yuqori o‘ng burchagida «Kirish» va «Ro‘yxatdan o‘tish» tugmalari paydo bo‘ldi. Portalga kirgach «Xush kelibsiz» va ismingiz ko‘rinadi; menyuda kabinet, profil, uy vazifasi, testlar, forum va chiqish bor. Kirgandan keyin o‘qiyotgan sahifangizga qaytasiz.",
    "Вверху справа на каждой странице появились кнопки «Войти» и «Регистрация». После входа в портал вы видите «Добро пожаловать» и своё имя, а в меню — кабинет, профиль, домашние задания, тесты, форум и выход. После входа вы возвращаетесь на ту же страницу.")),
 ("2026-12-05", "news/2026-12-04-the-ambassador-of-hungary-will-hold/#comments",
  L("Pikirler: juwap beriw, unatıw hám basqa da", "Comments: replies, likes and more", "Izohlar: javob berish, yoqtirish va boshqalar", "Комментарии: ответы, лайки и не только"),
  L("Endi hár pikirge juwap beriwge boladı — juwaplar sáwbet bolıp kórinedi. Unaǵan pikirge ❤ basıń, óz pikirińizdi 15 minut ishinde ózgertiń yamasa óshiriń, qaǵıydaǵa say kelmeytuǵın pikir haqqında xabar beriń. Mektep xızmetkerleriniń juwapları ✓ MEKTEP belgisi menen shıǵadı.",
    "You can now reply to any comment, and replies show as a conversation. Tap ❤ on comments you like, edit your own comment within 15 minutes or delete it, and report comments that break the rules. Answers from school staff carry a ✓ SCHOOL badge.",
    "Endi har bir izohga javob berish mumkin — javoblar suhbat ko‘rinishida chiqadi. Yoqqan izohga ❤ bosing, o‘z izohingizni 15 daqiqa ichida tahrirlang yoki o‘chiring, qoidaga zid izoh haqida xabar bering. Maktab xodimlarining javoblari ✓ MAKTAB belgisi bilan chiqadi.",
    "Теперь на любой комментарий можно ответить — ответы показываются как беседа. Ставьте ❤ понравившимся комментариям, изменяйте свой комментарий в течение 15 минут или удаляйте его, сообщайте о нарушениях. Ответы сотрудников школы отмечены значком ✓ ШКОЛА.")),
 ("2026-12-05", "teachers/",
  L("Muǵallimlerdiń baylanısları — tek portal paydalanıwshılarına", "Teachers’ contacts — for portal members only", "O‘qituvchilar kontaktlari — faqat portal a’zolariga", "Контакты учителей — только для участников портала"),
  L("Muǵallimlerdiń jeke telefon nomerleri hám Telegram atları ashıq saytta endi kórinbeydi. Mektep oqıwshıları, muǵallimler hám administraciya portalǵa kirip, muǵallim profilinde baylanıslardı kóre aladı. Mekteptiń telefonı hámmege ashıq.",
    "Teachers’ personal phone numbers and Telegram usernames are no longer shown on the public website. Students, teachers and staff of the school can log into the portal to see them on the teacher’s profile. The school’s phone number stays open to everyone.",
    "O‘qituvchilarning shaxsiy telefon raqamlari va Telegram nomlari ochiq saytda endi ko‘rinmaydi. Maktab o‘quvchilari, o‘qituvchilar va ma’muriyat portalga kirib, o‘qituvchi profilida kontaktlarni ko‘rishi mumkin. Maktab telefoni hammaga ochiq.",
    "Личные номера телефонов и Telegram учителей больше не показываются на открытом сайте. Ученики, учителя и сотрудники школы видят их в профиле учителя после входа в портал. Телефон школы открыт для всех.")),
 ("2026-12-05", "games/sprint/",
  L("Matematika sprinti: jıllıǵıw, seriyalar hám qátelerdi kóriw", "Maths sprint: warm-up, streaks and mistake review", "Matematika sprinti: qizish, seriyalar va xatolarni ko‘rish", "Математический спринт: разминка, серии и разбор ошибок"),
  L("Oyın aldınan klass tańlanadı hám keri sanaw baslanadı. Qatar durıs juwaplar ushın 🔥 seriya, dawıstı óshiriw, toqtatıw túymesi hám aqırında qáteler talqılawı qosıldı. Klasstıń ballı — eń jaqsı 5 oqıwshınıń jıyındısı.",
    "Pick your class, then a countdown starts. New: a 🔥 streak for answers in a row, a sound switch, a stop button and a review of your mistakes at the end. A class’s score is now the total of its best 5 players.",
    "O‘yindan oldin sinf tanlanadi va teskari sanoq boshlanadi. Ketma-ket to‘g‘ri javoblar uchun 🔥 seriya, ovozni o‘chirish, to‘xtatish tugmasi va oxirida xatolar tahlili qo‘shildi. Sinf balli — eng yaxshi 5 o‘quvchining yig‘indisi.",
    "Перед игрой выбирается класс и идёт обратный отсчёт. Добавлены 🔥 серия за правильные ответы подряд, выключатель звука, кнопка «Стоп» и разбор ошибок в конце. Очки класса — сумма 5 лучших игроков.")),
 ("2026-12-04", "games/sprint/",
  L("Jańa oyın: Matematika sprinti", "New game: Maths sprint", "Yangi o‘yin: Matematika sprinti", "Новая игра: Математический спринт"),
  L("60 sekundta neshe mısal sheshe alasań? 3 dáreje, reyting hám klasslar jarısı — klasıń ushın ball jıyna!",
    "How many problems can you solve in 60 seconds? 3 levels, a leaderboard and a class battle — score points for your class!",
    "60 soniyada nechta misol yecha olasan? 3 daraja, reyting va sinflar bellashuvi — sinfing uchun ball to‘pla!",
    "Сколько примеров ты решишь за 60 секунд? 3 уровня, рейтинг и битва классов — набирай очки для своего класса!")),
 ("2026-12-04", "projects/komfort-zonani-joq-etiw/",
  L("Kitap 4 tilde hám pikirler menen", "The book in 4 languages, with comments", "Kitob 4 tilda va izohlar bilan", "Книга на 4 языках и с комментариями"),
  L("«Komfort zonanı joq etiw» kitabı qayta redakciyalandı hám inglis, ózbek, rus tillerine awdarıldı. Hár bólimniń astında pikir qaldırıwǵa boladı.",
    "“Komfort zonanı joq etiw” has been proofread again and translated into English, Uzbek and Russian. You can now leave a comment under every chapter.",
    "«Komfort zonani yo‘q qilish» kitobi qayta tahrir qilindi va ingliz, o‘zbek, rus tillariga tarjima qilindi. Har bir bo‘lim ostida izoh qoldirish mumkin.",
    "Книга «Уничтожь зону комфорта» заново отредактирована и переведена на английский, узбекский и русский. Под каждой главой можно оставить комментарий.")),
 ("2026-12-04", "projects/",
  L("Jańa bet: Oqıwshılar joybarları", "New: Student projects", "Yangi: O‘quvchilar loyihalari", "Новое: Проекты учеников"),
  L("Oqıwshılarımızdıń kitapları, izertlewleri hám joybarları. Birinshisi — Islam Sarsenbaevtıń «Komfort zonanı joq etiw» kitabı, saytta bólim-bólim oqıń.",
    "Books, research and projects by our students. The first is Islam Sarsenbaev’s book “Komfort zonanı joq etiw”, to read online chapter by chapter.",
    "O‘quvchilarimizning kitoblari, tadqiqotlari va loyihalari. Birinchisi — Islam Sarsenbaevning «Komfort zonanı joq etiw» kitobi, saytda bo‘limma-bo‘lim o‘qing.",
    "Книги, исследования и проекты наших учеников. Первая — книга Ислама Сарсенбаева «Komfort zonanı joq etiw», читать онлайн по главам.")),
 ("2026-12-04", "events/",
  L("Jańa bet: Ilajlarǵa onlayn jazılıw", "New: Sign up for events online", "Yangi: Tadbirlarga onlayn yozilish", "Новое: онлайн-запись на мероприятия"),
  L("Mektep ushırasıwlarına bir minutta jazılıń: QR-kodlı bilet, kalendarǵa qosıw hám spikerge sorawlar dawıs beriw menen. Birinshi — Vengriya Elshisi menen ushırasıw.",
    "Sign up for school events in a minute: a ticket with a QR code, add to your calendar, and questions for the speaker with voting. First up: the meeting with the Ambassador of Hungary.",
    "Maktab tadbirlariga bir daqiqada yoziling: QR-kodli chipta, kalendarga qo‘shish va spikerga ovoz berish bilan savollar. Birinchisi — Vengriya elchisi bilan uchrashuv.",
    "Записывайтесь на мероприятия школы за минуту: билет с QR-кодом, добавление в календарь и вопросы спикеру с голосованием. Первое — встреча с послом Венгрии.")),
 ("2026-12-04", "news/",
  L("Jańalıqlar beti jańa kóriniste", "A new look for the News page", "Yangiliklar sahifasi yangi ko‘rinishda", "Новый вид страницы новостей"),
  L("Eń sońǵı jańalıq úlken karta bolıp shıǵadı. Jańalıqlardı túri hám jılı boyınsha saralań, sózler menen izleń; jańalıqlar jıllar boyınsha toparlanǵan. Fotosúwretler tolıq kórinedi, jańa jańalıqlarda «Jańa» belgisi bar, Telegram kanalǵa jazılıw hám RSS lenta qosıldı.",
    "The latest story now has a big card. Filter posts by type and year, or search them by any word; posts are grouped by year. Photos show in full, new posts carry a “New” badge, and you can subscribe on Telegram or by RSS.",
    "Eng so‘nggi yangilik katta kartada chiqadi. Yangiliklarni turi va yili bo‘yicha saralang, so‘z bilan qidiring; yangiliklar yillar bo‘yicha guruhlangan. Suratlar to‘liq ko‘rinadi, yangi xabarlarda «Yangi» belgisi bor, Telegram kanalga obuna va RSS lenta qo‘shildi.",
    "Главная новость теперь в большой карточке. Новости можно фильтровать по типу и году и искать по любому слову; они сгруппированы по годам. Фото видны полностью, у свежих новостей значок «Новое», добавлены подписка в Telegram и RSS-лента.")),
 ("2026-12-04", "",
  L("Bas bette: jaqın waqıyalarǵa jazılıw", "Home page: sign up for upcoming events", "Bosh sahifada: yaqin tadbirlarga yozilish", "На главной: запись на ближайшие события"),
  L("«Jaqın waqıyalar» bóliminde Waqıyalar betindegi ushırasıwlar kórinedi hám olarǵa bir basıw menen jazılıwǵa boladı. Hár waqıyanıń shólkemlestiriwshisi hám baslawshısı kórsetiledi, olardıń atı profilge alıp baradı.",
    "The “Coming up” section now lists the meetings from the Events page with a one-tap sign-up. Every event shows its organizer and speaker, and their names link to their profiles.",
    "«Yaqin tadbirlar» bo‘limida Tadbirlar sahifasidagi uchrashuvlar ko‘rinadi va ularga bir bosishda yozilish mumkin. Har bir tadbirning tashkilotchisi va ma’ruzachisi ko‘rsatiladi, ularning ismi profilga olib boradi.",
    "В разделе «Скоро» теперь показаны встречи со страницы «События» с записью в одно касание. У каждого события указаны организатор и спикер, их имена ведут на профили.")),
 ("2026-12-04", "",
  L("Oqıwshılar portalǵa birden kiredi", "Students can use the portal straight away", "O‘quvchilar portalga darhol kiradi", "Ученики сразу попадают в портал"),
  L("Oqıwshılar dizimnen ótkennen keyin kútpesten portaldan paydalana baslaydı. Oqıwshılar forumı «Oqıwshılarǵa» menyusına hám saytıń tómenine qosıldı; portaldıń barlıq betlerinde birdey menyu.",
    "Students can use the portal right after signing up, without waiting for approval. The Student forum is now in the “Students” menu and the footer, and every portal page has the same menu.",
    "O‘quvchilar ro‘yxatdan o‘tgach kutmasdan portaldan foydalana boshlaydi. O‘quvchilar forumi «O‘quvchilarga» menyusiga va sayt pastiga qo‘shildi; portalning barcha sahifalarida bir xil menyu.",
    "Ученики пользуются порталом сразу после регистрации, без ожидания подтверждения. Форум учеников добавлен в меню «Ученикам» и в подвал сайта, на всех страницах портала одинаковое меню.")),
 ("2026-12-04", "news/2026-12-04-the-ambassador-of-hungary-will-hold/#comments",
  L("Jańalıqlarǵa pikir jazıw", "Comments on news posts", "Yangiliklarga izoh yozish", "Комментарии к новостям"),
  L("Endi hár bir jańalıqtıń astında pikir jaza alasız — dizimnen ótiwdiń keregi joq. Mektep sorawlarıńızǵa sol jerde juwap beredi.",
    "You can now comment under every news post, no sign-up needed. The school can answer your questions right there.",
    "Endi har bir yangilik ostida izoh yozishingiz mumkin — ro‘yxatdan o‘tish shart emas. Maktab savollaringizga shu yerda javob beradi.",
    "Теперь под каждой новостью можно оставить комментарий без регистрации. Школа может ответить на ваши вопросы прямо там.")),
 ("2026-12-04", "news/2026-12-04-gulnura-nietbaeva-earns-a-b-national/",
  L("Jańalıq: Gulnura Nietbaeva — B+ milliy sertifikat", "News: Gulnura Nietbaeva — B+ national certificate", "Yangilik: Gulnura Nietbaeva — B+ milliy sertifikat", "Новость: Гульнура Ниетбаева — сертификат B+"),
  L("9-«B» klass oqıwshısı qaraqalpaq tilinen B+ aldı. Jańalıqta sertifikattıń súwreti, profilinde súwret hám jetiskenlik.",
    "A Grade 9-B student earned B+ in Karakalpak. The news shows her certificate; her profile now has her photo and the achievement.",
    "9-«B» sinf o‘quvchisi qoraqalpoq tilidan B+ oldi. Yangilikda sertifikat surati, profilida surat va yutuq.",
    "Ученица 9 «Б» получила B+ по каракалпакскому. В новости — фото сертификата, в профиле — фото и достижение.")),
 ("2026-12-04", "classes/10-b/razatdinov-sultanbek/",
  L("Oqıwshı profillerinde súwretler", "Photos on student profiles", "O‘quvchi profillarida suratlar", "Фото в профилях учеников"),
  L("Oqıwshı profillerine endi súwret qosıwǵa boladı. Birinshi — Sultanbek Razatdinov; onıń olimpiada jańalıǵı da jańalandı.",
    "Student profiles can now show a photo. The first is Sultanbek Razatdinov, whose olympiad news story has also been updated.",
    "O‘quvchi profillariga endi surat qo‘shish mumkin. Birinchisi — Sultanbek Razatdinov; uning olimpiada yangiligi ham yangilandi.",
    "В профилях учеников теперь можно показывать фото. Первый — Султанбек Разатдинов; новость о его олимпиаде тоже обновлена.")),
 ("2026-12-04", "teachers/qudaybergenov-maxmut/",
  L("Muǵallim súwreti: Maxmut Qudaybergenov", "Teacher photo: Maxmut Qudaybergenov", "O‘qituvchi surati: Maxmut Qudaybergenov", "Фото учителя: Махмут Кудайбергенов"),
  L("Maxmut Qudaybergenovtıń súwreti profilge, muǵallimler betine, sabaq kestesine hám klass plakatlarına qosıldı.",
    "Maxmut Qudaybergenov’s photo is now on his profile, the Teachers page, the timetable and the class posters.",
    "Maxmut Qudaybergenovning surati profiliga, o‘qituvchilar sahifasiga, dars jadvaliga va sinf plakatlariga qo‘shildi.",
    "Фото Махмута Кудайбергенова добавлено в его профиль, на страницу учителей, в расписание и на плакаты классов.")),
 ("2026-12-04", "news/2026-11-28-jarqin-begalieva-sets-a-record-with/",
  L("Jańalıq: Jarqin Begalieva — attestaciyada 98 ball", "News: Jarqin Begalieva — 98 points at attestation", "Yangilik: Jarqin Begalieva — attestatsiyada 98 ball", "Новость: Жаркин Бегалиева — 98 баллов на аттестации"),
  L("Jarqin Begalievanıń rekord nátiyjesi haqqında jańalıq qosıldı, jetiskenlik onıń profiline de jazıldı.",
    "A news post about Jarqin Begalieva’s record attestation result, also added to her profile.",
    "Jarqin Begalievaning rekord natijasi haqida yangilik qo‘shildi, yutuq uning profiliga ham yozildi.",
    "Добавлена новость о рекордном результате Жаркин Бегалиевой на аттестации; достижение также внесено в её профиль.")),
 ("2026-12-04", "teachers/qurbanbaeva-malika/",
  L("Muǵallim súwreti: Malika Qurbanbaeva", "Teacher photo: Malika Qurbanbaeva", "O‘qituvchi surati: Malika Qurbanbaeva", "Фото учителя: Малика Курбанбаева"),
  L("Malika Qurbanbaevanıń súwreti profilge, muǵallimler betine hám sabaq kestesine qosıldı.",
    "Malika Qurbanbaeva’s photo is now on her profile, the Teachers page and the timetable.",
    "Malika Qurbanbaevaning surati profiliga, o‘qituvchilar sahifasiga va dars jadvaliga qo‘shildi.",
    "Фото Малики Курбанбаевой добавлено в её профиль, на страницу учителей и в расписание.")),
 ("2026-12-04", "abroad/hungary/",
  L("Jańa bet: Vengriya — Stipendium Hungaricum", "New: Hungary, Stipendium Hungaricum", "Yangi: Vengriya — Stipendium Hungaricum", "Новое: Венгрия — Stipendium Hungaricum"),
  L("Vengriya elshisi menen onlayn ushırasıwǵa tayarlanıń: grant shártleri, tańlaw basqıshları, 37 universitet kartası, hújjetler dizimi hám sorawlar quralı.",
    "Get ready for the online meeting with the Ambassador of Hungary: scholarship terms, selection steps, a map of 37 universities, a document checklist and a question builder.",
    "Vengriya elchisi bilan onlayn uchrashuvga tayyorlaning: grant shartlari, tanlov bosqichlari, 37 ta universitet xaritasi, hujjatlar ro‘yxati va savollar vositasi.",
    "Подготовьтесь к онлайн-встрече с послом Венгрии: условия стипендии, этапы отбора, карта 37 университетов, чек-лист документов и конструктор вопросов.")),
 ("2026-12-04", "",
  L("«Házir saytta» sanaǵıshı", "“Online now” counter", "«Hozir saytda» hisoblagichi", "Счётчик «Сейчас на сайте»"),
  L("Hár bettiń eń tómeninde endi dál usı waqıtta saytta neshe adam barı kórinedi. San tiri jańalanadı; bir adam bir neshe bet ashsa da bir ret sanaladı.",
    "The bottom of every page now shows how many people are on the website right now. The number updates live, and a person with several pages open counts once.",
    "Har bir sahifaning eng pastida endi ayni paytda saytda nechta odam borligi ko‘rinadi. Son jonli yangilanadi; bir odam bir nechta sahifa ochsa ham bir marta sanaladi.",
    "Внизу каждой страницы теперь видно, сколько человек сейчас на сайте. Число обновляется в реальном времени; человек с несколькими открытыми страницами считается один раз.")),
 ("2026-12-04", "timetable/",
  L("Keste: kúnlik ózgerisler hám almastırıwshı tabıw", "Timetable: daily changes and a substitute finder", "Jadval: kunlik o‘zgarishlar va almashtiruvchi topish", "Расписание: изменения на день и поиск замены"),
  L("Sabaq keste betinde endi sol kúngi ózgerisler kórinedi: almastırıw, bolmaytuǵın, qosımsha hám kóshirilgen sabaqlar, mektepte joq muǵallimler. Ózgeris klass hám muǵallim kestesinde belgilenedi hám kún ótkennen soń óz-ózinen joǵaladı. Muǵallim joq bolsa — «Almastırıwshı tabıw» túymesi sol waqıtta bos muǵallimlerdi kórsetedi: sol pán muǵallimleri birinshi, búgin mektepte barları belgilengen, bir basıw menen qońıraw etiw múmkin.",
    "The Timetable page now shows the day’s changes: substitutes, cancelled, extra and moved lessons, and teachers who are away. Changes are marked in class and teacher timetables and disappear by themselves after the day. When a teacher is missing, “Find a substitute” lists the teachers free at that time — same-subject teachers first, those already at school marked — with a one-tap call button.",
    "Dars jadvali sahifasida endi kunlik o‘zgarishlar ko‘rinadi: almashtirish, bo‘lmaydigan, qo‘shimcha va ko‘chirilgan darslar, maktabda yo‘q o‘qituvchilar. O‘zgarish sinf va o‘qituvchi jadvalida belgilanadi va kun o‘tgach o‘zi yo‘qoladi. O‘qituvchi yo‘q bo‘lsa — «Almashtiruvchi topish» tugmasi o‘sha vaqtda bo‘sh o‘qituvchilarni ko‘rsatadi: shu fan o‘qituvchilari birinchi, bugun maktabda borlari belgilangan, bir bosishda qo‘ng‘iroq qilish mumkin.",
    "На странице расписания теперь видны изменения на день: замены, отменённые, дополнительные и перенесённые уроки, отсутствующие учителя. Изменения отмечаются в расписании класса и учителя и сами исчезают после этого дня. Если учителя нет, кнопка «Найти замену» покажет свободных в это время учителей — сначала того же предмета, с отметкой, кто уже в школе, и кнопкой звонка.")),
 ("2026-12-04", "timetable/",
  L("QR plakatta: háptelik keste hám muǵallimler", "QR poster: weekly timetable and teachers", "QR plakatda: haftalik jadval va o‘qituvchilar", "QR-плакат: расписание на неделю и учителя"),
  L("Klass esigi plakatına klasstıń pútkil háptelik sabaq kestesi (reńli, qońıraw waqıtları menen) hám sol klassta sabaq beretuǵın barlıq muǵallimler súwreti menen qosıldı.",
    "The classroom-door poster now shows the class’s full weekly timetable (in colour, with bell times) and every teacher who teaches the class, with photos.",
    "Sinf eshigi plakatiga sinfning butun haftalik dars jadvali (rangli, qo‘ng‘iroq vaqtlari bilan) va shu sinfda dars beradigan barcha o‘qituvchilar surati bilan qo‘shildi.",
    "На плакат для двери класса добавлены полное расписание на неделю (в цвете, со временем звонков) и все учителя класса с фотографиями.")),
 ("2026-12-04", "timetable/",
  L("Klass esigi ushın QR plakat", "QR posters for classroom doors", "Sinf eshigi uchun QR plakat", "QR-плакаты для дверей классов"),
  L("Sabaq kestesindegi «Bólisiw» → «Basıp shıǵarıw» endi A4 plakat beredi: mektep logotipi, klass, klass basshısı, logotipli QR kod, qońıraw kestesi hám baylanıs. Barlıq klasslar ushın bir basıwda basıp shıǵarıwǵa boladı.",
    "Timetable → Share → Print now gives an A4 poster with the school logo, the class, the class teacher, a QR code with the logo, bell times and contacts. All classes can be printed in one go.",
    "Dars jadvalidagi «Ulashish» → «Chop etish» endi A4 plakat beradi: maktab logotipi, sinf, sinf rahbari, logotipli QR kod, qo‘ng‘iroq jadvali va aloqa. Barcha sinflar uchun bir bosishda chop etish mumkin.",
    "«Поделиться» → «Печать» в расписании теперь даёт плакат A4: логотип школы, класс, классный руководитель, QR-код с логотипом, звонки и контакты. Можно напечатать сразу для всех классов.")),
 ("2026-12-04", "whatsnew/",
  L("«Saytta ne jańalıq» jańa kóriniste", "A new look for What’s new", "«Saytda nima yangi» yangi ko‘rinishda", "Новый вид «Что нового»"),
  L("Jańalanıwlar kúnler boyınsha toparlandı; tiykarǵıları súwret penen úlken kartada, kishileri bir qatarda. «Kim ushın» filtri (ata-analar, oqıwshılar, muǵallimler), «Tek jańaları» túymesi hám Telegramǵa tayar háptelik qısqasha mazmun qosıldı.",
    "Updates are now grouped by day: highlights get a big card with a picture, small changes a single line. New: a “For” filter (parents, students, teachers), an “Only new” button and a weekly summary ready to post on Telegram.",
    "Yangilanishlar kunlar bo‘yicha guruhlandi; asosiylari surat bilan katta kartada, kichiklari bir qatorda. «Kim uchun» filtri (ota-onalar, o‘quvchilar, o‘qituvchilar), «Faqat yangilari» tugmasi va Telegramga tayyor haftalik qisqacha mazmun qo‘shildi.",
    "Обновления сгруппированы по дням: главные — большой карточкой с картинкой, небольшие — одной строкой. Добавлены фильтр «Для кого» (родители, ученики, учителя), кнопка «Только новые» и готовые итоги недели для Telegram.")),
 ("2026-12-04", "timetable/",
  L("Sabaq keste: muǵallim joq bolsa eskertiw", "Timetable: absent-teacher warnings", "Dars jadvali: o‘qituvchi yo‘q bo‘lsa ogohlantirish", "Расписание: предупреждение об отсутствии учителя"),
  L("Búgingi sabaqlarda Telegram bot maǵlıwmatı boyınsha muǵallimniń jaǵdayı kórinedi: jasıl — mektepte, qızǵılt sarı — ele kelmedi yamasa keshigedi, qızıl — búgin joq. Hár 2 minutta jańalanadı.",
    "Today’s lessons now show each teacher’s status from the Telegram attendance bot: green — at school, amber — not here yet or running late, red — absent today. Updates every 2 minutes.",
    "Bugungi darslarda Telegram bot ma’lumoti bo‘yicha o‘qituvchining holati ko‘rinadi: yashil — maktabda, to‘q sariq — hali kelmadi yoki kechikadi, qizil — bugun yo‘q. Har 2 daqiqada yangilanadi.",
    "В сегодняшних уроках виден статус учителя по данным Telegram-бота: зелёный — в школе, оранжевый — ещё не пришёл или задерживается, красный — сегодня отсутствует. Обновляется каждые 2 минуты.")),
 ("2026-12-04", "timetable/",
  L("Hár klass ushın silteme hám QR kod", "A link and QR code for every class", "Har bir sinf uchun havola va QR kod", "Ссылка и QR-код для каждого класса"),
  L("«Bólisiw» túymesi klass kestesiniń tikkeley siltemesin beredi (mısalı, …/timetable/#10-B): Telegram yamasa WhatsApp arqalı jiberiń, al QR kodtı basıp shıǵarıp, klass esigine ilip qoyıń.",
    "The new Share button gives a direct link to a class timetable (e.g. …/timetable/#10-B): send it on Telegram or WhatsApp, or print the QR code for the classroom door.",
    "«Ulashish» tugmasi sinf jadvalining to‘g‘ridan-to‘g‘ri havolasini beradi (masalan, …/timetable/#10-B): Telegram yoki WhatsApp orqali yuboring, QR kodni esa chop etib, sinf eshigiga osib qo‘ying.",
    "Кнопка «Поделиться» даёт прямую ссылку на расписание класса (например, …/timetable/#10-B): отправьте её в Telegram или WhatsApp, а QR-код распечатайте для двери класса.")),
 ("2026-12-04", "timetable/",
  L("Sabaq keste: muǵallimler profilge silteme menen", "Timetable: teachers link to their profiles", "Dars jadvali: o‘qituvchilar profilga havola bilan", "Расписание: учителя со ссылкой на профиль"),
  L("Kún kórinisinde hár bir sabaqta muǵallimniń súwreti hám atı shıǵadı — basıp, onıń profiline ótiw, qońıraw etiw yamasa Telegramda jazıw múmkin.",
    "In the day view every lesson shows its teachers with a photo — tap to open their profile, call them or message them on Telegram.",
    "Kun ko‘rinishida har bir darsda o‘qituvchining surati va ismi chiqadi — bosib, uning profiliga o‘tish, qo‘ng‘iroq qilish yoki Telegramda yozish mumkin.",
    "В дневном виде у каждого урока показаны учителя с фото — нажмите, чтобы открыть профиль, позвонить или написать в Telegram.")),
 ("2026-12-04", "timetable/",
  L("7-C: ximiya — ekinshi topar muǵallimi", "7-C: second chemistry group teacher", "7-C: kimyo — ikkinchi guruh o‘qituvchisi", "7-C: учитель второй группы по химии"),
  L("7-C klasında dúyshembi 3–4 hám siyshembi 4–5 sabaqlarda ximiyanıń ekinshi toparın Abadan Uteniyazova ótedi. Keste hám PDF fayllar jańalandı.",
    "In 7-C, Abadan Uteniyazova teaches the second chemistry group on Monday (lessons 3–4) and Tuesday (lessons 4–5). The timetable and PDFs are updated.",
    "7-C sinfida dushanba 3–4 va seshanba 4–5 darslarda kimyoning ikkinchi guruhini Abadan Uteniyazova o‘tadi. Jadval va PDF fayllar yangilandi.",
    "В 7-C вторую группу по химии в понедельник (3–4 уроки) и вторник (4–5 уроки) ведёт Абадан Утениязова. Расписание и PDF обновлены.")),
 ("2026-12-04", "teachers/",
  L("Tuwılǵan kúnler — ıqsham qatarda", "Birthdays in one compact row", "Tug‘ilgan kunlar — ixcham qatorda", "Дни рождения — в одной строке"),
  L("Muǵallimler betinde jaqın arada tuwılǵan kúnler bir aylanatuǵın qatarǵa jıynaldı. Tuwılǵan kúni muǵallimniń kartasında «🎂 Búgin tuwılǵan kúni!» lentası shıǵadı.",
    "Upcoming birthdays on the Teachers page are now one scrolling row. On a teacher’s birthday their card shows a “🎂 Birthday today!” ribbon.",
    "O‘qituvchilar sahifasida yaqin tug‘ilgan kunlar bitta suriladigan qatorga yig‘ildi. Tug‘ilgan kuni o‘qituvchi kartasida «🎂 Bugun tug‘ilgan kuni!» lentasi chiqadi.",
    "Ближайшие дни рождения на странице учителей собраны в одну прокручиваемую строку. В день рождения на карточке учителя появляется лента «🎂 Сегодня день рождения!».")),
 ("2026-12-04", "news/2026-12-01-language-is-a-river-the-heart/",
  L("Jańalıqlarda video hám súwret galereyası", "Video and photo galleries in news", "Yangiliklarda video va surat galereyasi", "Видео и фотогалереи в новостях"),
  L("Jańalıqlarǵa endi video hám kóp súwret qosıwǵa boladı. Birinshisi — 1-dekabr, Qaraqalpaq tiline mámleketlik til biyligi berilgen kún bayramı (9 súwret). Gúlshexra Qarlıbaevanıń profiline de qosıldı.",
    "News posts can now include a video and a photo gallery. The first is the 1 December Karakalpak State Language Day celebration (9 photos), also added to Gulshexra Qarlıbaeva’s profile.",
    "Yangiliklarga endi video va ko‘p surat qo‘shish mumkin. Birinchisi — 1-dekabr, qoraqalpoq tiliga davlat tili maqomi berilgan kun bayrami (9 surat). Gulshexra Qarlıbaeva profiliga ham qo‘shildi.",
    "В новости теперь можно добавлять видео и фотогалерею. Первая — праздник 1 декабря, День государственного статуса каракалпакского языка (9 фото); добавлено и в профиль Гульшехры Карлыбаевой.")),
 ("2026-12-04", "announcements/",
  L("Hápte sayın seminar xabarlandırıwı", "Weekly seminar notice", "Haftalik seminar e’loni", "Еженедельное объявление о семинаре"),
  L("Hár juma kúni sabaqlardan keyin shembi 12:00 ge shekem saytta sol háptedegi muǵallimler seminarı haqqında xabarlandırıw ózi shıǵadı.",
    "Every Friday after lessons until 12:00 on Saturday, the site automatically shows a notice about that week’s teachers’ seminar.",
    "Har juma kuni darslardan keyin shanba 12:00 gacha saytda shu haftadagi o‘qituvchilar seminari haqida e’lon o‘zi chiqadi.",
    "Каждую пятницу после уроков и до 12:00 субботы на сайте автоматически появляется объявление о семинаре учителей этой недели.")),
 ("2026-12-04", "timetable/",
  L("Sabaq keste: telefonda qolaylıraq", "Timetable: easier on phones", "Dars jadvali: telefonda qulayroq", "Расписание: удобнее на телефоне"),
  L("Hápte kórinisi endi telefon ekranınan shıǵıp ketpeydi: keste karta ishinde aylanadı, sabaq nomerleri kórinip turadı hám búgingi kún ózi ashıladı. Házirgi sabaq jasıl ramka menen belgilenedi.",
    "The week view no longer spills off phone screens: the grid scrolls inside its card, lesson numbers stay in view and it opens on today. The lesson happening now is outlined in green.",
    "Hafta ko‘rinishi endi telefon ekranidan chiqib ketmaydi: jadval karta ichida suriladi, dars raqamlari ko‘rinib turadi va bugungi kun o‘zi ochiladi. Hozirgi dars yashil ramka bilan belgilanadi.",
    "Недельный вид больше не выходит за экран телефона: сетка прокручивается внутри карточки, номера уроков остаются на виду, открывается сегодняшний день. Текущий урок обведён зелёным.")),
 ("2026-12-03", "teachers/",
  L("Muǵallimler beti jańa kóriniste", "A new look for the Teachers page", "O‘qituvchilar sahifasi yangi ko‘rinishda", "Новый вид страницы учителей"),
  L("Súwretli ıqsham kartalar (telefonda 2 qatar), bir basıw menen qońıraw hám Telegram, kategoriya boyınsha saralaw hám A–Z tártibi. Bet úsh ese qısqardı; tolıq maǵlıwmat — profillerde.",
    "Compact photo cards (two per row on phones), one-tap call and Telegram buttons, a category filter and A–Z sorting. The page is about a third as long; full details are on each profile.",
    "Suratli ixcham kartalar (telefonda 2 qator), bir bosishda qo‘ng‘iroq va Telegram, toifa bo‘yicha saralash va A–Z tartibi. Sahifa uch barobar qisqardi; to‘liq ma’lumot — profillarda.",
    "Компактные карточки с фото (по две в ряд на телефоне), звонок и Telegram в одно касание, фильтр по категории и сортировка А–Я. Страница стала втрое короче; подробности — в профилях.")),
 ("2026-12-03", "announcements/",
  L("Jańa bet: Xabarlandırıwlar", "New page: Announcements", "Yangi sahifa: E’lonlar", "Новая страница: Объявления"),
  L("Sabaq waqıtınıń ózgeriwi, jıynalıslar, imtixanlar hám dem alıs kúnleri haqqında qısqa xabarlar. Ámeldegi xabarlar bas bette hám shuǵıl xabarlar hár bettiń joqarısında shıǵadı; múddeti pitkende ózi jasırınadı.",
    "Short notices about lesson-time changes, meetings, exams and days off. Active notices appear on the home page, and urgent ones at the top of every page; they hide themselves when they end.",
    "Dars vaqti o‘zgarishi, yig‘ilishlar, imtihonlar va dam olish kunlari haqida qisqa xabarlar. Amaldagi e’lonlar bosh sahifada, shoshilinchlari har sahifa tepasida chiqadi; muddati tugagach o‘zi yashirinadi.",
    "Короткие сообщения об изменениях времени уроков, собраниях, экзаменах и выходных. Действующие объявления видны на главной, срочные — вверху каждой страницы; по окончании срока они скрываются сами.")),
 ("2026-12-03", "timetable/",
  L("Hár bette: házirgi sabaq hám taymer", "On every page: current lesson and timer", "Har sahifada: hozirgi dars va taymer", "На каждой странице: текущий урок и таймер"),
  L("Sabaq kúnleri saytıń joqarısında kishkene qatar shıǵadı: házir neshinshi sabaq yamasa tánepis, qońırawǵa shekem qansha waqıt qalǵanı hám progress sızıǵı. Basıp, tolıq qońıraw taymerin ashıń.",
    "On school days a small bar at the top of the site shows which lesson or break it is now, the time left until the bell and a progress line. Tap it to open the full bell timer.",
    "Dars kunlari sayt tepasida kichik qator chiqadi: hozir nechanchi dars yoki tanaffus, qo‘ng‘iroqqacha qancha vaqt qolgani va progress chizig‘i. Bosib, to‘liq qo‘ng‘iroq taymerini oching.",
    "В учебные дни вверху сайта видна небольшая полоса: какой сейчас урок или перемена, сколько осталось до звонка и полоса прогресса. Нажмите, чтобы открыть полный таймер звонков.")),
 ("2026-12-03", "teachers/",
  L("Muǵallimlerdiń telefon nomerleri", "Teachers’ phone numbers", "O‘qituvchilarning telefon raqamlari", "Телефоны учителей"),
  L("42 muǵallimniń profiline jeke telefon nomeri qosıldı: bir basıw menen qońıraw etiw, nomerdi kóshirip alıw hám telefonǵa kontakt retinde saqlaw múmkin.",
    "Personal phone numbers are now on 42 teacher profiles: call with one tap, copy the number or save the teacher to your phone’s contacts.",
    "42 nafar o‘qituvchi profiliga shaxsiy telefon raqami qo‘shildi: bir bosishda qo‘ng‘iroq qilish, raqamni nusxalash va telefonga kontakt sifatida saqlash mumkin.",
    "В профили 42 учителей добавлены личные номера телефонов: звонок в одно касание, копирование номера и сохранение в контакты телефона.")),
 ("2026-12-03", "teachers/jarilqasinov-aynazar/",
  L("Muǵallim profillerinde sertifikatlar diywalı", "Certificate wall on teacher profiles", "O‘qituvchi profillarida sertifikatlar devori", "Стена сертификатов в профилях учителей"),
  L("Aynazar Jarılqasınovtıń profili jańalandı: súwret, Oliy toifa, milliy sertifikat A+, diplomlar hám 70% ústeme — basıp úlkeytip kóriwge bolatuǵın sertifikat súwretleri menen. Jeke kodlar hám nomerler jasırılǵan.",
    "Aynazar Jarilqasinov’s profile is updated with his photo, highest category, national certificate A+, diplomas and 70% bonus — with certificate pictures you can tap to enlarge. Personal codes and numbers are hidden.",
    "Aynazar Jarilqasinov profili yangilandi: surat, Oliy toifa, milliy sertifikat A+, diplomlar va 70% ustama — bosib kattalashtirsa bo‘ladigan sertifikat suratlari bilan. Shaxsiy kodlar va raqamlar yashirilgan.",
    "Профиль Айназара Жарылкасынова обновлён: фото, высшая категория, нацсертификат A+, дипломы и надбавка 70% — с фото сертификатов, которые можно увеличить. Личные коды и номера скрыты.")),
 ("2026-12-03", "classes/10-b/razatdinov-sultanbek/",
  L("Oqıwshı profillerinde jetiskenlikler", "Achievements on student profiles", "O‘quvchi profillarida yutuqlar", "Достижения в профилях учеников"),
  L("Oqıwshı profillerinde endi «Jetiskenlikleri» bólimi bar. Birinshi — Sultanbek Razatdinov: tariyx páninen olimpiadanıń Qaraqalpaqstan basqıshında 3-orın (96,6 ball). Nátiyje «Olimpiadalar» betine de qosıldı.",
    "Student profiles now have an Achievements section. The first is Sultanbek Razatdinov: 3rd place in History at the Karakalpakstan stage of the olympiad (96.6 points). The result is also on the Olympiads page.",
    "O‘quvchi profillarida endi «Yutuqlari» bo‘limi bor. Birinchisi — Sultanbek Razatdinov: tarix fanidan olimpiadaning Qoraqalpog‘iston bosqichida 3-o‘rin (96,6 ball). Natija «Olimpiadalar» sahifasiga ham qo‘shildi.",
    "В профилях учеников появился раздел «Достижения». Первый — Султанбек Разатдинов: 3-е место по истории на этапе Каракалпакстана (96,6 балла). Результат добавлен и на страницу «Олимпиады».")),
 ("2026-12-03", "teachers/jalgasova-orkenay/",
  L("Orkenay Jalǵasova — 1-kategoriya", "Orkenay Jalǵasova — first category", "Orkenay Jalǵasova — 1-toifa", "Оркенай Жалгасова — первая категория"),
  L("Inglis tili muǵallimi Orkenay Jalǵasova attestaciyadan 82 ball toplap, 1-kategoriyaǵa ótti. Profili hám muǵallimler sanaǵı jańalandı.",
    "English teacher Orkenay Jalǵasova passed attestation with 82 points and earned the first category. Her profile and the teacher counts are updated.",
    "Ingliz tili o‘qituvchisi Orkenay Jalǵasova attestatsiyadan 82 ball to‘plab, 1-toifaga o‘tdi. Profili va o‘qituvchilar soni yangilandi.",
    "Учитель английского Оркенай Жалгасова прошла аттестацию с 82 баллами и получила первую категорию. Профиль и статистика учителей обновлены.")),
 ("2026-12-03", "contact/",
  L("Jańa bet: Baylanıs", "New page: Contact", "Yangi sahifa: Aloqa", "Новая страница: Контакты"),
  L("Bólek baylanıs beti: bir basıw menen qońıraw, Telegram, xat hám jol kórsetiw; «qaysı soraw menen kimge» kartaları; xabar jiberiw forması hám karta. Bas bettegi baylanıs bólimi qısqardı.",
    "A separate Contact page: one-tap call, Telegram, email and directions; “who to contact about what” cards; a message form and a map. The contact section on the home page is now shorter.",
    "Alohida aloqa sahifasi: bir bosishda qo‘ng‘iroq, Telegram, xat va yo‘l ko‘rsatish; «qaysi savol bilan kimga» kartalari; xabar yuborish shakli va xarita. Bosh sahifadagi aloqa bo‘limi qisqardi.",
    "Отдельная страница контактов: звонок, Telegram, почта и маршрут в одно касание; карточки «к кому обращаться»; форма сообщения и карта. Блок контактов на главной стал короче.")),
 ("2026-12-03", "news/",
  L("Jańalıqlar: tolıq súwretler hám jańa postlar", "News: full photos and new posts", "Yangiliklar: to‘liq suratlar va yangi postlar", "Новости: полные фото и новые публикации"),
  L("Telefonda «Basqa jańalıqlar» kartalarında súwretler endi tolıq kórinedi. Onlayn sertifikatlar haqqındaǵı jańalıqqa súwret hám tolıq maǵlıwmat qosıldı; jańalıqlarda oqıwshı hám muǵallim profillerine eki silteme bar.",
    "On phones, the “More news” cards now show the whole photo. The online certificates post has a picture and fuller details, and posts can link to both the student’s and the teacher’s profile.",
    "Telefonda «Boshqa yangiliklar» kartalarida suratlar endi to‘liq ko‘rinadi. Onlayn sertifikatlar haqidagi yangilikka surat va to‘liq ma’lumot qo‘shildi; yangiliklarda o‘quvchi va o‘qituvchi profillariga ikki havola bor.",
    "На телефонах в карточках «Другие новости» фото теперь видны полностью. В новость об онлайн-сертификатах добавлены фото и подробности; в новостях есть ссылки на профили ученика и учителя.")),
 ("2026-12-02", "teachers/hours/",
  L("Jańa: Muǵallimlerdiń jumıs saatları", "New: Teachers’ hours worked", "Yangi: O‘qituvchilarning ish soatlari", "Новое: отработанные часы учителей"),
  L("Telegram bot maǵlıwmatları boyınsha muǵallimlerdiń islegen saatları, qosımsha saatları, kelgen kúnleri hám keshigiwleri — usı hápte, usı ay yamasa sońǵı 30 kún ushın.",
    "Hours worked, overtime, days present and late arrivals for each teacher, from the Telegram attendance bot — for this week, this month or the last 30 days.",
    "Telegram bot ma’lumotlari bo‘yicha o‘qituvchilarning ishlagan soatlari, qo‘shimcha soatlari, kelgan kunlari va kechikishlari — shu hafta, shu oy yoki so‘nggi 30 kun uchun.",
    "Отработанные часы, сверхурочные, дни присутствия и опоздания каждого учителя по данным Telegram-бота — за неделю, месяц или последние 30 дней.")),
 ("2026-12-02", "absence/",
  L("Jańa: Sabaqqa kelmewdi xabarlaw", "New: Report an absence", "Yangi: Darsga kelmaslikni xabar qilish", "Новое: сообщить об отсутствии"),
  L("Ata-analar endi balasınıń awırıp qalǵanın, keshigetuǵının yamasa erte ketetuǵının saytta xabarlay aladı. Arza klass basshısına Telegram arqalı baradı, juwaptı sol bette kóriwge boladı.",
    "Parents can now tell the school online that their child is ill, will be late or needs to leave early. The class teacher gets the request on Telegram, and parents see the answer on the same page.",
    "Ota-onalar endi farzandi kasal bo‘lgani, kechikishi yoki erta ketishini saytda xabar qila oladi. Ariza sinf rahbariga Telegram orqali boradi, javobni shu sahifada ko‘rish mumkin.",
    "Родители теперь могут сообщить онлайн, что ребёнок болен, опоздает или уйдёт раньше. Классный руководитель получает заявку в Telegram, а ответ виден на той же странице.")),
 ("2026-12-02", "teachers/today/",
  L("Muǵallimler: búgingi qatnasıw hám házirgi sabaq", "Teachers: today’s attendance and current lesson", "O‘qituvchilar: bugungi davomat va hozirgi dars", "Учителя: посещаемость сегодня и текущий урок"),
  L("Muǵallimlerdiń mektepke kelgen hám ketken waqtı Telegram bot arqalı jazıladı. Profillerde búgingi status, házir qaysı klassta sabaq ótip atırǵanı hám sońǵı 30 kún kórsetiledi.",
    "Teachers now check in and out with our Telegram bot. Profiles show today’s status, the class a teacher is teaching right now, and the last 30 days.",
    "O‘qituvchilarning maktabga kelgan va ketgan vaqti Telegram bot orqali yoziladi. Profillarda bugungi holat, hozir qaysi sinfda dars o‘tayotgani va so‘nggi 30 kun ko‘rsatiladi.",
    "Учителя отмечают приход и уход через наш Telegram-бот. В профилях видно статус на сегодня, в каком классе учитель ведёт урок сейчас и последние 30 дней.")),
 ("2026-12-02", "teachers/begdullaev-dastanbek/",
  L("Jańa muǵallim profili: Begdullaev Dastanbek", "New teacher profile: Dastanbek Begdullaev", "Yangi o‘qituvchi profili: Begdullaev Dastanbek", "Новый профиль учителя: Дастанбек Бегдуллаев"),
  L("Rus tili muǵallimi Begdullaev Dastanbektiń profili sabaq kestesi hám qatnasıw menen qosıldı.",
    "A profile for Russian teacher Dastanbek Begdullaev, with his timetable and attendance.",
    "Rus tili o‘qituvchisi Begdullaev Dastanbek profili dars jadvali va davomat bilan qo‘shildi.",
    "Добавлен профиль учителя русского языка Дастанбека Бегдуллаева с расписанием и посещаемостью.")),
 ("2026-12-02", "/portal/cert-desk.html",
  L("Jańa: Sertifikat beriw", "New: Issue certificates", "Yangi: Sertifikat berish", "Новое: выдача сертификатов"),
  L("Muǵallimler endi sertifikat hám maqtaw qaǵazların saytta tayarlaydı: klass dizimi, 4 tilde dizayn, PDF hám QR kodı. Hár bir sertifikat mekteptiń reestrine jazıladı (tek xızmetkerler ushın).",
    "Teachers can now prepare certificates and awards on the website: class lists, designs in 4 languages, PDF download and a QR code. Every certificate is recorded in the school register (staff sign-in only).",
    "O‘qituvchilar endi sertifikat va maqtov yorliqlarini saytda tayyorlaydi: sinf ro‘yxati, 4 tilda dizayn, PDF va QR kod. Har bir sertifikat maktab reestriga yoziladi (faqat xodimlar uchun).",
    "Учителя теперь оформляют сертификаты и грамоты на сайте: списки классов, дизайн на 4 языках, PDF и QR-код. Каждый сертификат заносится в реестр школы (вход только для сотрудников).")),
 ("2026-12-02", "verify/",
  L("Jańa bet: Sertifikattı tekseriw", "New: Verify a certificate", "Yangi: Sertifikatni tekshirish", "Новое: проверка сертификата"),
  L("Mektep bergen hár bir sertifikatta tekseriw kodı bar. Kodtı kirgiziń hám sertifikattıń haqıyqıy ekenin bir neshe sekundta kóriń.",
    "Every certificate the school issues now has a QR code and a check code. Scan or type it to confirm in seconds that the certificate is genuine.",
    "Maktab bergan har bir sertifikatda tekshirish kodi bor. Kodni kiriting va sertifikat haqiqiyligini bir necha soniyada ko‘ring.",
    "На каждом сертификате школы теперь есть код проверки. Введите его и за секунды убедитесь, что сертификат подлинный.")),
 ("2026-12-02", "teachers/",
  L("Muǵallimler menen Telegram arqalı baylanıs", "Contact teachers on Telegram", "O‘qituvchilar bilan Telegram orqali bog‘lanish", "Связь с учителями в Telegram"),
  L("43 muǵallimniń profilinde Telegram baylanısı qosıldı — ata-analar bir basıw menen jaza aladı.",
    "43 teacher profiles now have a Telegram contact, so parents can message a teacher in one tap.",
    "43 nafar o‘qituvchi profiliga Telegram aloqasi qo‘shildi — ota-onalar bir bosishda yoza oladi.",
    "В профилях 43 учителей появился контакт в Telegram — родители могут написать учителю в одно касание.")),
 ("2026-12-01", "dtm/",
  L("Jańa bet: DTM ball kalkulyatorı", "New: DTM score calculator", "Yangi: DTM ball kalkulyatori", "Новое: калькулятор баллов DTM"),
  L("DTM ballıńızdı esaplań, sertifikat bonusın qosıń hám 7 universitettegi 130 baǵdardıń 2025-jılǵı ótiw balları menen salıstırıń.",
    "Work out your DTM score, add a certificate bonus and compare it with the 2025 pass marks for 130 programmes at 7 universities.",
    "DTM ballingizni hisoblang, sertifikat bonusini qo‘shing va 7 universitetdagi 130 yo‘nalishning 2025-yilgi o‘tish ballari bilan solishtiring.",
    "Посчитайте балл DTM, добавьте бонус за сертификат и сравните с проходными баллами 2025 года по 130 направлениям 7 вузов.")),
 ("2026-12-01", "alumni/turebaev-saginbay/",
  L("Saǵınbay Turebaevtıń profili jańalandı", "Saginbay Turebaev’s profile updated", "Sag‘inbay Turebaev profili yangilandi", "Обновлён профиль Сагинбая Туребаева"),
  L("Universitet turmısınan súwretler, «SAT QARAQALPAQSTAN» Telegram kanalı hám baylanıs maǵlıwmatları.",
    "Photos from university life, his SAT QARAQALPAQSTAN Telegram channel and contact details.",
    "Universitet hayotidan suratlar, «SAT QARAQALPAQSTAN» Telegram kanali va bog‘lanish ma’lumotlari.",
    "Фото из университетской жизни, Telegram-канал «SAT QARAQALPAQSTAN» и контакты.")),
 ("2026-12-01", "alumni/class-of-2026/",
  L("2026-jıl pitkeriwshileriniń súwretleri", "Photos of Class of 2026 graduates", "2026-yil bitiruvchilarining suratlari", "Фото выпускников 2026 года"),
  L("13 pitkeriwshiniń profiline súwret qosıldı.", "Photos added to the profiles of 13 graduates.", "13 nafar bitiruvchi profiliga surat qo‘shildi.", "Фото добавлены в профили 13 выпускников.")),
 ("2026-12-01", "alumni/class-of-2025/11b/",
  L("2025-jıl 11B klass súwreti", "2025 11B class photo", "2025-yil 11B sinf surati", "Общее фото 11Б 2025 года"),
  L("11B pitkeriwshileriniń ulıwma súwreti klass betinde.", "The 11B graduates’ class photo is now on their class page.", "11B bitiruvchilarining umumiy surati sinf sahifasida.", "Общее фото выпускников 11Б — на странице класса.")),
 ("2026-11-30", "curriculum/",
  L("Jańa bet: Oqıw rejesi", "New: Curriculum", "Yangi: O‘quv reja", "Новое: Учебный план"),
  L("Hár bir klass qaysı pánlerdi hám háptesine neshe saat oqıydı: eki baǵdar, oqıw rejesi kartası, klasslardı salıstırıw hám pánler boyınsha muǵallimler.",
    "What every class studies and for how many hours a week: our two tracks, a curriculum map, class comparison and the teachers of every subject.",
    "Har bir sinf qaysi fanlarni va haftasiga necha soat o‘qiydi: ikki yo‘nalish, o‘quv reja xaritasi, sinflarni solishtirish va fanlar bo‘yicha o‘qituvchilar.",
    "Что и сколько часов в неделю изучает каждый класс: два профиля, карта учебного плана, сравнение классов и учителя по предметам.")),
 ("2026-11-30", "classes/",
  L("Jańa bólim: Klasslar hám oqıwshı profilleri", "New: Class pages and student profiles", "Yangi: Sinf sahifalari va o‘quvchi profillari", "Новое: страницы классов и профили учеников"),
  L("17 klasstıń hár biri ushın bet: klass basshısı, muǵallimler hám oqıwshılar. 385 oqıwshınıń hár biriniń CHSB nátiyjeleri menen profili bar.",
    "A page for each of the 17 classes with its class teacher, subject teachers and students, and a profile with CHSB results for every one of our 385 students.",
    "17 ta sinfning har biri uchun sahifa: sinf rahbari, o‘qituvchilar va o‘quvchilar. 385 nafar o‘quvchining har biri CHSB natijalari bilan profilga ega.",
    "Страница для каждого из 17 классов: классный руководитель, учителя и ученики, а также профиль с результатами CHSB для каждого из 385 учеников.")),
 ("2026-11-30", "clubs/sat-club/",
  L("SAT klubı jańalandı", "SAT club page updated", "SAT to‘garagi yangilandi", "Обновлена страница клуба SAT"),
  L("Basshısı — Orkenay Jalǵasova. Siyshembi hám piyshembi, 15:00–17:00. Keyingi sabaqqa shekem qalǵan waqıt, kalendarǵa qosıw hám SAT imtixan sanaları.",
    "Led by Orkenay Jalǵasova, Tuesdays and Thursdays 15:00–17:00. Now with a next-session countdown, an add-to-calendar button and SAT test dates.",
    "Rahbari — Orkenay Jalǵasova. Seshanba va payshanba, 15:00–17:00. Keyingi mashg‘ulotgacha qolgan vaqt, kalendarga qo‘shish va SAT imtihon sanalari.",
    "Ведёт Оркенай Жалгасова, по вторникам и четвергам 15:00–17:00. Теперь с отсчётом до занятия, кнопкой «в календарь» и датами SAT.")),
 ("2026-11-30", "teachers/team/",
  L("Jańa bet: Kollektiv sanlarda hám Jetiskenlikler zalı", "New: Team in numbers and the Hall of achievements", "Yangi: Jamoa raqamlarda va Yutuqlar zali", "Новое: Коллектив в цифрах и Зал достижений"),
  L("Muǵallimlerimiz sanlarda: kategoriyalar, tájiriybe, bilim, malaka asırıw hám 91 jetiskenlik. «Muǵallimlerimiz» betinde — hár hápte jańa «Hápte muǵallimi».",
    "Our teachers in numbers: categories, experience, education, training and 91 achievements. Plus a new “Teacher of the week” on the Teachers page.",
    "O‘qituvchilarimiz raqamlarda: toifalar, tajriba, ma’lumot, malaka oshirish va 91 ta yutuq. «O‘qituvchilarimiz» sahifasida esa har hafta yangi «Hafta o‘qituvchisi».",
    "Наши учителя в цифрах: категории, стаж, образование, повышение квалификации и 91 достижение. А на странице «Учителя» — новый «Учитель недели».")),
 ("2026-11-30", "logo/",
  L("Jańa bet: Mektep logotipi", "New page: School logo", "Yangi sahifa: Maktab logotipi", "Новая страница: Логотип школы"),
  L("Logotiptiń 8 versiyası hám 22 faylı: tolıq reńli, aq fonda, bir reńli, aq, belgi, atı menen banner, avatar hám favikon — biypul júklep alıń.",
    "8 versions and 22 files of the logo: full colour, on white, one colour, white, mark, name banner, avatar and favicon — free to download.",
    "Logotipning 8 versiyasi va 22 fayli: to‘liq rangli, oq fonda, bir rangli, oq, belgi, nomli banner, avatar va favikon — bepul yuklab oling.",
    "8 версий и 22 файла логотипа: полноцветный, на белом, одноцветный, белый, знак, баннер с названием, аватар и фавикон — скачивайте бесплатно.")),
 ("2026-11-30", "about/#emblem",
  L("Jańa bólim: Mektebimizdiń embleması", "New section: Our emblem", "Yangi bo‘lim: Maktabimiz emblemasi", "Новый раздел: Наша эмблема"),
  L("Emblemanıń hár bir elementin basıp, onıń mánisin oqıń; reńler hám júklep alıw.", "Tap each part of the emblem to learn what it stands for; colours and downloads.",
    "Emblemaning har bir elementini bosib, uning ma’nosini o‘qing; ranglar va yuklab olish.", "Нажмите на любую часть эмблемы, чтобы узнать её значение; цвета и файлы для скачивания.")),
 ("2026-11-30", "teachers/",
  L("13 muǵallim hám xızmetkerdiń jańa súwretleri", "New photos of 13 teachers and staff", "13 nafar o‘qituvchi va xodimning yangi suratlari", "Новые фото 13 учителей и сотрудников"),
  L("M. Saparov, A. Uteniyazova, Z. Tajimuratova, J. Begalieva, T. Arzibaev, N. Jangabaeva, G. Ismaylova, S. Tulepov, D. Sarsenbaev, N. Shukirillaev, A. Zaripbaev, A. Utepbergenov hám G. Temirxanova.",
    "Mansur Saparov, Abadan Uteniyazova, Ziyada Tajimuratova, Jarqin Begalieva, Tolisbay Arzibaev, Nargiza Jangabaeva, Gulmira Ismaylova, Sultan Tulepov, Daniyar Sarsenbaev, Naurizbay Shukirillaev, Ajinyaz Zaripbaev, Azat Utepbergenov and Gulziba Temirxanova.",
    "M. Saparov, A. Uteniyazova, Z. Tajimuratova, J. Begalieva, T. Arzibaev, N. Jangabaeva, G. Ismaylova, S. Tulepov, D. Sarsenbaev, N. Shukirillaev, A. Zaripbaev, A. Utepbergenov va G. Temirxanova.",
    "М. Сапаров, А. Утениязова, З. Тажимуратова, Ж. Бегалиева, Т. Арзибаев, Н. Жангабаева, Г. Исмайлова, С. Тулепов, Д. Сарсенбаев, Н. Шукириллаев, А. Зарипбаев, А. Утепбергенов и Г. Темирханова.")),
 ("2026-11-30", "timetable/",
  L("Sabaq kestesinde «Keleshek saatı»", "“Future Hour” added to the timetable", "Dars jadvalida «Kelajak soati»", "«Час будущего» в расписании"),
  L("Hár dúyshembi 1-sabaq — barlıq klasslarda, klass basshısı ótedi. PDF kesteler de jańalandı.",
    "Every Monday, lesson 1, in all classes — taught by the class teacher. The PDF timetables are updated too.",
    "Har dushanba 1-dars — barcha sinflarda, sinf rahbari o‘tadi. PDF jadvallar ham yangilandi.",
    "Каждый понедельник, 1-й урок, во всех классах — ведёт классный руководитель. PDF-расписания тоже обновлены.")),
 ("2026-11-30", "alumni/",
  L("Siltemeler endi súwreti menen ashıladı", "Shared links now show a picture", "Havolalar endi rasm bilan ochiladi", "Ссылки теперь показывают картинку"),
  L("Pitkeriwshi, muǵallim yamasa jańalıq siltemesin Telegramda jiberseńiz, atı hám súwreti bar úlken kartochka kórinedi.",
    "Share a graduate, teacher or news link on Telegram and a large card with the name and photo appears.",
    "Bitiruvchi, o‘qituvchi yoki yangilik havolasini Telegramda yuborsangiz, ismi va rasmi bor katta karta ko‘rinadi.",
    "Отправьте ссылку на выпускника, учителя или новость в Telegram — появится большая карточка с именем и фото.")),
 ("2026-11-30", "whatsnew/",
  L("Jańa bet: Saytta ne jańalıq", "New page: What’s new", "Yangi sahifa: Saytda nima yangi", "Новая страница: Что нового"),
  L("Barlıq jańalanıwlar bir jerde, bas bette sońǵı kiriwińizden bergi jańalıqlar hám RSS arqalı jazılıw.",
    "All updates in one place, “new since your last visit” on the home page, and an RSS feed to follow.",
    "Barcha yangilanishlar bir joyda, bosh sahifada oxirgi tashrifingizdan beri yangiliklar va RSS orqali obuna.",
    "Все обновления в одном месте, «новое с прошлого визита» на главной и подписка через RSS.")),
 ("2026-11-30", "alumni/class-of-2025/11a/",
  L("Pitkeriwshilerdiń súwretleri hám 2025-jıl 11A klass súwreti", "Graduate photos and the 2025 11A class photo", "Bitiruvchilar suratlari va 2025-yil 11A sinf surati", "Фото выпускников и общее фото 11А 2025 года"),
  L("S. Turebaev hám A. Turǵanbaeva profillerinde súwret, 11A klass betinde klass súwreti.", "Photos on the profiles of Saginbay Turebaev and Aynura Turganbaeva, and a class photo on the 11A page.",
    "S. Turebaev va A. Turg‘anbaeva profillarida surat, 11A sinf sahifasida sinf surati.", "Фото в профилях С. Туребаева и А. Турганбаевой и общее фото на странице 11А.")),
 ("2026-11-30", "leadership/alimbek-jumamuratov/",
  L("Mektep másláhátshisiniń profili jańalandı", "School counselor profile updated", "Maktab maslahatchisi profili yangilandi", "Обновлён профиль школьного консультанта"),
  L("21 wazıypa 8 baǵdar boyınsha, jańa sertifikatlar hám sayt administratorı kartası.", "All 21 duties in 8 areas, new certificates and the website administrator card.",
    "21 ta vazifa 8 yo‘nalish bo‘yicha, yangi sertifikatlar va sayt administratori kartasi.", "21 обязанность по 8 направлениям, новые сертификаты и карточка администратора сайта.")),
 ("2026-11-30", "donate/",
  L("Jańa bet: Saytımızdı qollap-quwatlaw", "New page: Support our website", "Yangi sahifa: Saytimizni qo‘llab-quvvatlash", "Новая страница: Поддержать сайт"),
  L("Jıllıq shıǵınlar, Click arqalı qalay járdem beriw hám járdem bergenler dizimi.", "Yearly costs, how to give with Click, and everyone who has supported the site.",
    "Yillik xarajatlar, Click orqali qanday yordam berish va yordam berganlar ro‘yxati.", "Ежегодные расходы, как помочь через Click и список поддержавших.")),
 ("2026-11-30", "alumni/",
  L("Hár bir pitkeriw klassı ushın 11A, 11B, 11C betleri", "Section pages for every graduating class", "Har bir bitiruv sinfi uchun 11A, 11B, 11C sahifalari", "Страницы 11А, 11Б, 11В для каждого выпуска"),
  L("Klass basshısı, oqıwshılar dizimi hám klass súwretleri.", "With the class teacher, the list of students and class photos.",
    "Sinf rahbari, o‘quvchilar ro‘yxati va sinf suratlari.", "С классным руководителем, списком учеников и фотографиями класса.")),
 ("2026-11-29", "alumni/",
  L("Jańa bet: Pitkeriwshilerimiz", "New page: Our alumni", "Yangi sahifa: Bitiruvchilarimiz", "Новая страница: Наши выпускники"),
  L("Hár bir pitkeriwshiniń profili: universitet, tarawı hám sertifikatları.", "A profile for every graduate: university, field of study and certificates.",
    "Har bir bitiruvchining profili: universitet, yo‘nalishi va sertifikatlari.", "Профиль каждого выпускника: вуз, направление и сертификаты.")),
 ("2026-11-29", "jobs/",
  L("Jańa bet: Bizde jumıs", "New page: Work with us", "Yangi sahifa: Biz bilan ishlang", "Новая страница: Работа у нас"),
  L("Bos jumıs orınları hám mektepke qalay jumısqa kiriw.", "Vacancies and how to apply for a job at our school.",
    "Bo‘sh ish o‘rinlari va maktabga qanday ishga kirish.", "Вакансии и как устроиться на работу в нашу школу.")),
 ("2026-11-29", "cis/",
  L("Jańa bet: CIS — Xalıqaralıq mektepler keńesi", "New page: CIS — Council of International Schools", "Yangi sahifa: CIS — Xalqaro maktablar kengashi", "Новая страница: CIS — Совет международных школ"),
  L("Mektebimizdiń CIS aǵzalıǵına arza beriwi haqqında.", "About our school’s application to join CIS.",
    "Maktabimizning CIS a’zoligiga ariza berishi haqida.", "О заявке нашей школы на вступление в CIS.")),
 ("2026-11-29", "#search",
  L("Pútkil sayt boyınsha izlew", "Search the whole site", "Butun sayt bo‘yicha qidiruv", "Поиск по всему сайту"),
  L("Ctrl K yamasa / basıń — muǵallimler, pitkeriwshiler hám betlerdi tabıń.", "Press Ctrl K or / to find teachers, graduates and pages.",
    "Ctrl K yoki / ni bosing — o‘qituvchilar, bitiruvchilar va sahifalarni toping.", "Нажмите Ctrl K или / — найдите учителей, выпускников и страницы.")),
 ("2026-11-29", "about/",
  L("Mekteptiń video sayaxatı", "Video tour of the school", "Maktabning video sayohati", "Видеоэкскурсия по школе"),
  L("«Mektep haqqında» betinde mektep ishin kóriń.", "Look inside the school on the About page.", "«Maktab haqida» sahifasida maktab ichini ko‘ring.", "Загляните в школу на странице «О школе».")),
 ("2026-11-29", "#testimonial",
  L("Bas bette pitkeriwshiniń video pikiri", "A graduate’s video on the home page", "Bosh sahifada bitiruvchining video fikri", "Видеоотзыв выпускника на главной"),
  L("Pitkeriwshiler mektep haqqında aytadı — taǵı videolar YouTube pleylistinde.", "Graduates talk about the school — more videos in our YouTube playlist.",
    "Bitiruvchilar maktab haqida gapiradi — yana videolar YouTube pleylistida.", "Выпускники рассказывают о школе — больше видео в плейлисте YouTube.")),
 ("2026-11-29", "admission/",
  L("Qabıllaw-2027: keri sanaw", "Admission 2027 countdown", "Qabul-2027: teskari sanoq", "Приём-2027: обратный отсчёт"),
  L("Bas bette qabıllaw ashılıwına shekem qalǵan waqıt hám jaqın waqıyalar.", "The home page now counts down to admission and lists upcoming events.",
    "Bosh sahifada qabul ochilishigacha qolgan vaqt va yaqin tadbirlar.", "На главной — отсчёт до начала приёма и ближайшие события.")),
]

# Extra details per site update, keyed by the English title:
#   m = 1 for a MAIN update (big card with a picture), a = audience letters: p parents, s students, t teachers
#   img = picture in photos/whatsnew/ (main updates only)
# New entries: add the title here too (otherwise it is a small update for everyone).
META = {
 "Home page: rate our school on Google": dict(a="ps"),
 "New Year: wish tree, Santa’s sleigh, fireworks and two more songs": dict(a="pst"),
 "New Year on the home page: snow, lights and “Jingle Bells”": dict(a="pst"),
 "Recommendation letters: written text is no longer lost": dict(a="t"),
 "Recommendation letters: uploaded PDFs are checked too": dict(a="t"),
 "Recommendation letters: a mistake check before the PDF": dict(a="t"),
 "New page: Games — 5 games": dict(m=1, a="ps", img="games"),
 "Log in and sign up — at the top of every page": dict(m=1, a="pst", img="header-login"),
 "Comments: replies, likes and more": dict(m=1, a="pst", img="comments-replies"),
 "Teachers’ contacts — for portal members only": dict(m=1, a="pt", img="teacher-contacts"),
 "Maths sprint: warm-up, streaks and mistake review": dict(a="s"),
 "A new look for the News page": dict(m=1, a="pst", img="news-page"),
 "Home page: sign up for upcoming events": dict(a="pst"),
 "Students can use the portal straight away": dict(a="s"),
 "“Online now” counter": dict(a="pst"),
 "Timetable: daily changes and a substitute finder": dict(m=1, a="pst", img="tt-changes"),
 "QR poster: weekly timetable and teachers": dict(a="pst"),
 "QR posters for classroom doors": dict(m=1, a="pst", img="qr-poster"),
 "A new look for What’s new": dict(a="pst"),
 "Timetable: absent-teacher warnings": dict(m=1, a="ps", img="tt-warn"),
 "A link and QR code for every class": dict(m=1, a="pst", img="qr"),
 "Timetable: teachers link to their profiles": dict(a="ps"),
 "7-C: second chemistry group teacher": dict(a="ps"),
 "Birthdays in one compact row": dict(a="t"),
 "Video and photo galleries in news": dict(a="pst"),
 "Weekly seminar notice": dict(a="t"),
 "Timetable: easier on phones": dict(a="ps"),
 "A new look for the Teachers page": dict(m=1, a="ps", img="teachers"),
 "New page: Announcements": dict(m=1, a="pst", img="announcements"),
 "On every page: current lesson and timer": dict(m=1, a="pst", img="lesson-bar"),
 "Teachers’ phone numbers": dict(a="p"),
 "Certificate wall on teacher profiles": dict(m=1, a="pt", img="cert-wall"),
 "Achievements on student profiles": dict(a="ps"),
 "Orkenay Jalǵasova — first category": dict(a="pt"),
 "New page: Contact": dict(m=1, a="p", img="contact"),
 "News: full photos and new posts": dict(a="pst"),
 "New: Teachers’ hours worked": dict(a="t"),
 "New: Report an absence": dict(m=1, a="p", img="absence"),
 "Teachers: today’s attendance and current lesson": dict(m=1, a="pt", img="today"),
 "New teacher profile: Dastanbek Begdullaev": dict(a="ps"),
 "New: Issue certificates": dict(a="t"),
 "New: Verify a certificate": dict(m=1, a="ps", img="verify"),
 "Contact teachers on Telegram": dict(a="p"),
 "New: Hungary, Stipendium Hungaricum": dict(m=1, a="sp"),
 "New: DTM score calculator": dict(m=1, a="sp", img="dtm"),
 "Saginbay Turebaev’s profile updated": dict(a="s"),
 "Photos of Class of 2026 graduates": dict(a="sp"),
 "2025 11B class photo": dict(a="s"),
 "New: Curriculum": dict(m=1, a="ps", img="curriculum"),
 "New: Class pages and student profiles": dict(m=1, a="ps", img="classes"),
 "SAT club page updated": dict(a="s"),
 "New: Team in numbers and the Hall of achievements": dict(a="pt"),
 "New page: School logo": dict(a="pst"),
 "New section: Our emblem": dict(a="pst"),
 "New photos of 13 teachers and staff": dict(a="p"),
 "“Future Hour” added to the timetable": dict(a="sp"),
 "Shared links now show a picture": dict(a="pst"),
 "New page: What’s new": dict(a="pst"),
 "Graduate photos and the 2025 11A class photo": dict(a="s"),
 "School counselor profile updated": dict(a="sp"),
 "New page: Support our website": dict(a="p"),
 "Section pages for every graduating class": dict(a="s"),
 "New page: Our alumni": dict(m=1, a="sp", img="alumni"),
 "New page: Work with us": dict(a="t"),
 "New page: CIS — Council of International Schools": dict(a="p"),
 "Search the whole site": dict(a="pst"),
 "Video tour of the school": dict(a="p"),
 "A graduate’s video on the home page": dict(a="ps"),
 "Admission 2027 countdown": dict(a="ps"),
}
AUD = {"p": L("Ata-analar", "Parents", "Ota-onalar", "Родители"), "s": L("Oqıwshılar", "Students", "O‘quvchilar", "Ученики"),
       "t": L("Muǵallimler", "Teachers", "O‘qituvchilar", "Учителя")}
AUDC = {"p": "#be185d", "s": "#2563eb", "t": "#0f766e"}

KIND = {
 "site": dict(c="#0f766e", t=L("Saytta jańa", "New on the site", "Saytda yangi", "Новое на сайте"),
              ic='<path d="M12 3l1.900 5.100L19 10l-5.100 1.900L12 17l-1.900-5.100L5 10l5.100-1.900z"/><path d="M19 15l.800 2.200L22 18l-2.200.800L19 21l-.800-2.200L16 18l2.200-.800z"/>'),
 "news": dict(c="#2a7fd1", t=L("Jańalıq", "News", "Yangilik", "Новость"),
              ic='<path d="M4 5h13v14H6a2 2 0 0 1-2-2z"/><path d="M17 9h3v8a2 2 0 0 1-2 2M8 9h5M8 13h5"/>'),
 "support": dict(c="#be185d", t=L("Saytqa járdem", "Supporter", "Saytga yordam", "Поддержка"),
                 ic='<path d="M12 21s-7-4.500-7-10a4 4 0 0 1 7-2.600A4 4 0 0 1 19 11c0 5.500-7 10-7 10z"/>'),
}

T = {
 "h": NAME,
 "sub": L("Saytqa sońǵı qosılǵanlar", "The latest additions to the site", "Saytga so‘nggi qo‘shilganlar", "Последние добавления на сайт"),
 "all": L("Barlıq jańalanıwlar", "All updates", "Barcha yangilanishlar", "Все обновления"),
 "f_all": L("Barlıǵı", "All", "Hammasi", "Все"),
 "f_site": L("Sayt", "Site", "Sayt", "Сайт"), "f_news": L("Jańalıqlar", "News", "Yangiliklar", "Новости"), "f_support": L("Járdem", "Supporters", "Yordam", "Поддержка"),
 "new": L("JAŃA", "NEW", "YANGI", "НОВОЕ"),
 "since": L("Sońǵı kiriwińizden beri {n} jańa", "{n} new since your last visit", "Oxirgi tashrifingizdan beri {n} ta yangi", "{n} новых с вашего прошлого визита"),
 "uptodate": L("Siz barlıq jańalıqlardı kórdińiz ✓", "You’re all caught up ✓", "Siz barcha yangiliklarni ko‘rdingiz ✓", "Вы всё посмотрели ✓"),
 "today": L("búgin", "today", "bugun", "сегодня"), "yest": L("keshe", "yesterday", "kecha", "вчера"),
 "days": L("{n} kún aldın", "{n} days ago", "{n} kun oldin", "{n} дн. назад"),
 "weeks": L("{n} hápte aldın", "{n} weeks ago", "{n} hafta oldin", "{n} нед. назад"),
 "months": L("{n} ay aldın", "{n} months ago", "{n} oy oldin", "{n} мес. назад"),
 "years": L("{n} jıl aldın", "{n} years ago", "{n} yil oldin", "{n} г. назад"),
 "prev": L("Aldıńǵı", "Previous", "Oldingi", "Назад"), "next": L("Keyingi", "Next", "Keyingi", "Вперёд"),
 "open": L("Ashıw", "Open", "Ochish", "Открыть"),
 "sup_t": L("Jańa járdem beriwshi: {n}", "New supporter: {n}", "Yangi yordamchi: {n}", "Новый сторонник: {n}"),
 "sup_p": L("Saytqa {a} járdem berdi — raxmet!", "Gave {a} to keep the site running — thank you!", "Saytga {a} yordam berdi — rahmat!", "Поддержал(а) сайт на {a} — спасибо!"),
 "anon": L("Anonim járdem beriwshi", "an anonymous supporter", "anonim yordamchi", "анонимный сторонник"),
 "rss": L("RSS / Atom arqalı jazılıw", "Subscribe via RSS / Atom", "RSS / Atom orqali obuna", "Подписаться через RSS / Atom"),
 "tg": L("Telegram kanalımız", "Our Telegram channel", "Telegram kanalimiz", "Наш Telegram-канал"),
 "st_total": L("barlıq jańalanıw", "updates in total", "jami yangilanish", "обновлений всего"),
 "st_30": L("sońǵı 30 kúnde", "in the last 30 days", "so‘nggi 30 kunda", "за последние 30 дней"),
 "st_last": L("sońǵı jańalanıw", "last update", "so‘nggi yangilanish", "последнее обновление"),
 "page_p": L("Jańa betler, jańalıqlar hám saytqa járdem bergenler — bárshesi bir jerde, eń jańası joqarıda.",
             "New pages, news and new supporters — all in one place, newest first.",
             "Yangi sahifalar, yangiliklar va saytga yordam berganlar — barchasi bir joyda, eng yangisi yuqorida.",
             "Новые страницы, новости и сторонники сайта — всё в одном месте, новое сверху."),
 "who": L("Kim ushın:", "For:", "Kim uchun:", "Для кого:"),
 "all_a": L("Barlıǵı", "Everyone", "Hammasi", "Все"),
 "only_new": L("Tek jańaları", "Only new", "Faqat yangilari", "Только новые"),
 "n_upd": L("{n} jańalanıw", "{n} updates", "{n} ta yangilanish", "обновлений: {n}"),
 "n_one": L("1 jańalanıw", "1 update", "1 ta yangilanish", "1 обновление"),
 "main": L("Tiykarǵı", "Highlight", "Asosiy", "Главное"),
 "more_small": L("+ jáne {n} kishi jańalanıw", "+ {n} smaller updates", "+ yana {n} ta kichik yangilanish", "+ ещё {n} небольших обновлений"),
 "dg_h": L("Háptelik qısqasha", "Weekly summary", "Haftalik qisqacha", "Итоги недели"),
 "dg_p": L("Usı hápte saytta ne ózgerdi — Telegram kanalǵa jiberiwge tayar tekst.", "What changed on the site this week — text ready to post on Telegram.", "Shu hafta saytda nima o‘zgardi — Telegram kanalga yuborishga tayyor matn.", "Что изменилось на сайте за неделю — готовый текст для Telegram."),
 "dg_t": L("Usı hápte kegeyliqm.uz saytında", "This week on kegeyliqm.uz", "Shu hafta kegeyliqm.uz saytida", "На этой неделе на kegeyliqm.uz"),
 "dg_more": L("Barlıq jańalanıwlar", "All updates", "Barcha yangilanishlar", "Все обновления"),
 "dg_copy": L("Tekstti kóshiriw", "Copy text", "Matnni nusxalash", "Скопировать текст"),
 "dg_ok": L("Kóshirildi ✓", "Copied ✓", "Nusxalandi ✓", "Скопировано ✓"),
 "dg_tg": L("Telegramda bólisiw", "Share on Telegram", "Telegramda ulashish", "Поделиться в Telegram"),
 "empty": L("Bul túrde házirshe jańalıq joq.", "Nothing of this type yet.", "Bu turda hozircha yangilik yo‘q.", "Пока ничего такого нет."),
}


def _clip(s, n=140):
    s = " ".join(s.split())
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + "…"


def _iso(d):
    p = d.split("-")
    return "-".join(p + ["01"] * (3 - len(p)))


def items(i):
    """All items for language index i, newest first: dict(d, k, t, p, href, m, a, img) — href relative to the language root, img relative to the site root."""
    out = []
    for d, link, t, p in UPDATES:
        mt = META.get(t[1], {})
        out.append(dict(d=d, k="site", t=t[i], p=p[i], href=link, m=mt.get("m", 0), a=mt.get("a", "pst"),
                        img=("photos/whatsnew/" + mt["img"] + ".jpg") if mt.get("img") else ""))
    for n in NW.NEWS:
        out.append(dict(d=_iso(n["date"]), k="news", t=n["title"][i], p=_clip(n["text"][i]), href=NW.psub(n), m=1 if n.get("photo") else 0,
                        a="pst", img=(n["photo"] if n["photo"].startswith("http") else "photos/" + n["photo"]) if n.get("photo") else ""))
    y0 = str(int(DON.YEAR) - 1)
    for d, nm, a, v in DON.DONATIONS:
        if len(d) == 10 and d[:4] >= y0:
            who = (nm if isinstance(nm, str) else nm[i]) if nm else T["anon"][i]
            out.append(dict(d=d, k="support", t=T["sup_t"][i].format(n=who), p=T["sup_p"][i].format(a=f'{DON._fmt(a)} {DON.T["sum"][i]}'), href=DON.SUB, m=0, a="pst", img=""))
    out.sort(key=lambda x: (x["d"], x["m"]), reverse=True)
    return out


def _fdate(d, i):
    return NW.fmt(d, i)


def _svg(p, s=18, w=2):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'


def _full(base, h):
    """Full address for feeds/digest: a link starting with "/" is from the site root, not the language root."""
    return SITE.rstrip("/") + h if h.startswith("/") else base + h


def _attr(x, base):
    h = x["href"]
    if h.startswith("/"):                     # site-wide address (e.g. a portal page that exists only once)
        return f'href="{h}"'
    if h == "#search":
        return 'href="#" data-wnsearch="1"'
    if h.startswith("#"):
        return f'href="{base or "./"}{h}"'
    return f'href="{base}{h}"'


def _aud(x, i):
    if x["a"] == "pst":
        return ""
    return '<span class="wnaud">' + "".join(f'<i style="--ac:{AUDC[c]}">{AUD[c][i]}</i>' for c in x["a"]) + '</span>'


def _card(x, i, base, up="", tag="li"):
    """Main update: big card with a picture."""
    k = KIND[x["k"]]; e = _html.escape
    img = (f'<span class="wnimg"><img src="{"" if x["img"].startswith("http") else up}{x["img"]}" alt="" loading="lazy" decoding="async"></span>' if x["img"] else "")
    return (f'<{tag} class="wnit wnmain" data-k="{x["k"]}" data-a="{x["a"]}" data-d="{x["d"]}" style="--c:{k["c"]}"><a class="wncard" {_attr(x, base)}>{img}'
            f'<span class="wnbody"><span class="wntop"><span class="wnic">{_svg(k["ic"], 16)}</span><span class="wnkind">{k["t"][i]}</span><em class="wnnew" hidden>{T["new"][i]}</em></span>'
            f'<b class="wnt">{e(x["t"])}</b><span class="wnp">{e(x["p"])}</span>{_aud(x, i)}'
            f'<span class="wnfoot"><time datetime="{x["d"]}" class="wnrel">{_fdate(x["d"], i)}</time><i aria-hidden="true">→</i></span></span></a></{tag}>')


def _row(x, i, base):
    """Small update: one line."""
    k = KIND[x["k"]]; e = _html.escape
    return (f'<li class="wnit wnrow" data-k="{x["k"]}" data-a="{x["a"]}" data-d="{x["d"]}" style="--c:{k["c"]}"><a {_attr(x, base)}>'
            f'<span class="wnic s">{_svg(k["ic"], 14)}</span><span class="wnrt"><b>{e(x["t"])}</b><small>{e(_clip(x["p"], 110))}</small></span>'
            f'<em class="wnnew" hidden>{T["new"][i]}</em><i aria-hidden="true">›</i></a></li>')


def _filters(i, cnt, acnt=None):
    out = '<div class="wnf" role="toolbar">' + "".join(
        f'<button type="button" class="wnchip{" on" if k == "all" else ""}" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">'
        + (f'<span style="background:{KIND[k]["c"]}"></span>' if k != "all" else "") + f'{T["f_" + k][i]}<small>{cnt[k]}</small></button>'
        for k in ("all", "site", "news", "support") if k == "all" or cnt[k]) + '</div>'
    if acnt:
        out += (f'<div class="wnf wnfa" role="toolbar"><span class="wnwho">{T["who"][i]}</span>'
                f'<button type="button" class="wnchip on" data-au="all" aria-pressed="true">{T["all_a"][i]}</button>'
                + "".join(f'<button type="button" class="wnchip" data-au="{c}" aria-pressed="false"><span style="background:{AUDC[c]}"></span>{AUD[c][i]}<small>{acnt[c]}</small></button>' for c in "pst")
                + f'<button type="button" class="wnchip wnonly" data-new="1" aria-pressed="false" hidden>✦ {T["only_new"][i]}<small class="wnnc"></small></button></div>')
    return out


def _cfg(i):
    return json.dumps({k: T[k][i] for k in ("today", "yest", "days", "weeks", "months", "years", "since", "uptodate", "dg_ok")}, ensure_ascii=False)


JS = r"""<script>(function(){var R=document.querySelectorAll('.wnroot');if(!R.length)return;
var C=JSON.parse(document.getElementById('wncfg').textContent),KEY='kq_wn_seen',seen=null;
try{seen=localStorage.getItem(KEY)}catch(e){}
var now=new Date(new Date().toLocaleString('en-US',{timeZone:'Asia/Tashkent'}));now.setHours(0,0,0,0);
function P(s){var a=s.split('-');return new Date(+a[0],a[1]-1,+a[2])}
function rel(d){var n=Math.round((now-P(d))/864e5);if(n<=0)return C.today;if(n===1)return C.yest;if(n<14)return C.days.replace('{n}',n);
if(n<60)return C.weeks.replace('{n}',Math.round(n/7));if(n<730)return C.months.replace('{n}',Math.round(n/30.4));return C.years.replace('{n}',Math.round(n/365))}
var newest='';
R.forEach(function(r){var its=[].slice.call(r.querySelectorAll('.wnit')),nn=0,F='all',A='all',N=false;
its.forEach(function(it){var d=it.dataset.d,t=it.querySelector('.wnrel');if(t){t.title=t.textContent;t.textContent=rel(d)}
if(d>newest)newest=d;var age=(now-P(d))/864e5,isNew=seen?d>seen:age<=3;if(isNew){it.classList.add('isnew');it.querySelector('.wnnew').hidden=false;nn++}});
r.querySelectorAll('.wnday').forEach(function(g){var t=g.querySelector('.wndrel');if(t)t.textContent=rel(g.dataset.d);if(g.querySelector('.isnew'))g.classList.add('hasnew')});
var pill=r.querySelector('.wnsince');if(pill&&seen){pill.textContent=nn?C.since.replace('{n}',nn):C.uptodate;pill.hidden=false;if(nn)pill.classList.add('has')}
var on=r.querySelector('.wnonly');if(on&&nn){on.hidden=false;on.querySelector('.wnnc').textContent=nn}
function apply(){var vis=0;its.forEach(function(it){var ok=(F==='all'||it.dataset.k===F)&&(A==='all'||it.dataset.a.indexOf(A)>=0)&&(!N||it.classList.contains('isnew'));it.hidden=!ok;if(ok)vis++});
r.querySelectorAll('.wnday').forEach(function(g){var v=g.querySelectorAll('.wnit:not([hidden])').length;g.hidden=!v;var c=g.querySelector('.wndc');if(c)c.textContent=v;
 var rs=g.querySelector('.wnrows');if(rs)rs.hidden=!rs.querySelector('.wnit:not([hidden])')});
r.querySelectorAll('.wnmonth').forEach(function(m){m.hidden=!m.querySelector('.wnit:not([hidden])')});
var em=r.querySelector('.wnempty');if(em)em.hidden=vis>0;var s=r.querySelector('.wnscroll');if(s)s.scrollTo({left:0,behavior:'smooth'});upd()}
r.querySelectorAll('.wnchip').forEach(function(b){b.onclick=function(){
 if(b.dataset.f){F=b.dataset.f;r.querySelectorAll('.wnchip[data-f]').forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b)})}
 else if(b.dataset.au){A=b.dataset.au;r.querySelectorAll('.wnchip[data-au]').forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b)})}
 else if(b.dataset.new){N=!N;b.classList.toggle('on',N);b.setAttribute('aria-pressed',N);if(N)r.querySelectorAll('.wnday').forEach(function(g){g.open=true})}
 apply()}});
var s=r.querySelector('.wnscroll'),pv=r.querySelector('.wnprev'),nx=r.querySelector('.wnnext');
function upd(){if(!s||!pv)return;pv.disabled=s.scrollLeft<8;nx.disabled=s.scrollLeft+s.clientWidth>=s.scrollWidth-8}
if(s&&pv){pv.onclick=function(){s.scrollBy({left:-s.clientWidth*.85,behavior:'smooth'})};nx.onclick=function(){s.scrollBy({left:s.clientWidth*.85,behavior:'smooth'})};
s.addEventListener('scroll',upd,{passive:true});window.addEventListener('resize',upd);upd()}
var dg=r.querySelector('.wndgc');if(dg)dg.onclick=function(){var t=r.querySelector('.wndgt').value;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){dg.textContent=C.dg_ok}).catch(function(){r.querySelector('.wndgt').select()})}});
document.querySelectorAll('[data-wnsearch]').forEach(function(a){a.onclick=function(e){e.preventDefault();var b=document.getElementById('srchbtn');if(b)b.click()}});
var done=false;function mark(){if(done||!newest)return;done=true;try{localStorage.setItem(KEY,newest)}catch(e){}}
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){setTimeout(mark,2500);io.disconnect()}})},{threshold:.4});R.forEach(function(r){io.observe(r)})}else mark();
})();</script>"""


def home_band(lang, href_all):
    """Home page strip: only the main updates (big cards with pictures)."""
    i = LANGS.index(lang)
    up = "" if lang == "kaa" else "../"
    its = [x for x in items(i) if x["m"]][:8]
    if not its:
        return ""
    allx = items(i)
    cnt = {k: sum(1 for x in its if x["k"] == k) for k in KIND}; cnt["all"] = len(its)
    cards = "".join(_card(x, i, "", up) for x in its)
    return (f'<section id="whatsnew" class="band wnband"><div class="wrap"><div class="wnroot">'
            f'<div class="wnhead"><div><h2><span class="wnspark">{_svg(KIND["site"]["ic"], 22)}</span>{T["h"][i]}</h2><p>{T["sub"][i]} <span class="wnsince" hidden></span></p></div>'
            f'<div class="wnctl">{_filters(i, cnt)}<span class="wnarr"><button type="button" class="wnprev" aria-label="{T["prev"][i]}">‹</button>'
            f'<button type="button" class="wnnext" aria-label="{T["next"][i]}">›</button></span></div></div>'
            f'<ul class="wnscroll">{cards}</ul>'
            f'<p class="wnmore"><a href="{href_all}">{T["all"][i]} ({len(allx)}) →</a></p></div></div></section>'
            f'<script id="wncfg" type="application/json">{_cfg(i)}</script>' + JS)


def digest(i, its):
    """Weekly summary text for Telegram: the last 7 days."""
    today = _dt.date.today()
    wk = [x for x in its if (today - _dt.date.fromisoformat(x["d"])).days < 7]
    if not wk:
        return ""
    wk.sort(key=lambda x: (x["m"], x["d"]), reverse=True)
    base = SITE + LP[i]
    lines = [f'✨ {T["dg_t"][i]} ({_fdate(min(x["d"] for x in wk), i)} – {_fdate(max(x["d"] for x in wk), i)})', ""]
    for x in wk[:12]:
        link = base if x["href"] == "#search" else _full(base, x["href"])
        lines.append(f'{"🔹" if x["m"] else "▫️"} {x["t"]}\n{link}')
    if len(wk) > 12:
        lines.append("…")
    lines += ["", f'👉 {T["dg_more"][i]}: {base}{SUB}', "#Kegeyli_QM"]
    txt = "\n".join(lines)
    from urllib.parse import quote
    e = _html.escape
    return (f'<details class="wndg card"><summary><span class="wnic">{_svg("<path d=\'M21 4L3 11l6 2 2 6 3-4 5 4z\'/><path d=\'M9 13l8-6\'/>", 18)}</span>'
            f'<span><b>{T["dg_h"][i]}</b><small>{T["dg_p"][i]}</small></span></summary>'
            f'<textarea class="wndgt" readonly rows="10">{e(txt)}</textarea><p class="btns"><button type="button" class="btn p wndgc">{T["dg_copy"][i]}</button>'
            f'<a class="btn s" href="https://t.me/share/url?url={quote(base + SUB)}&text={quote(txt[:1500])}" rel="noopener" target="_blank">{T["dg_tg"][i]}</a></p></details>')


def body(i, lang, tg):
    its = items(i)
    cnt = {k: sum(1 for x in its if x["k"] == k) for k in KIND}; cnt["all"] = len(its)
    acnt = {c: sum(1 for x in its if c in x["a"]) for c in "pst"}
    up = "../" * (1 + (lang != "kaa"))  # whatsnew/ (+ language folder) -> root
    base = "../"
    today = _dt.date.today().isoformat()
    last30 = sum(1 for x in its if (_dt.date.fromisoformat(today) - _dt.date.fromisoformat(x["d"])).days <= 30)
    months = {}
    for x in its:
        months.setdefault(x["d"][:7], {}).setdefault(x["d"], []).append(x)
    tl = ""; nday = 0
    for ym, days in months.items():
        y, m = ym.split("-")
        lbl = f'{NW.MONTHS[i][int(m) - 1].capitalize()} {y}'
        dh = ""
        for d, xs in days.items():
            nday += 1
            mains = [x for x in xs if x["m"]]; small = [x for x in xs if not x["m"]]
            n = len(xs)
            rows = ""
            if small:
                rows = (f'<div class="wnrows">' + (f'<p class="wnrh">{T["more_small"][i].format(n=len(small))}</p>' if mains else "")
                        + '<ul>' + "".join(_row(x, i, base) for x in small) + '</ul></div>')
            dh += (f'<details class="wnday" data-d="{d}"{" open" if nday <= 3 else ""}><summary><span class="wndate"><b>{_fdate(d, i)}</b><small class="wndrel"></small></span>'
                   f'<span class="wndn"><em class="wndc">{n}</em> {T["n_one"][i] if n == 1 else T["n_upd"][i].format(n="").strip()}</span><span class="wndot" aria-hidden="true"></span></summary>'
                   + (f'<ul class="wnmains">' + "".join(_card(x, i, base, up) for x in mains) + '</ul>' if mains else "") + rows + '</details>')
        tl += f'<section class="wnmonth"><h2><span>{lbl}</span><small>{sum(len(v) for v in days.values())}</small></h2>{dh}</section>'
    stats = (f'<div class="wnstats"><div><b>{len(its)}</b><small>{T["st_total"][i]}</small></div><div><b>{last30}</b><small>{T["st_30"][i]}</small></div>'
             f'<div><b>{_fdate(its[0]["d"], i) if its else "—"}</b><small>{T["st_last"][i]}</small></div></div>')
    return (f'<div class="wnroot wnpage"><div class="wnphero"><div><span class="wnspark">{_svg(KIND["site"]["ic"], 26)}</span><p>{T["page_p"][i]}</p>'
            f'<p class="btns"><a class="btn s" href="feed.xml">{_svg("<path d=\'M4 11a9 9 0 0 1 9 9M4 4a16 16 0 0 1 16 16\'/><circle cx=\'5\' cy=\'19\' r=\'1\'/>", 16)} {T["rss"][i]}</a>'
            f'<a class="btn s" href="{tg}" rel="noopener">{T["tg"][i]}</a></p></div>{stats}</div>'
            f'<div class="wnbar">{_filters(i, cnt, acnt)}<span class="wnsince" hidden></span></div>{digest(i, its)}{tl}<p class="note wnempty" hidden>{T["empty"][i]}</p></div>'
            f'<script id="wncfg" type="application/json">{_cfg(i)}</script>' + JS)


def feed(i):
    """Atom feed (whatsnew/feed.xml) for language index i."""
    lang = LANGS[i]; e = _html.escape; base = SITE + LP[i]
    its = items(i)[:40]
    upd = (its[0]["d"] if its else "2026-01-01") + "T00:00:00+05:00"
    ents = ""
    for x in its:
        link = base if x["href"] == "#search" else _full(base, x["href"])
        ents += (f'<entry><title>{e(x["t"])}</title><link href="{e(link)}"/><id>{e(link)}#{x["d"]}-{x["k"]}</id>'
                 f'<updated>{x["d"]}T00:00:00+05:00</updated><category term="{x["k"]}" label="{e(KIND[x["k"]]["t"][i])}"/><summary>{e(x["p"])}</summary></entry>\n')
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="{lang}">\n'
            f'<title>{e(NAME[i])} — kegeyliqm.uz</title><subtitle>{e(DESC[i])}</subtitle>'
            f'<link href="{base}{SUB}feed.xml" rel="self"/><link href="{base}{SUB}"/><id>{base}{SUB}</id><updated>{upd}</updated>'
            f'<author><name>Kegeyli District Specialized School</name></author>\n{ents}</feed>\n')
