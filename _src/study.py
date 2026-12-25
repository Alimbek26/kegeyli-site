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
 "doneL": ("4 pomodoro tamamlandı! Endi uzaq dem alıń — júriń, suw ishiń.", "4 pomodoros done! Take a long break: walk around, drink some water.", "4 pomodoro tugadi! Endi uzun tanaffus: yuring, suv iching.", "4 помидора готово! Длинный перерыв: пройдитесь, выпейте воды."),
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
 "dn": (("Ek", "Dú", "Si", "Sá", "Pi", "Ju", "Sh"), ("Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"), ("Ya", "Du", "Se", "Ch", "Pa", "Ju", "Sh"), ("Вс", "Пн", "Вт", "Ср", "Чт", "Пт", "Сб")),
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
# Badges (Dec 2026 v2): id, emoji, tier (1 bronze · 2 silver · 3 gold · 4 diamond), category, metric, target, secret,
# name (kaa, en, uz, ru). How to earn is made from the metric (BADGE_HOW). Old ids keep their meaning, so earned
# badges stay earned. Metrics are worked out in the page (function metrics()).
B = lambda *a: a
BADGES = [
 # time
 B("first", "🌱", 1, "time", "n", 1, 0, ("Birinshi qádem", "First step", "Birinchi qadam", "Первый шаг")),
 B("n10", "🍅", 1, "time", "n", 10, 0, ("Pomidor baǵı", "Tomato patch", "Pomidor bog‘i", "Грядка помидоров")),
 B("n50", "🧺", 2, "time", "n", 50, 0, ("Hasıl", "Harvest", "Hosil", "Урожай")),
 B("n100", "🚜", 3, "time", "n", 100, 0, ("Fermer", "Tomato farmer", "Fermer", "Фермер")),
 B("n250", "🏭", 3, "time", "n", 250, 0, ("Pomidor zavodı", "Tomato factory", "Pomidor zavodi", "Томатный завод")),
 B("n500", "💎", 4, "time", "n", 500, 0, ("500 pomodoro", "Pomodoro legend", "500 pomodoro", "Легенда помидоров")),
 B("h1", "⏳", 1, "time", "h", 60, 0, ("Birinshi saat", "First hour", "Birinchi soat", "Первый час")),
 B("h10", "⏱", 1, "time", "h", 600, 0, ("10 saat", "10 hours", "10 soat", "10 часов")),
 B("h25", "📘", 2, "time", "h", 1500, 0, ("25 saat", "25 hours", "25 soat", "25 часов")),
 B("h50", "📚", 2, "time", "h", 3000, 0, ("50 saat", "50 hours", "50 soat", "50 часов")),
 B("h100", "🏆", 3, "time", "h", 6000, 0, ("100 saat", "100 hours", "100 soat", "100 часов")),
 B("h250", "🌋", 4, "time", "h", 15000, 0, ("250 saat", "250 hours", "250 soat", "250 часов")),
 B("cycle", "🔁", 1, "time", "day", 4, 0, ("Tolıq cikl", "Full cycle", "To‘liq sikl", "Полный цикл")),
 B("marathon", "🏃", 2, "time", "day", 8, 0, ("Marafon", "Marathon", "Marafon", "Марафон")),
 B("ultra", "🦾", 3, "time", "day", 12, 0, ("Ultramarafon", "Ultramarathon", "Ultramarafon", "Ультрамарафон")),
 # streaks and goals
 B("s3", "🔥", 1, "streak", "bs", 3, 0, ("3 kún qatarınan", "3-day streak", "3 kun ketma-ket", "3 дня подряд")),
 B("s7", "⚡", 2, "streak", "bs", 7, 0, ("Hápte batırı", "Week warrior", "Hafta qahramoni", "Неделя без пропусков")),
 B("s14", "🌟", 2, "streak", "bs", 14, 0, ("Eki hápte", "Two-week streak", "Ikki hafta", "Две недели подряд")),
 B("s30", "👑", 3, "streak", "bs", 30, 0, ("Ay chempionı", "Month master", "Oy chempioni", "Мастер месяца")),
 B("s60", "🐉", 4, "streak", "bs", 60, 0, ("Ayday kúshli", "Unstoppable", "To‘xtovsiz", "Неудержимый")),
 B("s100", "☀️", 4, "streak", "bs", 100, 0, ("100 kún", "100-day legend", "100 kun", "100 дней")),
 B("goal", "🎯", 1, "streak", "goalDays", 1, 0, ("Maqsetke jettim", "Goal getter", "Maqsadga yetdim", "Цель достигнута")),
 B("goal10", "🏹", 2, "streak", "goalDays", 10, 0, ("Mergen", "Sharpshooter", "Mergan", "Меткий стрелок")),
 B("goal30", "🥇", 3, "streak", "goalDays", 30, 0, ("Maqset sheberi", "Goal master", "Maqsad ustasi", "Мастер целей")),
 B("perfweek", "🗓", 3, "streak", "goalRun", 7, 0, ("Kemsiz hápte", "Perfect week", "Mukammal hafta", "Идеальная неделя")),
 # focus and tasks
 B("tasks1", "☑️", 1, "focus", "tasks", 1, 0, ("Birinshi wazıypa", "First task done", "Birinchi vazifa", "Первое задание")),
 B("tasks", "✅", 2, "focus", "tasks", 10, 0, ("Is ustası", "Task master", "Ish ustasi", "Мастер задач")),
 B("tasks50", "🧱", 3, "focus", "tasks", 50, 0, ("Quriwshı", "Builder", "Quruvchi", "Строитель")),
 B("laser", "🔦", 1, "focus", "laser", 1, 0, ("Lazer dıqqat", "Laser focus", "Lazer diqqat", "Лазерный фокус")),
 B("laser10", "🧘", 3, "focus", "laser", 10, 0, ("Temir dıqqat", "Iron focus", "Temir diqqat", "Железный фокус")),
 B("early", "🌅", 1, "focus", "early", 1, 0, ("Erte turǵan", "Early bird", "Erta turgan", "Ранняя пташка")),
 B("early10", "🐓", 2, "focus", "early", 10, 0, ("Tań juldızı", "Dawn hero", "Tong yulduzi", "Герой рассвета")),
 B("weekend", "🏖", 2, "focus", "weekend", 10, 0, ("Dem alıs kúnleri de", "Weekend warrior", "Dam olishda ham", "И в выходные")),
 B("plan", "🗺", 2, "focus", "plan", 1, 0, ("Reje orınlandı", "Plan crusher", "Reja bajarildi", "План выполнен")),
 # subjects and exams
 B("poly", "🧠", 1, "subj", "subj7", 4, 0, ("Kóp tárepli", "All-rounder", "Ko‘p qirrali", "Разносторонний")),
 B("polymath", "🦉", 3, "subj", "subjAll", 8, 0, ("Polimat", "Polymath", "Polimat", "Эрудит")),
 B("exam10", "📝", 1, "subj", "exam", 10, 0, ("Imtixanǵa tayarman", "Exam starter", "Imtihonga tayyorman", "Готовлюсь к экзамену")),
 B("exam100", "🎓", 3, "subj", "exam", 100, 0, ("Imtixan qaharmanı", "Exam hero", "Imtihon qahramoni", "Герой экзаменов")),
 B("sat", "🇺🇸", 2, "subj", "sat", 20, 0, ("SAT jolında", "SAT path", "SAT yo‘lida", "Путь к SAT")),
 B("ielts", "🇬🇧", 2, "subj", "ielts", 20, 0, ("IELTS jolında", "IELTS path", "IELTS yo‘lida", "Путь к IELTS")),
 B("dtm", "🏛", 2, "subj", "dtm", 20, 0, ("Universitetke!", "University bound", "Universitetga!", "В университет!")),
 B("olymp", "🥇", 2, "subj", "olymp", 20, 0, ("Olimpiadashı", "Olympian", "Olimpiadachi", "Олимпиадник")),
 B("read", "📖", 1, "subj", "read", 10, 0, ("Kitap súyer", "Bookworm", "Kitobxon", "Книголюб")),
 B("code", "💻", 1, "subj", "code", 10, 0, ("Programmist", "Coder", "Dasturchi", "Программист")),
 # together
 B("room", "👥", 1, "team", "room", 1, 0, ("Komanda", "Team player", "Jamoa", "Командный игрок")),
 B("room10", "🤝", 2, "team", "room", 10, 0, ("Doslar menen", "Study buddies", "Do‘stlar bilan", "С друзьями")),
 B("room50", "🏟", 3, "team", "room", 50, 0, ("Komanda kapitanı", "Team captain", "Jamoa sardori", "Капитан команды")),
 B("host", "🎙", 2, "team", "host", 1, 0, ("Bólme iyesi", "Room host", "Xona egasi", "Ведущий комнаты")),
 B("board", "📊", 1, "team", "board", 1, 0, ("Reytingte", "On the board", "Reytingda", "В рейтинге")),
 B("share", "📣", 1, "team", "share", 1, 0, ("Bólisiwshi", "Sharer", "Ulashuvchi", "Делюсь успехом")),
 # explorer
 B("examset", "⏳", 1, "explore", "examset", 1, 0, ("Maqsetli", "Eyes on the prize", "Maqsadli", "Цель видна")),
 B("sync", "☁️", 1, "explore", "sync", 1, 0, ("Bultta saqlanǵan", "Cloud saver", "Bulutda saqlangan", "В облаке")),
 B("app", "📲", 1, "explore", "app", 1, 0, ("Qosımsha", "App user", "Ilova", "Приложение")),
 B("focusmode", "⛶", 1, "explore", "fm", 1, 0, ("Tolıq dıqqat", "Deep diver", "To‘liq diqqat", "Глубокое погружение")),
 # secret: hidden until earned
 B("comeback", "🦅", 2, "secret", "comeback", 1, 1, ("Qaytıp keldim!", "The comeback", "Qaytib keldim!", "Возвращение")),
 B("praised", "💌", 2, "secret", "praised", 1, 1, ("Muǵallim maqtadı", "Teacher’s star", "O‘qituvchi maqtadi", "Звезда учителя")),
 B("champ", "🏆", 4, "secret", "champ", 1, 1, ("Hápteniń klassı", "Class champion", "Haftaning sinfi", "Чемпион класса")),
 B("deep50", "🐋", 3, "secret", "deep", 1, 1, ("Tereń súńgiw", "Deep work", "Chuqur ish", "Глубокая работа")),
 B("triple", "🎭", 2, "secret", "triple", 1, 1, ("Úsh pán bir kúnde", "Triple threat", "Uch fan bir kunda", "Три предмета за день")),
 B("level10", "🎖", 3, "secret", "level", 10, 1, ("10-dáreje", "Level 10", "10-daraja", "10-й уровень")),
]
# how to earn, by metric; {n} = target (hours for "h")
BADGE_HOW = {
 "n": ("{n} pomodoro", "Finish {n} pomodoros", "{n} ta pomodoro", "Завершить {n} помидоров"),
 "h": ("Jámi {n} saat", "{n} hours in total", "Jami {n} soat", "Всего {n} ч"),
 "day": ("Bir kúnde {n} pomodoro", "{n} pomodoros in one day", "Bir kunda {n} pomodoro", "{n} помидоров за день"),
 "bs": ("{n} kún úzliksiz", "Study {n} days in a row", "{n} kun uzluksiz", "{n} дней подряд"),
 "goalDays": ("Kúnlik maqset {n} ret", "Reach your daily goal {n}×", "Kunlik maqsad {n} marta", "Цель дня {n} раз"),
 "goalRun": ("{n} kún qatarınan maqset", "Daily goal {n} days in a row", "{n} kun ketma-ket maqsad", "Цель дня {n} дней подряд"),
 "tasks": ("{n} wazıypa orınlandı", "{n} tasks marked done", "{n} ta vazifa bajarildi", "{n} заданий выполнено"),
 "laser": ("Alańlamay {n} wazıypa", "{n} tasks with no distractions", "Chalg‘imasdan {n} vazifa", "{n} заданий без отвлечений"),
 "early": ("8:00 ge sheyin {n} pomodoro", "{n} pomodoros before 8:00", "8:00 gacha {n} pomodoro", "{n} помидоров до 8:00"),
 "weekend": ("Dem alıs kúnleri {n} pomodoro", "{n} pomodoros at weekends", "Dam olish kunlari {n} pomodoro", "{n} помидоров в выходные"),
 "plan": ("Háptelik rejeni orınlaw", "Finish a weekly plan", "Haftalik rejani bajarish", "Выполнить план недели"),
 "subj7": ("Bir háptede {n} pán", "{n} subjects in one week", "Bir haftada {n} fan", "{n} предметов за неделю"),
 "subjAll": ("{n} túrli pán", "{n} different subjects", "{n} xil fan", "{n} разных предметов"),
 "exam": ("Imtixanlarǵa {n} pomodoro", "{n} pomodoros on exams", "Imtihonlarga {n} pomodoro", "{n} помидоров на экзамены"),
 "sat": ("SAT ǵa {n} pomodoro", "{n} SAT pomodoros", "SAT ga {n} pomodoro", "{n} помидоров SAT"),
 "ielts": ("IELTS qa {n} pomodoro", "{n} IELTS pomodoros", "IELTS ga {n} pomodoro", "{n} помидоров IELTS"),
 "dtm": ("DTM / milliy sertifikatqa {n} pomodoro", "{n} DTM / National certificate pomodoros", "DTM / milliy sertifikatga {n} pomodoro", "{n} помидоров DTM / нацсертификат"),
 "olymp": ("Olimpiadaǵa {n} pomodoro", "{n} olympiad pomodoros", "Olimpiadaga {n} pomodoro", "{n} помидоров к олимпиаде"),
 "read": ("Kitap oqıwǵa {n} pomodoro", "{n} reading pomodoros", "Kitob o‘qishga {n} pomodoro", "{n} помидоров чтения"),
 "code": ("Programmalastırıwǵa {n} pomodoro", "{n} coding pomodoros", "Dasturlashga {n} pomodoro", "{n} помидоров программирования"),
 "room": ("Bólmede {n} pomodoro", "{n} pomodoros in study rooms", "Xonada {n} pomodoro", "{n} помидоров в комнатах"),
 "host": ("Bólme ashıp birge oqıw", "Host a room pomodoro", "Xona ochib birga o‘qish", "Провести помидор в своей комнате"),
 "board": ("Reytingke qosılıw", "Join the leaderboard", "Reytingga qo‘shilish", "Вступить в рейтинг"),
 "share": ("Esabattı yamasa kartanı bólisiw", "Share your report or study card", "Hisobot yoki kartani ulashish", "Поделиться отчётом или карточкой"),
 "examset": ("Imtixan sánesin qoyıw", "Set an exam countdown", "Imtihon sanasini qo‘yish", "Задать дату экзамена"),
 "sync": ("Akkauntqa saqlaw", "Save to your account", "Akkauntga saqlash", "Сохранить в аккаунт"),
 "app": ("Taymerdi qosımsha etip ornatıw", "Install the timer as an app", "Taymerni ilova qilib o‘rnatish", "Установить как приложение"),
 "fm": ("Dıqqat rejiminde pomodoro", "A pomodoro in focus mode", "Diqqat rejimida pomodoro", "Помидор в режиме фокуса"),
 "comeback": ("Jasırın", "Secret", "Yashirin", "Секрет"), "praised": ("Jasırın", "Secret", "Yashirin", "Секрет"), "champ": ("Jasırın", "Secret", "Yashirin", "Секрет"),
 "deep": ("Jasırın", "Secret", "Yashirin", "Секрет"), "triple": ("Jasırın", "Secret", "Yashirin", "Секрет"), "level": ("Jasırın", "Secret", "Yashirin", "Секрет"),
}
# what a secret badge says once earned
BADGE_SECRET_HOW = {
 "comeback": ("3+ kún úziliske keyin qayttıńız", "Came back after a 3+ day break", "3+ kunlik tanaffusdan keyin qaytdingiz", "Вернулись после перерыва 3+ дня"),
 "praised": ("Muǵallimnen maqtaw aldıńız", "Got praise from a teacher", "O‘qituvchidan maqtov oldingiz", "Получили похвалу учителя"),
 "champ": ("Klassıńız hápteniń klassı boldı", "Your class won Class of the week", "Sinfingiz haftaning sinfi bo‘ldi", "Ваш класс стал классом недели"),
 "deep": ("50+ minutlıq bir sessiya", "One focus session of 50+ minutes", "50+ daqiqalik bitta sessiya", "Одна сессия 50+ минут"),
 "triple": ("Bir kúnde 3 túrli pán", "3 different subjects in one day", "Bir kunda 3 xil fan", "3 разных предмета за день"),
 "level": ("10-dárejege jettińiz", "Reached level 10", "10-darajaga yetdingiz", "Достигли 10-го уровня"),
}
BADGE_CATS = [("all", ("Barlıǵı", "All", "Hammasi", "Все")), ("got", ("Alınǵan", "Earned", "Olingan", "Получено")), ("next", ("Jaqın", "Almost there", "Yaqin", "Почти")),
              ("time", ("⏱ Waqıt", "⏱ Time", "⏱ Vaqt", "⏱ Время")), ("streak", ("🔥 Seriya", "🔥 Streaks", "🔥 Seriya", "🔥 Серии")), ("focus", ("🎯 Dıqqat", "🎯 Focus", "🎯 Diqqat", "🎯 Фокус")),
              ("subj", ("📚 Pánler", "📚 Subjects", "📚 Fanlar", "📚 Предметы")), ("team", ("👥 Birge", "👥 Together", "👥 Birga", "👥 Вместе")), ("explore", ("🧭 Izertlew", "🧭 Explorer", "🧭 Kashfiyot", "🧭 Исследователь")),
              ("secret", ("❓ Jasırın", "❓ Secret", "❓ Yashirin", "❓ Секретные"))]
TIER_PTS = {1: 20, 2: 50, 3: 120, 4: 300}
# levels: XP = minutes studied + badge points (TIER_PTS); level L needs 40·L·(L−1) XP; a new rank every 5 levels
RANKS = [(1, "🌱", ("Tuqım", "Seed", "Urug‘", "Семя")), (5, "🌿", ("Nihal", "Sprout", "Nihol", "Росток")), (10, "🪴", ("Kóshet", "Sapling", "Ko‘chat", "Саженец")),
         (15, "🌳", ("Terek", "Tree", "Daraxt", "Дерево")), (20, "🎓", ("Alım", "Scholar", "Olim", "Учёный")), (25, "🧠", ("Sheber", "Master", "Usta", "Мастер")),
         (30, "👑", ("Legenda", "Legend", "Afsona", "Легенда"))]

PRESETS = [(25, 5, 15), (45, 10, 20), (50, 10, 30), (15, 3, 10)]  # focus, short break, long break (after 4)
GOALS = [2, 4, 6, 8, 10]
# exam and other subjects beside the timetable ones; keys are fixed text so saved stats never move to another subject
EXTRA_SUBJ = [
 ("x-sat-m", "exam", "#1e40af", ("SAT Math", "SAT Math", "SAT Math", "SAT Math")),
 ("x-sat-rw", "exam", "#2563eb", ("SAT Reading & Writing", "SAT Reading & Writing", "SAT Reading & Writing", "SAT Reading & Writing")),
 ("x-ielts", "exam", "#b91c1c", ("IELTS", "IELTS", "IELTS", "IELTS")),
 ("x-toefl", "exam", "#9f1239", ("TOEFL", "TOEFL", "TOEFL", "TOEFL")),
 ("x-cefr", "exam", "#7e22ce", ("CEFR (Multilevel)", "CEFR (Multilevel)", "CEFR (Multilevel)", "CEFR (Multilevel)")),
 ("x-natcert", "exam", "#0f766e", ("Milliy sertifikat", "National certificate", "Milliy sertifikat", "Национальный сертификат")),
 ("x-dtm", "exam", "#c2410c", ("DTM testi", "DTM (university entrance test)", "DTM testi", "Тест DTM (поступление)")),
 ("x-olymp", "exam", "#a16207", ("Olimpiadaǵa tayarlıq", "Olympiad preparation", "Olimpiadaga tayyorgarlik", "Подготовка к олимпиаде")),
 ("x-essay", "exam", "#be123c", ("Esse / universitetke hújjetler", "Essays & university applications", "Esse / universitetga hujjatlar", "Эссе и документы в вуз")),
 ("x-home", "other", "#475569", ("Úy jumısı", "Homework", "Uy vazifasi", "Домашнее задание")),
 ("x-read", "other", "#65a30d", ("Kitap oqıw", "Reading books", "Kitob o‘qish", "Чтение книг")),
 ("x-code", "other", "#0891b2", ("Programmalastırıw", "Coding", "Dasturlash", "Программирование")),
]
SUBJ_GROUPS = {"exam": ("🎯 Imtixanlar hám sertifikatlar", "🎯 Exams & certificates", "🎯 Imtihonlar va sertifikatlar", "🎯 Экзамены и сертификаты"),
               "school": ("📚 Mektep pánleri", "📚 School subjects", "📚 Maktab fanlari", "📚 Школьные предметы"),
               "other": ("✨ Basqa", "✨ Other", "✨ Boshqa", "✨ Другое")}
SCHOOL = ("Kegeyli rayonı qánigelestirilgen mektebi", "Kegeyli District Specialized School", "Kegeyli tumani ixtisoslashtirilgan maktabi", "Кегейлийская районная специализированная школа")
# poster and report are also printed from a new window, so their styles live in <style> blocks the page copies
POSTER_CSS = (".stposter{font-family:Inter,Arial,sans-serif;text-align:center;color:#0f172a;background:linear-gradient(160deg,#fff7ed,#fff 40%,#ecfeff);border:3px solid #0b5f78;border-radius:22px;padding:22px;max-width:360px;margin:10px auto;box-sizing:border-box}"
  ".stposter.big{max-width:none;width:210mm;height:297mm;border:0;border-radius:0;padding:24mm 18mm;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:9mm}"
  ".stpoh{font:800 22px Inter Tight,Inter,Arial,sans-serif;color:#0b5f78;line-height:1.2}.big .stpoh{font-size:46px}"
  ".stpoq{width:62%;margin:14px auto}.big .stpoq{width:120mm;margin:0}.stpoq svg{width:100%;height:auto;display:block}"
  ".stpos{font-weight:800;font-size:16px;color:#b91c1c}.big .stpos{font-size:30px}"
  ".stpocode{display:inline-flex;flex-direction:column;background:#0b5f78;color:#fff;border-radius:14px;padding:6px 16px;margin:8px 0}.stpocode small{font-size:10px;letter-spacing:.1em;text-transform:uppercase}.stpocode b{font:800 24px Inter Tight,Inter,Arial,sans-serif;letter-spacing:.15em}.big .stpocode b{font-size:44px}"
  ".stpost{font-size:12px;color:#475569;margin-top:8px}.big .stpost{font-size:22px}.stpou{font-size:11px;color:#64748b;margin-top:4px}.big .stpou{font-size:18px}")
REPORT_CSS = (".strph{text-align:center;border-bottom:2px solid #0b5f78;padding-bottom:8px;margin-bottom:14px}.strph h1{margin:6px 0;font-size:22px;color:#0b5f78}.strph p{margin:0;color:#475569}"
  ".strpt{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:10px 0}.strpt div{border:1px solid #cbd5e1;border-radius:10px;padding:8px;display:flex;flex-direction:column}.strpt b{font-size:18px;color:#0b5f78}.strpt span{font-size:11px;color:#475569}"
  ".strpr h4{margin:16px 0 6px}.strpr table{width:100%;border-collapse:collapse;font-size:12px}.strpr th,.strpr td{border-bottom:1px solid #e2e8f0;padding:5px 6px;text-align:left}.strpr th{color:#475569;font-size:11px}"
  ".strpr td.bar{width:30%}.strpr td.bar i{display:block;height:8px;border-radius:4px;background:#0b5f78}"
  ".strpd{display:flex;align-items:flex-end;gap:2px;height:90px;border-bottom:1px solid #cbd5e1}.strpd i{flex:1;background:#ea580c;border-radius:2px 2px 0 0;min-width:2px}.strpdl{display:flex;justify-content:space-between;font-size:10px;color:#64748b}"
  ".strpn{font-size:11px;color:#64748b;margin-top:14px}.strps{margin-top:28px}")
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
  /* write HTML only when it changed: the timer redraws 4 times a second, and replacing a button mid-press loses the click */
  function put(e,h){if(e._h!==h){e._h=h;e.innerHTML=h}}
  function csv1(v){v=String(v==null?'':v);if(/^[=+\-@\t\r]/.test(v))v="'"+v;return '"'+v.replace(/"/g,'""')+'"'}
  function rnd(n){var a='abcdefghijkmnpqrstuvwxyz23456789',s='';for(var i=0;i<n;i++)s+=a[Math.floor(Math.random()*a.length)];return s}
  function sum(o){var n=0;for(var k in o)if(k!=='n')n+=o[k];return n}
  function toast(t){var e=$('sttoast');e.textContent=t;e.classList.add('on');clearTimeout(toast.t);toast.t=setTimeout(function(){e.classList.remove('on')},3600)}

  /* ---------- saved state (only on this phone) ---------- */
  var KEY='studyTimer',st={log:{},cfg:{f:25,b:5,l:15,s:'',goal:4,snd:'',vol:.35,bell:'b',ntf:false},run:null,cyc:0,me:{on:false,n:'',c:''},hist:[],notes:[],task:'',ach:{},exam:{n:'',d:''},hk:{},room:'',dev:''};
  try{var raw=localStorage.getItem(KEY);if(raw){var o=JSON.parse(raw);if(o&&typeof o==='object'){var c0=st.cfg;st=Object.assign(st,o);st.cfg=Object.assign(c0,o.cfg||{})}}}catch(e){}
  ['hist','notes'].forEach(function(k){if(!Array.isArray(st[k]))st[k]=[]});
  ['me','exam','hk','ach'].forEach(function(k){if(!st[k]||typeof st[k]!=='object')st[k]={}});
  if(typeof st.cyc!=='number')st.cyc=0;if(!Array.isArray(st.rooms))st.rooms=[];if(!st.dev)st.dev=rnd(24);
  function save(){try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}if(typeof dirty==='function')dirty()}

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
  var wl=null,wlw=false,wlp=false;
  function wake(on){wlw=!!on;try{if(on&&navigator.wakeLock){if(!wl&&!wlp){wlp=true;navigator.wakeLock.request('screen').then(function(l){wlp=false;if(!wlw){l.release();return}wl=l;l.addEventListener('release',function(){wl=null})}).catch(function(){wlp=false})}}else if(!on&&wl){wl.release();wl=null}}catch(e){}}

  /* ---------- rings ---------- */
  var C=2*Math.PI*90;['string','string2'].forEach(function(id){var r=$(id);if(r)r.style.strokeDasharray=C});
  function ring(id,left,dur){$(id).style.strokeDashoffset=C*(1-(dur?Math.max(0,Math.min(1,left/dur)):1))}

  /* ---------- solo timer ---------- */
  var sel=$('stsubj');var SK={};S.forEach(function(s){SK[s.k]=s});
  sel.innerHTML='<option value="">'+esc(X.gen)+'</option>'+D.sg.map(function(g){var a=S.filter(function(s){return s.g===g[0]});return a.length?'<optgroup label="'+esc(g[1])+'">'+a.map(function(s){return '<option value="'+esc(s.k)+'">'+esc(s.n)+'</option>'}).join('')+'</optgroup>':''}).join('');
  if(st.cfg.s&&!SK[st.cfg.s])st.cfg.s='';sel.value=st.cfg.s;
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
  function addLog(min,subj,at){if(min<=0)return;var k=dk(at?new Date(at):null),d=st.log[k]||(st.log[k]={}),key=subj==null||subj===''?'g':subj;d[key]=(d[key]||0)+min;d.n=(d.n||0)+1;save()}
  function addHist(h){st.hist.push(h);if(st.hist.length>400)st.hist=st.hist.slice(-400);save()}
  function begin(mode){var dur=(mode==='focus'?st.cfg.f:mode==='long'?st.cfg.l:st.cfg.b)*60000,r={m:mode,end:Date.now()+dur,dur:dur,p:null,s:st.cfg.s,k:mode==='focus'?(st.task||'').trim():'',dn:0};
    st.run=r;save();ac();
    if(mode==='focus'&&st.me.on&&(st.me.n||'').length>=2&&st.me.c){rpc('study_start',{p_min:st.cfg.f}).then(function(t){if(st.run===r){r.tk=t;save()}}).catch(function(){})}}
  function send(t,mn){var m=$('slmsg');rpc('study_add',{p_token:t,p_name:st.me.n,p_cls:st.me.c,p_lang:D.lang}).then(function(n){m.textContent='📊 '+X.added.replace('{m}',mn).replace('{n}',n);board()}).catch(function(e){m.textContent=e&&e.message==='cap'?X.cap:X.nosave})}
  function finish(){var r=st.run;if(!r)return;
    if(r.m==='focus'){var mn=Math.round(r.dur/60000);if(typeof FM!=='undefined'&&FM&&!FM.hidden)ach('fm');var et=Math.min(Date.now(),r.end||Date.now());/* the day it really ended, also when the page woke up after midnight */addLog(mn,r.s,et);addHist({t:et,m:mn,s:r.s,k:r.k,dn:r.dn||0,d:null});if(r.tk)send(r.tk,mn);
      st.run=null;st.cyc=(st.cyc||0)+1;var lg=st.cyc>=4;$('stmsg').textContent=lg?X.doneL:X.doneF;notify(lg?X.doneL:X.doneF);begin(lg?'long':'break');if(r.k)askDone()}
    else{if(r.m==='long')st.cyc=0;st.run=null;$('stmsg').textContent=X.doneB;notify(X.doneB)}
    save();stats();draw()}
  function askDone(){var h=st.hist[st.hist.length-1];$('stcheckt').textContent=h.k;$('stcheck').hidden=false}
  $('stcheck').onclick=function(e){var b=e.target.closest('button[data-d]');if(!b)return;var h=st.hist[st.hist.length-1];if(h){h.d=b.dataset.d;if(h.d==='y'&&st.task.trim()===h.k){st.task='';tk.value=''}}$('stcheck').hidden=true;save();stats()};
  var OTH=false;/* the running timer belongs to another open tab: no second background sound here */
  $('stgo').onclick=function(){OTH=false;var r=st.run;$('stmsg').textContent='';if(!r){begin('focus')}else if(r.p!=null){r.end=Date.now()+r.p;r.p=null;save()}else{r.p=Math.max(0,r.end-Date.now());save()}draw()};
  $('streset').onclick=function(){if(st.run&&st.run.m==='long')st.cyc=0;st.run=null;save();$('stmsg').textContent='';$('slmsg').textContent='';draw()};
  $('stskip').onclick=function(){if(st.run&&st.run.m==='long')st.cyc=0;st.run=null;save();$('stmsg').textContent='';draw()};
  /* distractions */
  $('stdisb').onclick=function(){var f=$('stdisf');f.hidden=!f.hidden;if(!f.hidden)$('stdisi').focus()};
  $('stdisf').onsubmit=function(e){e.preventDefault();var v=$('stdisi').value.trim();if(!v)return;st.notes.push({t:Date.now(),x:v.slice(0,200)});if(st.notes.length>50)st.notes.shift();if(st.run)st.run.dn=(st.run.dn||0)+1;$('stdisi').value='';$('stdisf').hidden=true;save();toast(X.distr_ok);notes()};
  function notes(){var r=st.run,show=st.notes.length&&!(r&&r.m==='focus'&&r.p==null);$('stnotes').hidden=!show;
    put($('stnotesl'),st.notes.map(function(n,i){return '<li><span>'+esc(n.x)+'</span><button type="button" data-i="'+i+'" aria-label="✓ '+esc(n.x)+'">✓</button></li>'}).join(''))}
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
    put($('stcyc'),'<span>'+[0,1,2,3].map(function(k){return '<i class="'+(k<cy||mode==='long'?'on':k<cn?'now':'')+'"></i>'}).join('')+'</span><small>'+esc(X.cycle.replace('{n}',mode==='long'?4:Math.max(1,cn)))+'</small>');
    $('stcard').className='card stmain '+(mode!=='focus'?'isbreak':'')+(r&&r.p==null?' running':'')+(r&&r.m==='focus'?' infocus':'');
    $('stgo').textContent=!r?X.start:r.p!=null?X.resume:X.pause;
    $('streset').hidden=!r;$('stskip').hidden=!(r&&r.m!=='focus');
    $('stdis').hidden=!(r&&r.m==='focus');
    sel.disabled=!!r;tk.disabled=!!(r&&r.m==='focus');pb.classList.toggle('lock',!!r);
    if(tab==='solo')document.title=r&&r.p==null?fmt(left)+' · '+lbl:D.title;
    notes();sync()}
  function sync(){var r=st.run,solo=tab==='solo'&&!OTH&&r&&r.m==='focus'&&r.p==null,room=tab==='room'&&R&&R.mode==='focus'&&!R.paused;ambient(solo||room);wake(st.cfg.w&&(solo||room))}

  /* ---------- statistics, goal, today list ---------- */
  var gb=$('stgoalb');gb.innerHTML=D.g.map(function(n){return '<button type="button" data-n="'+n+'">'+n+'</button>'}).join('');
  gb.onclick=function(e){var b=e.target.closest('button');if(!b)return;st.cfg.goal=+b.dataset.n;st.goalSet=1;save();stats()};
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
    function sname(k){return k==='g'||k===''||k==null?{n:X.gen,c:'#64748b'}:SK[k]||{n:X.gen,c:'#64748b'}}
    $('stsubjs').innerHTML=any?keys.map(function(k){var s=sname(k);return '<li style="--sc:'+s.c+'"><span>'+esc(s.n)+'</span><div class="stbarh"><i style="width:'+Math.round(per[k]/tot*100)+'%"></i></div><b>'+per[k]+' '+X.min+'</b></li>'}).join(''):'<li class="none">'+esc(X.none)+'</li>';
    /* today's pomodoros */
    var t0=new Date();t0.setHours(0,0,0,0);var th=st.hist.filter(function(h){return h.t>=t0.getTime()});
    $('sttoday').innerHTML=th.length?th.map(function(h){var s=sname(h.s),tm=new Date(h.t);return '<li style="--sc:'+s.c+'"><time>'+('0'+tm.getHours()).slice(-2)+':'+('0'+tm.getMinutes()).slice(-2)+'</time><div><b>'+esc(h.k||s.n)+'</b><small>'+esc(s.n)+' · '+h.m+' '+X.min+(h.room?' · 👥':'')+'</small></div><span class="std'+(h.d||'')+'">'+(h.d==='y'?'✅':h.d==='p'?'◐':h.d==='n'?'✕':'🍅')+'</span></li>'}).reverse().join(''):'<li class="none">'+esc(X.todo_none)+'</li>';
    badges();report(days,keys,per,sk,goal);exam();if(typeof plan==='function'){plan();if(PANE==='progress')heat()}}
  $('stclear').onclick=function(){if(confirm(X.sure)){st.log={};st.hist=[];st.bdg={};st.ach={};st.lvl=0;save();stats()}};

  /* ---------- badges ---------- */
  /* ---------- badges, levels and the study card ---------- */
  var EXAMK={};S.forEach(function(s){if(s.g==='exam')EXAMK[s.k]=1});
  function ach(k){st.ach=st.ach||{};if(!st.ach[k]){st.ach[k]=1;save();if(typeof badges==='function')setTimeout(badges,50)}}
  function dayKeyOf(t){return dk(new Date(t))}
  function metrics(){var M={n:0,h:0,day:0,goalDays:0,goalRun:0,tasks:0,laser:0,early:0,weekend:0,exam:0,sat:0,ielts:0,dtm:0,olymp:0,read:0,code:0,room:0,deep:0,triple:0,comeback:0,subj7:0,subjAll:0},goal=st.cfg.goal||4,a=st.ach||{};
    var days=Object.keys(st.log).filter(function(k){return /^\d{4}-\d\d-\d\d$/.test(k)&&sum(st.log[k])>0}).sort(),run=0,prev=null;
    days.forEach(function(k){var l=st.log[k],n=l.n||0,d=new Date(k+'T12:00:00');M.h+=sum(l);M.n+=n;if(n>M.day)M.day=n;
      if(prev){var gap=Math.round((d-prev)/864e5);if(gap>=4)M.comeback=1}
      if(goal>=2&&n>=goal){M.goalDays++;run=prev&&Math.round((d-prev)/864e5)===1&&run>0?run+1:1;if(run>M.goalRun)M.goalRun=run}else run=0;prev=d});
    M.bs=bestStreak();var all={},wk={},per={},w7=Date.now()-7*864e5;
    st.hist.forEach(function(h){var s=h.s==null?'':String(h.s),dt=new Date(h.t);
      if(h.d==='y'){M.tasks++;if(!h.dn)M.laser++}if(dt.getHours()<8)M.early++;if(dt.getDay()===0||dt.getDay()===6)M.weekend++;
      if(EXAMK[s])M.exam++;if(s==='x-sat-m'||s==='x-sat-rw')M.sat++;if(s==='x-ielts')M.ielts++;if(s==='x-dtm'||s==='x-natcert')M.dtm++;if(s==='x-olymp')M.olymp++;if(s==='x-read')M.read++;if(s==='x-code')M.code++;
      if(h.room)M.room++;if(h.m>=50)M.deep=1;
      if(s!==''){all[s]=1;if(h.t>=w7)wk[s]=1;var dd=dayKeyOf(h.t);(per[dd]=per[dd]||{})[s]=1}});
    M.subjAll=Object.keys(all).length;M.subj7=Object.keys(wk).length;for(var k in per)if(Object.keys(per[k]).length>=3)M.triple=1;
    ['plan','host','share','praised','champ','fm','sync','app'].forEach(function(k){M[k]=a[k]?1:0});
    M.board=st.me&&st.me.on?1:0;M.examset=st.exam&&st.exam.d?1:0;return M}
  function lvlOf(xp){return Math.max(1,Math.floor((40+Math.sqrt(1600+160*xp))/80))}
  function lvlXp(L){return 40*L*(L-1)}
  function rankOf(L){var r=D.rk[0];D.rk.forEach(function(x){if(L>=x[0])r=x});return r}
  var BF='all',LAST=null;
  function badges(){var M=metrics(),first=!st.bdg;if(first)st.bdg={};var neu=[],got=0,pts=0;
    function has(b){return (M[b.m]||0)>=b.n}
    BD.forEach(function(b){if(b.m!=='level'&&has(b)){if(!st.bdg[b.id]){st.bdg[b.id]=Date.now();if(!first)neu.push(b)}}if(st.bdg[b.id]&&b.m!=='level')pts+=D.tp[b.t]});
    var xp=M.h+pts,L=lvlOf(xp);M.level=L;
    BD.forEach(function(b){if(b.m==='level'&&has(b)&&!st.bdg[b.id]){st.bdg[b.id]=Date.now();if(!first)neu.push(b)}if(st.bdg[b.id])got++});
    var up=st.lvl&&L>st.lvl&&!first;st.lvl=L;if(neu.length||first||up)save();
    if(neu.length>3){toast(X.badge_many.replace('{n}',neu.length)+' '+neu.slice(0,6).map(function(b){return b.e}).join(''));bell('c');confetti(120)}
    else neu.forEach(function(b,i){setTimeout(function(){toast(X.badge_new.replace('{b}',b.e+' '+b.nm));bell('c');confetti(40)},i*3800)});
    if(up)setTimeout(function(){levelUp(L)},neu.length?1200:0);
    LAST={M:M,xp:xp,L:L,got:got};drawLevel();
    $('stbadgep').textContent=X.badges_p.replace('{a}',got).replace('{b}',BD.length);
    $('stbf').innerHTML=D.bc.map(function(c){return '<button type="button" data-f="'+c[0]+'" class="'+(c[0]===BF?'on':'')+'">'+esc(c[1])+'</button>'}).join('');
    function prog(b){var v=Math.min(M[b.m]||0,b.n);return b.m==='h'?[Math.floor(v/60),b.n/60]:[v,b.n]}
    var list=BD.filter(function(b){var e=!!st.bdg[b.id],p=prog(b);return BF==='all'||(BF==='got'?e:BF==='next'?(!e&&!b.s&&p[0]/p[1]>=.5):b.c===BF)});
    if(BF==='next')list.sort(function(x,y){var a=prog(x),b=prog(y);return b[0]/b[1]-a[0]/a[1]});
    $('stbadgel').innerHTML=list.length?list.map(function(b){var e=!!st.bdg[b.id],p=prog(b),hid=b.s&&!e,pc=Math.round(100*p[0]/p[1]);
      return '<li class="t'+b.t+(e?' on':'')+(hid?' sec':'')+'" title="'+esc(hid?X.bd_secret:(b.s?b.sd:b.d))+'"><span class="stbe">'+(hid?'❓':b.e)+'</span><b>'+esc(hid?'???':b.nm)+'</b><small>'+esc(hid?X.bd_secret:(b.s?b.sd:b.d))+'</small>'
        +(e?'<em class="stbok">'+esc(X.tiers[b.t-1])+' · +'+D.tp[b.t]+' XP</em>':hid?'':'<div class="stbp"><i style="width:'+pc+'%"></i></div><em>'+p[0]+' / '+p[1]+'</em>')+'</li>'}).join(''):'<li class="none">'+esc(X.bd_none)+'</li>';
    /* next badge hint in the goal card */
    var nx=null,best=-1;BD.forEach(function(b){if(st.bdg[b.id]||b.s)return;var p=prog(b),r=p[0]/p[1];if(r<1&&r>best){best=r;nx=b}});
    $('stnext').innerHTML=nx?'<span>'+esc(X.bd_next)+'</span> <b>'+nx.e+' '+esc(nx.nm)+'</b> <small>'+prog(nx)[0]+' / '+prog(nx)[1]+'</small>':''}
  $('stbf').onclick=function(e){var b=e.target.closest('button[data-f]');if(!b)return;BF=b.dataset.f;badges()};
  function drawLevel(){if(!LAST)return;var L=LAST.L,r=rankOf(L),a=lvlXp(L),b=lvlXp(L+1),nr=null;D.rk.forEach(function(x){if(!nr&&x[0]>L)nr=x});
    $('stlvl').innerHTML='<div class="stlvr"><span class="stlve">'+r[1]+'</span><div><small>'+esc(X.lv_level)+' '+L+'</small><b>'+esc(r[2])+'</b></div><button type="button" class="btn s" id="stcardb">🖼 '+esc(X.cd_btn)+'</button></div>'
      +'<div class="stlvb"><i style="width:'+Math.round(100*(LAST.xp-a)/(b-a))+'%"></i></div><p class="stlvx"><span>'+(LAST.xp-a)+' / '+(b-a)+' XP</span>'+(nr?'<span>'+esc(X.lv_next.replace('{r}',nr[1]+' '+nr[2]).replace('{n}',nr[0]))+'</span>':'')+'</p>';
    $('stcardb').onclick=cardOpen}
  function levelUp(L){var r=rankOf(L),o=$('stlu'),newRank=r[0]===L;$('stlue').textContent=r[1];$('stlut').textContent=X.lv_up.replace('{n}',L);
    $('stlur').textContent=newRank?X.lv_rank.replace('{r}',r[2]):r[2];o.hidden=false;o.classList.toggle('rank',newRank);confetti(newRank?220:140);bell('c');$('stluok').focus()}
  $('stluok').onclick=function(){$('stlu').hidden=true};
  /* confetti on a canvas over the page (skipped when the phone asks for less motion) */
  function confetti(n){try{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return}catch(e){}
    var c=document.createElement('canvas'),x=c.getContext('2d'),W=c.width=innerWidth,H=c.height=innerHeight,cols=['#ef4444','#f59e0b','#22c55e','#0ea5e9','#a855f7','#f43f5e','#fde047'],P=[];
    c.className='stconf';document.body.appendChild(c);
    for(var i=0;i<n;i++)P.push({x:W/2+(Math.random()-.5)*W*.3,y:H*.35,vx:(Math.random()-.5)*14,vy:-Math.random()*16-4,r:Math.random()*6+4,c:cols[i%cols.length],a:Math.random()*6,s:(Math.random()-.5)*.3,t:Math.random()<.3});
    var t0=performance.now();(function f(t){var k=(t-t0)/2600;x.clearRect(0,0,W,H);P.forEach(function(p){p.vy+=.45;p.vx*=.99;p.x+=p.vx;p.y+=p.vy;p.a+=p.s;x.save();x.translate(p.x,p.y);x.rotate(p.a);x.globalAlpha=Math.max(0,1-k);x.fillStyle=p.c;
      if(p.t){x.beginPath();x.arc(0,0,p.r/2,0,7);x.fill()}else x.fillRect(-p.r/2,-p.r/4,p.r,p.r/2);x.restore()});if(k<1)requestAnimationFrame(f);else c.remove()})(t0)}
  /* the study card: a picture to share on Telegram */
  function cardDraw(){var cv=document.createElement('canvas');cv.width=1080;cv.height=1350;var g=cv.getContext('2d'),M=LAST.M,L=LAST.L,r=rankOf(L),EF='"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';
    var bg=g.createLinearGradient(0,0,1080,1350);bg.addColorStop(0,'#0b5f78');bg.addColorStop(.55,'#164e63');bg.addColorStop(1,'#7c2d12');g.fillStyle=bg;g.fillRect(0,0,1080,1350);
    g.globalAlpha=.08;g.fillStyle='#fff';for(var i=0;i<9;i++){g.beginPath();g.arc(120*i+40,(i%2?120:60)+i*140,60+i*12,0,7);g.fill()}g.globalAlpha=1;
    g.textAlign='center';g.fillStyle='rgba(255,255,255,.85)';g.font='600 34px Inter,Arial,sans-serif';g.fillText('🍅 '+D.title+' · '+D.school,540,90,1000);
    var nm=(st.me&&st.me.n)||(who()&&who().name)||'';g.fillStyle='#fff';g.font='800 64px Inter,Arial,sans-serif';g.fillText(nm||'—',540,190,980);
    if(st.me&&st.me.c&&st.me.c!=='guest'){g.font='600 38px Inter,Arial,sans-serif';g.fillStyle='#fde68a';g.fillText(st.me.c,540,245)}
    g.font='200px '+EF;g.fillText(r[1],540,500);
    g.fillStyle='#fde68a';g.font='800 72px Inter,Arial,sans-serif';g.fillText(X.lv_level+' '+L,540,610);g.fillStyle='#fff';g.font='700 44px Inter,Arial,sans-serif';g.fillText(r[2],540,670);
    var a=lvlXp(L),b=lvlXp(L+1),pw=Math.round(640*(LAST.xp-a)/(b-a));g.fillStyle='rgba(255,255,255,.2)';rr(g,220,705,640,22,11);g.fill();g.fillStyle='#fbbf24';rr(g,220,705,Math.max(22,pw),22,11);g.fill();
    var tiles=[[fh(M.h),X.cd_time],[M.n,X.cd_pomo],[M.bs,X.cd_streak],[LAST.got,X.cd_badges]];
    tiles.forEach(function(t,i){var x=60+i*245;g.fillStyle='rgba(255,255,255,.12)';rr(g,x,780,225,170,26);g.fill();g.fillStyle='#fde68a';g.font='800 46px Inter,Arial,sans-serif';g.fillText(String(t[0]),x+112,860,205);g.fillStyle='#fff';g.font='600 26px Inter,Arial,sans-serif';g.fillText(t[1],x+112,910,205)});
    var top=BD.filter(function(x){return st.bdg[x.id]}).sort(function(x,y){return y.t-x.t||st.bdg[y.id]-st.bdg[x.id]}).slice(0,8);
    top.forEach(function(x,i){var cx=540+(i-(top.length-1)/2)*118;g.fillStyle=['','#b45309','#94a3b8','#f59e0b','#38bdf8'][x.t];g.beginPath();g.arc(cx,1060,52,0,7);g.fill();g.fillStyle='rgba(15,23,42,.35)';g.beginPath();g.arc(cx,1060,44,0,7);g.fill();g.font='52px '+EF;g.fillStyle='#fff';g.fillText(x.e,cx,1079)});
    if(!top.length){g.font='600 30px Inter,Arial,sans-serif';g.fillStyle='rgba(255,255,255,.8)';g.fillText(X.bd_next+' '+X.cd_first,540,1070)}
    g.fillStyle='rgba(255,255,255,.9)';g.font='700 34px Inter,Arial,sans-serif';g.fillText(X.cd_cta,540,1215,980);g.fillStyle='#fde68a';g.font='800 40px Inter,Arial,sans-serif';g.fillText('kegeyliqm.uz/study',540,1275);
    return cv}
  function rr(g,x,y,w,h,r){g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath()}
  var CARD=null;
  function cardOpen(){if(!LAST)badges();var cv=cardDraw();CARD=cv;$('stcdimg').src=cv.toDataURL('image/png');var d=$('stcd');if(d.showModal)d.showModal();else d.setAttribute('open','')}
  $('stcdx').onclick=function(){$('stcd').close?$('stcd').close():$('stcd').removeAttribute('open')};
  $('stcdl').onclick=function(){var a=document.createElement('a');a.href=CARD.toDataURL('image/png');a.download='study-card-'+dk()+'.png';document.body.appendChild(a);a.click();a.remove();ach('share')};
  $('stcds').onclick=function(){CARD.toBlob(function(bl){var f=new File([bl],'study-card.png',{type:'image/png'}),tx=X.cd_cta+' 🍅 kegeyliqm.uz/study/';
    if(navigator.canShare&&navigator.canShare({files:[f]}))navigator.share({files:[f],text:tx}).then(function(){ach('share')}).catch(function(){});
    else{$('stcdl').click();open('https://t.me/share/url?url='+encodeURIComponent('https://kegeyliqm.uz/study/')+'&text='+encodeURIComponent(tx),'_blank')}},'image/png')};

  /* ---------- weekly report ---------- */
  var repTxt='';
  function report(days,keys,per,sk,goal){var tot=0,n=0,act=0,gm=0,wk=Date.now()-7*864e5;
    days.forEach(function(x){var l=st.log[dk(x.d)]||{};tot+=x.m;n+=l.n||0;if(x.m)act++;if(x.g)gm++});
    var th=st.hist.filter(function(h){return h.t>=wk&&h.k}),dn=th.filter(function(h){return h.d==='y'}).length;
    function dm(d){return d.getDate()+'.'+('0'+(d.getMonth()+1)).slice(-2)}
    var who=st.me.n?' · '+st.me.n+(st.me.c&&st.me.c!=='guest'?' ('+st.me.c+')':''):'';
    var L=[X.rep_t+who+' · '+dm(days[0].d)+'–'+dm(days[6].d),X.rep_tot.replace('{t}',fh(tot)).replace('{n}',n),X.rep_days.replace('{a}',act).replace('{g}',gm),X.rep_str.replace('{n}',sk)];
    if(keys.length)L.push('📊 '+keys.slice(0,4).map(function(k){var s=k==='g'?X.gen:(SK[k]||{n:X.gen}).n;return s+' '+fh(per[k])}).join(' · '));
    if(th.length)L.push(X.rep_tasks.replace('{a}',dn).replace('{b}',th.length));
    L.push('🍅 kegeyliqm.uz/study/');repTxt=L.join('\n');$('strep').textContent=repTxt}
  $('strepsh').onclick=function(){ach('share');if(navigator.share){navigator.share({text:repTxt}).catch(function(){})}else open('https://t.me/share/url?url='+encodeURIComponent('https://kegeyliqm.uz/study/')+'&text='+encodeURIComponent(repTxt),'_blank')};
  $('strepcp').onclick=function(){try{navigator.clipboard.writeText(repTxt).then(function(){toast(X.copied)})}catch(e){}};

  /* ---------- exam countdown ---------- */
  var en=$('stexn'),ed=$('stexd');function exInit(){en.value=st.exam.n||'';ed.value=st.exam.d||''}exInit();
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
  function roomView(){var inn=!!st.room;$('strmout').hidden=inn;$('strmin').hidden=!inn;if(!inn&&typeof recent==='function')recent()}
  $('strcode').oninput=function(){this.value=this.value.toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,6)};
  $('strjoinf').onsubmit=function(e){e.preventDefault();if(!rme())return;var c=$('strcode').value;if(c.length!==6){$('strcode').focus();return}
    $('strmsg').textContent='…';rpc('study_room_get',{p_code:c,p_device:st.dev,p_name:st.me.n,p_cls:st.me.c}).then(function(j){if(!j.ok){$('strmsg').textContent=X.r_nf;return}$('strmsg').textContent='';enter(c,j)}).catch(function(){$('strmsg').textContent=X.r_err})};
  var rp=$('strpre');rp.innerHTML=D.p.map(function(p,i){return '<option value="'+i+'">'+p[0]+' / '+p[1]+' · '+p[2]+'</option>'}).join('');
  $('strmakef').onsubmit=function(e){e.preventDefault();if(!rme())return;var t=$('strtitle').value.trim();if(t.length<2){$('strtitle').focus();return}
    var p=D.p[+rp.value],key=rnd(32);$('strmsg').textContent='…';
    rpc('study_room_create',{p_title:t,p_key:key,p_f:p[0],p_b:p[1],p_l:p[2]}).then(function(c){st.hk[c]=key;save();$('strmsg').textContent='';enter(c)}).catch(function(){$('strmsg').textContent=X.r_err})};
  function enter(c,j){st.room=c;save();prev=null;track=null;R=null;RX={last:0,mine:{}};roomView();if(j)got(j);poll()}
  function leave(msg){st.room='';R=null;track=null;clearTimeout(pollT);save();roomView();$('strmsg').textContent=msg||'';sync();document.title=D.title}
  $('strleave').onclick=function(){leave()};
  $('strpl').onclick=function(e){var b=e.target.closest('button[data-hand]');if(!b||!R)return;if(!confirm(X.r_make_q.replace('{n}',b.dataset.n)))return;var c=R.code;
    rpc('study_room_control',{p_code:c,p_key:st.hk[c],p_action:'hand:'+b.dataset.hand}).then(function(){toast(X.r_handed);setTimeout(function(){delete st.hk[c];save();poll()},6000)}).catch(function(){toast(X.r_err)})};
  $('strkeep').onchange=function(){var on=this.checked;rpcA('study_room_control',{p_code:R.code,p_key:st.hk[R.code],p_action:on?'keep':'unkeep'}).then(poll).catch(function(){toast(X.r_err);$('strkeep').checked=!on})};
  /* reactions */
  var RX={last:0,mine:{}};
  function fly(e){var f=$('strfx'),i=document.createElement('i');i.textContent=e;i.style.left=(10+Math.random()*80)+'%';i.style.setProperty('--dx',(Math.random()*60-30)+'px');f.appendChild(i);setTimeout(function(){i.remove()},2600)}
  function reacts(a,first){a.forEach(function(r){if(r.id<=RX.last)return;RX.last=r.id;if(first)return;if(RX.mine[r.e]>0){RX.mine[r.e]--;return}fly(r.e)})}
  $('strrx').onclick=function(e){var b=e.target.closest('button');if(!b||!st.room)return;var em=b.textContent;fly(em);RX.mine[em]=(RX.mine[em]||0)+1;
    rpc('study_room_react',{p_code:st.room,p_device:st.dev,p_emoji:em}).then(function(ok){if(!ok)RX.mine[em]--;setTimeout(poll,300)}).catch(function(){RX.mine[em]--})};
  function recent(){var r=st.rooms.filter(function(x){return x.c!==st.room});$('strrecw').hidden=!r.length;
    $('strrec').innerHTML=r.map(function(x){return '<button type="button" data-c="'+esc(x.c)+'"><b>'+esc(x.c)+'</b><span>'+esc(x.t)+'</span></button>'}).join('')}
  $('strrec').onclick=function(e){var b=e.target.closest('button[data-c]');if(!b)return;$('strcode').value=b.dataset.c;$('strjoinf').requestSubmit?$('strjoinf').requestSubmit():$('strjoinf').onsubmit(new Event('submit'))};
  $('strclose').onclick=function(){if(!confirm(X.r_close_q))return;rpc('study_room_control',{p_code:st.room,p_key:st.hk[st.room],p_action:'close'}).then(function(){delete st.hk[st.room];leave(X.r_closed)}).catch(function(){toast(X.r_err)})};
  $('strinv').onclick=function(){var t=X.r_inv_t.replace('{c}',st.room);if(navigator.share)navigator.share({text:t}).catch(function(){});else open('https://t.me/share/url?url='+encodeURIComponent('https://kegeyliqm.uz/study/')+'&text='+encodeURIComponent(t),'_blank')};
  $('strctl').onclick=function(e){var b=e.target.closest('button[data-a]');if(!b||busy)return;busy=true;ac();
    rpc('study_room_control',{p_code:st.room,p_key:st.hk[st.room],p_action:b.dataset.a}).then(function(){busy=false;poll()}).catch(function(){busy=false;toast(X.r_err)})};
  function poll(){clearTimeout(pollT);if(!st.room)return;lastPoll=Date.now();
    rpc('study_room_get',{p_code:st.room,p_device:st.dev,p_name:st.me.n||'',p_cls:st.me.c||'guest'}).then(function(j){if(!j.ok){leave(X.r_closed);return}got(j)}).catch(function(){})
    .then(function(){if(st.room)pollT=setTimeout(poll,document.hidden?15000:4000)})}
  function got(j){var was=prev;R=j;off=j.now-Date.now();
    if(j.hostkey){st.hk[j.code]=j.hostkey;save();toast(X.r_now_host);bell('c')}
    reacts(j.reacts||[],!was);
    if(was&&(was.mode!==j.mode||was.round!==j.round)){notify(j.mode==='break'?X.doneF:j.mode==='focus'?X.r_round.replace('{n}',j.round+1):X.doneB)}
    if(!track&&j.mode==='focus'&&!j.paused&&j.ends-j.now>=j.f*60000-30000){track={round:j.round,f:j.f,title:j.title,s:st.cfg.s};
      if(st.me.on&&(st.me.n||'').length>=2&&st.me.c){var tr=track;rpc('study_start',{p_min:j.f}).then(function(t){tr.tk=t}).catch(function(){})}}
    if(track&&j.round>track.round){addLog(track.f,track.s);addHist({t:Date.now(),m:track.f,s:track.s,k:'👥 '+track.title,dn:0,d:null,room:1});if(track.tk)send(track.tk,track.f);if(st.hk[j.code])ach('host');toast(X.r_done);track=null;stats()}
    else if(track&&j.mode==='idle')track=null;
    prev={mode:j.mode,round:j.round};
    st.rooms=[{c:j.code,t:j.title}].concat(st.rooms.filter(function(x){return x.c!==j.code})).slice(0,5);
    renderRoom()}
  function renderRoom(){if(!R||tab!=='room')return;$('stcard').className='card stmain inroom';var host=!!st.hk[R.code],now=Date.now()+off,dur=R.mode==='idle'?R.f*60000:R.dur,left=R.mode==='idle'?dur:R.paused?R.left:R.ends-now;
    if(R.mode!=='idle'&&!R.paused&&left<=0&&Date.now()-lastPoll>2500)poll();
    var lbl=R.mode==='focus'?X.focus:R.mode==='break'?(R.round%4===0?X.long:X.brk):X.focus;
    $('strcodeb').textContent=R.code;$('strtitleb').textContent=R.title;$('strhost').hidden=!host;$('strclose').hidden=!host;
    $('strtime').textContent=fmt(left);$('strmode').textContent=R.paused?X.r_pausedtx:lbl;ring('string2',left,dur);
    $('strround').textContent=X.r_round.replace('{n}',R.mode==='break'?R.round:R.round+1)+' · '+R.f+'/'+R.b;
    $('strcard').className='strin '+(R.mode==='break'?'isbreak':'')+(R.mode!=='idle'&&!R.paused?' running':'');
    $('strwait').textContent=!host&&R.mode==='idle'?X.r_wait:'';
    $('strctl').hidden=!host;
    put($('strctl'),R.mode==='idle'?'<button type="button" class="btn p" data-a="start">'+esc(X.start)+'</button>'
      :'<button type="button" class="btn p" data-a="'+(R.paused?'resume':'pause')+'">'+esc(R.paused?X.resume:X.pause)+'</button><button type="button" class="btn s" data-a="skip">'+esc(X.r_skip)+'</button><button type="button" class="btn s" data-a="reset">'+esc(X.reset)+'</button>');
    $('strpn').textContent=X.r_people.replace('{n}',R.people.length);
    put($('strpl'),R.people.map(function(p){var me=p.me||(p.n===st.me.n&&p.c===(st.me.c||'guest'));return '<span class="'+(me?'me':'')+'"><i>'+esc((p.n||'?').charAt(0).toUpperCase())+'</i>'+esc(p.n)+(p.c==='guest'?'':' <small>'+esc(p.c)+'</small>')+(p.m?' <em>'+p.m+'′</em>':'')+(host&&!me&&p.id?'<button type="button" data-hand="'+esc(p.id)+'" data-n="'+esc(p.n)+'" title="'+esc(X.r_make)+'" aria-label="'+esc(X.r_make)+'">👑</button>':'')+'</span>'}).join(''));
    var tp=R.top||[];$('strtopw').hidden=!tp.length;$('strtop').innerHTML=tp.map(function(p,k){return '<li><span>'+(k<3?['🥇','🥈','🥉'][k]:k+1)+'</span><b>'+esc(p.n)+'</b><small>'+(p.c==='guest'?'':esc(p.c))+'</small><em>'+fh(p.m)+'</em></li>'}).join('');
    var au=host&&isStaff()&&R.keep;$('strau').hidden=!au;if(au)auLoad(R.code);
    var kp=$('strkeepw');kp.hidden=!(host&&isStaff());$('strkeep').checked=!!R.keep;$('strkept').hidden=!R.keep;
    document.title=R.mode!=='idle'&&!R.paused?fmt(left)+' · '+lbl:D.title}
  document.addEventListener('visibilitychange',function(){if(!document.hidden){if(st.room&&tab==='room')poll();sync()}});

  /* ---------- signed-in portal member (same browser): token + profile kept by the site header (acct.py) ---------- */
  var AK='sb-giktgjvhfsijthmogjna-auth-token';
  function lsg(k){try{return JSON.parse(localStorage.getItem(k)||'null')}catch(e){return null}}
  function token(){var s=lsg(AK);if(!s||!s.access_token||!s.refresh_token)return Promise.resolve(null);
    if(!s.expires_at||s.expires_at*1e3>Date.now()+6e4)return Promise.resolve(s.access_token);
    return fetch(D.sb[0]+'/auth/v1/token?grant_type=refresh_token',{method:'POST',headers:{apikey:D.sb[1],'Content-Type':'application/json'},body:JSON.stringify({refresh_token:s.refresh_token})})
      .then(function(r){if(r.status===400||r.status===401)return null;return r.ok?r.json():'keep'})
      .then(function(n){if(n==='keep')return s.access_token;if(!n)return null;if(!n.expires_at)n.expires_at=Math.floor(Date.now()/1e3)+(n.expires_in||3600);try{localStorage.setItem(AK,JSON.stringify(n))}catch(e){}return n.access_token})
      .catch(function(){return s.access_token})}
  function rpcA(f,a){return token().then(function(tk){if(!tk)throw {message:'not_signed_in'};
    return fetch(U+f,{method:'POST',headers:{'Content-Type':'application/json',apikey:D.sb[1],Authorization:'Bearer '+tk},body:JSON.stringify(a||{})}).then(function(r){if(!r.ok)return r.json().then(function(j){throw j},function(){throw r});return r.text().then(function(x){return x?JSON.parse(x):null})})})}
  function who(){var s=lsg(AK),m=lsg('kq-me');return s&&s.access_token&&m&&m.id&&(m.role==='student'||m.role==='teacher'||m.role==='admin')?m:null}
  function isStaff(){var m=who();return !!m&&(m.role==='teacher'||m.role==='admin')}

  /* ---------- account sync (portal/sql/48-study-plus.sql) ---------- */
  var SY={on:false,t:null,at:0,err:false,busy:false};
  function pack(){return {v:1,log:st.log,hist:st.hist,bdg:st.bdg||{},exam:st.exam,plan:st.plan||{},cfg:{goal:st.cfg.goal,f:st.cfg.f,b:st.cfg.b,l:st.cfg.l}}}
  function merge(r){if(!r||typeof r!=='object')return;
    var L=r.log||{};for(var d in L){if(!/^\d{4}-\d\d-\d\d$/.test(d))continue;var a=st.log[d]||(st.log[d]={}),b=L[d]||{};for(var k in b){var v=+b[k]||0;if(v>(+a[k]||0))a[k]=v}}
    var seen={};st.hist.forEach(function(h){seen[h.t]=h});
    (Array.isArray(r.hist)?r.hist:[]).forEach(function(h){if(!h||!(+h.t>0))return;h.t=+h.t;h.m=+h.m||0;if(!/^[ypn]$/.test(h.d||''))h.d=null;var m=seen[h.t];if(!m){st.hist.push(h);seen[h.t]=h}else if(!m.d&&h.d)m.d=h.d});
    st.hist.sort(function(x,y){return x.t-y.t});if(st.hist.length>400)st.hist=st.hist.slice(-400);
    /* two devices on one day: the day's log must hold at least every session in the joined list */
    var hd={};st.hist.forEach(function(h){if(!(h.m>0))return;var k=dk(new Date(h.t)),s=h.s==null||h.s===''?'g':h.s,o=hd[k]||(hd[k]={n:0});o[s]=(o[s]||0)+h.m;o.n++});
    for(var d2 in hd){var a2=st.log[d2]||(st.log[d2]={});for(var k3 in hd[d2])if(hd[d2][k3]>(+a2[k3]||0))a2[k3]=hd[d2][k3]}
    st.bdg=st.bdg||{};var rb=r.bdg||{};for(var k2 in rb)if(!st.bdg[k2]||rb[k2]<st.bdg[k2])st.bdg[k2]=rb[k2];
    if(r.exam&&r.exam.d&&!(st.exam&&st.exam.d))st.exam=r.exam;
    if(r.plan&&r.plan.at&&(!st.plan||!st.plan.at||r.plan.at>st.plan.at)){var pi={},ri=r.plan.items||{};for(var k4 in ri)if(/^[a-z0-9-]+$/.test(k4)&&+ri[k4]>0)pi[k4]=+ri[k4];st.plan={at:+r.plan.at||0,items:pi}}
    if(r.cfg&&r.cfg.goal&&!st.goalSet)st.cfg.goal=r.cfg.goal}
  function dirty(){if(!SY||!SY.on)return;clearTimeout(SY.t);SY.t=setTimeout(push,4000)}
  function push(){if(!SY.on)return;SY.busy=true;accDraw();rpcA('study_sync_put',{p_data:pack()}).then(function(){SY.at=Date.now();ach('sync');SY.err=false;SY.busy=false;accDraw()}).catch(function(){SY.err=true;SY.busy=false;accDraw()})}
  function pull(){if(!who())return Promise.resolve();SY.on=true;SY.busy=true;accDraw();
    return rpcA('study_sync_get').then(function(j){if(j&&j.data)merge(j.data);save();stats();exInit();SY.busy=false;push()}).catch(function(){SY.err=true;SY.busy=false;accDraw()})}
  function ago(t){var s=Math.round((Date.now()-t)/1000);return s<60?'<1 '+X.min:s<3600?Math.round(s/60)+' '+X.min:fh(Math.round(s/60))}
  function accDraw(){var m=who();$('stacc').classList.toggle('in',!!m);$('staccout').hidden=!!m;$('staccin').hidden=!m;if(!m)return;
    $('staccn').textContent=X.acc_on.replace('{n}',m.name+(m.cls?' · '+m.cls:''));
    $('staccs').textContent=SY.busy?X.acc_syncing:SY.err?X.acc_err:SY.at?X.acc_sync.replace('{t}',ago(SY.at)):'';
    $('staccs').className='stacs'+(SY.err?' bad':'')}
  $('staccl').href='/portal/index.html?lang='+D.lang+'&next='+encodeURIComponent(location.pathname);
  /* Telegram reminder */
  var rmt=$('strmt'),rmd=$('strmd'),RM={tg:false,at:'',days:127};
  var opts='<option value="">'+esc(X.rem_off)+'</option>';for(var hh=7;hh<=21;hh++)['00','30'].forEach(function(mm){opts+='<option>'+('0'+hh).slice(-2)+':'+mm+'</option>'});rmt.innerHTML=opts;
  rmd.innerHTML=X.wd.map(function(w,i){return '<button type="button" data-b="'+i+'">'+esc(w)+'</button>'}).join('');
  function remDraw(){[].forEach.call(rmd.children,function(b){b.classList.toggle('on',!!(RM.days&(1<<+b.dataset.b)))});rmt.value=RM.at||'';
    $('sttg').hidden=RM.tg;$('sttgok').hidden=!RM.tg;$('strem').classList.toggle('notg',!RM.tg)}
  rmd.onclick=function(e){var b=e.target.closest('button');if(!b)return;var x=RM.days^(1<<+b.dataset.b);if(x)RM.days=x;remDraw()};
  $('strems').onclick=function(){rpcA('study_reminder_set',{p_at:rmt.value,p_days:RM.days}).then(function(){RM.at=rmt.value;toast(X.rem_saved)}).catch(function(){toast(X.acc_err)})};
  function remLoad(){if(!who())return;rpcA('study_reminder_get').then(function(j){if(!j)return;RM.tg=!!j.tg;RM.at=j.at||'';RM.days=j.days||127;remDraw()}).catch(function(){})}
  $('sttgb').onclick=function(){var w=window.open('','_blank');
    Promise.all([token().then(function(tk){return fetch(D.sb[0]+'/functions/v1/notify',{method:'POST',headers:{apikey:D.sb[1],Authorization:'Bearer '+tk,'Content-Type':'application/json'},body:JSON.stringify({action:'bot'})}).then(function(r){return r.json()})}),rpcA('telegram_link_code')])
    .then(function(a){if(!a[0]||!a[0].username||!a[1])throw 0;w.location='https://t.me/'+a[0].username+'?start='+a[1];$('sttgw').hidden=false}).catch(function(){if(w)w.close();toast(X.acc_err)})};
  document.addEventListener('visibilitychange',function(){if(!document.hidden&&who()){remLoad();if(Date.now()-SY.at>3e5)pull()}});
  /* backup */
  $('stbkx').onclick=function(){var b=new Blob([JSON.stringify({kind:'kegeyliqm-study',at:Date.now(),data:pack()},null,1)],{type:'application/json'}),a=document.createElement('a');
    a.href=URL.createObjectURL(b);a.download='study-timer-'+dk()+'.json';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500)};
  $('stbki').onclick=function(){$('stbkf').click()};
  $('stbkf').onchange=function(){var f=this.files[0];if(!f)return;var r=new FileReader();r.onload=function(){try{var j=JSON.parse(r.result);if(!j||j.kind!=='kegeyliqm-study'||!j.data)throw 0;merge(j.data);save();stats();exInit();toast(X.bk_ok)}catch(e){toast(X.bk_bad)}};r.readAsText(f);this.value=''};

  /* ---------- weekly plan ---------- */
  function monday(){var d=new Date();d.setHours(0,0,0,0);d.setDate(d.getDate()-((d.getDay()+6)%7));return d}
  function skey(s){return s===''||s==null||s==='g'?'g':String(s)}
  function sname(k){return k==='g'?{n:X.gen,c:'#64748b'}:SK[k]||{n:X.gen,c:'#64748b'}}
  if(!st.plan||typeof st.plan!=='object')st.plan={};if(!st.plan.items)st.plan.items={};
  var pa=$('stpla');
  function plan(){var it=st.plan.items,m0=monday().getTime(),done={};st.hist.forEach(function(h){if(h.t>=m0){var k=skey(h.s);done[k]=(done[k]||0)+1}});
    var keys=Object.keys(it).filter(function(k){return it[k]>0}),A=0,B=0;
    pa.innerHTML='<option value="">'+esc(X.pl_add)+'</option>'+['g'].concat(S.map(function(x){return x.k})).filter(function(k){return !it[k]}).map(function(k){return '<option value="'+k+'">'+esc(sname(k).n)+'</option>'}).join('');
    $('stpll').innerHTML=keys.length?keys.map(function(k){var s=sname(k),d=done[k]||0,n=it[k];A+=Math.min(d,n);B+=n;var p=Math.min(100,Math.round(d/n*100));
      return '<li style="--sc:'+s.c+'" class="'+(d>=n?'ok':'')+'"><div class="stplt"><b>'+esc(s.n)+'</b><span>'+d+' / '+n+' 🍅</span></div><div class="stplb"><i style="width:'+p+'%"></i></div>'
        +'<div class="stpls"><button type="button" data-k="'+k+'" data-d="-1" aria-label="−">−</button><button type="button" data-k="'+k+'" data-d="1" aria-label="+">+</button></div></li>'}).join(''):'<li class="none">'+esc(X.pl_empty)+'</li>';
    var left=7-((new Date().getDay()+6)%7),rest=Math.max(0,B-A);
    if(keys.length&&A>=B)ach('plan');
    $('stplx').innerHTML=keys.length?'<b>'+esc(X.pl_tot.replace('{a}',A).replace('{b}',B).replace('{h}',fh(B*st.cfg.f)))+'</b> '+esc(rest?X.pl_left.replace('{d}',left).replace('{n}',Math.ceil(rest/left)):X.pl_done):''}
  pa.onchange=function(){if(!pa.value)return;st.plan.items[pa.value]=5;st.plan.at=Date.now();save();plan()};
  $('stpll').onclick=function(e){var b=e.target.closest('button[data-k]');if(!b)return;var k=b.dataset.k,n=(st.plan.items[k]||0)+(+b.dataset.d);if(n<=0)delete st.plan.items[k];else st.plan.items[k]=Math.min(60,n);st.plan.at=Date.now();save();plan()};

  /* ---------- study calendar (heat map, 53 weeks) ---------- */
  var hmFirst=true;
  function heat(){var g=$('sthmg'),end=new Date();end.setHours(0,0,0,0);var start=new Date(end);start.setDate(start.getDate()-((end.getDay()+6)%7)-52*7);
    var cells='',months='',tot=0,lastM=-1;
    for(var w=0;w<53;w++){var col='',d0=new Date(start);d0.setDate(d0.getDate()+w*7);
      if(d0.getMonth()!==lastM&&d0.getDate()<=7){months+='<span style="grid-column:'+(w+1)+'">'+esc(X.mo[d0.getMonth()])+'</span>';lastM=d0.getMonth()}
      for(var r=0;r<7;r++){var d=new Date(start);d.setDate(d.getDate()+w*7+r);if(d>end){col+='<i class="x"></i>';continue}
        var m=sum(st.log[dk(d)]||{});tot+=m;var lv=!m?0:m<30?1:m<60?2:m<120?3:4;
        col+='<i class="l'+lv+'" title="'+dk(d)+' · '+(m?fh(m):'0')+'"></i>'}
      cells+='<div>'+col+'</div>'}
    g.innerHTML='<div class="sthmm">'+months+'</div><div class="sthmc">'+cells+'</div>';
    $('sthmd').innerHTML=X.wd.map(function(w,i){return '<span>'+(i%2?'':esc(w))+'</span>'}).join('');
    $('sthms').textContent=X.hm_sum.replace('{t}',fh(tot)).replace('{s}',bestStreak());
    if(hmFirst){hmFirst=false;var sc=$('sthmw');setTimeout(function(){sc.scrollLeft=sc.scrollWidth},50)}}

  /* ---------- focus mode (full screen) ---------- */
  var FM=$('stfm');
  function fmOpen(){FM.hidden=false;document.body.classList.add('stfm-on');try{if(FM.requestFullscreen)FM.requestFullscreen().catch(function(){})}catch(e){}fmTick()}
  function fmClose(){FM.hidden=true;document.body.classList.remove('stfm-on');try{if(document.fullscreenElement)document.exitFullscreen()}catch(e){}}
  $('stfmo').onclick=fmOpen;$('strfmo').onclick=fmOpen;$('stfmx').onclick=fmClose;
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!FM.hidden)fmClose()});
  document.addEventListener('fullscreenchange',function(){if(!document.fullscreenElement&&!FM.hidden)fmClose()});
  $('stfmgo').onclick=function(){if(tab==='solo')$('stgo').click();else{var b=$('strctl').querySelector('button[data-a]');if(b)b.click()}};
  function fmTick(){if(FM.hidden)return;var solo=tab==='solo',src=solo?['stmode','sttime','sttnow','stcyc']:['strmode','strtime','strround',null];
    $('stfmm').textContent=$(src[0]).textContent;$('stfmt').textContent=$(src[1]).textContent;$('stfmk').textContent=$(src[2]).textContent;
    $('stfmd').innerHTML=src[3]?$(src[3]).querySelector('span').outerHTML:'';
    var brk=solo?!!(st.run&&st.run.m!=='focus'):!!(R&&R.mode==='break');FM.classList.toggle('brk',brk);
    var g=$('stfmgo');if(solo){g.hidden=false;g.textContent=$('stgo').textContent}else{var b=$('strctl').querySelector('button[data-a]');g.hidden=!b||$('strctl').hidden;if(b)g.textContent=b.textContent}}

  /* ---------- install as an app ---------- */
  var BIP=null,standalone=window.matchMedia&&matchMedia('(display-mode: standalone)').matches||navigator.standalone;if(standalone)ach('app');
  function instShow(kind){if(standalone||(st.instNo&&Date.now()-st.instNo<14*864e5))return;$('stinst').hidden=false;$('stinb').hidden=kind!=='prompt';$('stinios').hidden=kind!=='ios'}
  window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();BIP=e;instShow('prompt')});
  if(/iphone|ipad|ipod/i.test(navigator.userAgent)&&!standalone)instShow('ios');
  $('stinb').onclick=function(){if(!BIP)return;BIP.prompt();BIP.userChoice.then(function(){BIP=null;$('stinst').hidden=true})};
  $('stinl').onclick=function(){st.instNo=Date.now();save();$('stinst').hidden=true};
  window.addEventListener('appinstalled',function(){$('stinst').hidden=true});

  /* ---------- teacher view (staff only, study_staff_overview) ---------- */
  var TV=null;
  function tvInit(){if(!isStaff())return;$('sttv').hidden=false;TB.querySelector('[data-p="teacher"]').hidden=false;var c=$('sttvc');c.innerHTML='<option value="">'+esc(X.tv_all)+'</option>'+D.cl.map(function(x){return '<option>'+esc(x)+'</option>'}).join('');c.onchange=tvLoad;if(PANE==='teacher')tvLoad()}
  function tvLoad(){$('sttvb').innerHTML='<p class="note">…</p>';rpcA('study_staff_overview',{p_class:$('sttvc').value||null}).then(function(j){TV=j;tvDraw()}).catch(function(){$('sttvb').innerHTML='<p class="note">'+esc(X.r_err)+'</p>'})}
  function tvDraw(){var j=TV,b=j.board||{},p=j.board_prev||{};
    function tile(v,l,sub){return '<div><b>'+v+'</b><span>'+esc(l)+'</span>'+(sub?'<small>'+esc(sub)+'</small>':'')+'</div>'}
    var h='<div class="sttvu">'+tile(b.players||0,X.tv_u_pl,X.tv_prev.replace('{n}',p.players||0))+tile(Math.round((b.minutes||0)/6)/10,X.tv_u_h,X.tv_prev.replace('{n}',Math.round((p.minutes||0)/6)/10))
      +tile(b.sessions||0,X.tv_u_s,X.tv_prev.replace('{n}',p.sessions||0))+tile(j.synced||0,X.tv_u_sync)+tile(j.reminders||0,X.tv_u_rem)+tile(j.rooms||0,X.tv_u_rooms)+'</div>';
    var cl=j.classes||[],mx=Math.max.apply(null,cl.map(function(c){return c.m7}).concat([1]));
    if(cl.length)h+='<h3>'+esc(X.tv_cls)+'</h3><ul class="sttvcl">'+cl.map(function(c){return '<li><b>'+esc(c.c||'—')+'</b><div class="slbar"><i style="width:'+Math.round(100*c.m7/mx)+'%"></i></div><em>'+fh(c.m7)+'</em><small>'+esc(X.tv_act.replace('{a}',c.active).replace('{n}',c.n))+'</small></li>'}).join('')+'</ul>';
    var s=j.students||[];
    h+=s.length?'<div class="sttvt"><table><thead><tr><th>'+esc(X.tv_c_n)+'</th><th>'+esc(X.tv_c_t)+'</th><th>'+esc(X.tv_c_w)+'</th><th>'+esc(X.tv_c_d)+'</th><th>'+esc(X.tv_c_l)+'</th><th></th></tr></thead><tbody>'
      +s.map(function(r){return '<tr class="'+(r.m7?'':'idle')+'"><td><b>'+esc(r.n)+'</b><small>'+esc(r.c)+'</small></td><td>'+(r.m0?fh(r.m0):'—')+'</td><td><b>'+(r.m7?fh(r.m7):'—')+'</b></td><td><span class="sttvd">'+Array.apply(null,Array(7)).map(function(_,i){return '<i class="'+(i<r.d7?'on':'')+'"></i>'}).join('')+'</span></td><td>'+esc(r.last||'—')+'</td><td>'+(r.id?'<button type="button" class="sttvpr" data-pr="'+esc(r.id)+'" data-n="'+esc(r.n)+'" title="'+esc(X.pr_btn)+'">👏</button>':'')+'</td></tr>'}).join('')+'</tbody></table></div>'
      +'<button type="button" class="btn s" id="sttvx">'+esc(X.tv_csv)+'</button>':'<p class="note">'+esc(X.tv_none)+'</p>';
    $('sttvb').innerHTML=h;var x=$('sttvx');if(x)x.onclick=function(){var rows=[[X.tv_c_n,X.cls,X.tv_c_t,X.tv_c_w,X.tv_c_d,X.tv_c_l]].concat(s.map(function(r){return [r.n,r.c,r.m0,r.m7,r.d7,r.last||'']}));
      var csv='﻿'+rows.map(function(r){return r.map(csv1).join(',')}).join('\r\n'),a=document.createElement('a');
      a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='study-'+($('sttvc').value||'school')+'-'+dk()+'.csv';document.body.appendChild(a);a.click();setTimeout(function(){a.remove()},500)}}

  /* ---------- tabs under the timer ---------- */
  var TB=$('sttabs'),PANE='';
  function pane(k,noScroll){if(!k||!document.querySelector('.stpane[data-pane="'+k+'"]'))k='progress';var btn=TB.querySelector('[data-p="'+k+'"]');if(btn&&btn.hidden)k='progress';PANE=k;
    [].forEach.call(TB.children,function(b){var on=b.dataset.p===k;b.classList.toggle('on',on);b.setAttribute('aria-selected',on)});
    [].forEach.call(document.querySelectorAll('.stpane'),function(p){p.hidden=p.dataset.pane!==k});
    st.pane=k;try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}
    if(k==='progress'){heat()}if(k==='board'){chal();board()}if(k==='teacher'&&!TV)tvLoad();
    if(!noScroll){var y=TB.getBoundingClientRect().top+scrollY-80;if(Math.abs(scrollY-y)>200)scrollTo({top:y,behavior:'smooth'})}}
  TB.onclick=function(e){var b=e.target.closest('button[data-p]');if(b)pane(b.dataset.p)};
  TB.onkeydown=function(e){if(e.key!=='ArrowRight'&&e.key!=='ArrowLeft')return;var bs=[].filter.call(TB.children,function(b){return !b.hidden}),i=bs.indexOf(document.activeElement);if(i<0)return;var n=bs[(i+(e.key==='ArrowRight'?1:bs.length-1))%bs.length];n.focus();pane(n.dataset.p,true)};

  /* ---------- quick tour (first visit) ---------- */
  var TS=[['sttask',0],['stgo',1],['stcyc',2],['sttabs',3],['stseg',4]],ti=0;
  function tourShow(){var tr=$('sttour'),stp=TS[ti],el=$(stp[0]);if(!el){tourEnd();return}
    if(tab!=='solo'&&stp[0]!=='stseg')showTab('solo');
    el.scrollIntoView({block:'center',behavior:'smooth'});
    setTimeout(function(){var r=el.getBoundingClientRect(),sp=$('sttspot'),c=$('sttcard'),pad=8;
      sp.style.cssText='top:'+(r.top-pad)+'px;left:'+(r.left-pad)+'px;width:'+(r.width+pad*2)+'px;height:'+(r.height+pad*2)+'px';
      var tx=X.tour[stp[1]];$('sttn').textContent=(ti+1)+' / '+TS.length;$('stth').textContent=tx[0];$('sttp').textContent=tx[1];
      $('sttnx').textContent=ti===TS.length-1?X.tour_done:X.tour_next;
      var below=r.bottom+pad+12,ch=c.offsetHeight||170;c.style.top=(below+ch<innerHeight?below:Math.max(12,r.top-pad-12-ch))+'px';
      c.style.left=Math.max(12,Math.min(innerWidth-c.offsetWidth-12,r.left+r.width/2-c.offsetWidth/2))+'px';$('sttnx').focus()},380)}
  function tourStart(){ti=0;$('sttour').hidden=false;document.body.classList.add('sttour-on');tourShow()}
  function tourEnd(){$('sttour').hidden=true;document.body.classList.remove('sttour-on');st.tour=1;save()}
  $('sttnx').onclick=function(){ti++;if(ti>=TS.length)tourEnd();else tourShow()};$('stts').onclick=tourEnd;
  $('sttourb').onclick=function(){scrollTo({top:0});setTimeout(tourStart,300)};
  addEventListener('resize',function(){if(!$('sttour').hidden)tourShow()});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!$('sttour').hidden)tourEnd()});

  /* ---------- class of the week (study_public_stats) ---------- */
  var PS=null;
  function friday(){var d=new Date(),day=d.getDay(),f=new Date(d);f.setDate(d.getDate()+((5-day+7)%7));f.setHours(18,0,0,0);if(f<d&&day===5)return null;return f}
  function chal(){rpc('study_public_stats',{}).then(function(j){PS=j;chDraw()}).catch(function(){$('stchc').innerHTML='<p class="note">'+esc(X.offline)+'</p>'})}
  function chDraw(){var j=PS;if(!j)return;var cl=j.classes||[],f=friday(),w=j.winners||[],mx=cl.length?cl[0].m:1;
    var left='';if(f){var s=Math.max(0,f-Date.now()),dd=Math.floor(s/864e5),hh=Math.floor(s%864e5/36e5),mm=Math.floor(s%36e5/6e4);left=X.ch_left.replace('{t}',(dd?dd+' '+(dd===1&&D.lang==='en'?'day':X.days)+' ':'')+hh+' '+X.h+' '+('0'+mm).slice(-2)+' '+X.min)}else left=X.ch_done;
    $('stchc').innerHTML='<div class="stchcd">⏳ '+esc(left)+'</div>';
    $('stchl').innerHTML=cl.length?cl.map(function(c,k){var me=st.me.c===c.c;return '<li class="'+(k===0?'lead':'')+(me?' me':'')+'"><span>'+(k<3?['🥇','🥈','🥉'][k]:k+1)+'</span><b>'+esc(c.c)+'</b><div class="stchb"><i style="width:'+Math.round(100*c.m/mx)+'%"></i></div><em>'+fh(c.m)+'</em><small>'+c.p+' '+esc(X.players)+'</small></li>'}).join(''):'<li class="none">'+esc(X.ch_none)+'</li>';
    var h='';if(w.length){var last=w[0];h+='<div class="stchwin"><small>'+esc(X.ch_past)+'</small><div class="stchwl">'+w.map(function(x){return '<span><b>'+esc(x.c)+'</b><small>'+esc(x.w.slice(5).split('-').reverse().join('.'))+' · '+fh(x.m)+'</small></span>'}).join('')+'</div></div>';
      if(isStaff()){var pd=last.podium||[];h+='<button type="button" class="btn s" id="stchsh">'+esc(X.ch_share)+'</button>';
        PS.post=X.ch_post.replace('{c}',last.c).replace('{p}',last.p).replace('{m}',fh(last.m)).replace('{c2}',pd[1]?pd[1].c:'—').replace('{c3}',pd[2]?pd[2].c:'—')}}
    if(st.me&&st.me.c&&w.some(function(x){return x.c===st.me.c}))ach('champ');
    $('stchw').innerHTML=h;var sh=$('stchsh');if(sh)sh.onclick=function(){if(navigator.share)navigator.share({text:PS.post}).catch(function(){});else open('https://t.me/share/url?url='+encodeURIComponent('https://kegeyliqm.uz/study/')+'&text='+encodeURIComponent(PS.post),'_blank')}}
  setInterval(function(){if(PANE==='board'&&PS)chDraw()},30000);

  /* ---------- classroom poster (QR) ---------- */
  var QRL=null;
  function qr(cb){if(window.QR)return cb();if(QRL)return QRL.push(cb);QRL=[cb];var s=document.createElement('script');s.src='/portal/qr.js';s.onload=function(){QRL.forEach(function(f){f()})};document.head.appendChild(s)}
  function poUrl(){var c=$('stpoc').value.toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,6);return 'https://kegeyliqm.uz/'+(D.lang==='kaa'?'':D.lang+'/')+'study/'+(c.length===6?'#room='+c:'')}
  function poHtml(big){var c=$('stpoc').value.toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,6),t=$('stpot').value.trim()||D.title,svg=window.QR?QR.svg(poUrl(),{ecl:'M',border:2}):'';
    return '<div class="stposter'+(big?' big':'')+'"><div class="stpoh">🍅 '+esc(t)+'</div><div class="stpoq">'+svg+'</div><div class="stpos">'+esc(X.po_scan)+'</div>'+(c.length===6?'<div class="stpocode"><small>'+esc(X.r_code)+'</small><b>'+esc(c)+'</b></div>':'')+'<div class="stpost">'+esc(X.po_steps)+'</div><div class="stpou">kegeyliqm.uz/study/</div></div>'}
  function poPrev(){qr(function(){$('stpoprev').innerHTML=poHtml(false)})}
  $('stpot').oninput=poPrev;$('stpoc').oninput=function(){this.value=this.value.toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,6);poPrev()};
  $('stpop').onclick=function(){qr(function(){var w=open('','_blank');if(!w)return;var css=document.getElementById('stpocss').textContent;
    w.document.write('<!doctype html><html><head><meta charset="utf-8"><title>'+esc(D.title)+'</title><style>'+css+'@page{size:A4;margin:0}body{margin:0}</style></head><body>'+poHtml(true)+'<script>setTimeout(function(){print()},400)<\/script></body></html>');w.document.close()})};
  /* open a room straight from a poster link (#room=CODE) */
  var hm=location.hash.match(/room=([A-Z0-9]{6})/i);if(hm){showTab('room');$('strcode').value=hm[1].toUpperCase();if(st.room!==hm[1].toUpperCase()){st.room='';roomView()}}

  /* ---------- report for the director (study_staff_report) ---------- */
  function iso(d){return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)}
  (function(){var n=new Date(),a=new Date(n.getFullYear(),n.getMonth(),1),pa=new Date(n.getFullYear(),n.getMonth()-1,1),pb=new Date(n.getFullYear(),n.getMonth(),0);
    $('strpa').value=iso(a);$('strpb').value=iso(n);
    $('strpq').innerHTML=[[X.mr_thism,iso(a),iso(n)],[X.mr_lastm,iso(pa),iso(pb)]].map(function(q){return '<button type="button" data-a="'+q[1]+'" data-b="'+q[2]+'">'+esc(q[0])+'</button>'}).join('');
    $('strpq').onclick=function(e){var b=e.target.closest('button');if(!b)return;$('strpa').value=b.dataset.a;$('strpb').value=b.dataset.b;repGo()}})();
  var REP=null;
  function repGo(){var a=$('strpa').value,b=$('strpb').value;if(!a||!b)return;$('strpo').innerHTML='<p class="note">…</p>';
    rpcA('study_staff_report',{p_from:a,p_to:b}).then(function(j){REP={a:a,b:b,j:j};$('strpo').innerHTML=repHtml(false)+'<div class="stbtns"><button type="button" class="btn p" id="strpp">'+esc(X.mr_print)+'</button><button type="button" class="btn s" id="strpx">'+esc(X.tv_csv)+'</button></div>';
      $('strpp').onclick=repPrint;$('strpx').onclick=repCsv}).catch(function(){$('strpo').innerHTML='<p class="note">'+esc(X.r_err)+'</p>'})}
  $('strpgo').onclick=repGo;
  function dmy(s){return s.split('-').reverse().join('.')}
  function repHtml(pr){var j=REP.j,b=j.board||{},sy=j.synced||{},cl=j.classes||[],top=j.top||[],days=j.days||[],mx=Math.max.apply(null,cl.map(function(c){return c.m}).concat([1])),dm=Math.max.apply(null,days.map(function(d){return d.m}).concat([1]));
    var h='<div class="strpr">'+(pr?'<div class="strph"><b>'+esc(D.school)+'</b><h1>'+esc(X.mr_title)+'</h1><p>'+dmy(REP.a)+' — '+dmy(REP.b)+'</p></div>':'<h3>'+dmy(REP.a)+' — '+dmy(REP.b)+'</h3>');
    h+='<div class="strpt"><div><b>'+fh(b.minutes||0)+'</b><span>'+esc(X.mr_tot)+'</span></div><div><b>'+(b.players||0)+'</b><span>'+esc(X.mr_pl)+'</span></div><div><b>'+(b.sessions||0)+'</b><span>'+esc(X.mr_ses)+'</span></div><div><b>'+(sy.active||0)+' / '+(sy.all||0)+'</b><span>'+esc(X.mr_syn)+'</span></div></div>';
    if(days.length){h+='<h4>'+esc(X.mr_days)+'</h4><div class="strpd">'+days.map(function(d){return '<i title="'+dmy(d.d)+': '+d.m+'" style="height:'+Math.max(4,Math.round(100*d.m/dm))+'%"></i>'}).join('')+'</div><div class="strpdl"><span>'+dmy(days[0].d)+'</span><span>'+dmy(days[days.length-1].d)+'</span></div>'}
    if(cl.length)h+='<h4>'+esc(X.mr_cls)+'</h4><table><tr><th>'+esc(X.cls)+'</th><th>'+esc(X.mr_tot)+'</th><th>'+esc(X.mr_pl)+'</th><th>'+esc(X.mr_ses)+'</th><th></th></tr>'+cl.map(function(c){return '<tr><td><b>'+esc(c.c)+'</b></td><td>'+fh(c.m)+'</td><td>'+c.p+'</td><td>'+c.s+'</td><td class="bar"><i style="width:'+Math.round(100*c.m/mx)+'%"></i></td></tr>'}).join('')+'</table>';
    if(top.length)h+='<h4>'+esc(X.mr_top)+'</h4><table><tr><th>#</th><th>'+esc(X.tv_c_n)+'</th><th>'+esc(X.cls)+'</th><th>'+esc(X.mr_tot)+'</th><th>'+esc(X.mr_ses)+'</th></tr>'+top.map(function(r,k){return '<tr><td>'+(k+1)+'</td><td><b>'+esc(r.n)+'</b></td><td>'+(r.c==='guest'?'—':esc(r.c))+'</td><td>'+fh(r.m)+'</td><td>'+r.s+'</td></tr>'}).join('')+'</table>';
    if((j.winners||[]).length)h+='<h4>'+esc(X.mr_wins)+'</h4><p>'+j.winners.map(function(w){return '🏆 '+dmy(w.w)+': <b>'+esc(w.c)+'</b> ('+fh(w.m)+')'}).join(' · ')+'</p>';
    h+='<p class="strpn">'+esc(X.mr_note)+'</p>'+(pr?'<p class="strps">'+esc(X.mr_sign)+'</p>':'')+'</div>';return h}
  function repPrint(){var w=open('','_blank');if(!w)return;w.document.write('<!doctype html><html><head><meta charset="utf-8"><title>'+esc(X.mr_title)+'</title><style>body{font-family:Inter,Arial,sans-serif;color:#0f172a;margin:14mm}'+document.getElementById('strpcss').textContent+'</style></head><body>'+repHtml(true)+'<script>setTimeout(function(){print()},300)<\/script></body></html>');w.document.close()}
  function repCsv(){var j=REP.j,rows=[[X.mr_title,dmy(REP.a)+' — '+dmy(REP.b)],[],[X.mr_tot,(j.board||{}).minutes||0],[X.mr_pl,(j.board||{}).players||0],[X.mr_ses,(j.board||{}).sessions||0],[],[X.cls,X.mr_tot+' (min)',X.mr_pl,X.mr_ses]]
      .concat((j.classes||[]).map(function(c){return [c.c,c.m,c.p,c.s]})).concat([[],['#',X.tv_c_n,X.cls,X.mr_tot+' (min)',X.mr_ses]]).concat((j.top||[]).map(function(r,k){return [k+1,r.n,r.c,r.m,r.s]})).concat([[],[X.mr_days]]).concat((j.days||[]).map(function(d){return [dmy(d.d),d.m]}));
    var csv='﻿'+rows.map(function(r){return r.map(csv1).join(',')}).join('\r\n'),a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='study-report-'+REP.a+'_'+REP.b+'.csv';document.body.appendChild(a);a.click();setTimeout(function(){a.remove()},500)}

  /* ---------- teacher praise ---------- */
  var PRE=['👏','🌟','🔥','💪','🏆','❤️'],prTo=null;
  function praiseOpen(id,name){prTo=id;var d=$('stprd');$('stprdh').textContent=X.pr_h.replace('{n}',name);
    $('stpemo').innerHTML=PRE.map(function(e,i){return '<button type="button" class="'+(i?'':'on')+'">'+e+'</button>'}).join('');
    $('stprp').innerHTML=X.pr_presets.map(function(t){return '<button type="button">'+esc(t)+'</button>'}).join('');$('stprt').value=X.pr_presets[0];
    if(d.showModal)d.showModal();else d.setAttribute('open','')}
  $('stpemo').onclick=function(e){var b=e.target.closest('button');if(!b)return;[].forEach.call(this.children,function(x){x.classList.toggle('on',x===b)})};
  $('stprp').onclick=function(e){var b=e.target.closest('button');if(b)$('stprt').value=b.textContent};
  $('stprx').onclick=function(){$('stprd').close?$('stprd').close():$('stprd').removeAttribute('open')};
  $('stprs').onclick=function(){var em=($('stpemo').querySelector('.on')||{}).textContent||'👏',tx=$('stprt').value.trim();if(!tx||!prTo)return;
    rpcA('study_praise_send',{p_to:prTo,p_emoji:em,p_body:tx}).then(function(){toast(X.pr_sent);$('stprx').click()}).catch(function(){toast(X.r_err)})};
  $('sttvb').addEventListener('click',function(e){var b=e.target.closest('button[data-pr]');if(b)praiseOpen(b.dataset.pr,b.dataset.n)});
  function praiseMine(){if(!who())return;rpcA('study_praise_mine').then(function(a){if(a&&a.length)ach('praised');a=(a||[]).filter(function(x){return x.new});if(!a.length)return;var p=$('stpr');
    p.innerHTML=a.slice(0,3).map(function(x){return '<div class="stprm"><span class="stpre1">'+esc(x.e)+'</span><div><small>'+esc(X.pr_from.replace('{n}',x.from||''))+'</small><b>'+esc(x.b)+'</b></div></div>'}).join('')+'<button type="button" class="btn p" id="stprok">'+esc(X.pr_ok)+' '+esc(a[0].e)+'</button>';
    p.hidden=false;bell('c');$('stprok').onclick=function(){p.hidden=true;rpcA('study_praise_seen').catch(function(){})}}).catch(function(){})}

  /* ---------- auto-start for permanent rooms (staff host) ---------- */
  var aut=$('strauat'),aud=$('strauds'),AU={at:'',days:31,code:''};
  aud.innerHTML=X.wd.map(function(w,i){return '<button type="button" data-b="'+i+'">'+esc(w)+'</button>'}).join('');
  function auDraw(){[].forEach.call(aud.children,function(b){b.classList.toggle('on',!!(AU.days&(1<<+b.dataset.b)))});aut.value=AU.at||''}
  aud.onclick=function(e){var b=e.target.closest('button');if(!b)return;var x=AU.days^(1<<+b.dataset.b);if(x)AU.days=x;auDraw()};
  function auLoad(c){if(AU.code===c)return;AU.code=c;rpc('study_room_auto_get',{p_code:c}).then(function(j){if(j){AU.at=j.at||'';AU.days=j.days||31;auDraw()}}).catch(function(){})}
  function auSave(at){rpcA('study_room_auto_set',{p_code:R.code,p_key:st.hk[R.code],p_at:at,p_days:AU.days}).then(function(){AU.at=at;auDraw();toast(X.au_ok)}).catch(function(){toast(X.r_err)})}
  $('strausv').onclick=function(){auSave(aut.value)};$('strauof').onclick=function(){auSave('')};
  var M0=who();if(M0&&!st.me.n&&M0.name){st.me.n=String(M0.name).slice(0,40);if(/^(5|6|7|8|9|10|11)-[A-D]$/.test(M0.cls||''))st.me.c=M0.cls;nm.value=st.me.n;cl.value=st.me.c||'';rn.value=st.me.n;rc.value=st.me.c||''}
  /* the timer open in two tabs: take over what the other one saved, or the next save here would wipe it */
  var stT=null;addEventListener('storage',function(e){if(e.key!==KEY||!e.newValue)return;clearTimeout(stT);stT=setTimeout(function(){try{var o=JSON.parse(localStorage.getItem(KEY)||'null');if(!o||typeof o!=='object')return;
    var rm=st.room,was=st.run;Object.assign(st,o);if(tab==='room')st.room=rm;if(st.run&&(!was||was.end!==st.run.end||was.p!==st.run.p))OTH=true;
    if(document.activeElement!==tk)tk.value=st.task||'';sel.value=st.cfg.s||'';markPre();stats();if(tab==='solo')draw()}catch(x){}},200)});
  markPre();stats();draw();meTxt();board();accDraw();recent();
  if(who()){pull();remLoad();tvInit();praiseMine()}else setTimeout(function(){if(who()){accDraw();pull();remLoad();tvInit();praiseMine()}},2500);
  pane(st.pane||'progress',true);
  if(!st.tour&&!hm)setTimeout(function(){if(!st.tour)tourStart()},1200);
  if(st.room)showTab('room');
  setInterval(function(){if(tab==='solo'){if(st.run&&st.run.p==null)draw()}else renderRoom();fmTick()},250);
  setInterval(function(){if(!document.hidden&&!(st.run&&st.run.p==null))board()},60000);
})();
"""


def body(i, up, subjects, classes=(), sb=("", "")):
    U = {k: (v[i] if k != "dn" else list(v[i])) for k, v in UI.items() if k not in ("how", "ben", "tips", "w_p")}
    data = json.dumps({"t": U, "subj": [{"k": str(j), "n": n[i], "c": c, "g": "school"} for j, (n, c) in enumerate(subjects)] + [{"k": k, "n": n[i], "c": c, "g": g} for k, g, c, n in EXTRA_SUBJ], "sg": [(g, SUBJ_GROUPS[g][i]) for g in ("exam", "school", "other")], "p": PRESETS, "g": GOALS, "title": NAME[i],
                       "cl": list(classes), "sb": list(sb), "lang": ("kaa", "en", "uz", "ru")[i],
                       "school": SCHOOL[i], "bd": [{"id": b[0], "e": b[1], "t": b[2], "c": b[3], "m": b[4], "n": b[5], "s": b[6], "nm": b[7][i], "d": BADGE_HOW[b[4]][i].replace("{n}", str(b[5] // 60 if b[4] == "h" else b[5])), "sd": BADGE_SECRET_HOW.get(b[4], ("",) * 4)[i]} for b in BADGES], "bc": [(k, v[i]) for k, v in BADGE_CATS], "tp": TIER_PTS, "rk": [(l, e, n[i]) for l, e, n in RANKS]}, ensure_ascii=False).replace("</", "<\\/")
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
            f'<button type="button" class="stfmb1" id="stfmo">{T("fm")}</button>'
            f'<div class="stdis" id="stdis" hidden><button type="button" class="stdisb" id="stdisb">{T("distr")}</button>'
            f'<form id="stdisf" class="stdisf" hidden><input id="stdisi" aria-label="{T("distr_ph")}" maxlength="200" placeholder="{T("distr_ph")}" autocomplete="off"><button type="submit" class="btn p">+</button></form></div>'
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
            f'<p class="stmsg" id="strmsg" role="status"></p><div class="strrecw" id="strrecw" hidden><h3>{T("r_recent")}</h3><div class="strrec" id="strrec"></div></div></div>'
            f'<div id="strmin" hidden><div class="strhead"><div class="strcodew"><small>{T("r_code")}</small><b id="strcodeb"></b></div><div><h3 id="strtitleb"></h3><small id="strhost" hidden>{T("r_host")}</small> <small id="strkept" class="strkept" hidden>{T("r_kept")}</small></div></div>'
            f'<div id="strcard" class="strin"><div class="strfx" id="strfx" aria-hidden="true"></div><div class="stringw">{rg("string2")}<div class="strt"><small id="strmode"></small><b id="strtime">25:00</b><em id="strround"></em></div></div>'
            f'<p class="strwait" id="strwait"></p><div class="stbtns" id="strctl" hidden></div></div>'
            f'<div class="strrx" id="strrx" role="group" aria-label="👍">' + "".join(f'<button type="button">{e}</button>' for e in ("👍", "🔥", "💪", "👏", "🍅")) + '</div>'
            f'<button type="button" class="stfmb1" id="strfmo">{T("fm")}</button>'
            f'<div class="strpeople"><b id="strpn"></b><div id="strpl" class="strchips"></div></div>'
            f'<div class="strtopw" id="strtopw" hidden><h3>{T("r_top")}</h3><ol class="strtop" id="strtop"></ol></div>'
            f'<label class="stwl strkeepw" id="strkeepw" hidden><input type="checkbox" id="strkeep"> {T("r_keep")}</label>'
            f'<div class="strau" id="strau" hidden><h3>{T("au_h")}</h3><p class="note">{T("au_p")}</p><div class="stremr"><input type="time" aria-label="{T("au_h")}" id="strauat" step="300"><div class="strmd" id="strauds"></div>'
            f'<button type="button" class="btn p" id="strausv">{T("au_save")}</button><button type="button" class="btn s" id="strauof">{T("au_off")}</button></div></div>'
            f'<div class="stbtns"><button type="button" class="btn s" id="strinv">{T("r_invite")}</button><button type="button" class="btn s" id="strleave">{T("r_leave")}</button><button type="button" class="btn s strdanger" id="strclose" hidden>{T("r_close")}</button></div></div></div>')
    seg = f'<div class="stseg" id="stseg" role="tablist"><button type="button" role="tab" class="on" aria-selected="true" data-v="solo">{T("solo")}</button><button type="button" role="tab" aria-selected="false" data-v="room">{T("roomtab")}</button></div>'
    goal = (f'<div class="card stgoal" id="stgoal"><div class="stgh"><h3>🎯 {T("goal_h")}</h3><div class="stgoalb" id="stgoalb" role="group" aria-label="{T("goal_set")}"></div></div>'
            f'<div class="stgoalt" id="stgoalt" aria-hidden="true"></div><div class="stgbar"><i id="stgoalbar"></i></div>'
            f'<p class="stgx"><b id="stgoalx"></b> <span id="stgoalm"></span></p><p class="stnext" id="stnext"></p></div>')
    statc = (f'<div class="card ststats"><div class="sttiles"><div><b id="sttod">0</b><span>{T("today")} · {T("min")}</span></div><div><b id="stsess">0</b><span>{T("sess")}</span></div><div><b id="stst">0</b><span>🔥 {T("streak")} · {T("days")}</span></div></div>'
             f'<h3>{T("todo_h")}</h3><ul class="sttoday" id="sttoday"></ul>'
             f'<h3>{T("week")}</h3><div class="stbars" id="stbars"></div><h3>{T("bysubj")}</h3><ul class="stsubjs" id="stsubjs"></ul>'
             f'<button type="button" class="stclr" id="stclear">{T("clear")}</button></div>')
    plan = (f'<section class="card stplan"><h2>{T("pl_h")}</h2><p class="note">{T("pl_p")}</p><ul class="stpll" id="stpll"></ul>'
            f'<select id="stpla" class="stpla" aria-label="{T("pl_add")}"></select><p class="stplx" id="stplx"></p></section>')
    heat = (f'<section class="card sthm"><div class="stbh"><h2>{T("hm_h")}</h2><small id="sthms"></small></div>'
            f'<div class="sthmbox"><div class="sthmd" id="sthmd" aria-hidden="true"></div><div class="sthmw" id="sthmw"><div class="sthmg" id="sthmg"></div></div></div>'
            f'<div class="sthml">{T("hm_less")}<i class="l0"></i><i class="l1"></i><i class="l2"></i><i class="l3"></i><i class="l4"></i>{T("hm_more")}</div></section>')
    acc = (f'<section class="card stacc" id="stacc"><h2>{T("acc_h")}</h2>'
           f'<div id="staccout"><p>{T("acc_out")}</p><a class="btn p" id="staccl" href="/portal/">{T("acc_in")}</a></div>'
           f'<div id="staccin" hidden><p class="stacn"><b id="staccn"></b><small class="stacs" id="staccs"></small></p><p class="note">🔒 {T("acc_priv")}</p>'
           f'<div class="strem" id="strem"><h3>{T("rem_h")}</h3><p class="note">{T("rem_p")}</p>'
           f'<div class="sttg" id="sttg" hidden><span>{T("tg_no")}</span> <button type="button" class="btn s" id="sttgb">✈️ {T("tg_btn")}</button><small id="sttgw" hidden>{T("tg_wait")}</small></div>'
           f'<p class="sttgok" id="sttgok" hidden>{T("tg_ok")}</p>'
           f'<div class="stremr"><select id="strmt" aria-label="{T("rem_h")}"></select><div class="strmd" id="strmd" role="group"></div><button type="button" class="btn p" id="strems">{T("rem_save")}</button></div></div></div>'
           f'<div class="stbk"><h3>{T("bk_h")}</h3><p class="note">{T("bk_p")}</p><div class="stbtns"><button type="button" class="btn s" id="stbkx">{T("bk_ex")}</button><button type="button" class="btn s" id="stbki">{T("bk_im")}</button></div>'
           f'<input type="file" id="stbkf" accept="application/json,.json" hidden></div></section>')
    tv = (f'<section class="card sttv" id="sttv" hidden><div class="stbh"><h2>{T("tv_h")}</h2><select id="sttvc" aria-label="{T("cls")}"></select></div><p class="note">{T("tv_p")}</p><div id="sttvb"></div></section>')
    inst = (f'<div class="stinst" id="stinst" hidden><span class="stini">📲</span><div><b>{T("in_h")}</b><small>{T("in_p")}</small><small id="stinios" hidden>{T("in_ios")}</small></div>'
            f'<button type="button" class="btn p" id="stinb" hidden>{T("in_btn")}</button><button type="button" class="stinl" id="stinl" aria-label="{T("in_later")}">✕</button></div>')
    fm = (f'<div class="stfm" id="stfm" hidden><button type="button" class="stfmx" id="stfmx">{T("fm_exit")}</button><div class="stfmc"><small id="stfmm"></small><b id="stfmt"></b><em id="stfmk"></em><div class="stfmd" id="stfmd"></div></div>'
          f'<button type="button" class="btn p stfmgo" id="stfmgo"></button></div>')
    exam = (f'<section class="card stexam"><h2>{T("exam_h")}</h2><div class="strow2"><label>{T("exam_n")}<input id="stexn" maxlength="40" placeholder="{T("exam_nph")}"></label>'
            f'<label>{T("exam_d")}<input id="stexd" type="date"></label></div><div id="stexo"></div></section>')
    report = (f'<section class="card streport"><h2>{T("report_h")}</h2><p class="note">{T("report_p")}</p><pre id="strep" class="strep"></pre>'
              f'<div class="stbtns"><button type="button" class="btn p" id="strepsh">📤 {T("share")}</button><button type="button" class="btn s" id="strepcp">{T("copy")}</button></div></section>')
    badges = f'<section class="card stbadges"><div class="stbh"><h2>{T("badges_h")}</h2><small id="stbadgep"></small></div><div class="stbf" id="stbf" role="group"></div><ul class="stbadgel" id="stbadgel"></ul></section>'
    chal = (f'<section class="card stch" id="stch"><div class="stchh"><span class="stchi">🏆</span><div><h2>{T("ch_h")}</h2><p class="note">{T("ch_p")}</p></div></div>'
            f'<div class="stchc" id="stchc"></div><ol class="stchl" id="stchl"></ol><div id="stchw"></div></section>')
    poster = (f'<section class="card stpo" id="stpo"><h2>{T("po_h")}</h2><p class="note">{T("po_p")}</p><div class="strow2"><label>{T("po_t")}<input id="stpot" maxlength="60" placeholder="{T("po_tph")}"></label>'
              f'<label>{T("r_code")} <small>({T("po_opt")})</small><input id="stpoc" maxlength="6" placeholder="ABC234" autocapitalize="characters"></label></div>'
              f'<div class="stpoprev" id="stpoprev"></div><div class="stbtns"><button type="button" class="btn p" id="stpop">🖨 {T("po_print")}</button></div></section>')
    rep = (f'<section class="card strp2" id="strp2"><h2>{T("mr_h")}</h2><p class="note">{T("mr_p")}</p><div class="strow2"><label>{T("mr_from")}<input id="strpa" type="date"></label><label>{T("mr_to")}<input id="strpb" type="date"></label></div>'
           f'<div class="stmq" id="strpq"></div><div class="stbtns"><button type="button" class="btn p" id="strpgo">{T("mr_make")}</button></div><div id="strpo"></div></section>')
    tabs = [("progress", "tb_prog"), ("plan", "tb_plan"), ("board", "tb_board"), ("me", "tb_me"), ("teacher", "tb_teach"), ("how", "tb_how")]
    nav = '<nav class="sttabs" id="sttabs" role="tablist">' + "".join(f'<button type="button" role="tab" data-p="{k}"{" hidden" if k == "teacher" else ""}>{T(l)}</button>' for k, l in tabs) + '</nav>'
    panes = {"progress": f'<div class="sthmwrap">{heat}</div><div class="stgrid2">{report}{badges}</div>',
             "plan": f'<div class="stgrid2">{plan}{exam}</div>',
             "board": f'{chal}BOARD',
             "me": f'{acc}',
             "teacher": f'{tv}{rep}{poster}',
             "how": f'GUIDE<p class="sttourl"><button type="button" class="btn s" id="sttourb">🧭 {T("tour_again")}</button></p>'}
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
    pz = "".join(f'<div class="stpane" data-pane="{k}" role="tabpanel" hidden>{v}</div>' for k, v in panes.items()).replace("BOARD", board).replace("GUIDE", guide)
    praise = '<div class="stpr" id="stpr" hidden></div>'
    lvup = (f'<div class="stlu" id="stlu" hidden role="dialog" aria-live="assertive"><div class="stluc"><span class="stlue" id="stlue"></span><b id="stlut"></b><p id="stlur"></p>'
            f'<button type="button" class="btn p" id="stluok">{T("lv_ok")}</button></div></div>')
    cdd = (f'<dialog class="stcd" id="stcd"><h3>🖼 {T("cd_btn")}</h3><img id="stcdimg" alt="{T("cd_btn")}"><p class="note">{T("cd_p")}</p>'
           f'<div class="stbtns"><button type="button" class="btn p" id="stcds">📤 {T("share")}</button><button type="button" class="btn s" id="stcdl">⬇ {T("cd_dl")}</button><button type="button" class="btn s" id="stcdx">✕</button></div></dialog>')
    prd = (f'<dialog class="stprd" id="stprd"><h3 id="stprdh"></h3><div class="stpemo" id="stpemo"></div><div class="stprp" id="stprp"></div>'
           f'<textarea id="stprt" aria-labelledby="stprdh" maxlength="200" rows="3"></textarea><div class="stbtns"><button type="button" class="btn p" id="stprs">{T("pr_send")}</button><button type="button" class="btn s" id="stprx">✕</button></div></dialog>')
    tour = (f'<div class="sttour" id="sttour" hidden><div class="sttspot" id="sttspot"></div><div class="sttcard" id="sttcard" role="dialog" aria-live="polite"><small id="sttn"></small><b id="stth"></b><p id="sttp"></p>'
            f'<div class="sttb"><button type="button" class="stts" id="stts">{T("tour_skip")}</button><button type="button" class="btn p" id="sttnx">{T("tour_next")}</button></div></div></div>')
    return (f'<p class="lead2">{LEAD[i]}</p>{praise}{inst}{seg}<div class="stwrap"><div class="card stmain" id="stcard">{solo}{room}</div><div class="ststack"><div class="card stlvl" id="stlvl"></div>{goal}{statc}</div></div>'
            f'{nav}<div class="stpanes">{pz}</div>{fm}{tour}{prd}{lvup}{cdd}<style id="stpocss">{POSTER_CSS}</style><style id="strpcss">{REPORT_CSS}</style><div class="sttoast" id="sttoast" role="status" aria-live="polite"></div>'
            f'<script id="stdata" type="application/json">{data}</script><script>{JS}</script>')

# ---- texts for account sync, reminders, backup, focus mode, calendar, weekly plan, install, teacher view, room extras ----
UI.update({
 "acc_h": ("☁️ Akkaunt", "☁️ Your account", "☁️ Akkaunt", "☁️ Аккаунт"),
 "acc_out": ("Portalǵa kirsańız, statistikańız hár qanday telefonda saqlanadı hám Telegram eslatpası isleydi.", "Sign in to the portal to keep your stats on any phone and get Telegram reminders.", "Portalga kirsangiz, statistikangiz istalgan telefonda saqlanadi va Telegram eslatmasi ishlaydi.", "Войдите в портал — статистика сохранится на любом телефоне и заработают напоминания в Telegram."),
 "acc_in": ("Portalǵa kiriw", "Sign in to the portal", "Portalga kirish", "Войти в портал"),
 "acc_on": ("{n} akkauntına saqlanadı", "Saved to {n}’s account", "{n} akkauntiga saqlanadi", "Сохраняется в аккаунт: {n}"),
 "acc_sync": ("Sońǵı sinxronlaw: {t}", "Last synced: {t}", "Oxirgi sinxronlash: {t}", "Синхронизировано: {t}"),
 "acc_syncing": ("Sinxronlanıp atır…", "Syncing…", "Sinxronlanmoqda…", "Синхронизация…"),
 "acc_err": ("Sinxronlaw bolmadı — keyin qayta urınamız.", "Couldn’t sync — will try again later.", "Sinxronlab bo‘lmadi — keyinroq qayta urinamiz.", "Не удалось синхронизировать — попробуем позже."),
 "acc_priv": ("Muǵallimler tek oqıw waqtıńızdı (minutlar) kóre aladı. Wazıypalar hám jazbalar tek sizde.", "Teachers can see only your study time (minutes). Your tasks and notes stay private.", "O‘qituvchilar faqat o‘qish vaqtingizni (daqiqalar) ko‘ra oladi. Vazifa va yozuvlar faqat sizda.", "Учителя видят только ваше время учёбы (минуты). Задания и заметки видны только вам."),
 "rem_h": ("🔔 Telegram eslatpası", "🔔 Telegram reminder", "🔔 Telegram eslatmasi", "🔔 Напоминание в Telegram"),
 "rem_p": ("Tańlaǵan waqıtta bot «Oqıw waqtı!» dep jazadı. Kúnlik maqset orınlanǵan bolsa, jazbaydı.", "The bot writes “Time to study!” at your time. If today’s goal is already done, it stays quiet.", "Tanlangan vaqtda bot «O‘qish vaqti!» deb yozadi. Kunlik maqsad bajarilgan bo‘lsa, yozmaydi.", "Бот напишет «Время учиться!» в выбранное время. Если цель дня уже выполнена, промолчит."),
 "rem_off": ("Óshirilgen", "Off", "O‘chiq", "Выкл"), "rem_save": ("Saqlaw", "Save", "Saqlash", "Сохранить"),
 "rem_saved": ("Eslatpa saqlandı ✓", "Reminder saved ✓", "Eslatma saqlandi ✓", "Напоминание сохранено ✓"),
 "tg_no": ("Aldın Telegramdı jalǵań:", "First connect Telegram:", "Avval Telegramni ulang:", "Сначала подключите Telegram:"),
 "tg_btn": ("Telegramdı jalǵaw", "Connect Telegram", "Telegramni ulash", "Подключить Telegram"),
 "tg_wait": ("Botta «Start» túymesin basıń, keyin bul betke qaytıń.", "Press Start in the bot, then come back to this page.", "Botda «Start» tugmasini bosing, keyin shu sahifaga qayting.", "Нажмите «Start» в боте и вернитесь на эту страницу."),
 "tg_ok": ("✅ Telegram jalǵanǵan", "✅ Telegram connected", "✅ Telegram ulangan", "✅ Telegram подключён"),
 "wd": (("Dú", "Si", "Sá", "Pi", "Ju", "Sh", "Ek"), ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"), ("Du", "Se", "Ch", "Pa", "Ju", "Sh", "Ya"), ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс")),
 "mo": (("Yan", "Fev", "Mar", "Apr", "May", "Iyn", "Iyl", "Avg", "Sen", "Okt", "Noy", "Dek"), ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
        ("Yan", "Fev", "Mar", "Apr", "May", "Iyn", "Iyl", "Avg", "Sen", "Okt", "Noy", "Dek"), ("Янв", "Фев", "Мар", "Апр", "Май", "Июн", "Июл", "Авг", "Сен", "Окт", "Ноя", "Дек")),
 "bk_h": ("💾 Rezerv nusqa", "💾 Backup", "💾 Zaxira nusxa", "💾 Резервная копия"),
 "bk_p": ("Barlıq maǵlıwmatlardı faylǵa saqlań yamasa basqa telefonǵa kóshiriń.", "Save all your data to a file, or move it to another phone.", "Barcha ma’lumotlarni faylga saqlang yoki boshqa telefonga ko‘chiring.", "Сохраните все данные в файл или перенесите на другой телефон."),
 "bk_ex": ("⬇ Faylǵa saqlaw", "⬇ Export", "⬇ Faylga saqlash", "⬇ Экспорт"), "bk_im": ("⬆ Fayldan júklew", "⬆ Import", "⬆ Fayldan yuklash", "⬆ Импорт"),
 "bk_ok": ("Maǵlıwmatlar qosıldı ✓", "Data imported ✓", "Ma’lumotlar qo‘shildi ✓", "Данные импортированы ✓"),
 "bk_bad": ("Bul fayl oqıw taymeriniki emes.", "This isn’t a study timer file.", "Bu fayl o‘qish taymeriniki emas.", "Это не файл таймера учёбы."),
 "fm": ("⛶ Dıqqat rejimi", "⛶ Focus mode", "⛶ Diqqat rejimi", "⛶ Режим фокуса"), "fm_exit": ("✕ Shıǵıw", "✕ Exit", "✕ Chiqish", "✕ Выйти"),
 "hm_h": ("📅 Oqıw kalendarı", "📅 Study calendar", "📅 O‘qish kalendari", "📅 Календарь учёбы"),
 "hm_sum": ("Sońǵı 12 ayda: {t} · eń uzın seriya: {s} kún", "Last 12 months: {t} · longest streak: {s} days", "So‘nggi 12 oyda: {t} · eng uzun seriya: {s} kun", "За 12 месяцев: {t} · самая длинная серия: {s} дн."),
 "hm_less": ("Az", "Less", "Kam", "Меньше"), "hm_more": ("Kóp", "More", "Ko‘p", "Больше"),
 "pl_h": ("🗓 Háptelik reje", "🗓 This week’s plan", "🗓 Haftalik reja", "🗓 План на неделю"),
 "pl_p": ("Hár pánge neshe pomodoro? Tamamlanǵanları ózi esaplanadı.", "How many pomodoros per subject? Finished ones are counted for you.", "Har bir fanga nechta pomodoro? Bajarilganlari o‘zi hisoblanadi.", "Сколько помидоров на каждый предмет? Выполненные считаются сами."),
 "pl_add": ("+ Pán qosıw", "+ Add subject", "+ Fan qo‘shish", "+ Добавить предмет"),
 "pl_tot": ("Jámi: {a} / {b} pomodoro ({h})", "Total: {a} of {b} pomodoros ({h})", "Jami: {a} / {b} pomodoro ({h})", "Всего: {a} из {b} помидоров ({h})"),
 "pl_empty": ("Reje bos. Pán qosıp, maqset qoyıń.", "No plan yet. Add a subject and set a target.", "Reja bo‘sh. Fan qo‘shib, maqsad qo‘ying.", "План пуст. Добавьте предмет и цель."),
 "pl_left": ("Hápte pitkenshe {d} kún — kúnine ≈{n} pomodoro.", "{d} days left this week — about {n} pomodoros a day.", "Hafta tugashiga {d} kun — kuniga ≈{n} pomodoro.", "До конца недели {d} дн. — примерно {n} помидора в день."),
 "pl_done": ("🎉 Háptelik reje orınlandı!", "🎉 Weekly plan done!", "🎉 Haftalik reja bajarildi!", "🎉 План на неделю выполнен!"),
 "in_h": ("📲 Qosımsha retinde ornatıń", "📲 Install as an app", "📲 Ilova sifatida o‘rnating", "📲 Установите как приложение"),
 "in_p": ("Taymer telefon ekranınan óz belgisi menen ashıladı.", "Open the timer from your home screen with its own icon.", "Taymer telefon ekranidan o‘z belgisi bilan ochiladi.", "Открывайте таймер с главного экрана, со своим значком."),
 "in_btn": ("Ornatıw", "Install", "O‘rnatish", "Установить"),
 "in_ios": ("iPhone: Safari'de ⬆ «Bólisiw» → «Bas ekranǵa».", "iPhone: in Safari tap ⬆ Share → “Add to Home Screen”.", "iPhone: Safari’da ⬆ «Ulashish» → «Bosh ekranga».", "iPhone: в Safari ⬆ «Поделиться» → «На экран „Домой“»."),
 "in_later": ("Keyin", "Later", "Keyinroq", "Позже"),
 "tv_h": ("👩‍🏫 Muǵallim ushın", "👩‍🏫 Teacher view", "👩‍🏫 O‘qituvchi uchun", "👩‍🏫 Для учителя"),
 "tv_p": ("Portalǵa kirgen oqıwshılardıń oqıw waqtı (sońǵı 7 kún) hám mektep boyınsha sanlar. Tek muǵallimler kóredi.", "Study time of signed-in students (last 7 days) and school-wide numbers. Only staff see this.", "Portalga kirgan o‘quvchilarning o‘qish vaqti (so‘nggi 7 kun) va maktab bo‘yicha raqamlar. Faqat o‘qituvchilar ko‘radi.", "Время учёбы вошедших учеников (7 дней) и цифры по школе. Видят только сотрудники."),
 "tv_all": ("Barlıq klasslar", "All classes", "Barcha sinflar", "Все классы"),
 "tv_c_n": ("Oqıwshı", "Student", "O‘quvchi", "Ученик"), "tv_c_t": ("Búgin", "Today", "Bugun", "Сегодня"), "tv_c_w": ("7 kún", "7 days", "7 kun", "7 дней"),
 "tv_c_d": ("Kúnler", "Days", "Kunlar", "Дни"), "tv_c_l": ("Sońǵı", "Last", "Oxirgi", "Последний"),
 "tv_none": ("Házirshe hesh bir oqıwshı akkauntqa saqlamaǵan.", "No signed-in students have synced yet.", "Hozircha hech bir o‘quvchi akkauntga saqlamagan.", "Пока ни один ученик не синхронизировал."),
 "tv_u_pl": ("Reyting qatnasıwshıları", "Leaderboard players", "Reyting ishtirokchilari", "Участники рейтинга"),
 "tv_u_h": ("Oqıw saatı", "Study hours", "O‘qish soati", "Часы учёбы"), "tv_u_s": ("Pomodorolar", "Pomodoros", "Pomodorolar", "Помидоры"),
 "tv_u_sync": ("Akkauntqa saqlaytuǵınlar", "Students syncing", "Akkauntga saqlaydiganlar", "Синхронизируют"),
 "tv_u_rem": ("Telegram eslatpaları", "Telegram reminders", "Telegram eslatmalari", "Напоминания в Telegram"),
 "tv_u_rooms": ("Bólmeler (7 kún)", "Rooms (7 days)", "Xonalar (7 kun)", "Комнаты (7 дней)"),
 "tv_week": ("usı hápte", "this week", "shu hafta", "эта неделя"), "tv_prev": ("ótken hápte: {n}", "last week: {n}", "o‘tgan hafta: {n}", "прошлая неделя: {n}"),
 "tv_cls": ("Klasslar (7 kún)", "Classes (7 days)", "Sinflar (7 kun)", "Классы (7 дней)"),
 "tv_act": ("{a} / {n} aktiv", "{a} of {n} active", "{a} / {n} faol", "{a} из {n} активны"),
 "tv_csv": ("⬇ Excel (CSV)", "⬇ Excel (CSV)", "⬇ Excel (CSV)", "⬇ Excel (CSV)"),
 "r_top": ("🏆 Bólme reytingi", "🏆 Room top", "🏆 Xona reytingi", "🏆 Лучшие в комнате"),
 "r_make_q": ("{n} bólme iyesi bolsın ba? Siz basqarıwdı joǵaltasız.", "Make {n} the host? You will lose the controls.", "{n} xona egasi bo‘lsinmi? Siz boshqaruvni yo‘qotasiz.", "Сделать {n} ведущим? Вы потеряете управление."),
 "r_make": ("Bólme iyesi etiw", "Make host", "Xona egasi qilish", "Сделать ведущим"),
 "r_handed": ("Basqarıw berildi.", "Host role handed over.", "Boshqaruv topshirildi.", "Управление передано."),
 "r_now_host": ("👑 Endi siz bólme iyesisiz!", "👑 You are now the host!", "👑 Endi siz xona egasisiz!", "👑 Теперь вы ведущий!"),
 "r_keep": ("📌 Turaqlı klass bólmesi (kod ózgermeydi)", "📌 Permanent class room (code never changes)", "📌 Doimiy sinf xonasi (kod o‘zgarmaydi)", "📌 Постоянная комната класса (код не меняется)"),
 "r_kept": ("📌 Turaqlı bólme", "📌 Permanent room", "📌 Doimiy xona", "📌 Постоянная комната"),
 "r_recent": ("Sońǵı bólmeler", "Recent rooms", "Oxirgi xonalar", "Недавние комнаты"),
})

# ---- texts for tabs, tour, class of the week, poster, report, praise, auto-start, home widget (Dec 2026, sql/50) ----
UI.update({
 "tb_prog": ("📊 Nátiyjeler", "📊 Progress", "📊 Natijalar", "📊 Прогресс"), "tb_plan": ("🗓 Reje", "🗓 Plan", "🗓 Reja", "🗓 План"),
 "tb_board": ("🏆 Reyting", "🏆 Leaderboard", "🏆 Reyting", "🏆 Рейтинг"), "tb_me": ("👤 Men", "👤 Me", "👤 Men", "👤 Я"),
 "tb_teach": ("👩‍🏫 Muǵallim", "👩‍🏫 Teacher", "👩‍🏫 O‘qituvchi", "👩‍🏫 Учитель"), "tb_how": ("❓ Qalay?", "❓ How it works", "❓ Qanday?", "❓ Как это работает"),
 "tour_next": ("Keyingi →", "Next →", "Keyingi →", "Далее →"), "tour_done": ("Baslaymız! 🍅", "Let’s go! 🍅", "Boshladik! 🍅", "Начнём! 🍅"),
 "tour_skip": ("Ótkizip jiberiw", "Skip", "O‘tkazib yuborish", "Пропустить"), "tour_again": ("Qısqa tanıstırıwdı qaytadan kóriw", "Show the quick tour again", "Qisqa tanishtiruvni qayta ko‘rish", "Показать краткий тур снова"),
 "tour": (
   (("Wazıypa jazıń", "Bul pomodoroda ne isleytuǵınıńızdı qısqa jazıń: «Matematika, 10 másele»."), ("Baslań", "25 minut tek usı wazıypa menen shuǵıllanıń. Telefondı shetke qoyıń."), ("Dem alıń", "Qońıraw shalınǵanda 5 minut dem alıń. 4 pomodorodan keyin — uzaq dem alıw."), ("Nátiyjeńizdi kóriń", "Kalendar, reje, reyting hám nıshanlar — usı bólimlerde."), ("Birge oqıń", "Klasslaslarıńız benen bir taymer menen oqıw ushın bólme ashıń.")),
   (("Write your task", "Write what you’ll do in this pomodoro, e.g. “Maths, 10 problems”."), ("Press Start", "For 25 minutes work only on that task. Put your phone away."), ("Take a break", "When the bell rings, rest for 5 minutes. After 4 pomodoros, take a long break."), ("See your progress", "Your calendar, plan, leaderboard and badges live in these tabs."), ("Study together", "Open a room to study on one timer with your classmates.")),
   (("Vazifani yozing", "Bu pomodoroda nima qilishingizni yozing: «Matematika, 10 ta misol»."), ("Boshlang", "25 daqiqa faqat shu vazifa bilan shug‘ullaning. Telefonni chetga qo‘ying."), ("Dam oling", "Qo‘ng‘iroq chalinganda 5 daqiqa dam oling. 4 pomodorodan keyin — uzun tanaffus."), ("Natijangizni ko‘ring", "Kalendar, reja, reyting va nishonlar — shu bo‘limlarda."), ("Birga o‘qing", "Sinfdoshlaringiz bilan bitta taymerda o‘qish uchun xona oching.")),
   (("Запишите задание", "Напишите, что сделаете за этот помидор: «Математика, 10 задач»."), ("Нажмите «Старт»", "25 минут занимайтесь только этим. Уберите телефон."), ("Отдыхайте", "Когда прозвенит сигнал, отдохните 5 минут. После 4 помидоров — длинный перерыв."), ("Смотрите прогресс", "Календарь, план, рейтинг и значки — в этих вкладках."), ("Учитесь вместе", "Откройте комнату, чтобы учиться по одному таймеру с одноклассниками."))),
 "ch_h": ("Hápteniń klassı", "Class of the week", "Haftaning sinfi", "Класс недели"),
 "ch_p": ("Dúyshembiden juma 18:00 ge sheyin reytingte eń kóp oqıǵan klass jeńedi.", "The class with the most leaderboard minutes from Monday to Friday 18:00 wins.", "Dushanbadan juma 18:00 gacha reytingda eng ko‘p o‘qigan sinf g‘olib bo‘ladi.", "Побеждает класс с наибольшим числом минут в рейтинге с понедельника до пятницы 18:00."),
 "ch_left": ("Juma 18:00 ge sheyin: {t}", "Until Friday 18:00: {t}", "Juma 18:00 gacha: {t}", "До пятницы 18:00: {t}"),
 "ch_done": ("Usı hápteniń jeńimpazı anıqlandı!", "This week’s winner is decided!", "Bu haftaning g‘olibi aniqlandi!", "Победитель этой недели определён!"),
 "ch_win": ("🏆 {c} — {m} · {p} oqıwshı", "🏆 {c} — {m} · {p} students", "🏆 {c} — {m} · {p} o‘quvchi", "🏆 {c} — {m} · {p} уч."),
 "ch_past": ("Aldıńǵı jeńimpazlar", "Past winners", "Oldingi g‘oliblar", "Прошлые победители"),
 "ch_none": ("Usı hápte házirshe hesh bir klass joq. Reytingke qosılıń hám klassıńızdı alǵa shıǵarıń!", "No class has started this week yet. Join the leaderboard and put your class in front!", "Bu hafta hali hech bir sinf yo‘q. Reytingga qo‘shiling va sinfingizni oldinga chiqaring!", "На этой неделе ещё нет классов. Присоединяйтесь к рейтингу и выведите класс вперёд!"),
 "ch_share": ("📣 Kanalǵa jiberiw", "📣 Share to the channel", "📣 Kanalga yuborish", "📣 Отправить в канал"),
 "ch_post": ("🏆 Hápteniń klassı: {c}!\n{p} oqıwshı {m} oqıdı.\n🥈 {c2} · 🥉 {c3}\nKelesi hápte siziń klassıńız ba? 🍅 kegeyliqm.uz/study/", "🏆 Class of the week: {c}!\n{p} students studied {m}.\n🥈 {c2} · 🥉 {c3}\nWill your class win next week? 🍅 kegeyliqm.uz/study/", "🏆 Haftaning sinfi: {c}!\n{p} o‘quvchi {m} o‘qidi.\n🥈 {c2} · 🥉 {c3}\nKeyingi hafta sizning sinfingizmi? 🍅 kegeyliqm.uz/study/", "🏆 Класс недели: {c}!\n{p} учеников занимались {m}.\n🥈 {c2} · 🥉 {c3}\nВаш класс следующий? 🍅 kegeyliqm.uz/study/"),
 "po_h": ("🖨 Klass ushın plakat", "🖨 Classroom poster", "🖨 Sinf uchun plakat", "🖨 Плакат для класса"),
 "po_p": ("QR kodlı A4 plakat: telefon menen skanerlew — taymer yamasa bólme ashıladı.", "An A4 poster with a QR code: scan it with a phone to open the timer or a room.", "QR kodli A4 plakat: telefon bilan skanerlash — taymer yoki xona ochiladi.", "Плакат A4 с QR-кодом: отсканируйте телефоном — откроется таймер или комната."),
 "po_t": ("Sarlavha", "Title", "Sarlavha", "Заголовок"), "po_tph": ("Mısalı: 10-A, birge oqıymız!", "e.g. 10-A, let’s study together!", "Masalan: 10-A, birga o‘qiymiz!", "Напр.: 10-А, учимся вместе!"),
 "po_opt": ("májbúriy emes", "optional", "ixtiyoriy", "необязательно"), "po_print": ("Basıp shıǵarıw", "Print", "Chop etish", "Печать"),
 "po_scan": ("Skanerleń hám oqıwdı baslań", "Scan and start studying", "Skanerlang va o‘qishni boshlang", "Сканируйте и начинайте учиться"),
 "po_steps": ("✍️ Wazıypa · ▶ 25 minut · ☕ 5 minut dem · 🔁 Qaytalaw", "✍️ Task · ▶ 25 min focus · ☕ 5 min break · 🔁 Repeat", "✍️ Vazifa · ▶ 25 daqiqa · ☕ 5 daqiqa dam · 🔁 Takrorlash", "✍️ Задание · ▶ 25 мин · ☕ 5 мин отдых · 🔁 Повтор"),
 "mr_h": ("📑 Direktor ushın esabat", "📑 Report for the director", "📑 Direktor uchun hisobot", "📑 Отчёт для директора"),
 "mr_p": ("Dáwirdi tańlań — klasslar, eń jaqsı 20 oqıwshı, kúnler boyınsha grafik. Basıp shıǵarıw (PDF) yamasa Excel.", "Pick a period — classes, top 20 students, a day-by-day chart. Print (PDF) or Excel.", "Davrni tanlang — sinflar, eng yaxshi 20 o‘quvchi, kunlar bo‘yicha grafik. Chop etish (PDF) yoki Excel.", "Выберите период — классы, лучшие 20 учеников, график по дням. Печать (PDF) или Excel."),
 "mr_from": ("Baslap", "From", "Dan", "С"), "mr_to": ("Sheyin", "To", "Gacha", "По"), "mr_make": ("Esabat dúziw", "Make report", "Hisobot tuzish", "Сформировать"),
 "mr_thism": ("Usı ay", "This month", "Shu oy", "Этот месяц"), "mr_lastm": ("Ótken ay", "Last month", "O‘tgan oy", "Прошлый месяц"), "mr_q": ("Usı chorek", "This term", "Shu chorak", "Эта четверть"),
 "mr_title": ("Oqıw taymeri boyınsha esabat", "Study timer report", "O‘qish taymeri bo‘yicha hisobot", "Отчёт по таймеру учёбы"),
 "mr_tot": ("Jámi oqıw waqtı", "Total study time", "Jami o‘qish vaqti", "Всего учёбы"), "mr_pl": ("Qatnasqan oqıwshılar", "Students taking part", "Qatnashgan o‘quvchilar", "Участвовали учеников"),
 "mr_ses": ("Pomodorolar", "Pomodoros", "Pomodorolar", "Помидоров"), "mr_syn": ("Akkaunttan aktiv", "Active signed-in students", "Akkauntdan faol", "Активных с аккаунтом"),
 "mr_cls": ("Klasslar boyınsha (reyting)", "By class (leaderboard)", "Sinflar bo‘yicha (reyting)", "По классам (рейтинг)"), "mr_top": ("Eń kóp oqıǵan 20 oqıwshı", "Top 20 students", "Eng ko‘p o‘qigan 20 o‘quvchi", "20 лучших учеников"),
 "mr_days": ("Kúnler boyınsha (minut)", "Minutes per day", "Kunlar bo‘yicha (daqiqa)", "Минут по дням"), "mr_wins": ("Hápteniń klassları", "Classes of the week", "Haftaning sinflari", "Классы недели"),
 "mr_note": ("Derekler: ashıq reyting (oqıwshılar ózleri qosıladı) hám portal akkauntları.", "Sources: the public leaderboard (students join themselves) and portal accounts.", "Manbalar: ochiq reyting (o‘quvchilar o‘zlari qo‘shiladi) va portal akkauntlari.", "Источники: открытый рейтинг (ученики вступают сами) и аккаунты портала."),
 "mr_print": ("🖨 Basıp shıǵarıw / PDF", "🖨 Print / PDF", "🖨 Chop etish / PDF", "🖨 Печать / PDF"),
 "mr_sign": ("Bas másláhátshi: ______________", "Head counsellor: ______________", "Bosh maslahatchi: ______________", "Главный консультант: ______________"),
 "pr_btn": ("Maqtaw", "Praise", "Maqtash", "Похвалить"), "pr_h": ("{n} ushın xabar", "Message for {n}", "{n} uchun xabar", "Сообщение для {n}"),
 "pr_presets": (("Ájayıp hápte!", "Seriyańdı dawam ettir!", "Maqsetke jettiń — maqtanaman!", "Klasstıń úlgisi bolıp atırsań!"), ("Great week!", "Keep your streak going!", "Goal reached — proud of you!", "You’re a role model for the class!"),
                ("Ajoyib hafta!", "Seriyangni davom ettir!", "Maqsadga yetding — faxrlanaman!", "Sinfga namuna bo‘lyapsan!"), ("Отличная неделя!", "Продолжай серию!", "Цель достигнута — горжусь тобой!", "Ты пример для класса!")),
 "pr_send": ("Jiberiw", "Send", "Yuborish", "Отправить"), "pr_sent": ("Jiberildi ✓ (Telegram jalǵanǵan bolsa, onda da keledi)", "Sent ✓ (also to Telegram if connected)", "Yuborildi ✓ (Telegram ulangan bo‘lsa, unga ham)", "Отправлено ✓ (и в Telegram, если подключён)"),
 "pr_from": ("{n} sizge jazdı", "{n} wrote to you", "{n} sizga yozdi", "{n} написал(а) вам"), "pr_ok": ("Raxmet!", "Thanks!", "Rahmat!", "Спасибо!"),
 "au_h": ("⏰ Avtomat baslaw", "⏰ Auto-start", "⏰ Avtomatik boshlash", "⏰ Автозапуск"),
 "au_p": ("Bólme tańlanǵan kúnleri usı waqıtta ózi baslanadı (mısalı óz betinshe tayarlıq sabaǵında).", "The room starts by itself at this time on the chosen days (e.g. at the self-study lesson).", "Xona tanlangan kunlarda shu vaqtda o‘zi boshlanadi (masalan, mustaqil tayyorgarlik darsida).", "Комната сама запускается в это время в выбранные дни (например, на самоподготовке)."),
 "au_save": ("Saqlaw", "Save", "Saqlash", "Сохранить"), "au_off": ("Óshiriw", "Turn off", "O‘chirish", "Выключить"), "au_ok": ("Saqlandı ✓", "Saved ✓", "Saqlandi ✓", "Сохранено ✓"),
 "hw_h": ("🍅 Mektep usı hápte oqıdı", "🍅 Our school studied this week", "🍅 Maktab bu hafta o‘qidi", "🍅 Школа учится на этой неделе"),
 "hw_min": ("saat oqıw", "hours of study", "soat o‘qish", "часов учёбы"), "hw_pl": ("oqıwshı", "students", "o‘quvchi", "учеников"), "hw_today": ("búgin, minut", "minutes today", "bugun, daqiqa", "минут сегодня"),
 "hw_lead": ("Aldında: {c}", "Leading: {c}", "Oldinda: {c}", "Лидирует: {c}"), "hw_last": ("Ótken hápte jeńimpazı: {c}", "Last week’s winner: {c}", "O‘tgan hafta g‘olibi: {c}", "Победитель прошлой недели: {c}"),
 "hw_go": ("Taymerdi ashıw →", "Open the timer →", "Taymerni ochish →", "Открыть таймер →"),
})


# ---- home page strip: this week's school numbers + class of the week (study_public_stats, sql/50) ----
def home_widget(i, sb, href_study):
    T = lambda k: UI[k][i]
    tx = {k: T(k) for k in ("hw_h", "hw_min", "hw_pl", "hw_today", "hw_lead", "hw_last", "hw_go", "ch_h", "ch_p")}
    js = r"""(function(){var D=__D__,b=document.getElementById('sthw');if(!b||!window.fetch)return;
fetch(D.sb[0]+'/rest/v1/rpc/study_public_stats',{method:'POST',headers:{'Content-Type':'application/json',apikey:D.sb[1],Authorization:'Bearer '+D.sb[1]},body:'{}'}).then(function(r){return r.ok?r.json():null}).then(function(j){
 if(!j||!j.week||!(j.week.minutes>0||j.winners&&j.winners.length))return;var e=function(x){return String(x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
 var h=Math.round(j.week.minutes/6)/10,cl=j.classes||[],w=(j.winners||[])[0];
 function n(id,v){var el=document.getElementById(id),t0=null;(function f(t){t0=t0||t;var p=Math.min(1,(t-t0)/900);el.textContent=Math.round(v*p*10)/10;if(p<1)requestAnimationFrame(f)})(performance.now())}
 b.querySelector('.sthwn').innerHTML='<div><b id="sthw1">0</b><span>'+e(D.t.hw_min)+'</span></div><div><b id="sthw2">0</b><span>'+e(D.t.hw_pl)+'</span></div><div><b id="sthw3">0</b><span>'+e(D.t.hw_today)+'</span></div>';
 n('sthw1',h);n('sthw2',j.week.players);n('sthw3',j.today.minutes);
 b.querySelector('.sthwc').innerHTML=(cl[0]?'<span class="lead">🏃 '+e(D.t.hw_lead.replace('{c}',cl[0].c))+'</span>':'')+(w?'<span>🏆 '+e(D.t.hw_last.replace('{c}',w.c))+'</span>':'');
 b.hidden=false}).catch(function(){})})();"""
    data = json.dumps({"t": tx, "sb": list(sb)}, ensure_ascii=False)
    return (f'<section class="band sthwb" id="sthw" hidden><div class="wrap"><div class="sthwg"><div class="sthwt"><h2>{tx["hw_h"]}</h2><div class="sthwc"></div></div>'
            f'<div class="sthwn"></div><a class="btn p" href="{href_study}">{tx["hw_go"]}</a></div></div></section><script>{js.replace("__D__", data)}</script>')

# ---- texts for badges v2, levels and the study card ----
UI.update({
 "tiers": (("Bronza", "Gúmis", "Altın", "Almaz"), ("Bronze", "Silver", "Gold", "Diamond"), ("Bronza", "Kumush", "Oltin", "Olmos"), ("Бронза", "Серебро", "Золото", "Алмаз")),
 "bd_secret": ("Jasırın nıshan — taba alasız ba?", "Secret badge — can you find it?", "Yashirin nishon — topa olasizmi?", "Секретный значок — найдёте?"),
 "badge_many": ("🏅 {n} jańa nıshan!", "🏅 {n} new badges!", "🏅 {n} ta yangi nishon!", "🏅 Новых значков: {n}!"),
 "bd_next": ("Keyingi nıshan:", "Next badge:", "Keyingi nishon:", "Следующий значок:"),
 "bd_none": ("Bul jerde házirshe nıshan joq.", "No badges here yet.", "Bu yerda hozircha nishon yo‘q.", "Здесь пока нет значков."),
 "lv_level": ("Dáreje", "Level", "Daraja", "Уровень"),
 "lv_next": ("{n}-dárejede: {r}", "At level {n}: {r}", "{n}-darajada: {r}", "На уровне {n}: {r}"),
 "lv_up": ("{n}-dáreje!", "Level {n}!", "{n}-daraja!", "Уровень {n}!"),
 "lv_rank": ("Jańa dárejeńiz: {r}", "New rank: {r}", "Yangi unvon: {r}", "Новое звание: {r}"),
 "lv_ok": ("Ájayıp! Dawam etemiz", "Awesome! Keep going", "Ajoyib! Davom etamiz", "Отлично! Продолжаем"),
 "cd_btn": ("Meniń kartam", "My study card", "Mening kartam", "Моя карточка"),
 "cd_p": ("Telegramda doslarıńız benen bólisiń — olar da qosılsın!", "Share it with your friends on Telegram — invite them to join!", "Telegramda do‘stlaringiz bilan ulashing — ular ham qo‘shilsin!", "Поделитесь с друзьями в Telegram — пусть присоединяются!"),
 "cd_dl": ("Júklep alıw", "Download", "Yuklab olish", "Скачать"),
 "cd_time": ("oqıw waqtı", "studied", "o‘qish vaqti", "учёбы"), "cd_pomo": ("pomodoro", "pomodoros", "pomodoro", "помидоров"),
 "cd_streak": ("eń uzın seriya", "best streak", "eng uzun seriya", "лучшая серия"), "cd_badges": ("nıshan", "badges", "nishon", "значков"),
 "cd_first": ("birinshi pomodorońızdı baslań!", "start your first pomodoro!", "birinchi pomodoroni boshlang!", "начните первый помидор!"),
 "cd_cta": ("Men pomodoro usılı menen oqıyman. Sen de qosıl!", "I study with the Pomodoro Technique. Join me!", "Men pomodoro usuli bilan o‘qiyman. Sen ham qo‘shil!", "Я учусь по методу Помодоро. Присоединяйся!"),
})
