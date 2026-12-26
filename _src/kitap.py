# Kitap (kitap/): reads scanned Karakalpak books in the visitor's own browser and helps to correct the text. Prefix `kt-`, own <style> below.
# The program is files/kitap/app.js (rules and storage are described at its top), the reading engine is Tesseract (WebAssembly) in the same folder,
# the Karakalpak language files files/kitap/kaa*.traineddata.gz were trained for this school (Dec 2026). They must be INTEGER files
# (`combine_tessdata -c kaa.traineddata`): browsers stop at the exact (float) ones with "missing function DotProduct". New language files: replace the two .gz files;
# VER changes by itself, so visitors get the new ones. Never commit scans or corrected lines: they may be protected by copyright.
# Scans never leave the visitor's device. The only thing that can be sent (staff accounts, after a question) = corrected lines → kt_send, portal/sql/206-kitap-lines.sql.
# The numbers in INFO were measured on 11 pages of four Cyrillic books and 4 pages of one Latin book the models had not seen (26 Dec 2026): measure again before changing them.
import hashlib, html as _html, json, os

L = lambda a, b, c, d: (a, b, c, d)
e = _html.escape
SUB = "kitap/"
_FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "files", "kitap")
VER = hashlib.sha1(b"".join(open(os.path.join(_FD, f), "rb").read() for f in sorted(os.listdir(_FD)))).hexdigest()[:10]
NAME = L("Kitap: qaraqalpaqsha kitaptı tekstke aylandırıw", "Kitap: turn a Karakalpak book into text", "Kitap: qoraqalpoqcha kitobni matnga aylantirish", "Kitap: каракалпакская книга в текст")
DESC = L("Qaraqalpaqsha kitaptıń skanın yamasa fotosın tekstke aylandırıń: kirill hám latın. Biypul, brauzerde isleydi, faylıńız hesh jaqqa jiberilmeydi.",
         "Turn a scan or photo of a Karakalpak book into text, Cyrillic or Latin. Free, works in the browser, and your file is not sent anywhere.",
         "Qoraqalpoqcha kitob skani yoki suratini matnga aylantiring: kirill va lotin. Bepul, brauzerda ishlaydi, faylingiz hech qayerga yuborilmaydi.",
         "Превратите скан или фото каракалпакской книги в текст: кириллица и латиница. Бесплатно, работает в браузере, файл никуда не отправляется.")
LANG = {"kaa_cyrl": L("Qaraqalpaqsha, kirill", "Karakalpak, Cyrillic", "Qoraqalpoqcha, kirill", "Каракалпакский, кириллица"),
        "kaa": L("Qaraqalpaqsha, latın", "Karakalpak, Latin", "Qoraqalpoqcha, lotin", "Каракалпакский, латиница"),
        "uzb": L("Ózbekshe", "Uzbek", "O‘zbekcha", "Узбекский"), "rus": L("Russha", "Russian", "Ruscha", "Русский"), "eng": L("Inglisshe", "English", "Inglizcha", "Английский")}
SAMPLE = {"kaa_cyrl": "қ ң ҳ ө", "kaa": "ǵ ń ı á", "uzb": "o‘ g‘ ў ғ", "rus": "щ ъ э", "eng": "a b c"}
# ---------- shown by Python ----------
P = {
 "free": L("Biypul. Kirill hám latın.", "Free. Cyrillic and Latin.", "Bepul. Kirill va lotin.", "Бесплатно. Кириллица и латиница."),
 "h": L("Skanerlengen kitaptı usı jerge taslań", "Drop a scanned book here", "Skanerlangan kitobni shu yerga tashlang", "Перетащите сюда скан книги"),
 "p": L("PDF yamasa bettiń fotosı. Qos betler ekige bólinedi, tekst oqıladı, siz onı súwrettiń janında dúzetesiz.", "A PDF or a photo of a page. Double pages are cut in two, the text is read, and you correct it next to the picture.",
        "PDF yoki bet surati. Qo‘sh betlar ikkiga bo‘linadi, matn o‘qiladi, siz uni rasm yonida tuzatasiz.", "PDF или фото страницы. Развороты делятся на две страницы, текст распознаётся, а вы правите его рядом с картинкой."),
 "pick": L("Fayldı tańlaw", "Choose a file", "Faylni tanlash", "Выбрать файл"),
 "which": L("Kitaptıń tili", "The book is in", "Kitob tili", "Язык книги"),
 "stay": L("Faylıńız usı qurılmada qaladı: oqıw brauzerdiń ózinde boladı.", "Your file stays on this device: the reading happens in the browser itself.", "Faylingiz shu qurilmada qoladi: o‘qish brauzerning o‘zida bo‘ladi.", "Файл остаётся на вашем устройстве: распознавание идёт прямо в браузере."),
 "shelf": L("Usı qurılmadaǵı kitaplarıńız", "Your books on this device", "Shu qurilmadagi kitoblaringiz", "Ваши книги на этом устройстве"),
 "back": L("Kitaplar", "Books", "Kitoblar", "Книги"), "save": L("Saqlaw", "Save", "Saqlash", "Сохранить"),
 "next": L("Keyingi gúmanlı sóz", "Next doubtful word", "Keyingi shubhali so‘z", "К сомнительному слову"),
 "abc": L("Teksttiń jazıwı", "Letters of the text", "Matn yozuvi", "Письменность текста"), "cy": L("Kirill", "Cyrillic", "Kirill", "Кириллица"), "la": L("Latın", "Latin", "Lotin", "Латиница"),
 "copy": L("Nusqa alıw", "Copy page", "Nusxa olish", "Копировать"),
 "tt": L("Tekst", "Text", "Matn", "Текст"), "tp": L("Bet", "Page", "Bet", "Страница"),
 "name": L("Kitaptıń atı", "Book title", "Kitob nomi", "Название книги"), "zi": L("Úlkeytiw", "Larger", "Kattalashtirish", "Крупнее"), "zo": L("Kishireytiw", "Smaller", "Kichraytirish", "Мельче"),
 "one": L("Súwrette 1 bet", "1 page in this photo", "Suratda 1 bet", "На снимке 1 страница"), "two": L("Súwrette 2 bet", "2 pages in this photo", "Suratda 2 bet", "На снимке 2 страницы"),
 "many": L("Súwrette neshe bet bar", "How many pages this photo shows", "Suratda nechta bet bor", "Сколько страниц на снимке"),
 "no": L("Biykarlaw", "Cancel", "Bekor qilish", "Отмена"),
}
KINDS = [("copy", L("Barlıq teksttiń nusqasın alıw", "Copy all the text", "Butun matndan nusxa olish", "Скопировать весь текст"), L("Word, Telegram yamasa basqa jerge qoyıw ushın", "To paste into Word, Telegram or anywhere else", "Word, Telegram yoki boshqa joyga qo‘yish uchun", "Чтобы вставить в Word, Telegram или куда угодно")),
         ("docx", L("Word hújjeti", "Word document", "Word hujjati", "Документ Word"), L("Dúzetiw hám basıp shıǵarıw ushın", "For editing and printing", "Tahrirlash va chop etish uchun", "Для правки и печати")),
         ("txt", L("Tekst faylı", "Text file", "Matn fayli", "Текстовый файл"), L("Tek sózler", "Only the words", "Faqat so‘zlar", "Только слова")),
         ("pdf", L("Izlew múmkin bolǵan PDF", "Searchable PDF", "Qidiriladigan PDF", "PDF с поиском"), L("Tekstin izlewge hám kóshiriwge boladı", "The scan, with text you can search and copy", "Matnini qidirish va nusxalash mumkin", "Скан, текст которого можно искать и копировать")),
         ("share", L("Kitapqa járdem beriw", "Help Kitap read better", "Kitapga yordam berish", "Помочь Kitap читать лучше"), L("Tekserilgen betlerdegi qatarlardı jiberiw, xızmetkerler ushın", "Send lines from checked pages, for school staff", "Tekshirilgan betlardagi qatorlarni yuborish, xodimlar uchun", "Отправить строки с проверенных страниц, для сотрудников"))]
INFO = [
 (L("Kirillden latınǵa", "From Cyrillic to Latin", "Kirilldan lotinga", "С кириллицы на латиницу"),
  L("Kirillshe kitap oqılǵannan keyin teksttiń ústindegi «Latın» túymesin basıń. Háripler 2016-jılǵı imla qaǵıydası boyınsha almastırıladı. Eski kitaptaǵı sózlerdiń jazılıwı ózgermeydi, sonlıqtan aldın qátelerdi dúzetiń.",
    "When a Cyrillic book has been read, press Latin above the text. The letters are changed by the spelling rules of 2016. Old spellings of words stay as they are in the book, so correct the mistakes first.",
    "Kirillcha kitob o‘qilgach, matn ustidagi «Lotin» tugmasini bosing. Harflar 2016-yilgi imlo qoidasi bo‘yicha almashtiriladi. Eski kitobdagi so‘zlarning yozilishi o‘zgarmaydi, shuning uchun avval xatolarni tuzating.",
    "Когда книга на кириллице прочитана, нажмите «Латиница» над текстом. Буквы заменяются по правилам правописания 2016 года. Старое написание слов остаётся как в книге, поэтому сначала исправьте ошибки.")),
 (L("Qanshelli durıs oqıydı", "How well it reads", "Qanchalik to‘g‘ri o‘qiydi", "Насколько точно читает"),
  L("Jańa kitaplarda 100 sózden shama menen 1 i, eski kitaplarda 9 ına shekem qáte oqıladı. Ásirese қ, ң, ҳ háriplerin tekseriń. Qızıl sızıq gúmanlı sózlerdi kórsetedi, biraq qátelerdiń bárin tappaydı.",
    "In newer books about 1 word in 100 is wrong, in old ones up to 9. Check қ, ң and ҳ most of all. The red line marks doubtful words, but it does not find every mistake.",
    "Yangi kitoblarda 100 so‘zdan taxminan 1 tasi, eski kitoblarda 9 tagacha xato o‘qiladi. Ayniqsa қ, ң, ҳ harflarini tekshiring. Qizil chiziq shubhali so‘zlarni ko‘rsatadi, lekin xatolarning hammasini topmaydi.",
    "В новых книгах неверно прочитывается примерно 1 слово из 100, в старых до 9. Прежде всего проверяйте қ, ң, ҳ. Красная линия отмечает сомнительные слова, но находит не все ошибки.")),
 (L("Jaqsı skan qalay alınadı", "How to get a good scan", "Yaxshi skan qanday olinadi", "Как получить хороший скан"),
  L("Kitaptı tegis qoyıń, jarıq bir tegis tússin, telefondı qozǵaltpań. Bulanıq betti dúzetkennen góre qayta túsiriw tezirek.",
    "Lay the book flat, use even light and keep the phone still. For a blurry page, taking the picture again is quicker than correcting it.",
    "Kitobni tekis qo‘ying, yorug‘lik bir tekis tushsin, telefonni qimirlatmang. Xira betni tuzatgandan ko‘ra qayta suratga olish tezroq.",
    "Положите книгу ровно, обеспечьте равномерный свет и не двигайте телефон. Размытую страницу быстрее переснять, чем править.")),
 (L("Neni oqıy almaydı", "What it can’t read", "Nimani o‘qiy olmaydi", "Чего не умеет"),
  L("Qoljazbanı, formulalardı hám arab jazıwındaǵı tekstti oqımaydı.", "Handwriting, formulas and text in Arabic script.", "Qo‘lyozma, formulalar va arab yozuvidagi matnni o‘qimaydi.", "Рукописный текст, формулы и арабскую графику.")),
]
MODELS = L("Qaraqalpaqsha til faylların óz baǵdarlamańızda da paydalanıwıńız múmkin (Tesseract, Apache 2.0):", "You can use the Karakalpak language files in your own programs too (Tesseract, Apache 2.0):", "Qoraqalpoqcha til fayllarini o‘z dasturingizda ham ishlatishingiz mumkin (Tesseract, Apache 2.0):", "Каракалпакские языковые файлы можно использовать и в своих программах (Tesseract, Apache 2.0):")
MN = (L("latın", "Latin", "lotin", "латиница"), L("kirill", "Cyrillic", "kirill", "кириллица"))
# ---------- shown by app.js ----------
T = {
 "del": L("Óshiriw", "Remove", "O‘chirish", "Удалить"), "delq": L("Bul kitap óshirilsin be?", "Remove this book?", "Bu kitob o‘chirilsinmi?", "Удалить эту книгу?"),
 "delp": L("Betler hám dúzetiwlerińiz usı qurılmadan óshiriledi. Skannıń ózi ornında qaladı.", "The pages and your corrections will be deleted from this device. Your original scan stays where it is.", "Betlar va tuzatishlaringiz shu qurilmadan o‘chiriladi. Skanning o‘zi joyida qoladi.", "Страницы и ваши правки будут удалены с этого устройства. Исходный скан останется на месте."),
 "chk": L("{b} betten {a} tekserildi", "{a} of {b} pages checked", "{b} betdan {a} tasi tekshirildi", "проверено {a} из {b} страниц"), "pages": L("{n} bet", "{n} pages", "{n} bet", "страниц: {n}"),
 "bad": L("Bul bet PDF, JPG, PNG hám WebP fayllardı ashadı.", "This page opens PDF, JPG, PNG and WebP files.", "Bu sahifa PDF, JPG, PNG va WebP fayllarni ochadi.", "Эта страница открывает файлы PDF, JPG, PNG и WebP."),
 "full": L("Qurılmada orın jetpeydi. Eski kitaplardı óshirip, qaytadan kóriń.", "There isn’t enough space on this device. Remove old books here and try again.", "Qurilmada joy yetmaydi. Eski kitoblarni o‘chirib, qaytadan urinib ko‘ring.", "На устройстве не хватает места. Удалите старые книги и попробуйте снова."),
 "fail": L("Skan ashılmadı. Fayl buzılmaǵanın yamasa parol qoyılmaǵanın tekseriń.", "Couldn’t open this scan. Check that the file isn’t damaged or locked with a password.", "Skan ochilmadi. Fayl buzilmaganini yoki parol qo‘yilmaganini tekshiring.", "Не удалось открыть скан. Проверьте, что файл не повреждён и не защищён паролем."),
 "net": L("Internet kerek boldı, biraq baylanıs joq. Baylanıstı tekserip, kitaptı qaytadan ashıń.", "This step needs the internet. Check the connection and open the book again.", "Bu qadam uchun internet kerak. Aloqani tekshirib, kitobni qayta oching.", "Для этого шага нужен интернет. Проверьте соединение и откройте книгу снова."),
 "err": L("Oqıw toqtap qaldı. Bul betti jańalap, kitaptı qaytadan ashıń: oqılǵan betler saqlanǵan.", "Reading stopped. Reload this page and open the book again: the pages already read are kept.", "O‘qish to‘xtab qoldi. Sahifani yangilab, kitobni qayta oching: o‘qilgan betlar saqlangan.", "Чтение остановилось. Обновите страницу и откройте книгу снова: прочитанные страницы сохранены."),
 "opening": L("Skan ashılmaqta", "Opening the scan", "Skan ochilmoqda", "Открываю скан"),
 "load": L("Oqıw quralı júklenbekte (birinshi ret, shama menen 5 MB)", "Getting the reading tool (first time only, about 5 MB)", "O‘qish vositasi yuklanmoqda (faqat birinchi marta, taxminan 5 MB)", "Загружаю модуль распознавания (только в первый раз, около 5 МБ)"),
 "cutting": L("Skan ashılmaqta: {a} / {b}", "Opening scan {a} of {b}", "Skan ochilmoqda: {a} / {b}", "Открываю скан {a} из {b}"), "reading": L("{b} betten {a} oqıldı", "Read {a} of {b} pages", "{b} betdan {a} tasi o‘qildi", "Прочитано {a} из {b} страниц"),
 "wait": L("Bul bet ele oqılmadı. Tekst ózi payda boladı.", "This page hasn’t been read yet. The text will appear here by itself.", "Bu bet hali o‘qilmadi. Matn o‘zi paydo bo‘ladi.", "Эта страница ещё не прочитана. Текст появится здесь сам."),
 "pause": L("Toqtatıw", "Pause", "To‘xtatish", "Пауза"), "resume": L("Dawam etiw", "Resume", "Davom etish", "Продолжить"),
 "paused": L("Toqtatıldı: {b} betten {a} oqıldı", "Paused: read {a} of {b} pages", "To‘xtatildi: {b} betdan {a} tasi o‘qildi", "Пауза: прочитано {a} из {b}"),
 "pwait": L("Oqıw toqtatılǵan. Dawam etiw ushın joqarıdaǵı «Dawam etiw» túymesin basıń.", "Reading is paused. Press Resume at the top to go on.", "O‘qish to‘xtatilgan. Davom ettirish uchun yuqoridagi «Davom etish» tugmasini bosing.", "Чтение на паузе. Чтобы продолжить, нажмите «Продолжить» вверху."),
 "blank": L("Bul bette tekst tabılmadı.", "No text was found on this page.", "Bu betda matn topilmadi.", "На этой странице текст не найден."),
 "cppage": L("{n}-bettiń teksti nusqalandı. Endi kerekli jerge qoyıń.", "Page {n} is copied. Now paste it where you need it.", "{n}-bet matni nusxalandi. Endi kerakli joyga qo‘ying.", "Страница {n} скопирована. Теперь вставьте текст куда нужно."),
 "cpall": L("Kitaptıń barlıq teksti nusqalandı. Endi kerekli jerge qoyıń.", "The whole text is copied. Now paste it where you need it.", "Kitobning butun matni nusxalandi. Endi kerakli joyga qo‘ying.", "Весь текст скопирован. Теперь вставьте его куда нужно."),
 "cprest": L("Oqılǵan betler nusqalandı. Ele oqılmaǵan betler: {n}.", "The pages read so far are copied. Not read yet: {n}.", "O‘qilgan betlar nusxalandi. Hali o‘qilmagan betlar: {n}.", "Прочитанные страницы скопированы. Ещё не прочитано: {n}."),
 "cpnone": L("Nusqalaytuǵın tekst joq.", "There is no text to copy yet.", "Nusxalaydigan matn yo‘q.", "Пока нечего копировать."), "cperr": L("Nusqa alınbadı. Tekstti fayl etip saqlań.", "Copying didn’t work here. Save the text as a file instead.", "Nusxa olinmadi. Matnni fayl qilib saqlang.", "Скопировать не удалось. Сохраните текст файлом."),
 "ln": L("{n}-qatar", "Line {n}", "{n}-qator", "Строка {n}"),
 "left": L("Bul bette {n} gúmanlı sóz bar", "Doubtful words on this page: {n}", "Bu betda {n} ta shubhali so‘z bor", "Сомнительных слов на странице: {n}"), "left0": L("Bul bette gúmanlı sóz joq", "No doubtful words on this page", "Bu betda shubhali so‘z yo‘q", "На странице нет сомнительных слов"),
 "blur": L("Bul bettiń kóp jeri anıq emes. Qayta skanerlew dúzetkennen tezirek.", "Most of this page is unclear. Scanning it again is quicker than correcting it.", "Bu betning ko‘p joyi aniq emas. Qayta skanerlash tuzatishdan tezroq.", "Большая часть страницы неразборчива. Её быстрее отсканировать заново, чем править."),
 "lat": L("Tekst latın jazıwında: nusqa hám fayllar da latınsha boladı. Dúzetiw ushın «Kirill» túymesin basıń.", "Shown in Latin: copies and saved text will be Latin too. To correct a word, press Cyrillic.", "Matn lotin yozuvida: nusxa va fayllar ham lotincha bo‘ladi. Tuzatish uchun «Kirill» tugmasini bosing.", "Текст показан латиницей: копия и файлы тоже будут на латинице. Чтобы исправить слово, нажмите «Кириллица»."),
 "check": L("Bet tekserildi", "Page is checked", "Bet tekshirildi", "Страница проверена"), "checked": L("Tekserildi", "Checked", "Tekshirildi", "Проверено"),
 "saved": L("Júklep alındı: {f}", "Downloaded: {f}", "Yuklab olindi: {f}", "Скачано: {f}"), "making": L("Tayarlanbaqta…", "Preparing…", "Tayyorlanmoqda…", "Готовлю…"),
 "cq": L("Súwret qayta bólinsin be?", "Cut this photo again?", "Surat qayta bo‘linsinmi?", "Разделить снимок заново?"), "cb": L("Qayta bóliw", "Cut again", "Qayta bo‘lish", "Разделить"),
 "cp": L("Usı súwrettiń teksti qaytadan oqıladı, ondaǵı dúzetiwlerińiz óshedi. Basqa betler ózgermeydi.", "Its text will be read again, and your corrections on it will be lost. Other pages stay as they are.", "Shu suratning matni qaytadan o‘qiladi, undagi tuzatishlaringiz o‘chadi. Boshqa betlar o‘zgarmaydi.", "Его текст будет прочитан заново, ваши правки на нём пропадут. Остальные страницы не изменятся."),
 "ww": L("Oqıw tamamlanbadı", "Not finished reading", "O‘qish tugamadi", "Чтение не закончено"), "remains": L("{n} bet ele oqılmadı, olar bos boladı.", "Pages not read yet: {n}. They will be empty.", "{n} bet hali o‘qilmadi, ular bo‘sh bo‘ladi.", "Ещё не прочитано страниц: {n}. Они будут пустыми."), "anyway": L("Báribir saqlaw", "Save anyway", "Baribir saqlash", "Всё равно сохранить"),
 "rr": L("Kitap qayta oqılsın ba?", "Read the book again?", "Kitob qayta o‘qilsinmi?", "Прочитать книгу заново?"), "rrp": L("Tili: {l}. Siz dúzetken yamasa tekserilgen betler ózgermeydi.", "It will be read as: {l}. Pages you corrected or checked stay as they are.", "Tili: {l}. Siz tuzatgan yoki tekshirilgan betlar o‘zgarmaydi.", "Язык: {l}. Исправленные и проверенные страницы не изменятся."), "rrb": L("Qayta oqıw", "Read again", "Qayta o‘qish", "Прочитать заново"),
 "sh_q": L("Qatarlar jiberilsin be?", "Send the lines?", "Qatorlar yuborilsinmi?", "Отправить строки?"),
 "sh_p": L("Tekserilgen betlerden qatarlardıń súwreti hám teksti (hár betten eń kóbi 12) mekteptiń bazasına jiberiledi hám tek baǵdarlamanı úyretiwge isletiledi.", "Pictures of lines and their text from checked pages (at most 12 per page) go to the school’s database. They are used only to teach the program.", "Tekshirilgan betlardan qatorlar rasmi va matni (har betdan ko‘pi bilan 12 ta) maktab bazasiga yuboriladi va faqat dasturni o‘rgatishga ishlatiladi.", "Изображения строк и их текст с проверенных страниц (не более 12 со страницы) отправятся в базу школы. Они нужны только для обучения программы."),
 "sh_ok": L("Bul kitap yamasa basqa ashıq tekst, onda jeke maǵlıwmat (pasport, telefon, mánzil) joq", "This is a book or another public text, with no personal data (passports, phones, addresses)", "Bu kitob yoki boshqa ochiq matn, unda shaxsiy ma’lumot (pasport, telefon, manzil) yo‘q", "Это книга или другой открытый текст без личных данных (паспорт, телефон, адрес)"),
 "sh_go": L("Jiberiw", "Send", "Yuborish", "Отправить"), "sh_done": L("Raxmet! {n} qatar jiberildi.", "Thank you! Lines sent: {n}.", "Rahmat! {n} ta qator yuborildi.", "Спасибо! Отправлено строк: {n}."), "sh_old": L("Bul betler aldın jiberilgen.", "These pages were sent before.", "Bu betlar avval yuborilgan.", "Эти страницы уже отправлены."),
 "sh_none": L("Aldın keminde bir betti tekserildi dep belgileń.", "Mark at least one page as checked first.", "Avval kamida bitta betni tekshirildi deb belgilang.", "Сначала отметьте хотя бы одну страницу как проверенную."), "sh_lang": L("Házirshe tek qaraqalpaqsha kitaplar kerek.", "Only Karakalpak books are needed for now.", "Hozircha faqat qoraqalpoqcha kitoblar kerak.", "Пока нужны только каракалпакские книги."),
 "sh_login": L("Qatarlardı mektep xızmetkerleri jibere aladı. Aldın portalǵa kiriń.", "School staff can send lines. Sign in to the portal first.", "Qatorlarni maktab xodimlari yubora oladi. Avval portalga kiring.", "Отправлять строки могут сотрудники школы. Сначала войдите в портал."), "login": L("Portalǵa kiriw", "Sign in", "Portalga kirish", "Войти"),
 "sh_e_staff": L("Qatarlardı tek mektep xızmetkerleri jibere aladı.", "Only school staff can send lines.", "Qatorlarni faqat maktab xodimlari yubora oladi.", "Отправлять строки могут только сотрудники школы."), "sh_e_many": L("Búgin ushın jeterli. Erteń dawam etiń.", "That’s enough for today. Continue tomorrow.", "Bugunga yetarli. Ertaga davom eting.", "На сегодня достаточно. Продолжите завтра."), "sh_e_full": L("Orın toldı: kelesi úyretiwden keyin qaytadan kóriń.", "The store is full. Try again after the next training.", "Joy to‘ldi: keyingi o‘rgatishdan so‘ng qayta urinib ko‘ring.", "Хранилище заполнено. Попробуйте после следующего обучения."),
}


def body(i, up, sb, portal):
    data = json.dumps({"t": {**{k: v[i] for k, v in T.items()}, "lang": {k: v[i] for k, v in LANG.items()}}, "dir": "/files/kitap/", "v": VER, "sb": list(sb), "portal": portal,
                       "docx": "/portal/docx-write.js", "ttf": "/files/fonts/liberation-serif/LiberationSerif-Regular.ttf"}, ensure_ascii=False, separators=(",", ":")).replace("</", "<" + chr(92) + "/")
    t = lambda k: e(P[k][i])
    langs = "".join(f'<label><input type="radio" name="ktLang" value="{k}"><span>{e(v[i])}</span><i lang="{"ru" if k in ("rus", "kaa_cyrl") else "kaa"}">{SAMPLE[k]}</i></label>' for k, v in LANG.items())
    opts = "".join(f'<option value="{k}">{e(v[i])}</option>' for k, v in LANG.items())
    kinds = "".join(f'<button type="button" data-k="{k}"><b>{e(a[i])}</b><span>{e(b[i])}</span></button>' for k, a, b in KINDS)
    info = "".join(f'<section><h2>{e(h[i])}</h2><p>{e(p[i])}</p></section>' for h, p in INFO)
    return (f'{CSS}<div id="kt" class="kt"><p class="kt-free">{t("free")}</p><div id="ktDrop" class="kt-drop"><div class="kt-leaf l"><h2>{t("h")}</h2><p>{t("p")}</p><button type="button" class="kt-btn" id="ktPick">{t("pick")}</button>'
            f'<input id="ktFile" type="file" multiple accept=".pdf,image/jpeg,image/png,image/webp" hidden><p class="kt-stay">{t("stay")}</p></div>'
            f'<fieldset class="kt-leaf r" id="ktLangs"><legend>{t("which")}</legend>{langs}</fieldset></div>'
            f'<section id="ktShelf" class="kt-shelf" hidden><h2>{t("shelf")}</h2><ul id="ktBooks"></ul></section><div class="kt-info">{info}</div>'
            f'<p class="kt-models">{e(MODELS[i])} <a href="/files/kitap/kaa.traineddata.gz" download>kaa.traineddata ({e(MN[0][i])})</a>, <a href="/files/kitap/kaa_cyrl.traineddata.gz" download>kaa_cyrl.traineddata ({e(MN[1][i])})</a></p>'
            f'<div id="ktRead" class="kt-read" role="dialog" aria-modal="true" aria-label="Kitap" hidden><div class="kt-bar"><button type="button" id="ktBack" class="kt-back"><span aria-hidden="true">‹</span> {t("back")}</button><input id="ktTitle" aria-label="{t("name")}" spellcheck="false" maxlength="120"><div id="ktProg" aria-live="off"></div><button type="button" id="ktPause" class="kt-pause" hidden></button><select id="ktRelang" aria-label="{t("which")}">{opts}</select>'
            f'<div class="kt-menu"><button type="button" class="kt-btn w" id="ktSave" aria-expanded="false" aria-controls="ktKinds">{t("save")}</button><div id="ktKinds" hidden>{kinds}</div></div></div>'
            f'<div id="ktStrip" class="kt-strip"></div><div class="kt-tabs"><button type="button" id="ktTabT" aria-pressed="true">{t("tt")}</button><button type="button" id="ktTabP" aria-pressed="false">{t("tp")}</button></div>'
            f'<div class="kt-mid"><div id="ktScan" class="kt-scan"><div id="ktSheet" class="kt-sheet"><img id="ktPic" alt=""><div id="ktHl" class="kt-hl" hidden></div></div></div><select id="ktTwo" class="kt-two" aria-label="{t("many")}" hidden><option value="1">{t("one")}</option><option value="2">{t("two")}</option></select><div class="kt-zoom"><button type="button" id="ktZo" aria-label="{t("zo")}">−</button><button type="button" id="ktZi" aria-label="{t("zi")}">+</button></div></div>'
            f'<div class="kt-text"><div id="ktAbc" class="kt-abc" role="group" aria-label="{t("abc")}" hidden><button type="button" id="ktCy" aria-pressed="true">{t("cy")}</button><button type="button" id="ktLa" aria-pressed="false">{t("la")}</button></div><div id="ktLines" class="kt-lines"></div><div class="kt-foot"><p id="ktLeft"></p><button type="button" class="kt-btn quiet" id="ktCopy">{t("copy")}</button><button type="button" class="kt-btn quiet" id="ktNext">{t("next")}</button><button type="button" class="kt-btn" id="ktCheck"></button></div></div></div>'
            f'<div id="ktToast" class="kt-toast" role="status" hidden></div><dialog id="ktAsk" class="kt-ask"><h2></h2><p></p><label><input type="checkbox" id="ktTick"><span></span></label><div><button type="button" class="kt-btn quiet" id="ktNo">{t("no")}</button><button type="button" class="kt-btn" id="ktYes"></button></div></dialog></div>'
            f'<script id="kt-data" type="application/json">{data}</script><script src="/files/kitap/latin.js?v={VER}" defer></script><script src="/files/kitap/app.js?v={VER}" defer></script>')


CSS = """<style>
@font-face{font-family:"KT Serif";src:url(/files/kitap/PTF55F.woff2) format("woff2");font-display:swap}
@font-face{font-family:"KT Serif";src:url(/files/kitap/PTF75F.woff2) format("woff2");font-weight:700;font-display:swap}
.kt,.kt-read,.kt-ask,.kt-toast{--kt-sheet:light-dark(#fff,#12242c);--kt-fold:light-dark(#d5e0e5,#0a171d);--kt-desk:light-dark(#dde8ec,#0c1a20);--kt-strip:light-dark(#cbdae0,#0f2129);--kt-deep:#084a5e;--kt-wash:light-dark(#edf4f6,#1a313b);--kt-serif:"KT Serif",Georgia,serif}
.kt [hidden],.kt-read[hidden],.kt-read [hidden],.kt-ask [hidden],.kt-toast[hidden]{display:none!important}
.kt button,.kt-read button,.kt-ask button,.kt-toast button{font:inherit;color:inherit;border:0;background:none;cursor:pointer}
.kt-btn,.kt-read .kt-btn,.kt-ask .kt-btn,.kt .kt-btn{background:var(--teal);color:#fff;font-weight:600;padding:10px 20px;border-radius:4px;min-height:44px}
.kt .kt-btn:hover,.kt-read .kt-btn:hover,.kt-ask .kt-btn:hover{background:var(--kt-deep)}
.kt-read .kt-btn.quiet,.kt-ask .kt-btn.quiet{background:none;color:var(--teal);box-shadow:inset 0 0 0 1.5px var(--teal)}
.kt-read .kt-btn.quiet:hover,.kt-ask .kt-btn.quiet:hover{background:var(--kt-wash)}
.kt-ask .kt-btn:disabled{opacity:.45;cursor:default}
.kt-free{font:700 clamp(19px,2vw,23px)/1.3 var(--kt-serif);color:var(--ink);margin:0 0 18px}
.kt-drop{display:grid;grid-template-columns:1.12fr 1fr;perspective:2200px;border-bottom:7px solid var(--kt-strip);border-radius:0 0 6px 6px;margin:4px 0 0}
.kt-leaf{background:var(--kt-sheet);padding:clamp(22px,4vw,54px);margin:0;border:solid var(--line);transition:transform .35s cubic-bezier(.2,.7,.2,1)}
.kt-leaf.l{border-width:1px 0 0 1px;border-radius:6px 0 0 0;transform-origin:right;background:linear-gradient(90deg,transparent 84%,var(--kt-fold)),var(--kt-sheet)}
.kt-leaf.r{border-width:1px 1px 0 0;border-radius:0 6px 0 0;transform-origin:left;background:linear-gradient(270deg,transparent 84%,var(--kt-fold)),var(--kt-sheet)}
.kt-drop.over .l{transform:rotateY(12deg)}.kt-drop.over .r{transform:rotateY(-12deg)}
.kt-leaf h2{font:700 clamp(27px,3.1vw,42px)/1.14 var(--kt-serif);color:var(--ink);margin:0 0 14px}
.kt-leaf p{max-width:42ch;color:var(--soft)}.kt-leaf .kt-stay{margin:22px 0 0;font-size:15px}
.kt-leaf legend{float:left;width:100%;padding:0;font:700 20px var(--kt-serif);margin-bottom:8px}
.kt-leaf label{clear:both;display:flex;align-items:center;gap:12px;padding:8px 4px 8px 14px;min-height:46px;margin-left:-14px;border-left:3px solid transparent;cursor:pointer}
.kt-leaf label:hover{background:var(--kt-wash)}.kt-leaf label:has(:checked){border-color:var(--red);font-weight:600}
.kt-leaf input[type=radio]{accent-color:var(--red);width:18px;height:18px;margin:0;flex:none}
.kt-leaf i{margin-left:auto;font:400 20px var(--kt-serif);color:var(--soft);white-space:nowrap}
.kt-shelf{margin-top:42px}.kt-shelf h2{font-size:24px}.kt-shelf ul{list-style:none;padding:0;margin:0}
.kt-shelf li{display:flex;gap:16px;align-items:center;padding:12px 0;border-top:1px solid var(--line)}
.kt-cov{width:44px;height:60px;object-fit:cover;object-position:top;background:var(--kt-strip);flex:none}
.kt-shelf .kt-go{flex:1;text-align:left;padding:4px 0}.kt-go b{display:block;font:700 18px var(--kt-serif);overflow-wrap:anywhere}.kt-go span{color:var(--soft);font-size:15px}.kt-go:hover b{color:var(--teal);text-decoration:underline;text-underline-offset:3px}
.kt .kt-link,.kt-toast .kt-link{color:var(--teal);text-decoration:underline;text-underline-offset:3px;padding:10px 4px}
.kt-info{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,270px),1fr));gap:12px 44px;margin-top:46px}.kt-info h2{font-size:20px;margin-bottom:6px}
.kt-models{margin-top:22px;font-size:15px;color:var(--soft);max-width:none}
.kt-lock{overflow:hidden}
.kt-read{position:fixed;inset:0;z-index:2000;background:var(--kt-desk);color:var(--ink);display:grid;grid-template:auto minmax(0,1fr)/118px minmax(0,1.04fr) minmax(360px,1fr);font-size:16px;line-height:1.45}
.kt-bar{grid-column:1/-1;display:flex;align-items:center;gap:12px;padding:8px 14px;background:var(--kt-deep);color:#fff}
.kt-read .kt-back{padding:9px 12px 9px 8px;border-radius:4px;white-space:nowrap}.kt-read .kt-back:hover,.kt-bar select:hover{background:#ffffff24}
.kt-bar :focus-visible{outline:2px solid #fff;outline-offset:1px}
#ktTitle{flex:1;min-width:60px;font:700 18px var(--kt-serif);background:none;border:0;color:#fff;padding:7px 8px;border-radius:4px;text-overflow:ellipsis}#ktTitle:focus,#ktTitle:hover{background:#ffffff1c}
#ktProg{display:flex;align-items:center;gap:10px;font-size:15px;font-variant-numeric:tabular-nums}.kt-meter{width:100px;height:5px;background:#ffffff40;flex:none}.kt-meter i{display:block;height:100%;background:#fff}
.kt-read .kt-pause{color:#fff;border:1px solid #ffffff80;border-radius:4px;padding:7px 12px;white-space:nowrap;min-height:40px}.kt-read .kt-pause:hover{background:#ffffff24}
.kt-bar select{font:inherit;color:#fff;background:none;border:0;padding:9px 4px;border-radius:4px;max-width:200px}.kt-bar select option{color:#13232b;background:#fff}
.kt-read .kt-btn.w{background:#fff;color:var(--kt-deep)}.kt-read .kt-btn.w:hover{background:#e6f2f5}
.kt-menu{position:relative}#ktKinds{position:absolute;right:0;top:calc(100% + 8px);width:min(340px,92vw);background:var(--card);color:var(--ink);border-radius:4px;box-shadow:0 10px 34px #0007;padding:6px;z-index:5}
#ktKinds button{display:block;width:100%;text-align:left;padding:10px 12px;border-radius:3px}#ktKinds button:hover{background:var(--kt-wash)}#ktKinds b{display:block}#ktKinds span{display:block;color:var(--soft);font-size:14.5px;line-height:1.35}#ktKinds button:last-child{border-top:1px solid var(--line);margin-top:4px}
.kt-strip{overflow-y:auto;padding:12px 0;background:var(--kt-strip)}
.kt-strip button{display:block;width:76px;margin:0 auto 12px;padding:0;font-size:13.5px;color:var(--soft);font-variant-numeric:tabular-nums}.kt-th{display:block;height:104px;margin-bottom:3px;background:#fff center/cover no-repeat;position:relative}
.kt-strip .wait .kt-th{opacity:.45}.kt-strip [aria-current] .kt-th{box-shadow:0 0 0 3px var(--teal)}.kt-strip [aria-current]{color:var(--ink);font-weight:600}.kt-strip .ok .kt-th::after{content:"✓";position:absolute;right:0;bottom:0;background:var(--teal);color:#fff;font:700 14px/22px sans-serif;width:22px}
.kt-tabs{display:none}.kt-mid{position:relative}.kt-scan{position:absolute;inset:0;overflow:auto;padding:14px}.kt-sheet{position:relative;margin:auto;background:#fff}.kt-sheet img{display:block;width:100%}
.kt-hl{position:absolute;border:2px solid #a3202c;border-radius:3px;pointer-events:none}
.kt-zoom{position:absolute;top:12px;right:22px;display:flex;background:var(--card);border-radius:4px;box-shadow:0 1px 5px #0004}.kt-zoom button{width:44px;height:40px;font-size:20px;line-height:1}
.kt-two{position:absolute;top:12px;left:14px;height:40px;max-width:calc(100% - 150px);padding:0 8px;font:inherit;font-size:15px;color:var(--ink);background:var(--card);border:0;border-radius:4px;box-shadow:0 1px 5px #0004}
.kt-text{background:var(--card);display:grid;grid-template:auto minmax(0,1fr) auto/minmax(0,1fr)}.kt-text>.kt-lines{grid-row:2}.kt-text>.kt-foot{grid-row:3}
.kt-abc{display:flex;gap:4px;padding:6px 18px 0 30px;border-bottom:1px solid var(--line)}.kt-read .kt-abc button{padding:8px 12px 7px;min-height:42px;color:var(--soft);border-bottom:3px solid transparent;border-radius:0;font-size:15.5px}.kt-read .kt-abc button:hover{color:var(--teal)}.kt-read .kt-abc [aria-pressed=true]{color:var(--ink);border-color:var(--red);font-weight:600}
.kt-read.lat .kt-t{cursor:default}
.kt-lines{overflow-y:auto;padding:24px 30px 60px 36px;font:19px/1.5 var(--kt-serif)}
.kt-ln{border-left:3px solid transparent;margin-left:-17px;padding-left:14px}.kt-ln.gap{margin-top:1.05em}.kt-t{outline:0;padding:1px 0;min-height:1.5em;cursor:text;overflow-wrap:anywhere}
.kt-crop{height:0;background-repeat:no-repeat;background-color:#fff;transition:height .14s}
.kt-ln.cur{border-color:var(--red);background:var(--kt-wash);padding-top:8px;padding-bottom:8px;margin-top:8px;margin-bottom:8px}.kt-ln:not(.cur):hover{border-color:var(--kt-strip)}
.kt-t u{text-decoration:underline wavy var(--red) 1.5px;text-underline-offset:5px;text-decoration-skip-ink:none}
.kt-foot{display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding:10px 18px;border-top:1px solid var(--line)}.kt-foot p{flex:1 1 170px;margin:0;color:var(--soft);font-size:15px;line-height:1.3}.kt-foot p.bad{color:var(--red)}
.kt-empty{font:17px/1.5 Inter,sans-serif;color:var(--soft);max-width:34ch}
.kt-toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:2100;background:#13232b;color:#fff;padding:10px 18px;border-radius:4px;display:flex;gap:14px;align-items:center;width:max-content;max-width:min(640px,92vw)}.kt-toast .kt-link{color:#fff;white-space:nowrap}
.kt-ask{border:0;border-radius:5px;padding:24px 26px;max-width:min(460px,92vw);background:var(--card);color:var(--ink)}.kt-ask::backdrop{background:#0a171db0}.kt-ask h2{font:700 22px/1.25 var(--kt-serif);color:var(--ink);margin:0 0 8px}.kt-ask p{color:var(--soft);margin:0}.kt-ask label{display:flex;gap:10px;margin-top:16px;align-items:flex-start;cursor:pointer}.kt-ask input{width:20px;height:20px;flex:none;margin:2px 0 0;accent-color:var(--teal)}.kt-ask>div{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:10px;margin-top:22px}
@media(max-width:900px){.kt-read{grid-template:auto auto auto minmax(0,1fr)/minmax(0,1fr)}.kt-bar{flex-wrap:wrap;gap:4px 8px;padding:6px 10px}#ktProg{order:5;flex:1 1 44%;font-size:14px;min-height:40px}.kt-meter{width:auto;max-width:90px;flex:1}.kt-read .kt-pause{order:6;font-size:14px;padding:6px 9px}.kt-bar select{order:6;flex:0 1 auto;max-width:44%;font-size:14px}
.kt-strip{display:flex;overflow:auto hidden;padding:8px 8px 4px;gap:8px}.kt-strip button{width:46px;flex:none;margin:0;font-size:12px}.kt-th{height:58px}.kt-strip .ok .kt-th::after{font-size:11px;line-height:16px;width:16px}
.kt-tabs{display:flex;background:var(--card);border-bottom:1px solid var(--line)}.kt-tabs button{flex:1;padding:11px;border-radius:0;border-bottom:3px solid transparent}.kt-tabs [aria-pressed=true]{border-color:var(--red);font-weight:600}
.kt-mid,.kt-text{grid-area:4/1}.kt-read:not(.pic) .kt-mid,.kt-read.pic .kt-text{visibility:hidden}.kt-lines{padding:16px 14px 40px 26px;font-size:18px}.kt-abc{padding:2px 10px 0 14px}.kt-foot{padding:8px 10px;gap:8px}.kt-foot p{flex:1 1 100%}.kt-read .kt-foot .kt-btn{flex:1 1 0;min-width:min-content;padding:6px 6px;font-size:14.5px;line-height:1.25}}
@media(max-width:760px){.kt-drop{grid-template-columns:1fr}.kt-leaf.l{border-width:1px 1px 0;border-radius:6px 6px 0 0;background:var(--kt-sheet)}.kt-leaf.r{border-width:1px 1px 0;border-radius:0;background:var(--kt-sheet)}.kt-drop.over .kt-leaf{transform:none;background:var(--kt-wash)}}
@media(prefers-reduced-motion:reduce){.kt-leaf,.kt-crop{transition:none}}
</style>"""
