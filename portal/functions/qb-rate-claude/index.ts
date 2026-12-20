// Supabase Edge Function "qb-rate-claude": Claude rates how hard each DTM question-bank question is (sql/172).
// Uses the Message Batches API (half price; results usually within an hour) with the ANTHROPIC_API_KEY secret the website
// assistant already has, so the key never leaves Supabase. Called only through public.qb_rcl_call() (SQL Editor / pg_cron),
// which sends the secret cron_secrets 'qb_rate' in the X-Rate-Key header. Deploy with "Verify JWT" OFF (own check).
//   POST {action: "submit", n?: 100 (≤ 5000), ids?: [..], subjects?: ["ma", ..], model?: "claude-haiku-5-5"}  → one new batch
//   POST {action: "collect"}                                                          → saves every finished batch
//   POST {action: "cancel"}                                                           → cancels every running batch (collect saves what was done)
//   POST {action: "xsubmit", n?, model?} / {action: "xcollect"}: solutions for the paper tests (sql/176): Claude solves each queued
//        question and explains it; qb_xpl_save() compares with the key in the database (never trusted from here).
// Since sql/173 the AI tab card controls it: qb_rcl_start / qb_rcl_stop / qb_rcl_tick call this function, never the page.
// Question texts go only to the Anthropic API; nothing is logged.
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
const API = "https://api.anthropic.com/v1/messages/batches";
const HDR = () => ({ "x-api-key": env("ANTHROPIC_API_KEY"), "anthropic-version": "2023-06-01", "content-type": "application/json" });
const DEFAULT_MODEL = env("QB_RATE_MODEL", "claude-haiku-5-5");
const LETTERS = "ABCDEFGH";
const SUBJ: Record<string, string> = { ma: "Mathematics", fiz: "Physics", kim: "Chemistry", bio: "Biology", en: "English", tar: "History",
  geo: "Geography", ona: "Native language and literature", uzb: "Uzbek language and literature", rus: "Russian language and literature", huq: "Law" };

export const SYSTEM = `You rate the difficulty of multiple-choice questions from Uzbekistan's DTM university entrance test, taken by school leavers (grade 11).
Judge each question with this checklist:
- steps: one fact to recall or one step (easier) / several steps, calculations or rules combined (harder)
- knowledge: taught early, grades 5-8 (easier) / taught late, grades 10-11, or a fine detail (harder)
- format: a single plain fact (easier) / a list of statements to judge, matching, "which is NOT", a situation to analyse (harder)
- options: the right answer stands out (easier) / wrong options are close traps a typical student would pick (harder)
Scale, relative to real DTM questions: 1 = very easy, 2 = easy, 3 = medium, 4 = hard, 5 = very hard.
Across the whole test about 30% of questions are 1-2, 50% are 3 and 20% are 4-5.
Do not solve the question in writing. Reply with one line only: LEVEL: <1-5>`;

type Q = { id: number; subject: string; lang: string; prompt: string; options: string[]; answer: number | null; passage: string | null };
export function userText(q: Q): string {
  const opts = (q.options || []).map((o, i) => `${LETTERS[i]}) ${o}`).join("\n");
  const key = q.answer != null && q.answer >= 0 && q.answer < (q.options || []).length ? `\n\nCorrect answer: ${LETTERS[q.answer]}` : "";
  const text = q.passage ? `Reading text:\n${q.passage}\n\n` : "";
  return `Subject: ${SUBJ[q.subject] ?? q.subject} (question language: ${q.lang})\n\n${text}Question:\n${q.prompt}\n\n${opts}${key}`;
}
export function levelOf(text: string): number | null {
  const m = [...String(text || "").toUpperCase().matchAll(/LEVEL\W{0,6}([1-5])\b/g)];
  if (m.length) return +m[m.length - 1][1];
  const only = String(text || "").trim().match(/^\D*([1-5])\D*$/);
  return only ? +only[1] : null;
}

// ---------- solutions (sql/176) ----------
const LANGS: Record<string, string> = { kaa: "Karakalpak (Latin script)", uz: "Uzbek (Latin script)", ru: "Russian", en: "English" };
export function xplSystem(lang: string): string {
  return `You are a strong teacher preparing school leavers in Uzbekistan for the DTM university entrance test. Solve the multiple-choice question yourself first, then explain the solution for a grade 11 student.
Rules for the explanation:
- Write it in ${LANGS[lang] ?? LANGS.uz}, the language of the question. Keep terms the way school textbooks in that language write them.
- 2 to 6 short sentences. For a calculation, give the steps with the numbers; formulas may use LaTeX between single $ signs, e.g. $v = s/t$.
- NEVER name an option by its letter (the options are shuffled on the printed paper). Name the right option by its content, e.g. "the right answer is 12 m/s".
- Say briefly why a tempting wrong option is wrong when that helps.
Do not trust the given key blindly: if you believe the key is wrong, say so with "sure": true and give your own answer.
Reply with ONE JSON object and nothing else: {"answer": "A" | "B" | "C" | "D", "sure": true | false, "explain": "..."}`;
}
export function xplUser(q: Q): string {
  const opts = (q.options || []).map((o, i) => `${LETTERS[i]}) ${o}`).join("\n");
  const text = q.passage ? `Reading text:\n${q.passage}\n\n` : "";
  return `Subject: ${SUBJ[q.subject] ?? q.subject}\n\n${text}Question:\n${q.prompt}\n\n${opts}\n\nThe answer key says: ${LETTERS[q.answer ?? 0]}`;
}
export function xplParse(text: string): { a: number | null; sure: boolean; t: string | null } {
  const s = String(text || ""), i = s.indexOf("{"), j = s.lastIndexOf("}");
  try {
    const o = JSON.parse(s.slice(i, j + 1)), a = "ABCD".indexOf(String(o.answer ?? "").trim().toUpperCase().slice(0, 1));
    const t = typeof o.explain === "string" ? o.explain.trim().slice(0, 3000) : "";
    return { a: a >= 0 ? a : null, sure: o.sure === true, t: t || null };
  } catch { return { a: null, sure: false, t: null }; }
}
async function xsubmit(b: { n?: number; model?: string }) {
  const n = Math.min(Math.max(+(b.n ?? 100) || 100, 1), 5000), model = /^[a-z0-9.-]{3,60}$/.test(b.model ?? "") ? b.model! : "claude-sonnet-5-5";
  const { data: qs, error } = await db.rpc("qb_xpl_pick", { p_n: n });
  if (error) throw error;
  if (!qs?.length) return { ok: true, sent: 0 };
  const requests = (qs as Q[]).map((q) => ({ custom_id: `x${q.id}`, params: { model, max_tokens: 4000, system: xplSystem(q.lang),
    messages: [{ role: "user", content: xplUser(q) }] } }));
  const r = await fetch(API, { method: "POST", headers: HDR(), body: JSON.stringify({ requests }) });
  const j = await r.json();
  if (!r.ok) return { ok: false, status: r.status, error: j?.error?.message ?? "api error" };
  const { error: e2 } = await db.rpc("qb_xpl_open", { p_batch: j.id, p_model: model, p_ids: (qs as Q[]).map((q) => q.id) });
  if (e2) throw e2;
  return { ok: true, batch: j.id, sent: qs.length, model };
}
async function xcollect() {
  const { data: open, error } = await db.rpc("qb_xpl_open_batches");
  if (error) throw error;
  const done: unknown[] = [];
  for (const id of (open as string[]) ?? []) {
    const s = await (await fetch(`${API}/${id}`, { headers: HDR() })).json();
    if (s.processing_status !== "ended") { done.push({ id, status: s.processing_status ?? s?.error?.message }); continue; }
    const res = await fetch(s.results_url, { headers: HDR() });
    const rows: { q: number; a: number | null; sure: boolean; t: string | null }[] = [];
    let inTok = 0, outTok = 0, note: string | null = null, model = "";
    for (const line of (await res.text()).split("\n")) {
      if (!line.trim()) continue;
      const x = JSON.parse(line), q = +String(x.custom_id).slice(1);
      if (x.result?.type !== "succeeded") { note ??= `${x.result?.type}: ${x.result?.error?.error?.message ?? ""}`.slice(0, 400); continue; }
      const m = x.result.message; model ||= m.model ?? "";
      inTok += m.usage?.input_tokens ?? 0; outTok += m.usage?.output_tokens ?? 0;
      const p = xplParse((m.content || []).map((c: { text?: string }) => c.text ?? "").join(""));
      if (p.a == null && !p.t) { note ??= `unreadable (${m.stop_reason})`; continue; }
      rows.push({ q, ...p });
    }
    const { data: saved, error: e2 } = await db.rpc("qb_xpl_save", { p_batch: id, p_model: model || "claude", p_rows: rows, p_in: inTok, p_out: outTok, p_note: note });
    if (e2) throw e2;
    done.push({ id, ...saved });
  }
  return { ok: true, batches: done };
}

const out = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

async function submit(b: { n?: number; ids?: number[]; subjects?: string[]; model?: string }) {
  const n = Math.min(Math.max(+(b.n ?? 100) || 100, 1), 5000), model = /^[a-z0-9.-]{3,60}$/.test(b.model ?? "") ? b.model! : DEFAULT_MODEL;
  const subjects = Array.isArray(b.subjects) && b.subjects.length ? b.subjects.filter((x) => /^[a-z]{2,4}$/.test(x)) : null;
  const { data: qs, error } = await db.rpc("qb_rcl_pick", { p_n: n, p_ids: b.ids ?? null, p_subjects: subjects });
  if (error) throw error;
  if (!qs?.length) return { ok: true, sent: 0 };
  const requests = (qs as Q[]).map((q) => ({ custom_id: `q${q.id}`, params: { model, max_tokens: 1024, system: SYSTEM,
    messages: [{ role: "user", content: userText(q) }] } }));
  const r = await fetch(API, { method: "POST", headers: HDR(), body: JSON.stringify({ requests }) });
  const j = await r.json();
  if (!r.ok) return { ok: false, status: r.status, error: j?.error?.message ?? "api error" };
  const { error: e2 } = await db.rpc("qb_rcl_open", { p_batch: j.id, p_model: model, p_ids: (qs as Q[]).map((q) => q.id) });
  if (e2) throw e2;
  return { ok: true, batch: j.id, sent: qs.length, model };
}

async function collect() {
  const { data: open, error } = await db.rpc("qb_rcl_open_batches");
  if (error) throw error;
  const done: unknown[] = [];
  for (const id of (open as string[]) ?? []) {
    const s = await (await fetch(`${API}/${id}`, { headers: HDR() })).json();
    if (s.processing_status !== "ended") { done.push({ id, status: s.processing_status ?? s?.error?.message }); continue; }
    const res = await fetch(s.results_url, { headers: HDR() });
    const rows: { q: number; s: number | null }[] = [];
    let inTok = 0, outTok = 0, note: string | null = null;
    for (const line of (await res.text()).split("\n")) {
      if (!line.trim()) continue;
      const x = JSON.parse(line), q = +String(x.custom_id).slice(1);
      if (x.result?.type !== "succeeded") {
        note ??= `${x.result?.type}: ${x.result?.error?.error?.message ?? x.result?.error?.message ?? JSON.stringify(x.result?.error ?? {})}`.slice(0, 400);
        rows.push({ q, s: null }); continue;
      }
      const m = x.result.message;
      inTok += m.usage?.input_tokens ?? 0; outTok += m.usage?.output_tokens ?? 0;
      const txt = (m.content || []).map((c: { text?: string }) => c.text ?? "").join(""), lv = levelOf(txt);
      if (lv == null) note ??= `no level (${m.stop_reason}): ${txt}`.slice(0, 400);
      rows.push({ q, s: lv });
    }
    const { data: saved, error: e2 } = await db.rpc("qb_rcl_save", { p_batch: id, p_rows: rows, p_in: inTok, p_out: outTok, p_note: note });
    if (e2) throw e2;
    done.push({ id, ...saved, in_tok: inTok, out_tok: outTok, note });
  }
  return { ok: true, batches: done };
}

async function cancel() {
  const { data: open, error } = await db.rpc("qb_rcl_open_batches");
  if (error) throw error;
  const done: unknown[] = [];
  for (const id of (open as string[]) ?? []) {
    const r = await fetch(`${API}/${id}/cancel`, { method: "POST", headers: HDR() });
    done.push({ id, status: r.ok ? (await r.json()).processing_status : r.status });
  }
  return { ok: true, batches: done };
}

Deno.serve(async (req) => {
  if (req.method !== "POST") return out({ ok: false }, 405);
  const k = req.headers.get("X-Rate-Key");
  const { data } = await db.from("cron_secrets").select("value").eq("name", "qb_rate").maybeSingle();
  if (!k || !data?.value || data.value !== k) return out({ ok: false, reason: "key" }, 401);
  if (!env("ANTHROPIC_API_KEY")) return out({ ok: false, reason: "no ANTHROPIC_API_KEY secret" }, 500);
  try {
    const b = await req.json().catch(() => ({}));
    if (b.action === "submit") return out(await submit(b));
    if (b.action === "collect") return out(await collect());
    if (b.action === "cancel") return out(await cancel());
    if (b.action === "xsubmit") return out(await xsubmit(b));
    if (b.action === "xcollect") return out(await xcollect());
    return out({ ok: false, reason: "action" }, 400);
  } catch (e) {
    return out({ ok: false, error: String((e as Error)?.message ?? e).slice(0, 300) }, 500);
  }
});
