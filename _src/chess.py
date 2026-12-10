# Chess (games/chess/). Prefix cz-. Three ways to play on one board:
#   computer  6 levels, thinks in a Web Worker (portal/chess-ai.js); works for every visitor, saved on the device
#   two       two players on one phone (pass and play)
#   online    portal members against each other with clocks, rating (Elo) and leaderboards: portal/sql/72-chess.sql,
#             results confirmed by the Edge Function portal/functions/chess-referee
# Rules live in ONE file, portal/chess-core.js (page, worker, referee and tests share it). Page code: _src/chess_app.js
# (kept as a real .js file so it can be syntax-checked; inlined below). Styles are in CSS here, not in style.css.
# Tests: node portal/tests/unit/chess_test.js · portal/tests/rls/72-chess.sql · portal/tests/functions/chess_referee_test.mjs
#        python3 portal/tests/ui/check_chess.py (needs a build)
import hashlib
import json
import os

SUB = "games/chess/"
L = lambda a, b, c, d: (a, b, c, d)
NAME = L("Shaxmat", "Chess", "Shaxmat", "Шахматы")
DESC = L("Mektep shaxmatı: kompyuterge qarsı 6 dárejede oyna, bir telefonda eki adam oyna yamasa klaslaslarıń menen onlayn jarıs. Reyting hám klasslar jarısı bar.",
         "School chess: play the computer on 6 levels, two players on one phone, or challenge schoolmates online. With ratings and a class-against-class table.",
         "Maktab shaxmati: kompyuterga qarshi 6 darajada o‘yna, bitta telefonda ikki kishi o‘yna yoki sinfdoshlaring bilan onlayn bellash. Reyting va sinflar bellashuvi bor.",
         "Школьные шахматы: играй с компьютером на 6 уровнях, вдвоём на одном телефоне или онлайн с одноклассниками. Есть рейтинг и турнир классов.")
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)


def _ver():
    h = hashlib.sha1()
    for f in ("portal/chess-core.js", "portal/chess-ai.js"):
        h.update(open(os.path.join(_ROOT, f), "rb").read())
    return h.hexdigest()[:10]


T = {
 "lead": L("Shaxmat oylawdı, sabırlılıqtı hám aldınnan joba dúziwdi úyretedi. Kompyuter menen shınıǵ, soń klaslaslarıńdı jarısqa shaqır!",
           "Chess trains thinking, patience and planning ahead. Practise against the computer, then challenge your schoolmates!",
           "Shaxmat fikrlashni, sabrni va oldindan reja tuzishni o‘rgatadi. Kompyuter bilan mashq qil, so‘ng sinfdoshlaringni bellashuvga chaqir!",
           "Шахматы учат думать, быть терпеливым и планировать наперёд. Потренируйся с компьютером, а потом вызови одноклассников!"),
 "nojs": L("Oyın ushın JavaScript kerek.", "The game needs JavaScript.", "O‘yin uchun JavaScript kerak.", "Для игры нужен JavaScript."),
 # modes
 "m_ai": L("Kompyuter", "Computer", "Kompyuter", "Компьютер"),
 "m_two": L("Eki oyınshı", "Two players", "Ikki o‘yinchi", "Два игрока"),
 "m_on": L("Onlayn", "Online", "Onlayn", "Онлайн"),
 # pieces / board
 "white": L("Aqlar", "White", "Oqlar", "Белые"), "black": L("Qaralar", "Black", "Qoralar", "Чёрные"),
 "random": L("Tosınnan", "Random", "Tasodifiy", "Случайно"),
 "you": L("Sen", "You", "Sen", "Ты"), "comp": L("Kompyuter", "Computer", "Kompyuter", "Компьютер"),
 "flip": L("Taxtanı awdarıw", "Flip the board", "Taxtani aylantirish", "Перевернуть доску"),
 "sound": L("Dawıs", "Sound", "Ovoz", "Звук"),
 "first": L("Basına", "First move", "Boshiga", "В начало"), "prev": L("Aldınǵı júris", "Previous move", "Oldingi yurish", "Предыдущий ход"),
 "next": L("Keyingi júris", "Next move", "Keyingi yurish", "Следующий ход"), "last": L("Aqırına", "Last move", "Oxiriga", "В конец"),
 "moves": L("Júrisler", "Moves", "Yurishlar", "Ходы"), "nomoves": L("Ele júris joq.", "No moves yet.", "Hali yurish yo‘q.", "Ходов пока нет."),
 "promo": L("Piyada qaysı figuraǵa aylansın?", "Promote the pawn to:", "Piyoda qaysi donaga aylansin?", "В какую фигуру превратить пешку?"),
 "pc_q": L("Ferz", "Queen", "Farzin", "Ферзь"), "pc_r": L("Ladya", "Rook", "Rux", "Ладья"), "pc_b": L("Pil", "Bishop", "Fil", "Слон"), "pc_n": L("At", "Knight", "Ot", "Конь"),
 # status
 "s_w": L("Aqlardıń júrisi", "White to move", "Oqlar yuradi", "Ход белых"), "s_b": L("Qaralardıń júrisi", "Black to move", "Qoralar yuradi", "Ход чёрных"),
 "s_you": L("Seniń júrisiń", "Your move", "Sening yurishing", "Твой ход"), "s_opp": L("Qarsılasıń oylap atır…", "Your opponent is thinking…", "Raqibing o‘ylayapti…", "Соперник думает…"),
 "s_think": L("Kompyuter oylap atır…", "The computer is thinking…", "Kompyuter o‘ylayapti…", "Компьютер думает…"),
 "s_check": L("Shax!", "Check!", "Shoh!", "Шах!"),
 "s_view": L("Aldınǵı júrislerdi kórip atırsań", "You are looking at earlier moves", "Oldingi yurishlarni ko‘ryapsan", "Ты смотришь прошлые ходы"),
 "r_w": L("Aqlar jeńdi", "White wins", "Oqlar yutdi", "Победа белых"), "r_b": L("Qaralar jeńdi", "Black wins", "Qoralar yutdi", "Победа чёрных"),
 "r_d": L("Teń oyın", "Draw", "Durang", "Ничья"),
 "r_win": L("Sen jeńdiń! 🎉", "You won! 🎉", "Sen yutding! 🎉", "Ты победил! 🎉"), "r_lose": L("Bul saparı utıldıń", "You lost this one", "Bu safar yutqazding", "В этот раз проигрыш"),
 "by_mate": L("mat", "checkmate", "mot", "мат"), "by_stalemate": L("pat (júris joq)", "stalemate (no moves)", "pat (yurish yo‘q)", "пат (нет ходов)"),
 "by_material": L("mat qoyıwǵa figura jetpeydi", "not enough pieces to checkmate", "mot qilishga dona yetmaydi", "недостаточно фигур для мата"),
 "by_repetition": L("pozitsiya úsh ret qaytalandı", "the same position three times", "pozitsiya uch marta takrorlandi", "троекратное повторение позиции"),
 "by_fifty": L("50 júris qaǵıydası", "the 50-move rule", "50 yurish qoidasi", "правило 50 ходов"),
 "by_time": L("waqıt tawsıldı", "time ran out", "vaqt tugadi", "закончилось время"), "by_resign": L("berildi", "resignation", "taslim bo‘ldi", "сдача"),
 "by_agreed": L("kelisim boyınsha", "by agreement", "kelishuv bo‘yicha", "по согласию"),
 "by_illegal": L("qaǵıydaǵa qarsı júris", "an impossible move", "qoidaga zid yurish", "невозможный ход"),
 "by_aborted": L("oyın baslanbay toqtatıldı", "stopped before it began", "o‘yin boshlanmay to‘xtatildi", "прервана до начала"),
 "by_dispute": L("tartıs — admin kóredi", "disputed — the admin will look", "bahsli — admin ko‘radi", "спор — посмотрит администратор"),
 "by_admin": L("admin biykar etti", "cancelled by the admin", "admin bekor qildi", "отменена администратором"),
 "by_length": L("oyın júdá uzaq dawam etti", "the game went on too long", "o‘yin juda uzoq davom etdi", "партия слишком затянулась"),
 # computer panel
 "ai_h": L("Kompyuterge qarsı", "Against the computer", "Kompyuterga qarshi", "Против компьютера"),
 "level": L("Dáreje", "Level", "Daraja", "Уровень"), "color": L("Reńiń", "Your colour", "Ranging", "Твой цвет"),
 "lv1": L("Jańa baslawshı", "Beginner", "Yangi boshlovchi", "Новичок"), "lv2": L("Ańsat", "Easy", "Oson", "Лёгкий"), "lv3": L("Orta", "Medium", "O‘rta", "Средний"),
 "lv4": L("Jaqsı", "Good", "Yaxshi", "Хороший"), "lv5": L("Kúshli", "Strong", "Kuchli", "Сильный"), "lv6": L("Sheber", "Master", "Usta", "Мастер"),
 "new": L("Jańa oyın", "New game", "Yangi o‘yin", "Новая игра"), "undo": L("Júristi qaytarıw", "Take back", "Yurishni qaytarish", "Вернуть ход"),
 "hint": L("Járdem", "Hint", "Yordam", "Подсказка"),
 "beaten": L("Jeńilgen dárejeler: {n}/6", "Levels beaten: {n}/6", "Yengilgan darajalar: {n}/6", "Побеждено уровней: {n}/6"),
 "newq": L("Házirgi oyın óshedi. Jańasın baslaymız ba?", "The current game will be lost. Start a new one?", "Hozirgi o‘yin o‘chadi. Yangisini boshlaymizmi?", "Текущая партия будет потеряна. Начать новую?"),
 "two_h": L("Bir telefonda eki oyınshı", "Two players, one device", "Bitta telefonda ikki o‘yinchi", "Два игрока на одном устройстве"),
 "two_p": L("Gezek penen júriń. Hár júristen keyin taxta ózi awdarıladı.", "Take turns. The board turns round after every move.", "Navbat bilan yuring. Har yurishdan keyin taxta o‘zi aylanadi.", "Ходите по очереди. Доска поворачивается после каждого хода."),
 "autoflip": L("Taxtanı ózi awdarsın", "Turn the board automatically", "Taxta o‘zi aylansin", "Поворачивать доску автоматически"),
 # online
 "on_h": L("Mektep onlayn shaxmatı", "School chess online", "Maktab onlayn shaxmati", "Школьные шахматы онлайн"),
 "on_out": L("Onlayn oyın hám reyting ushın mektep portalına kiriń. Akkauntsız kompyuterge qarsı oynaw múmkin.",
             "Sign in to the school portal to play online and get a rating. Without an account you can still play the computer.",
             "Onlayn o‘yin va reyting uchun maktab portaliga kiring. Akkauntsiz kompyuterga qarshi o‘ynash mumkin.",
             "Чтобы играть онлайн и получить рейтинг, войдите в школьный портал. Без аккаунта можно играть с компьютером."),
 "on_in": L("Portalǵa kiriw", "Sign in to the portal", "Portalga kirish", "Войти в портал"),
 "on_wait": L("Akkauntıńız ele tastıyıqlanbaǵan. Admin tastıyıqlaǵannan keyin onlayn oynay alasız.", "Your account is not approved yet. You can play online once the admin approves it.",
              "Akkauntingiz hali tasdiqlanmagan. Admin tasdiqlagach onlayn o‘ynay olasiz.", "Ваш аккаунт ещё не подтверждён. Играть онлайн можно после подтверждения администратором."),
 "on_blocked": L("Admin siz ushın onlayn shaxmattı waqtınsha japtı.", "The admin has closed online chess for you for now.", "Admin siz uchun onlayn shaxmatni vaqtincha yopdi.", "Администратор временно закрыл для вас онлайн-шахматы."),
 "on_err": L("Baylanıs joq. Internetti tekserip, qayta urınıń.", "No connection. Check the internet and try again.", "Aloqa yo‘q. Internetni tekshirib, qayta urining.", "Нет связи. Проверьте интернет и попробуйте снова."),
 "on_nosql": L("Onlayn shaxmat ele qosılmaǵan (admin bazanı tayarlawı kerek).", "Online chess is not switched on yet (the admin has to set up the database).",
               "Onlayn shaxmat hali yoqilmagan (admin bazani tayyorlashi kerak).", "Онлайн-шахматы ещё не включены (администратор должен настроить базу)."),
 "rating": L("Reyting", "Rating", "Reyting", "Рейтинг"), "rank": L("Orın", "Place", "O‘rin", "Место"), "games": L("Oyınlar", "Games", "O‘yinlar", "Партии"),
 "wdl": L("J / T / U", "W / D / L", "G‘ / D / M", "В / Н / П"),
 "create": L("Oyın jaratıw", "Create a game", "O‘yin yaratish", "Создать игру"), "time": L("Waqıt", "Time", "Vaqt", "Время"),
 "min": L("min", "min", "daq", "мин"),
 "rated": L("Reytingli oyın", "Rated game", "Reytingli o‘yin", "Рейтинговая партия"),
 "rated_y": L("reytingli", "rated", "reytingli", "рейтинговая"), "rated_n": L("doslıq", "friendly", "do‘stona", "товарищеская"),
 "waiting": L("Qarsılas kútilip atır…", "Waiting for an opponent…", "Raqib kutilmoqda…", "Ждём соперника…"),
 "waiting_for": L("{n} juwabı kútilip atır…", "Waiting for {n} to answer…", "{n} javobi kutilmoqda…", "Ждём ответа: {n}…"),
 "copy": L("Shaqırıw siltemesin kóshiriw", "Copy the invite link", "Taklif havolasini nusxalash", "Скопировать ссылку-приглашение"),
 "copied": L("Silteme kóshirildi — dostıńa jiber!", "Link copied — send it to your friend!", "Havola nusxalandi — do‘stingga yubor!", "Ссылка скопирована — отправь другу!"),
 "cancel": L("Biykarlaw", "Cancel", "Bekor qilish", "Отменить"),
 "find": L("Klaslastı shaqırıw", "Challenge a schoolmate", "Sinfdoshni chaqirish", "Вызвать одноклассника"),
 "find_ph": L("Atın jazıń…", "Type a name…", "Ismini yozing…", "Введите имя…"),
 "find_none": L("Heshkim tabılmadı.", "Nobody found.", "Hech kim topilmadi.", "Никого не найдено."),
 "challenge": L("Shaqırıw", "Challenge", "Chaqirish", "Вызвать"),
 "open_h": L("Ashıq shaqırıwlar", "Open challenges", "Ochiq chaqiriqlar", "Открытые вызовы"),
 "open_none": L("Házir ashıq oyın joq. Ózińiz jaratıń!", "No open games right now. Create one!", "Hozir ochiq o‘yin yo‘q. O‘zingiz yarating!", "Сейчас нет открытых игр. Создайте свою!"),
 "for_you": L("seni shaqırıp atır!", "is challenging you!", "seni chaqiryapti!", "вызывает тебя!"),
 "play": L("Oynaw", "Play", "O‘ynash", "Играть"), "decline": L("Bas tartıw", "Decline", "Rad etish", "Отклонить"),
 "live_h": L("Házir oynalıp atır", "Being played now", "Hozir o‘ynalmoqda", "Сейчас играют"),
 "watch": L("Kóriw", "Watch", "Ko‘rish", "Смотреть"),
 "hist_h": L("Meniń oyınlarım", "My games", "Mening o‘yinlarim", "Мои партии"),
 "hist_none": L("Ele tamamlanǵan oyın joq.", "No finished games yet.", "Hali tugagan o‘yin yo‘q.", "Законченных партий пока нет."),
 "view": L("Kóriw", "View", "Ko‘rish", "Открыть"),
 "won": L("jeńis", "win", "g‘alaba", "победа"), "lost": L("utılıs", "loss", "mag‘lubiyat", "поражение"), "drew": L("teń", "draw", "durang", "ничья"),
 "resign": L("Beriliw", "Resign", "Taslim bo‘lish", "Сдаться"), "resign_q": L("Shınında da berileseń be?", "Do you really want to resign?", "Rostdan ham taslim bo‘lasanmi?", "Точно сдаёшься?"),
 "abort": L("Oyındı toqtatıw", "Stop the game", "O‘yinni to‘xtatish", "Прервать игру"),
 "draw": L("Teń usınıw", "Offer a draw", "Durang taklif qilish", "Предложить ничью"),
 "draw_sent": L("Teń oyın usınıldı", "Draw offered", "Durang taklif qilindi", "Ничья предложена"),
 "draw_q": L("Qarsılasıń teń oyın usınıp atır", "Your opponent offers a draw", "Raqibing durang taklif qilyapti", "Соперник предлагает ничью"),
 "accept": L("Qabıllaw", "Accept", "Qabul qilish", "Принять"),
 "rematch": L("Qayta oynaw", "Rematch", "Qayta o‘ynash", "Реванш"), "lobby": L("Zalǵa qaytıw", "Back to the lobby", "Zalga qaytish", "В зал"),
 "spect": L("Sen bul oyındı kórip atırsań", "You are watching this game", "Sen bu o‘yinni tomosha qilyapsan", "Ты смотришь эту партию"),
 "join_q": L("{n} seni oyınǵa shaqırdı", "{n} invites you to a game", "{n} seni o‘yinga chaqirdi", "{n} приглашает тебя сыграть"),
 "gone": L("Bul oyın endi joq.", "This game is no longer there.", "Bu o‘yin endi yo‘q.", "Этой игры больше нет."),
 "e_busy": L("Aldın baslanǵan oyındı tamamlań.", "Finish the game you are playing first.", "Avval boshlangan o‘yinni tugating.", "Сначала закончите текущую партию."),
 "e_slow": L("Asıqpań — bir minuttan keyin qayta urınıń.", "Not so fast — try again in a minute.", "Shoshmang — bir daqiqadan keyin urining.", "Не так быстро — попробуйте через минуту."),
 "unrated_note": L("Bul eki oyınshı búgin 3 reytingli oyın oynadı — bul oyın doslıq.", "These two players already played 3 rated games today — this one is friendly.",
                   "Bu ikki o‘yinchi bugun 3 ta reytingli o‘yin o‘ynadi — bu o‘yin do‘stona.", "Эти игроки уже сыграли сегодня 3 рейтинговые партии — эта товарищеская."),
 "say1": L("Sátlilik!", "Good luck!", "Omad!", "Удачи!"), "say2": L("Jaqsı júris!", "Nice move!", "Zo‘r yurish!", "Хороший ход!"),
 "say3": L("Raxmet, jaqsı oyın!", "Thanks, good game!", "Rahmat, yaxshi o‘yin!", "Спасибо, хорошая игра!"), "say4": L("Jáne oynaymız ba?", "Another game?", "Yana o‘ynaymizmi?", "Сыграем ещё?"),
 # leaderboard
 "lb_h": L("Shaxmat reytingi", "Chess leaderboard", "Shaxmat reytingi", "Рейтинг шахматистов"),
 "lb_rating": L("Reyting", "Rating", "Reyting", "Рейтинг"), "lb_week": L("Usı hápte", "This week", "Shu hafta", "Эта неделя"),
 "lb_month": L("Usı ay", "This month", "Shu oy", "Этот месяц"), "lb_class": L("Klasslar", "Classes", "Sinflar", "Классы"),
 "lb_none": L("Ele heshkim joq — birinshi bol!", "Nobody yet — be the first!", "Hali hech kim yo‘q — birinchi bo‘l!", "Пока никого — будь первым!"),
 "lb_err": L("Reyting júklenbedi.", "The leaderboard did not load.", "Reyting yuklanmadi.", "Рейтинг не загрузился."),
 "lb_name": L("Oyınshı", "Player", "O‘yinchi", "Игрок"), "lb_cls": L("Klass", "Class", "Sinf", "Класс"), "lb_pts": L("Ball", "Points", "Ball", "Очки"),
 "lb_players": L("Oyınshılar", "Players", "O‘yinchilar", "Игроки"), "lb_best": L("Eń joqarı reyting", "Best rating", "Eng yuqori reyting", "Лучший рейтинг"),
 "lb_note": L("Reyting tek portal akkauntı menen oynalǵan onlayn oyınlarda ózgeredi. Hámme 1200 den baslaydı; kúshli qarsılastı jeńseń, kóbirek ball alasań.",
              "Ratings change only in online games played with a portal account. Everyone starts at 1200; beating a stronger player gives more points.",
              "Reyting faqat portal akkaunti bilan o‘ynalgan onlayn o‘yinlarda o‘zgaradi. Hamma 1200 dan boshlaydi; kuchli raqibni yengsang, ko‘proq ball olasan.",
              "Рейтинг меняется только в онлайн-партиях с аккаунтом портала. Все начинают с 1200; победа над сильным соперником даёт больше очков."),
 "teacher": L("muǵallim", "teacher", "o‘qituvchi", "учитель"), "student": L("oqıwshı", "student", "o‘quvchi", "ученик"),
 # admin
 "ad_h": L("Admin: oyınlar hám oyınshılar", "Admin: games and players", "Admin: o‘yinlar va o‘yinchilar", "Админ: партии и игроки"),
 "ad_void": L("Oyındı biykarlaw", "Cancel this game", "O‘yinni bekor qilish", "Отменить партию"),
 "ad_void_q": L("Oyın biykarlanadı hám reyting balları qaytarıladı. Dawam etemiz be?", "The game will be cancelled and the rating points given back. Continue?",
                "O‘yin bekor qilinadi va reyting ballari qaytariladi. Davom etamizmi?", "Партия будет отменена, очки рейтинга вернутся. Продолжить?"),
 "ad_block": L("Bloklaw", "Block", "Bloklash", "Заблокировать"), "ad_unblock": L("Bloktan shıǵarıw", "Unblock", "Blokdan chiqarish", "Разблокировать"),
 "ad_blocked": L("Bloklanǵanlar", "Blocked players", "Bloklanganlar", "Заблокированные"),
 "ad_reported": L("tartıs bildirgen", "reported by", "shikoyat qilgan", "пожаловался"),
 # how to
 "how_h": L("Qalay oynaladı?", "How to play", "Qanday o‘ynaladi?", "Как играть"),
 "how1": L("Figuranı basıń — júre alatuǵın ketekler noqat penen kórinedi. Soń ketekti basıń yamasa figuranı súyrep aparıń.",
           "Tap a piece: the squares it can go to show a dot. Then tap a square, or drag the piece there.",
           "Donani bosing — yura oladigan kataklar nuqta bilan ko‘rinadi. So‘ng katakni bosing yoki donani sudrab olib boring.",
           "Нажми на фигуру — точки покажут, куда она может пойти. Потом нажми на клетку или перетащи фигуру."),
 "how2": L("Maqset — qarsılastıń patshasına mat qoyıw: patsha hújim astında hám qasha almaydı.",
           "The aim is checkmate: the other king is attacked and cannot escape.",
           "Maqsad — raqib shohiga mot qo‘yish: shoh hujum ostida va qocha olmaydi.",
           "Цель — поставить мат: король соперника под ударом и не может уйти."),
 "how3": L("Onlayn oyında hár oyınshınıń saatı bar. Waqtıń tawsılsa — utılasań, sonlıqtan waqıttı baqlap bar.",
           "Online, each player has a clock. If your time runs out you lose, so keep an eye on it.",
           "Onlayn o‘yinda har bir o‘yinchining soati bor. Vaqting tugasa — yutqazasan, shuning uchun vaqtni kuzatib bor.",
           "В онлайн-игре у каждого свои часы. Кончится время — проиграешь, так что следи за ним."),
 "how4": L("Hadal oyna: oyın waqtında programma yamasa basqa adamnan járdem alıw — aldaw. Hár oyındı tóreshi tekseredi, admin oyındı biykarlap, oyınshını bloklay aladı.",
           "Play fair: getting help from a program or another person during a game is cheating. Every game is checked by a referee, and the admin can cancel games and block players.",
           "Halol o‘yna: o‘yin paytida dastur yoki boshqa odamdan yordam olish — aldash. Har bir o‘yinni hakam tekshiradi, admin o‘yinni bekor qilib, o‘yinchini bloklashi mumkin.",
           "Играй честно: помощь программы или другого человека во время партии — обман. Каждую партию проверяет судья, администратор может отменить игру и заблокировать игрока."),
}

CSS = """<style>
.cz{--czl:#e8eef0;--czd:#5a93a4;--czsel:rgba(246,196,83,.72);--czlast:rgba(246,196,83,.42);margin:0 0 26px}
.cz-modes{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 14px}
.cz-mode{flex:1 1 auto;white-space:nowrap;min-height:48px;border-radius:14px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:700 15px Inter,sans-serif;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:8px;padding:0 10px}
.cz-mode[aria-selected=true]{background:var(--teal);border-color:var(--teal);color:#fff}
.cz-main{display:grid;grid-template-columns:minmax(0,1fr) minmax(280px,360px);gap:18px;align-items:start}
.cz-col{min-width:0;max-width:max(300px,min(640px,calc(100vh - 215px)));width:100%;margin:0 auto}
.cz-lobby .cz-col,.cz-lobby #czMvCard{display:none}.cz-lobby .cz-main{grid-template-columns:minmax(0,620px);justify-content:center}
.cz-pl{display:flex;align-items:center;gap:8px;min-height:44px;padding:4px 2px;font-size:15px;position:relative}
.cz-pl b{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.cz-pl .cz-dot{flex:none;width:14px;height:14px;border-radius:50%;border:1.5px solid #1f2937;background:#fdfdfd}.cz-pl .cz-dot.b{background:#1f2937;border-color:#9aa9b0}
.cz-pl small{color:var(--soft);font-size:13px;white-space:nowrap}
.cz-cap{flex:1;min-width:0;color:var(--soft);font-size:15px;letter-spacing:-1px;white-space:nowrap;overflow:hidden}
.cz-cap i{font-style:normal;letter-spacing:0;font:700 12px Inter,sans-serif;margin-left:5px}
.cz-clock{flex:none;margin-left:auto;font:700 20px/1 ui-monospace,Menlo,Consolas,monospace;padding:8px 10px;border-radius:10px;background:var(--tealbg);color:var(--ink);min-width:78px;text-align:center}
.cz-clock.run{background:var(--teal);color:#fff}.cz-clock.low{background:#b91c1c;color:#fff}.cz-clock[hidden]{display:none}
.cz-say{position:absolute;left:28px;bottom:calc(100% - 6px);z-index:4;background:var(--ink);color:var(--bg);padding:7px 12px;border-radius:14px 14px 14px 3px;font:600 14px Inter,sans-serif;white-space:nowrap}
.cz-bwrap{position:relative;border-radius:10px;overflow:hidden;box-shadow:0 0 0 2px var(--line);touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}
.cz-grid{display:grid;grid-template-columns:repeat(8,1fr);aspect-ratio:1/1;width:100%}
.cz-sq{position:relative;background:var(--czl);aspect-ratio:1/1}.cz-sq.d{background:var(--czd)}
.cz-sq svg{position:absolute;inset:3%;width:94%;height:94%;display:block;pointer-events:none;z-index:2}
.cz-sq.mv svg{transition:transform .16s ease-out}
.cz-sq.last::before,.cz-sq.sel::before,.cz-sq.chk::before,.cz-sq.hnt::before{content:"";position:absolute;inset:0;background:var(--czlast)}
.cz-sq.sel::before{background:var(--czsel)}.cz-sq.chk::before{background:radial-gradient(circle,rgba(220,38,38,.9) 0,rgba(220,38,38,.45) 55%,transparent 75%)}
.cz-sq.hnt::before{background:rgba(34,197,94,.55)}
.cz-sq.tg::after{content:"";position:absolute;left:35%;top:35%;width:30%;height:30%;border-radius:50%;background:rgba(15,23,42,.28);z-index:3}
.cz-sq.tg.cp::after{left:4%;top:4%;width:92%;height:92%;background:none;box-shadow:inset 0 0 0 5px rgba(15,23,42,.3)}
.cz-sq.lift svg{opacity:.25}
.cz-co{position:absolute;font:700 10px/1 Inter,sans-serif;color:#3f6f7e;z-index:1;pointer-events:none}.cz-sq.d .cz-co{color:#e8eef0}
.cz-co.f{right:3px;bottom:2px}.cz-co.r{left:3px;top:2px}
.cz-ghost{position:fixed;z-index:60;pointer-events:none;transform:translate(-50%,-50%) scale(1.15)}.cz-ghost svg{width:100%;height:100%;display:block;filter:drop-shadow(0 6px 6px rgba(0,0,0,.35))}
.cz-promo{position:absolute;inset:0;z-index:8;background:rgba(12,26,32,.6);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;color:#fff;font:700 16px Inter,sans-serif;text-align:center;padding:10px}
.cz-promo div{display:flex;gap:10px}.cz-promo button{width:64px;height:64px;border-radius:14px;border:0;background:#fff;cursor:pointer;padding:4px}.cz-promo svg{width:100%;height:100%}
.cz-end{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);z-index:7;background:var(--card);color:var(--ink);border-radius:18px;padding:16px 22px;text-align:center;box-shadow:0 14px 40px rgba(0,0,0,.35);max-width:88%;cursor:pointer}
.cz-end b{display:block;font-weight:800;font-size:21px}.cz-end span{display:block;color:var(--soft);font-size:14.5px;margin-top:3px}.cz-end em{display:block;font-style:normal;font-weight:800;margin-top:6px;font-size:17px}
.cz-end em.up{color:#15803d}.cz-end em.dn{color:#b91c1c}
.cz-bar{display:flex;gap:6px;margin-top:8px;align-items:center}
.cz-ib{min-width:44px;min-height:44px;border-radius:12px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:700 17px Inter,sans-serif;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;padding:0 8px}
.cz-ib:disabled{opacity:.4;cursor:default}.cz-bar .cz-sp{flex:1}
.cz-status{margin:0!important;font:700 15.5px Inter,sans-serif;color:var(--ink)!important}.cz-stc{padding:11px 16px}.cz-status.chk{color:#b91c1c}
.cz-side{display:flex;flex-direction:column;gap:12px;min-width:0}
.cz-card{border:1.5px solid var(--line);border-radius:18px;background:var(--card);padding:14px 16px}
.cz-card h3{margin:0 0 10px;font-size:18px}.cz-card h4{margin:14px 0 6px;font:700 13px Inter,sans-serif;letter-spacing:.05em;text-transform:uppercase;color:var(--soft)}
.cz-card p{margin:0 0 10px;color:var(--soft);font-size:14.5px;line-height:1.5}
.cz-chips{display:flex;flex-wrap:wrap;gap:6px}#czLv{display:grid;grid-template-columns:repeat(3,1fr)}#czLv .cz-chip{width:100%;padding:0 4px}
.cz-chip{min-height:44px;padding:0 13px;border-radius:12px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:600 14.5px Inter,sans-serif;cursor:pointer}
.cz-chip[aria-pressed=true]{background:var(--teal);border-color:var(--teal);color:#fff}.cz-chip small{display:block;font-size:11px;font-weight:600;opacity:.85}
.cz-row{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px;align-items:center}
.cz-b{min-height:46px;padding:0 18px;border-radius:999px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:700 15px Inter,sans-serif;cursor:pointer;display:inline-flex;align-items:center;gap:6px;text-decoration:none}
.cz-b.p{background:var(--red);border-color:var(--red);color:#fff}.cz-b.t{background:var(--teal);border-color:var(--teal);color:#fff}.cz-b.sm{min-height:38px;padding:0 13px;font-size:14px}
.cz-b:disabled{opacity:.45;cursor:default}
.cz-chk{display:flex;align-items:center;gap:8px;font-size:14.5px;min-height:44px;cursor:pointer}.cz-chk input{width:20px;height:20px}
.cz-moves{max-height:190px;overflow:auto;display:grid;grid-template-columns:34px 1fr 1fr;gap:2px 4px;font:600 14.5px Inter,sans-serif;align-content:start;align-items:center}
.cz-moves i{font-style:normal;color:var(--soft);text-align:right;padding:5px 4px 5px 0}
.cz-moves button{border:0;background:none;color:var(--ink);font:inherit;text-align:left;padding:5px 7px;border-radius:7px;cursor:pointer}
.cz-moves button.on{background:var(--tealbg);box-shadow:inset 0 0 0 1.5px var(--teal)}
.cz-me{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0 0 4px}.cz-me div{background:var(--tealbg);border-radius:12px;padding:8px 6px;text-align:center}
.cz-me b{display:block;font:800 20px Inter,sans-serif}.cz-me small{color:var(--soft);font-size:12px}
.cz-list{list-style:none;margin:0!important;padding:0!important;display:grid;gap:6px}
.cz-list li{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:12px;background:var(--tealbg);margin:0;font-size:14.5px;flex-wrap:wrap}
.cz-list li.hot{box-shadow:inset 0 0 0 2px var(--gold)}.cz-list li>span{flex:1;min-width:120px}.cz-list small{color:var(--soft)}
.cz-list em{font-style:normal;font-weight:800}.cz-list em.up{color:#15803d}.cz-list em.dn{color:#b91c1c}
.cz-in{width:100%;min-height:46px;border-radius:12px;border:1.5px solid var(--line);background:var(--bg);color:var(--ink);font:500 16px Inter,sans-serif;padding:0 12px;box-sizing:border-box}
.cz-note{font-size:13.5px!important}.cz-banner{padding:10px 12px;border-radius:12px;background:color-mix(in srgb,var(--gold) 22%,var(--card));font-weight:700;font-size:14.5px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.cz-banner span{flex:1;min-width:140px}
.cz-toast{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:70;background:var(--ink);color:var(--bg);padding:11px 18px;border-radius:999px;font:600 14.5px Inter,sans-serif;max-width:92vw;text-align:center}
.cz-toast:empty{display:none}
.cz-lb{margin-top:22px}.cz-lb h2{margin:0 0 10px}
.cz-tabs{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 10px}
.cz-tw{overflow-x:auto;border:1.5px solid var(--line);border-radius:16px}
.cz-t{width:100%;border-collapse:collapse;font-size:14.5px}.cz-t th{font:700 12px Inter,sans-serif;letter-spacing:.04em;text-transform:uppercase;color:var(--soft);text-align:left;padding:9px 10px;background:var(--tealbg);white-space:nowrap}
.cz-t td{padding:9px 10px;border-top:1px solid var(--line);white-space:nowrap}.cz-t td.n{white-space:normal;font-weight:700;min-width:130px}.cz-t tr.me td{background:color-mix(in srgb,var(--gold) 18%,transparent)}
.cz-t td.r{font-weight:800;color:var(--teal)}.cz-t .num{text-align:right}
.cz-how{margin-top:22px}.cz-how ol{margin:8px 0 0;padding-left:22px}.cz-how li{margin:6px 0;line-height:1.55}
.cz [hidden]{display:none!important}
@media(max-width:860px){.cz-main{grid-template-columns:1fr}.cz-moves{max-height:120px}}
@media(max-width:420px){.cz-modes{gap:5px}.cz-mode{font-size:13px;gap:4px;padding:0 5px}.cz-clock{font-size:18px;min-width:70px}.cz-promo button{width:56px;height:56px}}
</style>"""

def body(i, lang, sb):
    t = {k: v[i] for k, v in T.items()}
    ver = _ver()
    data = json.dumps({"t": t, "lang": lang, "sb": list(sb), "v": ver, "ai": f"/portal/chess-ai.js?v={ver}",
                       "sbjs": "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.120.0", "title": NAME[i]},
                      ensure_ascii=False, separators=(",", ":"))
    app = open(os.path.join(_HERE, "chess_app.js"), encoding="utf-8").read()
    modes = "".join(f'<button type="button" class="cz-mode" role="tab" data-mode="{m}" aria-selected="{"true" if m == "ai" else "false"}"><span aria-hidden="true">{ic}</span> {t["m_" + m]}</button>'
                    for m, ic in (("ai", "🤖"), ("two", "👥"), ("on", "🌐")))
    levels = "".join(f'<button type="button" class="cz-chip" data-lv="{n}" aria-pressed="false">{n}<small>{t["lv" + str(n)]}</small></button>' for n in range(1, 7))
    colors = "".join(f'<button type="button" class="cz-chip" data-col="{c}" aria-pressed="false">{t[k]}</button>' for c, k in (("w", "white"), ("b", "black"), ("r", "random")))
    pl = lambda pos: (f'<div class="cz-pl" id="czP{pos}"><span class="cz-dot"></span><b></b><small></small><span class="cz-cap"></span>'
                      f'<span class="cz-clock" hidden></span></div>')
    how = "".join(f"<li>{t['how' + str(n)]}</li>" for n in range(1, 5))
    return (CSS + f'<p class="lead2">{t["lead"]}</p>'
            f'<div class="cz" id="czTop"><noscript><p>{t["nojs"]}</p></noscript>'
            f'<div class="cz-modes" role="tablist">{modes}</div>'
            f'<div class="cz-main"><div class="cz-col">{pl("T")}'
            f'<div class="cz-bwrap" id="czWrap"><div class="cz-grid" id="czGrid" role="img" aria-label="{NAME[i]}"></div></div>{pl("B")}'
            f'<div class="cz-bar"><button type="button" class="cz-ib" id="czFlip" title="{t["flip"]}" aria-label="{t["flip"]}">⇅</button>'
            f'<button type="button" class="cz-ib" id="czSnd" title="{t["sound"]}" aria-label="{t["sound"]}">🔊</button><span class="cz-sp"></span>'
            f'<button type="button" class="cz-ib" id="czFirst" aria-label="{t["first"]}">⏮</button><button type="button" class="cz-ib" id="czPrev" aria-label="{t["prev"]}">◀</button>'
            f'<button type="button" class="cz-ib" id="czNext" aria-label="{t["next"]}">▶</button><button type="button" class="cz-ib" id="czLast" aria-label="{t["last"]}">⏭</button></div>'
            f'</div><div class="cz-side">'
            f'<div class="cz-card cz-stc"><p class="cz-status" id="czStatus" role="status" aria-live="polite"></p></div>'
            f'<section class="cz-card" id="czPai"><h3>🤖 {t["ai_h"]}</h3><h4>{t["level"]}</h4><div class="cz-chips" id="czLv">{levels}</div>'
            f'<h4>{t["color"]}</h4><div class="cz-chips" id="czCol">{colors}</div>'
            f'<div class="cz-row"><button type="button" class="cz-b p" id="czNew">▶ {t["new"]}</button><button type="button" class="cz-b" id="czUndo">↩ {t["undo"]}</button>'
            f'<button type="button" class="cz-b" id="czHint">💡 {t["hint"]}</button></div><p class="cz-note" id="czBeat" style="margin:10px 0 0"></p></section>'
            f'<section class="cz-card" id="czPtwo" hidden><h3>👥 {t["two_h"]}</h3><p>{t["two_p"]}</p>'
            f'<label class="cz-chk"><input type="checkbox" id="czAuto" checked> {t["autoflip"]}</label>'
            f'<div class="cz-row"><button type="button" class="cz-b p" id="czNew2">▶ {t["new"]}</button><button type="button" class="cz-b" id="czUndo2">↩ {t["undo"]}</button></div></section>'
            f'<section class="cz-card" id="czPon" hidden><h3>🌐 {t["on_h"]}</h3><div id="czOn"></div></section>'
            f'<section class="cz-card" id="czMvCard"><h3>📜 {t["moves"]}</h3><div class="cz-moves" id="czMoves"></div></section>'
            f'</div></div>'
            f'<section class="cz-lb" id="czLb"><h2>🏆 {t["lb_h"]}</h2><div class="cz-tabs" id="czLbTabs">'
            + "".join(f'<button type="button" class="cz-chip" data-lb="{k}" aria-pressed="{"true" if k == "rating" else "false"}">{t["lb_" + k]}</button>' for k in ("rating", "week", "month", "class"))
            + f'</div><div class="cz-tw" id="czLbBox"></div><p class="cz-note" style="margin:10px 0 0;color:var(--soft)">ℹ️ {t["lb_note"]}</p></section>'
            f'<section class="cz-card cz-how"><h3>❓ {t["how_h"]}</h3><ol>{how}</ol></section>'
            f'<div class="cz-toast" id="czToast" role="status" aria-live="polite"></div></div>'
            f'<script>var CZD={data};</script><script src="/portal/chess-core.js?v={ver}"></script><script>{app}</script>')
