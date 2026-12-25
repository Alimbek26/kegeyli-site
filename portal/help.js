// Help page (help.html, design round 3, no SQL): short answers to the questions people ask most, chosen for the
// reader's role (student, teacher, admin, parent), with a search box and quick buttons. Answers are plain text; [words](page)
// becomes a link (only to portal pages and site paths). Labels inside (L), styles help.css (prefix hlp-).
// Keep the answers true: when a page or rule changes, change its answer here too.
const $ = (id) => document.getElementById(id);
const Lx = (kaa, en, uz, ru) => ({ kaa, en, uz, ru })[LANG] ?? en;
const T = {
  h: Lx('Járdem', 'Help', 'Yordam', 'Помощь'),
  p: Lx('Portaldaǵı eń kóp beriletuǵın sorawlarǵa qısqa juwaplar.', 'Short answers to the questions people ask most about the portal.', 'Portal haqida eng ko‘p beriladigan savollarga qisqa javoblar.', 'Короткие ответы на самые частые вопросы о портале.'),
  search: Lx('Soraw izlew…', 'Search the questions…', 'Savol qidirish…', 'Поиск по вопросам…'),
  none: Lx('Bunday soraw tabılmadı.', 'No question matches that.', 'Bunday savol topilmadi.', 'Такого вопроса нет.'),
  none_h: Lx('Basqasha jazıp kóriń yamasa bizge jazıń.', 'Try other words, or write to us.', 'Boshqacha yozib ko‘ring yoki bizga yozing.', 'Попробуйте другие слова или напишите нам.'),
  quick: Lx('Tez háreketler', 'Quick actions', 'Tezkor amallar', 'Быстрые действия'),
  q_tg: Lx('Telegramdı jalǵaw', 'Connect Telegram', 'Telegramni ulash', 'Подключить Telegram'),
  q_pw: Lx('Paroldi ózgertiw', 'Change password', 'Parolni o‘zgartirish', 'Сменить пароль'),
  q_dark: Lx('Qarańǵı / jarıq reń', 'Dark / light colours', 'Qorong‘i / yorug‘ rang', 'Тёмная / светлая тема'),
  q_search: Lx('Portalda izlew', 'Search the portal', 'Portalda qidirish', 'Поиск по порталу'),
  still: Lx('Juwap tabılmadı ma?', 'Still stuck?', 'Javob topilmadimi?', 'Не нашли ответ?'),
  still_p: Lx('Mektep maslahatshısına jazıń: bul bettegi «Jazıw» túymesi arqalı.', 'Write to the school counsellor with the "Write" button on their page.', 'Maktab maslahatchisiga uning sahifasidagi «Yozish» tugmasi orqali yozing.', 'Напишите школьному консультанту кнопкой «Написать» на его странице.'),
  still_b: Lx('Maslahatshıǵa jazıw', 'Write to the counsellor', 'Maslahatchiga yozish', 'Написать консультанту'),
  g: {
    start: Lx('Baslaw', 'Getting started', 'Boshlash', 'Начало работы'),
    menu: Lx('Menyu hám betler', 'Menu and pages', 'Menyu va sahifalar', 'Меню и страницы'),
    study: Lx('Oqıw', 'Studies', 'O‘qish', 'Учёба'),
    staff: Lx('Muǵallimler ushın', 'For teachers', 'O‘qituvchilar uchun', 'Для учителей'),
    parent: Lx('Ata-analar', 'Parents', 'Ota-onalar', 'Родители'),
    account: Lx('Akkaunt hám qáwipsizlik', 'Account and safety', 'Hisob va xavfsizlik', 'Аккаунт и безопасность')
  }
};
const ALL = ['student', 'teacher', 'admin', 'parent'], STAFF = ['teacher', 'admin'];
// [group, roles, icon, question, answer]
const QA = [
  ['start', ALL, 'home', Lx('Portal degen ne?', 'What is the portal?', 'Portal nima?', 'Что такое портал?'),
    Lx('Bul mekteptiń jabıq bólimi: bahalar, sabaq kestesi, tapsırmalar, sertifikatlar, kitapxana hám basqalar. Hár kim tek óz rolina tiyisli betlerdi kóredi.',
      'It is the school’s private part of the website: grades, timetable, tasks, certificates, the library and more. Everyone sees only the pages for their role.',
      'Bu maktabning yopiq bo‘limi: baholar, dars jadvali, topshiriqlar, sertifikatlar, kutubxona va boshqalar. Har kim faqat o‘z roliga tegishli sahifalarni ko‘radi.',
      'Это закрытая часть сайта школы: оценки, расписание, задания, сертификаты, библиотека и другое. Каждый видит только страницы своей роли.')],
  ['start', ['student', 'teacher', 'admin'], 'user', Lx('Akkauntım «kútip tur» dep jazılǵan. Ne isleymen?', 'My account says "waiting". What now?', 'Hisobim «kutilmoqda» deyapti. Nima qilaman?', 'Мой аккаунт «ожидает». Что делать?'),
    Lx('Jańa akkauntlardı mektep administratorı tastıyıqlaydı. Oqıwshılar mektep kodı menen dizimnen óz atın tańlasa, akkaunt elektron pochta tastıyıqlanǵannan keyin óz-ózinen baylanadı.',
      'New accounts are approved by a school admin. Students who typed the school code and picked their name from the list are joined by themselves once the e-mail is confirmed.',
      'Yangi hisoblarni maktab administratori tasdiqlaydi. Maktab kodi bilan ro‘yxatdan o‘z ismini tanlagan o‘quvchilar e-pochta tasdiqlangach o‘zi bog‘lanadi.',
      'Новые аккаунты подтверждает администратор школы. Ученики, которые ввели код школы и выбрали своё имя, присоединяются сами после подтверждения почты.')],
  ['start', ALL, 'download', Lx('Portaldı telefonǵa qalay ornatıwǵa boladı?', 'How do I put the portal on my phone?', 'Portalni telefonga qanday o‘rnataman?', 'Как установить портал на телефон?'),
    Lx('Brauzer menyusinan «Bas ekranǵa qosıw» (iPhone: Bólisiw → Bas ekranǵa) túymesin basıń. Ata-analar beti, telefon jurnalı hám baqlaw beti óz «Ornatıw» kartasın kórsetedi.',
      'Use "Add to Home Screen" in your browser menu (iPhone: Share → Add to Home Screen). The parent page, the phone journal and lesson observation show their own "Install" card.',
      'Brauzer menyusidan «Bosh ekranga qo‘shish» (iPhone: Ulashish → Bosh ekranga) ni bosing. Ota-onalar sahifasi, telefon jurnali va kuzatuv sahifasi o‘z «O‘rnatish» kartasini ko‘rsatadi.',
      'В меню браузера выберите «На экран Домой» (iPhone: Поделиться → На экран Домой). Страница родителей, телефонный журнал и наблюдение уроков показывают свою карточку «Установить».')],
  ['menu', ALL, 'star', Lx('Kóp ashatuǵın betimdi menyunıń basına qalay qoyaman?', 'How do I keep a page I use a lot at the top of the menu?', 'Ko‘p ochadigan sahifamni menyu boshiga qanday qo‘yaman?', 'Как закрепить нужную страницу вверху меню?'),
    Lx('Keń ekranda shep menyudaǵı bettiń ústine baratuǵın juldızshanı basıń. Bet joqarıǵa shıǵadı; qayta basıw — alıp taslaydı.',
      'On a wide screen, point at the page in the left menu and press the star. The page moves to the top; press again to take it off.',
      'Keng ekranda chap menyudagi sahifa ustiga borib yulduzchani bosing. Sahifa yuqoriga chiqadi; qayta bosish — olib tashlaydi.',
      'На широком экране наведите на страницу в левом меню и нажмите звёздочку. Страница поднимется наверх; повторное нажатие — уберёт.')],
  ['menu', ALL, 'search', Lx('Kerekli betti yamasa adamdı qalay tabaman?', 'How do I find a page or a person fast?', 'Kerakli sahifa yoki odamni qanday tez topaman?', 'Как быстро найти страницу или человека?'),
    Lx('Ctrl K (Mac: ⌘K) yamasa «/» basıń, yamasa joqarıdaǵı «Izlew» túymesin basıń. Betler, oqıwshılar hám muǵallimler bir jerden izlenedi.',
      'Press Ctrl K (Mac: ⌘K) or "/", or the Search button at the top. Pages, pupils and teachers are searched in one place.',
      'Ctrl K (Mac: ⌘K) yoki «/» ni bosing yoki yuqoridagi «Qidirish» tugmasini bosing. Sahifalar, o‘quvchilar va o‘qituvchilar bir joyda qidiriladi.',
      'Нажмите Ctrl K (Mac: ⌘K) или «/», либо кнопку «Поиск» вверху. Страницы, ученики и учителя ищутся в одном месте.')],
  ['menu', ALL, 'moon', Lx('Qarańǵı reńdi qalay qosaman?', 'How do I switch on dark mode?', 'Qorong‘i rejimni qanday yoqaman?', 'Как включить тёмную тему?'),
    Lx('Joqarıdaǵı ay/kún belgisin basıń. Tańlaw usı qurılmada saqlanadı. Qaytadan qurılma boyınsha qılıw ushın: profil menyusı → «Reń: qurılma boyınsha».',
      'Press the moon/sun button at the top. The choice is kept on this device. To follow the device again: profile menu → "Colours: follow my device".',
      'Yuqoridagi oy/quyosh belgisini bosing. Tanlov shu qurilmada saqlanadi. Qurilma bo‘yicha qilish uchun: profil menyusi → «Rang: qurilma bo‘yicha».',
      'Нажмите значок луны/солнца вверху. Выбор сохраняется на этом устройстве. Чтобы снова как на устройстве: меню профиля → «Цвета: как на устройстве».')],
  ['study', ['student', 'teacher', 'admin'], 'clock', Lx('Sabaq kestesin qay jerden kóremen?', 'Where is my timetable?', 'Dars jadvalini qayerdan ko‘raman?', 'Где моё расписание?'),
    Lx('[Sabaq kestesi](timetable.html) betinde: oqıwshılar óz klasın, muǵallimler óz sabaqların kóredi; basqa klass yamasa muǵallimdi de tańlawǵa boladı. Búgingi sabaqlar bas bette de bar.',
      'On the [Timetable](timetable.html) page: students see their class, teachers their own lessons; you can pick any class or teacher. Today’s lessons are also on the dashboard.',
      '[Dars jadvali](timetable.html) sahifasida: o‘quvchilar o‘z sinfini, o‘qituvchilar o‘z darslarini ko‘radi; boshqa sinf yoki o‘qituvchini ham tanlash mumkin. Bugungi darslar bosh sahifada ham bor.',
      'На странице [Расписание](timetable.html): ученики видят свой класс, учителя — свои уроки; можно выбрать любой класс или учителя. Сегодняшние уроки есть и на главной.')],
  ['study', ALL, 'calendar', Lx('Kanikul qashan?', 'When is the next holiday?', 'Ta’til qachon?', 'Когда каникулы?'),
    Lx('[Mektep kalendarı](calendar.html) betinde: chereklikler, kanikullar, dem alıs kúnleri hám mektep ilajları.',
      'See the [School calendar](calendar.html): terms, holidays, days off and school events.',
      '[Maktab taqvimi](calendar.html) sahifasida: choraklar, ta’tillar, dam olish kunlari va maktab tadbirlari.',
      'Смотрите [Школьный календарь](calendar.html): четверти, каникулы, выходные и мероприятия школы.')],
  ['study', ['student', 'teacher', 'admin'], 'notebook', Lx('Bahalar nege jańalanbadı?', 'Why are my grades not updated yet?', 'Baholar nega yangilanmadi?', 'Почему оценки ещё не обновились?'),
    Lx('Bahalar elektron jurnaldan kúnine eki ret (14:00 hám 20:00) kóshiriledi. Muǵallimler [Jurnal](journal.html) betindegi «Jańalaw» túymesi menen tezletiwi múmkin.',
      'Grades are copied from the e-journal twice a day (14:00 and 20:00). Teachers can speed it up with "Refresh" on the [Journal](journal.html) page.',
      'Baholar elektron jurnaldan kuniga ikki marta (14:00 va 20:00) ko‘chiriladi. O‘qituvchilar [Jurnal](journal.html) sahifasidagi «Yangilash» bilan tezlashtirishi mumkin.',
      'Оценки копируются из электронного журнала два раза в день (14:00 и 20:00). Учителя могут ускорить кнопкой «Обновить» на странице [Журнал](journal.html).')],
  ['staff', STAFF, 'family', Lx('Ata-anaǵa kodtı qalay beremen?', 'How do I give a parent their code?', 'Ota-onaga kodni qanday beraman?', 'Как дать родителю код?'),
    Lx('[Ata-analar](parents.html) betinde klasstı tańlań: bir oqıwshı ushın «Kod jasaw» yamasa pútkil klass ushın «Pútkil klass ushın kodlar» (bir paraq basıp shıǵarıladı). Kod bir ret isleydi, 14 kún jaramlı.',
      'On the [Parents](parents.html) page pick the class: "Make a code" for one pupil, or "Codes for the whole class" (one printed sheet). A code works once, for 14 days.',
      '[Ota-onalar](parents.html) sahifasida sinfni tanlang: bitta o‘quvchi uchun «Kod yaratish» yoki butun sinf uchun «Butun sinf uchun kodlar» (bitta varaq chop etiladi). Kod bir marta, 14 kun ishlaydi.',
      'На странице [Родители](parents.html) выберите класс: «Создать код» для одного ученика или «Коды для всего класса» (один лист для печати). Код действует один раз, 14 дней.')],
  ['staff', STAFF, 'calOff', Lx('Ata-ananıń sebep arzasına qay jerden juwap beremen?', 'Where do I answer a parent’s absence request?', 'Ota-onaning sabab arizasiga qayerdan javob beraman?', 'Где ответить на заявку родителя об отсутствии?'),
    Lx('[Kelmew arzaları](absence-desk.html) betinde (klass basshıları óz klasın kóredi). Jańa arza bolsa, menyuda san shıǵadı, Telegram arqalı da xabar keledi.',
      'On the [Absence requests](absence-desk.html) page (class teachers see their own class). A new request shows a number in the menu and also comes by Telegram.',
      '[Kelmaslik arizalari](absence-desk.html) sahifasida (sinf rahbarlari o‘z sinfini ko‘radi). Yangi ariza bo‘lsa, menyuda raqam chiqadi va Telegram orqali ham xabar keladi.',
      'На странице [Заявки об отсутствии](absence-desk.html) (классные руководители видят свой класс). О новой заявке сообщит число в меню и Telegram.')],
  ['staff', STAFF, 'edit', Lx('Telefon jurnalı degen ne?', 'What is the phone journal?', 'Telefon jurnali nima?', 'Что такое телефонный журнал?'),
    Lx('Telefonnan PIIMA jurnalına baha qoyıw ushın bólek bet ([Telefon jurnalı](ejournal.html)). PIIMA login hám parolińiz benen kiresiz; parol saqlanbaydı.',
      'A separate page to put grades into the PIIMA journal from your phone ([Phone journal](ejournal.html)). Sign in with your PIIMA login and password; the password is never kept.',
      'Telefondan PIIMA jurnaliga baho qo‘yish uchun alohida sahifa ([Telefon jurnali](ejournal.html)). PIIMA login va parolingiz bilan kirasiz; parol saqlanmaydi.',
      'Отдельная страница, чтобы ставить оценки в журнал PIIMA с телефона ([Телефонный журнал](ejournal.html)). Вход по логину и паролю PIIMA; пароль не сохраняется.')],
  ['parent', ['parent', 'teacher', 'admin'], 'key', Lx('Ata-ana retinde qalay kiremen?', 'How do I sign in as a parent?', 'Ota-ona sifatida qanday kiraman?', 'Как войти родителю?'),
    Lx('[Ata-analar beti](parent.html) arqalı bir ret dizimnen ótesiz (e-pochta + parol), keyin klass basshısınan alǵan kodtı jazasız. Siz tek óz balańızdıń bahaların, NB hám úy tapsırmaların kóresiz.',
      'Register once on the [parents’ page](parent.html) (e-mail + password), then type the code from the class teacher. You see only your own child’s grades, absences and homework.',
      '[Ota-onalar sahifasi](parent.html) orqali bir marta ro‘yxatdan o‘tasiz (e-pochta + parol), keyin sinf rahbaridan olgan kodni yozasiz. Faqat o‘z farzandingizning baholari, NB va uy vazifalarini ko‘rasiz.',
      'Один раз зарегистрируйтесь на [странице родителей](parent.html) (почта + пароль), затем введите код от классного руководителя. Видны только оценки, пропуски и домашние задания своего ребёнка.')],
  ['account', ALL, 'send', Lx('Xabarlardı Telegramǵa qalay alaman?', 'How do I get notices on Telegram?', 'Xabarlarni Telegramga qanday olaman?', 'Как получать уведомления в Telegram?'),
    Lx('[Profil](profile.html#notify) → «Xabarlar» → «Telegramdı jalǵaw». Bot ashıladı, «Start» basıń. Qaysı xabarlar keletuǵının sol jerde tańlaysız.',
      'Open [Profile](profile.html#notify) → "Notifications" → "Connect Telegram". The bot opens: press Start. Choose there which notices you get.',
      '[Profil](profile.html#notify) → «Xabarlar» → «Telegramni ulash». Bot ochiladi, «Start» ni bosing. Qaysi xabarlar kelishini o‘sha yerda tanlaysiz.',
      'Откройте [Профиль](profile.html#notify) → «Уведомления» → «Подключить Telegram». Откроется бот — нажмите Start. Там же выберите, какие уведомления получать.')],
  ['account', ALL, 'key', Lx('Paroldi umıttım.', 'I forgot my password.', 'Parolni unutdim.', 'Я забыл пароль.'),
    Lx('Kiriw betinde «Paroldi umıttıńız ba?» basıń — e-pochtańızǵa silteme keledi. Xat kelmese, spam papkasın kóriń yamasa administratordan waqıtsha parol sorań.',
      'On the sign-in page press "Forgot your password?" — a link comes to your e-mail. No e-mail? Check spam, or ask an admin for a temporary password.',
      'Kirish sahifasida «Parolni unutdingizmi?» ni bosing — e-pochtangizga havola keladi. Xat kelmasa, spam papkasini ko‘ring yoki administratordan vaqtinchalik parol so‘rang.',
      'На странице входа нажмите «Забыли пароль?» — на почту придёт ссылка. Письма нет? Проверьте спам или попросите у администратора временный пароль.')],
  ['account', ALL, 'shield', Lx('Meniń maǵlıwmatlarımdı kim kóredi?', 'Who can see my information?', 'Ma’lumotlarimni kim ko‘radi?', 'Кто видит мои данные?'),
    Lx('Hár bir bet ushın qaǵıydalar maǵlıwmatlar bazasında: oqıwshı tek óziniń, ata-ana tek óz balasınıń, muǵallim óz klasınıń maǵlıwmatların kóredi. Telegram xabarlarında atlar hám bahalar jazılmaydı (ata-analardıń keshki xabarınan basqa).',
      'The rules for every page live in the database: a student sees only their own data, a parent only their own child’s, a teacher their own class. Telegram notices carry no names or grades (except the parents’ own evening message).',
      'Har bir sahifa qoidalari ma’lumotlar bazasida: o‘quvchi faqat o‘zinikini, ota-ona faqat o‘z farzandinikini, o‘qituvchi o‘z sinfinikini ko‘radi. Telegram xabarlarida ism va baholar yozilmaydi (ota-onalarning kechki xabaridan tashqari).',
      'Правила каждой страницы хранятся в базе данных: ученик видит только своё, родитель — своего ребёнка, учитель — свой класс. В уведомлениях Telegram нет имён и оценок (кроме вечернего сообщения родителям).')]
];
const link = (s) => esc(s).replace(/\[([^\]]+)\]\(([a-z0-9#=._/-]+)\)/gi, (_, a, h) => `<a href="${h}">${a}</a>`);
let ROLE = 'student', Q = '';

(async () => {
  const ME = await getMe();
  if (!ME) return location.replace('index.html');
  ROLE = ALL.includes(ME.profile.role) ? ME.profile.role : 'student';
  fillUser(ME.profile, ME.user);
  if (isMember(ME.profile)) $('nav').innerHTML = navHtml('hlp_title', ME.profile);
  draw();
})();

function draw() {
  const words = Q.toLowerCase().split(/\s+/).filter(Boolean);
  const mine = QA.filter(x => x[1].includes(ROLE));
  const hits = mine.filter(x => !words.length || words.every(w => (x[3] + ' ' + x[4]).toLowerCase().includes(w)));
  const groups = [...new Set(hits.map(x => x[0]))];
  $('view').innerHTML = `<section class="hlp-hero"><span class="hlp-ic">${icon('help', 30)}</span><div><h1>${esc(T.h)}</h1><p>${esc(T.p)}</p>
      <label class="hlp-q">${icon('search', 18)}<input id="hlpQ" type="search" placeholder="${esc(T.search)}" value="${esc(Q)}" autocomplete="off"></label></div></section>
    <div class="hlp-quick" aria-label="${esc(T.quick)}">
      <a href="profile.html#notify">${icon('send', 18)}<span>${esc(T.q_tg)}</span></a>
      <a href="profile.html#security">${icon('key', 18)}<span>${esc(T.q_pw)}</span></a>
      <button type="button" class="thm-quick">${icon('moon', 18)}<span>${esc(T.q_dark)}</span></button>
      <button type="button" class="gs-quick">${icon('search', 18)}<span>${esc(T.q_search)}</span></button></div>
    ${hits.length ? groups.map(g => `<section class="card mt hlp-g"><h2>${esc(T.g[g])}</h2>
      ${hits.filter(x => x[0] === g).map(x => `<details class="hlp-i"${words.length ? ' open' : ''}><summary><span class="hlp-qi">${icon(x[2], 17)}</span><span>${esc(x[3])}</span>${icon('chevDown', 18)}</summary><p>${link(x[4])}</p></details>`).join('')}</section>`).join('')
      : `<section class="card mt">${emptyState('search', T.none, { hint: T.none_h })}</section>`}
    <section class="card mt hlp-still"><span class="hlp-ic sm">${icon('chat', 22)}</span><div><h2>${esc(T.still)}</h2><p class="muted">${esc(T.still_p)}</p></div>
      <a class="btn" href="teacher.html?a=alimbek-jumamuratov">${esc(T.still_b)}</a></section>`;
}
document.addEventListener('input', (e) => { if (e.target.id === 'hlpQ') { Q = e.target.value; const at = e.target.selectionStart; draw(); const q = $('hlpQ'); q.focus(); q.setSelectionRange(at, at); } });
document.addEventListener('click', (e) => {
  if (e.target.closest('.thm-quick')) setTheme(themeNow() === 'dark' ? 'light' : 'dark');
  if (e.target.closest('.gs-quick')) { if (typeof gsOpen === 'function') gsOpen(); }
});
