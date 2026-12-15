/**
 * Absence.gs — pupils' absence requests in the check-in bot (parents report, class teachers answer).
 *
 * Data lives in the school portal's database (portal/sql/82-absence.sql, 83-absence-bot.sql in the website
 * repository); this file only talks to it. The same requests are on kegeyliqm.uz/portal/absence-desk.html.
 *
 *   Parent (registered through StudentsParents.gs): button "Kelmew arzası" on the registration card →
 *     child → what happened → day → time / reason → send. The answer comes back to the same chat.
 *   Class teacher (a teacher of this bot, see ABQ_HEADS): gets every new request of the class, also the ones
 *     sent from the website, with Accept / Do not accept buttons. Without a class teacher in the bot it goes to the admins.
 *
 * Hooks in the other files (each marked "// Absence.gs"):
 *   Code.gs handleUpdate_:        if (abqPrivate_(m)) return;                       (before spPrivate_)
 *   Code.gs onCallback_:          if (parts[0] === 'ka') return abqCallback_(q, parts, edit);
 *   Code.gs checkMissedClasses:   try { abqAuto_(now); } catch (e) { console.warn('abq: ' + e); }
 *   StudentsParents.gs spDone_:   abqParentRows_(markup);                           (adds the buttons for parents)
 *
 * Every school day at 08:00 class teachers get their class's absences of the day and the admins the whole school
 * (abqMorningAuto_, from abqAuto_).
 *
 * A class teacher (or a bot admin) can mark a pupil who did not come today: /kelmedi or the button under the
 * morning list → pupil → reason (abqMarkButton_).
 *
 * Setup (once): the website admin opens the door in the database, then run abqSetup from the editor. It makes
 * the bot's secret key, registers it and keeps it in the script property ABQ_KEY. Nothing works without it.
 */
const ABQ_DB = 'https://giktgjvhfsijthmogjna.supabase.co/rest/v1/rpc/';
const ABQ_PUB = 'sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp'; // the portal's public (publishable) key, the same one the website pages use
const ABQ_SITE = 'https://kegeyliqm.uz/absence/';

// class → class teacher as written in the Teachers sheet (first two words are compared). 2026/2027.
const ABQ_HEADS = {
  '5-A': 'AYNAZAROV KURBANAZAR', '5-B': 'BEGALIYEVA JARKIN', '6-A': 'QARLIBAYEVA GULSHAXRA', '6-B': 'XUDAYBERGENOVA QUMAR',
  '7-A': 'QUTLIMURATOV SARMANBEK', '7-B': 'EREJEPOV ZUXRATDIN', '7-C': 'QUDAYBERGENOV MAXMUT', '8-A': 'ORAZALIYEVA RISGUL',
  '8-B': 'WOSERBAEVA ZULFIYA', '9-A': 'SALIYEVA ELMIRA', '9-B': 'SHUKIRILLAYEV NAURIZBAY', '9-C': 'JOLDASBAYEV BAZARBAY',
  '10-A': 'NAZBERGENOVA ZIYADA', '10-B': 'DAURXANOV JENISBAY', '10-C': 'YELMURATOVA TOTI', '11-A': 'TAJIMURATOVA ZIYADA',
  '11-B': 'SARSENBAYEV DANIYAR',
};

const ABQ_TX_ = {
  kaa: {
    btn: '📝 Kelmew arzası', mine: '📋 Meniń arzalarım', child: 'Qaysı balańız haqqında?', type: 'Ne boldı?',
    sick: '🤒 Awırıp qaldı', family: '👪 Shańaraq sebebi', late: '⏰ Keshigip keledi', early: '🚪 Erte ketedi',
    when: 'Qaysı kún?', d0: 'Búgin', d1: 'Erteń', d2: 'Búgin + erteń',
    more: 'Kóbirek kún bolsa (3 kúnnen baslap shıpaker anıqlaması kerek), saytta jiberiń: ',
    timeLate: 'Saat neshede keledi? Jazıń, mısalı: 10:30', timeEarly: 'Saat neshede ketedi? Jazıń, mısalı: 11:25',
    badTime: 'Waqıttı usılay jazıń: 10:30', reason: 'Sebebin qısqasha jazıń (mısalı: temperaturası bar):', short: 'Sál tolıqıraq jazıń.',
    check: 'Tekseriń hám jiberiń:', send: '✅ Jiberiw', cancel: '✖ Biykar etiw', cancelled: 'Biykar etildi.',
    sent: '✅ Arza jiberildi: <b>{r}</b>\nKlass basshısı juwap bergende usı jerge xabar keledi.',
    err: 'Jiberilmedi. Keyinirek qaytadan urınıp kóriń yamasa saytta jiberiń: ', limit: 'Búginge arzalar sanı jetti. Erteń jiberiń yamasa mektepke qońıraw etiń.',
    none: 'Sizde ele arza joq.', expired: 'Waqıt ótip ketti. Qaytadan baslań.', notParent: 'Bul túyme dizimnen ótken ata-analar ushın. /start basıń.',
    stNew: '⏳ kútilmekte', stApproved: '✅ qabıl etildi', stRejected: '❌ qabıl etilmedi',
  },
  uz: {
    btn: '📝 Kelmaslik arizasi', mine: '📋 Mening arizalarim', child: 'Qaysi farzandingiz haqida?', type: 'Nima bo‘ldi?',
    sick: '🤒 Kasal bo‘lib qoldi', family: '👪 Oilaviy sabab', late: '⏰ Kechikib keladi', early: '🚪 Erta ketadi',
    when: 'Qaysi kun?', d0: 'Bugun', d1: 'Ertaga', d2: 'Bugun + ertaga',
    more: 'Ko‘proq kun bo‘lsa (3 kundan boshlab shifokor ma’lumotnomasi kerak), saytda yuboring: ',
    timeLate: 'Soat nechada keladi? Yozing, masalan: 10:30', timeEarly: 'Soat nechada ketadi? Yozing, masalan: 11:25',
    badTime: 'Vaqtni shunday yozing: 10:30', reason: 'Sababini qisqacha yozing (masalan: harorati bor):', short: 'Biroz batafsilroq yozing.',
    check: 'Tekshiring va yuboring:', send: '✅ Yuborish', cancel: '✖ Bekor qilish', cancelled: 'Bekor qilindi.',
    sent: '✅ Ariza yuborildi: <b>{r}</b>\nSinf rahbari javob berganda shu yerga xabar keladi.',
    err: 'Yuborilmadi. Keyinroq qayta urinib ko‘ring yoki saytda yuboring: ', limit: 'Bugunga arizalar soni yetdi. Ertaga yuboring yoki maktabga qo‘ng‘iroq qiling.',
    none: 'Sizda hali ariza yo‘q.', expired: 'Vaqt o‘tib ketdi. Qaytadan boshlang.', notParent: 'Bu tugma ro‘yxatdan o‘tgan ota-onalar uchun. /start bosing.',
    stNew: '⏳ kutilmoqda', stApproved: '✅ qabul qilindi', stRejected: '❌ qabul qilinmadi',
  },
  ru: {
    btn: '📝 Заявка об отсутствии', mine: '📋 Мои заявки', child: 'О каком ребёнке?', type: 'Что случилось?',
    sick: '🤒 Заболел(а)', family: '👪 Семейные обстоятельства', late: '⏰ Опоздает', early: '🚪 Уйдёт раньше',
    when: 'Какой день?', d0: 'Сегодня', d1: 'Завтра', d2: 'Сегодня + завтра',
    more: 'Если дней больше (от 3 дней нужна справка врача), отправьте на сайте: ',
    timeLate: 'Во сколько придёт? Напишите, например: 10:30', timeEarly: 'Во сколько уйдёт? Напишите, например: 11:25',
    badTime: 'Напишите время так: 10:30', reason: 'Коротко напишите причину (например: температура):', short: 'Напишите чуть подробнее.',
    check: 'Проверьте и отправьте:', send: '✅ Отправить', cancel: '✖ Отменить', cancelled: 'Отменено.',
    sent: '✅ Заявка отправлена: <b>{r}</b>\nКогда классный руководитель ответит, сообщение придёт сюда.',
    err: 'Не отправлено. Попробуйте позже или отправьте на сайте: ', limit: 'Лимит заявок на сегодня исчерпан. Отправьте завтра или позвоните в школу.',
    none: 'У вас пока нет заявок.', expired: 'Время истекло. Начните заново.', notParent: 'Эта кнопка для зарегистрированных родителей. Нажмите /start.',
    stNew: '⏳ ожидает', stApproved: '✅ принята', stRejected: '❌ не принята',
  },
  en: {
    btn: '📝 Absence request', mine: '📋 My requests', child: 'Which child?', type: 'What happened?',
    sick: '🤒 Is sick', family: '👪 Family reason', late: '⏰ Will arrive late', early: '🚪 Will leave early',
    when: 'Which day?', d0: 'Today', d1: 'Tomorrow', d2: 'Today + tomorrow',
    more: 'For more days (a doctor’s note is needed from 3 days), send it on the website: ',
    timeLate: 'What time will they arrive? Write it, for example: 10:30', timeEarly: 'What time will they leave? Write it, for example: 11:25',
    badTime: 'Write the time like this: 10:30', reason: 'Write the reason briefly (for example: has a temperature):', short: 'Please write a little more.',
    check: 'Check and send:', send: '✅ Send', cancel: '✖ Cancel', cancelled: 'Cancelled.',
    sent: '✅ Request sent: <b>{r}</b>\nYou will get a message here when the class teacher answers.',
    err: 'Not sent. Try again later or send it on the website: ', limit: 'Today’s limit of requests is reached. Send it tomorrow or call the school.',
    none: 'You have no requests yet.', expired: 'Time ran out. Please start again.', notParent: 'This button is for registered parents. Press /start.',
    stNew: '⏳ waiting', stApproved: '✅ accepted', stRejected: '❌ not accepted',
  },
};
// Messages to class teachers and answers to parents are always in Karakalpak (the bot's main language).
const ABQ_TYPE_ = { sick: '🤒 Awırıw', family: '👪 Shańaraq sebebi', late: '⏰ Keshigip keledi', early: '🚪 Erte ketedi', past: '📝 Bolǵan kelmew', unknown: '❓ Sebepsiz' };

function abqT_() { return ABQ_TX_[currentLang_()] || ABQ_TX_.kaa; }
function abqKey_() { return PropertiesService.getScriptProperties().getProperty('ABQ_KEY') || ''; }
function abqState_(chatId) { const v = CacheService.getScriptCache().get('abq_' + chatId); return v ? JSON.parse(v) : null; }
function abqSetState_(chatId, st) {
  const c = CacheService.getScriptCache();
  if (st) c.put('abq_' + chatId, JSON.stringify(st), 3600); else c.remove('abq_' + chatId);
}
function abqDay_(n) { return Utilities.formatDate(new Date(Date.now() + n * 86400000), 'Asia/Tashkent', 'yyyy-MM-dd'); }
function abqDM_(s) { s = String(s || ''); return s.slice(8, 10) + '.' + s.slice(5, 7); }
function abqNorm_(s) {
  return String(s || '').toUpperCase().normalize('NFD').replace(/[^A-Z ]/g, '').replace(/\s+/g, ' ').trim().split(' ').slice(0, 2).join(' ');
}

/** Calls one database function. Returns its answer, or {ok:false,error:'net'}. */
function abqCall_(fn, body) {
  const key = abqKey_();
  if (!key) return { ok: false, error: 'nokey' };
  body.p_key = key;
  try {
    const res = UrlFetchApp.fetch(ABQ_DB + fn, {
      method: 'post', contentType: 'application/json', muteHttpExceptions: true,
      headers: { apikey: ABQ_PUB, Authorization: 'Bearer ' + ABQ_PUB }, payload: JSON.stringify(body),
    });
    if (res.getResponseCode() !== 200) { console.warn('abq ' + fn + ': HTTP ' + res.getResponseCode()); return { ok: false, error: 'net' }; }
    return JSON.parse(res.getContentText()) || { ok: false, error: 'net' };
  } catch (e) {
    console.warn('abq ' + fn + ': ' + e);
    return { ok: false, error: 'net' };
  }
}

/* ---------- who answers a class ---------- */

/** Teachers of this bot who answer the requests of a class: its class teacher, else the admins. */
function abqHeads_(cls) {
  const want = abqNorm_(ABQ_HEADS[String(cls || '').toUpperCase()]);
  const heads = want ? getTeachers_().filter((t) => t.tgId && abqNorm_(t.name) === want) : [];
  return heads.length ? heads : getAdmins_();
}
function abqMay_(teacher, cls) {
  if (!teacher) return false;
  if (teacher.role === 'admin') return true;
  const want = abqNorm_(ABQ_HEADS[String(cls || '').toUpperCase()]);
  return !!want && abqNorm_(teacher.name) === want;
}

/* ---------- messages ---------- */

function abqCard_(r) {
  const one = r.type === 'late' || r.type === 'early';
  const lines = [
    '📝 <b>Kelmew arzası</b> · ' + esc_(r.cls),
    '👤 <b>' + esc_(r.student) + '</b>',
    (ABQ_TYPE_[r.type] || r.type) + ' · 📅 ' + abqDM_(r.from) + (r.to && r.to !== r.from ? '–' + abqDM_(r.to) : '') + (one && r.time ? ' · ' + esc_(r.time) : ''),
    '💬 ' + esc_(r.reason),
    '👪 ' + esc_(r.parent) + (r.relation ? ' (' + esc_(r.relation) + ')' : '') + (r.phone ? ' · ' + esc_(r.phone) : ''),
  ];
  if (r.hasNote) lines.push('📎 Shıpaker anıqlaması bar (portalda kórinedi)');
  lines.push('<i>' + esc_(r.ref) + '</i>');
  return lines.join('\n');
}
function abqCardKb_(r) {
  return { inline_keyboard: [[
    { text: '✅ Qabıl etiw', callback_data: 'ka:ok:' + r.ref + ':' + r.cls },
    { text: '❌ Qabıl etpew', callback_data: 'ka:no:' + r.ref + ':' + r.cls },
  ]] };
}
/** Sends a new request to the class teacher (or the admins). True when at least one message went out. */
function abqNotify_(r) {
  let ok = false;
  abqHeads_(r.cls).forEach((t) => {
    const res = tg_('sendMessage', { chat_id: t.tgId, text: abqCard_(r), parse_mode: 'HTML', reply_markup: abqCardKb_(r) });
    if (res && res.ok) ok = true;
  });
  return ok;
}
/** Tells the parent the answer. True when sent (or when there is nobody to tell). */
function abqTell_(r) {
  if (!r.pchat) return true;
  const yes = r.status === 'Approved';
  const text = (yes ? '✅ <b>Arzańız qabıl etildi</b>' : '❌ <b>Arzańız qabıl etilmedi</b>') + '\n' +
    esc_(r.student) + ' · ' + esc_(r.cls) + ' · ' + abqDM_(r.from) + (r.to && r.to !== r.from ? '–' + abqDM_(r.to) : '') +
    (r.comment ? '\n💬 Klass basshısı: ' + esc_(r.comment) : '') + '\n<i>' + esc_(r.ref) + '</i>';
  const res = tg_('sendMessage', { chat_id: r.pchat, text: text, parse_mode: 'HTML' });
  return !!(res && (res.ok || res.error_code === 403)); // 403: the parent blocked the bot, do not try again
}

/** Every 15 minutes (from checkMissedClasses): requests sent on the website → class teacher; desk answers → parent. */
function abqAuto_(now) {
  if (!abqKey_()) return;
  try { abqMorningAuto_(now); } catch (e) { console.warn('abq morning: ' + e); }
  const got = abqCall_('abs_bot_pull', {});
  if (!got.ok) return;
  const sent = [], told = [];
  (got.new || []).forEach((r) => { if (abqNotify_(r)) sent.push(r.ref); });
  (got.decided || []).forEach((r) => { if (abqTell_(r)) told.push(r.ref); });
  if (sent.length || told.length) abqCall_('abs_bot_ack', { p_sent: sent, p_told: told });
}

/* ---------- morning list (08:00, Monday–Saturday) ---------- */

const ABQ_MORNING = '08:00'; // Tashkent time; sent by the first 15-minute check after it, not later than 11:00

function abqDayLine_(r) {
  const one = r.type === 'late' || r.type === 'early';
  return '• <b>' + esc_(r.student) + '</b> — ' + (ABQ_TYPE_[r.type] || r.type) + (one && r.time ? ' ' + esc_(r.time) : '') + (r.status === 'New' ? ' ⏳' : '');
}
/** Sends today's absences once a day: each class teacher gets the own class, the admins get the whole school. */
function abqMorningAuto_(now) {
  const hm = Utilities.formatDate(now, 'Asia/Tashkent', 'HH:mm');
  if (hm < ABQ_MORNING || hm >= '11:00') return;
  if (Utilities.formatDate(now, 'Asia/Tashkent', 'u') === '7') return; // Sunday
  const P = PropertiesService.getScriptProperties();
  const today = Utilities.formatDate(now, 'Asia/Tashkent', 'yyyy-MM-dd');
  if (P.getProperty('ABQ_MORNING_LAST') === today) return;
  const got = abqCall_('abs_bot_day', {});
  if (!got.ok) return; // tried again at the next check
  P.setProperty('ABQ_MORNING_LAST', today);
  abqMorningSend_(got.items || [], today);
}
function abqMorningSend_(items, today) {
  const by = {};
  items.forEach((r) => { (by[r.cls] = by[r.cls] || []).push(r); });
  const classes = Object.keys(by).sort((a, b) => (parseInt(a, 10) - parseInt(b, 10)) || a.localeCompare(b));
  if (!classes.length) return;
  const foot = '\n\n<i>⏳ — juwap kútilmekte</i>';
  const wait = items.some((r) => r.status === 'New');
  classes.forEach((c) => {
    const want = abqNorm_(ABQ_HEADS[c]);
    getTeachers_().filter((t) => t.tgId && t.role !== 'admin' && want && abqNorm_(t.name) === want).forEach((t) => {
      send_(t.tgId, '📅 <b>' + esc_(c) + '</b> · ' + abqDM_(today) + '\nBúgin kelmeydi yamasa keshigedi: <b>' + by[c].length + '</b>\n\n' +
        by[c].map(abqDayLine_).join('\n') + (by[c].some((r) => r.status === 'New') ? foot : ''), ABQ_MARK_KB_);
    });
  });
  const all = '📅 <b>Mektep boyınsha kelmewler</b> · ' + abqDM_(today) + '\nJámi: <b>' + items.length + '</b>\n\n' +
    classes.map((c) => '<b>' + esc_(c) + '</b> (' + by[c].length + ')\n' + by[c].map(abqDayLine_).join('\n')).join('\n\n') + (wait ? foot : '');
  getAdmins_().forEach((a) => send_(a.tgId, all, ABQ_MARK_KB_));
}

/* ---------- hooks ---------- */

/** StudentsParents.gs spDone_: adds the parents' buttons under the registration card. */
function abqParentRows_(markup) {
  if (!markup || !markup.inline_keyboard || !abqKey_()) return;
  const t = abqT_();
  markup.inline_keyboard.unshift([{ text: t.btn, callback_data: 'ka:new' }, { text: t.mine, callback_data: 'ka:my' }]);
}

/** Code.gs handleUpdate_: a typed answer inside an absence conversation. True when handled here. */
function abqPrivate_(m) {
  const chatId = m.chat.id;
  const text = String(m.text || '').trim();
  if (/^\/(kelmedi|absent)(@\w+)?$/i.test(text)) { // a class teacher marks a pupil who did not come
    const teacher = identify_(m.from);
    if (!teacher || !abqKey_()) return false;
    abqSetState_(chatId, null);
    abqMarkStart_(chatId, teacher, null);
    return true;
  }
  const st = abqState_(chatId);
  if (!st) return false;
  if (!text || text.charAt(0) === '/' || matchButton_(text)) { abqSetState_(chatId, null); return false; } // a command or a menu button ends it
  const t = abqT_();
  if (st.step === 'why') { // a class teacher writes why the request is not accepted
    if (text.length < 3) { send_(chatId, 'Sebebin sál tolıqıraq jazıń.'); return true; }
    abqSetState_(chatId, null);
    abqDecide_(chatId, m.from, st.ref, st.cls, 'Rejected', text, st.mid);
    return true;
  }
  if (st.step === 'time') {
    const x = text.replace('.', ':').match(/^([01]?\d|2[0-3]):([0-5]\d)$/);
    if (!x) { send_(chatId, t.badTime); return true; }
    st.time = ('0' + x[1]).slice(-2) + ':' + x[2];
    st.step = 'reason'; abqSetState_(chatId, st);
    send_(chatId, t.reason);
    return true;
  }
  if (st.step === 'reason') {
    if (text.length < 3) { send_(chatId, t.short); return true; }
    st.reason = text.slice(0, 400); st.step = 'confirm'; abqSetState_(chatId, st);
    send_(chatId, t.check + '\n\n' + abqSummary_(st, t), { inline_keyboard: [[{ text: t.send, callback_data: 'ka:send' }, { text: t.cancel, callback_data: 'ka:x' }]] });
    return true;
  }
  return false; // waiting for a button: let the usual handlers answer
}
function abqSummary_(st, t) {
  return '👤 <b>' + esc_(st.child) + '</b> · ' + esc_(st.cls) + '\n' + t[st.type] + '\n📅 ' + abqDM_(st.from) + (st.to !== st.from ? '–' + abqDM_(st.to) : '') +
    (st.time ? ' · ' + st.time : '') + '\n💬 ' + esc_(st.reason);
}

/** Code.gs onCallback_: every button that starts with "ka:". */
function abqCallback_(q, parts, edit) {
  const chatId = q.message.chat.id;
  const kind = parts[1];
  if (kind === 'ok' || kind === 'no') return abqTeacherButton_(q, parts, edit);
  if (kind === 'x' && findTeacherByTg_(q.from.id)) { abqSetState_(chatId, null); return edit('Biykar etildi.'); }
  if (kind === 'm' || kind === 'mc' || kind === 'mp' || kind === 'mt') return abqMarkButton_(q, parts, edit);
  if (findTeacherByTg_(q.from.id) && !spParentRows_(q.from.id).length) return;
  useLangOf_(null, q.from, chatId);
  const t = abqT_();
  const mine = spParentRows_(q.from.id);
  if (!mine.length) return edit(t.notParent);

  if (kind === 'my') {
    const got = abqCall_('abs_bot_mine', { p_chat: chatId });
    if (!got.ok) return send_(chatId, t.err + ABQ_SITE);
    if (!got.items.length) return send_(chatId, t.none);
    return send_(chatId, got.items.map((r) => '<b>' + esc_(r.student) + '</b> · ' + (ABQ_TYPE_[r.type] || r.type) + ' · ' + abqDM_(r.from) +
      (r.to !== r.from ? '–' + abqDM_(r.to) : '') + ' — ' + t['st' + r.status] + (r.comment ? '\n   💬 ' + esc_(r.comment) : '')).join('\n\n'));
  }
  if (kind === 'x') { abqSetState_(chatId, null); return edit(t.cancelled); }
  if (kind === 'new') {
    abqSetState_(chatId, { step: 'child' });
    if (mine.length === 1) return abqPickChild_(chatId, mine, 0, t, null);
    return send_(chatId, t.child, { inline_keyboard: mine.map((p, i) => [{ text: p.child + ' (' + p.cls + ')', callback_data: 'ka:c:' + i }]).concat([[{ text: t.cancel, callback_data: 'ka:x' }]]) });
  }
  const st = abqState_(chatId);
  if (!st) return edit(t.expired);
  if (kind === 'c') return abqPickChild_(chatId, mine, Number(parts[2]), t, edit);
  if (kind === 't' && ABQ_TYPE_[parts[2]] && st.child) {
    st.type = parts[2]; st.step = 'day'; abqSetState_(chatId, st);
    const one = st.type === 'late' || st.type === 'early';
    const row = [{ text: t.d0, callback_data: 'ka:d:0' }, { text: t.d1, callback_data: 'ka:d:1' }];
    if (!one) row.push({ text: t.d2, callback_data: 'ka:d:2' });
    return edit(t[st.type] + '\n\n' + t.when + (one ? '' : '\n\n<i>' + t.more + ABQ_SITE + '</i>'), { inline_keyboard: [row, [{ text: t.cancel, callback_data: 'ka:x' }]] });
  }
  if (kind === 'd' && st.type) {
    const d = Number(parts[2]);
    st.from = abqDay_(d === 1 ? 1 : 0); st.to = d === 2 ? abqDay_(1) : st.from;
    const one = st.type === 'late' || st.type === 'early';
    st.step = one ? 'time' : 'reason'; abqSetState_(chatId, st);
    return edit(t[st.type] + ' · ' + abqDM_(st.from) + (st.to !== st.from ? '–' + abqDM_(st.to) : '') + '\n\n' + (one ? (st.type === 'late' ? t.timeLate : t.timeEarly) : t.reason));
  }
  if (kind === 'send' && st.step === 'confirm') {
    abqSetState_(chatId, null);
    const form = { cls: st.cls, student: st.child, type: st.type, from: st.from, to: st.to, time: st.time || '', reason: st.reason,
      parent: String(mine[0].name || '').length >= 3 ? mine[0].name : 'Ata-ana', relation: '', phone: String(mine[0].phone || '') };
    const res = abqCall_('abs_bot_report', { p_form: form, p_chat: chatId });
    if (!res.ok) return edit(res.error === 'limit' ? t.limit : t.err + ABQ_SITE);
    edit(t.sent.replace('{r}', res.ref));
    const r = { ref: res.ref, cls: form.cls, student: form.student, parent: form.parent, relation: '', phone: form.phone, type: form.type,
      from: form.from, to: form.to, time: form.time, reason: form.reason, hasNote: false };
    if (abqNotify_(r)) abqCall_('abs_bot_ack', { p_sent: [res.ref], p_told: [] });
    return;
  }
  return edit(t.expired);
}
function abqPickChild_(chatId, mine, i, t, edit) {
  const p = mine[i];
  if (!p) return edit ? edit(t.expired) : send_(chatId, t.expired);
  abqSetState_(chatId, { step: 'type', child: p.child, cls: String(p.cls).toUpperCase() });
  const text = '👤 <b>' + esc_(p.child) + '</b> · ' + esc_(p.cls) + '\n\n' + t.type;
  const kb = { inline_keyboard: [
    [{ text: t.sick, callback_data: 'ka:t:sick' }, { text: t.family, callback_data: 'ka:t:family' }],
    [{ text: t.late, callback_data: 'ka:t:late' }, { text: t.early, callback_data: 'ka:t:early' }],
    [{ text: t.cancel, callback_data: 'ka:x' }],
  ] };
  return edit ? edit(text, kb) : send_(chatId, text, kb);
}

/* ---------- class teacher's buttons ---------- */

function abqTeacherButton_(q, parts, edit) {
  const chatId = q.message.chat.id;
  const teacher = identify_(q.from);
  const ref = parts[2], cls = parts[3];
  if (!abqMay_(teacher, cls)) return;
  if (parts[1] === 'no') {
    abqSetState_(chatId, { step: 'why', ref: ref, cls: cls, mid: q.message.message_id });
    return send_(chatId, '❌ ' + esc_(ref) + ': ata-anaǵa sebebin jazıń (mısalı: anıqlama kerek).');
  }
  return abqDecide_(chatId, q.from, ref, cls, 'Approved', '', q.message.message_id);
}
function abqDecide_(chatId, from, ref, cls, status, comment, mid) {
  const teacher = identify_(from);
  if (!abqMay_(teacher, cls)) return;
  const res = abqCall_('abs_bot_decide', { p_ref: ref, p_status: status, p_comment: comment, p_name: shortName_(teacher.name) });
  const r = res.req;
  if (!res.ok && res.error !== 'done') return send_(chatId, 'Saqlanbadı. Keyinirek qaytadan urınıp kóriń yamasa portalda juwap beriń: kegeyliqm.uz/portal/absence-desk.html');
  const line = r.status === 'Approved' ? '✅ <b>Qabıl etildi</b>' : '❌ <b>Qabıl etilmedi</b>';
  if (mid) {
    tg_('editMessageText', { chat_id: chatId, message_id: mid, parse_mode: 'HTML',
      text: abqCard_(r) + '\n\n' + line + ' · ' + esc_(r.decidedBy) + (r.comment ? '\n💬 ' + esc_(r.comment) : '') });
  }
  if (res.ok) {
    if (!mid || status === 'Rejected') send_(chatId, line + ' · ' + esc_(r.ref));
    if (abqTell_(r)) abqCall_('abs_bot_ack', { p_sent: [], p_told: [r.ref] });
  }
}

/* ---------- class teacher marks a pupil who did not come (/kelmedi, or the button under the morning list) ---------- */

const ABQ_MARK_KB_ = { inline_keyboard: [[{ text: '➕ Kelmegendi belgilew', callback_data: 'ka:m' }]] };
const ABQ_MARK_TYPES_ = { unknown: '❓ Sebepsiz', sick: '🤒 Awırıw', family: '👪 Shańaraq sebebi', late: '⏰ Keshikti' };

/** Classes a teacher may mark: every class for a bot admin, the own class for a class teacher. */
function abqMarkClasses_(teacher) {
  const have = spClasses_(spStudents_().map((s) => ({ cls: String(s.cls).toUpperCase() })));
  if (teacher.role === 'admin') return have;
  const me = abqNorm_(teacher.name);
  return have.filter((c) => ABQ_HEADS[c] && abqNorm_(ABQ_HEADS[c]) === me);
}
function abqMarkStart_(chatId, teacher, edit) {
  const say = (text, kb) => (edit ? edit(text, kb) : send_(chatId, text, kb));
  const cls = abqMarkClasses_(teacher);
  if (!cls.length) return say('Bul buyrıq klass basshıları ushın.');
  if (cls.length === 1) return abqMarkPupils_(chatId, cls[0], edit);
  const rows = [];
  for (let i = 0; i < cls.length; i += 4) rows.push(cls.slice(i, i + 4).map((c) => ({ text: c, callback_data: 'ka:mc:' + c })));
  rows.push([{ text: '✖ Biykar etiw', callback_data: 'ka:x' }]);
  return say('Qaysı klass?', { inline_keyboard: rows });
}
function abqMarkPupils_(chatId, cls, edit) {
  const say = (text, kb) => (edit ? edit(text, kb) : send_(chatId, text, kb));
  const list = spStudents_().filter((s) => String(s.cls).toUpperCase() === cls);
  if (!list.length) return say(esc_(cls) + ': oqıwshılar dizimi tabılmadı.');
  const rows = [];
  for (let i = 0; i < list.length; i += 2) rows.push(list.slice(i, i + 2).map((s) => ({ text: s.name, callback_data: 'ka:mp:' + s.row })));
  rows.push([{ text: '✖ Biykar etiw', callback_data: 'ka:x' }]);
  return say('<b>' + esc_(cls) + '</b> · búgin kim kelmedi?', { inline_keyboard: rows });
}
function abqMarkButton_(q, parts, edit) {
  const chatId = q.message.chat.id;
  const teacher = identify_(q.from);
  if (!teacher) return;
  const kind = parts[1];
  if (kind === 'm') return abqMarkStart_(chatId, teacher, null);
  if (kind === 'mc') {
    const cls = String(parts[2] || '').toUpperCase();
    if (!abqMay_(teacher, cls)) return;
    return abqMarkPupils_(chatId, cls, edit);
  }
  if (kind === 'mp') {
    const s = spStudents_().find((x) => x.row === Number(parts[2]));
    if (!s) return edit('Oqıwshı tabılmadı. Qaytadan baslań: /kelmedi');
    const cls = String(s.cls).toUpperCase();
    if (!abqMay_(teacher, cls)) return;
    abqSetState_(chatId, { step: 'mark', cls: cls, student: s.name });
    return edit('👤 <b>' + esc_(s.name) + '</b> · ' + esc_(cls) + '\n\nSebebi?', { inline_keyboard: [
      [{ text: ABQ_MARK_TYPES_.unknown, callback_data: 'ka:mt:unknown' }, { text: ABQ_MARK_TYPES_.sick, callback_data: 'ka:mt:sick' }],
      [{ text: ABQ_MARK_TYPES_.family, callback_data: 'ka:mt:family' }, { text: ABQ_MARK_TYPES_.late, callback_data: 'ka:mt:late' }],
      [{ text: '✖ Biykar etiw', callback_data: 'ka:x' }],
    ] });
  }
  if (kind === 'mt') {
    const st = abqState_(chatId);
    if (!st || st.step !== 'mark' || !ABQ_MARK_TYPES_[parts[2]]) return edit('Waqıt ótip ketti. Qaytadan baslań: /kelmedi');
    if (!abqMay_(teacher, st.cls)) return;
    abqSetState_(chatId, null);
    const res = abqCall_('abs_bot_mark', { p_class: st.cls, p_student: st.student, p_type: parts[2], p_name: shortName_(teacher.name) });
    const head = '👤 <b>' + esc_(st.student) + '</b> · ' + esc_(st.cls) + '\n';
    if (res.error === 'exists') return edit(head + 'Búgin ushın aldın belgilengen: ' + (ABQ_TYPE_[res.req.type] || res.req.type) + (res.req.status === 'New' ? ' ⏳' : ''), ABQ_MARK_KB_);
    if (!res.ok) return edit(head + 'Saqlanbadı. Keyinirek qaytadan urınıp kóriń.');
    return edit(head + '✅ Búgin kelmedi dep belgilendi: ' + ABQ_MARK_TYPES_[parts[2]] + '\n<i>' + esc_(res.req.ref) + '</i>', ABQ_MARK_KB_);
  }
}

/* ---------- setup and checks (run from the editor) ---------- */

/** Run once after the website admin has opened the door in the database (see the top of this file). */
function abqSetup() {
  const P = PropertiesService.getScriptProperties();
  const key = (Utilities.getUuid() + Utilities.getUuid()).replace(/-/g, '');
  const res = UrlFetchApp.fetch(ABQ_DB + 'abs_bot_enrol', {
    method: 'post', contentType: 'application/json', muteHttpExceptions: true,
    headers: { apikey: ABQ_PUB, Authorization: 'Bearer ' + ABQ_PUB }, payload: JSON.stringify({ p_key: key }),
  });
  let out = {};
  try { out = JSON.parse(res.getContentText()); } catch (e) { out = { ok: false, error: 'HTTP ' + res.getResponseCode() }; }
  if (out && out.ok) { P.setProperty('ABQ_KEY', key); console.log('abqSetup: the bot is connected to the portal database.'); }
  else console.log('abqSetup: NOT connected (' + (out && (out.error || out.message)) + '). The old key, if any, is kept.');
}
/** Shows whether the connection works and who would get each class's requests. Sends nothing. */
function abqCheck() {
  const got = abqCall_('abs_bot_pull', {});
  console.log('database: ' + (got.ok ? 'ok, waiting to send: ' + got.new.length + ' new, ' + got.decided.length + ' answers' : 'NOT ok (' + got.error + ')'));
  Object.keys(ABQ_HEADS).forEach((c) => {
    const want = abqNorm_(ABQ_HEADS[c]);
    const found = getTeachers_().filter((t) => abqNorm_(t.name) === want);
    console.log(c + ': ' + (found.length ? shortName_(found[0].name) + (found[0].tgId ? ' ✓ in the bot' : ' — not registered in the bot yet → admins') : 'NOT in the Teachers sheet → admins'));
  });
}
