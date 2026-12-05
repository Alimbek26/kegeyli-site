/**
 * Kegeyli QM – Telegram bot for absence requests (works together with Absence.gs and Code.gs).
 *
 *  Class teachers (no login):   new requests with ✅ / ❌ / 📞 buttons, reject reasons, /absent, /pending, /today, /week,
 *                               8:00 list of today's absences, 12:00 reminder of unanswered requests.
 *  Parents:                      report an absence step by step in the bot, get the answer in Telegram, /my.
 *  Director / administration:    8:00 school summary, Saturday weekly report, alert when a student misses 5+ days a month.
 *
 * Telegram is read by a trigger every minute (absPoll). While someone is in the middle of a conversation the
 * same run keeps listening (long polling) so the bot answers at once.
 */

var ABS_TYPE_TX = {sick: "🤒 Awırıw", family: "👪 Shańaraq sebebi", late: "⏰ Keshigip keledi", early: "🚪 Erte ketedi", past: "📝 Bolǵan kelmew", unknown: "❓ Sebepsiz"};
var ABS_FREQ = 5;   // school days absent in a month that trigger an alert to the administration
var ABS_ROSTER_URL = "https://kegeyliqm.uz/absence/roster.json";
var ABS_TRIG_V = "4";

/* ============================ texts for parents (kaa / uz / ru) ============================ */
var PT = {
  hello: ["Assalawma áleykum! Bul — Kegeyli rayonı qánigelestirilgen mektebiniń botı.\nBalańız sabaqqa kele almasa, usı jerden klass basshısına xabar beriń.",
          "Assalomu alaykum! Bu — Kegeyli tumani ixtisoslashtirilgan maktabi boti.\nFarzandingiz darsga kela olmasa, shu yerdan sinf rahbariga xabar bering.",
          "Здравствуйте! Это бот Кегейлийской районной специализированной школы.\nЕсли ребёнок не может прийти в школу, сообщите здесь классному руководителю."],
  report: ["📝 Arza jiberiw", "📝 Ariza yuborish", "📝 Отправить заявку"],
  my: ["📋 Meniń arzalarım", "📋 Mening arizalarim", "📋 Мои заявки"],
  lang: ["🌐 Til", "🌐 Til", "🌐 Язык"],
  cls: ["Balańız qaysı klassta oqıydı?", "Farzandingiz qaysi sinfda o‘qiydi?", "В каком классе учится ребёнок?"],
  student: ["Oqıwshını tańlań:", "O‘quvchini tanlang:", "Выберите ученика:"],
  notlisted: ["✍️ Dizimde joq — atın jazaman", "✍️ Ro‘yxatda yo‘q — ismini yozaman", "✍️ Нет в списке — напишу имя"],
  typename: ["Oqıwshınıń familiyası hám atın jazıń:", "O‘quvchining familiyasi va ismini yozing:", "Напишите фамилию и имя ученика:"],
  same: ["🔁 {s} ({c})", "🔁 {s} ({c})", "🔁 {s} ({c})"],
  type: ["Ne bolǵanın tańlań:", "Nima bo‘lganini tanlang:", "Что случилось?"],
  t_sick: ["🤒 Awırıp qaldı", "🤒 Kasal bo‘lib qoldi", "🤒 Заболел(а)"],
  t_family: ["👪 Shańaraq sebebi", "👪 Oilaviy sabab", "👪 Семейные обстоятельства"],
  t_late: ["⏰ Keshigip keledi", "⏰ Kechikib keladi", "⏰ Опоздает"],
  t_early: ["🚪 Erte ketedi", "🚪 Erta ketadi", "🚪 Уйдёт раньше"],
  t_past: ["📝 Kelmegenin túsindiriw", "📝 Kelmaganini tushuntirish", "📝 Объяснить пропуск"],
  when: ["Qaysı kúnler?", "Qaysi kunlar?", "Какие дни?"],
  d_today: ["Búgin", "Bugun", "Сегодня"], d_tom: ["Erteń", "Ertaga", "Завтра"], d_2: ["Búgin + erteń", "Bugun + ertaga", "Сегодня + завтра"],
  d_3: ["3 kún", "3 kun", "3 дня"], d_yes: ["Keshe", "Kecha", "Вчера"], d_other: ["✍️ Basqa kún", "✍️ Boshqa kun", "✍️ Другие дни"],
  typedate: ["Kúndi jazıń, mısalı: 05.12 yamasa 05.12-07.12", "Sanani yozing, masalan: 05.12 yoki 05.12-07.12", "Напишите дату, например: 05.12 или 05.12-07.12"],
  baddate: ["Kúndi túsinbedim. Mısalı: 05.12 yamasa 05.12-07.12 (30 kúnnen kóp emes).", "Sanani tushunmadim. Masalan: 05.12 yoki 05.12-07.12 (30 kundan ko‘p emas).", "Не понял дату. Например: 05.12 или 05.12-07.12 (не больше 30 дней)."],
  time_late: ["Saat neshede keledi?", "Soat nechada keladi?", "Во сколько придёт?"],
  time_early: ["Saat neshede ketedi?", "Soat nechada ketadi?", "Во сколько уйдёт?"],
  typetime: ["Waqıttı jazıń, mısalı: 10:30", "Vaqtni yozing, masalan: 10:30", "Напишите время, например: 10:30"],
  reason: ["Sebebin qısqasha jazıń (mısalı: temperaturası bar):", "Sababini qisqacha yozing (masalan: harorati bor):", "Коротко напишите причину (например: температура):"],
  short: ["Sál tolıqıraq jazıń.", "Biroz batafsilroq yozing.", "Напишите чуть подробнее."],
  note_need: ["📎 3 kún hám onnan kóp awırǵanda shıpaker anıqlaması kerek. Anıqlamanıń súwretin jiberiń:", "📎 3 kun va undan ko‘p kasallikda shifokor ma’lumotnomasi kerak. Ma’lumotnoma suratini yuboring:", "📎 При болезни от 3 дней нужна справка врача. Пришлите фото справки:"],
  note_opt: ["📎 Shıpaker anıqlaması bolsa, súwretin jiberiń (májbúriy emes):", "📎 Shifokor ma’lumotnomasi bo‘lsa, suratini yuboring (ixtiyoriy):", "📎 Если есть справка врача, пришлите фото (необязательно):"],
  skip: ["Ótkerip jiberiw ➡", "O‘tkazib yuborish ➡", "Пропустить ➡"],
  photo_only: ["Súwret jiberiń (fayl emes, súwret retinde).", "Surat yuboring (fayl emas, surat sifatida).", "Пришлите фото (как фото, не как файл)."],
  name: ["Sizdiń atıńız? (familiya, at)", "Ismingiz? (familiya, ism)", "Ваше имя? (фамилия, имя)"],
  rel: ["Oqıwshıǵa kim bolasız?", "O‘quvchiga kim bo‘lasiz?", "Кем вы приходитесь ученику?"],
  r_ana: ["Anası", "Onasi", "Мама"], r_ake: ["Ákesi", "Otasi", "Папа"], r_x: ["Basqa", "Boshqa", "Другое"],
  phone: ["Telefon nomerińizdi jiberiń — tómendegi túymeni basıń yamasa jazıń (+998...):", "Telefon raqamingizni yuboring — pastdagi tugmani bosing yoki yozing (+998...):", "Отправьте номер телефона — нажмите кнопку ниже или напишите (+998...):"],
  phone_btn: ["📱 Nomerdi jiberiw", "📱 Raqamni yuborish", "📱 Отправить номер"],
  badphone: ["Nomer durıs emes. Mısalı: +998901234567", "Raqam noto‘g‘ri. Masalan: +998901234567", "Неверный номер. Например: +998901234567"],
  check: ["Tekserıń hám jiberiń:", "Tekshiring va yuboring:", "Проверьте и отправьте:"],
  send: ["✅ Jiberiw", "✅ Yuborish", "✅ Отправить"], again: ["✏️ Basınan", "✏️ Boshidan", "✏️ Заново"], cancel: ["✖ Biykar etiw", "✖ Bekor qilish", "✖ Отменить"],
  cancelled: ["Biykar etildi.", "Bekor qilindi.", "Отменено."],
  sent: ["✅ Arza jiberildi: {r}\nKlass basshısı juwap bergende usı jerge xabar keledi.", "✅ Ariza yuborildi: {r}\nSinf rahbari javob berganda shu yerga xabar keladi.", "✅ Заявка отправлена: {r}\nКогда классный руководитель ответит, сообщение придёт сюда."],
  err: ["Qátelik: {e}. Qaytadan urınıp kóriń.", "Xatolik: {e}. Qayta urinib ko‘ring.", "Ошибка: {e}. Попробуйте ещё раз."],
  limit: ["Búginge arzalar sanı jetti. Erteń jiberiń yamasa mektepke qońıraw etiń.", "Bugunga arizalar soni yetdi. Ertaga yuboring yoki maktabga qo‘ng‘iroq qiling.", "Лимит заявок на сегодня исчерпан. Отправьте завтра или позвоните в школу."],
  linked: ["✅ {r} arzası usı chatqa jalǵandı. Juwap kelgende xabar beremen.", "✅ {r} arizasi shu chatga ulandi. Javob kelganda xabar beraman.", "✅ Заявка {r} привязана к этому чату. Сообщу, когда будет ответ."],
  approved: ["✅ Arzańız qabıl etildi", "✅ Arizangiz qabul qilindi", "✅ Ваша заявка принята"],
  rejected: ["❌ Arzańız qabıl etilmedi", "❌ Arizangiz qabul qilinmadi", "❌ Ваша заявка не принята"],
  teacher: ["Klass basshısı", "Sinf rahbari", "Классный руководитель"], comment: ["Pikiri", "Izohi", "Комментарий"],
  none: ["Sizde ele arza joq.", "Sizda hali ariza yo‘q.", "У вас пока нет заявок."],
  st_New: ["⏳ kútilmekte", "⏳ kutilmoqda", "⏳ ожидает"], st_Approved: ["✅ qabıl etildi", "✅ qabul qilindi", "✅ принята"], st_Rejected: ["❌ qabıl etilmedi", "❌ qabul qilinmadi", "❌ не принята"],
  help: ["📝 /report — arza jiberiw\n📋 /my — meniń arzalarım\n🌐 /lang — til\n\nSaytta da bar: kegeyliqm.uz/absence/", "📝 /report — ariza yuborish\n📋 /my — mening arizalarim\n🌐 /lang — til\n\nSaytda ham bor: kegeyliqm.uz/absence/", "📝 /report — отправить заявку\n📋 /my — мои заявки\n🌐 /lang — язык\n\nТакже на сайте: kegeyliqm.uz/absence/"]
};
var PLANG = {kaa: 0, uz: 1, ru: 2};
function pt_(k, lang, v) { var a = PT[k] || [k], s = a[PLANG[lang] || 0] || a[0]; if (v) Object.keys(v).forEach(function (x) { s = s.split("{" + x + "}").join(v[x]); }); return s; }

/* ============================ polling ============================ */
function absPoll() {   // trigger: every minute
  var P = PropertiesService.getScriptProperties();
  if (!P.getProperty("TG_TOKEN")) return;
  if (P.getProperty("TRIG_V") != ABS_TRIG_V) { try { absEnsureTriggers_(); absSetCommands_(); P.setProperty("TRIG_V", ABS_TRIG_V); } catch (x) {} }
  var c = CacheService.getScriptCache();
  if (c.get("polling")) return;
  c.put("polling", "1", 75);
  var end = Date.now() + 50000;
  try {
    absPollOnce_(0);
    try { absComments_(); } catch (x) { log_("comments", "Error", "", String(x && x.message || x)); }
    while (c.get("conv_live") && Date.now() < end - 26000) absPollOnce_(20);   // someone is mid-conversation: answer at once
  } finally { c.remove("polling"); }
}
function absPollOnce_(wait) {
  var P = PropertiesService.getScriptProperties(), off = +(P.getProperty("TG_OFFSET") || 0);
  var r = tg_("getUpdates", {offset: off, timeout: wait || 0, allowed_updates: ["message", "callback_query"]});
  if (!r || !r.ok) return 0;
  r.result.forEach(function (up) {
    off = Math.max(off, up.update_id + 1);
    P.setProperty("TG_OFFSET", String(off));   // saved before handling: one bad update can never repeat forever
    try {
      if (up.callback_query) absOnButton_(up.callback_query);
      else if (up.message) absOnMessage_(up.message);
    } catch (x) { log_("telegram", "Error", "", String(x && x.message || x)); }
  });
  return r.result.length;
}
function absLive_() { CacheService.getScriptCache().put("conv_live", "1", 180); }

/* ============================ who is this chat? ============================ */
function absWatchers_() { try { return JSON.parse(PropertiesService.getScriptProperties().getProperty("WATCHERS") || "{}"); } catch (x) { return {}; } }
function absAdminChats_() {   // director / administration chats + administrator desk users with Telegram
  var out = Object.keys(absWatchers_()), u = users_();
  Object.keys(u).forEach(function (n) { if ((u[n].role || "admin") == "admin" && u[n].tg && out.indexOf(String(u[n].tg)) < 0) out.push(String(u[n].tg)); });
  return out;
}
function absChatClasses_(chat) {   // classes this chat may answer; null = not staff; "*" = administration
  chat = String(chat);
  if (absAdminChats_().indexOf(chat) >= 0) return "*";
  var m = absClasses_(), out = [];
  Object.keys(m).forEach(function (c) { if (m[c].tg == chat || (m[c].user && String(absTgOf_(m[c].user)) == chat)) out.push(c); });
  return out.length ? out : null;
}
function absClassChats_(cls) {   // who gets a class's requests
  var cl = absClasses_()[cls], to = [];
  if (cl && cl.tg) to.push(String(cl.tg));
  if (cl && cl.user && absTgOf_(cl.user) && to.indexOf(String(absTgOf_(cl.user))) < 0) to.push(String(absTgOf_(cl.user)));
  if (!to.length) to = absAdminChats_();   // no class teacher linked yet: administration answers
  return to;
}
function absTgName_(from) { return clean_(((from.first_name || "") + " " + (from.last_name || "")).trim() || (from.username ? "@" + from.username : "Telegram"), 60); }

/* ============================ messages in ============================ */
function absOnMessage_(m) {
  var chat = String(m.chat.id), t = String(m.text || "").trim(), c = CacheService.getScriptCache();
  if (m.chat.type && m.chat.type != "private") return;
  var k = t.match(/^\/start(?:\s+(\S+))?$/);
  if (k && k[1]) return absStartCode_(m, chat, k[1]);
  // a teacher is typing the reason for a rejection
  var aw = c.get("rw_" + chat);
  if (aw && t && t.charAt(0) != "/") { c.remove("rw_" + chat); aw = JSON.parse(aw); return absDecideTg_(chat, m.from, aw.ref, "Rejected", clean_(t, 300), aw.mid); }
  // parent conversation in progress
  var cv = absConv_(chat);
  if (cv && cv.step && t.charAt(0) != "/") return absParentInput_(chat, m, cv);
  var staff = absChatClasses_(chat), cmd = (t.match(/^\/(\w+)/) || [])[1];
  cmd = cmd ? cmd.toLowerCase() : "";
  if (staff) {
    if (cmd == "today" || cmd == "bugin") return absSendDay_(chat, staff, absToday_(), true);
    if (cmd == "week" || cmd == "hapte") return absSendWeek_(chat, staff);
    if (cmd == "pending" || cmd == "kutilmekte") return absSendPending_(chat, staff, false);
    if (cmd == "absent" || cmd == "kelmedi") return absMarkStart_(chat, staff);
    if ((cmd == "comments" || cmd == "pikirler") && staff == "*") return absCommentsToggle_(chat);
    if (cmd == "help" || cmd == "start" || !cmd) return absStaffHelp_(chat, staff);
  }
  if (cmd == "lang") return absAskLang_(chat, null);
  if (cmd == "my") return absParentMine_(chat);
  if (cmd == "report" || t == pt_("report", absPLang_(chat))) return absParentStart_(chat, m.from);
  if (cmd == "cancel") { var cl = absPLang_(chat); absConvEnd_(chat); return tg_("sendMessage", {chat_id: chat, text: pt_("cancelled", cl), reply_markup: {remove_keyboard: true}}); }
  if (cmd == "help") return tg_("sendMessage", {chat_id: chat, text: pt_("help", absPLang_(chat))});
  // /start without a code, or anything else from a parent
  var pl = absParentByChat_(chat);
  if (!pl) return absAskLang_(chat, "hello");
  return absParentMenu_(chat, pl.lang);
}
function absStartCode_(m, chat, code) {
  var P = PropertiesService.getScriptProperties(), c = CacheService.getScriptCache();
  if (code == "report") return absParentStart_(chat, m.from);
  if (/^[CW][A-Z0-9]{11}$/.test(code)) {   // class teacher (C) or administration (W) invite
    var v = P.getProperty("INV_" + code);
    if (!v) return tg_("sendMessage", {chat_id: chat, text: "⚠️ Bul silteme eskirgen yamasa paydalanılǵan. Administratordan jańasın sorań.\nThis link has expired or was used. Ask the administrator for a new one."});
    v = JSON.parse(v); P.deleteProperty("INV_" + code);
    var name = absTgName_(m.from || {});
    if (code.charAt(0) == "W") {
      var w = absWatchers_(); w[chat] = {name: name, since: iso_(new Date())};
      P.setProperty("WATCHERS", JSON.stringify(w));
      log_(name, "Telegram linked (administration)", "", "");
      absSetCommands_(chat, "admin");
      return tg_("sendMessage", {chat_id: chat, parse_mode: "HTML", text: "✅ <b>Basshılıq</b> retinde jalǵandıńız.\n\n" +
        "• Hár sabaq kúni 8:00 — mektep boyınsha búgingi kelmew\n• Hár shembi 14:00 — hápte esabatı\n• Oqıwshı bir ayda " + ABS_FREQ + "+ kún kelmese — eskertiw\n\n" +
        "/today — búgin · /week — usı hápte · /pending — juwapsız arzalar\n\nYou are linked as administration: daily summary, weekly report and frequent-absence alerts."});
    }
    var cm = absClasses_(), o = cm[v.cls] || {teacher: v.teacher || "", user: ""};
    o.tg = chat; o.tgName = name; o.linked = iso_(new Date()); cm[v.cls] = o; absSaveClasses_(cm);
    log_(name, "Telegram linked to class", v.cls, "");
    absSetCommands_(chat, "teacher");
    return tg_("sendMessage", {chat_id: chat, parse_mode: "HTML", text: "✅ <b>" + v.cls + "</b> — siz klass basshısı retinde jalǵandıńız.\n\n" +
      "Ata-ana arza jibergende xabar usı jerge keledi:\n✅ Qabıl etiw · ❌ Qabıl etpew (sebebi menen) · 📞 Ata-anaǵa qońıraw\n\n" +
      "⏰ 8:00 — búgin kelmeytuǵınlar dizimi\n🔔 12:00 — juwap berilmegen arzalar eskertiwi\n\n" +
      "/absent — arzasız kelmegen oqıwshını belgilew\n/pending — juwapsız arzalar\n/today — búgin · /week — usı hápte\n\n" +
      "✅ You are the class teacher of " + v.cls + ". Requests come here with buttons."});
  }
  var pm = code.match(/^PAB(\d{8})([A-Z0-9]{8})$/);   // parent follows an existing request from the website
  if (pm) {
    var ref = "AB-" + pm[1].slice(0, 4) + "-" + pm[1].slice(4), r = absRows_().filter(function (x) { return x.ref == ref; })[0];
    if (!r || String(r.key).toUpperCase() != pm[2]) return tg_("sendMessage", {chat_id: chat, text: "⚠️ Not found."});
    absReq_().getRange(r.row, 20).setValue(chat);
    var pl = absParentByChat_(chat), lang = pl ? pl.lang : "kaa";
    absSaveParent_(r.phone, chat, r.parent, r.relation, lang);
    tg_("sendMessage", {chat_id: chat, text: pt_("linked", lang, {r: ref})});
    if (r.status != "New") absTellParent_(r, r.status, r.decidedBy, r.comment);
    return absParentMenu_(chat, lang);
  }
  if (/^[A-Z0-9]{10}$/.test(code)) {   // staff account link from the staff page
    var who = c.get("tgl_" + code), u = users_();
    if (!who || !u[who]) return;
    u[who].tg = chat; saveUsers_(u); c.remove("tgl_" + code);
    log_(who, "Telegram connected", "", "");
    absSetCommands_(chat, (u[who].role || "admin") == "admin" ? "admin" : "teacher");
    return tg_("sendMessage", {chat_id: chat, text: "✅ Kegeyli QM: " + who + " — absence requests will come here.\nKelmew arzaları endi usı jerge keledi."});
  }
  return absAskLang_(chat, "hello");
}
function absStaffHelp_(chat, staff) {
  return tg_("sendMessage", {chat_id: chat, parse_mode: "HTML", text: (staff == "*" ? "👔 <b>Basshılıq</b>" : "👩‍🏫 <b>" + staff.join(", ") + "</b>") +
    "\n\n/today — búgin kelmeytuǵınlar\n/week — usı hápte\n/pending — juwap berilmegen arzalar" + (staff == "*" ? "\n/comments — saytqa jazılǵan pikirler: qosıw / óshiriw" : "\n/absent — arzasız kelmegen oqıwshını belgilew") +
    "\n\nℹ️ Ata-ana arzası kelgende ✅ yamasa ❌ túymesin basıń."});
}

/* ============================ buttons ============================ */
function absOnButton_(q) {
  var chat = String(q.message ? q.message.chat.id : q.from.id), d = String(q.data || ""), mid = q.message ? q.message.message_id : null;
  var ans = function (text, alert) { tg_("answerCallbackQuery", {callback_query_id: q.id, text: text || "", show_alert: !!alert}); };
  var p = d.split(":");
  if (p[0] == "p") { ans(); absLive_(); return absParentButton_(chat, q, p, mid); }
  if (p[0] == "m") { ans(); absLive_(); return absMarkButton_(chat, q, p, mid); }
  var ref = p[1], r = ref ? absRows_().filter(function (x) { return x.ref == ref; })[0] : null;
  if (!r) return ans("Not found", true);
  var cls = absChatClasses_(chat);
  if (!cls || (cls != "*" && cls.indexOf(String(r.cls)) < 0)) return ans("⛔ Bul siz klassıńız emes / Not your class", true);
  if (p[0] == "call") {
    ans();
    var nm = String(r.parent || "Ata-ana").split(" ");
    return tg_("sendContact", {chat_id: chat, phone_number: String(r.phone), first_name: nm[0] + " (" + r.cls + ")", last_name: (nm.slice(1).join(" ") + " · " + r.student).trim(), reply_to_message_id: mid});
  }
  if (r.status != "New" && p[0] != "bk") { ans(r.status == "Approved" ? "✅ Qabıl etilgen" : "❌ Qabıl etilmegen"); return absEditDecided_(chat, mid, r); }
  if (p[0] == "ok") { ans("✅"); return absDecideTg_(chat, q.from, ref, "Approved", "", mid); }
  if (p[0] == "no") {   // ask why
    ans();
    return tg_("editMessageReplyMarkup", {chat_id: chat, message_id: mid, reply_markup: {inline_keyboard: [
      [{text: "📄 Shıpaker anıqlaması kerek", callback_data: "rj:" + ref + ":1"}], [{text: "❓ Sebep jetkiliksiz", callback_data: "rj:" + ref + ":2"}],
      [{text: "📞 Ata-ana menen sóylesemen", callback_data: "rj:" + ref + ":3"}], [{text: "✍️ Óz sebebimdi jazaman", callback_data: "rw:" + ref}],
      [{text: "⬅ Artqa", callback_data: "bk:" + ref}]]}});
  }
  if (p[0] == "rj") {
    var why = {1: "Shıpaker anıqlaması kerek.", 2: "Sebep jetkiliksiz.", 3: "Klass basshısı siz benen sóylesedi."}[p[2]] || "";
    ans("❌"); return absDecideTg_(chat, q.from, ref, "Rejected", why, mid);
  }
  if (p[0] == "rw") {
    ans(); CacheService.getScriptCache().put("rw_" + chat, JSON.stringify({ref: ref, mid: mid}), 1800); absLive_();
    return tg_("sendMessage", {chat_id: chat, text: "✍️ " + r.student + " (" + ref + ") — sebebin jazıń. Bul ata-anaǵa kórsetiledi:", reply_markup: {force_reply: true, input_field_placeholder: "Sebebi..."}});
  }
  if (p[0] == "bk") { ans(); return tg_("editMessageReplyMarkup", {chat_id: chat, message_id: mid, reply_markup: absKb_(r)}); }
  ans();
}
function absKb_(r) {
  return {inline_keyboard: [[{text: "✅ Qabıl etiw", callback_data: "ok:" + r.ref}, {text: "❌ Qabıl etpew", callback_data: "no:" + r.ref}],
                            [{text: "📞 Ata-anaǵa qońıraw", callback_data: "call:" + r.ref}]]};
}
function absDecideTg_(chat, from, ref, st, comment, mid) {
  var lock = LockService.getScriptLock(); lock.waitLock(20000);
  var r;
  try {
    r = absRows_().filter(function (x) { return x.ref == ref; })[0];
    if (!r) return;
    if (r.status == "New") {
      var who = absTgName_(from || {});
      absReq_().getRange(r.row, 15, 1, 4).setValues([[st, who + " (Telegram)", new Date(), comment || ""]]);
      log_(who, "Absence " + st.toLowerCase() + " (Telegram)", ref, comment || "");
      r.status = st; r.decidedBy = who; r.comment = comment || "";
      try { absTellParent_(r, st, who, comment); } catch (x) {}
    }
  } finally { lock.releaseLock(); }
  if (mid) absEditDecided_(chat, mid, r);
  else tg_("sendMessage", {chat_id: chat, text: (r.status == "Approved" ? "✅ " : "❌ ") + r.student + " — " + ref});
}
function absEditDecided_(chat, mid, r) {
  tg_("editMessageText", {chat_id: chat, message_id: mid, parse_mode: "HTML", disable_web_page_preview: true,
    text: absMsg_(r) + "\n\n" + (r.status == "Approved" ? "✅ <b>Qabıl etildi</b>" : "❌ <b>Qabıl etilmedi</b>") + " · " + absEsc_(String(r.decidedBy || "").replace(/ \(Telegram\)$/, "")) +
      (r.comment ? "\n💬 " + absEsc_(r.comment) : "") + (r.pchat ? "\n📲 Ata-anaǵa xabar jiberildi" : ""),
    reply_markup: {inline_keyboard: [[{text: "📞 Ata-anaǵa qońıraw", callback_data: "call:" + r.ref}]]}});
}

/* ============================ messages out ============================ */
function absEsc_(s) { return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
function absDM_(s) { s = String(s || ""); return s.slice(8, 10) + "." + s.slice(5, 7); }
function absMsg_(a) {
  var when = a.from == a.to ? absDM_(a.from) : absDM_(a.from) + "–" + absDM_(a.to) + " (" + a.days + " kún)";
  return (ABS_TYPE_TX[a.type] || a.type) + " — <b>" + absEsc_(a.cls) + "</b>\n<b>" + absEsc_(a.student) + "</b>\n📅 " + when + (a.time ? " · " + absEsc_(a.time) : "") +
    "\n💬 " + absEsc_(a.reason) + "\n👤 " + absEsc_(a.parent) + (a.relation ? " (" + absEsc_(a.relation) + ")" : "") + " · " + absEsc_(a.phone) +
    (a.pchat ? " · 📲" : "") + "\n<i>" + a.ref + "</i>";
}
function absNotify_(a) {
  if (!PropertiesService.getScriptProperties().getProperty("TG_TOKEN")) return;
  absClassChats_(a.cls).forEach(function (id) {
    tg_("sendMessage", {chat_id: id, parse_mode: "HTML", text: "🔔 " + absMsg_(a), reply_markup: absKb_(a), disable_web_page_preview: true});
    if (a.noteId) absSendNote_(id, a.noteId, a);
  });
}
function absSendNote_(chat, fileId, a) {   // the doctor's note goes only to the class teacher's private chat
  try {
    var b = DriveApp.getFileById(fileId).getBlob();
    UrlFetchApp.fetch("https://api.telegram.org/bot" + PropertiesService.getScriptProperties().getProperty("TG_TOKEN") + "/sendPhoto",
      {method: "post", payload: {chat_id: chat, caption: "📎 " + a.ref + " · " + a.student, photo: b}, muteHttpExceptions: true});
  } catch (x) {}
}
function absTellParent_(r, st, who, comment) {   // the answer goes to the parent's Telegram, if they connected it
  if (!r.pchat || !PropertiesService.getScriptProperties().getProperty("TG_TOKEN")) return;
  var pl = absParentByChat_(r.pchat), lang = pl ? pl.lang : "kaa";
  var cl = absClasses_()[r.cls] || {}, tname = cl.teacher || String(who || "").replace(/ \(Telegram\)$/, "");
  var when = r.from == r.to ? absDM_(r.from) : absDM_(r.from) + "–" + absDM_(r.to);
  tg_("sendMessage", {chat_id: r.pchat, parse_mode: "HTML", text: "<b>" + pt_(st == "Approved" ? "approved" : "rejected", lang) + "</b>\n\n" +
    absEsc_(r.student) + " · " + absEsc_(r.cls) + "\n📅 " + when + " · <i>" + r.ref + "</i>\n👩‍🏫 " + pt_("teacher", lang) + ": " + absEsc_(tname) +
    (comment ? "\n💬 " + pt_("comment", lang) + ": " + absEsc_(comment) : "")});
}

/* ============================ lists for staff ============================ */
function absToday_() { return Utilities.formatDate(new Date(), "Asia/Tashkent", "yyyy-MM-dd"); }
function absAddDays_(day, n) { var d = new Date(day + "T12:00:00"); d.setDate(d.getDate() + n); return Utilities.formatDate(d, "Asia/Tashkent", "yyyy-MM-dd"); }
function absCounts_(r) { return r.status != "Rejected" || r.type == "unknown"; }   // rejected requests are not absences, teacher-marked "no reason" ones are
function absInClasses_(r, classes) { return classes == "*" || classes.indexOf(String(r.cls)) >= 0; }
function absLine_(r, day) {
  var n = r.days > 1 ? " · " + absSchoolDays_(r.from, day) + "/" + r.days + " kún" : "";
  return "• " + absEsc_(r.student) + " — " + (ABS_TYPE_TX[r.type] || r.type) + (r.time ? " " + absEsc_(r.time) : "") + n + (r.status == "New" ? " ⏳" : "");
}
function absSendDay_(chat, classes, day, always) {
  var rows = absRows_().filter(function (r) { return absCounts_(r) && r.from <= day && r.to >= day && absInClasses_(r, classes); });
  if (!rows.length && !always) return;
  var by = {};
  var seen = {};
  rows = rows.filter(function (r) { var k = r.cls + "|" + String(r.student).toLowerCase().trim(); if (seen[k]) return false; seen[k] = 1; return true; });
  rows.forEach(function (r) { (by[r.cls] = by[r.cls] || []).push(r); });
  var cls = classes == "*" ? absSortCls_(Object.keys(by)) : classes;
  var text = "📋 <b>" + absDM_(day) + " — búgin kelmeytuǵınlar</b>" + (classes == "*" ? " (" + rows.length + ")" : "") + "\n";
  cls.forEach(function (c) { var list = by[c] || []; text += "\n<b>" + c + "</b> (" + list.length + ")\n" + (list.length ? list.map(function (r) { return absLine_(r, day); }).join("\n") : "• —"); });
  if (!cls.length) text += "\n—";
  tg_("sendMessage", {chat_id: chat, parse_mode: "HTML", text: absCut_(text + "\n\n⏳ = juwap kútilmekte")});
}
function absWeekRange_() {
  var day = absToday_(), d = new Date(day + "T12:00:00"), dow = d.getDay() || 7;
  return [absAddDays_(day, 1 - dow), absAddDays_(day, 6 - dow)];   // Monday … Saturday
}
function absDates_(r, a, b) {   // school days of a request inside [a, b], as "yyyy-MM-dd"
  var from = r.from > a ? r.from : a, to = r.to < b ? r.to : b, out = [], d = from, n = 0;
  while (d <= to && n++ < 60) { if (new Date(d + "T12:00:00").getDay() != 0) out.push(d); d = absAddDays_(d, 1); }
  return out;
}
function absStudentDays_(rows, a, b) {   // {cls|student: {dates}} — a day counts once even if two requests cover it
  var m = {};
  rows.forEach(function (r) { var k = r.cls + "|" + String(r.student).replace(/\s+/g, " ").trim(); m[k] = m[k] || {}; absDates_(r, a, b).forEach(function (d) { m[k][d] = 1; }); });
  return m;
}
function absOverlap_(r, a, b) {   // school days of a request inside [a, b]
  var from = r.from > a ? r.from : a, to = r.to < b ? r.to : b;
  return from > to ? 0 : absSchoolDays_(from, to);
}
function absSendWeek_(chat, classes) {
  var w = absWeekRange_(), rows = absRows_().filter(function (r) { return absCounts_(r) && absInClasses_(r, classes) && absOverlap_(r, w[0], w[1]) > 0; });
  var by = {};
  var sd = absStudentDays_(rows, w[0], w[1]);
  rows.forEach(function (r) { var k = r.cls + "|" + String(r.student).replace(/\s+/g, " ").trim(); by[k] = by[k] || {cls: r.cls, s: r.student, d: Object.keys(sd[k]).length, t: {}}; by[k].t[r.type] = 1; });
  var list = Object.keys(by).map(function (k) { return by[k]; }).sort(function (a, b) { return a.cls.localeCompare(b.cls, undefined, {numeric: true}) || b.d - a.d; });
  var text = "🗓 <b>" + absDM_(w[0]) + "–" + absDM_(w[1]) + " — usı hápte</b>\n", last = "";
  list.forEach(function (x) {
    if (x.cls != last) { text += "\n<b>" + x.cls + "</b>\n"; last = x.cls; }
    text += "• " + absEsc_(x.s) + " — " + x.d + " kún " + Object.keys(x.t).map(function (t) { return (ABS_TYPE_TX[t] || "").split(" ")[0]; }).join("") + "\n";
  });
  if (!list.length) text += "\nKelmew bolmadı 🎉";
  tg_("sendMessage", {chat_id: chat, parse_mode: "HTML", text: absCut_(text)});
}
function absSendPending_(chat, classes, onlyOld) {
  var cut = Utilities.formatDate(new Date(Date.now() - 3600e3), "Asia/Tashkent", "yyyy-MM-dd HH:mm");
  var rows = absRows_().filter(function (r) { return r.status == "New" && absInClasses_(r, classes) && (!onlyOld || String(r.submitted) <= cut); });
  if (!rows.length) { if (!onlyOld) tg_("sendMessage", {chat_id: chat, text: "✅ Juwap berilmegen arza joq."}); return 0; }
  tg_("sendMessage", {chat_id: chat, parse_mode: "HTML", text: (onlyOld ? "🔔 <b>Eskertiw:</b> " : "") + "juwap berilmegen arzalar — " + rows.length});
  rows.slice(0, 10).forEach(function (r) { tg_("sendMessage", {chat_id: chat, parse_mode: "HTML", text: absMsg_(r), reply_markup: absKb_(r), disable_web_page_preview: true}); });
  return rows.length;
}
function absSortCls_(a) { return a.sort(function (x, y) { return parseInt(x) - parseInt(y) || x.localeCompare(y); }); }
function absCut_(t) { return t.length > 4000 ? t.slice(0, 3990) + "\n…" : t; }

/* ============================ teacher marks an absence: /absent ============================ */
function absRoster_() {
  var c = CacheService.getScriptCache(), v = c.get("roster");
  if (v) return JSON.parse(v);
  var r = {};
  try { r = JSON.parse(UrlFetchApp.fetch(ABS_ROSTER_URL, {muteHttpExceptions: true}).getContentText()); } catch (x) {}
  try { c.put("roster", JSON.stringify(r), 21600); } catch (x) {}
  return r;
}
function absStudentKb_(prefix, cls, extra) {
  var names = absRoster_()[cls] || [], rows = [];
  for (var i = 0; i < names.length; i += 2) rows.push(names.slice(i, i + 2).map(function (n, j) { return {text: n, callback_data: prefix + (i + j)}; }));
  if (extra) rows.push(extra);
  return {inline_keyboard: rows};
}
function absMarkStart_(chat, staff) {
  if (staff == "*") return tg_("sendMessage", {chat_id: chat, text: "Bul buyrıq klass basshıları ushın."});
  absLive_();
  if (staff.length > 1) return tg_("sendMessage", {chat_id: chat, text: "Qaysı klass?", reply_markup: {inline_keyboard: [staff.map(function (c) { return {text: c, callback_data: "m:c:" + c}; })]}});
  return absMarkPick_(chat, staff[0], null);
}
function absMarkPick_(chat, cls, mid) {
  CacheService.getScriptCache().put("mk_" + chat, JSON.stringify({cls: cls}), 3600);
  var kb = absStudentKb_("m:s:", cls, [{text: "✖ Biykar", callback_data: "m:x"}]);
  var p = {chat_id: chat, text: "🙋 " + cls + " — kim kelmedi?", reply_markup: kb};
  if (mid) { p.message_id = mid; return tg_("editMessageText", p); }
  return tg_("sendMessage", p);
}
function absMarkButton_(chat, q, p, mid) {
  var c = CacheService.getScriptCache(), st = JSON.parse(c.get("mk_" + chat) || "null"), staff = absChatClasses_(chat);
  if (!staff || staff == "*") return;
  if (p[1] == "x") { c.remove("mk_" + chat); return tg_("editMessageText", {chat_id: chat, message_id: mid, text: "✖ Biykar etildi."}); }
  if (p[1] == "c" && staff.indexOf(p[2]) >= 0) return absMarkPick_(chat, p[2], mid);
  if (!st || staff.indexOf(st.cls) < 0) return tg_("editMessageText", {chat_id: chat, message_id: mid, text: "⌛ Waqıt ótip ketti. /absent"});
  if (p[1] == "s") {
    st.student = (absRoster_()[st.cls] || [])[+p[2]];
    if (!st.student) return;
    c.put("mk_" + chat, JSON.stringify(st), 3600);
    return tg_("editMessageText", {chat_id: chat, message_id: mid, parse_mode: "HTML", text: "🙋 <b>" + absEsc_(st.student) + "</b> (" + st.cls + ")\nSebebi belgili me?",
      reply_markup: {inline_keyboard: [[{text: "🤒 Awırıw", callback_data: "m:t:sick"}, {text: "👪 Shańaraq", callback_data: "m:t:family"}],
        [{text: "❓ Sebepsiz / belgisiz", callback_data: "m:t:unknown"}], [{text: "⬅ Artqa", callback_data: "m:c:" + st.cls}]]}});
  }
  if (p[1] == "t" && st.student) {
    st.type = ({sick: 1, family: 1, unknown: 1})[p[2]] ? p[2] : "unknown";
    c.put("mk_" + chat, JSON.stringify(st), 3600);
    return tg_("editMessageText", {chat_id: chat, message_id: mid, parse_mode: "HTML", text: "🙋 <b>" + absEsc_(st.student) + "</b> · " + ABS_TYPE_TX[st.type] + "\nQansha kún?",
      reply_markup: {inline_keyboard: [[{text: "Búgin", callback_data: "m:d:1"}, {text: "Búgin + erteń", callback_data: "m:d:2"}, {text: "3 kún", callback_data: "m:d:3"}]]}});
  }
  if (p[1] == "d" && st.student && st.type) {
    c.remove("mk_" + chat);
    var r = absMark_(st, +p[2] || 1, absTgName_(q.from || {}));
    return tg_("editMessageText", {chat_id: chat, message_id: mid, parse_mode: "HTML", text: "✅ Belgilendi: <b>" + absEsc_(st.student) + "</b> (" + st.cls + ")\n" + ABS_TYPE_TX[st.type] + " · " +
      absDM_(r.from) + (r.to != r.from ? "–" + absDM_(r.to) : "") + " · <i>" + r.ref + "</i>\n\n/absent — jáne birewin belgilew"});
  }
}
function absMark_(st, n, who) {   // a row made by the class teacher: already decided
  var from = absToday_(), to = from, k = 1;
  while (k < n) { to = absAddDays_(to, 1); if (new Date(to + "T12:00:00").getDay() != 0) k++; }
  var lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    var sh = absReq_(), now = new Date(), ym = Utilities.formatDate(now, "Asia/Tashkent", "yyMM"), seq = 0;
    var refs = sh.getLastRow() > 1 ? sh.getRange(2, 1, sh.getLastRow() - 1, 1).getValues() : [];
    refs.forEach(function (r) { var m = String(r[0]).match(/^AB-(\d{4})-(\d{4})$/); if (m && m[1] == ym) seq = Math.max(seq, +m[2]); });
    var ref = "AB-" + ym + "-" + ("000" + (seq + 1)).slice(-4), days = absSchoolDays_(from, to);
    var known = st.type != "unknown";
    sh.appendRow([ref, now, st.cls, st.student, "—", "", "", st.type, absDate_(from), absDate_(to), days, "'", known ? "Klass basshısı belgiledi" : "Sebebi belgisiz (klass basshısı belgiledi)",
      "", known ? "Approved" : "Rejected", who + " (Telegram)", now, known ? "" : "Sebepsiz", randomCode_(8), "", "Teacher"]);
    sh.getRange(sh.getLastRow(), 9, 1, 2).setNumberFormat("dd.mm.yyyy");
    log_(who, "Absence marked by class teacher", ref, st.cls + " · " + st.student + " · " + st.type);
  } finally { lock.releaseLock(); }
  try { absFrequent_(st.cls, st.student); } catch (x) {}
  return {ref: ref, from: from, to: to};
}

/* ============================ frequent absences → administration ============================ */
function absFrequent_(cls, student) {
  var day = absToday_(), a = day.slice(0, 8) + "01", b = absAddDays_(absAddDays_(a, 32).slice(0, 8) + "01", -1), key = String(student).toLowerCase().replace(/\s+/g, " ").trim();
  var rows = absRows_().filter(function (r) { return r.cls == cls && String(r.student).toLowerCase().replace(/\s+/g, " ").trim() == key && absCounts_(r) && absOverlap_(r, a, b) > 0; });
  var n = 0, sd = absStudentDays_(rows, a, b); Object.keys(sd).forEach(function (k) { n = Math.max(n, Object.keys(sd[k]).length); });
  if (n < ABS_FREQ) return;
  var P = PropertiesService.getScriptProperties(), pk = "FA_" + day.slice(2, 4) + day.slice(5, 7) + "_" + Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.MD5, cls + "|" + key)).slice(0, 10);
  if (P.getProperty(pk)) return;
  P.setProperty(pk, "1");
  var text = "⚠️ <b>Kóp kelmew</b>\n<b>" + absEsc_(student) + "</b> (" + cls + ") — bul ayda <b>" + n + " sabaq kúni</b> kelmedi.\n\n" +
    rows.map(function (r) { return "• " + absDM_(r.from) + (r.to != r.from ? "–" + absDM_(r.to) : "") + " " + (ABS_TYPE_TX[r.type] || r.type) + (r.status == "New" ? " ⏳" : ""); }).join("\n") +
    "\n\n👤 " + absEsc_((absClasses_()[cls] || {}).teacher || "") + " (klass basshısı)";
  absAdminChats_().forEach(function (id) { tg_("sendMessage", {chat_id: id, parse_mode: "HTML", text: absCut_(text)}); });
  log_("telegram", "Frequent absence alert", cls, student + " · " + n + " days");
}

/* ============================ scheduled ============================ */
function absSchoolDay_() { return new Date(absToday_() + "T12:00:00").getDay() != 0; }
function absMorning() {   // 8:00 — teachers get their class, administration gets the school summary
  if (!PropertiesService.getScriptProperties().getProperty("TG_TOKEN") || !absSchoolDay_()) return;
  var day = absToday_(), m = absClasses_(), chats = {};
  Object.keys(m).forEach(function (c) {
    var id = m[c].tg || (m[c].user ? String(absTgOf_(m[c].user)) : "");
    if (id) (chats[id] = chats[id] || []).push(c);
  });
  Object.keys(chats).forEach(function (id) { try { absSendDay_(id, chats[id], day, false); } catch (x) {} });
  var seen = {}, rows = absRows_().filter(function (r) { var k = r.cls + "|" + String(r.student).toLowerCase().trim(); if (!absCounts_(r) || r.from > day || r.to < day || seen[k]) return false; seen[k] = 1; return true; }), by = {};
  rows.forEach(function (r) { by[r.cls] = (by[r.cls] || 0) + 1; });
  var pend = absRows_().filter(function (r) { return r.status == "New"; }).length, notLinked = Object.keys(m).filter(function (c) { return !m[c].tg && !(m[c].user && absTgOf_(m[c].user)); });
  var text = "🏫 <b>" + absDM_(day) + " — mektep boyınsha</b>\n\n👥 Búgin kelmeydi: <b>" + rows.length + "</b>\n" +
    (rows.length ? absSortCls_(Object.keys(by)).map(function (c) { return c + ": " + by[c]; }).join(" · ") + "\n" : "") +
    "⏳ Juwap berilmegen arzalar: <b>" + pend + "</b>" + (notLinked.length ? "\n🔗 Telegram jalǵanbaǵan klasslar: " + notLinked.length : "") + "\n\n/today — tolıq dizim";
  absAdminChats_().forEach(function (id) { try { tg_("sendMessage", {chat_id: id, parse_mode: "HTML", text: text}); } catch (x) {} });
}
function absNoon() {   // 12:00 — remind teachers of requests waiting more than an hour (each request once)
  if (!PropertiesService.getScriptProperties().getProperty("TG_TOKEN") || !absSchoolDay_()) return;
  var P = PropertiesService.getScriptProperties(), done = (P.getProperty("REMINDED") || "").split(",");
  var cut = Utilities.formatDate(new Date(Date.now() - 3600e3), "Asia/Tashkent", "yyyy-MM-dd HH:mm");
  var rows = absRows_().filter(function (r) { return r.status == "New" && String(r.submitted) <= cut && done.indexOf(r.ref) < 0; }), per = {};
  rows.forEach(function (r) { absClassChats_(r.cls).forEach(function (id) { (per[id] = per[id] || []).push(r); }); done.push(r.ref); });
  Object.keys(per).forEach(function (id) {
    try {
      tg_("sendMessage", {chat_id: id, parse_mode: "HTML", text: "🔔 <b>Eskertiw:</b> ata-analar juwap kútip tur — " + per[id].length + " arza"});
      per[id].slice(0, 10).forEach(function (r) { tg_("sendMessage", {chat_id: id, parse_mode: "HTML", text: absMsg_(r), reply_markup: absKb_(r), disable_web_page_preview: true}); });
    } catch (x) {}
  });
  P.setProperty("REMINDED", done.filter(String).slice(-300).join(","));
}
function absWeekly() {   // Saturday 14:00 — weekly report to the administration
  if (!PropertiesService.getScriptProperties().getProperty("TG_TOKEN")) return;
  var w = absWeekRange_(), all = absRows_(), rows = all.filter(function (r) { return absOverlap_(r, w[0], w[1]) > 0; });
  var counted = rows.filter(absCounts_), days = 0, byCls = {}, byStu = {}, byType = {};
  var sd = absStudentDays_(counted, w[0], w[1]);
  Object.keys(sd).forEach(function (k) { var d = Object.keys(sd[k]).length; byStu[k] = d; days += d; var c = k.split("|")[0]; byCls[c] = (byCls[c] || 0) + d; });
  counted.forEach(function (r) { byType[r.type] = (byType[r.type] || 0) + absOverlap_(r, w[0], w[1]); });
  var top = Object.keys(byStu).filter(function (k) { return byStu[k] >= 3; }).sort(function (a, b) { return byStu[b] - byStu[a]; });
  var subm = all.filter(function (r) { var s = String(r.submitted).slice(0, 10); return s >= w[0] && s <= w[1]; });
  var viaTg = subm.filter(function (r) { return r.source == "Telegram"; }).length, byTeacher = subm.filter(function (r) { return r.source == "Teacher"; }).length;
  var text = "📊 <b>Hápte esabatı · " + absDM_(w[0]) + "–" + absDM_(w[1]) + "</b>\n\n" +
    "📝 Arzalar: <b>" + subm.length + "</b> (sayt: " + (subm.length - viaTg - byTeacher) + ", Telegram: " + viaTg + ", klass basshısı belgilegen: " + byTeacher + ")\n" +
    "📅 Kelmegen sabaq kúnleri: <b>" + days + "</b>\n" +
    "✅ Qabıl etilgen: " + rows.filter(function (r) { return r.status == "Approved"; }).length + " · ❌ Qabıl etilmegen: " + rows.filter(function (r) { return r.status == "Rejected" && r.type != "unknown"; }).length +
    " · ❓ Sebepsiz: " + rows.filter(function (r) { return r.type == "unknown"; }).length + " · ⏳ Juwapsız: " + all.filter(function (r) { return r.status == "New"; }).length + "\n\n" +
    "<b>Túrleri boyınsha (kún)</b>\n" + Object.keys(byType).map(function (t) { return (ABS_TYPE_TX[t] || t) + ": " + byType[t]; }).join("\n") + "\n\n" +
    "<b>Klasslar boyınsha (kún)</b>\n" + (Object.keys(byCls).length ? absSortCls_(Object.keys(byCls)).map(function (c) { return c + ": " + byCls[c]; }).join(" · ") : "—") + "\n\n" +
    "<b>3+ kún kelmegenler</b>\n" + (top.length ? top.map(function (k) { var p = k.split("|"); return "• " + absEsc_(p[1]) + " (" + p[0] + ") — " + byStu[k] + " kún"; }).join("\n") : "—") +
    "\n\nTolıq: kegeyliqm.uz/absence-desk/";
  absAdminChats_().forEach(function (id) { try { tg_("sendMessage", {chat_id: id, parse_mode: "HTML", text: absCut_(text)}); } catch (x) {} });
  var P = PropertiesService.getScriptProperties(), keep = "FA_" + absToday_().slice(2, 4) + absToday_().slice(5, 7);   // forget last months' alert marks
  P.getKeys().forEach(function (k) { if (k.indexOf("FA_") == 0 && k.indexOf(keep) != 0) P.deleteProperty(k); });
}

/* ============================ triggers & bot menu ============================ */
function absTriggersOn_() { return ScriptApp.getProjectTriggers().some(function (t) { return t.getHandlerFunction() == "absPoll"; }); }
function absEnsureTriggers_() {
  var have = {}; ScriptApp.getProjectTriggers().forEach(function (t) { have[t.getHandlerFunction()] = 1; });
  if (!have.absPoll) ScriptApp.newTrigger("absPoll").timeBased().everyMinutes(1).create();
  if (!have.absMorning) ScriptApp.newTrigger("absMorning").timeBased().atHour(8).nearMinute(0).everyDays(1).inTimezone("Asia/Tashkent").create();
  if (!have.absNoon) ScriptApp.newTrigger("absNoon").timeBased().atHour(12).nearMinute(0).everyDays(1).inTimezone("Asia/Tashkent").create();
  if (!have.absWeekly) ScriptApp.newTrigger("absWeekly").timeBased().onWeekDay(ScriptApp.WeekDay.SATURDAY).atHour(14).inTimezone("Asia/Tashkent").create();
}
function turnOnTelegramButtons() { absEnsureTriggers_(); absSetCommands_(); }
function absSetCommands_(chat, kind) {   // the "Menu" button in Telegram
  if (!chat) {
    tg_("setMyCommands", {commands: [{command: "report", description: "📝 Arza jiberiw / Ariza yuborish / Заявка"}, {command: "my", description: "📋 Meniń arzalarım"},
      {command: "lang", description: "🌐 Til / Язык"}, {command: "help", description: "ℹ️ Járdem"}]});
    tg_("setMyDescription", {description: "Kegeyli rayonı qánigelestirilgen mektebi.\n\nAta-analar: balańız sabaqqa kele almasa, usı jerden klass basshısına xabar beriń.\nKlass basshıları: arzalar usı jerge túymeler menen keledi."});
    tg_("setMyShortDescription", {short_description: "Kegeyli QM — kelmew arzaları / absence requests"});
    var m = absClasses_(); Object.keys(m).forEach(function (c) { if (m[c].tg) absSetCommands_(m[c].tg, "teacher"); });
    absAdminChats_().forEach(function (id) { absSetCommands_(id, "admin"); });
    return;
  }
  var cmds = kind == "admin" ?
    [{command: "today", description: "📋 Búgin kelmeytuǵınlar"}, {command: "week", description: "🗓 Usı hápte"}, {command: "pending", description: "⏳ Juwapsız arzalar"}, {command: "comments", description: "💬 Sayt pikirleri: qosıw / óshiriw"}, {command: "help", description: "ℹ️ Járdem"}] :
    [{command: "absent", description: "🙋 Arzasız kelmegendi belgilew"}, {command: "pending", description: "⏳ Juwapsız arzalar"}, {command: "today", description: "📋 Búgin"},
     {command: "week", description: "🗓 Usı hápte"}, {command: "help", description: "ℹ️ Járdem"}];
  tg_("setMyCommands", {commands: cmds, scope: {type: "chat", chat_id: chat}});
}

/* ============================ administration invites (staff page) ============================ */
function absWatchInvite_(req) {
  var bot = PropertiesService.getScriptProperties().getProperty("TG_BOT");
  if (!bot) throw new Error("no_bot");
  var P = PropertiesService.getScriptProperties(), code = "W" + randomCode_(11);
  P.setProperty("INV_" + code, JSON.stringify({cls: "*", t: Date.now(), by: req.who}));
  absEnsureTriggers_();
  log_(req.who, "Telegram invite made (administration)", "", "");
  return {ok: true, url: "https://t.me/" + bot + "?start=" + code, bot: bot};
}
function absWatchRemove_(req) {
  var w = absWatchers_(), id = String(req.id || "");
  if (w[id]) {
    try { tg_("sendMessage", {chat_id: id, text: "ℹ️ Basshılıq xabarları bul chatqa endi kelmeydi."}); tg_("deleteMyCommands", {scope: {type: "chat", chat_id: id}}); } catch (x) {}
    delete w[id]; PropertiesService.getScriptProperties().setProperty("WATCHERS", JSON.stringify(w));
    log_(req.who, "Telegram unlinked (administration)", "", "");
  }
  return {ok: true};
}

/* ============================ parents in the bot ============================ */
function absConv_(chat) { var v = CacheService.getScriptCache().get("cv_" + chat); return v ? JSON.parse(v) : null; }
function absConvSave_(chat, cv) { CacheService.getScriptCache().put("cv_" + chat, JSON.stringify(cv), 21600); absLive_(); }
function absConvEnd_(chat) { CacheService.getScriptCache().remove("cv_" + chat); }
function absParentsSheet_() { return absBook_().getSheetByName("Parents"); }
function absParentByChat_(chat) {
  var sh = absParentsSheet_(), n = sh.getLastRow() - 1;
  if (n < 1) return null;
  var v = sh.getRange(2, 1, n, 6).getValues();
  for (var i = v.length - 1; i >= 0; i--) if (String(v[i][1]) == String(chat)) return {phone: String(v[i][0]), name: v[i][2], rel: v[i][3], lang: v[i][4] || "kaa", row: i + 2};
  return null;
}
function absSaveParent_(phone, chat, name, rel, lang) {
  var sh = absParentsSheet_(), ex = absParentByChat_(chat), row = [["'" + phone, String(chat), clean_(name, 80), clean_(rel, 20), lang || "kaa", new Date()]];
  if (ex) sh.getRange(ex.row, 1, 1, 6).setValues(row); else sh.appendRow(row[0]);
}
function absPLang_(chat) { var cv = absConv_(chat); if (cv && cv.lang) return cv.lang; var p = absParentByChat_(chat); return p ? p.lang : "kaa"; }
function absAskLang_(chat, then) {
  return tg_("sendMessage", {chat_id: chat, text: (then == "hello" ? PT.hello[0] + "\n\n" : "") + "🌐 Tildi tańlań · Tilni tanlang · Выберите язык",
    reply_markup: {inline_keyboard: [[{text: "Qaraqalpaqsha", callback_data: "p:l:kaa"}, {text: "O‘zbekcha", callback_data: "p:l:uz"}, {text: "Русский", callback_data: "p:l:ru"}]]}});
}
function absParentMenu_(chat, lang) {
  return tg_("sendMessage", {chat_id: chat, text: pt_("hello", lang), reply_markup: {inline_keyboard: [[{text: pt_("report", lang), callback_data: "p:go"}], [{text: pt_("my", lang), callback_data: "p:my"}, {text: pt_("lang", lang), callback_data: "p:lg"}]]}});
}
function absParentMine_(chat) {
  var lang = absPLang_(chat), rows = absRows_().filter(function (r) { return r.pchat == String(chat); }).slice(-8).reverse();
  if (!rows.length) return tg_("sendMessage", {chat_id: chat, text: pt_("none", lang), reply_markup: {inline_keyboard: [[{text: pt_("report", lang), callback_data: "p:go"}]]}});
  return tg_("sendMessage", {chat_id: chat, parse_mode: "HTML", text: "📋 " + rows.map(function (r) {
    return "<b>" + absEsc_(r.student) + "</b> · " + absDM_(r.from) + (r.to != r.from ? "–" + absDM_(r.to) : "") + "\n" + pt_("st_" + r.status, lang) + (r.comment ? " — " + absEsc_(r.comment) : "") + " · <i>" + r.ref + "</i>";
  }).join("\n\n")});
}
function absParentStart_(chat, from) {
  var pl = absParentByChat_(chat), cv = {step: "cls", lang: pl ? pl.lang : (absConv_(chat) || {}).lang || "kaa", f: {}};
  if (pl) { cv.f.parent = pl.name; cv.f.relation = pl.rel; cv.f.phone = pl.phone; }
  absConvSave_(chat, cv);
  var last = absRows_().filter(function (r) { return r.pchat == String(chat); }).pop(), kb = absClassKb_();
  if (last) kb.inline_keyboard.unshift([{text: pt_("same", cv.lang, {s: last.student, c: last.cls}), callback_data: "p:q"}]);
  return tg_("sendMessage", {chat_id: chat, text: pt_("cls", cv.lang), reply_markup: kb});
}
function absClassKb_() {
  var cls = absSortCls_(Object.keys(absRoster_())), rows = [];
  for (var i = 0; i < cls.length; i += 4) rows.push(cls.slice(i, i + 4).map(function (c) { return {text: c, callback_data: "p:c:" + c}; }));
  return {inline_keyboard: rows};
}
function absParentButton_(chat, q, p, mid) {
  var cv = absConv_(chat), lang = cv ? cv.lang : absPLang_(chat), ed = function (text, kb) { var o = {chat_id: chat, message_id: mid, text: text, parse_mode: "HTML"}; if (kb) o.reply_markup = kb; return tg_("editMessageText", o); };
  if (p[1] == "l") {
    var pl = absParentByChat_(chat); if (pl) absParentsSheet_().getRange(pl.row, 5).setValue(p[2]);
    if (cv) { cv.lang = p[2]; absConvSave_(chat, cv); } else absConvSave_(chat, {lang: p[2], f: {}});
    tg_("deleteMessage", {chat_id: chat, message_id: mid});
    return absParentMenu_(chat, p[2]);
  }
  if (p[1] == "go") return absParentStart_(chat, q.from);
  if (p[1] == "my") return absParentMine_(chat);
  if (p[1] == "lg") return absAskLang_(chat, null);
  if (!cv || !cv.f) return ed("⌛ /report");
  var f = cv.f;
  if (p[1] == "q") {
    var last = absRows_().filter(function (r) { return r.pchat == String(chat); }).pop();
    if (last) { f.cls = last.cls; f.student = last.student; return absAskType_(chat, cv, mid); }
  }
  if (p[1] == "c") {
    f.cls = p[2]; cv.step = "student"; absConvSave_(chat, cv);
    return ed("<b>" + f.cls + "</b>\n" + pt_("student", lang), absStudentKb_("p:s:", f.cls, [{text: pt_("notlisted", lang), callback_data: "p:s:x"}]));
  }
  if (p[1] == "s") {
    if (p[2] == "x") { cv.step = "studentname"; absConvSave_(chat, cv); return ed("<b>" + f.cls + "</b>\n" + pt_("typename", lang)); }
    f.student = (absRoster_()[f.cls] || [])[+p[2]];
    if (!f.student) return;
    return absAskType_(chat, cv, mid);
  }
  if (p[1] == "t") {
    f.type = p[2]; cv.step = "when"; absConvSave_(chat, cv);
    var d0 = absToday_(), kb = f.type == "past" ? [[{text: pt_("d_yes", lang), callback_data: "p:d:y"}, {text: pt_("d_today", lang), callback_data: "p:d:0"}]] :
      f.type == "late" || f.type == "early" ? [[{text: pt_("d_today", lang), callback_data: "p:d:0"}, {text: pt_("d_tom", lang), callback_data: "p:d:1"}]] :
      [[{text: pt_("d_today", lang), callback_data: "p:d:0"}, {text: pt_("d_tom", lang), callback_data: "p:d:1"}], [{text: pt_("d_2", lang), callback_data: "p:d:2"}, {text: pt_("d_3", lang), callback_data: "p:d:3"}]];
    kb.push([{text: pt_("d_other", lang), callback_data: "p:d:x"}]);
    return ed(absSummary_(cv) + "\n\n" + pt_("when", lang), {inline_keyboard: kb});
  }
  if (p[1] == "d") {
    if (p[2] == "x") { cv.step = "date"; absConvSave_(chat, cv); return ed(absSummary_(cv) + "\n\n" + pt_("typedate", lang)); }
    var t = absToday_(), nx = function (d) { d = absAddDays_(d, 1); return new Date(d + "T12:00:00").getDay() == 0 ? absAddDays_(d, 1) : d; };
    if (p[2] == "y") { f.from = f.to = absAddDays_(t, -1); }
    else if (p[2] == "0") { f.from = f.to = t; }
    else if (p[2] == "1") { f.from = f.to = nx(t); }
    else if (p[2] == "2") { f.from = t; f.to = nx(t); }
    else { f.from = t; f.to = nx(nx(t)); }
    return absAfterDates_(chat, cv, mid);
  }
  if (p[1] == "h") { f.time = p[2] == "x" ? "" : p[2].slice(0, 2) + ":" + p[2].slice(2); if (p[2] == "x") { cv.step = "time"; absConvSave_(chat, cv); return ed(absSummary_(cv) + "\n\n" + pt_("typetime", lang)); } return absAskReason_(chat, cv, mid); }
  if (p[1] == "n") return absAskWho_(chat, cv, null);   // skip optional note
  if (p[1] == "r") { f.relation = pt_("r_" + p[2], "kaa"); if (p[2] == "x") f.relation = ""; return absAskPhone_(chat, cv); }
  if (p[1] == "send") return absParentSend_(chat, cv, mid);
  if (p[1] == "re") { absConvEnd_(chat); tg_("deleteMessage", {chat_id: chat, message_id: mid}); return absParentStart_(chat, q.from); }
  if (p[1] == "no") { absConvEnd_(chat); return ed(pt_("cancelled", lang)); }
}
function absAskType_(chat, cv, mid) {
  var lang = cv.lang; cv.step = "type"; absConvSave_(chat, cv);
  var kb = {inline_keyboard: [[{text: pt_("t_sick", lang), callback_data: "p:t:sick"}, {text: pt_("t_family", lang), callback_data: "p:t:family"}],
    [{text: pt_("t_late", lang), callback_data: "p:t:late"}, {text: pt_("t_early", lang), callback_data: "p:t:early"}], [{text: pt_("t_past", lang), callback_data: "p:t:past"}]]};
  var o = {chat_id: chat, parse_mode: "HTML", text: absSummary_(cv) + "\n\n" + pt_("type", lang), reply_markup: kb};
  if (mid) { o.message_id = mid; return tg_("editMessageText", o); }
  return tg_("sendMessage", o);
}
function absSummary_(cv) {
  var f = cv.f, l = cv.lang, out = [];
  if (f.student) out.push("👤 <b>" + absEsc_(f.student) + "</b> · " + absEsc_(f.cls));
  if (f.type) out.push(pt_("t_" + f.type, l));
  if (f.from) out.push("📅 " + absDM_(f.from) + (f.to != f.from ? "–" + absDM_(f.to) + " (" + absSchoolDays_(f.from, f.to) + ")" : "") + (f.time ? " · " + f.time : ""));
  if (f.reason) out.push("💬 " + absEsc_(f.reason));
  if (f.photo) out.push("📎 ✓");
  return out.join("\n");
}
function absAfterDates_(chat, cv, mid) {
  var f = cv.f, lang = cv.lang;
  if (f.type == "late" || f.type == "early") {
    cv.step = "time"; absConvSave_(chat, cv);
    var hs = f.type == "late" ? ["0900", "1000", "1100", "1200"] : ["1100", "1200", "1300", "1400"];
    var o = {chat_id: chat, parse_mode: "HTML", text: absSummary_(cv) + "\n\n" + pt_("time_" + f.type, lang),
      reply_markup: {inline_keyboard: [hs.map(function (h) { return {text: h.slice(0, 2) + ":" + h.slice(2), callback_data: "p:h:" + h}; }), [{text: "✍️ …", callback_data: "p:h:x"}]]}};
    if (mid) { o.message_id = mid; return tg_("editMessageText", o); }
    return tg_("sendMessage", o);
  }
  return absAskReason_(chat, cv, mid);
}
function absAskReason_(chat, cv, mid) {
  cv.step = "reason"; absConvSave_(chat, cv);
  var o = {chat_id: chat, parse_mode: "HTML", text: absSummary_(cv) + "\n\n" + pt_("reason", cv.lang)};
  if (mid) { o.message_id = mid; return tg_("editMessageText", o); }
  return tg_("sendMessage", o);
}
function absAskNoteOrWho_(chat, cv) {
  var f = cv.f;
  if (f.type == "sick" && !f.photo) {
    var need = absSchoolDays_(f.from, f.to) >= 3;
    cv.step = "note"; cv.need = need; absConvSave_(chat, cv);
    return tg_("sendMessage", {chat_id: chat, text: pt_(need ? "note_need" : "note_opt", cv.lang), reply_markup: need ? undefined : {inline_keyboard: [[{text: pt_("skip", cv.lang), callback_data: "p:n"}]]}});
  }
  return absAskWho_(chat, cv, null);
}
function absAskWho_(chat, cv) {
  var f = cv.f, lang = cv.lang;
  if (!f.parent) { cv.step = "name"; absConvSave_(chat, cv); return tg_("sendMessage", {chat_id: chat, text: pt_("name", lang)}); }
  if (f.relation == null) { cv.step = "rel"; absConvSave_(chat, cv); return tg_("sendMessage", {chat_id: chat, text: pt_("rel", lang), reply_markup: {inline_keyboard: [[{text: pt_("r_ana", lang), callback_data: "p:r:ana"}, {text: pt_("r_ake", lang), callback_data: "p:r:ake"}, {text: pt_("r_x", lang), callback_data: "p:r:x"}]]}}); }
  if (!f.phone) return absAskPhone_(chat, cv);
  return absConfirm_(chat, cv);
}
function absAskPhone_(chat, cv) {
  if (cv.f.phone) return absConfirm_(chat, cv);
  cv.step = "phone"; absConvSave_(chat, cv);
  return tg_("sendMessage", {chat_id: chat, text: pt_("phone", cv.lang), reply_markup: {keyboard: [[{text: pt_("phone_btn", cv.lang), request_contact: true}]], resize_keyboard: true, one_time_keyboard: true}});
}
function absConfirm_(chat, cv) {
  var f = cv.f, lang = cv.lang; cv.step = "confirm"; absConvSave_(chat, cv);
  tg_("sendMessage", {chat_id: chat, text: "✓", reply_markup: {remove_keyboard: true}});
  return tg_("sendMessage", {chat_id: chat, parse_mode: "HTML", text: pt_("check", lang) + "\n\n" + absSummary_(cv) + "\n🙋 " + absEsc_(f.parent) + (f.relation ? " (" + absEsc_(f.relation) + ")" : "") + " · " + absEsc_(f.phone),
    reply_markup: {inline_keyboard: [[{text: pt_("send", lang), callback_data: "p:send"}], [{text: pt_("again", lang), callback_data: "p:re"}, {text: pt_("cancel", lang), callback_data: "p:no"}]]}});
}
function absParentInput_(chat, m, cv) {
  var t = clean_(m.text, 400), f = cv.f, lang = cv.lang;
  if (cv.step == "studentname") { if (t.length < 3) return tg_("sendMessage", {chat_id: chat, text: pt_("short", lang)}); f.student = clean_(t, 80); return absAskType_(chat, cv, null); }
  if (cv.step == "date") {
    var d = absParseDates_(t);
    if (!d) return tg_("sendMessage", {chat_id: chat, text: pt_("baddate", lang)});
    f.from = d[0]; f.to = d[1]; return absAfterDates_(chat, cv, null);
  }
  if (cv.step == "time") { var h = t.match(/^(\d{1,2})[:.\s]?(\d{2})$/); if (!h || +h[1] > 23 || +h[2] > 59) return tg_("sendMessage", {chat_id: chat, text: pt_("typetime", lang)}); f.time = ("0" + h[1]).slice(-2) + ":" + h[2]; return absAskReason_(chat, cv, null); }
  if (cv.step == "reason") { if (t.length < 3) return tg_("sendMessage", {chat_id: chat, text: pt_("short", lang)}); f.reason = t; return absAskNoteOrWho_(chat, cv); }
  if (cv.step == "note") {
    if (!m.photo || !m.photo.length) return tg_("sendMessage", {chat_id: chat, text: pt_("photo_only", lang)});
    var ph = m.photo[m.photo.length - 1], gf = tg_("getFile", {file_id: ph.file_id});
    if (!gf || !gf.ok) return tg_("sendMessage", {chat_id: chat, text: pt_("err", lang, {e: "photo"})});
    var blob = UrlFetchApp.fetch("https://api.telegram.org/file/bot" + PropertiesService.getScriptProperties().getProperty("TG_TOKEN") + "/" + gf.result.file_path).getBlob();
    CacheService.getScriptCache().put("ph_" + chat, "data:image/jpeg;base64," + Utilities.base64Encode(blob.getBytes()), 21600);
    f.photo = true; return absAskWho_(chat, cv);
  }
  if (cv.step == "name") { if (t.length < 3) return tg_("sendMessage", {chat_id: chat, text: pt_("short", lang)}); f.parent = clean_(t, 80); return absAskWho_(chat, cv); }
  if (cv.step == "phone") {
    var num = m.contact ? String(m.contact.phone_number) : t, dg = num.replace(/\D/g, "");
    if (dg.length == 9) dg = "998" + dg;
    if (dg.length < 11 || dg.length > 13) return tg_("sendMessage", {chat_id: chat, text: pt_("badphone", lang)});
    f.phone = "+" + dg; return absConfirm_(chat, cv);
  }
  if (cv.step == "confirm" || cv.step == "rel") return;   // waiting for a button
  if (cv.step) return absParentMenu_(chat, lang);
}
function absParseDates_(t) {
  var y = +absToday_().slice(0, 4), parts = t.replace(/\s/g, "").split(/[-–—]/), out = [];
  for (var i = 0; i < parts.length && i < 2; i++) {
    var m = parts[i].match(/^(\d{1,2})[./](\d{1,2})(?:[./](\d{2,4}))?$/);
    if (!m) return null;
    var yy = m[3] ? (m[3].length == 2 ? 2000 + +m[3] : +m[3]) : y, d = new Date(yy, +m[2] - 1, +m[1], 12);
    if (d.getMonth() != +m[2] - 1) return null;
    if (!m[3] && absToday_().slice(5, 7) == "12" && +m[2] == 1) d.setFullYear(y + 1);
    out.push(Utilities.formatDate(d, "Asia/Tashkent", "yyyy-MM-dd"));
  }
  if (!out.length) return null;
  if (out.length == 1) out.push(out[0]);
  if (out[1] < out[0] || absSchoolDays_(out[0], out[1]) > 30 || absSchoolDays_(out[0], out[1]) < 1) return null;
  if (out[0] < absAddDays_(absToday_(), -30) || out[0] > absAddDays_(absToday_(), 60)) return null;
  return out;
}
function absParentSend_(chat, cv, mid) {
  var f = cv.f, lang = cv.lang, c = CacheService.getScriptCache();
  var form = {cls: f.cls, student: f.student, type: f.type, from: f.from, to: f.to, time: f.time || "", reason: f.reason, parent: f.parent, relation: f.relation || "", phone: f.phone,
    photo: f.photo ? c.get("ph_" + chat) : ""};
  var r;
  try { r = absReport_({form: form}, {pchat: chat, source: "Telegram"}); } catch (x) { r = {ok: false, error: String(x.message || x)}; }
  if (!r.ok) return tg_("sendMessage", {chat_id: chat, text: r.error == "limit" ? pt_("limit", lang) : r.error == "note" ? pt_("note_need", lang) : pt_("err", lang, {e: r.error})});
  absConvEnd_(chat); c.remove("ph_" + chat);
  absSaveParent_(f.phone, chat, f.parent, f.relation, lang);
  tg_("editMessageReplyMarkup", {chat_id: chat, message_id: mid, reply_markup: {inline_keyboard: []}});
  return tg_("sendMessage", {chat_id: chat, parse_mode: "HTML", text: pt_("sent", lang, {r: "<b>" + r.ref + "</b>"}), reply_markup: {inline_keyboard: [[{text: pt_("my", lang), callback_data: "p:my"}, {text: pt_("report", lang), callback_data: "p:go"}]]}});
}


/* ============================ comments on kegeyliqm.uz news posts ============================ */
// Every minute (inside absPoll) new comments are sent to the administration chats.
// A chat can switch this off/on with /comments. Hide or delete comments in the portal: Admin → Comments.
var CM_SB = "https://giktgjvhfsijthmogjna.supabase.co", CM_KEY = "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp";
function cmFetch_(after, limit) {
  var r = UrlFetchApp.fetch(CM_SB + "/rest/v1/rpc/news_comments_after", {method: "post", contentType: "application/json",
    headers: {apikey: CM_KEY, Authorization: "Bearer " + CM_KEY}, payload: JSON.stringify({p_after: after, p_limit: limit}), muteHttpExceptions: true});
  if (r.getResponseCode() != 200) throw new Error("comments " + r.getResponseCode());
  return JSON.parse(r.getContentText()) || [];
}
function cmOff_() { try { return JSON.parse(PropertiesService.getScriptProperties().getProperty("CM_OFF") || "{}"); } catch (x) { return {}; } }
function absComments_() {
  var P = PropertiesService.getScriptProperties(), last = P.getProperty("CM_LAST");
  if (last == null) {   // first run: start from now, do not send old comments
    var all = cmFetch_(0, 500), mx = 0; all.forEach(function (c) { mx = Math.max(mx, +c.id); });
    if (all.length == 500) { var more; do { more = cmFetch_(mx, 500); more.forEach(function (c) { mx = Math.max(mx, +c.id); }); } while (more.length == 500); }
    P.setProperty("CM_LAST", String(mx)); return;
  }
  var list = cmFetch_(+last, 20); if (!list.length) return;
  var off = cmOff_(), chats = absAdminChats_().filter(function (id) { return !off[id]; });
  list.forEach(function (c) {
    P.setProperty("CM_LAST", String(c.id));   // saved first: a comment is never sent twice
    var url = "https://kegeyliqm.uz/" + ({kaa: "", en: "en/", uz: "uz/", ru: "ru/"}[c.lang] || "") + "news/" + c.post + "/#comments";
    var title = String(c.post).slice(11).replace(/-/g, " ");
    var text = "💬 <b>Saytta jańa pikir</b> · " + absEsc_(String(c.lang).toUpperCase()) + "\n\n<b>" + absEsc_(c.name) + "</b>:\n" + absEsc_(c.body) +
      "\n\n📰 <a href=\"" + url + "\">" + absEsc_(title) + "</a>";
    chats.forEach(function (id) {
      tg_("sendMessage", {chat_id: id, parse_mode: "HTML", disable_web_page_preview: true, text: absCut_(text),
        reply_markup: {inline_keyboard: [[{text: "📰 Jańalıqtı ashıw", url: url}, {text: "🙈 Jasırıw / óshiriw", url: "https://kegeyliqm.uz/portal/admin.html#comments"}]]}});
    });
  });
}
function absCommentsToggle_(chat) {
  var P = PropertiesService.getScriptProperties(), off = cmOff_(); chat = String(chat);
  if (off[chat]) delete off[chat]; else off[chat] = 1;
  P.setProperty("CM_OFF", JSON.stringify(off));
  return tg_("sendMessage", {chat_id: chat, text: off[chat]
    ? "🔕 Saytqa jazılǵan pikirler endi bul jerge kelmeydi. Qaytadan qosıw: /comments"
    : "🔔 Saytqa jazılǵan jańa pikirler usı jerge keledi. Óshiriw: /comments"});
}
