# AI for students: hub ai/ (cards, reuses the games `gm*` styles) and its lessons. First lesson: ai/backpropagation/
# ("How AI learns from its mistakes"), an interactive explanation of the YouTube short youtu.be/DsrDGzo08rI by
# @insightforge_9 (embedded from YouTube on click, never copied). Prefix bpn-, styles in style.css, build alias AIH.
# A real 3-4-4-2 network is trained in the browser: the maths (MODEL) is plain JS so it can be tested in Node
# (portal/tests/unit/backprop_test.js); the page code is APP. No server, no data kept.
# Adding a lesson: a page function + an entry in LESSONS + its address in SUBS (and NAMES/desc/body in build.py).
import json

SUB = "ai/"
BP = "ai/backpropagation/"
SUBS = [BP]
VIDEO = "DsrDGzo08rI"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Jasalma intellekt", "AI for students", "Sun’iy intellekt", "Искусственный интеллект")
DESC = L("Oqıwshılar ushın jasalma intellekt: AI qalay isleytuǵını haqqında qısqa, kórgizbeli hám interaktiv sabaqlar.",
         "Artificial intelligence for students: short, visual and interactive lessons on how AI really works.",
         "O‘quvchilar uchun sun’iy intellekt: AI qanday ishlashi haqida qisqa, ko‘rgazmali va interaktiv darslar.",
         "Искусственный интеллект для школьников: короткие, наглядные и интерактивные уроки о том, как работает ИИ.")
BPNAME = L("AI qátelerinen qalay úyrenedi", "How AI learns from its mistakes", "AI xatolaridan qanday o‘rganadi", "Как ИИ учится на своих ошибках")
BPDESC = L("Qáteni keri tarqatıw (backpropagation) janlı túrde: kishkene neyron tarmaǵın brauzerde úyretiń, hár bir salmaqtıń qalay dúzetiletuǵının kóriń.",
           "Backpropagation, alive: train a small neural network in your browser and watch how every weight is corrected, step by step.",
           "Xatoni teskari tarqatish (backpropagation) jonli: kichkina neyron tarmoqni brauzerda o‘qiting, har bir vazn qanday tuzatilishini ko‘ring.",
           "Обратное распространение ошибки вживую: обучите маленькую нейросеть в браузере и посмотрите, как исправляется каждый вес.")

HT = {
 "kick": L("Tek paydalanıp qoymay, túsin", "Don’t just use it, understand it", "Faqat foydalanma, tushun", "Не только пользуйся — понимай"),
 "h": L("Oqıwshılar ushın jasalma intellekt", "Artificial intelligence for students", "O‘quvchilar uchun sun’iy intellekt", "Искусственный интеллект для школьников"),
 "p": L("AI haqıyqatında qalay isleytuǵını haqqında qısqa, kórgizbeli sabaqlar: sıyqır joq, tek mektepte ótetuǵın matematika. Hár bir sabaqtı qol menen sınap kóriwge boladı.",
        "Short, visual lessons about how AI really works: no magic, just maths you already meet at school. Every lesson is something you can touch and try.",
        "AI aslida qanday ishlashi haqida qisqa, ko‘rgazmali darslar: sehr yo‘q, faqat maktabda o‘tiladigan matematika. Har bir darsni qo‘l bilan sinab ko‘rish mumkin.",
        "Короткие наглядные уроки о том, как на самом деле работает ИИ: никакой магии, только математика, которую вы проходите в школе. Каждый урок можно потрогать и попробовать."),
 "open": L("Sabaqtı ashıw", "Open the lesson", "Darsni ochish", "Открыть урок"),
 "soon": L("Tez arada", "Coming soon", "Tez orada", "Скоро"),
 "new": L("Jańa", "New", "Yangi", "Новое"),
 "idea_h": L("Qaysı tema kerek?", "Which topic next?", "Qaysi mavzu kerak?", "Какая тема нужна?"),
 "idea_p": L("AI haqqında neni bilgińiz keletuǵının mektep maslahatshısına aytıń — kelesi sabaqtı sol tema boyınsha tayarlaymız.",
             "Tell the school counsellor what you want to know about AI, and the next lesson will be about that.",
             "AI haqida nimani bilmoqchi ekaningizni maktab maslahatchisiga ayting — keyingi darsni shu mavzuda tayyorlaymiz.",
             "Скажите школьному консультанту, что вы хотите узнать об ИИ, — следующий урок сделаем об этом."),
}
# (slug, icon, colour, name, text, page or None when coming soon)
LESSONS = [
 ("bp", "🧠", "#7c3aed", BPNAME,
  L("Neyron tarmaǵın óz qolıńız benen úyretiń: boljaw, qáte, keri tarqatıw hám salmaqlardı dúzetiw — janlı grafika menen.",
    "Train a neural network with your own hands: guess, mistake, backpropagation and weight updates, in live graphics.",
    "Neyron tarmoqni o‘z qo‘lingiz bilan o‘qiting: taxmin, xato, teskari tarqatish va vaznlarni tuzatish — jonli grafika bilan.",
    "Обучите нейросеть своими руками: прогноз, ошибка, обратное распространение и поправка весов — в живой графике."), BP),
 ("nn", "🕸️", "#0b5f78", L("Neyron tarmaǵı degen ne?", "What is a neural network?", "Neyron tarmoq nima?", "Что такое нейросеть?"),
  L("Neyron, salmaq hám qatlam: tarmaq sanlardan juwaptı qalay shıǵaradı.", "Neurons, weights and layers: how a network turns numbers into an answer.",
    "Neyron, vazn va qatlam: tarmoq sonlardan javobni qanday chiqaradi.", "Нейроны, веса и слои: как сеть превращает числа в ответ."), None),
 ("llm", "💬", "#c2410c", L("Chat-bot kelesi sózdi qalay tańlaydı?", "How does a chatbot pick the next word?", "Chat-bot keyingi so‘zni qanday tanlaydi?", "Как чат-бот выбирает следующее слово?"),
  L("Til modelleri: itimallıqlar, tokenler hám ne ushın AI geyde qátelesedi.", "Language models: probabilities, tokens and why AI is sometimes wrong.",
    "Til modellari: ehtimolliklar, tokenlar va nega AI ba’zan xato qiladi.", "Языковые модели: вероятности, токены и почему ИИ иногда ошибается."), None),
 ("fair", "🎓", "#15803d", L("AI menen hadal oqıw", "Studying honestly with AI", "AI bilan halol o‘qish", "Учиться с ИИ честно"),
  L("AI dan kómekshi sıpatında paydalanıw: neni soraw kerek, neni ózińiz islewińiz kerek.", "Using AI as a tutor: what to ask it and what to do yourself.",
    "AI dan yordamchi sifatida foydalanish: nimani so‘rash, nimani o‘zingiz qilishingiz kerak.", "ИИ как репетитор: что у него спрашивать и что делать самому."), None),
]


def body(i, href):
    t = {k: v[i] for k, v in HT.items()}
    cards = []
    for slug, ic, col, nm, ds, sub in LESSONS:
        tag = f'<span class="gmtag live">{t["new"]}</span>' if sub else f'<span class="gmtag">{t["soon"]}</span>'
        inner = (f'<div class="gmic" style="--c:{col}">{ic}</div><div class="gmtx">{tag}<h3>{nm[i]}</h3><p>{ds[i]}</p>'
                 + (f'<span class="btn p gmbtn">▶ {t["open"]}</span>' if sub else "") + "</div>")
        cards.append(f'<a class="gmcard on big" href="{href(sub)}" style="--c:{col}">{inner}</a>' if sub
                     else f'<div class="gmcard off" style="--c:{col}" aria-disabled="true">{inner}</div>')
    head = f'<div class="gmhero bpn-hubhero"><span class="gmkick">🤖 {t["kick"]}</span><h2>{t["h"]}</h2><p>{t["p"]}</p></div>'
    note = f'<section class="gmidea"><span>💡</span><div><h2>{t["idea_h"]}</h2><p>{t["idea_p"]}</p></div></section>'
    return head + f'<div class="gmgrid">{"".join(cards)}</div>' + note


T = {
 "lead": L("20 sekundlıq video neyron tarmaǵı qalay úyrenetuǵının kórsetedi. Bul jerde sol ideya janlı túrde: «Úyretiw» túymesin basıń hám kishkene haqıyqıy tarmaqtıń boljaw jasap, qátesin ólshep, onı artqa jiberip, ózin dúzetkenin baqlań.",
           "A 20-second video shows how a neural network learns. Here is the same idea, alive: press Train and watch a real little network guess, measure its mistake, send the blame backwards and fix itself.",
           "20 soniyalik video neyron tarmoq qanday o‘rganishini ko‘rsatadi. Bu yerda o‘sha g‘oya jonli: «O‘qitish» tugmasini bosing va kichkina haqiqiy tarmoq taxmin qilib, xatosini o‘lchab, uni orqaga yuborib, o‘zini tuzatishini kuzating.",
           "20-секундное видео показывает, как учится нейросеть. Здесь та же идея вживую: нажмите «Обучить» и смотрите, как маленькая настоящая сеть делает прогноз, измеряет ошибку, отправляет её назад и исправляет себя."),
 "kick": L("Tereń oqıtıw · janlı", "Deep learning · live", "Chuqur o‘qitish · jonli", "Глубокое обучение · вживую"),
 "h": L("AI óz qátelerin qalay dúzetedi", "How AI fixes its own mistakes", "AI o‘z xatolarini qanday tuzatadi", "Как ИИ исправляет свои ошибки"),
 "task": L("Wazıypa: súwrette pıshıq bar ma? Durıs juwap: awa → 0.95", "Task: is there a cat in the picture? Right answer: yes → 0.95",
           "Vazifa: rasmda mushuk bormi? To‘g‘ri javob: ha → 0.95", "Задача: есть ли на картинке кошка? Верный ответ: да → 0.95"),
 "pred": L("Boljaw", "Prediction", "Taxmin", "Прогноз"),
 "target": L("Maqset", "Target", "Maqsad", "Цель"),
 "epoch": L("Epoxa", "Epoch", "Epoxa", "Эпоха"),
 "loss": L("Qátelik", "Loss", "Xatolik", "Потери"),
 "error": L("Qáte", "Error", "Xato", "Ошибка"),
 "conv": L("Úyrendi ✓", "Converged ✓", "O‘rgandi ✓", "Обучилась ✓"),
 "train": L("Úyretiw", "Train", "O‘qitish", "Обучить"),
 "pause": L("Toqtatıw", "Pause", "To‘xtatish", "Пауза"),
 "step": L("Bir qádem, áste", "One step, slowly", "Bir qadam, sekin", "Один шаг, медленно"),
 "reset": L("Qaytadan", "Start again", "Qaytadan", "Заново"),
 "newnet": L("Jańa tarmaq", "New network", "Yangi tarmoq", "Новая сеть"),
 "lr": L("Úyreniw tezligi", "Learning rate", "O‘rganish tezligi", "Скорость обучения"),
 "l_in": L("Kiris", "Input", "Kirish", "Вход"),
 "l_h1": L("Jasırın 1", "Hidden 1", "Yashirin 1", "Скрытый 1"),
 "l_h2": L("Jasırın 2", "Hidden 2", "Yashirin 2", "Скрытый 2"),
 "l_out": L("Shıǵıs", "Output", "Chiqish", "Выход"),
 "cat": L("pıshıq", "cat", "mushuk", "кошка"),
 "dog": L("iyt", "dog", "it", "собака"),
 "ph_idle": L("«Úyretiw»di basıń yamasa bir áste qádem jasań", "Press Train, or take one slow step", "«O‘qitish»ni bosing yoki bitta sekin qadam qiling", "Нажмите «Обучить» или сделайте один медленный шаг"),
 "ph_fwd": L("1 · Signal alǵa júredi: tarmaq boljaw jasaydı", "1 · The signal runs forward: the network makes a guess", "1 · Signal oldinga yuradi: tarmoq taxmin qiladi", "1 · Сигнал идёт вперёд: сеть делает прогноз"),
 "ph_err": L("2 · Durıs juwap penen salıstıramız: qáte qanshelli úlken?", "2 · Compare with the right answer: how big is the mistake?", "2 · To‘g‘ri javob bilan solishtiramiz: xato qanchalik katta?", "2 · Сравниваем с верным ответом: насколько велика ошибка?"),
 "ph_back": L("3 · Qáte artqa qaytadı: kim ayıplı?", "3 · The mistake travels backwards: who is to blame?", "3 · Xato orqaga qaytadi: kim aybdor?", "3 · Ошибка идёт назад: кто виноват?"),
 "ph_upd": L("4 · Hár bir salmaq azǵana dúzetiledi", "4 · Every weight is nudged a little", "4 · Har bir vazn ozgina tuzatiladi", "4 · Каждый вес чуть-чуть подправляется"),
 "ph_done": L("Tayar: boljaw maqsetke jaqınladı", "Done: the prediction is now close to the target", "Tayyor: taxmin maqsadga yaqinlashdi", "Готово: прогноз почти достиг цели"),
 "sp_h": L("Bir baylanıs lupa astında", "One connection under the magnifier", "Bitta bog‘lanish lupa ostida", "Одна связь под лупой"),
 "sp_p": L("Tarmaqtaǵı qálegen sızıqtı basıp tańlań.", "Tap any line in the network to choose it.", "Tarmoqdagi istalgan chiziqni bosib tanlang.", "Нажмите любую линию сети, чтобы выбрать её."),
 "sp_w": L("házirgi salmaq", "weight now", "hozirgi vazn", "вес сейчас"),
 "sp_g": L("qáteniń qıyalıǵı", "slope of the mistake", "xatoning qiyaligi", "наклон ошибки"),
 "sp_e": L("qádem úlkenligi", "step size", "qadam kattaligi", "размер шага"),
 "sp_n": L("jańa salmaq", "new weight", "yangi vazn", "новый вес"),
 "sp_up": L("Qıyalıq teris: salmaq úlkeyse, qáte kishireyedi. Sonlıqtan salmaq artadı.", "The slope is negative: a bigger weight means a smaller mistake. So the weight goes up.",
            "Qiyalik manfiy: vazn kattalashsa, xato kichrayadi. Shuning uchun vazn ortadi.", "Наклон отрицательный: больше вес — меньше ошибка. Поэтому вес растёт."),
 "sp_dn": L("Qıyalıq oń: salmaq úlkeyse, qáte de úlkeyedi. Sonlıqtan salmaq kemeyedi.", "The slope is positive: a bigger weight means a bigger mistake. So the weight goes down.",
            "Qiyalik musbat: vazn kattalashsa, xato ham kattalashadi. Shuning uchun vazn kamayadi.", "Наклон положительный: больше вес — больше ошибка. Поэтому вес уменьшается."),
 "leg_pos": L("qızǵılt sarı: oń salmaq", "orange: positive weight", "to‘q sariq: musbat vazn", "оранжевый: положительный вес"),
 "leg_neg": L("kók: teris salmaq", "blue: negative weight", "ko‘k: manfiy vazn", "синий: отрицательный вес"),
 "leg_th": L("qalıń sızıq = kúshli baylanıs", "thicker line = stronger connection", "qalin chiziq = kuchli bog‘lanish", "толще линия = сильнее связь"),
 "st_h": L("Pútkil ideya 4 qádemde", "The whole idea in 4 steps", "Butun g‘oya 4 qadamda", "Вся идея в 4 шагах"),
 "s1": L("Boljaw", "Guess", "Taxmin", "Прогноз"),
 "s1p": L("Sanlar shep tárepten kiredi. Hár bir baylanıs signaldı óz salmaǵına kóbeytedi, oń tárepte juwap shıǵadı: 0.22. Dáslep salmaqlar tosınnan alınǵan, sonlıqtan juwap nashar.",
          "Numbers enter on the left. Each connection multiplies the signal by its weight, and on the right an answer comes out: 0.22. At first the weights are random, so the answer is poor.",
          "Sonlar chap tomondan kiradi. Har bir bog‘lanish signalni o‘z vazniga ko‘paytiradi, o‘ng tomonda javob chiqadi: 0.22. Dastlab vaznlar tasodifiy, shuning uchun javob yomon.",
          "Числа входят слева. Каждая связь умножает сигнал на свой вес, и справа выходит ответ: 0.22. Сначала веса случайные, поэтому ответ плохой."),
 "s2": L("Qáteni ólshew", "Measure the mistake", "Xatoni o‘lchash", "Измерить ошибку"),
 "s2p": L("Durıs juwaptı bilemiz: 0.95. Ayırma 0.22 − 0.95 = −0.73 — bul qáte. Barlıq qáteler birge bir sandı beredi — qátelik (loss): qanshelli kishi bolsa, sonshelli jaqsı.",
          "We know the right answer: 0.95. The difference, 0.22 − 0.95 = −0.73, is the error. All errors together give one number, the loss: the smaller, the better.",
          "To‘g‘ri javobni bilamiz: 0.95. Farq 0.22 − 0.95 = −0.73 — bu xato. Barcha xatolar birga bitta sonni beradi — xatolik (loss): qancha kichik bo‘lsa, shuncha yaxshi.",
          "Мы знаем верный ответ: 0.95. Разница 0.22 − 0.95 = −0.73 — это ошибка. Все ошибки вместе дают одно число — потери (loss): чем меньше, тем лучше."),
 "s3": L("Ayıptı artqa jiberiw", "Send the blame back", "Aybni orqaga yuborish", "Отправить вину назад"),
 "s3p": L("Bul — qáteni keri tarqatıw (backpropagation). Shıǵıstan baslap, tarmaq hár bir baylanıstıń qátege qansha úles qosqanın esaplaydı. Bul san — qıyalıq ∂L/∂w. Bunı mektep matematikası orınlaydı: tuwındınıń shınjır qaǵıydası.",
          "This is backpropagation. Starting from the output, the network works out for every connection how much it added to the mistake. That number is the slope ∂L/∂w. School maths does the job: the chain rule for derivatives.",
          "Bu — xatoni teskari tarqatish (backpropagation). Chiqishdan boshlab, tarmoq har bir bog‘lanish xatoga qancha hissa qo‘shganini hisoblaydi. Bu son — qiyalik ∂L/∂w. Buni maktab matematikasi bajaradi: hosilaning zanjir qoidasi.",
          "Это обратное распространение ошибки (backpropagation). Начиная с выхода, сеть вычисляет для каждой связи, сколько та добавила к ошибке. Это число — наклон ∂L/∂w. Работает школьная математика: правило цепочки для производных."),
 "s4": L("Dúzetiw hám qaytalaw", "Nudge and repeat", "Tuzatish va takrorlash", "Подправить и повторить"),
 "s4p": L("Hár bir salmaq óz qıyalıǵına qarsı kishkene qádem jasaydı: w_new = w − η · ∂L/∂w. Bir aylanıs epoxa dep ataladı. Onlaǵan epoxadan keyin boljaw 0.22 den 0.95 ke qaray kóteriledi.",
          "Each weight takes a small step against its slope: w_new = w − η · ∂L/∂w. One round is called an epoch. After dozens of epochs the prediction climbs from 0.22 towards 0.95.",
          "Har bir vazn o‘z qiyaligiga qarshi kichik qadam tashlaydi: w_new = w − η · ∂L/∂w. Bir aylanish epoxa deb ataladi. O‘nlab epoxadan keyin taxmin 0.22 dan 0.95 ga qarab ko‘tariladi.",
          "Каждый вес делает маленький шаг против своего наклона: w_new = w − η · ∂L/∂w. Один круг называется эпохой. Через десятки эпох прогноз поднимается с 0.22 к 0.95."),
 "hl_h": L("Ózińiz kóriń: bir salmaq tóbede", "Try it yourself: one weight on a hill", "O‘zingiz sinab ko‘ring: bitta vazn tepalikda", "Попробуйте сами: один вес на холме"),
 "hl_p": L("Iymek sızıq salmaqtıń hár bir mánisi ushın qáteni kórsetedi. Shar — videodaǵı salmaq: w = 0.40, qıyalıq −1.80. Úyreniw — oypatqa domalap túsiw degen sóz. Túymeni basıń, keyin η di úlkeytip, ne buzılatuǵının kóriń.",
           "The curve shows the mistake for every value of the weight. The ball is the weight from the video: w = 0.40, slope −1.80. Learning means rolling down into the valley. Press the button, then make η bigger and see what goes wrong.",
           "Egri chiziq vaznning har bir qiymati uchun xatoni ko‘rsatadi. Shar — videodagi vazn: w = 0.40, qiyalik −1.80. O‘rganish — vodiyga dumalab tushish demak. Tugmani bosing, keyin η ni kattalashtirib, nima buzilishini ko‘ring.",
           "Кривая показывает ошибку для каждого значения веса. Шарик — вес из видео: w = 0.40, наклон −1.80. Учиться — значит скатываться в долину. Нажмите кнопку, а потом увеличьте η и посмотрите, что пойдёт не так."),
 "hl_go": L("Qádem jasaw", "Take a step", "Qadam tashlash", "Сделать шаг"),
 "hl_step": L("Qádem", "Step", "Qadam", "Шаг"),
 "hl_x": L("salmaq w", "weight w", "vazn w", "вес w"),
 "hl_y": L("qátelik L", "mistake L", "xatolik L", "потери L"),
 "hl_best": L("eń jaqsı salmaq", "best weight", "eng yaxshi vazn", "лучший вес"),
 "hl_next": L("Keyingi qádem", "Next step", "Keyingi qadam", "Следующий шаг"),
 "hl_ok": L("Kishi qádemler: áste, biraq qáwipsiz.", "Small steps: slow but safe.", "Kichik qadamlar: sekin, lekin xavfsiz.", "Маленькие шаги: медленно, но надёжно."),
 "hl_zig": L("Úlken qádemler: shar oypattan sekirip ótip, zigzag jasaydı.", "Big steps: the ball jumps over the valley and zig-zags.", "Katta qadamlar: shar vodiydan sakrab o‘tib, zigzag qiladi.", "Большие шаги: шарик перепрыгивает долину и идёт зигзагом."),
 "hl_bad": L("Júdá úlken! Hár bir qádem aldınǵısınan joqarıraq túsedi: tarmaq hesh qashan úyrenbeydi.", "Too big! Every step lands higher than the one before: the network would never learn.",
             "Juda katta! Har bir qadam avvalgisidan balandroq tushadi: tarmoq hech qachon o‘rganmaydi.", "Слишком много! Каждый шаг приземляется выше прежнего: сеть никогда не научится."),
 "hl_win": L("Oypatta: qáte derlik nol.", "In the valley: the mistake is almost zero.", "Vodiyda: xato deyarli nol.", "В долине: ошибка почти ноль."),
 "vd_h": L("Video", "The video", "Video", "Видео"),
 "vd_p": L("Bar bolǵanı 20 sekund. Usı betten keyin onıń hár bir kadrı túsinikli boladı.", "Only 20 seconds. After this page, every frame of it should make sense.",
           "Bor-yo‘g‘i 20 soniya. Shu sahifadan keyin uning har bir kadri tushunarli bo‘ladi.", "Всего 20 секунд. После этой страницы каждый его кадр будет понятен."),
 "vd_b": L("Videonı kóriw", "Play the video", "Videoni ko‘rish", "Смотреть видео"),
 "vd_c": L("Video: YouTube-taǵı @insightforge_9 kanalı. Basqanda YouTube júklenedi.", "Video: @insightforge_9 on YouTube. Pressing play loads YouTube.",
           "Video: YouTube’dagi @insightforge_9 kanali. Bosilganda YouTube yuklanadi.", "Видео: канал @insightforge_9 на YouTube. При нажатии загружается YouTube."),
 "gl_h": L("Bilip alıw kerek sózler", "Words to know", "Bilib olish kerak so‘zlar", "Слова, которые стоит знать"),
 "g1": L("Salmaq (w)", "Weight (w)", "Vazn (w)", "Вес (w)"),
 "g1p": L("Bir baylanıstıń kúshi. Úyreniw = salmaqlardı ózgertiw.", "The strength of one connection. Learning = changing the weights.", "Bitta bog‘lanishning kuchi. O‘rganish = vaznlarni o‘zgartirish.", "Сила одной связи. Обучение = изменение весов."),
 "g2": L("Qátelik (L)", "Loss (L)", "Xatolik (L)", "Потери (L)"),
 "g2p": L("Tarmaqtıń qanshelli qátelesip atırǵanın kórsetetuǵın bir san.", "One number that says how wrong the network is.", "Tarmoq qanchalik xato qilayotganini ko‘rsatadigan bitta son.", "Одно число, которое показывает, насколько сеть ошибается."),
 "g3": L("Gradient (∂L/∂w)", "Gradient (∂L/∂w)", "Gradient (∂L/∂w)", "Градиент (∂L/∂w)"),
 "g3p": L("Qıyalıq: usı salmaq azǵana ósse, qátelik qalay ózgeredi.", "The slope: how the loss changes if this weight grows a little.", "Qiyalik: shu vazn ozgina o‘ssa, xatolik qanday o‘zgaradi.", "Наклон: как изменятся потери, если этот вес немного вырастет."),
 "g4": L("Úyreniw tezligi (η)", "Learning rate (η)", "O‘rganish tezligi (η)", "Скорость обучения (η)"),
 "g4p": L("Hár bir qádemniń úlkenligi. Júdá kishi — áste, júdá úlken — sekirip ketedi.", "The size of each step. Too small is slow, too big overshoots.", "Har bir qadamning kattaligi. Juda kichik — sekin, juda katta — sakrab ketadi.", "Размер каждого шага. Слишком маленький — медленно, слишком большой — перелёт."),
 "g5": L("Epoxa", "Epoch", "Epoxa", "Эпоха"),
 "g5p": L("Bir tolıq aylanıs: boljaw, ólshew, artqa jiberiw, dúzetiw.", "One full round: guess, measure, send back, nudge.", "Bir to‘liq aylanish: taxmin, o‘lchash, orqaga yuborish, tuzatish.", "Один полный круг: прогноз, измерение, отправка назад, поправка."),
 "qz_h": L("Ózińizdi tekserip kóriń", "Check yourself", "O‘zingizni tekshiring", "Проверьте себя"),
 "qz_ok": L("Durıs!", "Correct!", "To‘g‘ri!", "Верно!"),
 "qz_no": L("Onsha emes. Betti jáne bir qarap shıǵıń.", "Not quite. Have another look at the page.", "Unchalik emas. Sahifaga yana bir qarang.", "Не совсем. Посмотрите страницу ещё раз."),
 "note": L("Bul — oqıtıw modeli: kishkene tarmaq (36 baylanıs) brauzerińizde bir mısaldı úyrenedi. Chat-botlar sıyaqlı haqıyqıy AI usı 4 qádemdi milliardlaǵan salmaqlar hám mısallar menen qaytalaydı.",
           "This is a teaching model: one tiny network (36 connections) learning one example in your browser. Real AI such as chatbots repeats exactly these 4 steps with billions of weights and examples.",
           "Bu — o‘quv modeli: kichkina tarmoq (36 bog‘lanish) brauzeringizda bitta misolni o‘rganadi. Chat-botlar kabi haqiqiy AI aynan shu 4 qadamni milliardlab vaznlar va misollar bilan takrorlaydi.",
           "Это учебная модель: крошечная сеть (36 связей) учит один пример в вашем браузере. Настоящий ИИ, например чат-боты, повторяет те же 4 шага с миллиардами весов и примеров."),
 "nojs": L("Bul bet ushın JavaScript kerek.", "This page needs JavaScript.", "Bu sahifa uchun JavaScript kerak.", "Для этой страницы нужен JavaScript."),
}
# (question, options, index of the right one, short explanation shown after a right answer)
QUIZ = [
 (L("Boljaw 0.22, maqset 0.95. Tarmaq dáslep ne isleydi?", "The prediction is 0.22 and the target is 0.95. What does the network do first?",
    "Taxmin 0.22, maqsad 0.95. Tarmoq avval nima qiladi?", "Прогноз 0.22, цель 0.95. Что сеть делает сначала?"),
  [L("Qáteni (qátelikti) ólsheydi", "Measures the mistake (the loss)", "Xatoni (xatolikni) o‘lchaydi", "Измеряет ошибку (потери)"),
   L("Barlıq salmaqlardı óshiredi", "Deletes all the weights", "Barcha vaznlarni o‘chiradi", "Удаляет все веса"),
   L("Jańa neyronlar qosadı", "Adds more neurons", "Yangi neyronlar qo‘shadi", "Добавляет нейроны")], 0, "0.22 − 0.95 = −0.73"),
 (L("w = 0.40, qıyalıq = −1.80, η = 0.10. Jańa salmaq neshe?", "w = 0.40, slope = −1.80, η = 0.10. What is the new weight?",
    "w = 0.40, qiyalik = −1.80, η = 0.10. Yangi vazn nechchi?", "w = 0.40, наклон = −1.80, η = 0.10. Чему равен новый вес?"),
  [L("0.22", "0.22", "0.22", "0.22"), L("−1.40", "−1.40", "−1.40", "−1.40"), L("0.58", "0.58", "0.58", "0.58")], 2, "0.40 − 0.10 × (−1.80) = 0.58"),
 (L("Úyreniw tezligi júdá úlken bolsa ne boladı?", "What happens if the learning rate is far too big?",
    "O‘rganish tezligi juda katta bo‘lsa nima bo‘ladi?", "Что будет, если скорость обучения слишком велика?"),
  [L("Tarmaq tezirek hám jaqsıraq úyrenedi", "The network learns faster and better", "Tarmoq tezroq va yaxshiroq o‘rganadi", "Сеть учится быстрее и лучше"),
   L("Eń jaqsı mánisten sekirip ótedi hám qáte ósedi", "It jumps over the best value and the mistake grows", "Eng yaxshi qiymatdan sakrab o‘tadi va xato o‘sadi", "Она перепрыгивает лучшее значение, и ошибка растёт"),
   L("Hesh nárse ózgermeydi", "Nothing changes", "Hech narsa o‘zgarmaydi", "Ничего не меняется")], 1, "η ↑ → ↯"),
]

# The maths. A 3-4-4-2 network (tanh inside, sigmoid at the output) learning one example; L = sum (out - target)^2.
# make() sets the two output biases so every new network starts at the video's numbers: prediction 0.22, loss 0.78.
MODEL = r"""
var BPM=(function(){
  var SIZES=[3,4,4,2],X=[0.9,0.3,0.6],Y=[0.95,0.05],START=[0.22,0.55];
  function rng(seed){var a=seed>>>0;return function(){a=(a+0x6D2B79F5)>>>0;var t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;};}
  function sig(x){return 1/(1+Math.exp(-x));}
  function logit(p){return Math.log(p/(1-p));}
  function forward(net,x){
    var acts=[x.slice()],l,j,i,s,row;
    for(l=0;l<net.W.length;l++){row=[];
      for(j=0;j<net.W[l].length;j++){s=net.B[l][j];for(i=0;i<acts[l].length;i++)s+=net.W[l][j][i]*acts[l][i];
        row.push(l===net.W.length-1?sig(s):Math.tanh(s));}
      acts.push(row);}
    return acts;
  }
  function make(seed){
    var r=rng(seed||7),net={W:[],B:[],epoch:0},l,j,i,row,a,s;
    for(l=0;l<SIZES.length-1;l++){net.W.push([]);net.B.push([]);
      for(j=0;j<SIZES[l+1];j++){row=[];for(i=0;i<SIZES[l];i++)row.push((r()*2-1)*0.8);net.W[l].push(row);net.B[l].push(0);}}
    a=forward(net,X);l=net.W.length-1;
    for(j=0;j<2;j++){s=0;for(i=0;i<a[l].length;i++)s+=net.W[l][j][i]*a[l][i];net.B[l][j]=logit(START[j])-s;}
    return net;
  }
  function loss(out,y){var s=0,j;for(j=0;j<out.length;j++)s+=(out[j]-y[j])*(out[j]-y[j]);return s;}
  // backpropagation: the slope of L for every weight and bias, by the chain rule, layer by layer from the output back
  function backward(net,acts,y){
    var n=net.W.length,gW=[],gB=[],delta,l,j,i,k,o,h,next;
    for(l=n-1;l>=0;l--){next=[];
      for(j=0;j<net.W[l].length;j++){o=acts[l+1][j];
        if(l===n-1)h=2*(o-y[j])*o*(1-o);
        else{h=0;for(k=0;k<net.W[l+1].length;k++)h+=net.W[l+1][k][j]*delta[k];h*=(1-o*o);}
        next.push(h);}
      delta=next;gB[l]=delta.slice();gW[l]=[];
      for(j=0;j<delta.length;j++){gW[l].push([]);for(i=0;i<acts[l].length;i++)gW[l][j].push(delta[j]*acts[l][i]);}
    }
    return {W:gW,B:gB};
  }
  function apply(net,g,eta){var l,j,i;
    for(l=0;l<net.W.length;l++)for(j=0;j<net.W[l].length;j++){net.B[l][j]-=eta*g.B[l][j];
      for(i=0;i<net.W[l][j].length;i++)net.W[l][j][i]-=eta*g.W[l][j][i];}
    net.epoch++;}
  // the one-weight "hill": L(w) = 1.5 (w - 1)^2, so at w = 0.40 the slope is -1.80 (the numbers shown in the video)
  var HILL={best:1,L:function(w){return 1.5*(w-1)*(w-1);},g:function(w){return 3*(w-1);},step:function(w,eta){return w-eta*3*(w-1);}};
  return {SIZES:SIZES,X:X,Y:Y,make:make,forward:forward,backward:backward,apply:apply,loss:loss,HILL:HILL};
})();
"""

APP = r"""
(function(){
  var D=BPD,T=D.t,M=BPM,$=function(id){return document.getElementById(id);};
  var cv=$("bpnCv");if(!cv||!cv.getContext)return;
  var cx=cv.getContext("2d"),W=0,H=0,DPR=1,pos=[],R=12;
  var RM=!!(window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches);
  var seed=7,net,acts,grads,Wold=null,hist=[],phase="idle",pt=0,mode=null,eta=0.5,sel=null,last=0,done=false,raf=0,seen=3,e0=0;
  var ORDER=["fwd","err","back","upd"],SLOW={fwd:1700,err:1200,back:1700,upd:1100},FAST={fwd:120,err:0,back:120,upd:100},GOAL=0.92;
  var MINUS="−";
  function fmt(v,n){n=n==null?2:n;var s=Math.abs(v).toFixed(n);return(v<0&&+s!==0?MINUS:"")+s;}
  function clone(a){return a.map(function(l){return l.map(function(r){return r.slice();});});}
  function ease(t){return t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;}
  function curLoss(){return M.loss(acts[3],M.Y);}
  function prep(){acts=M.forward(net,M.X);grads=M.backward(net,acts,M.Y);}
  function init(){
    net=M.make(seed);prep();hist=[curLoss()];phase="idle";pt=0;mode=null;done=false;Wold=null;seen=3;
    var g=grads.W[2][0],b=0,i;for(i=1;i<g.length;i++)if(Math.abs(g[i])>Math.abs(g[b]))b=i;
    sel={l:2,j:0,i:b};hud();spot();cards();btns();draw();
  }
  function resize(){
    var w=cv.parentNode.clientWidth;if(!w)return;
    W=w;H=Math.round(w<520?w*0.8:Math.min(470,w*0.56));DPR=Math.min(2,window.devicePixelRatio||1);
    cv.width=W*DPR;cv.height=H*DPR;cv.style.height=H+"px";
    var padL=W<520?26:54,padR=W<520?70:108,top=20,bot=36,l,j,n,x,gap;
    R=Math.max(8,Math.min(14,W/46));pos=[];
    for(l=0;l<4;l++){pos.push([]);n=M.SIZES[l];x=padL+l*(W-padL-padR)/3;gap=(H-top-bot)/4;
      for(j=0;j<n;j++)pos[l].push({x:x,y:top+(H-top-bot)/2+(j-(n-1)/2)*gap});}
    draw();
  }
  function wAt(l,j,i){
    if(phase==="upd"&&Wold){var a=Wold[l][j][i];return a+(net.W[l][j][i]-a)*ease(pt);}
    return net.W[l][j][i];
  }
  function line(a,b){cx.beginPath();cx.moveTo(a.x,a.y);cx.lineTo(b.x,b.y);cx.stroke();}
  function dot(x,y,r,col,glow){cx.save();cx.shadowColor=col;cx.shadowBlur=glow;cx.fillStyle=col;cx.beginPath();cx.arc(x,y,r,0,6.2832);cx.fill();cx.restore();}
  function draw(){
    if(!W)return;
    var l,j,i,w,a,p,q,k,u,mx,g,o,col,r,e,txt;
    cx.setTransform(DPR,0,0,DPR,0,0);cx.clearRect(0,0,W,H);
    g=cx.createRadialGradient(W*.55,H*.45,10,W*.55,H*.45,W*.6);g.addColorStop(0,"rgba(88,60,180,.22)");g.addColorStop(1,"rgba(88,60,180,0)");
    cx.fillStyle=g;cx.fillRect(0,0,W,H);
    cx.lineCap="round";
    for(l=0;l<3;l++)for(j=0;j<pos[l+1].length;j++)for(i=0;i<pos[l].length;i++){
      w=wAt(l,j,i);a=Math.min(1,Math.abs(w)/1.6);p=pos[l][i];q=pos[l+1][j];
      if(sel&&sel.l===l&&sel.j===j&&sel.i===i){cx.save();cx.strokeStyle="rgba(255,255,255,.85)";cx.lineWidth=3.2+3*a;cx.shadowColor="#fff";cx.shadowBlur=14;line(p,q);cx.restore();}
      cx.strokeStyle=(w>=0?"rgba(255,159,28,":"rgba(76,201,240,")+(0.13+0.8*a).toFixed(3)+")";
      cx.lineWidth=0.7+2.9*a;
      if(phase==="upd"){cx.save();cx.shadowColor="#ff9f1c";cx.shadowBlur=10*Math.sin(pt*3.1416);line(p,q);cx.restore();}else line(p,q);
    }
    if(phase==="fwd"||phase==="back"){
      k=Math.min(2,Math.floor(pt*3));u=ease(pt*3-k);if(phase==="back")k=2-k;
      mx=1e-9;if(phase==="back")for(j=0;j<pos[k+1].length;j++)for(i=0;i<pos[k].length;i++)mx=Math.max(mx,Math.abs(grads.W[k][j][i]));
      for(j=0;j<pos[k+1].length;j++)for(i=0;i<pos[k].length;i++){
        p=pos[k][i];q=pos[k+1][j];
        if(phase==="fwd"){r=1.6+3.2*Math.min(1,Math.abs(acts[k][i]*net.W[k][j][i])/0.6);dot(p.x+(q.x-p.x)*u,p.y+(q.y-p.y)*u,r,"#7ddcff",10);}
        else{r=1.4+4*Math.abs(grads.W[k][j][i])/mx;dot(q.x+(p.x-q.x)*u,q.y+(p.y-q.y)*u,r,"#ff7a59",12);}
      }
      seen=phase==="fwd"?k+(u>.92?1:0):3;
    }
    o=acts[3][0];
    for(l=0;l<4;l++)for(j=0;j<pos[l].length;j++){
      p=pos[l][j];a=l===3?acts[3][j]:Math.abs(acts[l][j]);if(mode==="step"&&phase==="fwd"&&l>seen)a=0;
      col="#4cc9f0";
      if(l===3&&j===0)col=done?"#ff9f1c":"#ff4d6d";
      cx.save();cx.fillStyle="#0b0f17";cx.beginPath();cx.arc(p.x,p.y,R,0,6.2832);cx.fill();
      cx.globalAlpha=0.15+0.75*Math.min(1,a);cx.fillStyle=col;cx.beginPath();cx.arc(p.x,p.y,R-3,0,6.2832);cx.fill();
      cx.globalAlpha=1;cx.strokeStyle=col;cx.lineWidth=2;cx.shadowColor=col;cx.shadowBlur=l===3&&j===0?16:7;cx.beginPath();cx.arc(p.x,p.y,R,0,6.2832);cx.stroke();cx.restore();
    }
    p=pos[3][0];
    if(phase==="err"){e=0.5+0.5*Math.sin(pt*12.566);cx.save();cx.strokeStyle="rgba(255,77,109,"+(0.9-0.5*e).toFixed(2)+")";cx.lineWidth=2.5;cx.shadowColor="#ff4d6d";cx.shadowBlur=18;
      cx.beginPath();cx.arc(p.x,p.y,R+6+7*e,0,6.2832);cx.stroke();cx.restore();}
    cx.textBaseline="middle";cx.font="600 "+(W<520?11:12.5)+"px ui-monospace,Menlo,Consolas,monospace";
    if(phase==="err"||(mode==="step"&&(phase==="back"))){cx.fillStyle="#ff4d6d";cx.textAlign="right";
      cx.fillText(T.error.toUpperCase()+": "+fmt(o-M.Y[0]),p.x+R,p.y-R-16);}
    cx.textAlign="left";
    for(j=0;j<2;j++){p=pos[3][j];cx.fillStyle=j===0?(done?"#ffb347":"#ff8fa3"):"rgba(170,205,225,.75)";
      txt=fmt(acts[3][j]);cx.fillText((j===0?"🐱 ":"🐶 ")+txt,p.x+R+8,p.y-7);
      cx.fillStyle="rgba(170,205,225,.55)";cx.fillText(j===0?T.cat:T.dog,p.x+R+8,p.y+9);}
    cx.textAlign="center";cx.fillStyle="rgba(170,205,225,.6)";cx.font="500 "+(W<520?10:11.5)+"px ui-monospace,Menlo,Consolas,monospace";
    for(l=0;l<4;l++)cx.fillText([T.l_in,T.l_h1,T.l_h2,T.l_out][l],pos[l][0].x,H-14);
  }
  function hud(){
    var Lv=curLoss(),e=net.epoch;
    $("bpnPred").textContent=fmt(acts[3][0]);
    $("bpnEp").textContent=(e<10?"0":"")+e;
    $("bpnLoss").textContent=Lv<0.1?Lv.toFixed(3):Lv.toFixed(2);
    $("bpnLossW").className="bpn-loss"+(Lv<0.02?" good":Lv<0.3?" mid":"");$("bpnPt").className="bpn-pt"+(acts[3][0]>=GOAL?" good":acts[3][0]>0.6?" mid":"");
    $("bpnBadge").hidden=!done;spark();
  }
  function spark(){
    var c=$("bpnSpark"),w=c.parentNode.clientWidth,h=54,x=c.getContext("2d"),n=hist.length,i,mxv=Math.max.apply(null,hist),px,py;
    if(!w)return;c.width=w*DPR;c.height=h*DPR;c.style.height=h+"px";x.setTransform(DPR,0,0,DPR,0,0);x.clearRect(0,0,w,h);
    x.strokeStyle="rgba(170,205,225,.18)";x.lineWidth=1;x.beginPath();x.moveTo(0,h-4.5);x.lineTo(w,h-4.5);x.stroke();
    x.beginPath();
    for(i=0;i<n;i++){px=4+(w-8)*(n<2?0:i/Math.max(40,n-1));py=5+(h-10)*(1-hist[i]/mxv);if(i)x.lineTo(px,py);else x.moveTo(px,py);}
    x.strokeStyle="#ff9f1c";x.lineWidth=2;x.lineJoin="round";x.shadowColor="#ff9f1c";x.shadowBlur=8;x.stroke();
    x.fillStyle="#fff";x.beginPath();x.arc(px,py,3,0,6.2832);x.fill();
  }
  function spot(){
    if(!sel)return;
    var w=(phase==="upd"&&Wold?Wold:net.W)[sel.l][sel.j][sel.i],g=grads.W[sel.l][sel.j][sel.i],nw=w-eta*g;
    $("bpnSw").textContent=fmt(w);$("bpnSg").textContent=fmt(g);$("bpnSe").textContent=eta.toFixed(2);$("bpnSn").textContent=fmt(nw);
    $("bpnSf").innerHTML='<b class="o">'+fmt(nw)+'</b> = <b class="c">'+fmt(w)+'</b> '+MINUS+' '+eta.toFixed(2)+' × (<b class="r">'+fmt(g)+'</b>)';
    $("bpnSx").textContent=g<=0?T.sp_up:T.sp_dn;
  }
  function cards(){
    var n=ORDER.indexOf(phase),i,el;
    for(i=0;i<4;i++){el=$("bpnS"+(i+1));if(el)el.className="bpn-step"+(i===n&&mode?" on":"");}
    $("bpnPhase").textContent=done?T.ph_done:T["ph_"+phase];
  }
  function btns(){
    $("bpnTrain").innerHTML=(mode==="train"?"⏸ "+T.pause:"▶ "+T.train);
    $("bpnTrain").setAttribute("aria-pressed",mode==="train"?"true":"false");
    $("bpnStep").disabled=!!mode||done;
  }
  function enter(ph){
    phase=ph;pt=0;
    if(ph==="fwd"){prep();seen=0;spot();}
    if(ph==="upd"){Wold=clone(net.W);M.apply(net,grads,eta);}
    cards();
  }
  function endEpoch(){
    Wold=null;prep();hist.push(curLoss());done=acts[3][0]>=GOAL;
    if(mode==="step"||done||net.epoch-e0>=400){mode=null;phase="idle";pt=0;}
    hud();spot();cards();btns();
  }
  function dur(){var d=(mode==="train"?FAST:SLOW)[phase];if(mode==="train"&&net.epoch>=20)d*=0.5;return RM&&mode==="train"?(phase==="upd"?90:0):d;}
  function tick(ts){
    raf=0;if(!mode){draw();return;}
    var dt=Math.min(64,ts-(last||ts));last=ts;var guard=0,d;
    while(mode&&guard++<12){
      d=dur();if(d>0){pt+=dt/d;dt=0;if(pt<1)break;dt=(pt-1)*d;}
      var n=ORDER.indexOf(phase);
      if(n===3){endEpoch();if(mode)enter("fwd");}else enter(ORDER[n+1]);
    }
    draw();if(mode)raf=requestAnimationFrame(tick);
  }
  function go(m){if(done)init();e0=net.epoch;mode=m;last=0;enter("fwd");btns();if(!raf)raf=requestAnimationFrame(tick);}
  $("bpnTrain").onclick=function(){if(mode==="train"){mode=null;phase="idle";pt=0;if(Wold){Wold=null;prep();hist.push(curLoss());hud();}cards();btns();draw();}else{if(mode)return;go("train");}};
  $("bpnStep").onclick=function(){if(!mode&&!done)go("step");};
  $("bpnReset").onclick=function(){init();};
  $("bpnNew").onclick=function(){seed=1+Math.floor(Math.random()*9998);init();};
  $("bpnEta").oninput=function(){eta=+this.value;$("bpnEtaV").textContent=eta.toFixed(2);spot();};
  cv.addEventListener("click",function(ev){
    var b=cv.getBoundingClientRect(),x=ev.clientX-b.left,y=ev.clientY-b.top,best=null,bd=16,l,j,i,p,q,dx,dy,t,d;
    for(l=0;l<3;l++)for(j=0;j<pos[l+1].length;j++)for(i=0;i<pos[l].length;i++){
      p=pos[l][i];q=pos[l+1][j];dx=q.x-p.x;dy=q.y-p.y;t=Math.max(0,Math.min(1,((x-p.x)*dx+(y-p.y)*dy)/(dx*dx+dy*dy)));
      d=Math.hypot(x-p.x-t*dx,y-p.y-t*dy);if(d<bd){bd=d;best={l:l,j:j,i:i};}}
    if(best){sel=best;spot();draw();}
  });

  // ---- one weight on a hill ----
  var hc=$("bpnHill"),hx=hc.getContext("2d"),HW=0,HH=0,hw=0.4,hn=0,heta=0.1,trail=[0.4],ha=null,hraf=0,LO=-0.25,HI=2.25,TOP=2.5;
  function X(w){return 34+(HW-48)*(w-LO)/(HI-LO);}
  function Y(v){return 16+(HH-48)*(1-Math.min(v,TOP*1.2)/TOP);}
  function hresize(){var w=hc.parentNode.clientWidth;if(!w)return;HW=w;HH=w<520?230:290;hc.width=HW*DPR;hc.height=HH*DPR;hc.style.height=HH+"px";hdraw();}
  function hdraw(){
    if(!HW)return;var i,w,g,x0,y0,s,nx,cw=ha?ha.a+(ha.b-ha.a)*ease(ha.t):hw,base=Y(0);
    hx.setTransform(DPR,0,0,DPR,0,0);hx.clearRect(0,0,HW,HH);
    hx.strokeStyle="rgba(170,205,225,.2)";hx.lineWidth=1;hx.beginPath();hx.moveTo(X(LO),base);hx.lineTo(X(HI),base);hx.stroke();
    hx.font="500 11px ui-monospace,Menlo,Consolas,monospace";hx.fillStyle="rgba(170,205,225,.6)";hx.textAlign="center";hx.textBaseline="top";
    for(i=0;i<=4;i++){w=i*0.5;hx.fillText(w.toFixed(1),X(w),base+6);hx.beginPath();hx.moveTo(X(w),base);hx.lineTo(X(w),base+4);hx.stroke();}
    hx.textAlign="right";hx.fillText(T.hl_x+" →",X(HI),base+20);hx.textAlign="left";hx.fillText("↑ "+T.hl_y,6,2);
    hx.save();hx.setLineDash([4,5]);hx.strokeStyle="rgba(125,220,255,.5)";hx.beginPath();hx.moveTo(X(1),base);hx.lineTo(X(1),30);hx.stroke();hx.restore();
    hx.fillStyle="#7ddcff";hx.textAlign="center";hx.fillText(T.hl_best+" = 1.00",X(1),16);
    g=hx.createLinearGradient(0,Y(TOP),0,base);g.addColorStop(0,"#ff4d6d");g.addColorStop(.6,"#ff9f1c");g.addColorStop(1,"#4cc9f0");
    hx.beginPath();for(i=0;i<=120;i++){w=LO+(HI-LO)*i/120;if(i)hx.lineTo(X(w),Y(M.HILL.L(w)));else hx.moveTo(X(w),Y(M.HILL.L(w)));}
    hx.save();hx.strokeStyle=g;hx.lineWidth=3.5;hx.shadowColor="rgba(255,159,28,.6)";hx.shadowBlur=12;hx.lineJoin="round";hx.stroke();hx.restore();
    for(i=0;i<trail.length-(ha?0:1);i++){w=trail[i];if(w<LO||w>HI)continue;hx.globalAlpha=0.25+0.5*i/trail.length;hx.fillStyle="#ffd166";hx.beginPath();hx.arc(X(w),Y(M.HILL.L(w)),3.5,0,6.2832);hx.fill();}
    hx.globalAlpha=1;
    if(cw>=LO&&cw<=HI){
      x0=X(cw);y0=Y(M.HILL.L(cw));s=M.HILL.g(cw)*-(HH-48)/TOP/((HW-48)/(HI-LO));
      hx.save();hx.strokeStyle="rgba(255,255,255,.7)";hx.lineWidth=1.5;hx.beginPath();i=46/Math.sqrt(1+s*s);hx.moveTo(x0-i,y0-i*s);hx.lineTo(x0+i,y0+i*s);hx.stroke();hx.restore();
      if(!ha){nx=Math.max(LO,Math.min(HI,M.HILL.step(hw,heta)));
        if(Math.abs(X(nx)-x0)>6){hx.save();hx.strokeStyle="#ff9f1c";hx.fillStyle="#ff9f1c";hx.lineWidth=2;hx.setLineDash([5,4]);hx.beginPath();hx.moveTo(x0,base-8);hx.lineTo(X(nx),base-8);hx.stroke();hx.setLineDash([]);
          s=X(nx)>x0?1:-1;hx.beginPath();hx.moveTo(X(nx),base-8);hx.lineTo(X(nx)-8*s,base-13);hx.lineTo(X(nx)-8*s,base-3);hx.fill();hx.restore();}}
      hx.save();hx.shadowColor="#ff9f1c";hx.shadowBlur=20;hx.fillStyle="#ff9f1c";hx.beginPath();hx.arc(x0,y0-1,9,0,6.2832);hx.fill();
      hx.shadowBlur=0;hx.fillStyle="rgba(255,255,255,.85)";hx.beginPath();hx.arc(x0-3,y0-4,2.6,0,6.2832);hx.fill();hx.restore();
    }
  }
  function hinfo(){
    var g=M.HILL.g(hw),nw=M.HILL.step(hw,heta),out=hw<LO||hw>HI,msg,cls;
    $("bpnHf").innerHTML='<b class="o">'+fmt(nw)+'</b> = <b class="c">'+fmt(hw)+'</b> '+MINUS+' '+heta.toFixed(2)+' × (<b class="r">'+fmt(g)+'</b>)';
    $("bpnHs").textContent=T.hl_step+" "+hn+" · w = "+fmt(hw)+" · L = "+M.HILL.L(hw).toFixed(2);
    if(Math.abs(hw-1)<0.006){msg="🎉 "+T.hl_win;cls="good";}
    else if(heta>0.667||out){msg="⚠️ "+T.hl_bad;cls="bad";}
    else if(heta>0.334){msg="〰️ "+T.hl_zig;cls="mid";}
    else{msg="🐢 "+T.hl_ok;cls="";}
    $("bpnHm").textContent=msg;$("bpnHm").className="bpn-hmsg "+cls;
    $("bpnHgo").disabled=out||Math.abs(hw-1)<0.006||!!ha;
  }
  function htick(ts){
    hraf=0;if(!ha)return;ha.t+=(ts-(ha.last||ts))/(RM?1:620);ha.last=ts;
    if(ha.t>=1){hw=ha.b;ha=null;hn++;hinfo();hdraw();return;}
    hdraw();hraf=requestAnimationFrame(htick);
  }
  $("bpnHgo").onclick=function(){if(ha)return;var nw=M.HILL.step(hw,heta);trail.push(nw);if(trail.length>14)trail.shift();ha={a:hw,b:nw,t:0};this.disabled=true;hraf=requestAnimationFrame(htick);};
  $("bpnHreset").onclick=function(){ha=null;hw=0.4;hn=0;trail=[0.4];hinfo();hdraw();};
  $("bpnHeta").oninput=function(){heta=+this.value;$("bpnHetaV").textContent=heta.toFixed(2);hinfo();hdraw();};

  // ---- video (YouTube is loaded only after a press) ----
  var vb=$("bpnVb");
  if(vb)vb.onclick=function(){var f=document.createElement("iframe");f.src="https://www.youtube-nocookie.com/embed/"+D.v+"?autoplay=1&rel=0&playsinline=1";
    f.title=D.vt;f.allow="autoplay; encrypted-media; picture-in-picture; fullscreen";f.setAttribute("allowfullscreen","");f.setAttribute("referrerpolicy","strict-origin-when-cross-origin");
    var box=$("bpnVbox");box.innerHTML="";box.appendChild(f);};

  // ---- quiz ----
  [].forEach.call(document.querySelectorAll(".bpn-q"),function(q){
    var fb=q.querySelector(".bpn-qfb"),right=+q.getAttribute("data-c");
    [].forEach.call(q.querySelectorAll("button"),function(b,n){b.onclick=function(){
      [].forEach.call(q.querySelectorAll("button"),function(o){o.classList.remove("ok","no");});
      if(n===right){b.classList.add("ok");fb.textContent="✅ "+T.qz_ok+" "+q.getAttribute("data-x");fb.className="bpn-qfb ok";}
      else{b.classList.add("no");fb.textContent="❌ "+T.qz_no;fb.className="bpn-qfb no";}
    };});
  });

  var rt=0;window.addEventListener("resize",function(){clearTimeout(rt);rt=setTimeout(function(){resize();spark();hresize();},120);});
  init();resize();spark();hinfo();hresize();
  window.BPN={state:function(){return{epoch:net.epoch,loss:curLoss(),pred:acts[3][0],done:done,mode:mode,phase:phase,hw:hw,hn:hn};}};
})();
"""

JS_KEYS = ("error", "train", "pause", "cat", "dog", "l_in", "l_h1", "l_h2", "l_out", "ph_idle", "ph_fwd", "ph_err", "ph_back", "ph_upd", "ph_done",
           "sp_up", "sp_dn", "hl_step", "hl_x", "hl_y", "hl_best", "hl_ok", "hl_zig", "hl_bad", "hl_win", "qz_ok", "qz_no")


def bp_body(i, lang):
    t = {k: v[i] for k, v in T.items()}
    data = json.dumps({"t": {k: t[k] for k in JS_KEYS}, "lang": lang, "v": VIDEO, "vt": BPNAME[i]}, ensure_ascii=False, separators=(",", ":"))
    steps = "".join(f'<li class="bpn-step" id="bpnS{n}"><span class="bpn-num">{n}</span><div><h3>{t[f"s{n}"]}</h3><p>{t[f"s{n}p"]}</p></div></li>' for n in range(1, 5))
    gloss = "".join(f'<div class="bpn-g"><dt>{t[f"g{n}"]}</dt><dd>{t[f"g{n}p"]}</dd></div>' for n in range(1, 6))
    quiz = "".join(
        f'<div class="bpn-q" data-c="{c}" data-x="{x}"><p><b>{n + 1}.</b> {q[i]}</p><div class="bpn-qo">'
        + "".join(f'<button type="button">{o[i]}</button>' for o in opts) + '</div><p class="bpn-qfb" role="status" aria-live="polite"></p></div>'
        for n, (q, opts, c, x) in enumerate(QUIZ))
    stage = (
        f'<section class="bpn-stage"><div class="bpn-top"><span class="bpn-kick">{t["kick"]}</span><h2>{t["h"]}</h2><p class="bpn-task">{t["task"]}</p></div>'
        f'<div class="bpn-cvw"><canvas id="bpnCv" role="img" aria-label="{BPNAME[i]}"></canvas>'
        f'<div class="bpn-pt" id="bpnPt"><span>{t["pred"]}: <b id="bpnPred">0.22</b></span><small>{t["target"]}: 0.95</small></div>'
        f'<div class="bpn-badge" id="bpnBadge" hidden>{t["conv"]}</div></div>'
        f'<p class="bpn-phase" id="bpnPhase" role="status" aria-live="polite">{t["ph_idle"]}</p>'
        f'<div class="bpn-stat"><span>{t["epoch"]}: <b id="bpnEp">00</b></span><i></i><span class="bpn-loss" id="bpnLossW">{t["loss"]}: <b id="bpnLoss">0.78</b></span></div>'
        f'<div class="bpn-sparkw"><canvas id="bpnSpark" aria-hidden="true"></canvas></div>'
        f'<div class="bpn-ctl"><button type="button" class="bpn-b p" id="bpnTrain" aria-pressed="false">▶ {t["train"]}</button>'
        f'<button type="button" class="bpn-b" id="bpnStep">⏭ {t["step"]}</button>'
        f'<button type="button" class="bpn-b" id="bpnReset">↺ {t["reset"]}</button>'
        f'<button type="button" class="bpn-b" id="bpnNew">🎲 {t["newnet"]}</button></div>'
        f'<label class="bpn-sl">{t["lr"]} η = <b id="bpnEtaV">0.50</b><input type="range" id="bpnEta" min="0.05" max="1.5" step="0.05" value="0.5"></label>'
        f'</section>')
    spot = (
        f'<aside class="bpn-side"><section class="bpn-card bpn-spot"><h3>🔎 {t["sp_h"]}</h3><p class="bpn-muted">{t["sp_p"]}</p>'
        f'<div class="bpn-form">w<sub>new</sub> = w − η · <span class="bpn-frac"><span>∂L</span><span>∂w</span></span></div>'
        f'<dl class="bpn-vals"><div><dt>w</dt><dd class="c" id="bpnSw">0.40</dd><small>{t["sp_w"]}</small></div>'
        f'<div><dt>∂L/∂w</dt><dd class="r" id="bpnSg">−1.80</dd><small>{t["sp_g"]}</small></div>'
        f'<div><dt>η</dt><dd id="bpnSe">0.20</dd><small>{t["sp_e"]}</small></div>'
        f'<div><dt>w<sub>new</sub></dt><dd class="o" id="bpnSn">0.76</dd><small>{t["sp_n"]}</small></div></dl>'
        f'<p class="bpn-fx" id="bpnSf"></p><p class="bpn-why" id="bpnSx" role="status" aria-live="polite"></p></section>'
        f'<section class="bpn-card bpn-leg"><p><i class="o"></i>{t["leg_pos"]}</p><p><i class="c"></i>{t["leg_neg"]}</p><p><i class="t"></i>{t["leg_th"]}</p></section></aside>')
    hill = (
        f'<section class="bpn-sec"><h2>⛰️ {t["hl_h"]}</h2><p class="bpn-lead">{t["hl_p"]}</p>'
        f'<div class="bpn-hill"><div class="bpn-hcv"><canvas id="bpnHill" role="img" aria-label="{t["hl_h"]}"></canvas></div>'
        f'<div class="bpn-hside"><div class="bpn-form">w<sub>new</sub> = w − η · <span class="bpn-frac"><span>∂L</span><span>∂w</span></span></div>'
        f'<p class="bpn-muted2">{t["hl_next"]}:</p><p class="bpn-fx" id="bpnHf"></p><p class="bpn-hstat" id="bpnHs"></p>'
        f'<label class="bpn-sl">{t["lr"]} η = <b id="bpnHetaV">0.10</b><input type="range" id="bpnHeta" min="0.05" max="0.8" step="0.05" value="0.1"></label>'
        f'<div class="bpn-ctl"><button type="button" class="bpn-b p" id="bpnHgo">➜ {t["hl_go"]}</button><button type="button" class="bpn-b" id="bpnHreset">↺ {t["reset"]}</button></div>'
        f'<p class="bpn-hmsg" id="bpnHm" role="status" aria-live="polite"></p></div></div></section>')
    video = (
        f'<section class="bpn-sec bpn-vid"><div><h2>🎬 {t["vd_h"]}</h2><p class="bpn-lead">{t["vd_p"]}</p><p class="bpn-credit">{t["vd_c"]} '
        f'<a href="https://www.youtube.com/shorts/{VIDEO}" target="_blank" rel="noopener">youtube.com/shorts/{VIDEO}</a></p></div>'
        f'<div class="bpn-vbox" id="bpnVbox"><button type="button" class="bpn-vbtn" id="bpnVb" aria-label="{t["vd_b"]}"><span class="bpn-play"></span><b>{t["vd_b"]}</b><small>0:20</small></button></div></section>')
    return (
        f'<p class="lead2">{t["lead"]}</p><div class="bpn" id="bpnTop"><noscript><p>{t["nojs"]}</p></noscript>'
        f'<div class="bpn-grid">{stage}{spot}</div>'
        f'<section class="bpn-sec"><h2>🧭 {t["st_h"]}</h2><ol class="bpn-steps">{steps}</ol></section>'
        f'{hill}{video}'
        f'<section class="bpn-sec"><h2>📖 {t["gl_h"]}</h2><dl class="bpn-gl">{gloss}</dl></section>'
        f'<section class="bpn-sec"><h2>✅ {t["qz_h"]}</h2><div class="bpn-qz">{quiz}</div></section>'
        f'<p class="bpn-note">ℹ️ {t["note"]}</p></div>'
        f'<script>var BPD={data};</script><script>{MODEL}</script><script>{APP}</script>')
