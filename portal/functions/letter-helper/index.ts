// Supabase Edge Function "letter-helper": a teacher's answers in Karakalpak, Uzbek or Russian → an English recommendation letter with a
// translation (sql/209, letters.html, portal/letters-help.js). A function of its own, so that a change here cannot break the essay coach.
// Rights and limits ONLY in the database: lh_begin() runs as the signed-in user, lh_finish() saves (service role).
// The student's name is replaced by STUDENT before anything goes to Claude and put back after.
// Deploy with "Verify JWT" OFF (own check). Secret: ANTHROPIC_API_KEY (the one the essay coach uses).
//   POST {letter: <uni_letters.id>, mode: "draft"|"change"|"back", wish?} → {ok: true, wrote} | {ok: false, reason}. The page then reads lh_get().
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

// >>> letter helper: plain functions, also read by portal/tests/tools/letter_helper_preview.py
export const LH_Q: Record<string, string> = {
  known: "How long and in which subject have you taught this student?", best: "What is the student best at?",
  story: "One true story that shows it", peers: "Compared with classmates", people: "How the student treats other people", growth: "What the student has improved",
};
// one spelling for Latin with accents, apostrophes and Cyrillic, so that a name is found however the teacher typed it
const CYR: Record<string, string> = { а: "a", ә: "a", б: "b", в: "v", г: "g", ғ: "g", д: "d", е: "e", ё: "yo", ж: "j", з: "z", и: "i", й: "y", к: "k", қ: "q", л: "l", м: "m", н: "n",
  ң: "n", о: "o", ө: "o", п: "p", р: "r", с: "s", т: "t", у: "u", ў: "o", ү: "u", ф: "f", х: "x", ҳ: "h", ц: "ts", ч: "ch", ш: "sh", щ: "sh", ъ: "", ы: "i", ь: "", э: "e", ю: "yu", я: "ya" };
const plainName = (s: string) => s.toLowerCase().replace(/[а-яёәғқңөўүҳ]/g, (c) => CYR[c] ?? c).normalize("NFD").replace(/[\u0300-\u036f'’‘ʻʼ`]/g, "").replace(/ı/g, "i");
export function nameParts(full: string): { parts: string[]; first: string; full: string } {
  const w = String(full || "").trim().split(/\s+/).filter(Boolean), cap = (s: string) => s.charAt(0).toLocaleUpperCase() + s.slice(1).toLocaleLowerCase();
  const own = w.filter((x) => !/^(q[ıi]z[ıi]|ul[ıi]|o['’‘ʻ]?g['’‘ʻ]?li)$/i.test(x));
  const first = cap(own[1] ?? own[0] ?? ""), sur = cap(own[0] ?? "");
  return { parts: own.map(plainName).filter((x) => x.length >= 3), first, full: own.length > 1 ? `${first} ${sur}` : first };
}
// the student's name → STUDENT (word endings stay: "Aygúldiń" → "STUDENTdiń"); only words with a capital letter
export function hideName(text: string, parts: string[]): string {
  return String(text || "").replace(/\p{L}[\p{L}\p{M}'’‘ʻʼ`]*/gu, (w) => {
    if (w[0] === w[0].toLowerCase()) return w;
    for (const p of parts) for (let k = 1; k <= w.length; k++) if (plainName(w.slice(0, k)) === p) {
      while (k < w.length && /\p{M}/u.test(w[k])) k++;
      return "STUDENT" + w.slice(k);
    }
    return w;
  }).replace(/STUDENT(\s+STUDENT)+/g, "STUDENT_FULL");
}
export const showName = (text: string, n: { first: string; full: string }) => text.replace(/STUDENT_FULL/g, n.full).replace(/STUDENT/g, n.first);
export function letterSystem(mode: string, lang: string): string {
  const L1 = LANG_NAME[lang] ?? LANG_NAME.kaa;
  const tr = `a faithful translation into ${L1}, paragraph by paragraph, saying exactly what the English says, no stronger and no weaker, in natural language a teacher at a village school reads easily`;
  if (mode === "back") return `You translate a teacher's recommendation letter so that the teacher, who does not read English well, can check what will be sent in their name. Write ${tr}. Keep the word STUDENT (it stands for the student's name; you may add the usual word ending to it) and keep the same number of paragraphs.
Reply with ONE JSON object and nothing else (no markdown fences): {"back": "the translation, paragraphs separated by \\n\\n"}`;
  return `You help a teacher at a specialised state school in Karakalpakstan, Uzbekistan, who does not write English well, to put THEIR OWN recommendation letter for a student into English. It goes to admissions officers at universities in the United States. The teacher's words come in ${L1}. The letter is signed by the teacher, so it may say only what the teacher said.

What you may write:
- Only facts, events, opinions and comparisons that are in the teacher's answers. Never add an event, number, prize, date, quality, feeling or detail, and never make praise stronger than the teacher's own ("a good student" is not "one of the best I have taught").
- Keep a weakness or a slow start if the teacher mentions one in a fair way; growth makes a letter believable. Leave out health, family money, family problems, religion and ethnicity unless the teacher clearly wants them in; then mention it in "asks" as a question whether the student and parents agree.
- The story is the heart of the letter: tell it with the concrete details the teacher gave.
- The languages of the region do not show he or she: use the pronoun given.
- Write STUDENT_FULL once, at the first mention, and STUDENT after that, for the student's name. Never guess a name.
- Do not name a university: one letter goes to many.

How it should read: a thoughtful teacher writing plain, warm, correct English in the first person. 200 to 400 words, 4 or 5 paragraphs: who I am to this student; what they are best at with the story; how they compare; how they treat others and how they have grown; a short recommendation as strong as the answers allow. With short answers write a shorter letter, never padding. No clichés ("without a doubt", "shining star", "it is my great pleasure"), no lists, no headings. Leave out the date, the address, the greeting, the closing and the signature: the school's letterhead adds them.

If the story is missing or only general ("he always helps, he is active") with no single real event, do NOT write the letter: give "letter": "" and ask for what is missing. Otherwise write it, and use "asks" only for at most 2 details that would make it clearly better.
${mode === "change" ? `
You get the present letter and the teacher's wish. Change only what the wish asks for and leave every other sentence as it is. A new fact in the wish counts as said by the teacher.
` : ""}
Reply with ONE JSON object and nothing else (no markdown fences):
{"letter": "the English letter, paragraphs separated by \\n\\n", "back": "${tr}; the same number of paragraphs, separated by \\n\\n", "asks": [{"q": "known" | "best" | "story" | "peers" | "people" | "growth", "text": "one short, friendly question to the teacher in ${L1}"}]}`;
}
export function letterText(f: { mode: string; answers: Record<string, string>; grade?: number | null; subject?: string | null; body?: string | null; wish?: string }, parts: string[]): string {
  const a = f.answers || {}, h = (s: unknown) => hideName(String(s ?? ""), parts);
  if (f.mode === "back") return `<letter>\n${h(f.body)}\n</letter>`;
  const out = [`Pronoun: ${a.pron === "she" ? "she / her" : "he / him"}`, f.grade ? `Student's grade now: ${f.grade}` : "", f.subject ? `Subject the teacher teaches (school record): ${f.subject}` : "",
    "School: Kegeyli District Specialized School (exact and natural sciences)", "", "<answers>"];
  for (const k of Object.keys(LH_Q)) out.push(`[${k}] ${LH_Q[k]}`, a[k] ? h(a[k]) : "(no answer)", "");
  out.push("</answers>");
  if (f.mode === "change") out.push("", "<letter>", h(f.body), "</letter>", "", "<wish>", h(f.wish), "</wish>");
  return out.filter((x, i) => x || i > 3).join("\n");
}
export function cleanLetter(raw: string, mode: string): { letter: string; back: string; asks: { q: string; text: string }[] } | null {
  const t = String(raw || ""), a = t.indexOf("{"), z = t.lastIndexOf("}");
  if (a < 0 || z <= a) return null;
  let j: Record<string, unknown>;
  try { j = JSON.parse(t.slice(a, z + 1)); } catch { return null; }
  const par = (x: unknown, n: number) => (typeof x === "string" ? x.replace(/\r/g, "").replace(/[ \t]+/g, " ").split(/\n\s*\n/).map((p) => p.replace(/\s*\n\s*/g, " ").trim()).filter(Boolean).join("\n\n").slice(0, n) : "");
  const back = par(j.back, 11000);
  if (mode === "back") return back ? { letter: "", back, asks: [] } : null;
  const letter = par(j.letter, 7500);
  const asks = (Array.isArray(j.asks) ? j.asks : []).map((x) => ({ q: x?.q in LH_Q ? x.q : "story", text: typeof x?.text === "string" ? x.text.replace(/\s+/g, " ").trim().slice(0, 400) : "" }))
    .filter((x) => x.text).slice(0, letter ? 2 : 4);
  if (letter ? !back : !asks.length || mode === "change") return null;   // never a letter the teacher cannot read
  return { letter, back: letter ? back : "", asks };
}
// <<< letter helper

const out = (req: Request, body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...cors(req), "Content-Type": "application/json" } });
const REASONS = ["no answers", "no letter", "letter closed", "bad kind", "not allowed", "day limit", "month limit", "busy"];

async function ask(model: string, text: string, sys: string) {
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), CALL_MS);
  try {
    const r = await fetch(API, {
      method: "POST", signal: ctl.signal,
      headers: { "x-api-key": env("ANTHROPIC_API_KEY"), "anthropic-version": "2023-06-01", "content-type": "application/json" },
      body: JSON.stringify({ model, max_tokens: 8000, system: sys, messages: [{ role: "user", content: text }] }),
    });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) return { err: `api ${r.status}: ${j?.error?.message ?? ""}`.slice(0, 400) };
    return { txt: (j.content || []).map((c: { text?: string }) => c.text ?? "").join(""), stop: j.stop_reason, inTok: j.usage?.input_tokens ?? 0, outTok: j.usage?.output_tokens ?? 0 };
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
  const mode = ["draft", "change", "back"].includes(b.mode) ? b.mode as string : "", wish = typeof b.wish === "string" ? b.wish.trim().slice(0, 1500) : "";
  if (!mode || (mode === "change" && wish.length < 3)) return out(req, { ok: false, reason: "bad kind" }, 400);
  const { data: st, error } = await user.rpc("lh_begin", { p_letter: Number.isFinite(+b.letter) && b.letter ? Math.round(+b.letter) : null, p_mode: mode });
  if (error) return fail(error);
  const n = nameParts(st.name);
  const a = await ask(st.model, letterText({ mode, answers: st.answers, grade: st.grade, subject: st.subject, body: st.body, wish }, n.parts), letterSystem(mode, st.lang));
  const c = a.txt ? cleanLetter(a.txt, mode) : null;
  const res = c && { letter: showName(c.letter, n), back: showName(c.back, n), asks: c.asks.map((x) => ({ ...x, text: showName(x.text, n) })) };
  const err = a.err ?? (res ? null : `unreadable answer (${a.stop})`);   // the text itself is confidential: not kept in the log
  const { data: fin } = await db.rpc("lh_finish", { p_id: st.id, p_result: res, p_in: a.inTok ?? 0, p_out: a.outTok ?? 0, p_err: err });
  if (!res) return out(req, { ok: false, reason: "ai" }, 502);
  if (!fin?.ok) return out(req, { ok: false, reason: "changed meanwhile" }, 409);
  return out(req, { ok: true, wrote: !!res.letter || mode === "back" });
});
