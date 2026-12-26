# "Support our website" (donations) page, 4 languages. Approved by the school director (2026-11-30).
# Money goes DIRECTLY to the website's account at ahost.uz (hosting and domain provider) — never to a person.
# To record a donation: add a line to DONATIONS (only with the donor's consent to be listed; name=None → "Anonymous").
# Keep the receipts privately; "verified": True shows a ✓ on the page. Do not publish receipt images.
# To record a payment to the provider: add a line to SPENDING.
import datetime as _dt
SUB = "donate/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Saytımızdı qollap-quwatlaw", "Support our website", "Saytimizni qo‘llab-quvvatlash", "Поддержать сайт")
DESC = L("Mektep saytınıń jıllıq domen hám hosting tólemlerine erikli járdem: maqset, tólem tártibi hám járdem bergenler dizimi.",
         "Voluntary support for the school website’s yearly domain and hosting costs: the goal, how to give, and the list of supporters.",
         "Maktab saytining yillik domen va hosting to‘lovlariga ixtiyoriy yordam: maqsad, to‘lov tartibi va yordam berganlar ro‘yxati.",
         "Добровольная поддержка ежегодной оплаты домена и хостинга сайта школы: цель, способ оплаты и список поддержавших.")

PROVIDER = "ahost.uz"
PROVIDER_URL = "https://ahost.uz"
ACCOUNT_ID = "U9095"        # the website's account ID at ahost.uz — fill in before publishing
YEAR = "2027"          # the year the current goal pays for
COSTS = [  # (item, yearly cost in UZS)
 (L("Domen (kegeyliqm.uz)", "Domain (kegeyliqm.uz)", "Domen (kegeyliqm.uz)", "Домен (kegeyliqm.uz)"), 27000),
 (L("Hosting hám basqa shıǵınlar", "Hosting and other expenses", "Hosting va boshqa xarajatlar", "Хостинг и прочие расходы"), 573000),
]
# (date "YYYY-MM-DD", name or None for anonymous, amount UZS, verified)
DONATIONS = [
 ("2024", "Alimbek Jumamuratov", 832000, False),   # other payments since 2024, as stated by the donor (date "YYYY" = "since YYYY")
 ("2024-08-20", "Alimbek Jumamuratov", 42000, True),
 ("2024-12-06", "Alimbek Jumamuratov", 25000, True),
 ("2025-06-12", "Alimbek Jumamuratov", 40000, True),
 ("2025-10-09", "Alimbek Jumamuratov", 30000, True),
 ("2025-10-09", "Alimbek Jumamuratov", 10000, True),
 ("2026-11-30", "Alimbek Jumamuratov", 1000, True),
]
# (date, what was paid for (4 langs), amount UZS)
SPENDING = [
 ("2024", L("Basqa tólemler: domen, hosting, plaginler hám JI quralları", "Other payments: domain, hosting, plugins and AI tools", "Boshqa to‘lovlar: domen, hosting, plaginlar va SI vositalari", "Прочие платежи: домен, хостинг, плагины и ИИ-инструменты"), 739726),   # = all donations 980 000 − balance 7 274 − itemised 233 000
 ("2025-10-09", L("Ahost.uz hisob-fakturası #503425", "Ahost.uz invoice #503425", "Ahost.uz hisob-fakturasi #503425", "Счёт Ahost.uz #503425"), 200000),
 ("2025-10-09", L("Ahost.uz hisob-fakturası #503429", "Ahost.uz invoice #503429", "Ahost.uz hisob-fakturasi #503429", "Счёт Ahost.uz #503429"), 26000),
 ("2025-10-09", L("Ahost.uz hisob-fakturası #503439", "Ahost.uz invoice #503439", "Ahost.uz hisob-fakturasi #503439", "Счёт Ahost.uz #503439"), 7000),
]
BALANCE = (7274, "2026-11-30")   # current balance on the ahost.uz account (UZS, date checked) — update when it changes
DONOR_PROFILES = {  # donor name -> (profile page under the language folder, photo from the site root)
 "Alimbek Jumamuratov": ("leadership/alimbek-jumamuratov/", "photos/leaders/alimbek-jumamuratov-s.jpg"),
}
TG_USER = "mr_successor"   # send payment screenshots here
HOTLINE = "+998 71 202 09 09"   # Ministry of Preschool and School Education hotline

T = {
 "hero_h": L("Saytımız hámme ushın biypul — onı birge saqlayıq", "Our website is free for everyone — let’s keep it running together",
             "Saytimiz hamma uchun bepul — uni birga saqlaylik", "Наш сайт бесплатен для всех — давайте поддержим его вместе"),
 "hero_p": L("Bul sayt oqıwshılarǵa, ata-analarǵa hám pitkeriwshilerge sabaq kestesi, qabıllaw, nátiyjeler hám kóp basqa maǵlıwmattı tórt tilde beredi. Onı islep turıwı ushın jılına domen hám hosting tólemi kerek.",
             "This site gives students, parents and graduates the timetable, admission information, results and much more, in four languages. Keeping it online needs a yearly domain and hosting payment.",
             "Bu sayt o‘quvchilar, ota-onalar va bitiruvchilarga dars jadvali, qabul, natijalar va boshqa ko‘p ma’lumotni to‘rt tilda beradi. Uning ishlashi uchun yiliga domen va hosting to‘lovi kerak.",
             "Сайт даёт ученикам, родителям и выпускникам расписание, сведения о приёме, результаты и многое другое на четырёх языках. Чтобы он работал, нужна ежегодная оплата домена и хостинга."),
 "goal": L("{y}-jıl ushın maqset", "Goal for {y}", "{y}-yil uchun maqsad", "Цель на {y} год"),
 "raised": L("jıynaldı", "raised", "yig‘ildi", "собрано"),
 "of": L("/", "of", "/", "из"),
 "left": L("Qalǵanı: {n}", "Still needed: {n}", "Qolgani: {n}", "Осталось: {n}"),
 "done": L("Maqsetke jetildi — raxmet!", "Goal reached — thank you!", "Maqsadga erishildi — rahmat!", "Цель достигнута — спасибо!"),
 "sum": L("so‘m", "UZS", "so‘m", "сум"),
 "vol_h": L("Tolıq erikli", "Completely voluntary", "To‘liq ixtiyoriy", "Полностью добровольно"),
 "vol_p": L("Járdem beriw tolıq erikli. Ol qabıllawǵa, bahalarǵa yamasa oqıwshıǵa bolǵan qatnasqa hesh qanday tásir etpeydi. Hesh kim — muǵallim de, klass basshısı da — sizden pul talap ete almaydı. Eger kimdur talap etse, Mektepke shekemgi hám mektep bilimlendiriwi ministrliginiń isenim telefonına xabar beriń: {h}.",
             "Giving is completely voluntary. It has no effect on admission, grades or how any student is treated. No one — no teacher or class teacher — may ask you for money. If anyone does, report it to the Ministry of Preschool and School Education hotline: {h}.",
             "Yordam berish to‘liq ixtiyoriy. U qabulga, baholarga yoki o‘quvchiga bo‘lgan munosabatga hech qanday ta’sir qilmaydi. Hech kim — o‘qituvchi ham, sinf rahbari ham — sizdan pul talab qila olmaydi. Agar kimdir talab qilsa, Maktabgacha va maktab ta’limi vazirligining ishonch telefoniga xabar bering: {h}.",
             "Помощь полностью добровольна. Она никак не влияет на приём, оценки или отношение к ученику. Никто — ни учитель, ни классный руководитель — не вправе требовать у вас деньги. Если такое случится, сообщите на телефон доверия Министерства дошкольного и школьного образования: {h}."),
 "costs_h": L("Pul nege jumsaladı", "What the money pays for", "Pul nimaga sarflanadi", "На что идут деньги"),
 "costs_p": L("Saytımızdıń jıllıq shıǵınları:", "The website’s yearly costs:", "Saytimizning yillik xarajatlari:", "Ежегодные расходы сайта:"),
 "total": L("Barlıǵı, jılına", "Total per year", "Jami, yiliga", "Итого в год"),
 "direct_h": L("Pul tikkeley provayderge túsedi", "The money goes straight to the provider", "Pul to‘g‘ridan-to‘g‘ri provayderga tushadi", "Деньги поступают напрямую провайдеру"),
 "direct_p": L("Siz saytımızdıń {p} xızmetindegi esabın tikkeley toltırasız. Pul hesh bir adamǵa túspeydi hám tek saytımızdıń domen, hosting hám basqa shıǵınlarına jumsaladı.",
               "You top up the website’s own account at {p} directly. The money does not go to any person and can only be used for the website’s domain, hosting and other expenses.",
               "Siz saytimizning {p} xizmatidagi hisobini to‘g‘ridan-to‘g‘ri to‘ldirasiz. Pul hech bir shaxsga tushmaydi va faqat saytimizning domen, hosting va boshqa xarajatlari uchun ishlatiladi.",
               "Вы пополняете счёт сайта в {p} напрямую. Деньги не попадают ни к какому человеку и идут только на домен, хостинг и прочие расходы сайта."),
 "how_h": L("Qalay járdem beriw múmkin", "How to give", "Qanday yordam berish mumkin", "Как помочь"),
 "s1": L("Tólem ilovasın ashıń", "Open your payment app", "To‘lov ilovasini oching", "Откройте платёжное приложение"),
 "s1p": L("Click yamasa basqa tólem ilovası. «Tólem» bólimine ótip, «ahost» dep izleń hám Ahost.uz tańlań.", "Click or any similar payment app. Go to Payment, search “ahost” and choose Ahost.uz.", "Click yoki boshqa to‘lov ilovasi. «To‘lov» bo‘limiga o‘tib, «ahost» deb qidiring va Ahost.uz ni tanlang.", "Click или любое похожее приложение. В разделе «Оплата» найдите «ahost» и выберите Ahost.uz."),
 "s2": L("Subscriber ID-ge U9095 jazıń", "Enter U9095 as Subscriber ID", "Subscriber ID ga U9095 yozing", "Введите U9095 в поле Subscriber ID"),
 "s2p": L("Bul — saytımızdıń ahost.uz esabı. Joqarıdaǵı ID-di kóshirip alıwıńızǵa boladı.", "This is our website’s ahost.uz account. You can copy the ID above.", "Bu — saytimizning ahost.uz hisobi. Yuqoridagi ID ni nusxalashingiz mumkin.", "Это счёт нашего сайта в ahost.uz. ID можно скопировать выше."),
 "s3": L("Summanı jazıp, tóleń", "Enter the amount and pay", "Summani yozib, to‘lang", "Введите сумму и оплатите"),
 "s3p": L("Hár qanday summa járdem beredi. Tólemnen aldın ekranda Ahost.uz hám U9095 ekenin tekseriń.", "Any amount helps. Before paying, check the screen shows Ahost.uz and U9095.", "Har qanday summa yordam beradi. To‘lashdan oldin ekranda Ahost.uz va U9095 ekanini tekshiring.", "Любая сумма помогает. Перед оплатой проверьте, что на экране Ahost.uz и U9095."),
 "s4": L("Skrinshottı jiberiń", "Send us the screenshot", "Skrinshotni yuboring", "Пришлите скриншот"),
 "s4p": L("«Tólem orınlandı» ekranınıń skrinshotın Telegramda @mr_successor ǵa jiberiń — atıńız dizimge qosıladı (yamasa «Anonim» dep jazıń). Karta balansı kórinbewi ushın tek sol ekrandı jiberiń.", "Send a screenshot of the “Payment completed” screen to @mr_successor on Telegram and you will be added to the list (or write “Anonymous”). Send only that screen so your card balance is not shown.", "«To‘lov amalga oshirildi» ekranining skrinshotini Telegramda @mr_successor ga yuboring — ismingiz ro‘yxatga qo‘shiladi (yoki «Anonim» deb yozing). Karta balansi ko‘rinmasligi uchun faqat shu ekranni yuboring.", "Пришлите скриншот экрана «Платёж выполнен» в Telegram @mr_successor — вас добавят в список (или напишите «Аноним»). Отправляйте только этот экран, чтобы не был виден баланс карты."),
 "lead": L("Click yamasa sonday basqa tólem ilovası arqalı bir neshe sekundta.", "In a few seconds with Click or any similar payment app.", "Click yoki shunga o‘xshash boshqa to‘lov ilovasi orqali bir necha soniyada.", "За несколько секунд через Click или любое похожее платёжное приложение."),
 "via": L("arqalı", "via", "orqali", "через"),
 "imp_h": L("Siziń járdemińiz neni qaplaydı", "What your gift covers", "Yordamingiz nimani qoplaydi", "Что покроет ваш вклад"),
 "imp_hint": L("Summanı tańlań — telefonda qalay kórinetuǵının kóresiz.", "Pick an amount to see it on the phone.", "Summani tanlang — telefonda qanday ko‘rinishini ko‘rasiz.", "Выберите сумму — увидите её на телефоне."),
 "i1": L("domen bir jılǵa", "the domain for a whole year", "domen bir yilga", "домен на целый год"),
 "i2": L("bir ay hosting", "one month of hosting", "bir oy hosting", "месяц хостинга"),
 "i3": L("eki ay hosting", "two months of hosting", "ikki oy hosting", "два месяца хостинга"),
 "i4": L("pútkil jıl — sayt tolıq tólendi", "the whole year — the site is fully paid", "butun yil — sayt to‘liq to‘landi", "весь год — сайт полностью оплачен"),
 "flow_h": L("Pul qalay barıp jetedi", "How your money travels", "Pul qanday yetib boradi", "Как идут деньги"),
 "f1": L("Siz", "You", "Siz", "Вы"), "f1p": L("hár qanday summa", "any amount", "har qanday summa", "любая сумма"),
 "f2": L("Tólem ilovası", "Payment app", "To‘lov ilovasi", "Платёжное приложение"), "f2p": L("Click hám basqalar", "Click and others", "Click va boshqalar", "Click и другие"),
 "f3": L("Ahost.uz esabı", "Ahost.uz account", "Ahost.uz hisobi", "Счёт Ahost.uz"),
 "f4": L("Sayt islep tur", "Site stays online", "Sayt ishlab turadi", "Сайт работает"), "f4p": L("4 tilde, hámme ushın", "in 4 languages, for all", "4 tilda, hamma uchun", "на 4 языках, для всех"),
 "sup_n": L("járdem beriwshi", "supporters", "yordamchi", "поддержавших"),
 "phone_ok": L("Tólem orınlandı", "Payment completed", "To‘lov amalga oshirildi", "Платёж выполнен"),
 "tg_send": L("Skrinshottı jiberiw", "Send screenshot", "Skrinshot yuborish", "Отправить скриншот"),
 "alltime": L("Barlıq waqıt dawamında: {n} · {k} járdem", "All time: {n} · {k} gifts", "Butun davr mobaynida: {n} · {k} ta yordam", "За всё время: {n} · {k} взносов"),
 "spent_tot": L("Barlıǵı tólendi: {n}", "Total paid: {n}", "Jami to‘landi: {n}", "Всего оплачено: {n}"),
 "gifts": L("járdem", "gifts", "ta yordam", "взносов"),
 "show": L("Barlıǵın kórsetiw", "Show all gifts", "Hammasini ko‘rsatish", "Показать все"),
 "bal": L("Ahost.uz esabındaǵı házirgi balans", "Current balance on the Ahost.uz account", "Ahost.uz hisobidagi joriy balans", "Текущий баланс счёта Ahost.uz"),
 "asof": L("{d} jaǵdayına", "as of {d}", "{d} holatiga", "на {d}"),
 "since": L("{y}-jıldan beri", "since {y}", "{y}-yildan beri", "с {y} года"),
 "profile": L("Profilin ashıw", "Open profile", "Profilni ochish", "Открыть профиль"),
 "id": L("Esap ID", "Account ID", "Hisob ID", "ID счёта"),
 "copy": L("Kóshiriw", "Copy", "Nusxalash", "Копировать"),
 "copied": L("Kóshirildi ✓", "Copied ✓", "Nusxalandi ✓", "Скопировано ✓"),
 "id_soon": L("ID tez arada kórsetiledi", "The ID will be shown here soon", "ID tez orada ko‘rsatiladi", "ID скоро появится здесь"),
 "open": L("{p} saytın ashıw", "Open {p}", "{p} saytini ochish", "Открыть {p}"),
 "donors_h": L("Járdem bergenler", "Supporters", "Yordam berganlar", "Поддержавшие"),
 "donors_p": L("Raxmet! Dizimde tek ruxsat bergenlerdiń atı kórsetiledi. ✓ — chek tekserilgen.", "Thank you! Names are shown only with permission. ✓ — receipt checked.",
               "Rahmat! Ro‘yxatda faqat rozilik berganlarning ismi ko‘rsatiladi. ✓ — chek tekshirilgan.", "Спасибо! Имена показываются только с согласия. ✓ — чек проверен."),
 "anon": L("Anonim", "Anonymous", "Anonim", "Аноним"),
 "date": L("Sáne", "Date", "Sana", "Дата"), "who": L("Kim", "Supporter", "Kim", "Кто"), "amount": L("Summa", "Amount", "Summa", "Сумма"),
 "verified": L("Tekserilgen", "Verified", "Tekshirilgan", "Проверено"),
 "first": L("Birinshi járdem beriwshi bolıń!", "Be the first supporter!", "Birinchi yordam beruvchi bo‘ling!", "Станьте первым, кто поддержит сайт!"),
 "spent_h": L("Jumsalǵan qarjı", "How the money was spent", "Sarflangan mablag‘", "Как потрачены деньги"),
 "spent_none": L("Házirshe tólemler joq. Hár bir tólem usı jerde kórsetiledi.", "No payments yet. Every payment will be listed here.", "Hozircha to‘lovlar yo‘q. Har bir to‘lov shu yerda ko‘rsatiladi.", "Пока платежей нет. Каждый платёж будет указан здесь."),
 "other_h": L("Pulsız járdem de úlken járdem", "You can help without money too", "Pulsiz yordam ham katta yordam", "Помочь можно и без денег"),
 "o1": L("Súwretler hám waqıyalar", "Photos and events", "Rasmlar va tadbirlar", "Фото и события"),
 "o1p": L("Mektep ómirinen súwret hám jańalıqlar jiberiń.", "Send photos and news from school life.", "Maktab hayotidan rasm va yangiliklar yuboring.", "Присылайте фото и новости школьной жизни."),
 "o2": L("Pitkeriwshi tariyxı", "Graduate stories", "Bitiruvchi hikoyasi", "Истории выпускников"),
 "o2p": L("Pitkeriwshi bolsańız, tariyxıńızdı bólisiń.", "If you are a graduate, share your story.", "Bitiruvchi bo‘lsangiz, hikoyangizni ulashing.", "Если вы выпускник — поделитесь историей."),
 "o3": L("Awdarma hám qátelikler", "Translations and fixes", "Tarjima va xatolar", "Переводы и ошибки"),
 "o3p": L("Qátelik kórseńiz yamasa awdarmanı jaqsılawǵa járdem bere alsańız, jazıń.", "Spotted a mistake or can improve a translation? Write to us.", "Xato ko‘rsangiz yoki tarjimani yaxshilashga yordam bera olsangiz, yozing.", "Заметили ошибку или можете улучшить перевод? Напишите нам."),
 "faq_h": L("Sorawlar", "Questions", "Savollar", "Вопросы"),
 "q1": L("Járdem beriw májbúriy me?", "Is giving required?", "Yordam berish majburiymi?", "Это обязательно?"),
 "a1": L("Yaq. Bul tolıq erikli hám oqıwshılarǵa hesh qanday tásir etpeydi.", "No. It is completely voluntary and has no effect on any student.", "Yo‘q. Bu to‘liq ixtiyoriy va o‘quvchilarga hech qanday ta’sir qilmaydi.", "Нет. Это полностью добровольно и никак не влияет на учеников."),
 "q2": L("Pul kimge túsedi?", "Who receives the money?", "Pul kimga tushadi?", "Кто получает деньги?"),
 "a2": L("Hesh bir adamǵa emes — tikkeley saytımızdıń {p} xızmetindegi esabına.", "No person — it goes directly to the website’s account at {p}.", "Hech bir shaxsga emas — to‘g‘ridan-to‘g‘ri saytimizning {p} xizmatidagi hisobiga.", "Никакому человеку — напрямую на счёт сайта в {p}."),
 "q3": L("Atımdı kórsetpewge bola ma?", "Can I stay anonymous?", "Ismimni ko‘rsatmaslik mumkinmi?", "Можно ли остаться анонимом?"),
 "a3": L("Awa. Ruxsatıńızsız atıńız kórsetilmeydi.", "Yes. Your name is never shown without your permission.", "Ha. Roziligingizsiz ismingiz ko‘rsatilmaydi.", "Да. Без вашего согласия имя не публикуется."),
 "q4": L("Chekim saytta kórsetile me?", "Will my receipt be published?", "Chekim saytda ko‘rsatiladimi?", "Будет ли опубликован мой чек?"),
 "a4": L("Yaq. Chekte jeke hám bank maǵlıwmatları bar, sol sebepli ol tek mektepte saqlanadı; saytta tek ✓ belgisi kórsetiledi.", "No. Receipts contain personal and bank details, so they are kept privately by the school; the site only shows a ✓.", "Yo‘q. Chekda shaxsiy va bank ma’lumotlari bor, shuning uchun u faqat maktabda saqlanadi; saytda faqat ✓ belgisi ko‘rsatiladi.", "Нет. В чеках есть личные и банковские данные, поэтому они хранятся только в школе; на сайте показывается лишь ✓."),
 "contact_h": L("Sorawlarıńız bar ma?", "Questions?", "Savollaringiz bormi?", "Есть вопросы?"),
}


def _fmt(n):
    return f"{n:,}".replace(",", " ")


def body(i, href, email, tg, svg, fdate, root=""):
    total = sum(c for _, c in COSTS)
    ydon = [d for d in DONATIONS if d[0][:4] in (YEAR, str(int(YEAR) - 1))]
    raised = sum(d[2] for d in ydon)
    pct = min(100, round(raised / total * 100)) if total else 0
    left = max(0, total - raised)
    s = T["sum"][i]
    _fd = fdate
    fdate = lambda d: T["since"][i].format(y=d) if len(d) == 4 else _fd(d)
    tgu = f"https://t.me/{TG_USER}"
    LOGO_C = f'<img src="{root}photos/donate/click.png" alt="Click" width="120" height="32" loading="lazy">'
    LOGO_A = f'<img src="{root}photos/donate/ahost.jpg" alt="Ahost.uz" width="56" height="56" loading="lazy">'
    I_HEART = '<path d="M12 21s-7-4.500-7-10a4 4 0 0 1 7-2.600A4 4 0 0 1 19 11c0 5.500-7 10-7 10z"/>'
    I_SHIELD = '<path d="M12 3l8 3v6c0 4.500-3.500 8-8 9-4.500-1-8-4.500-8-9V6z"/><path d="M9 12l2 2 4-4"/>'
    I_TG = '<path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/><path d="M9 13l12-9"/>'
    I_GLOBE = '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>'
    I_USER = '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>'
    # hero
    prog = (f'<div class="dnprog"><div class="dnnums"><b>{_fmt(raised)} {s}</b><em>{pct}%</em></div>'
            f'<div class="dnbar" role="progressbar" aria-valuemin="0" aria-valuemax="{total}" aria-valuenow="{raised}"><i style="width:{max(pct, 2)}%"></i></div>'
            f'<div class="dnmeta"><span>{T["raised"][i]} {T["of"][i]} <b>{_fmt(total)} {s}</b></span><span><b>{len(ydon)}</b> {T["sup_n"][i]}</span></div>'
            f'<div class="dnbal"><span>{T["bal"][i]}</span><b>{_fmt(BALANCE[0])} {s}</b><small>{T["asof"][i].format(d=fdate(BALANCE[1]))}</small></div>'
            f'<p>{T["done"][i] if left == 0 else T["left"][i].format(n=f"<b>{_fmt(left)} {s}</b>")}</p></div>')
    hero = (f'<div class="dnhero"><div class="dnhl"><span class="dnheart">{svg(I_HEART, 30)}</span><h2>{T["hero_h"][i]}</h2><p>{T["hero_p"][i]}</p>'
            f'<div class="dnvia"><small>{T["via"][i]}</small><span class="dnpill">{LOGO_C}</span><span class="dnarr">→</span><span class="dnpill dnpa">{LOGO_A}<b>U9095</b></span></div></div>'
            f'<div class="dngoal"><small>{T["goal"][i].format(y=YEAR)}</small>{prog}<a class="btn p" href="#give">{T["how_h"][i]} ↓</a></div></div>')
    vol = f'<div class="card dnvol"><span class="dnvi">{svg(I_SHIELD, 26)}</span><div><h3>{T["vol_h"][i]}</h3><p>{T["vol_p"][i].format(h=f'<a href="tel:{HOTLINE.replace(" ", "")}">{HOTLINE}</a>')}</p></div></div>'
    # pay section
    idbox = (f'<div class="dnid"><span class="dnidl">{LOGO_A}</span><div><small>{T["id"][i]} · Subscriber ID</small><code id="dnid">{ACCOUNT_ID}</code></div>'
             f'<button type="button" class="btn p" id="dncopy" data-ok="{T["copied"][i]}">{T["copy"][i]}</button></div>') if ACCOUNT_ID else f'<div class="dnid dnidsoon">{T["id_soon"][i]}</div>'
    tiers = ((27000, "i1"), (48000, "i2"), (96000, "i3"), (total, "i4"))
    chips = "".join(f'<button type="button" class="dnchip{" on" if k == 1 else ""}" data-a="{_fmt(a)}" aria-pressed="{"true" if k == 1 else "false"}"><b>{_fmt(a)} {s}</b><span>{T[t][i]}</span></button>' for k, (a, t) in enumerate(tiers))
    steps = "".join(f'<li><span class="dnn">{k + 1}</span><div><h3>{T[a][i]}</h3><p>{T[b][i]}</p>{x}</div></li>' for k, (a, b, x) in enumerate((
        ("s1", "s1p", f'<span class="dnapps">{LOGO_C}<em>+ …</em></span>'),
        ("s2", "s2p", ""), ("s3", "s3p", ""),
        ("s4", "s4p", f'<a class="btn dntg" href="{tgu}" rel="noopener" target="_blank">{svg(I_TG, 18)} @{TG_USER}</a>'))))
    phone = (f'<div class="dnphone" aria-hidden="true"><div class="dnscr"><div class="dnsb"><span>9:41</span><span>●●● ▮</span></div>'
             f'<div class="dnpt">‹<b>@HOST</b><i></i></div>'
             f'<label>Subscriber ID</label><div class="dnfield">{ACCOUNT_ID or "—"}</div>'
             f'<label>Payment amount</label><div class="dnfield dnfa"><span id="dnamt">{_fmt(tiers[1][0])}</span> UZS<i></i></div>'
             f'<div class="dnpbtn">Continue</div>'
             f'<div class="dnok"><span>✓</span><b>{T["phone_ok"][i]}</b><small>Ahost.uz · {ACCOUNT_ID}</small></div></div></div>')
    pay = (f'<section class="dnpay" id="give"><div class="dnpayl"><h2>{T["how_h"][i]}</h2><p class="dnlead">{T["lead"][i]}</p>{idbox}'
           f'<ol class="dnsteps">{steps}</ol></div>'
           f'<div class="dnpayr">{phone}<div class="dnimp"><h3>{T["imp_h"][i]}</h3><p>{T["imp_hint"][i]}</p><div class="dnchips">{chips}</div></div></div></section>')
    # flow + costs
    flow = "".join(f'<li style="--c:{c}"><span class="dnfi">{ic}</span><b>{T[a][i]}</b><small>{sub}</small></li>' for c, ic, a, sub in (
        ("#be185d", svg(I_USER, 24), "f1", T["f1p"][i]),
        ("#0066ff", '<img src="' + root + 'photos/donate/click.png" alt="" width="60" height="16">', "f2", T["f2p"][i]),
        ("#111827", '<img src="' + root + 'photos/donate/ahost.jpg" alt="" width="44" height="44">', "f3", ACCOUNT_ID),
        ("#047857", svg(I_GLOBE, 24), "f4", T["f4p"][i])))
    costs = "".join(f'<li><span>{t[i]}</span><i style="--w:{c / total * 100:.1f}%"></i><b>{_fmt(c)} {s}</b></li>' for t, c in COSTS) + f'<li class="dntot"><span>{T["total"][i]}</span><b>{_fmt(total)} {s}</b></li>'
    where = (f'<div class="dntwo"><div class="card dnflowc"><h2>{T["flow_h"][i]}</h2><ol class="dnflow">{flow}</ol><p class="note">{T["direct_p"][i].format(p=PROVIDER)}</p></div>'
             f'<div class="card"><h2>{T["costs_h"][i]}</h2><p>{T["costs_p"][i]}</p><ul class="dncosts">{costs}</ul></div></div>')
    # donors
    if DONATIONS:
        def _n(n):
            return (n if isinstance(n, str) else n[i]) if n else T["anon"][i]
        groups = {}
        for k, (d, n, a, v) in enumerate(sorted(DONATIONS, reverse=True)):
            key = _n(n) if n else f"anon{k}"
            groups.setdefault(key, []).append((d, n, a, v))
        def _card(g):
            d, n, a, v = g[0]
            tot = sum(x[2] for x in g)
            ok = all(x[3] for x in g)
            prof = DONOR_PROFILES.get(n) if isinstance(n, str) and any(x[0] == n for x in __import__("teachers").LEADERS) else None   # the page of somebody who left is gone
            nm = (f'<a href="{href(prof[0])}">{_n(n)}</a>' if prof else _n(n)) + (f' <em title="{T["verified"][i]}">✓</em>' if ok else "")
            sub = f'{len(g)} {T["gifts"][i]} · {g[-1][0] if len(g[-1][0]) == 4 else fdate(g[-1][0])} – {fdate(d)}' if len(g) > 1 else fdate(d)
            lst = (f'<a class="dnprof" href="{href(prof[0])}">{T["profile"][i]} →</a>' if prof else "") + ("<details><summary>" + T["show"][i] + "</summary><ul>" + "".join(f'<li><span>{fdate(x[0])}</span><b>{_fmt(x[2])} {s}{" ✓" if x[3] else ""}</b></li>' for x in g) + "</ul></details>") if len(g) > 1 else ""
            return (f'<div class="dndon"><div class="dndt">{(f'<a class="dnav dnavp" href="{href(prof[0])}" aria-hidden="true" tabindex="-1"><img src="{root}{prof[1]}" alt="" width="44" height="44" loading="lazy"></a>' if prof else f'<span class="dnav">{(_n(n)[:1] if n else "♥")}</span>')}<div><b>{nm}</b><small>{sub}</small></div>'
                    f'<strong>{_fmt(tot)} {s}</strong></div>{lst}</div>')
        donors = '<div class="dnwall">' + "".join(_card(g) for g in sorted(groups.values(), key=lambda g: -sum(x[2] for x in g))) + '</div>'
    else:
        donors = f'<a class="card dnfirst" href="#give"><span aria-hidden="true">💙</span><b>{T["first"][i]}</b><em>→</em></a>'
    if SPENDING:
        spent = '<ul class="dnspent">' + "".join(f'<li><span>{fdate(d)}</span><b>{w[i]}</b><em>{_fmt(a)} {s}</em></li>' for d, w, a in sorted(SPENDING, key=lambda x: x[0], reverse=True)) + "</ul>"
    else:
        spent = f'<p class="note dnnone">{T["spent_none"][i]}</p>'
    other = "".join(f'<div class="card cgwhy" style="--c:{c}"><span class="cgi">{svg(ic, 24)}</span><h3>{T[a][i]}</h3><p>{T[b][i]}</p></div>' for c, ic, a, b in (
        ("#0b5f78", '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2"/><path d="M21 17l-5-5-9 7"/>', "o1", "o1p"),
        ("#d97706", '<path d="M4 5h16v11H9l-4 4v-4H4z"/>', "o2", "o2p"),
        ("#7c3aed", '<path d="M4 7h16M4 12h10M4 17h7"/>', "o3", "o3p")))
    faq = "".join(f'<details class="card cgfaq"><summary>{T[q][i]}</summary><p>{T[a][i].format(p=PROVIDER)}</p></details>' for q, a in (("q1", "a1"), ("q2", "a2"), ("q3", "a3"), ("q4", "a4")))
    js = ("<script>(function(){var b=document.getElementById('dncopy');if(b)b.onclick=function(){var t=document.getElementById('dnid').textContent,o=b.textContent;"
          "(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent=b.dataset.ok;setTimeout(function(){b.textContent=o},1800)},function(){})};"
          "var a=document.getElementById('dnamt'),cs=document.querySelectorAll('.dnchip');cs.forEach(function(c){c.onclick=function(){cs.forEach(function(x){x.classList.remove('on');x.setAttribute('aria-pressed','false')});"
          "c.classList.add('on');c.setAttribute('aria-pressed','true');if(a){a.textContent=c.dataset.a;a.parentNode.classList.remove('dnpop');void a.offsetWidth;a.parentNode.classList.add('dnpop')}}})})();</script>")
    return (hero + vol + pay + where
            + f'<h2>{T["donors_h"][i]}</h2><p class="note">{T["donors_p"][i]}</p>'
            + (f'<p class="dnall">{T["alltime"][i].format(n=f"<b>{_fmt(sum(d[2] for d in DONATIONS))} {s}</b>", k=len(DONATIONS))}</p>' if DONATIONS else "") + donors
            + f'<h2>{T["spent_h"][i]}</h2>' + (f'<p class="dnall">{T["spent_tot"][i].format(n=f"<b>{_fmt(sum(x[2] for x in SPENDING))} {s}</b>")}</p>' if SPENDING else "") + spent
            + f'<h2>{T["other_h"][i]}</h2><div class="cgwhys">{other}</div>'
            + f'<h2>{T["faq_h"][i]}</h2><div class="cgfaqs">{faq}</div>'
            + f'<p class="btns dnask"><a class="btn dntg" href="{tgu}" rel="noopener" target="_blank">{svg(I_TG, 18)} {T["tg_send"][i]} · @{TG_USER}</a><a class="btn s" href="mailto:{email}">{email}</a></p>' + js)
