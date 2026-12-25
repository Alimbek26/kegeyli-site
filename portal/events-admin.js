/* =====================================================================
   Admin → Events: create events, see who signed up, check people in,
   manage questions. Public page: kegeyliqm.uz/events/  (SQL: sql/08-events.sql)
   ===================================================================== */
Object.assign(TR, {
  ev_tab: L('Ilajlar', 'Events', 'Tadbirlar', 'Мероприятия'),
  ev_h: L('Ilajlar hám jazılıw', 'Events & sign-ups', 'Tadbirlar va ro‘yxat', 'Мероприятия и запись'),
  ev_note: L('Bul jerde jaratılǵan ilaj saytta (kegeyliqm.uz/events) birden kórinedi. «Qaralama» halatındaǵı ilajdı tek siz kóresiz.', 'Events you create here appear on the website (kegeyliqm.uz/events) at once. Drafts are visible only to staff.', 'Bu yerda yaratilgan tadbir saytda (kegeyliqm.uz/events) darhol ko‘rinadi. «Qoralama» holatidagi tadbirni faqat xodimlar ko‘radi.', 'Созданные здесь мероприятия сразу появляются на сайте (kegeyliqm.uz/events). Черновики видят только сотрудники.'),
  ev_new: L('Jańa ilaj', 'New event', 'Yangi tadbir', 'Новое мероприятие'),
  ev_none: L('Ele ilaj joq. «Jańa ilaj» túymesin basıń.', 'No events yet. Press “New event”.', 'Hali tadbir yo‘q. «Yangi tadbir» tugmasini bosing.', 'Мероприятий пока нет. Нажмите «Новое мероприятие».'),
  ev_s_draft: L('Qaralama', 'Draft', 'Qoralama', 'Черновик'), ev_s_open: L('Jazılıw ashıq', 'Open', 'Ro‘yxat ochiq', 'Запись открыта'),
  ev_s_closed: L('Jazılıw jabıq', 'Closed', 'Ro‘yxat yopiq', 'Запись закрыта'), ev_s_cancelled: L('Biykar etildi', 'Cancelled', 'Bekor qilindi', 'Отменено'),
  ev_tba: L('Sánesi belgisiz', 'Date TBA', 'Sanasi noma’lum', 'Дата не указана'),
  ev_going: L('jazıldı', 'going', 'yozildi', 'записано'), ev_wait: L('kútiwde', 'waiting', 'kutmoqda', 'в ожидании'),
  ev_in: L('keldi', 'checked in', 'keldi', 'пришли'), ev_qs: L('soraw', 'questions', 'savol', 'вопросов'),
  ev_regs: L('Jazılǵanlar', 'Sign-ups', 'Yozilganlar', 'Записавшиеся'), ev_questions: L('Sorawlar', 'Questions', 'Savollar', 'Вопросы'),
  ev_open_page: L('Saytta ashıw', 'Open on site', 'Saytda ochish', 'Открыть на сайте'), ev_copy: L('Siltemeni kóshiriw', 'Copy link', 'Havolani nusxalash', 'Копировать ссылку'),
  ev_copied: L('Silteme kóshirildi', 'Link copied', 'Havola nusxalandi', 'Ссылка скопирована'),
  ev_edit_h: L('Ilajdı ózgertiw', 'Edit event', 'Tadbirni tahrirlash', 'Изменить мероприятие'),
  ev_text_h: L('Tekst', 'Text', 'Matn', 'Текст'),
  ev_text_note: L('Qaraqalpaqsha májbúriy. Basqa tillerdi toltırmasańız, qaraqalpaqsha kórsetiledi.', 'Karakalpak is required. Empty languages show the Karakalpak text.', 'Qoraqalpoqcha majburiy. Boshqa tillarni to‘ldirmasangiz, qoraqalpoqcha ko‘rsatiladi.', 'Каракалпакский обязателен. Пустые языки показывают каракалпакский текст.'),
  ev_title: L('Atı', 'Title', 'Nomi', 'Название'), ev_summary: L('Qısqasha (1–2 gáp)', 'Short summary (1–2 sentences)', 'Qisqacha (1–2 gap)', 'Кратко (1–2 предложения)'),
  ev_body: L('Tolıq maǵlıwmat', 'Full description', 'To‘liq ma’lumot', 'Подробное описание'),
  ev_when_h: L('Waqtı hám ornı', 'Time & place', 'Vaqti va joyi', 'Время и место'),
  ev_start: L('Baslanıwı', 'Starts', 'Boshlanishi', 'Начало'), ev_end: L('Tamamlanıwı', 'Ends', 'Tugashi', 'Окончание'),
  ev_nodate: L('Sánesi ele anıq emes', 'Date not fixed yet', 'Sanasi hali aniq emas', 'Дата ещё не известна'),
  ev_datenote: L('Sáne haqqında jazıw (mısalı: «18-dekabrǵa shekem»)', 'Date note (e.g. “Before 18 December”)', 'Sana haqida yozuv (masalan: «18-dekabrgacha»)', 'Пометка о дате (напр. «До 18 декабря»)'),
  ev_place: L('Orın (xana, mánzil)', 'Place (room, address)', 'Joy (xona, manzil)', 'Место (кабинет, адрес)'),
  ev_online: L('Onlayn ilaj', 'Online event', 'Onlayn tadbir', 'Онлайн-мероприятие'),
  ev_join: L('Qosılıw siltemesi (Zoom, Meet…) — tek jazılǵanlar kóredi', 'Join link (Zoom, Meet…) — only people who signed up see it', 'Qo‘shilish havolasi (Zoom, Meet…) — faqat yozilganlar ko‘radi', 'Ссылка (Zoom, Meet…) — видят только записавшиеся'),
  ev_speaker: L('Spiker', 'Speaker', 'Spiker', 'Спикер'),
  ev_org: L('Shólkemlestiriwshi *', 'Organizer *', 'Tashkilotchi *', 'Организатор *'),
  ev_org_url: L('Shólkemlestiriwshi profili (silteme)', 'Organizer’s profile (link)', 'Tashkilotchi profili (havola)', 'Профиль организатора (ссылка)'),
  ev_spk_url: L('Spiker profili (silteme)', 'Speaker’s profile (link)', 'Spiker profili (havola)', 'Профиль спикера (ссылка)'),
  ev_url_note: L('Sayttaǵı bet: mısalı leadership/alimbek-jumamuratov/ (til papkası óz-ózinen qosıladı) yamasa https:// penen tolıq mánzil.', 'A page on the site, e.g. leadership/alimbek-jumamuratov/ (the language folder is added automatically), or a full https:// address.', 'Saytdagi sahifa: masalan leadership/alimbek-jumamuratov/ (til papkasi avtomatik qo‘shiladi) yoki https:// bilan to‘liq manzil.', 'Страница сайта, например leadership/alimbek-jumamuratov/ (папка языка добавляется сама), или полный адрес с https://.'),
  ev_e_org: L('Shólkemlestiriwshiniń atın jazıń.', 'Enter the organizer’s name.', 'Tashkilotchi nomini yozing.', 'Укажите организатора.'),
  ev_e_url: L('Silteme durıs emes: sayttaǵı bet (mısalı leadership/alimbek-jumamuratov/) yamasa https:// menen baslanıwı kerek.', 'Link is not valid: use a site page (e.g. leadership/alimbek-jumamuratov/) or an address starting with https://.', 'Havola noto‘g‘ri: saytdagi sahifa (masalan leadership/alimbek-jumamuratov/) yoki https:// bilan boshlanishi kerak.', 'Неверная ссылка: страница сайта (например leadership/alimbek-jumamuratov/) или адрес, начинающийся с https://.'),
  ev_reg_h: L('Jazılıw', 'Sign-up', 'Ro‘yxat', 'Запись'),
  ev_audience: L('Kimler jazıla aladı', 'Who can sign up', 'Kimlar yozila oladi', 'Кто может записаться'),
  ev_cap: L('Orın sanı (bos = sheksiz)', 'Seats (empty = unlimited)', 'Joylar soni (bo‘sh = cheksiz)', 'Мест (пусто = без ограничений)'),
  ev_waitlist: L('Orın tawsılsa kútiw dizimi', 'Waiting list when full', 'Joy tugasa kutish ro‘yxati', 'Лист ожидания, если мест нет'),
  ev_deadline: L('Jazılıw jabılatuǵın waqıt', 'Registration closes', 'Ro‘yxat yopiladigan vaqt', 'Запись закрывается'),
  ev_askclass: L('Oqıwshınan klassın soraw', 'Ask students for their class', 'O‘quvchidan sinfini so‘rash', 'Спрашивать класс у учеников'),
  ev_askphone: L('Telefon soraw (májbúriy emes)', 'Ask for a phone (optional)', 'Telefon so‘rash (ixtiyoriy)', 'Спрашивать телефон (необязательно)'),
  ev_qon: L('Spikerge sorawlar qabıl etiw', 'Collect questions for the speaker', 'Spikerga savollar qabul qilish', 'Собирать вопросы спикеру'),
  ev_qpub: L('Sorawlardı saytta kórsetiw (dawıs beriw menen)', 'Show questions on the site (with voting)', 'Savollarni saytda ko‘rsatish (ovoz berish bilan)', 'Показывать вопросы на сайте (с голосованием)'),
  ev_look_h: L('Kórinisi hám halatı', 'Look & status', 'Ko‘rinishi va holati', 'Вид и статус'),
  ev_color: L('Reńi', 'Colour', 'Rangi', 'Цвет'), ev_cover: L('Súwret (photos/ papkasındaǵı fayl, májbúriy emes)', 'Photo (file in photos/, optional)', 'Rasm (photos/ papkasidagi fayl, ixtiyoriy)', 'Фото (файл в photos/, необязательно)'),
  ev_slug: L('Silteme atı (latın hárip, sıza)', 'Link name (latin letters, dashes)', 'Havola nomi (lotin harf, chiziqcha)', 'Имя ссылки (латиница, дефисы)'),
  ev_status: L('Halatı', 'Status', 'Holati', 'Статус'),
  ev_saved: L('Ilaj saqlandı', 'Event saved', 'Tadbir saqlandi', 'Мероприятие сохранено'),
  ev_del_q: L('Bul ilajdı, barlıq jazılǵanlar hám sorawlar menen birge óshiresiz be? Bunı qaytarıp bolmaydı.', 'Delete this event together with all sign-ups and questions? This cannot be undone.', 'Bu tadbirni barcha yozilganlar va savollar bilan birga o‘chirasizmi? Buni qaytarib bo‘lmaydi.', 'Удалить мероприятие вместе со всеми записями и вопросами? Это нельзя отменить.'),
  ev_deleted: L('Ilaj óshirildi', 'Event deleted', 'Tadbir o‘chirildi', 'Мероприятие удалено'),
  ev_e_title: L('Qaraqalpaqsha atın jazıń.', 'Enter the Karakalpak title.', 'Qoraqalpoqcha nomini yozing.', 'Введите название на каракалпакском.'),
  ev_e_slug: L('Silteme atı bánt yamasa nadurıs.', 'This link name is taken or invalid.', 'Bu havola nomi band yoki noto‘g‘ri.', 'Это имя ссылки занято или неверно.'),
  ev_e_end: L('Tamamlanıw waqtı baslanıwdan keyin bolıwı kerek.', 'The end must be after the start.', 'Tugash vaqti boshlanishdan keyin bo‘lishi kerak.', 'Окончание должно быть позже начала.'),
  ev_back: L('Ilajlarǵa qaytıw', 'Back to events', 'Tadbirlarga qaytish', 'К мероприятиям'),
  ev_checkin: L('Kiriwdi belgilew', 'Check-in', 'Kirishni belgilash', 'Отметка входа'),
  ev_checkin_ph: L('Bilet kodı, mısalı ABC234', 'Ticket code, e.g. ABC234', 'Chipta kodi, masalan ABC234', 'Код билета, напр. ABC234'),
  ev_checkin_btn: L('Belgilew', 'Check in', 'Belgilash', 'Отметить'),
  ev_checked: L('{x} — keldi ✓', '{x} — checked in ✓', '{x} — keldi ✓', '{x} — отмечен ✓'),
  ev_nf: L('Bunday bilet tabılmadı', 'Ticket not found', 'Bunday chipta topilmadi', 'Билет не найден'),
  ev_search: L('Atı yamasa kod boyınsha izlew…', 'Search by name or code…', 'Ism yoki kod bo‘yicha izlash…', 'Поиск по имени или коду…'),
  ev_all: L('Barlıǵı', 'All', 'Hammasi', 'Все'), ev_f_going: L('Jazılǵan', 'Going', 'Yozilgan', 'Записаны'), ev_f_wait: L('Kútiwde', 'Waiting', 'Kutmoqda', 'Ожидают'),
  ev_f_in: L('Keldi', 'Checked in', 'Keldi', 'Пришли'), ev_f_cx: L('Biykar etken', 'Cancelled', 'Bekor qilgan', 'Отменили'),
  ev_csv: L('Excel ushın júklew (CSV)', 'Download for Excel (CSV)', 'Excel uchun yuklash (CSV)', 'Скачать для Excel (CSV)'),
  ev_print: L('Dizimdi basıw', 'Print list', 'Ro‘yxatni chop etish', 'Печать списка'),
  ev_grades: L('Qaysı klasslar (hesh biri tańlanbasa — barlıǵı)', 'Which grades (none ticked = all)', 'Qaysi sinflar (hech biri tanlanmasa — hammasi)', 'Какие классы (ничего не отмечено = все)'),
  ev_arrive: L('Keliw waqtı haqqında eskertiw (mısalı: «13:30 ǵa shekem keliń»)', 'Arrival note (e.g. “Be in the hall by 13:30”)', 'Kelish vaqti haqida eslatma (masalan: «13:30 gacha keling»)', 'Пометка о приходе (напр. «Приходите к 13:30»)'),
  ev_classes: L('klass', 'classes', 'sinf', 'классов'),
  ev_col_name: L('Atı', 'Name', 'Ismi', 'Имя'), ev_col_who: L('Klass / kim', 'Class / role', 'Sinf / kim', 'Класс / роль'),
  ev_col_phone: L('Telefon', 'Phone', 'Telefon', 'Телефон'), ev_col_time: L('Jazılǵan waqtı', 'Signed up', 'Yozilgan vaqti', 'Записался'),
  ev_col_status: L('Halatı', 'Status', 'Holati', 'Статус'), ev_col_in: L('Keldi', 'Here', 'Keldi', 'Пришёл'),
  ev_r_student: L('Oqıwshı', 'Student', 'O‘quvchi', 'Ученик'), ev_r_parent: L('Ata-ana', 'Parent', 'Ota-ona', 'Родитель'), ev_r_teacher: L('Muǵallim', 'Teacher', 'O‘qituvchi', 'Учитель'), ev_r_guest: L('Miyman', 'Guest', 'Mehmon', 'Гость'),
  ev_st_going: L('Jazıldı', 'Going', 'Yozildi', 'Записан'), ev_st_waitlist: L('Kútiwde', 'Waiting', 'Kutmoqda', 'Ожидает'), ev_st_cancelled: L('Biykar', 'Cancelled', 'Bekor', 'Отменил'),
  ev_promote: L('Orın beriw', 'Give a seat', 'Joy berish', 'Дать место'), ev_cancel_reg: L('Biykar etiw', 'Cancel', 'Bekor qilish', 'Отменить'),
  ev_cancel_reg_q: L('Bul adamnıń jazılıwın biykar etesiz be?', 'Cancel this person’s sign-up?', 'Bu odamning yozilishini bekor qilasizmi?', 'Отменить запись этого человека?'),
  ev_noregs: L('Ele hesh kim jazılmadı.', 'Nobody has signed up yet.', 'Hali hech kim yozilmadi.', 'Пока никто не записался.'),
  ev_q_copy: L('Barlıq sorawlardı kóshiriw', 'Copy all questions', 'Barcha savollarni nusxalash', 'Скопировать все вопросы'),
  ev_q_copied: L('Sorawlar kóshirildi — xatqa qoyıń', 'Questions copied — paste them into your letter', 'Savollar nusxalandi — xatga qo‘ying', 'Вопросы скопированы — вставьте в письмо'),
  ev_q_answered: L('Juwap berildi', 'Answered', 'Javob berildi', 'Отвечен'), ev_q_hide: L('Jasırıw', 'Hide', 'Yashirish', 'Скрыть'), ev_q_show: L('Kórsetiw', 'Show', 'Ko‘rsatish', 'Показать'),
  ev_q_none: L('Ele soraw joq.', 'No questions yet.', 'Hali savol yo‘q.', 'Вопросов пока нет.'),
  ev_q_votes: L('dawıs', 'votes', 'ovoz', 'голосов'), ev_q_hidden: L('jasırılǵan', 'hidden', 'yashirilgan', 'скрыт'),
  ev_dup: L('Nusqasın jaratıw', 'Duplicate', 'Nusxasini yaratish', 'Дублировать'),
  ev_a_students: L('Oqıwshılar', 'Students', 'O‘quvchilar', 'Ученики'), ev_a_parents: L('Ata-analar', 'Parents', 'Ota-onalar', 'Родители'),
  ev_a_teachers: L('Muǵallimler', 'Teachers', 'O‘qituvchilar', 'Учителя'), ev_a_guests: L('Miymanlar', 'Guests', 'Mehmonlar', 'Гости')
});

(() => {
  const SITE = 'https://kegeyliqm.uz/events/';
  const LANGS4 = ['kaa', 'en', 'uz', 'ru'];
  const COLORS = ['#353E81', '#0b5f78', '#0f766e', '#15803d', '#c2410c', '#be185d', '#7c3aed', '#a3202c'];
  const AUD = ['students', 'parents', 'teachers', 'guests'];
  let EVS = [], CUR = null, REGS = [], QS = [], VIEW = 'list', RF = 'all', EDIT = null, TLANG = 'kaa';
  const $ = (id) => document.getElementById(id);
  const tr = (o) => (o && (o[LANG] || o.kaa || o.en)) || '';
  const pad = (n) => String(n).padStart(2, '0');
  const toLocal = (iso) => { if (!iso) return ''; const d = new Date(iso); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`; };
  const fromLocal = (v) => (v ? new Date(v).toISOString() : null);
  const slugify = (s) => String(s || '').toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '').replace(/[ʻʼ‘’'`]/g, '')
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 50) || 'event';
  const evDate = (e) => (e.starts_at ? fmtDateTime(e.starts_at) + (e.ends_at ? '–' + new Date(e.ends_at).toTimeString().slice(0, 5) : '') : (tr(e.date_note) || t('ev_tba')));

  /* ---------- tab + panel (added to the page) ---------- */
  const tabs = $('tabs'), anchor = document.querySelector('[data-tab=comments]');
  const tab = document.createElement('a');
  tab.href = '#events'; tab.dataset.tab = 'events';
  tab.innerHTML = `${icon('calendar', 17)} <span>${esc(t('ev_tab'))}</span>`;
  tabs.insertBefore(tab, anchor);
  const panel = document.createElement('section');
  panel.dataset.panel = 'events'; panel.hidden = true;
  panel.innerHTML = `<div class="card"><div id="evBox"></div></div>`;
  document.querySelector('[data-panel=comments]').before(panel);
  const dlg = document.createElement('dialog');
  dlg.id = 'evDlg'; dlg.className = 'ev-dlg';
  document.body.appendChild(dlg);
  if (location.hash === '#events') { document.querySelectorAll('[data-panel]').forEach(p => p.hidden = p.dataset.panel !== 'events'); document.querySelectorAll('[data-tab]').forEach(a => a.classList.toggle('active', a.dataset.tab === 'events')); }
  const box = $('evBox');

  /* ---------- load ---------- */
  async function loadEvents() {
    const { data, error } = await sb.from('events').select('*').order('created_at', { ascending: false });
    if (error) { box.innerHTML = emptyState('x', niceError(error)); return; }
    EVS = data || [];
    const ids = EVS.map(e => e.id);
    const counts = {};
    if (ids.length) {
      const [{ data: regs }, { data: qs }] = await Promise.all([
        fetchAll(() => sb.from('event_regs').select('event_id,status,checked_in_at').in('event_id', ids).order('id')),
        fetchAll(() => sb.from('event_questions').select('event_id,hidden').in('event_id', ids).order('id'))]);
      (regs || []).forEach(r => { const c = counts[r.event_id] ||= { going: 0, waitlist: 0, cancelled: 0, in: 0, q: 0 }; c[r.status]++; if (r.checked_in_at && r.status !== 'cancelled') c.in++; });
      (qs || []).forEach(q => { const c = counts[q.event_id] ||= { going: 0, waitlist: 0, cancelled: 0, in: 0, q: 0 }; if (!q.hidden) c.q++; });
    }
    EVS.forEach(e => e._c = counts[e.id] || { going: 0, waitlist: 0, cancelled: 0, in: 0, q: 0 });
    if (VIEW === 'list') renderList(); else if (CUR) { CUR = EVS.find(e => e.id === CUR.id) || null; if (!CUR) { VIEW = 'list'; renderList(); } }
  }

  /* ---------- list ---------- */
  function renderList() {
    VIEW = 'list';
    const now = Date.now();
    const sorted = [...EVS].sort((a, b) => {
      const pa = a.starts_at && new Date(a.ends_at || a.starts_at) < now, pb = b.starts_at && new Date(b.ends_at || b.starts_at) < now;
      if (pa !== pb) return pa ? 1 : -1;
      return new Date(a.starts_at || '2999') - new Date(b.starts_at || '2999');
    });
    box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('calendar')}</span> ${esc(t('ev_h'))}</h2>
      <button class="btn" id="evNew">${icon('plus', 16)} ${esc(t('ev_new'))}</button></div>
      <p class="muted small" style="margin-top:-6px">${esc(t('ev_note'))}</p>
      <div class="ev-alist">${sorted.length ? sorted.map(card).join('') : emptyState('calendar', t('ev_none'))}</div>`;
    $('evNew').onclick = () => openEditor(null);
  }
  function card(e) {
    const c = e._c, past = e.starts_at && new Date(e.ends_at || e.starts_at) < Date.now();
    const cap = e.capacity ? `${c.going} / ${e.capacity}` : String(c.going);
    const pct = e.capacity ? Math.min(100, Math.round(c.going * 100 / e.capacity)) : 0;
    return `<div class="ev-acard${past ? ' past' : ''}" style="--ec:${esc(e.color)}" data-id="${e.id}">
      <div class="ev-acol"></div>
      <div class="ev-amain"><div class="ev-atop"><span class="ev-ast s-${e.status}">${esc(t('ev_s_' + e.status))}</span><small class="muted">${icon('calendar', 14)} ${esc(evDate(e))}</small></div>
        <h3>${esc(tr(e.title))}</h3>
        <div class="ev-astats"><span><b>${cap}</b> ${esc(t('ev_going'))}</span>${c.waitlist ? `<span><b>${c.waitlist}</b> ${esc(t('ev_wait'))}</span>` : ''}${c.in ? `<span><b>${c.in}</b> ${esc(t('ev_in'))}</span>` : ''}${e.questions_on ? `<span><b>${c.q}</b> ${esc(t('ev_qs'))}</span>` : ''}</div>
        ${e.capacity ? `<div class="ev-abar"><i style="width:${pct}%"></i></div>` : ''}</div>
      <div class="ev-aact">
        <button class="btn sm" data-a="regs">${icon('users', 15)} ${esc(t('ev_regs'))}</button>
        ${e.questions_on ? `<button class="btn sm ghost" data-a="qs">${icon('chat', 15)} ${esc(t('ev_questions'))}</button>` : ''}
        <button class="btn sm ghost" data-a="edit">${icon('edit', 15)} ${esc(t('edit'))}</button>
        <button class="btn sm ghost" data-a="copy" title="${esc(t('ev_copy'))}">${icon('globe', 15)}</button>
      </div></div>`;
  }
  box.addEventListener('click', async (ev) => {
    const b = ev.target.closest('[data-a]'); if (!b) return;
    const id = +(b.closest('[data-id]') || {}).dataset?.id || (CUR && CUR.id);
    const e = EVS.find(x => x.id === id);
    const a = b.dataset.a;
    if (a === 'edit') return openEditor(e);
    if (a === 'regs') { CUR = e; RF = 'all'; return showRegs(); }
    if (a === 'qs') { CUR = e; return showQs(); }
    if (a === 'copy') { copy(SITE + '#e/' + e.slug, t('ev_copied')); return; }
    if (a === 'back') { VIEW = 'list'; CUR = null; return loadEvents(); }
    if (a === 'csv') return csv();
    if (a === 'print') return printList();
    if (a === 'qcopy') return copyQs();
  });
  function copy(text, msg) { (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(() => toast(msg)).catch(() => prompt('', text)); }

  /* ---------- editor ---------- */
  // Profile pages on the site, filled in for the organizer when a staff member makes a new event
  const STAFF_PAGES = { 'Alimbek Jumamuratov': 'leadership/alimbek-jumamuratov/' };
  // '' -> null, a site path or https:// link -> itself, anything else -> false
  function cleanUrl(v) {
    v = (v || '').trim();
    if (!v) return null;
    const own = v.match(/^https:\/\/(?:www\.)?kegeyliqm\.uz\/(?:(?:en|uz|ru)\/)?([a-z0-9][a-z0-9/_-]*\/?)$/);
    if (own) v = own[1];
    if (/^[a-z0-9][a-z0-9/_-]*$/.test(v)) v += '/';
    return /^(https:\/\/[^\s<>"]+|[a-z0-9][a-z0-9/_-]*\/)$/.test(v) ? v : false;
  }
  function openEditor(e, isCopy) {
    const isNew = !e || isCopy;
    EDIT = e ? JSON.parse(JSON.stringify(e)) : { title: {}, summary: {}, body: {}, date_note: {}, audience: ['students'], waitlist: true, ask_class: true, ask_phone: false, questions_on: true, questions_public: true, color: COLORS[0], status: 'draft', online: false };
    if (!EDIT.organizer && typeof ME !== 'undefined' && ME?.profile?.full_name) {
      EDIT.organizer = ME.profile.full_name;
      EDIT.organizer_url = EDIT.organizer_url || STAFF_PAGES[ME.profile.full_name] || '';
    }
    TLANG = 'kaa';
    const aud = AUD.map(a => `<label class="ev-ck"><input type="checkbox" name="aud" value="${a}" ${EDIT.audience?.includes(a) ? 'checked' : ''}> ${esc(t('ev_a_' + a))}</label>`).join('');
    const sw = COLORS.map(c => `<label class="ev-sw" style="--c:${c}"><input type="radio" name="color" value="${c}" ${c.toLowerCase() === (EDIT.color || '').toLowerCase() ? 'checked' : ''}><span></span></label>`).join('');
    dlg.innerHTML = `<form method="dialog" id="evForm" novalidate>
      <div class="ev-dh"><h2>${esc(isNew ? t('ev_new') : t('ev_edit_h'))}</h2><button type="button" class="ev-x" data-evclose aria-label="${esc(t('cancel'))}">${icon('x', 20)}</button></div>
      <div class="ev-dbody">
      <fieldset><legend>${esc(t('ev_text_h'))}</legend>
        <div class="ev-lt" role="tablist">${LANGS4.map(l => `<button type="button" data-l="${l}" class="${l === 'kaa' ? 'on' : ''}">${LANG_SHORT[l]}${l === 'kaa' ? ' *' : ''}<i hidden></i></button>`).join('')}</div>
        <div class="fgrid"><div class="full"><label for="evT">${esc(t('ev_title'))}</label><input id="evT" maxlength="140"></div>
        <div class="full"><label for="evS">${esc(t('ev_summary'))}</label><input id="evS" maxlength="240"></div>
        <div class="full"><label for="evB">${esc(t('ev_body'))}</label><textarea id="evB" rows="5" maxlength="4000"></textarea></div></div>
        <p class="muted small">${esc(t('ev_text_note'))}</p></fieldset>
      <fieldset><legend>${esc(t('ev_when_h'))}</legend><div class="fgrid">
        <div class="full"><label class="ev-ck"><input type="checkbox" id="evNoDate" ${(EDIT.id || isCopy) && !EDIT.starts_at ? 'checked' : ''}> ${esc(t('ev_nodate'))}</label></div>
        <div class="evd"><label for="evStart">${esc(t('ev_start'))}</label><input id="evStart" type="datetime-local" value="${toLocal(EDIT.starts_at)}"></div>
        <div class="evd"><label for="evEnd">${esc(t('ev_end'))}</label><input id="evEnd" type="datetime-local" value="${toLocal(EDIT.ends_at)}"></div>
        <div class="full evn"><label for="evDN">${esc(t('ev_datenote'))} · ${LANG_SHORT[LANG]}</label><input id="evDN" maxlength="120" value="${esc(EDIT.date_note?.[LANG] || EDIT.date_note?.kaa || '')}"></div>
        <div class="full"><label class="ev-ck"><input type="checkbox" id="evOnline" ${EDIT.online ? 'checked' : ''}> ${esc(t('ev_online'))}</label></div>
        <div class="full evj"><label for="evJoin">${esc(t('ev_join'))}</label><input id="evJoin" type="url" placeholder="https://" value="${esc(EDIT.join_url || '')}"></div>
        <div class="full"><label for="evArr">${esc(t('ev_arrive'))} · ${LANG_SHORT[LANG]}</label><input id="evArr" maxlength="120" value="${esc(EDIT.arrive_by?.[LANG] || EDIT.arrive_by?.kaa || '')}"></div>
        <div><label for="evPlace">${esc(t('ev_place'))}</label><input id="evPlace" maxlength="120" value="${esc(EDIT.place || '')}"></div>
        <div><label for="evSpk">${esc(t('ev_speaker'))}</label><input id="evSpk" maxlength="120" value="${esc(EDIT.speaker || '')}"></div>
        <div><label for="evSpkU">${esc(t('ev_spk_url'))}</label><input id="evSpkU" maxlength="300" placeholder="speakers/…/" value="${esc(EDIT.speaker_url || '')}"></div>
        <div><label for="evOrg">${esc(t('ev_org'))}</label><input id="evOrg" maxlength="120" required value="${esc(EDIT.organizer || '')}"></div>
        <div><label for="evOrgU">${esc(t('ev_org_url'))}</label><input id="evOrgU" maxlength="300" placeholder="leadership/…/" value="${esc(EDIT.organizer_url || '')}"></div>
        <p class="full muted small">${esc(t('ev_url_note'))}</p></div></fieldset>
      <fieldset><legend>${esc(t('ev_reg_h'))}</legend><div class="fgrid">
        <div class="full"><label>${esc(t('ev_audience'))}</label><div class="ev-cks">${aud}</div></div>
        <div class="full"><label>${esc(t('ev_grades'))}</label><div class="ev-cks ev-grs">${[5, 6, 7, 8, 9, 10, 11].map(g => `<label class="ev-ck"><input type="checkbox" name="gr" value="${g}" ${(EDIT.grades || []).includes(g) ? 'checked' : ''}> ${g}</label>`).join('')}</div></div>
        <div><label for="evCap">${esc(t('ev_cap'))}</label><input id="evCap" type="number" min="1" max="5000" value="${EDIT.capacity ?? ''}"></div>
        <div><label for="evDl">${esc(t('ev_deadline'))}</label><input id="evDl" type="datetime-local" value="${toLocal(EDIT.reg_deadline)}"></div>
        <div class="full ev-cks col">
          <label class="ev-ck"><input type="checkbox" id="evWait" ${EDIT.waitlist ? 'checked' : ''}> ${esc(t('ev_waitlist'))}</label>
          <label class="ev-ck"><input type="checkbox" id="evAskC" ${EDIT.ask_class ? 'checked' : ''}> ${esc(t('ev_askclass'))}</label>
          <label class="ev-ck"><input type="checkbox" id="evAskP" ${EDIT.ask_phone ? 'checked' : ''}> ${esc(t('ev_askphone'))}</label>
          <label class="ev-ck"><input type="checkbox" id="evQOn" ${EDIT.questions_on ? 'checked' : ''}> ${esc(t('ev_qon'))}</label>
          <label class="ev-ck ev-sub"><input type="checkbox" id="evQPub" ${EDIT.questions_public ? 'checked' : ''}> ${esc(t('ev_qpub'))}</label></div></div></fieldset>
      <fieldset><legend>${esc(t('ev_look_h'))}</legend><div class="fgrid">
        <div class="full"><label>${esc(t('ev_color'))}</label><div class="ev-sws">${sw}</div></div>
        <div><label for="evSlug">${esc(t('ev_slug'))}</label><input id="evSlug" maxlength="60" value="${esc(EDIT.slug || '')}" pattern="[a-z0-9][a-z0-9-]{2,60}"></div>
        <div><label for="evCover">${esc(t('ev_cover'))}</label><input id="evCover" maxlength="160" placeholder="news/photo.jpg" value="${esc(EDIT.cover || '')}"></div>
        <div class="full"><label>${esc(t('ev_status'))}</label><div class="ev-sts">${['draft', 'open', 'closed', 'cancelled'].map(s => `<label class="s-${s}"><input type="radio" name="st" value="${s}" ${EDIT.status === s ? 'checked' : ''}><span>${esc(t('ev_s_' + s))}</span></label>`).join('')}</div></div></div></fieldset>
      <p class="err" id="evErr" hidden></p></div>
      <div class="dlg-actions ev-dfoot">${!isNew ? `<button type="button" class="btn danger" id="evDel">${icon('trash', 15)} ${esc(t('delete'))}</button><button type="button" class="btn ghost" id="evDup">${esc(t('ev_dup'))}</button><span style="flex:1"></span>` : ''}
        <button type="button" class="btn ghost" data-evclose>${esc(t('cancel'))}</button><button class="btn" value="save" id="evSave">${esc(t('save'))}</button></div></form>`;
    const f = $('evForm');
    // plain buttons, not submit buttons: Enter in a field presses the first submit button, and that threw the whole text away
    f.querySelectorAll('[data-evclose]').forEach(b => { b.onclick = () => dlg.close(); });
    const putLang = () => { $('evT').value = EDIT.title[TLANG] || ''; $('evS').value = EDIT.summary[TLANG] || ''; $('evB').value = EDIT.body[TLANG] || '';
      $('evT').placeholder = TLANG === 'kaa' ? '' : (EDIT.title.kaa || ''); $('evS').placeholder = TLANG === 'kaa' ? '' : (EDIT.summary.kaa || '');
      f.querySelectorAll('.ev-lt button').forEach(b => { b.classList.toggle('on', b.dataset.l === TLANG); b.querySelector('i').hidden = !(EDIT.title[b.dataset.l]); }); };
    const takeLang = () => { const set = (o, v) => { v = v.trim(); if (v) EDIT[o][TLANG] = v; else delete EDIT[o][TLANG]; }; set('title', $('evT').value); set('summary', $('evS').value); set('body', $('evB').value); };
    f.querySelectorAll('.ev-lt button').forEach(b => b.onclick = () => { takeLang(); TLANG = b.dataset.l; putLang(); $('evT').focus(); });
    putLang();
    const sync = () => { f.querySelectorAll('.evd').forEach(x => x.hidden = $('evNoDate').checked); f.querySelector('.evn').hidden = !$('evNoDate').checked;
      f.querySelector('.evj').hidden = !$('evOnline').checked; $('evQPub').closest('label').hidden = !$('evQOn').checked; };
    ['evNoDate', 'evOnline', 'evQOn'].forEach(id => $(id).onchange = sync); sync();
    let slugTouched = !!EDIT.slug;
    $('evSlug').oninput = () => { slugTouched = true; };
    $('evT').oninput = () => { if (!slugTouched && TLANG !== 'ru') $('evSlug').value = slugify($('evT').value); };
    if ($('evDel')) $('evDel').onclick = async () => { if (!(await ask(t('ev_del_q'), { key: 'ev_del_q' }))) return; const { error } = await sb.from('events').delete().eq('id', EDIT.id); if (error) return toast(niceError(error), 'err'); dlg.close(); toast(t('ev_deleted')); VIEW = 'list'; loadEvents(); };
    if ($('evDup')) $('evDup').onclick = () => { takeLang(); const c = JSON.parse(JSON.stringify(EDIT)); delete c.id; delete c.created_at; delete c.created_by; delete c._c; c.slug = (c.slug || 'event').slice(0, 55) + '-2'; c.status = 'draft'; dlg.close(); openEditor(c, true); };
    f.onsubmit = async (x) => {
      if (x.submitter && x.submitter.value !== 'save') return;
      x.preventDefault(); takeLang();
      const err = $('evErr'); err.hidden = true;
      const bad = (m, el) => { err.textContent = m; err.hidden = false; if (el) el.focus(); };
      if (!EDIT.title.kaa) { TLANG = 'kaa'; putLang(); return bad(t('ev_e_title'), $('evT')); }
      const org = $('evOrg').value.trim(), orgU = cleanUrl($('evOrgU').value), spkU = cleanUrl($('evSpkU').value);
      if (org.length < 3) return bad(t('ev_e_org'), $('evOrg'));
      if (orgU === false) return bad(t('ev_e_url'), $('evOrgU'));
      if (spkU === false) return bad(t('ev_e_url'), $('evSpkU'));
      const noDate = $('evNoDate').checked, st = fromLocal($('evStart').value), en = fromLocal($('evEnd').value);
      if (!noDate && st && en && new Date(en) <= new Date(st)) return bad(t('ev_e_end'), $('evEnd'));
      let slug = ($('evSlug').value || '').trim().toLowerCase() || slugify(EDIT.title.en || EDIT.title.kaa);
      if (!/^[a-z0-9][a-z0-9-]{2,60}$/.test(slug)) return bad(t('ev_e_slug'), $('evSlug'));
      const dn = { ...(EDIT.date_note || {}) }; const dnv = $('evDN').value.trim(); if (dnv) dn[LANG] = dnv; else delete dn[LANG]; if (dnv && !dn.kaa) dn.kaa = dnv;
      const ab = { ...(EDIT.arrive_by || {}) }; const abv = $('evArr').value.trim(); if (abv) { ab[LANG] = abv; if (!ab.kaa) ab.kaa = abv; } else Object.keys(ab).forEach(k => delete ab[k]);
      const grs = [...f.querySelectorAll('input[name=gr]:checked')].map(i => +i.value);
      const row = {
        arrive_by: ab, grades: grs.length ? grs : null,
        slug, title: EDIT.title, summary: EDIT.summary, body: EDIT.body, date_note: noDate ? dn : {},
        starts_at: noDate ? null : st, ends_at: noDate ? null : en, online: $('evOnline').checked, join_url: $('evOnline').checked ? ($('evJoin').value.trim() || null) : null,
        place: $('evPlace').value.trim() || null, speaker: $('evSpk').value.trim() || null,
        speaker_url: spkU, organizer: org, organizer_url: orgU,
        audience: [...f.querySelectorAll('input[name=aud]:checked')].map(i => i.value).filter(Boolean),
        capacity: $('evCap').value ? Math.max(1, parseInt($('evCap').value, 10)) : null, reg_deadline: fromLocal($('evDl').value),
        waitlist: $('evWait').checked, ask_class: $('evAskC').checked, ask_phone: $('evAskP').checked, questions_on: $('evQOn').checked, questions_public: $('evQOn').checked && $('evQPub').checked,
        color: (f.querySelector('input[name=color]:checked') || {}).value || COLORS[0], cover: $('evCover').value.trim() || null,
        status: (f.querySelector('input[name=st]:checked') || {}).value || 'draft'
      };
      if (!row.audience.length) row.audience = ['students'];
      $('evSave').disabled = true;
      const res = EDIT.id ? await sb.from('events').update(row).eq('id', EDIT.id).select().single() : await sb.from('events').insert(row).select().single();
      $('evSave').disabled = false;
      if (res.error) return bad(/duplicate|unique|slug/i.test(res.error.message) ? t('ev_e_slug') : niceError(res.error), /slug|unique/i.test(res.error.message) ? $('evSlug') : null);
      if (EDIT.id && row.capacity !== EDIT.capacity) await sb.rpc('event_promote', { p_event: EDIT.id });
      dlg.close(); toast(t('ev_saved')); loadEvents();
    };
    dlg.showModal();
  }

  /* ---------- registrations ---------- */
  async function loadRegs() {
    const { data, error } = await fetchAll(() => sb.from('event_regs').select('*').eq('event_id', CUR.id).order('created_at').order('id'));
    if (error) toast(niceError(error), 'err');
    REGS = data || [];
  }
  async function showRegs() {
    VIEW = 'regs';
    box.innerHTML = `<div class="ev-skelr">${esc(t('loading'))}</div>`;
    await loadRegs();
    renderRegs();
  }
  function head(title) {
    const e = CUR;
    return `<button class="btn ghost sm" data-a="back">${icon('arrowLeft', 15)} ${esc(t('ev_back'))}</button>
      <div class="ev-ahead" style="--ec:${esc(e.color)}"><div><span class="ev-ast s-${e.status}">${esc(t('ev_s_' + e.status))}</span><h2>${esc(tr(e.title))}</h2><small class="muted">${esc(evDate(e))}${e.place ? ' · ' + esc(e.place) : ''}</small></div>
      <div class="filters"><a class="btn ghost sm" href="${SITE}#e/${esc(e.slug)}" target="_blank" rel="noopener">${icon('globe', 15)} ${esc(t('ev_open_page'))}</a><button class="btn ghost sm" data-a="edit" data-id="${e.id}">${icon('edit', 15)} ${esc(t('edit'))}</button></div></div>
      <h3 class="ev-sub-h">${esc(title)}</h3>`;
  }
  function renderRegs() {
    const n = (s) => REGS.filter(r => r.status === s).length, inn = REGS.filter(r => r.checked_in_at && r.status !== 'cancelled').length;
    const q = ($('evQ') || {}).value || '';
    const rows = REGS.filter(r => RF === 'all' ? r.status !== 'cancelled' : RF === 'in' ? r.checked_in_at && r.status !== 'cancelled' : r.status === RF)
      .filter(r => !q || (r.name + ' ' + r.code + ' ' + (r.class_name || '')).toLowerCase().includes(q.toLowerCase()));
    const who = (r) => r.role === 'student' ? (r.class_name || t('ev_r_student')) : t('ev_r_' + r.role);
    const chips = [['all', t('ev_all'), REGS.length - n('cancelled')], ['going', t('ev_f_going'), n('going')], ['waitlist', t('ev_f_wait'), n('waitlist')], ['in', t('ev_f_in'), inn], ['cancelled', t('ev_f_cx'), n('cancelled')]];
    box.innerHTML = head(t('ev_regs')) + `
      <div class="ev-kpis"><div><b>${n('going')}${CUR.capacity ? `<small>/ ${CUR.capacity}</small>` : ''}</b><span>${esc(t('ev_going'))}</span></div><div><b>${n('waitlist')}</b><span>${esc(t('ev_wait'))}</span></div><div><b>${inn}</b><span>${esc(t('ev_in'))}</span></div><div><b>${new Set(REGS.filter(r => r.role === 'student' && r.status !== 'cancelled').map(r => r.class_name)).size}</b><span>${esc(t('ev_classes'))}</span></div></div>
      <form class="ev-ci" id="evCi"><label for="evCode">${icon('check', 16)} ${esc(t('ev_checkin'))}</label><input id="evCode" maxlength="6" autocomplete="off" placeholder="ABC234" title="${esc(t('ev_checkin_ph'))}"><button class="btn sm">${esc(t('ev_checkin_btn'))}</button><span id="evCiMsg" class="small"></span></form>
      <div class="ev-tools"><div class="ev-chips">${chips.map(c => `<button type="button" class="${RF === c[0] ? 'on' : ''}" data-rf="${c[0]}">${esc(c[1])} <b>${c[2]}</b></button>`).join('')}</div>
        <div class="filters"><input id="evQ" class="ev-q" placeholder="${esc(t('ev_search'))}" value="${esc(q)}"><button class="btn ghost sm" data-a="csv">${icon('down', 15)} CSV</button><button class="btn ghost sm" data-a="print">${icon('book', 15)} ${esc(t('ev_print'))}</button></div></div>
      ${rows.length ? `<div class="table-wrap"><table class="ev-table"><thead><tr><th>#</th><th>${esc(t('ev_col_name'))}</th><th>${esc(t('ev_col_who'))}</th>${CUR.ask_phone ? `<th>${esc(t('ev_col_phone'))}</th>` : ''}<th>${esc(t('ev_col_status'))}</th><th>${esc(t('ev_col_time'))}</th><th>${esc(t('ev_col_in'))}</th><th></th></tr></thead><tbody>
      ${rows.map((r, k) => `<tr data-r="${r.id}" class="${r.status}${r.checked_in_at ? ' in' : ''}"><td>${k + 1}</td><td><b>${esc(r.name)}</b><br><code>${esc(r.code)}</code></td><td>${esc(who(r))}</td>${CUR.ask_phone ? `<td>${r.phone ? `<a href="tel:${esc(r.phone)}">${esc(r.phone)}</a>` : '—'}</td>` : ''}
        <td><span class="ev-rst ${r.status}">${esc(t('ev_st_' + r.status))}</span></td><td class="small">${esc(fmtDateTime(r.created_at))}</td>
        <td>${r.status === 'cancelled' ? '' : `<label class="ev-tg"><input type="checkbox" data-in ${r.checked_in_at ? 'checked' : ''}><span></span></label>`}</td>
        <td class="ev-ract">${r.status === 'waitlist' ? `<button class="btn sm ghost" data-ra="promote">${esc(t('ev_promote'))}</button>` : ''}${r.status !== 'cancelled' ? `<button class="btn sm danger" data-ra="cancel" title="${esc(t('ev_cancel_reg'))}">${icon('x', 14)}</button>` : ''}</td></tr>`).join('')}
      </tbody></table></div>` : emptyState('users', t('ev_noregs'))}`;
    box.querySelectorAll('[data-rf]').forEach(b => b.onclick = () => { RF = b.dataset.rf; renderRegs(); });
    const qi = $('evQ'); qi.oninput = () => { const p = qi.selectionStart; renderRegs(); const n2 = $('evQ'); n2.focus(); n2.setSelectionRange(p, p); };
    $('evCi').onsubmit = async (x) => { x.preventDefault(); const c = $('evCode').value.trim().toUpperCase(); if (c.length !== 6) return;
      const { data, error } = await sb.rpc('event_checkin', { p_code: c }); const m = $('evCiMsg');
      if (error || !data || data.event_id !== CUR.id) { m.textContent = t('ev_nf'); m.className = 'small err-t'; return; }
      m.textContent = t('ev_checked', { x: data.name + (data.class_name ? ' (' + data.class_name + ')' : '') }); m.className = 'small ok-t';
      await loadRegs(); renderRegs(); $('evCiMsg').textContent = m.textContent; $('evCiMsg').className = 'small ok-t'; $('evCode').focus(); };
    box.querySelectorAll('[data-in]').forEach(c => c.onchange = async () => { const id = c.closest('[data-r]').dataset.r;
      const { error } = await sb.from('event_regs').update({ checked_in_at: c.checked ? new Date().toISOString() : null }).eq('id', id);
      if (error) { c.checked = !c.checked; return toast(niceError(error), 'err'); } const r = REGS.find(x => x.id == id); r.checked_in_at = c.checked ? new Date().toISOString() : null; c.closest('tr').classList.toggle('in', c.checked); });
    box.querySelectorAll('[data-ra]').forEach(b => b.onclick = async () => { const id = b.closest('[data-r]').dataset.r;
      if (b.dataset.ra === 'cancel' && !(await ask(t('ev_cancel_reg_q'), { key: 'ev_cancel_reg_q' }))) return;
      const { error } = await sb.from('event_regs').update({ status: b.dataset.ra === 'cancel' ? 'cancelled' : 'going' }).eq('id', id);
      if (error) return toast(niceError(error), 'err');
      if (b.dataset.ra === 'cancel') await sb.rpc('event_promote', { p_event: CUR.id });
      await loadRegs(); renderRegs(); });
  }
  function csv() {
    // names are typed by anybody on the website: a cell that starts like a formula gets an apostrophe, so Excel never runs it (phone numbers stay)
    const cell = (v) => { v = String(v ?? ''); if (/^[=@\t\r]|^[+-](?![\d\s()-]*$)/.test(v)) v = "'" + v; return '"' + v.replace(/"/g, '""') + '"'; };
    const lines = [[t('ev_col_name'), t('ev_col_who'), t('ev_col_phone'), t('ev_col_status'), t('ev_col_time'), t('ev_col_in'), 'Code'].map(cell).join(',')]
      .concat(REGS.map(r => [r.name, r.role === 'student' ? r.class_name : t('ev_r_' + r.role), r.phone, t('ev_st_' + r.status), fmtDateTime(r.created_at), r.checked_in_at ? '✓' : '', r.code].map(cell).join(',')));
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['﻿' + lines.join('\r\n')], { type: 'text/csv;charset=utf-8' }));
    a.download = CUR.slug + '-signups.csv'; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }
  function printList() {
    const rows = REGS.filter(r => r.status === 'going').sort((a, b) => (a.class_name || 'zz').localeCompare(b.class_name || 'zz') || a.name.localeCompare(b.name));
    const w = open('', '_blank'); if (!w) return;
    w.document.write(`<!doctype html><meta charset="utf-8"><title>${esc(tr(CUR.title))}</title><style>body{font:14px Inter,Arial,sans-serif;margin:28px}h1{font-size:20px;margin:0 0 4px}p{color:#555;margin:0 0 16px}table{border-collapse:collapse;width:100%}td,th{border:1px solid #bbb;padding:7px 9px;text-align:left}th{background:#eef4f6}td.c{width:60px}</style>
      <h1>${esc(tr(CUR.title))}</h1><p>${esc(evDate(CUR))}${CUR.place ? ' · ' + esc(CUR.place) : ''} · ${rows.length} ${esc(t('ev_going'))}</p>
      <table><tr><th>#</th><th>${esc(t('ev_col_name'))}</th><th>${esc(t('ev_col_who'))}</th><th>Code</th><th class="c">✓</th></tr>${rows.map((r, k) => `<tr><td>${k + 1}</td><td>${esc(r.name)}</td><td>${esc(r.role === 'student' ? r.class_name || '' : t('ev_r_' + r.role))}</td><td>${esc(r.code)}</td><td class="c"></td></tr>`).join('')}</table>`);
    w.document.close(); setTimeout(() => w.print(), 300);
  }

  /* ---------- questions ---------- */
  async function showQs() {
    VIEW = 'qs';
    box.innerHTML = `<div class="ev-skelr">${esc(t('loading'))}</div>`;
    const { data } = await sb.from('event_questions').select('*').eq('event_id', CUR.id).order('votes', { ascending: false }).order('created_at').limit(1000);
    QS = data || [];
    renderQs();
  }
  function renderQs() {
    box.innerHTML = head(t('ev_questions')) + `<div class="ev-tools"><span class="muted small">${QS.filter(q => !q.hidden).length} ${esc(t('ev_qs'))}</span><button class="btn sm" data-a="qcopy">${icon('book', 15)} ${esc(t('ev_q_copy'))}</button></div>` +
      (QS.length ? `<div class="ev-aqs">${QS.map(q => `<div class="ev-aq${q.hidden ? ' hid' : ''}${q.answered ? ' ans' : ''}" data-q="${q.id}"><div class="ev-av"><b>${q.votes}</b><small>${esc(t('ev_q_votes'))}</small></div>
        <div class="ev-aqb"><p>${esc(q.body)}</p><small class="muted">${esc(q.label || '—')} · ${esc(fmtDateTime(q.created_at))}${q.hidden ? ' · ' + esc(t('ev_q_hidden')) : ''}</small></div>
        <div class="ev-aqa"><label class="ev-ck"><input type="checkbox" data-qa="answered" ${q.answered ? 'checked' : ''}> ${esc(t('ev_q_answered'))}</label>
        <button class="btn sm ghost" data-qa="hidden">${icon(q.hidden ? 'eye' : 'eyeOff', 14)} ${esc(t(q.hidden ? 'ev_q_show' : 'ev_q_hide'))}</button>
        <button class="btn sm danger" data-qa="del" title="${esc(t('delete'))}">${icon('trash', 14)}</button></div></div>`).join('')}</div>` : emptyState('chat', t('ev_q_none')));
    box.querySelectorAll('[data-qa]').forEach(el => el.addEventListener(el.tagName === 'INPUT' ? 'change' : 'click', async () => {
      const id = +el.closest('[data-q]').dataset.q, q = QS.find(x => x.id === id), a = el.dataset.qa;
      let res;
      if (a === 'del') { if (!(await ask(t('confirm_del_post'), { key: 'confirm_del_post' }))) return; res = await sb.from('event_questions').delete().eq('id', id); }
      else res = await sb.from('event_questions').update({ [a]: a === 'answered' ? el.checked : !q.hidden }).eq('id', id);
      if (res.error) return toast(niceError(res.error), 'err');
      showQs();
    }));
  }
  function copyQs() {
    const list = QS.filter(q => !q.hidden);
    const txt = tr(CUR.title) + '\n\n' + list.map((q, k) => `${k + 1}. ${q.body}${q.label ? ' (' + q.label + ')' : ''}${q.votes ? ' — ' + q.votes + ' ' + t('ev_q_votes') : ''}`).join('\n');
    copy(txt, t('ev_q_copied'));
  }

  window.addEventListener('hashchange', () => { if (location.hash === '#events' && VIEW === 'list') loadEvents(); });
  (async () => { for (let k = 0; k < 50 && !ME; k++) await new Promise(r => setTimeout(r, 100)); if (ME && isStaff(ME.profile)) loadEvents(); })();
})();
