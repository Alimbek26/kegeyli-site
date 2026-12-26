# Telegram posts promoted to the hand-written News page ("Tańlanǵan jańalıqlar") with full 4-language texts.
# Each entry becomes a normal news.NEWS post (comments, share buttons, gallery…); its photos stay in R2 (taken from the
# archive data by Telegram post number `tg`). Posts listed here or in ALSO_IN_NEWS are left out of the Telegram archive
# lists, so the same news is not shown twice. To add one: copy an entry, set tg, date, tag, title, text (kaa, en, uz, ru).
import json as _json
import os as _os

R2 = "https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/"   # same as tgnews.FILES
CHANNEL = "https://t.me/Kegeyliqanigelestirilgenmektebi/"

# Telegram posts that already have their own hand-written news.py entry (same event).
ALSO_IN_NEWS = {8878, 8879, 8880, 8859}
# The same, with the News page the old archive address forwards to (build.py checks that the page exists).
SAME_AS_NEWS = {
 8934: "news/2026-12-17-school-champions-project-stage-6-our/",
 7589: "news/2026-01-29-our-school-is-now-an-official/",
 6225: "news/2025-05-17-aynura-turganbaeva-wins-a-16-000/",
 5865: "news/2025-04-04-ayjamal-abdullaeva-receives-offers-from-two/",
 5867: "news/2025-04-04-ayjamal-abdullaeva-receives-offers-from-two/",
 5346: "news/2025-01-20-ayjamal-abdullaeva-admitted-to-colorado-state/",
 1029: "news/2023-02-07-two-of-our-students-win-pdp/",
 1031: "news/2023-02-07-two-of-our-students-win-pdp/",
}

POSTS = [
 dict(tg=8890, date="2026-12-08", tag="event",
  title=("«Konstituciya — huqıqımız hám erkinligimiz kepili»: Konstituciya kúnine arnalǵan bayram ilajı",
         "“The Constitution guarantees our rights and freedoms”: Constitution Day celebration",
         "«Konstitutsiya — huquq va erkinliklarimiz kafolati»: Konstitutsiya kuniga bag‘ishlangan bayram tadbiri",
         "«Конституция — гарант наших прав и свобод»: праздник ко Дню Конституции"),
  card=("Konstituciya kúnine arnalǵan bayram ilajı", "Constitution Day celebration", "Konstitutsiya kuni bayram tadbiri", "Праздник ко Дню Конституции"),
  text=("8-dekabr — Ózbekstan Respublikası Konstituciyası qabıl etilgen kún múnásibeti menen mektebimizde «Konstituciya — huqıqımız hám erkinligimiz kepili» atlı bayram ilajı kóterińki ruwxta ótti.\n\n"
        "Oqıwshılar Konstituciya haqqında maǵlıwmatlar berdi, kórkem sózler oqıdı, saxnalıq kórinisler qoydı hám intellektual soraw-juwap tapsırmaların orınladı.\n\n"
        "Ilajdıń tiykarǵı maqseti — jas áwladtıń huqıqıy sawatlılıǵın arttırıw, óz huqıq hám minnetlerin biliwge, nızamlarǵa húrmet penen qarawǵa úyretiw hám Watanǵa sadıq, juwapkershilikli puqaralardı tárbiyalaw.\n\n"
        "Konstituciya — insan qádir-qımbatı, ádalat, teńlik hám erkinliktiń bekkem tiykarı. Jasay ber, erkin hám abat Ózbekstan!",
        "On 8 December, the day the Constitution of the Republic of Uzbekistan was adopted, our school held a festive event titled “The Constitution guarantees our rights and freedoms”.\n\n"
        "Students presented facts about the Constitution, recited poems, performed short stage scenes and took part in a quiz.\n\n"
        "The main aim of the event was to raise young people’s legal literacy: to know their rights and duties, to respect the law, and to grow up as loyal and responsible citizens of their country.\n\n"
        "The Constitution is the firm foundation of human dignity, justice, equality and freedom. Long live a free and prosperous Uzbekistan!",
        "8-dekabr — O‘zbekiston Respublikasi Konstitutsiyasi qabul qilingan kun munosabati bilan maktabimizda «Konstitutsiya — huquq va erkinliklarimiz kafolati» nomli bayram tadbiri ko‘tarinki ruhda o‘tdi.\n\n"
        "O‘quvchilar Konstitutsiya haqida ma’lumotlar berdi, badiiy so‘zlar o‘qidi, sahna ko‘rinishlari qo‘ydi va intellektual savol-javob topshiriqlarini bajardi.\n\n"
        "Tadbirning asosiy maqsadi — yosh avlodning huquqiy savodxonligini oshirish, o‘z huquq va burchlarini bilishga, qonunlarga hurmat bilan qarashga o‘rgatish hamda Vatanga sodiq, mas’uliyatli fuqarolarni tarbiyalash.\n\n"
        "Konstitutsiya — inson qadr-qimmati, adolat, tenglik va erkinlikning mustahkam poydevori. Yashasin erkin va obod O‘zbekiston!",
        "8 декабря, в день принятия Конституции Республики Узбекистан, в нашей школе прошёл праздник «Конституция — гарант наших прав и свобод».\n\n"
        "Ученики рассказали о Конституции, читали стихи, показали сценки и ответили на вопросы викторины.\n\n"
        "Главная цель мероприятия — повысить правовую грамотность молодёжи: знать свои права и обязанности, уважать закон и расти верными Родине, ответственными гражданами.\n\n"
        "Конституция — прочная основа человеческого достоинства, справедливости, равенства и свободы. Да здравствует свободный и процветающий Узбекистан!")),

 dict(tg=8884, date="2026-12-05", tag="event",
  title=("5-klass oqıwshıları ushın «Bilimge jol kitaptan baslanadı» ilajı",
         "“The road to knowledge starts with a book”: a reading event for 5th graders",
         "5-sinf o‘quvchilari uchun «Bilimga yo‘l kitobdan boshlanadi» tadbiri",
         "«Путь к знаниям начинается с книги»: мероприятие для пятиклассников"),
  card=("«Bilimge jol kitaptan baslanadı»", "“The road to knowledge starts with a book”", "«Bilimga yo‘l kitobdan boshlanadi»", "«Путь к знаниям начинается с книги»"),
  text=("Mektebimizdiń 5-klass oqıwshıları qatnasında «Bilimge jol kitaptan baslanadı» atamasında mazmunlı hám qızıqlı ilaj ótkerildi.\n\n"
        "Oqıwshılarǵa kitap oqıwdıń paydası, kitaptıń insan turmısındaǵı ornı hám onıń bilim menen tárbiyanıń deregi ekeni haqqında aytıp berildi. Oqıwshılar kitap haqqında óz pikirlerin bildirip, súyikli kitapları haqqında sóyledi.\n\n"
        "Sonday-aq kitapqa baylanıslı soraw-juwaplar, qızıqlı tapsırmalar hám oyınlar shólkemlestirildi.\n\n"
        "Ilajdı Tárbiya páni oqıtıwshısı Gúlbáhár Uteshova hám kitapxanashı Feruza Seytnazarova shólkemlestirdi. Ilajdan qısqa videonı Telegram kanalımızda kóriwge boladı.",
        "Our 5th-grade students took part in a lively event called “The road to knowledge starts with a book”.\n\n"
        "They talked about why reading matters, the place of books in our lives, and books as a source of knowledge and upbringing. Students shared their own thoughts and told the others about their favourite books.\n\n"
        "There were also book-themed questions, fun tasks and games.\n\n"
        "The event was organised by upbringing teacher Gúlbáhár Uteshova and school librarian Feruza Seytnazarova. A short video of the event is on our Telegram channel.",
        "Maktabimizning 5-sinf o‘quvchilari ishtirokida «Bilimga yo‘l kitobdan boshlanadi» nomli mazmunli va qiziqarli tadbir o‘tkazildi.\n\n"
        "O‘quvchilarga kitob o‘qishning foydasi, kitobning inson hayotidagi o‘rni hamda bilim va tarbiya manbai ekani haqida so‘zlab berildi. O‘quvchilar kitob haqida o‘z fikrlarini bildirib, sevimli kitoblari haqida gapirib berdi.\n\n"
        "Shuningdek, kitobga oid savol-javoblar, qiziqarli topshiriqlar va o‘yinlar tashkil etildi.\n\n"
        "Tadbirni Tarbiya fani o‘qituvchisi Gulbahor Uteshova va kutubxonachi Feruza Seytnazarova tashkil etdi. Tadbirdan qisqa videoni Telegram kanalimizda ko‘rish mumkin.",
        "В нашей школе для учеников 5-х классов прошло интересное мероприятие «Путь к знаниям начинается с книги».\n\n"
        "Ребятам рассказали о пользе чтения, о роли книги в жизни человека и о книге как источнике знаний и воспитания. Ученики делились своими мыслями и рассказывали о любимых книгах.\n\n"
        "Также были вопросы о книгах, интересные задания и игры.\n\n"
        "Мероприятие организовали учитель предмета «Тарбия» Гульбахор Утешова и библиотекарь Феруза Сейтназарова. Короткое видео — на нашем Telegram-канале.")),

 dict(tg=8876, date="2026-12-02", tag="result",
  title=("«Yangi O‘zbekiston» gazetasında maqalamız járiyalandı",
         "Our article published in the “Yangi O‘zbekiston” newspaper",
         "«Yangi O‘zbekiston» gazetasida maqolamiz e’lon qilindi",
         "Наша статья опубликована в газете «Yangi O‘zbekiston»"),
  text=("«Yangi O‘zbekiston» gazetasınıń 2026-jıl 2-dekabrdegi 249-sanında «Samoda bitilgan serhikmat satrlar — ertamiz egalarini katta marralarga undaydi» atlı maqalamız járiyalandı.\n\n"
        "Maqalanıń PDF nusqasına silteme Telegramdaǵı originalda berilgen.",
        "Issue 249 of the “Yangi O‘zbekiston” newspaper, dated 2 December 2026, published our article “Samoda bitilgan serhikmat satrlar — ertamiz egalarini katta marralarga undaydi”.\n\n"
        "A link to the article in PDF is in the original Telegram post.",
        "«Yangi O‘zbekiston» gazetasining 2026-yil 2-dekabr kungi 249-sonida «Samoda bitilgan serhikmat satrlar — ertamiz egalarini katta marralarga undaydi» nomli maqolamiz e’lon qilindi.\n\n"
        "Maqolaning PDF nusxasiga havola Telegramdagi asl postda berilgan.",
        "В номере 249 газеты «Yangi O‘zbekiston» от 2 декабря 2026 года опубликована наша статья «Samoda bitilgan serhikmat satrlar — ertamiz egalarini katta marralarga undaydi».\n\n"
        "Ссылка на статью в PDF — в оригинальном посте в Telegram.")),

 dict(tg=8868, date="2026-12-01", tag="event",
  title=("Narkomaniyaǵa qarsı gúres — salamat keleshek ushın: profilaktikalıq ilaj",
         "Fighting drug addiction for a healthy future: a prevention event",
         "Giyohvandlikka qarshi kurash — sog‘lom kelajak uchun: profilaktik tadbir",
         "Борьба с наркоманией ради здорового будущего: профилактическое мероприятие"),
  card=("Narkomaniyaǵa qarsı gúres — salamat keleshek ushın", "Fighting drug addiction for a healthy future", "Giyohvandlikka qarshi — sog‘lom kelajak uchun", "Против наркомании — за здоровое будущее"),
  text=("Mektebimizde narkomaniyaǵa qarsı gúresiw, jaslar arasında salamat turmıs tárizin násiyatlaw hám zıyanlı ádetlerdiń aldın alıwǵa arnalǵan profilaktikalıq ilaj bolıp ótti.\n\n"
        "Ilajda narkotik zatlardıń insan densawlıǵına, shańaraqqa hám jámiyetke keltiretuǵın zıyanı túsindirildi. Zıyanlı ádetlerdiń aldın alıwda durıs tańlaw jasaw, bos waqıttı mazmunlı ótkeriw hám salamat ortalıq jaratıwdıń áhmiyeti aytılıp, oqıwshılarǵa paydalı keńesler berildi.\n\n"
        "Sonday-aq jaslardıń huqıqıy sawatlılıǵın arttırıw, óz densawlıǵına juwapkershilik penen qaraw hám qıyın jaǵdaylarda durıs sheshim qabıllaw máselelerine itibar qaratıldı. Narkomaniyanıń aldın alıw tek bir adamnıń emes, pútkil jámiyettiń ortaq wazıypası ekeni atap ótildi.",
        "Our school held a prevention event against drug addiction, promoting a healthy lifestyle among young people and preventing harmful habits.\n\n"
        "Speakers explained the harm that drugs do to a person’s health, to families and to society. They talked about making the right choices, spending free time well and creating a healthy environment, and gave students practical advice.\n\n"
        "The event also focused on legal literacy, taking responsibility for one’s own health and making the right decisions in difficult situations. Preventing drug addiction, it was stressed, is not one person’s task but a shared duty of the whole community.",
        "Maktabimizda giyohvandlikka qarshi kurashish, yoshlar orasida sog‘lom turmush tarzini targ‘ib qilish va zararli odatlarning oldini olishga qaratilgan profilaktik tadbir bo‘lib o‘tdi.\n\n"
        "Tadbirda giyohvand moddalarning inson salomatligi, oila va jamiyatga yetkazadigan zarari tushuntirildi. Zararli odatlarning oldini olishda to‘g‘ri tanlov qilish, bo‘sh vaqtni mazmunli o‘tkazish va sog‘lom muhit yaratishning ahamiyati aytilib, o‘quvchilarga foydali maslahatlar berildi.\n\n"
        "Shuningdek, yoshlarning huquqiy savodxonligini oshirish, o‘z salomatligiga mas’uliyat bilan qarash va qiyin vaziyatlarda to‘g‘ri qaror qabul qilish masalalariga e’tibor qaratildi. Giyohvandlikning oldini olish bir kishining emas, butun jamiyatning umumiy vazifasi ekani ta’kidlandi.",
        "В нашей школе прошло профилактическое мероприятие против наркомании, посвящённое здоровому образу жизни молодёжи и предупреждению вредных привычек.\n\n"
        "Ученикам объяснили, какой вред наркотики наносят здоровью человека, семье и обществу. Говорили о правильном выборе, полезном досуге и здоровой среде, дали практические советы.\n\n"
        "Внимание уделили и правовой грамотности, ответственному отношению к своему здоровью и умению принимать верные решения в трудных ситуациях. Подчеркнули, что профилактика наркомании — общая задача всего общества, а не одного человека.")),

 dict(tg=8854, date="2026-12-01", tag="event",
  title=("Qaraqalpaq tili kúni: muǵallimler ushın qızıqlı seminar-trening",
         "Karakalpak Language Day: a lively workshop for teachers",
         "Qoraqalpoq tili kuni: o‘qituvchilar uchun qiziqarli seminar-trening",
         "День каракалпакского языка: увлекательный семинар-тренинг для учителей"),
  card=("Til kúni: muǵallimler ushın seminar-trening", "Language Day workshop for teachers", "Til kuni: o‘qituvchilar uchun seminar", "День языка: семинар для учителей"),
  text=("Qaraqalpaq tiline mámleketlik til statusı berilgeniniń 37 jıllıǵına arnalǵan ilajlar sheńberinde mektebimizde muǵallimler ushın seminar-trening ótkerildi.\n\n"
        "Seminarda hár bir oqıtıwshı bayram qutlıqlawın óz pániniń tilinde jazdı: máselen, fizika muǵallimleri fizikalıq terminlerdi paydalanıp kásiplesleri tilek bildirdi.\n\n"
        "Basqa da interaktiv metodlar menen seminar qızıqlı hám emocionallıq máwritlerge bay boldı.",
        "As part of the events for the 37th anniversary of Karakalpak becoming a state language, our school held a workshop for teachers.\n\n"
        "Each teacher wrote a holiday greeting in the language of their own subject: physics teachers, for example, wished their colleagues well using terms from physics.\n\n"
        "With other interactive methods too, the workshop was fun and full of warm moments.",
        "Qoraqalpoq tiliga davlat tili maqomi berilganining 37 yilligiga bag‘ishlangan tadbirlar doirasida maktabimizda o‘qituvchilar uchun seminar-trening o‘tkazildi.\n\n"
        "Seminarda har bir o‘qituvchi bayram tabrigini o‘z fanining tilida yozdi: masalan, fizika o‘qituvchilari fizik atamalardan foydalanib hamkasblariga tilak bildirdi.\n\n"
        "Boshqa interaktiv usullar bilan ham seminar qiziqarli va hissiyotlarga boy bo‘ldi.",
        "В рамках мероприятий к 37-летию придания каракалпакскому языку статуса государственного в нашей школе прошёл семинар-тренинг для учителей.\n\n"
        "Каждый учитель написал праздничное поздравление «на языке» своего предмета: например, учителя физики поздравили коллег, используя физические термины.\n\n"
        "Благодаря и другим интерактивным методам семинар получился интересным и эмоциональным.")),
]

IN_NEWS = {p["tg"] for p in POSTS} | ALSO_IN_NEWS | set(SAME_AS_NEWS)


def entries():
    """POSTS as news.NEWS entries, with photos from the Telegram archive (R2) and a link to the original post."""
    d = _os.path.join(_os.path.dirname(__file__), "data", "tg")
    media = {}
    if _os.path.isdir(d):
        for f in _os.listdir(d):
            if f[:4].isdigit() and f.endswith(".json"):
                with open(_os.path.join(d, f), encoding="utf-8") as fh:
                    for p in _json.load(fh):
                        media[p["id"]] = [m["k"] for m in p.get("media", []) if m.get("k")]
    out = []
    for e in POSTS:
        n = {k: v for k, v in e.items() if k != "tg"}
        keys = media.get(e["tg"], [])
        n["url"] = CHANNEL + str(e["tg"])
        if keys:
            n["photo"] = R2 + keys[0] + ".webp"
            n["photo_t"] = R2 + keys[0] + "-t.webp"
            if len(keys) > 1:
                n["gallery"] = [R2 + k for k in keys]
                n["gext"], n["gext_t"] = ".webp", "-t.webp"
        out.append(n)
    return out
