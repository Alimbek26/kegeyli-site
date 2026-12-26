# "Resources" on the home page: one school folder with tabs (websites, tools, exams, books, video and music). Prefix `rs-`.
# The menu stays as it is: new useful things go HERE. To add one: a line in the right tab of TABS (an icon from IC, or draw a new one).
#   address without "http" = a page of this site (same language), otherwise an outside site (opens in a new tab, its name is shown).
# Keep about six lines in a tab; the full list of websites is websites/ (websites.py), linked under the tabs (MORE). Outside links were opened and checked on 26 Dec 2026: check them again each term.
# Icons: 48×48, line = currentColor, ONE amber part each. Colours are written in the drawing, not in classes, because slim.py
# turns drawings into shared icons. No logos of other organisations.
import html as _html

L = lambda a, b, c, d: (a, b, c, d)
e = _html.escape
H = L("Resurslar", "Resources", "Resurslar", "Ресурсы")
P = L("Oqıwǵa kerekli saytlar, qurallar, kitaplar hám videolar bir jerde.", "Websites, tools, books and videos for your studies, in one place.",
      "O‘qishga kerakli saytlar, vositalar, kitoblar va videolar bir joyda.", "Сайты, инструменты, книги и видео для учёбы в одном месте.")
NEW = L("jańa bette ashıladı", "opens in a new tab", "yangi oynada ochiladi", "откроется в новой вкладке")
A = 'fill="#f2b230" stroke="none"'

IC = {
 "form": f'<path {A} d="M30 27h12v16l-6-4-6 4z"/><path d="M27 41H9V5h20l8 8v10M28 5v9h9M15 19h14M15 26h10M15 33h8"/>',
 "advice": f'<path {A} d="M20 19h23v17h-5v7l-7-7H20z"/><path d="M14 29H9l-4 5V7h28v7M12 14h14M12 21h4M27 25h9M27 30h6"/>',
 "gov": f'<path {A} d="M24 4 43 16H5z"/><path d="M9 21v15M19 21v15M29 21v15M39 21v15M5 36h38M3 43h42"/>',
 "school": f'<path {A} d="M24 4h13l-4 4 4 4H24z"/><path d="M24 4v14M6 43V27l18-9 18 9v16M3 43h42M19 43V33h10v10M12 32h1M35 32h1"/>',
 "magnet": f'<path {A} d="M7 6h11v9H7zM30 6h11v9H30z"/><path d="M7 6h11v19a6 6 0 0 0 12 0V6h11v19a17 17 0 0 1-34 0zM7 15h11M30 15h11"/>',
 "abc": f'<path {A} d="M29 26h15v13h-4v5l-5-5h-6z"/><path d="M5 33 14 8l9 25M8.500 24h11M27 8h14M27 15h14M27 22h8"/>',
 "gauge": f'<path {A} d="M24 32 34 15l-5 20a5 5 0 1 1-5-3z"/><path d="M8 40a20 20 0 1 1 32 0M24 8v5M8.500 21l4.500 2M4 40h12M32 40h12"/>',
 "sheet": f'<circle {A} cx="19" cy="17" r="3.500"/><circle {A} cx="33" cy="26" r="3.500"/><circle {A} cx="26" cy="35" r="3.500"/><path d="M7 4h34v40H7zM12 17h.1M12 26h.1M12 35h.1M14 9h12"/><circle cx="26" cy="17" r="2.500"/><circle cx="33" cy="17" r="2.500"/><circle cx="19" cy="26" r="2.500"/><circle cx="26" cy="26" r="2.500"/><circle cx="19" cy="35" r="2.500"/><circle cx="33" cy="35" r="2.500"/>',
 "coins": f'<ellipse {A} cx="17" cy="14" rx="12" ry="5.500"/><path d="M5 14v20c0 3 5.400 5.500 12 5.500M29 14v5M5 24c0 3 5.400 5.500 12 5.500M5 14c0 3 5.400 5.500 12 5.500 2.500 0 4.800-.4 6.700-1"/><ellipse cx="32" cy="29" rx="11" ry="5"/><path d="M21 29v9c0 2.800 5 5 11 5s11-2.200 11-5v-9"/>',
 "glass": f'<path {A} d="M17 14h14l-7 9zM15 40c0-6 5-9 9-9s9 3 9 9z"/><path d="M10 4h28M10 44h28M13 4v7c0 7 11 9 11 13S13 30 13 37v7M35 4v7c0 7-11 9-11 13s11 6 11 13v7"/>',
 "cal": f'<path {A} d="M27 27h9v9h-9z"/><path d="M6 9h36v34H6zM6 18h36M15 4v9M33 4v9M13 25h5M13 34h5"/>',
 "flask": f'<path {A} d="M15 29h18l6 11a2 2 0 0 1-2 3H11a2 2 0 0 1-2-3z"/><path d="M17 4h14M19 4v15L8 39a3 3 0 0 0 3 5h26a3 3 0 0 0 3-5L29 19V4M24 11h5"/><circle cx="22" cy="36" r="1.500"/>',
 "laptop": f'<path {A} d="M17 20l5 5 10-11 3 3-13 14-8-8z"/><path d="M8 8h32v26H8zM3 34h42l-3 7H6z"/>',
 "steps": f'<path {A} d="M33 15h10v28H33z"/><path d="M5 43V34h9.500v9M14.500 34v-7H24v16M24 27v-7h9M3 43h42M6 23 20 9M12 8h9v9"/>',
 "sign": f'<path {A} d="M10 8h25l7 6-7 6H10z"/><path d="M24 3v5M24 20v4M38 24H13l-7 6 7 6h25zM24 36v9M17 45h14"/>',
 "phones": f'<path {A} d="M5 27h9v15H9a4 4 0 0 1-4-4zM34 27h9v11a4 4 0 0 1-4 4h-5z"/><path d="M5 30v-7a19 19 0 0 1 38 0v7M20 28v8M24 24v16M28 28v8"/>',
 "mic": f'<rect {A} x="17" y="4" width="14" height="24" rx="7"/><path d="M10 21a14 14 0 0 0 28 0M24 35v9M16 44h16M27 11h4M27 17h4"/>',
 "target": f'<circle {A} cx="22" cy="26" r="6"/><circle cx="22" cy="26" r="18"/><path d="M22 14.500A11.500 11.500 0 1 0 33.500 26M22 26 38 10M36 5v7h7l-5 5h-7v-7z"/>',
 "shelf": f'<path {A} d="M27 10.500l7-2.500 9 25-7 2.500z"/><path d="M5 7h8v29H5zM13 12h9v24h-9zM5 13h8M13 18h9M13 30h9M3 36h42M8 36v7M40 36v7"/>',
 "bolt": f'<path {A} d="M29 11 14 29h9l-4 13 16-19h-9z"/><path d="M21 5H8v38h6M33 5h7v38H25M8 11h9"/>',
 "book": f'<path {A} d="M31 8h7v15l-3.500-3L31 23z"/><path d="M24 13C19 8 11 8 4 9v30c7-1 15-1 20 4 5-5 13-5 20-4V9c-2-.3-4-.5-6-.5M31 9c-3 .7-5 2-7 4v30M10 18c3 0 6 .3 8 1.500M10 26c3 0 6 .3 8 1.500"/>',
 "card": f'<path {A} d="M4 13h33v7H4z"/><path d="M37 24V9H4v25h16M10 27h8"/><path d="M34 30c-3-2.500-7-2.500-11-2v14c4-.5 8-.5 11 2 3-2.500 7-2.500 11-2V28c-4-.5-8-.5-11 2zM34 30v14"/>',
 "quill": f'<path {A} d="M42 4C24 6 14 17 13 33c14 0 24-9 29-29z"/><path d="M33 13C23 20 15 29 9 42M21 24h9M17 44h25M5 44h4"/>',
 "lamp": f'<path {A} d="M17 5h14l7 16H10z"/><path d="M24 21v19M15 44h18M24 40c-4 0-7 1.500-7 4M24 40c4 0 7 1.500 7 4M31 21v7M6 28l3-2M42 28l-3-2M31 31h.1"/>',
 "dutar": f'<path {A} d="M20 24c5 1 6 4 5 8-1 7-6 12-12 12-5 0-8-4-7-9 1-6 7-12 14-11z"/><path d="M20 27 41 6M23 30 44 9M38 3l7 7M34 9l5 5M29 14l5 5M13 34l3 3M20 27l-7 7M23 30l-7 7"/>',
 "screen": f'<path {A} d="M19 13v14l12-7z"/><path d="M4 6h40v28H4zM24 34v5M12 43h24"/><circle cx="24" cy="41" r="2.500"/>',
 "clap": f'<path {A} d="M4 13 39 4l2 7L6 20z"/><path d="M6 20h37v23H6zM13 11l5 6M22 8.500l5 6M31 6l5 6M13 29h18M13 35h11"/>',
 "rocket": f'<path {A} d="M18 35h12l-6 11z"/><path d="M24 3c8 6 10 15 8 29H16C14 18 16 9 24 3zM16 22l-8 8v8l8-6M32 22l8 8v8l-8-6"/><circle cx="24" cy="17" r="4"/>',
 "scan": f'<path {A} d="M12 21h24v6H12z"/><path d="M10 4h20l8 8v11M10 4v19M30 4v8h8M3 24h42M10 28v16h28V28M16 34h16M16 39h11M16 13h8"/>',
 "notes": f'<ellipse {A} cx="15" cy="37" rx="6.500" ry="5"/><ellipse {A} cx="35" cy="32" rx="6.500" ry="5"/><path d="M21.500 37V10l20-5v27M21.500 17l20-5M4 12h11M4 19h11M4 26h8"/>',
 "board": f'<path {A} d="M31 35h9v5h-9z"/><path d="M4 6h40v29H4zM11 28V13M11 28h24M13 24c6 0 7-9 19-10M10 40h16"/>',
}

# (address, icon, name, one line)
S = lambda x: (x, x, x, x)
TABS = [
 ("web", L("Saytlar", "Websites", "Saytlar", "Сайты"), [
  ("https://www.commonapp.org", "form", S("Common App"), L("AQSh universitetlerine arza beriw", "Apply to universities in the US", "AQSH universitetlariga ariza berish", "Заявки в университеты США")),
  ("https://educationusa.state.gov", "advice", S("EducationUSA"), L("AQShta oqıw boyınsha rásmiy másláhát", "Official advice on studying in the US", "AQSHda o‘qish bo‘yicha rasmiy maslahat", "Официальные советы об учёбе в США")),
  ("https://phet.colorado.edu/uz/", "magnet", S("PhET"), L("Fizika, ximiya hám matematika simulyaciyaları", "Physics, chemistry and maths simulations", "Fizika, kimyo va matematika simulyatsiyalari", "Симуляции по физике, химии и математике")),
  ("https://learnenglishteens.britishcouncil.org", "abc", S("LearnEnglish Teens"), L("Óspirimler ushın inglis tili shınıǵıwları", "English practice for teenagers", "O‘smirlar uchun ingliz tili mashqlari", "Английский для подростков")),
  ("https://my.gov.uz", "gov", S("my.gov.uz"), L("Mámleketlik xızmetler", "Government services", "Davlat xizmatlari", "Государственные услуги")),
  ("https://ariza.piima.uz", "school", S("ariza.piima.uz"), L("Qánigelestirilgen mekteplerge arza", "Apply to specialized schools", "Ixtisoslashtirilgan maktablarga ariza", "Заявки в специализированные школы")),
 ]),
 ("tools", L("Qurallar", "Tools", "Vositalar", "Инструменты"), [
  ("abroad/gpa/", "gauge", L("GPA kalkulyatorı", "GPA calculator", "GPA kalkulyator", "Калькулятор GPA"), L("5 ballıq bahalardı 4.0 shkalasına ótkeriw", "Turn 5-point grades into a 4.0 GPA", "5 ballik baholarni 4.0 shkalaga o‘tkazish", "Перевод пятибалльных оценок в шкалу 4.0")),
  ("dtm/", "sheet", L("DTM ball kalkulyatorı", "DTM score calculator", "DTM ball kalkulyatori", "Калькулятор баллов DTM"), L("Test ballıńızdı esaplań", "Work out your test score", "Test balingizni hisoblang", "Посчитайте свой балл за тест")),
  ("abroad/calculator/", "coins", L("Qárejet kalkulyatorı", "Cost calculator", "Xarajat kalkulyatori", "Калькулятор расходов"), L("Shet elde oqıw qansha turadı", "What studying abroad costs", "Xorijda o‘qish qancha turadi", "Сколько стоит учёба за рубежом")),
  ("abroad/calendar/", "cal", L("Múddetler kalendarı", "Deadline calendar", "Muddatlar kalendari", "Календарь дедлайнов"), L("Universitet hám stipendiya múddetleri", "University and scholarship deadlines", "Universitet va stipendiya muddatlari", "Сроки университетов и стипендий")),
  ("study/", "glass", L("Oqıw taymeri", "Study timer", "O‘qish taymeri", "Таймер учёбы"), L("Dıqqat penen oqıw hám tánepis", "Focused study with breaks", "Diqqat bilan o‘qish va tanaffus", "Учёба с перерывами")),
  ("lab/", "flask", L("STEM laboratoriya", "STEM lab", "STEM laboratoriya", "STEM-лаборатория"), L("Dvigatel hám elektr shınjırı simulyatorları", "Engine and electric circuit simulators", "Dvigatel va elektr zanjiri simulyatorlari", "Симуляторы двигателей и электроцепей")),
  ("kitap/", "scan", L("Kitap: skannan tekst", "Kitap: text from scans", "Kitap: skandan matn", "Kitap: текст из скана"), L("Qaraqalpaqsha kitaptıń skanın tekstke aylandırıw", "Turn a scanned Karakalpak book into text", "Qoraqalpoqcha kitob skanini matnga aylantirish", "Превратить скан каракалпакской книги в текст")),
 ]),
 ("exams", L("Imtixanlar", "Exams", "Imtihonlar", "Экзамены"), [
  ("https://satsuite.collegeboard.org/sat/practice-preparation", "laptop", L("SAT rásmiy testleri", "Official SAT practice", "SAT rasmiy testlari", "Официальные тесты SAT"), L("Bluebook baǵdarlamasında tolıq testler", "Full-length tests in Bluebook", "Bluebook dasturida to‘liq testlar", "Полные тесты в приложении Bluebook")),
  ("https://www.khanacademy.org/sat", "steps", S("Khan Academy SAT"), L("SATqa qádemme-qádem tayarlıq", "Prepare for the SAT step by step", "SATga bosqichma-bosqich tayyorgarlik", "Пошаговая подготовка к SAT")),
  ("abroad/sat/", "sign", L("SAT qollanbası", "SAT guide", "SAT qo‘llanmasi", "Гид по SAT"), L("Test qalay ótedi hám neden baslaw kerek", "How the test works and where to start", "Test qanday o‘tadi va nimadan boshlash kerak", "Как проходит тест и с чего начать")),
  ("https://ielts.org/take-a-test/preparation-resources/sample-test-questions", "phones", L("IELTS test úlgileri", "IELTS sample questions", "IELTS test namunalari", "Примеры заданий IELTS"), L("Tórt bólim boyınsha tapsırmalar", "Tasks for all four parts", "To‘rt bo‘lim bo‘yicha topshiriqlar", "Задания по всем четырём частям")),
  ("ielts/", "mic", S("IELTS"), L("Mekteptiń IELTS beti", "The school’s IELTS page", "Maktabning IELTS sahifasi", "Школьная страница об IELTS")),
  ("https://my.uzbmb.uz/", "target", S("my.uzbmb.uz"), L("Diagnostikalıq testler hám nátiyjeler", "Diagnostic tests and results", "Diagnostik testlar va natijalar", "Диагностические тесты и результаты")),
 ]),
 ("books", L("Kitaplar", "Books", "Kitoblar", "Книги"), [
  ("library/", "shelf", L("Mektep kitapxanası", "School library", "Maktab kutubxonasi", "Школьная библиотека"), L("Kitaptı tabıń hám portalda sorań", "Find a book and ask for it in the portal", "Kitobni toping va portalda so‘rang", "Найдите книгу и закажите на портале")),
  ("adebiyat/", "quill", L("Qaraqalpaq ádebiyatı", "Karakalpak literature", "Qoraqalpoq adabiyoti", "Каракалпакская литература"), L("Kitaplardıń tolıq teksti, latınsha hám kirillshe", "Whole books to read, in Latin and Cyrillic", "Kitoblarning to‘liq matni, lotincha va kirillcha", "Полные тексты книг, на латинице и кириллице")),
  ("jildirim/", "bolt", L("«Jıldırım» jurnalı", "Jıldırım magazine", "«Jıldırım» jurnali", "Журнал «Жылдырым»"), L("Mektebimizdiń jurnalı, barlıq sanları", "Every issue of our school magazine", "Maktabimiz jurnali, barcha sonlari", "Все номера школьного журнала")),
  ("articles/", "lamp", L("Maqalalar", "Articles", "Maqolalar", "Статьи"), L("Oqıwshı hám muǵallimler ushın qollanbalar", "Guides for students and teachers", "O‘quvchi va o‘qituvchilar uchun qo‘llanmalar", "Руководства для учеников и учителей")),
  ("https://openstax.org/subjects", "book", S("OpenStax"), L("Biypul sabaqlıqlar, inglis tilinde", "Free textbooks in English", "Bepul darsliklar, ingliz tilida", "Бесплатные учебники на английском")),
  ("https://openlibrary.org", "card", S("Open Library"), L("Kitaplardı onlayn alıp oqıw, inglis tilinde", "Borrow books online, mostly in English", "Kitoblarni onlayn olib o‘qish, ingliz tilida", "Книги онлайн, в основном на английском")),
  ("https://www.gutenberg.org", "quill", S("Project Gutenberg"), L("Klassikalıq ádebiyat, biypul", "Classic literature, free", "Mumtoz adabiyot, bepul", "Классическая литература, бесплатно")),
 ]),
 ("media", L("Video hám muzıka", "Video and music", "Video va musiqa", "Видео и музыка"), [
  ("https://folkways.si.edu/uzbekistan-musical-traditions-of-the-karakalpaks/world/music/album/smithsonian", "dutar", L("Qaraqalpaq muzıkası", "Karakalpak music", "Qoraqalpoq musiqasi", "Каракалпакская музыка"), L("UNESCO toplamı: dástanlar hám xalıq namaları", "UNESCO collection: epics and folk tunes", "UNESCO to‘plami: dostonlar va xalq kuylari", "Коллекция ЮНЕСКО: эпос и народные мелодии")),
  ("https://ed.ted.com", "screen", S("TED-Ed"), L("Qısqa animaciyalı sabaqlar", "Short animated lessons", "Qisqa animatsion darslar", "Короткие анимационные уроки")),
  ("https://www.youtube.com/@crashcourse", "clap", S("Crash Course"), L("Biologiya, ximiya, tariyx boyınsha video kurslar", "Video courses in biology, chemistry, history", "Biologiya, kimyo, tarix bo‘yicha video kurslar", "Видеокурсы по биологии, химии, истории")),
  ("https://plus.nasa.gov", "rocket", S("NASA+"), L("Kosmos haqqında filmler hám tikkeley efirler", "Space films and live events", "Koinot haqida filmlar va jonli efirlar", "Фильмы о космосе и прямые эфиры")),
  ("https://www.khanacademy.org", "board", S("Khan Academy"), L("Matematika hám pánlerden video sabaqlar", "Video lessons in maths and science", "Matematika va fanlardan video darslar", "Видеоуроки по математике и наукам")),
  ("https://imslp.org", "notes", S("IMSLP"), L("Klassikalıq muzıka notaları", "Classical sheet music", "Mumtoz musiqa notalari", "Ноты классической музыки")),
 ]),
]

MORE = {"web": ("", L("Barlıq paydalı saytlar ({n})", "All useful websites ({n})", "Barcha foydali saytlar ({n})", "Все полезные сайты ({n})")),
        "exams": ("#ws-exams", L("Imtixan ushın basqa saytlar", "More exam websites", "Imtihon uchun boshqa saytlar", "Ещё сайты для экзаменов")),
        "books": ("#ws-books", L("Kitap hám bilim ushın basqa saytlar", "More book and reference websites", "Kitob va bilim uchun boshqa saytlar", "Ещё сайты с книгами")),
        "media": ("#ws-courses", L("Basqa kurslar hám videolar", "More courses and videos", "Boshqa kurslar va videolar", "Ещё курсы и видео"))}   # link under a tab → websites/ (websites.py)


def _svg(k):
    return f'<svg viewBox="0 0 48 48" width="44" height="44" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{IC[k]}</svg>'


def _row(i, r):
    href, ic, name, line = r
    out = href.startswith("http")
    site = href.split("//")[-1].split("/")[0].removeprefix("www.") if out else ""
    host = f'<small>{site}<span class="rs-sr"> ({e(NEW[i])})</span></small>' if out and site != name[i] else f'<span class="rs-sr"> ({e(NEW[i])})</span>' if out else ""
    return (f'<li><a href="{e(href)}"{" target=_blank rel=noopener" if out else ""}>{_svg(ic)}<span class="rs-t"><b>{e(name[i])}</b><span>{e(line[i])}</span>{host}</span></a></li>')


def section(i, sites, count):
    more = lambda k: f'<p class="rs-more"><a href="{sites}{MORE[k][0]}">{e(MORE[k][1][i].format(n=count))}</a></p>' if k in MORE else ""
    tabs = "".join(f'<button type="button" role="tab" id="rs-t-{k}" aria-controls="rs-{k}" aria-selected="{"false" if n else "true"}" tabindex="{-1 if n else 0}">{e(name[i])}</button>' for n, (k, name, _) in enumerate(TABS))
    panes = "".join(f'<div class="rs-p" id="rs-{k}"><h3>{e(name[i])}</h3><ul>{"".join(_row(i, r) for r in rows)}</ul>{more(k)}</div>' for k, name, rows in TABS)
    return (f'{CSS}<section id="resources" class="band rs" aria-labelledby="rs-h"><div class="wrap"><div class="rs-hd"><h2 id="rs-h">{e(H[i])}</h2><p>{e(P[i])}</p></div>'
            f'<div class="rs-f"><div class="rs-tabs" role="tablist" aria-labelledby="rs-h" hidden>{tabs}</div><div class="rs-sheet">{panes}</div></div></div></section><script>{JS}</script>')


JS = """(function(){var w=document.getElementById('resources');if(!w)return;var bar=w.querySelector('.rs-tabs'),B=[].slice.call(bar.children),P=[].slice.call(w.querySelectorAll('.rs-p'));
function show(k,f){B.forEach(function(b,j){var on=j===k;b.setAttribute('aria-selected',on);b.tabIndex=on?0:-1;P[j].classList.toggle('rs-off',!on)});
var b=B[k];if(f){b.focus({preventScroll:true})}if(bar.scrollWidth>bar.clientWidth)bar.scrollLeft=b.offsetLeft-(bar.clientWidth-b.offsetWidth)/2}
P.forEach(function(p,j){p.setAttribute('role','tabpanel');p.setAttribute('aria-labelledby',B[j].id)});
B.forEach(function(b,k){b.onclick=function(){show(k)};b.onkeydown=function(ev){var n={ArrowRight:k+1,ArrowLeft:k-1,Home:0,End:B.length-1}[ev.key];if(n===undefined)return;ev.preventDefault();show((n+B.length)%B.length,1)}});
function hash(){var k=P.findIndex(function(p){return '#'+p.id===location.hash});if(k>=0){show(k);w.scrollIntoView()}}
bar.hidden=false;w.classList.add('rs-on');show(0);hash();addEventListener('hashchange',hash)})()"""

CSS = """<style>
.rs{scroll-margin-top:110px;--rf:light-dark(#f4dfa9,#3b3420);--rfi:light-dark(#5a3d00,#f0d48a);--rl:light-dark(#e6e3da,#22373f)}
.rs-hd{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 20px;margin-bottom:22px}.rs-hd h2{margin:0}.rs-hd p{margin:0;color:var(--soft)}
.rs-tabs{position:relative;display:flex;gap:4px;padding:0 0 0 18px;overflow-x:auto;scrollbar-width:none}.rs-tabs::-webkit-scrollbar{display:none}.rs-tabs[hidden]{display:none}
.rs-tabs button{flex:none;min-height:46px;margin:0;padding:8px 22px 10px;border:0;border-radius:12px 12px 0 0;background:var(--rf);color:var(--rfi);font:600 15.5px/1.2 Inter,sans-serif;cursor:pointer;box-shadow:inset 0 -7px 7px -7px rgba(60,40,0,.28)}
.rs-tabs button:hover{color:var(--ink)}.rs-tabs button[aria-selected=true]{background:var(--card);color:var(--ink);font-weight:700;box-shadow:inset 0 4px 0 #f2b230}
.rs-tabs button:focus-visible{outline:3px solid var(--ink);outline-offset:-4px}
.rs-sheet{position:relative;padding:10px 34px;border-radius:6px 18px 18px 18px;background:var(--card);box-shadow:8px 8px 0 var(--rf)}
.rs-f{padding:0 8px 8px 0}
.rs-p h3{margin:22px 0 0}.rs-on .rs-p h3{display:none}
/* all tabs lie in one grid cell, so the page does not move when the tab changes */
.rs-on .rs-sheet{display:grid}.rs-on .rs-p{grid-area:1/1;min-width:0}.rs-on .rs-off{visibility:hidden}
.rs-p ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:44px}
.rs-p li{margin:0;border-top:1px solid var(--rl)}.rs-p li:nth-child(-n+3){border-top:0}
.rs-p li a{display:grid;grid-template-columns:44px minmax(0,1fr);gap:18px;align-items:start;height:100%;box-sizing:border-box;padding:24px 0;color:var(--ink);text-decoration:none}
.rs-p svg{display:block;margin-top:2px}
.rs-t b{display:block;font:700 18px/1.25 "Inter Tight",Inter,sans-serif;letter-spacing:-.01em;overflow-wrap:anywhere}
.rs-t>span:not(.rs-sr){display:block;margin-top:3px;font-size:14.5px;line-height:1.4;color:var(--soft)}
.rs-t small{display:block;margin-top:5px;font-size:12.5px;color:var(--soft);opacity:.85;overflow-wrap:anywhere}
.rs-p a:hover b{text-decoration:underline;text-decoration-color:#f2b230;text-decoration-thickness:3px;text-underline-offset:4px}
.rs-p a:focus-visible{outline:3px solid #f2b230;outline-offset:2px;border-radius:6px}
.rs-more{max-width:none;margin:0;padding:16px 0 18px;border-top:1px solid var(--rl)}.rs-more a{display:inline-block;padding:0 0 3px;grid-template-columns:none;height:auto;color:var(--ink);text-decoration:none;font-weight:700;border-bottom:3px solid #f2b230}.rs-more a:hover{border-bottom-color:var(--ink)}
.rs-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
@media(max-width:980px){.rs-p ul{grid-template-columns:1fr 1fr;column-gap:32px}.rs-p li:nth-child(3){border-top:1px solid var(--rl)}}
@media(max-width:600px){.rs-hd{margin-bottom:16px}.rs-f{padding:0 5px 5px 0}.rs-tabs{padding:0 16px 0 10px}.rs-tabs button{padding:8px 15px 10px;font-size:15px}
.rs-sheet{padding:4px 18px;border-radius:4px 14px 14px 14px;box-shadow:5px 5px 0 var(--rf)}.rs-p ul{grid-template-columns:1fr}.rs-p li:nth-child(n+2){border-top:1px solid var(--rl)}
.rs-p li a{grid-template-columns:38px minmax(0,1fr);gap:15px;padding:15px 0}.rs-p svg{width:38px;height:38px}.rs-t b{font-size:17px}.rs-t small{display:none}}
@media print{.rs-tabs{display:none}.rs-on .rs-sheet,.rs-on .rs-p h3{display:block}.rs-on .rs-off{visibility:visible}}
</style>"""
