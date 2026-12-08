# Printable worksheet for the piston engine simulator (lab/engine/worksheet/), 4 languages, prefix ew-.
# Pupils fill it in while using lab/engine/; the teacher's answer notes are in a closed <details> (printed only if opened).
SUB = "lab/engine/worksheet/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Porshenli dvigatel: jumıs qaǵazı", "Piston engine: worksheet", "Porshenli dvigatel: ish varag‘i", "Поршневой двигатель: рабочий лист")
DESC = L("Simulyator menen sabaq ushın baspaǵa tayar jumıs qaǵazı: tórt takt, gaz hám basım, dinamometr, P–V diagramma, ot alıw tártibi.",
         "A printable worksheet for a lesson with the engine simulator: four strokes, throttle and pressure, the dyno, the P–V diagram, firing order.",
         "Simulyator bilan dars uchun chop etishga tayyor ish varag‘i: to‘rt takt, gaz va bosim, dinamometr, P–V diagramma, o‘t olish tartibi.",
         "Рабочий лист для урока с симулятором: четыре такта, газ и давление, стенд, диаграмма P–V, порядок работы цилиндров.")

T = {
 "lead": L("Bul qaǵazdı basıp shıǵarıń (A4, 2 bet) hám oqıwshılar <a href=\"{u}\">porshenli dvigatel simulyatorı</a> menen islegende toltırsın. Hár tapsırma 5–8 minut.",
           "Print this sheet (A4, 2 pages) and let pupils fill it in while they use the <a href=\"{u}\">piston engine simulator</a>. Each task takes 5–8 minutes.",
           "Bu varaqni chop eting (A4, 2 bet) va o‘quvchilar <a href=\"{u}\">porshenli dvigatel simulyatori</a> bilan ishlaganda to‘ldirsin. Har topshiriq 5–8 daqiqa.",
           "Распечатайте лист (A4, 2 страницы): ученики заполняют его, работая с <a href=\"{u}\">симулятором поршневого двигателя</a>. Каждое задание — 5–8 минут."),
 "print": L("Basıp shıǵarıw", "Print", "Chop etish", "Печать"),
 "open": L("Simulyatordı ashıw", "Open the simulator", "Simulyatorni ochish", "Открыть симулятор"),
 "who": L("Atı-familiyası|Klass|Sáne", "Name|Class|Date", "Ism-familiya|Sinf|Sana", "Имя и фамилия|Класс|Дата"),
 "title": L("Porshenli dvigatel laboratoriyası", "Piston engine lab", "Porshenli dvigatel laboratoriyasi", "Лаборатория поршневого двигателя"),
 "site": L("Simulyator", "Simulator", "Simulyator", "Симулятор"),
 # task 1
 "t1": L("Tórt takt", "The four strokes", "To‘rt takt", "Четыре такта"),
 "t1p": L("Simulyatordaǵı «Tórt taktlı dvigatel qalay isleydi?» bólimin oqıń hám kesteni toltırıń. Sózler: Sorıw, Qısıw, Jumıs júrisi, Shıǵarıw.",
          "Read “How does a four-stroke engine work?” on the simulator page and fill in the table. Words: Intake, Compression, Power, Exhaust.",
          "Simulyatordagi «To‘rt taktli dvigatel qanday ishlaydi?» bo‘limini o‘qing va jadvalni to‘ldiring. So‘zlar: So‘rish, Siqish, Ish yo‘li, Chiqarish.",
          "Прочитайте раздел «Как работает четырёхтактный двигатель?» и заполните таблицу. Слова: Впуск, Сжатие, Рабочий ход, Выпуск."),
 "t1c": L("Takt|Atı|Porshen qayda júredi? (↑ / ↓)|Qaysı klapan ashıq?", "Stroke|Name|Piston moves (↑ / ↓)|Which valve is open?", "Takt|Nomi|Porshen qayerga yuradi? (↑ / ↓)|Qaysi klapan ochiq?", "Такт|Название|Поршень идёт (↑ / ↓)|Какой клапан открыт?"),
 "t1q": L("Tirsekli val bir tolıq cikl ushın neshe ret aylanadı?", "How many turns does the crankshaft make in one full cycle?", "Tirsakli val bitta to‘liq sikl uchun necha marta aylanadi?", "Сколько оборотов делает коленвал за полный цикл?"),
 # task 2
 "t2": L("Gaz hám kollektor basımı", "Throttle and manifold pressure", "Gaz va kollektor bosimi", "Газ и давление во впуске"),
 "t2p": L("GM LS V8 dvigatelin tańlań, neytral berilisde Q, W, E, R túymelerin basıp turıń hám ólsheń.",
          "Pick the GM LS V8, stay in neutral, hold Q, W, E and R in turn and measure.",
          "GM LS V8 dvigatelini tanlang, neytralda Q, W, E, R tugmalarini bosib turing va o‘lchang.",
          "Выберите GM LS V8, на нейтрали по очереди удерживайте Q, W, E и R и запишите значения."),
 "t2c": L("Gaz|Aynalıw (ayn/min)|Kollektor basımı (kPa)", "Throttle|Engine speed (rpm)|Manifold pressure (kPa)", "Gaz|Aylanish (ayl/min)|Kollektor bosimi (kPa)", "Газ|Обороты (об/мин)|Давление во впуске (кПа)"),
 "t2q": L("Gaz kóbeygende basım 100 kPa ǵa (sırttaǵı hawa basımı) jaqınlasadı. Nege?", "With more throttle the pressure gets close to 100 kPa (the air outside). Why?", "Gaz ko‘payganda bosim 100 kPa ga (tashqi havo bosimi) yaqinlashadi. Nega?", "С ростом газа давление приближается к 100 кПа (наружный воздух). Почему?"),
 # task 3
 "t3": L("Dinamometr: quwat hám moment", "Dyno: power and torque", "Dinamometr: quvvat va moment", "Стенд: мощность и момент"),
 "t3p": L("Úsh dvigateldi tańlań. R-dı basıp turıp «Dinamometr»di basıń, grafiktiń astındaǵı «eń joqarı» mánislerdi jazıń.",
          "Choose three engines. Hold R, press “Dyno” and copy the “peak” values under the chart.",
          "Uchta dvigatelni tanlang. R ni bosib turib «Dinamometr»ni bosing, grafik ostidagi «eng yuqori» qiymatlarni yozing.",
          "Выберите три двигателя. Удерживая R, нажмите «Стенд» и перепишите «пиковые» значения под графиком."),
 "t3c": L("Dvigatel|Eń úlken moment (N·m)|… qaysı aynalıwda|Eń úlken quwat (kW)|… qaysı aynalıwda",
          "Engine|Peak torque (N·m)|… at rpm|Peak power (kW)|… at rpm",
          "Dvigatel|Eng katta moment (N·m)|… qaysi aylanishda|Eng katta quvvat (kW)|… qaysi aylanishda",
          "Двигатель|Макс. момент (Н·м)|… при об/мин|Макс. мощность (кВт)|… при об/мин"),
 "t3f": L("Tekserip kóriń: quwat (kW) = moment (N·m) × aynalıw (ayn/min) ÷ 9549", "Check it: power (kW) = torque (N·m) × engine speed (rpm) ÷ 9549", "Tekshirib ko‘ring: quvvat (kW) = moment (N·m) × aylanish (ayl/min) ÷ 9549", "Проверьте: мощность (кВт) = момент (Н·м) × обороты (об/мин) ÷ 9549"),
 "t3q": L("Eń úlken quwat eń úlken momentten joqarıraq aynalıwda boladı. Formuladan paydalanıp túsindiriń.", "Peak power comes at a higher rpm than peak torque. Use the formula to explain why.", "Eng katta quvvat eng katta momentdan yuqoriroq aylanishda bo‘ladi. Formula yordamida tushuntiring.", "Пик мощности наступает на более высоких оборотах, чем пик момента. Объясните это по формуле."),
 # task 4
 "t4": L("P–V diagramması", "The P–V diagram", "P–V diagrammasi", "Диаграмма P–V"),
 "t4p": L("«Dvigatel ólshewleri» bólimindegi P–V iymekligin bos júriste hám tolıq gazda salıń.", "Sketch the P–V loop from “Engine measurements” at idle and at full throttle.", "«Dvigatel o‘lchovlari» bo‘limidagi P–V chizig‘ini salt yurishda va to‘liq gazda chizing.", "Зарисуйте петлю P–V из «Измерений двигателя» на холостом ходу и при полном газе."),
 "t4a": L("Bos júris", "Idle", "Salt yurish", "Холостой ход"),
 "t4b": L("Tolıq gaz", "Full throttle", "To‘liq gaz", "Полный газ"),
 "t4q": L("Iymekliktiń ishki maydanı neni kórsetedi? Tolıq gazda ol nege úlkeyedi?", "What does the area inside the loop show? Why is it bigger at full throttle?", "Chiziq ichidagi maydon nimani ko‘rsatadi? To‘liq gazda u nega kattalashadi?", "Что показывает площадь петли? Почему при полном газе она больше?"),
 # task 5
 "t5": L("Ot alıw tártibi hám dawıs", "Firing order and sound", "O‘t olish tartibi va ovoz", "Порядок работы и звук"),
 "t5c": L("Dvigatel|Cilindr sanı|Ot alıw tártibi|Dawıs qanday? (bir sóz)", "Engine|Cylinders|Firing order|What does it sound like? (one word)", "Dvigatel|Silindrlar soni|O‘t olish tartibi|Ovozi qanday? (bir so‘z)", "Двигатель|Цилиндров|Порядок работы|Как звучит? (одно слово)"),
 "t5q": L("Nege dvigatel cilindrlerdi 1-2-3-4 tártibinde emes, basqasha jandıradı?", "Why doesn’t an engine fire its cylinders simply in the order 1-2-3-4?", "Nega dvigatel silindrlarni 1-2-3-4 tartibida emas, boshqacha yondiradi?", "Почему двигатель не зажигает цилиндры просто по порядку 1-2-3-4?"),
 # task 6
 "t6": L("Hawa menen janılǵı", "Air and fuel", "Havo va yoqilg‘i", "Воздух и топливо"),
 "t6c": L("Halat|Hawa : janılǵı|Házirgi sarp (l/saat)", "Situation|Air : fuel|Fuel flow (L/h)", "Holat|Havo : yoqilg‘i|Hozirgi sarf (l/soat)", "Режим|Воздух : топливо|Расход (л/ч)"),
 "t6r": L("Bos júris|Gaz 20%|Tolıq gaz", "Idle|Throttle 20%|Full throttle", "Salt yurish|Gaz 20%|To‘liq gaz", "Холостой ход|Газ 20%|Полный газ"),
 "t6q": L("Ideal qatnas 14,7 : 1. Tolıq gazda qatnas qanday ózgeredi hám nege?", "The ideal ratio is 14.7 : 1. How does the ratio change at full throttle, and why?", "Ideal nisbat 14,7 : 1. To‘liq gazda nisbat qanday o‘zgaradi va nega?", "Идеальное соотношение 14,7 : 1. Как оно меняется при полном газе и почему?"),
 # task 7
 "t7": L("Missiya: 0–100 km/saat", "Mission: 0–100 km/h", "Missiya: 0–100 km/soat", "Миссия: 0–100 км/ч"),
 "t7p": L("Ilinisiw pedalın basıń, 1-berilisti qosıń, gaz beriń hám pedaldı qoyıp jiberiń. Berilislerdi almastırıp 100 km/saat qa jetiń.",
          "Press the clutch pedal, select 1st gear, give throttle and release the pedal. Change up through the gears until 100 km/h.",
          "Ilashish pedalini bosing, 1-uzatmani qo‘shing, gaz bering va pedalni qo‘yib yuboring. Uzatmalarni almashtirib 100 km/soat ga yeting.",
          "Выжмите сцепление, включите 1-ю передачу, дайте газ и отпустите педаль. Переключайтесь вверх до 100 км/ч."),
 "t7c": L("Dvigatel|0–100 waqtı (s)|Neshe ret berilis almastırdıńız?", "Engine|0–100 time (s)|How many gear changes?", "Dvigatel|0–100 vaqti (s)|Necha marta uzatma almashtirdingiz?", "Двигатель|Время 0–100 (с)|Сколько переключений?"),
 "t7q": L("Qaysı aynalıwda berilisti almastırǵan eń tez boldı? Nege?", "At what rpm was it fastest to change up? Why?", "Qaysi aylanishda uzatmani almashtirish eng tez bo‘ldi? Nega?", "На каких оборотах переключаться было быстрее всего? Почему?"),
 "refl": L("Búgin siz ushın eń qızıqlı nárse ne boldı?", "What surprised you most today?", "Bugun siz uchun eng qiziq narsa nima bo‘ldi?", "Что вас сегодня удивило больше всего?"),
 # teacher notes
 "key": L("Muǵallim ushın juwaplar (ashsańız, basıp shıǵarıladı)", "Answer notes for the teacher (printed only if opened)", "O‘qituvchi uchun javoblar (ochsangiz, chop etiladi)", "Ответы для учителя (печатаются, только если раскрыты)"),
 "keys": [
   L("1) Sorıw ↓ kirgiziw klapanı; Qısıw ↑ ekewi jabıq; Jumıs júrisi ↓ ekewi jabıq; Shıǵarıw ↑ shıǵarıw klapanı. Tirsekli val 2 ret aylanadı.",
     "1) Intake ↓ intake valve; Compression ↑ both closed; Power ↓ both closed; Exhaust ↑ exhaust valve. The crankshaft turns twice.",
     "1) So‘rish ↓ kiritish klapani; Siqish ↑ ikkalasi yopiq; Ish yo‘li ↓ ikkalasi yopiq; Chiqarish ↑ chiqarish klapani. Tirsakli val 2 marta aylanadi.",
     "1) Впуск ↓ впускной клапан; Сжатие ↑ оба закрыты; Рабочий ход ↓ оба закрыты; Выпуск ↑ выпускной клапан. Коленвал делает 2 оборота."),
   L("2) Drossel jabıq bolsa, porshenler hawanı tar tesikten sorıp aladı — kollektorda vakuum (30 kPa átirapında). Drossel ashılǵanda hawa erkin kiredi hám basım sırttaǵıǵa (≈100 kPa) teńlesedi.",
     "2) With the throttle closed the pistons suck air through a small gap, so the manifold is under vacuum (around 30 kPa). Opening it lets air in freely and the pressure approaches the outside value (≈100 kPa).",
     "2) Drossel yopiq bo‘lsa, porshenlar havoni tor tirqishdan so‘rib oladi — kollektorda vakuum (30 kPa atrofida). Drossel ochilganda havo erkin kiradi va bosim tashqi bosimga (≈100 kPa) tenglashadi.",
     "2) При закрытом дросселе поршни тянут воздух через узкую щель — во впуске разрежение (около 30 кПа). При открытии воздух входит свободно, давление приближается к наружному (≈100 кПа)."),
   L("3) Quwat = moment × aynalıw. Moment pikinen keyin biraz azaysa da, aynalıw tezirek ósedi, sonlıqtan kóbeymesi joqarıraq aynalıwda eń úlken boladı.",
     "3) Power = torque × speed. After the torque peak the torque falls only slowly while the rpm keeps rising, so the product peaks later.",
     "3) Quvvat = moment × aylanish. Moment cho‘qqidan keyin sekin kamayadi, aylanish esa o‘sishda davom etadi, shuning uchun ko‘paytma keyinroq eng katta bo‘ladi.",
     "3) Мощность = момент × обороты. После пика момент падает медленно, а обороты растут, поэтому произведение достигает максимума позже."),
   L("4) Maydan — bir ciklde gazdıń porshen ústinde islegen jumısı. Tolıq gazda cilindrge kóbirek hawa hám janılǵı kiredi, basım joqarı boladı.",
     "4) The area is the work the gas does on the piston in one cycle. At full throttle more air and fuel get in, so the pressures are higher.",
     "4) Maydon — bir siklda gazning porshen ustida bajargan ishi. To‘liq gazda silindrga ko‘proq havo va yoqilg‘i kiradi, bosim yuqori bo‘ladi.",
     "4) Площадь — работа газа над поршнем за цикл. При полном газе в цилиндр попадает больше воздуха и топлива, давление выше."),
   L("5) Tártip tirsekli valdı teń júklew hám titirewdi azaytıw ushın tańlanadı (mısalı, 4 cilindr: 1-3-4-2).",
     "5) The order is chosen to load the crankshaft evenly and reduce shaking (for example 1-3-4-2 on a four-cylinder).",
     "5) Tartib tirsakli valni teng yuklash va tebranishni kamaytirish uchun tanlanadi (masalan, 4 silindr: 1-3-4-2).",
     "5) Порядок выбирают, чтобы равномерно нагружать коленвал и уменьшить вибрацию (например, 1-3-4-2 у четырёхцилиндрового)."),
   L("6) Tolıq gazda aralaspa bayıtıladı (12–13 : 1): kóbirek quwat hám dvigateldi salqınlatıw ushın.",
     "6) At full throttle the mixture is made richer (about 12–13 : 1) for more power and to keep the engine cool.",
     "6) To‘liq gazda aralashma boyitiladi (12–13 : 1): ko‘proq quvvat va dvigatelni sovutish uchun.",
     "6) При полном газе смесь обогащается (около 12–13 : 1): для мощности и охлаждения двигателя."),
   L("7) Eń tez — quwat eń úlken bolǵan aynalıwdan sál keyin almastırıw (dinamometr grafigine qarań).",
     "7) Fastest is to change up a little after the rpm of peak power (look at the dyno chart).",
     "7) Eng tezi — quvvat eng katta bo‘lgan aylanishdan sal keyin almashtirish (dinamometr grafigiga qarang).",
     "7) Быстрее всего переключаться чуть после оборотов пиковой мощности (см. график стенда)."),
 ],
}


def body(i, lang, up, sim_href, logo):
    t = {k: (v[i] if not isinstance(v, list) else [x[i] for x in v]) for k, v in T.items()}
    sp = lambda k: t[k].split("|")

    def table(cols, rows, cls=""):
        head = "".join(f"<th>{c}</th>" for c in cols)
        body_ = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
        return f'<table class="ew-t {cls}"><thead><tr>{head}</tr></thead><tbody>{body_}</tbody></table>'

    blank = lambda n: [""] * n
    line = '<div class="ew-ln"></div>'
    task = lambda n, h, inner: f'<section class="ew-task"><h2><span class="ew-n">{n}</span>{h}</h2>{inner}</section>'
    q = lambda k, lines=2: f'<p class="ew-q">{t[k]}</p>' + line * lines
    who = "".join(f'<div><small>{w}</small><span></span></div>' for w in sp("who"))
    tasks = (
        task(1, t["t1"], f'<p>{t["t1p"]}</p>' + table(sp("t1c"), [[str(k)] + blank(3) for k in range(1, 5)]) + q("t1q", 1)),
        task(2, t["t2"], f'<p>{t["t2p"]}</p>' + table(sp("t2c"), [[f"{k} · {v}%"] + blank(2) for k, v in (("Q", 1), ("W", 10), ("E", 20), ("R", 100))]) + q("t2q")),
        task(3, t["t3"], f'<p>{t["t3p"]}</p>' + table(sp("t3c"), [blank(5) for _ in range(3)], "ew-wide") + f'<p class="ew-f">✎ {t["t3f"]}</p>' + line + q("t3q")),
        task(4, t["t4"], f'<p>{t["t4p"]}</p><div class="ew-pv">' + "".join(f'<figure><figcaption>{t[k]}</figcaption><div class="ew-grid"><span class="ew-ax">P</span><span class="ew-ay">V</span></div></figure>' for k in ("t4a", "t4b")) + '</div>' + q("t4q")),
        task(5, t["t5"], table(sp("t5c"), [["Subaru EJ25", "", "", ""], ["BMW M52B28", "", "", ""], ["GM LS V8", "", "", ""]]) + q("t5q")),
        task(6, t["t6"], table(sp("t6c"), [[r, "", ""] for r in sp("t6r")]) + q("t6q")),
        task(7, t["t7"], f'<p>{t["t7p"]}</p>' + table(sp("t7c"), [blank(3) for _ in range(2)]) + q("t7q")),
    )
    keys = "".join(f"<li>{k}</li>" for k in t["keys"])
    # the title strip is a <div>, not a <header>: the site's print styles hide every <header>
    return (f'<div class="ew">'
            f'<p class="lead2 ew-noprint">{t["lead"].format(u=sim_href)}</p>'
            f'<div class="ew-tools ew-noprint"><button class="btn p" type="button" onclick="window.print()">🖨 {t["print"]}</button>'
            f'<a class="btn s" href="{sim_href}">⚙️ {t["open"]}</a></div>'
            f'<article class="ew-sheet">'
            f'<div class="ew-head"><img src="{logo}" alt="" width="44" height="44"><div><b>{t["title"]}</b><small>{t["site"]}: kegeyliqm.uz/{SUB.replace("worksheet/", "")}</small></div></div>'
            f'<div class="ew-who">{who}</div>'
            + "".join(tasks) +
            f'<section class="ew-task"><h2><span class="ew-n">✦</span>{t["refl"]}</h2>{line * 2}</section>'
            f'<details class="ew-key"><summary>{t["key"]}</summary><ol>{keys}</ol></details>'
            f'</article></div>')
