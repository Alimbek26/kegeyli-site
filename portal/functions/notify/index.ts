// Supabase Edge Function "notify": sends portal notifications (sql/20) to Telegram and links Telegram chats.
// Deployed with verify_jwt = false because Telegram calls it too; every request is checked below.
// Callers:
//   · The teachers' check-in bot (Google Apps Script) owns the bot's webhook. It forwards only "/start <code>"
//     link messages here, with header X-Portal-Forward-Key = public.cron_secrets 'tg_forward'.
//   · Telegram directly (header X-Telegram-Bot-Api-Secret-Token = TG_WEBHOOK_SECRET), kept for compatibility.
//   · The portal (Authorization: Bearer <user token>), POST JSON:
//       {action:"flush"}  → send notifications not yet sent (anyone signed in may ask; it is idempotent)
//       {action:"bot"}    → {username} of the bot, for the "Connect Telegram" link
//       {action:"setup"}  → disabled: the check-in bot owns the webhook (two webhooks on one bot are impossible)
//   · The database timer (sql/34, every 10 minutes 07:00–22:00), header X-Notify-Cron = the key in
//     public.cron_secrets: {action:"flush"} only.
// Secrets needed: TELEGRAM_BOT_TOKEN (from @BotFather), TG_WEBHOOK_SECRET (any long random text).
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

const env = (k: string, d?: string) => Deno.env.get(k) ?? d ?? "";
const TOKEN = env("TELEGRAM_BOT_TOKEN");
const HOOK_SECRET = env("TG_WEBHOOK_SECRET");
const SITE = "https://kegeyliqm.uz/portal/";

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json" } });

function serverKey(): string {
  try {
    const keys = JSON.parse(env("SUPABASE_SECRET_KEYS", "{}"));
    const v = keys.default ?? Object.values(keys)[0];
    if (typeof v === "string" && v) return v;
  } catch { /* ignore */ }
  return env("SUPABASE_SERVICE_ROLE_KEY");
}
const admin = createClient(env("SUPABASE_URL"), serverKey(), { auth: { persistSession: false, autoRefreshToken: false } });

async function tg(method: string, payload: unknown) {
  const r = await fetch(`https://api.telegram.org/bot${TOKEN}/${method}`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload),
  });
  return r.json().catch(() => ({ ok: false }));
}
// compare two keys without leaking, through timing, how many characters matched
function same(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}
const escHtml = (s: string) => s.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]!));

// Message headings (Karakalpak first, Uzbek below, so everyone understands)
const HEAD: Record<string, string> = {
  task_new: "📌 Jańa tapsırma · Yangi topshiriq",
  task_due: "🗓 Múddet ózgerdi · Muddat o‘zgardi",
  task_cancelled: "✖️ Tapsırma biykar etildi · Topshiriq bekor qilindi",
  task_accepted: "👍 Tapsırma qabıl etildi · Topshiriq qabul qilindi",
  task_declined: "⚠️ Tapsırmadan bas tartıldı · Topshiriqdan voz kechildi",
  report_submitted: "📄 Jańa esabat · Yangi hisobot",
  report_approved: "✅ Esabatıńız qabıl etildi · Hisobotingiz qabul qilindi",
  report_returned: "↩️ Esabat qaytarıldı · Hisobot qaytarildi",
  port_new: "🗂 Portfolio: tekseriletuǵın jańa jazıw · tekshiriladigan yangi yozuv",
  port_confirmed: "✅ Portfolio: jazıwıńız tastıyıqlandı · yozuvingiz tasdiqlandi",
  port_returned: "↩️ Portfolio: jazıwdı dúzetiw kerek · yozuvni tuzatish kerak",
  uni_deadline: "⏰ Universitet múddeti · Universitet muddati",
  uni_letter_new: "✉️ Usınıs xatı soralmaqta · Tavsiyanoma so‘ralmoqda",
  uni_letter_accepted: "✉️ Usınıs xatı qabıl etildi · Tavsiyanoma qabul qilindi",
  uni_letter_declined: "✉️ Usınıs xatınan bas tartıldı · Tavsiyanomadan voz kechildi",
  uni_letter_written: "✉️ Usınıs xatı jazıldı · Tavsiyanoma yozildi",
  uni_letter_sent: "✉️ Usınıs xatı jiberildi · Tavsiyanoma yuborildi",
  uni_letter_due: "⏰ Usınıs xatı múddeti · Tavsiyanoma muddati",
  cert_exam: "📝 Imtixan jaqınlastı · Imtihon yaqinlashdi",
  cert_expiry: "⏳ Sertifikat múddeti pitpekte · Sertifikat muddati tugamoqda",
  cert_group: "🔄 Tayarlıq toparı ózgerdi · Tayyorlov guruhi o‘zgardi",
  blog_review: "✍️ Blogqa jańa jazba · Blogga yangi maqola",
  blog_publish: "🎉 Jazbańız saytta jarıyalandı · Maqolangiz saytda chop etildi",
  blog_return: "↩️ Jazba qaytarıldı · Maqola qaytarildi",
  blog_hide: "🙈 Jazba saytta jasırıldı · Maqola saytda yashirildi",
  blog_new: "📰 Blogta jańa jazba jarıyalandı · Blogda yangi maqola chiqdi",
  chat_report: "🚩 Chatta shaǵım · Chatda shikoyat",
  blog_comment: "💬 Blogta jańa pikir · Blogda yangi izoh",
  blog_art_review: "📖 Tekseriwge jańa maqala · Tekshiruvga yangi maqola",
  blog_art_publish: "🎉 Maqalańız saytta jarıyalandı · Maqolangiz saytda chop etildi",
  blog_art_return: "↩️ Maqala qaytarıldı · Maqola qaytarildi",
  blog_art_hide: "🙈 Maqala saytta jasırıldı · Maqola saytda yashirildi",
  forum_hidden: "🚩 Forumda jazba jasırıldı (3 shaǵım) · Forumda xabar yashirildi (3 shikoyat)",
  library_out: "📚 Kitapxanadan kitap aldıńız · Kutubxonadan kitob oldingiz",
  library_late: "⏰ Kitaptı qaytarıw múddeti ótti · Kitobni qaytarish muddati o‘tdi",
  library_ready: "📗 Kitabıńız tayar · Kitobingiz tayyor",
  library_declined: "📕 Kitap sorawı qabıl etilmedi · Kitob so‘rovi rad etildi",
  library_request: "📚 Kitapxanaǵa jańa soraw · Kutubxonaga yangi so‘rov",
  psy_booked: "🗓 Psixologqa jańa jazılıw · Psixologga yangi yozilish",
  psy_cancelled: "🗓 Ushırasıw biykarlandı · Uchrashuv bekor qilindi",
  cs_booked: "🗓 Maslahatshıǵa jańa jazılıw · Maslahatchiga yangi yozilish",
  cs_cancelled: "🗓 Maslahatshı menen ushırasıw biykarlandı · Maslahatchi bilan uchrashuv bekor qilindi",
  cs_steps: "✅ Maslahatshı keyingi qádemlerdi jazdı · Maslahatchi keyingi qadamlarni yozdi",
  psy_question: "💬 Psixologqa jańa soraw · Psixologga yangi savol",
  psy_answer: "💚 Psixolog juwap berdi · Psixolog javob berdi",
  psy_survey: "📝 Jańa sorawnama · Yangi so‘rovnoma",
  psy_referral: "🚩 Psixologqa jańa joldama · Psixologga yangi yo‘llanma",
  psy_referral_update: "🚩 Joldama boyınsha jańalıq · Yo‘llanma bo‘yicha yangilik",
  psy_invite: "💚 Psixolog sáwbetke shaqıradı · Psixolog suhbatga chaqiradi",
  psy_watch_due: "⏰ Búgin tekseriw · Bugun tekshirish (soni)",
  psy_group: "👥 Jańa topar sabaǵı · Yangi guruh mashg‘uloti",
  psy_group_added: "👥 Topar sabaǵına qosıldıńız · Guruh mashg‘ulotiga qo‘shildingiz",
  psy_group_cancelled: "👥 Topar sabaǵı biykarlandı · Guruh mashg‘uloti bekor qilindi",
  pk_notice: "🏛 Ped keńes májilisi · Pedagogik kengash yig‘ilishi",
  obs_new: "👁 Sabaqıńızǵa baqlaw kirdi · Darsingizga kuzatuv kirdi",
  obs_reply: "💬 Muǵallim baqlawǵa juwap berdi · O‘qituvchi kuzatuvga javob berdi",
  obs_self: "🪞 Muǵallim óz sabaǵın bahaladı · O‘qituvchi o‘z darsini baholadi",
  obs_plan_today: "🗓 Búgin rejelestirilgen baqlawlar · Bugun rejalashtirilgan kuzatuvlar",
  obs_follow_due: "🔁 Búgin qayta kiriw kerek · Bugun qayta kuzatish kerak",
  reg_teacher: "🧑‍🏫 Jańa muǵallim tastıyıqlawdı kútip tur · Yangi o‘qituvchi tasdiqlashni kutmoqda",
  reg_conflict: "⚠️ Oqıwshınıń atı band · O‘quvchining ismi band",
  reg_unlinked: "🔗 Oqıwshı bazaǵa baylanbadı · O‘quvchi bazaga bog‘lanmadi",
  chess_challenge: "♟ Sizdi shaxmat oynawǵa shaqırdı · Sizni shaxmat o‘ynashga chaqirdi",
  qx_result: "📝 DTM sınaq nátiyjesi tayar · DTM sinov natijasi tayyor",
  par_day: "📒 Bahalar · Baholar",
  gx_ok: "✅ DTM testleri: akkaunt tastıyıqlandı · DTM testlari: hisob tasdiqlandi",
  gx_topup: "📚 DTM testleri: kitapshalar qosıldı · DTM testlari: kitobchalar qo‘shildi",
  qb_ai_open: "🤖 JI tekseriwi: qaraw kerek · SI tekshiruvi: ko‘rib chiqish kerak",
  qb_ai_offline: "🔌 JI tekseriwi: kompyuter toqtadı · SI tekshiruvi: kompyuter to‘xtadi",
  qb_ai_done: "✅ JI tekseriwi: jumıs tawsıldı · SI tekshiruvi: ish tugadi",
  reg_cp_alert: "🚨 Basqarıw paneli: qızıl shıra · Boshqaruv paneli: qizil chiroq",
  reg_cp_ok: "✅ Basqarıw paneli: qaytadan isleydi · Boshqaruv paneli: yana ishlayapti",
  reg_cp_mfa_reset: "🔐 Eki basqıshlı kiriw · Ikki bosqichli kirish",
  reg_cp_mfa_remind: "🔐 Eki basqıshlı kiriw · Ikki bosqichli kirish",
  mfa_code: "🔐 Portalǵa kiriw kodı · Portalga kirish kodi",
};
// What happened on Telegram, for the control panel's notice log (sql/153: notifications.tg_status / tg_note).
// Written apart from tg_sent_at, so a database without those columns (153 not run) still sends and retries as before.
async function mark(id: number, status: string, note: string | null = null) {
  try { await admin.from("notifications").update({ tg_status: status, tg_note: note }).eq("id", id); } catch { /* 153 not run */ }
}

// Sends waiting notices to people who have connected Telegram. A notice is marked as handled (tg_sent_at) only when it
// was really sent, or when sending again cannot help (the person blocked the bot, Telegram refused the message).
// Notices for people WITHOUT Telegram are left waiting: if they connect within two days, they still get them.
async function flush() {
  const { data: links, error: e1 } = await admin.from("telegram_links").select("profile_id, chat_id").limit(1000);
  if (e1) throw e1;
  const chat: Record<string, number> = {};
  (links ?? []).forEach((l) => { chat[l.profile_id] = l.chat_id; });
  if (!Object.keys(chat).length) return 0;
  const since = new Date(Date.now() - 2 * 86400000).toISOString();
  const { data: waiting, error } = await admin.from("notifications")
    .select("id, user_id, kind, title, body, link").is("tg_sent_at", null).gte("created_at", since)
    .order("created_at").limit(1000);
  if (error) throw error;
  const rows = (waiting ?? []).filter((r) => chat[r.user_id]).slice(0, 100);
  if (!rows.length) return 0;
  // Claim the rows first: if the timer and a browser flush at the same moment, each message is sent only once
  const { data: mine } = await admin.from("notifications").update({ tg_sent_at: new Date().toISOString() })
    .in("id", rows.map((r) => r.id)).is("tg_sent_at", null).select("id");
  const claimed = new Set((mine ?? []).map((r) => r.id));
  const todo = rows.filter((r) => claimed.has(r.id));
  let sent = 0;
  for (const n of todo) {
    const c = chat[n.user_id];
    const text = `<b>${HEAD[n.kind] ?? "🔔 Portal"}</b>\n${escHtml(n.title)}` +
      (n.body ? `\n\n${escHtml(String(n.body).slice(0, 600))}` : "");
    let res: { ok?: boolean; error_code?: number; description?: string } = {};
    try {
      res = await tg("sendMessage", {
        chat_id: c, text, parse_mode: "HTML", disable_web_page_preview: true,
        reply_markup: n.link ? { inline_keyboard: [[{ text: "Portalda ashıw · Portalda ochish", url: SITE + n.link }]] } : undefined,
      });
    } catch { res = {}; }   // no answer from Telegram at all
    if (res.ok) { sent++; await mark(n.id, "sent"); continue; }
    if (res.error_code === 403) { await admin.from("telegram_links").delete().eq("chat_id", c); await mark(n.id, "blocked"); continue; }   // blocked the bot
    // Telegram was unreachable, busy (429) or broken (5xx): give the notice back, the next run tries again.
    // Any other refusal (a 400) would fail the same way every time, so that notice stays handled.
    if (!res.error_code || res.error_code === 429 || res.error_code >= 500) {
      await admin.from("notifications").update({ tg_sent_at: null }).eq("id", n.id);
      await mark(n.id, "retry", res.error_code ? `Telegram ${res.error_code}` : "no answer");
    } else await mark(n.id, "refused", `${res.error_code}: ${String(res.description ?? "").slice(0, 180)}`);
  }
  return sent;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "method" }, 405);
  if (!TOKEN) return json({ error: "Telegram is not configured yet" }, 503);

  // ---- Telegram link messages (forwarded by the check-in bot, or straight from Telegram) ----
  const hook = req.headers.get("X-Telegram-Bot-Api-Secret-Token");
  const fwd = req.headers.get("X-Portal-Forward-Key");
  if (hook !== null || fwd !== null) {
    if (fwd !== null) {
      const { data: fk } = await admin.from("cron_secrets").select("value").eq("name", "tg_forward").maybeSingle();
      if (!fk?.value || !same(fwd, fk.value)) return json({ error: "forbidden" }, 403);
    } else if (!HOOK_SECRET || hook !== HOOK_SECRET) return json({ error: "forbidden" }, 403);
    const upd = await req.json().catch(() => ({}));
    const msg = upd.message;
    if (!msg?.chat?.id || msg.chat.type !== "private") return json({ ok: true });
    const m = String(msg.text ?? "").match(/^\/start\s+([0-9a-f]{32})$/);
    if (!m) {
      await tg("sendMessage", { chat_id: msg.chat.id, text: "Bul bot mektep portalınan xabar jiberedi. Baylanıstırıw ushın portalda «Telegramdı jalǵaw» túymesin basıń.\n\nBu bot maktab portalidan xabar yuboradi. Ulash uchun portalda «Telegramni ulash» tugmasini bosing." });
      return json({ ok: true });
    }
    const { data: code } = await admin.from("telegram_link_codes").select("profile_id, created_at").eq("code", m[1]).maybeSingle();
    if (!code || Date.now() - new Date(code.created_at).getTime() > 30 * 60000) {
      await tg("sendMessage", { chat_id: msg.chat.id, text: "Kod eskirgen. Portalda qaytadan «Telegramdı jalǵaw»-dı basıń. · Kod eskirgan, qaytadan urinib ko‘ring." });
      return json({ ok: true });
    }
    await admin.from("telegram_link_codes").delete().eq("code", m[1]);
    await admin.from("telegram_links").delete().eq("chat_id", msg.chat.id);
    await admin.from("telegram_links").upsert({ profile_id: code.profile_id, chat_id: msg.chat.id, username: msg.from?.username ?? null, linked_at: new Date().toISOString() });
    const { data: p } = await admin.from("profiles").select("full_name").eq("id", code.profile_id).maybeSingle();
    await tg("sendMessage", { chat_id: msg.chat.id, text: `✅ ${p?.full_name ?? ""}: Telegram jalǵandı. Endi tapsırmalar haqqında xabar usı jerge keledi.\nTelegram ulandi. Endi topshiriqlar haqida xabarlar shu yerga keladi.` });
    return json({ ok: true });
  }

  // ---- Database timer (sql/34) ----
  const cron = req.headers.get("X-Notify-Cron");
  if (cron !== null) {
    const { data: k } = await admin.from("cron_secrets").select("value").eq("name", "notify").maybeSingle();
    if (!k?.value || !same(cron, k.value)) return json({ error: "forbidden" }, 403);
    const body = await req.json().catch(() => ({}));
    if (body.action !== "flush") return json({ error: "unknown action" }, 400);
    try { return json({ sent: await flush() }); } catch (e) { console.error(e); return json({ error: "server error" }, 500); }
  }

  // ---- Portal ----
  const token = (req.headers.get("Authorization") ?? "").replace(/^Bearer /, "");
  const { data: u } = await admin.auth.getUser(token);
  if (!u?.user) return json({ error: "not signed in" }, 401);
  const { data: prof } = await admin.from("profiles").select("id, role").eq("id", u.user.id).maybeSingle();
  // guests = teachers of other schools on dtm.html (sql/116, 119): only "bot" and "flush", for their Telegram notices
  // parents (sql/147, 149): only "bot", for the daily grades message
  if (!prof || !["student", "teacher", "admin", "guest", "parent"].includes(prof.role)) return json({ error: "account not approved" }, 403);
  const body = await req.json().catch(() => ({}));
  try {
    switch (body.action) {
      case "flush": return json({ sent: await flush() });
      case "bot": {
        const me = await tg("getMe", {});
        return json({ username: me?.result?.username ?? null });
      }
      case "setup": {
        if (prof.role !== "admin") return json({ error: "admin only" }, 403);
        // Never take the webhook: it belongs to the check-in bot, which forwards link messages here.
        return json({ ok: false, error: "Not needed: the check-in bot forwards Telegram link messages to the portal." }, 400);
      }
      default: return json({ error: "unknown action" }, 400);
    }
  } catch (e) {
    console.error(e);
    return json({ error: "server error" }, 500);
  }
});
