# Space quiz (games/space/): 60-second game on the shared quiz engine (quizkit.py), three modes:
#   sp-solar   the planets (drawn planets, order from the Sun, sizes, clues)
#   sp-sky     stars, the Moon and the sky (drawn Moon phases + facts)
#   sp-explore space exploration and Uzbekistan in space (facts)
# Below the game: a "Planet explorer" strip (tap a planet → facts). Leaderboard ids: portal/sql/46-game-space.sql.
# Facts: each is (question, right answer, three wrong answers); a text is either one string (same in all
# languages) or L(kaa, en, uz, ru).
import json as _j
import quizkit as QK

L = lambda a, b, c, d: (a, b, c, d)
TX = lambda x, i: x if isinstance(x, str) else x[i]

SPACE = dict(sub="games/space/",
  name=L("Kosmos viktorinası", "Space quiz", "Kosmos viktorinasi", "Космическая викторина"),
  desc=L("Planetalar, juldızlar, Ay hám kosmos tariyxı: 60 sekundlıq oyın, 3 rejim, klasslar reytingi hám planetalar atlası.",
         "Planets, stars, the Moon and the story of space travel: a 60-second game with 3 modes, a class leaderboard and a planet explorer.",
         "Sayyoralar, yulduzlar, Oy va kosmos tarixi: 60 soniyalik o‘yin, 3 rejim, sinflar reytingi va sayyoralar atlasi.",
         "Планеты, звёзды, Луна и история космонавтики: 60-секундная игра, 3 режима, рейтинг классов и атлас планет."))
_G = dict(id="space", modes=[
  ("sp-solar", L("Planetalar", "The planets", "Sayyoralar", "Планеты"), L("Planetalar", "Planets", "Sayyoralar", "Планеты"),
   L("Súwretten planetanı tap, tártibi, ólshemi hám ózgeshelikleri", "Name the planet from its picture, order, size and features", "Rasmdan sayyorani top, tartibi, o‘lchami va xususiyatlari", "Узнай планету по рисунку, порядку, размеру и признакам")),
  ("sp-sky", L("Juldızlar hám Ay", "Stars & the Moon", "Yulduzlar va Oy", "Звёзды и Луна"), L("Aspan", "Sky", "Osmon", "Небо"),
   L("Ay fazaları, juldızlar, tutılıwlar hám juldız jawınları", "Moon phases, stars, eclipses and meteor showers", "Oy fazalari, yulduzlar, tutilishlar va yulduz yomg‘irlari", "Фазы Луны, звёзды, затмения и звездопады")),
  ("sp-explore", L("Kosmosqa saparlar", "Space exploration", "Kosmosga sayohatlar", "Покорение космоса"), L("Tariyx", "History", "Tarix", "История"),
   L("Birinshi kosmonavtlar, Ay, stanciyalar hám Ózbekstan kosmosta", "First cosmonauts, the Moon, space stations and Uzbekistan in space", "Birinchi kosmonavtlar, Oy, stansiyalar va O‘zbekiston kosmosda", "Первые космонавты, Луна, станции и Узбекистан в космосе"))],
  share=L("Men «Kosmos viktorinası»nda 60 sekundta {n} durıs juwap berdim ({m}). Sen she?", "I got {n} right in 60 seconds in the Space quiz ({m}). Can you beat me?",
          "Men «Kosmos viktorinasi»da 60 soniyada {n} ta to‘g‘ri javob berdim ({m}). Sen-chi?", "Я дал {n} верных ответов за 60 секунд в «Космической викторине» ({m}). А ты?"))

# ---------------------------------------------------------------- planets
# key, name, distance from the Sun (million km), diameter (km), day length, clues
PLANETS = [
 ("mercury", L("Merkuriy", "Mercury", "Merkuriy", "Меркурий"), 58, 4879, L("59 Jer kúni", "59 Earth days", "59 Yer kuni", "59 земных суток"),
  [L("Quyashqa eń jaqın planeta", "The planet closest to the Sun", "Quyoshga eng yaqin sayyora", "Ближайшая к Солнцу планета"),
   L("Quyash sistemasınıń eń kishi planetası", "The smallest planet in the Solar System", "Quyosh tizimining eng kichik sayyorasi", "Самая маленькая планета Солнечной системы")]),
 ("venus", L("Venera", "Venus", "Venera", "Венера"), 108, 12104, L("243 Jer kúni", "243 Earth days", "243 Yer kuni", "243 земных суток"),
  [L("Eń ıssı planeta — qalıń atmosferası ıssılıqtı uslap turadı", "The hottest planet — its thick air traps the heat", "Eng issiq sayyora — qalin atmosferasi issiqlikni ushlab turadi", "Самая горячая планета — плотная атмосфера держит тепло"),
   L("Onda bir kún bir jıldan uzın hám ol keri baǵdarda aylanadı", "Its day is longer than its year, and it spins backwards", "Unda bir kun bir yildan uzun va u teskari aylanadi", "Её сутки длиннее года, и она вращается в обратную сторону"),
   L("Keshki hám tańǵı «juldız» dep atalatuǵın planeta", "Called the “morning star” or “evening star”", "«Tong yulduzi» va «shom yulduzi» deb ataladigan sayyora", "Её называют «утренней» и «вечерней звездой»")]),
 ("earth", L("Jer", "Earth", "Yer", "Земля"), 150, 12742, L("24 saat", "24 hours", "24 soat", "24 часа"),
  [L("Ómir bar ekenin bilgen jalǵız planeta", "The only planet known to have life", "Hayot borligi ma’lum bo‘lgan yagona sayyora", "Единственная планета, где известна жизнь"),
   L("Betinde suyıq suw okeanları bar planeta", "The planet with oceans of liquid water on its surface", "Sirtida suyuq suv okeanlari bor sayyora", "Планета с океанами жидкой воды на поверхности")]),
 ("mars", L("Mars", "Mars", "Mars", "Марс"), 228, 6779, L("24,6 saat", "24.6 hours", "24,6 soat", "24,6 часа"),
  [L("«Qızıl planeta»", "The “Red Planet”", "«Qizil sayyora»", "«Красная планета»"),
   L("Quyash sistemasınıń eń biyik vulkanı — Olimp tawı usı jerde", "Home of Olympus Mons, the tallest volcano in the Solar System", "Quyosh tizimining eng baland vulqoni — Olimp tog‘i shu yerda", "Здесь гора Олимп — самый высокий вулкан Солнечной системы"),
   L("Eki kishkene joldası bar: Fobos hám Deymos", "Has two small moons, Phobos and Deimos", "Ikki kichik yo‘ldoshi bor: Fobos va Deymos", "Два маленьких спутника: Фобос и Деймос")]),
 ("jupiter", L("Yupiter", "Jupiter", "Yupiter", "Юпитер"), 778, 139820, L("10 saat", "10 hours", "10 soat", "10 часов"),
  [L("Quyash sistemasınıń eń úlken planetası", "The largest planet in the Solar System", "Quyosh tizimining eng katta sayyorasi", "Самая большая планета Солнечной системы"),
   L("Úlken Qızıl Daq — Jerden de úlken boran", "Its Great Red Spot is a storm bigger than Earth", "Katta Qizil Dog‘ — Yerdan ham katta bo‘ron", "Большое Красное Пятно — буря больше Земли"),
   L("Io, Evropa, Ganimed hám Kallisto onıń joldasları", "Io, Europa, Ganymede and Callisto are its moons", "Io, Yevropa, Ganimed va Kallisto uning yo‘ldoshlari", "Ио, Европа, Ганимед и Каллисто — его спутники")]),
 ("saturn", L("Saturn", "Saturn", "Saturn", "Сатурн"), 1430, 116460, L("10,7 saat", "10.7 hours", "10,7 soat", "10,7 часа"),
  [L("Eń jarqın hám úlken saqıynaları bar planeta", "The planet with the biggest, brightest rings", "Eng yorqin va katta halqalari bor sayyora", "Планета с самыми большими и яркими кольцами"),
   L("Tıǵızlıǵı suwdan kem — úlken vannada qalqıp júrer edi", "Less dense than water — it would float in a giant bath", "Zichligi suvdan kam — katta vannada suzib yurardi", "Плотность меньше воды — плавала бы в огромной ванне"),
   L("Onıń eń úlken joldası — Titan", "Its largest moon is Titan", "Uning eng katta yo‘ldoshi — Titan", "Его крупнейший спутник — Титан")]),
 ("uranus", L("Uran", "Uranus", "Uran", "Уран"), 2870, 50724, L("17 saat", "17 hours", "17 soat", "17 часов"),
  [L("Qaptalında jatıp aylanadı — ońı 98° qıyalanǵan", "Rolls around the Sun on its side — tilted about 98°", "Yonboshlab aylanadi — o‘qi 98° qiya", "Вращается «лёжа на боку» — ось наклонена на 98°"),
   L("1781-jılı Uilyam Gershel teleskop penen tapqan planeta", "Found with a telescope by William Herschel in 1781", "1781-yilda Uilyam Gershel teleskop bilan topgan sayyora", "Открыта в телескоп Уильямом Гершелем в 1781 году")]),
 ("neptune", L("Neptun", "Neptune", "Neptun", "Нептун"), 4500, 49244, L("16 saat", "16 hours", "16 soat", "16 часов"),
  [L("Quyashtan eń alıs planeta", "The planet farthest from the Sun", "Quyoshdan eng uzoq sayyora", "Самая далёкая от Солнца планета"),
   L("Quyash sistemasındaǵı eń kúshli samallar usı jerde", "Has the strongest winds in the Solar System", "Quyosh tizimidagi eng kuchli shamollar shu yerda", "Здесь самые сильные ветры Солнечной системы")]),
]


def _planet(k, size=150):
    """A small drawing of each planet (SVG, 200×200 viewBox)."""
    g = {"mercury": ("#d6d3d1", "#57534e"), "venus": ("#fde68a", "#b45309"), "earth": ("#60a5fa", "#1e3a8a"), "mars": ("#fb923c", "#7c2d12"),
         "jupiter": ("#fde3c2", "#9a5b2e"), "saturn": ("#fde68a", "#a16207"), "uranus": ("#a5f3fc", "#0e7490"), "neptune": ("#60a5fa", "#1e3a8a")}[k]
    gid = "pg" + k
    s = (f'<svg class="sq-pl" viewBox="0 0 200 200" width="{size}" height="{size}" aria-hidden="true"><defs>'
         f'<radialGradient id="{gid}" cx="38%" cy="35%" r="70%"><stop offset="0" stop-color="{g[0]}"/><stop offset="1" stop-color="{g[1]}"/></radialGradient>'
         f'<clipPath id="c{gid}"><circle cx="100" cy="100" r="{70 if k != "saturn" else 52}"/></clipPath></defs>')
    r = 70
    if k == "saturn":
        r = 52
        s += '<ellipse cx="100" cy="100" rx="96" ry="26" fill="none" stroke="#e7d3a3" stroke-width="10" opacity=".85" transform="rotate(-18 100 100)"/>'
    if k == "uranus":
        s += '<ellipse cx="100" cy="100" rx="16" ry="92" fill="none" stroke="#cffafe" stroke-width="3" opacity=".55" transform="rotate(8 100 100)"/>'
    s += f'<circle cx="100" cy="100" r="{r}" fill="url(#{gid})"/><g clip-path="url(#c{gid})">'
    if k == "jupiter":
        for y, h, c in ((52, 10, "#c08457"), (70, 8, "#e9c9a0"), (88, 12, "#b9774a"), (112, 9, "#d9a77a"), (130, 11, "#b07148"), (150, 8, "#d8b48c")):
            s += f'<rect x="20" y="{y}" width="160" height="{h}" fill="{c}" opacity=".75"/>'
        s += '<ellipse cx="128" cy="124" rx="17" ry="10" fill="#b4472f"/>'
    elif k == "saturn":
        for y, h in ((70, 6), (86, 8), (104, 6), (120, 9)):
            s += f'<rect x="40" y="{y}" width="120" height="{h}" fill="#d6b16a" opacity=".55"/>'
    elif k == "earth":
        s += ('<path d="M58 70c14-12 30-8 36 4s-6 22-16 26-8 18-20 18-20-14-14-28 4-12 14-20z" fill="#22c55e"/>'
              '<path d="M112 58c18-4 34 6 40 20s-4 26-14 24-16 10-26 2-6-22 0-28-12-14 0-18z" fill="#16a34a"/>'
              '<path d="M104 128c12-4 26 2 30 12s-8 20-20 18-18-8-18-16 0-12 8-14z" fill="#22c55e"/>'
              '<path d="M40 82c30-8 60-30 120-20M30 120c40 4 70-10 130 6" stroke="#fff" stroke-width="7" fill="none" opacity=".5" stroke-linecap="round"/>')
    elif k == "mars":
        s += ('<path d="M60 90c16-10 30 0 40-6s24-4 30 6-10 16-26 16-34 4-44-16z" fill="#9a3412" opacity=".55"/>'
              '<path d="M86 132c12-6 30-2 36 6s-14 12-26 10-18-10-10-16z" fill="#9a3412" opacity=".45"/>'
              '<ellipse cx="100" cy="34" rx="28" ry="8" fill="#fff" opacity=".85"/>')
    elif k == "mercury":
        for x, y, rr in ((80, 80, 10), (120, 70, 7), (110, 120, 13), (70, 125, 6), (140, 108, 5), (95, 100, 4)):
            s += f'<circle cx="{x}" cy="{y}" r="{rr}" fill="#78716c" opacity=".5"/>'
    elif k == "venus":
        s += '<path d="M30 90c40-20 80 20 140-6M30 120c40-16 90 16 140-4" stroke="#fef3c7" stroke-width="12" fill="none" opacity=".45" stroke-linecap="round"/>'
    elif k == "neptune":
        s += '<path d="M30 80c50-10 90 10 140 0" stroke="#bfdbfe" stroke-width="5" fill="none" opacity=".45"/><ellipse cx="118" cy="116" rx="14" ry="8" fill="#1e3a8a" opacity=".8"/>'
    elif k == "uranus":
        s += '<rect x="30" y="90" width="140" height="6" fill="#cffafe" opacity=".25"/>'
    s += f'</g><circle cx="100" cy="100" r="{r}" fill="none" stroke="rgba(255,255,255,.25)"/>'
    if k == "saturn":
        s += '<path d="M10 118 A96 26 -18 0 0 190 64" fill="none" stroke="#e7d3a3" stroke-width="10" opacity=".9" transform="rotate(0 100 100)" clip-path="none"/>'
    return s + "</svg>"


# ---------------------------------------------------------------- facts
SKY = [
 (L("Quyash degenimiz ne?", "What is the Sun?", "Quyosh nima?", "Что такое Солнце?"), L("Juldız", "A star", "Yulduz", "Звезда"),
  L("Planeta", "A planet", "Sayyora", "Планета"), L("Kometa", "A comet", "Kometa", "Комета"), L("Joldas", "A moon", "Yo‘ldosh", "Спутник")),
 (L("Quyashtan keyin bizge eń jaqın juldız qaysı?", "Which star is closest to us after the Sun?", "Quyoshdan keyin bizga eng yaqin yulduz qaysi?", "Какая звезда ближе всех к нам после Солнца?"),
  L("Proksima Kentavra", "Proxima Centauri", "Proksima Sentavra", "Проксима Центавра"), L("Sirius", "Sirius", "Sirius", "Сириус"), L("Qutıp juldızı", "Polaris", "Qutb yulduzi", "Полярная звезда"), L("Betelgeyze", "Betelgeuse", "Betelgeyze", "Бетельгейзе")),
 (L("Quyash nurı Jerge shama menen qansha waqıtta jetedi?", "About how long does sunlight take to reach Earth?", "Quyosh nuri Yerga taxminan qancha vaqtda yetadi?", "За сколько примерно свет Солнца доходит до Земли?"),
  L("8 minut", "8 minutes", "8 daqiqa", "8 минут"), L("8 sekund", "8 seconds", "8 soniya", "8 секунд"), L("8 saat", "8 hours", "8 soat", "8 часов"), L("8 kún", "8 days", "8 kun", "8 дней")),
 (L("Arqa tárepti kórsetetuǵın juldız qalay ataladı?", "Which star shows the way north?", "Shimolni ko‘rsatadigan yulduz qanday ataladi?", "Какая звезда указывает на север?"),
  L("Qutıp juldızı", "Polaris (North Star)", "Qutb yulduzi", "Полярная звезда"), L("Sirius", "Sirius", "Sirius", "Сириус"), L("Vega", "Vega", "Vega", "Вега"), L("Rigel", "Rigel", "Rigel", "Ригель")),
 (L("Bizdiń galaktikamız qalay ataladı?", "What is our galaxy called?", "Bizning galaktikamiz qanday ataladi?", "Как называется наша галактика?"),
  L("Qus jolı (Somanshılar jolı)", "The Milky Way", "Somon yo‘li", "Млечный Путь"), L("Andromeda", "Andromeda", "Andromeda", "Андромеда"), L("Úshmúyeshlik", "Triangulum", "Uchburchak", "Треугольник"), L("Magellan bultı", "Magellanic Cloud", "Magellan buluti", "Магелланово Облако")),
 (L("«Jaqtılıq jılı» neni ólsheydi?", "What does a light-year measure?", "«Yorug‘lik yili» nimani o‘lchaydi?", "Что измеряет световой год?"),
  L("Aralıqtı", "Distance", "Masofani", "Расстояние"), L("Waqıttı", "Time", "Vaqtni", "Время"), L("Jarqınlıqtı", "Brightness", "Yorqinlikni", "Яркость"), L("Massanı", "Mass", "Massani", "Массу")),
 (L("Túngi aspandaǵı eń jarqın juldız qaysı?", "Which is the brightest star in the night sky?", "Tungi osmondagi eng yorqin yulduz qaysi?", "Самая яркая звезда ночного неба?"),
  L("Sirius", "Sirius", "Sirius", "Сириус"), L("Qutıp juldızı", "Polaris", "Qutb yulduzi", "Полярная звезда"), L("Vega", "Vega", "Vega", "Вега"), L("Betelgeyze", "Betelgeuse", "Betelgeyze", "Бетельгейзе")),
 (L("Quyash tutılıwı qashan boladı?", "When does a solar eclipse happen?", "Quyosh tutilishi qachon bo‘ladi?", "Когда бывает солнечное затмение?"),
  L("Ay Quyash penen Jerdiń arasınan ótkende", "When the Moon passes between the Sun and Earth", "Oy Quyosh bilan Yer orasidan o‘tganda", "Когда Луна проходит между Солнцем и Землёй"),
  L("Jer Quyash penen Aydıń arasında turǵanda", "When Earth is between the Sun and the Moon", "Yer Quyosh bilan Oy orasida turganda", "Когда Земля между Солнцем и Луной"),
  L("Quyashtı bult jawıp qalǵanda", "When clouds cover the Sun", "Quyoshni bulut to‘sib qolganda", "Когда Солнце закрывают облака"), L("Quyash suwıp qalǵanda", "When the Sun cools down", "Quyosh sovib qolganda", "Когда Солнце остывает")),
 (L("Ay tutılıwında Aydı ne qarańǵılatadı?", "What darkens the Moon in a lunar eclipse?", "Oy tutilishida Oyni nima qorong‘ilatadi?", "Что затемняет Луну при лунном затмении?"),
  L("Jerdiń sayası", "Earth’s shadow", "Yerning soyasi", "Тень Земли"), L("Quyashtıń sayası", "The Sun’s shadow", "Quyoshning soyasi", "Тень Солнца"), L("Bultlar", "Clouds", "Bulutlar", "Облака"), L("Mars", "Mars", "Mars", "Марс")),
 (L("Ay fazaları qansha kúnde tolıq aylanadı?", "How long does the Moon take to go through all its phases?", "Oy fazalari necha kunda to‘liq aylanadi?", "За сколько дней Луна проходит все фазы?"),
  L("Shama menen 29,5 kún", "About 29.5 days", "Taxminan 29,5 kun", "Около 29,5 суток"), L("7 kún", "7 days", "7 kun", "7 суток"), L("15 kún", "15 days", "15 kun", "15 суток"), L("365 kún", "365 days", "365 kun", "365 суток")),
 (L("Jılda máwsimler nege almasadı?", "Why do we have seasons?", "Yil fasllari nega almashadi?", "Почему меняются времена года?"),
  L("Jerdiń ońı qıyalanǵan", "Earth’s axis is tilted", "Yerning o‘qi qiya", "Ось Земли наклонена"), L("Jer Quyashqa jaqınlap-uzaqlaydı", "Earth gets closer to and farther from the Sun", "Yer Quyoshga yaqinlashib-uzoqlashadi", "Земля то ближе, то дальше от Солнца"),
  L("Ay sebepli", "Because of the Moon", "Oy sababli", "Из-за Луны"), L("Quyash kúshi ózgeredi", "The Sun changes its power", "Quyosh kuchi o‘zgaradi", "Солнце меняет мощность")),
 (L("Jer Quyashtı qansha waqıtta bir ret aylanadı?", "How long does Earth take to go round the Sun?", "Yer Quyoshni qancha vaqtda bir marta aylanadi?", "За сколько Земля облетает Солнце?"),
  L("Shama menen 365 kún", "About 365 days", "Taxminan 365 kun", "Около 365 суток"), L("24 saat", "24 hours", "24 soat", "24 часа"), L("30 kún", "30 days", "30 kun", "30 суток"), L("10 jıl", "10 years", "10 yil", "10 лет")),
 (L("Kometanıń quyrıǵı qay tárepke qaraydı?", "Which way does a comet’s tail point?", "Kometaning dumi qaysi tomonga qaraydi?", "Куда направлен хвост кометы?"),
  L("Quyashqa qarama-qarsı", "Away from the Sun", "Quyoshga teskari", "От Солнца"), L("Quyashqa qarap", "Towards the Sun", "Quyoshga qarab", "К Солнцу"), L("Jerge qarap", "Towards Earth", "Yerga qarab", "К Земле"), L("Hámme waqıt tómen", "Always downwards", "Doim pastga", "Всегда вниз")),
 (L("«Aqqan juldız» aslında ne?", "What is a “shooting star” really?", "«Uchar yulduz» aslida nima?", "Что такое «падающая звезда» на самом деле?"),
  L("Atmosferada janǵan meteor", "A meteor burning up in the air", "Atmosferada yongan meteor", "Метеор, сгорающий в атмосфере"), L("Qulaǵan juldız", "A falling star", "Qulagan yulduz", "Упавшая звезда"),
  L("Ushıp ketken joldas", "A satellite flying away", "Uchib ketgan yo‘ldosh", "Улетающий спутник"), L("Kometa", "A comet", "Kometa", "Комета")),
 (L("Dekabr ortasındaǵı kúshli juldız jawını qalay ataladı?", "Which strong meteor shower peaks in mid-December?", "Dekabr o‘rtasidagi kuchli yulduz yomg‘iri qanday ataladi?", "Какой сильный звездопад бывает в середине декабря?"),
  L("Geminidler", "Geminids", "Geminidlar", "Геминиды"), L("Perseidler", "Perseids", "Perseidlar", "Персеиды"), L("Liridler", "Lyrids", "Liridlar", "Лириды"), L("Orionidler", "Orionids", "Orionidlar", "Ориониды")),
 (L("Avgusttaǵı belgili juldız jawını qaysı?", "Which famous meteor shower comes in August?", "Avgustdagi mashhur yulduz yomg‘iri qaysi?", "Какой известный звездопад бывает в августе?"),
  L("Perseidler", "Perseids", "Perseidlar", "Персеиды"), L("Geminidler", "Geminids", "Geminidlar", "Геминиды"), L("Leonidler", "Leonids", "Leonidlar", "Леониды"), L("Kvadrantidler", "Quadrantids", "Kvadrantidlar", "Квадрантиды")),
 (L("Qaysı reńdegi juldızlar eń ıssı?", "Which colour of star is the hottest?", "Qaysi rangdagi yulduzlar eng issiq?", "Звёзды какого цвета самые горячие?"),
  L("Kók", "Blue", "Ko‘k", "Голубые"), L("Qızıl", "Red", "Qizil", "Красные"), L("Qızǵılt-sarı", "Orange", "To‘q sariq", "Оранжевые"), L("Sarı", "Yellow", "Sariq", "Жёлтые")),
 (L("Orion «belbewi» neshe juldızdan ibarat?", "How many stars make Orion’s Belt?", "Orion «kamari» nechta yulduzdan iborat?", "Сколько звёзд в Поясе Ориона?"), "3", "2", "5", "7"),
 (L("«Úlken Shómish» qaysı juldız toparınıń bólegi?", "The Big Dipper is part of which constellation?", "«Katta Cho‘mich» qaysi yulduz turkumining qismi?", "Большой Ковш — часть какого созвездия?"),
  L("Úlken Ayıw", "Ursa Major (Great Bear)", "Katta Ayiq", "Большая Медведица"), L("Orion", "Orion", "Orion", "Орион"), L("Kassiopeya", "Cassiopeia", "Kassiopeya", "Кассиопея"), L("Arıslan", "Leo", "Arslon", "Лев")),
 (L("Quyashtıń jası shama menen qansha?", "About how old is the Sun?", "Quyoshning yoshi taxminan qancha?", "Сколько примерно лет Солнцу?"),
  L("4,6 milliard jıl", "4.6 billion years", "4,6 milliard yil", "4,6 млрд лет"), L("4 600 jıl", "4,600 years", "4 600 yil", "4600 лет"), L("46 million jıl", "46 million years", "46 million yil", "46 млн лет"), L("460 milliard jıl", "460 billion years", "460 milliard yil", "460 млрд лет")),
 (L("Qus jolı galaktikasınıń orayında ne bar?", "What lies at the centre of the Milky Way?", "Somon yo‘li galaktikasining markazida nima bor?", "Что находится в центре Млечного Пути?"),
  L("Júdá úlken qara tesik", "A supermassive black hole", "Juda katta qora tuynuk", "Сверхмассивная чёрная дыра"), L("Quyash", "The Sun", "Quyosh", "Солнце"), L("Gigant planeta", "A giant planet", "Ulkan sayyora", "Гигантская планета"), L("Hesh nárse", "Nothing at all", "Hech narsa", "Ничего")),
]
EXPLORE = [
 (L("Kosmosqa ushqan birinshi adam kim?", "Who was the first person in space?", "Kosmosga uchgan birinchi inson kim?", "Кто первым полетел в космос?"),
  L("Yuriy Gagarin", "Yuri Gagarin", "Yuriy Gagarin", "Юрий Гагарин"), L("Nil Armstrong", "Neil Armstrong", "Nil Armstrong", "Нил Армстронг"), L("Aleksey Leonov", "Alexei Leonov", "Aleksey Leonov", "Алексей Леонов"), L("Djon Glenn", "John Glenn", "Jon Glenn", "Джон Гленн")),
 (L("Adam kosmosqa birinshi ret qaysı jılı ushtı?", "In which year did a person first fly into space?", "Inson kosmosga birinchi marta qaysi yili uchdi?", "В каком году человек впервые полетел в космос?"), "1961", "1957", "1969", "1975"),
 (L("Gagarinniń kosmos korabli qalay atalǵan?", "What was Gagarin’s spacecraft called?", "Gagarinning kosmik kemasi qanday atalgan?", "Как назывался корабль Гагарина?"),
  L("«Vostok-1»", "Vostok 1", "«Vostok-1»", "«Восток-1»"), L("«Soyuz-1»", "Soyuz 1", "«Soyuz-1»", "«Союз-1»"), L("«Apollon-1»", "Apollo 1", "«Apollon-1»", "«Аполлон-1»"), L("«Mir»", "Mir", "«Mir»", "«Мир»")),
 (L("Gagarin qaysı kosmodromnan ushtı?", "From which cosmodrome did Gagarin launch?", "Gagarin qaysi kosmodromdan uchdi?", "С какого космодрома стартовал Гагарин?"),
  L("Bayqońır", "Baikonur", "Boyqo‘ng‘ir", "Байконур"), L("Kanaveral murnı", "Cape Canaveral", "Kanaveral burni", "Мыс Канаверал"), L("Plesetsk", "Plesetsk", "Plesetsk", "Плесецк"), L("Vostochnıy", "Vostochny", "Vostochniy", "Восточный")),
 (L("Birinshi jasalma joldas qalay ataladı?", "What was the first artificial satellite?", "Birinchi sun’iy yo‘ldosh qanday ataladi?", "Как назывался первый искусственный спутник?"),
  L("«Sputnik-1»", "Sputnik 1", "«Sputnik-1»", "«Спутник-1»"), L("«Vostok-1»", "Vostok 1", "«Vostok-1»", "«Восток-1»"), L("«Eksplorer-1»", "Explorer 1", "«Eksplorer-1»", "«Эксплорер-1»"), L("«Xabbl»", "Hubble", "«Xabbl»", "«Хаббл»")),
 (L("Birinshi joldas qaysı jılı ushırıldı?", "In which year was the first satellite launched?", "Birinchi yo‘ldosh qaysi yili uchirildi?", "В каком году запустили первый спутник?"), "1957", "1961", "1945", "1969"),
 (L("Ayǵa birinshi bolıp qádem qoyǵan adam kim?", "Who was the first person to walk on the Moon?", "Oyga birinchi bo‘lib qadam qo‘ygan inson kim?", "Кто первым ступил на Луну?"),
  L("Nil Armstrong", "Neil Armstrong", "Nil Armstrong", "Нил Армстронг"), L("Bazz Oldrin", "Buzz Aldrin", "Bazz Oldrin", "Базз Олдрин"), L("Yuriy Gagarin", "Yuri Gagarin", "Yuriy Gagarin", "Юрий Гагарин"), L("Maykl Kollinz", "Michael Collins", "Maykl Kollinz", "Майкл Коллинз")),
 (L("Adamlar Ayǵa birinshi ret qaysı jılı qondı?", "In which year did people first land on the Moon?", "Odamlar Oyga birinchi marta qaysi yili qo‘ndi?", "В каком году люди впервые высадились на Луну?"), "1969", "1961", "1972", "1980"),
 (L("Ayda barlıǵı neshe adam júrdi?", "How many people have walked on the Moon?", "Oyda jami nechta odam yurgan?", "Сколько людей ходили по Луне?"), "12", "2", "6", "24"),
 (L("Kosmosqa ushqan birinshi hayal kim?", "Who was the first woman in space?", "Kosmosga uchgan birinchi ayol kim?", "Кто первая женщина в космосе?"),
  L("Valentina Tereshkova", "Valentina Tereshkova", "Valentina Tereshkova", "Валентина Терешкова"), L("Salli Rayd", "Sally Ride", "Salli Rayd", "Салли Райд"), L("Svetlana Savitskaya", "Svetlana Savitskaya", "Svetlana Savitskaya", "Светлана Савицкая"), L("Peggi Uitson", "Peggy Whitson", "Peggi Uitson", "Пегги Уитсон")),
 (L("Ashıq kosmosqa birinshi bolıp kim shıqtı?", "Who made the first spacewalk?", "Ochiq kosmosga birinchi bo‘lib kim chiqdi?", "Кто первым вышел в открытый космос?"),
  L("Aleksey Leonov", "Alexei Leonov", "Aleksey Leonov", "Алексей Леонов"), L("Yuriy Gagarin", "Yuri Gagarin", "Yuriy Gagarin", "Юрий Гагарин"), L("German Titov", "Gherman Titov", "German Titov", "Герман Титов"), L("Nil Armstrong", "Neil Armstrong", "Nil Armstrong", "Нил Армстронг")),
 (L("Orbitaǵa shıqqan birinshi haywan kim?", "Which animal was the first to orbit Earth?", "Orbitaga chiqqan birinchi hayvon kim?", "Какое животное первым вышло на орбиту?"),
  L("Layka iti", "Laika the dog", "Layka iti", "Собака Лайка"), L("Xem shimpanzesi", "Ham the chimp", "Xem shimpanzesi", "Шимпанзе Хэм"), L("Felisett pıshıǵı", "Félicette the cat", "Felisett mushugi", "Кошка Фелисетт"), L("Tasbaqa", "A tortoise", "Toshbaqa", "Черепаха")),
 (L("Xalıqaralıq kosmos stanciyası Jerdi qansha waqıtta aylanadı?", "How long does the ISS take to go round Earth?", "Xalqaro kosmik stansiya Yerni qancha vaqtda aylanadi?", "За сколько МКС облетает Землю?"),
  L("Shama menen 90 minut", "About 90 minutes", "Taxminan 90 daqiqa", "Около 90 минут"), L("24 saat", "24 hours", "24 soat", "24 часа"), L("1 hápte", "1 week", "1 hafta", "1 неделю"), L("10 minut", "10 minutes", "10 daqiqa", "10 минут")),
 (L("XKS Jerden shama menen qanday biyiklikte ushadı?", "About how high above Earth does the ISS fly?", "XKS Yerdan taxminan qanday balandlikda uchadi?", "На какой высоте примерно летает МКС?"), "400 km", "40 km", "4 000 km", "40 000 km"),
 (L("Ulıǵbek observatoriyası qaysı qalada?", "In which city is Ulugh Beg’s observatory?", "Ulug‘bek rasadxonasi qaysi shaharda?", "В каком городе обсерватория Улугбека?"),
  L("Samarqand", "Samarkand", "Samarqand", "Самарканд"), L("Buxara", "Bukhara", "Buxoro", "Бухара"), L("Xiywa", "Khiva", "Xiva", "Хива"), L("Tashkent", "Tashkent", "Toshkent", "Ташкент")),
 (L("1990-jılı ushırılǵan belgili kosmos teleskopı qaysı?", "Which famous space telescope was launched in 1990?", "1990-yilda uchirilgan mashhur kosmik teleskop qaysi?", "Какой знаменитый телескоп запустили в 1990 году?"),
  L("«Xabbl»", "Hubble", "«Xabbl»", "«Хаббл»"), L("«Djeyms Uebb»", "James Webb", "«Jeyms Uebb»", "«Джеймс Уэбб»"), L("«Kepler»", "Kepler", "«Kepler»", "«Кеплер»"), L("«Spitser»", "Spitzer", "«Spitser»", "«Спитцер»")),
 (L("2021-jılı ushırılǵan eń úlken kosmos teleskopı qaysı?", "Which is the big space telescope launched in 2021?", "2021-yilda uchirilgan eng katta kosmik teleskop qaysi?", "Какой большой космический телескоп запущен в 2021 году?"),
  L("«Djeyms Uebb»", "James Webb", "«Jeyms Uebb»", "«Джеймс Уэбб»"), L("«Xabbl»", "Hubble", "«Xabbl»", "«Хаббл»"), L("«Gersel»", "Herschel", "«Gershel»", "«Гершель»"), L("«Kepler»", "Kepler", "«Kepler»", "«Кеплер»")),
 (L("Adam jasaǵan eń alıstaǵı apparat qaysı?", "Which human-made object is farthest from Earth?", "Inson yasagan eng uzoqdagi apparat qaysi?", "Какой созданный человеком аппарат дальше всех от Земли?"),
  L("«Voyajer-1»", "Voyager 1", "«Voyajer-1»", "«Вояджер-1»"), L("«Xabbl»", "Hubble", "«Xabbl»", "«Хаббл»"), L("«Nyu Xorayzons»", "New Horizons", "«Nyu Xorayzons»", "«Новые горизонты»"), L("XKS", "The ISS", "XKS", "МКС")),
 (L("2021-jılı Marsqa qonǵan NASA marsxodı qaysı?", "Which NASA rover landed on Mars in 2021?", "2021-yilda Marsga qo‘ngan NASA marsoxodi qaysi?", "Какой марсоход NASA сел на Марс в 2021 году?"),
  L("«Perseverans»", "Perseverance", "«Perseverans»", "«Персеверанс»"), L("«Kyuriositi»", "Curiosity", "«Kyuriositi»", "«Кьюриосити»"), L("«Sodjorner»", "Sojourner", "«Sojorner»", "«Соджорнер»"), L("«Lunoxod-1»", "Lunokhod 1", "«Lunoxod-1»", "«Луноход-1»")),
 (L("1986–2001-jıllardaǵı belgili orbitalıq stanciya qaysı?", "Which famous space station orbited from 1986 to 2001?", "1986–2001-yillardagi mashhur orbital stansiya qaysi?", "Какая известная станция летала с 1986 по 2001 год?"),
  L("«Mir»", "Mir", "«Mir»", "«Мир»"), L("«Tyangun»", "Tiangong", "«Tyangun»", "«Тяньгун»"), L("«Skaylab»", "Skylab", "«Skaylab»", "«Скайлэб»"), L("XKS", "The ISS", "XKS", "МКС")),
 (L("Qıtaydıń kosmos stanciyası qalay ataladı?", "What is China’s space station called?", "Xitoyning kosmik stansiyasi qanday ataladi?", "Как называется китайская космическая станция?"),
  L("«Tyangun»", "Tiangong", "«Tyangun»", "«Тяньгун»"), L("«Mir»", "Mir", "«Mir»", "«Мир»"), L("«Salyut»", "Salyut", "«Salyut»", "«Салют»"), L("«Skaylab»", "Skylab", "«Skaylab»", "«Скайлэб»")),
 (L("2023-jılı Aydıń qubla polyusı janına birinshi bolıp qaysı mámleket qondı?", "Which country first landed near the Moon’s south pole, in 2023?", "2023-yilda Oyning janubiy qutbi yoniga birinchi bo‘lib qaysi davlat qo‘ndi?", "Какая страна первой села у южного полюса Луны в 2023 году?"),
  L("Indiya", "India", "Hindiston", "Индия"), L("Qıtay", "China", "Xitoy", "Китай"), L("Yaponiya", "Japan", "Yaponiya", "Япония"), L("AQSh", "USA", "AQSh", "США")),
 (L("Ózbekstannıń kosmos agentligi qalay ataladı?", "What is Uzbekistan’s space agency called?", "O‘zbekistonning kosmik agentligi qanday ataladi?", "Как называется космическое агентство Узбекистана?"),
  L("Ózbekkosmos", "Uzbekcosmos", "O‘zbekkosmos", "Узбеккосмос"), "NASA", L("Roskosmos", "Roscosmos", "Roskosmos", "Роскосмос"), "ESA"),
 (L("2028-jılı Samarqandta qanday xalıqaralıq ilaje ótedi?", "What will Samarkand host in 2028?", "2028-yilda Samarqandda qanday xalqaro tadbir o‘tadi?", "Что примет Самарканд в 2028 году?"),
  L("Xalıqaralıq astronavtika kongressi", "The International Astronautical Congress", "Xalqaro astronavtika kongressi", "Международный астронавтический конгресс"),
  L("Olimpiada oyınları", "The Olympic Games", "Olimpiada o‘yinlari", "Олимпийские игры"), L("Futbol boyınsha jáhán chempionatı", "The football World Cup", "Futbol bo‘yicha jahon chempionati", "Чемпионат мира по футболу"), "Expo"),
 (L("Ózbekstanda (Tashkent wálayatında) tuwılǵan, kosmosqa 5 ret ushqan kosmonavt kim?", "Which cosmonaut, born in Uzbekistan (Tashkent region), flew to space 5 times?", "O‘zbekistonda (Toshkent viloyatida) tug‘ilgan, kosmosga 5 marta uchgan kosmonavt kim?", "Какой космонавт, родившийся в Узбекистане (Ташкентская область), летал в космос 5 раз?"),
  L("Vladimir Djanibekov", "Vladimir Dzhanibekov", "Vladimir Jonibekov", "Владимир Джанибеков"), L("Yuriy Gagarin", "Yuri Gagarin", "Yuriy Gagarin", "Юрий Гагарин"), L("German Titov", "Gherman Titov", "German Titov", "Герман Титов"), L("Aleksey Leonov", "Alexei Leonov", "Aleksey Leonov", "Алексей Леонов")),
]
PHASES = [  # elongation (°) for the drawing, name
 (0, L("Jańa ay", "New moon", "Yangi oy", "Новолуние")), (45, L("Ósip baratırǵan oraq ay", "Waxing crescent", "O‘sayotgan o‘roq oy", "Растущий серп")),
 (90, L("Birinshi sherek", "First quarter", "Birinchi chorak", "Первая четверть")), (135, L("Ósip baratırǵan ay", "Waxing gibbous", "O‘sayotgan oy", "Растущая луна")),
 (180, L("Tolıq ay", "Full moon", "To‘lin oy", "Полнолуние")), (225, L("Kemip baratırǵan ay", "Waning gibbous", "Kamayayotgan oy", "Убывающая луна")),
 (270, L("Aqırǵı sherek", "Last quarter", "Oxirgi chorak", "Последняя четверть")), (315, L("Kemip baratırǵan oraq ay", "Waning crescent", "Kamayayotgan o‘roq oy", "Убывающий серп")),
]
T = {
 "kick": L("Oyın · Kosmos", "Game · Space", "O‘yin · Kosmos", "Игра · Космос"),
 "h": L("Kosmostı qanshelli jaqsı bilesiń?", "How well do you know space?", "Kosmosni qanchalik yaxshi bilasan?", "Насколько хорошо ты знаешь космос?"),
 "p": L("Planetalar, juldızlar, Ay hám kosmos tariyxı — 60 sekund, 3 rejim. Klasıń ushın ball jıyna!", "Planets, stars, the Moon and the history of space travel — 60 seconds, 3 modes. Score points for your class!",
        "Sayyoralar, yulduzlar, Oy va kosmos tarixi — 60 soniya, 3 rejim. Sinfing uchun ball to‘pla!", "Планеты, звёзды, Луна и история космонавтики — 60 секунд, 3 режима. Набирай очки для своего класса!"),
 "which": L("Bul qaysı planeta?", "Which planet is this?", "Bu qaysi sayyora?", "Что это за планета?"),
 "nth": L("Quyashtan {n}-planeta qaysı?", "Which planet is number {n} from the Sun?", "Quyoshdan {n}-sayyora qaysi?", "Какая планета {n}-я от Солнца?"),
 "closest": L("Bulardıń qaysısı Quyashqa eń jaqın?", "Which of these is closest to the Sun?", "Bularning qaysi biri Quyoshga eng yaqin?", "Какая из них ближе всех к Солнцу?"),
 "biggest": L("Bulardıń qaysısı eń úlken?", "Which of these is the biggest?", "Bularning qaysi biri eng katta?", "Какая из них самая большая?"),
 "clue": L("Qaysı planeta?", "Which planet?", "Qaysi sayyora?", "Какая планета?"),
 "phase": L("Aydıń bul fazası qalay ataladı?", "What is this phase of the Moon called?", "Oyning bu fazasi qanday ataladi?", "Как называется эта фаза Луны?"),
 "phase_n": L("(Arqa yarım shardan kórinisi)", "(as seen from the northern hemisphere)", "(shimoliy yarimshardan ko‘rinishi)", "(вид из северного полушария)"),
 "ex_h": L("Planetalar atlası", "Planet explorer", "Sayyoralar atlasi", "Атлас планет"),
 "ex_p": L("Planetanı bas — ol haqqında maǵlıwmatlar shıǵadı. Oyınnan aldın kórip shıq!", "Tap a planet to see its facts. Have a look before you play!",
           "Sayyorani bos — u haqida ma’lumotlar chiqadi. O‘yindan oldin ko‘rib chiq!", "Нажми на планету — появятся факты. Посмотри перед игрой!"),
 "pos": L("Quyashtan {n}-planeta", "Planet {n} from the Sun", "Quyoshdan {n}-sayyora", "{n}-я планета от Солнца"),
 "dist": L("Quyashqa shekem", "From the Sun", "Quyoshgacha", "До Солнца"), "mkm": L("mln km", "million km", "mln km", "млн км"),
 "diam": L("Diametri", "Diameter", "Diametri", "Диаметр"), "day": L("Bir kún", "One day", "Bir kun", "Сутки"),
 "vsE": L("Jerden {x} ese {w}", "{x}× {w} than Earth", "Yerdan {x} marta {w}", "в {x} раза {w} Земли"),
 "big": L("úlken", "bigger", "katta", "больше"), "small": L("kishi", "smaller", "kichik", "меньше"),
 "more": L("Kosmos múyeshine ót", "Go to the Space corner", "Kosmos burchagiga o‘t", "В уголок космоса"),
}


def body(i, classes, sb, href):
    t = {k: v[i] for k, v in T.items()}
    fx = lambda F: [[TX(x, i) for x in f] for f in F]
    data = dict(
        pl=[dict(k=k, n=n[i], c=[c[i] for c in cl], svg=_planet(k)) for k, n, d, dm, day, cl in PLANETS],
        sky=fx(SKY), ex=fx(EXPLORE), ph=[[e, n[i]] for e, n in PHASES],
        l={k: t[k] for k in ("which", "nth", "closest", "biggest", "clue", "phase", "phase_n")})
    hero = (f'<div class="mshero sq-hero"><span class="mskick">🪐 {t["kick"]}</span><h2>{t["h"]}</h2><p>{t["p"]}</p></div>')
    how = (L("Qalay oynaladı?", "How to play", "Qanday o‘ynaladi?", "Как играть")[i], [
        L("Atıńdı jaz, klasıńdı hám rejimdi tańla.", "Enter your name, choose your class and a mode.", "Ismingni yoz, sinfingni va rejimni tanla.", "Введи имя, выбери класс и режим.")[i],
        L("4 juwaptıń ishinen durısın bas — 60 sekundta múmkinshe kóp.", "Tap the right answer of 4 — as many as you can in 60 seconds.", "4 javob ichidan to‘g‘risini bos — 60 soniyada iloji boricha ko‘p.", "Выбери верный ответ из 4 — как можно больше за 60 секунд.")[i],
        L("Qátelesseń, durıs juwap jasıl bolıp kórinedi; aqırında qátelerdi tallaysań.", "If you’re wrong, the right answer turns green; review your mistakes at the end.",
          "Xato qilsang, to‘g‘ri javob yashil bo‘lib ko‘rinadi; oxirida xatolarni tahlil qilasan.", "При ошибке верный ответ подсветится зелёным; в конце — разбор ошибок.")[i],
        L("Aldın tómendegi «Planetalar atlası»n kórip shıq.", "Look through the Planet explorer below first.", "Avval pastdagi «Sayyoralar atlasi»ni ko‘rib chiq.", "Сначала загляни в «Атлас планет» ниже.")[i]])
    game = QK.body(i, _G, classes, sb, _JS, data, hero, how, href("games/"))
    # planet explorer (no script needed to read it; script makes it interactive)
    strip = "".join(f'<button type="button" class="sq-p" data-k="{n}" aria-pressed="{"true" if n == 2 else "false"}" style="--s:{s}">{_planet(k, 110)}<span>{nm[i]}</span></button>'
                    for n, (k, nm, d, dm, day, cl) in enumerate(PLANETS) for s in [(0.62 + 0.38 * (dm / 139820) ** 0.35)])
    cards = ""
    num = lambda v: f"{v:,}".replace(",", " ")
    for n, (k, nm, d, dm, day, cl) in enumerate(PLANETS):
        x = dm / 12742
        r = f"{(x if x >= 1 else 1 / x):.1f}"
        vs = "" if k == "earth" else t["vsE"].replace("{x}", r if i == 1 else r.replace(".", ",")).replace("{w}", t["big"] if x >= 1 else t["small"])
        facts = "".join(f"<li>{c[i]}</li>" for c in cl)
        cards += (f'<div class="sq-card" data-k="{n}"{"" if n == 2 else " hidden"}><div class="sq-cv">{_planet(k, 170)}</div><div class="sq-ct">'
                  f'<span class="sq-pos">{t["pos"].replace("{n}", str(n + 1))}</span><h3>{nm[i]}</h3>'
                  f'<div class="sq-nums"><div><small>{t["dist"]}</small><b>{num(d)} {t["mkm"]}</b></div>'
                  f'<div><small>{t["diam"]}</small><b>{num(dm)} km</b>{"<em>" + vs + "</em>" if vs else ""}</div>'
                  f'<div><small>{t["day"]}</small><b>{day[i]}</b></div></div><ul>{facts}</ul></div></div>')
    explore = (f'<section class="sq-ex"><h2>🔭 {t["ex_h"]}</h2><p class="sq-exp">{t["ex_p"]}</p>'
               f'<div class="sq-strip" role="toolbar"><span class="sq-sun" aria-hidden="true"></span>{strip}</div>{cards}'
               f'<p class="gmback"><a href="{href("space/")}">🔭 {t["more"]} →</a></p></section>'
               '<script>(function(){var b=document.querySelectorAll(".sq-p"),c=document.querySelectorAll(".sq-card");'
               'b.forEach(function(x){x.onclick=function(){var k=x.dataset.k;b.forEach(function(y){y.setAttribute("aria-pressed",y===x)});'
               'c.forEach(function(y){y.hidden=y.dataset.k!==k})}})})();</script>')
    # the planet drawings use gradient ids; the explorer repeats them, which is fine (same colours)
    return game + explore


_JS = r"""
function moon(e){var r=60,c=70,k=Math.cos(e*Math.PI/180),rx=Math.abs(k)*r,lit=e<180?1:0,term=(1-k)/2<.5?1-lit:lit;
 var d=e%360==0?'':'M'+c+' '+(c-r)+'A'+r+' '+r+' 0 0 '+lit+' '+c+' '+(c+r)+'A'+rx.toFixed(1)+' '+r+' 0 0 '+term+' '+c+' '+(c-r)+'Z';
 return '<svg class="sq-moon" viewBox="0 0 140 140" width="140" height="140" aria-hidden="true"><circle cx="70" cy="70" r="60" fill="#1e293b"/>'+(e%360==180?'<circle cx="70" cy="70" r="60" fill="#f6efcf"/>':'<path d="'+d+'" fill="#f6efcf"/>')+'<circle cx="70" cy="70" r="60" fill="none" stroke="rgba(148,163,184,.5)"/></svg>'}
function fact(F,q){var f=P(F),o=shuf([0,1,2,3]);return{k:f[0],p:'<div class="qzw sq-q">'+E(f[0])+'</div>',o:o.map(function(j){return E(f[1+j])}),a:o.indexOf(0),rq:E(f[0])}}
function four(x){var s=shuf(DATA.pl.map(function(v,i){return i}).filter(function(i){return i!=x})).slice(0,3);s.push(x);return shuf(s)}
function gen(m,q){var L=DATA.l,PL=DATA.pl;
 if(m=='sp-sky'){if(q%3==1){var ph=P(DATA.ph),o=opts(DATA.ph,ph,4,function(v){return v[1]});
   return{k:'ph'+ph[0],p:moon(ph[0])+'<div class="qzh">'+L.phase+' <small>'+L.phase_n+'</small></div>',o:o.map(function(v){return E(v[1])}),a:o.indexOf(ph),rq:moon(ph[0]).replace('width="140" height="140"','width="56" height="56"')}}
  return fact(DATA.sky,q)}
 if(m=='sp-explore')return fact(DATA.ex,q);
 var t=q%4,x=R(0,7);
 if(t==1){var o1=four(x);return{k:'pic'+x,p:PL[x].svg+'<div class="qzh">'+L.which+'</div>',o:o1.map(function(i){return E(PL[i].n)}),a:o1.indexOf(x),rq:PL[x].svg.replace('width="150" height="150"','width="60" height="60"')}}
 if(t==2){var o2=four(x);return{k:'nth'+x,p:'<div class="qzw sq-q">'+E(L.nth.replace('{n}',x+1))+'</div>',o:o2.map(function(i){return E(PL[i].n)}),a:o2.indexOf(x),rq:E(L.nth.replace('{n}',x+1))}}
 if(t==3){var s=shuf([0,1,2,3,4,5,6,7]).slice(0,4),big=q%8==3,ans=big?s.reduce(function(a,b){return DATA.size[b]>DATA.size[a]?b:a}):Math.min.apply(null,s);
  return{k:(big?'big':'cl')+s.slice().sort().join(''),p:'<div class="qzw sq-q">'+E(big?L.biggest:L.closest)+'</div>',o:s.map(function(i){return E(PL[i].n)}),a:s.indexOf(ans),rq:E(big?L.biggest:L.closest)}}
 var c=P(PL[x].c),o3=four(x);return{k:'c'+c,p:'<div class="qzw sq-q">'+E(c)+'</div><div class="qzh">'+L.clue+'</div>',o:o3.map(function(i){return E(PL[i].n)}),a:o3.indexOf(x),rq:E(c)}}
"""
_JS = _JS.replace("DATA.size", "[4879,12104,12742,6779,139820,116460,50724,49244]")
