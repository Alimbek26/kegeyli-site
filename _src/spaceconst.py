# Constellation of the month (space/constellations/), part of the Space corner, prefix cn-, styles in style.css.
# One constellation for each month (the one high in the Kegeyli evening sky), with a star chart drawn in the
# browser, step-by-step "star hopping" to find it, where to look tonight (all-sky dome with a time slider, worked
# out for Kegeyli with the Space corner MODEL), the story behind the name, things to see with binoculars and a
# "Name that constellation" quiz. Change a month or a text in CONS; star names are in NAMES (Hipparcos numbers).
# Star positions: _src/data/sky-stars.json, made by _src/data/make_sky_stars.py from d3-celestial (BSD 3-clause).
import json, os

SUB = "space/constellations/"
L = lambda a, b, c, d: (a, b, c, d)
_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "sky-stars.json")


def S(lat, ru):                      # a star name: the same Latin spelling in kaa/en/uz, Cyrillic in ru
    return (lat, lat, lat, ru)


NAMES = {
 11767: L("Temir qazıq", "Polaris", "Qutb yulduzi", "Полярная"), 54061: S("Dubhe", "Дубхе"), 53910: S("Merak", "Мерак"),
 58001: S("Phecda", "Фекда"), 59774: S("Megrez", "Мегрец"), 62956: S("Alioth", "Алиот"), 65378: S("Mizar", "Мицар"),
 67301: S("Alkaid", "Бенетнаш"), 65477: S("Alcor", "Алькор"),
 27989: L("Betelgeyze", "Betelgeuse", "Betelgeyze", "Бетельгейзе"), 24436: S("Rigel", "Ригель"), 25336: S("Bellatrix", "Беллатрикс"),
 27366: S("Saiph", "Саиф"), 26727: S("Alnitak", "Альнитак"), 26311: S("Alnilam", "Альнилам"), 25930: S("Mintaka", "Минтака"),
 32349: S("Sirius", "Сириус"), 33579: S("Adhara", "Адара"), 34444: S("Wezen", "Везен"),
 21421: S("Aldebaran", "Альдебаран"), 25428: S("Elnath", "Эльнат"),
 36850: S("Castor", "Кастор"), 37826: S("Pollux", "Поллукс"), 37279: S("Procyon", "Процион"),
 49669: S("Regulus", "Регул"), 57632: S("Denebola", "Денебола"), 50583: S("Algieba", "Альгиеба"),
 69673: S("Arcturus", "Арктур"), 72105: S("Izar", "Ицар"), 65474: S("Spica", "Спика"),
 80763: S("Antares", "Антарес"), 85927: S("Shaula", "Шаула"), 78401: S("Dschubba", "Дшубба"),
 91262: S("Vega", "Вега"), 92420: S("Sheliak", "Шелиак"), 93194: S("Sulafat", "Сулафат"), 97649: S("Altair", "Альтаир"),
 102098: S("Deneb", "Денеб"), 95947: S("Albireo", "Альбирео"), 100453: S("Sadr", "Садр"),
 113963: S("Markab", "Маркаб"), 113881: S("Scheat", "Шеат"), 1067: S("Algenib", "Альгениб"), 677: S("Alpheratz", "Альферац"),
 107315: S("Enif", "Эниф"), 5447: S("Mirach", "Мирах"),
 3179: S("Schedar", "Шедар"), 746: S("Caph", "Каф"), 4427: S("Navi", "Нави"), 6686: S("Ruchbah", "Рукбах"), 8886: S("Segin", "Сегин"),
 15863: S("Mirfak", "Мирфак"), 24608: L("Kapella", "Capella", "Kapella", "Капелла"),
}
EYE, BINO, SCOPE = "eye", "bino", "scope"

# month, key, abbr (lines id), colour, view [ra, dec, radius°], name, Latin, meaning, brightest star (hip, light years),
# story, local (our region), steps [(text, stars to ring, arrow through stars, dso to ring)], treasures [(name, ra, dec, tool, text)]
CONS = [
 dict(m=1, key="ori", ab="Ori", c="#60a5fa", view=[84, 3, 22], name=L("Orion", "Orion", "Orion", "Орион"), lat="Orion",
  mean=L("Ańshı", "The Hunter", "Ovchi", "Охотник"), star=(24436, 860),
  story=L("Grek ápsanalarında Orion — kúshli ańshı. Ol jer júzindegi barlıq haywanlardı awlay alaman dep maqtanadı, sonda oǵan qarsı kishkene Shayan jiberiledi. Olardı aspanda bir-birinen alısqa qoyadı: sonıń ushın Orion batısta batqanda, Shayan shıǵısta shıǵadı — olar hesh qashan birge kórinbeydi.",
              "In Greek stories Orion was a mighty hunter. He boasted that he could hunt every animal on Earth, so a small scorpion was sent against him. The two were put on opposite sides of the sky: when Orion sets in the west, the Scorpion rises in the east, and they are never seen together.",
              "Yunon afsonalarida Orion — kuchli ovchi. U yer yuzidagi barcha hayvonlarni ovlay olaman deb maqtangan, shunda unga qarshi kichkina Chayon yuborilgan. Ularni osmonda bir-biridan uzoqqa qo‘yishgan: shuning uchun Orion g‘arbda botganda, Chayon sharqdan chiqadi — ular hech qachon birga ko‘rinmaydi.",
              "В греческих мифах Орион — могучий охотник. Он хвастался, что добудет любого зверя на Земле, и против него послали маленького скорпиона. Их поместили в разные концы неба: когда Орион заходит на западе, Скорпион восходит на востоке — вместе их не увидеть."),
  local=L("Betelgeyze — qızǵılt «gigant» juldız: eger ol Quyashtıń ornında bolsa, Mars orbitasına shekem jetedi. Bir kúni ol supernova bolıp jarıladı — Jerge qáwipsiz, biraq kúndiz de kórinetuǵın jaqtı boladı.",
          "Betelgeuse is a red supergiant: put in place of the Sun, it would reach past the orbit of Mars. One day it will explode as a supernova — safe for Earth, but bright enough to see in daylight.",
          "Betelgeyze — qizg‘ish o‘ta gigant yulduz: Quyosh o‘rnida bo‘lsa, Mars orbitasigacha yetardi. Bir kun u o‘ta yangi yulduz bo‘lib portlaydi — Yer uchun xavfsiz, lekin kunduzi ham ko‘rinadigan darajada yorqin bo‘ladi.",
          "Бетельгейзе — красный сверхгигант: на месте Солнца он достал бы до орбиты Марса. Когда-нибудь он взорвётся как сверхновая — для Земли безопасно, но так ярко, что будет видно днём."),
  steps=[(L("Qubla tárepke qara. Bir qatarda turǵan úsh jaqtı juldızdı tap — bul Orionnıń belbewi.", "Face south. Find three bright stars in a short straight row — Orion’s Belt.", "Janubga qara. Bir qatorda turgan uchta yorqin yulduzni top — bu Orionning kamari.", "Повернись на юг. Найди три яркие звезды в короткий ровный ряд — Пояс Ориона."), [26727, 26311, 25930], [], None),
         (L("Belbewdiń ústinde shep tárepte qızǵılt Betelgeyze (iyini), tómende oń tárepte kók-aq Rigel (ayaǵı).", "Above-left of the Belt is orange-red Betelgeuse (his shoulder); below-right is blue-white Rigel (his foot).", "Kamarning tepasida chap tomonda qizg‘ish Betelgeyze (yelkasi), pastda o‘ng tomonda ko‘k-oq Rigel (oyog‘i).", "Над Поясом слева — красноватая Бетельгейзе (плечо), под ним справа — бело-голубой Ригель (нога)."), [27989, 24436, 25336, 27366], [], None),
         (L("Belbewden tómen úsh kishkene juldız — Qılısh. Onıń ortasındaǵı «dumanlı juldız» — Orion tumanlıǵı. Durbin menen qara!", "Below the Belt hang three faint stars — the Sword. The fuzzy “star” in its middle is the Orion Nebula. Try binoculars!", "Kamardan pastda uchta xira yulduz — Qilich. Uning o‘rtasidagi «tumanli yulduz» — Orion tumanligi. Durbin bilan qara!", "Под Поясом — три слабые звезды, Меч. «Туманная звезда» в середине — туманность Ориона. Посмотри в бинокль!"), [], [], "m42")],
  dso=[("m42", L("Orion tumanlıǵı (M42)", "Orion Nebula (M42)", "Orion tumanligi (M42)", "Туманность Ориона (M42)"), 83.82, -5.39, BINO,
        L("Jańa juldızlar tuwılıp atırǵan gaz bultı, 1 300 jaqtılıq jılı alısta.", "A cloud of gas where new stars are being born, 1,300 light years away.", "Yangi yulduzlar tug‘ilayotgan gaz buluti, 1 300 yorug‘lik yili uzoqlikda.", "Облако газа, где рождаются новые звёзды, в 1300 световых годах."))]),
 dict(m=2, key="cma", ab="CMa", c="#93c5fd", view=[96, -12, 24], name=L("Úlken Iyt", "Canis Major", "Katta It", "Большой Пёс"), lat="Canis Major",
  mean=L("Úlken iyt", "The Great Dog", "Katta it", "Большой пёс"), star=(32349, 8.6),
  story=L("Bul — Orionnıń ań iyti, ol aspanda iyesiniń izinen júredi. Siriustıń atı grekshe «jarqıraǵan, kúydiriwshi» degendi bildiredi. Áyyemgi Mısırda Sirius tańda birinshi márte kóringende Nil dáryası tasıydı dep kútken.",
          "This is Orion’s hunting dog, following its master across the sky. The name Sirius comes from the Greek for “glowing” or “scorching”. In ancient Egypt, Sirius appearing at dawn told people the Nile would soon flood.",
          "Bu — Orionning ov iti, u osmonda egasining ortidan yuradi. Sirius nomi yunoncha «charaqlagan, kuydiruvchi» degani. Qadimgi Misrda Sirius tongda birinchi marta ko‘ringanda Nil daryosi toshishini kutishgan.",
          "Это охотничий пёс Ориона, который идёт по небу за хозяином. Имя Сириус — от греческого «сверкающий, палящий». В Древнем Египте утреннее появление Сириуса предвещало разлив Нила."),
  local=L("Sirius — túngi aspandaǵı eń jaqtı juldız. Ol bar-joǵı 8,6 jaqtılıq jılı alısta — bul bizge eń jaqın juldızlardıń biri. Ol tómen turǵanda hawa onıń jaqtılıǵın kók, qızıl, jasıl reńlerge «oynatadı».",
          "Sirius is the brightest star in the night sky. It is only 8.6 light years away — one of our nearest stars. When it is low, the air makes it twinkle in blue, red and green.",
          "Sirius — tungi osmondagi eng yorqin yulduz. U atigi 8,6 yorug‘lik yili uzoqlikda — bizga eng yaqin yulduzlardan biri. Past turganda havo uning nurini ko‘k, qizil, yashil ranglarda «o‘ynatadi».",
          "Сириус — самая яркая звезда ночного неба. До него всего 8,6 светового года — это одна из ближайших к нам звёзд. Низко над горизонтом воздух заставляет его мерцать синим, красным и зелёным."),
  steps=[(L("Aldın Orionnıń belbewin tap (qubla tárepte).", "First find Orion’s Belt in the south.", "Avval Orionning kamarini top (janubda).", "Сначала найди Пояс Ориона на юге."), [26727, 26311, 25930], [], None),
         (L("Belbew boyınsha shepke hám tómenge dawam et — eń jaqtı juldızǵa kelesiń: Sirius.", "Follow the Belt down and to the left — it points to the brightest star of all: Sirius.", "Kamar bo‘ylab chapga va pastga davom et — eng yorqin yulduzga kelasan: Sirius.", "Продолжи линию Пояса влево вниз — она приведёт к самой яркой звезде: Сириусу."), [32349], [25930, 26727, 32349], None),
         (L("Siriustan tómende úshmúyeshlik juldızlar — iyttiń denesi hám quyrıǵı. Siriustıń astında durbin menen M41 juldız toparın kór.", "Below Sirius a triangle of stars makes the dog’s body and tail. Just under Sirius, binoculars show the star cluster M41.", "Siriusdan pastda uchburchak yulduzlar — itning tanasi va dumi. Sirius ostida durbin bilan M41 yulduz to‘dasini ko‘r.", "Под Сириусом треугольник звёзд — тело и хвост пса. Чуть ниже Сириуса в бинокль видно скопление M41."), [33579, 34444, 35904], [], "m41")],
  dso=[("m41", L("M41 juldız toparı", "Star cluster M41", "M41 yulduz to‘dasi", "Скопление M41"), 101.5, -20.73, BINO,
        L("Siriustan 4° tómende 100-den aslam juldız.", "Over 100 stars, 4° below Sirius.", "Siriusdan 4° pastda 100 dan ortiq yulduz.", "Более 100 звёзд в 4° под Сириусом."))]),
 dict(m=3, key="gem", ab="Gem", c="#fbbf24", view=[100, 18, 24], name=L("Egizekler", "Gemini", "Egizaklar", "Близнецы"), lat="Gemini",
  mean=L("Egizekler", "The Twins", "Egizaklar", "Близнецы"), star=(37826, 34),
  story=L("Grek ápsanasında Kastor hám Polluks — egiz aǵa-iniler. Polluks máńgi jasaytuǵın edi, Kastor bolsa joq. Kastor qaytıs bolǵanda Polluks óz máńgiligin aǵası menen bólisti — sonıń ushın olar aspanda qaptal-qaptal, máńgi birge.",
          "In the Greek story Castor and Pollux were twin brothers. Pollux was immortal and Castor was not. When Castor died, Pollux shared his immortality with him — so they stand side by side in the sky, together for ever.",
          "Yunon afsonasida Kastor va Polluks — egiz aka-ukalar. Polluks abadiy yashar edi, Kastor esa yo‘q. Kastor vafot etganda Polluks o‘z abadiyligini akasi bilan bo‘lishgan — shuning uchun ular osmonda yonma-yon, abadiy birga.",
          "В греческом мифе Кастор и Поллукс — братья-близнецы. Поллукс был бессмертен, а Кастор — нет. Когда Кастор погиб, Поллукс разделил с ним своё бессмертие — поэтому они навсегда стоят на небе рядом."),
  local=L("Egizekler — zodiak juldız toparı. Eski ózbek kalendarında olarǵa say ay «Javzo» dep atalǵan (arabsha «egizekler»).", "Gemini is a zodiac constellation. In the old Uzbek calendar its month was called “Javzo” (Arabic for the twins).",
          "Egizaklar — zodiak yulduz turkumi. Eski o‘zbek kalendarida unga mos oy «Javzo» deb atalgan (arabcha «egizaklar»).", "Близнецы — зодиакальное созвездие. В старом узбекском календаре его месяц назывался «Джавзо» (по-арабски «близнецы»)."),
  steps=[(L("Orionnı tap.", "Find Orion.", "Orionni top.", "Найди Орион."), [26727, 26311, 25930, 27989, 24436], [], None),
         (L("Rigelden Betelgeyze arqalı sızıq júrgiz hám dawam et — qaptal turǵan eki jaqtı juldızǵa kelesiń.", "Draw a line from Rigel through Betelgeuse and keep going — you reach two bright stars side by side.", "Rigeldan Betelgeyze orqali chiziq tort va davom et — yonma-yon turgan ikki yorqin yulduzga kelasan.", "Проведи линию от Ригеля через Бетельгейзе и дальше — придёшь к двум ярким звёздам рядом."), [36850, 37826], [24436, 27989, 37826], None),
         (L("Altın reńli jaqtıraǵı — Polluks, aǵ reńlisi — Kastor. Olardan Orion tárepke juldız qatarları — egizeklerdiń denesi.", "The brighter golden one is Pollux, the white one is Castor. Lines of stars run from them towards Orion — the twins’ bodies.", "Oltin rangli yorqinrog‘i — Polluks, oq rangdagisi — Kastor. Ulardan Orion tomonga yulduz qatorlari — egizaklarning tanasi.", "Более яркая золотистая — Поллукс, белая — Кастор. От них к Ориону тянутся цепочки звёзд — тела близнецов."), [36850, 37826], [], "m35")],
  dso=[("m35", L("M35 juldız toparı", "Star cluster M35", "M35 yulduz to‘dasi", "Скопление M35"), 92.25, 24.33, BINO,
        L("Egizeklerdiń «ayaǵında» dumanlı daq.", "A misty patch at the Twins’ feet.", "Egizaklarning «oyog‘ida» tumanli dog‘.", "Туманное пятнышко у «ног» Близнецов."))]),
 dict(m=4, key="leo", ab="Leo", c="#f59e0b", view=[160, 18, 20], name=L("Arıslan", "Leo", "Arslon", "Лев"), lat="Leo",
  mean=L("Arıslan", "The Lion", "Arslon", "Лев"), star=(49669, 79),
  story=L("Grek ápsanasında bul — batır Gerakl jeńgen kúshli Nemey arıslanı. Arıslannıń basın keri qaratılǵan soraw belgisi sıyaqlı juldızlar quraydı. Regul latınsha «kishkene patsha» degendi bildiredi — ol arıslannıń júregi.",
          "In the Greek story this is the mighty Nemean lion that the hero Heracles defeated. Its head is a backwards question mark of stars. Regulus means “little king” in Latin — it marks the lion’s heart.",
          "Yunon afsonasida bu — qahramon Gerakl yenggan kuchli Nemey arsloni. Arslonning boshini teskari so‘roq belgisiga o‘xshash yulduzlar hosil qiladi. Regul lotincha «kichik shoh» degani — u arslonning yuragi.",
          "В греческом мифе это могучий Немейский лев, побеждённый героем Гераклом. Голову льва образует перевёрнутый вопросительный знак из звёзд. Регул по-латыни — «маленький царь», это сердце льва."),
  local=L("Arıslan — zodiak juldız toparı. Eski ózbek kalendarında onıń ayı «Asad» (arabsha «arıslan»). Hár jılı noyabrde bul jerden Leonidler juldız jawını shıǵadı.",
          "Leo is a zodiac constellation; in the old Uzbek calendar its month was “Asad” (Arabic for lion). Every November the Leonid meteor shower seems to come from here.",
          "Arslon — zodiak yulduz turkumi; eski o‘zbek kalendarida uning oyi «Asad» (arabcha «arslon»). Har yili noyabrda Leonidlar yulduz yomg‘iri shu yerdan chiqadi.",
          "Лев — зодиакальное созвездие; в старом узбекском календаре его месяц назывался «Асад» (по-арабски «лев»). Каждый ноябрь отсюда «вылетает» метеорный поток Леониды."),
  steps=[(L("Keshte qubla-shıǵısqa qara. Keri qaratılǵan soraw belgisin — «Oraqtı» tap.", "In the evening face south-east. Look for a backwards question mark — the Sickle.", "Kechqurun janubi-sharqqa qara. Teskari so‘roq belgisini — «O‘roq»ni top.", "Вечером повернись на юго-восток. Найди перевёрнутый вопросительный знак — «Серп»."), [50583], [], None),
         (L("«Oraqtıń» tómengi noqatı — jaqtı Regul, arıslannıń júregi.", "The dot at the bottom of the Sickle is bright Regulus, the lion’s heart.", "«O‘roq»ning pastki nuqtasi — yorqin Regul, arslonning yuragi.", "Точка внизу «Серпа» — яркий Регул, сердце льва."), [49669], [], None),
         (L("Shıǵısqa (shepke) qarap juldızlar úshmúyeshligi Denebolaǵa — arıslannıń quyrıǵına jetedi.", "To the east (left), a triangle of stars ends at Denebola — the lion’s tail.", "Sharqqa (chapga) qarab yulduzlar uchburchagi Denebolaga — arslonning dumiga yetadi.", "К востоку (влево) треугольник звёзд заканчивается Денеболой — хвостом льва."), [57632], [49669, 57632], None)],
  dso=[("leot", L("Arıslan úshligi (M65, M66)", "Leo Triplet (M65, M66)", "Arslon uchligi (M65, M66)", "Триплет Льва (M65, M66)"), 169.7, 13.1, SCOPE,
        L("Teleskopta kórinetuǵın úsh galaktika, 35 million jaqtılıq jılı alısta.", "Three galaxies for a telescope, 35 million light years away.", "Teleskopda ko‘rinadigan uchta galaktika, 35 million yorug‘lik yili uzoqlikda.", "Три галактики для телескопа в 35 млн световых лет."))]),
 dict(m=5, key="uma", ab="UMa", c="#a78bfa", view=[172, 63, 33], name=L("Úlken Ayıw", "Ursa Major", "Katta Ayiq", "Большая Медведица"), lat="Ursa Major",
  mean=L("Úlken ayıw", "The Great Bear", "Katta ayiq", "Большая медведица"), star=(62956, 81),
  story=L("Grek ápsanasında Kallisto degen qız ayıwǵa aylandırılıp, aspanǵa jaylastırılǵan. Onıń eń belgili bólegi — jeti jaqtı juldızdan ibarat «Úlken Shómish». Ol Kegeyliden hesh qashan batpaydı: tún boyı Temir qazıqtı aylanadı.",
          "In a Greek story a girl named Callisto was turned into a bear and placed in the sky. Its best-known part is the Big Dipper — seven bright stars shaped like a ladle. From Kegeyli it never sets: all night it circles the Pole Star.",
          "Yunon afsonasida Kallisto ismli qiz ayiqqa aylantirilib, osmonga joylashtirilgan. Uning eng mashhur qismi — yetti yorqin yulduzdan iborat «Katta Cho‘mich». U Kegeylidan hech qachon botmaydi: tun bo‘yi Qutb yulduzini aylanadi.",
          "По греческому мифу девушку Каллисто превратили в медведицу и поместили на небо. Самая известная её часть — Большой Ковш из семи ярких звёзд. Над Кегейли он никогда не заходит: всю ночь кружит вокруг Полярной."),
  local=L("Bizde bul jeti juldızdı «Jeti qaraqshı» deydi. Eski túrkiy ápsanada jeti qaraqshı Úrkerdiń (Úrker juldız toparı) qızın urlaǵan — ol Mizardıń qasındaǵı kishkene Alkor. Sonıń ushın Úrker olardı tún boyı quwıp júredi. Al Temir qazıqqa — ápsana boyınsha — eki at baylanǵan.",
          "In our region these seven stars are the “Seven Robbers” (Jeti qaraqshı). An old Turkic legend says they stole a daughter of the Pleiades (Úrker) — she is the faint star Alcor next to Mizar — so the Pleiades chase them all night. The Pole Star is the “Iron Stake” (Temir qazıq) where two horses are tied.",
          "Bizda bu yetti yulduzni «Yetti qaroqchi» deyishadi. Qadimgi turkiy afsonada yetti qaroqchi Hulkarning qizini o‘g‘irlagan — u Mizar yonidagi kichik Alkor. Shuning uchun Hulkar ularni tun bo‘yi quvib yuradi. Qutb yulduzi esa «Temir qoziq» — afsonaga ko‘ra unga ikki ot bog‘langan.",
          "У нас эти семь звёзд называют «Семь разбойников» (Жети каракшы). По древней тюркской легенде они похитили дочь Плеяд (Уркер) — это слабая звёздочка Алькор рядом с Мицаром, — и Плеяды гонятся за ними всю ночь. Полярную звезду называют «Железный кол» (Темир казык): к нему привязаны два коня."),
  steps=[(L("Arqaǵa qara, biyikke. Shómish (kepshik) formasındaǵı jeti jaqtı juldızdı tap — «Jeti qaraqshı».", "Face north and look high up. Find seven bright stars shaped like a ladle — the Big Dipper.", "Shimolga qara, balandga. Cho‘mich shaklidagi yetti yorqin yulduzni top — «Yetti qaroqchi».", "Повернись на север и посмотри высоко. Найди семь ярких звёзд в форме ковша — Большой Ковш."), [54061, 53910, 58001, 59774, 62956, 65378, 67301], [], None),
         (L("Shómishtiń shetindegi eki juldız — «kórsetkishler». Merakdan Dubhe arqalı olardıń aralıǵınan 5 ese dawam et — Temir qazıq (Qutb juldızı).", "The two stars at the end of the bowl are the Pointers. Go from Merak through Dubhe, five times their distance — to Polaris, the Pole Star.", "Cho‘mich chetidagi ikki yulduz — «ko‘rsatkichlar». Merakdan Dubhe orqali ularning orasidan 5 barobar davom et — Qutb yulduzi.", "Две звезды на краю ковша — «указатели». От Мерака через Дубхе отложи пять таких расстояний — Полярная звезда."), [53910, 54061, 11767], [53910, 54061, 11767], None),
         (L("Sabınıń ortasındaǵı Mizarǵa dıqqat penen qara: qasında kishkene Alkor bar. Kóre alsań — kóziń ótkir!", "Look closely at Mizar in the middle of the handle: faint Alcor sits next to it. If you can see it, your eyes are sharp!", "Dastaning o‘rtasidagi Mizarga diqqat bilan qara: yonida kichik Alkor bor. Ko‘ra olsang — ko‘zing o‘tkir!", "Присмотрись к Мицару в середине ручки: рядом слабый Алькор. Видишь его — у тебя острое зрение!"), [65378, 65477], [], None)],
  dso=[("m81", L("Bode galaktikası (M81, M82)", "Bode’s Galaxy (M81, M82)", "Bode galaktikasi (M81, M82)", "Галактика Боде (M81, M82)"), 148.9, 69.07, BINO,
        L("Durbinde eki kishkene dumanlı daq — 12 million jaqtılıq jılı alıstaǵı galaktikalar.", "Two small misty patches in binoculars — galaxies 12 million light years away.", "Durbinda ikki kichik tumanli dog‘ — 12 million yorug‘lik yili uzoqlikdagi galaktikalar.", "В бинокль — два туманных пятнышка, галактики в 12 млн световых лет."))]),
 dict(m=6, key="boo", ab="Boo", c="#fb923c", view=[212, 26, 33], name=L("Baqtashı", "Boötes", "Cho‘pon", "Волопас"), lat="Boötes",
  mean=L("Baqtashı", "The Herdsman", "Cho‘pon", "Волопас"), star=(69673, 37),
  story=L("Grekler bul juldız toparın aspan átirapında Úlken Ayıwdı aydap júrgen baqtashı dep kórgen. Arktur grekshe «ayıwdıń qorǵawshısı» degendi bildiredi, sebebi ol ayıwdıń izinen júredi. Juldız toparı balmuzdaq qabıǵına usaydı.",
          "The Greeks saw a herdsman driving the Great Bear round the sky. Arcturus means “guardian of the bear” in Greek, because it follows the bear. The star pattern looks like a kite or an ice-cream cone.",
          "Yunonlar bu yulduz turkumini osmon atrofida Katta Ayiqni haydab yurgan cho‘pon deb ko‘rishgan. Arktur yunoncha «ayiq qo‘riqchisi» degani, chunki u ayiq ortidan yuradi. Yulduz turkumi varrak yoki muzqaymoq qobig‘iga o‘xshaydi.",
          "Греки видели здесь пастуха, который гонит Большую Медведицу по небу. Арктур по-гречески — «страж медведицы»: он идёт следом за ней. Фигура похожа на воздушного змея или рожок мороженого."),
  local=L("Arktur — Jerdiń arqa yarımında eń jaqtı juldız. Ol bizden 37 jaqtılıq jılı alısta: búgin kórgen jaqtılıǵıń ol jerden 37 jıl burın shıqqan.",
          "Arcturus is the brightest star of the northern half of the sky. It is 37 light years away: the light you see tonight left it 37 years ago.",
          "Arktur — osmonning shimoliy yarmidagi eng yorqin yulduz. U 37 yorug‘lik yili uzoqlikda: bugun ko‘rgan nuring u yerdan 37 yil oldin chiqqan.",
          "Арктур — самая яркая звезда северной половины неба. До него 37 световых лет: свет, который ты видишь сегодня, вылетел 37 лет назад."),
  steps=[(L("Jeti qaraqshınıń (Úlken Shómishtiń) sabın tap.", "Find the handle of the Big Dipper.", "Yetti qaroqchining (Katta Cho‘michning) dastasini top.", "Найди ручку Большого Ковша."), [62956, 65378, 67301], [], None),
         (L("Sabtıń iymekligi boyınsha dawam et — «doǵa boyınsha Arkturǵa»: jaqtı qızǵılt juldız.", "Follow the curve of the handle away from the bowl — “arc to Arcturus”, a bright orange star.", "Dastaning egriligi bo‘yicha davom et — «yoy bo‘ylab Arkturga»: yorqin qizg‘ish yulduz.", "Продолжи дугу ручки прочь от ковша — «по дуге к Арктуру», яркой оранжевой звезде."), [69673], [62956, 65378, 67301, 69673], None),
         (L("Doǵanı jáne dawam et — kók-aq Spikaǵa (Qız juldız toparı). Arkturdıń ústindegi «varrak» — Baqtashı.", "Keep the arc going to blue-white Spica in Virgo. The kite above Arcturus is Boötes.", "Yoyni yana davom et — ko‘k-oq Spikaga (Parizod). Arktur tepasidagi «varrak» — Cho‘pon.", "Продолжи дугу дальше — к бело-голубой Спике в Деве. «Змей» над Арктуром — Волопас."), [65474, 72105], [67301, 69673, 65474], None)],
  dso=[("m3", L("M3 sharsimaq toparı", "Globular cluster M3", "M3 sharsimon to‘dasi", "Шаровое скопление M3"), 205.5, 28.38, BINO,
        L("Bir orında 500 mıńǵa jaqın juldız, durbinde dumanlı «top».", "About half a million stars in one ball — a fuzzy dot in binoculars.", "Bir joyda 500 mingga yaqin yulduz, durbinda tumanli «to‘p».", "Около полумиллиона звёзд в одном шаре — туманный кружок в бинокль."))]),
 dict(m=7, key="sco", ab="Sco", c="#f87171", view=[250, -30, 20], name=L("Shayan", "Scorpius", "Chayon", "Скорпион"), lat="Scorpius",
  mean=L("Shayan", "The Scorpion", "Chayon", "Скорпион"), star=(80763, 550),
  story=L("Bul — Orionǵa qarsı jiberilgen Shayan. Sonıń ushın ekewi aspannıń qarama-qarsı tárepinde: jazda Shayan, qısta Orion. Antares grekshe «Marstıń básekeshisi» degendi bildiredi, sebebi ol Mars sıyaqlı qızıl.",
          "This is the scorpion sent against Orion, which is why the two are on opposite sides of the sky: the Scorpion in summer, Orion in winter. Antares means “rival of Mars” in Greek, because it is red like Mars.",
          "Bu — Orionga qarshi yuborilgan Chayon. Shuning uchun ikkalasi osmonning qarama-qarshi tomonida: yozda Chayon, qishda Orion. Antares yunoncha «Marsning raqibi» degani, chunki u Marsga o‘xshab qizil.",
          "Это скорпион, посланный против Ориона, — поэтому они на противоположных сторонах неба: Скорпион летом, Орион зимой. Антарес по-гречески — «соперник Марса»: он красный, как Марс."),
  local=L("Shayan — zodiak juldız toparı; eski ózbek kalendarında onıń ayı «Aqrab» (arabsha «shayan»). Kegeyliden ol qubla gorizontqa jaqın, tómen boladı — quyrıǵın kóriw ushın ashıq jer kerek.",
          "Scorpius is a zodiac constellation; in the old Uzbek calendar its month was “Aqrab” (Arabic for scorpion). From Kegeyli it stays low over the southern horizon — you need an open view to see the tail.",
          "Chayon — zodiak yulduz turkumi; eski o‘zbek kalendarida uning oyi «Aqrab» (arabcha «chayon»). Kegeylidan u janubiy ufqqa yaqin, past turadi — dumini ko‘rish uchun ochiq joy kerak.",
          "Скорпион — зодиакальное созвездие; в старом узбекском календаре его месяц — «Акраб» (по-арабски «скорпион»). Над Кегейли он низко у южного горизонта — для хвоста нужен открытый вид."),
  steps=[(L("Qublaǵa, gorizontqa jaqın qara. Jaqtı qızıl juldız — Antares, shayannıń júregi.", "Face south, low over the horizon. A bright red star is Antares, the scorpion’s heart.", "Janubga, ufqqa yaqin qara. Yorqin qizil yulduz — Antares, chayonning yuragi.", "Посмотри на юг, низко над горизонтом. Яркая красная звезда — Антарес, сердце скорпиона."), [80763], [], None),
         (L("Antarestıń oń tárepinde tik turǵan úsh juldız doǵası — shayannıń bası hám qısqıshları.", "To the right of Antares, an upright arc of three stars makes the head and claws.", "Antaresning o‘ng tomonida tik turgan uch yulduz yoyi — chayonning boshi va qisqichlari.", "Справа от Антареса — вертикальная дуга из трёх звёзд: голова и клешни."), [78401, 78820], [], None),
         (L("Antarestan tómen hám shepke iymek quyrıqtı ańla — ushında Shaula, shayannıń ıǵnesi.", "From Antares follow the curling tail down and left to Shaula — the sting.", "Antaresdan pastga va chapga egri dumni kuzat — uchida Shaula, chayonning nayzasi.", "От Антареса проследи изогнутый хвост вниз и влево до Шаулы — жала."), [85927, 85696], [80763, 85927], "m4")],
  dso=[("m4", L("M4 sharsimaq toparı", "Globular cluster M4", "M4 sharsimon to‘dasi", "Шаровое скопление M4"), 245.9, -26.53, BINO,
        L("Antarestan bir barmaq batısta, durbinde dumanlı daq.", "One finger-width west of Antares, a misty spot in binoculars.", "Antaresdan bir barmoq g‘arbda, durbinda tumanli dog‘.", "На палец западнее Антареса, туманное пятно в бинокль."))]),
 dict(m=8, key="lyr", ab="Lyr", c="#38bdf8", view=[292, 30, 22], name=L("Lira", "Lyra", "Lira", "Лира"), lat="Lyra",
  mean=L("Lira (saz)", "The Lyre (harp)", "Lira (soz)", "Лира"), star=(91262, 25),
  story=L("Bul — grek muzıkantı Orfeydiń sazı. Ápsana boyınsha onıń namaları haywanlardı, terekler menen tasları da tıńlatqan. Vega arabsha «tómen túsip kiyatırǵan búrkit» degen sózlerden kelip shıqqan.",
          "This is the lyre of Orpheus, the Greek musician whose songs charmed animals, trees and even stones. The name Vega comes from Arabic words meaning “the swooping eagle”.",
          "Bu — yunon sozandasi Orfeyning sozi. Afsonaga ko‘ra uning kuylari hayvonlarni, daraxt va toshlarni ham maftun qilgan. Vega nomi arabcha «pastga sho‘ng‘iyotgan burgut» degan so‘zlardan kelib chiqqan.",
          "Это лира Орфея — греческого музыканта, чьи песни заслушивались звери, деревья и даже камни. Имя Вега — от арабских слов «падающий орёл»."),
  local=L("Shama menen 14 000 jıl burın Vega «Qutb juldızı» bolǵan, 12 000 jıldan keyin jáne sonday boladı — Jer aylanıw kósheri áste baǵdarın ózgertedi. Vega bar-joǵı 25 jaqtılıq jılı alısta.",
          "About 14,000 years ago Vega was the Pole Star, and it will be again in about 12,000 years — Earth’s axis slowly changes direction. Vega is only 25 light years away.",
          "Taxminan 14 000 yil oldin Vega Qutb yulduzi bo‘lgan va taxminan 12 000 yildan keyin yana shunday bo‘ladi — Yer o‘qi asta yo‘nalishini o‘zgartiradi. Vega atigi 25 yorug‘lik yili uzoqlikda.",
          "Около 14 000 лет назад Вега была Полярной звездой и станет ею снова примерно через 12 000 лет — ось Земли медленно меняет направление. До Веги всего 25 световых лет."),
  steps=[(L("Avgust keshinde derlik tóbeńe qara: eń jaqtı juldız — kók-aq Vega.", "On an August evening look almost straight up: the brightest star there is blue-white Vega.", "Avgust kechasida deyarli tepangga qara: eng yorqin yulduz — ko‘k-oq Vega.", "Августовским вечером посмотри почти в зенит: самая яркая звезда — бело-голубая Вега."), [91262], [], None),
         (L("Vega — «Jaz úshmúyeshliginiń» bir múyeshi; qalǵanları Deneb (Aqqu) hám Altair (Búrkit).", "Vega is one corner of the Summer Triangle; the others are Deneb (in the Swan) and Altair (in the Eagle).", "Vega — «Yoz uchburchagi»ning bir burchagi; qolganlari Deneb (Oqqush) va Altair (Burgut).", "Вега — вершина Летнего треугольника; другие — Денеб (Лебедь) и Альтаир (Орёл)."), [91262, 102098, 97649], [91262, 102098, 97649, 91262], None),
         (L("Veganıń qasında kishkene parallelogramm — saz. Onıń tómengi eki juldızı arasında teleskopta «Saqıyna» tumanlıǵı kórinedi.", "Next to Vega, a small parallelogram is the lyre. Between its two lower stars a telescope shows the Ring Nebula.", "Vega yonida kichik parallelogramm — soz. Uning pastki ikki yulduzi orasida teleskopda «Halqa» tumanligi ko‘rinadi.", "Рядом с Вегой маленький параллелограмм — лира. Между двумя нижними звёздами в телескоп видна туманность Кольцо."), [92420, 93194], [], "m57")],
  dso=[("m57", L("Saqıyna tumanlıǵı (M57)", "Ring Nebula (M57)", "Halqa tumanligi (M57)", "Туманность Кольцо (M57)"), 283.4, 33.03, SCOPE,
        L("Ólip baratırǵan juldızdıń gaz «tútin saqıynası».", "A smoke ring of gas thrown off by a dying star.", "O‘layotgan yulduz chiqargan gaz «tutun halqasi».", "«Кольцо дыма» из газа, сброшенного умирающей звездой.")),
       ("eps", L("«Qos-qos» juldız ε Lira", "The “Double Double” ε Lyrae", "«Qo‘sh-qo‘sh» yulduz ε Lira", "«Двойная двойная» ε Лиры"), 281.08, 39.67, BINO,
        L("Ótkir kózge eki, teleskopqa tórt juldız.", "Two stars to sharp eyes, four in a telescope.", "O‘tkir ko‘zga ikki, teleskopga to‘rt yulduz.", "Острому глазу — две звезды, в телескоп — четыре."))]),
 dict(m=9, key="cyg", ab="Cyg", c="#c4b5fd", view=[305, 38, 24], name=L("Aqqu", "Cygnus", "Oqqush", "Лебедь"), lat="Cygnus",
  mean=L("Aqqu", "The Swan", "Oqqush", "Лебедь"), star=(102098, 2600),
  story=L("Grekler bul jerde Qus jolı boylap ushıp baratırǵan aqqunı kórgen. Onıń juldızları úlken kres quraydı — «Arqa kresi». Deneb arabsha «quyrıq» degendi bildiredi: ol aqqunıń quyrıǵı.",
          "The Greeks saw a swan flying down the Milky Way. Its stars form a big cross — the Northern Cross. Deneb means “tail” in Arabic: it marks the swan’s tail.",
          "Yunonlar bu yerda Somon yo‘li bo‘ylab uchayotgan oqqushni ko‘rishgan. Uning yulduzlari katta xoch hosil qiladi — «Shimoliy xoch». Deneb arabcha «dum» degani: u oqqushning dumi.",
          "Греки видели здесь лебедя, летящего вдоль Млечного Пути. Его звёзды образуют большой крест — «Северный крест». Денеб по-арабски — «хвост»: это хвост лебедя."),
  local=L("Bizde Qus jolın «Qus jolı» deydi — qustıń jolı: qaytqan qustar onıń boyınsha ushadı dep esaplanǵan. Deneb júdá alısta (shama menen 2 600 jaqtılıq jılı), sonda da jaqtı kórinedi — ol Quyashtan on mıńlaǵan ese jaqtı.",
          "In Karakalpak the Milky Way is “Qus jolı”, the birds’ road: migrating birds were said to follow it (in Uzbek it is “Somon yo‘li”, the straw road). Deneb is very far (about 2,600 light years) yet still bright — it shines tens of thousands of times brighter than the Sun.",
          "Somon yo‘lini qoraqalpoqlar «Qus jolı» — qushlar yo‘li deyishadi: ko‘chmanchi qushlar u bo‘ylab uchadi deb hisoblangan. Deneb juda uzoqda (taxminan 2 600 yorug‘lik yili), shunda ham yorqin ko‘rinadi — u Quyoshdan o‘n minglab barobar yorqin.",
          "По-каракалпакски Млечный Путь — «Кус жолы», «птичья дорога»: считалось, что по нему летят перелётные птицы (по-узбекски — «Сомон йули», «соломенная дорога»). Денеб очень далеко (около 2600 световых лет), но всё равно яркий — он в десятки тысяч раз ярче Солнца."),
  steps=[(L("Jaz úshmúyeshligin tap (Vega, Deneb, Altair). Deneb — biyik, arqa-shıǵıs múyeshi.", "Find the Summer Triangle (Vega, Deneb, Altair). Deneb is its high north-eastern corner.", "Yoz uchburchagini top (Vega, Deneb, Altair). Deneb — uning baland, shimoli-sharqiy burchagi.", "Найди Летний треугольник (Вега, Денеб, Альтаир). Денеб — его высокая северо-восточная вершина."), [91262, 102098, 97649], [91262, 102098, 97649, 91262], None),
         (L("Denebten Qus jolı boylap uzın juldız qatarı Albireoǵa barǵan — aqqunıń moynı. Kóldeneń qatar — qanatları: «Arqa kresi».", "From Deneb a long line of stars runs down the Milky Way to Albireo — the swan’s neck. A crossbar makes the wings: the Northern Cross.", "Denebdan Somon yo‘li bo‘ylab uzun yulduz qatori Albireoga boradi — oqqushning bo‘yni. Ko‘ndalang qator — qanotlari: «Shimoliy xoch».", "От Денеба вдоль Млечного Пути тянется цепочка звёзд к Альбирео — шея лебедя. Поперечина — крылья: «Северный крест»."), [102098, 100453, 95947], [102098, 100453, 95947], None),
         (L("Albireoǵa teleskop yamasa kúshli durbin menen qara: altın hám kók reńli eki juldız!", "Look at Albireo with a telescope or strong binoculars: a gold star and a blue star together!", "Albireoga teleskop yoki kuchli durbin bilan qara: oltin va ko‘k rangli ikki yulduz!", "Посмотри на Альбирео в телескоп или сильный бинокль: золотая и голубая звёзды рядом!"), [95947], [], None)],
  dso=[("nam", L("«Arqa Amerika» tumanlıǵı", "North America Nebula", "«Shimoliy Amerika» tumanligi", "Туманность Северная Америка"), 314.7, 44.3, BINO,
        L("Denebtiń qasında, qarańǵı aspanda — materikke usaǵan jaqtı bult.", "Beside Deneb, under dark skies: a glow shaped like the continent.", "Deneb yonida, qorong‘i osmonda — materikka o‘xshagan yorug‘ bulut.", "Рядом с Денебом, на тёмном небе — свечение в форме материка."))]),
 dict(m=10, key="peg", ab="Peg", c="#34d399", view=[355, 24, 27], name=L("Pegas", "Pegasus", "Pegas", "Пегас"), lat="Pegasus",
  mean=L("Qanatlı at", "The Winged Horse", "Qanotli ot", "Крылатый конь"), star=(107315, 690),
  story=L("Pegas — grek ápsanalarındaǵı qanatlı aq at. Onı batır Bellerofont minip ushqan. Aspanda biz attıń tek aldınǵı bólegin kóremiz, al denesi — úlken tórtmúyeshlik, «Pegastıń Úlken kvadratı». Enif arabsha «murın» degendi bildiredi.",
          "Pegasus is the winged white horse of Greek stories, ridden by the hero Bellerophon. In the sky we see only the front half of the horse; its body is a huge square of stars, the Great Square of Pegasus. Enif means “nose” in Arabic.",
          "Pegas — yunon afsonalaridagi qanotli oq ot. Uni qahramon Bellerofont minib uchgan. Osmonda biz otning faqat oldingi qismini ko‘ramiz, tanasi esa ulkan to‘rtburchak — «Pegasning Katta kvadrati». Enif arabcha «burun» degani.",
          "Пегас — крылатый белый конь из греческих мифов, на котором летал герой Беллерофонт. На небе видна только передняя половина коня; его тело — огромный квадрат звёзд, Большой квадрат Пегаса. Эниф по-арабски — «нос»."),
  local=L("Kvadrattıń bir múyeshi — Alferats — haqıyqatında qaptaldaǵı Andromeda juldız toparına tiyisli. Andromeda galaktikası — jalańash kóz benen kóriwge bolatuǵın eń alıs nárse: 2,5 million jaqtılıq jılı.",
          "One corner of the Square, Alpheratz, actually belongs to the next-door constellation Andromeda. The Andromeda Galaxy is the farthest thing you can see with your own eyes: 2.5 million light years away.",
          "Kvadratning bir burchagi — Alferats — aslida qo‘shni Andromeda yulduz turkumiga tegishli. Andromeda galaktikasi — oddiy ko‘z bilan ko‘rish mumkin bo‘lgan eng uzoq narsa: 2,5 million yorug‘lik yili.",
          "Один угол квадрата — Альферац — на самом деле принадлежит соседнему созвездию Андромеда. Галактика Андромеды — самый далёкий объект, видимый невооружённым глазом: 2,5 млн световых лет."),
  steps=[(L("Keshte qubla-shıǵısqa, biyikke qara: tórt juldızdan úlken kvadrat — Pegastıń Úlken kvadratı.", "In the evening look high in the south-east: four stars make a big square — the Great Square of Pegasus.", "Kechqurun janubi-sharqqa, balandga qara: to‘rt yulduzdan katta kvadrat — Pegasning Katta kvadrati.", "Вечером посмотри высоко на юго-восток: четыре звезды образуют большой квадрат — Большой квадрат Пегаса."), [113963, 113881, 1067, 677], [113963, 113881, 677, 1067, 113963], None),
         (L("Kvadrattıń bir múyeshinen (Alferats) shıǵısqa eki juldız qatarı ketedi — Andromeda. Ekinshi jaqtı juldız — Mirax.", "From one corner (Alpheratz) two chains of stars run east — that is Andromeda. The second bright star is Mirach.", "Kvadratning bir burchagidan (Alferats) sharqqa ikki yulduz qatori ketadi — Andromeda. Ikkinchi yorqin yulduz — Mirax.", "От угла квадрата (Альферац) на восток тянутся две цепочки звёзд — Андромеда. Вторая яркая звезда — Мирах."), [677, 5447], [677, 5447], None),
         (L("Miraxtan joqarıǵa eki xira juldız arqalı — dumanlı daq: Andromeda galaktikası! Qarańǵı jerden qara.", "From Mirach hop up past two faint stars to a misty smudge: the Andromeda Galaxy! Try from a dark place.", "Miraxdan yuqoriga ikki xira yulduz orqali — tumanli dog‘: Andromeda galaktikasi! Qorong‘i joydan qara.", "От Мираха поднимись мимо двух слабых звёзд к туманному пятну — галактике Андромеды! Смотри из тёмного места."), [5447], [], "m31")],
  dso=[("m31", L("Andromeda galaktikası (M31)", "Andromeda Galaxy (M31)", "Andromeda galaktikasi (M31)", "Галактика Андромеды (M31)"), 10.68, 41.27, EYE,
        L("Bizdiń Qus jolına uqsas, 1 trillion juldızlı galaktika.", "A galaxy of about a trillion stars, a big sister of our Milky Way.", "Somon yo‘limizga o‘xshash, 1 trillion yulduzli galaktika.", "Галактика из триллиона звёзд — старшая сестра Млечного Пути.")),
       ("m15", L("M15 sharsimaq toparı", "Globular cluster M15", "M15 sharsimon to‘dasi", "Шаровое скопление M15"), 322.49, 12.17, BINO,
        L("Enifke jaqın, durbinde «úlpildek» juldız.", "Near Enif, a fuzzy “star” in binoculars.", "Enifga yaqin, durbinda «paxmoq» yulduz.", "Рядом с Энифом — «пушистая звезда» в бинокль."))]),
 dict(m=11, key="cas", ab="Cas", c="#f472b6", view=[14, 68, 26], name=L("Kassiopeya", "Cassiopeia", "Kassiopeya", "Кассиопея"), lat="Cassiopeia",
  mean=L("Patsha hayal", "The Queen", "Malika", "Царица"), star=(3179, 230),
  story=L("Kassiopeya — óziniń súliwligi menen maqtanǵan patsha hayal. Jaza retinde ol aspanda taxtında otırıp, Qutb juldızın aylanadı — túnniń bir bóleginde basın tómen qaratıp. Onıń bes jaqtı juldızı «W» yamasa «M» háribin quraydı.",
          "Cassiopeia was a queen who boasted about her beauty. As a punishment she sits on her throne circling the Pole Star — upside down for part of the night. Her five bright stars make a “W” or an “M”.",
          "Kassiopeya — o‘z go‘zalligi bilan maqtangan malika. Jazo sifatida u osmonda taxtida o‘tirib, Qutb yulduzini aylanadi — tunning bir qismida boshi pastga qarab. Uning beshta yorqin yulduzi «W» yoki «M» harfini hosil qiladi.",
          "Кассиопея — царица, хвалившаяся своей красотой. В наказание она сидит на троне и кружит вокруг Полярной — часть ночи вниз головой. Пять её ярких звёзд образуют букву «W» или «M»."),
  local=L("Kassiopeya Kegeyliden hesh qashan batpaydı. Ol Úlken Shómishke qarama-qarsı: Shómish tómen bolǵanda, Kassiopeya biyikte — eki «saat tili» sıyaqlı.",
          "From Kegeyli Cassiopeia never sets. It sits opposite the Big Dipper across the Pole Star: when the Dipper is low, Cassiopeia is high — like two hands of a clock.",
          "Kegeylidan Kassiopeya hech qachon botmaydi. U Katta Cho‘michga qarama-qarshi: Cho‘mich past bo‘lganda, Kassiopeya balandda — xuddi soatning ikki mili kabi.",
          "Над Кегейли Кассиопея никогда не заходит. Она напротив Большого Ковша через Полярную: когда Ковш низко, Кассиопея высоко — как две стрелки часов."),
  steps=[(L("Keshte arqa-shıǵısqa, biyikke qara: «W» háribi sıyaqlı bes jaqtı juldız.", "In the evening look high in the north-east: five bright stars in the shape of a “W”.", "Kechqurun shimoli-sharqqa, balandga qara: «W» harfiga o‘xshash beshta yorqin yulduz.", "Вечером посмотри высоко на северо-восток: пять ярких звёзд в форме буквы «W»."), [3179, 746, 4427, 6686, 8886], [], None),
         (L("W-nıń ortańǵı juldızı Navi arqalı Temir qazıqqa (Qutb juldızına) baratırǵan sızıqtı oyla.", "Imagine a line from the W’s middle star, Navi, to Polaris, the Pole Star.", "W ning o‘rtadagi yulduzi Navi orqali Qutb yulduziga boradigan chiziqni tasavvur qil.", "Представь линию от средней звезды W, Нави, к Полярной."), [4427, 11767], [4427, 11767], None),
         (L("W arqalı Qus jolı ótedi. Kassiopeya menen Persey arasında durbin menen «Qos toparǵa» qara.", "The Milky Way runs through the W. Between Cassiopeia and Perseus, binoculars show the Double Cluster.", "W orqali Somon yo‘li o‘tadi. Kassiopeya va Persey orasida durbin bilan «Qo‘sh to‘da»ga qara.", "Через W проходит Млечный Путь. Между Кассиопеей и Персеем в бинокль видно Двойное скопление."), [], [], "dc")],
  dso=[("dc", L("Qos topar", "Double Cluster", "Qo‘sh to‘da", "Двойное скопление"), 34.75, 57.13, BINO,
        L("Qaptal turǵan eki jaltıraǵan juldız toparı.", "Two sparkling star clusters side by side.", "Yonma-yon turgan ikki yaltiroq yulduz to‘dasi.", "Два сверкающих скопления бок о бок."))]),
 dict(m=12, key="tau", ab="Tau", c="#fb7185", view=[72, 16, 24], name=L("Buqa", "Taurus", "Buzoq", "Телец"), lat="Taurus",
  mean=L("Buqa", "The Bull", "Buqa", "Бык"), star=(21421, 65),
  story=L("Grekler bul jerde Orionǵa qarap shabıp kiyatırǵan buqanı kórgen. Onıń betin V formasındaǵı juldızlar — Giadalar quraydı, kózi — qızǵılt Aldebaran. Aldebaran arabsha «izinen júriwshi» degendi bildiredi: ol Úrkerdiń izinen júredi.",
          "The Greeks saw a bull charging at Orion. A V of stars — the Hyades — makes its face, and orange Aldebaran is its eye. Aldebaran means “the follower” in Arabic: it follows the Pleiades across the sky.",
          "Yunonlar bu yerda Orionga qarab chopib kelayotgan buqani ko‘rishgan. Uning yuzini V shaklidagi yulduzlar — Giadalar hosil qiladi, ko‘zi — qizg‘ish Aldebaran. Aldebaran arabcha «ergashuvchi» degani: u Hulkar ortidan yuradi.",
          "Греки видели здесь быка, несущегося на Ориона. Его морду образует буква V из звёзд — Гиады, а глаз — оранжевый Альдебаран. Альдебаран по-арабски — «последователь»: он идёт следом за Плеядами."),
  local=L("Buqanıń iyininde Úrker (Plejadalar, ózbekshe Hulkar) — kishkene juldız toparı. Bizdiń ata-babalarımız Úrkerge qarap máwsimlerdi belgilegen. Eski ózbek kalendarında Buqanıń ayı — «Savr». Yaponiyada Úrker «Subaru» dep ataladı.",
          "On the bull’s shoulder is the Pleiades — Úrker in Karakalpak, Hulkar in Uzbek — a tiny cluster our ancestors watched to mark the seasons. In the old Uzbek calendar Taurus’s month was “Savr”. In Japan the Pleiades are called “Subaru”.",
          "Buqaning yelkasida Hulkar (Pleyadalar) — kichik yulduz to‘dasi; ota-bobolarimiz unga qarab fasllarni belgilashgan. Eski o‘zbek kalendarida Buzoqning oyi — «Savr». Yaponiyada Hulkar «Subaru» deb ataladi.",
          "На плече быка — Плеяды (по-каракалпакски Уркер, по-узбекски Хулкар): по ним наши предки отмечали времена года. В старом узбекском календаре месяц Тельца — «Савр». В Японии Плеяды называют «Субару»."),
  steps=[(L("Keshte shıǵısqa qara: kishkene shómishke usaǵan jıynaq juldızlar — Úrker. Neshe juldızın sanay alasań? Kópshilik 6–7 kóredi.", "In the evening face east: a tiny tight group like a little dipper — the Pleiades. How many can you count? Most people see 6 or 7.", "Kechqurun sharqqa qara: kichik cho‘michga o‘xshash zich yulduzlar — Hulkar. Nechtasini sanay olasan? Ko‘pchilik 6–7 tasini ko‘radi.", "Вечером посмотри на восток: тесная кучка звёзд, как маленький ковшик, — Плеяды. Сколько насчитаешь? Обычно видно 6–7."), [], [], "m45"),
         (L("Úrkerden tómen hám shepke — qızǵılt Aldebaran, V formasındaǵı Giadalar arasında: buqanıń kózi.", "Down and to the left of the Pleiades is orange Aldebaran inside the V-shaped Hyades: the bull’s eye.", "Hulkardan pastda va chapda — qizg‘ish Aldebaran, V shaklidagi Giadalar orasida: buqaning ko‘zi.", "Ниже и левее Плеяд — оранжевый Альдебаран внутри V-образных Гиад: глаз быка."), [21421, 20889, 20205], [], "hya"),
         (L("Tekseriw: Orionnıń belbewi oń hám joqarıǵa — tikkeley Aldebaranǵa kórsetedi.", "Check: Orion’s Belt points up and to the right straight at Aldebaran.", "Tekshiruv: Orionning kamari o‘ngga va yuqoriga — to‘g‘ri Aldebaranga ishora qiladi.", "Проверка: Пояс Ориона указывает вправо вверх прямо на Альдебаран."), [26727, 26311, 25930, 21421], [26727, 25930, 21421], None)],
  dso=[("m45", L("Úrker (Plejadalar, M45)", "Pleiades (M45)", "Hulkar (Pleyadalar, M45)", "Плеяды (M45)"), 56.75, 24.12, EYE,
        L("Jas, kók reńli juldızlar toparı, 440 jaqtılıq jılı. Durbinde onlaǵan juldız!", "A cluster of young blue stars 440 light years away. Dozens of stars in binoculars!", "Yosh, ko‘k rangli yulduzlar to‘dasi, 440 yorug‘lik yili. Durbinda o‘nlab yulduz!", "Скопление молодых голубых звёзд в 440 световых годах. В бинокль — десятки звёзд!")),
       ("hya", L("Giadalar", "Hyades", "Giadalar", "Гиады"), 66.75, 15.87, EYE,
        L("Bizge eń jaqın juldız toparı (150 jaqtılıq jılı) — buqanıń beti.", "The nearest star cluster to us (150 light years) — the bull’s face.", "Bizga eng yaqin yulduz to‘dasi (150 yorug‘lik yili) — buqaning yuzi.", "Ближайшее к нам скопление (150 световых лет) — морда быка.")),
       ("m1", L("Qısqıshbaqa tumanlıǵı (M1)", "Crab Nebula (M1)", "Qisqichbaqa tumanligi (M1)", "Крабовидная туманность (M1)"), 83.63, 22.01, SCOPE,
        L("1054-jılı kórilgen supernova qaldıǵı.", "What is left of a supernova seen in the year 1054.", "1054-yilda ko‘rilgan o‘ta yangi yulduz qoldig‘i.", "Остаток сверхновой, вспыхнувшей в 1054 году."))]),
]
BY_KEY = {c["key"]: c for c in CONS}

T = {
 "kick": L("Aydıń juldız toparı", "Constellation of the month", "Oyning yulduz turkumi", "Созвездие месяца"),
 "this": L("Usı aydıń juldız toparı", "This month’s constellation", "Shu oyning yulduz turkumi", "Созвездие этого месяца"),
 "p": L("Hár ay — Kegeyli aspanında bir juldız toparı: onı qalay tabıw, búgin qay tárepke qaraw kerek hám atınıń arqasındaǵı ápsana.",
        "Every month, one constellation in the Kegeyli sky: how to find it, where to look tonight, and the story behind its name.",
        "Har oy — Kegeyli osmonida bitta yulduz turkumi: uni qanday topish, bugun qaysi tomonga qarash kerak va nomi ortidagi afsona.",
        "Каждый месяц — одно созвездие над Кегейли: как его найти, куда смотреть сегодня и история его имени."),
 "now": L("házir", "now", "hozir", "сейчас"),
 "lines": L("Sızıqlar", "Lines", "Chiziqlar", "Линии"), "names": L("Atlar", "Names", "Nomlar", "Имена"), "flip": L("Aspandaǵıday", "As in the sky", "Osmondagidek", "Как на небе"),
 "f_lat": L("Latınsha", "Latin name", "Lotincha", "Латинское имя"), "f_mean": L("Mánisi", "Means", "Ma’nosi", "Значит"),
 "f_star": L("Eń jaqtı juldızı", "Brightest star", "Eng yorqin yulduzi", "Самая яркая звезда"),
 "f_light": L("Onıń jaqtılıǵı shıqqan jıl", "Its light left in", "Uning nuri chiqqan yil", "Её свет вылетел в"),
 "ly": L("jaqtılıq jılı", "light years", "yorug‘lik yili", "св. лет"),
 "light_note": L("Búgin kórgen jaqtılıǵıń {y}-jılı shıqqan.", "The light you see tonight set off in {y}.", "Bugun ko‘rgan nuring {y}-yilda yo‘lga chiqqan.", "Свет, который ты видишь сегодня, отправился в путь в {y} году."),
 "light_old": L("{n} jıl burın", "{n} years ago", "{n} yil oldin", "{n} лет назад"),
 "find_h": L("Qalay tabıw kerek", "How to find it", "Qanday topish mumkin", "Как найти"),
 "play": L("Qádemlerdi kórset", "Play the steps", "Qadamlarni ko‘rsat", "Показать шаги"),
 "step": L("Qádem", "Step", "Qadam", "Шаг"),
 "where_h": L("Búgin qay jerge qaraw kerek", "Where to look tonight", "Bugun qayerga qarash kerak", "Куда смотреть сегодня"),
 "where_on": L("{d}, Kegeyli", "{d}, Kegeyli", "{d}, Kegeyli", "{d}, Кегейли"),
 "time": L("Waqıt", "Time", "Vaqt", "Время"),
 "look": L("{dir} tárepke qara, gorizonttan {alt}° biyiklikte — shama menen {f}.", "Look {dir}, {alt}° above the horizon — about {f} up.",
           "{dir} tomonga qara, ufqdan {alt}° balandlikda — taxminan {f}.", "Смотри на {dir}, на {alt}° над горизонтом — примерно {f}."),
 "fw": L(["júdırıq"], ["fist", "fists"], ["musht"], ["кулак", "кулака", "кулаков"]),
 "overhead": L("Derlik tóbeńde! Basıńdı kóterip qara.", "Almost overhead! Tip your head right back.", "Deyarli tepangda! Boshingni ko‘tarib qara.", "Почти в зените! Запрокинь голову."),
 "low": L("Gorizontqa júdá jaqın — ashıq jer kerek.", "Very low — you need an open view of the horizon.", "Ufqqa juda yaqin — ochiq joy kerak.", "Очень низко — нужен открытый горизонт."),
 "below": L("Bul waqıtta gorizonttan tómende — kórinbeydi.", "Below the horizon at this time — not visible.", "Bu vaqtda ufqdan pastda — ko‘rinmaydi.", "В это время под горизонтом — не видно."),
 "day": L("Bul waqıtta aspan ele jaqtı.", "The sky is still light at this time.", "Bu vaqtda osmon hali yorug‘.", "В это время ещё светло."),
 "best": L("Eń jaqsı waqıt: shama menen {t}, ol eń biyik bolǵanda ({alt}°, {dir}).", "Best time: around {t}, when it is highest ({alt}°, {dir}).",
           "Eng yaxshi vaqt: taxminan {t}, u eng baland bo‘lganda ({alt}°, {dir}).", "Лучшее время: около {t}, когда оно выше всего ({alt}°, {dir})."),
 "never": L("Usı aydıń keshlerinde jaqsı kórinbeydi.", "Not well placed in this month’s evenings.", "Shu oyning kechalarida yaxshi ko‘rinmaydi.", "Вечерами в этом месяце видно плохо."),
 "fist": L("Júdırıq qaǵıydası: qolıńdı sozıp, júdırıǵıńdı túy — ol aspanda shama menen 10° bolıp kórinedi.", "Fist rule: hold your fist at arm’s length — it covers about 10° of sky.",
           "Musht qoidasi: qo‘lingni cho‘zib, mushtingni tug‘ — u osmonda taxminan 10° ni egallaydi.", "Правило кулака: кулак на вытянутой руке закрывает около 10° неба."),
 "moon": L("Ay", "Moon", "Oy", "Луна"),
 "story_h": L("Atınıń arqasındaǵı ápsana", "The story behind the name", "Nomi ortidagi afsona", "История имени"),
 "local_h": L("Bilip qoy", "Did you know?", "Bilib qo‘y", "А знаешь ли ты?"),
 "dso_h": L("Usı jerdegi qázineler", "Treasures to spot", "Bu yerdagi xazinalar", "Что ещё увидеть"),
 "tool": {"eye": L("Jalańash kóz", "Naked eye", "Oddiy ko‘z", "Невооружённым глазом"), "bino": L("Durbin", "Binoculars", "Durbin", "Бинокль"), "scope": L("Teleskop", "Telescope", "Teleskop", "Телескоп")},
 "show": L("Kartada kórset", "Show on chart", "Xaritada ko‘rsat", "Показать на карте"),
 "year_h": L("Jıl boyı juldız toparları", "A year of constellations", "Yil bo‘yi yulduz turkumlari", "Созвездия на весь год"),
 "quiz_h": L("Juldız toparın tap", "Name that constellation", "Yulduz turkumini top", "Угадай созвездие"),
 "quiz_p": L("Tek juldızlar hám sızıqlar kórsetiledi. 10 soraw — neshewin tabasań?", "Only the stars and lines are shown. 10 rounds — how many can you name?",
             "Faqat yulduzlar va chiziqlar ko‘rsatiladi. 10 savol — nechtasini topasan?", "Показаны только звёзды и линии. 10 вопросов — сколько угадаешь?"),
 "start": L("Baslaw", "Start", "Boshlash", "Начать"), "again": L("Jáne oynaw", "Play again", "Yana o‘ynash", "Ещё раз"),
 "q_of": L("{n} / 10 soraw", "Question {n} of 10", "{n} / 10 savol", "Вопрос {n} из 10"),
 "right": L("Durıs!", "Correct!", "To‘g‘ri!", "Верно!"), "wrong": L("Qáte — bul {n}.", "Not quite — it’s {n}.", "Noto‘g‘ri — bu {n}.", "Не совсем — это {n}."),
 "score": L("Nátiyje: {s} / 10", "Score: {s} / 10", "Natija: {s} / 10", "Результат: {s} / 10"),
 "best_s": L("Eń jaqsı nátiyjeń: {b}", "Your best: {b}", "Eng yaxshi natijang: {b}", "Твой рекорд: {b}"),
 "grade": [L("Jaqsı baslaw! Juldız toparların kesh aspanda tekserip kór.", "Good start! Check the constellations in tonight’s sky.", "Yaxshi boshlanish! Yulduz turkumlarini kechki osmonda tekshirib ko‘r.", "Хорошее начало! Проверь созвездия на вечернем небе."),
           L("Ájayıp! Sen aspandı jaqsı bilesiń.", "Great! You know your sky.", "Ajoyib! Sen osmonni yaxshi bilasan.", "Отлично! Ты хорошо знаешь небо."),
           L("Haqıyqıy juldız baqlawshı! 🌟", "A true stargazer! 🌟", "Haqiqiy yulduz kuzatuvchi! 🌟", "Настоящий звездочёт! 🌟")],
 "open": L("Ashıw", "Open", "Ochish", "Открыть"),
 "ancest_h": L("Bizdiń aspan ilimpazlarımız", "Our region’s star-watchers", "Bizning osmon olimlarimiz", "Наши звездочёты"),
 "ancest": L("Bul juldız toparlarınıń barlıǵı Ulıǵbektiń Samarqandta 1437-jılı dúzgen 1018 juldızlı katalogında bar. Al Beruniy — Xorezmde, búgingi Qaraqalpaqstan jerinde tuwılǵan alım — juldızlar hám kalendarlar haqqında kitaplar jazǵan. Kóp juldız atları (Aldebaran, Deneb, Vega) arab tilinen kelgen.",
             "All of these constellations are in the catalogue of 1,018 stars made by Ulugh Beg in Samarkand in 1437. Al-Biruni — born in Khwarezm, on the land of today’s Karakalpakstan — wrote books about the stars and calendars. Many star names (Aldebaran, Deneb, Vega) come from Arabic.",
             "Bu yulduz turkumlarining barchasi Ulug‘bekning 1437-yilda Samarqandda tuzgan 1018 yulduzli katalogida bor. Beruniy esa — Xorazmda, bugungi Qoraqalpog‘iston yerida tug‘ilgan olim — yulduzlar va kalendarlar haqida kitoblar yozgan. Ko‘p yulduz nomlari (Aldebaran, Deneb, Vega) arab tilidan kelgan.",
             "Все эти созвездия есть в каталоге из 1018 звёзд, составленном Улугбеком в Самарканде в 1437 году. Аль-Беруни, родившийся в Хорезме — на земле нынешнего Каракалпакстана, — писал книги о звёздах и календарях. Многие имена звёзд (Альдебаран, Денеб, Вега) пришли из арабского."),
 "credit": L("Juldız orınları: Hipparcos katalogı, d3-celestial (Olaf Frohn, BSD) arqalı. Esaplawlar Kegeyli ushın, Tashkent waqtı (UTC+5).", "Star positions: Hipparcos catalogue via d3-celestial (Olaf Frohn, BSD licence). Worked out for Kegeyli, Tashkent time (UTC+5).",
             "Yulduz o‘rinlari: Hipparcos katalogi, d3-celestial (Olaf Frohn, BSD) orqali. Hisob Kegeyli uchun, Toshkent vaqti (UTC+5).", "Положения звёзд: каталог Hipparcos через d3-celestial (Олаф Фрон, лицензия BSD). Расчёт для Кегейли, ташкентское время (UTC+5)."),
 "chart_lab": L("{n} juldız toparınıń kartası", "Star chart of {n}", "{n} yulduz turkumi xaritasi", "Карта созвездия {n}"),
 "dome_lab": L("Kegeyli ústindegi pútkil aspan", "The whole sky above Kegeyli", "Kegeyli ustidagi butun osmon", "Всё небо над Кегейли"),
 "dome_tip": L("Aspan kartasın basıńnıń ústine kóterip, arqanı arqaǵa qarat.", "Hold the map over your head with N pointing north.", "Xaritani boshing ustiga ko‘tarib, Sh ni shimolga qarat.", "Держи карту над головой, «С» — на север."),
 "dirs": L(["arqa", "arqa-shıǵıs", "shıǵıs", "qubla-shıǵıs", "qubla", "qubla-batıs", "batıs", "arqa-batıs"], ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"],
           ["shimol", "shimoli-sharq", "sharq", "janubi-sharq", "janub", "janubi-g‘arb", "g‘arb", "shimoli-g‘arb"], ["север", "северо-восток", "восток", "юго-восток", "юг", "юго-запад", "запад", "северо-запад"]),
 "dir4": L(["A", "Sh", "Q", "B"], ["N", "E", "S", "W"], ["Sh", "Shq", "J", "G‘"], ["С", "В", "Ю", "З"]),
 "nojs": L("Bul bet JavaScript penen isleydi.", "This page needs JavaScript.", "Bu sahifa JavaScript bilan ishlaydi.", "Для этой страницы нужен JavaScript."),
}


def _pick(v, i):
    if isinstance(v, tuple) and len(v) == 4:
        return v[i]
    if isinstance(v, dict):
        return {k: _pick(x, i) for k, x in v.items()}
    if isinstance(v, list):
        return [_pick(x, i) for x in v]
    return v


def body(i, lang, up, href, more, sp):
    t = _pick(T, i)
    sky = json.load(open(_DATA))
    cons = [{"m": c["m"], "key": c["key"], "ab": c["ab"], "c": c["c"], "view": c["view"], "name": c["name"][i], "lat": c["lat"], "mean": c["mean"][i],
             "star": list(c["star"]), "story": c["story"][i], "local": c["local"][i],
             "steps": [[s[0][i], s[1], s[2], s[3]] for s in c["steps"]],
             "dso": [[d[0], d[1][i], d[2], d[3], d[4], d[5][i]] for d in c["dso"]]} for c in CONS]
    data = json.dumps({"t": t, "lang": lang, "cons": cons, "stars": sky["stars"], "lines": sky["lines"],
                       "names": {str(k): v[i] for k, v in NAMES.items()}, "monf": sp.MONF[i], "mon": sp.MON[i]},
                      ensure_ascii=False, separators=(",", ":"))
    tg = lambda k, on: f'<label class="cn-tg"><input type="checkbox" id="cnT{k}"{" checked" if on else ""}> {t[k.lower()]}</label>'
    head = (f'<div class="gmhero cn-hero"><span class="gmkick">✨ {t["kick"]}</span><h2 id="cnHead">{t["this"]}</h2><p>{t["p"]}</p></div>'
            f'<noscript><p>{t["nojs"]}</p></noscript>'
            f'<nav class="cn-strip" id="cnStrip" aria-label="{t["year_h"]}"></nav>')
    card = (f'<section class="cn-card" id="cnCard" aria-live="polite"><div class="cn-chartw"><svg id="cnChart" class="cn-chart" viewBox="0 0 600 600" role="img"></svg>'
            f'<div class="cn-tgs">{tg("Lines", True)}{tg("Names", True)}</div></div>'
            f'<div class="cn-info"><span class="spc-lab" id="cnMon"></span><h2 id="cnName"></h2><p class="cn-lat" id="cnLat"></p>'
            f'<div class="cn-facts" id="cnFacts"></div>'
            f'<h3>🧭 {t["find_h"]}</h3><ol class="cn-steps" id="cnSteps"></ol>'
            f'<button type="button" class="btn p cn-play" id="cnPlay">▶ {t["play"]}</button></div></section>')
    where = (f'<section class="cn-where"><div class="cn-domew"><svg id="cnDome" class="cn-dome" viewBox="0 0 520 520" role="img" aria-label="{t["dome_lab"]}"></svg></div>'
             f'<div class="cn-wx"><h2>🔭 {t["where_h"]}</h2><p class="spc-lab" id="cnWDate"></p>'
             f'<label class="cn-time"><span>{t["time"]}: <b id="cnTimeL"></b></span><input type="range" id="cnTime" min="0" max="66" step="1" value="18"></label>'
             f'<p class="cn-look" id="cnLook"></p><p id="cnBest"></p><p class="spc-soft">✊ {t["fist"]}</p><p class="spc-soft">🗺️ {t["dome_tip"]}</p></div></section>')
    story = (f'<div class="spc-two cn-two"><section class="spc-box cn-story"><h3>📜 {t["story_h"]}</h3><p id="cnStory"></p></section>'
             f'<section class="spc-box cn-local"><h3>💡 {t["local_h"]}</h3><p id="cnLocal"></p></section></div>'
             f'<section class="spc-sec"><h2>💎 {t["dso_h"]}</h2><div class="cn-dso" id="cnDso"></div></section>')
    quiz = (f'<section class="cn-quiz" id="cnQuiz"><div class="cn-qh"><h2>🎯 {t["quiz_h"]}</h2><p>{t["quiz_p"]}</p></div>'
            f'<div class="cn-qb" id="cnQb"><button type="button" class="btn p" id="cnQStart">▶ {t["start"]}</button><p class="spc-soft" id="cnQBest"></p></div></section>')
    anc = (f'<section class="spc-box cn-anc"><h3>🏛️ {t["ancest_h"]}</h3><p>{t["ancest"]}</p><p class="spc-soft">⭐ {t["credit"]}</p></section>')
    return head + card + where + story + quiz + anc + more + f'<script>var CND={data};</script><script>{sp.MODEL}</script><script>{APP}</script>'


APP = r"""
(function () {
  var D = CND, t = D.t, S = SKY, R = Math.PI / 180, HOUR = 36e5, DAY = 864e5, TZ = 5, NS = "http://www.w3.org/2000/svg";
  function $(id) { return document.getElementById(id); }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function loc(x) { return new Date(x + TZ * HOUR); }
  function at(y, m, d, h, mi) { return Date.UTC(y, m, d, h || 0, mi || 0) - TZ * HOUR; }
  function fmt(s, o) { return s.replace(/\{(\w+)\}/g, function (_, k) { return o[k]; }); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  var HIP = {}; D.stars.forEach(function (s, k) { if (s[4]) HIP[s[4]] = k; });
  function star(h) { var k = HIP[h]; return k == null ? null : D.stars[k]; }
  function col(bv) { return bv < 0 ? "#a9c8ff" : bv < .3 ? "#dbe6ff" : bv < .6 ? "#fff7ea" : bv < 1 ? "#ffe0a8" : "#ffb070"; }
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // ---- stereographic projection, north up, east to the LEFT (as seen when looking up)
  function proj(v, size) {
    var a0 = v[0] * R, d0 = v[1] * R, sc = size / 2 / (2 * Math.tan(v[2] * R / 2)), c = size / 2;
    return function (ra, dec) {
      var a = ra * R, d = dec * R, cc = Math.sin(d0) * Math.sin(d) + Math.cos(d0) * Math.cos(d) * Math.cos(a - a0);
      if (cc < -0.2) return null;
      var k = 2 / (1 + cc), x = k * Math.cos(d) * Math.sin(a - a0), y = k * (Math.cos(d0) * Math.sin(d) - Math.sin(d0) * Math.cos(d) * Math.cos(a - a0));
      return [c - x * sc, c - y * sc];
    };
  }
  function short(n) { var m = / \(/.test(n) ? null : /M\d+/.exec(n); return m ? m[0] : n.replace(/ \(.*/, ""); }
  function rad(m, k) { return Math.max(.7, (5.3 - m) * k); }
  function inBox(p, s, m) { return p && p[0] > -m && p[1] > -m && p[0] < s + m && p[1] < s + m; }
  // ---- state
  var nowL = loc(Date.now()), curM = nowL.getUTCMonth() + 1, sel = curM, stepOn = -1, playT = null;
  var hm = /^#m(\d{1,2})$/.exec(location.hash); if (hm && +hm[1] >= 1 && +hm[1] <= 12) sel = +hm[1];
  function C() { return D.cons.filter(function (c) { return c.m === sel; })[0]; }
  // ---- month strip with mini figures
  function mini(c, s) {
    var P = proj(c.view, s), h = "";
    (D.lines[c.ab] || []).forEach(function (seg) {
      var pts = seg.map(function (q) { return P(q[0], q[1]); }).filter(Boolean);
      if (pts.length > 1) h += '<polyline points="' + pts.map(function (p) { return p[0].toFixed(1) + "," + p[1].toFixed(1); }).join(" ") + '"/>';
    });
    return '<svg viewBox="0 0 ' + s + ' ' + s + '" aria-hidden="true" class="cn-mini" style="--c:' + c.c + '">' + h + '</svg>';
  }
  function strip() {
    $("cnStrip").innerHTML = D.cons.map(function (c) {
      return '<button type="button" class="cn-mo' + (c.m === sel ? " on" : "") + (c.m === curM ? " cur" : "") + '" data-m="' + c.m + '" aria-pressed="' + (c.m === sel) + '" style="--c:' + c.c + '">' +
        '<small>' + D.mon[c.m - 1] + (c.m === curM ? ' · ' + t.now : '') + '</small>' + mini(c, 80) + '<b>' + esc(c.name) + '</b></button>';
    }).join("");
    Array.prototype.forEach.call($("cnStrip").children, function (b) { b.onclick = function () { go(+b.dataset.m); }; });
    var on = $("cnStrip").querySelector(".on"); if (on && on.scrollIntoView && $("cnStrip").scrollWidth > $("cnStrip").clientWidth) $("cnStrip").scrollLeft = on.offsetLeft - $("cnStrip").clientWidth / 2 + on.clientWidth / 2;
  }
  function go(m) { sel = m; stepOn = -1; stopPlay(); history.replaceState(null, "", "#m" + m); strip(); render(); }
  // ---- big chart
  function chart() {
    var c = C(), s = 600, P = proj(c.view, s), h = '<defs><radialGradient id="cnBg" cx="50%" cy="45%" r="70%"><stop offset="0" stop-color="#16244a"/><stop offset="1" stop-color="#060b1c"/></radialGradient>' +
      '<marker id="cnAr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 10 5 0 10z" fill="#fde047"/></marker></defs>' +
      '<rect width="600" height="600" rx="22" fill="url(#cnBg)"/>';
    var other = "", mine = "";
    Object.keys(D.lines).forEach(function (ab) {
      D.lines[ab].forEach(function (seg) {
        var pts = seg.map(function (q) { return P(q[0], q[1]); });
        if (pts.some(function (p) { return !p; }) || !pts.some(function (p) { return inBox(p, s, 0); })) return;
        var d = "M" + pts.map(function (p) { return p[0].toFixed(1) + " " + p[1].toFixed(1); }).join("L");
        if (ab === c.ab) mine += '<path d="' + d + '" pathLength="1"/>'; else other += '<path d="' + d + '"/>';
      });
    });
    h += '<g class="cn-lo">' + other + '</g><g class="cn-lm" style="--c:' + c.c + '">' + mine + '</g><g class="cn-st">';
    D.stars.forEach(function (st) {
      var p = P(st[0], st[1]); if (!inBox(p, s, 4)) return;
      h += '<circle cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" r="' + rad(st[2], 1.35).toFixed(2) + '" fill="' + col(st[3]) + '"' + (st[2] < 2.2 ? ' class="br"' : '') + '/>';
    });
    h += '</g><g class="cn-ds">';
    c.dso.forEach(function (d) { var p = P(d[2], d[3]); if (inBox(p, s, -8)) h += '<g data-d="' + d[0] + '"><ellipse cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" rx="9" ry="6"/><text x="' + p[0].toFixed(1) + '" y="' + (p[1] + 21).toFixed(1) + '" text-anchor="middle">' + esc(short(d[1])) + '</text></g>'; });
    h += '</g><g class="cn-nm">';
    Object.keys(D.names).forEach(function (k) {
      var st = star(+k); if (!st) return; var p = P(st[0], st[1]); if (!inBox(p, s, -12)) return;
      var r = rad(st[2], 1.35), right = p[0] < s - 110;
      h += '<text x="' + (p[0] + (right ? r + 5 : -r - 5)).toFixed(1) + '" y="' + (p[1] + 4).toFixed(1) + '"' + (right ? '' : ' text-anchor="end"') + '>' + esc(D.names[k]) + '</text>';
    });
    h += '</g><g id="cnHl"></g><text class="cn-cl" x="24" y="44" style="fill:' + c.c + '">' + esc(c.name) + '</text><text class="cn-cl2" x="24" y="66">' + esc(c.lat) + '</text>' +
      '<g class="cn-cmp"><text x="300" y="590">' + t.dir4[2] + '</text><text x="300" y="20">' + t.dir4[0] + '</text><text x="584" y="304">' + t.dir4[3] + '</text><text x="16" y="304">' + t.dir4[1] + '</text></g>';
    var svg = $("cnChart"); svg.innerHTML = h; svg.setAttribute("aria-label", fmt(t.chart_lab, { n: c.name }));
    svg.classList.remove("draw"); void svg.getBoundingClientRect(); if (!reduce) svg.classList.add("draw");
    svg.classList.toggle("nol", !$("cnTLines").checked); svg.classList.toggle("non", !$("cnTNames").checked);
    chart.P = P;
  }
  function highlight(k) {
    var c = C(), g = $("cnHl"), P = chart.P, h = "";
    Array.prototype.forEach.call(document.querySelectorAll("#cnSteps li"), function (li, j) { li.classList.toggle("on", j === k); li.setAttribute("aria-current", j === k ? "step" : "false"); });
    if (k < 0) { g.innerHTML = ""; return; }
    var s = c.steps[k];
    if (s[2].length > 1) {
      var pts = s[2].map(function (x) { var st = star(x); return st && P(st[0], st[1]); }).filter(Boolean);
      h += '<polyline class="cn-arw" marker-end="url(#cnAr)" points="' + pts.map(function (p) { return p[0].toFixed(1) + "," + p[1].toFixed(1); }).join(" ") + '"/>';
    }
    s[1].forEach(function (x) { var st = star(x); if (!st) return; var p = P(st[0], st[1]); if (p) h += '<circle class="cn-ring" cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" r="' + (rad(st[2], 1.35) + 7).toFixed(1) + '"/>'; });
    if (s[3]) c.dso.forEach(function (d) { if (d[0] !== s[3]) return; var p = P(d[2], d[3]); if (p) h += '<circle class="cn-ring dso" cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" r="16"/>'; });
    g.innerHTML = h;
  }
  function stopPlay() { if (playT) { clearInterval(playT); playT = null; } var b = $("cnPlay"); if (b) b.classList.remove("on"); }
  // ---- info panel
  function info() {
    var c = C(), yr = nowL.getUTCFullYear(), st = D.names[c.star[0]] || "", ly = c.star[1], left = Math.round(yr - ly);
    $("cnHead").textContent = (sel === curM ? t.this + ": " : D.monf[sel - 1] + ": ") + c.name;
    $("cnMon").textContent = D.monf[c.m - 1];
    $("cnName").textContent = c.name; $("cnName").style.color = c.c;
    $("cnLat").textContent = c.lat + " · " + c.mean;
    var lyS = (ly < 100 ? String(ly).replace(".", D.lang === "en" ? "." : ",") : String(Math.round(ly)).replace(/\B(?=(\d{3})+(?!\d))/g, D.lang === "en" ? "," : " "));
    $("cnFacts").innerHTML = '<div><small>' + t.f_mean + '</small><b>' + esc(c.mean) + '</b></div>' +
      '<div><small>' + t.f_star + '</small><b>' + esc(st) + '</b><span>' + lyS + ' ' + t.ly + '</span></div>' +
      '<div class="lt"><small>' + t.f_light + '</small><b>' + (left > 0 ? left : fmt(t.light_old, { n: lyS })) + '</b><span>' + (left > 0 ? fmt(t.light_note, { y: left }) : "") + '</span></div>';
    $("cnSteps").innerHTML = c.steps.map(function (s, j) { return '<li tabindex="0" role="button"><span class="cn-sn">' + (j + 1) + '</span><span>' + esc(s[0]) + '</span></li>'; }).join("");
    Array.prototype.forEach.call($("cnSteps").children, function (li, j) {
      li.onclick = function () { stopPlay(); stepOn = stepOn === j ? -1 : j; highlight(stepOn); };
      li.onkeydown = function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); li.onclick(); } };
    });
    $("cnStory").textContent = c.story; $("cnLocal").textContent = c.local;
    $("cnDso").innerHTML = c.dso.map(function (d) {
      return '<div class="cn-d"><span class="cn-tool ' + d[4] + '">' + (d[4] === "eye" ? "👁️ " : d[4] === "bino" ? "🔭 " : "🔬 ") + t.tool[d[4]] + '</span><b>' + esc(d[1]) + '</b><p>' + esc(d[5]) + '</p>' +
        '<button type="button" class="spc-b" data-d="' + d[0] + '">📍 ' + t.show + '</button></div>';
    }).join("");
    Array.prototype.forEach.call($("cnDso").querySelectorAll("button"), function (b) {
      b.onclick = function () {
        stopPlay(); var d = c.dso.filter(function (x) { return x[0] === b.dataset.d; })[0], P = chart.P, p = P(d[2], d[3]);
        highlight(-1); stepOn = -1;
        if (p && p[0] > 0 && p[0] < 600 && p[1] > 0 && p[1] < 600) $("cnHl").innerHTML = '<circle class="cn-ring dso" cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" r="16"/>';
        $("cnChart").scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "center" });
      };
    });
  }
  // ---- where to look: all-sky dome
  function altaz(ra, dec, tm) {
    var H = (S.gmst(tm) + S.LON - ra) * R, d = dec * R, p = S.LAT * R;
    var alt = Math.asin(Math.sin(p) * Math.sin(d) + Math.cos(p) * Math.cos(d) * Math.cos(H));
    var az = Math.atan2(-Math.cos(d) * Math.sin(H), Math.sin(d) * Math.cos(p) - Math.cos(d) * Math.sin(p) * Math.cos(H));
    return { alt: alt / R, az: (az / R + 360) % 360 };
  }
  function fists(n) {
    var w = t.fw, k = w.length === 1 ? 0 : w.length === 2 ? (n === 1 ? 0 : 1) : (n % 10 === 1 && n % 100 !== 11 ? 0 : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? 1 : 2);
    return n + " " + w[k];
  }
  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  function dirName(az) { return t.dirs[Math.round(az / 45) % 8]; }
  function whereDay() { if (sel === curM) return [nowL.getUTCFullYear(), nowL.getUTCMonth(), nowL.getUTCDate()]; var y = nowL.getUTCFullYear() + (sel < curM ? 1 : 0); return [y, sel - 1, 15]; }
  function slotTime(v) { var d = whereDay(); return at(d[0], d[1], d[2], 17, 0) + v * 10 * 6e4; }     // 17:00 + v × 10 min (to 04:00)
  function centre(c) {                       // mean of the figure's points
    var x = 0, y = 0, z = 0;
    (D.lines[c.ab] || []).forEach(function (seg) { seg.forEach(function (q) { var a = q[0] * R, d = q[1] * R; x += Math.cos(d) * Math.cos(a); y += Math.cos(d) * Math.sin(a); z += Math.sin(d); }); });
    return [(Math.atan2(y, x) / R + 360) % 360, Math.atan2(z, Math.sqrt(x * x + y * y)) / R];
  }
  function dome() {
    var c = C(), tm = slotTime(+$("cnTime").value), W = 520, cx = 260, cy = 260, Rr = 240;
    function xy(a) { if (a.alt < 0) return null; var r = (90 - a.alt) / 90 * Rr; return [cx - r * Math.sin(a.az * R), cy - r * Math.cos(a.az * R)]; }
    var sun = S.sunPos(tm), dk = sun.alt < -10 ? 1 : sun.alt < -6 ? .7 : sun.alt < 0 ? .4 : .15;
    var h = '<defs><radialGradient id="cnDg"><stop offset="0" stop-color="' + (dk > .9 ? "#0b1638" : dk > .5 ? "#1e3a6e" : "#4a78b5") + '"/><stop offset="1" stop-color="' + (dk > .9 ? "#060b1c" : dk > .5 ? "#13284f" : "#86a9d6") + '"/></radialGradient>' +
      '<clipPath id="cnDc"><circle cx="260" cy="260" r="240"/></clipPath></defs><circle cx="260" cy="260" r="248" class="cn-rim"/><circle cx="260" cy="260" r="240" fill="url(#cnDg)"/><g clip-path="url(#cnDc)">';
    [30, 60].forEach(function (a) { h += '<circle cx="260" cy="260" r="' + ((90 - a) / 90 * Rr).toFixed(1) + '" class="cn-alt"/>'; });
    var ol = "", ml = "";
    Object.keys(D.lines).forEach(function (ab) {
      D.lines[ab].forEach(function (seg) {
        var pts = seg.map(function (q) { return xy(altaz(q[0], q[1], tm)); });
        var d = "", pen = false; pts.forEach(function (p) { if (p) { d += (pen ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1); pen = true; } else pen = false; });
        if (!d) return; if (ab === c.ab) ml += '<path d="' + d + '"/>'; else ol += '<path d="' + d + '"/>';
      });
    });
    h += '<g class="cn-dl">' + ol + '</g><g class="cn-dm" style="--c:' + c.c + '">' + ml + '</g><g>';
    var lim = dk > .9 ? 4.6 : dk > .5 ? 3 : dk > .3 ? 1.5 : -2;
    D.stars.forEach(function (st) { if (st[2] > lim) return; var p = xy(altaz(st[0], st[1], tm)); if (p) h += '<circle cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" r="' + rad(st[2], .78).toFixed(2) + '" fill="' + col(st[3]) + '"/>'; });
    h += '</g>';
    var mp = S.moonPos(tm), mq = xy(mp);
    if (mq) { var ph = S.phase(tm); h += '<g class="cn-moon"><circle cx="' + mq[0].toFixed(1) + '" cy="' + mq[1].toFixed(1) + '" r="9" fill="#f6efcf" opacity="' + (.35 + .65 * ph.illum).toFixed(2) + '"/><text x="' + (mq[0] + 13).toFixed(1) + '" y="' + (mq[1] + 4).toFixed(1) + '">' + t.moon + '</text></g>'; }
    S.PLANETS.forEach(function (pk) { var pl = S.planet(pk, tm), pp = xy(pl); if (pp && pl.elong > 12) h += '<g class="cn-pl"><circle cx="' + pp[0].toFixed(1) + '" cy="' + pp[1].toFixed(1) + '" r="3.6"/></g>'; });
    var ce = centre(c), ca = altaz(ce[0], ce[1], tm), cq = xy(ca);
    if (cq) h += '<text class="cn-dn" x="' + cq[0].toFixed(1) + '" y="' + (cq[1] - 14).toFixed(1) + '" text-anchor="middle" style="fill:' + c.c + '">' + esc(c.name) + '</text>';
    h += '</g>';
    var L4 = [[260, 8, 0], [6, 264, 1], [260, 518, 2], [514, 264, 3]];
    L4.forEach(function (q) { h += '<text class="cn-dir" x="' + q[0] + '" y="' + q[1] + '" text-anchor="middle">' + t.dir4[q[2]] + '</text>'; });
    $("cnDome").innerHTML = h;
    var lt = loc(tm); $("cnTimeL").textContent = pad(lt.getUTCHours()) + ":" + pad(lt.getUTCMinutes());
    var wd = whereDay(); $("cnWDate").textContent = fmt(t.where_on, { d: wd[2] + " " + D.mon[wd[1]] + " " + wd[0] });
    var tx;
    if (sun.alt > -6) tx = "☀️ " + t.day + " ";
    else tx = "";
    if (ca.alt < 0) tx += "⬇️ " + t.below;
    else if (ca.alt > 78) tx += "⬆️ " + t.overhead;
    else tx += "👉 " + cap(fmt(t.look, { dir: dirName(ca.az), alt: Math.round(ca.alt), f: fists(Math.max(1, Math.round(ca.alt / 10))) }) + (ca.alt < 12 ? " " + t.low : ""));
    $("cnLook").innerHTML = esc(tx).replace(/(\d+°)/, "<b>$1</b>");
    // best time this evening/night (dark sky)
    var best = null;
    for (var v = 0; v <= 66; v++) { var tt = slotTime(v); if (S.sunPos(tt).alt > -9) continue; var a = altaz(ce[0], ce[1], tt); if (!best || a.alt > best.a.alt) best = { t: tt, a: a }; }
    if (best && best.a.alt > 8) { var bl = loc(best.t); $("cnBest").innerHTML = "⭐ " + esc(fmt(t.best, { t: pad(bl.getUTCHours()) + ":" + pad(bl.getUTCMinutes()), alt: Math.round(best.a.alt), dir: dirName(best.a.az) })); }
    else $("cnBest").textContent = "⭐ " + t.never;
    dome.best = best;
  }
  // ---- quiz
  var Q = null;
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), x = a[i]; a[i] = a[j]; a[j] = x; } return a; }
  function qBest() { try { return +localStorage.getItem("cn_quiz_best_v1") || 0; } catch (e) { return 0; } }
  function qFig(c) {
    var s = 300, P = proj(c.view, s), h = '<rect width="300" height="300" rx="18" fill="#08112a"/>', rot = Q.rot;
    D.stars.forEach(function (st) { if (st[2] > 4.6) return; var p = P(st[0], st[1]); if (inBox(p, s, 0)) h += '<circle cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" r="' + rad(st[2], .85).toFixed(2) + '" fill="' + col(st[3]) + '"/>'; });
    (D.lines[c.ab] || []).forEach(function (seg) { var pts = seg.map(function (q) { return P(q[0], q[1]); }).filter(Boolean); h += '<polyline class="cn-ql" points="' + pts.map(function (p) { return p[0].toFixed(1) + "," + p[1].toFixed(1); }).join(" ") + '"/>'; });
    return '<svg viewBox="0 0 300 300" class="cn-qf" role="img" aria-label="?"><g transform="rotate(' + rot + ' 150 150)">' + h + '</g></svg>';
  }
  function qStart() { Q = { order: shuffle(D.cons.slice()).concat(shuffle(D.cons.slice())).slice(0, 10), n: 0, s: 0, rot: 0 }; qAsk(); }
  function qAsk() {
    var c = Q.order[Q.n]; Q.rot = [0, 0, -25, 20, 35, -40][Math.floor(Math.random() * 6)];
    var opts = shuffle([c].concat(shuffle(D.cons.filter(function (x) { return x !== c; })).slice(0, 3)));
    $("cnQb").innerHTML = '<div class="cn-qtop"><span>' + fmt(t.q_of, { n: Q.n + 1 }) + '</span><span class="cn-qbar"><i style="width:' + (Q.n * 10) + '%"></i></span><b>' + Q.s + '</b></div>' + qFig(c) +
      '<div class="cn-qo">' + opts.map(function (o) { return '<button type="button" class="cn-qbtn" data-k="' + o.key + '">' + esc(o.name) + '</button>'; }).join("") + '</div><p class="cn-qmsg" id="cnQMsg" aria-live="polite"></p>';
    Array.prototype.forEach.call($("cnQb").querySelectorAll(".cn-qbtn"), function (b) {
      b.onclick = function () {
        if (Q.done) return; Q.done = true; var ok = b.dataset.k === c.key;
        if (ok) Q.s++;
        Array.prototype.forEach.call($("cnQb").querySelectorAll(".cn-qbtn"), function (x) { x.disabled = true; if (x.dataset.k === c.key) x.classList.add("ok"); });
        if (!ok) b.classList.add("no");
        $("cnQMsg").textContent = ok ? "✅ " + t.right : "❌ " + fmt(t.wrong, { n: c.name });
        setTimeout(function () { Q.done = false; Q.n++; if (Q.n < 10) qAsk(); else qEnd(); }, ok ? 900 : 1700);
      };
    });
  }
  function qEnd() {
    var b = qBest(); if (Q.s > b) { b = Q.s; try { localStorage.setItem("cn_quiz_best_v1", b); } catch (e) {} }
    $("cnQb").innerHTML = '<div class="cn-qend"><div class="cn-qsc">' + Q.s + '<small>/10</small></div><p><b>' + fmt(t.score, { s: Q.s }) + '</b></p><p>' + t.grade[Q.s >= 9 ? 2 : Q.s >= 6 ? 1 : 0] + '</p>' +
      '<p class="spc-soft">' + fmt(t.best_s, { b: b }) + '</p><button type="button" class="btn p" id="cnQAgain">↻ ' + t.again + '</button></div>';
    $("cnQAgain").onclick = qStart;
  }
  // ---- wiring
  function render() { chart(); info(); highlight(stepOn); var b = defaultTime(); $("cnTime").value = b; dome(); }
  function defaultTime() {                     // 21:00 (later in summer, once the sky is dark), or the best dark time if it is not up then
    var v21 = 24, ce = centre(C());
    while (v21 < 50 && S.sunPos(slotTime(v21)).alt > -10) v21 += 3;
    if (altaz(ce[0], ce[1], slotTime(v21)).alt > 15) return v21;
    var best = 24, ba = -99; for (var v = 0; v <= 66; v++) { var tt = slotTime(v); if (S.sunPos(tt).alt > -12) continue; var a = altaz(ce[0], ce[1], tt).alt; if (a > ba) { ba = a; best = v; } }
    return best;
  }
  $("cnTLines").onchange = function () { $("cnChart").classList.toggle("nol", !this.checked); };
  $("cnTNames").onchange = function () { $("cnChart").classList.toggle("non", !this.checked); };
  $("cnTime").oninput = dome;
  $("cnPlay").onclick = function () {
    if (playT) { stopPlay(); return; }
    var c = C(), k = 0; this.classList.add("on"); stepOn = 0; highlight(0);
    playT = setInterval(function () { k++; if (k >= c.steps.length) { stopPlay(); return; } stepOn = k; highlight(k); }, 3200);
  };
  $("cnQStart").onclick = qStart;
  addEventListener("hashchange", function () { var h = /^#m(\d{1,2})$/.exec(location.hash); if (h && +h[1] >= 1 && +h[1] <= 12 && +h[1] !== sel) go(+h[1]); });
  var b0 = qBest(); if (b0) $("cnQBest").textContent = fmt(t.best_s, { b: b0 });
  document.addEventListener("keydown", function (e) {
    if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName) || !e.altKey) return;
    if (e.key === "ArrowLeft") go(sel === 1 ? 12 : sel - 1); if (e.key === "ArrowRight") go(sel === 12 ? 1 : sel + 1);
  });
  var sx = null, cw = $("cnChart");
  cw.addEventListener("touchstart", function (e) { sx = e.touches[0].clientX; }, { passive: true });
  cw.addEventListener("touchend", function (e) { if (sx == null) return; var dx = e.changedTouches[0].clientX - sx; sx = null; if (Math.abs(dx) > 70) go(dx < 0 ? (sel === 12 ? 1 : sel + 1) : (sel === 1 ? 12 : sel - 1)); });
  window.CNX = { proj: proj, altaz: altaz, centre: centre, cons: D.cons, star: star };
  strip(); render();
})();
"""
