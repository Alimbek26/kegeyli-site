# News post about Kitap (page kitap/, _src/kitap.py): what it is, how teachers use it, how it was made. Prefix kpo-, own <style>, nothing in style.css.
# "We found no other" was checked on 26 Dec 2026: Tesseract models kaa-ml and a DeepSeek demo on Hugging Face, Azure and Google list kaa: never write that Kitap is the first or the only one.
# Pictures photos/news/kitap/ are real screenshots of the page with an invented text: never use a page of a real book here.
# The numbers (NUM) are words read wrong on pages the models had not seen, measured 26 Dec 2026: 4 pages of an old dictionary, 2 of a 1984 one,
# 2 of a modern one, 3 pages of an ordinary old book, 4 pages of a Latin spelling book. Measure again before changing them. Button names must match kitap.py.
L = lambda a, b, c, d: (a, b, c, d)
NUM = [
 (L("Eski sózlik, qıya háripler (kirill)", "Old dictionary with slanted letters (Cyrillic)", "Eski lug‘at, qiya harflar (kirill)", "Старый словарь с курсивом (кириллица)"), 51, 9),
 (L("1984-jılǵı sózlik (kirill)", "Dictionary of 1984 (Cyrillic)", "1984-yilgi lug‘at (kirill)", "Словарь 1984 года (кириллица)"), 29, 1),
 (L("Zamanagóy basılım (kirill)", "Modern print (Cyrillic)", "Zamonaviy nashr (kirill)", "Современное издание (кириллица)"), 5, 1),
 (L("Ápiwayı eski kitap (kirill)", "Ordinary old book (Cyrillic)", "Oddiy eski kitob (kirill)", "Обычная старая книга (кириллица)"), 9, 9),
 (L("Imla sózligi (latın)", "Spelling dictionary (Latin)", "Imlo lug‘ati (lotin)", "Орфографический словарь (латиница)"), 12, 4),
]
USE = [
 (L("Sabaqqa material tayarlaw", "Prepare lesson material", "Darsga material tayyorlash", "Подготовить материал к уроку"),
  L("Eski sabaqlıqtaǵı tekstti yamasa shınıǵıwdı qaytadan terip otırmaysız. Betti súwretke alıń, tekstin Word hújjetine ótkeriń hám óz klasıńızǵa beyimleń.",
    "You no longer retype a text or an exercise from an old textbook. Photograph the page, move the text into Word and adapt it for your class.",
    "Eski darslikdagi matn yoki mashqni qaytadan terib o‘tirmaysiz. Betni suratga oling, matnini Word hujjatiga o‘tkazing va o‘z sinfingizga moslang.",
    "Больше не нужно перепечатывать текст или упражнение из старого учебника. Сфотографируйте страницу, перенесите текст в Word и подстройте под свой класс.")),
 (L("Ádebiyat hám tariyx", "Literature and history", "Adabiyot va tarix", "Литература и история"),
  L("Internette joq kitaptan úzindi alıp, onı tarqatpa materialǵa, prezentaciyaǵa yamasa testke qosıń.",
    "Take an extract from a book that isn’t online and use it in a handout, a presentation or a test.",
    "Internetda yo‘q kitobdan parcha olib, uni tarqatma materialga, taqdimotga yoki testga qo‘shing.",
    "Возьмите отрывок из книги, которой нет в интернете, и вставьте его в раздатку, презентацию или тест.")),
 (L("Sózdi izlew", "Find a word", "So‘zni qidirish", "Найти слово"),
  L("Skandı izlew múmkin bolǵan PDF etip saqlań. Endi júzlegen betli kitaptan kerekli sózdi bir neshe sekundta tabasız.",
    "Save a scan as a searchable PDF. Then you can find a word in a book of hundreds of pages in seconds.",
    "Skanni qidiriladigan PDF qilib saqlang. Endi yuzlab betli kitobdan kerakli so‘zni bir necha soniyada topasiz.",
    "Сохраните скан как PDF с поиском. Тогда нужное слово в книге на сотни страниц находится за секунды.")),
 (L("Oqıwshılar joybarı", "A student project", "O‘quvchilar loyihasi", "Проект для учеников"),
  L("Klass birge bir kitaptıń betlerin tekseredi: hár oqıwshı óz betin súwret penen salıstıradı. Bul imlanı da, dıqqattı da shınıqtıradı.",
    "A class checks the pages of one book together: each student compares a page with its picture. It trains both spelling and attention.",
    "Sinf birgalikda bitta kitobning betlarini tekshiradi: har bir o‘quvchi o‘z betini surat bilan solishtiradi. Bu imloni ham, diqqatni ham mashq qildiradi.",
    "Класс вместе проверяет страницы одной книги: каждый сравнивает свою страницу со снимком. Это тренирует и орфографию, и внимание.")),
 (L("Kitapxana ushın", "For the library", "Kutubxona uchun", "Для библиотеки"),
  L("Tozıp baratırǵan sirek kitaplardıń teksti saqlanıp qaladı.",
    "The text of rare books that are falling apart is kept.",
    "To‘zib borayotgan noyob kitoblarning matni saqlanib qoladi.",
    "Текст редких книг, которые рассыпаются, сохранится.")),
]
STEPS = [
 L("<b>kegeyliqm.uz/kitap</b> betin telefonda yamasa kompyuterde ashıń. Dizimnen ótiw kerek emes.", "Open <b>kegeyliqm.uz/kitap</b> on a phone or a computer. You don’t need an account.", "<b>kegeyliqm.uz/kitap</b> sahifasini telefonda yoki kompyuterda oching. Ro‘yxatdan o‘tish shart emas.", "Откройте <b>kegeyliqm.uz/kitap</b> на телефоне или компьютере. Регистрация не нужна."),
 L("Kitaptıń tilin tańlań: qaraqalpaqsha kirill yamasa latın, ózbekshe, russha, inglisshe.", "Choose the language of the book: Karakalpak in Cyrillic or Latin letters, Uzbek, Russian or English.", "Kitob tilini tanlang: qoraqalpoqcha kirill yoki lotin, o‘zbekcha, ruscha, inglizcha.", "Выберите язык книги: каракалпакский (кириллица или латиница), узбекский, русский или английский."),
 L("«Fayldı tańlaw» túymesin basıp, PDF yamasa betlerdiń fotosın qosıń.", "Press “Choose a file” and add a PDF or photos of the pages.", "«Faylni tanlash» tugmasini bosib, PDF yoki betlarning suratini qo‘shing.", "Нажмите «Выбрать файл» и добавьте PDF или фото страниц."),
 L("Tekst súwrettiń janında payda boladı. Gúmanlı sózlerdiń astı qızıl menen sızıladı: «Keyingi gúmanlı sóz» túymesi sizi solarǵa alıp baradı.", "The text appears next to the picture. Doubtful words are underlined in red, and “Next doubtful word” takes you from one to the next.", "Matn surat yonida paydo bo‘ladi. Shubhali so‘zlarning tagiga qizil chiziladi: «Keyingi shubhali so‘z» tugmasi sizni ularga olib boradi.", "Текст появится рядом со снимком. Сомнительные слова подчёркнуты красным, кнопка «К сомнительному слову» ведёт от одного к другому."),
 L("«Nusqa alıw» túymesi menen tekstti kóshirip alıń yamasa «Saqlaw» arqalı Word, tekst faylı yaki izlew múmkin bolǵan PDF etip júklep alıń.", "Press “Copy page” and paste the text wherever you need it, or use “Save” to download a Word document, a text file or a searchable PDF.", "«Nusxa olish» tugmasi bilan matnni ko‘chirib oling yoki «Saqlash» orqali Word, matn fayli yoki qidiriladigan PDF qilib yuklab oling.", "Скопируйте текст кнопкой «Копировать» или через «Сохранить» скачайте документ Word, текстовый файл либо PDF с поиском."),
]
T = {
 "h_use": L("Muǵallimge qanday paydası bar", "What it does for a teacher", "O‘qituvchiga qanday foydasi bor", "Чем это полезно учителю"),
 "h_how": L("Qalay paydalanıladı", "How to use it", "Qanday foydalaniladi", "Как пользоваться"),
 "long": L("Úlken kitapqa kóp waqıt ketedi. Telefon qızıp ketse, «Toqtatıw» túymesin basıń, keyin «Dawam etiw» menen sol jerden baslaysız.", "A long book takes time. If your phone gets hot, press “Pause” and later “Resume” to carry on from the same place.", "Katta kitobga ko‘p vaqt ketadi. Telefon qizib ketsa, «To‘xtatish» tugmasini bosing, keyin «Davom etish» bilan o‘sha joydan boshlaysiz.", "Большая книга требует времени. Если телефон нагрелся, нажмите «Пауза», а потом «Продолжить»: чтение пойдёт с того же места."),
 "priv": L("Kitabıńız óz qurılmańızda qaladı: oqıw brauzerdiń ózinde boladı, fayl hesh jaqqa jiberilmeydi.", "Your book stays on your own device. The reading happens inside the browser, and the file is not sent anywhere.", "Kitobingiz o‘z qurilmangizda qoladi: o‘qish brauzerning o‘zida bo‘ladi, fayl hech qayerga yuborilmaydi.", "Книга остаётся на вашем устройстве: распознавание идёт в самом браузере, файл никуда не отправляется."),
 "cap": L("Kitap telefonda. Tańlanǵan qatardıń súwreti tekstiń ústinde turadı, sonlıqtan salıstırıw ańsat.", "Kitap on a phone. The picture of the chosen line stands above its text, so the two are easy to compare.", "Kitap telefonda. Tanlangan qatorning surati matn ustida turadi, shuning uchun solishtirish oson.", "Kitap на телефоне. Снимок выбранной строки стоит над текстом, поэтому их легко сравнить."),
 "h_tip": L("Jaqsı súwret — jaqsı tekst", "A good photo gives a good text", "Yaxshi surat — yaxshi matn", "Хорошее фото даёт хороший текст"),
 "tip": L(["Kitaptı stolǵa tegis qoyıń, ortasın basıń.", "Jarıq bir tegis tússin, qolıńızdıń sayası betke túspesin.", "Telefondı bettiń tuwrı ústinde qozǵaltpay uslań."],
          ["Lay the book flat on a table and press down the middle.", "Use even light, and keep the shadow of your hand off the page.", "Hold the phone still, straight above the page."],
          ["Kitobni stolga tekis qo‘ying, o‘rtasini bosing.", "Yorug‘lik bir tekis tushsin, qo‘lingizning soyasi betga tushmasin.", "Telefonni betning to‘g‘ri ustida qimirlatmay ushlang."],
          ["Положите книгу ровно на стол и прижмите середину.", "Свет должен быть ровным, без тени от руки.", "Держите телефон неподвижно, прямо над страницей."]),
 "h_num": L("Qanshelli durıs oqıydı", "How well it reads", "Qanchalik to‘g‘ri o‘qiydi", "Насколько точно читает"),
 "num": L("Baǵdarlama aldın kórmegen betlerdi oqıttıq hám qátelerdi sanadıq. Kestede 100 sózden neshewi qáte oqılǵanı kórsetilgen.", "We gave the program pages it had never seen and counted the mistakes. The table shows how many words in 100 were read wrong.", "Dasturga ilgari ko‘rmagan betlarni o‘qittik va xatolarni sanadik. Jadvalda 100 so‘zdan nechtasi xato o‘qilgani ko‘rsatilgan.", "Мы дали программе страницы, которых она раньше не видела, и посчитали ошибки. В таблице видно, сколько слов из 100 прочитано неверно."),
 "c1": L("Kitap túri", "Kind of book", "Kitob turi", "Тип книги"), "c2": L("Aldın", "Before", "Oldin", "Было"), "c3": L("Házir", "Now", "Hozir", "Стало"),
 "num2": L("Bul 15 betlik kishi sınaw, durıs tekst Claude járdeminde tayarlandı. Sizdiń kitabıńızda nátiyje basqasha bolıwı múmkin, sonlıqtan áhmiyetli tekstti paydalanbastan aldın oqıp shıǵıń.", "This was a small test of 15 pages, and the correct text was prepared with the help of Claude. Your book may give a different result, so read an important text through before you use it.", "Bu 15 betlik kichik sinov, to‘g‘ri matn Claude yordamida tayyorlandi. Sizning kitobingizda natija boshqacha bo‘lishi mumkin, shuning uchun muhim matnni ishlatishdan oldin o‘qib chiqing.", "Это небольшая проверка на 15 страницах, верный текст готовили с помощью Claude. С вашей книгой результат может быть другим, поэтому важный текст перечитайте перед использованием."),
 "h_made": L("Biz onı qalay isledik", "How we made it", "Biz uni qanday qildik", "Как мы это сделали"),
 "made": L(["Tekst oqıytuǵın Tesseract baǵdarlaması ashıq hám biypul, biraq onıń standart toplamında qaraqalpaq tili joq. Kóp qáteler ózimizdiń háriplerde boldı: kirillde қ, ң, ҳ, ғ, latında ǵ, ń, ı.",
            "Sonlıqtan biz eki model úyrettik: birewi kirill, birewi latın jazıwı ushın. Aldın kompyuterde mıńlaǵan qatar sızıp, olardı eskirgen qaǵazǵa uqsatıp buzdıq. Soń haqıyqıy kitaplardıń skanlarına óttik.",
            "Eń paydalı usıl ápiwayı boldı. Baǵdarlama kitaptı oqıydı, biz ol gúmanlanǵan qatarlardı súwret penen salıstırıp dúzetemiz, al ol sol dúzetiwlerden úyrenedi. Usılay mıńnan aslam qatar dúzetildi.",
            "Joybardı mektep másláhátshisi Alımbek Jumamuratov basladı hám basqardı. Baǵdarlama hám modeller Claude jasalma intellektiniń járdeminde islendi."],
           ["Tesseract, the program that reads the text, is free and open, but its standard set does not include Karakalpak. Most mistakes were in our own letters: қ, ң, ҳ, ғ in Cyrillic and ǵ, ń, ı in Latin.",
            "So we trained two models, one for each alphabet. First we drew thousands of lines on a computer and spoiled them to look like old paper. Then we moved on to scans of real books.",
            "The method that helped most was simple. The program reads a book, we compare the lines it doubts with the picture and correct them, and it learns from those corrections. More than a thousand lines were corrected this way.",
            "The project was started and led by our school counsellor, Alımbek Jumamuratov. The program and the models were made with the help of Claude, an artificial intelligence."],
           ["Matn o‘qiydigan Tesseract dasturi ochiq va bepul, lekin uning standart to‘plamida qoraqalpoq tili yo‘q. Ko‘p xatolar o‘zimizning harflarda bo‘ldi: kirillda қ, ң, ҳ, ғ, lotinda ǵ, ń, ı.",
            "Shuning uchun biz ikkita model o‘rgatdik: biri kirill, biri lotin yozuvi uchun. Avval kompyuterda minglab qator chizib, ularni eskirgan qog‘ozga o‘xshatib buzdik. Keyin haqiqiy kitoblarning skanlariga o‘tdik.",
            "Eng foydali usul oddiy bo‘ldi. Dastur kitobni o‘qiydi, biz u shubhalangan qatorlarni surat bilan solishtirib tuzatamiz, u esa shu tuzatishlardan o‘rganadi. Shu tariqa mingdan ortiq qator tuzatildi.",
            "Loyihani maktab maslahatchisi Alimbek Jumamuratov boshladi va boshqardi. Dastur va modellar Claude sun’iy intellekti yordamida qilindi."],
           ["Программа Tesseract, которая читает текст, открытая и бесплатная, но каракалпакского языка в её стандартном наборе нет. Больше всего ошибок было в наших собственных буквах: қ, ң, ҳ, ғ в кириллице и ǵ, ń, ı в латинице.",
            "Поэтому мы обучили две модели, по одной для каждого алфавита. Сначала нарисовали на компьютере тысячи строк и испортили их под старую бумагу. Потом перешли к сканам настоящих книг.",
            "Больше всего помог простой способ. Программа читает книгу, мы сверяем со снимком строки, в которых она сомневается, и исправляем их, а она учится на этих исправлениях. Так исправлено больше тысячи строк.",
            "Проект начал и вёл школьный консультант Алимбек Жумамуратов. Программа и модели сделаны с помощью искусственного интеллекта Claude."]),
 "h_not": L("Házirshe neni jaqsı isley almaydı", "What it can’t do well yet", "Hozircha nimani yaxshi qila olmaydi", "Что пока получается плохо"),
 "not": L("Qoljazbanı, formulalardı hám arab jazıwın oqımaydı. Bulanıq foto hám qalıń kitaptıń ortasındaǵı iyilgen qatarlar da qıyın. Bunı jaqsılawdı dawam etemiz.", "It doesn’t read handwriting, formulas or Arabic script. Blurry photos are hard for it, and so are lines that bend in the middle of a thick book. We are still working on that.", "Qo‘lyozma, formulalar va arab yozuvini o‘qimaydi. Xira surat va qalin kitobning o‘rtasidagi egilgan qatorlar ham qiyin. Buni yaxshilashda davom etamiz.", "Рукописный текст, формулы и арабскую графику она не читает. Трудны и размытые фото, и строки, которые изгибаются у середины толстой книги. Над этим мы ещё работаем."),
 "copy": L("Kitaptıń avtorlıq huqıqın esten shıǵarmań: tolıq kitaptı internetke qoyıw ushın avtordıń yamasa baspanıń ruqsatı kerek.", "Remember the author’s rights: to put a whole book online, you need permission from the author or the publisher.", "Mualliflik huquqini unutmang: butun kitobni internetga qo‘yish uchun muallif yoki nashriyotning ruxsati kerak.", "Помните об авторском праве: чтобы выложить книгу целиком в интернет, нужно разрешение автора или издательства."),
 "h_help": L("Bizge járdem beriń", "Help us make it better", "Bizga yordam bering", "Помогите нам"),
 "help": L("Bir betti sınap kóriń hám qaysı sózler qáte oqılǵanın usı jańalıqtıń astındaǵı pikirlerde jazıń. Paydalı bolsa, kásipleslerińizge jiberiń.", "Try one page and tell us in the comments below which words were read wrong. If you find it useful, send it to your colleagues.", "Bitta betni sinab ko‘ring va qaysi so‘zlar xato o‘qilganini shu yangilik ostidagi izohlarda yozing. Foydali bo‘lsa, hamkasblaringizga yuboring.", "Попробуйте одну страницу и напишите в комментариях ниже, какие слова прочитаны неверно. Если пригодилось, отправьте коллегам."),
}
CSS = """<style>
.kpo{margin:0}.kpo h2{margin:46px 0 12px;font-size:clamp(23px,3vw,29px)}.kpo p{max-width:68ch}
.kpo dl{margin:0;border-top:1px solid var(--line)}.kpo dl>div{display:grid;grid-template-columns:minmax(150px,210px) 1fr;gap:6px 28px;padding:16px 0;border-bottom:1px solid var(--line)}.kpo dt{font-weight:700}.kpo dd{margin:0}
.kpo-how{display:grid;grid-template-columns:1fr minmax(200px,250px);gap:20px 40px;align-items:start}.kpo-how ol{margin:0;padding-left:26px}.kpo-how li{padding:0 0 14px 6px}.kpo-how li::marker{font-weight:700;color:var(--teal)}
.kpo figure{margin:0}.kpo figure img{width:100%;height:auto;border:1px solid var(--line);border-radius:6px;display:block}.kpo figcaption{font-size:15px;color:var(--soft);margin-top:8px;line-height:1.4}
.kpo table{width:100%;border-collapse:collapse;margin:16px 0;font-variant-numeric:tabular-nums}.kpo th,.kpo td{padding:11px 8px 11px 0;border-bottom:1px solid var(--line);text-align:left}.kpo th:not(:first-child),.kpo td:not(:first-child){text-align:right;width:86px}.kpo thead th{font-weight:600;color:var(--soft);font-size:15px}.kpo tbody th{font-weight:400}.kpo td:last-child{font-weight:700;color:var(--teal);font-size:20px}
@media(max-width:680px){.kpo dl>div{grid-template-columns:1fr}.kpo-how{grid-template-columns:1fr}.kpo figure{max-width:260px;margin:0 auto}}
</style>"""


def block(i, href, up):
    t = lambda k: T[k][i]; p = lambda x: f"<p>{x}</p>"
    use = "".join(f"<div><dt>{a[i]}</dt><dd>{b[i]}</dd></div>" for a, b in USE)
    rows = "".join(f'<tr><th scope="row">{a[i]}</th><td>{b}</td><td>{c}</td></tr>' for a, b, c in NUM)
    return (f'{CSS}<div class="kpo"><h2>{t("h_use")}</h2><dl>{use}</dl>'
            f'<h2>{t("h_how")}</h2><div class="kpo-how"><div><ol>{"".join(f"<li>{s[i]}</li>" for s in STEPS)}</ol>{p(t("long"))}{p(t("priv"))}</div>'
            f'<figure><img src="{up}photos/news/kitap/phone.jpg" width="780" height="1560" alt="{t("cap")}" loading="lazy"><figcaption>{t("cap")}</figcaption></figure></div>'
            f'<h2>{t("h_tip")}</h2><ul>{"".join(f"<li>{x}</li>" for x in t("tip"))}</ul>'
            f'<h2>{t("h_num")}</h2>{p(t("num"))}<table><thead><tr><th scope="col">{t("c1")}</th><th scope="col">{t("c2")}</th><th scope="col">{t("c3")}</th></tr></thead><tbody>{rows}</tbody></table>{p(t("num2"))}'
            f'<h2>{t("h_made")}</h2>{"".join(map(p, t("made")))}<h2>{t("h_not")}</h2>{p(t("not"))}{p(t("copy"))}<h2>{t("h_help")}</h2>{p(t("help"))}</div>')


POST = dict(date="2026-12-26", slug="2026-12-26-kitap-skannan-tekst", tag="project", photo="news/kitap/hero.jpg", featured=True, html=block,
 link="kitap/", link_t=L("Kitaptı ashıw", "Open Kitap", "Kitapni ochish", "Открыть Kitap"),
 card=L("Kitap: skan hám fotodan qaraqalpaqsha tekst", "Kitap: Karakalpak text from scans and photos", "Kitap: skan va suratdan qoraqalpoqcha matn", "Kitap: каракалпакский текст из сканов и фото"),
 title=L("Kitap: qaraqalpaqsha kitaptıń skanın yamasa fotosın tekstke aylandıratuǵın biypul qural",
         "Kitap: a free tool that turns scans and photos of Karakalpak books into text",
         "Kitap: qoraqalpoqcha kitob skani yoki suratini matnga aylantiradigan bepul vosita",
         "Kitap: бесплатный инструмент, который превращает сканы и фото каракалпакских книг в текст"),
 text=L("Eski kitaptan bir betti kompyuterge ótkeriw ushın onı qoldan terip shıǵıwǵa tuwra keletuǵın edi. Endi betti súwretke alıw jeterli: mektebimizdiń saytındaǵı Kitap quralı onı ózi oqıydı hám tayar tekst beredi.\n\n"
        "Kitap qaraqalpaq tilin kirill hám latın jazıwında oqıydı. Ol biypul, telefonda da, kompyuterde de isleydi. Onı hámme paydalana aladı: muǵallim, oqıwshı, kitapxanashı, ata-ana.\n\n"
        "Qaraqalpaq tili ushın bunday qurallar júdá az. Programmistler jaratqan bir neshe model bar, biraq brauzerde ashılatuǵın, eki jazıwdı da oqıytuǵın hám tekstti súwrettiń janında dúzetiwge bolatuǵın basqa biypul quraldı biz tappadıq. Kitap usı bos orındı toltırıw ushın mektebimizde islendi.",
        "To move a page of an old book onto a computer, you used to have to type it by hand. Now a photo is enough. Kitap, a tool on our school’s website, reads the page by itself and gives you the text.\n\n"
        "Kitap reads Karakalpak in both Cyrillic and Latin letters. It is free and works on phones and computers. Anyone can use it: teachers, students, librarians and parents.\n\n"
        "Tools like this are rare for Karakalpak. Developers have published a few models, but we found no other free tool that opens in a browser, reads both alphabets and lets you correct the text next to the picture. We made Kitap at our school to fill that gap.",
        "Eski kitobdan bir betni kompyuterga o‘tkazish uchun uni qo‘lda terib chiqishga to‘g‘ri kelardi. Endi betni suratga olish kifoya: maktabimiz saytidagi Kitap vositasi uni o‘zi o‘qiydi va tayyor matn beradi.\n\n"
        "Kitap qoraqalpoq tilini kirill va lotin yozuvida o‘qiydi. U bepul, telefonda ham, kompyuterda ham ishlaydi. Undan hamma foydalana oladi: o‘qituvchi, o‘quvchi, kutubxonachi, ota-ona.\n\n"
        "Qoraqalpoq tili uchun bunday vositalar juda kam. Dasturchilar yaratgan bir nechta model bor, lekin brauzerda ochiladigan, ikkala yozuvni ham o‘qiydigan va matnni surat yonida tuzatish mumkin bo‘lgan boshqa bepul vositani biz topmadik. Kitap shu bo‘shliqni to‘ldirish uchun maktabimizda yaratildi.",
        "Раньше, чтобы перенести страницу старой книги в компьютер, её приходилось набирать вручную. Теперь достаточно фотографии: инструмент Kitap на сайте нашей школы сам прочитает страницу и выдаст готовый текст.\n\n"
        "Kitap читает каракалпакский язык и в кириллице, и в латинице. Он бесплатный, работает на телефоне и на компьютере. Пользоваться им может каждый: учитель, ученик, библиотекарь, родитель.\n\n"
        "Для каракалпакского языка таких инструментов очень мало. Разработчики опубликовали несколько моделей, но другого бесплатного инструмента, который открывается в браузере, читает оба алфавита и позволяет править текст рядом со снимком, мы не нашли. Kitap сделан в нашей школе, чтобы заполнить этот пробел."))
