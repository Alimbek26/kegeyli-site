# Absence requests – staff page: class teachers and administrators answer parents' requests.
# Since Dec 2026 it lives in the portal: portal/absence-desk.html (built here, not kept in git), signed in with the
# portal account, data in Supabase (portal/sql/82-absence.sql). The old address absence-desk/ only redirects there.
import json, os

SUB = "absence-desk/"
_D = os.path.join(os.path.dirname(__file__), "certs")
L = lambda a, b, c, d: [a, b, c, d]

TX = {
 "title": L("Kelmew arzaları", "Absence requests", "Kelmaslik arizalari", "Заявки об отсутствии"),
 "signed": L("Kirdińiz: {u}", "Signed in: {u}", "Kirdingiz: {u}", "Вы вошли: {u}"), "not_signed": L("Kirilmegen", "Not signed in", "Kirilmagan", "Вход не выполнен"),
 "t_inbox": L("Arzalar", "Requests", "Arizalar", "Заявки"), "t_today": L("Kún boyınsha", "By day", "Kun bo‘yicha", "По дням"),
 "t_stats": L("Statistika", "Statistics", "Statistika", "Статистика"), "t_settings": L("Sazlawlar", "Settings", "Sozlamalar", "Настройки"),
 "login_h": L("Kelmew arzalarına kiriw", "Sign in to absence requests", "Kelmaslik arizalariga kirish", "Вход: заявки об отсутствии"),
 "staff_only": L("<b>Bul bet tek klass basshıları hám mektep basshılıǵı ushın.</b> Sertifikat beriw betindegi paydalanıwshı atı hám parol menen kiriń.<br>Ata-ana bolsańız → <a href=\"/absence/\">arza jiberiw</a>",
                 "<b>This page is for class teachers and the school administration only.</b> Use the same username and password as the certificate desk.<br>Are you a parent? → <a href=\"/en/absence/\">send a request</a>",
                 "<b>Bu sahifa faqat sinf rahbarlari va maktab rahbariyati uchun.</b> Sertifikat berish sahifasidagi foydalanuvchi nomi va parol bilan kiring.<br>Ota-ona bo‘lsangiz → <a href=\"/uz/absence/\">ariza yuborish</a>",
                 "<b>Эта страница только для классных руководителей и администрации.</b> Используйте те же логин и пароль, что и в разделе сертификатов.<br>Вы родитель? → <a href=\"/ru/absence/\">отправить заявку</a>"),
 "user": L("Paydalanıwshı atı", "Username", "Foydalanuvchi nomi", "Имя пользователя"), "pass": L("Parol", "Password", "Parol", "Пароль"),
 "stay": L("Usı qurılmada 30 kún kiriwli qalıw", "Stay signed in on this device for 30 days", "Shu qurilmada 30 kun kirgan holda qolish", "Не выходить 30 дней на этом устройстве"),
 "signin": L("Kiriw", "Sign in", "Kirish", "Войти"),
 "no_acct": L("Akkaunt joq pa? Mektep administratorınan soraǵan: ol reestr kestesindegi «Certificate desk → Add or change a desk user» menyusı arqalı jasaydı (rol: muǵallim).",
              "No account? Ask the school administrator: they create it in the register sheet with “Certificate desk → Add or change a desk user” (role: teacher).",
              "Hisob yo‘qmi? Maktab administratoridan so‘rang: u reyestr jadvalida «Certificate desk → Add or change a desk user» orqali yaratadi (rol: o‘qituvchi).",
              "Нет аккаунта? Попросите администратора: он создаёт его в таблице реестра через «Certificate desk → Add or change a desk user» (роль: учитель)."),
 "again": L("Qaytadan kiriń", "Please sign in again", "Qaytadan kiring", "Войдите снова"),
 "f_New": L("Jańa", "New", "Yangi", "Новые"), "f_Approved": L("Qabıl etilgen", "Accepted", "Qabul qilingan", "Принятые"),
 "f_Rejected": L("Qabıl etilmegen", "Not accepted", "Qabul qilinmagan", "Отклонённые"), "f_All": L("Barlıǵı", "All", "Barchasi", "Все"),
 "st_New": L("Jańa", "New", "Yangi", "Новая"), "st_Approved": L("Qabıl etildi", "Accepted", "Qabul qilindi", "Принята"), "st_Rejected": L("Qabıl etilmedi", "Not accepted", "Qabul qilinmadi", "Отклонена"),
 "ty_sick": L("Awırıw", "Sick", "Kasallik", "Болезнь"), "ty_family": L("Shańaraq sebebi", "Family reason", "Oilaviy sabab", "Семейные"),
 "ty_unknown": L("Sebepsiz", "No reason given", "Sababsiz", "Без причины"),
 "src_Telegram": L("Telegram arqalı", "via Telegram", "Telegram orqali", "через Telegram"), "src_Teacher": L("Klass basshısı belgiledi", "Marked by class teacher", "Sinf rahbari belgiladi", "Отметил руководитель"),
 "adm_h": L("Basshılıq Telegram-ı", "Administration on Telegram", "Rahbariyat Telegrami", "Администрация в Telegram"),
 "adm_p": L("Direktor, orınbasarlar yamasa psixolog ushın. Olar alıwı: hár sabaq kúni 8:00 de mektep boyınsha kelmew, shembi kúni hápte esabatı hám oqıwshı bir ayda 5+ kún kelmese eskertiw. Olar barlıq arzalarǵa da juwap bere aladı.", "For the director, deputies or the counselor. They get the school summary every school day at 8:00, a weekly report on Saturday and an alert when a student misses 5+ days in a month. They can also answer any request.", "Direktor, o‘rinbosarlar yoki psixolog uchun. Ular oladi: har o‘quv kuni 8:00 da maktab bo‘yicha kelmaslik, shanba kuni haftalik hisobot va o‘quvchi bir oyda 5+ kun kelmasa ogohlantirish. Ular barcha arizalarga ham javob bera oladi.", "Для директора, заместителей или психолога. Они получают сводку по школе каждый учебный день в 8:00, недельный отчёт в субботу и предупреждение, если ученик пропустил 5+ дней за месяц. Могут отвечать на любые заявки."),
 "adm_inv": L("Basshılıq ushın silteme", "Link for administration", "Rahbariyat uchun havola", "Ссылка для администрации"),
 "adm_none": L("Ele hesh kim jalǵanbaǵan.", "Nobody linked yet.", "Hali hech kim ulanmagan.", "Пока никто не подключён."),
 "adm_msg": L("Assalawma áleykum! Mekteptiń kelmew esabatların Telegram arqalı alıw ushın usı siltemeni basıp, «Start»-tı basıń:", "Hello! To receive the school’s absence reports on Telegram, tap this link and press Start:", "Assalomu alaykum! Maktab kelmaslik hisobotlarini Telegram orqali olish uchun shu havolani bosib, «Start»ni bosing:", "Здравствуйте! Чтобы получать отчёты о пропусках в Telegram, нажмите ссылку и «Start»:"),
 "adm_p2": L("Bul siltemeni basshılıq aǵzasına jiberiń. Silteme bir ret isleydi.", "Send this link to a member of the administration. It works once.", "Bu havolani rahbariyat a’zosiga yuboring. Havola bir marta ishlaydi.", "Отправьте эту ссылку члену администрации. Ссылка одноразовая."),
 "remove": L("Alıp taslaw", "Remove", "Olib tashlash", "Удалить"),
 "bot_h": L("Telegram botı", "Telegram bot", "Telegram bot", "Telegram-бот"),
 "bot_p": L("Ata-analar arzanı tikkeley botta da jibere aladı hám juwaptı sol jerde aladı. Bul siltemeni ata-analar toparlarına jiberiń:", "Parents can also send requests straight in the bot and get the answer there. Share this link in parents’ groups:", "Ota-onalar arizani to‘g‘ridan-to‘g‘ri botda ham yubora oladi va javobni o‘sha yerda oladi. Bu havolani ota-onalar guruhlariga yuboring:", "Родители могут отправлять заявки прямо в боте и получать там ответ. Поделитесь ссылкой в родительских группах:"),
 "ty_late": L("Keshigiw", "Late arrival", "Kechikish", "Опоздание"), "ty_early": L("Erte ketiw", "Early leave", "Erta ketish", "Ранний уход"), "ty_past": L("Bolǵan kelmew", "Past absence", "O‘tgan kelmaslik", "Прошлый пропуск"),
 "ndays": L("{n} kún", "{n} day(s)", "{n} kun", "дней: {n}"),
 "approve": L("Qabıl etiw", "Accept", "Qabul qilish", "Принять"), "reject": L("Qabıl etpew", "Do not accept", "Qabul qilmaslik", "Отклонить"),
 "change": L("Ózgertiw", "Change", "O‘zgartirish", "Изменить"), "decided": L("{u} · {t}", "{u} · {t}", "{u} · {t}", "{u} · {t}"),
 "note": L("Anıqlama", "Doctor’s note", "Ma’lumotnoma", "Справка"),
 "comment": L("Ata-anaǵa juwap", "Reply to the parent", "Ota-onaga javob", "Ответ родителям"),
 "comment_h": L("(ata-ana kóredi; qabıl etpewde májbúriy)", "(the parent sees it; required when not accepting)", "(ota-ona ko‘radi; qabul qilinmaganda majburiy)", "(увидят родители; обязательно при отказе)"),
 "why_needed": L("Ata-anaǵa sebebin jazıń", "Tell the parent why", "Ota-onaga sababini yozing", "Объясните родителям причину"),
 "cancel": L("Biykar etiw", "Cancel", "Bekor qilish", "Отмена"), "close": L("Jabıw", "Close", "Yopish", "Закрыть"),
 "saved": L("Saqlandı ✓", "Saved ✓", "Saqlandi ✓", "Сохранено ✓"), "save": L("Saqlaw", "Save", "Saqlash", "Сохранить"),
 "search": L("Atı, klası, sebebi…", "Name, class, reason…", "Ism, sinf, sabab…", "Имя, класс, причина…"),
 "all_cls": L("Barlıq klasslar", "All classes", "Barcha sinflar", "Все классы"),
 "none_new": L("Jańa arza joq 🎉", "No new requests 🎉", "Yangi ariza yo‘q 🎉", "Новых заявок нет 🎉"), "nothing": L("Bul jerde heshnárse joq.", "Nothing here.", "Bu yerda hech narsa yo‘q.", "Здесь пусто."),
 "no_class": L("Sizge ele klass biriktirilmegen. Administrator «Sazlawlar» bóliminde klassıńızdı biriktiriwi kerek.", "No class is assigned to you yet. An administrator must assign your class in Settings.", "Sizga hali sinf biriktirilmagan. Administrator «Sozlamalar» bo‘limida sinfingizni biriktirishi kerak.", "Вам ещё не назначен класс. Администратор должен назначить его в настройках."),
 "tg_hint": L("Jańa arzalardı Telegram arqalı dárhal alıń.", "Get new requests instantly on Telegram.", "Yangi arizalarni Telegram orqali darhol oling.", "Получайте новые заявки сразу в Telegram."),
 "tg_connect": L("Telegram-dı jalǵaw", "Connect Telegram", "Telegramni ulash", "Подключить Telegram"),
 "tg_check": L("Men «Start» bastım ✓", "I pressed “Start” ✓", "Men «Start» bosdim ✓", "Я нажал(а) «Start» ✓"),
 "tg_s1": L("«Telegram-dı jalǵaw» túymesin basıń — Telegram ashıladı.", "Press “Connect Telegram” — Telegram opens.", "«Telegramni ulash» tugmasini bosing — Telegram ochiladi.", "Нажмите «Подключить Telegram» — откроется Telegram."),
 "tg_s2": L("{b} botında <b>Start</b> túymesin basıń.", "In the {b} bot, press <b>Start</b>.", "{b} botida <b>Start</b> tugmasini bosing.", "В боте {b} нажмите <b>Start</b>."),
 "tg_s3": L("Usı betke qaytıp, «Men «Start» bastım» túymesin basıń.", "Come back here and press “I pressed Start”.", "Shu sahifaga qaytib, «Men «Start» bosdim» tugmasini bosing.", "Вернитесь сюда и нажмите «Я нажал(а) Start»."),
 "tg_done": L("Telegram jalǵandı ✓", "Telegram connected ✓", "Telegram ulandi ✓", "Telegram подключён ✓"),
 "tg_wait": L("Ele tabılmadı. Botta «Start»-tı basıp, 10 sekundtan keyin qaytadan urınıń.", "Not found yet. Press Start in the bot, wait 10 seconds and try again.", "Hali topilmadi. Botda Start’ni bosib, 10 soniyadan so‘ng qayta urinib ko‘ring.", "Пока не найдено. Нажмите Start в боте и через 10 секунд повторите."),
 "tg_on": L("Jańa arzalar {b} botı arqalı Telegram-ıńızǵa keledi.", "New requests come to your Telegram from {b}.", "Yangi arizalar {b} boti orqali Telegramingizga keladi.", "Новые заявки приходят вам в Telegram от {b}."),
 "tg_off": L("Óshiriw", "Disconnect", "O‘chirish", "Отключить"),
 "tg_nobot": L("Telegram botı ele sazlanbaǵan. Administrator reestr kestesinde «Certificate desk → Absences: set Telegram bot» menyusın paydalanıwı kerek.", "The Telegram bot is not set up yet. An administrator must use “Certificate desk → Absences: set Telegram bot” in the register sheet.", "Telegram bot hali sozlanmagan. Administrator reyestr jadvalida «Certificate desk → Absences: set Telegram bot» menyusidan foydalanishi kerak.", "Бот Telegram ещё не настроен. Администратор должен выбрать «Certificate desk → Absences: set Telegram bot» в таблице реестра."),
 "acct": L("Akkaunt", "Account", "Hisob", "Аккаунт"),
 "signed_p": L("Siz <b>{u}</b> ({r}) bolıp kirdińiz.", "You are signed in as <b>{u}</b> ({r}).", "Siz <b>{u}</b> ({r}) sifatida kirdingiz.", "Вы вошли как <b>{u}</b> ({r})."),
 "r_admin": L("administrator", "administrator", "administrator", "администратор"), "r_teacher": L("muǵallim", "teacher", "o‘qituvchi", "учитель"),
 "my_cls": L("Sizdiń klasslarıńız", "Your classes", "Sizning sinflaringiz", "Ваши классы"),
 "all_cls_p": L("Siz barlıq klasslardıń arzaların kóresiz.", "You see the requests of all classes.", "Siz barcha sinflarning arizalarini ko‘rasiz.", "Вы видите заявки всех классов."),
 "signout": L("Shıǵıw", "Sign out", "Chiqish", "Выйти"), "cert_desk": L("Sertifikat beriw", "Certificate desk", "Sertifikat berish", "Сертификаты"),
 "cls_h": L("Klass basshıları", "Class teachers", "Sinf rahbarlari", "Классные руководители"),
 "cls_p": L("Hár klass basshısına Telegram siltemesin jiberiń: ol siltemeni basıp, «Start»-tı basadı — sonnan keyin arzalar oǵan túymeler menen keledi, kirisiw kerek emes. Hár sabaq kúni saat 8:00 de búgin kelmeytuǵınlar dizimi de keledi.", "Send each class teacher a Telegram link: they tap it and press Start. Requests then reach them with Approve / Reject buttons — no login needed. Every school day at 8:00 they also get the list of today’s absences.", "Har bir sinf rahbariga Telegram havolasini yuboring: u havolani bosib, «Start»ni bosadi — shundan so‘ng arizalar unga tugmalar bilan keladi, kirish shart emas. Har o‘quv kuni soat 8:00 da bugun kelmaydiganlar ro‘yxati ham keladi.", "Отправьте каждому классному руководителю ссылку Telegram: он нажимает её и «Start». После этого заявки приходят ему с кнопками «Принять / Отклонить» — без входа на сайт. Каждый учебный день в 8:00 приходит и список отсутствующих."),
 "inv": L("Silteme", "Invite link", "Havola", "Ссылка"), "unlink": L("Úziw", "Unlink", "Uzish", "Отвязать"),
 "linked": L("jalǵanǵan", "linked", "ulangan", "подключён"), "not_linked": L("jalǵanbaǵan", "not linked", "ulanmagan", "не подключён"),
 "inv_h": L("{c} klass basshısı ushın silteme", "Link for the {c} class teacher", "{c} sinf rahbari uchun havola", "Ссылка для руководителя {c}"),
 "inv_p": L("Bul siltemeni <b>{t}</b> ǵa Telegram arqalı jiberiń. Ol siltemeni basıp, <b>Start</b>-tı basqanda {c} klassınıń arzaları oǵan baradı. Silteme bir ret isleydi, 14 kún jaramlı.", "Send this link to <b>{t}</b> on Telegram. When they tap it and press <b>Start</b>, {c} requests go to them. The link works once and is valid for 14 days.", "Bu havolani <b>{t}</b>ga Telegram orqali yuboring. U havolani bosib, <b>Start</b>ni bosganda {c} arizalari unga boradi. Havola bir marta ishlaydi, 14 kun amal qiladi.", "Отправьте эту ссылку <b>{t}</b> в Telegram. Когда он нажмёт её и «Start», заявки {c} будут приходить ему. Ссылка одноразовая, действует 14 дней."),
 "inv_msg": L("Assalawma áleykum! {c} klassınıń kelmew arzaların Telegram arqalı alıw ushın usı siltemeni basıp, «Start»-tı basıń:", "Hello! To receive {c} absence requests on Telegram, tap this link and press Start:", "Assalomu alaykum! {c} sinfi kelmaslik arizalarini Telegram orqali olish uchun shu havolani bosib, «Start»ni bosing:", "Здравствуйте! Чтобы получать заявки об отсутствии {c} в Telegram, нажмите на ссылку и «Start»:"),
 "share_tg": L("Telegram arqalı jiberiw", "Send via Telegram", "Telegram orqali yuborish", "Отправить в Telegram"), "copy": L("Kóshiriw", "Copy", "Nusxalash", "Копировать"), "copied": L("Kóshirildi ✓", "Copied ✓", "Nusxalandi ✓", "Скопировано ✓"),
 "unlink_q": L("{c}: bul Telegram-ǵa arzalar jiberiw toqtatılsın ba?", "{c}: stop sending requests to this Telegram?", "{c}: bu Telegramga arizalar yuborish to‘xtatilsinmi?", "{c}: больше не отправлять заявки в этот Telegram?"),
 "adv": L("Qosımsha: sayttaǵı paydalanıwshı (májbúriy emes)", "Extra: staff page user (optional)", "Qo‘shimcha: saytdagi foydalanuvchi (ixtiyoriy)", "Дополнительно: пользователь сайта (необязательно)"),
 "auto_off": L("Telegram túymeleri hám 8:00 dizimi birinshi silteme jasalǵanda avtomat qosıladı.", "Telegram buttons and the 8:00 list switch on automatically when you make the first link.", "Telegram tugmalari va 8:00 ro‘yxati birinchi havola yaratilganda avtomatik yoqiladi.", "Кнопки Telegram и список в 8:00 включатся автоматически при создании первой ссылки."),
 "cls": L("Klass", "Class", "Sinf", "Класс"), "head": L("Klass basshısı", "Class teacher", "Sinf rahbari", "Классный руководитель"),
 "desk_user": L("Paydalanıwshı", "Desk user", "Foydalanuvchi", "Пользователь"),
 "cls_note": L("Silteme jiberilmegen klasstıń arzaları administratorlarǵa baradı. Klass basshısı saytqa da kirsin deseńiz, reestr kestesinde «Certificate desk → Add or change a desk user» arqalı paydalanıwshı jasap (rol: muǵallim), tómende tańlań.", "Requests of a class without a link go to the administrators. If a class teacher should also use this page, create a user in the register sheet (“Certificate desk → Add or change a desk user”, role: teacher) and choose it below.", "Havola yuborilmagan sinf arizalari administratorlarga boradi. Sinf rahbari saytga ham kirsin desangiz, reyestr jadvalida «Certificate desk → Add or change a desk user» orqali foydalanuvchi yarating (rol: o‘qituvchi) va quyida tanlang.", "Заявки классов без ссылки приходят администраторам. Если руководитель должен заходить и на сайт, создайте пользователя в таблице реестра («Certificate desk → Add or change a desk user», роль: учитель) и выберите его ниже."),
 "sheet": L("Arzalar kestesi", "Requests sheet", "Arizalar jadvali", "Таблица заявок"),
 "today": L("Búgin", "Today", "Bugun", "Сегодня"), "absent_n": L("Kelmeytuǵınlar: {n}", "Away: {n}", "Kelmaydiganlar: {n}", "Отсутствуют: {n}"),
 "none_day": L("Bul kúni hesh kim kelmey qalmaydı.", "Nobody is away on this day.", "Bu kuni hech kim kelmay qolmaydi.", "В этот день никто не отсутствует."),
 "k_req": L("Arzalar", "Requests", "Arizalar", "Заявок"), "k_days": L("Kelmegen kúnler", "Days away", "Kelinmagan kunlar", "Дней пропусков"),
 "k_flag": L("3+ kún kelmegenler", "Away 3+ days", "3+ kun kelmaganlar", "Пропустили 3+ дня"),
 "by_class": L("Klasslar boyınsha (kún)", "By class (days)", "Sinflar bo‘yicha (kun)", "По классам (дни)"), "by_type": L("Túrleri boyınsha (kún)", "By type (days)", "Turlari bo‘yicha (kun)", "По видам (дни)"),
 "flag_h": L("Itibar beriw kerek", "Needs attention", "E’tibor berish kerak", "Требуют внимания"),
 "flag_p": L("Usı ayda 3 hám onnan kóp kún kelmegen oqıwshılar.", "Students away 3 or more days this month.", "Shu oyda 3 va undan ko‘p kun kelmagan o‘quvchilar.", "Ученики, пропустившие 3 и более дней в этом месяце."),
 "csv": L("Excel ushın júklep alıw (CSV)", "Download for Excel (CSV)", "Excel uchun yuklab olish (CSV)", "Скачать для Excel (CSV)"),
 "no_data": L("Maǵlıwmat joq", "No data", "Ma’lumot yo‘q", "Нет данных"),
 "tg_on_p": L("Jańa arza kelgende portal botı Telegram-ıńızǵa xabar jiberedi.", "The portal bot messages you on Telegram when a new request arrives.", "Yangi ariza kelganda portal boti Telegramingizga xabar yuboradi.", "Когда приходит новая заявка, бот портала пишет вам в Telegram."),
 "tg_how": L("Profil betindegi «Xabarlar» bóliminde jalǵanadı.", "Connect it in the Notifications tab of your profile page.", "Profil sahifasidagi «Xabarlar» bo‘limida ulanadi.", "Подключается на странице профиля, вкладка «Уведомления»."),
 "tg_manage": L("Telegram sazlawları", "Telegram settings", "Telegram sozlamalari", "Настройки Telegram"),
 "parent_form": L("Ata-analar ushın forma", "The parents’ form", "Ota-onalar uchun shakl", "Форма для родителей"),
 "cls_p2": L("Arza usı klasstıń portalda akkauntı bar klass basshısına baradı. Klass basshısı portalda joq bolsa, arza administratorlarǵa baradı.", "A request goes to the class teacher of that class who has a portal account. If the class teacher is not in the portal, it goes to the administrators.", "Ariza shu sinfning portalda hisobi bor sinf rahbariga boradi. Sinf rahbari portalda bo‘lmasa, ariza administratorlarga boradi.", "Заявка приходит классному руководителю, у которого есть аккаунт в портале. Если его нет в портале, заявка приходит администраторам."),
 "acc": L("Portal akkauntı", "Portal account", "Portal hisobi", "Аккаунт в портале"),
 "no_acc": L("joq", "none", "yo‘q", "нет"),
 "cls_note2": L("Klass basshısın biriktiriw: Admin → Adamlar betinde muǵallimge klasstı «klass basshısı» etip beriń.", "To set a class teacher: on Admin → People give the teacher that class as “class teacher”.", "Sinf rahbarini biriktirish: Admin → Odamlar sahifasida o‘qituvchiga sinfni «sinf rahbari» qilib bering.", "Назначить руководителя: в разделе Админ → Люди дайте учителю класс как «классный руководитель»."),
 "app_btn": L("Qosımshanı ornatıw", "Install app", "Ilovani o‘rnatish", "Установить приложение"),
 "app_name": L("Kelmew arzaları", "Absence requests", "Kelmaslik arizalari", "Заявки об отсутствии"),
 "app_lead": L("Kelmew arzaların telefonıńızǵa yamasa kompyuterińizge qosımsha sıpatında ornatıń.", "Put Absence requests on your phone or computer like an app.", "Kelmaslik arizalarini telefoningiz yoki kompyuteringizga ilova sifatida o‘rnating.", "Установите «Заявки об отсутствии» на телефон или компьютер как приложение."),
 "app_promo": L("Telefonǵa ornatıń: bir basıwda ashıladı, jańa arzalar sanı belgishede kórinedi.", "Install it on your phone: one tap to open, the number of new requests shows on the icon.", "Telefonga o‘rnating: bir bosishda ochiladi, yangi arizalar soni belgida ko‘rinadi.", "Установите на телефон: открывается в одно касание, число новых заявок видно на значке."),
 "app_f1": L("Bir basıwda ashıladı", "Opens in one tap", "Bir bosishda ochiladi", "Открывается в одно касание"),
 "app_f1d": L("Bas ekranda óz belgishesi, brauzer qatarısız tolıq ekran.", "Its own icon on the home screen, full screen without the browser bar.", "Bosh ekranda o‘z belgisi, brauzer qatorisiz to‘liq ekran.", "Свой значок на главном экране, на весь экран без строки браузера."),
 "app_f2": L("Jańa arzalar sanı", "Number of new requests", "Yangi arizalar soni", "Число новых заявок"),
 "app_f2d": L("Qurılma qollasa, belgishede juwap kútip turǵan arzalar sanı kórinedi.", "Where the device supports it, the icon shows how many requests wait for an answer.", "Qurilma qo‘llasa, belgida javob kutayotgan arizalar soni ko‘rinadi.", "Если устройство поддерживает, на значке видно число заявок, ждущих ответа."),
 "app_f3": L("Internet kerek", "Needs internet", "Internet kerak", "Нужен интернет"),
 "app_f3d": L("Arzalar mektep portalında saqlanadı, sonlıqtan olardı kóriw ushın internet kerek.", "Requests are kept in the school portal, so you need internet to see them.", "Arizalar maktab portalida saqlanadi, shuning uchun ularni ko‘rish uchun internet kerak.", "Заявки хранятся в школьном портале, поэтому для просмотра нужен интернет."),
 "app_go": L("Ornatıw", "Install", "O‘rnatish", "Установить"),
 "app_later": L("Keyin", "Later", "Keyinroq", "Позже"),
 "app_done": L("Qosımsha ornatıldı ✓", "The app is installed ✓", "Ilova o‘rnatildi ✓", "Приложение установлено ✓"),
 "app_how": L("Qalay ornatıladı", "How to install", "Qanday o‘rnatiladi", "Как установить"),
 "app_i1": L("Brauzerdegi «Bólisiw» (Поделиться) túymesin basıń", "Tap the Share button in the browser", "Brauzerdagi «Ulashish» (Поделиться) tugmasini bosing", "Нажмите кнопку «Поделиться» в браузере"),
 "app_i2": L("«На экран „Домой“» (Add to Home Screen) qatarın saylań", "Choose “Add to Home Screen”", "«На экран „Домой“» (Add to Home Screen) qatorini tanlang", "Выберите «На экран „Домой“»"),
 "app_i3": L("«Добавить» (Add) túymesin basıń", "Tap “Add”", "«Добавить» (Add) tugmasini bosing", "Нажмите «Добавить»"),
 "app_a1": L("Brauzer menyusın ashıń (⋮)", "Open the browser menu (⋮)", "Brauzer menyusini oching (⋮)", "Откройте меню браузера (⋮)"),
 "app_a2": L("«Qosımshanı ornatıw» yamasa «Bas ekranǵa qosıw» qatarın saylań", "Choose “Install app” or “Add to Home screen”", "«Ilovani o‘rnatish» yoki «Bosh ekranga qo‘shish» qatorini tanlang", "Выберите «Установить приложение» или «Добавить на главный экран»"),
 "app_a3": L("Bet Telegram ishinde ashılǵan bolsa, aldın onı Chrome brauzerinde ashıń.", "If this page opened inside Telegram, open it in Chrome first.", "Sahifa Telegram ichida ochilgan bo‘lsa, avval uni Chrome brauzerida oching.", "Если страница открылась внутри Telegram, сначала откройте её в Chrome."),
 "app_copy": L("Siltemeni kóshirip alıw", "Copy the link", "Havolani nusxalash", "Скопировать ссылку"),
 "to_admin": L("Admin betine ótiw", "Open the Admin page", "Admin sahifasiga o‘tish", "Открыть страницу администратора"),
}
QUICK = {
 "Approved": [["Tezirek jazılıp ketiwin tileymiz!", "Bilim almastan qalmawı ushın úy tapsırmasın jiberemen."],
              ["Get well soon!", "I will send the homework so nothing is missed."],
              ["Tezroq sog‘ayib ketishini tilaymiz!", "Darslardan qolmasligi uchun uy vazifasini yuboraman."],
              ["Скорейшего выздоровления!", "Пришлю домашнее задание, чтобы ничего не пропустить."]],
 "Rejected": [["Bul sebep kelmewge tiykar bolmaydı. Iltimas, qońıraw etiń.", "Anıqlama kerek. Mektepke alıp keliń."],
              ["This is not a reason to miss school. Please call me.", "A doctor’s note is needed. Please bring it to school."],
              ["Bu sabab darsga kelmaslikka asos bo‘lmaydi. Iltimos, qo‘ng‘iroq qiling.", "Ma’lumotnoma kerak. Maktabga olib keling."],
              ["Это не причина пропускать школу. Пожалуйста, позвоните мне.", "Нужна справка. Принесите её в школу."]],
}


def _r(name):
    return open(os.path.join(_D, name), encoding="utf-8").read()


CSS = """.abi{background:var(--card);border:1px solid var(--line);border-left:5px solid #f59e0b;border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:5px}
.abi.s-Approved{border-left-color:#15803d}.abi.s-Rejected{border-left-color:#b91c1c;opacity:.85}
.abi.hl{box-shadow:0 0 0 3px #8c95d8}
.abh{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.abt{font-size:12.5px;font-weight:700;border-radius:20px;padding:3px 10px;background:#eef0fb;color:var(--navy)}
.abt.t-sick{background:#fee2e2;color:#991b1b}.abt.t-family{background:#ede9fe;color:#5b21b6}.abt.t-late,.abt.t-early{background:#fef3c7;color:#92400e}
.abn{font-size:16px}.abc{font-weight:700;color:var(--soft)}
.abh .badge{margin-left:auto}
.abd{font-weight:600}.abr{color:var(--ink)}.abm{background:#f2fbf5;border-radius:8px;padding:6px 10px;font-size:13.5px}
.abp{font-size:13px;color:var(--soft)}.abp a{font-weight:600}
.abs{float:right;font-size:12px}
.abi .ia{justify-content:flex-start;margin-top:4px}.abi .by{font-size:12.5px;color:var(--soft);align-self:center}
.lnk{background:none;border:0;color:var(--navy);font-weight:600;cursor:pointer;padding:0;font:inherit;text-decoration:underline}
.tdl{margin:0;padding-left:0;list-style:none;display:flex;flex-direction:column;gap:6px}
.tgsteps{padding-left:18px}.tgsteps li{margin-bottom:6px}
.btn.tg{background:#229ED9}
@media(max-width:760px){.abs{float:none;display:block}.abi .ia .btn{flex:1}}
.clst td{vertical-align:middle}.clst td:first-child{white-space:nowrap}@media(max-width:640px){.clst .tgl{display:none}.clst td,.clst th{padding:6px 4px}}.tga{white-space:nowrap;text-align:right}.tga .btn{margin:2px}.tgok{color:#15803d;font-weight:600}.tgno{color:var(--soft)}
.invurl{width:100%;margin-top:8px;font-size:13px}details.adv{margin-top:14px;border:1px solid var(--line);border-radius:10px;padding:8px 12px}details.adv summary{cursor:pointer;font-weight:600;color:var(--soft)}
.aba-wrap{padding-top:0;padding-bottom:0;min-height:0}.aba-promo{display:grid;grid-template-columns:44px minmax(0,1fr) auto auto;gap:12px;align-items:center;background:linear-gradient(120deg,light-dark(#e6f4f6,#12303a),light-dark(#fff7e2,#2b2a1a));border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin:14px 0 0}
.aba-promo[hidden]{display:none}.aba-promo img{border-radius:11px;box-shadow:0 4px 12px rgba(11,95,120,.28)}.aba-promo p{margin:0;display:flex;flex-direction:column;min-width:0}.aba-promo p b{font-size:15px}.aba-promo p span{font-size:13.5px;color:var(--soft)}
.aba-x{display:inline-grid;place-items:center;width:32px;height:32px;border:0;border-radius:50%;background:transparent;color:var(--soft);cursor:pointer;font-size:20px;line-height:1}.aba-x:hover{background:color-mix(in srgb,var(--ink) 9%,transparent);color:var(--ink)}
@media(max-width:520px){.aba-promo{grid-template-columns:44px minmax(0,1fr) auto}.aba-promo>.btn{grid-column:2;justify-self:start;grid-row:2}.aba-promo .aba-x{grid-column:3;grid-row:1;align-self:start}}
.aba-btn[hidden]{display:none}@media(max-width:760px){.aba-btn span{display:none}}
.aba-hero{text-align:center;margin:-4px 0 14px}.aba-hero img{border-radius:20px;box-shadow:0 10px 26px rgba(0,0,0,.25)}.aba-hero p{margin:10px auto 0;max-width:340px;color:var(--soft)}
.aba-feats{list-style:none;margin:0;padding:0;display:grid;gap:10px}.aba-feats li{display:grid;grid-template-columns:34px minmax(0,1fr);gap:10px;align-items:start}.aba-feats i{display:grid;place-items:center;width:34px;height:34px;border-radius:10px;background:var(--tealbg);font-style:normal}.aba-feats p{margin:0;display:flex;flex-direction:column}.aba-feats p span{font-size:13.5px;color:var(--soft)}
.aba-steps{margin:8px 0 0;padding-left:20px}.aba-steps li{margin-bottom:6px}.aba-h{margin:16px 0 4px;font-size:15px}
.wl{list-style:none;padding:0;margin:8px 0}.wl li{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid var(--line)}.abt.t-unknown{background:#f1f5f9;color:#334155}
"""


def page(heads):
    """A portal page: the portal's header, menu, language switch, sign-in and look; the desk inside it."""
    v = "20261220mf"
    return f"""<!DOCTYPE html>
<html lang="kaa">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Kelmew arzaları · School Portal</title>
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#0e1b24">
<link rel="icon" href="/favicon.ico">
<link rel="manifest" href="absence.webmanifest">
<link rel="apple-touch-icon" href="app/abs-apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Kelmew arzaları">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap&subset=cyrillic,latin-ext" rel="stylesheet">
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('kq-theme')||''}}catch(e){{}}</script>
<link rel="stylesheet" href="style.css?v={v}">
<style>
{_r("desk.css")}
{CSS}
</style>
</head>
<body>
<header class="top">
<div class="bar">
<a class="brand" href="/"><img src="/logo-80.png" alt=""><span><b>Kegeyli QM</b><small data-i18n="portal">School Portal</small></span></a>
<nav class="tabs" id="nav"></nav>
<div class="user">
<div data-lang-switch></div>
<span class="avatar" id="avatar"></span>
</div>
</div>
</header>
<div class="dk-top"><div class="in">
  <h1><span id="hd-title">Kelmew arzaları</span><small>Kegeyli rayonı qánigelestirilgen mektebi</small></h1>
  <span class="mode" id="mode"></span>
  <button type="button" class="btn sm alt aba-btn" id="aba-btn" hidden></button>
  <nav class="dk-tabs" role="tablist" id="tabs"></nav>
</div></div>
<div class="wrap aba-wrap"><div class="aba-promo" id="aba-promo" hidden></div></div>
<main class="wrap" id="main"></main>
<nav class="btabs" id="btabs" role="tablist"></nav>
<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.120.0"></script>
<script src="i18n.js?v={v}"></script>
<script src="config.js?v={v}"></script>
<script>
// Portal sign-in: only teachers and admins may open the desk.
window.DESK_READY = getMe().then(function (me) {{
  if (!me) {{ location.replace("index.html?next=" + encodeURIComponent(location.pathname + location.hash)); return null; }}
  if (!isStaff(me.profile)) {{ location.replace("dashboard.html"); return null; }}
  fillUser(me.profile, me.user);
  document.getElementById("nav").innerHTML = navHtml("ab_title", me.profile);
  hydrateIcons();
  return me;
}});
</script>
<script>window.ABD_TX={json.dumps(TX, ensure_ascii=False)};window.ABD_HEADS={json.dumps(heads, ensure_ascii=False)};window.DESK_QUICK={json.dumps(QUICK, ensure_ascii=False)};</script>
<script>{_r("abs/absdesk.js")}</script>
</body>
</html>
"""


REDIRECT = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Kelmew arzaları — Kegeyli QM</title>
<meta name="robots" content="noindex, nofollow">
<script>location.replace("/portal/absence-desk.html" + location.hash);</script>
<meta http-equiv="refresh" content="0; url=/portal/absence-desk.html">
</head><body><p><a href="/portal/absence-desk.html">Kelmew arzaları → Portal</a></p></body></html>
"""


def build(root):
    try:
        import heads as HD
        heads = {c: HD.name(c, "kaa") for c, _ in HD.HEADS}
    except Exception:
        heads = {}
    open(os.path.join(root, "portal", "absence-desk.html"), "w", encoding="utf-8").write(page(heads))
    d = os.path.join(root, SUB)   # old address: bookmarks and links in old Telegram messages keep working
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(REDIRECT)
