# Space corner (space/): what is in the sky over Kegeyli tonight, NASA's picture of the day, the ISS live,
# a star map, coming sky events and our students' own observations. 4 languages, prefix spc-.
# Sky maths (MODEL) runs in the browser, no server: Sun and Moon low-precision formulas, planets from JPL's
# "Approximate positions of the planets" (1800–2050), tested against astropy in portal/tests/unit/space_test.js.
# Hub (space/) with sub-pages in PAGES. ISS passes: SGP4 from files/vendor/satellite.min.js (satellite.js 5.0.0, MIT) on
# orbit elements from CelesTrak (fallback api.wheretheiss.at, then the copy fetched at build time).
# Outside services (all free, no account): api.nasa.gov (picture of the day, APOD_KEY below), api.wheretheiss.at (ISS map),
# celestrak.org (orbit), virtualsky.lco.global (star map).
import json
import spacearal as ARAL
import spacecareers as CAREERS
import spaceweight as WEIGHT
import spacemoon as MOONCAL
import spaceconst as CONST
import sys as _sys

SUB = "space/"
L = lambda a, b, c, d: (a, b, c, d)
# Free key from https://api.nasa.gov (form: name + e-mail, key arrives at once). "DEMO_KEY" works but has a small limit.
APOD_KEY = "DEMO_KEY"
NAME = L("Kosmos", "Space corner", "Kosmos", "Космос")
DESC = L("Búgin túnde Kegeyli aspanında ne bar: Ay, planetalar, Xalıqaralıq kosmos stanciyası qay jerde, NASA-nıń kúnlik súwreti hám aspan waqıyaları.",
         "What's in the sky over Kegeyli tonight: the Moon, the planets, where the International Space Station is now, NASA's picture of the day and coming sky events.",
         "Bugun kechasi Kegeyli osmonida nima bor: Oy, sayyoralar, Xalqaro kosmik stansiya hozir qayerda, NASA kunlik surati va osmon hodisalari.",
         "Что сегодня ночью на небе над Кегейли: Луна, планеты, где сейчас МКС, снимок дня от NASA и ближайшие небесные события.")
# Students' own sky photos and drawings, newest first: (date, name, class, text kaa/en/uz/ru, photo in photos/space/ or "")
OBS = [
]
T = {
 "kick": L("Kegeyli aspanı", "The sky over Kegeyli", "Kegeyli osmoni", "Небо над Кегейли"),
 "h": L("Kosmos múyeshi", "Space corner", "Kosmos burchagi", "Уголок космоса"),
 "p": L("Búgin keshte aspanǵa qarasań ne kóresiń? Ay, planetalar, kosmos stanciyası hám juldızlar — hámmesi Kegeyliniń ornı ushın esaplanǵan.",
        "Look up tonight — what will you see? The Moon, planets, the space station and the stars, all worked out for Kegeyli.",
        "Bugun kechqurun osmonga qarasang nima ko‘rasan? Oy, sayyoralar, kosmik stansiya va yulduzlar — hammasi Kegeyli uchun hisoblangan.",
        "Посмотри вечером на небо — что ты увидишь? Луна, планеты, космическая станция и звёзды — всё рассчитано для Кегейли."),
 "sky_h": L("Kegeyli aspanında", "Over Kegeyli", "Kegeyli osmonida", "Над Кегейли"),
 "today": L("Búgin", "Today", "Bugun", "Сегодня"),
 "tom": L("Erteń", "Tomorrow", "Ertaga", "Завтра"),
 "date": L("Kún", "Date", "Sana", "Дата"),
 "times": L("Waqıtlar Tashkent waqtı boyınsha (UTC+5).", "Times are Tashkent time (UTC+5).", "Vaqtlar Toshkent vaqti bo‘yicha (UTC+5).", "Время ташкентское (UTC+5)."),
 "apod_h": L("NASA: kúnniń kosmos súwreti", "NASA: space picture of the day", "NASA: kunning kosmik surati", "NASA: космический снимок дня"),
 "apod_load": L("Júklenip atır…", "Loading…", "Yuklanmoqda…", "Загрузка…"),
 "iss_h": L("Xalıqaralıq kosmos stanciyası házir qay jerde?", "Where is the International Space Station now?", "Xalqaro kosmik stansiya hozir qayerda?", "Где сейчас МКС?"),
 "iss_p": L("Stanciya Jerdi 90 minutta bir ret aylanadı. Qızıl sızıq — ol ótken jol, noqatlı sızıq — keyingi 1,5 saat. Kók noqat — Kegeyli.",
            "The station goes round the Earth once every 90 minutes. The red line is where it has been, the dotted line is the next 1.5 hours. The blue dot is Kegeyli.",
            "Stansiya Yerni 90 daqiqada bir marta aylanib chiqadi. Qizil chiziq — u o‘tgan yo‘l, nuqtali chiziq — keyingi 1,5 soat. Ko‘k nuqta — Kegeyli.",
            "Станция облетает Землю за 90 минут. Красная линия — где она уже пролетела, пунктир — следующие 1,5 часа. Синяя точка — Кегейли."),
 "iss_spot": L("Stanciyanı óz kóziń menen kóriw: NASA «Spot the Station»", "See it with your own eyes: NASA “Spot the Station”", "Stansiyani o‘z ko‘zing bilan ko‘rish: NASA «Spot the Station»", "Увидеть станцию своими глазами: NASA «Spot the Station»"),
 "star_h": L("Juldız kartası", "Star map", "Yulduz xaritasi", "Карта звёздного неба"),
 "star_p": L("Kegeyli ústindegi aspan dál házir: juldız toparları, planetalar hám olardıń atları. Barmaǵıń menen aylandır.",
             "The sky above Kegeyli right now: constellations, planets and their names. Drag it round with your finger.",
             "Kegeyli ustidagi osmon aynan hozir: yulduz turkumlari, sayyoralar va ularning nomlari. Barmog‘ing bilan aylantir.",
             "Небо над Кегейли прямо сейчас: созвездия, планеты и их названия. Крути пальцем."),
 "star_btn": L("Juldız kartasın ashıw", "Open the star map", "Yulduz xaritasini ochish", "Открыть карту неба"),
 "star_alt": L("Telefonda qıyın bolsa:", "If it is slow on your phone:", "Telefonda qiyin bo‘lsa:", "Если на телефоне тормозит:"),
 "ev_h": L("Aldaǵı aspan waqıyaları", "Coming sky events", "Yaqin osmon hodisalari", "Ближайшие небесные события"),
 "ev_p": L("Keyingi 4 ay: tolıq hám jańa ay, jıl máwsimleri, juldız jawınları.", "The next 4 months: full and new moons, seasons and meteor showers.",
           "Keyingi 4 oy: to‘lin va yangi oy, yil fasllari, yulduz yomg‘irlari.", "Следующие 4 месяца: полнолуния и новолуния, смена сезонов, звездопады."),
 "obs_h": L("Oqıwshılarımızdıń baqlawları", "Our students' observations", "O‘quvchilarimizning kuzatuvlari", "Наблюдения наших учеников"),
 "obs_empty": L("Bul jer házirshe bos — birinshi bolıp sen tolıtır! Ay, juldızlar yamasa kosmos stanciyasınıń súwretin túsir yamasa sızıp al, atıńdı hám klasıńdı jazıp mektep másláhátshisine jiber. Eń jaqsıları usı jerge shıǵadı.",
                  "Nothing here yet — be the first! Take a photo or make a drawing of the Moon, the stars or the space station, write your name and class and send it to the school counsellor. The best ones go up here.",
                  "Bu yer hozircha bo‘sh — birinchi bo‘lib sen to‘ldir! Oy, yulduzlar yoki kosmik stansiyaning suratini ol yoki chizib ol, ismingni va sinfingni yozib maktab maslahatchisiga yubor. Eng yaxshilari shu yerga chiqadi.",
                  "Здесь пока пусто — будь первым! Сфотографируй или нарисуй Луну, звёзды или космическую станцию, подпиши имя и класс и отправь школьному консультанту. Лучшие работы появятся здесь."),
 "obs_tip": L("Másláhát: telefondı bir orınǵa qoyıp, 3 sekundlıq taymer menen túsir — súwret anıq shıǵadı.",
              "Tip: rest the phone on something steady and use the 3-second timer — the photo comes out sharp.",
              "Maslahat: telefonni bir joyga qo‘yib, 3 soniyalik taymer bilan ol — surat aniq chiqadi.",
              "Совет: поставь телефон на опору и снимай с таймером 3 секунды — снимок получится чётким."),
 "learn_h": L("Kóbirek úyren", "Learn more", "Ko‘proq o‘rgan", "Узнай больше"),
 "lab": L("Mektep STEM laboratoriyası — fizika simulyatorları", "The school STEM lab — physics simulators", "Maktab STEM laboratoriyasi — fizika simulyatorlari", "Школьная STEM-лаборатория — симуляторы по физике"),
 "games": L("Kosmos viktorinası — 60 sekundlıq oyın", "Space quiz — a 60-second game", "Kosmos viktorinasi — 60 soniyalik o‘yin", "Космическая викторина — игра на 60 секунд"),
 "nojs": L("Bul bet JavaScript penen isleydi.", "This page needs JavaScript.", "Bu sahifa JavaScript bilan ishlaydi.", "Для этой страницы нужен JavaScript."),
}
# labels the browser script needs
J = {
 "moon": L("Ay", "Moon", "Oy", "Луна"),
 "sun": L("Quyash", "Sun", "Quyosh", "Солнце"),
 "lit": L("Jaqtılanǵan", "Lit", "Yoritilgan", "Освещено"),
 "age": L("Jası", "Age", "Yoshi", "Возраст"),
 "days": L("kún", "days", "kun", "дн."),
 "rise": L("Shıǵadı", "Rises", "Chiqadi", "Восход"),
 "set": L("Batadı", "Sets", "Botadi", "Заход"),
 "daylen": L("Kún uzınlıǵı", "Daylight", "Kun uzunligi", "Долгота дня"),
 "h": L("saat", "h", "soat", "ч"),
 "min": L("min", "min", "daq", "мин"),
 "dark": L("Tolıq qarańǵı aspan", "Fully dark sky", "To‘liq qorong‘i osmon", "Полная темнота"),
 "dark_good": L("Ay jaqtısı az — juldızlardı baqlawǵa jaqsı keshe.", "Little moonlight — a good night for stars.", "Oy yorug‘i kam — yulduzlarni kuzatish uchun yaxshi kecha.", "Луна почти не мешает — хорошая ночь для звёзд."),
 "dark_mid": L("Ay jaqtısı bar — jarqın juldızlar hám planetalar jaqsı kórinedi.", "Some moonlight — bright stars and planets still show well.", "Oy yorug‘i bor — yorqin yulduzlar va sayyoralar yaxshi ko‘rinadi.", "Луна светит — но яркие звёзды и планеты видны хорошо."),
 "dark_bad": L("Ay jarqın — Aydıń ózin baqla: kraterler anıq kórinedi!", "Bright Moon — look at the Moon itself: the craters show well!", "Oy yorqin — Oyning o‘zini kuzat: kraterlar aniq ko‘rinadi!", "Луна яркая — понаблюдай саму Луну: кратеры хорошо видны!"),
 "planets": L("Planetalar", "Planets", "Sayyoralar", "Планеты"),
 "eve": L("keshte", "evening", "kechqurun", "вечером"),
 "mor": L("tańda", "before dawn", "tongda", "перед рассветом"),
 "near_sun": L("Quyashqa jaqın — kórinbeydi", "Too close to the Sun", "Quyoshga yaqin — ko‘rinmaydi", "Слишком близко к Солнцу"),
 "not_vis": L("Búgin kórinbeydi", "Not visible tonight", "Bugun ko‘rinmaydi", "Сегодня не видна"),
 "pl_tip": L("Baǵıt hám biyiklik (°) Quyash batqannan 1 saat keyin hám shıqpastan 1 saat aldın ushın. Planeta jıltıramaydı — juldızdan usılay ayırıwǵa boladı.",
             "Direction and height (°) 1 hour after sunset and 1 hour before sunrise. Planets don't twinkle — that's how to tell them from stars.",
             "Yo‘nalish va balandlik (°) Quyosh botgandan 1 soat keyin va chiqishidan 1 soat oldin uchun. Sayyora miltillamaydi — yulduzdan shunday ajratish mumkin.",
             "Направление и высота (°) через час после заката и за час до восхода. Планеты не мерцают — так их можно отличить от звёзд."),
 "ev_full": L("Ay tún boyı aspanda.", "The Moon is up all night.", "Oy tun bo‘yi osmonda.", "Луна видна всю ночь."),
 "ev_new": L("Aysız qarańǵı túnler — juldızlarǵa eń jaqsı waqıt.", "Dark moonless nights — the best time for stars.", "Oysiz qorong‘i tunlar — yulduzlar uchun eng yaxshi vaqt.", "Тёмные безлунные ночи — лучшее время для звёзд."),
 "met_p": L("Qarańǵı jerde saatına {n} meteorǵa shekem.", "Up to about {n} meteors an hour from a dark place.", "Qorong‘i joyda soatiga {n} tagacha meteor.", "До {n} метеоров в час вдали от огней."),
 "night": L("túni", "night", "tuni", "ночь"),
 "apod_more": L("Túsindirme", "Explanation", "Tushuntirish", "Пояснение"),
 "apod_en": L("Túsindirme NASA-dan inglis tilinde.", "", "Tushuntirish NASA’dan ingliz tilida.", "Пояснение от NASA на английском."),
 "apod_video": L("Búgin súwret ornına video", "Today it's a video", "Bugun surat o‘rniga video", "Сегодня вместо снимка видео"),
 "apod_err": L("Súwret házir júklenbedi. Bul jerden kór:", "The picture didn't load right now. See it here:", "Surat hozir yuklanmadi. Bu yerdan ko‘r:", "Снимок сейчас не загрузился. Смотрите здесь:"),
 "iss_pos": L("Ornı", "Position", "Joylashuvi", "Координаты"),
 "iss_alt": L("Biyikligi", "Height", "Balandligi", "Высота"),
 "iss_spd": L("Tezligi", "Speed", "Tezligi", "Скорость"),
 "iss_dist": L("Kegeyliden", "From Kegeyli", "Kegeylidan", "От Кегейли"),
 "iss_near": L("Stanciya házir biziń gorizont ústinde!", "The station is above our horizon right now!", "Stansiya hozir bizning ufqimiz ustida!", "Станция сейчас над нашим горизонтом!"),
 "iss_sun": L("Stanciya Quyash nurında.", "The station is in sunlight.", "Stansiya Quyosh nurida.", "Станция освещена Солнцем."),
 "iss_shadow": L("Stanciya Jerdiń sayasında.", "The station is in Earth's shadow.", "Stansiya Yer soyasida.", "Станция в тени Земли."),
 "iss_err": L("Stanciya maǵlıwmatı házir kelmedi — birazdan qayta urınıp kóremiz.", "Station data isn't coming through right now — we'll keep trying.", "Stansiya ma’lumoti hozir kelmadi — birozdan keyin yana urinib ko‘ramiz.", "Данные станции сейчас недоступны — пробуем ещё."),
 "N": L("A", "N", "Sh", "с.ш."), "S": L("Q", "S", "J", "ю.ш."), "E": L("Sh", "E", "Shq", "в.д."), "W": L("B", "W", "G‘", "з.д."),
 "star_h": L("Juldız kartası", "Star map", "Yulduz xaritasi", "Карта звёздного неба"),
}
PH = {
 "new": L("Jańa ay", "New moon", "Yangi oy", "Новолуние"),
 "wxc": L("Ósip baratırǵan oraq ay", "Waxing crescent", "O‘sayotgan o‘roq oy", "Растущий серп"),
 "fq": L("Birinshi sherek", "First quarter", "Birinchi chorak", "Первая четверть"),
 "wxg": L("Ósip baratırǵan ay", "Waxing gibbous", "O‘sayotgan oy", "Растущая луна"),
 "full": L("Tolıq ay", "Full moon", "To‘lin oy", "Полнолуние"),
 "wng": L("Kemip baratırǵan ay", "Waning gibbous", "Kamayayotgan oy", "Убывающая луна"),
 "lq": L("Aqırǵı sherek", "Last quarter", "Oxirgi chorak", "Последняя четверть"),
 "wnc": L("Kemip baratırǵan oraq ay", "Waning crescent", "Kamayayotgan o‘roq oy", "Убывающий серп"),
}
PL = {
 "mercury": L("Merkuriy", "Mercury", "Merkuriy", "Меркурий"), "venus": L("Venera", "Venus", "Venera", "Венера"),
 "mars": L("Mars", "Mars", "Mars", "Марс"), "jupiter": L("Yupiter", "Jupiter", "Yupiter", "Юпитер"), "saturn": L("Saturn", "Saturn", "Saturn", "Сатурн"),
}

# Space corner sub-pages: (address, icon, colour, name, card text)
PAGES = [
 ("space/iss/", "🛰️", "#b91c1c", L("Kosmos stanciyasın kóriw", "See the space station", "Kosmik stansiyani ko‘rish", "Увидеть МКС"),
  L("Stanciya Kegeyli ústinen qashan ótedi hám qay tárepke qaraw kerek. Házir qay jerde ekeni — kartada.", "When the station flies over Kegeyli and where to look. Where it is right now — on the map.",
    "Stansiya Kegeyli ustidan qachon o‘tadi va qaysi tomonga qarash kerak. Hozir qayerdaligi — xaritada.", "Когда станция пролетит над Кегейли и куда смотреть. Где она сейчас — на карте.")),
 ("space/aral/", "🌊", "#0369a1", L("Aral kosmostan", "The Aral Sea from space", "Orol kosmosdan", "Арал из космоса"),
  L("NASA súwretleri: Aral 1989-jıldan búginge shekem. Jıllardı salıstır, waqıt-lapstı kór, jıldı tap.", "NASA pictures of the Aral Sea from 1989 to today. Compare years, watch the time-lapse, guess the year.",
    "NASA suratlari: Orol 1989-yildan bugungacha. Yillarni solishtir, taymlapsni ko‘r, yilni top.", "Снимки NASA: Арал с 1989 года до сегодня. Сравнивай годы, смотри таймлапс, угадывай год.")),
 ("space/careers/", "👩‍🚀", "#9333ea", L("Kosmos kásipleri", "Careers in space", "Kosmos kasblari", "Космические профессии"),
  L("Qaysı kosmos kásibi saǵan say? Test, 7 kásip hám Ózbekstandaǵı baǵdarlar ótiw balları menen.", "Which space career fits you? A quiz, 7 careers and the programmes in Uzbekistan with pass scores.",
    "Qaysi kosmos kasbi senga mos? Test, 7 kasb va O‘zbekistondagi yo‘nalishlar o‘tish ballari bilan.", "Какая космическая профессия тебе подходит? Тест, 7 профессий и направления в Узбекистане с баллами.")),
 ("space/weight/", "⚖️", "#be185d", L("Basqa planetalarda salmaǵıń", "Your weight on other worlds", "Boshqa sayyoralarda vazning", "Твой вес на других планетах"),
  L("Ayda, Marsta, Yupiterde qansha salmaqta hám neshe jasta bolar ediń? Sekiriw biyikligi de bar.", "What would you weigh, and how old would you be, on the Moon, Mars or Jupiter? With jump heights too.",
    "Oyda, Marsda, Yupiterda qancha vaznda va necha yoshda bo‘larding? Sakrash balandligi ham bor.", "Сколько бы ты весил и сколько тебе было бы лет на Луне, Марсе, Юпитере? И как высоко прыгнул бы.")),
 ("space/moon/", "🌕", "#a16207", L("Ay kalendarı", "Moon calendar", "Oy kalendari", "Лунный календарь"),
  L("Hár keshe Ay qanday bolatuǵını, tolıq hám jańa ay waqıtları, juldızlarǵa qarańǵı túnler.", "The Moon for every night of the month, full and new Moon times, and dark nights for stargazing.",
    "Har kecha Oy qanday bo‘lishi, to‘lin va yangi oy vaqtlari, yulduzlar uchun qorong‘i tunlar.", "Луна на каждую ночь месяца, время полнолуний и новолуний, тёмные ночи для звёзд.")),
 ("space/constellations/", "🌌", "#1d4ed8", L("Aydıń juldız toparı", "Constellation of the month", "Oyning yulduz turkumi", "Созвездие месяца"),
  L("Hár ay bir juldız toparı: onı qalay tabıw, búgin qay jerge qaraw hám atınıń ápsanası. Viktorina da bar.", "One constellation each month: how to find it, where to look tonight and the story of its name. With a quiz.",
    "Har oy bitta yulduz turkumi: uni qanday topish, bugun qayerga qarash va nomining afsonasi. Viktorina ham bor.", "Каждый месяц одно созвездие: как найти, куда смотреть сегодня и история имени. С викториной.")),
 ("space/tonight/", "🌙", "#4338ca", L("Búgingi aspan", "Tonight's sky", "Bugungi osmon", "Небо сегодня"),
  L("Ay, Quyash, planetalar hám qarańǵı aspan waqtı — kez kelgen kún ushın.", "The Moon, the Sun, the planets and when it gets dark — for any date.",
    "Oy, Quyosh, sayyoralar va qorong‘i osmon vaqti — istalgan kun uchun.", "Луна, Солнце, планеты и когда стемнеет — на любую дату.")),
 ("space/picture/", "📸", "#0e7490", L("NASA súwreti", "NASA picture of the day", "NASA kunlik surati", "Снимок дня NASA"),
  L("Hár kúni kosmostan jańa súwret hám onıń túsindirmesi.", "A new space picture every day, with its story.", "Har kuni kosmosdan yangi surat va uning tushuntirishi.", "Каждый день новый снимок космоса и его история.")),
 ("space/star-map/", "✨", "#7c3aed", L("Juldız kartası", "Star map", "Yulduz xaritasi", "Карта неба"),
  L("Kegeyli ústindegi aspan dál házir: juldız toparları hám planetalar.", "The sky above Kegeyli right now: constellations and planets.", "Kegeyli ustidagi osmon aynan hozir: yulduz turkumlari va sayyoralar.", "Небо над Кегейли прямо сейчас: созвездия и планеты.")),
 ("space/events/", "📅", "#c2410c", L("Aspan kalendarı", "Sky calendar", "Osmon kalendari", "Небесный календарь"),
  L("Bir jıl ishindegi tolıq aylar, juldız jawınları, máwsimler hám kosmos kúnleri.", "A year of full moons, meteor showers, seasons and space days.", "Bir yil ichidagi to‘lin oylar, yulduz yomg‘irlari, fasllar va kosmos kunlari.", "Год полнолуний, звездопадов, сезонов и космических дат.")),
]
SUBS = [p[0] for p in PAGES]
PNAME = {p[0]: p[3] for p in PAGES}
PDESC = {p[0]: L(*(f"{p[3][k]}. {p[4][k]}" for k in range(4))) for p in PAGES}
# special days for the sky calendar: name, month, day, icon, text
SDAYS = [
 (L("Kosmonavtika kúni", "Cosmonautics Day", "Kosmonavtika kuni", "День космонавтики"), 4, 12, "🚀",
  L("1961-jılı 12-aprelde Yuriy Gagarin kosmosqa ushqan birinshi adam boldı.", "On 12 April 1961 Yuri Gagarin became the first person in space.", "1961-yil 12-aprelda Yuriy Gagarin kosmosga uchgan birinchi inson bo‘ldi.", "12 апреля 1961 года Юрий Гагарин стал первым человеком в космосе.")),
 (L("Aydaǵı birinshi qádem", "First step on the Moon", "Oydagi birinchi qadam", "Первый шаг на Луне"), 7, 20, "👨‍🚀",
  L("1969-jılı «Apollon-11»: Nil Armstrong Ayǵa qádem qoydı.", "1969, Apollo 11: Neil Armstrong stepped onto the Moon.", "1969-yil, «Apollon-11»: Nil Armstrong Oyga qadam qo‘ydi.", "1969 год, «Аполлон-11»: Нил Армстронг ступил на Луну.")),
 (L("Dúnyalıq kosmos háptesi", "World Space Week", "Butunjahon kosmos haftaligi", "Всемирная неделя космоса"), 10, 4, "🛰️",
  L("1957-jılı 4-oktyabrde birinshi joldas — «Sputnik-1» ushırıldı.", "On 4 October 1957 the first satellite, Sputnik 1, was launched.", "1957-yil 4-oktabrda birinchi sun’iy yo‘ldosh — «Sputnik-1» uchirildi.", "4 октября 1957 года запущен первый спутник — «Спутник-1».")),
]
MONF = L(["Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun", "Iyul", "Avgust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"],
         ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
         ["Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun", "Iyul", "Avgust", "Sentabr", "Oktabr", "Noyabr", "Dekabr"],
         ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"])
DIR4 = L(["A", "Sh", "Q", "B"], ["N", "E", "S", "W"], ["Sh", "Shq", "J", "G‘"], ["С", "В", "Ю", "З"])
J2 = {
 "open": L("Ashıw", "Open", "Ochish", "Открыть"),
 "today": L("Búgin", "Today", "Bugun", "Сегодня"), "tomorrow": L("Erteń", "Tomorrow", "Ertaga", "Завтра"),
 "loading": L("Júklenip atır…", "Loading…", "Yuklanmoqda…", "Загрузка…"),
 "tonight": L("Búgin keshte", "This evening", "Bugun kechqurun", "Сегодня вечером"),
 "next_ev": L("Keyingi waqıya", "Next sky event", "Keyingi hodisa", "Ближайшее событие"),
 "iss_next": L("Stanciyanı keyingi kóriw", "Next time you can see the ISS", "Stansiyani keyingi ko‘rish", "Следующий раз увидеть МКС"),
 "iss_g": L("Stanciya Kegeyli ústinde", "ISS over Kegeyli", "Stansiya Kegeyli ustida", "МКС над Кегейли"),
 "iss_sel": L("Tańlanǵan ótiw", "Selected pass", "Tanlangan o‘tish", "Выбранный пролёт"),
 "iss_back": L("Eń jaqınına qaytıw", "Back to the next one", "Eng yaqiniga qaytish", "К ближайшему"),
 "iss_none_s": L("10 kúnde kórinbeydi", "Not visible in the next 10 days", "10 kunda ko‘rinmaydi", "10 дней не видна"),
 "iss_open": L("Ótiw waqıtların kóriw", "See the pass times", "O‘tish vaqtlarini ko‘rish", "Смотреть время пролётов"),
 "iss_none": L("Keyingi 10 kúnde stanciya biziń aspanda kórinbeydi", "The station won't be visible from Kegeyli in the next 10 days", "Keyingi 10 kunda stansiya bizning osmonda ko‘rinmaydi", "Ближайшие 10 дней станцию из Кегейли не увидеть"),
 "iss_none_p": L("Bul waqıtta ol bizdiń ústimizden kúndiz yamasa Jerdiń sayasında ótedi. Bunday dáwirler ádette 1–2 hápte dawam etedi — keyinirek qayta kiriń.",
                 "Right now it passes over us in daylight or in Earth's shadow. These spells usually last 1–2 weeks — come back a little later.",
                 "Hozir u ustimizdan kunduzi yoki Yer soyasida o‘tadi. Bunday davrlar odatda 1–2 hafta davom etadi — keyinroq qayta kiring.",
                 "Сейчас она пролетает над нами днём или в тени Земли. Такие периоды обычно длятся 1–2 недели — загляните чуть позже."),
 "st_appear": L("Payda boladı", "Appears", "Paydo bo‘ladi", "Появится"),
 "st_high": L("Eń biyik", "Highest", "Eng baland", "Выше всего"),
 "st_gone": L("Joǵaladı", "Disappears", "Yo‘qoladi", "Исчезнет"),
 "mag1": L("Ańsat kórinedi", "Easy to see", "Oson ko‘rinadi", "Хорошо видна"),
 "mag2": L("Jarqın — eń jarqın juldızlardan da jarıq", "Bright — brighter than the brightest stars", "Yorqin — eng yorqin yulduzlardan ham yorug‘", "Яркая — ярче самых ярких звёзд"),
 "mag3": L("Júdá jarqın — Yupiterden de jarıq!", "Very bright — brighter than Jupiter!", "Juda yorqin — Yupiterdan ham yorug‘!", "Очень яркая — ярче Юпитера!"),
 "overhead": L("Tóbemizden ótedi", "Goes almost overhead", "Tepamizdan o‘tadi", "Пройдёт почти над головой"),
 "add_cal": L("Kalendarǵa qosıw", "Add to calendar", "Kalendarga qo‘shish", "В календарь"),
 "share_txt": L("Xalıqaralıq kosmos stanciyası Kegeyli ústinen ótedi: {d}, {a} tárepten {b} tárepke. Aspanǵa qarań!",
                "The International Space Station flies over Kegeyli: {d}, from the {a} to the {b}. Look up!",
                "Xalqaro kosmik stansiya Kegeyli ustidan o‘tadi: {d}, {a} tomondan {b} tomonga. Osmonga qarang!",
                "МКС пролетит над Кегейли: {d}, с направления {a} на {b}. Посмотрите на небо!"),
 "ics_title": L("Kosmos stanciyası Kegeyli ústinde", "Space station over Kegeyli", "Kosmik stansiya Kegeyli ustida", "МКС над Кегейли"),
 "ics_desc": L("{a} tárepten shıǵadı, eń biyik: {m}, {b} tárepte joǵaladı.", "Appears in the {a}, highest {m}, disappears in the {b}.", "{a} tomondan chiqadi, eng baland: {m}, {b} tomonda yo‘qoladi.", "Появится: {a}, выше всего: {m}, исчезнет: {b}."),
 "look_now": L("Házir aspanǵa qara!", "Look up now!", "Hozir osmonga qara!", "Смотри на небо сейчас!"),
 "in_t": L("{x} qaldı", "in {x}", "{x} qoldi", "через {x}"),
 "dshort": L("kún", "d", "kun", "д"), "sec": L("sek", "s", "son", "с"),
 "b_vis": L("Kórinedi", "Visible", "Ko‘rinadi", "Видна"), "b_day": L("Kúndiz", "Daylight", "Kunduzi", "Днём"), "b_shadow": L("Sayada", "In shadow", "Soyada", "В тени"),
 "max_h": L("biyikligi", "height", "balandligi", "высота"),
 "n_vis": L("10 kúnde {n} kóriw múmkinshiligi", "{n} chances to see it in 10 days", "10 kunda {n} ta ko‘rish imkoniyati", "{n} возможностей увидеть за 10 дней"),
 "dome_aria": L("Aspanda stanciyanıń jolı", "The station's path across the sky", "Osmonda stansiyaning yo‘li", "Путь станции по небу"),
 "dome_tip": L("Telefondı basıń ústinde tut, «A» (arqa) arqaǵa qarasın. Sarı sızıq — kórinetuǵın bólegi, ortası — tóbeń.",
               "Hold the phone above your head with “N” towards north. The yellow line is the part you can see; the centre is straight overhead.",
               "Telefonni boshing ustida tut, «Sh» (shimol) shimolga qarasin. Sariq chiziq — ko‘rinadigan qismi, o‘rtasi — tepang.",
               "Держи телефон над головой, «С» — на север. Жёлтая линия — видимая часть пути, центр — прямо над головой."),
 "tle_note": L("Orbita maǵlıwmatı {h} saat burın jańalanǵan (CelesTrak). Stanciya geyde dvigatelin iske túsiredi — waqıt bir minutqa ózgeriwi múmkin, kúni qayta tekser.",
               "Orbit data updated {h} hours ago (CelesTrak). The station sometimes fires its engines, so times can move by a minute — check again on the day.",
               "Orbita ma’lumoti {h} soat oldin yangilangan (CelesTrak). Stansiya ba’zan dvigatelini ishga tushiradi — vaqt bir daqiqaga o‘zgarishi mumkin, kuni yana tekshir.",
               "Данные орбиты обновлены {h} ч назад (CelesTrak). Станция иногда включает двигатели, время может сдвинуться на минуту — проверь в тот же день."),
 "tle_err": L("Orbita maǵlıwmatı házir júklenbedi. NASA saytınan kóriń:", "The orbit data didn't load right now. Try NASA's site:", "Orbita ma’lumoti hozir yuklanmadi. NASA saytidan ko‘ring:", "Данные орбиты сейчас не загрузились. Смотрите на сайте NASA:"),
}
J.update(J2)
PCOL = {"mercury": "#a8a29e", "venus": "#fde68a", "mars": "#f87171", "jupiter": "#fdba74", "saturn": "#facc15"}
SE = {
 "spring": (L("Báhárgi kún-tún teńligi", "Spring equinox", "Bahorgi kun-tun tengligi", "Весеннее равноденствие"),
            L("Kún menen tún teńlesedi, báhár baslanadı. Nawrız!", "Day and night are equal; spring begins. Navruz!", "Kun va tun tenglashadi, bahor boshlanadi. Navro‘z!", "День равен ночи, начинается весна. Навруз!")),
 "summer": (L("Jazǵı kún ayıralıwı", "Summer solstice", "Yozgi quyosh turishi", "Летнее солнцестояние"),
            L("Jıldıń eń uzın kúni.", "The longest day of the year.", "Yilning eng uzun kuni.", "Самый длинный день в году.")),
 "autumn": (L("Gúzgi kún-tún teńligi", "Autumn equinox", "Kuzgi kun-tun tengligi", "Осеннее равноденствие"),
            L("Kún menen tún teńlesedi, gúz baslanadı.", "Day and night are equal; autumn begins.", "Kun va tun tenglashadi, kuz boshlanadi.", "День равен ночи, начинается осень.")),
 "winter": (L("Qısqı kún ayıralıwı", "Winter solstice", "Qishki quyosh turishi", "Зимнее солнцестояние"),
            L("Jıldıń eń qısqa kúni — bunnan keyin kún uzaya baslaydı.", "The shortest day of the year — from now on the days get longer.", "Yilning eng qisqa kuni — shundan keyin kun uzaya boshlaydi.", "Самый короткий день — дальше дни становятся длиннее.")),
}
SIC = {"spring": "🌸", "summer": "☀️", "autumn": "🍂", "winter": "❄️"}
Q = {"good": L("Ay kesent bermeydi — jaqsı keshe!", "No moonlight in the way — a good night!", "Oy xalaqit bermaydi — yaxshi kecha!", "Луна не мешает — хорошая ночь!"),
     "fair": L("Ay biraz kesent beredi.", "The Moon gets in the way a little.", "Oy biroz xalaqit beradi.", "Луна немного мешает."),
     "poor": L("Jarqın Ay kóp meteordı jasıradı.", "A bright Moon hides most meteors.", "Yorqin Oy ko‘p meteorni yashiradi.", "Яркая Луна скроет многие метеоры.")}
# meteor showers: name, month and day the peak night starts, meteors an hour seen from a dark place (realistic, below the official ZHR)
MET = [
 (L("Kvadrantidler", "Quadrantids", "Kvadrantidlar", "Квадрантиды"), 1, 3, 60),
 (L("Liridler", "Lyrids", "Liridlar", "Лириды"), 4, 22, 15),
 (L("Eta-Akvaridler", "Eta Aquariids", "Eta-Akvaridlar", "Эта-Аквариды"), 5, 5, 10),
 (L("Perseidler", "Perseids", "Perseidlar", "Персеиды"), 8, 12, 80),
 (L("Orionidler", "Orionids", "Orionidlar", "Ориониды"), 10, 21, 15),
 (L("Leonidler", "Leonids", "Leonidlar", "Леониды"), 11, 17, 10),
 (L("Geminidler", "Geminids", "Geminidlar", "Геминиды"), 12, 13, 100),
]
MON = L(["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"],
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"],
        ["янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"])
WD = L(["Ekshembi", "Dúyshembi", "Siyshembi", "Sárshembi", "Piyshembi", "Juma", "Shembi"],
       ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
       ["Yakshanba", "Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba"],
       ["Вс", "Пн", "Вт", "Ср", "Чт", "Пт", "Сб"])
DIR = L(["arqa", "arqa-shıǵıs", "shıǵıs", "qubla-shıǵıs", "qubla", "qubla-batıs", "batıs", "arqa-batıs"],
        ["N", "NE", "E", "SE", "S", "SW", "W", "NW"],
        ["shimol", "shimoli-sharq", "sharq", "janubi-sharq", "janub", "janubi-g‘arb", "g‘arb", "shimoli-g‘arb"],
        ["север", "северо-восток", "восток", "юго-восток", "юг", "юго-запад", "запад", "северо-запад"])
LINKS = [
 ("https://spaceplace.nasa.gov/", "🚀", "NASA Space Place", L("Kosmos haqqında oyınlar hám tájiriybeler (inglis tilinde)", "Space games and activities for students", "Kosmos haqida o‘yinlar va tajribalar (ingliz tilida)", "Игры и опыты о космосе (на английском)")),
 ("https://eyes.nasa.gov/apps/solar-system/", "🪐", "NASA Eyes on the Solar System", L("Quyash sistemasın 3D-de aylanıp shıq", "Fly round the Solar System in 3D", "Quyosh tizimini 3D’da aylanib chiq", "Облети Солнечную систему в 3D")),
 ("https://stellarium-web.org/", "✨", "Stellarium Web", L("Tolıq juldız kartası (sazlawlardan Kegeylini tańla)", "A full planetarium in the browser (choose Kegeyli as your place)", "To‘liq yulduz xaritasi (sozlamalardan Kegeylini tanla)", "Полный планетарий в браузере (выберите место: Кегейли)")),
 ("https://spotthestation.nasa.gov/", "🛰️", "Spot the Station", L("Stanciya Kegeyli ústinen qashan ótetuǵının bil", "Find out when the station passes over us", "Stansiya Kegeyli ustidan qachon o‘tishini bil", "Узнай, когда станция пролетит над нами")),
]

LAND = "M120 170 120 171 118 171 116 171 114 171 114 170 116 170 118 170 119 170 120 170ZM21 169 19 170 18 169 17 169 16 169 17 168 19 168 20 169 21 169ZM135 168 136 168 137 169 137 170 135 170 133 171 132 171 130 171 127 171 126 171 126 170 128 170 129 170 130 169 131 168 132 168 133 168 135 168ZM59 164 60 164 61 163 61 164 60 164 58 164 57 164 58 163 59 164ZM54 163 56 164 55 164 54 164 53 163 54 163ZM81 162 82 162 83 162 84 163 83 162 82 162 81 162 79 163 78 162 80 162 81 162ZM112 161 111 162 110 162 109 163 108 162 107 162 106 162 105 162 106 161 107 161 108 161 108 160 109 159 110 159 111 160 111 161 112 161ZM0 175 0 175 1 174 3 174 4 174 6 175 7 174 10 174 11 174 13 175 16 175 18 175 22 175 25 175 29 175 31 176 34 175 37 175 33 175 30 174 29 174 26 174 27 173 27 172 25 172 25 171 23 171 26 171 28 171 29 171 31 171 33 171 34 170 33 170 32 170 30 169 28 169 27 169 25 169 24 169 23 168 22 168 22 167 23 167 25 167 26 167 27 167 29 167 30 167 31 167 32 167 34 166 34 165 35 165 36 166 37 165 38 165 40 165 41 165 42 165 44 165 45 164 46 164 48 164 49 164 50 164 52 164 53 164 55 165 56 164 57 164 59 165 60 164 61 164 63 164 64 164 65 164 66 164 67 164 68 165 69 164 70 165 71 165 72 165 74 165 75 165 77 165 78 165 79 165 80 165 79 165 79 164 77 164 77 163 76 163 77 163 78 163 80 163 81 163 82 163 82 164 84 164 85 163 86 163 88 163 89 163 90 163 91 163 92 163 93 163 94 163 95 163 96 164 97 164 99 164 99 163 100 163 101 164 102 163 103 164 104 164 105 164 106 164 107 163 108 163 110 163 111 163 112 163 113 162 112 161 112 160 111 160 112 159 113 158 112 158 112 157 113 157 114 156 115 156 116 155 117 155 118 155 119 154 120 154 121 154 121 153 122 153 123 154 122 154 121 154 120 154 119 154 119 155 118 155 117 155 117 156 118 156 117 156 116 157 115 157 114 158 115 158 115 159 116 159 117 159 117 160 118 160 118 161 119 162 119 163 119 164 118 164 117 165 116 165 114 166 113 166 112 166 110 166 109 167 108 167 106 167 104 167 103 167 105 167 106 168 105 168 104 168 102 168 102 169 103 170 105 170 107 170 109 171 110 171 112 171 114 171 117 172 118 172 120 172 121 173 122 173 123 173 125 173 126 172 128 172 130 172 133 172 135 172 137 172 138 172 139 171 142 171 144 171 146 171 148 171 150 171 151 170 150 170 150 169 148 169 146 169 144 169 144 168 145 168 146 168 148 168 149 167 150 167 151 167 152 166 154 166 155 166 156 166 158 166 159 166 160 166 161 165 162 165 163 165 164 164 165 164 164 164 164 163 165 163 166 163 167 163 168 162 169 162 170 161 171 161 171 162 173 162 173 161 174 161 176 161 177 161 178 161 179 161 180 162 181 161 182 161 183 161 184 161 185 161 186 160 187 160 188 160 190 160 191 161 192 161 192 160 193 160 195 160 196 160 197 160 198 160 199 160 200 160 201 160 202 160 203 161 204 161 205 160 206 160 207 160 208 160 209 160 210 160 211 160 212 160 213 159 214 159 215 159 216 159 217 159 218 160 219 160 220 160 220 159 221 159 222 159 223 158 224 158 225 158 226 158 227 158 228 157 229 157 230 157 231 157 232 156 233 156 234 156 235 156 236 156 237 156 237 157 238 157 239 157 240 157 241 158 242 158 243 158 244 157 245 158 246 158 247 158 248 158 249 158 250 159 250 160 249 160 248 160 248 161 249 161 248 161 248 162 249 162 250 162 251 162 252 162 252 161 253 161 253 160 254 160 256 160 257 160 258 159 259 158 260 158 261 158 262 157 263 157 264 157 265 157 266 157 267 157 268 156 269 157 270 157 271 157 272 157 273 157 274 157 275 157 276 157 277 157 278 157 279 157 280 157 281 157 282 156 283 156 284 156 285 156 286 157 287 157 288 157 289 157 290 157 291 156 292 156 293 156 294 156 295 156 296 157 297 157 299 157 300 157 301 157 302 157 303 156 304 157 305 157 306 157 307 157 308 157 309 157 310 157 311 156 312 156 313 156 314 156 315 156 315 155 316 156 317 157 319 157 320 157 321 157 322 157 323 157 324 157 325 157 326 157 326 158 327 158 328 158 329 158 330 159 331 159 333 159 334 159 335 159 336 159 337 159 338 159 339 160 340 160 341 160 342 161 343 161 344 161 345 161 346 161 347 161 348 161 349 161 351 161 351 162 350 163 349 164 348 164 347 164 346 164 346 165 345 165 344 165 344 166 343 167 344 167 344 168 345 168 347 168 347 169 345 169 344 169 342 169 341 170 340 171 341 171 342 172 344 172 345 173 347 173 349 173 349 174 352 174 353 174 356 174 358 174ZM112 144 114 144 115 145 114 145 113 145 112 146 111 145 110 145 109 145 108 144 107 144 105 143 106 143 108 144 109 144 110 143 111 143 112 143 112 144ZM121 141 122 142 121 142 120 142 119 142 120 141 121 142 121 141ZM250 140 249 140 249 139 250 139 251 139 250 140ZM325 131 326 131 327 131 328 131 328 132 328 133 327 134 326 134 325 133 325 132 325 131ZM353 131 354 131 354 132 353 133 353 134 352 134 351 134 351 135 351 136 350 136 349 137 348 137 348 136 347 136 347 135 348 134 349 134 350 134 351 133 352 132 352 131 353 130 353 131ZM355 126 355 127 356 127 356 128 357 128 358 128 359 128 358 129 357 129 357 130 357 131 356 131 355 132 355 131 355 130 354 130 354 129 355 129 355 128 355 127 354 127 354 126 353 125 353 124 354 125 355 126ZM347 112 346 112 345 112 345 111 344 110 345 110 345 111 346 111 347 112ZM358 107 359 108 358 108 357 108 358 107 358 108 358 107ZM0 106 0 107 0 107ZM348 106 348 107 347 106 348 106ZM230 104 230 105 230 106 230 105 230 106 230 107 229 107 229 108 229 109 229 110 228 112 228 114 227 115 226 115 225 116 225 115 224 115 224 114 223 113 223 112 223 111 224 111 224 110 224 109 224 108 224 107 224 106 225 106 226 106 227 105 228 105 228 104 229 103 229 102 230 102 230 103 230 104ZM324 104 324 105 325 104 325 105 325 106 326 107 326 108 326 109 327 109 328 110 329 110 329 111 330 112 330 113 331 112 331 113 332 114 333 115 333 116 333 117 334 118 334 119 333 119 333 120 333 121 333 122 332 123 331 124 331 125 330 126 330 127 329 128 328 128 327 128 327 129 326 129 325 129 325 128 324 128 324 129 323 129 322 128 321 128 320 127 320 126 319 126 318 126 318 125 318 124 318 125 317 125 318 124 318 123 317 124 316 124 316 125 315 124 315 123 314 123 313 122 312 122 311 121 310 122 308 122 307 122 306 122 305 123 304 123 304 124 303 124 302 124 301 124 300 124 299 125 299 124 299 125 298 125 297 125 296 124 295 124 296 123 296 122 295 121 295 120 295 119 294 118 294 117 293 117 293 116 294 117 293 116 294 116 294 115 293 114 294 114 294 113 294 112 294 113 295 112 295 111 296 111 297 111 298 110 299 110 300 110 301 110 301 109 302 109 302 108 302 107 303 106 303 107 304 107 304 106 305 105 306 105 306 104 307 104 308 104 308 105 309 105 310 105 309 104 310 104 310 103 311 103 311 102 312 102 313 102 312 101 313 101 314 102 315 102 316 102 317 102 317 103 316 103 316 104 315 105 316 106 317 106 318 106 318 107 319 107 320 108 321 107 321 106 322 105 322 104 322 103 322 102 322 101 323 101 323 102 324 103 324 104ZM342 100 342 101 341 100 342 100ZM301 100 300 100 299 100 300 99 300 100 301 100ZM341 100 340 100 340 99 341 100ZM342 100 341 99 341 98 341 99 342 100ZM304 100 303 100 304 100 304 99 305 99 306 98 307 98 307 99 306 99 305 99 304 100ZM298 98 299 98 299 99 298 99 297 99 297 98 298 98ZM303 98 303 99 301 99 300 99 300 98 301 98 301 99 302 98 303 98ZM340 98 340 99 339 98 338 97 339 98 340 98ZM338 97 337 97 336 97 337 97 338 97ZM289 97 291 97 291 96 293 97 293 98 294 98 296 98 295 99 293 98 292 98 291 98 289 98 288 98 286 97 285 97 286 96 287 96 288 96 289 97ZM315 96 314 97 314 96 314 95 315 96ZM336 97 335 97 335 96 335 95 335 96 336 96 336 97ZM332 95 331 96 330 96 329 96 328 96 328 95 329 96 330 96 330 95 330 96 331 95 332 95 332 94 332 95ZM307 93 307 94 306 94 306 93 307 93ZM310 93 311 94 310 93 309 93 308 93 309 93 310 93ZM333 94 333 95 333 94 332 94 332 93 331 93 331 92 331 93 332 93 333 94ZM314 91 314 93 315 93 316 92 317 92 318 92 319 92 320 92 321 93 323 93 325 94 326 95 328 96 328 97 327 97 328 98 329 99 329 100 330 100 331 100 331 101 330 101 330 100 329 100 328 100 327 99 326 98 325 98 324 98 323 98 323 99 322 99 321 99 320 98 319 98 318 98 319 97 318 96 318 95 316 95 315 94 314 94 313 94 313 93 312 93 313 92 314 92 312 92 311 91 312 91 312 90 314 91ZM305 89 304 90 303 90 301 90 300 90 300 91 301 91 303 91 302 92 302 93 302 94 303 95 303 96 302 95 303 94 302 95 301 95 302 94 301 94 301 93 300 93 300 94 300 96 299 95 300 94 299 93 299 92 299 91 300 90 300 89 301 89 302 89 303 89 304 89 305 88 305 89ZM309 89 309 90 308 90 308 91 308 90 307 89 308 88 309 88 309 89ZM286 96 285 96 284 95 283 94 282 94 281 93 281 92 280 91 279 90 279 89 279 88 278 88 277 87 276 86 275 85 276 85 277 85 278 86 279 86 280 87 281 88 282 88 282 89 283 89 284 90 283 91 284 91 285 92 286 92 286 93 286 94 286 96ZM298 88 299 89 298 89 297 90 298 91 297 91 297 92 296 94 295 94 294 93 293 93 292 93 291 93 290 93 290 92 290 91 289 90 289 89 290 88 291 88 291 87 292 87 293 87 294 86 294 85 295 85 296 84 297 83 298 84 299 85 298 85 299 86 298 86 297 87 298 88ZM306 82 307 83 306 84 306 83 305 83 306 84 305 84 304 84 304 83 304 82 303 83 302 83 302 82 303 82 303 81 304 82 305 81 305 80 306 81 306 82ZM261 84 260 84 260 83 260 82 260 80 261 81 262 82 262 84 261 84ZM119 80 118 80 118 79 119 79 119 80ZM304 80 303 81 302 80 303 80 303 79 303 80 304 79 304 80ZM299 81 297 82 298 81 298 80 299 80 300 79 299 80 299 81ZM302 78 303 78 303 79 302 80 302 79 302 78ZM306 78 306 79 305 79 305 80 305 79 304 79 305 79 305 78 304 77 305 77 306 78ZM302 77 301 78 301 77 300 77 301 77 302 77ZM301 71 302 72 303 73 302 74 302 75 302 76 303 76 304 76 304 77 303 77 303 76 303 77 302 76 301 76 301 75 301 76 300 75 300 74 300 72 301 71ZM114 72 113 72 113 71 114 71 114 72ZM103 72 102 72 102 71 102 72 103 72 104 72 103 72ZM107 70 108 70 109 70 110 70 110 71 111 71 112 71 111 72 110 72 109 72 108 72 107 72 106 72 106 71 107 71 107 72 108 71 107 71 107 70ZM290 71 289 72 289 71 289 70 290 70 291 70 291 71 290 71ZM24 71 24 70 25 70 25 71 24 71ZM100 67 101 68 102 67 102 68 103 68 103 69 104 69 105 69 106 70 105 70 104 70 102 70 103 70 103 69 102 69 101 68 100 68 99 68 98 68 98 67 97 67 97 68 96 68 95 68 96 68 96 67 97 67 98 67 99 67 100 67ZM301 67 301 68 300 67 300 66 301 65 302 65 302 66 301 67ZM102 63 101 64 101 63 102 63ZM103 63 103 64 103 63 102 63 103 63ZM315 56 314 57 314 56 313 57 312 57 313 56 314 56 315 56ZM215 54 214 55 213 55 212 55 213 55 214 55 215 54ZM204 54 204 55 205 55 206 55 205 55 204 55 204 54ZM196 52 195 53 194 53 192 52 193 52 194 52 195 52 196 52ZM189 49 190 49 190 51 189 51 188 51 188 50 188 49 189 49ZM321 53 321 54 320 55 319 55 317 55 316 57 315 56 315 55 313 56 312 56 311 56 312 57 311 59 310 59 310 58 310 57 309 57 310 56 311 56 312 55 313 55 315 54 316 54 317 53 319 52 320 51 320 49 321 49 322 50 322 51 321 52 321 53ZM190 48 189 49 189 48 189 47 190 48ZM324 46 325 46 326 47 324 47 323 48 322 47 321 48 320 48 320 47 321 47 322 45 322 44 323 45 324 46ZM116 43 117 44 118 44 117 44 116 44 116 43ZM118 41 116 41 115 40 116 40 117 40 118 41ZM56 41 56 42 54 41 53 40 52 40 52 39 53 39 53 40 54 40 55 40 55 41 56 41ZM124 39 123 40 124 40 125 40 124 40 125 41 126 40 127 41 126 41 127 41 127 42 127 43 126 43 126 42 125 43 124 43 125 43 124 42 123 42 121 42 121 41 122 41 123 39 124 38 125 38 124 39ZM47 36 48 36 48 37 49 38 48 38 48 37 47 37 47 36ZM324 39 325 41 323 41 323 42 324 43 324 44 323 43 322 44 322 43 322 42 322 41 322 40 322 39 322 38 322 37 323 36 322 36 323 36 323 37 323 38 324 39ZM173 38 171 38 170 38 171 37 170 36 172 35 173 35 174 35 174 36 174 37 173 38ZM193 34 192 35 191 35 191 34 192 34 193 34ZM27 33 26 33 25 33 26 32 27 32 28 32 27 33ZM177 31 176 32 177 32 178 32 178 33 177 34 178 34 179 35 180 36 180 37 182 37 182 38 181 38 181 39 179 39 178 40 177 39 176 40 175 40 174 40 176 39 177 39 175 38 176 38 175 37 177 37 177 36 176 35 175 35 175 34 174 35 174 34 174 33 174 32 175 31 176 31 177 31ZM98 27 97 28 96 28 97 27 98 27ZM8 26 9 26 10 26 10 27 11 27 10 27 9 27 8 27 8 26ZM95 24 95 25 96 25 97 25 98 26 99 26 100 26 99 27 97 26 96 26 94 27 94 26 93 26 94 26 94 25 94 24 95 24ZM165 24 166 25 165 26 162 26 161 27 160 26 157 26 158 26 156 25 158 25 156 24 158 24 159 24 161 24 162 24 164 23 165 24ZM104 23 103 23 103 22 104 22 105 22 105 23 104 23ZM0 21 0 21 2 22 5 23 6 24 5 23 8 23 10 24 9 24 7 25 7 26 6 26 5 25 4 25 3 24 2 25 1 24 0 24 1 25 0 25ZM360 25 359 25 357 25 358 26 359 27 359 28 357 27 355 28 354 28 352 29 351 30 350 30 349 29 346 30 345 30 344 30 343 31 342 32 343 32 343 34 342 34 342 35 340 36 340 37 339 37 338 38 337 39 336 38 336 37 335 35 336 33 337 33 337 32 338 32 340 31 342 30 344 29 344 27 343 28 340 29 339 28 337 29 334 30 335 31 333 31 331 31 331 30 330 30 329 31 325 31 322 31 319 33 315 35 317 35 317 36 318 36 319 36 320 36 321 37 321 38 321 39 321 40 320 42 319 43 318 44 317 45 316 46 315 47 314 47 313 47 312 47 311 47 311 48 310 48 310 49 309 49 309 50 308 50 308 51 307 51 308 51 309 53 309 54 309 55 308 55 307 56 306 56 306 55 307 54 306 53 307 53 306 52 305 52 305 51 305 50 304 50 303 50 302 51 301 51 302 51 301 50 302 50 302 49 301 49 300 50 299 51 298 51 298 52 299 52 299 53 300 53 301 52 302 53 303 53 301 53 301 54 300 54 299 55 300 56 301 57 301 58 302 58 302 59 301 59 302 60 302 61 302 62 301 62 300 63 300 64 299 65 297 66 296 67 295 67 294 68 294 67 293 68 292 68 291 69 290 70 290 69 289 68 288 68 287 69 286 70 286 71 286 72 287 73 288 74 289 75 289 77 289 78 288 79 287 80 286 80 285 81 285 80 284 80 283 79 283 78 282 77 281 77 280 77 280 78 279 79 279 80 279 81 280 81 280 82 280 83 281 83 282 83 282 84 283 84 283 85 283 86 283 87 284 87 284 88 284 89 283 88 281 87 281 86 281 85 280 85 280 84 280 83 279 82 278 82 278 81 279 80 278 79 279 79 278 78 279 77 278 76 278 75 278 74 277 73 277 74 275 74 274 74 275 73 274 72 274 71 274 70 273 70 272 69 272 68 271 67 270 67 271 68 270 68 269 68 268 68 267 69 266 70 265 71 264 72 263 72 262 73 262 74 261 74 260 74 260 75 260 76 260 77 260 78 260 80 259 80 259 81 258 81 258 82 257 81 256 80 256 79 255 78 255 77 255 76 254 75 254 74 253 72 253 71 253 70 253 69 251 69 250 69 249 68 250 68 249 67 248 66 247 66 247 65 246 65 245 65 243 65 241 65 240 65 239 64 237 64 237 63 236 63 235 64 233 63 232 62 231 61 230 60 229 60 228 60 228 61 229 62 229 63 230 63 230 64 231 65 231 64 232 64 232 65 231 65 232 66 233 66 234 66 235 65 236 64 236 65 237 66 238 66 239 66 239 67 240 67 240 68 239 68 239 69 238 70 238 71 237 71 237 72 236 72 235 72 235 73 234 73 233 73 232 74 231 75 230 75 229 76 228 76 227 76 227 77 226 77 225 77 224 77 223 77 223 76 223 75 223 74 223 73 222 73 222 72 221 71 220 70 219 69 219 68 219 67 218 66 217 66 217 65 217 64 216 63 215 62 215 61 215 60 215 61 214 62 213 62 212 60 213 61 213 62 214 64 215 65 216 66 215 66 216 67 217 68 217 69 217 70 217 71 218 72 219 73 219 74 220 75 221 76 222 76 222 77 223 77 223 78 223 79 224 79 224 80 225 80 226 79 227 79 228 79 229 79 230 78 231 78 231 79 231 80 231 81 230 82 229 83 229 85 228 86 227 87 226 88 224 89 223 90 222 91 222 92 221 92 220 93 220 94 219 95 219 96 219 97 219 98 220 99 220 100 220 101 220 102 221 103 221 104 221 105 220 105 220 106 219 107 217 108 216 109 215 110 215 111 215 112 216 112 216 113 215 114 216 114 215 114 214 115 213 115 213 116 213 117 212 118 212 119 211 119 211 120 210 121 209 122 208 123 207 123 206 124 205 124 204 124 203 124 202 124 201 124 200 125 199 124 198 124 198 123 198 122 198 121 197 120 196 119 196 118 195 117 195 116 195 115 194 114 194 113 194 112 193 111 193 110 193 109 192 108 192 107 192 106 192 105 192 104 193 104 193 103 193 102 194 102 194 101 193 100 193 99 193 98 193 97 192 96 192 95 191 94 190 93 189 92 189 91 189 90 189 89 190 88 190 87 189 86 188 86 189 85 187 86 186 86 185 85 185 84 184 84 183 84 182 84 181 84 179 85 178 85 177 85 176 85 175 85 174 85 173 85 172 86 171 85 170 84 169 84 169 83 168 83 167 82 167 81 166 81 166 80 165 80 165 79 164 79 164 78 163 78 163 77 163 76 162 75 163 75 163 74 164 74 163 73 164 73 164 72 164 71 164 70 163 69 163 68 164 67 164 66 165 66 165 65 165 64 166 64 166 63 167 62 168 62 169 61 170 61 170 60 170 59 171 58 171 57 172 56 173 56 174 55 174 54 175 54 175 55 176 55 177 55 178 55 179 54 180 54 181 54 181 53 183 53 185 53 186 53 187 53 188 53 190 53 191 53 191 54 191 55 190 56 191 56 191 57 193 57 194 57 195 58 196 59 197 59 198 59 199 60 200 59 200 58 201 57 202 57 203 57 203 58 204 58 205 58 206 58 207 59 208 59 209 59 210 59 211 58 212 59 213 59 214 59 215 58 214 58 215 58 215 57 215 56 216 55 216 54 216 53 215 53 214 54 213 54 212 53 211 53 210 54 209 53 208 53 207 52 206 52 207 51 206 51 207 50 209 50 209 49 211 49 212 48 214 48 215 48 217 49 218 49 220 49 222 48 221 47 220 47 219 46 218 45 217 45 218 44 218 43 219 43 218 43 217 43 216 43 215 44 216 45 217 45 216 45 215 45 214 46 213 45 214 45 212 45 213 44 214 44 213 44 212 44 212 43 211 43 210 44 210 45 209 45 209 46 208 47 208 48 209 49 208 49 207 49 206 50 206 49 205 49 204 49 204 50 203 50 203 51 204 51 204 52 203 52 203 53 203 54 202 54 202 53 201 52 201 51 200 51 200 50 199 50 199 49 200 48 199 48 198 48 198 47 197 47 196 46 195 46 195 45 194 45 194 44 193 44 192 45 193 46 194 46 194 47 195 48 196 48 197 49 198 49 198 50 197 50 196 50 197 51 196 52 196 51 196 50 195 50 195 49 194 49 193 49 192 48 191 48 191 47 190 46 189 46 188 46 187 46 187 47 185 47 183 47 183 48 182 49 181 49 180 50 180 51 180 52 179 52 179 53 178 53 177 53 176 53 175 54 174 54 173 53 172 53 171 53 171 52 170 51 171 51 171 50 171 49 171 48 171 47 172 46 173 46 175 46 176 47 178 47 179 46 179 44 178 43 177 42 176 42 175 41 177 41 178 41 178 40 179 41 181 40 182 39 183 39 184 38 185 37 186 36 187 37 187 36 188 36 189 36 189 35 188 34 188 33 189 33 190 33 191 32 191 33 190 33 191 34 190 34 190 35 191 36 192 36 193 36 194 36 195 36 196 35 198 35 199 35 199 36 200 36 200 35 201 35 201 34 201 33 202 33 203 32 203 33 204 33 204 32 203 31 205 31 206 30 207 31 208 31 209 30 208 29 206 30 204 30 203 30 202 30 201 29 202 28 201 27 202 27 202 26 205 25 205 24 204 24 202 24 201 25 201 26 200 26 198 27 197 29 198 29 199 30 198 31 197 31 196 33 196 34 195 34 194 35 193 35 193 34 192 33 191 31 190 31 188 32 187 32 186 31 185 30 185 28 186 27 189 27 191 26 192 24 195 22 196 21 199 20 201 20 203 20 205 19 206 19 208 19 211 20 210 20 211 20 212 20 214 21 217 21 220 22 221 23 220 24 218 24 214 23 213 23 215 24 215 26 216 26 217 26 217 25 220 25 222 24 223 24 224 24 225 23 224 23 224 22 223 21 226 22 227 22 226 22 226 23 228 23 228 22 230 22 234 21 233 22 235 22 237 22 239 21 240 22 241 21 240 20 241 20 244 20 245 21 249 22 249 21 248 21 247 21 247 20 247 19 249 18 249 17 250 17 253 17 253 18 252 19 253 20 253 21 254 22 253 22 251 24 252 24 253 23 254 23 255 22 254 22 255 21 254 21 254 20 254 19 253 19 255 18 255 17 256 18 255 19 256 19 256 18 258 18 260 18 261 18 261 17 261 16 262 16 265 16 267 16 266 16 267 15 268 15 270 14 273 14 276 14 277 14 279 14 281 14 281 13 282 13 284 12 286 13 285 13 287 13 287 14 288 13 291 13 293 14 294 14 294 15 293 15 290 16 289 16 291 16 292 16 293 16 294 17 294 16 296 16 299 16 299 17 303 17 303 16 305 16 307 16 309 17 309 18 308 18 310 19 311 19 312 18 314 19 316 18 317 19 318 18 320 19 319 18 320 17 330 18 333 19 337 19 339 19 340 20 341 21 342 20 344 20 346 21 348 20 350 21 351 21 350 20 354 20 356 20 359 21ZM229 49 230 49 230 50 229 51 229 52 230 53 231 53 232 53 234 53 234 52 234 51 233 51 233 50 233 49 234 49 235 49 234 48 233 48 233 49 233 48 232 48 233 48 233 47 231 47 231 46 230 46 230 45 231 45 232 45 233 45 233 44 233 43 232 43 231 43 230 43 229 44 228 44 227 45 228 46 227 47 229 48 229 49ZM84 21 82 21 80 21 81 20 82 20 83 20 84 21ZM0 18 1 18 2 19 1 19 0 19 0 18ZM89 21 89 22 91 21 92 21 92 22 93 23 94 22 94 21 94 20 96 20 97 20 99 21 98 22 99 22 99 23 97 24 95 24 94 23 94 24 93 25 92 26 90 26 89 26 89 27 88 27 87 28 86 29 85 30 85 31 87 31 87 32 88 33 89 33 91 33 92 34 93 34 94 34 95 35 97 35 98 35 98 36 98 37 99 38 100 39 101 38 101 37 101 36 100 35 102 35 103 34 103 33 103 32 101 31 103 30 102 29 102 28 103 27 104 28 105 28 106 28 107 28 108 28 109 29 110 29 110 30 111 31 112 31 112 32 114 31 115 30 116 31 117 32 119 33 118 34 120 34 120 35 122 35 123 35 123 36 124 36 124 37 124 38 123 39 121 39 120 40 118 40 116 40 115 40 114 40 113 40 111 41 110 42 109 43 110 43 111 42 113 41 115 41 116 41 115 42 115 43 116 44 117 44 118 44 119 43 120 44 119 45 117 45 116 46 115 46 114 46 116 45 114 45 113 45 112 46 111 46 110 46 109 47 109 48 110 48 109 49 108 49 107 49 106 49 108 49 107 49 106 49 106 50 105 51 104 51 105 51 105 52 104 53 104 52 104 51 103 51 104 52 103 52 104 52 104 53 104 54 104 55 103 55 102 56 101 56 101 57 100 57 99 58 99 59 99 60 99 61 99 62 100 63 100 64 100 65 99 65 99 64 98 64 98 63 97 63 97 62 97 61 96 60 95 60 94 60 92 60 91 60 90 60 91 60 91 61 90 61 89 61 88 60 87 60 86 60 85 61 84 61 83 62 83 63 83 64 82 65 82 66 82 67 82 68 83 69 83 70 84 71 85 71 86 72 87 71 88 71 89 71 89 70 90 69 91 69 92 69 93 68 93 69 93 70 92 70 93 71 92 71 92 72 92 71 92 72 92 73 91 74 92 74 93 74 94 74 95 74 96 74 96 75 97 75 97 76 96 76 96 77 97 77 97 78 96 78 96 79 97 80 98 81 99 81 100 81 100 80 101 80 101 81 102 81 103 81 104 81 104 80 105 79 106 79 107 79 107 78 108 78 109 78 108 79 108 80 108 81 109 81 109 80 109 79 110 79 110 78 110 79 111 79 112 79 113 79 114 79 114 80 115 80 116 80 116 79 117 79 118 79 117 80 118 80 119 81 120 81 120 82 121 82 122 83 122 84 123 84 124 84 125 84 126 84 127 85 128 85 128 86 129 86 129 88 130 88 130 89 129 90 130 90 131 90 131 91 132 91 133 91 135 92 136 92 135 93 137 92 139 93 140 93 141 94 143 95 144 95 145 95 145 97 145 99 144 100 143 101 142 102 142 103 141 103 141 104 141 106 141 107 141 108 140 108 140 110 139 111 139 112 138 112 138 113 137 113 135 113 135 114 134 114 132 115 132 116 131 117 132 117 131 118 131 119 130 119 129 121 128 122 127 123 127 124 126 124 125 125 124 125 123 124 122 124 123 125 123 126 123 127 122 128 121 129 119 129 118 129 118 130 118 131 117 131 116 131 115 131 115 132 116 132 117 133 116 133 115 133 115 135 114 135 113 135 113 136 112 136 113 137 114 137 114 138 113 139 112 140 111 140 111 141 111 142 112 142 111 142 110 143 109 143 109 144 107 144 106 143 105 142 105 141 105 140 104 139 105 138 106 137 104 137 105 136 106 134 107 134 107 132 106 133 106 132 106 130 107 129 106 128 106 127 107 127 107 126 108 124 109 122 108 121 109 120 109 119 109 118 109 116 110 114 110 111 110 110 110 108 109 108 109 107 107 106 105 105 104 105 104 104 103 102 102 100 101 98 100 97 99 97 99 96 99 95 99 94 100 93 100 92 100 93 99 92 99 91 100 90 100 89 101 89 101 88 102 87 103 86 103 85 102 84 103 84 103 83 102 83 102 82 101 81 100 81 100 82 100 83 99 83 99 82 98 82 97 82 96 82 96 81 95 80 94 80 94 79 93 78 92 77 93 77 92 77 91 77 90 76 89 76 88 76 88 75 87 74 86 74 85 74 84 74 83 74 82 74 81 73 80 73 79 73 78 72 77 72 76 71 75 71 75 70 74 70 75 69 74 69 75 69 74 68 74 67 73 66 72 65 71 64 70 63 69 62 68 62 68 61 67 60 67 59 66 58 65 58 65 59 65 60 66 60 66 61 67 61 67 62 68 62 68 63 69 64 69 65 69 66 70 66 71 67 70 67 69 66 68 66 68 65 68 64 67 64 67 63 66 63 65 62 66 62 66 61 65 61 64 60 64 59 63 58 63 57 62 56 61 56 60 56 59 55 58 54 57 52 56 51 56 50 56 49 56 48 55 47 56 46 56 44 56 43 56 42 55 42 57 42 57 43 58 43 57 42 57 41 55 40 54 40 53 39 52 38 51 37 51 36 49 36 49 35 48 35 48 34 46 33 46 32 45 32 43 32 42 31 40 30 39 30 37 30 36 30 34 30 33 29 32 29 32 30 31 30 30 30 29 31 28 31 28 30 29 29 30 29 29 29 28 29 27 30 26 31 27 31 26 32 25 32 24 33 23 33 22 34 20 34 19 35 18 35 17 35 15 36 15 35 16 35 17 35 18 34 19 34 20 34 21 33 22 33 22 32 23 31 22 31 21 31 21 32 20 31 19 31 18 31 18 30 17 30 16 30 15 30 15 29 14 29 14 28 15 27 16 27 17 27 18 26 18 27 19 26 18 26 19 25 18 25 17 26 16 25 15 26 14 25 13 25 12 24 13 24 16 23 16 24 18 24 18 23 16 23 16 22 15 22 13 22 14 21 16 21 17 21 17 20 18 20 19 20 21 19 22 19 23 19 25 19 26 19 28 19 29 20 30 19 32 20 34 20 35 20 36 20 38 20 39 20 41 21 42 21 43 21 44 21 46 20 47 20 49 20 50 20 51 20 52 20 53 20 54 21 56 20 56 21 57 20 59 20 60 21 62 21 64 21 65 21 66 22 65 22 67 22 69 22 70 22 71 23 72 22 71 22 72 21 73 21 74 21 75 21 76 22 77 22 79 22 80 22 82 22 81 22 82 21 84 22 84 23 85 22 86 21 85 20 84 20 84 19 85 18 86 18 87 19 88 20 89 21ZM66 17 65 17 68 17 69 18 70 17 71 17 72 18 72 17 73 17 75 17 75 18 76 19 77 20 79 20 77 20 78 21 76 21 74 21 73 21 71 21 68 21 67 21 66 21 65 21 64 21 63 20 65 20 66 20 68 20 66 19 64 19 62 19 64 19 62 19 61 18 62 17 65 17 66 17ZM75 17 73 17 73 16 75 16 75 17ZM104 17 103 17 102 17 101 17 100 17 99 17 99 16 100 16 102 16 104 17ZM93 17 94 17 95 17 98 16 99 17 99 18 101 18 102 17 104 18 106 18 106 19 108 18 109 19 111 19 112 20 113 21 111 21 114 22 115 22 117 23 118 23 118 24 116 25 115 25 113 24 112 24 113 25 114 25 115 26 115 27 114 27 111 26 113 27 114 28 111 28 109 27 108 27 108 26 107 26 105 25 105 26 102 26 101 25 102 25 104 25 106 25 106 24 107 23 107 22 105 21 103 21 104 21 103 20 102 20 101 20 99 20 95 20 93 20 91 20 90 19 92 19 90 19 90 18 91 17 92 16 94 16 93 17ZM80 16 81 16 83 16 83 17 82 17 83 17 83 18 82 19 81 19 80 18 78 17 80 17 78 17 80 16ZM324 17 322 17 320 17 321 16 322 16 323 17 324 17ZM87 17 86 18 85 18 84 17 85 16 88 16 89 16 88 17 87 17ZM60 19 57 19 56 19 54 18 55 17 56 16 55 16 58 16 60 16 62 16 63 16 64 17 63 17 61 17 60 18 60 19ZM331 15 330 15 328 15 326 15 328 15 331 15ZM86 15 84 15 83 15 84 15 85 14 86 15ZM325 14 324 15 321 15 319 15 317 15 318 14 319 14 321 14 325 14ZM82 13 82 14 82 15 80 15 79 15 79 14 77 14 79 14 80 13 81 13 82 13ZM72 14 73 14 74 14 74 15 70 15 68 16 66 16 66 15 68 15 64 15 62 15 64 14 65 14 67 14 69 14 71 15 70 14 70 13 71 13 72 14ZM238 19 237 19 234 19 233 19 232 19 231 18 232 18 232 17 234 16 236 15 238 14 241 14 245 14 246 13 248 13 249 13 248 14 245 14 242 15 238 16 237 17 235 18 236 18 238 19ZM85 13 86 13 88 13 89 14 90 14 91 14 92 14 94 15 95 14 97 14 99 14 100 15 98 16 97 15 94 16 92 16 90 15 88 15 87 15 87 14 86 14 84 14 83 13 85 13ZM64 12 64 13 63 13 62 14 60 14 59 14 57 14 59 13 61 12 62 13 64 12ZM86 12 86 13 84 12 86 12ZM70 12 68 13 66 12 67 12 69 12 70 12ZM205 12 202 13 201 12 203 12 205 12ZM70 11 69 12 67 12 67 11 69 11 70 11ZM84 12 83 12 82 12 81 12 81 11 83 11 84 12ZM80 12 79 12 77 12 75 12 76 11 75 11 76 11 79 11 80 12ZM285 12 279 12 281 11 282 11 283 11 285 11 285 12ZM198 10 202 11 199 11 198 12 197 13 196 13 194 13 195 12 193 12 191 11 190 10 193 10 194 10 195 10 196 10 197 10 198 10ZM205 10 207 10 206 10 203 11 200 10 198 10 197 10 200 9 202 10 203 9 205 10ZM231 9 230 10 229 10 228 10 227 10 227 9 225 9 227 9 228 9 229 9 230 9 232 9 231 9ZM280 11 278 11 275 11 273 11 273 10 271 10 274 9 276 9 278 9 280 10 280 11ZM93 10 94 11 93 11 91 12 89 12 87 12 86 11 87 11 85 11 84 10 83 10 84 9 85 9 86 9 85 9 88 9 89 9 91 9 92 10 93 10ZM112 7 114 7 116 7 118 7 118 8 116 8 113 8 112 8 115 8 112 9 111 9 109 10 107 10 106 11 103 11 104 11 105 11 104 12 102 12 100 13 102 13 99 14 97 14 94 14 92 14 91 14 90 13 92 13 92 12 95 12 94 12 92 12 93 11 95 11 93 10 96 10 97 10 98 10 96 9 92 9 91 9 90 9 89 8 88 8 90 8 91 8 93 8 95 7 96 7 97 8 98 7 99 7 101 7 104 7 107 7 109 7 112 7ZM153 6 159 7 157 8 153 8 148 8 149 8 152 8 155 8 157 8 158 8 157 9 159 8 164 8 167 8 168 9 164 9 163 10 160 10 162 10 161 11 160 11 160 12 162 13 160 13 158 13 160 14 160 15 159 15 161 16 158 16 160 16 159 17 158 17 156 17 158 17 158 18 156 17 155 18 157 18 158 19 156 20 156 19 154 19 155 19 154 20 156 20 158 20 155 21 152 22 149 22 148 22 147 22 146 23 144 24 143 24 142 24 140 25 139 25 139 26 139 27 137 27 138 28 137 29 137 30 135 30 134 29 132 29 131 29 130 28 128 26 128 25 126 24 127 23 126 23 127 22 129 21 129 20 128 20 127 21 125 20 126 19 127 19 129 19 127 19 126 18 125 19 124 18 125 17 124 16 123 15 121 15 121 14 119 14 117 14 114 14 111 14 110 14 109 13 111 13 113 13 109 12 107 12 111 11 114 11 115 10 112 10 113 9 116 9 118 9 117 8 120 8 123 8 126 8 127 8 130 8 132 8 133 8 135 8 133 8 133 7 137 7 140 7 141 6 145 6 153 6Z"  # world outline (Natural Earth 1:110m via world-atlas, 1° grid, x = lon+180, y = 90-lat)

MODEL = r"""
var SKY = (function () {
  // Low-precision sky model for Kegeyli (good to a few minutes / a fraction of a degree: fine for naked-eye use).
  var R = Math.PI / 180, LAT = 42.78, LON = 59.61, TZ = 5, HOUR = 3600000, DAY = 86400000;
  function n0(t) { return t / DAY + 2440587.5 - 2451545; }
  function nd(x) { x %= 360; return x < 0 ? x + 360 : x; }
  function w180(x) { x = nd(x); return x > 180 ? x - 360 : x; }
  function sun(t) {
    var n = n0(t), L = 280.460 + 0.9856474 * n, g = (357.528 + 0.9856003 * n) * R;
    return { lon: nd(L + 1.915 * Math.sin(g) + 0.020 * Math.sin(2 * g)), lat: 0 };
  }
  function eq(lon, lat, t) {
    var e = (23.439 - 0.0000004 * n0(t)) * R, l = lon * R, b = lat * R;
    var ra = Math.atan2(Math.sin(l) * Math.cos(e) - Math.tan(b) * Math.sin(e), Math.cos(l));
    var dec = Math.asin(Math.sin(b) * Math.cos(e) + Math.cos(b) * Math.sin(e) * Math.sin(l));
    return { ra: nd(ra / R), dec: dec / R };
  }
  function gmst(t) { return nd(280.46061837 + 360.98564736629 * n0(t)); }
  function altaz(ra, dec, t) {
    var H = (gmst(t) + LON - ra) * R, d = dec * R, p = LAT * R;
    var alt = Math.asin(Math.sin(p) * Math.sin(d) + Math.cos(p) * Math.cos(d) * Math.cos(H));
    var az = Math.atan2(-Math.cos(d) * Math.sin(H), Math.sin(d) * Math.cos(p) - Math.cos(d) * Math.sin(p) * Math.cos(H));
    return { alt: alt / R, az: nd(az / R) };
  }
  function moon(t) {
    var d = n0(t), Lp = 218.316 + 13.176396 * d, Mp = (134.963 + 13.064993 * d) * R, F = (93.272 + 13.229350 * d) * R,
      D = (297.850 + 12.190749 * d) * R, M = (357.529 + 0.98560028 * d) * R, s = Math.sin;
    var lon = Lp + 6.289 * s(Mp) + 1.274 * s(2 * D - Mp) + 0.658 * s(2 * D) + 0.214 * s(2 * Mp) - 0.186 * s(M) - 0.114 * s(2 * F)
      + 0.059 * s(2 * D - 2 * Mp) + 0.057 * s(2 * D - M - Mp) + 0.053 * s(2 * D + Mp) + 0.046 * s(2 * D - M) + 0.041 * s(Mp - M)
      - 0.035 * s(D) - 0.031 * s(M + Mp);
    var lat = 5.128 * s(F) + 0.281 * s(Mp + F) + 0.278 * s(Mp - F) + 0.173 * s(2 * D - F);
    var km = 385001 - 20905 * Math.cos(Mp) - 3699 * Math.cos(2 * D - Mp) - 2956 * Math.cos(2 * D);
    return { lon: nd(lon), lat: lat, km: km };
  }
  function sunPos(t) { var s = sun(t), e = eq(s.lon, 0, t); return altaz(e.ra, e.dec, t); }
  function moonPos(t) {
    var m = moon(t), e = eq(m.lon, m.lat, t), h = altaz(e.ra, e.dec, t);
    h.alt -= Math.asin(6378 / m.km * Math.cos(h.alt * R)) / R;          // seen from the ground, not Earth's centre
    return h;
  }
  function elong(t) { return nd(moon(t).lon - sun(t).lon); }           // 0 new, 90 first quarter, 180 full, 270 last quarter
  function phase(t) {
    var e = elong(t), k = e < 10 || e >= 350 ? "new" : e < 80 ? "wxc" : e < 100 ? "fq" : e < 170 ? "wxg" : e < 190 ? "full" : e < 260 ? "wng" : e < 280 ? "lq" : "wnc";
    return { elong: e, illum: (1 - Math.cos(e * R)) / 2, key: k, age: e / 360 * 29.530589 };
  }
  // all times t in [a, b] where f goes from - to + ("up") or + to - ("down"), to about 30 seconds
  function cross(f, a, b, step, dir) {
    var out = [], t = a, v = f(t);
    while (t < b) {
      var t2 = Math.min(t + step, b), v2 = f(t2);
      if (Math.abs(v2 - v) < 90 && ((dir !== "down" && v < 0 && v2 >= 0) || (dir !== "up" && v > 0 && v2 <= 0))) {
        var lo = t, hi = t2, vl = v;
        while (hi - lo > 30000) { var m = (lo + hi) / 2, vm = f(m); if ((vm < 0) === (vl < 0)) { lo = m; vl = vm; } else hi = m; }
        out.push({ t: (lo + hi) / 2, up: v < 0 });
      }
      t = t2; v = v2;
    }
    return out;
  }
  function dayStart(t) { var l = new Date(t + TZ * HOUR); return Date.UTC(l.getUTCFullYear(), l.getUTCMonth(), l.getUTCDate()) - TZ * HOUR; }
  function riseSet(pos, h0, t) {                                       // rise and set during the local (Tashkent) day of t
    var a = dayStart(t), r = null, s = null;
    cross(function (x) { return pos(x).alt - h0; }, a, a + DAY, 10 * 60000).forEach(function (c) { if (c.up) { if (r === null) r = c.t; } else if (s === null) s = c.t; });
    return { rise: r, set: s };
  }
  // JPL "Approximate positions of the planets", table 1 (1800–2050): a, e, I, L, long. perihelion, long. node; then rates per century
  var EL = {
    mercury: [0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593, 0.00000037, 0.00001906, -0.00594749, 149472.67411175, 0.16047689, -0.12534081],
    venus: [0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255, 0.00000390, -0.00004107, -0.00078890, 58517.81538729, 0.00268329, -0.27769418],
    earth: [1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0, 0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0],
    mars: [1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891, 0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343],
    jupiter: [5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909, -0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106],
    saturn: [9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448, -0.00125060, -0.00050991, 0.00193609, 1222.49362201, -0.41897216, -0.28867794]
  };
  function helio(p, t) {
    var k = EL[p], T = n0(t) / 36525, a = k[0] + k[6] * T, e = k[1] + k[7] * T, I = (k[2] + k[8] * T) * R, L = k[3] + k[9] * T,
      w = k[4] + k[10] * T, O = k[5] + k[11] * T, M = w180(L - w) * R, om = (w - O) * R, Om = O * R, E = M + e * Math.sin(M);
    for (var i = 0; i < 8; i++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
    var x = a * (Math.cos(E) - e), y = a * Math.sqrt(1 - e * e) * Math.sin(E), co = Math.cos, si = Math.sin;
    return [(co(om) * co(Om) - si(om) * si(Om) * co(I)) * x + (-si(om) * co(Om) - co(om) * si(Om) * co(I)) * y,
      (co(om) * si(Om) + si(om) * co(Om) * co(I)) * x + (-si(om) * si(Om) + co(om) * co(Om) * co(I)) * y,
      si(om) * si(I) * x + co(om) * si(I) * y];
  }
  function planet(p, t) {
    var P = helio(p, t), E = helio("earth", t), x = P[0] - E[0], y = P[1] - E[1], z = P[2] - E[2];
    var lon = nd(Math.atan2(y, x) / R), lat = Math.atan2(z, Math.sqrt(x * x + y * y)) / R, e = eq(lon, lat, t), h = altaz(e.ra, e.dec, t);
    h.lon = lon; h.ra = e.ra; h.dec = e.dec; h.au = Math.sqrt(x * x + y * y + z * z); h.elong = Math.abs(w180(lon - sun(t).lon));
    return h;
  }
  var PLANETS = ["mercury", "venus", "mars", "jupiter", "saturn"];
  function tonight(t) {                     // planets 1 hour after sunset and 1 hour before the next sunrise
    var ss = riseSet(sunPos, -0.833, t).set, sr = riseSet(sunPos, -0.833, t + DAY).rise, eve = ss + HOUR, mor = sr - HOUR;
    return PLANETS.map(function (p) {
      var a = planet(p, eve), b = planet(p, mor);
      return { key: p, eve: a.alt > 8 ? a : null, mor: b.alt > 8 ? b : null, elong: a.elong };
    });
  }
  function dark(t) {                        // astronomical night (Sun below -18°) starting this evening
    var a = dayStart(t) + 12 * HOUR, c = cross(function (x) { return sunPos(x).alt + 18; }, a, a + DAY, 10 * 60000);
    var d = c.filter(function (x) { return !x.up; })[0], u = c.filter(function (x) { return x.up; })[0];
    return { from: d ? d.t : null, to: u ? u.t : null };
  }
  function phases(a, days) {                // new / first quarter / full / last quarter moments
    var out = [];
    [[0, "new"], [90, "fq"], [180, "full"], [270, "lq"]].forEach(function (q) {
      cross(function (x) { return w180(elong(x) - q[0]); }, a, a + days * DAY, 6 * HOUR, "up").forEach(function (c) { out.push({ t: c.t, key: q[1] }); });
    });
    return out.sort(function (x, y) { return x.t - y.t; });
  }
  function seasons(a, days) {
    var out = [];
    [[0, "spring"], [90, "summer"], [180, "autumn"], [270, "winter"]].forEach(function (q) {
      cross(function (x) { return w180(sun(x).lon - q[0]); }, a, a + days * DAY, DAY, "up").forEach(function (c) { out.push({ t: c.t, key: q[1] }); });
    });
    return out;
  }
  function compass(az) { return ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][Math.round(az / 45) % 8]; }
  function gc(la1, lo1, la2, lo2) {         // great-circle distance in km
    var p1 = la1 * R, p2 = la2 * R, dl = (lo2 - lo1) * R;
    return 6371 * Math.acos(Math.min(1, Math.sin(p1) * Math.sin(p2) + Math.cos(p1) * Math.cos(p2) * Math.cos(dl)));
  }
  return { gmst: gmst, eq: eq, LAT: LAT, LON: LON, TZ: TZ, sun: sun, moon: moon, sunPos: sunPos, moonPos: moonPos, phase: phase, riseSet: riseSet,
    planet: planet, tonight: tonight, dark: dark, phases: phases, seasons: seasons, compass: compass, gc: gc, dayStart: dayStart, PLANETS: PLANETS };
})();
var ISSM = (function () {
  // Pass predictions for Kegeyli with SGP4 (satellite.js) from the station's latest orbit elements (TLE).
  // Visible = station in sunlight, our sky dark enough (Sun below -6°), at least 10° above the horizon.
  var R = Math.PI / 180, OBS = { longitude: SKY.LON * R, latitude: SKY.LAT * R, height: 0.07 };
  function rec(l1, l2) { return satellite.twoline2satrec(l1.trim(), l2.trim()); }
  function epoch(l1) {                                   // TLE epoch as ms
    var y = +l1.substr(18, 2), d = parseFloat(l1.substr(20, 12));
    return Date.UTC(y < 57 ? 2000 + y : 1900 + y, 0, 1) + (d - 1) * 86400000;
  }
  function look(sr, t) {
    var d = new Date(t), pv = satellite.propagate(sr, d);
    if (!pv || !pv.position || typeof pv.position === "boolean") return null;
    var ecf = satellite.eciToEcf(pv.position, satellite.gstime(d)), la = satellite.ecfToLookAngles(OBS, ecf);
    return { t: t, el: la.elevation / R, az: (la.azimuth / R + 360) % 360, km: la.rangeSat, p: pv.position };
  }
  function lit(p, t) {                                   // false when the station is in Earth's (cylindrical) shadow
    var s = SKY.sun(t), e = SKY.eq(s.lon, 0, t), ra = e.ra * R, de = e.dec * R;
    var sx = Math.cos(de) * Math.cos(ra), sy = Math.cos(de) * Math.sin(ra), sz = Math.sin(de), d = p.x * sx + p.y * sy + p.z * sz;
    if (d > 0) return true;
    var x = p.x - d * sx, y = p.y - d * sy, z = p.z - d * sz;
    return Math.sqrt(x * x + y * y + z * z) > 6371;
  }
  function edge(sr, a, b, up) {                          // time the station crosses the horizon between a and b (to 1 s)
    while (b - a > 1000) { var m = (a + b) / 2, l = look(sr, m); if ((l && l.el > 0) === up) b = m; else a = m; }
    return (a + b) / 2;
  }
  function passes(l1, l2, t0, days, minEl) {
    var sr = rec(l1, l2), out = [], step = 20000, end = t0 + days * 86400000, prev = look(sr, t0), t = t0;
    minEl = minEl == null ? 10 : minEl;
    if (!prev) return out;
    while (t < end) {
      var t2 = t + step, cur = look(sr, t2);
      if (!cur) return out;
      if (prev.el <= 0 && cur.el > 0) {                  // the station rises: follow it to the set
        var start = edge(sr, t, t2, true), pts = [], x = start, l;
        while ((l = look(sr, x)) && (l.el > 0 || x === start) && x < start + 20 * 60000) {
          l.sun = SKY.sunPos(x).alt; l.lit = lit(l.p, x); delete l.p; pts.push(l); x += 5000;
        }
        var stop = edge(sr, x - 5000, x, false), top = pts.reduce(function (m, q) { return q.el > m.el ? q : m; }, pts[0]);
        var vis = pts.filter(function (q) { return q.lit && q.sun < -6 && q.el >= 10; });
        if (top.el >= minEl) {
          var o = { start: start, end: stop, max: { t: top.t, el: top.el, az: top.az }, az0: look(sr, start + 1000).az, az1: look(sr, stop - 1000).az,
            path: pts.filter(function (q, k) { return k % 3 === 0 || k === pts.length - 1; }).map(function (q) { return [Math.round(q.az * 10) / 10, Math.round(q.el * 10) / 10, q.lit && q.sun < -6 ? 1 : 0]; }),
            day: SKY.sunPos(top.t).alt > -6, vis: vis.length >= 6 };   // at least 30 s worth seeing
          if (o.vis) {
            var vt = vis.reduce(function (m, q) { return q.el > m.el ? q : m; }, vis[0]);
            o.v = { start: vis[0].t, end: vis[vis.length - 1].t, az0: vis[0].az, az1: vis[vis.length - 1].az, el0: vis[0].el, el1: vis[vis.length - 1].el,
              max: { t: vt.t, el: vt.el, az: vt.az }, mag: -1.8 + 5 * Math.log10(vt.km / 1000) };
          }
          out.push(o);
        }
        t = stop + step; prev = look(sr, t); if (!prev) return out; continue;
      }
      prev = cur; t = t2;
    }
    return out;
  }
  return { passes: passes, epoch: epoch, look: function (l1, l2, t) { return look(rec(l1, l2), t); } };
})();
"""

APP = r"""
(function () {
  var D = SPD, t = D.t, S = SKY, HOUR = 3600000, DAY = 86400000, MIN = 60000;
  function $(id) { return document.getElementById(id); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function loc(x) { return new Date(x + S.TZ * HOUR); }
  function hm(x) { if (x == null) return "—"; var d = loc(x); return pad(d.getUTCHours()) + ":" + pad(d.getUTCMinutes()); }
  function dm(x) { var d = loc(x); return d.getUTCDate() + " " + D.mon[d.getUTCMonth()]; }
  function wd(x) { return D.wd[loc(x).getUTCDay()]; }
  function dur(ms) { var m = Math.round(ms / 60000); return Math.floor(m / 60) + " " + t.h + " " + pad(m % 60) + " " + t.min; }
  function dirw(az) { return D.dir[Math.round(az / 45) % 8]; }
  function dayWord(x) {                                     // Today / Tomorrow / Wed, 10 Dec
    var a = S.dayStart(Date.now()), b = S.dayStart(x);
    return b === a ? t.today : b === a + DAY ? t.tomorrow : wd(x) + ", " + dm(x);
  }
  function store(k, v) { try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || "null"); localStorage.setItem(k, JSON.stringify(v)); } catch (e) { return null; } }

  // ---- the Moon drawn as it looks (lit on the right while growing, as seen from the northern hemisphere)
  function moonSvg(e, size) {
    var r = 46, c = 50, k = Math.cos(e * Math.PI / 180), rx = Math.abs(k) * r, lit = e < 180 ? 1 : 0, term = (1 - k) / 2 < 0.5 ? 1 - lit : lit;
    var d = "M" + c + " " + (c - r) + "A" + r + " " + r + " 0 0 " + lit + " " + c + " " + (c + r) + "A" + rx.toFixed(2) + " " + r + " 0 0 " + term + " " + c + " " + (c - r) + "Z";
    return '<svg viewBox="0 0 100 100" width="' + size + '" height="' + size + '" aria-hidden="true"><circle cx="50" cy="50" r="46" fill="#1e293b"/>' +
      '<path d="' + d + '" fill="#f6efcf"/><circle cx="50" cy="50" r="46" fill="none" stroke="rgba(255,255,255,.28)"/></svg>';
  }

  // ---- coming sky events: new/full moons, seasons, meteor showers
  function eventList(days) {
    var a = S.dayStart(Date.now()), b = a + days * DAY, ev = [], y = loc(a).getUTCFullYear();
    S.phases(a, days).forEach(function (p) {
      if (p.key === "new" || p.key === "full") ev.push({ t: p.t, ic: p.key === "full" ? "🌕" : "🌑", h: t.ph[p.key], p: p.key === "full" ? t.ev_full : t.ev_new, tm: true });
    });
    S.seasons(a, days).forEach(function (p) { ev.push({ t: p.t, ic: D.sic[p.key], h: t.se[p.key], p: t.se_p[p.key], tm: true }); });
    D.met.forEach(function (m) {
      [y, y + 1].forEach(function (yy) {
        var x = Date.UTC(yy, m[1] - 1, m[2], 22) - S.TZ * HOUR;
        if (x < a || x > b) return;
        var il = S.phase(x + 4 * HOUR).illum, q = il < 0.4 ? "good" : il < 0.75 ? "fair" : "poor";
        ev.push({ t: x, ic: "☄️", h: m[0], p: t.met_p.replace("{n}", m[3]) + " " + t.q[q], night: true, cls: q });
      });
    });
    D.days.forEach(function (m) {
      [y, y + 1].forEach(function (yy) {
        var x = Date.UTC(yy, m[1] - 1, m[2], 7) - S.TZ * HOUR;
        if (x >= a && x <= b) ev.push({ t: x, ic: m[3], h: m[0], p: m[4] });
      });
    });
    return ev.sort(function (p, q) { return p.t - q.t; });
  }
  function evDate(e) { return e.night ? loc(e.t).getUTCDate() + "–" + dm(e.t + DAY) : dm(e.t); }

  // ================= Tonight's sky (space/tonight/)
  if ($("spcSky")) {
    var sky = function (day) {
      var mid = S.dayStart(day) + 12 * HOUR, sr = S.riseSet(S.sunPos, -0.833, mid), mr = S.riseSet(S.moonPos, -0.833, mid),
        ph = S.phase(mid + 10 * HOUR), dk = S.dark(mid), pl = S.tonight(mid), nx = S.phases(mid, 32);
      var nf = nx.filter(function (p) { return p.key === "full"; })[0], nn = nx.filter(function (p) { return p.key === "new"; })[0];
      var h = '<div class="spc-tile spc-moon">' + moonSvg(ph.elong, 92) + '<div><span class="spc-lab">🌙 ' + t.moon + '</span><b>' + t.ph[ph.key] + '</b>' +
        '<p>' + t.lit + ': ' + Math.round(ph.illum * 100) + '% · ' + t.age + ': ' + Math.round(ph.age) + ' ' + t.days + '</p>' +
        '<p>' + t.rise + ' ' + hm(mr.rise) + ' · ' + t.set + ' ' + hm(mr.set) + '</p>' +
        '<p class="spc-soft">' + (nf ? '🌕 ' + dm(nf.t) : '') + (nn ? ' · 🌑 ' + dm(nn.t) : '') + '</p></div></div>';
      h += '<div class="spc-tile"><span class="spc-lab">☀️ ' + t.sun + '</span><b>' + hm(sr.rise) + ' → ' + hm(sr.set) + '</b>' +
        '<p>' + t.daylen + ': ' + (sr.rise && sr.set ? dur(sr.set - sr.rise) : '—') + '</p></div>';
      h += '<div class="spc-tile"><span class="spc-lab">🌌 ' + t.dark + '</span><b>' + hm(dk.from) + ' → ' + hm(dk.to) + '</b>' +
        '<p>' + (ph.illum < 0.35 ? t.dark_good : ph.illum < 0.75 ? t.dark_mid : t.dark_bad) + '</p></div>';
      var rows = pl.map(function (p) {
        var w = [];
        if (p.eve) w.push('🌆 ' + t.eve + ': <b>' + dirw(p.eve.az) + '</b>, ' + Math.round(p.eve.alt) + '°');
        if (p.mor) w.push('🌅 ' + t.mor + ': <b>' + dirw(p.mor.az) + '</b>, ' + Math.round(p.mor.alt) + '°');
        return '<li class="' + (w.length ? "on" : "off") + '"><span class="spc-pn"><i style="background:' + D.pc[p.key] + '"></i>' + t.pl[p.key] + '</span><span>' +
          (w.length ? w.join('<br>') : (p.elong < 20 ? t.near_sun : t.not_vis)) + '</span></li>';
      }).join("");
      h += '<div class="spc-tile spc-plan"><span class="spc-lab">🪐 ' + t.planets + '</span><ul>' + rows + '</ul><p class="spc-soft">' + t.pl_tip + '</p></div>';
      $("spcSky").innerHTML = h;
      $("spcDayLab").textContent = wd(mid) + ", " + dm(mid);
    };
    var setDay = function (x) { var d = loc(x); $("spcDate").value = d.getUTCFullYear() + "-" + pad(d.getUTCMonth() + 1) + "-" + pad(d.getUTCDate()); sky(x); };
    $("spcToday").onclick = function () { setDay(Date.now()); };
    $("spcTom").onclick = function () { setDay(Date.now() + DAY); };
    $("spcDate").onchange = function () { var v = this.value.split("-"); if (v.length === 3) sky(Date.UTC(+v[0], +v[1] - 1, +v[2], 12) - S.TZ * HOUR); };
    setDay(Date.now());
  }

  // ================= Sky calendar (space/events/)
  if ($("spcEv")) {
    var lastMon = -1;
    $("spcEv").innerHTML = eventList(+$("spcEv").dataset.days || 120).map(function (e) {
      var mo = loc(e.t).getUTCMonth(), head = mo !== lastMon ? '<li class="spc-mh">' + esc(D.monf[mo]) + '</li>' : '';
      lastMon = mo;
      return head + '<li class="' + (e.cls || "") + '"><span class="spc-ed"><b>' + esc(evDate(e)) + '</b><small>' + (e.night ? t.night : wd(e.t) + (e.tm ? " · " + hm(e.t) : "")) + '</small></span>' +
        '<span class="spc-ei">' + e.ic + '</span><span><b>' + esc(e.h) + '</b><small>' + esc(e.p) + '</small></span></li>';
    }).join("");
  }

  // ================= NASA picture of the day (space/picture/), kept on the device per date
  if ($("spcApod")) {
    // NASA puts the new picture up at midnight US Eastern time (10:00 here); before that its date is refused, so count days by their clock
    var box = $("spcApod"), today = new Date(Date.now() - 5 * HOUR).toISOString().slice(0, 10), cur = today;
    var ok = function (u) { return typeof u === "string" && /^https:\/\//.test(u); };
    var fail = function () { box.innerHTML = '<p class="spc-soft">' + t.apod_err + ' <a href="https://apod.nasa.gov/apod/astropix.html" target="_blank" rel="noopener">apod.nasa.gov</a></p>'; };
    var show = function (j) {
      var img = j.media_type === "image" ? j.url : j.thumbnail_url, link = ok(j.hdurl) ? j.hdurl : j.url;
      if (!ok(img) && !ok(link)) return fail();
      var pic = ok(img) ? '<a class="spc-apic" href="' + esc(ok(link) ? link : img) + '" target="_blank" rel="noopener"><img src="' + esc(img) + '" alt="' + esc(j.title) + '" loading="lazy">' +
        (j.media_type === "video" ? '<span class="spc-play">▶</span>' : '') + '</a>' : '<p><a href="' + esc(link) + '" target="_blank" rel="noopener">▶ ' + t.apod_video + '</a></p>';
      box.innerHTML = pic + '<div class="spc-atx"><span class="spc-lab">' + esc(j.date) + (j.copyright ? ' · © ' + esc(String(j.copyright).trim()) : ' · NASA') + '</span><h3>' + esc(j.title) + '</h3>' +
        (D.lang !== "en" ? '<p class="spc-soft">' + t.apod_en + '</p>' : '') + '<p>' + esc(j.explanation) + '</p>' +
        '<p><a href="https://apod.nasa.gov/apod/astropix.html" target="_blank" rel="noopener">apod.nasa.gov →</a></p></div>';
    };
    var load = function (day) {
      cur = day; $("spcApodNext").disabled = day >= today;
      box.innerHTML = '<p class="spc-soft">' + t.loading + '</p>';
      var c = store("spc_apod_" + day); if (c && c.title) return show(c);
      fetch("https://api.nasa.gov/planetary/apod?thumbs=true&date=" + day + "&api_key=" + encodeURIComponent(D.key))
        .then(function (r) { if (!r.ok) throw r.status; return r.json(); })
        .then(function (j) { store("spc_apod_" + day, j); if (cur === day) show(j); }).catch(function () { if (cur === day) fail(); });
    };
    var shift = function (n) { var d = new Date(Date.parse(cur + "T12:00:00Z") + n * DAY).toISOString().slice(0, 10); if (d <= today) load(d); };
    $("spcApodPrev").onclick = function () { shift(-1); };
    $("spcApodNext").onclick = function () { shift(1); };
    load(today);
  }

  // ================= star map (space/star-map/)
  if ($("spcStars")) {
    var f = document.createElement("iframe");
    f.src = D.sky; f.title = t.star_h; f.setAttribute("allowfullscreen", "");
    $("spcStars").appendChild(f);
  }

  // ================= the station's orbit data (TLE): two free sources, kept on the device for 6 hours
  function getTle() {
    var c = store("spc_tle_v1"), good = function (a, b) { return /^1 25544/.test(a) && /^2 25544/.test(b) ? { l1: a.trim(), l2: b.trim(), at: Date.now() } : null; };
    if (c && Date.now() - c.at < 6 * HOUR) return Promise.resolve(c);
    var src = [
      function () { return fetch("https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=TLE").then(function (r) { if (!r.ok) throw 0; return r.text(); })
        .then(function (x) { var l = x.trim().split(/\r?\n/); return good(l[l.length - 2] || "", l[l.length - 1] || ""); }); },
      function () { return fetch("https://api.wheretheiss.at/v1/satellites/25544/tles").then(function (r) { if (!r.ok) throw 0; return r.json(); })
        .then(function (j) { return good(j.line1 || "", j.line2 || ""); }); }
    ];
    var tryN = function (n) {
      if (n >= src.length) {
        var old = c && Date.now() - ISSM.epoch(c.l1) < 10 * DAY ? c : D.tle && Date.now() - ISSM.epoch(D.tle[0]) < 10 * DAY ? { l1: D.tle[0], l2: D.tle[1], at: 0 } : null;
        return old ? Promise.resolve(old) : Promise.reject();
      }
      return src[n]().then(function (r) { if (!r) throw 0; store("spc_tle_v1", r); return r; }).catch(function () { return tryN(n + 1); });
    };
    return tryN(0);
  }
  function allPasses(T) { return ISSM.passes(T.l1, T.l2, Date.now() - 12 * MIN, 10).filter(function (p) { return p.end > Date.now(); }); }
  function bright(m) { return m < -3 ? t.mag3 : m < -2 ? t.mag2 : t.mag1; }

  // ================= hub (space/): tonight at a glance
  if ($("spcGlance")) {
    var now = Date.now(), ph = S.phase(now), sr = S.riseSet(S.sunPos, -0.833, now), dk = S.dark(S.dayStart(now) + 12 * HOUR), ev = eventList(60)[0];
    $("spcGMoon").innerHTML = moonSvg(ph.elong, 56) + '<div><span class="spc-lab">' + t.moon + '</span><b>' + t.ph[ph.key] + '</b><small>' + Math.round(ph.illum * 100) + '% ' + t.lit.toLowerCase() + '</small></div>';
    $("spcGSun").innerHTML = '<div><span class="spc-lab">' + t.tonight + '</span><b>🌇 ' + hm(sr.set) + '</b><small>' + t.dark + ': ' + hm(dk.from) + '</small></div>';
    $("spcGEv").innerHTML = ev ? '<div><span class="spc-lab">' + t.next_ev + '</span><b>' + ev.ic + ' ' + esc(ev.h) + '</b><small>' + esc(evDate(ev)) + '</small></div>' : '';
    if (window.satellite) getTle().then(function (T) {
      var n = allPasses(T).filter(function (p) { return p.vis; })[0];
      $("spcGIss").innerHTML = '<div><span class="spc-lab">🛰️ ' + t.iss_g + '</span>' + (n ? '<b>' + esc(dayWord(n.v.start)) + ', ' + hm(n.v.start) + '</b><small>' + dirw(n.v.az0) + ' → ' + dirw(n.v.az1) + ' · ' + Math.round(n.v.max.el) + '°</small>'
        : '<b>—</b><small>' + t.iss_none_s + '</small>') + '</div>';
    }).catch(function () { $("spcGIss").innerHTML = '<div><span class="spc-lab">🛰️ ' + t.iss_g + '</span><b>→</b><small>' + t.iss_open + '</small></div>'; });
  }

  // ================= ISS passes over Kegeyli (space/iss/)
  var NS = "http://www.w3.org/2000/svg";
  function domeXY(az, el, r) { var d = (90 - Math.max(el, 0)) / 90 * r, a = az * Math.PI / 180; return [-Math.sin(a) * d, -Math.cos(a) * d]; }   // N up, E left (sky overhead)
  function dome(p) {
    var r = 100, g = '<svg viewBox="-128 -128 256 256" class="spc-dome" role="img" aria-label="' + esc(t.dome_aria) + '"><defs><radialGradient id="spcDg"><stop offset="0" stop-color="#1e3a8a"/><stop offset="1" stop-color="#0b1330"/></radialGradient>' +
      '<marker id="spcAr" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#fde047"/></marker></defs>' +
      '<circle r="' + r + '" fill="url(#spcDg)" stroke="#475569"/>';
    [30, 60].forEach(function (e) { g += '<circle r="' + ((90 - e) / 90 * r).toFixed(1) + '" fill="none" stroke="rgba(148,163,184,.25)" stroke-dasharray="2 3"/>'; });
    g += '<path d="M0 -' + r + 'V' + r + 'M-' + r + ' 0H' + r + '" stroke="rgba(148,163,184,.18)"/>';
    g += '<text x="3" y="' + (-(60 / 90) * r + 10).toFixed(0) + '" class="spc-dt">30°</text><text x="3" y="' + (-(30 / 90) * r + 10).toFixed(0) + '" class="spc-dt">60°</text>';
    D.dir4.forEach(function (n, k) { var q = domeXY(k * 90, 0, r + 16); g += '<text x="' + q[0].toFixed(1) + '" y="' + (q[1] + 5).toFixed(1) + '" class="spc-dn">' + esc(n) + '</text>'; });
    var segs = [], cur = null;
    p.path.forEach(function (q) { if (!cur || cur.v !== q[2]) { if (cur) cur.pts.push(q); cur = { v: q[2], pts: cur ? [cur.pts[cur.pts.length - 1]] : [] }; segs.push(cur); } cur.pts.push(q); });
    segs.forEach(function (s) {
      var d = s.pts.map(function (q, k) { var xy = domeXY(q[0], q[1], r); return (k ? "L" : "M") + xy[0].toFixed(1) + " " + xy[1].toFixed(1); }).join("");
      g += '<path d="' + d + '" class="' + (s.v ? "spc-pv" : "spc-pi") + '"' + (s.v ? ' marker-end="url(#spcAr)"' : '') + '/>';
    });
    if (p.v) {
      var a = domeXY(p.v.az0, p.v.el0, r), m = domeXY(p.v.max.az, p.v.max.el, r), b = domeXY(p.v.az1, p.v.el1, r);
      g += '<circle cx="' + a[0].toFixed(1) + '" cy="' + a[1].toFixed(1) + '" r="4.5" class="spc-p0"/><circle cx="' + m[0].toFixed(1) + '" cy="' + m[1].toFixed(1) + '" r="5.5" class="spc-pm"/>' +
        '<text x="' + (m[0] + 9).toFixed(1) + '" y="' + (m[1] + 4).toFixed(1) + '" class="spc-dl">' + Math.round(p.v.max.el) + '°</text>' +
        '<circle cx="' + b[0].toFixed(1) + '" cy="' + b[1].toFixed(1) + '" r="3.5" class="spc-p1"/>';
    }
    return g + '<circle r="2" fill="#94a3b8"/></svg>';
  }
  function ics(p) {
    var f = function (x) { return new Date(x).toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z"; }, v = p.v;
    var desc = t.ics_desc.replace("{a}", dirw(v.az0)).replace("{m}", dirw(v.max.az) + " (" + Math.round(v.max.el) + "°)").replace("{b}", dirw(v.az1));
    var txt = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//kegeyliqm.uz//space//EN", "BEGIN:VEVENT", "UID:iss-" + v.start + "@kegeyliqm.uz", "DTSTAMP:" + f(Date.now()),
      "DTSTART:" + f(v.start - 2 * MIN), "DTEND:" + f(v.end + MIN), "SUMMARY:🛰️ " + t.ics_title, "LOCATION:Kegeyli", "DESCRIPTION:" + desc.replace(/[,;]/g, "\\$&"), "URL:" + location.href.split("#")[0],
      "BEGIN:VALARM", "TRIGGER:-PT10M", "ACTION:DISPLAY", "DESCRIPTION:" + t.ics_title, "END:VALARM", "END:VEVENT", "END:VCALENDAR"].join("\r\n");
    var a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([txt], { type: "text/calendar" })); a.download = "iss-kegeyli-" + loc(v.start).toISOString().slice(0, 10) + ".ics";
    document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }
  if ($("spcPass")) {
    var P = [], sel = null, tick = null, nextVis = null;
    var card = function (p, isNext) {
      sel = p;
      if (!p) { $("spcPass").innerHTML = '<div class="spc-pc-none"><span>🌤️</span><div><b>' + t.iss_none + '</b><p>' + t.iss_none_p + '</p></div></div>'; return; }
      var v = p.v, mins = Math.max(1, Math.round((v.end - v.start) / MIN));
      $("spcPass").innerHTML =
        '<div class="spc-pc-l"><span class="spc-lab">' + (isNext ? t.iss_next : t.iss_sel) + '</span>' +
        '<h3 class="spc-pc-d">' + esc(dayWord(v.start)) + '</h3><div class="spc-pc-t">' + hm(v.start) + '<span> → ' + hm(v.end) + '</span></div>' +
        '<p class="spc-cd" id="spcCd" aria-live="off"></p>' +
        '<ol class="spc-steps">' +
        '<li><i>1</i><b>' + t.st_appear + '</b><span>' + hm(v.start) + '</span><small>' + dirw(v.az0) + ', ' + Math.round(v.el0) + '°</small></li>' +
        '<li class="m"><i>2</i><b>' + t.st_high + '</b><span>' + hm(v.max.t) + '</span><small>' + dirw(v.max.az) + ', ' + Math.round(v.max.el) + '°</small></li>' +
        '<li><i>3</i><b>' + t.st_gone + '</b><span>' + hm(v.end) + '</span><small>' + dirw(v.az1) + ', ' + Math.round(v.el1) + '°</small></li></ol>' +
        '<div class="spc-chips"><span>⏱️ ' + mins + ' ' + t.min + '</span><span>✨ ' + bright(v.mag) + '</span>' + (v.max.el >= 60 ? '<span>🎯 ' + t.overhead + '</span>' : '') + '</div>' +
        '<div class="spc-acts"><button type="button" class="btn p" id="spcIcs">📅 ' + t.add_cal + '</button>' +
        '<a class="btn" target="_blank" rel="noopener" href="https://t.me/share/url?url=' + encodeURIComponent(location.href.split("#")[0]) + '&text=' +
        encodeURIComponent("🛰️ " + t.share_txt.replace("{d}", dayWord(v.start) + " " + hm(v.start)).replace("{a}", dirw(v.az0)).replace("{b}", dirw(v.az1))) + '">📤 Telegram</a>' +
        (isNext ? '' : '<button type="button" class="btn" id="spcBack">↺ ' + t.iss_back + '</button>') + '</div></div>' +
        '<div class="spc-pc-r">' + dome(p) + '<p class="spc-soft">' + t.dome_tip + '</p></div>';
      $("spcIcs").onclick = function () { ics(p); };
      if ($("spcBack")) $("spcBack").onclick = function () { card(nextVis, true); list(); };
      countdown();
    };
    var countdown = function () {
      var el = $("spcCd"); if (!el || !sel || !sel.v) return;
      var now = Date.now(), v = sel.v, s;
      if (now >= v.start - MIN && now <= v.end) { el.className = "spc-cd now"; el.textContent = "👀 " + t.look_now; return; }
      if (now > v.end) { el.className = "spc-cd"; el.textContent = ""; return; }
      var x = Math.floor((v.start - now) / 1000), dd = Math.floor(x / 86400), hh = Math.floor(x % 86400 / 3600), mm = Math.floor(x % 3600 / 60), ss = x % 60;
      s = (dd ? dd + " " + t.dshort + " " : "") + (dd || hh ? hh + " " + t.h + " " : "") + pad(mm) + " " + t.min + " " + pad(ss) + " " + t.sec;
      el.className = "spc-cd" + (x < 900 ? " soon" : ""); el.textContent = "⏳ " + t.in_t.replace("{x}", s);
    };
    var list = function () {
      var all = $("spcAll").checked, ps = P.filter(function (p) { return all || p.vis; }), last = -1, h = "";
      ps.forEach(function (p) {
        var x = p.vis ? p.v.start : p.start, d0 = S.dayStart(x);
        if (d0 !== last) { h += '<li class="spc-ph">' + esc(dayWord(x)) + '</li>'; last = d0; }
        var e = p.vis ? p.v.max.el : p.max.el, badge = p.vis ? '<em class="v">✨ ' + t.b_vis + '</em>' : p.day ? '<em>☀️ ' + t.b_day + '</em>' : '<em>🌑 ' + t.b_shadow + '</em>';
        h += '<li><button type="button" class="spc-pr' + (p.vis ? " v" : "") + (sel === p ? " on" : "") + '" data-i="' + P.indexOf(p) + '"' + (p.vis ? "" : " disabled") + '>' +
          '<span class="spc-pt"><b>' + hm(x) + '</b><small>' + (p.vis ? Math.max(1, Math.round((p.v.end - p.v.start) / MIN)) : Math.round((p.end - p.start) / MIN)) + ' ' + t.min + '</small></span>' +
          '<span class="spc-pd">' + dirw(p.vis ? p.v.az0 : p.az0) + ' → ' + dirw(p.vis ? p.v.az1 : p.az1) + '<span class="spc-eb"><i style="width:' + Math.round(e / 90 * 100) + '%"></i></span><small>' + t.max_h + ' ' + Math.round(e) + '°</small></span>' +
          badge + '</button></li>';
      });
      $("spcPasses").innerHTML = h || '<li class="spc-soft">' + t.iss_none_p + '</li>';
      Array.prototype.forEach.call($("spcPasses").querySelectorAll("button[data-i]"), function (b) {
        b.onclick = function () { card(P[+b.dataset.i], P[+b.dataset.i] === nextVis); list(); $("spcPass").scrollIntoView({ behavior: "smooth", block: "start" }); };
      });
      var nv = P.filter(function (p) { return p.vis; }).length;
      $("spcCount").textContent = t.n_vis.replace("{n}", nv);
    };
    $("spcAll").onchange = list;
    getTle().then(function (T) {
      P = allPasses(T); nextVis = P.filter(function (p) { return p.vis; })[0] || null;
      card(nextVis, true); list(); tick = setInterval(countdown, 1000);
      var age = Math.max(0, Math.round((Date.now() - ISSM.epoch(T.l1)) / HOUR));
      $("spcTle").textContent = t.tle_note.replace("{h}", age);
    }).catch(function () { $("spcPass").innerHTML = '<p class="spc-soft">' + t.tle_err + ' <a href="https://spotthestation.nasa.gov/" target="_blank" rel="noopener">Spot the Station</a></p>'; $("spcPasses").innerHTML = ""; });
  }

  // ================= where is the ISS now? (live map, every 5 seconds while the page is open)
  if ($("spcMap")) {
    var trail = [], issOn = false, fails = 0;
    var xy = function (lat, lon) { return [lon + 180, 90 - lat]; };
    var line = function (pts) {
      var d = "", last = null;
      pts.forEach(function (p) { var q = xy(p[0], p[1]); d += (last && Math.abs(q[0] - last[0]) < 180 ? "L" : "M") + q[0].toFixed(1) + " " + q[1].toFixed(1); last = q; });
      return d;
    };
    var night = function () {
      var now = Date.now(), s = S.sun(now), e = S.eq(s.lon, 0, now), sl = ((e.ra - S.gmst(now) + 540) % 360) - 180, td = Math.tan(e.dec * Math.PI / 180), d = "";
      for (var lo = -180; lo <= 180; lo += 4) d += (lo === -180 ? "M" : "L") + (lo + 180) + " " + (90 - Math.atan(-Math.cos((lo - sl) * Math.PI / 180) / td) * 180 / Math.PI).toFixed(1);
      var edge = e.dec > 0 ? 180 : 0;
      $("spcNight").setAttribute("d", d + "L360 " + edge + "L0 " + edge + "Z");
    };
    var iss = function () {
      if (!issOn || document.hidden) return;
      fetch("https://api.wheretheiss.at/v1/satellites/25544").then(function (r) { if (!r.ok) throw r.status; return r.json(); }).then(function (j) {
        fails = 0;
        var la = +j.latitude, lo = +j.longitude, dist = S.gc(S.LAT, S.LON, la, lo), p = xy(la, lo);
        trail.push([la, lo]); if (trail.length > 180) trail.shift();
        $("spcTrail").setAttribute("d", line(trail));
        $("spcIss").setAttribute("transform", "translate(" + p[0].toFixed(2) + " " + p[1].toFixed(2) + ")");
        $("spcIss").style.display = "";
        $("spcIssSt").innerHTML =
          '<div><small>' + t.iss_pos + '</small><b>' + Math.abs(la).toFixed(1) + '°' + (la >= 0 ? t.N : t.S) + ', ' + Math.abs(lo).toFixed(1) + '°' + (lo >= 0 ? t.E : t.W) + '</b></div>' +
          '<div><small>' + t.iss_alt + '</small><b>' + Math.round(j.altitude) + ' km</b></div>' +
          '<div><small>' + t.iss_spd + '</small><b>' + Math.round(j.velocity).toLocaleString("ru-RU") + ' km/h</b></div>' +
          '<div><small>' + t.iss_dist + '</small><b>' + Math.round(dist).toLocaleString("ru-RU") + ' km</b></div>';
        $("spcIssNote").textContent = (dist < 2200 ? "🎉 " + t.iss_near + " " : "") + (j.visibility === "eclipsed" ? t.iss_shadow : t.iss_sun);
      }).catch(function () { if (++fails >= 3) $("spcIssNote").textContent = t.iss_err; });
    };
    var issStart = function () {
      if (issOn) return; issOn = true; night(); iss(); setInterval(iss, 5000); setInterval(night, 60000);
      var now = Math.floor(Date.now() / 1000), ts = []; for (var k = 1; k <= 10; k++) ts.push(now + k * 540);
      fetch("https://api.wheretheiss.at/v1/satellites/25544/positions?units=kilometers&timestamps=" + ts.join(","))
        .then(function (r) { return r.ok ? r.json() : []; })
        .then(function (a) { if (a && a.length) $("spcNext").setAttribute("d", line([trail[trail.length - 1] || [a[0].latitude, a[0].longitude]].concat(a.map(function (q) { return [q.latitude, q.longitude]; })))); })
        .catch(function () {});
    };
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { issStart(); o.disconnect(); } }, { rootMargin: "200px" }).observe($("spcMap"));
    else issStart();
    document.addEventListener("visibilitychange", function () { if (!document.hidden && issOn) iss(); });
  }
})();
"""
T.update({
 "glance_h": L("Qısqasha", "At a glance", "Qisqacha", "Коротко"),
 "explore_h": L("Kosmos múyeshin aralap kór", "Explore the space corner", "Kosmos burchagini aylanib chiq", "Разделы уголка космоса"),
 "more_h": L("Kosmos múyeshinde jáne", "More in the space corner", "Kosmos burchagida yana", "Ещё в уголке космоса"),
 "pass_h": L("Stanciyanı qashan kóriwge boladı?", "When can I see it?", "Stansiyani qachon ko‘rish mumkin?", "Когда её можно увидеть?"),
 "pass_p": L("Keyingi 10 kúnde Kegeyli ústinen ótiwler. Kórinetuǵınların bas — aspanda jolın kóresiń.",
             "Passes over Kegeyli in the next 10 days. Tap a visible one to see its path across the sky.",
             "Keyingi 10 kunda Kegeyli ustidan o‘tishlar. Ko‘rinadiganini bos — osmondagi yo‘lini ko‘rasan.",
             "Пролёты над Кегейли на 10 дней вперёд. Нажми на видимый — увидишь его путь по небу."),
 "show_all": L("Kúndizgi hám sayadaǵı ótiwlerdi de kórset", "Also show daylight and shadow passes", "Kunduzgi va soyadagi o‘tishlarni ham ko‘rsat", "Показать и пролёты днём и в тени"),
 "calc": L("Esaplanıp atır…", "Working it out…", "Hisoblanmoqda…", "Считаем…"),
 "how_h": L("Qalay baqlaw kerek", "How to watch", "Qanday kuzatish kerak", "Как наблюдать"),
 "how": L(["Teleskop kerek emes — kóz jetkilikli.", "Stanciya jıltıramaytuǵın, tez qozǵalatuǵın jarqın juldızǵa uqsaydı. Samolettiń janıp-óshetuǵın shıraqları boladı, stanciyada joq.",
           "5 minut aldın sırtqa shıq, kózlerińe qarańǵılıqqa úyreniwge waqıt ber.", "Kóriniw tárepke ashıq orın tańla: úyler hám teraklar jasırmasın."],
          ["No telescope needed — your eyes are enough.", "It looks like a bright star that doesn't twinkle and moves steadily across the sky. Planes have blinking lights; the station doesn't.",
           "Go out 5 minutes early so your eyes get used to the dark.", "Pick a spot with an open view in that direction, away from tall buildings and trees."],
          ["Teleskop kerak emas — ko‘z yetarli.", "Stansiya miltillamaydigan, tez harakatlanadigan yorqin yulduzga o‘xshaydi. Samolyotning yonib-o‘chadigan chiroqlari bor, stansiyada yo‘q.",
           "5 daqiqa oldin tashqariga chiq, ko‘zlaring qorong‘ilikka o‘rganib olsin.", "O‘sha tomonga ochiq joy tanla: uylar va daraxtlar to‘smasin."],
          ["Телескоп не нужен — хватит глаз.", "Станция похожа на яркую немерцающую звезду, которая плавно плывёт по небу. У самолёта мигают огни, у станции — нет.",
           "Выйди за 5 минут, чтобы глаза привыкли к темноте.", "Выбери место с открытым видом в ту сторону, без высоких домов и деревьев."]),
 "why_h": L("Nege hár keshe kórinbeydi?", "Why not every night?", "Nega har kecha ko‘rinmaydi?", "Почему не каждую ночь?"),
 "why_p": L("Stanciyanıń ózi jaqtı shıǵarmaydı — Quyash nurın shaǵılıstıradı. Sonlıqtan ol tek bizde qarańǵı, al stanciya ele Quyash nurında bolǵanda kórinedi: Quyash batqannan keyin hám shıǵıwdan aldın.",
            "The station has no light of its own — it reflects sunlight. So we only see it when it's dark here but the station, 420 km up, is still in sunshine: soon after sunset or before sunrise.",
            "Stansiyaning o‘zi yorug‘lik chiqarmaydi — Quyosh nurini qaytaradi. Shuning uchun u faqat bizda qorong‘i, stansiya esa hali Quyosh nurida bo‘lganda ko‘rinadi: Quyosh botgandan keyin va chiqishidan oldin.",
            "Станция не светится сама — она отражает солнечный свет. Поэтому её видно, только когда у нас уже темно, а станция на высоте 420 км ещё освещена Солнцем: вскоре после заката или перед рассветом."),
 "live_h": L("Stanciya dál házir qay jerde?", "Where is it right now?", "Stansiya aynan hozir qayerda?", "Где она прямо сейчас?"),
 "prev": L("← Aldınǵı kún", "← Previous day", "← Oldingi kun", "← Предыдущий день"),
 "next": L("Keyingi kún →", "Next day →", "Keyingi kun →", "Следующий день →"),
 "ev_p12": L("Keyingi 12 ay: tolıq hám jańa aylar, juldız jawınları, máwsimler hám kosmos kúnleri. Jasıl — Ay kesent bermeytuǵın juldız jawını.",
             "The next 12 months: full and new moons, meteor showers, seasons and space days. Green = a meteor shower with no moonlight in the way.",
             "Keyingi 12 oy: to‘lin va yangi oylar, yulduz yomg‘irlari, fasllar va kosmos kunlari. Yashil — Oy xalaqit bermaydigan yulduz yomg‘iri.",
             "Следующие 12 месяцев: полнолуния и новолуния, звездопады, сезоны и космические даты. Зелёным — звездопад без мешающей Луны."),
})


def _sky_url(lang):
    return ("https://virtualsky.lco.global/embed/index.html?longitude=59.61&latitude=42.78&projection=stereo&az=180"
            "&constellations=true&constellationlabels=true&showplanets=true&showplanetlabels=true&showstarlabels=true"
            "&gridlines_az=true&live=true&keyboard=false&lang=" + ("ru" if lang == "ru" else "en"))


_TLE = []


def _tle():
    # latest orbit elements, fetched once per build (GitHub Actions can reach CelesTrak); the page fetches fresh ones
    # itself and only falls back to these
    if not _TLE:
        try:
            import urllib.request
            with urllib.request.urlopen("https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=TLE", timeout=8) as r:
                ls = [x.strip() for x in r.read().decode().strip().splitlines()]
            _TLE.append([ls[-2], ls[-1]] if len(ls) >= 2 and ls[-2].startswith("1 25544") and ls[-1].startswith("2 25544") else None)
        except Exception:
            _TLE.append(None)
    return _TLE[0]


def _data(i, lang):
    js = {k: v[i] for k, v in J.items()}
    js["ph"] = {k: v[i] for k, v in PH.items()}
    js["pl"] = {k: v[i] for k, v in PL.items()}
    js["se"] = {k: v[0][i] for k, v in SE.items()}
    js["se_p"] = {k: v[1][i] for k, v in SE.items()}
    js["q"] = {k: v[i] for k, v in Q.items()}
    return json.dumps({"t": js, "lang": lang, "key": APOD_KEY, "mon": MON[i], "monf": MONF[i], "wd": WD[i], "dir": DIR[i], "dir4": DIR4[i], "pc": PCOL, "sic": SIC,
                       "met": [[m[0][i], m[1], m[2], m[3]] for m in MET], "days": [[d[0][i], d[1], d[2], d[3], d[4][i]] for d in SDAYS],
                       "sky": _sky_url(lang), "tle": _tle()}, ensure_ascii=False, separators=(",", ":"))


def _more(sub, i, href, t):
    chips = "".join(f'<a class="spc-chip{" on" if p[0] == sub else ""}" href="{href(p[0])}">{p[1]} {p[3][i]}</a>' for p in PAGES)
    return f'<nav class="spc-more" aria-label="{t["more_h"]}"><a class="spc-chip home" href="{href(SUB)}">🔭 {T["h"][i]}</a>{chips}</nav>'


def _map(t):
    return (f'<div class="spc-map" id="spcMap"><svg viewBox="0 0 360 180" role="img" aria-label="{t["iss_h"]}"><rect width="360" height="180" class="spc-sea"/>'
            f'<path class="spc-land" d="{LAND}"/><path id="spcNight" class="spc-night" d=""/>'
            f'<path id="spcNext" class="spc-next" d=""/><path id="spcTrail" class="spc-trail" d=""/>'
            f'<circle cx="239.61" cy="47.22" r="2.6" class="spc-home"/>'
            f'<g id="spcIss" style="display:none"><circle r="5" class="spc-halo"/><rect x="-4.5" y="-1" width="9" height="2" rx=".5" fill="#e2e8f0"/><rect x="-1.4" y="-2" width="2.8" height="4" rx=".6" fill="#ef4444"/></g>'
            f'</svg></div><div class="spc-iss" id="spcIssSt"></div><p class="spc-note" id="spcIssNote" role="status" aria-live="polite"></p>')


def body(sub, i, lang, up, href):
    t = {k: v[i] for k, v in T.items()}
    sat = f'<script src="{up}files/vendor/satellite.min.js"></script>'
    tail = f'<script>var SPD={_data(i, lang)};</script>'
    model = f'<script>{MODEL}</script>'
    app = f'<script>{APP}</script>'
    nojs = f'<noscript><p>{t["nojs"]}</p></noscript>'
    if sub == SUB:
        head = f'<div class="gmhero spc-hero"><span class="gmkick">🔭 {t["kick"]}</span><h2>{t["h"]}</h2><p>{t["p"]}</p></div>'
        glance = (f'<section class="spc-sec"><h2>👀 {t["glance_h"]}</h2>{nojs}<div class="spc-glance" id="spcGlance">'
                  f'<a class="spc-g" id="spcGMoon" href="{href("space/tonight/")}"></a><a class="spc-g" id="spcGSun" href="{href("space/tonight/")}"></a>'
                  f'<a class="spc-g iss" id="spcGIss" href="{href("space/iss/")}"><div><span class="spc-lab">🛰️ {J["iss_g"][i]}</span><b>…</b></div></a>'
                  f'<a class="spc-g" id="spcGEv" href="{href("space/events/")}"></a></div></section>')
        cards = "".join(f'<a class="gmcard on{" big" if p[0] in ("space/iss/", "space/aral/", "space/careers/") else ""}" href="{href(p[0])}" style="--c:{p[2]}"><div class="gmic" style="--c:{p[2]}">{p[1]}</div>'
                        f'<div class="gmtx"><h3>{p[3][i]}</h3><p>{p[4][i]}</p><span class="btn p gmbtn">→ {J["open"][i]}</span></div></a>' for p in PAGES)
        explore = f'<section class="spc-sec"><h2>🧭 {t["explore_h"]}</h2><div class="gmgrid">{cards}</div></section>'
        if OBS:
            oc = "".join(
                f'<figure class="spc-ob">' + (f'<img src="{up}photos/space/{ph}" alt="{tx[i]}" loading="lazy">' if ph else "")
                + f'<figcaption><b>{nm}, {cl}</b><small>{d}</small><span>{tx[i]}</span></figcaption></figure>' for d, nm, cl, tx, ph in OBS)
            obs = f'<div class="spc-obs">{oc}</div><p class="spc-soft">📷 {t["obs_empty"].split("! ", 1)[-1]}</p>'
        else:
            obs = f'<div class="gmidea"><span>📷</span><div><p>{t["obs_empty"]}</p><p class="spc-soft">💡 {t["obs_tip"]}</p></div></div>'
        obs = f'<section class="spc-sec"><h2>🧑‍🚀 {t["obs_h"]}</h2>{obs}</section>'
        links = "".join(f'<a class="spc-ln" href="{u}" target="_blank" rel="noopener"><span>{ic}</span><div><b>{n}</b><small>{d[i]}</small></div></a>' for u, ic, n, d in LINKS)
        links += (f'<a class="spc-ln" href="{href("lab/")}"><span>🔬</span><div><b>{t["lab"]}</b></div></a>'
                  f'<a class="spc-ln" href="{href("games/space/")}"><span>🪐</span><div><b>{t["games"]}</b></div></a>')
        learn = f'<section class="spc-sec"><h2>📚 {t["learn_h"]}</h2><div class="spc-links">{links}</div></section>'
        return head + glance + explore + obs + learn + tail + sat + model + app
    more = _more(sub, i, href, t)
    if sub == "space/tonight/":
        inner = (f'<section class="spc-sec"><div class="spc-top"><h2>🌙 {t["sky_h"]}: <span id="spcDayLab"></span></h2>'
                 f'<div class="spc-ctl"><button type="button" class="spc-b" id="spcToday">{t["today"]}</button><button type="button" class="spc-b" id="spcTom">{t["tom"]}</button>'
                 f'<input type="date" id="spcDate" aria-label="{t["date"]}"></div></div>'
                 f'{nojs}<div class="spc-sky" id="spcSky"></div><p class="spc-soft">🕒 {t["times"]}</p></section>')
        return inner + more + tail + model + app
    if sub == "space/iss/":
        how = "".join(f"<li>{x}</li>" for x in t["how"])
        inner = (f'<section class="spc-sec"><h2>🛰️ {t["pass_h"]}</h2><p>{t["pass_p"]}</p>{nojs}'
                 f'<div class="spc-pc" id="spcPass" aria-live="polite"><p class="spc-soft">{t["calc"]}</p></div>'
                 f'<div class="spc-plh"><b id="spcCount"></b><label class="spc-tg"><input type="checkbox" id="spcAll"> {t["show_all"]}</label></div>'
                 f'<ul class="spc-pl" id="spcPasses"></ul><p class="spc-soft" id="spcTle"></p></section>'
                 f'<div class="spc-two"><section class="spc-box"><h3>🔭 {t["how_h"]}</h3><ul>{how}</ul></section>'
                 f'<section class="spc-box"><h3>❓ {t["why_h"]}</h3><p>{t["why_p"]}</p></section></div>'
                 f'<section class="spc-sec"><h2>🌍 {t["live_h"]}</h2><p>{t["iss_p"]}</p>{_map(t)}'
                 f'<p><a href="https://spotthestation.nasa.gov/" target="_blank" rel="noopener">👀 {t["iss_spot"]} →</a></p></section>')
        return inner + more + tail + sat + model + app
    if sub == "space/picture/":
        inner = (f'<section class="spc-sec"><div class="spc-top"><h2>📸 {t["apod_h"]}</h2><div class="spc-ctl">'
                 f'<button type="button" class="spc-b" id="spcApodPrev">{t["prev"]}</button><button type="button" class="spc-b" id="spcApodNext">{t["next"]}</button></div></div>'
                 f'{nojs}<div class="spc-apod" id="spcApod"><p class="spc-soft">{t["apod_load"]}</p></div></section>')
        return inner + more + tail + model + app
    if sub == "space/star-map/":
        inner = (f'<section class="spc-sec"><h2>✨ {t["star_h"]}</h2><p>{t["star_p"]}</p>{nojs}<div class="spc-stars on" id="spcStars"></div>'
                 f'<p class="spc-soft">{t["star_alt"]} <a href="https://stellarium-web.org/" target="_blank" rel="noopener">Stellarium Web</a></p></section>')
        return inner + more + tail + model + app
    if sub == CONST.SUB:
        return CONST.body(i, lang, up, href, more, _sys.modules[__name__])
    if sub == MOONCAL.SUB:
        return MOONCAL.body(i, lang, up, href, more, _sys.modules[__name__])
    if sub == WEIGHT.SUB:
        return WEIGHT.body(i, lang, up, href, more)
    if sub == CAREERS.SUB:
        return CAREERS.body(i, lang, up, href, more)
    if sub == ARAL.SUB:
        return ARAL.body(i, lang, up, href, more)
    if sub == "space/events/":
        inner = (f'<section class="spc-sec"><h2>📅 {PNAME[sub][i]}</h2><p>{t["ev_p12"]}</p>{nojs}<ul class="spc-ev" id="spcEv" data-days="366"></ul>'
                 f'<p class="spc-soft">🕒 {t["times"]}</p></section>')
        return inner + more + tail + model + app
    return ""
