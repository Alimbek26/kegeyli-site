// Supabase Edge Function "essay-coach": Claude gives a counsellor feedback on a student's application essay (sql/174).
// Called by the student page tab "Essay" (portal/student-essay.js) with the signed-in user's own token. Rights and limits are
// decided ONLY in the database: ec_begin() runs as that user (counsellors + admins), ec_finish() saves the answer (service role).
// Claude gets the essay, the essay question, the word limit and the university/programme. Never the student's name.
// Deploy with "Verify JWT" OFF (own check, like admin-users). Secret: ANTHROPIC_API_KEY (the one the assistant uses).
//   POST {student, app?, prompt?, essay, limit?, lang: "en"|"kaa"|"uz"|"ru", model?}
//   → {ok: true, id, feedback} | {ok: false, reason: "login"|"not allowed"|"day limit"|"month limit"|"busy"|"essay too short"|"ai"|…}
// Since sql/175 also the university match (student page tab "Match", portal/student-match.js):
//   POST {action: "match", student, lang, model?} → um_begin() as the user gives the facts (no name) → Claude → um_finish()
//   → {ok: true, id, result} | {ok: false, reason: …, "no applications"}
//   Since sql/182 also for counsellors of OTHER schools (portal/match.html): {action: "match", guest: true, student: <gm_students.id>, lang, model?}
//   → gm_begin() as the user (approved guest with the match switched on; her own typed-in record, no name) → the same prompt → um_finish().
// Since sql/178 also report drafts (reports.html, portal/report-draft.js):
//   POST {action: "report", kind: counsel|career|indicators|qx, from?, to?, exam?, lang: kaa|uz|ru|en, model?}
//   → rd_begin() as the user gives the NUMBERS (no names) → Claude → rd_finish() → {ok, id, result: {title, blocks}, facts}
// Since sql/179 also incoming letters (inbox.html, portal/inbox.js): Claude READS the photographed or scanned pages of a letter.
//   POST {action: "inbox", lang: kaa|uz|ru|en, pages: [{type: "image/jpeg"|"image/png"|"image/webp"|"application/pdf", data: base64}]}
//   → ix_read_begin() as the user (office only, day + money limits) → Claude → ix_read_finish() (cost only; the letter is NOT kept)
//   → {ok: true, result} | {ok: false, reason}. The page shows the result for a person to check; only ix_save stores anything.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

const env = (k: string, d?: string) => Deno.env.get(k) ?? d ?? "";
function serverKey(): string {
  try {
    const keys = JSON.parse(env("SUPABASE_SECRET_KEYS", "{}"));
    const v = keys.default ?? Object.values(keys)[0];
    if (typeof v === "string" && v) return v;
  } catch { /* ignore */ }
  return env("SUPABASE_SERVICE_ROLE_KEY");
}
const db = createClient(env("SUPABASE_URL"), serverKey(), { auth: { persistSession: false, autoRefreshToken: false } });
const API = "https://api.anthropic.com/v1/messages";
const CALL_MS = 140_000;

const ORIGINS = [/^https:\/\/(www\.)?kegeyliqm\.uz$/, /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/];
function cors(req: Request) {
  const o = req.headers.get("origin") ?? "";
  return {
    "Access-Control-Allow-Origin": ORIGINS.some((r) => r.test(o)) ? o : "https://kegeyliqm.uz",
    "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Vary": "Origin",
  };
}

export const LANG_NAME: Record<string, string> = { en: "simple, clear English", kaa: "Karakalpak (Latin script)", uz: "Uzbek (Latin script)", ru: "Russian" };
export const KEYS = ["prompt", "story", "structure", "voice", "language"] as const;

export function system(lang: string): string {
  return `You are an experienced university admissions counsellor. You review a DRAFT application essay (personal statement, motivation letter or supplemental essay) by a grade 10-11 student of a specialised school in Karakalpakstan, Uzbekistan, who is applying to universities abroad or in Uzbekistan. English is usually the student's second or third language.

Coach, do not ghost-write. Never rewrite the essay and never write new sentences, paragraphs or an example version for the student. You may point to a phrase and say what to change and why, and ask questions that help the student find better material from their own life.

Judge five things, each 1-5 (3 = a typical first draft, 5 = ready for a selective university):
- prompt: does it answer the essay question that was asked (and keep to the word limit, if one is given)?
- story: specific personal moments, details and evidence instead of general claims; one clear thread
- structure: a strong opening, logical flow, an ending that lands
- voice: sounds like a real teenager; reflection on what they learned and how they changed; not a list of achievements or cliches
- language: grammar, clarity, word choice (judge fairly for a non-native writer; content matters more than polish)
Be honest, specific and kind. Praise only what is really good. If the text is not an essay, is far too short, or reads like a copied template, say so plainly in "overall".

Reply with ONE JSON object and nothing else (no markdown fences), in exactly this shape:
{"overall": "2-4 sentences: the big picture", "fit": "yes" | "partly" | "no", "fit_note": "one sentence on how well it answers the question",
 "scores": {"prompt": 1-5, "story": 1-5, "structure": 1-5, "voice": 1-5, "language": 1-5},
 "strengths": ["up to 3 short points"],
 "priorities": [{"title": "short name", "why": "why it matters", "how": "one concrete next step for the student"}],
 "notes": [{"quote": "a phrase copied EXACTLY from the essay, at most 12 words", "comment": "what to change and why"}],
 "questions": ["up to 4 questions the student should answer for the next draft"]}
Give at most 3 priorities, most important first, and at most 8 notes in the order they appear in the essay.
Write every text value in ${LANG_NAME[lang] ?? LANG_NAME.en}, except "quote", which stays exactly as written in the essay.`;
}

export function userText(b: { uni?: string | null; prompt?: string | null; limit?: number | null; essay: string }): string {
  const words = b.essay.trim().split(/\s+/).filter(Boolean).length;
  return [
    b.uni ? `University / programme: ${b.uni}` : "University: not given",
    `Essay question: ${b.prompt?.trim() || "not given (judge it as a general personal statement)"}`,
    b.limit ? `Word limit: ${b.limit} (the draft has ${words} words)` : `Word count: ${words}`,
    "", "<essay>", b.essay.trim(), "</essay>",
  ].join("\n");
}

const str = (x: unknown, n: number) => (typeof x === "string" ? x.replace(/\s+/g, " ").trim().slice(0, n) : "");
// the model's answer → the only shape the page ever draws (everything else is dropped)
export function clean(raw: string): Record<string, unknown> | null {
  const t = String(raw || "");
  const a = t.indexOf("{"), z = t.lastIndexOf("}");
  if (a < 0 || z <= a) return null;
  let j: Record<string, unknown>;
  try { j = JSON.parse(t.slice(a, z + 1)); } catch { return null; }
  const sc = (j.scores ?? {}) as Record<string, unknown>, scores: Record<string, number> = {};
  for (const k of KEYS) { const v = Math.round(Number(sc[k])); if (!(v >= 1 && v <= 5)) return null; scores[k] = v; }
  const arr = (x: unknown) => (Array.isArray(x) ? x : []);
  const out = {
    overall: str(j.overall, 1200),
    fit: ["yes", "partly", "no"].includes(j.fit as string) ? j.fit : "partly",
    fit_note: str(j.fit_note, 400),
    scores,
    strengths: arr(j.strengths).map((s) => str(s, 300)).filter(Boolean).slice(0, 3),
    priorities: arr(j.priorities).map((p) => ({ title: str(p?.title, 120), why: str(p?.why, 500), how: str(p?.how, 500) }))
      .filter((p) => p.title || p.how).slice(0, 3),
    notes: arr(j.notes).map((n) => ({ quote: str(n?.quote, 160), comment: str(n?.comment, 500) })).filter((n) => n.comment).slice(0, 8),
    questions: arr(j.questions).map((s) => str(s, 300)).filter(Boolean).slice(0, 4),
  };
  return out.overall ? out : null;
}

// ---------- university match (sql/175) ----------
export const FITS = ["safety", "match", "reach", "unknown"] as const;
export function matchSystem(lang: string, guest = false): string {
  const who = guest
    ? "You are an experienced university admissions counsellor helping a school counsellor in Uzbekistan. You get ONE student's record as the counsellor typed it in (grade, certificates, average marks per school subject on a 10-point scale; it may be incomplete) and the list of universities the student plans to apply to, each with the requirements recorded by the counsellors of Kegeyli specialised school, who keep the list."
    : "You are an experienced university admissions counsellor at a specialised school in Karakalpakstan, Uzbekistan. You get ONE student's record (grade, valid certificates, average marks per school subject on a 10-point scale) and the list of universities the student plans to apply to, each with the requirements the school's counsellors recorded.";
  return `${who}

For every application decide one fit:
- "safety": the student clearly meets every recorded requirement with room to spare, and admission is likely
- "match": the student meets the requirements, but admission is uncertain (selective, competitive scholarship, or only just at the minimum)
- "reach": the student is below a recorded requirement now, or the university is highly selective for this profile
- "unknown": the recorded requirements are too thin to judge. Never guess a missing cutoff: say what information is missing.
Base the decision on the recorded requirements first; use your general knowledge of how selective a university is only as a second signal, and say so when you do. A student can still sit a test before the deadline: when a required test is missing, it is "reach" (or "unknown" if no minimum is recorded) and the next step is to take it in time.
National certificates: level A+ / A / B+ / B / C+ / C (A+ best); national foreign-language certificates use CEFR levels (C1, B2, B1). IELTS and SAT results are scores.

Reply with ONE JSON object and nothing else (no markdown fences), in exactly this shape:
{"summary": "2-4 sentences: is the list balanced (safety / match / reach) and what is the main risk",
 "profile": "one sentence: the student's strongest and weakest points for admissions",
 "apps": [{"id": <application id>, "fit": "safety" | "match" | "reach" | "unknown", "why": "1-2 sentences", "missing": ["requirements the student does not meet yet or that are not recorded"], "next": "one concrete next step with a date if there is a deadline"}],
 "gaps": ["up to 4 things for the whole list, e.g. a test to book or a kind of university to add"]}
Give one item in "apps" for every application, using its id. Write every text value in ${LANG_NAME[lang] ?? LANG_NAME.en}; keep university names and test names as they are.`;
}
export function matchText(facts: unknown, today: string): string {
  return `Today: ${today}\n\n<student>\n${JSON.stringify(facts)}\n</student>`;
}
export function cleanMatch(raw: string, ids: number[]): Record<string, unknown> | null {
  const t = String(raw || ""), a = t.indexOf("{"), z = t.lastIndexOf("}");
  if (a < 0 || z <= a) return null;
  let j: Record<string, unknown>;
  try { j = JSON.parse(t.slice(a, z + 1)); } catch { return null; }
  const arr = (x: unknown) => (Array.isArray(x) ? x : []), seen = new Set<number>();
  const apps = arr(j.apps).map((x) => ({ id: Math.round(Number(x?.id)), fit: FITS.includes(x?.fit) ? x.fit : "unknown", why: str(x?.why, 500),
      missing: arr(x?.missing).map((m) => str(m, 200)).filter(Boolean).slice(0, 6), next: str(x?.next, 400) }))
    .filter((x) => ids.includes(x.id) && !seen.has(x.id) && seen.add(x.id));
  if (!apps.length) return null;
  return { summary: str(j.summary, 1200), profile: str(j.profile, 500), apps, gaps: arr(j.gaps).map((g) => str(g, 300)).filter(Boolean).slice(0, 4) };
}

// ---------- report drafts (sql/178) ----------
export const RD_KINDS: Record<string, string> = {
  counsel: "a counselling work report (hisobot) of the school counsellor for the period: meetings with pupils, university applications, recommendation letters, certificates, grade 11 readiness",
  career: "an information note (ma'lumotnoma) on career guidance (kasbga yo'naltirish) of grades 10 and 11 for the period: per class, chosen exam subjects (directions), certificates, applications, meetings with the counsellor, where last year's graduates went",
  indicators: "the school's key indicators (asosiy ko'rsatkichlar): pupils by grade, graduates by year and what they do now, university admissions by year (grant / contract / quota), valid certificates of pupils by subject and level",
  qx: "an analysis (tahlil) of the results of one DTM-style paper test held at the school: average points, bands, results by class, by part and by block subject, conclusions and measures",
};
export function reportSystem(kind: string, lang: string): string {
  return `You are the school counsellor of a specialised state school in Karakalpakstan, Uzbekistan, writing an official school document for the director: ${RD_KINDS[kind] ?? RD_KINDS.counsel}.
You get the school's real numbers as JSON. Rules:
- Use ONLY the numbers in the JSON. Never invent a number, a name, an event or a date. Where the document usually needs something that is not in the JSON (for example an event held, a teacher's name or a plan date), write "__" as a blank for the counsellor to fill.
- Numbers of zero or empty lists mean "none recorded in the portal": say that plainly, do not hide it, and suggest what to record.
- Official, plain, short sentences in the style of Uzbek school paperwork. Give percentages where they help (work them out correctly from the counts and round to whole numbers).
- Structure: a short opening paragraph (what, which period), then sections with headings, a list or paragraph per section, then "Conclusions" (xulosa) and "Measures planned" (rejalashtirilgan chora-tadbirlar) as lists of 3 to 5 concrete points.
- Translate field names and subject names into the document's language; keep class names such as "10-A" as they are. Codes such as "oqıwda" mean studying, "jumısta" working, "tayarlıqta" preparing, "bandsız" not employed; "Grant" state grant, "Kontrakt" paid contract, "Kvota" quota.
- Do not mention the portal's internal field names, JSON or AI.
Write the WHOLE document in ${LANG_NAME[lang] ?? LANG_NAME.kaa}.
Reply with ONE JSON object and nothing else (no markdown fences): {"title": "document title", "blocks": [{"t": "h" | "p" | "list", "text": "..."}]}
"h" = a heading, "p" = a paragraph, "list" = list items separated by a newline (no bullet signs). 8 to 30 blocks.`;
}
export function reportText(facts: unknown): string {
  return `<numbers>\n${JSON.stringify(facts)}\n</numbers>`;
}
export function cleanReport(raw: string): { title: string; blocks: { t: string; text: string }[] } | null {
  const t = String(raw || ""), a = t.indexOf("{"), z = t.lastIndexOf("}");
  if (a < 0 || z <= a) return null;
  let j: Record<string, unknown>;
  try { j = JSON.parse(t.slice(a, z + 1)); } catch { return null; }
  const blocks = (Array.isArray(j.blocks) ? j.blocks : []).slice(0, 40).map((b) => {
    const kind = ["h", "p", "list"].includes(b?.t) ? b.t : "p";
    const text = typeof b?.text === "string" ? b.text.replace(/\r/g, "").replace(/[ \t]+/g, " ").replace(/\n{2,}/g, "\n").trim().slice(0, kind === "h" ? 200 : 3000) : "";
    return { t: kind, text: kind === "list" ? text.split("\n").map((x) => x.replace(/^\s*(?:[-•*–]|\d+[.)])\s*/, "").trim()).filter(Boolean).join("\n") : text };
  }).filter((b) => b.text);
  if (!blocks.length) return null;
  return { title: str(j.title, 200), blocks };
}


// ---------- incoming letters (sql/179) ----------
export const IX_KINDS = ["instruction", "info", "request", "invitation", "report", "other"] as const;
export function inboxSystem(lang: string, today: string): string {
  return `You read an official letter that a state school in Karakalpakstan, Uzbekistan (Kegeyli district specialized school) RECEIVED, usually from the Agency for Specialized Educational Institutions, the Ministry of Preschool and School Education, the regional or district education department or a khokimiyat. The pages are photos or scans; the text is usually Uzbek (Latin or Cyrillic), sometimes Karakalpak or Russian. Today is ${today}.
Read every page carefully, including the letterhead, the date and number line, the addressee block, the signature, the executor (ijrochi) line and any document code printed at the very top (e.g. "IJRO.GOV.UZ ... Hujjat kodi: ...").

Reply with ONE JSON object and nothing else (no markdown fences), in exactly this shape:
{"sender": "the organisation that sent it, short official name in the letter's language",
 "sender_no": "the letter's own outgoing number exactly as printed, without the word son/№ (e.g. 03-15-4354)" or null,
 "sent_on": "YYYY-MM-DD" or null,
 "doc_code": "the electronic document code if printed" or null,
 "to_whom": "the addressee block in one line",
 "title": "a short subject line (max 12 words) in the letter's own language",
 "kind": "instruction" (the school must do something) | "info" (for information only) | "request" (asks for data, a report or documents) | "invitation" (an event, seminar, contest) | "report" (a report the school must send) | "other",
 "urgent": true when the letter says urgent / zudlik bilan / immediately or a deadline is within 3 days of today, else false,
 "due_on": "YYYY-MM-DD" the earliest deadline for the school, or null,
 "signed_by": "position and name of the signer",
 "contact": "executor name and phone",
 "summary": {"kaa": "3-5 sentences in Karakalpak (Latin script)", "uz": "3-5 sentences in Uzbek (Latin script)", "en": "3-5 sentences in simple English"},
 "dates": [{"d": "YYYY-MM-DD", "to": "YYYY-MM-DD or null for one day", "what": "what happens, short"}],
 "refs": [{"no": "number of an earlier letter, order or decree named in the text", "date": "YYYY-MM-DD or null", "action": "cancel" (the text says to disregard / cancel / e'tiborsiz qoldirish it) | "refer", "what": "short"}],
 "tasks": [{"text": "one thing the receiving school must do, as a short instruction", "who": "who at a school would normally do it (e.g. director, deputy director for teaching, class teachers, all teachers, facilities manager, HR specialist, school counsellor)", "due_on": "YYYY-MM-DD or null"}],
 "reply_needed": true when the school must send an answer, a report, data or documents back to the sender, else false,
 "unclear": ["anything you could not read with confidence"],
 "text": "the WHOLE letter written out exactly as printed, in its own language and script, page after page; keep paragraph breaks as \\n; leave out stamps, watermarks and QR codes"}
Rules:
- Copy numbers, dates and names exactly; never invent one. When something is missing or unreadable, use null and add it to "unclear".
- Turn every date into YYYY-MM-DD (e.g. "2026-yil 19-dekabr" = 2026-12-19). A period "from 21 December to 17 January" is one item with "d" and "to".
- "tasks": only what THIS school must do (one item per bullet / dash point of the instructions), in the order of the letter. Leave out what other organisations must do. A letter for information only has no tasks.
- "dates": the dates a school needs to know (holidays, start of term, deadlines, events). Not the letter's own date.
- Write "what" of dates and refs, and "text" and "who" of tasks, in the LETTER'S OWN language, close to its own wording: an Uzbek letter → Uzbek (Latin script, also when the letter is printed in Cyrillic); a Karakalpak letter → Karakalpak (Latin script); a letter in any other language → ${LANG_NAME[lang] ?? LANG_NAME.kaa}. Never translate an Uzbek letter into Karakalpak.`;
}
const isoD = (x: unknown) => (typeof x === "string" && /^\d{4}-\d{2}-\d{2}$/.test(x) && !isNaN(Date.parse(x)) ? x : null);
export function cleanInbox(raw: string): Record<string, unknown> | null {
  const t = String(raw || ""), a = t.indexOf("{"), z = t.lastIndexOf("}");
  if (a < 0 || z <= a) return null;
  let j: Record<string, unknown>;
  try { j = JSON.parse(t.slice(a, z + 1)); } catch { return null; }
  const arr = (x: unknown) => (Array.isArray(x) ? x : []), sm = (j.summary ?? {}) as Record<string, unknown>;
  const o = {
    sender: str(j.sender, 300), sender_no: str(j.sender_no, 80).replace(/^(№|N°)\s*/i, "").replace(/[-\s]*(son|сон)$/i, "") || null,
    sent_on: isoD(j.sent_on), doc_code: str(j.doc_code, 80) || null, to_whom: str(j.to_whom, 300) || null, title: str(j.title, 400),
    kind: IX_KINDS.includes(j.kind as typeof IX_KINDS[number]) ? j.kind : "other", urgent: j.urgent === true, due_on: isoD(j.due_on),
    signed_by: str(j.signed_by, 200) || null, contact: str(j.contact, 200) || null,
    summary: { kaa: str(sm.kaa, 2000), uz: str(sm.uz, 2000), en: str(sm.en, 2000) },
    dates: arr(j.dates).map((d) => ({ d: isoD(d?.d), to: isoD(d?.to), what: str(d?.what, 300) })).filter((d) => d.d && d.what).slice(0, 15),
    refs: arr(j.refs).map((r) => ({ no: str(r?.no, 80).replace(/^(№|N°)\s*/i, "").replace(/[-\s]*(son|сон)$/i, ""), date: isoD(r?.date),
      action: r?.action === "cancel" ? "cancel" : "refer", what: str(r?.what, 300) })).filter((r) => r.no).slice(0, 10),
    tasks: arr(j.tasks).map((k) => ({ text: str(k?.text, 600), who: str(k?.who, 120), due_on: isoD(k?.due_on) })).filter((k) => k.text).slice(0, 30),
    unclear: arr(j.unclear).map((u) => str(u, 200)).filter(Boolean).slice(0, 8),
    reply_needed: j.reply_needed === true,
    text: typeof j.text === "string" ? j.text.replace(/\r/g, "").replace(/[ \t]+/g, " ").replace(/\n{3,}/g, "\n\n").trim().slice(0, 30000) : "",
  };
  return o.sender || o.title ? o : null;
}
const IX_TYPES = ["image/jpeg", "image/png", "image/webp", "application/pdf"];

const out = (req: Request, body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...cors(req), "Content-Type": "application/json" } });
const REASONS = ["bad pages", "too big", "no test", "bad period", "bad kind", "no applications", "not allowed", "no student", "essay too short", "essay too long", "day limit", "month limit", "busy", "no application"];

async function ask(model: string, lang: string, text: string | unknown[], sys?: string, maxTok = 8000) {
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), CALL_MS);
  try {
    const r = await fetch(API, {
      method: "POST", signal: ctl.signal,
      headers: { "x-api-key": env("ANTHROPIC_API_KEY"), "anthropic-version": "2023-06-01", "content-type": "application/json" },
      body: JSON.stringify({ model, max_tokens: maxTok, system: sys ?? system(lang), messages: [{ role: "user", content: text }] }),
    });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) return { err: `api ${r.status}: ${j?.error?.message ?? ""}`.slice(0, 400) };
    const txt = (j.content || []).map((c: { text?: string }) => c.text ?? "").join("");
    return { txt, stop: j.stop_reason, inTok: j.usage?.input_tokens ?? 0, outTok: j.usage?.output_tokens ?? 0 };
  } catch (e) {
    return { err: (e as Error)?.name === "AbortError" ? "timeout" : String((e as Error)?.message ?? e).slice(0, 300) };
  } finally { clearTimeout(timer); }
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors(req) });
  if (req.method !== "POST") return out(req, { ok: false }, 405);
  const token = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const pub = env("SUPABASE_ANON_KEY") || req.headers.get("apikey") || "";
  if (!token || !pub) return out(req, { ok: false, reason: "login" }, 401);
  if (!env("ANTHROPIC_API_KEY")) return out(req, { ok: false, reason: "no key" }, 500);
  const b = await req.json().catch(() => ({}));
  const user = createClient(env("SUPABASE_URL"), pub, { global: { headers: { Authorization: `Bearer ${token}` } }, auth: { persistSession: false, autoRefreshToken: false } });
  const fail = (error: { message: string }) => {
    const reason = REASONS.find((r) => String(error.message).includes(r)) ?? (/JWT|token/i.test(error.message) ? "login" : "error");
    return out(req, { ok: false, reason }, reason === "error" ? 500 : 400);
  };
  if (b.action === "inbox") {
    const lang = ["kaa", "uz", "ru", "en"].includes(b.lang) ? b.lang : "kaa";
    const pages = (Array.isArray(b.pages) ? b.pages : []).filter((p: { type?: string; data?: string }) => IX_TYPES.includes(p?.type ?? "") && typeof p?.data === "string" && /^[A-Za-z0-9+/=]+$/.test(p.data.slice(0, 200)));
    if (!pages.length || pages.length > 8) return out(req, { ok: false, reason: "bad pages" }, 400);
    if (pages.reduce((n: number, p: { data: string }) => n + p.data.length, 0) > 14_000_000) return out(req, { ok: false, reason: "too big" }, 400);
    const { data: st, error } = await user.rpc("ix_read_begin", { p_pages: pages.length });
    if (error) return fail(error);
    const content = [
      ...pages.map((p: { type: string; data: string }) => p.type === "application/pdf"
        ? { type: "document", source: { type: "base64", media_type: "application/pdf", data: p.data } }
        : { type: "image", source: { type: "base64", media_type: p.type, data: p.data } }),
      { type: "text", text: `These are the ${pages.length} page(s) of one letter, in order. Read them and reply with the JSON.` },
    ];
    const a = await ask(st.model, lang, content, inboxSystem(lang, st.today), 16000);
    const res = a.txt ? cleanInbox(a.txt) : null;
    const err = a.err ?? (res ? null : `unreadable answer (${a.stop}): ${String(a.txt).slice(0, 200)}`);
    await db.rpc("ix_read_finish", { p_id: st.id, p_ok: !!res, p_in: a.inTok ?? 0, p_out: a.outTok ?? 0, p_err: err });
    if (!res) return out(req, { ok: false, reason: "ai" }, 502);
    return out(req, { ok: true, result: res });
  }
  if (b.action === "report") {
    const lang = ["kaa", "uz", "ru", "en"].includes(b.lang) ? b.lang : "kaa", kind = String(b.kind ?? "");
    const d = (x: unknown) => (typeof x === "string" && /^\d{4}-\d{2}-\d{2}$/.test(x) ? x : null);
    const { data: st, error } = await user.rpc("rd_begin", { p_kind: kind, p_from: d(b.from), p_to: d(b.to),
      p_exam: Number.isFinite(+b.exam) && b.exam ? +b.exam : null, p_lang: lang, p_model: b.model ?? null });
    if (error) return fail(error);
    const a = await ask(st.model, lang, reportText(st.facts), reportSystem(kind, lang));
    const res = a.txt ? cleanReport(a.txt) : null;
    const err = a.err ?? (res ? null : `unreadable answer (${a.stop}): ${String(a.txt).slice(0, 200)}`);
    await db.rpc("rd_finish", { p_id: st.id, p_result: res, p_in: a.inTok ?? 0, p_out: a.outTok ?? 0, p_err: err });
    if (!res) return out(req, { ok: false, reason: "ai", id: st.id }, 502);
    return out(req, { ok: true, id: st.id, result: res, facts: st.facts });
  }
  if (b.action === "match") {
    const lang = ["en", "kaa", "uz", "ru"].includes(b.lang) ? b.lang : "en", guest = b.guest === true;
    const { data: st, error } = guest
      ? await user.rpc("gm_begin", { p_student: Number.isFinite(+b.student) && b.student ? Math.round(+b.student) : null, p_lang: lang, p_model: b.model ?? null })
      : await user.rpc("um_begin", { p_student: b.student ?? null, p_lang: lang, p_model: b.model ?? null });
    if (error) return fail(error);
    const ids = (st.facts?.applications ?? []).map((x: { id: number }) => x.id);
    const today = new Date().toLocaleDateString("en-CA", { timeZone: "Asia/Tashkent" });
    const a = await ask(st.model, lang, matchText(st.facts, today), matchSystem(lang, guest));
    const res = a.txt ? cleanMatch(a.txt, ids) : null;
    const err = a.err ?? (res ? null : `unreadable answer (${a.stop}): ${String(a.txt).slice(0, 200)}`);
    await db.rpc("um_finish", { p_id: st.id, p_result: res, p_in: a.inTok ?? 0, p_out: a.outTok ?? 0, p_err: err });
    if (!res) return out(req, { ok: false, reason: "ai", id: st.id }, 502);
    return out(req, { ok: true, id: st.id, result: res });
  }
  const essay = typeof b.essay === "string" ? b.essay : "";
  // rights and limits: as the signed-in user
  const { data: st, error } = await user.rpc("ec_begin", {
    p_student: b.student ?? null, p_app: Number.isFinite(+b.app) && b.app ? +b.app : null, p_prompt: typeof b.prompt === "string" ? b.prompt : null,
    p_essay: essay, p_limit: Number.isFinite(+b.limit) && b.limit ? Math.round(+b.limit) : null, p_lang: b.lang ?? "en", p_model: b.model ?? null,
  });
  if (error) return fail(error);
  const id = st.id as number, lang = ["en", "kaa", "uz", "ru"].includes(b.lang) ? b.lang : "en";
  const a = await ask(st.model, lang, userText({ uni: st.uni, prompt: b.prompt, limit: +b.limit || null, essay }));
  const fb = a.txt ? clean(a.txt) : null;
  const err = a.err ?? (fb ? null : `unreadable answer (${a.stop}): ${String(a.txt).slice(0, 200)}`);
  await db.rpc("ec_finish", { p_id: id, p_feedback: fb, p_in: a.inTok ?? 0, p_out: a.outTok ?? 0, p_err: err });
  if (!fb) return out(req, { ok: false, reason: "ai", id }, 502);
  return out(req, { ok: true, id, feedback: fb });
});
