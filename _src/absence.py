# "Report an absence" (absence/), 4 languages.
# Parents tell the class teacher that their child is sick, away for a family reason, will be late / leave early,
# or explain a past absence. The request goes to the register's Apps Script (_src/certs/Absence.gs), the class
# teacher gets a Telegram message and answers on the staff page (absence-desk/). The parent follows the answer
# here with a private link. Doctor's notes stay private (only the class teacher and administrators see them).
import json
from certdesk import supabase   # requests go to the portal database (portal/sql/82-absence.sql)

SUB = "absence/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Sabaqqa kelmewdi xabarlaw", "Report an absence", "Darsga kelmaslikni xabar qilish", "Сообщить об отсутствии")
DESK_NAME = L("Kelmew arzaları", "Absence requests", "Kelmaslik arizalari", "Заявки об отсутствии")
DESC = L("Balańız awırıp qalsa yamasa sabaqqa kele almasa, klass basshısına onlayn xabar beriń — ol dárhal Telegram arqalı aladı.",
         "If your child is sick or cannot come to school, tell the class teacher online — they get it instantly on Telegram.",
         "Farzandingiz kasal bo‘lsa yoki darsga kela olmasa, sinf rahbariga onlayn xabar bering — u darhol Telegram orqali oladi.",
         "Если ребёнок заболел или не может прийти в школу, сообщите классному руководителю онлайн — он сразу получит сообщение в Telegram.")

BOT = "kegeyliqm_absence_bot"   # Telegram bot for parents and class teachers
T = {
 "hero_h": L("Balańız sabaqqa kele almay ma?", "Is your child missing school?", "Farzandingiz darsga kela olmaydimi?", "Ребёнок не может прийти в школу?"),
 "hero_p": L("Klass basshısına 2 minutta xabar beriń. Ol arzanı dárhal Telegram arqalı aladı, al siz juwaptı usı betten kóresiz.",
             "Let the class teacher know in 2 minutes. They get your request instantly on Telegram, and you see the answer on this page.",
             "Sinf rahbariga 2 daqiqada xabar bering. U arizani darhol Telegram orqali oladi, siz esa javobni shu sahifada ko‘rasiz.",
             "Сообщите классному руководителю за 2 минуты. Он сразу получит заявку в Telegram, а ответ вы увидите на этой странице."),
 "s1": L("Formanı toltırıń", "Fill in the form", "Formani to‘ldiring", "Заполните форму"),
 "s2": L("Klass basshısı dárhal aladı", "The class teacher gets it at once", "Sinf rahbari darhol oladi", "Классный руководитель сразу получит"),
 "s3": L("Juwaptı usı jerde kóresiz", "See the answer here", "Javobni shu yerda ko‘rasiz", "Ответ — здесь же"),
 "cls": L("Klass", "Class", "Sinf", "Класс"), "pick": L("Tańlań…", "Choose…", "Tanlang…", "Выберите…"),
 "head": L("Klass basshısı", "Class teacher", "Sinf rahbari", "Классный руководитель"),
 "student": L("Oqıwshı", "Student", "O‘quvchi", "Ученик"),
 "notlisted": L("Dizimde joq — qolda jazaman", "Not in the list — I’ll type the name", "Ro‘yxatda yo‘q — qo‘lda yozaman", "Нет в списке — впишу вручную"),
 "student_ph": L("Familiyası hám atı", "Surname and first name", "Familiyasi va ismi", "Фамилия и имя"),
 "type": L("Ne bolǵanın tańlań", "What happened?", "Nima bo‘ldi?", "Что случилось?"),
 "t_sick": L("Awırıp qaldı", "Sick", "Kasal bo‘lib qoldi", "Заболел(а)"),
 "t_family": L("Shańaraq sebebi", "Family reason", "Oilaviy sabab", "Семейные обстоятельства"),
 "t_late": L("Keshigip keledi", "Will arrive late", "Kechikib keladi", "Опоздает"),
 "t_early": L("Erte ketedi", "Must leave early", "Erta ketadi", "Уйдёт раньше"),
 "t_past": L("Kelmegenin túsindiriw", "Explain a past absence", "Kelmaganini tushuntirish", "Объяснить пропуск"),
 "t_sick_h": L("temperatura, kesellik", "fever, illness", "harorat, kasallik", "температура, болезнь"),
 "t_family_h": L("toy, ázá, sapar", "wedding, funeral, travel", "to‘y, aza, safar", "свадьба, похороны, поездка"),
 "t_late_h": L("shıpaker, hújjet", "doctor, documents", "shifokor, hujjat", "врач, документы"),
 "t_early_h": L("sabaqtan aldın ketiw", "leave before lessons end", "darsdan oldin ketish", "уйти до конца уроков"),
 "t_past_h": L("keshe yamasa aldın", "yesterday or earlier", "kecha yoki oldin", "вчера или раньше"),
 "from": L("Qashannan", "From", "Qachondan", "С"), "to": L("Qashanǵa shekem", "To", "Qachongacha", "По"),
 "day": L("Kúni", "Date", "Kuni", "Дата"), "time_l": L("Saat neshede keledi", "Arrives at", "Soat nechada keladi", "Придёт в"),
 "time_e": L("Saat neshede ketedi", "Leaves at", "Soat nechada ketadi", "Уйдёт в"),
 "days": L("{n} oqıw kúni (ekshembi esapqa alınbaydı)", "{n} school day(s) (Sundays not counted)", "{n} o‘quv kuni (yakshanba hisobga olinmaydi)", "Учебных дней: {n} (воскресенье не считается)"),
 "note": L("Shıpaker anıqlaması (súwret)", "Doctor’s note (photo)", "Shifokor ma’lumotnomasi (rasm)", "Справка от врача (фото)"),
 "note_req": L("3 kún hám onnan kóp awırıwda májbúriy", "required for 3 or more sick days", "3 va undan ko‘p kun kasallikda majburiy", "обязательна при болезни от 3 дней"),
 "note_opt": L("qálewińizshe", "optional", "ixtiyoriy", "необязательно"),
 "note_priv": L("🔒 Súwretti tek klass basshısı hám mektep basshılıǵı kóredi.", "🔒 Only the class teacher and the school administration can see the photo.", "🔒 Rasmni faqat sinf rahbari va maktab rahbariyati ko‘radi.", "🔒 Фото видят только классный руководитель и администрация."),
 "reason": L("Qısqasha túsindiriń", "Short explanation", "Qisqacha tushuntiring", "Коротко объясните"),
 "reason_ph": L("Mısalı: temperaturası bar, úyde shıpaker baqlawında", "For example: has a fever, at home under a doctor’s care", "Masalan: harorati bor, uyda shifokor nazoratida", "Например: температура, дома под наблюдением врача"),
 "you": L("Siz haqqıńızda", "About you", "Siz haqingizda", "О вас"),
 "parent": L("Atıńız", "Your name", "Ismingiz", "Ваше имя"),
 "rel": L("Kim bolasız", "You are the", "Kim bo‘lasiz", "Вы"),
 "r_mother": L("Anası", "Mother", "Onasi", "Мать"), "r_father": L("Ákesi", "Father", "Otasi", "Отец"),
 "r_guardian": L("Qáwenderi", "Guardian", "Vasiysi", "Опекун"), "r_other": L("Basqa", "Other", "Boshqa", "Другое"),
 "phone": L("Telefon nomerińiz", "Your phone number", "Telefon raqamingiz", "Ваш телефон"),
 "phone_h": L("klass basshısı zárúr bolsa qońıraw etedi", "the class teacher may call you", "sinf rahbari zarur bo‘lsa qo‘ng‘iroq qiladi", "классный руководитель может позвонить"),
 "remember": L("Usı telefonda maǵlıwmatlarımdı este saqlap qalıw", "Remember my details on this phone", "Ma’lumotlarimni shu telefonda eslab qolish", "Запомнить мои данные на этом телефоне"),
 "agree": L("Men usı maǵlıwmatlardıń durıs ekenin tastıyıqlayman.", "I confirm that this information is true.", "Ushbu ma’lumotlar to‘g‘ri ekanini tasdiqlayman.", "Подтверждаю, что информация верна."),
 "send": L("Klass basshısına jiberiw", "Send to the class teacher", "Sinf rahbariga yuborish", "Отправить классному руководителю"),
 "sending": L("Jiberilmekte…", "Sending…", "Yuborilmoqda…", "Отправка…"),
 "privacy": L("Maǵlıwmatlarıńızdı tek klass basshısı hám mektep basshılıǵı kóredi. Olar basqa maqsette paydalanılmaydı.",
              "Only the class teacher and the school administration see your information. It is not used for anything else.",
              "Ma’lumotlaringizni faqat sinf rahbari va maktab rahbariyati ko‘radi. Ular boshqa maqsadda ishlatilmaydi.",
              "Вашу информацию видят только классный руководитель и администрация школы. Она не используется для других целей."),
 "urgent": L("Shuǵıl jaǵday bolsa, mektepke qońıraw etiń:", "In an emergency, call the school:", "Shoshilinch holatda maktabga qo‘ng‘iroq qiling:", "В срочных случаях звоните в школу:"),
 # errors
 "e_cls": L("Klassın tańlań", "Choose the class", "Sinfni tanlang", "Выберите класс"),
 "e_student": L("Oqıwshını tańlań yamasa atın jazıń", "Choose the student or type the name", "O‘quvchini tanlang yoki ismini yozing", "Выберите ученика или впишите имя"),
 "e_type": L("Ne bolǵanın tańlań", "Choose what happened", "Nima bo‘lganini tanlang", "Выберите, что случилось"),
 "e_dates": L("Sánelerdi tekseriń (eń kóbi 30 kún)", "Check the dates (30 days at most)", "Sanalarni tekshiring (ko‘pi bilan 30 kun)", "Проверьте даты (не более 30 дней)"),
 "e_time": L("Saattı jazıń", "Enter the time", "Vaqtni kiriting", "Укажите время"),
 "e_reason": L("Sebebin qısqasha jazıń", "Write a short explanation", "Sababini qisqacha yozing", "Коротко опишите причину"),
 "e_note": L("3 hám onnan kóp kún awırıwda shıpaker anıqlamasınıń súwreti kerek", "A photo of the doctor’s note is needed for 3 or more sick days", "3 va undan ko‘p kun kasallikda shifokor ma’lumotnomasi rasmi kerak", "Для болезни от 3 дней нужна фотография справки"),
 "e_parent": L("Atıńızdı jazıń", "Write your name", "Ismingizni yozing", "Укажите имя"),
 "e_phone": L("Telefon nomerin tolıq jazıń", "Enter the full phone number", "Telefon raqamini to‘liq yozing", "Укажите полный номер телефона"),
 "e_agree": L("Maǵlıwmatlardıń durıs ekenin tastıyıqlań", "Please confirm that the information is true", "Ma’lumotlar to‘g‘riligini tasdiqlang", "Подтвердите, что информация верна"),
 "e_limit": L("Búgin bul nomerden kóp arza jiberildi. Mektepke qońıraw etiń.", "Too many requests from this number today. Please call the school.", "Bugun bu raqamdan ko‘p ariza yuborildi. Maktabga qo‘ng‘iroq qiling.", "Сегодня с этого номера слишком много заявок. Позвоните в школу."),
 "e_net": L("Jiberilmedi. Internetti tekserip, qaytadan urınıń.", "Not sent. Check the internet and try again.", "Yuborilmadi. Internetni tekshirib, qayta urinib ko‘ring.", "Не отправлено. Проверьте интернет и попробуйте снова."),
 "e_photo": L("Bul súwret emes", "This is not a picture", "Bu rasm emas", "Это не изображение"),
 # result
 "ok_h": L("Jiberildi ✓", "Sent ✓", "Yuborildi ✓", "Отправлено ✓"),
 "ok_p": L("Klass basshısı arzanı aldı. Juwabın usı siltemeden kóresiz — onı saqlap qoyıń:", "The class teacher has your request. Follow the answer with this link — keep it:", "Sinf rahbari arizani oldi. Javobini shu havoladan ko‘rasiz — uni saqlab qo‘ying:", "Классный руководитель получил заявку. Ответ — по этой ссылке, сохраните её:"),
 "ref": L("Arza nomeri", "Request number", "Ariza raqami", "Номер заявки"),
 "copy": L("Siltemeni kóshiriw", "Copy link", "Havolani nusxalash", "Скопировать ссылку"),
 "copied": L("Kóshirildi ✓", "Copied ✓", "Nusxalandi ✓", "Скопировано ✓"),
 "tg_get": L("📲 Juwaptı Telegram-da alıw", "📲 Get the answer on Telegram", "📲 Javobni Telegramda olish", "📲 Получить ответ в Telegram"),
 "tg_get_p": L("Túymeni basıp, botta «Start»-tı basıń — klass basshısı juwap bergende dárhal xabar keledi.", "Tap the button and press Start in the bot — you’ll get a message as soon as the class teacher answers.", "Tugmani bosib, botda «Start»ni bosing — sinf rahbari javob berishi bilan xabar keladi.", "Нажмите кнопку и «Start» в боте — сообщение придёт, как только руководитель ответит."),
 "tg_bot": L("Telegram arqalı jiberiw ańsatıraq ma? Botımızda da jiberiwge boladı:", "Easier on Telegram? You can also send it in our bot:", "Telegram orqali qulayroqmi? Botimizda ham yuborish mumkin:", "Удобнее в Telegram? Отправьте через нашего бота:"),
 "another": L("Jáne bir arza", "Another request", "Yana bir ariza", "Ещё одна заявка"),
 "mine": L("Usı telefonnan jiberilgen arzalar", "Requests sent from this phone", "Shu telefondan yuborilgan arizalar", "Заявки с этого телефона"),
 "st_New": L("Kútilmekte", "Waiting", "Kutilmoqda", "Ожидает"),
 "st_Approved": L("Qabıl etildi ✓", "Accepted ✓", "Qabul qilindi ✓", "Принято ✓"),
 "st_Rejected": L("Qabıl etilmedi", "Not accepted", "Qabul qilinmadi", "Не принято"),
 "st_h": L("Arza jaǵdayı", "Request status", "Ariza holati", "Статус заявки"),
 "st_nf": L("Arza tabılmadı. Siltemeni tolıq kóshirgenińizdi tekseriń.", "Request not found. Check that you copied the whole link.", "Ariza topilmadi. Havolani to‘liq nusxalaganingizni tekshiring.", "Заявка не найдена. Проверьте, что ссылка скопирована полностью."),
 "comment": L("Klass basshısınıń juwabı", "Class teacher’s reply", "Sinf rahbarining javobi", "Ответ классного руководителя"),
 "forget": L("Bul tizimdi óshiriw", "Clear this list", "Bu ro‘yxatni o‘chirish", "Очистить список"),
 "soon": L("Onlayn arza tez arada iske túsedi. Házirshe klass basshısına qońıraw etiń.", "Online requests are coming soon. For now, please call the class teacher.", "Onlayn ariza tez orada ishga tushadi. Hozircha sinf rahbariga qo‘ng‘iroq qiling.", "Онлайн-заявки скоро заработают. Пока позвоните классному руководителю."),
 "app_name": L("Kelmew arzası", "Absence request", "Kelmaslik arizasi", "Заявка об отсутствии"),
 "app_promo": L("Bul betti telefonıńızǵa qosımsha sıpatında ornatıń: bir basıwda ashıladı, atıńız hám aldınǵı arzalarıńız este qaladı.", "Put this page on your phone like an app: one tap to open, your name and earlier requests are remembered.", "Bu sahifani telefoningizga ilova sifatida o‘rnating: bir bosishda ochiladi, ismingiz va avvalgi arizalaringiz eslab qolinadi.", "Установите эту страницу на телефон как приложение: открывается в одно касание, ваше имя и прежние заявки запоминаются."),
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
 "app_link": L("📲 Bul betti qosımsha sıpatında ornatıw", "📲 Install this page like an app", "📲 Bu sahifani ilova sifatida o‘rnatish", "📲 Установить эту страницу как приложение"),
 "staff": L("Muǵallimler ushın: arzalardı kóriw →", "For teachers: see the requests →", "O‘qituvchilar uchun: arizalarni ko‘rish →", "Для учителей: заявки →"),
}


APP_ICONS = "/files/absence-app/"   # drawn by _src/tools/abs_icon.py (second argument: parents)


def manifest(i, html_lang, base):
    """The parents' app of one language: opens the form of that language. base = '/' or '/en/' ..."""
    return {"id": base + SUB, "name": T["app_name"][i] + " · Kegeyli QM", "short_name": T["app_name"][i], "lang": html_lang, "dir": "ltr",
            "start_url": "./?app=1", "scope": "./", "display": "standalone", "background_color": "#ffffff", "theme_color": "#0b5f78",
            "categories": ["education"],
            "icons": [{"src": APP_ICONS + "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                      {"src": APP_ICONS + "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                      {"src": APP_ICONS + "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
            "screenshots": [{"src": APP_ICONS + "shot-phone-1.jpg", "sizes": "780x1688", "type": "image/jpeg", "form_factor": "narrow"},
                            {"src": APP_ICONS + "shot-wide.jpg", "sizes": "1280x800", "type": "image/jpeg", "form_factor": "wide"}]}

def body(i, lang, phone, phone_txt, students, heads):
    """students: {class: [names]}, heads: {class: class teacher name in this language}"""
    tx = {k: v[i] for k, v in T.items()}
    tx["lang"] = ("kaa", "en", "uz", "ru")[i]
    cls_opts = "".join(f'<option value="{c}">{c}</option>' for c in students)
    types = "".join(
        f'<label class="ab-type"><input type="radio" name="type" value="{k}"><span class="ab-ti">{ic}</span><b>{tx["t_" + k]}</b><small>{tx["t_" + k + "_h"]}</small></label>'
        for k, ic in (("sick", "🤒"), ("family", "👪"), ("late", "⏰"), ("early", "🚪"), ("past", "📝")))
    rel = "".join(f'<option value="{k}">{tx["r_" + k]}</option>' for k in ("mother", "father", "guardian", "other"))
    form = f'''<form class="ab-form" id="ab-f" novalidate autocomplete="on">
<div class="ab-sec"><div class="ab-row"><div><label for="ab-cls">{tx["cls"]}</label><select id="ab-cls" required><option value="">{tx["pick"]}</option>{cls_opts}</select><p class="ab-head" id="ab-head"></p></div>
<div><label for="ab-st">{tx["student"]}</label><select id="ab-st" disabled><option value="">{tx["pick"]}</option></select>
<input id="ab-st2" type="text" maxlength="80" placeholder="{tx["student_ph"]}" aria-label="{tx["student_ph"]}" hidden autocomplete="off"></div></div></div>
<div class="ab-sec"><p class="ab-lbl">{tx["type"]}</p><div class="ab-types" role="radiogroup" aria-label="{tx["type"]}">{types}</div></div>
<div class="ab-sec" id="ab-when" hidden><div class="ab-row">
<div id="ab-from-w"><label for="ab-from" id="ab-from-l">{tx["from"]}</label><input id="ab-from" type="date"></div>
<div id="ab-to-w"><label for="ab-to">{tx["to"]}</label><input id="ab-to" type="date"></div>
<div id="ab-time-w" hidden><label for="ab-time" id="ab-time-l">{tx["time_l"]}</label><input id="ab-time" type="time" min="07:30" max="18:00" step="300"></div>
</div><p class="ab-days" id="ab-days"></p>
<div id="ab-note-w" hidden><label for="ab-note">{tx["note"]} <small id="ab-note-h"></small></label><input id="ab-note" type="file" accept="image/*"><img id="ab-note-pv" alt="" hidden><p class="ab-priv">{tx["note_priv"]}</p></div></div>
<div class="ab-sec"><label for="ab-reason">{tx["reason"]}</label><textarea id="ab-reason" maxlength="400" rows="3" placeholder="{tx["reason_ph"]}"></textarea><p class="ab-cnt" id="ab-cnt">0 / 400</p></div>
<div class="ab-sec"><p class="ab-lbl">{tx["you"]}</p><div class="ab-row"><div><label for="ab-parent">{tx["parent"]}</label><input id="ab-parent" type="text" maxlength="80" autocomplete="name"></div>
<div><label for="ab-rel">{tx["rel"]}</label><select id="ab-rel">{rel}</select></div></div>
<label for="ab-phone">{tx["phone"]} <small>· {tx["phone_h"]}</small></label><input id="ab-phone" type="tel" inputmode="tel" maxlength="17" placeholder="+998 90 123 45 67" autocomplete="tel">
<input type="text" name="website" id="ab-web" tabindex="-1" autocomplete="off" class="ab-hp" aria-hidden="true">
<label class="ab-chk"><input type="checkbox" id="ab-rem" checked> {tx["remember"]}</label>
<label class="ab-chk"><input type="checkbox" id="ab-agree"> {tx["agree"]}</label></div>
<button class="btn p ab-send" type="submit" id="ab-send">{tx["send"]}</button>
<p class="ab-err" id="ab-err" role="alert"></p>
<p class="note">🔒 {tx["privacy"]}</p></form>'''
    return (CSS +
            f'<div class="ab-hero"><div><h2>{tx["hero_h"]}</h2><p class="lead2">{tx["hero_p"]}</p>'
            f'<ol class="ab-steps"><li>{tx["s1"]}</li><li>{tx["s2"]}</li><li>{tx["s3"]}</li></ol>'
            f'<p class="ab-urgent">📞 {tx["urgent"]} <a href="tel:{phone}">{phone_txt}</a></p>'
            '</div>'
            f'<div class="ab-art" aria-hidden="true">{ART}</div></div>'
            '<div class="ab-app" id="ab-app" hidden></div>'
            f'<div id="ab-status"></div><div id="ab-main">{form}</div><div id="ab-mine"></div>'
            f'<p class="ab-staff"><button type="button" class="ab-applink" id="ab-applink" hidden>{tx["app_link"]}</button></p>'
            f'<p class="ab-staff"><a href="/absence-desk/">{tx["staff"]}</a></p>'
            f'<script>window.AB={json.dumps({"sb": supabase()[0], "key": supabase()[1], "t": tx, "students": students, "heads": heads}, ensure_ascii=False)};</script>'
            f'<script>{JS}</script>')


ART = '''<svg viewBox="0 0 240 180"><rect x="20" y="30" width="200" height="130" rx="16" fill="var(--tealbg)"/>
<rect x="44" y="56" width="152" height="18" rx="9" fill="var(--card)"/><rect x="44" y="84" width="110" height="18" rx="9" fill="var(--card)"/>
<rect x="44" y="112" width="70" height="26" rx="13" fill="var(--teal)"/><circle cx="186" cy="38" r="26" fill="#22c55e"/>
<path d="M174 38l8 8 16-16" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M150 140l40-12-12 40-8-16z" fill="#229ED9"/></svg>'''

CSS = """<style>
.ab-hero{display:grid;grid-template-columns:1.3fr .7fr;gap:24px;align-items:center;margin:6px 0 22px}
.ab-tgb{margin:6px 0 0;font-size:.92rem;color:var(--soft)}.ab-tgb a{font-weight:700}
.ab-tg{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:14px 0 4px;padding:12px 14px;border-radius:12px;background:#e8f4fd;border:1px solid #bfe0f7}.ab-tg p{margin:0;flex:1 1 220px;font-size:.92rem}.ab-tg .btn{background:#229ED9;border-color:#229ED9;color:#fff}
.ab-hero h2{margin:0 0 8px}.ab-art svg{width:100%;max-width:260px;display:block;margin:auto}
@media(max-width:760px){.ab-hero{grid-template-columns:1fr}.ab-art{display:none}}
.ab-steps{list-style:none;padding:0;margin:12px 0;display:flex;gap:8px;flex-wrap:wrap;counter-reset:s}
.ab-steps li{counter-increment:s;background:var(--card);border:1px solid var(--line);border-radius:999px;padding:6px 14px 6px 6px;font-size:.92rem;display:flex;align-items:center;gap:8px}
.ab-steps li::before{content:counter(s);width:24px;height:24px;border-radius:50%;background:var(--teal);color:#fff;display:grid;place-items:center;font-weight:700;font-size:.8rem}
.ab-urgent{font-size:.92rem;color:var(--soft)}
.ab-form{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:6px 20px 20px;box-shadow:0 10px 30px rgba(11,95,120,.08);max-width:820px}
.ab-sec{border-bottom:1px solid var(--line);padding:16px 0}
.ab-form label,.ab-lbl{display:block;font-weight:600;font-size:.95rem;margin:0 0 6px}
.ab-form label small{font-weight:400;color:var(--soft)}
.ab-form input[type=text],.ab-form input[type=tel],.ab-form input[type=date],.ab-form input[type=time],.ab-form select,.ab-form textarea{width:100%;font:inherit;font-size:16px;padding:11px 13px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg);color:var(--ink);box-sizing:border-box}
.ab-form textarea{resize:vertical;min-height:84px}
.ab-form :is(input,select,textarea):focus{outline:none;border-color:var(--teal);box-shadow:0 0 0 3px var(--tealbg)}
.ab-row{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.ab-row>div{min-width:0}
#ab-when .ab-row{grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}
@media(max-width:560px){.ab-row{grid-template-columns:1fr}}
#ab-st2{margin-top:8px}
.ab-head{margin:6px 0 0;font-size:.88rem;color:var(--soft)}
.ab-types{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px}
.ab-form .ab-type,.ab-type{position:relative;border:1.5px solid var(--line);border-radius:14px;padding:12px;cursor:pointer;display:flex;flex-direction:column;gap:2px;background:var(--bg);margin:0!important}
.ab-type input{position:absolute;opacity:0;pointer-events:none}
.ab-type .ab-ti{font-size:1.6rem;line-height:1}
.ab-type b,.ab-type small{display:block}.ab-type b{font-size:.95rem}.ab-type small{color:var(--soft);font-weight:400;font-size:.8rem}
.ab-type:has(input:checked){border-color:var(--teal);background:var(--tealbg);box-shadow:0 0 0 2px var(--teal) inset}
.ab-type:has(input:focus-visible){outline:2px solid var(--teal);outline-offset:2px}
.ab-days{margin:8px 0 0;font-weight:600;color:var(--teal)}
#ab-note-w{margin-top:14px}
#ab-note-pv{display:block;max-width:220px;max-height:220px;border-radius:10px;margin-top:8px;border:1px solid var(--line)}
.ab-priv{font-size:.85rem;color:var(--soft);margin:6px 0 0}
.ab-cnt{text-align:right;font-size:.8rem;color:var(--soft);margin:4px 0 0}
.ab-chk{display:flex!important;gap:10px;align-items:flex-start;font-weight:400!important;margin:12px 0 0!important}
.ab-chk input{width:20px;height:20px;margin-top:1px;flex:none}
.ab-hp{position:absolute!important;left:-9999px!important;width:1px;height:1px;opacity:0}
.ab-send{width:100%;justify-content:center;border:0;cursor:pointer;font-size:1.05rem;padding:14px;margin-top:18px}
.ab-err{color:#b91c1c;font-weight:600;min-height:1.2em;margin:10px 0 0}
.ab-bad{border-color:#b91c1c!important;box-shadow:0 0 0 3px rgba(185,28,28,.12)!important}
.ab-card{background:var(--card);border:2px solid var(--line);border-radius:18px;padding:20px;margin:0 0 20px;max-width:820px}
.ab-card.ok{border-color:#15803d}.ab-card h3{margin:0 0 6px}
.ab-ref{font:700 1.3rem/1.2 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.05em;margin:8px 0}
.ab-link{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.ab-link input{flex:1 1 240px;font-size:.9rem;padding:9px 11px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink)}
.ab-acts{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}.ab-acts button{cursor:pointer}
.ab-list{display:flex;flex-direction:column;gap:8px;margin-top:10px}
.ab-it{display:grid;grid-template-columns:1fr auto;gap:4px 12px;align-items:center;border:1px solid var(--line);border-radius:12px;padding:10px 14px;background:var(--card)}
.ab-it small{color:var(--soft)}.ab-it .ab-cm{grid-column:1/-1;background:var(--bg);border-radius:8px;padding:6px 10px;font-size:.92rem}
.ab-badge{font-weight:700;font-size:.8rem;border-radius:999px;padding:3px 10px;white-space:nowrap}
.ab-New{background:#fef3c7;color:#92400e}.ab-Approved{background:#dcfce7;color:#166534}.ab-Rejected{background:#fee2e2;color:#991b1b}
.ab-staff{margin-top:26px;font-size:.92rem}
.ab-app{display:grid;grid-template-columns:48px minmax(0,1fr) auto;gap:10px 12px;align-items:center;border:1px solid var(--line);border-radius:16px;padding:12px 14px;margin:0 0 18px;background:var(--card)}
.ab-app[hidden],.ab-applink[hidden]{display:none}.ab-app img{border-radius:12px;display:block}.ab-app p{margin:0;font-size:.92rem;color:var(--soft)}.ab-app p b{display:block;color:var(--ink);font-size:1rem}
.ab-app-x{border:0;background:transparent;color:var(--soft);font-size:1.4rem;line-height:1;cursor:pointer;width:32px;height:32px;border-radius:50%;align-self:start}
.ab-app-a{grid-column:2/4;display:flex;gap:8px;flex-wrap:wrap}.ab-app-s{grid-column:1/4;margin:0;font-size:.92rem}.ab-app-s ol{margin:6px 0 0;padding-left:20px}.ab-app-s li{margin-bottom:4px}
.ab-applink{border:0;background:none;padding:0;font:inherit;color:var(--teal);cursor:pointer;text-decoration:underline}
</style>"""

JS = r"""(function(){
var A=window.AB,t=A.t,$=function(s){return document.getElementById(s)},f=$('ab-f');
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
var LS={get:function(k,d){try{var v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},set:function(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}},del:function(k){try{localStorage.removeItem(k)}catch(e){}}};
function today(){var d=new Date();d.setMinutes(d.getMinutes()-d.getTimezoneOffset());return d.toISOString().slice(0,10)}
function dmy(s){return s?s.slice(8,10)+'.'+s.slice(5,7)+'.'+s.slice(0,4):''}
function call(o){var rep=o.action=='absReport';return fetch(A.sb+'/rest/v1/rpc/'+(rep?'abs_report':'abs_status'),{method:'POST',headers:{'Content-Type':'application/json','apikey':A.key,'Authorization':'Bearer '+A.key},body:JSON.stringify(rep?{p_form:o.form}:{p_ref:o.ref,p_key:o.k})}).then(function(r){return r.json()})}
function days(a,b){if(!a||!b||b<a)return 0;var d=new Date(a+'T12:00:00'),e=new Date(b+'T12:00:00'),n=0;while(d<=e&&n<400){if(d.getDay()!=0)n++;d.setDate(d.getDate()+1)}return n}
var photo=null,type='';
// ---- status link (?ref=..&k=..)
var q=new URLSearchParams(location.search);
function statusCard(r){var x=r.req;return '<div class="ab-card'+(x.status=='Approved'?' ok':'')+'"><h3>'+t.st_h+' · '+esc(x.ref)+'</h3><p><b>'+esc(x.student)+'</b> · '+esc(x.cls)+' · '+esc(t['t_'+x.type])+'<br>'+dmy(x.from)+(x.to&&x.to!=x.from?' – '+dmy(x.to):'')+(x.time?' · '+esc(x.time):'')+'</p><p><span class="ab-badge ab-'+esc(x.status)+'">'+esc(t['st_'+x.status]||x.status)+'</span></p>'+(x.comment?'<p><b>'+t.comment+':</b> '+esc(x.comment)+'</p>':'')+'</div>'}
if(q.get('ref')&&A.sb){call({action:'absStatus',ref:q.get('ref'),k:q.get('k')}).then(function(r){$('ab-status').innerHTML=r.found?statusCard(r):'<div class="ab-card"><p>'+t.st_nf+'</p></div>'}).catch(function(){})}
// ---- my requests on this phone
function mine(){
  var list=LS.get('ab_mine',[]);if(!list.length||!A.sb){$('ab-mine').innerHTML='';return}
  $('ab-mine').innerHTML='<h3>'+t.mine+'</h3><div class="ab-list" id="ab-ml"></div><p><button type="button" class="btn s" id="ab-clr">'+t.forget+'</button></p>';
  $('ab-clr').onclick=function(){LS.del('ab_mine');mine()};
  list.slice(0,10).forEach(function(m){
    var el=document.createElement('div');el.className='ab-it';el.innerHTML='<div><b>'+esc(m.student)+'</b> · '+esc(m.cls)+'<br><small>'+esc(m.ref)+' · '+dmy(m.from)+'</small></div><span class="ab-badge ab-New">…</span>';$('ab-ml').appendChild(el);
    call({action:'absStatus',ref:m.ref,k:m.k}).then(function(r){if(!r.found)return;var x=r.req;el.querySelector('.ab-badge').className='ab-badge ab-'+x.status;el.querySelector('.ab-badge').textContent=t['st_'+x.status]||x.status;if(x.comment){var c=document.createElement('div');c.className='ab-cm';c.innerHTML='<b>'+t.comment+':</b> '+esc(x.comment);el.appendChild(c)}}).catch(function(){});
  });
}
mine();
if(!A.sb){$('ab-main').innerHTML='<div class="ab-card"><p>'+t.soon+'</p></div>';return}
// ---- class -> students
var cls=$('ab-cls'),st=$('ab-st'),st2=$('ab-st2');
function fillStudents(){
  var c=cls.value,list=A.students[c]||[];
  $('ab-head').textContent=c&&A.heads[c]?t.head+': '+A.heads[c]:'';
  st.innerHTML='<option value="">'+t.pick+'</option>'+list.map(function(n){return '<option>'+esc(n)+'</option>'}).join('')+'<option value="__other">'+t.notlisted+'</option>';
  st.disabled=!c;st2.hidden=true;
}
cls.addEventListener('change',fillStudents);
st.addEventListener('change',function(){st2.hidden=st.value!='__other';if(!st2.hidden)st2.focus()});
// ---- type & dates
var from=$('ab-from'),to=$('ab-to'),tm=$('ab-time');
function upd(){
  var one=type=='late'||type=='early',past=type=='past';
  $('ab-when').hidden=!type;$('ab-to-w').hidden=one;$('ab-time-w').hidden=!one;
  $('ab-from-l').textContent=one?t.day:t.from;$('ab-time-l').textContent=type=='early'?t.time_e:t.time_l;
  var td=today();from.max=past?td:'';to.max=past?td:'';
  if(!from.value)from.value=td;if(one||!to.value||to.value<from.value)to.value=from.value;
  to.min=from.value;
  var n=days(from.value,one?from.value:to.value);$('ab-days').textContent=type&&!one?t.days.replace('{n}',n):'';
  var sick=type=='sick',need=sick&&n>=3;$('ab-note-w').hidden=!sick;$('ab-note-h').textContent='· '+(need?t.note_req:t.note_opt);
  return n;
}
Array.prototype.forEach.call(f.querySelectorAll('input[name=type]'),function(r){r.addEventListener('change',function(){type=r.value;upd()})});
[from,to].forEach(function(e){e.addEventListener('change',upd)});
// ---- doctor's note (compressed on the phone)
$('ab-note').addEventListener('change',function(){
  var file=this.files[0];photo=null;$('ab-note-pv').hidden=true;if(!file)return;
  var img=new Image(),u=URL.createObjectURL(file);
  img.onload=function(){var m=1600,s=Math.min(1,m/Math.max(img.naturalWidth,img.naturalHeight)),c=document.createElement('canvas');c.width=Math.round(img.naturalWidth*s);c.height=Math.round(img.naturalHeight*s);c.getContext('2d').drawImage(img,0,0,c.width,c.height);URL.revokeObjectURL(u);photo=c.toDataURL('image/jpeg',.8);$('ab-note-pv').src=photo;$('ab-note-pv').hidden=false};
  img.onerror=function(){$('ab-err').textContent=t.e_photo};img.src=u;
});
$('ab-reason').addEventListener('input',function(){$('ab-cnt').textContent=this.value.length+' / 400'});
// ---- phone mask +998 XX XXX XX XX
var ph=$('ab-phone');
ph.addEventListener('focus',function(){if(!ph.value)ph.value='+998 '});
ph.addEventListener('input',function(){var d=ph.value.replace(/\D/g,'');if(d.indexOf('998')!=0)d='998'+d;d=d.slice(0,12);var p=[d.slice(0,3),d.slice(3,5),d.slice(5,8),d.slice(8,10),d.slice(10,12)].filter(Boolean);ph.value='+'+p.join(' ')});
// ---- remembered details
var mem=LS.get('ab_me',null);
if(mem){$('ab-parent').value=mem.parent||'';$('ab-rel').value=mem.rel||'mother';ph.value=mem.phone||'';if(mem.cls&&A.students[mem.cls]){cls.value=mem.cls;fillStudents();if(mem.student&&(A.students[mem.cls]||[]).indexOf(mem.student)>=0)st.value=mem.student}}
// ---- send
var t0=Date.now();
function bad(el,msg){Array.prototype.forEach.call(f.querySelectorAll('.ab-bad'),function(x){x.classList.remove('ab-bad')});if(el){el.classList.add('ab-bad');el.focus&&el.focus()}$('ab-err').textContent=msg;return false}
f.addEventListener('submit',function(e){
  e.preventDefault();
  var one=type=='late'||type=='early',n=upd(),student=st.value=='__other'?st2.value.trim():st.value;
  if(!cls.value)return bad(cls,t.e_cls);
  if(!student||student.length<3)return bad(st.value=='__other'?st2:st,t.e_student);
  if(!type)return bad(null,t.e_type);
  if(!from.value||(!one&&(!to.value||to.value<from.value||n>30||n<1)))return bad(from,t.e_dates);
  if(one&&!tm.value)return bad(tm,t.e_time);
  if(type=='sick'&&n>=3&&!photo)return bad($('ab-note'),t.e_note);
  if($('ab-reason').value.trim().length<3)return bad($('ab-reason'),t.e_reason);
  if($('ab-parent').value.trim().length<3)return bad($('ab-parent'),t.e_parent);
  if(ph.value.replace(/\D/g,'').length<12)return bad(ph,t.e_phone);
  if(!$('ab-agree').checked)return bad($('ab-agree'),t.e_agree);
  bad(null,'');
  var b=$('ab-send');b.disabled=true;b.textContent=t.sending;
  var form={cls:cls.value,student:student,type:type,from:from.value,to:one?from.value:to.value,time:one?tm.value:'',reason:$('ab-reason').value.trim(),
    parent:$('ab-parent').value.trim(),relation:t['r_'+$('ab-rel').value],phone:ph.value,photo:photo,website:$('ab-web').value,lang:t.lang,ms:Date.now()-t0};
  call({action:'absReport',form:form}).then(function(r){
    b.disabled=false;b.textContent=t.send;
    if(!r.ok)return bad(null,r.error=='limit'?t.e_limit:(t['e_'+r.error]||t.e_net));
    if($('ab-rem').checked)LS.set('ab_me',{parent:form.parent,rel:$('ab-rel').value,phone:form.phone,cls:form.cls,student:st.value=='__other'?'':student});else LS.del('ab_me');
    var link=location.origin+location.pathname+'?ref='+r.ref+'&k='+r.key,ml=LS.get('ab_mine',[]);ml.unshift({ref:r.ref,k:r.key,student:student,cls:form.cls,from:form.from});LS.set('ab_mine',ml.slice(0,20));
    $('ab-main').innerHTML='<div class="ab-card ok"><h3>'+t.ok_h+'</h3><p>'+t.ok_p+'</p><div class="ab-ref">'+t.ref+': '+esc(r.ref)+'</div><div class="ab-link"><input readonly value="'+esc(link)+'" id="ab-lnk"><button type="button" class="btn s" id="ab-cp">🔗 '+t.copy+'</button></div>'+(r.tg?'<div class="ab-tg"><p>'+t.tg_get_p+'</p><a class="btn s" href="'+esc(r.tg)+'" target="_blank" rel="noopener">'+t.tg_get+'</a></div>':'')+'<div class="ab-acts"><button type="button" class="btn s" id="ab-again">＋ '+t.another+'</button></div></div>';
    $('ab-cp').onclick=function(){var i=$('ab-lnk');(navigator.clipboard?navigator.clipboard.writeText(i.value):Promise.reject()).then(function(){$('ab-cp').textContent=t.copied}).catch(function(){i.select()})};
    $('ab-again').onclick=function(){location.href=location.pathname};
    mine();window.scrollTo({top:$('ab-main').offsetTop-80,behavior:'smooth'});
  }).catch(function(){b.disabled=false;b.textContent=t.send;bad(null,t.e_net)});
});
// ---- install like an app (manifest absence/app.webmanifest of this language; labels app_*)
(function(){
  var box=$('ab-app'),lnk=$('ab-applink');if(!box)return;
  var ua=navigator.userAgent||'',IOS=/iPad|iPhone|iPod/.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1),ask=null,steps=false;
  function alone(){return(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone===true}
  function inst(){return alone()||LS.get('ab_app_installed','')==='1'}
  function draw(){
    var show=!inst()&&(LS.get('ab_app_hide','')!=='1'||steps);
    box.hidden=!show;if(lnk)lnk.hidden=inst()||show;
    if(!show){box.innerHTML='';return}
    box.innerHTML='<img src="/files/absence-app/icon-192.png" width="48" height="48" alt=""><p><b>'+esc(t.app_name)+'</b>'+esc(t.app_promo)+'</p><button type="button" class="ab-app-x" id="ab-app-x" aria-label="'+esc(t.app_later)+'">×</button>'+
      '<div class="ab-app-a"><button type="button" class="btn s" id="ab-app-go">'+esc(t.app_go)+'</button></div>'+
      (steps&&!ask?'<div class="ab-app-s"><b>'+esc(t.app_how)+'</b><ol>'+(IOS?['app_i1','app_i2','app_i3']:['app_a1','app_a2']).map(function(k){return'<li>'+esc(t[k])+'</li>'}).join('')+'</ol>'+(IOS?'':esc(t.app_a3))+'</div>':'');
    $('ab-app-x').onclick=function(){LS.set('ab_app_hide','1');steps=false;draw()};
    $('ab-app-go').onclick=function(){
      var p=ask;if(!p){steps=true;draw();return}
      Promise.resolve(p.prompt()).then(function(){return p.userChoice}).then(function(r){if(r&&r.outcome=='accepted'){ask=null;LS.set('ab_app_installed','1');draw()}}).catch(function(){});
    };
  }
  if(lnk)lnk.onclick=function(){LS.del('ab_app_hide');steps=!ask;draw();box.scrollIntoView({block:'center',behavior:'smooth'})};
  window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();ask=e;LS.set('ab_app_installed','0');draw()});
  window.addEventListener('appinstalled',function(){ask=null;LS.set('ab_app_installed','1');draw()});
  draw();
})();
})();"""
