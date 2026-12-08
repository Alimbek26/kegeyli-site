# Study timer page (Pomodoro): focus/break timer with long breaks, task per pomodoro, daily goal, distraction notes, sounds,
# notifications, exam countdown, badges, weekly report, study rooms (shared timer, sql/47) and leaderboard (sql/45). Data stays on the device (localStorage); students who opt in also send finished sessions to the leaderboard (portal/sql/45-study-board.sql). Prefix sl- for leaderboard styles.
import json
NAME = ("Oqıw taymeri", "Study timer", "O‘qish taymeri", "Таймер учёбы")
DESC = ("Oqıw taymeri (Pomodoro): fokus hám dem alıw, pánler boyınsha waqıt, kúnlik seriya hám háptelik statistika.",
        "Study timer (Pomodoro): focus and break sessions, time per subject, daily streak and weekly stats.",
        "O‘qish taymeri (Pomodoro): diqqat va tanaffus, fanlar bo‘yicha vaqt, kunlik seriya va haftalik statistika.",
        "Таймер учёбы (Pomodoro): фокус и перерывы, время по предметам, серия дней и статистика за неделю.")
LEAD = ("Pomodoro usılı: 25 minut dıqqat penen oqıw, 5 minut dem alıw, hár 4 pomodorodan keyin 15 minut uzaq dem alıw. Hár kúni qansha oqıǵanıńız saqlanadı.",
        "The Pomodoro Technique: 25 minutes of focused study, a 5-minute break, and a longer 15-minute break after every 4 pomodoros. Your daily study time is saved on this phone.",
        "Pomodoro usuli: 25 daqiqa diqqat bilan o‘qish, 5 daqiqa dam, har 4 pomodorodan keyin 15 daqiqa uzun tanaffus. Kunlik o‘qish vaqtingiz shu telefonda saqlanadi.",
        "Метод Помодоро: 25 минут сосредоточенной учёбы, 5 минут отдыха и длинный перерыв 15 минут после каждых 4 помидоров. Ваше время учёбы сохраняется на этом телефоне.")
UI = {
 "focus": ("Dıqqat", "Focus", "Diqqat", "Фокус"), "brk": ("Dem alıw", "Break", "Tanaffus", "Перерыв"),
 "long": ("Uzaq dem alıw", "Long break", "Uzun tanaffus", "Длинный перерыв"),
 "cycle": ("Pomodoro {n} / 4", "Pomodoro {n} of 4", "Pomodoro {n} / 4", "Помидор {n} из 4"),
 "doneL": ("4 pomodoro tamamlandı! Endi 15 minut uzaq dem alıń — júriń, suw ishiń.", "4 pomodoros done! Take a long break: walk around, drink some water.", "4 pomodoro tugadi! Endi uzun tanaffus: yuring, suv iching.", "4 помидора готово! Длинный перерыв: пройдитесь, выпейте воды."),
 "start": ("Baslaw", "Start", "Boshlash", "Старт"), "pause": ("Pauza", "Pause", "Pauza", "Пауза"), "resume": ("Dawam etiw", "Resume", "Davom etish", "Продолжить"),
 "reset": ("Qaytadan", "Reset", "Qayta", "Сброс"), "skip": ("Dem alıwdı ótkiziw", "Skip break", "Tanaffusni o‘tkazish", "Пропустить перерыв"),
 "subj": ("Pán", "Subject", "Fan", "Предмет"), "gen": ("Ulıwma", "General", "Umumiy", "Общее"),
 "wake": ("Ekrandı óshirmew", "Keep screen on", "Ekranni o‘chirmaslik", "Не выключать экран"),
 "presets": ("Tayın rejimler", "Presets", "Tayyor rejimlar", "Режимы"),
 "today": ("Búgin", "Today", "Bugun", "Сегодня"), "min": ("min", "min", "daq", "мин"), "sess": ("sessiya", "sessions", "sessiya", "сессий"),
 "streak": ("Seriya", "Streak", "Seriya", "Серия"), "days": ("kún", "days", "kun", "дн."),
 "week": ("Sońǵı 7 kún", "Last 7 days", "So‘nggi 7 kun", "Последние 7 дней"), "bysubj": ("Pánler boyınsha (7 kún)", "By subject (7 days)", "Fanlar bo‘yicha (7 kun)", "По предметам (7 дней)"),
 "none": ("Házirshe jazıw joq. Birinshi sessiyanı baslań!", "Nothing yet. Start your first session!", "Hozircha yozuv yo‘q. Birinchi sessiyani boshlang!", "Пока пусто. Начните первую сессию!"),
 "doneF": ("Sessiya tamamlandı! Endi dem alıń.", "Session complete! Time for a break.", "Sessiya tugadi! Endi dam oling.", "Сессия завершена! Пора отдохнуть."),
 "doneB": ("Dem alıw tamamlandı. Dawam etemiz be?", "Break over. Ready for the next one?", "Tanaffus tugadi. Davom etamizmi?", "Перерыв окончен. Продолжим?"),
 "tip": ("Kúshli usıl: telefondı shetke qoyıń hám tek bir pán ústinde islewge háreket etiń.", "Tip: put your phone aside and work on one subject only.", "Maslahat: telefonni chetga qo‘ying va faqat bitta fan ustida ishlang.", "Совет: отложите телефон и занимайтесь только одним предметом."),
 "clear": ("Statistikanı óshiriw", "Clear stats", "Statistikani o‘chirish", "Очистить статистику"), "sure": ("Barlıq statistika óshiriledi. Dawam etemiz be?", "All stats will be deleted. Continue?", "Barcha statistika o‘chiriladi. Davom etamizmi?", "Вся статистика будет удалена. Продолжить?"),
 "board": ("Reyting", "Leaderboard", "Reyting", "Рейтинг"),
 "board_p": ("Kim kóbirek oqıdı? Tek tolıq tamamlanǵan sessiyalar esaplanadı.", "Who studied the most? Only fully finished focus sessions count.", "Kim ko‘proq o‘qidi? Faqat to‘liq tugagan sessiyalar hisoblanadi.", "Кто учился больше всех? Считаются только полностью завершённые сессии."),
 "join": ("Meni reytingte kórset", "Show me on the leaderboard", "Meni reytingda ko‘rsat", "Показывать меня в рейтинге"),
 "name": ("Atıńız", "Your name", "Ismingiz", "Ваше имя"), "name_ph": ("Mısalı: Aziz K.", "e.g. Aziz K.", "Masalan: Aziz K.", "Например: Азиз К."),
 "cls": ("Klass", "Class", "Sinf", "Класс"), "guest": ("Qonaq", "Guest", "Mehmon", "Гость"),
 "need": ("Reyting ushın atıńızdı (2+ hárip) hám klassıńızdı jazıń.", "Enter your name (2+ letters) and class to join.", "Reyting uchun ismingiz (2+ harf) va sinfingizni kiriting.", "Введите имя (2+ буквы) и класс, чтобы участвовать."),
 "on": ("Reytingte qatnasasız: {n}", "You are on the leaderboard as {n}", "Reytingda qatnashyapsiz: {n}", "Вы в рейтинге как {n}"),
 "off_note": ("Óshirilgen: statistika tek usı telefonda.", "Off: your stats stay on this phone only.", "O‘chiq: statistika faqat shu telefonda.", "Выключено: статистика только на этом телефоне."),
 "added": ("+{m} min reytingke qosıldı · usı háptede {n}-orın", "+{m} min added · you are #{n} this week", "+{m} daq reytingga qo‘shildi · bu hafta {n}-o‘rin", "+{m} мин в рейтинг · №{n} на этой неделе"),
 "nosave": ("Bul sessiya reytingke saqlanbadı.", "This session wasn’t saved to the leaderboard.", "Bu sessiya reytingga saqlanmadi.", "Эта сессия не сохранена в рейтинге."),
 "cap": ("Kúnlik shek (600 min) toldı — dem alıń!", "Daily limit (600 min) reached — take a rest!", "Kunlik chegara (600 daq) to‘ldi — dam oling!", "Дневной лимит (600 мин) — отдохните!"),
 "pday": ("Búgin", "Today", "Bugun", "Сегодня"), "pweek": ("Hápte", "Week", "Hafta", "Неделя"), "pall": ("Barlıǵı", "All time", "Hammasi", "Всё время"),
 "people": ("Oqıwshılar", "Students", "O‘quvchilar", "Ученики"), "classes": ("Klasslar", "Classes", "Sinflar", "Классы"),
 "players": ("oqıwshı", "students", "o‘quvchi", "уч."),
 "empty": ("Házirshe hesh kim joq — birinshi bolıń!", "No one yet — be the first!", "Hozircha hech kim yo‘q — birinchi bo‘ling!", "Пока никого — будьте первым!"),
 "offline": ("Reytingti júklew múmkin bolmadı.", "Couldn’t load the leaderboard.", "Reytingni yuklab bo‘lmadi.", "Не удалось загрузить рейтинг."),
 "w_h": ("Pomodoro usılı degen ne?", "What is the Pomodoro Technique?", "Pomodoro usuli nima?", "Что такое метод Помодоро?"),
 "w_p": ("Bul waqıttı basqarıw usılın 1980-jıllardıń aqırında italiyalı student Francesco Cirillo oylap tapqan. Ol pomidor formasındaǵı as úy taymerin qollanǵan — italyan tilinde «pomodoro» — «pomidor». Jumıs qısqa, tolıq dıqqat penen islenetuǵın bóleklerge bólinedi, olardıń arasında dem alınadı. Hár bir bólek bir «pomodoro» dep ataladı.",
         "This time-management method was created in the late 1980s by Francesco Cirillo, then a university student in Italy, who used a tomato-shaped kitchen timer (“pomodoro” is Italian for tomato). You split work into short blocks of full focus with breaks in between. Each block is called one “pomodoro”.",
         "Bu vaqtni boshqarish usulini 1980-yillar oxirida italiyalik talaba Francesco Cirillo o‘ylab topgan. U pomidor shaklidagi oshxona taymeridan foydalangan — italyan tilida «pomodoro» — «pomidor». Ish qisqa, to‘liq diqqat bilan bajariladigan bo‘laklarga bo‘linadi, ular orasida dam olinadi. Har bir bo‘lak bitta «pomodoro» deyiladi.",
         "Этот метод управления временем придумал в конце 1980-х итальянский студент Франческо Чирилло. Он пользовался кухонным таймером в форме помидора («pomodoro» по-итальянски — «помидор»). Работа делится на короткие отрезки полной сосредоточенности с перерывами между ними. Каждый отрезок называется «помидором»."),
 "how_h": ("Qalay paydalanıw kerek", "How to use it", "Qanday foydalanish kerak", "Как пользоваться"),
 "how": (("Bir wazıypanı tańlań hám joqarıda pándi kórsetiń.", "25 minutlıq rejimdi tańlap, «Baslaw» túymesin basıń.", "Taymer jumıs islep atırǵanda tek sol wazıypa menen shuǵıllanıń. Telefondı basqa tárepke qoyıń.", "Basqa bir oy kelse, qaǵazǵa jazıp qoyıń da, wazıypaǵa qaytıń.", "Qońıraw shalınǵanda 5 minut dem alıń: turıń, suw ishiń, ekranǵa qaramań.", "Hár 4 pomodorodan keyin taymer ózi 15 minut uzaq dem alıwdı baslaydı."),
         ("Choose one task and pick the subject above.", "Choose the 25/5 preset and press Start.", "While the timer runs, work only on that task. Put your phone face down or in another room.", "If another thought or task comes up, write it on paper and go back to work.", "When the bell rings, take a 5-minute break: stand up, drink water, stay away from screens.", "After every 4 pomodoros the timer starts a longer 15-minute break by itself."),
         ("Bitta vazifani tanlang va yuqorida fanni belgilang.", "25/5 rejimini tanlab, «Boshlash» tugmasini bosing.", "Taymer ishlayotganda faqat shu vazifa bilan shug‘ullaning. Telefonni boshqa tomonga qo‘ying.", "Boshqa fikr kelsa, qog‘ozga yozib qo‘ying va vazifaga qayting.", "Qo‘ng‘iroq chalinganda 5 daqiqa dam oling: turing, suv iching, ekranga qaramang.", "Har 4 pomodorodan keyin taymer o‘zi 15 daqiqalik uzun tanaffusni boshlaydi."),
         ("Выберите одно задание и укажите предмет выше.", "Выберите режим 25/5 и нажмите «Старт».", "Пока идёт таймер, занимайтесь только этим заданием. Уберите телефон экраном вниз.", "Если пришла другая мысль, запишите её на бумаге и вернитесь к работе.", "Когда прозвенит сигнал, отдохните 5 минут: встаньте, выпейте воды, не смотрите в экран.", "После каждых 4 помидоров таймер сам начнёт длинный перерыв 15 минут.")),
 "ben_h": ("Paydası", "Benefits", "Foydasi", "Польза"),
 "ben": ((("Dıqqat", "Qısqa waqıt ishinde tek bir is penen shuǵıllanıw ańsat, sonlıqtan dıqqat kúshli boladı."), ("Sharshamaw", "Dúzilgen dem alıwlar miydi tınıqtıradı, uzaq oqıǵanda da kúsh saqlanadı."), ("Baslaw ańsat", "«Tek 25 minut» degen oy úlken wazıypanı qorqınıshsız etedi hám keyinge qaldırıwdı azaytadı."), ("Waqıttı kóriw", "Statistika hám reyting qansha oqıǵanıńızdı anıq kórsetedi."), ("Ádet", "Kún saylı seriya turaqlı oqıw ádetin qáliplestiriwge járdem beredi.")),
         (("Better focus", "It is easier to stay on one task when you know the block is short."), ("Less tiredness", "Planned breaks give your brain a rest, so you keep energy through long study days."), ("Easier to start", "“Just 25 minutes” makes a big task feel smaller and helps you stop putting it off."), ("See your progress", "Stats and the leaderboard show exactly how much you studied."), ("Build a habit", "A daily streak helps you study regularly, not only before exams.")),
         (("Diqqat", "Qisqa vaqt ichida bitta ish bilan shug‘ullanish oson, shuning uchun diqqat kuchli bo‘ladi."), ("Charchamaslik", "Rejali tanaffuslar miyani dam oldiradi, uzoq o‘qiganda ham kuch saqlanadi."), ("Boshlash oson", "«Faqat 25 daqiqa» degan fikr katta vazifani qo‘rqinchsiz qiladi va keyinga qoldirishni kamaytiradi."), ("Vaqtni ko‘rish", "Statistika va reyting qancha o‘qiganingizni aniq ko‘rsatadi."), ("Odat", "Kunlik seriya muntazam o‘qish odatini shakllantirishga yordam beradi.")),
         (("Внимание", "Легче не отвлекаться, когда знаешь, что отрезок короткий."), ("Меньше усталости", "Плановые перерывы дают мозгу отдых, и сил хватает на весь день учёбы."), ("Легче начать", "«Всего 25 минут» делает большую задачу не страшной и помогает не откладывать."), ("Виден прогресс", "Статистика и рейтинг точно показывают, сколько вы учились."), ("Привычка", "Серия дней помогает учиться регулярно, а не только перед экзаменами."))),
 "tips_h": ("Keńesler", "Tips", "Maslahatlar", "Советы"),
 "tips": (("Pomodoro bólinbeydi: toqtatsańız, onı qaytadan baslań.", "Úlken wazıypanı bir neshe pomodoroǵa bólip jazıń.", "25 minut qıyın bolsa, 15/3 rejiminen baslań.", "Imtixanǵa tayarlanǵanda 45/10 yamasa 50/10 rejimin sınap kóriń."),
          ("A pomodoro can’t be split: if you stop, start it again.", "Break a big task into a few pomodoros and write them down.", "If 25 minutes feels too long, start with the 15/3 preset.", "For exam preparation, try the 45/10 or 50/10 preset."),
          ("Pomodoro bo‘linmaydi: to‘xtatsangiz, qaytadan boshlang.", "Katta vazifani bir nechta pomodoroga bo‘lib yozing.", "25 daqiqa qiyin bo‘lsa, 15/3 rejimidan boshlang.", "Imtihonga tayyorlanishda 45/10 yoki 50/10 rejimini sinab ko‘ring."),
          ("Помидор нельзя делить: если прервались, начните заново.", "Разбейте большую задачу на несколько помидоров и запишите их.", "Если 25 минут — много, начните с режима 15/3.", "Для подготовки к экзаменам попробуйте режим 45/10 или 50/10.")),
 "dn": (("Ye", "Du", "Se", "Ch", "Pa", "Ju", "Sh"), ("Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"), ("Ya", "Du", "Se", "Ch", "Pa", "Ju", "Sh"), ("Вс", "Пн", "Вт", "Ср", "Чт", "Пт", "Сб")),
}

# ---- texts for goal, tasks, notes, sounds, exam countdown, report, badges, study rooms (Dec 2026) ----
UI.update({
 "solo": ("🍅 Jeke", "🍅 Solo", "🍅 Yakka", "🍅 Один"), "roomtab": ("👥 Birge oqıw bólmesi", "👥 Study room", "👥 Birga o‘qish xonasi", "👥 Комната учёбы"),
 "task": ("Bul pomodoroda ne isleysiz?", "What will you do in this pomodoro?", "Bu pomodoroda nima qilasiz?", "Что сделаете за этот помидор?"),
 "task_ph": ("Mısalı: Matematika, 45-bet, 10 másele", "e.g. Maths, page 45, 10 problems", "Masalan: Matematika, 45-bet, 10 ta misol", "Напр.: математика, стр. 45, 10 задач"),
 "check_q": ("Wazıypanı orınladıńız ba?", "Did you finish your task?", "Vazifani bajardingizmi?", "Задание выполнено?"),
 "yes": ("✅ Awa", "✅ Done", "✅ Ha", "✅ Да"), "part": ("◐ Bir bólegin", "◐ Partly", "◐ Qisman", "◐ Частично"), "no": ("✕ Joq", "✕ Not yet", "✕ Yo‘q", "✕ Нет"),
 "custom": ("⚙ Óz", "⚙ Custom", "⚙ O‘zim", "⚙ Своё"),
 "c_f": ("Dıqqat, min", "Focus, min", "Diqqat, daq", "Фокус, мин"), "c_b": ("Qısqa dem, min", "Short break, min", "Qisqa dam, daq", "Перерыв, мин"),
 "c_l": ("Uzaq dem, min", "Long break, min", "Uzun dam, daq", "Длинный, мин"), "c_ok": ("Saqlaw", "Save", "Saqlash", "Сохранить"),
 "distr": ("💭 Basqa oy keldi", "💭 Distraction", "💭 Chalg‘idim", "💭 Отвлёкся"),
 "distr_ph": ("Jazıp qoyıń, keyin qaytasız", "Write it down, deal with it later", "Yozib qo‘ying, keyin qaytasiz", "Запишите и вернитесь к этому позже"),
 "distr_ok": ("Saqlandı — dawam etiń!", "Saved — back to work!", "Saqlandi — davom eting!", "Сохранено — продолжайте!"),
 "notes_h": ("Keyinge jazıp qoyǵanlarıńız", "Your notes for later", "Keyinga yozib qo‘yganlaringiz", "Заметки на потом"),
 "settings": ("⚙ Sazlawlar", "⚙ Settings", "⚙ Sozlamalar", "⚙ Настройки"),
 "notify": ("Waqıt pitkende xabar beriw", "Notify me when time is up", "Vaqt tugaganda xabar berish", "Уведомлять, когда время вышло"),
 "notify_no": ("Bul brauzerde xabarlamalar óshirilgen yamasa joq.", "Notifications are blocked or not supported in this browser.", "Bu brauzerda bildirishnomalar o‘chirilgan yoki yo‘q.", "Уведомления заблокированы или не поддерживаются."),
 "notify_tip": ("Telefon qulıplanǵanda xabar biraz keshigiwi múmkin.", "When the phone is locked, the alert may come a little late.", "Telefon qulflanganda xabar biroz kechikishi mumkin.", "Когда телефон заблокирован, сигнал может немного опоздать."),
 "sound": ("Fon dawısı (dıqqat waqtında)", "Background sound (during focus)", "Fon ovozi (diqqat vaqtida)", "Фоновый звук (во время фокуса)"),
 "snd_off": ("Joq", "Off", "Yo‘q", "Выкл"), "snd_rain": ("🌧 Jawın", "🌧 Rain", "🌧 Yomg‘ir", "🌧 Дождь"),
 "snd_waves": ("🌊 Teńiz", "🌊 Ocean waves", "🌊 Dengiz", "🌊 Волны"), "snd_white": ("〰 Aq shawqım", "〰 White noise", "〰 Oq shovqin", "〰 Белый шум"),
 "vol": ("Dawıs", "Volume", "Ovoz", "Громкость"),
 "bell": ("Qońıraw", "Bell sound", "Qo‘ng‘iroq", "Сигнал"), "bell_b": ("Qońıraw", "Bell", "Qo‘ng‘iroq", "Колокол"),
 "bell_c": ("Kúy", "Chime", "Kuy", "Перезвон"), "bell_d": ("Sanlı", "Digital", "Raqamli", "Цифровой"), "bell_t": ("▶ Tıńlaw", "▶ Test", "▶ Tinglash", "▶ Проверить"),
 "goal_h": ("Búgingi maqset", "Today’s goal", "Bugungi maqsad", "Цель на сегодня"),
 "goal_of": ("{a} / {b} pomodoro", "{a} of {b} pomodoros", "{a} / {b} pomodoro", "{a} из {b} помидоров"),
 "goal_left": ("Jáne {n} pomodoro — siz bunı islep alasız!", "{n} more to go — you can do it!", "Yana {n} ta — siz uddalaysiz!", "Ещё {n} — у вас получится!"),
 "goal_set": ("Maqset", "Goal", "Maqsad", "Цель"),
 "goal_done": ("🎉 Búgingi maqset orınlandı!", "🎉 Today’s goal reached!", "🎉 Bugungi maqsad bajarildi!", "🎉 Цель на сегодня выполнена!"),
 "todo_h": ("Búgingi pomodorolar", "Today’s pomodoros", "Bugungi pomodorolar", "Помидоры за сегодня"),
 "todo_none": ("Házirshe joq — birinshisin baslań!", "None yet — start your first one!", "Hozircha yo‘q — birinchisini boshlang!", "Пока нет — начните первый!"),
 "exam_h": ("⏳ Imtixanǵa sheyin", "⏳ Exam countdown", "⏳ Imtihongacha", "⏳ До экзамена"),
 "exam_n": ("Imtixan", "Exam", "Imtihon", "Экзамен"), "exam_nph": ("Mısalı: DTM, IELTS, SAT", "e.g. DTM, IELTS, SAT", "Masalan: DTM, IELTS, SAT", "Напр.: DTM, IELTS, SAT"),
 "exam_d": ("Sánesi", "Date", "Sana", "Дата"), "exam_left": ("kún qaldı", "days left", "kun qoldi", "дн. осталось"),
 "exam_plan": ("Kúnine {g} pomodoro bolsa — imtixanǵa sheyin jáne ≈{n} pomodoro ({h}).", "At {g} pomodoros a day that’s ≈{n} more pomodoros ({h}) before the exam.", "Kuniga {g} pomodoro bo‘lsa — imtihongacha yana ≈{n} pomodoro ({h}).", "По {g} помидора в день — это ещё ≈{n} помидоров ({h}) до экзамена."),
 "exam_today": ("Imtixan búgin — tabıs!", "The exam is today — good luck!", "Imtihon bugun — omad!", "Экзамен сегодня — удачи!"),
 "exam_past": ("Bul sáne ótip ketti.", "This date has passed.", "Bu sana o‘tib ketgan.", "Эта дата уже прошла."),
 "exam_empty": ("Imtixan atı hám sánesin jazıń — qansha waqıt qalǵanın kóresiz.", "Add your exam and its date to see how much time is left.", "Imtihon nomi va sanasini kiriting — qancha vaqt qolganini ko‘rasiz.", "Укажите экзамен и дату — увидите, сколько осталось."),
 "badges_h": ("🏅 Nıshanlar", "🏅 Badges", "🏅 Nishonlar", "🏅 Значки"),
 "badges_p": ("{a} / {b} alındı", "{a} of {b} earned", "{a} / {b} olindi", "{a} из {b} получено"),
 "badge_new": ("🏅 Jańa nıshan: {b}", "🏅 New badge: {b}", "🏅 Yangi nishon: {b}", "🏅 Новый значок: {b}"),
 "report_h": ("📤 Háptelik esabat", "📤 Weekly report", "📤 Haftalik hisobot", "📤 Отчёт за неделю"),
 "report_p": ("Ata-anańızǵa yamasa klass basshısına Telegram arqalı jiberiń.", "Send it to your parents or class teacher on Telegram.", "Ota-onangizga yoki sinf rahbaringizga Telegram orqali yuboring.", "Отправьте родителям или классному руководителю в Telegram."),
 "share": ("Jiberiw", "Share", "Yuborish", "Отправить"), "copy": ("Kóshirip alıw", "Copy", "Nusxalash", "Копировать"), "copied": ("Kóshirildi!", "Copied!", "Nusxalandi!", "Скопировано!"),
 "rep_t": ("📚 Oqıw esabatı", "📚 Study report", "📚 O‘qish hisoboti", "📚 Отчёт об учёбе"),
 "rep_tot": ("⏱ Jámi: {t} ({n} pomodoro)", "⏱ Total: {t} ({n} pomodoros)", "⏱ Jami: {t} ({n} pomodoro)", "⏱ Всего: {t} ({n} помидоров)"),
 "rep_days": ("📅 Oqıǵan kúnler: {a}/7 · 🎯 maqset: {g}/7", "📅 Days studied: {a}/7 · 🎯 goal met: {g}/7", "📅 O‘qigan kunlar: {a}/7 · 🎯 maqsad: {g}/7", "📅 Дней учёбы: {a}/7 · 🎯 цель: {g}/7"),
 "rep_str": ("🔥 Seriya: {n} kún", "🔥 Streak: {n} days", "🔥 Seriya: {n} kun", "🔥 Серия: {n} дн."),
 "rep_tasks": ("✅ Orınlanǵan wazıypalar: {a} / {b}", "✅ Tasks done: {a} of {b}", "✅ Bajarilgan vazifalar: {a} / {b}", "✅ Выполнено заданий: {a} из {b}"),
 "h": ("saat", "h", "soat", "ч"),
 "r_p": ("Muǵallim yamasa oqıwshı bólme ashadı, qalǵanlar kod penen kiredi — hámme bir taymer menen birge oqıydı.", "A teacher or student creates a room, others join with its code — and everyone studies on the same timer.", "O‘qituvchi yoki o‘quvchi xona ochadi, boshqalar kod bilan kiradi — hamma bitta taymer bilan birga o‘qiydi.", "Учитель или ученик создаёт комнату, остальные входят по коду — и все учатся по одному таймеру."),
 "r_join": ("Kod penen kiriw", "Join with a code", "Kod bilan kirish", "Войти по коду"), "r_go": ("Kiriw", "Join", "Kirish", "Войти"),
 "r_new": ("Jańa bólme ashıw", "Create a room", "Yangi xona ochish", "Создать комнату"),
 "r_title": ("Bólme atı", "Room name", "Xona nomi", "Название комнаты"),
 "r_title_ph": ("Mısalı: 10-A óz betinshe tayarlıq", "e.g. 10-A self-study", "Masalan: 10-A mustaqil tayyorgarlik", "Напр.: 10-А самоподготовка"),
 "r_create": ("Ashıw", "Create", "Ochish", "Создать"), "r_code": ("Bólme kodı", "Room code", "Xona kodi", "Код комнаты"),
 "r_people": ("Házir oqıp atır: {n}", "Studying now: {n}", "Hozir o‘qiyapti: {n}", "Сейчас учатся: {n}"),
 "r_wait": ("Bólme iyesiniń baslawın kútip atırmız…", "Waiting for the host to start…", "Xona egasi boshlashini kutyapmiz…", "Ждём, когда ведущий начнёт…"),
 "r_pausedtx": ("Pauza", "Paused", "Pauza", "Пауза"),
 "r_host": ("👑 Siz bólme iyesisiz", "👑 You are the host", "👑 Siz xona egasisiz", "👑 Вы ведущий"),
 "r_leave": ("Shıǵıw", "Leave", "Chiqish", "Выйти"), "r_close": ("Bólmeni jabıw", "Close room", "Xonani yopish", "Закрыть комнату"),
 "r_close_q": ("Bólme hámme ushın jabıladı. Dawam etemiz be?", "The room will close for everyone. Continue?", "Xona hamma uchun yopiladi. Davom etamizmi?", "Комната закроется для всех. Продолжить?"),
 "r_invite": ("📤 Shaqırıw", "📤 Invite", "📤 Taklif qilish", "📤 Пригласить"),
 "r_inv_t": ("Meniń menen birge oqı! kegeyliqm.uz/study/ → «Birge oqıw bólmesi», kod: {c}", "Study with me! kegeyliqm.uz/study/ → “Study room”, code: {c}", "Men bilan birga o‘qi! kegeyliqm.uz/study/ → «Birga o‘qish xonasi», kod: {c}", "Учись со мной! kegeyliqm.uz/study/ → «Комната учёбы», код: {c}"),
 "r_nf": ("Bunday bólme tabılmadı.", "Room not found.", "Bunday xona topilmadi.", "Комната не найдена."),
 "r_err": ("Baylanıs joq. Qaytadan urınıp kóriń.", "Connection problem. Please try again.", "Aloqa yo‘q. Qaytadan urinib ko‘ring.", "Нет связи. Попробуйте ещё раз."),
 "r_closed": ("Bólme jabıldı.", "The room was closed.", "Xona yopildi.", "Комната закрыта."),
 "r_round": ("Pomodoro №{n}", "Pomodoro #{n}", "Pomodoro №{n}", "Помидор №{n}"), "r_skip": ("Ótkiziw", "Skip", "O‘tkazish", "Пропустить"),
 "r_need": ("Atıńızdı (2+ hárip) hám klassıńızdı jazıń.", "Enter your name (2+ letters) and class.", "Ismingiz (2+ harf) va sinfingizni kiriting.", "Введите имя (2+ буквы) и класс."),
 "r_done": ("Birge oqıwda bir pomodoro tamamlandı!", "Pomodoro finished together!", "Birga o‘qishda bir pomodoro tugadi!", "Помидор завершён вместе!"),
 "or": ("yamasa", "or", "yoki", "или"),
})
# badges: id, emoji, name, how to earn
BADGES = [
 ("first", "🌱", ("Birinshi qádem", "First step", "Birinchi qadam", "Первый шаг"), ("1 pomodoro", "Finish 1 pomodoro", "1 pomodoro", "1 помидор")),
 ("cycle", "🍅", ("Tolıq cikl", "Full cycle", "To‘liq sikl", "Полный цикл"), ("Bir kúnde 4 pomodoro", "4 pomodoros in a day", "Bir kunda 4 pomodoro", "4 помидора за день")),
 ("goal", "🎯", ("Maqsetke jettim", "Goal getter", "Maqsadga yetdim", "Цель достигнута"), ("Kúnlik maqsetti orınlaw", "Reach your daily goal", "Kunlik maqsadni bajarish", "Выполнить цель дня")),
 ("marathon", "🏃", ("Marafon", "Marathon", "Marafon", "Марафон"), ("Bir kúnde 8 pomodoro", "8 pomodoros in a day", "Bir kunda 8 pomodoro", "8 помидоров за день")),
 ("s3", "🔥", ("3 kún qatarınan", "3-day streak", "3 kun ketma-ket", "3 дня подряд"), ("3 kún úzliksiz", "Study 3 days in a row", "3 kun uzluksiz", "3 дня без пропусков")),
 ("s7", "⚡", ("Hápte batırı", "Week warrior", "Hafta qahramoni", "Неделя без пропусков"), ("7 kún úzliksiz", "Study 7 days in a row", "7 kun uzluksiz", "7 дней подряд")),
 ("s30", "👑", ("Ay chempionı", "Month master", "Oy chempioni", "Мастер месяца"), ("30 kún úzliksiz", "Study 30 days in a row", "30 kun uzluksiz", "30 дней подряд")),
 ("h10", "⏱", ("10 saat", "10 hours", "10 soat", "10 часов"), ("Jámi 10 saat", "10 hours in total", "Jami 10 soat", "Всего 10 часов")),
 ("h50", "📚", ("50 saat", "50 hours", "50 soat", "50 часов"), ("Jámi 50 saat", "50 hours in total", "Jami 50 soat", "Всего 50 часов")),
 ("h100", "🏆", ("100 saat", "100 hours", "100 soat", "100 часов"), ("Jámi 100 saat", "100 hours in total", "Jami 100 soat", "Всего 100 часов")),
 ("early", "🌅", ("Erte turǵan", "Early bird", "Erta turgan", "Ранняя пташка"), ("Saat 8:00 ge sheyin pomodoro", "A pomodoro before 8:00", "Soat 8:00 gacha pomodoro", "Помидор до 8:00")),
 ("poly", "🧠", ("Kóp tárepli", "All-rounder", "Ko‘p qirrali", "Разносторонний"), ("Bir háptede 4 pán", "4 subjects in a week", "Bir haftada 4 fan", "4 предмета за неделю")),
 ("tasks", "✅", ("Is ustası", "Task master", "Ish ustasi", "Мастер задач"), ("10 wazıypa orınlandı", "10 tasks done", "10 ta vazifa bajarildi", "10 заданий выполнено")),
 ("laser", "🎯", ("Lazer dıqqat", "Laser focus", "Lazer diqqat", "Лазерный фокус"), ("Hesh alańlamay wazıypa orınlaw", "Finish a task with no distractions", "Chalg‘imasdan vazifa bajarish", "Задание без отвлечений")),
 ("room", "👥", ("Komanda", "Team player", "Jamoa", "Командный игрок"), ("Bólmede birge oqıw", "Finish a pomodoro in a study room", "Xonada birga o‘qish", "Помидор в комнате учёбы")),
]

PRESETS = [(25, 5, 15), (45, 10, 20), (50, 10, 30), (15, 3, 10)]  # focus, short break, long break (after 4)
GOALS = [2, 4, 6, 8, 10]
JS = r"""
(function(){
  var D=JSON.parse(document.getElementById('stdata').textContent),X=D.t,S=D.subj,BD=D.bd;
  var U=D.sb[0]+'/rest/v1/rpc/',H={'Content-Type':'application/json',apikey:D.sb[1],Authorization:'Bearer '+D.sb[1]};
  function rpc(f,a){return fetch(U+f,{method:'POST',headers:H,body:JSON.stringify(a)}).then(function(r){if(!r.ok)return r.json().then(function(j){throw j},function(){throw r});return r.json()})}
  var $=function(id){return document.getElementById(id)};
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(m){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]})}
  function dk(d){d=d||new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)}
  function fmt(ms){var s=Math.max(0,Math.ceil(ms/1000)),m=Math.floor(s/60);return ('0'+m).slice(-2)+':'+('0'+(s%60)).slice(-2)}
  function fh(m){var h=Math.floor(m/60),r=m%60;return h?h+' '+X.h+(r?' '+r+' '+X.min:''):r+' '+X.min}
  function rnd(n){var a='abcdefghijkmnpqrstuvwxyz23456789',s='';for(var i=0;i<n;i++)s+=a[Math.floor(Math.random()*a.length)];return s}
  function sum(o){var n=0;for(var k in o)if(k!=='n')n+=o[k];return n}
  function toast(t){var e=$('sttoast');e.textContent=t;e.classList.add('on');clearTimeout(toast.t);toast.t=setTimeout(function(){e.classList.remove('on')},3600)}

  /* ---------- saved state (only on this phone) ---------- */
  var KEY='studyTimer',st={log:{},cfg:{f:25,b:5,l:15,s:'',goal:4,snd:'',vol:.35,bell:'b',ntf:false},run:null,cyc:0,me:{on:false,n:'',c:''},hist:[],notes:[],task:'',exam:{n:'',d:''},hk:{},room:'',dev:''};
  try{var raw=localStorage.getItem(KEY);if(raw){var o=JSON.parse(raw);if(o&&typeof o==='object'){var c0=st.cfg;st=Object.assign(st,o);st.cfg=Object.assign(c0,o.cfg||{})}}}catch(e){}
  ['hist','notes'].forEach(function(k){if(!Array.isArray(st[k]))st[k]=[]});
  ['me','exam','hk'].forEach(function(k){if(!st[k]||typeof st[k]!=='object')st[k]={}});
  if(typeof st.cyc!=='number')st.cyc=0;if(!st.dev)st.dev=rnd(24);
  function save(){try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}}

  /* ---------- sound: bell + background noise (made in the browser, no files) ---------- */
  var AC=null,amb=null;
  function ac(){try{if(!AC){var A=window.AudioContext||window.webkitAudioContext;AC=new A()}if(AC.state==='suspended')AC.resume()}catch(e){}return AC}
  function tone(c,f,t,d,type,g){var o=c.createOscillator(),v=c.createGain();o.type=type||'sine';o.frequency.value=f;o.connect(v);v.connect(c.destination);v.gain.setValueAtTime(.0001,c.currentTime+t);v.gain.exponentialRampToValueAtTime(g||.25,c.currentTime+t+.015);v.gain.exponentialRampToValueAtTime(.0001,c.currentTime+t+d);o.start(c.currentTime+t);o.stop(c.currentTime+t+d+.05)}
  function bell(k){var c=ac();if(c){try{k=k||st.cfg.bell;
    if(k==='c')[523,659,784,1047].forEach(function(f,i){tone(c,f,i*.16,1.1,'sine',.2)});
    else if(k==='d')[0,.18,.36,.7,.88,1.06].forEach(function(t){tone(c,1000,t,.1,'square',.08)});
    else [0,.9].forEach(function(t){tone(c,880,t,1.6,'sine',.28);tone(c,1320,t,1.1,'sine',.1);tone(c,2200,t,.5,'sine',.05)})}catch(e){}}
    try{if(navigator.vibrate)navigator.vibrate([200,100,200,100,200])}catch(e){}}
  function noiseBuf(c,kind){var n=c.sampleRate*4,b=c.createBuffer(1,n,c.sampleRate),d=b.getChannelData(0),l=0,p=[0,0,0,0,0,0,0];
    for(var i=0;i<n;i++){var w=Math.random()*2-1;
      if(kind==='waves'){l=(l+.02*w)/1.02;d[i]=l*3.5}
      else if(kind==='rain'){p[0]=.99886*p[0]+w*.0555179;p[1]=.99332*p[1]+w*.0750759;p[2]=.969*p[2]+w*.153852;p[3]=.8665*p[3]+w*.3104856;p[4]=.55*p[4]+w*.5329522;p[5]=-.7616*p[5]-w*.016898;d[i]=(p[0]+p[1]+p[2]+p[3]+p[4]+p[5]+p[6]+w*.5362)*.11;p[6]=w*.115926}
      else d[i]=w*.5}
    return b}
  function ambient(on){var k=st.cfg.snd;
    if(!on||!k){if(amb){try{amb.g.gain.setTargetAtTime(0,AC.currentTime,.3);var a=amb;setTimeout(function(){try{a.s.stop()}catch(e){}},900)}catch(e){}amb=null}return}
    if(amb&&amb.k===k){amb.g.gain.setTargetAtTime(st.cfg.vol,AC.currentTime,.2);return}
    ambient(false);var c=ac();if(!c)return;try{
    var s=c.createBufferSource(),g=c.createGain();s.buffer=noiseBuf(c,k);s.loop=true;g.gain.value=0;
    if(k==='waves'){var lf=c.createOscillator(),lg=c.createGain(),m=c.createGain();lf.frequency.value=.09;lg.gain.value=.5;m.gain.value=.5;lf.connect(lg);lg.connect(m.gain);s.connect(m);m.connect(g);lf.start()}
    else if(k==='rain'){var hp=c.createBiquadFilter();hp.type='highpass';hp.frequency.value=300;s.connect(hp);hp.connect(g)}
    else{var lp=c.createBiquadFilter();lp.type='lowpass';lp.frequency.value=6000;s.connect(lp);lp.connect(g)}
    g.connect(c.destination);s.start();g.gain.setTargetAtTime(st.cfg.vol,c.currentTime,.4);amb={s:s,g:g,k:k}}catch(e){}}

  /* ---------- alerts when the page is in the background ---------- */
  function notify(body){bell();if(!st.cfg.ntf||!('Notification' in window)||Notification.permission!=='granted'||!document.hidden)return;
    var o={body:body,tag:'study-timer',renotify:true,icon:'/logo-80.png',badge:'/favicon-96.png',vibrate:[200,100,200]};
    try{if(navigator.serviceWorker&&navigator.serviceWorker.ready)navigator.serviceWorker.ready.then(function(r){r.showNotification(D.title,o)}).catch(function(){new Notification(D.title,o)});else new Notification(D.title,o)}catch(e){}}
  var wl=null;
  function wake(on){try{if(on&&navigator.wakeLock){if(!wl)navigator.wakeLock.request('screen').then(function(l){wl=l;l.addEventListener('release',function(){wl=null})}).catch(function(){})}else if(!on&&wl){wl.release();wl=null}}catch(e){}}

  /* ---------- rings ---------- */
  var C=2*Math.PI*90;['string','string2'].forEach(function(id){var r=$(id);if(r)r.style.strokeDasharray=C});
  function ring(id,left,dur){$(id).style.strokeDashoffset=C*(1-(dur?Math.max(0,Math.min(1,left/dur)):1))}

  /* ---------- solo timer ---------- */
  var sel=$('stsubj');sel.innerHTML='<option value="">'+esc(X.gen)+'</option>'+S.map(function(s,i){return '<option value="'+i+'">'+esc(s.n)+'</option>'}).join('');sel.value=st.cfg.s;
  sel.onchange=function(){st.cfg.s=sel.value;save()};
  var pb=$('stpre');
  pb.innerHTML=D.p.map(function(p,i){return '<button type="button" data-i="'+i+'"><b>'+p[0]+'</b>/'+p[1]+'</button>'}).join('')+'<button type="button" data-i="c">'+esc(X.custom)+'</button>';
  function markPre(){var any=false;[].forEach.call(pb.children,function(b){var on=false;if(b.dataset.i!=='c'){var p=D.p[+b.dataset.i];on=p[0]===st.cfg.f&&p[1]===st.cfg.b&&p[2]===st.cfg.l;any=any||on}else on=!any;b.classList.toggle('on',on)});
    if(!any){pb.lastChild.innerHTML='<b>'+st.cfg.f+'</b>/'+st.cfg.b}else pb.lastChild.textContent=X.custom}
  pb.onclick=function(e){var b=e.target.closest('button');if(!b||st.run)return;
    if(b.dataset.i==='c'){var cu=$('stcust');cu.hidden=!cu.hidden;$('stcf').value=st.cfg.f;$('stcb').value=st.cfg.b;$('stcl').value=st.cfg.l;return}
    var p=D.p[+b.dataset.i];st.cfg.f=p[0];st.cfg.b=p[1];st.cfg.l=p[2];st.cyc=0;$('stcust').hidden=true;save();markPre();draw()};
  $('stcust').onsubmit=function(e){e.preventDefault();function v(id,a,b){var n=Math.round(+$(id).value);return Math.min(b,Math.max(a,n||a))}
    st.cfg.f=v('stcf',5,90);st.cfg.b=v('stcb',1,30);st.cfg.l=v('stcl',5,60);st.cyc=0;$('stcust').hidden=true;save();markPre();draw()};
  var tk=$('sttask');tk.value=st.task||'';tk.oninput=function(){st.task=tk.value.slice(0,120);save()};
  function addLog(min,subj){if(min<=0)return;var k=dk(),d=st.log[k]||(st.log[k]={}),key=subj==null||subj===''?'g':subj;d[key]=(d[key]||0)+min;d.n=(d.n||0)+1;save()}
  function addHist(h){st.hist.push(h);if(st.hist.length>400)st.hist=st.hist.slice(-400);save()}
  function begin(mode){var dur=(mode==='focus'?st.cfg.f:mode==='long'?st.cfg.l:st.cfg.b)*60000,r={m:mode,end:Date.now()+dur,dur:dur,p:null,s:st.cfg.s,k:mode==='focus'?(st.task||'').trim():'',dn:0};
    st.run=r;save();ac();
    if(mode==='focus'&&st.me.on&&(st.me.n||'').length>=2&&st.me.c){rpc('study_start',{p_min:st.cfg.f}).then(function(t){if(st.run===r){r.tk=t;save()}}).catch(function(){})}}
  function send(t,mn){var m=$('slmsg');rpc('study_add',{p_token:t,p_name:st.me.n,p_cls:st.me.c,p_lang:D.lang}).then(function(n){m.textContent='📊 '+X.added.replace('{m}',mn).replace('{n}',n);board()}).catch(function(e){m.textContent=e&&e.message==='cap'?X.cap:X.nosave})}
  function finish(){var r=st.run;if(!r)return;
    if(r.m==='focus'){var mn=Math.round(r.dur/60000);addLog(mn,r.s);addHist({t:Date.now(),m:mn,s:r.s,k:r.k,dn:r.dn||0,d:null});if(r.tk)send(r.tk,mn);
      st.run=null;st.cyc=(st.cyc||0)+1;var lg=st.cyc>=4;$('stmsg').textContent=lg?X.doneL:X.doneF;notify(lg?X.doneL:X.doneF);begin(lg?'long':'break');if(r.k)askDone()}
    else{if(r.m==='long')st.cyc=0;st.run=null;$('stmsg').textContent=X.doneB;notify(X.doneB)}
    save();stats();draw()}
  function askDone(){var h=st.hist[st.hist.length-1];$('stcheckt').textContent=h.k;$('stcheck').hidden=false}
  $('stcheck').onclick=function(e){var b=e.target.closest('button[data-d]');if(!b)return;var h=st.hist[st.hist.length-1];if(h){h.d=b.dataset.d;if(h.d==='y'&&st.task.trim()===h.k){st.task='';tk.value=''}}$('stcheck').hidden=true;save();stats()};
  $('stgo').onclick=function(){var r=st.run;$('stmsg').textContent='';if(!r){begin('focus')}else if(r.p!=null){r.end=Date.now()+r.p;r.p=null;save()}else{r.p=Math.max(0,r.end-Date.now());save()}draw()};
  $('streset').onclick=function(){st.run=null;save();$('stmsg').textContent='';$('slmsg').textContent='';draw()};
  $('stskip').onclick=function(){if(st.run&&st.run.m==='long')st.cyc=0;st.run=null;save();$('stmsg').textContent='';draw()};
  /* distractions */
  $('stdisb').onclick=function(){var f=$('stdisf');f.hidden=!f.hidden;if(!f.hidden)$('stdisi').focus()};
  $('stdisf').onsubmit=function(e){e.preventDefault();var v=$('stdisi').value.trim();if(!v)return;st.notes.push({t:Date.now(),x:v.slice(0,200)});if(st.notes.length>50)st.notes.shift();if(st.run)st.run.dn=(st.run.dn||0)+1;$('stdisi').value='';$('stdisf').hidden=true;save();toast(X.distr_ok);notes()};
  function notes(){var r=st.run,show=st.notes.length&&!(r&&r.m==='focus'&&r.p==null);$('stnotes').hidden=!show;
    $('stnotesl').innerHTML=st.notes.map(function(n,i){return '<li><span>'+esc(n.x)+'</span><button type="button" data-i="'+i+'" aria-label="✓">✓</button></li>'}).join('')}
  $('stnotesl').onclick=function(e){var b=e.target.closest('button');if(!b)return;st.notes.splice(+b.dataset.i,1);save();notes()};
  /* settings */
  $('stwake').checked=!!st.cfg.w;$('stwake').onchange=function(){st.cfg.w=this.checked;save();sync()};
  var nt=$('stntf');nt.checked=!!st.cfg.ntf&&'Notification' in window&&Notification.permission==='granted';
  nt.onchange=function(){if(!nt.checked){st.cfg.ntf=false;save();return}
    if(!('Notification' in window)){nt.checked=false;toast(X.notify_no);return}
    Notification.requestPermission().then(function(p){st.cfg.ntf=p==='granted';nt.checked=st.cfg.ntf;save();toast(st.cfg.ntf?X.notify_tip:X.notify_no)})};
  var sn=$('stsnd'),vo=$('stvol'),bl=$('stbell');sn.value=st.cfg.snd||'';vo.value=st.cfg.vol;bl.value=st.cfg.bell;
  sn.onchange=function(){st.cfg.snd=sn.value;save();ac();sync()};vo.oninput=function(){st.cfg.vol=+vo.value;save();if(amb)amb.g.gain.setTargetAtTime(st.cfg.vol,AC.currentTime,.1)};
  bl.onchange=function(){st.cfg.bell=bl.value;save();bell()};$('stbelt').onclick=function(){bell()};

  function draw(){
    var r=st.run,left,dur,mode;
    if(r){dur=r.dur;left=r.p!=null?r.p:r.end-Date.now();mode=r.m}else{mode='focus';dur=st.cfg.f*60000;left=dur}
    if(r&&r.p==null&&left<=0){finish();return}
    var lbl=mode==='focus'?X.focus:mode==='long'?X.long:X.brk;
    $('sttime').textContent=fmt(left);$('stmode').textContent=lbl;ring('string',left,dur);
    $('sttnow').textContent=r&&r.m==='focus'&&r.k?r.k:'';
    var cy=st.cyc||0,cn=Math.min(4,cy+(mode==='focus'?1:0));
    $('stcyc').innerHTML='<span>'+[0,1,2,3].map(function(k){return '<i class="'+(k<cy||mode==='long'?'on':k<cn?'now':'')+'"></i>'}).join('')+'</span><small>'+esc(X.cycle.replace('{n}',mode==='long'?4:Math.max(1,cn)))+'</small>';
    $('stcard').className='card stmain '+(mode!=='focus'?'isbreak':'')+(r&&r.p==null?' running':'')+(r&&r.m==='focus'?' infocus':'');
    $('stgo').textContent=!r?X.start:r.p!=null?X.resume:X.pause;
    $('streset').hidden=!r;$('stskip').hidden=!(r&&r.m!=='focus');
    $('stdis').hidden=!(r&&r.m==='focus');
    sel.disabled=!!r;tk.disabled=!!(r&&r.m==='focus');pb.classList.toggle('lock',!!r);
    if(tab==='solo')document.title=r&&r.p==null?fmt(left)+' · '+lbl:D.title;
    notes();sync()}
  function sync(){var r=st.run,solo=tab==='solo'&&r&&r.m==='focus'&&r.p==null,room=tab==='room'&&R&&R.mode==='focus'&&!R.paused;ambient(solo||room);wake(st.cfg.w&&(solo||room))}

  /* ---------- statistics, goal, today list ---------- */
  var gb=$('stgoalb');gb.innerHTML=D.g.map(function(n){return '<button type="button" data-n="'+n+'">'+n+'</button>'}).join('');
  gb.onclick=function(e){var b=e.target.closest('button');if(!b)return;st.cfg.goal=+b.dataset.n;save();stats()};
  function streakAt(d){var n=0;d=new Date(d);if(!sum(st.log[dk(d)]||{}))d.setDate(d.getDate()-1);while(sum(st.log[dk(d)]||{})>0){n++;d.setDate(d.getDate()-1)}return n}
  function bestStreak(){var ks=Object.keys(st.log).filter(function(k){return sum(st.log[k])>0}).sort(),b=0,c=0,prev=null;
    ks.forEach(function(k){var d=new Date(k+'T12:00:00');if(prev&&Math.round((d-prev)/864e5)===1)c++;else c=1;if(c>b)b=c;prev=d});return b}
  function stats(){
    var t=dk(),td=st.log[t]||{},goal=st.cfg.goal||4,dn=td.n||0;
    $('sttod').textContent=sum(td);$('stsess').textContent=dn;var sk=streakAt(new Date());$('stst').textContent=sk;
    /* goal */
    [].forEach.call(gb.children,function(b){b.classList.toggle('on',+b.dataset.n===goal)});
    $('stgoalt').innerHTML=Array.apply(null,Array(Math.max(goal,dn))).map(function(_,k){return '<i class="'+(k<dn?'on':'')+(k>=goal?' extra':'')+'">🍅</i>'}).join('');
    $('stgoalx').textContent=X.goal_of.replace('{a}',dn).replace('{b}',goal);
    $('stgoalm').textContent=dn>=goal?X.goal_done:dn?X.goal_left.replace('{n}',goal-dn):'';
    $('stgoal').classList.toggle('met',dn>=goal);
    var pct=Math.min(100,Math.round(dn/goal*100));$('stgoalbar').style.width=pct+'%';
    /* week */
    var days=[],mx=1,per={},any=false;
    for(var i=6;i>=0;i--){var dd=new Date();dd.setDate(dd.getDate()-i);var l=st.log[dk(dd)]||{},m=sum(l);days.push({d:dd,m:m,g:(l.n||0)>=goal});if(m>mx)mx=m;if(m)any=true;for(var k in l)if(k!=='n'){per[k]=(per[k]||0)+l[k]}}
    $('stbars').innerHTML=days.map(function(x,i){var h=Math.round(x.m/mx*100);return '<div class="stbar'+(i===6?' tdy':'')+(x.g?' gm':'')+'"><span class="stbv">'+(x.m||'')+'</span><i style="height:'+Math.max(h,x.m?6:2)+'%"></i><small>'+X.dn[x.d.getDay()]+'</small></div>'}).join('');
    var keys=Object.keys(per).sort(function(a,b){return per[b]-per[a]}),tot=keys.reduce(function(a,k){return a+per[k]},0)||1;
    function sname(k){return k==='g'||k===''||k==null?{n:X.gen,c:'#64748b'}:S[+k]||{n:X.gen,c:'#64748b'}}
    $('stsubjs').innerHTML=any?keys.map(function(k){var s=sname(k);return '<li style="--sc:'+s.c+'"><span>'+esc(s.n)+'</span><div class="stbarh"><i style="width:'+Math.round(per[k]/tot*100)+'%"></i></div><b>'+per[k]+' '+X.min+'</b></li>'}).join(''):'<li class="none">'+esc(X.none)+'</li>';
    /* today's pomodoros */
    var t0=new Date();t0.setHours(0,0,0,0);var th=st.hist.filter(function(h){return h.t>=t0.getTime()});
    $('sttoday').innerHTML=th.length?th.map(function(h){var s=sname(h.s),tm=new Date(h.t);return '<li style="--sc:'+s.c+'"><time>'+('0'+tm.getHours()).slice(-2)+':'+('0'+tm.getMinutes()).slice(-2)+'</time><div><b>'+esc(h.k||s.n)+'</b><small>'+esc(s.n)+' · '+h.m+' '+X.min+(h.room?' · 👥':'')+'</small></div><span class="std'+(h.d||'')+'">'+(h.d==='y'?'✅':h.d==='p'?'◐':h.d==='n'?'✕':'🍅')+'</span></li>'}).reverse().join(''):'<li class="none">'+esc(X.todo_none)+'</li>';
    badges();report(days,keys,per,sk,goal);exam()}
  $('stclear').onclick=function(){if(confirm(X.sure)){st.log={};st.hist=[];st.bdg={};save();stats()}};

  /* ---------- badges ---------- */
  function earned(){var tot=0,maxN=0,goal=st.cfg.goal||4,goalHit=false;for(var k in st.log){tot+=sum(st.log[k]);var n=st.log[k].n||0;if(n>maxN)maxN=n;if(n>=goal&&goal>=2)goalHit=true}
    var wk=Date.now()-7*864e5,subs={};st.hist.forEach(function(h){if(h.t>=wk&&h.s!==''&&h.s!=null)subs[h.s]=1});
    var bs=bestStreak(),cnt=0;for(var k3 in st.log)cnt+=st.log[k3].n||0;
    return {first:cnt>=1,cycle:maxN>=4,goal:goalHit,marathon:maxN>=8,s3:bs>=3,s7:bs>=7,s30:bs>=30,h10:tot>=600,h50:tot>=3000,h100:tot>=6000,
      early:st.hist.some(function(h){return new Date(h.t).getHours()<8}),poly:Object.keys(subs).length>=4,
      tasks:st.hist.filter(function(h){return h.d==='y'}).length>=10,laser:st.hist.some(function(h){return h.d==='y'&&!h.dn}),room:st.hist.some(function(h){return h.room})}}
  function badges(){var e=earned(),first=!st.bdg;if(first)st.bdg={};var got=0,neu=[];
    BD.forEach(function(b){if(e[b.id]){got++;if(!st.bdg[b.id]){st.bdg[b.id]=Date.now();if(!first)neu.push(b)}}});
    if(neu.length||first)save();
    neu.forEach(function(b,i){setTimeout(function(){toast(X.badge_new.replace('{b}',b.e+' '+b.n));bell('c')},i*3800)});
    $('stbadgep').textContent=X.badges_p.replace('{a}',got).replace('{b}',BD.length);
    $('stbadgel').innerHTML=BD.map(function(b){var on=!!st.bdg[b.id]&&e[b.id];return '<li class="'+(on?'on':'')+'" title="'+esc(b.d)+'"><span>'+b.e+'</span><b>'+esc(b.n)+'</b><small>'+esc(b.d)+'</small></li>'}).join('')}

  /* ---------- weekly report ---------- */
  var repTxt='';
  function report(days,keys,per,sk,goal){var tot=0,n=0,act=0,gm=0,wk=Date.now()-7*864e5;
    days.forEach(function(x){var l=st.log[dk(x.d)]||{};tot+=x.m;n+=l.n||0;if(x.m)act++;if(x.g)gm++});
    var th=st.hist.filter(function(h){return h.t>=wk&&h.k}),dn=th.filter(function(h){return h.d==='y'}).length;
    function dm(d){return d.getDate()+'.'+('0'+(d.getMonth()+1)).slice(-2)}
    var who=st.me.n?' · '+st.me.n+(st.me.c&&st.me.c!=='guest'?' ('+st.me.c+')':''):'';
    var L=[X.rep_t+who+' · '+dm(days[0].d)+'–'+dm(days[6].d),X.rep_tot.replace('{t}',fh(tot)).replace('{n}',n),X.rep_days.replace('{a}',act).replace('{g}',gm),X.rep_str.replace('{n}',sk)];
    if(keys.length)L.push('📊 '+keys.slice(0,4).map(function(k){var s=k==='g'?X.gen:(S[+k]||{n:X.gen}).n;return s+' '+fh(per[k])}).join(' · '));
    if(th.length)L.push(X.rep_tasks.replace('{a}',dn).replace('{b}',th.length));
    L.push('🍅 kegeyliqm.uz/study/');repTxt=L.join('\n');$('strep').textContent=repTxt}
  $('strepsh').onclick=function(){if(navigator.share){navigator.share({text:repTxt}).catch(function(){})}else open('https://t.me/share/url?url='+encodeURIComponent('https://kegeyliqm.uz/study/')+'&text='+encodeURIComponent(repTxt),'_blank')};
  $('strepcp').onclick=function(){try{navigator.clipboard.writeText(repTxt).then(function(){toast(X.copied)})}catch(e){}};

  /* ---------- exam countdown ---------- */
  var en=$('stexn'),ed=$('stexd');en.value=st.exam.n||'';ed.value=st.exam.d||'';
  en.oninput=ed.oninput=function(){st.exam={n:en.value.slice(0,40),d:ed.value};save();exam()};
  function exam(){var o=$('stexo'),d=st.exam.d;if(!d||!st.exam.n){o.innerHTML='<p class="note">'+esc(X.exam_empty)+'</p>';return}
    var t=new Date();t.setHours(0,0,0,0);var x=new Date(d+'T00:00:00'),days=Math.round((x-t)/864e5),g=st.cfg.goal||4;
    if(days<0){o.innerHTML='<p class="note">'+esc(X.exam_past)+'</p>';return}
    if(days===0){o.innerHTML='<div class="stexbig"><b>🍀</b><span>'+esc(X.exam_today)+'</span></div>';return}
    var n=days*g;o.innerHTML='<div class="stexbig"><b>'+days+'</b><span>'+esc(X.exam_left)+' · '+esc(st.exam.n)+'</span></div><div class="stexwk">'+Array.apply(null,Array(Math.min(days,60))).map(function(_,i){return '<i'+(i<7?' class="soon"':'')+'></i>'}).join('')+(days>60?'<small>+'+(days-60)+'</small>':'')+'</div><p class="note">'+esc(X.exam_plan.replace('{g}',g).replace('{n}',n).replace('{h}',fh(n*st.cfg.f)))+'</p>'}

  /* ---------- leaderboard ---------- */
  var nm=$('slname'),cl=$('slcls'),jn=$('sljoin'),per='week',kind='p';
  var clo='<option value="">— '+esc(X.cls)+' —</option>'+D.cl.map(function(c){return '<option>'+esc(c)+'</option>'}).join('')+'<option value="guest">'+esc(X.guest)+'</option>';
  cl.innerHTML=clo;$('strcls').innerHTML=clo;
  nm.value=st.me.n||'';cl.value=st.me.c||'';jn.checked=!!st.me.on;
  function meTxt(){var on=st.me.on&&(st.me.n||'').length>=2&&st.me.c;$('slme').textContent=on?X.on.replace('{n}',st.me.n+(st.me.c==='guest'?'':' · '+st.me.c)):X.off_note;$('slform').hidden=!jn.checked}
  function keep(){st.me.n=nm.value.trim().replace(/\s+/g,' ').slice(0,40);st.me.c=cl.value;if(jn.checked&&(st.me.n.length<2||!st.me.c)){st.me.on=false;$('slmsg').textContent=X.need}else{st.me.on=jn.checked;$('slmsg').textContent=''}save();meTxt();board();stats()}
  nm.onchange=keep;cl.onchange=keep;jn.onchange=function(){if(jn.checked&&(nm.value.trim().length<2||!cl.value)){$('slform').hidden=false;$('slmsg').textContent=X.need;(nm.value.trim().length<2?nm:cl).focus();st.me.on=false;save();return}keep()};
  function seg(id,cb){var w=$(id);w.onclick=function(e){var b=e.target.closest('button');if(!b)return;[].forEach.call(w.children,function(x){x.classList.toggle('on',x===b)});cb(b.dataset.v)}}
  seg('slper',function(v){per=v;board()});seg('slkind',function(v){kind=v;board()});
  function medal(k){return k<3?['🥇','🥈','🥉'][k]:k+1}
  function board(){var L=$('sllist');
    if(kind==='p')rpc('study_top',{p_period:per}).then(function(a){if(!a.length){L.innerHTML='<li class="slempty">'+esc(X.empty)+'</li>';return}
      L.innerHTML=a.map(function(r,k){var mine=st.me.on&&r.name.toLowerCase()===(st.me.n||'').toLowerCase()&&r.cls===st.me.c;return '<li class="'+(k<3?'sl'+(k+1):'')+(mine?' slme':'')+'"><span class="sln">'+medal(k)+'</span><b>'+esc(r.name)+'</b><small>'+(r.cls==='guest'?'':esc(r.cls))+'</small><em>'+r.minutes+'<i> '+esc(X.min)+'</i></em></li>'}).join('')}).catch(function(){L.innerHTML='<li class="slempty">'+esc(X.offline)+'</li>'});
    else rpc('study_classes',{p_period:per}).then(function(a){if(!a.length){L.innerHTML='<li class="slempty">'+esc(X.empty)+'</li>';return}var mx=a[0].minutes||1;
      L.innerHTML=a.map(function(r,k){return '<li class="slc'+(k<3?' sl'+(k+1):'')+(st.me.c===r.cls?' slme':'')+'"><span class="sln">'+medal(k)+'</span><b>'+esc(r.cls)+'<small> · '+r.players+' '+esc(X.players)+'</small></b><div class="slbar"><i style="width:'+Math.round(100*r.minutes/mx)+'%"></i></div><em>'+r.minutes+'<i> '+esc(X.min)+'</i></em></li>'}).join('')}).catch(function(){L.innerHTML='<li class="slempty">'+esc(X.offline)+'</li>'})}

  /* ---------- study rooms (shared timer, portal/sql/47-study-rooms.sql) ---------- */
  var tab='solo',R=null,off=0,prev=null,track=null,pollT=null,busy=false,lastPoll=0;
  var rn=$('strname'),rc=$('strcls');rn.value=st.me.n||'';rc.value=st.me.c||'';
  function rme(){var n=rn.value.trim().replace(/\s+/g,' ').slice(0,40);if(n.length<2||!rc.value){$('strmsg').textContent=X.r_need;(n.length<2?rn:rc).focus();return null}st.me.n=n;st.me.c=rc.value;nm.value=n;cl.value=rc.value;save();return st.me}
  function showTab(v){tab=v;[].forEach.call($('stseg').children,function(b){var on=b.dataset.v===v;b.classList.toggle('on',on);b.setAttribute('aria-selected',on)});
    $('stsolo').hidden=v!=='solo';$('stroom').hidden=v!=='room';if(v==='room'){roomView();if(st.room)poll()}else{document.title=D.title;draw()}sync()}
  $('stseg').onclick=function(e){var b=e.target.closest('button');if(b)showTab(b.dataset.v)};
  function roomView(){var inn=!!st.room;$('strmout').hidden=inn;$('strmin').hidden=!inn}
  $('strcode').oninput=function(){this.value=this.value.toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,6)};
  $('strjoinf').onsubmit=function(e){e.preventDefault();if(!rme())return;var c=$('strcode').value;if(c.length!==6){$('strcode').focus();return}
    $('strmsg').textContent='…';rpc('study_room_get',{p_code:c,p_device:st.dev,p_name:st.me.n,p_cls:st.me.c}).then(function(j){if(!j.ok){$('strmsg').textContent=X.r_nf;return}$('strmsg').textContent='';enter(c,j)}).catch(function(){$('strmsg').textContent=X.r_err})};
  var rp=$('strpre');rp.innerHTML=D.p.map(function(p,i){return '<option value="'+i+'">'+p[0]+' / '+p[1]+' · '+p[2]+'</option>'}).join('');
  $('strmakef').onsubmit=function(e){e.preventDefault();if(!rme())return;var t=$('strtitle').value.trim();if(t.length<2){$('strtitle').focus();return}
    var p=D.p[+rp.value],key=rnd(32);$('strmsg').textContent='…';
    rpc('study_room_create',{p_title:t,p_key:key,p_f:p[0],p_b:p[1],p_l:p[2]}).then(function(c){st.hk[c]=key;save();$('strmsg').textContent='';enter(c)}).catch(function(){$('strmsg').textContent=X.r_err})};
  function enter(c,j){st.room=c;save();prev=null;track=null;R=null;roomView();if(j)got(j);poll()}
  function leave(msg){st.room='';R=null;track=null;clearTimeout(pollT);save();roomView();$('strmsg').textContent=msg||'';sync();document.title=D.title}
  $('strleave').onclick=function(){leave()};
  $('strclose').onclick=function(){if(!confirm(X.r_close_q))return;rpc('study_room_control',{p_code:st.room,p_key:st.hk[st.room],p_action:'close'}).then(function(){delete st.hk[st.room];leave(X.r_closed)}).catch(function(){toast(X.r_err)})};
  $('strinv').onclick=function(){var t=X.r_inv_t.replace('{c}',st.room);if(navigator.share)navigator.share({text:t}).catch(function(){});else open('https://t.me/share/url?url='+encodeURIComponent('https://kegeyliqm.uz/study/')+'&text='+encodeURIComponent(t),'_blank')};
  $('strctl').onclick=function(e){var b=e.target.closest('button[data-a]');if(!b||busy)return;busy=true;ac();
    rpc('study_room_control',{p_code:st.room,p_key:st.hk[st.room],p_action:b.dataset.a}).then(function(){busy=false;poll()}).catch(function(){busy=false;toast(X.r_err)})};
  function poll(){clearTimeout(pollT);if(!st.room)return;lastPoll=Date.now();
    rpc('study_room_get',{p_code:st.room,p_device:st.dev,p_name:st.me.n||'',p_cls:st.me.c||'guest'}).then(function(j){if(!j.ok){leave(X.r_closed);return}got(j)}).catch(function(){})
    .then(function(){if(st.room)pollT=setTimeout(poll,document.hidden?15000:4000)})}
  function got(j){var was=prev;R=j;off=j.now-Date.now();
    if(was&&(was.mode!==j.mode||was.round!==j.round)){notify(j.mode==='break'?X.doneF:j.mode==='focus'?X.r_round.replace('{n}',j.round+1):X.doneB)}
    if(!track&&j.mode==='focus'&&!j.paused&&j.ends-j.now>=j.f*60000-30000){track={round:j.round,f:j.f,title:j.title,s:st.cfg.s};
      if(st.me.on&&(st.me.n||'').length>=2&&st.me.c){var tr=track;rpc('study_start',{p_min:j.f}).then(function(t){tr.tk=t}).catch(function(){})}}
    if(track&&j.round>track.round){addLog(track.f,track.s);addHist({t:Date.now(),m:track.f,s:track.s,k:'👥 '+track.title,dn:0,d:null,room:1});if(track.tk)send(track.tk,track.f);toast(X.r_done);track=null;stats()}
    else if(track&&j.mode==='idle')track=null;
    prev={mode:j.mode,round:j.round};renderRoom()}
  function renderRoom(){if(!R||tab!=='room')return;$('stcard').className='card stmain inroom';var host=!!st.hk[R.code],now=Date.now()+off,dur=R.mode==='idle'?R.f*60000:R.dur,left=R.mode==='idle'?dur:R.paused?R.left:R.ends-now;
    if(R.mode!=='idle'&&!R.paused&&left<=0&&Date.now()-lastPoll>2500)poll();
    var lbl=R.mode==='focus'?X.focus:R.mode==='break'?(R.round%4===0?X.long:X.brk):X.focus;
    $('strcodeb').textContent=R.code;$('strtitleb').textContent=R.title;$('strhost').hidden=!host;$('strclose').hidden=!host;
    $('strtime').textContent=fmt(left);$('strmode').textContent=R.paused?X.r_pausedtx:lbl;ring('string2',left,dur);
    $('strround').textContent=X.r_round.replace('{n}',R.mode==='break'?R.round:R.round+1)+' · '+R.f+'/'+R.b;
    $('strcard').className='strin '+(R.mode==='break'?'isbreak':'')+(R.mode!=='idle'&&!R.paused?' running':'');
    $('strwait').textContent=!host&&R.mode==='idle'?X.r_wait:'';
    $('strctl').hidden=!host;
    $('strctl').innerHTML=R.mode==='idle'?'<button type="button" class="btn p" data-a="start">'+esc(X.start)+'</button>'
      :'<button type="button" class="btn p" data-a="'+(R.paused?'resume':'pause')+'">'+esc(R.paused?X.resume:X.pause)+'</button><button type="button" class="btn s" data-a="skip">'+esc(X.r_skip)+'</button><button type="button" class="btn s" data-a="reset">'+esc(X.reset)+'</button>';
    $('strpn').textContent=X.r_people.replace('{n}',R.people.length);
    $('strpl').innerHTML=R.people.map(function(p){var me=p.n===st.me.n&&p.c===(st.me.c||'guest');return '<span class="'+(me?'me':'')+'"><i>'+esc((p.n||'?').charAt(0).toUpperCase())+'</i>'+esc(p.n)+(p.c==='guest'?'':' <small>'+esc(p.c)+'</small>')+'</span>'}).join('');
    document.title=R.mode!=='idle'&&!R.paused?fmt(left)+' · '+lbl:D.title}
  document.addEventListener('visibilitychange',function(){if(!document.hidden){if(st.room&&tab==='room')poll();sync()}});

  markPre();stats();draw();meTxt();board();
  if(st.room)showTab('room');
  setInterval(function(){if(tab==='solo'){if(st.run&&st.run.p==null)draw()}else renderRoom()},250);
  setInterval(function(){if(!document.hidden&&!(st.run&&st.run.p==null))board()},60000);
})();
"""


def body(i, up, subjects, classes=(), sb=("", "")):
    U = {k: (v[i] if k != "dn" else list(v[i])) for k, v in UI.items() if k not in ("how", "ben", "tips", "w_p")}
    data = json.dumps({"t": U, "subj": [{"n": n[i], "c": c} for n, c in subjects], "p": PRESETS, "g": GOALS, "title": NAME[i],
                       "cl": list(classes), "sb": list(sb), "lang": ("kaa", "en", "uz", "ru")[i],
                       "bd": [{"id": b[0], "e": b[1], "n": b[2][i], "d": b[3][i]} for b in BADGES]}, ensure_ascii=False).replace("</", "<\\/")
    T = lambda k: UI[k][i]
    rg = lambda rid: f'<svg viewBox="0 0 200 200" class="stsvg" aria-hidden="true"><circle cx="100" cy="100" r="90" class="strb"/><circle id="{rid}" cx="100" cy="100" r="90" class="strf" transform="rotate(-90 100 100)"/></svg>'
    sound = "".join(f'<option value="{v}">{T(k)}</option>' for v, k in (("", "snd_off"), ("rain", "snd_rain"), ("waves", "snd_waves"), ("white", "snd_white")))
    bells = "".join(f'<option value="{v}">{T(k)}</option>' for v, k in (("b", "bell_b"), ("c", "bell_c"), ("d", "bell_d")))
    solo = (f'<div id="stsolo"><div class="stpre" id="stpre" role="group" aria-label="{T("presets")}"></div>'
            f'<form class="stcust" id="stcust" hidden><label>{T("c_f")}<input id="stcf" type="number" min="5" max="90" inputmode="numeric"></label>'
            f'<label>{T("c_b")}<input id="stcb" type="number" min="1" max="30" inputmode="numeric"></label>'
            f'<label>{T("c_l")}<input id="stcl" type="number" min="5" max="60" inputmode="numeric"></label><button class="btn p" type="submit">{T("c_ok")}</button></form>'
            f'<label class="sttaskl" for="sttask">✍️ {T("task")}</label><input id="sttask" class="sttask" maxlength="120" placeholder="{T("task_ph")}" autocomplete="off">'
            f'<div class="stringw">{rg("string")}<div class="strt"><small id="stmode"></small><b id="sttime">25:00</b><em id="sttnow"></em></div></div>'
            f'<div class="stcyc" id="stcyc" aria-live="polite"></div>'
            f'<label class="stl" for="stsubj">{T("subj")}</label><select id="stsubj"></select>'
            f'<div class="stbtns"><button type="button" class="btn p" id="stgo">{T("start")}</button><button type="button" class="btn s" id="streset" hidden>{T("reset")}</button><button type="button" class="btn s" id="stskip" hidden>{T("skip")}</button></div>'
            f'<div class="stdis" id="stdis" hidden><button type="button" class="stdisb" id="stdisb">{T("distr")}</button>'
            f'<form id="stdisf" class="stdisf" hidden><input id="stdisi" maxlength="200" placeholder="{T("distr_ph")}" autocomplete="off"><button type="submit" class="btn p">+</button></form></div>'
            f'<div class="stcheck" id="stcheck" hidden><p>{T("check_q")}<b id="stcheckt"></b></p><div><button type="button" data-d="y">{T("yes")}</button><button type="button" data-d="p">{T("part")}</button><button type="button" data-d="n">{T("no")}</button></div></div>'
            f'<div class="stnotes" id="stnotes" hidden><h3>💭 {T("notes_h")}</h3><ul id="stnotesl"></ul></div>'
            f'<p class="stmsg" id="stmsg" role="status"></p>'
            f'<details class="stset"><summary>{T("settings")}</summary><div class="stsetg">'
            f'<label class="stwl"><input type="checkbox" id="stwake"> {T("wake")}</label>'
            f'<label class="stwl"><input type="checkbox" id="stntf"> 🔔 {T("notify")}</label>'
            f'<label class="stsl">🎧 {T("sound")}<select id="stsnd">{sound}</select></label>'
            f'<label class="stsl">🔊 {T("vol")}<input type="range" id="stvol" min="0.05" max="1" step="0.05"></label>'
            f'<label class="stsl">🔔 {T("bell")}<span class="stbelr"><select id="stbell">{bells}</select><button type="button" class="btn s" id="stbelt">{T("bell_t")}</button></span></label>'
            f'</div></details><p class="note">{T("tip")}</p></div>')
    room = (f'<div id="stroom" hidden><div id="strmout"><p class="strp">{T("r_p")}</p>'
            f'<div class="strme"><label>{T("name")}<input id="strname" maxlength="40" autocomplete="nickname" placeholder="{T("name_ph")}"></label><label>{T("cls")}<select id="strcls"></select></label></div>'
            f'<form id="strjoinf" class="strbox"><h3>{T("r_join")}</h3><div class="strrow"><input id="strcode" class="strcode" maxlength="6" placeholder="ABC234" autocomplete="off" autocapitalize="characters" aria-label="{T("r_code")}"><button class="btn p" type="submit">{T("r_go")}</button></div></form>'
            f'<div class="stror"><span>{T("or")}</span></div>'
            f'<form id="strmakef" class="strbox"><h3>{T("r_new")}</h3><label>{T("r_title")}<input id="strtitle" maxlength="60" placeholder="{T("r_title_ph")}"></label>'
            f'<label>{T("presets")}<select id="strpre"></select></label><button class="btn p" type="submit">{T("r_create")}</button></form>'
            f'<p class="stmsg" id="strmsg" role="status"></p></div>'
            f'<div id="strmin" hidden><div class="strhead"><div class="strcodew"><small>{T("r_code")}</small><b id="strcodeb"></b></div><div><h3 id="strtitleb"></h3><small id="strhost" hidden>{T("r_host")}</small></div></div>'
            f'<div id="strcard" class="strin"><div class="stringw">{rg("string2")}<div class="strt"><small id="strmode"></small><b id="strtime">25:00</b><em id="strround"></em></div></div>'
            f'<p class="strwait" id="strwait"></p><div class="stbtns" id="strctl" hidden></div></div>'
            f'<div class="strpeople"><b id="strpn"></b><div id="strpl" class="strchips"></div></div>'
            f'<div class="stbtns"><button type="button" class="btn s" id="strinv">{T("r_invite")}</button><button type="button" class="btn s" id="strleave">{T("r_leave")}</button><button type="button" class="btn s strdanger" id="strclose" hidden>{T("r_close")}</button></div></div></div>')
    seg = f'<div class="stseg" id="stseg" role="tablist"><button type="button" role="tab" class="on" aria-selected="true" data-v="solo">{T("solo")}</button><button type="button" role="tab" aria-selected="false" data-v="room">{T("roomtab")}</button></div>'
    goal = (f'<div class="card stgoal" id="stgoal"><div class="stgh"><h3>🎯 {T("goal_h")}</h3><div class="stgoalb" id="stgoalb" role="group" aria-label="{T("goal_set")}"></div></div>'
            f'<div class="stgoalt" id="stgoalt" aria-hidden="true"></div><div class="stgbar"><i id="stgoalbar"></i></div>'
            f'<p class="stgx"><b id="stgoalx"></b> <span id="stgoalm"></span></p></div>')
    statc = (f'<div class="card ststats"><div class="sttiles"><div><b id="sttod">0</b><span>{T("today")} · {T("min")}</span></div><div><b id="stsess">0</b><span>{T("sess")}</span></div><div><b id="stst">0</b><span>🔥 {T("streak")} · {T("days")}</span></div></div>'
             f'<h3>{T("todo_h")}</h3><ul class="sttoday" id="sttoday"></ul>'
             f'<h3>{T("week")}</h3><div class="stbars" id="stbars"></div><h3>{T("bysubj")}</h3><ul class="stsubjs" id="stsubjs"></ul>'
             f'<button type="button" class="stclr" id="stclear">{T("clear")}</button></div>')
    extra = (f'<div class="stgrid2"><section class="card stexam"><h2>{T("exam_h")}</h2><div class="strow2"><label>{T("exam_n")}<input id="stexn" maxlength="40" placeholder="{T("exam_nph")}"></label>'
             f'<label>{T("exam_d")}<input id="stexd" type="date"></label></div><div id="stexo"></div></section>'
             f'<section class="card streport"><h2>{T("report_h")}</h2><p class="note">{T("report_p")}</p><pre id="strep" class="strep"></pre>'
             f'<div class="stbtns"><button type="button" class="btn p" id="strepsh">📤 {T("share")}</button><button type="button" class="btn s" id="strepcp">{T("copy")}</button></div></section></div>'
             f'<section class="card stbadges"><div class="stbh"><h2>{T("badges_h")}</h2><small id="stbadgep"></small></div><ul class="stbadgel" id="stbadgel"></ul></section>')
    board = (f'<section class="card slboard" aria-labelledby="slh"><div class="slhead"><div><h2 id="slh">🏅 {T("board")}</h2><p class="note">{T("board_p")}</p></div>'
             f'<div class="sltabs" id="slkind"><button type="button" class="on" data-v="p">{T("people")}</button><button type="button" data-v="c">{T("classes")}</button></div>'
             f'<div class="sltabs" id="slper"><button type="button" data-v="day">{T("pday")}</button><button type="button" class="on" data-v="week">{T("pweek")}</button><button type="button" data-v="all">{T("pall")}</button></div></div>'
             f'<div class="sljoin"><label class="stwl"><input type="checkbox" id="sljoin"> <b>{T("join")}</b></label><span class="note" id="slme"></span>'
             f'<div class="slform" id="slform" hidden><label><span>{T("name")}</span><input id="slname" maxlength="40" autocomplete="nickname" placeholder="{T("name_ph")}"></label>'
             f'<label><span>{T("cls")}</span><select id="slcls"></select></label></div><p class="stmsg" id="slmsg" role="status"></p></div>'
             f'<ol class="sllist" id="sllist"><li class="slempty">…</li></ol></section>')
    guide = (f'<section class="card stguide"><h2>🍅 {T("w_h")}</h2><p>{T("w_p")}</p><div class="stgcols">'
             f'<div><h3>{T("how_h")}</h3><ol class="ststeps">' + "".join(f"<li>{x}</li>" for x in T("how")) + '</ol></div>'
             f'<div><h3>{T("ben_h")}</h3><ul class="stben">' + "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in T("ben")) + '</ul></div></div>'
             f'<h3>{T("tips_h")}</h3><ul class="sttips">' + "".join(f"<li>{x}</li>" for x in T("tips")) + '</ul></section>')
    return (f'<p class="lead2">{LEAD[i]}</p>{seg}<div class="stwrap"><div class="card stmain" id="stcard">{solo}{room}</div><div class="ststack">{goal}{statc}</div></div>'
            f'{extra}{board}{guide}<div class="sttoast" id="sttoast" role="status" aria-live="polite"></div>'
            f'<script id="stdata" type="application/json">{data}</script><script>{JS}</script>')
