# "Blog" (blog/), 4 languages: posts by students, teachers and staff, written in the portal (portal/blog.html).
# A post shows here as soon as it is approved (portal/sql/37-blog.sql): this page reads them live from Supabase
# (blog_public_list / blog_public_post), so no rebuild is needed.
#   blog/                 list: featured post, categories, tags, search, sort, "load more"
#   blog/?p=<slug>        one post: reading progress, author, likes (once per browser), share, comments, related posts
#   blog/?c=<category>    blog/?tag=<tag>    blog/?q=<words>
# The Markdown is turned into HTML by portal/blog-core.js (the same code the portal's preview uses; inlined here).
import json, os

SUB = "blog/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Mektep blogı", "School blog", "Maktab blogi", "Школьный блог")
DESC = L("Oqıwshılar hám muǵallimler jazbaları: mektep turmısı, olimpiadalar, ilim, shet elde oqıw hám dóretiwshilik.",
         "Posts by our students and teachers: school life, olympiads, science, study abroad and creative writing.",
         "O‘quvchilar va o‘qituvchilar maqolalari: maktab hayoti, olimpiadalar, fan, chet elda o‘qish va ijod.",
         "Записи наших учеников и учителей: жизнь школы, олимпиады, наука, учёба за рубежом и творчество.")

T = {
 "lead": L("Bul jerde oqıwshılarımız hám muǵallimlerimiz óz tájiriybesi, jetiskenlikleri hám oyları menen bólisedi. Hár bir jazba mektepte tekserilip barıp jarıyalanadı.",
           "Here our students and teachers share their experience, achievements and ideas. Every post is checked at school before it is published.",
           "Bu yerda o‘quvchilarimiz va o‘qituvchilarimiz o‘z tajribasi, yutuqlari va fikrlari bilan bo‘lishadi. Har bir maqola maktabda tekshirilib, so‘ng chop etiladi.",
           "Здесь наши ученики и учителя делятся опытом, успехами и мыслями. Каждая запись проверяется в школе перед публикацией."),
 "write": L("Blogqa jazıw", "Write for the blog", "Blogga yozish", "Написать в блог"),
 "write_h": L("Siz de jaza alasız!", "You can write too!", "Siz ham yoza olasiz!", "Вы тоже можете писать!"),
 "write_p": L("Mektep portalına kirip, «Blog» bóliminde jazbańızdı jazıń. Muǵallim tekserip, bul jerde jarıyalaydı.",
              "Sign in to the school portal and write your post in “Blog”. A teacher checks it and publishes it here.",
              "Maktab portaliga kirib, «Blog» bo‘limida maqolangizni yozing. O‘qituvchi tekshirib, shu yerda chop etadi.",
              "Войдите в школьный портал и напишите запись в разделе «Блог». Учитель проверит и опубликует её здесь."),
 "all": L("Hámmesi", "All", "Hammasi", "Все"),
 "search": L("Jazbalardı izlew…", "Search posts…", "Maqolalarni qidirish…", "Поиск записей…"),
 "sort_new": L("Eń jańaları", "Newest", "Eng yangilari", "Новые"),
 "sort_liked": L("Eń unaǵanları", "Most liked", "Eng yoqqanlari", "Популярные"),
 "sort_read": L("Eń kóp oqılǵanlar", "Most read", "Eng ko‘p o‘qilganlar", "Самые читаемые"),
 "sort": L("Tártip", "Sort", "Tartib", "Сортировка"),
 "featured": L("Tańlanǵan jazba", "Featured", "Tanlangan maqola", "Избранное"),
 "more": L("Jáne kórsetiw", "Show more", "Yana ko‘rsatish", "Показать ещё"),
 "none": L("Bul jerde ele jazba joq. Birinshi bolıp jazıń!", "No posts here yet. Be the first to write!", "Bu yerda hali maqola yo‘q. Birinchi bo‘lib yozing!", "Здесь пока нет записей. Напишите первым!"),
 "none_q": L("Hesh nárse tabılmadı.", "Nothing found.", "Hech narsa topilmadi.", "Ничего не найдено."),
 "loading": L("Júklenbekte…", "Loading…", "Yuklanmoqda…", "Загрузка…"),
 "offline": L("Jazbalardı júklew múmkin bolmadı. Internetti tekserip, betti jańalań.", "Could not load the posts. Check your connection and refresh the page.",
              "Maqolalarni yuklab bo‘lmadi. Internetni tekshirib, sahifani yangilang.", "Не удалось загрузить записи. Проверьте интернет и обновите страницу."),
 "notfound": L("Bul jazba tabılmadı yamasa endi kórinbeydi.", "This post was not found or is no longer shown.", "Bu maqola topilmadi yoki endi ko‘rinmaydi.", "Запись не найдена или больше не показывается."),
 "back": L("Barlıq jazbalar", "All posts", "Barcha maqolalar", "Все записи"),
 "min": L("{n} min oqıw", "{n} min read", "{n} daq o‘qish", "{n} мин чтения"),
 "views": L("{n} kóriw", "{n} views", "{n} ko‘rish", "{n} просмотров"),
 "student": L("Oqıwshı", "Student", "O‘quvchi", "Ученик"),
 "teacher": L("Muǵallim", "Teacher", "O‘qituvchi", "Учитель"),
 "staff": L("Mektep", "School", "Maktab", "Школа"),
 "like": L("Unadı", "Like", "Yoqdi", "Нравится"),
 "liked": L("Sizge unadı", "You like this", "Sizga yoqdi", "Вам нравится"),
 "share": L("Bólisiw", "Share", "Ulashish", "Поделиться"),
 "copy": L("Siltewdi kóshiriw", "Copy link", "Havolani nusxalash", "Копировать ссылку"),
 "copied": L("Silteme kóshirildi!", "Link copied!", "Havola nusxalandi!", "Ссылка скопирована!"),
 "comments": L("Pikirler", "Comments", "Izohlar", "Комментарии"),
 "no_comments": L("Ele pikir joq. Birinshi bolıp jazıń!", "No comments yet. Be the first!", "Hali izoh yo‘q. Birinchi bo‘lib yozing!", "Комментариев пока нет. Будьте первым!"),
 "c_name": L("Atıńız", "Your name", "Ismingiz", "Ваше имя"),
 "c_body": L("Pikirińiz", "Your comment", "Izohingiz", "Ваш комментарий"),
 "c_send": L("Jiberiw", "Send", "Yuborish", "Отправить"),
 "c_note": L("Pikirler muǵallim tekserip bolǵannan keyin kórinedi. Telefon yamasa mekenjay jazbań.", "Comments appear after a teacher checks them. Please do not write phone numbers or addresses.",
             "Izohlar o‘qituvchi tekshirgandan so‘ng ko‘rinadi. Telefon yoki manzil yozmang.", "Комментарии появятся после проверки учителем. Не пишите телефоны и адреса."),
 "c_sent": L("Ráhmet! Pikirińiz tekserilgennen keyin kórinedi.", "Thank you! Your comment will appear after it is checked.", "Rahmat! Izohingiz tekshirilgach ko‘rinadi.", "Спасибо! Комментарий появится после проверки."),
 "c_need": L("Atıńızdı hám pikirińizdi jazıń.", "Write your name and comment.", "Ismingiz va izohingizni yozing.", "Напишите имя и комментарий."),
 "c_err": L("Jiberiw múmkin bolmadı. Keyinirek urınıp kóriń.", "Could not send. Please try again later.", "Yuborib bo‘lmadi. Keyinroq urinib ko‘ring.", "Не удалось отправить. Попробуйте позже."),
 "related": L("Taǵı oqıń", "Read next", "Yana o‘qing", "Читайте также"),
 "lang_note": L("Jazba tili: {l}", "Written in {l}", "Maqola tili: {l}", "Язык записи: {l}"),
 "posts_n": L("{n} jazba", "{n} posts", "{n} ta maqola", "Записей: {n}"),
 "authors_n": L("{n} avtor", "{n} authors", "{n} muallif", "Авторов: {n}"),
 "tag": L("Teg", "Tag", "Teg", "Тег"),
 "clear": L("Tazalaw", "Clear", "Tozalash", "Сбросить"),
 "edited": L("ózgertildi", "edited", "tahrirlandi", "изменено"),
 "home_h": L("Mektep blogınan", "From the school blog", "Maktab blogidan", "Из школьного блога"),
 "home_all": L("Barlıq jazbalar", "All posts", "Barcha maqolalar", "Все записи"),
 "why_sum": L("Blog degen ne hám nege jazıw kerek?", "What is a blog and why write one?", "Blog nima va nega yozish kerak?", "Что такое блог и зачем писать?"),
 "what_h": L("Blog degen ne?", "What is a blog?", "Blog nima?", "Что такое блог?"),
 "what_p": L("Blog — bul óz oylarıńız, tájiriybeńiz hám bilimińiz benen bólisetuǵın onlayn jazbalar. Mektep blogında oqıwshılar hám muǵallimler mektep turmısı, olimpiadalar, kitaplar, ilim, shet elde oqıw hám bolajaq maqsetleri haqqında jazadı. Hár bir jazbanı mektep oqıwshıları, ata-analar hám pútkil dúnya oqıy aladı.",
             "A blog is a set of online posts where you share your ideas, experience and knowledge. On our school blog, students and teachers write about school life, olympiads, books, science, studying abroad and their goals. Every post can be read by classmates, parents and the whole world.",
             "Blog — bu o‘z fikrlaringiz, tajribangiz va bilimingiz bilan bo‘lishadigan onlayn maqolalar. Maktab blogida o‘quvchilar va o‘qituvchilar maktab hayoti, olimpiadalar, kitoblar, fan, chet elda o‘qish va kelajak maqsadlari haqida yozadi. Har bir maqolani sinfdoshlar, ota-onalar va butun dunyo o‘qiy oladi.",
             "Блог — это записи в интернете, где вы делитесь мыслями, опытом и знаниями. В школьном блоге ученики и учителя пишут о жизни школы, олимпиадах, книгах, науке, учёбе за рубежом и своих целях. Каждую запись могут прочитать одноклассники, родители и весь мир."),
 "why_h": L("Nege jazıw kerek?", "Why write?", "Nega yozish kerak?", "Зачем писать?"),
 "w1_h": L("Jazıw kónlikpesi", "Writing skills", "Yozish ko‘nikmasi", "Навык письма"),
 "w1_p": L("Hár bir jazba oyıńızdı anıq hám qısqa jetkeriwdi úyretedi — bul hár bir pánde, imtixanda hám jumısta kerek.",
           "Every post teaches you to put your ideas clearly and briefly — a skill you need in every subject, exam and job.",
           "Har bir maqola fikringizni aniq va qisqa yetkazishni o‘rgatadi — bu har bir fanda, imtihonda va ishda kerak.",
           "Каждая запись учит излагать мысли ясно и коротко — это нужно в любом предмете, на экзамене и в работе."),
 "w2_h": L("Universitetke jol", "Your way to university", "Universitetga yo‘l", "Путь в университет"),
 "w2_p": L("Shet el universitetleri esse hám portfolio soraydı. Blog — tayın portfolio hám esse jazıwǵa eń jaqsı ámeliyat.",
           "Universities abroad ask for essays and a portfolio. A blog is a ready portfolio and the best practice for essays.",
           "Chet el universitetlari esse va portfolio so‘raydi. Blog — tayyor portfolio va esse yozish uchun eng yaxshi mashq.",
           "Зарубежные университеты просят эссе и портфолио. Блог — готовое портфолио и лучшая практика для эссе."),
 "w3_h": L("Til ámeliyatı", "Language practice", "Til amaliyoti", "Практика языка"),
 "w3_p": L("Inglis, ózbek, orıs yamasa qaraqalpaq tilinde jazıń — tildi haqıyqıy ámeliyatta bekkemleysiz.",
           "Write in English, Uzbek, Russian or Karakalpak — and strengthen the language in real use.",
           "Ingliz, o‘zbek, rus yoki qoraqalpoq tilida yozing — tilni haqiqiy amaliyotda mustahkamlaysiz.",
           "Пишите на английском, узбекском, русском или каракалпакском — язык крепнет на практике."),
 "w4_h": L("Bilim menen bólisiw", "Share what you know", "Bilim bilan bo‘lishish", "Делитесь знаниями"),
 "w4_p": L("Siz úyrengen nárse basqalarǵa járdem beredi: olimpiadaǵa tayarlıq, IELTS keńesleri, kitap sholıwları, tájiriybeler.",
           "What you learned helps others: olympiad preparation, IELTS tips, book reviews, experiments.",
           "Siz o‘rgangan narsa boshqalarga yordam beradi: olimpiadaga tayyorlanish, IELTS maslahatlari, kitob sharhlari, tajribalar.",
           "Ваш опыт помогает другим: подготовка к олимпиадам, советы по IELTS, обзоры книг, эксперименты."),
 "w5_h": L("Jetiskenliklerdi kórsetiw", "Show your achievements", "Yutuqlarni ko‘rsatish", "Расскажите о достижениях"),
 "w5_p": L("Olimpiada, joybar, sayahat yamasa klub — ata-analar, dostlar hám dúnya mektebimiz haqqında biledi.",
           "An olympiad, a project, a trip or a club — parents, friends and the world learn about our school.",
           "Olimpiada, loyiha, sayohat yoki to‘garak — ota-onalar, do‘stlar va dunyo maktabimiz haqida biladi.",
           "Олимпиада, проект, поездка или кружок — родители, друзья и весь мир узнают о нашей школе."),
 "w6_h": L("Muǵallimler ushın", "For teachers", "O‘qituvchilar uchun", "Для учителей"),
 "w6_p": L("Sabaq usılları, ilim jańalıqları hám oqıwshılarǵa keńesler menen bólisiń. Siziń tájiriybeńiz — kásiplesleriniz hám oqıwshılar ushın úlgi.",
           "Share your teaching methods, science news and advice for students. Your experience is an example for colleagues and students.",
           "Dars usullari, fan yangiliklari va o‘quvchilarga maslahatlar bilan bo‘lishing. Sizning tajribangiz — hamkasblar va o‘quvchilar uchun namuna.",
           "Делитесь методиками, новостями науки и советами ученикам. Ваш опыт — пример для коллег и учеников."),
 "how_h": L("Qalay jazıladı?", "How it works", "Qanday yoziladi?", "Как это работает"),
 "h1": L("Mektep portalına kiriń hám «Blog» → «Jazba jazıw» túymesin basıń.", "Sign in to the school portal and press “Blog” → “Write a post”.",
         "Maktab portaliga kiring va «Blog» → «Maqola yozish» tugmasini bosing.", "Войдите в школьный портал и нажмите «Блог» → «Написать запись»."),
 "h2": L("Jazıń, súwret yamasa video qosıń hám «Tekseriwge jiberiw» basıń.", "Write, add a picture or a video and press “Send for review”.",
         "Yozing, rasm yoki video qo‘shing va «Tekshiruvga yuborish»ni bosing.", "Напишите, добавьте фото или видео и нажмите «Отправить на проверку»."),
 "h3": L("Muǵallim tekseredi — jazbańız usı jerde jarıyalanadı. Dostlarıńız oqıydı, unatadı hám pikir qaldıradı!", "A teacher checks it — and your post appears here. Friends read it, like it and comment!",
         "O‘qituvchi tekshiradi — maqolangiz shu yerda chop etiladi. Do‘stlaringiz o‘qiydi, yoqtiradi va izoh qoldiradi!", "Учитель проверит — и запись появится здесь. Друзья прочитают, поставят лайк и оставят комментарий!"),
 "tips_h": L("Jaqsı jazba ushın keńesler", "Tips for a good post", "Yaxshi maqola uchun maslahatlar", "Советы для хорошей записи"),
 "tips": L("Qızıqlı ataması tańlań · Birinshi gápte oqıwshını qızıqtırıń · Óz tájiriybeńiz haqqında jazıń · Qısqa abzaclar · Súwret yamasa video qosıń · 300–800 sóz jetkilikli",
           "Pick a catchy title · Hook the reader in the first sentence · Write about your own experience · Keep paragraphs short · Add a picture or a video · 300–800 words is enough",
           "Qiziqarli sarlavha tanlang · Birinchi gapda o‘quvchini qiziqtiring · O‘z tajribangiz haqida yozing · Qisqa abzaslar · Rasm yoki video qo‘shing · 300–800 so‘z yetarli",
           "Выберите яркий заголовок · Заинтересуйте с первого предложения · Пишите о своём опыте · Короткие абзацы · Добавьте фото или видео · 300–800 слов достаточно"),
 "rules_h": L("Qaǵıydalar", "Rules", "Qoidalar", "Правила"),
 "rules": L("Óz sózlerińiz benen jazıń · Telefon, mekenjay hám pasport maǵlıwmatların jazbań · Basqalardı húrmet etiń · Tek óz súwretlerińizdi (yamasa ruqsat alınǵanların) qoyıń · Derekti kórsetiń",
            "Write in your own words · No phone numbers, addresses or ID details · Respect others · Use only your own photos (or ones you have permission for) · Name your sources",
            "O‘z so‘zlaringiz bilan yozing · Telefon, manzil va pasport ma’lumotlarini yozmang · Boshqalarni hurmat qiling · Faqat o‘z rasmlaringizni (yoki ruxsat olinganlarini) qo‘ying · Manbani ko‘rsating",
            "Пишите своими словами · Без телефонов, адресов и паспортных данных · Уважайте других · Только свои фото (или с разрешения) · Указывайте источники"),
}
WHY_IC = ("✍️", "🎓", "🌍", "💡", "🏆", "👩‍🏫")


ABOUT_SUB = "blog/about/"
ABOUT_NAME = T["why_sum"]
ABOUT_DESC = L("Blog degen ne, nege jazıw kerek, qalay jazıladı: keńesler hám qaǵıydalar.",
               "What a blog is, why to write one and how: tips and rules for our school blog.",
               "Blog nima, nega yozish kerak va qanday yoziladi: maslahatlar va qoidalar.",
               "Что такое блог, зачем писать и как: советы и правила школьного блога.")
BACK = L("Mektep blogına qaytıw", "Back to the school blog", "Maktab blogiga qaytish", "Назад в школьный блог")


def why_link(i):
    """Small link on blog/ that opens the explainer page (blog/about/)."""
    return (f'<a class="bl-whylink" href="about/"><span aria-hidden="true">📖</span>'
            f'<span>{T["why_sum"][i]}</span><span class="bl-whylink-go" aria-hidden="true">→</span></a>')


def about_body(i, up):
    """The page blog/about/: what a blog is, why write, how, tips and rules."""
    tx = {k: v[i] for k, v in T.items()}
    cards = "".join(f'<li><span class="bl-why-ic" aria-hidden="true">{WHY_IC[n]}</span><b>{tx[f"w{n + 1}_h"]}</b><span>{tx[f"w{n + 1}_p"]}</span></li>' for n in range(6))
    steps = "".join(f'<li><span class="bl-step-n" aria-hidden="true">{n}</span><span>{tx[f"h{n}"]}</span></li>' for n in (1, 2, 3))
    tips = "".join(f"<li>{x}</li>" for x in tx["tips"].split(" · "))
    rules = "".join(f"<li>{x}</li>" for x in tx["rules"].split(" · "))
    return (f'<div class="bl-why bl-why-page"><div class="bl-why-in"><h2>{tx["what_h"]}</h2><p class="bl-why-lead">{tx["what_p"]}</p>'
            f'<h2>{tx["why_h"]}</h2><ul class="bl-why-g">{cards}</ul>'
            f'<h2>{tx["how_h"]}</h2><ol class="bl-steps">{steps}</ol>'
            f'<div class="bl-why-2"><div><h3>💡 {tx["tips_h"]}</h3><ul>{tips}</ul></div><div><h3>🛡️ {tx["rules_h"]}</h3><ul>{rules}</ul></div></div>'
            f'<p class="bl-why-go"><a class="btn p" href="{up}portal/blog.html#write">✍️ {tx["write"]}</a> '
            f'<a class="btn" href="../">← {BACK[i]}</a></p></div></div>')
LANGNAME = {"kaa": L("qaraqalpaqsha", "Karakalpak", "qoraqalpoqcha", "каракалпакском"), "en": L("inglizshe", "English", "inglizcha", "английском"),
            "uz": L("ózbekshe", "Uzbek", "o‘zbekcha", "узбекском"), "ru": L("orıssha", "Russian", "ruscha", "русском")}
MONTHS = [["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"],
          ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
          ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"],
          ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]]
ROOT = ("", "en/", "uz/", "ru/")
_HERE = os.path.dirname(os.path.abspath(__file__))


def _core():
    return open(os.path.join(_HERE, "..", "portal", "blog-core.js"), encoding="utf-8").read()


def _data(i, lang, sb_url, sb_key, up):
    tx = {k: v[i] for k, v in T.items()}
    return {"t": tx, "lang": lang, "months": MONTHS[i], "sb": [sb_url, sb_key], "portal": up + "portal/blog.html",
            "langname": {k: v[i] for k, v in LANGNAME.items()},
            "site": "https://kegeyliqm.uz/" + ROOT[i] + SUB, "title": NAME[i]}


def body(i, lang, sb_url, sb_key, up):
    tx = {k: v[i] for k, v in T.items()}
    data = _data(i, lang, sb_url, sb_key, up)
    return (f'<div class="bl-top" id="blTop"><p class="lead2">{tx["lead"]}</p>'
            f'<a class="bl-cta" href="{up}portal/blog.html#write"><span aria-hidden="true">✍️</span><span><b>{tx["write_h"]}</b><small>{tx["write_p"]}</small></span><span class="bl-cta-go">{tx["write"]} →</span></a>'
            f'{why_link(i)}</div>'
            f'<div id="bl" class="bl-app" aria-live="polite"><div class="bl-skel"><div></div><div></div><div></div></div><noscript><p>{tx["offline"]}</p></noscript></div>'
            f'<script>{_core()}</script><script>var BLD={json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script><script>{JS}</script>')


def home_widget(i, lang, sb_url, sb_key, up, href_blog):
    """Latest 3 posts on the home page; hidden until there is at least one."""
    data = _data(i, lang, sb_url, sb_key, up)
    data["href"] = href_blog
    return (f'<section class="band bl-home" id="blHome" hidden aria-labelledby="blHomeH"><div class="wrap"><div class="bl-home-h"><h2 id="blHomeH">✍️ {T["home_h"][i]}</h2>'
            f'<a href="{href_blog}">{T["home_all"][i]} →</a></div><div class="bl-grid" id="blHomeG"></div></div></section>'
            f'<script>var BLH={json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script><script>{_core()}</script><script>{HOME_JS}</script>')


# shared helpers for both scripts
_HELP = r"""
function bE(x){return BLOG.esc(x)}
function bF(s,o){return String(s).replace(/\{(\w+)\}/g,function(_,k){return o[k]})}
function bDate(D,ts){var d=new Date(new Date(ts).getTime()+5*3600e3);return D.lang==='en'?D.months[d.getUTCMonth()]+' '+d.getUTCDate()+', '+d.getUTCFullYear():d.getUTCDate()+(D.lang==='ru'?' ':'-')+D.months[d.getUTCMonth()]+' '+d.getUTCFullYear()}
function bRole(D,p){return p.role==='student'?(p.cls?p.cls:D.t.student):p.role==='teacher'?D.t.teacher:D.t.staff}
function bInit(n){return String(n||'?').split(/\s+/).slice(0,2).map(function(w){return w.charAt(0)}).join('').toUpperCase()}
function bHue(n){var h=0;n=String(n||'');for(var i=0;i<n.length;i++)h=(h*31+n.charCodeAt(i))%360;return h}
function bThumb(p){return p.cover?'<img src="'+bE(p.cover)+'" alt="" loading="lazy" decoding="async">':'<span class="bl-ph bl-c-'+bE(p.cat)+'" aria-hidden="true">'+BLOG.catIcon(p.cat)+'</span>'}
function bCard(D,p,cls){var u='?p='+encodeURIComponent(p.slug);
 return'<article class="bl-card'+(cls?' '+cls:'')+'"><a class="bl-thumb" href="'+u+'" tabindex="-1" aria-hidden="true">'+bThumb(p)+'</a><div class="bl-cb">'+
 '<a class="bl-cat bl-c-'+bE(p.cat)+'" href="?c='+bE(p.cat)+'">'+BLOG.catIcon(p.cat)+' '+bE(BLOG.catName(p.cat,D.lang))+'</a>'+
 '<h3><a href="'+u+'">'+bE(p.title)+'</a></h3>'+(p.summary?'<p class="bl-sum">'+bE(p.summary)+'</p>':'')+
 '<div class="bl-by"><span class="bl-av" style="--h:'+bHue(p.author)+'">'+bE(bInit(p.author))+'</span><span><b>'+bE(p.author||'')+'</b><small>'+bE(bRole(D,p))+' · '+bE(bDate(D,p.at))+'</small></span></div>'+
 '<div class="bl-meta"><span>'+bE(bF(D.t.min,{n:p.min}))+'</span><span class="bl-n" title="'+bE(D.t.like)+'">♥ '+(p.likes||0)+'</span>'+(p.comments?'<span class="bl-n">💬 '+p.comments+'</span>':'')+'</div></div></article>'}
"""

HOME_JS = r"""(function(){var D=BLH,box=document.getElementById('blHome');if(!box||!window.fetch)return;
""" + _HELP + r"""
fetch(D.sb[0]+'/rest/v1/rpc/blog_public_list',{method:'POST',headers:{'Content-Type':'application/json',apikey:D.sb[1],Authorization:'Bearer '+D.sb[1]},body:'{}'})
.then(function(r){return r.ok?r.json():[]}).then(function(L){if(!L||!L.length)return;
 L.sort(function(a,b){return(b.featured?1:0)-(a.featured?1:0)||new Date(b.at)-new Date(a.at)});
 document.getElementById('blHomeG').innerHTML=L.slice(0,3).map(function(p){return bCard(D,p).replace(/href="\?/g,'href="'+D.href+'?')}).join('');box.hidden=false})
.catch(function(){})})();"""

JS = r"""(function(){
var D=BLD,T=D.t,R=document.getElementById('bl'),TOP=document.getElementById('blTop'),U=D.sb[0]+'/rest/v1/rpc/',K=D.sb[1],
H={'Content-Type':'application/json',apikey:K,Authorization:'Bearer '+K},LIST=null,SHOWN=12,BASE=document.title,DESC0=(document.querySelector('meta[name=description]')||{}).content||'';
""" + _HELP + r"""
function rpc(n,b){return fetch(U+n,{method:'POST',headers:H,body:JSON.stringify(b||{})}).then(function(r){return r.text().then(function(t){var j=null;try{j=t?JSON.parse(t):null}catch(_){}if(!r.ok)throw new Error((j&&j.message)||'err');return j})})}
function token(k){var t=null;try{t=localStorage.getItem(k)}catch(_){}if(!t){t='';for(var i=0;i<32;i++)t+='abcdefghijklmnopqrstuvwxyz0123456789'.charAt(Math.floor(Math.random()*36));try{localStorage.setItem(k,t)}catch(_){}}return t}
function liked(id){try{return(localStorage.getItem('bl-liked')||'').split(',').indexOf(String(id))>=0}catch(_){return false}}
function setLiked(id,on){try{var a=(localStorage.getItem('bl-liked')||'').split(',').filter(function(x){return x&&x!==String(id)});if(on)a.push(String(id));localStorage.setItem('bl-liked',a.join(','))}catch(_){}}
function qs(){var o={};location.search.replace(/^\?/,'').split('&').forEach(function(kv){if(!kv)return;var p=kv.split('=');o[decodeURIComponent(p[0])]=decodeURIComponent((p[1]||'').replace(/\+/g,' '))});return o}
function go(q){var s=Object.keys(q).filter(function(k){return q[k]}).map(function(k){return encodeURIComponent(k)+'='+encodeURIComponent(q[k])}).join('&');history.pushState(null,'',location.pathname+(s?'?'+s:''));route();window.scrollTo(0,0)}
function norm(s){return String(s||'').toLowerCase().replace(/[áà]/g,'a').replace(/[ǵğ]/g,'g').replace(/[ıí]/g,'i').replace(/ń/g,'n').replace(/ó/g,'o').replace(/[úü]/g,'u').replace(/[ʻʼ‘’'`]/g,'')}
function load(){if(LIST)return Promise.resolve(LIST);return rpc('blog_public_list').then(function(l){LIST=l||[];return LIST})}
function meta(title,desc){document.title=title?title+' · '+BASE:BASE;var m=document.querySelector('meta[name=description]');if(m)m.content=desc||DESC0}
function fail(msg){R.innerHTML='<div class="bl-empty"><p>'+bE(msg)+'</p><p><a class="btn p" href="'+location.pathname+'">'+bE(T.back)+'</a></p></div>'}

/* ----- list ----- */
function list(){
 var q=qs();TOP.hidden=false;meta('',DESC0);
 load().then(function(L){
  var cats={};L.forEach(function(p){cats[p.cat]=(cats[p.cat]||0)+1});
  var words=norm(q.q||'').split(/\s+/).filter(Boolean);
  var F=L.filter(function(p){if(q.c&&p.cat!==q.c)return false;if(q.tag&&(p.tags||[]).indexOf(q.tag)<0)return false;
   if(words.length){var hay=norm([p.title,p.summary,p.author,p.cls,(p.tags||[]).join(' '),BLOG.catName(p.cat,D.lang)].join(' '));for(var i=0;i<words.length;i++)if(hay.indexOf(words[i])<0)return false}return true});
  var sort=q.s||'new';F.sort(function(a,b){return sort==='liked'?(b.likes-a.likes):sort==='read'?(b.views-a.views):(new Date(b.at)-new Date(a.at))});
  var plain=!q.c&&!q.tag&&!words.length&&sort==='new',feat=plain?(L.filter(function(p){return p.featured})[0]||L[0]):null;
  var rest=feat?F.filter(function(p){return p.id!==feat.id}):F;
  var authors={};L.forEach(function(p){authors[p.author]=1});
  var chips='<a class="bl-chip'+(!q.c?' on':'')+'" href="?">'+bE(T.all)+' <b>'+L.length+'</b></a>'+Object.keys(BLOG.CATS).filter(function(c){return cats[c]}).map(function(c){
   return'<a class="bl-chip'+(q.c===c?' on':'')+'" href="?c='+c+'">'+BLOG.catIcon(c)+' '+bE(BLOG.catName(c,D.lang))+' <b>'+cats[c]+'</b></a>'}).join('');
  var tools='<div class="bl-tools"><label class="bl-search"><span aria-hidden="true">🔎</span><input type="search" id="blQ" value="'+bE(q.q||'')+'" placeholder="'+bE(T.search)+'" aria-label="'+bE(T.search)+'"></label>'+
   '<label class="bl-sort"><span class="vh">'+bE(T.sort)+'</span><select id="blS" aria-label="'+bE(T.sort)+'">'+[['new',T.sort_new],['liked',T.sort_liked],['read',T.sort_read]].map(function(o){return'<option value="'+o[0]+'"'+(sort===o[0]?' selected':'')+'>'+bE(o[1])+'</option>'}).join('')+'</select></label></div>';
  var tagbar=q.tag?'<p class="bl-tagon">#'+bE(q.tag)+' <a href="?">✕ '+bE(T.clear)+'</a></p>':'';
  var stats=L.length?'<p class="bl-stats">'+bE(bF(T.posts_n,{n:L.length}))+' · '+bE(bF(T.authors_n,{n:Object.keys(authors).length}))+'</p>':'';
  var big=feat?'<a class="bl-feat" href="?p='+encodeURIComponent(feat.slug)+'"><span class="bl-feat-img">'+bThumb(feat)+'</span><span class="bl-feat-b"><span class="bl-badge">★ '+bE(T.featured)+'</span>'+
   '<span class="bl-cat bl-c-'+bE(feat.cat)+'">'+BLOG.catIcon(feat.cat)+' '+bE(BLOG.catName(feat.cat,D.lang))+'</span><b class="bl-feat-t">'+bE(feat.title)+'</b>'+(feat.summary?'<span class="bl-sum">'+bE(feat.summary)+'</span>':'')+
   '<span class="bl-by"><span class="bl-av" style="--h:'+bHue(feat.author)+'">'+bE(bInit(feat.author))+'</span><span><b>'+bE(feat.author||'')+'</b><small>'+bE(bRole(D,feat))+' · '+bE(bDate(D,feat.at))+' · '+bE(bF(T.min,{n:feat.min}))+'</small></span></span></span></a>':'';
  var grid=rest.length?'<div class="bl-grid">'+rest.slice(0,SHOWN).map(function(p){return bCard(D,p)}).join('')+'</div>'+(rest.length>SHOWN?'<p class="bl-more"><button class="btn p" type="button" id="blMore">'+bE(T.more)+'</button></p>':'')
   :(feat?'':'<div class="bl-empty"><p>'+bE(L.length?T.none_q:T.none)+'</p></div>');
  R.innerHTML=stats+'<nav class="bl-chips" aria-label="'+bE(T.all)+'">'+chips+'</nav>'+tools+tagbar+big+grid;
  var qi=document.getElementById('blQ'),tm=null;
  qi.addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(function(){var o=qs();o.q=qi.value.trim();history.replaceState(null,'',location.pathname+(Object.keys(o).filter(function(k){return o[k]}).length?'?'+Object.keys(o).filter(function(k){return o[k]}).map(function(k){return k+'='+encodeURIComponent(o[k])}).join('&'):''));list();setTimeout(function(){var x=document.getElementById('blQ');x.focus();x.setSelectionRange(x.value.length,x.value.length)},0)},250)});
  document.getElementById('blS').onchange=function(){var o=qs();o.s=this.value==='new'?'':this.value;go(o)};
  var mb=document.getElementById('blMore');if(mb)mb.onclick=function(){SHOWN+=12;list()};
 }).catch(function(){fail(T.offline)});
}

/* ----- one post ----- */
function post(slug){
 TOP.hidden=true;R.innerHTML='<div class="bl-skel"><div></div><div></div></div>';
 Promise.all([rpc('blog_public_post',{p_slug:slug}),load().catch(function(){return[]})]).then(function(r){
  var p=r[0],L=r[1];if(!p){meta('',DESC0);return fail(T.notfound)}
  meta(p.title,p.summary||BLOG.plain(p.body).slice(0,160));
  var url=D.site+'?p='+encodeURIComponent(p.slug),on=liked(p.id);
  var rel=L.filter(function(x){return x.id!==p.id}).map(function(x){var s=(x.cat===p.cat?3:0);(x.tags||[]).forEach(function(t){if((p.tags||[]).indexOf(t)>=0)s+=2});return[s,x]})
   .sort(function(a,b){return b[0]-a[0]||new Date(b[1].at)-new Date(a[1].at)}).slice(0,3).map(function(x){return x[1]});
  var cm=(p.comments||[]).map(function(c){return'<li class="bl-cm"><span class="bl-av sm" style="--h:'+bHue(c.name)+'">'+bE(bInit(c.name))+'</span><div><b>'+bE(c.name)+'</b> <small>'+bE(bDate(D,c.at))+'</small><p>'+bE(c.body).replace(/\n/g,'<br>')+'</p></div></li>'}).join('');
  R.innerHTML='<div class="bl-prog" aria-hidden="true"><i id="blProg"></i></div><p class="bl-back"><a href="'+location.pathname+'">← '+bE(T.back)+'</a></p>'+
   '<article class="bl-art" lang="'+bE(p.lang)+'">'+(p.cover?'<img class="bl-art-cover" src="'+bE(p.cover)+'" alt="">':'')+
   '<div class="bl-art-in"><a class="bl-cat bl-c-'+bE(p.cat)+'" href="?c='+bE(p.cat)+'">'+BLOG.catIcon(p.cat)+' '+bE(BLOG.catName(p.cat,D.lang))+'</a>'+
   '<h1>'+bE(p.title)+'</h1>'+(p.summary?'<p class="bl-lead">'+bE(p.summary)+'</p>':'')+
   '<div class="bl-by big"><span class="bl-av" style="--h:'+bHue(p.author)+'">'+bE(bInit(p.author))+'</span><span><b>'+bE(p.author||'')+'</b><small>'+bE(bRole(D,p))+' · '+bE(bDate(D,p.at))+' · '+bE(bF(T.min,{n:p.min}))+' · '+bE(bF(T.views,{n:p.views}))+'</small></span></div>'+
   (p.lang!==D.lang?'<p class="bl-langnote">🌐 '+bE(bF(T.lang_note,{l:D.langname[p.lang]||p.lang}))+'</p>':'')+
   '<div class="bl-body">'+BLOG.md(p.body)+'</div>'+
   ((p.tags||[]).length?'<div class="bl-tags">'+p.tags.map(function(t){return'<a href="?tag='+encodeURIComponent(t)+'">#'+bE(t)+'</a>'}).join('')+'</div>':'')+
   '<div class="bl-acts"><button type="button" class="bl-like'+(on?' on':'')+'" id="blLike" aria-pressed="'+on+'"><span class="bl-heart" aria-hidden="true">♥</span> <span id="blLikeT">'+bE(on?T.liked:T.like)+'</span> <b id="blLikeN">'+(p.likes||0)+'</b></button>'+
   '<span class="bl-share"><span>'+bE(T.share)+':</span><a href="https://t.me/share/url?url='+encodeURIComponent(url)+'&text='+encodeURIComponent(p.title)+'" target="_blank" rel="noopener" aria-label="Telegram">Telegram</a>'+
   '<a href="https://www.facebook.com/sharer/sharer.php?u='+encodeURIComponent(url)+'" target="_blank" rel="noopener" aria-label="Facebook">Facebook</a><button type="button" id="blCopy">🔗 '+bE(T.copy)+'</button></span></div></div></article>'+
   '<section class="bl-cms" aria-labelledby="blCmH"><h2 id="blCmH">💬 '+bE(T.comments)+' <small>'+(p.comments||[]).length+'</small></h2>'+(cm?'<ul>'+cm+'</ul>':'<p class="bl-muted">'+bE(T.no_comments)+'</p>')+
   '<form id="blCf" class="bl-cf" novalidate><div class="bl-cf-row"><input id="blCn" maxlength="60" autocomplete="name" placeholder="'+bE(T.c_name)+'" aria-label="'+bE(T.c_name)+'"></div>'+
   '<textarea id="blCb" maxlength="1000" rows="3" placeholder="'+bE(T.c_body)+'" aria-label="'+bE(T.c_body)+'"></textarea><p class="bl-muted small">'+bE(T.c_note)+'</p>'+
   '<p class="bl-cmsg" id="blCm" role="status"></p><button class="btn p" type="submit">'+bE(T.c_send)+'</button></form></section>'+
   (rel.length?'<section class="bl-rel"><h2>'+bE(T.related)+'</h2><div class="bl-grid">'+rel.map(function(x){return bCard(D,x)}).join('')+'</div></section>':'');
  // reading progress
  var art=R.querySelector('.bl-art'),pr=document.getElementById('blProg');
  function prog(){if(!document.body.contains(pr)){window.removeEventListener('scroll',prog);return}var b=art.getBoundingClientRect(),h=b.height-innerHeight;pr.style.width=Math.max(0,Math.min(100,h>0?-b.top/h*100:100))+'%'}
  window.addEventListener('scroll',prog,{passive:true});prog();
  // like (once per browser)
  document.getElementById('blLike').onclick=function(){var b=this,want=!liked(p.id);b.disabled=true;
   rpc('blog_like',{p_id:p.id,p_token:token('bl-tok'),p_on:want}).then(function(n){setLiked(p.id,want);b.classList.toggle('on',want);b.setAttribute('aria-pressed',want);
    document.getElementById('blLikeN').textContent=n;document.getElementById('blLikeT').textContent=want?T.liked:T.like;if(LIST)LIST.forEach(function(x){if(x.id===p.id)x.likes=n})})
   .catch(function(){}).then(function(){b.disabled=false})};
  document.getElementById('blCopy').onclick=function(){var b=this;function done(){b.textContent='✓ '+T.copied}
   if(navigator.share&&matchMedia('(pointer:coarse)').matches){navigator.share({title:p.title,url:url}).catch(function(){});return}
   if(navigator.clipboard)navigator.clipboard.writeText(url).then(done,done);else done()};
  // comment
  try{document.getElementById('blCn').value=localStorage.getItem('bl-name')||''}catch(_){}
  document.getElementById('blCf').onsubmit=function(e){e.preventDefault();var n=document.getElementById('blCn').value.trim(),c=document.getElementById('blCb').value.trim(),m=document.getElementById('blCm'),btn=this.querySelector('button');
   if(n.length<2||c.length<2){m.textContent=T.c_need;m.className='bl-cmsg err';return}
   btn.disabled=true;rpc('blog_comment',{p_id:p.id,p_name:n,p_body:c,p_token:token('bl-tok')}).then(function(){m.textContent=T.c_sent;m.className='bl-cmsg ok';document.getElementById('blCb').value='';try{localStorage.setItem('bl-name',n)}catch(_){}})
   .catch(function(){m.textContent=T.c_err;m.className='bl-cmsg err'}).then(function(){btn.disabled=false})};
 }).catch(function(){fail(T.offline)});
}
function route(){var q=qs();if(q.p)post(q.p);else list()}
window.addEventListener('popstate',route);
// links inside the app stay on this page (no reload)
R.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="?"]');if(!a||e.ctrlKey||e.metaKey||e.shiftKey)return;e.preventDefault();var o={};a.getAttribute('href').slice(1).split('&').forEach(function(kv){if(!kv)return;var p=kv.split('=');o[decodeURIComponent(p[0])]=decodeURIComponent(p[1]||'')});SHOWN=12;go(o)});
route();
})();"""
