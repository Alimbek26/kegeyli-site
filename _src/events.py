# "Events" (events/), 4 languages: sign up for meetings, seminars and open days.
# Events are created by staff in the portal (Admin → Events) and stored in Supabase (portal/sql/08-events.sql).
# This page reads them live, so a new event appears here at once — no rebuild needed.
#   events/                 list of upcoming and past events
#   events/#e/<slug>        one event: details, seats, sign-up form, questions with votes
#   events/#t/<CODE>        a ticket (QR code, add to calendar, join link, cancel)
import json, os

SUB = "events/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Ilajlar hám ushırasıwlar", "Events", "Tadbirlar va uchrashuvlar", "Мероприятия и встречи")
DESC = L("Mekteptegi ushırasıwlar, seminarlar hám ashıq esik kúnlerine onlayn jazılıń: orın sanı, bilet hám spikerge sorawlar.",
         "Sign up online for school meetings, seminars and open days: see seats left, get a ticket and send questions to the speaker.",
         "Maktabdagi uchrashuvlar, seminarlar va ochiq eshiklar kunlariga onlayn yoziling: joylar soni, chipta va spikerga savollar.",
         "Онлайн-запись на встречи, семинары и дни открытых дверей школы: свободные места, билет и вопросы спикеру.")

T = {
 "lead": L("Mekteptegi ushırasıwlarǵa bir minutta jazılıń. Bilet hám QR-kod birden payda boladı, al spikerge sorawlarıńızdı aldınnan jibere alasız.",
           "Sign up for school events in a minute. You get a ticket with a QR code at once and can send your questions to the speaker in advance.",
           "Maktabdagi tadbirlarga bir daqiqada yoziling. Chipta va QR-kod darhol paydo bo‘ladi, spikerga savollaringizni oldindan yuborishingiz mumkin.",
           "Записывайтесь на мероприятия школы за минуту. Билет с QR-кодом появится сразу, а вопросы спикеру можно отправить заранее."),
 "upcoming": L("Aldaǵı ilajlar", "Upcoming", "Kelgusi tadbirlar", "Предстоящие"),
 "past": L("Ótken ilajlar", "Past", "O‘tgan tadbirlar", "Прошедшие"),
 "mine": L("Meniń biletlerim", "My tickets", "Mening chiptalarim", "Мои билеты"),
 "none_up": L("Házirshe aldaǵı ilaj joq. Tez arada jańaları qosıladı!", "No upcoming events right now. New ones are coming soon!", "Hozircha kelgusi tadbir yo‘q. Tez orada yangilari qo‘shiladi!", "Пока нет предстоящих мероприятий. Скоро появятся новые!"),
 "none_past": L("Ótken ilajlar joq.", "No past events.", "O‘tgan tadbirlar yo‘q.", "Прошедших мероприятий нет."),
 "none_mine": L("Bul qurılmada bilet joq. Kodıńız bolsa, tómende jazıń.", "No tickets on this device. If you have a code, enter it below.", "Bu qurilmada chipta yo‘q. Kodingiz bo‘lsa, quyida yozing.", "На этом устройстве нет билетов. Если у вас есть код, введите его ниже."),
 "loading": L("Júklenbekte…", "Loading…", "Yuklanmoqda…", "Загрузка…"),
 "offline": L("Ilajlardı júklew múmkin bolmadı. Internetti tekserip, betti jańalań.", "Could not load events. Check your connection and refresh the page.", "Tadbirlarni yuklab bo‘lmadi. Internetni tekshirib, sahifani yangilang.", "Не удалось загрузить мероприятия. Проверьте интернет и обновите страницу."),
 "tba": L("Sánesi anıqlanbaqta", "Date to be announced", "Sanasi aniqlanmoqda", "Дата уточняется"),
 "tba_s": L("Sáne", "Date", "Sana", "Дата"),
 "tba_s2": L("kútilmekte", "TBA", "kutilmoqda", "уточн."),
 "online": L("Onlayn", "Online", "Onlayn", "Онлайн"),
 "speaker": L("Spiker", "Speaker", "Spiker", "Спикер"),
 "organizer": L("Shólkemlestiriwshi", "Organizer", "Tashkilotchi", "Организатор"),
 "profile": L("Profilin ashıw", "Open profile", "Profilini ochish", "Открыть профиль"),
 "when": L("Qashan", "When", "Qachon", "Когда"),
 "where": L("Qayerde", "Where", "Qayerda", "Где"),
 "for": L("Kimler ushın", "Who it is for", "Kimlar uchun", "Для кого"),
 "a_students": L("Oqıwshılar", "Students", "O‘quvchilar", "Ученики"),
 "a_parents": L("Ata-analar", "Parents", "Ota-onalar", "Родители"),
 "a_teachers": L("Muǵallimler", "Teachers", "O‘qituvchilar", "Учителя"),
 "a_guests": L("Miymanlar", "Guests", "Mehmonlar", "Гости"),
 "st_open": L("Jazılıw ashıq", "Registration open", "Ro‘yxat ochiq", "Запись открыта"),
 "st_closed": L("Jazılıw jabıq", "Registration closed", "Ro‘yxat yopiq", "Запись закрыта"),
 "st_cancelled": L("Biykar etildi", "Cancelled", "Bekor qilindi", "Отменено"),
 "st_full": L("Orın qalmadı", "Full", "Joy qolmadi", "Мест нет"),
 "st_wait": L("Kútiw dizimi", "Waiting list", "Kutish ro‘yxati", "Лист ожидания"),
 "st_past": L("Bolıp ótti", "Took place", "Bo‘lib o‘tdi", "Состоялось"),
 "seats": L("{n} orın qaldı", "{n} seats left", "{n} ta joy qoldi", "Осталось мест: {n}"),
 "seats_of": L("{g} / {c} jazıldı", "{g} of {c} signed up", "{g} / {c} yozildi", "Записалось {g} из {c}"),
 "going_n": L("{g} adam jazıldı", "{g} people signed up", "{g} kishi yozildi", "Записалось: {g}"),
 "q_n": L("{n} soraw", "{n} questions", "{n} ta savol", "Вопросов: {n}"),
 "deadline": L("Jazılıw {d} jabıladı", "Registration closes {d}", "Ro‘yxat {d} yopiladi", "Запись закроется {d}"),
 "in_d": L("{n} kúnnen keyin", "in {n} days", "{n} kundan keyin", "через {n} дн."),
 "in_h": L("{n} saattan keyin", "in {n} hours", "{n} soatdan keyin", "через {n} ч."),
 "today": L("búgin", "today", "bugun", "сегодня"), "tomorrow": L("erteń", "tomorrow", "ertaga", "завтра"),
 "starts_in": L("Baslanıwına", "Starts in", "Boshlanishiga", "До начала"),
 "d": L("kún", "days", "kun", "дн."), "h": L("saat", "hours", "soat", "ч."), "m": L("min", "min", "daq", "мин"),
 "live": L("Házir bolıp atır", "Happening now", "Hozir bo‘lmoqda", "Идёт сейчас"),
 "more": L("Tolıǵıraq hám jazılıw", "Details & sign up", "Batafsil va yozilish", "Подробнее и запись"),
 "more_past": L("Tolıǵıraq", "Details", "Batafsil", "Подробнее"),
 "back": L("Barlıq ilajlar", "All events", "Barcha tadbirlar", "Все мероприятия"),
 "notfound": L("Bul ilaj tabılmadı. Ol óshirilgen yamasa siltemede qátelik bar.", "This event was not found. It may have been removed, or the link is wrong.", "Bu tadbir topilmadi. U o‘chirilgan yoki havolada xato bor.", "Мероприятие не найдено. Возможно, оно удалено или ссылка неверна."),
 "about": L("Ilaj haqqında", "About the event", "Tadbir haqida", "О мероприятии"),
 # form
 "reg_h": L("Jazılıw", "Sign up", "Yozilish", "Записаться"),
 "reg_wait_h": L("Kútiw dizimine jazılıw", "Join the waiting list", "Kutish ro‘yxatiga yozilish", "Записаться в лист ожидания"),
 "reg_wait_p": L("Barlıq orınlar bánt. Kimdur bas tartsa, siz avtomat túrde ótesiz — biletińizde kóresiz.", "All seats are taken. If someone cancels, you move up automatically — you will see it on your ticket.", "Barcha joylar band. Kimdir voz kechsa, siz avtomatik o‘tasiz — chiptangizda ko‘rasiz.", "Все места заняты. Если кто-то откажется, вы автоматически пройдёте — это будет видно в билете."),
 "i_am": L("Men", "I am", "Men", "Я"),
 "r_student": L("Oqıwshı", "Student", "O‘quvchi", "Ученик"), "r_parent": L("Ata-ana", "Parent", "Ota-ona", "Родитель"),
 "r_teacher": L("Muǵallim", "Teacher", "O‘qituvchi", "Учитель"), "r_guest": L("Miyman", "Guest", "Mehmon", "Гость"),
 "name": L("Familiya hám atıńız", "Full name", "Familiya va ismingiz", "Фамилия и имя"),
 "name_ph": L("Mısalı: Ájiniyazov Ayban", "e.g. Ayban Ajiniyazov", "Masalan: Ajiniyazov Ayban", "Например: Ажиниязов Айбан"),
 "cls": L("Klass", "Class", "Sinf", "Класс"), "pick": L("Tańlań…", "Choose…", "Tanlang…", "Выберите…"),
 "phone": L("Telefon (eske salıw ushın, májbúriy emes)", "Phone (for a reminder, optional)", "Telefon (eslatma uchun, ixtiyoriy)", "Телефон (для напоминания, необязательно)"),
 "q": L("Spikerge sorawıńız (májbúriy emes)", "Your question for the speaker (optional)", "Spikerga savolingiz (ixtiyoriy)", "Ваш вопрос спикеру (необязательно)"),
 "q_ph": L("Neni bilgińiz keledi?", "What would you like to know?", "Nimani bilmoqchisiz?", "Что вы хотели бы узнать?"),
 "q_pub": L("Soraw atıńızsız, tek klassıńız benen kórsetiledi.", "Your question is shown without your name — only your class.", "Savol ismingizsiz, faqat sinfingiz bilan ko‘rsatiladi.", "Вопрос показывается без имени — только с классом."),
 "agree": L("Atım hám klassım tek mektep xızmetkerlerine kórinedi — razıman.", "I agree that the school staff will see my name and class.", "Ismim va sinfim faqat maktab xodimlariga ko‘rinadi — roziman.", "Согласен(на), что моё имя и класс увидят только сотрудники школы."),
 "send": L("Jazılıw", "Sign up", "Yozilish", "Записаться"), "send_wait": L("Kútiw dizimine qosılıw", "Join waiting list", "Kutish ro‘yxatiga qo‘shilish", "В лист ожидания"),
 "sending": L("Jiberilmekte…", "Sending…", "Yuborilmoqda…", "Отправка…"),
 "e_name": L("Familiya hám atıńızdı tolıq jazıń.", "Please enter your full name.", "Familiya va ismingizni to‘liq yozing.", "Введите фамилию и имя полностью."),
 "e_class": L("Klassıńızdı tańlań.", "Please choose your class.", "Sinfingizni tanlang.", "Выберите класс."),
 "e_agree": L("Razılıq belgisin qoyıń.", "Please tick the consent box.", "Rozilik belgisini qo‘ying.", "Отметьте согласие."),
 "e_duplicate": L("Siz bul ilajǵa áldeqashan jazılǵansız. Biletińizdi «Meniń biletlerim» bóliminen tabıń.", "You are already signed up for this event. Find your ticket under “My tickets”.", "Siz bu tadbirga allaqachon yozilgansiz. Chiptangizni «Mening chiptalarim» bo‘limidan toping.", "Вы уже записаны на это мероприятие. Билет — в разделе «Мои билеты»."),
 "e_full": L("Keshiriń, orınlar tawsıldı.", "Sorry, all seats are taken.", "Kechirasiz, joylar tugadi.", "Извините, мест больше нет."),
 "e_closed": L("Jazılıw jabıldı.", "Registration is closed.", "Ro‘yxat yopildi.", "Запись закрыта."),
 "e_busy": L("Házir júdá kóp adam jazılıp atır. Bir minuttan keyin qaytadan urınıń.", "Many people are signing up right now. Please try again in a minute.", "Hozir juda ko‘p odam yozilmoqda. Bir daqiqadan keyin qayta urinib ko‘ring.", "Сейчас записывается много людей. Попробуйте через минуту."),
 "e_grade": L("Bul ilaj tek {g}-klass oqıwshıları ushın.", "This event is only for students in grades {g}.", "Bu tadbir faqat {g}-sinf o‘quvchilari uchun.", "Это мероприятие только для учеников {g} классов."),
 "grades": L("{g}-klasslar", "Grades {g}", "{g}-sinflar", "{g} классы"),
 "e_gen": L("Jiberilmedi. Internetti tekserip, qaytadan urınıń.", "Could not send. Check your connection and try again.", "Yuborilmadi. Internetni tekshirib, qayta urinib ko‘ring.", "Не отправилось. Проверьте интернет и попробуйте снова."),
 "already": L("Siz jazılǵansız", "You are signed up", "Siz yozilgansiz", "Вы записаны"),
 "open_ticket": L("Biletti ashıw", "Open ticket", "Chiptani ochish", "Открыть билет"),
 "closed_p": L("Bul ilajǵa jazılıw jabıq.", "Registration for this event is closed.", "Bu tadbirga ro‘yxat yopiq.", "Запись на это мероприятие закрыта."),
 # ticket
 "ticket": L("Bilet", "Ticket", "Chipta", "Билет"),
 "t_ok": L("Siz jazıldıńız!", "You’re in!", "Siz yozildingiz!", "Вы записаны!"),
 "t_wait": L("Siz kútiw dizimindesiz: {n}-orın", "You are on the waiting list: #{n}", "Siz kutish ro‘yxatidasiz: {n}-o‘rin", "Вы в листе ожидания: №{n}"),
 "t_cancelled": L("Bul bilet biykar etilgen", "This ticket was cancelled", "Bu chipta bekor qilingan", "Этот билет отменён"),
 "t_in": L("Kirdi ✓", "Checked in ✓", "Kirdi ✓", "Отмечен ✓"),
 "t_keep": L("Bul betti saqlap qoyıń yamasa skrinshot alıń. Kirgende QR-kodtı yamasa kodtı kórsetiń.", "Save this page or take a screenshot. Show the QR code or the code at the entrance.", "Bu sahifani saqlang yoki skrinshot oling. Kirishda QR-kod yoki kodni ko‘rsating.", "Сохраните страницу или сделайте скриншот. На входе покажите QR-код или код."),
 "code": L("Kod", "Code", "Kod", "Код"),
 "who": L("Qatnasıwshı", "Attendee", "Ishtirokchi", "Участник"),
 "cal": L("Kalendarǵa qosıw", "Add to calendar", "Kalendarga qo‘shish", "Добавить в календарь"),
 "gcal": L("Google kalendar", "Google Calendar", "Google kalendar", "Google Календарь"),
 "join": L("Onlayn qosılıw", "Join online", "Onlayn qo‘shilish", "Подключиться онлайн"),
 "join_later": L("Qosılıw siltemesi usı biletke ilaj aldınan qosıladı.", "The join link will appear on this ticket before the event.", "Qo‘shilish havolasi tadbirdan oldin shu chiptaga qo‘shiladi.", "Ссылка для подключения появится в билете перед мероприятием."),
 "copy": L("Siltemeni kóshiriw", "Copy link", "Havolani nusxalash", "Копировать ссылку"),
 "copied": L("Kóshirildi ✓", "Copied ✓", "Nusxalandi ✓", "Скопировано ✓"),
 "share": L("Bólisiw", "Share", "Ulashish", "Поделиться"),
 "print": L("Basıp shıǵarıw", "Print", "Chop etish", "Печать"),
 "cancel": L("Qatnasa almayman", "I can’t come", "Qatnasha olmayman", "Не смогу прийти"),
 "cancel_q": L("Orınıńızdı biykar etesiz be? Ol kútiw dizimindegi adamǵa beriledi.", "Cancel your place? It will go to the next person on the waiting list.", "O‘rningizni bekor qilasizmi? U kutish ro‘yxatidagi odamga beriladi.", "Отменить запись? Место перейдёт следующему в листе ожидания."),
 "cancel_ok": L("Orın biykar etildi. Raxmet, basqalarǵa orın boldı!", "Your place was cancelled. Thank you for freeing it up!", "O‘rin bekor qilindi. Rahmat, boshqalarga joy bo‘ldi!", "Запись отменена. Спасибо, что освободили место!"),
 "find": L("Kod boyınsha biletti tabıw", "Find a ticket by code", "Kod bo‘yicha chiptani topish", "Найти билет по коду"),
 "find_btn": L("Tabıw", "Find", "Topish", "Найти"),
 "t_nf": L("Bunday kod tabılmadı.", "No ticket with this code.", "Bunday kod topilmadi.", "Билет с таким кодом не найден."),
 "to_event": L("Ilaj beti", "Event page", "Tadbir sahifasi", "Страница мероприятия"),
 # questions
 "qs_h": L("Spikerge sorawlar", "Questions for the speaker", "Spikerga savollar", "Вопросы спикеру"),
 "qs_p": L("Sizge de qızıq bolǵan sorawǵa ▲ basıń — eń kóp dawıs alǵan sorawlar birinshi beriledi.", "Tap ▲ on questions you want answered too — the most voted ones are asked first.", "Sizni ham qiziqtirgan savolga ▲ bosing — eng ko‘p ovoz olganlari birinchi beriladi.", "Нажмите ▲ на вопросах, которые интересны и вам, — самые популярные зададут первыми."),
 "qs_none": L("Ázirshe soraw joq. Birinshi bolıp soraw beriń!", "No questions yet. Be the first to ask!", "Hozircha savol yo‘q. Birinchi bo‘lib savol bering!", "Вопросов пока нет. Задайте первый!"),
 "qs_ask": L("Soraw beriw", "Ask a question", "Savol berish", "Задать вопрос"),
 "qs_send": L("Jiberiw", "Send", "Yuborish", "Отправить"),
 "qs_ok": L("Sorawıńız qosıldı!", "Your question was added!", "Savolingiz qo‘shildi!", "Вопрос добавлен!"),
 "qs_dup": L("Bunday soraw bar — oǵan ▲ dawıs beriń.", "This question already exists — vote for it with ▲.", "Bunday savol bor — unga ▲ ovoz bering.", "Такой вопрос уже есть — проголосуйте за него ▲."),
 "qs_links": L("Sorawda siltemeler bolmawı kerek.", "Please remove links from your question.", "Savolda havolalar bo‘lmasligi kerak.", "Уберите ссылки из вопроса."),
 "answered": L("Juwap berildi", "Answered", "Javob berildi", "Отвечен"),
 "lbl_parent": L("Ata-ana", "Parent", "Ota-ona", "Родитель"), "lbl_teacher": L("Muǵallim", "Teacher", "O‘qituvchi", "Учитель"), "lbl_guest": L("Miyman", "Guest", "Mehmon", "Гость"),
 "anon": L("Atı kórsetilmeydi", "Anonymous", "Anonim", "Аноним"),
 "how_h": L("Qalay isleydi", "How it works", "Qanday ishlaydi", "Как это работает"),
 "how1": L("Ilajdı tańlań hám jazılıń", "Choose an event and sign up", "Tadbirni tanlang va yoziling", "Выберите мероприятие и запишитесь"),
 "how2": L("QR-kodlı biletińizdi alıń", "Get your ticket with a QR code", "QR-kodli chiptangizni oling", "Получите билет с QR-кодом"),
 "how3": L("Sorawlarıńızdı aldınnan jiberiń", "Send your questions in advance", "Savollaringizni oldindan yuboring", "Отправьте вопросы заранее"),
 "privacy": L("Atıńız, klassıńız hám telefonıńız tek mektep xızmetkerlerine kórinedi.", "Your name, class and phone are seen only by school staff.", "Ismingiz, sinfingiz va telefoningiz faqat maktab xodimlariga ko‘rinadi.", "Ваше имя, класс и телефон видят только сотрудники школы."),
}

MONTHS = (("yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"),
          ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"),
          ("yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"),
          ("января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"))
WDAYS = (("Ekshembi", "Dúyshembi", "Siyshembi", "Sárshembi", "Piyshembi", "Juma", "Shembi"),
         ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"),
         ("Yakshanba", "Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba"),
         ("Воскресенье", "Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"))

_I = lambda p, s=18: f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
IC = {
 "cal": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 "pin": '<path d="M21 10c0 7-9 13-9 13S3 17 3 10a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
 "wifi": '<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>',
 "mic": '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v5"/>',
 "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.870M16 3.130a4 4 0 0 1 0 7.750"/>',
 "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
 "ticket": '<path d="M3 8a2 2 0 0 0 2-2h14a2 2 0 0 0 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 0-2 2H5a2 2 0 0 0-2-2v-2a2 2 0 0 0 0-4z"/><path d="M13 6v2M13 11v2M13 16v2"/>',
 "chat": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
 "up": '<path d="m6 15 6-6 6 6"/>',
 "check": '<path d="M20 6 9 17l-5-5"/>',
 "link": '<path d="M10 14a4 4 0 0 0 5.700 0l3-3a4 4 0 0 0-5.700-5.700l-1 1"/><path d="M14 10a4 4 0 0 0-5.700 0l-3 3a4 4 0 0 0 5.700 5.700l1-1"/>',
 "print": '<path d="M6 9V2h12v7"/><rect x="2" y="9" width="20" height="9" rx="2"/><path d="M6 14h12v8H6z"/>',
 "x": '<path d="M18 6 6 18M6 6l12 12"/>',
 "back": '<path d="M19 12H5M12 19l-7-7 7-7"/>',
 "share": '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.600 13.500 6.800 4M15.400 6.500l-6.800 4"/>',
 "play": '<path d="M5 3l14 9-14 9z"/>',
 "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.300-4.300"/>',
}


def body(i, lang, classes, sb_url, sb_key):
    tx = {k: v[i] for k, v in T.items()}
    data = {"t": tx, "lang": lang, "months": MONTHS[i], "wd": WDAYS[i], "classes": classes, "sb": [sb_url, sb_key],
            "ic": {k: _I(v) for k, v in IC.items()}, "site": "https://kegeyliqm.uz/" + ("", "en/", "uz/", "ru/")[i] + SUB, "root": "https://kegeyliqm.uz/" + ("", "en/", "uz/", "ru/")[i]}
    qr = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "certs", "qr.js"), encoding="utf-8").read()
    how = "".join(f'<li><span>{n}</span>{tx["how" + str(n)]}</li>' for n in (1, 2, 3))
    return (f'<div class="ev-top"><p class="lead2">{tx["lead"]}</p><ol class="ev-how" aria-label="{tx["how_h"]}">{how}</ol></div>'
            f'<div id="ev" class="ev-app" aria-live="polite"><div class="ev-skel"><div></div><div></div><div></div></div><noscript><p>{tx["offline"]}</p></noscript></div>'
            f'<script>{qr}</script><script>var EVD={json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script><script>{JS}</script>')


JS = r"""
(function(){
var D=EVD,T=D.t,R=document.getElementById('ev'),U=D.sb[0]+'/rest/v1/rpc/',K=D.sb[1],
H={'Content-Type':'application/json',apikey:K,Authorization:'Bearer '+K},EV=null,TAB='up',TZ=5*3600e3;
function rpc(n,b){return fetch(U+n,{method:'POST',headers:H,body:JSON.stringify(b||{})}).then(function(r){return r.text().then(function(t){var j=null;try{j=t?JSON.parse(t):null}catch(_){}if(!r.ok){var e=new Error((j&&j.message)||t||'err');throw e}return j})})}
function e(x){return String(x==null?'':x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function f(s,o){var r=String(s).replace(/\{(\w+)\}/g,function(_,k){return o[k]});if(D.lang==='en'&&(o.n===1||o.g===1))r=r.replace(/\b1 seats\b/,'1 seat').replace(/\b1 days\b/,'1 day').replace(/\b1 hours\b/,'1 hour').replace(/\b1 questions\b/,'1 question').replace(/\b1 people\b/,'1 person');return r}
function ic(k){return D.ic[k]||''}
function tr(o){if(!o)return'';if(typeof o==='string')return o;return o[D.lang]||o.kaa||o.en||o.uz||o.ru||''}
function lk(u,t){var own=/^https:\/\/kegeyliqm\.uz(\/|$)/.test(u);return'<a href="'+u+'"'+(own?'':' target="_blank" rel="noopener"')+'>'+t+'</a>'}
function links(h){return h.replace(/\[([^\]]+)\]\((https:\/\/[^\s)<]+)\)/g,function(_,t,u){return lk(u,t)}).replace(/(^|[\s(])(https:\/\/[^\s<)]+)/g,function(_,a,u){return a+lk(u,u.replace(/^https:\/\//,'').replace(/\/$/,''))})}
function purl(u){return!u?'':/^https:\/\//.test(u)?u:D.root+u}
function who(n,u){if(!u)return e(n);var x=purl(u),own=x.indexOf('https://kegeyliqm.uz/')===0;return'<a class="ev-who" href="'+e(x)+'"'+(own?'':' target="_blank" rel="noopener"')+' title="'+e(T.profile)+'">'+e(n)+' <span aria-hidden="true">→</span></a>'}
function paras(s){return String(s||'').split(/\n{2,}/).filter(Boolean).map(function(p){return'<p>'+links(e(p)).replace(/\n/g,'<br>')+'</p>'}).join('')}
function loc(ts){var d=new Date(new Date(ts).getTime()+TZ);return{y:d.getUTCFullYear(),m:d.getUTCMonth(),d:d.getUTCDate(),w:d.getUTCDay(),h:d.getUTCHours(),i:d.getUTCMinutes()}}
function hm(x){return(x.h<10?'0':'')+x.h+':'+(x.i<10?'0':'')+x.i}
function dlong(ts){var x=loc(ts);return D.lang==='en'?D.wd[x.w]+', '+x.d+' '+D.months[x.m]+' '+x.y:(D.lang==='ru'?D.wd[x.w]+', '+x.d+' '+D.months[x.m]:D.wd[x.w]+', '+x.d+'-'+D.months[x.m])}
function when(ev){if(!ev.starts_at)return tr(ev.date_note)||T.tba;var s=dlong(ev.starts_at)+' · '+hm(loc(ev.starts_at));if(ev.ends_at)s+='–'+hm(loc(ev.ends_at));return s}
function rel(ts){var ms=new Date(ts)-Date.now(),dd=Math.floor(ms/864e5);if(ms<0)return'';var a=loc(ts),b=loc(Date.now());
 if(a.y===b.y&&a.m===b.m&&a.d===b.d)return T.today+' '+hm(a);var t=loc(Date.now()+864e5);if(a.y===t.y&&a.m===t.m&&a.d===t.d)return T.tomorrow+' '+hm(a);
 return dd>=1?f(T.in_d,{n:dd}):f(T.in_h,{n:Math.max(1,Math.round(ms/36e5))})}
function isPast(ev){var t=ev.ends_at||ev.starts_at;if(!t)return false;return new Date(t).getTime()+(ev.ends_at?0:2*36e5)<Date.now()}
function isLive(ev){if(!ev.starts_at)return false;var s=new Date(ev.starts_at).getTime(),en=ev.ends_at?new Date(ev.ends_at).getTime():s+2*36e5,n=Date.now();return n>=s&&n<=en}
function full(ev){return ev.capacity!=null&&ev.going>=ev.capacity}
function status(ev){if(ev.status==='cancelled')return['cancelled',T.st_cancelled];if(isPast(ev))return['past',T.st_past];if(isLive(ev))return['live',T.live];
 if(ev.status!=='open')return['closed',T.st_closed];if(full(ev))return ev.waitlist?['wait',T.st_wait]:['full',T.st_full];return['open',T.st_open]}
function canReg(ev){var s=status(ev)[0];return s==='open'||s==='wait'}
function gr(ev){var g=ev.grades;if(!g||!g.length)return'';var a=g.slice().sort(function(x,y){return x-y}),c=true;for(var k=1;k<a.length;k++)if(a[k]!==a[k-1]+1)c=false;return c&&a.length>2?a[0]+'–'+a[a.length-1]:a.join(', ')}
function arrive(o){var t=tr(o);return t?'<p class="ev-arr">'+ic('clock')+'<b>'+e(t)+'</b></p>':''}
function aud(ev){return(ev.audience||[]).map(function(a){return'<span class="ev-aud ev-a-'+a+'">'+e(a==='students'&&gr(ev)?T.a_students+' · '+f(T.grades,{g:gr(ev)}):T['a_'+a])+'</span>'}).join('')}
function seatsBar(ev,big){if(ev.capacity==null)return ev.going?'<p class="ev-cnt">'+ic('users')+' '+f(T.going_n,{g:ev.going})+'</p>':'';
 var p=Math.min(100,Math.round(ev.going*100/ev.capacity)),left=Math.max(0,ev.capacity-ev.going),hot=p>=80?' hot':'';
 return '<div class="ev-seats'+hot+(big?' big':'')+'"><div class="ev-sbar"><i style="width:'+p+'%"></i></div><div class="ev-srow"><b>'+(left?f(T.seats,{n:left}):T.st_full)+'</b><span>'+f(T.seats_of,{g:ev.going,c:ev.capacity})+'</span></div></div>'}
function dateTile(ev){if(!ev.starts_at)return'<div class="ev-dt tba"><b>?</b><span>'+e(T.tba_s2)+'</span></div>';var x=loc(ev.starts_at);
 return '<div class="ev-dt"><span>'+e(D.months[x.m].slice(0,3))+'</span><b>'+x.d+'</b><span>'+hm(x)+'</span></div>'}
function store(){try{return JSON.parse(localStorage.getItem('kq-tickets')||'{}')}catch(_){return{}}}
function save(slug,code){try{var s=store();s[slug]=code;localStorage.setItem('kq-tickets',JSON.stringify(s))}catch(_){}}
function forget(slug){try{var s=store();delete s[slug];localStorage.setItem('kq-tickets',JSON.stringify(s))}catch(_){}}
function voter(){try{var v=localStorage.getItem('kq-vid');if(!v){v=Math.random().toString(36).slice(2)+Date.now().toString(36);localStorage.setItem('kq-vid',v)}return v}catch(_){return'anon-'+Math.random().toString(36).slice(2)}}
function voted(id,set){try{var s=JSON.parse(localStorage.getItem('kq-votes')||'{}');if(set!==undefined){if(set)s[id]=1;else delete s[id];localStorage.setItem('kq-votes',JSON.stringify(s))}return!!s[id]}catch(_){return false}}
function go(h){if(location.hash!==h)location.hash=h;else route()}
function top(){var y=R.getBoundingClientRect().top+scrollY-90;if(scrollY>y)scrollTo({top:y,behavior:'smooth'})}

/* ---------- list ---------- */
function card(ev){var st=status(ev),mine=store()[ev.slug],past=st[0]==='past';
 var cd=ev.reg_deadline&&canReg(ev)?'<span class="ev-dl">'+ic('clock')+' '+e(f(T.deadline,{d:rel(ev.reg_deadline)}))+'</span>':'';
 return '<article class="ev-card st-'+st[0]+'" style="--ec:'+e(ev.color)+'">'+(ev.cover?'<div class="ev-cov"><img src="'+e(ROOT+'photos/'+ev.cover)+'" alt="" loading="lazy"></div>':'')+
 '<div class="ev-cb">'+dateTile(ev)+'<div class="ev-cm"><div class="ev-chips"><span class="ev-st">'+e(st[1])+'</span>'+(ev.online?'<span class="ev-on">'+ic('wifi')+' '+e(T.online)+'</span>':'')+(mine?'<span class="ev-mine">'+ic('ticket')+' '+e(T.already)+'</span>':'')+'</div>'+
 '<h3><a href="#e/'+e(ev.slug)+'">'+e(tr(ev.title))+'</a></h3>'+(tr(ev.summary)?'<p class="ev-sum">'+e(tr(ev.summary))+'</p>':'')+
 '<ul class="ev-meta"><li>'+ic('cal')+e(when(ev))+'</li>'+(ev.place?'<li>'+ic('pin')+e(ev.place)+'</li>':'')+(ev.speaker?'<li>'+ic('mic')+e(ev.speaker)+'</li>':'')+'</ul>'+
 '<div class="ev-auds">'+aud(ev)+'</div>'+(past?'':seatsBar(ev))+'<div class="ev-cf">'+cd+'<a class="btn '+(canReg(ev)?'p':'s')+' sm" href="#e/'+e(ev.slug)+'">'+e(canReg(ev)?T.more:T.more_past)+' →</a></div></div></div></article>'}
function list(){var up=EV.filter(function(x){return!isPast(x)}),past=EV.filter(isPast).reverse(),my=store(),mine=Object.keys(my);
 up.sort(function(a,b){if(!a.starts_at&&!b.starts_at)return 0;if(!a.starts_at)return-1;if(!b.starts_at)return 1;return new Date(a.starts_at)-new Date(b.starts_at)});
 var tabs=[['up',T.upcoming,up.length],['past',T.past,past.length],['mine',T.mine,mine.length]];
 var h='<div class="ev-tabs" role="tablist">'+tabs.map(function(t){return'<button type="button" role="tab" aria-selected="'+(TAB===t[0])+'" data-tab="'+t[0]+'">'+e(t[1])+(t[2]?' <b>'+t[2]+'</b>':'')+'</button>'}).join('')+'</div>';
 if(TAB==='up')h+=up.length?'<div class="ev-grid">'+up.map(card).join('')+'</div>':'<div class="ev-empty">'+ic('cal')+'<p>'+e(T.none_up)+'</p></div>';
 if(TAB==='past')h+=past.length?'<div class="ev-grid">'+past.map(card).join('')+'</div>':'<div class="ev-empty"><p>'+e(T.none_past)+'</p></div>';
 if(TAB==='mine'){h+=mine.length?'<div class="ev-mylist" id="ev-my"></div>':'<div class="ev-empty">'+ic('ticket')+'<p>'+e(T.none_mine)+'</p></div>'}
 h+=findBox();R.innerHTML=h;
 R.querySelectorAll('[data-tab]').forEach(function(b){b.onclick=function(){TAB=b.dataset.tab;list()}});bindFind();
 if(TAB==='mine'&&mine.length){var box=document.getElementById('ev-my');mine.forEach(function(slug){var ev=EV.find(function(x){return x.slug===slug});
  var a=document.createElement('a');a.className='ev-myt';a.href='#t/'+my[slug];a.style.setProperty('--ec',ev?ev.color:'#0b5f78');
  a.innerHTML=ic('ticket')+'<span><b>'+e(ev?tr(ev.title):slug)+'</b><small>'+e(ev?when(ev):'')+'</small></span><code>'+e(my[slug])+'</code>';box.appendChild(a)})}}
function findBox(){return'<form class="ev-find" id="ev-find"><label for="ev-fc">'+ic('search')+' '+e(T.find)+'</label><div><input id="ev-fc" maxlength="6" autocomplete="off" spellcheck="false" placeholder="ABC123" pattern="[A-Za-z0-9]{6}"><button class="btn s sm" type="submit">'+e(T.find_btn)+'</button></div></form>'}
function bindFind(){var fm=document.getElementById('ev-find');if(!fm)return;fm.onsubmit=function(x){x.preventDefault();var c=fm.querySelector('input').value.trim().toUpperCase();if(c.length===6)go('#t/'+c)}}

/* ---------- one event ---------- */
function detail(slug){var ev=EV.find(function(x){return x.slug===slug});
 if(!ev){R.innerHTML='<div class="ev-empty"><p>'+e(T.notfound)+'</p><a class="btn s" href="#">← '+e(T.back)+'</a></div>';return}
 var st=status(ev),mine=store()[slug],live=isLive(ev),cnt='';
 if(ev.starts_at&&!isPast(ev)&&!live)cnt='<div class="ev-cd" data-to="'+e(ev.starts_at)+'"><small>'+e(T.starts_in)+'</small><div><span><b>–</b>'+e(T.d)+'</span><span><b>–</b>'+e(T.h)+'</span><span><b>–</b>'+e(T.m)+'</span></div></div>';
 var h='<a class="ev-back" href="#">'+ic('back')+' '+e(T.back)+'</a><article class="ev-one st-'+st[0]+'" style="--ec:'+e(ev.color)+'">'+
 '<header class="ev-hero">'+(ev.cover?'<img src="'+e(ROOT+'photos/'+ev.cover)+'" alt="">':'')+'<div class="ev-hi">'+dateTile(ev)+'<div><div class="ev-chips"><span class="ev-st">'+e(st[1])+'</span>'+(ev.online?'<span class="ev-on">'+ic('wifi')+' '+e(T.online)+'</span>':'')+'</div>'+
 '<h2>'+e(tr(ev.title))+'</h2>'+(tr(ev.summary)?'<p>'+e(tr(ev.summary))+'</p>':'')+'</div></div>'+cnt+'</header>'+
 '<div class="ev-cols"><div class="ev-main"><dl class="ev-facts"><div><dt>'+ic('cal')+e(T.when)+'</dt><dd>'+e(when(ev))+(ev.starts_at&&!isPast(ev)?' <small>('+e(rel(ev.starts_at))+')</small>':'')+'</dd></div>'+
 ((ev.place||ev.online)?'<div><dt>'+ic(ev.online?'wifi':'pin')+e(T.where)+'</dt><dd>'+e(ev.place||T.online)+'</dd></div>':'')+(ev.speaker?'<div><dt>'+ic('mic')+e(T.speaker)+'</dt><dd>'+who(ev.speaker,ev.speaker_url)+'</dd></div>':'')+(ev.organizer?'<div><dt>'+ic('users')+e(T.organizer)+'</dt><dd>'+who(ev.organizer,ev.organizer_url)+'</dd></div>':'')+
 '<div><dt>'+ic('users')+e(T['for'])+'</dt><dd class="ev-auds">'+aud(ev)+'</dd></div></dl>'+(isPast(ev)?'':arrive(ev.arrive_by))+
 (tr(ev.body)?'<section class="ev-about"><h3>'+e(T.about)+'</h3>'+paras(tr(ev.body))+'</section>':'')+
 (ev.questions_on&&ev.questions_public?'<section class="ev-qs" id="ev-qs"><div class="ev-qh"><h3>'+ic('chat')+e(T.qs_h)+' <span class="ev-qn" hidden></span></h3><p>'+e(T.qs_p)+'</p></div><div class="ev-ql" id="ev-ql"><div class="ev-skel sm"><div></div><div></div></div></div>'+
 (['open','closed'].indexOf(ev.status)>=0&&!isPast(ev)?'<form class="ev-qf" id="ev-qf"><label for="ev-qi">'+e(T.qs_ask)+'</label><div><textarea id="ev-qi" rows="2" maxlength="500" placeholder="'+e(T.q_ph)+'"></textarea><button class="btn p sm" type="submit">'+e(T.qs_send)+'</button></div><p class="ev-msg" hidden></p></form>':'')+'</section>':'')+
 '</div><aside class="ev-side">'+(isPast(ev)?'':seatsBar(ev,true))+(ev.reg_deadline&&canReg(ev)?'<p class="ev-dl">'+ic('clock')+' '+e(f(T.deadline,{d:rel(ev.reg_deadline)}))+'</p>':'')+
 (mine?'<a class="ev-have" href="#t/'+e(mine)+'">'+ic('ticket')+'<span><b>'+e(T.already)+'</b><small>'+e(T.open_ticket)+' · '+e(mine)+'</small></span></a>':(canReg(ev)?form(ev):'<p class="ev-closedp">'+e(ev.status==='cancelled'?T.st_cancelled:T.closed_p)+'</p>'))+
 '<div class="ev-shr"><button type="button" class="btn s sm" id="ev-share">'+ic('share')+' '+e(T.share)+'</button></div></aside></div></article>';
 R.innerHTML=h;top();bindForm(ev);loadQs(ev);tick();
 var sb=document.getElementById('ev-share');if(sb)sb.onclick=function(){shareUrl(D.site+'#e/'+ev.slug,tr(ev.title),sb)}}
function form(ev){var w=full(ev),roles=['student','parent','teacher','guest'].filter(function(r){return(ev.audience||[]).indexOf(r==='student'?'students':r==='parent'?'parents':r==='teacher'?'teachers':'guests')>=0});if(!roles.length)roles=['student'];
 var cls='<option value="">'+e(T.pick)+'</option>'+D.classes.filter(function(c){return!ev.grades||!ev.grades.length||ev.grades.indexOf(parseInt(c,10))>=0}).map(function(c){return'<option>'+e(c)+'</option>'}).join('');
 return '<form class="ev-form" id="ev-form" novalidate><h3>'+e(w?T.reg_wait_h:T.reg_h)+'</h3>'+(w?'<p class="ev-note">'+e(T.reg_wait_p)+'</p>':'')+
 (roles.length>1?'<fieldset class="ev-roles"><legend>'+e(T.i_am)+'</legend>'+roles.map(function(r,k){return'<label><input type="radio" name="role" value="'+r+'"'+(k?'':' checked')+'><span>'+e(T['r_'+r])+'</span></label>'}).join('')+'</fieldset>':'<input type="hidden" name="role" value="'+roles[0]+'">')+
 '<label class="ev-f"><span>'+e(T.name)+'</span><input name="n" maxlength="80" autocomplete="name" placeholder="'+e(T.name_ph)+'" required></label>'+
 (ev.ask_class?'<label class="ev-f ev-cls"><span>'+e(T.cls)+'</span><select name="c">'+cls+'</select></label>':'')+
 (ev.ask_phone?'<label class="ev-f"><span>'+e(T.phone)+'</span><input name="ph" type="tel" inputmode="tel" maxlength="20" autocomplete="tel" placeholder="+998 __ ___ __ __"></label>':'')+
 (ev.questions_on?'<label class="ev-f"><span>'+e(T.q)+'</span><textarea name="q" rows="3" maxlength="500" placeholder="'+e(T.q_ph)+'"></textarea>'+(ev.questions_public?'<small>'+e(T.q_pub)+'</small>':'')+'</label>':'')+
 '<input name="w" class="ev-hp" tabindex="-1" autocomplete="off" aria-hidden="true"><label class="ev-chk"><input type="checkbox" name="ag"> <span>'+e(T.agree)+'</span></label>'+
 '<button class="btn p ev-go" type="submit">'+ic('ticket')+' '+e(w?T.send_wait:T.send)+'</button><p class="ev-msg bad" role="alert" hidden></p><p class="ev-priv">🔒 '+e(T.privacy)+'</p></form>'}
function bindForm(ev){var fm=document.getElementById('ev-form');if(!fm)return;var msg=fm.querySelector('.ev-msg'),btn=fm.querySelector('.ev-go'),cl=fm.querySelector('.ev-cls');
 try{var p=JSON.parse(localStorage.getItem('kq-ev-me')||'{}');if(p.n)fm.n.value=p.n;if(p.c&&fm.c)fm.c.value=p.c;if(p.r){var rr=fm.querySelector('input[name=role][value="'+p.r+'"]');if(rr)rr.checked=true}}catch(_){}
 function role(){var r=fm.querySelector('input[name=role]:checked')||fm.querySelector('input[name=role]');return r?r.value:'student'}
 function sync(){if(cl)cl.hidden=role()!=='student'}sync();fm.querySelectorAll('input[name=role]').forEach(function(r){r.onchange=sync});
 function bad(t,el){msg.textContent=t;msg.hidden=false;if(el){el.focus();el.classList.add('ev-bad');el.addEventListener('input',function(){el.classList.remove('ev-bad')},{once:true})}}
 fm.onsubmit=function(x){x.preventDefault();msg.hidden=true;if(fm.w.value)return;var n=fm.n.value.trim().replace(/\s+/g,' '),r=role(),c=fm.c&&r==='student'?fm.c.value:'';
  if(n.length<3||n.indexOf(' ')<0)return bad(T.e_name,fm.n);if(ev.ask_class&&r==='student'&&!c)return bad(T.e_class,fm.c);if(!fm.ag.checked)return bad(T.e_agree,fm.ag);
  var label=r==='student'?(c||''):T['lbl_'+r];btn.disabled=true;var old=btn.innerHTML;btn.textContent=T.sending;
  rpc('event_register',{p_slug:ev.slug,p_name:n,p_role:r,p_class:c||null,p_phone:fm.ph?fm.ph.value.trim():null,p_question:fm.q?fm.q.value.trim():'',p_lang:D.lang,p_label:label}).then(function(j){
   try{localStorage.setItem('kq-ev-me',JSON.stringify({n:n,c:c,r:r}))}catch(_){}save(ev.slug,j.code);NEW=j.code;go('#t/'+j.code);load(true)
  }).catch(function(er){var m=String(er.message||'');bad(/grade/.test(m)?f(T.e_grade,{g:gr(ev)}):/duplicate/.test(m)?T.e_duplicate:/full/.test(m)?T.e_full:/closed/.test(m)?T.e_closed:/busy/.test(m)?T.e_busy:/class/.test(m)?T.e_class:/name/.test(m)?T.e_name:T.e_gen)
  }).then(function(){btn.disabled=false;btn.innerHTML=old})}}
function loadQs(ev){var box=document.getElementById('ev-ql');if(!box)return;
 rpc('event_questions_of',{p_slug:ev.slug}).then(function(a){a=a||[];var qn=document.querySelector('.ev-qn');if(qn){qn.textContent=a.length;qn.hidden=!a.length}
  box.innerHTML=a.length?a.map(function(q){var v=voted(q.id);return'<div class="ev-q'+(q.answered?' done':'')+'"><button type="button" class="ev-vote'+(v?' on':'')+'" data-q="'+q.id+'" aria-pressed="'+v+'">'+ic('up')+'<b>'+q.votes+'</b></button><div><p>'+e(q.body)+'</p><small>'+e(q.label||T.anon)+(q.answered?' · <span class="ev-ans">'+ic('check')+e(T.answered)+'</span>':'')+'</small></div></div>'}).join(''):'<p class="ev-qnone">'+e(T.qs_none)+'</p>';
  box.querySelectorAll('.ev-vote').forEach(function(b){b.onclick=function(){if(b.disabled)return;b.disabled=true;var id=+b.dataset.q;
   rpc('event_vote',{p_question:id,p_voter:voter()}).then(function(n){var on=!voted(id);voted(id,on);b.classList.toggle('on',on);b.setAttribute('aria-pressed',on);b.querySelector('b').textContent=n;b.classList.add('pop');setTimeout(function(){b.classList.remove('pop')},300)}).catch(function(){}).then(function(){b.disabled=false})}})
 }).catch(function(){box.innerHTML=''});
 var qf=document.getElementById('ev-qf');if(qf){var qm=qf.querySelector('.ev-msg');qf.onsubmit=function(x){x.preventDefault();var t=qf.querySelector('textarea'),v=t.value.trim();if(v.length<5){t.focus();return}
  if(/(https?:\/\/|www\.|t\.me\/)/i.test(v)){qm.textContent=T.qs_links;qm.className='ev-msg bad';qm.hidden=false;return}
  var me={};try{me=JSON.parse(localStorage.getItem('kq-ev-me')||'{}')}catch(_){}var label=me.r==='student'||!me.r?(me.c||''):T['lbl_'+me.r];
  qf.querySelector('button').disabled=true;rpc('event_ask',{p_slug:ev.slug,p_body:v,p_label:label}).then(function(){t.value='';qm.textContent=T.qs_ok;qm.className='ev-msg ok';qm.hidden=false;loadQs(ev)})
  .catch(function(er){qm.textContent=/busy/.test(er.message)?T.qs_dup:/no_links/.test(er.message)?T.qs_links:T.e_gen;qm.className='ev-msg bad';qm.hidden=false}).then(function(){qf.querySelector('button').disabled=false})}}}

/* ---------- ticket ---------- */
var NEW=null;
function ticket(code){R.innerHTML='<div class="ev-skel"><div></div><div></div></div>';
 rpc('event_ticket',{p_code:code}).then(function(t){if(!t){R.innerHTML='<a class="ev-back" href="#">'+ic('back')+' '+e(T.back)+'</a><div class="ev-empty">'+ic('ticket')+'<p>'+e(T.t_nf)+'</p></div>'+findBox();bindFind();return}
  save(t.slug,t.code);var fresh=NEW===t.code;NEW=null;var ev=EV&&EV.find(function(x){return x.slug===t.slug})||t;
  var stt=t.status==='going'?T.t_ok:t.status==='waitlist'?f(T.t_wait,{n:t.position}):T.t_cancelled,url=D.site+'#t/'+t.code;
  var whoS=t.name+(t.class_name?' · '+t.class_name:t.role!=='student'?' · '+T['r_'+t.role]:'');
  var acts='';if(t.status!=='cancelled'){if(t.online&&t.status==='going')acts+=t.join_url?'<a class="btn p" href="'+e(t.join_url)+'" target="_blank" rel="noopener">'+ic('play')+' '+e(T.join)+'</a>':'<p class="ev-note">'+ic('wifi')+' '+e(T.join_later)+'</p>';
   if(t.starts_at)acts+='<button type="button" class="btn s sm" id="ev-ics">'+ic('cal')+' '+e(T.cal)+'</button><a class="btn s sm" target="_blank" rel="noopener" href="'+e(gcal(t,url))+'">'+e(T.gcal)+'</a>'}
  acts+='<button type="button" class="btn s sm" id="ev-cp">'+ic('link')+' '+e(T.copy)+'</button><button type="button" class="btn s sm" onclick="print()">'+ic('print')+' '+e(T.print)+'</button>';
  R.innerHTML='<a class="ev-back" href="#e/'+e(t.slug)+'">'+ic('back')+' '+e(T.to_event)+'</a>'+(fresh?'<div class="ev-conf" role="status">'+ic('check')+'<b>'+e(stt)+'</b></div>':'')+
  '<div class="ev-tk st-'+e(t.status)+(t.checked_in?' in':'')+'" style="--ec:'+e(t.color||'#0b5f78')+'"><div class="ev-tk-l"><span class="ev-tk-k">'+ic('ticket')+' '+e(T.ticket)+'</span><h2>'+e(tr(t.title))+'</h2>'+
  '<dl><div><dt>'+e(T.when)+'</dt><dd>'+e(when(t))+'</dd></div>'+((t.place||t.online)?'<div><dt>'+e(T.where)+'</dt><dd>'+e(t.place||T.online)+'</dd></div>':'')+'<div><dt>'+e(T.who)+'</dt><dd>'+e(whoS)+'</dd></div></dl>'+
  (t.status==='going'&&!t.checked_in?arrive(t.arrive_by):'')+'<p class="ev-tk-st">'+(t.checked_in?e(T.t_in):e(stt))+'</p></div><div class="ev-tk-r"><div class="ev-qr">'+(t.status!=='cancelled'&&window.QR?QR.svg(url,{ecl:'M',dark:'#13232b',light:'#fff',border:1}):'')+'</div><small>'+e(T.code)+'</small><code>'+e(t.code)+'</code></div></div>'+
  '<p class="ev-keep">'+e(T.t_keep)+'</p><div class="ev-acts">'+acts+'</div>'+(t.status!=='cancelled'&&t.event_status!=='cancelled'?'<p class="ev-cx"><button type="button" class="ev-link" id="ev-cx">'+ic('x')+' '+e(T.cancel)+'</button></p>':'');
  top();var ics=document.getElementById('ev-ics');if(ics)ics.onclick=function(){icsFile(t,url)};
  var cp=document.getElementById('ev-cp');cp.onclick=function(){shareUrl(url,tr(t.title),cp,true)};
  var cx=document.getElementById('ev-cx');if(cx)cx.onclick=function(){if(!confirm(T.cancel_q))return;cx.disabled=true;rpc('event_cancel',{p_code:t.code}).then(function(){forget(t.slug);alert(T.cancel_ok);load(true).then(function(){go('#e/'+t.slug)})}).catch(function(){cx.disabled=false;alert(T.e_gen)})};
 }).catch(function(){R.innerHTML='<div class="ev-empty"><p>'+e(T.offline)+'</p></div>'})}
function z(n){return(n<10?'0':'')+n}
function utc(ts){var d=new Date(ts);return d.getUTCFullYear()+z(d.getUTCMonth()+1)+z(d.getUTCDate())+'T'+z(d.getUTCHours())+z(d.getUTCMinutes())+'00Z'}
function endOf(t){return t.ends_at||new Date(new Date(t.starts_at).getTime()+2*36e5).toISOString()}
function gcal(t,url){return'https://calendar.google.com/calendar/render?action=TEMPLATE&text='+encodeURIComponent(tr(t.title))+'&dates='+utc(t.starts_at)+'/'+utc(endOf(t))+'&details='+encodeURIComponent(url)+'&location='+encodeURIComponent(t.place||T.online)}
function icsFile(t,url){var esc=function(s){return String(s||'').replace(/[\\;,]/g,function(c){return'\\'+c}).replace(/\n/g,'\\n')};
 var s=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//kegeyliqm.uz//events//EN','BEGIN:VEVENT','UID:'+t.code+'@kegeyliqm.uz','DTSTAMP:'+utc(new Date()),'DTSTART:'+utc(t.starts_at),'DTEND:'+utc(endOf(t)),
 'SUMMARY:'+esc(tr(t.title)),'LOCATION:'+esc(t.place||T.online),'DESCRIPTION:'+esc(T.code+': '+t.code+'\n'+url),'URL:'+url,'BEGIN:VALARM','TRIGGER:-PT1H','ACTION:DISPLAY','DESCRIPTION:'+esc(tr(t.title)),'END:VALARM','END:VEVENT','END:VCALENDAR'].join('\r\n');
 var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([s],{type:'text/calendar'}));a.download='kegeyliqm-'+t.slug+'.ics';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500)}
function shareUrl(url,title,b,copyOnly){if(!copyOnly&&navigator.share){navigator.share({title:title,url:url}).catch(function(){});return}
 (navigator.clipboard?navigator.clipboard.writeText(url):Promise.reject()).then(function(){var o=b.innerHTML;b.textContent=T.copied;setTimeout(function(){b.innerHTML=o},1600)}).catch(function(){prompt('',url)})}

/* ---------- countdown ---------- */
var TK=null;function tick(){clearInterval(TK);var c=R.querySelector('.ev-cd');if(!c)return;function u(){var ms=new Date(c.dataset.to)-Date.now();if(ms<=0){clearInterval(TK);c.remove();return}
 var b=c.querySelectorAll('b');b[0].textContent=Math.floor(ms/864e5);b[1].textContent=Math.floor(ms%864e5/36e5);b[2].textContent=Math.floor(ms%36e5/6e4)}u();TK=setInterval(u,30000)}

/* ---------- routing ---------- */
var ROOT=(function(){var s=document.querySelector('link[rel=icon]');var h=s?s.getAttribute('href'):'';return h.replace(/favicon[^/]*$/,'')})();
function route(){clearInterval(TK);var h=decodeURIComponent(location.hash.slice(1)).replace(/\/+$/,'');var m;var tp=document.querySelector('.ev-top');if(tp)tp.hidden=/^(e|t)\//.test(h);
 if((m=h.match(/^t\/([A-Za-z0-9]{6})$/)))return ticket(m[1].toUpperCase());
 if(!EV)return load();if((m=h.match(/^e\/([a-z0-9-]+)$/)))return detail(m[1]);list()}
function load(quiet){return rpc('events_public').then(function(a){EV=a||[];if(!quiet)route()}).catch(function(){if(!quiet&&!/^#t\//.test(location.hash))R.innerHTML='<div class="ev-empty"><p>'+e(T.offline)+'</p></div>'})}
addEventListener('hashchange',route);if(/^#t\//.test(location.hash)){route();load(true)}else load();
})();
"""
