# Electric circuit builder (lab/circuit/, in the STEM lab), 4 languages, prefix ck-. Students place batteries, bulbs,
# switches, resistors and wires on a grid; the circuit is solved live (nodal analysis) and Ohm's law is shown for every
# part. 7 self-checking missions (progress kept on the device) and a "predict, then test" exercise.
# No server, no data. The physics (MODEL) is plain JS so it can be tested in Node (portal/tests/unit/circuit_test.js).
# Teaching model: ideal parts, a battery has 0.05 Ω inside, a wire 0.01 Ω, a bulb is a fixed resistor that burns out above 4 W.
import json

SUB = "lab/circuit/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Elektr shınjırı: Om nızamı", "Electric circuits: Ohm's law", "Elektr zanjiri: Om qonuni", "Электрические цепи: закон Ома")
DESC = L("Batareya, lampa, ajıratqısh hám rezistorlardan shınjır qur: tok, kernew hám qarsılıqtı kór, izbe-iz hám parallel jalǵawdı salıstır, missiyalardı orınla.",
         "Build circuits from batteries, bulbs, switches and resistors: see current, voltage and resistance, compare series and parallel, complete missions.",
         "Batareya, lampa, o‘chirgich va rezistorlardan zanjir yig‘: tok, kuchlanish va qarshilikni ko‘r, ketma-ket va parallel ulashni solishtir, missiyalarni bajar.",
         "Собирай цепи из батареек, лампочек, выключателей и резисторов: смотри ток, напряжение и сопротивление, сравнивай последовательное и параллельное соединение, выполняй миссии.")

T = {
 "lead": L("Bólekti tańla, keyin taxtadaǵı eki noqat arasın bas. Shınjır tuyıq bolsa — tok aǵadı, lampa janadı. Hár bir bólekti basıp, Om nızamın tekser.",
           "Pick a part, then tap between two dots on the board. Close the loop and current flows, the bulb lights up. Tap any part to check Ohm's law.",
           "Bo‘lakni tanla, keyin taxtadagi ikki nuqta orasini bos. Zanjir yopiq bo‘lsa — tok oqadi, lampa yonadi. Har bir bo‘lakni bosib, Om qonunini tekshir.",
           "Выбери деталь и нажми между двумя точками на доске. Замкни цепь — пойдёт ток, загорится лампа. Нажми на любую деталь, чтобы проверить закон Ома."),
 "sel": L("Tańlaw", "Select", "Tanlash", "Выбор"),
 "wire": L("Sım", "Wire", "Sim", "Провод"),
 "bat": L("Batareya", "Battery", "Batareya", "Батарейка"),
 "bulb": L("Lampa", "Bulb", "Lampa", "Лампа"),
 "sw": L("Ajıratqısh", "Switch", "O‘chirgich", "Выключатель"),
 "res": L("Rezistor", "Resistor", "Rezistor", "Резистор"),
 "erase": L("Alıp taslaw", "Remove", "Olib tashlash", "Убрать"),
 "pr_simple": L("Ápiwayı shınjır", "Simple circuit", "Oddiy zanjir", "Простая цепь"),
 "pr_series": L("Izbe-iz", "Series", "Ketma-ket", "Последовательно"),
 "pr_par": L("Parallel", "Parallel", "Parallel", "Параллельно"),
 "clear": L("Taxtanı tazala", "Clear board", "Taxtani tozala", "Очистить"),
 "vals": L("Mánislerdi kórset", "Show values", "Qiymatlarni ko‘rsat", "Показывать значения"),
 "read_h": L("Shınjır kórsetkishleri", "Circuit readings", "Zanjir ko‘rsatkichlari", "Показания цепи"),
 "part_h": L("Tańlanǵan bólek", "Selected part", "Tanlangan bo‘lak", "Выбранная деталь"),
 "mis_h": L("Missiyalar", "Missions", "Missiyalar", "Миссии"),
 "mis_reset": L("Missiyalardı qaytadan baslaw", "Restart missions", "Missiyalarni qaytadan boshlash", "Начать миссии заново"),
 "m1": L("Lampanı jaq", "Light it up", "Lampani yoq", "Зажги лампу"),
 "m1p": L("Batareya, sım hám bir lampadan tuyıq shınjır qur.", "Make a closed loop with a battery, wires and one bulb.", "Batareya, sim va bitta lampadan yopiq zanjir yig‘.", "Собери замкнутую цепь из батарейки, проводов и одной лампы."),
 "m2": L("Ajıratqısh basqarıwshısı", "Boss of the switch", "O‘chirgich boshqaruvchisi", "Хозяин выключателя"),
 "m2p": L("Ajıratqısh qos hám onıń menen lampanı jaq, keyin óshir.", "Add a switch, then turn the bulb ON and then OFF with it.", "O‘chirgich qo‘sh va u bilan lampani yoq, keyin o‘chir.", "Добавь выключатель, включи им лампу, потом выключи."),
 "m3": L("Izbe-iz jalǵaw", "Series circuit", "Ketma-ket ulash", "Последовательная цепь"),
 "m3p": L("Bir shınjırda eki janıp turǵan lampa. Ekewinen de birdey tok ótedi — hám olar kómeskirek!", "Two lit bulbs in one loop. The same current flows through both — and they are dimmer!", "Bitta zanjirda ikkita yonib turgan lampa. Ikkalasidan bir xil tok o‘tadi — va ular xiraroq!", "Две горящие лампы в одной цепи. Через обе идёт одинаковый ток — и они тусклее!"),
 "m4": L("Parallel jalǵaw", "Parallel circuit", "Parallel ulash", "Параллельная цепь"),
 "m4p": L("Eki lampa bólek tarmaqlarda: hár birine batareyanıń tolıq kernewi túsedi.", "Two bulbs on separate branches, each getting the full battery voltage.", "Ikki lampa alohida tarmoqlarda: har biriga batareyaning to‘liq kuchlanishi tushadi.", "Две лампы на отдельных ветвях, на каждой — полное напряжение батарейки."),
 "m5": L("Nıshanǵa tiy: 0,15 A", "Hit the target: 0.15 A", "Nishonga tegiz: 0,15 A", "Точно в цель: 0,15 А"),
 "m5p": L("Kernewdi yamasa qarsılıqtı ózgertip, lampa yamasa rezistordan 0,15 A tok ótkiz. I = V ÷ R paydalan!", "Change voltage or resistance until a bulb or resistor carries 0.15 A. Use I = V ÷ R!", "Kuchlanish yoki qarshilikni o‘zgartirib, lampa yoki rezistordan 0,15 A tok o‘tkaz. I = V ÷ R dan foydalan!", "Меняй напряжение или сопротивление, пока через лампу или резистор не пойдёт 0,15 А. Используй I = V ÷ R!"),
 "m6": L("Quwat júdá kóp", "Too much power", "Quvvat juda ko‘p", "Слишком большая мощность"),
 "m6p": L("Kernewdi lampa janıp ketkenshe kóter (4 W-tan joqarı). Keyin lampanı almastır.", "Raise the voltage until a bulb burns out (over 4 W). Then replace it.", "Kuchlanishni lampa kuyib ketguncha oshir (4 W dan yuqori). Keyin lampani almashtir.", "Повышай напряжение, пока лампа не перегорит (больше 4 Вт). Потом замени её."),
 "m7": L("Qáwipti tap", "Spot the danger", "Xavfni top", "Найди опасность"),
 "m7p": L("Batareyanı tikkeley sım menen jalǵa. Qısqa tutasıw nege qáwipli?", "Put a plain wire straight across a battery. Why is a short circuit dangerous?", "Batareyani to‘g‘ridan-to‘g‘ri sim bilan ula. Qisqa tutashuv nega xavfli?", "Замкни батарейку одним проводом. Почему короткое замыкание опасно?"),
 "pred_h": L("Aldın boljap kór, keyin tekser", "Predict, then test", "Avval taxmin qil, keyin tekshir", "Сначала предскажи, потом проверь"),
 "pred_p": L("Oylap atırǵanda tok mánisleri jasırınadı. V = I × R arqalı batareyadan shıǵatuǵın ulıwma toqtı esapla.", "Current readings are hidden while you think. Use V = I × R to work out the total current from the battery.", "O‘ylayotganingda tok qiymatlari yashiriladi. V = I × R orqali batareyadan chiqadigan umumiy tokni hisobla.", "Пока ты думаешь, значения тока скрыты. По V = I × R вычисли общий ток от батарейки."),
 "pred_go": L("Boljawdı basla", "Start a prediction", "Taxminni boshla", "Начать предсказание"),
 "pred_chk": L("Tekseriw", "Check", "Tekshirish", "Проверить"),
 "th_h": L("Om nızamı qısqasha", "Ohm's law in short", "Om qonuni qisqacha", "Закон Ома коротко"),
 "th1": L("<b>V = I × R</b>: kernew (volt, V) tok (amper, A) penen qarsılıqtıń (om, Ω) kóbeymesine teń.", "<b>V = I × R</b>: voltage (volts, V) equals current (amperes, A) times resistance (ohms, Ω).", "<b>V = I × R</b>: kuchlanish (volt, V) tok (amper, A) bilan qarshilik (om, Ω) ko‘paytmasiga teng.", "<b>V = I × R</b>: напряжение (вольты, В) равно току (амперы, А), умноженному на сопротивление (омы, Ом)."),
 "th2": L("<b>I = V ÷ R</b> hám <b>R = V ÷ I</b> — sol nızamnıń ózi, basqasha jazılǵan.", "<b>I = V ÷ R</b> and <b>R = V ÷ I</b> are the same law, rearranged.", "<b>I = V ÷ R</b> va <b>R = V ÷ I</b> — o‘sha qonunning o‘zi, boshqacha yozilgan.", "<b>I = V ÷ R</b> и <b>R = V ÷ I</b> — тот же закон, записанный иначе."),
 "th3": L("Quwat <b>P = V × I</b> (vatt, W). Quwat kóp bolsa — lampa jarqınıraq.", "Power <b>P = V × I</b> (watts, W). More power means a brighter bulb.", "Quvvat <b>P = V × I</b> (vatt, W). Quvvat ko‘p bo‘lsa — lampa yorqinroq.", "Мощность <b>P = V × I</b> (ватты, Вт). Больше мощность — ярче лампа."),
 "th4": L("<b>Izbe-iz:</b> R = R₁ + R₂ — barlıq bólekten birdey tok ótedi.", "<b>Series:</b> R = R₁ + R₂ — the same current flows through every part.", "<b>Ketma-ket:</b> R = R₁ + R₂ — barcha bo‘lakdan bir xil tok o‘tadi.", "<b>Последовательно:</b> R = R₁ + R₂ — через все детали идёт одинаковый ток."),
 "th5": L("<b>Parallel:</b> 1/R = 1/R₁ + 1/R₂ — hár tarmaqqa birdey kernew túsedi.", "<b>Parallel:</b> 1/R = 1/R₁ + 1/R₂ — every branch gets the same voltage.", "<b>Parallel:</b> 1/R = 1/R₁ + 1/R₂ — har tarmoqqa bir xil kuchlanish tushadi.", "<b>Параллельно:</b> 1/R = 1/R₁ + 1/R₂ — на каждой ветви одинаковое напряжение."),
 "th6": L("Kók noqatlar tok baǵıtın kórsetedi (+ ten − ke).", "The blue dots show the direction of the current (from + to −).", "Ko‘k nuqtalar tok yo‘nalishini ko‘rsatadi (+ dan − ga).", "Голубые точки показывают направление тока (от + к −)."),
 "note": L("Bul sabaq ushın ápiwayılastırılǵan model: batareyanıń ishki qarsılıǵı 0,05 Ω, sımdıki 0,01 Ω, lampa 4 W-tan joqarıda janıp ketedi.",
           "A simplified model for lessons: a battery has 0.05 Ω inside, a wire 0.01 Ω, a bulb burns out above 4 W.",
           "Dars uchun soddalashtirilgan model: batareyaning ichki qarshiligi 0,05 Ω, simniki 0,01 Ω, lampa 4 W dan yuqorida kuyib ketadi.",
           "Упрощённая модель для уроков: внутреннее сопротивление батарейки 0,05 Ом, провода 0,01 Ом, лампа перегорает выше 4 Вт."),
 "nojs": L("Simulyator ushın JavaScript kerek.", "The simulator needs JavaScript.", "Simulyator uchun JavaScript kerak.", "Для симулятора нужен JavaScript."),
 # used by the script
 "st_nobat": L("Shınjırǵa quwat beriw ushın batareya qos", "Add a battery to power your circuit", "Zanjirga quvvat berish uchun batareya qo‘sh", "Добавь батарейку, чтобы питать цепь"),
 "st_short": L("⚠ Qısqa tutasıw! Tok júdá úlken — batareya qızıp ketedi", "⚠ Short circuit! Huge current — the battery overheats", "⚠ Qisqa tutashuv! Tok juda katta — batareya qizib ketadi", "⚠ Короткое замыкание! Огромный ток — батарейка перегревается"),
 "st_on": L("✓ Tuyıq shınjır — tok aǵıp tur", "✓ Closed circuit — current is flowing", "✓ Yopiq zanjir — tok oqyapti", "✓ Цепь замкнута — идёт ток"),
 "st_open": L("Ashıq shınjır — tok aqpaydı", "Open circuit — no current flows", "Ochiq zanjir — tok oqmaydi", "Цепь разомкнута — тока нет"),
 "st_blown": L("{n} lampa janıp ketti", "{n} bulb(s) burned out", "{n} ta lampa kuyib ketdi", "перегорело ламп: {n}"),
 "o_v": L("Batareya kernewi", "Battery voltage", "Batareya kuchlanishi", "Напряжение батарейки"),
 "o_i": L("Ulıwma tok", "Total current", "Umumiy tok", "Общий ток"),
 "o_r": L("Ulıwma qarsılıq", "Total resistance", "Umumiy qarshilik", "Общее сопротивление"),
 "o_chk": L("Tekseriw", "Check", "Tekshirish", "Проверка"),
 "o_p": L("Batareya quwatı", "Battery power", "Batareya quvvati", "Мощность батарейки"),
 "o_short": L("Qarsılıq ≈ 0 Ω → tok qáwipli dárejede úlken", "Resistance ≈ 0 Ω → the current is dangerously high", "Qarshilik ≈ 0 Ω → tok xavfli darajada katta", "Сопротивление ≈ 0 Ом → ток опасно большой"),
 "o_open": L("Qarsılıq = ∞ (shınjır úzilgen)", "Resistance = ∞ (the path is broken)", "Qarshilik = ∞ (zanjir uzilgan)", "Сопротивление = ∞ (цепь разорвана)"),
 "o_many": L("Taxtada {n} batareya. Olardıń ulıwma toǵı: {i} A. Hár birin basıp kór. Izbe-iz batareyalardıń kernewi qosıladı.",
             "{n} batteries on the board. Their combined current: {i} A. Tap each one to see it. Batteries in series add their voltages.",
             "Taxtada {n} ta batareya. Ularning umumiy toki: {i} A. Har birini bosib ko‘r. Ketma-ket batareyalarning kuchlanishi qo‘shiladi.",
             "На доске батареек: {n}. Их общий ток: {i} А. Нажми на каждую. У последовательных батареек напряжения складываются."),
 "o_empty": L("Batareya, lampa hám sımlardan tuyıq shınjır dúz.", "Place a battery, bulbs and wires to make a closed loop.", "Batareya, lampa va simlardan yopiq zanjir tuz.", "Поставь батарейку, лампы и провода, чтобы замкнуть цепь."),
 "o_hidden": L("🔒 Kórsetkishler jasırın — aldın boljap kór!", "🔒 Readings hidden — make your prediction first!", "🔒 Ko‘rsatkichlar yashirin — avval taxmin qil!", "🔒 Показания скрыты — сначала сделай предсказание!"),
 "p_none": L("<b>Tańlaw</b> qurallın alıp, bólekti bas: onıń kernewi, toǵı hám qarsılıǵı kórinedi. Ajıratqıshtı bassań — ol qosıladı yamasa ajıraladı.",
             "Choose <b>Select</b> and tap a part to see its voltage, current and resistance. Tap a switch to turn it on or off.",
             "<b>Tanlash</b> qurolini olib, bo‘lakni bos: uning kuchlanishi, toki va qarshiligi ko‘rinadi. O‘chirgichni bossang — u yoqiladi yoki o‘chadi.",
             "Возьми <b>Выбор</b> и нажми на деталь — увидишь её напряжение, ток и сопротивление. Нажатие на выключатель включает или выключает его."),
 "p_emf": L("Batareyada jazılǵan kernew", "Voltage on the label", "Batareyada yozilgan kuchlanish", "Напряжение на этикетке"),
 "p_vt": L("Ushlarındaǵı kernew", "Voltage at the terminals", "Uchlaridagi kuchlanish", "Напряжение на клеммах"),
 "p_i": L("Tok I", "Current I", "Tok I", "Ток I"),
 "p_v": L("Kernew V", "Voltage V", "Kuchlanish V", "Напряжение V"),
 "p_r": L("Qarsılıq R", "Resistance R", "Qarshilik R", "Сопротивление R"),
 "p_p": L("Quwat P = V × I", "Power P = V × I", "Quvvat P = V × I", "Мощность P = V × I"),
 "p_ohm": L("Om nızamı I = V ÷ R", "Ohm's law I = V ÷ R", "Om qonuni I = V ÷ R", "Закон Ома I = V ÷ R"),
 "p_bright": L("Jarqınlıǵı", "Brightness", "Yorqinligi", "Яркость"),
 "p_burned": L("janıp ketti", "burned out", "kuyib ketdi", "перегорела"),
 "p_blownmsg": L("Quwat júdá kóp boldı ({p} W, eń kóbi 4 W). Lampanıń qılı erip ketti.", "Too much power ({p} W, max 4 W). The filament melted.", "Quvvat juda ko‘p bo‘ldi ({p} W, eng ko‘pi 4 W). Lampa toli erib ketdi.", "Слишком большая мощность ({p} Вт, максимум 4 Вт). Нить расплавилась."),
 "p_volt": L("Kernew", "Voltage", "Kuchlanish", "Напряжение"),
 "p_flip": L("+ / − almastır", "Flip + / −", "+ / − almashtir", "Поменять + / −"),
 "p_repair": L("Lampanı almastır", "Replace bulb", "Lampani almashtir", "Заменить лампу"),
 "p_state": L("Jaǵdayı", "State", "Holati", "Состояние"),
 "p_onst": L("Qosılǵan", "On (closed)", "Yoqilgan", "Включён (замкнут)"),
 "p_offst": L("Ajıratılǵan", "Off (open)", "O‘chirilgan", "Выключен (разомкнут)"),
 "p_turnon": L("Qos", "Turn on", "Yoq", "Включить"),
 "p_turnoff": L("Ajırat", "Turn off", "O‘chir", "Выключить"),
 "p_del": L("Alıp taslaw", "Remove", "Olib tashlash", "Убрать"),
 "p_hid": L("Basqa kórsetkishler boljawıńdı tekserkenińnen keyin kórinedi.", "Other readings appear after you check your prediction.", "Boshqa ko‘rsatkichlar taxminingni tekshirganingdan keyin ko‘rinadi.", "Остальные показания появятся после проверки предсказания."),
 "m_prog": L("{n} / {m} orınlandı", "{n} of {m} complete", "{n} / {m} bajarildi", "выполнено {n} из {m}"),
 "m_all": L("🏆 Barlıq missiyalar orınlandı — ájayıp, injener!", "🏆 All missions complete — great work, engineer!", "🏆 Barcha missiyalar bajarildi — ajoyib, muhandis!", "🏆 Все миссии выполнены — отлично, инженер!"),
 "m_done": L("✅ Missiya orınlandı: {m}", "✅ Mission complete: {m}", "✅ Missiya bajarildi: {m}", "✅ Миссия выполнена: {m}"),
 "q_one": L("Aldın tek <b>bir batareyası</b> bar shınjır qur.", "Build a circuit with exactly <b>one battery</b> first.", "Avval faqat <b>bitta batareyali</b> zanjir yig‘.", "Сначала собери цепь ровно с <b>одной батарейкой</b>."),
 "q_hid": L("Mánisler jasırıldı. Batareya kernewine hám qarsılıqlarǵa qarap, boljawıńdı jaz.", "Values hidden. Look at the battery voltage and the resistances, then enter your prediction.", "Qiymatlar yashirildi. Batareya kuchlanishi va qarshiliklarga qarab, taxminingni yoz.", "Значения скрыты. Посмотри на напряжение батарейки и сопротивления и введи предсказание."),
 "q_num": L("Aldın san jaz.", "Type a number first.", "Avval son yoz.", "Сначала введи число."),
 "q_ex": L("🎉 <b>Ájayıp!</b>", "🎉 <b>Excellent!</b>", "🎉 <b>Ajoyib!</b>", "🎉 <b>Отлично!</b>"),
 "q_close": L("👍 <b>Jaqın!</b>", "👍 <b>Close!</b>", "👍 <b>Yaqin!</b>", "👍 <b>Близко!</b>"),
 "q_no": L("🔍 <b>Durıs emes.</b>", "🔍 <b>Not quite.</b>", "🔍 <b>Unchalik emas.</b>", "🔍 <b>Не совсем.</b>"),
 "q_res": L("Seniń boljawıń: {g} A; haqıyqıy tok: <b>{i} A</b>.", "You predicted {g} A; the real current is <b>{i} A</b>.", "Sening taxminingi: {g} A; haqiqiy tok: <b>{i} A</b>.", "Твоё предсказание: {g} А; настоящий ток: <b>{i} А</b>."),
 "q_rt": L("Ulıwma qarsılıq = {v} V ÷ {i} A = {r} Ω.", "Total resistance = {v} V ÷ {i} A = {r} Ω.", "Umumiy qarshilik = {v} V ÷ {i} A = {r} Ω.", "Общее сопротивление = {v} В ÷ {i} А = {r} Ом."),
 "q_int": L("(Batareyanıń 0,05 Ω ishki qarsılıǵı bar, sonlıqtan juwap ideal mánisten sál kishi.)", "(A battery has a tiny 0.05 Ω inside, so the answer is a little below the ideal value.)", "(Batareyaning 0,05 Ω ichki qarshiligi bor, shuning uchun javob ideal qiymatdan biroz kichik.)", "(У батарейки есть внутреннее сопротивление 0,05 Ом, поэтому ответ чуть меньше идеального.)"),
 "q_open": L("Shınjır ashıq, sonlıqtan tok aqpaydı.", "The circuit is open, so no current flows.", "Zanjir ochiq, shuning uchun tok oqmaydi.", "Цепь разомкнута, поэтому тока нет."),
 "on": L("QOS", "ON", "YOQ", "ВКЛ"),
 "off": L("AJR", "OFF", "O‘CH", "ВЫКЛ"),
}

MISSION_KEYS = ["m1", "m2", "m3", "m4", "m5", "m6", "m7"]

# ---- the physics: pure functions, no DOM (tested in portal/tests/unit/circuit_test.js) ----
MODEL = r"""
var CKM=(function(){
var COLS=8,ROWS=6,RINT=0.05,RWIRE=0.01,PRATED=1,PBLOW=4,SHORT_I=3;
function ends(key){var p=key.split(','),x=+p[1],y=+p[2];return p[0]==='h'?[[x,y],[x+1,y]]:[[x,y],[x,y+1]]}
function nid(p){return p[1]*COLS+p[0]}
function make(type){var c={type:type};
  if(type==='battery'){c.v=3;c.flip=false}
  if(type==='bulb'){c.r=10;c.blown=false}
  if(type==='resistor'){c.r=20}
  if(type==='switch'){c.closed=false}
  return c}
function cond(c){
  if(c.type==='wire')return 1/RWIRE;
  if(c.type==='switch')return c.closed?1/RWIRE:0;
  if(c.type==='resistor')return 1/c.r;
  if(c.type==='bulb')return c.blown?0:1/c.r;
  return 0}
function once(comps){
  var N=COLS*ROWS,A=[],i,j,k;
  for(i=0;i<N;i++){A.push(new Float64Array(N+1));A[i][i]=1e-9}
  function st(a,b,g){A[a][a]+=g;A[b][b]+=g;A[a][b]-=g;A[b][a]-=g}
  for(k in comps){var c=comps[k],e=ends(k),a=nid(e[0]),b=nid(e[1]);
    if(c.type==='battery'){var pos=c.flip?a:b,neg=c.flip?b:a;st(pos,neg,1/RINT);A[pos][N]+=c.v/RINT;A[neg][N]-=c.v/RINT}
    else{var g=cond(c);if(g>0)st(a,b,g)}}
  for(var col=0;col<N;col++){var pv=col;
    for(var r=col+1;r<N;r++)if(Math.abs(A[r][col])>Math.abs(A[pv][col]))pv=r;
    var tmp=A[col];A[col]=A[pv];A[pv]=tmp;var d=A[col][col];if(Math.abs(d)<1e-15)continue;
    for(r=col+1;r<N;r++){var f=A[r][col]/d;if(!f)continue;for(j=col;j<=N;j++)A[r][j]-=f*A[col][j]}}
  var V=new Float64Array(N);
  for(r=N-1;r>=0;r--){var s=A[r][N];for(j=r+1;j<N;j++)s-=A[r][j]*V[j];V[r]=Math.abs(A[r][r])<1e-15?0:s/A[r][r]}
  var blew=false;
  for(k in comps){c=comps[k];e=ends(k);a=nid(e[0]);b=nid(e[1]);
    if(c.type==='battery'){pos=c.flip?a:b;neg=c.flip?b:a;var vt=V[pos]-V[neg],I=(c.v-vt)/RINT;
      c.vt=vt;c.iabs=I;c.i=pos===b?I:-I;c.p=vt*I}
    else{g=cond(c);var dv=V[a]-V[b];c.dv=dv;c.i=dv*g;c.p=dv*c.i;
      if(c.type==='bulb'&&!c.blown&&c.p>PBLOW){c.blown=true;c.pBlow=c.p;blew=true}}}
  return blew}
function solve(comps){for(var n=0;n<6;n++)if(!once(comps))break;return comps}
function bright(c){return c.blown?0:Math.min(1,Math.sqrt(Math.max(0,c.p||0)/PRATED))}
return {COLS:COLS,ROWS:ROWS,RINT:RINT,PBLOW:PBLOW,SHORT_I:SHORT_I,ends:ends,make:make,solve:solve,bright:bright};
})();
if(typeof module!=='undefined')module.exports=CKM;
"""

APP = r"""
(function(){
var D=CKD,t=D.t,M=CKM,COLS=M.COLS,ROWS=M.ROWS,S=70,G=30,W=G*2+S*(COLS-1),H=G*2+S*(ROWS-1);
var $=function(id){return document.getElementById(id)};
var board=$('ckBoard');board.setAttribute('viewBox','0 0 '+W+' '+H);
var comps={},tool='bulb',selected=null,showVals=true,hide=false,flows=[];
var NAMES={wire:t.wire,battery:t.bat,bulb:t.bulb,'switch':t.sw,resistor:t.res};
function fmt(n,d){if(d===undefined)d=2;var s=(Math.abs(n)<1e-9?0:n).toFixed(d);return D.lang==='en'?s:s.replace('.',',')}
function f(s,o){return s.replace(/\{(\w+)\}/g,function(_,k){return o[k]})}
function px(p){return[G+p[0]*S,G+p[1]*S]}

function symbol(c,stroke){
  var Lx=S,base='stroke="'+stroke+'" stroke-width="3" stroke-linecap="round" fill="none"';
  if(c.type==='wire')return '<line x1="0" y1="0" x2="'+Lx+'" y2="0" '+base+'/>';
  if(c.type==='resistor'){var d='M17 0';[-8,8,-8,8,-8,8].forEach(function(y,i){d+=' L'+(17+(i+0.5)*6)+' '+y});d+=' L53 0';
    return '<line x1="0" y1="0" x2="17" y2="0" '+base+'/><path d="'+d+'" '+base+' stroke-linejoin="round"/><line x1="53" y1="0" x2="'+Lx+'" y2="0" '+base+'/>'}
  if(c.type==='battery'){var hot=Math.abs(c.iabs||0)>M.SHORT_I,pc=hot?'#ff6b6b':stroke;
    var inner='<line x1="0" y1="0" x2="31" y2="0" '+base+'/><line x1="39" y1="0" x2="'+Lx+'" y2="0" '+base+'/>'+
      '<line x1="31" y1="-8" x2="31" y2="8" stroke="'+pc+'" stroke-width="6"/><line x1="39" y1="-15" x2="39" y2="15" stroke="'+pc+'" stroke-width="3"/>'+
      '<text x="48" y="-12" fill="#f2b134" font-size="13" font-weight="700">+</text><text x="16" y="-10" fill="#9fb3d9" font-size="13" font-weight="700">−</text>';
    return '<g class="'+(hot?'ck-hot':'')+'"'+(c.flip?' transform="translate('+Lx+',0) scale(-1,1)"':'')+'>'+inner+'</g>'}
  if(c.type==='bulb'){var b=M.bright(c);
    var glow=b>0.02?'<circle cx="35" cy="0" r="'+(16+20*b)+'" fill="url(#ckGlow)" opacity="'+b+'"/>':'';
    var fill=c.blown?'#3a3f4b':'rgba(255,210,63,'+(0.08+0.92*b)+')';
    var cr=c.blown?'<path d="M27 -6 L33 2 L37 -4 L43 6" stroke="#ff6b6b" stroke-width="2" fill="none"/>'
      :'<line x1="25" y1="-10" x2="45" y2="10" stroke="'+stroke+'" stroke-width="2"/><line x1="25" y1="10" x2="45" y2="-10" stroke="'+stroke+'" stroke-width="2"/>';
    return glow+'<line x1="0" y1="0" x2="21" y2="0" '+base+'/><line x1="49" y1="0" x2="'+Lx+'" y2="0" '+base+'/><circle cx="35" cy="0" r="14" fill="'+fill+'" stroke="'+stroke+'" stroke-width="2.5"/>'+cr}
  if(c.type==='switch'){var lev=c.closed?'<line x1="22" y1="0" x2="48" y2="0" '+base+'/>':'<line x1="22" y1="0" x2="45" y2="-15" '+base+'/>';
    return '<line x1="0" y1="0" x2="22" y2="0" '+base+'/><line x1="48" y1="0" x2="'+Lx+'" y2="0" '+base+'/><circle cx="22" cy="0" r="3.5" fill="'+stroke+'"/><circle cx="48" cy="0" r="3.5" fill="'+stroke+'"/>'+lev}
  return ''}
function label(c){
  if(c.type==='battery')return fmt(c.v,1)+' V';
  if(hide)return (c.type==='bulb'||c.type==='resistor')?c.r+' Ω':'';
  if(c.type==='switch')return c.closed?(Math.abs(c.i)>1e-3?fmt(Math.abs(c.i))+' A':t.on):t.off;
  if(c.type==='bulb'&&c.blown)return '✗';
  return fmt(Math.abs(c.i))+' A'}

function render(){
  var s='<defs><radialGradient id="ckGlow"><stop offset="0" stop-color="#fff6c2"/><stop offset=".45" stop-color="#ffd23f" stop-opacity=".55"/><stop offset="1" stop-color="#ffd23f" stop-opacity="0"/></radialGradient></defs>';
  var hits='',hints='',x,y,k;
  for(y=0;y<ROWS;y++)for(x=0;x<COLS;x++)['h','v'].forEach(function(d){
    if(d==='h'&&x===COLS-1)return;if(d==='v'&&y===ROWS-1)return;
    var key=d+','+x+','+y,p=px([x,y]),x1=p[0],y1=p[1],x2=d==='h'?x1+S:x1,y2=d==='h'?y1:y1+S;
    if(!comps[key])hints+='<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="#2c3e66" stroke-width="2" stroke-dasharray="3 6"/>';
    hits+=d==='h'?'<rect data-key="'+key+'" x="'+(x1+8)+'" y="'+(y1-16)+'" width="'+(S-16)+'" height="32" fill="transparent"/>'
                 :'<rect data-key="'+key+'" x="'+(x1-16)+'" y="'+(y1+8)+'" width="32" height="'+(S-16)+'" fill="transparent"/>'});
  s+=hints;flows=[];var fl='',parts='';
  for(k in comps){var c=comps[k],I=c.i||0;if(Math.abs(I)<1e-3)continue;
    var e=M.ends(k),a=px(e[0]),b=px(e[1]),id='ckf_'+k.replace(/,/g,'_');
    fl+='<line id="'+id+'" x1="'+a[0]+'" y1="'+a[1]+'" x2="'+b[0]+'" y2="'+b[1]+'" stroke="#7fd8ff" stroke-width="5" stroke-linecap="round" stroke-dasharray="0 14" opacity=".9"/>';
    flows.push({id:id,dir:Math.sign(I),speed:Math.min(160,8+Math.abs(I)*60)})}
  for(k in comps){c=comps[k];e=M.ends(k);a=px(e[0]);var vert=k[0]==='v',sel=k===selected,stroke=sel?'#8fb2ff':'#e9eef8';
    parts+='<g transform="translate('+a[0]+','+a[1]+')'+(vert?' rotate(90)':'')+'">'+(sel?'<rect x="4" y="-20" width="'+(S-8)+'" height="40" rx="8" fill="#2f6fed33" stroke="#8fb2ff" stroke-dasharray="4 3"/>':'')+symbol(c,stroke)+'</g>';
    if(showVals&&c.type!=='wire'){var tx=label(c);if(tx){var lx=vert?a[0]+22:a[0]+S/2,ly=vert?a[1]+S/2+4:a[1]-22;
      parts+='<text x="'+lx+'" y="'+ly+'" fill="#c9d6f2" font-size="11" font-family="ui-monospace,monospace" text-anchor="'+(vert?'start':'middle')+'">'+tx+'</text>'}}}
  s+=fl+parts;
  for(y=0;y<ROWS;y++)for(x=0;x<COLS;x++){var q=px([x,y]);s+='<circle cx="'+q[0]+'" cy="'+q[1]+'" r="3.5" fill="#5b77b0"/>'}
  board.innerHTML=s+hits;
  flows.forEach(function(fw){fw.el=document.getElementById(fw.id)})}

function row(a,b){return '<tr><td>'+a+'</td><td>'+b+'</td></tr>'}
function panels(){
  var all=Object.keys(comps).map(function(k){return comps[k]});
  var bats=all.filter(function(c){return c.type==='battery'});
  var st=$('ckStatus'),oh=$('ckOhm');
  var short=bats.some(function(b){return Math.abs(b.iabs)>M.SHORT_I}),on=bats.some(function(b){return Math.abs(b.iabs)>1e-4});
  var blown=all.filter(function(c){return c.type==='bulb'&&c.blown}).length;
  if(!bats.length){st.className='ck-status';st.textContent=t.st_nobat}
  else if(short){st.className='ck-status bad';st.textContent=t.st_short}
  else if(on){st.className='ck-status ok';st.textContent=t.st_on}
  else{st.className='ck-status';st.textContent=t.st_open}
  if(blown)st.textContent+=' · '+f(t.st_blown,{n:blown});
  if(hide)oh.innerHTML=t.o_hidden;
  else if(bats.length===1){var b=bats[0],I=Math.abs(b.iabs),V=b.vt,R=I>1e-6?V/I:Infinity;
    oh.innerHTML=t.o_v+': <b>V = '+fmt(V)+' V</b><br>'+t.o_i+': <b>I = '+fmt(I,3)+' A</b><br>'+
      (isFinite(R)&&!short?t.o_r+': <b>R = V ÷ I = '+fmt(R,1)+' Ω</b><br>'+t.o_chk+': '+fmt(I,3)+' A × '+fmt(R,1)+' Ω = '+fmt(I*R)+' V ✓<br>'+t.o_p+': P = '+fmt(V*I)+' W'
        :short?t.o_short:t.o_open)}
  else if(bats.length>1)oh.innerHTML=f(t.o_many,{n:bats.length,i:fmt(bats.reduce(function(s,b){return s+Math.abs(b.iabs)},0),3)});
  else oh.innerHTML=t.o_empty;

  var p=$('ckProps'),c=selected&&comps[selected];
  if(!c){p.innerHTML=t.p_none;return}
  if(hide){p.innerHTML='<b>'+NAMES[c.type]+'</b><p>'+(c.type==='battery'?t.p_volt+': '+fmt(c.v,1)+' V':c.r?t.p_r+': '+c.r+' Ω':'')+'</p><p class="ck-muted">'+t.p_hid+'</p>';return}
  var rows='',ctrl='';
  if(c.type==='battery'){
    rows=row(t.p_emf,fmt(c.v,1)+' V')+row(t.p_vt,fmt(c.vt)+' V')+row(t.p_i,fmt(Math.abs(c.iabs),3)+' A')+row(t.o_p,fmt(Math.abs(c.p))+' W');
    ctrl='<label class="ck-sl">'+t.p_volt+': <b>'+fmt(c.v,1)+' V</b><input type="range" id="ckRng" min="1.5" max="12" step="1.5" value="'+c.v+'"></label><div class="ck-row"><button class="ck-b" type="button" id="ckFlip">⇄ '+t.p_flip+'</button></div>'}
  else if(c.type==='bulb'||c.type==='resistor'){var V2=Math.abs(c.dv),I2=Math.abs(c.i);
    rows=row(t.p_r,c.r+' Ω')+row(t.p_v,fmt(V2)+' V')+row(t.p_i,fmt(I2,3)+' A')+row(t.p_p,fmt(V2*I2,3)+' W')+row(t.p_ohm,fmt(V2)+' ÷ '+c.r+' = '+fmt(V2/c.r,3)+' A');
    if(c.type==='bulb'){rows+=row(t.p_bright,c.blown?t.p_burned:Math.round(M.bright(c)*100)+'%');
      if(c.blown)rows+='<tr><td colspan="2" class="ck-warn">'+f(t.p_blownmsg,{p:fmt(c.pBlow)})+'</td></tr>'}
    ctrl='<label class="ck-sl">'+t.p_r+': <b>'+c.r+' Ω</b><input type="range" id="ckRng" min="'+(c.type==='bulb'?5:1)+'" max="'+(c.type==='bulb'?50:100)+'" step="1" value="'+c.r+'"></label>'+
      (c.blown?'<div class="ck-row"><button class="ck-b p" type="button" id="ckRepair">💡 '+t.p_repair+'</button></div>':'')}
  else if(c.type==='switch'){
    rows=row(t.p_state,c.closed?t.p_onst:t.p_offst)+row(t.p_i,fmt(Math.abs(c.i),3)+' A');
    ctrl='<div class="ck-row"><button class="ck-b p" type="button" id="ckTog">'+(c.closed?t.p_turnoff:t.p_turnon)+'</button></div>'}
  else rows=row(t.p_r,'≈ 0 Ω')+row(t.p_i,fmt(Math.abs(c.i),3)+' A');
  p.innerHTML='<b>'+NAMES[c.type]+'</b><table class="ck-tb">'+rows+'</table>'+ctrl+'<div class="ck-row"><button class="ck-b bad" type="button" id="ckDel">✕ '+t.p_del+'</button></div>';
  var rng=$('ckRng');
  if(rng)rng.oninput=function(){if(c.type==='battery')c.v=+rng.value;else c.r=+rng.value;update()};
  function on2(id,fn){var el=$(id);if(el)el.onclick=fn}
  on2('ckFlip',function(){c.flip=!c.flip;update()});
  on2('ckRepair',function(){c.blown=false;update()});
  on2('ckTog',function(){c.closed=!c.closed;update()});
  on2('ckDel',function(){delete comps[selected];selected=null;update()})}

function update(skip){M.solve(comps);render();panels();if(skip)showMissions();else checkMissions()}

/* ---- missions (progress kept on this device) ---- */
function lit(c){return c.type==='bulb'&&!c.blown&&Math.abs(c.p||0)>0.05}
function near(a,b,r){return Math.abs(a-b)<=r*Math.max(Math.abs(a),Math.abs(b),1e-9)}
var mem={on:false,off:false,blown:false};
var CHECK=[
 function(C){return C.some(lit)},
 function(C){var sw=C.filter(function(c){return c.type==='switch'});if(!sw.length||!C.some(function(c){return c.type==='bulb'}))return false;
   var any=C.some(lit),open=sw.some(function(s){return !s.closed});if(any&&!open)mem.on=true;if(!any&&open&&mem.on)mem.off=true;return mem.on&&mem.off},
 function(C){var bat=C.filter(function(c){return c.type==='battery'}),b=C.filter(lit);if(bat.length!==1)return false;
   for(var i=0;i<b.length;i++)for(var j=i+1;j<b.length;j++)if(near(Math.abs(b[i].i),Math.abs(b[j].i),.01)&&Math.abs(b[i].dv)<0.95*bat[0].vt&&Math.abs(b[j].dv)<0.95*bat[0].vt)return true;return false},
 function(C){var bat=C.filter(function(c){return c.type==='battery'});if(bat.length!==1)return false;var b=C.filter(lit);if(b.length<2)return false;
   var sum=b.reduce(function(s,c){return s+Math.abs(c.i)},0);return b.every(function(c){return near(Math.abs(c.dv),bat[0].vt,.03)})&&near(sum,Math.abs(bat[0].iabs),.05)},
 function(C){return C.some(function(c){return (c.type==='resistor'||lit(c))&&Math.abs(Math.abs(c.i)-0.15)<0.006})},
 function(C){if(C.some(function(c){return c.type==='bulb'&&c.blown}))mem.blown=true;return mem.blown&&!C.some(function(c){return c.type==='bulb'&&c.blown})},
 function(C){return C.some(function(c){return c.type==='battery'&&Math.abs(c.iabs)>M.SHORT_I})}];
var KEY='ck_missions_v1',done=CHECK.map(function(){return false});
try{var sv=JSON.parse(localStorage.getItem(KEY)||'null');if(sv&&sv.length===done.length)done=sv}catch(e){}
function showMissions(){var cur=done.indexOf(false),n=done.filter(Boolean).length;
  $('ckMprog').textContent=n===done.length?t.m_all:f(t.m_prog,{n:n,m:done.length});
  $('ckMbar').style.width=(100*n/done.length)+'%';
  document.querySelectorAll('.ck-m').forEach(function(el,i){el.classList.toggle('done',!!done[i]);el.classList.toggle('cur',i===cur);el.querySelector('.ck-ck').textContent=done[i]?'✓':i+1})}
function checkMissions(){var C=Object.keys(comps).map(function(k){return comps[k]}),ch=false;
  CHECK.forEach(function(fn,i){if(!done[i]&&fn(C)){done[i]=true;ch=true;toast(f(t.m_done,{m:D.mn[i]}))}});
  if(ch)try{localStorage.setItem(KEY,JSON.stringify(done))}catch(e){}
  showMissions()}
var tt;function toast(m){var el=$('ckToast');el.textContent=m;el.classList.add('show');clearTimeout(tt);tt=setTimeout(function(){el.classList.remove('show')},2800)}
$('ckMreset').onclick=function(){done=done.map(function(){return false});mem={on:false,off:false,blown:false};try{localStorage.removeItem(KEY)}catch(e){}showMissions()};

/* ---- predict, then test ---- */
var fb=$('ckPfb');
$('ckPgo').onclick=function(){var bats=Object.keys(comps).filter(function(k){return comps[k].type==='battery'});
  if(bats.length!==1){fb.innerHTML=t.q_one;return}
  hide=true;$('ckPbox').hidden=false;fb.innerHTML=t.q_hid;update(true);$('ckPval').focus()};
$('ckPchk').onclick=function(){var k=Object.keys(comps).filter(function(k){return comps[k].type==='battery'})[0];if(!k){fb.innerHTML=t.q_one;return}var b=comps[k];
  var g=parseFloat(String($('ckPval').value).replace(',','.')),I=Math.abs(b.iabs);
  if(isNaN(g)){fb.textContent=t.q_num;return}
  var err=I>1e-6?Math.abs(g-I)/I:Math.abs(g);hide=false;$('ckPbox').hidden=true;
  fb.innerHTML=(err<=0.05?t.q_ex:err<=0.2?t.q_close:t.q_no)+' '+f(t.q_res,{g:fmt(g,3),i:fmt(I,3)})+
    (I>1e-6?'<br>'+f(t.q_rt,{v:fmt(b.vt),i:fmt(I,3),r:fmt(b.vt/I,1)})+'<br><span class="ck-muted">'+t.q_int+'</span>':'<br>'+t.q_open);
  update(true)};

/* ---- tools, board, presets ---- */
var ICON={select:'<path d="M12 2 L12 16 L15 13 L18 18 L20 17 L17 12 L21 12 Z" fill="currentColor"/>',
 wire:'<line x1="2" y1="9" x2="32" y2="9" stroke="currentColor" stroke-width="2.5"/>',
 battery:'<line x1="2" y1="9" x2="14" y2="9" stroke="currentColor" stroke-width="2"/><line x1="14" y1="5" x2="14" y2="13" stroke="currentColor" stroke-width="4"/><line x1="19" y1="2" x2="19" y2="16" stroke="currentColor" stroke-width="2"/><line x1="19" y1="9" x2="32" y2="9" stroke="currentColor" stroke-width="2"/>',
 bulb:'<line x1="2" y1="9" x2="10" y2="9" stroke="currentColor" stroke-width="2"/><circle cx="17" cy="9" r="7" fill="#ffd23f" stroke="currentColor" stroke-width="1.5"/><line x1="24" y1="9" x2="32" y2="9" stroke="currentColor" stroke-width="2"/>',
 'switch':'<line x1="2" y1="12" x2="10" y2="12" stroke="currentColor" stroke-width="2"/><line x1="10" y1="12" x2="22" y2="4" stroke="currentColor" stroke-width="2"/><line x1="24" y1="12" x2="32" y2="12" stroke="currentColor" stroke-width="2"/><circle cx="10" cy="12" r="2" fill="currentColor"/><circle cx="24" cy="12" r="2" fill="currentColor"/>',
 resistor:'<path d="M2 9 H8 L10 4 L13 14 L16 4 L19 14 L22 4 L25 14 L27 9 H32" stroke="currentColor" stroke-width="2" fill="none"/>',
 erase:'<path d="M8 15 L4 11 L13 2 L21 10 L16 15 Z" fill="none" stroke="currentColor" stroke-width="2"/><line x1="4" y1="17" x2="30" y2="17" stroke="currentColor" stroke-width="1.5"/>'};
document.querySelectorAll('.ck-tool').forEach(function(b){
  b.querySelector('.ck-ti').innerHTML='<svg viewBox="0 0 34 18" aria-hidden="true">'+ICON[b.dataset.tool]+'</svg>';
  b.onclick=function(){tool=b.dataset.tool;document.querySelectorAll('.ck-tool').forEach(function(x){x.setAttribute('aria-pressed',x.dataset.tool===tool?'true':'false')})}});
board.addEventListener('click',function(ev){var el=ev.target.closest('[data-key]');if(!el)return;
  var key=el.getAttribute('data-key'),c=comps[key];
  if(tool==='erase'){if(c){delete comps[key];if(selected===key)selected=null}}
  else if(tool==='select'){if(c){if(c.type==='switch')c.closed=!c.closed;selected=key}else selected=null}
  else{if(c&&c.type===tool){if(c.type==='switch')c.closed=!c.closed}else comps[key]=M.make(tool);selected=key}
  update()});
$('ckVals').onchange=function(e){showVals=e.target.checked;render()};
$('ckClear').onclick=function(){comps={};selected=null;update(true)};
function frame(){var c={},y;for(y=1;y<4;y++){c['v,1,'+y]=M.make('wire');c['v,5,'+y]=M.make('wire')}
  c['h,1,4']=M.make('wire');c['h,2,4']=M.make('battery');c['h,3,4']=M.make('wire');c['h,4,4']=M.make('wire');c['h,2,4'].flip=true;return c}
var PRE={
 simple:function(){var c=frame();c['h,1,1']=M.make('wire');c['h,2,1']=M.make('bulb');c['h,3,1']=M.make('wire');c['h,4,1']=M.make('switch');c['h,4,1'].closed=true;return c},
 series:function(){var c=frame();c['h,1,4']=M.make('switch');c['h,1,4'].closed=true;c['h,1,1']=M.make('wire');c['h,2,1']=M.make('bulb');c['h,3,1']=M.make('bulb');c['h,4,1']=M.make('wire');return c},
 parallel:function(){var c=frame();c['h,1,1']=M.make('wire');c['h,2,1']=M.make('wire');c['h,3,1']=M.make('bulb');c['h,4,1']=M.make('wire');
   c['h,1,2']=M.make('wire');c['h,2,2']=M.make('switch');c['h,2,2'].closed=true;c['h,3,2']=M.make('bulb');c['h,4,2']=M.make('wire');return c}};
document.querySelectorAll('[data-ckpre]').forEach(function(b){b.onclick=function(){comps=PRE[b.dataset.ckpre]();selected=null;update(true)}});

var last=performance.now(),off={};
function tick(now){var dt=Math.min(0.05,(now-last)/1000);last=now;
  flows.forEach(function(fw){if(!fw.el)return;off[fw.id]=((off[fw.id]||0)+fw.dir*fw.speed*dt)%1400;fw.el.style.strokeDashoffset=-off[fw.id]});
  requestAnimationFrame(tick)}
requestAnimationFrame(tick);
comps=PRE.simple();update(true);
window.CKSIM={comps:function(){return comps},update:update};
})();
"""

TOOLS = [("select", "sel"), ("wire", "wire"), ("battery", "bat"), ("bulb", "bulb"), ("switch", "sw"), ("resistor", "res"), ("erase", "erase")]


def body(i, lang):
    t = {k: v[i] for k, v in T.items()}
    js_keys = [k for k in t if k.split("_")[0] in ("st", "o", "p", "m", "q") or k in ("wire", "bat", "bulb", "sw", "res", "on", "off")]
    data = json.dumps({"t": {k: t[k] for k in js_keys}, "lang": lang, "mn": [t[k] for k in MISSION_KEYS]}, ensure_ascii=False, separators=(",", ":"))
    tools = "".join(f'<button type="button" class="ck-tool" data-tool="{tid}" aria-pressed="{"true" if tid == "bulb" else "false"}"><span class="ck-ti"></span>{t[k]}</button>' for tid, k in TOOLS)
    mis = "".join(f'<li class="ck-m"><span class="ck-ck">{n + 1}</span><div><b>{t[k]}</b><small>{t[k + "p"]}</small></div></li>' for n, k in enumerate(MISSION_KEYS))
    theory = "".join(f'<li>{t[f"th{n}"]}</li>' for n in range(1, 7))
    return (f'<p class="lead2">{t["lead"]}</p>'
            f'<div class="ck" id="ckTop"><noscript><p>{t["nojs"]}</p></noscript>'
            f'<div class="ck-tools" role="toolbar">{tools}</div>'
            f'<div class="ck-grid"><div class="ck-left">'
            f'<div class="ck-board"><svg id="ckBoard" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{NAME[i]}"></svg></div>'
            f'<div class="ck-row ck-pre"><button class="ck-b" type="button" data-ckpre="simple">{t["pr_simple"]}</button><button class="ck-b" type="button" data-ckpre="series">{t["pr_series"]}</button>'
            f'<button class="ck-b" type="button" data-ckpre="parallel">{t["pr_par"]}</button><button class="ck-b bad" type="button" id="ckClear">{t["clear"]}</button>'
            f'<label class="ck-chk"><input type="checkbox" id="ckVals" checked> {t["vals"]}</label></div>'
            f'<section class="ck-card ck-pred"><h3>🤔 {t["pred_h"]}</h3><p>{t["pred_p"]}</p><button class="ck-b p" type="button" id="ckPgo">▶ {t["pred_go"]}</button>'
            f'<div class="ck-row" id="ckPbox" hidden><input type="text" inputmode="decimal" id="ckPval" placeholder="0.30" aria-label="I (A)"> A <button class="ck-b p" type="button" id="ckPchk">{t["pred_chk"]}</button></div>'
            f'<p class="ck-fb" id="ckPfb" role="status" aria-live="polite"></p></section>'
            f'</div><div class="ck-right">'
            f'<section class="ck-card ck-read"><h3>⚡ {t["read_h"]}</h3><p class="ck-status" id="ckStatus" role="status" aria-live="polite"></p><div class="ck-ohm" id="ckOhm"></div></section>'
            f'<section class="ck-card ck-part"><h3>🔎 {t["part_h"]}</h3><div id="ckProps"></div></section>'
            f'<section class="ck-card ck-mis"><h3>🎯 {t["mis_h"]}</h3><p class="ck-muted" id="ckMprog"></p><div class="ck-mbar"><i id="ckMbar"></i></div>'
            f'<ol class="ck-ms">{mis}</ol><button class="ck-b" type="button" id="ckMreset">↺ {t["mis_reset"]}</button></section>'
            f'</div></div>'
            f'<section class="ck-card ck-theory"><h3>📖 {t["th_h"]}</h3><ul>{theory}</ul><p class="ck-muted">ℹ️ {t["note"]}</p></section>'
            f'<div class="ck-toast" id="ckToast" role="status" aria-live="polite"></div></div>'
            f'<script>var CKD={data};</script><script>{MODEL}</script><script>{APP}</script>')
