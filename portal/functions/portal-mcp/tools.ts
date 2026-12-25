// Read-only tools of the Kegeyli school portal connector. Every query runs as the signed-in person (Row Level Security).
import { McpServer } from "npm:@modelcontextprotocol/server@2.6.0";
import { z } from "npm:zod@4.3.6";

// deno-lint-ignore no-explicit-any
type Any = any;
/** Only reading is possible: these are the only tables and columns the tools can reach. */
const READ: Record<string, string> = {
  profiles: "role",
  classes: "id,name,grade",
  students: "id,full_name,status,classes(name,grade)",
  student_exam_certificates: "id,subject,cert_type,scope,level,result,valid_from,valid_to,eduerp_status,students!inner(id,full_name,status,classes(name,grade))",
  pj_students: "piima_id,student_id,full_name,classes(name,grade)",
  pj_marks: "lesson_id,piima_student_id,excused,pj_lessons!inner(date,lesson_no,pj_journals!inner(subject,class_name,classes(grade)))",
};
export interface Reader {
  from(table: string): { select(cols: string): Any };
  rpc(fn: string, args: Record<string, unknown>, opts: { get: true }): Any;
}
const PAGE = 1000, MAX_ROWS = 20000;

export class UserError extends Error {}
const read = (db: Reader, t: keyof typeof READ) => db.from(t).select(READ[t]);
async function all(make: () => Any): Promise<Any[]> {
  const out: Any[] = [];
  for (let i = 0; ; i += PAGE) {
    const { data, error } = await make().range(i, i + PAGE - 1);
    if (error) throw new Error(error.message);
    out.push(...data);
    if (data.length < PAGE) return out;
    if (out.length >= MAX_ROWS) throw new UserError("Too much data. Ask for fewer days or one class.");
  }
}
/** Tashkent date, YYYY-MM-DD */
export const today = (now = new Date()) => new Date(now.getTime() + 5 * 3600e3).toISOString().slice(0, 10);
const days = (a: string, b: string) => Math.round((Date.parse(b) - Date.parse(a)) / 864e5);
const cls = (s?: string) => s?.trim().toUpperCase().replace(/^(\d+)\s*-?\s*([A-Z])$/, "$1-$2");
const byName = (a: Any, b: Any) => (a.grade ?? 0) - (b.grade ?? 0) || String(a.class).localeCompare(String(b.class)) || a.name.localeCompare(b.name);
const low = (s: unknown) => String(s ?? "").toLowerCase().replace(/[ʻʼ’‘`']/g, "'");

export const KINDS: Record<string, { label: string; test: (c: Any) => boolean }> = {
  ielts: { label: "IELTS", test: (c) => /ielts/i.test(c.cert_type ?? "") },
  sat: { label: "SAT", test: (c) => /\bSAT\b/.test(c.cert_type ?? "") },
  cefr_english: { label: "National CEFR English", test: (c) => c.scope === "national" && low(c.subject) === "ingliz tili" },
  english: { label: "English (IELTS or national CEFR)", test: (c) => low(c.subject) === "ingliz tili" },
  turkish: { label: "Turkish", test: (c) => low(c.subject).startsWith("turk tili") },
  maths: { label: "Maths", test: (c) => low(c.subject) === "matematika" },
  physics: { label: "Physics", test: (c) => low(c.subject) === "fizika" },
  chemistry: { label: "Chemistry", test: (c) => low(c.subject) === "kimyo" },
  biology: { label: "Biology", test: (c) => low(c.subject) === "biologiya" },
  history: { label: "History", test: (c) => low(c.subject) === "tarix" },
  geography: { label: "Geography", test: (c) => low(c.subject) === "geografiya" },
  karakalpak: { label: "Karakalpak language and literature", test: (c) => low(c.subject).startsWith("qoraqalpoq tili") },
  uzbek: { label: "Uzbek language and literature", test: (c) => low(c.subject).startsWith("ona tili") },
  russian: { label: "Russian language and literature", test: (c) => low(c.subject).startsWith("rus tili") },
};
const LEVELS = ["C", "C+", "B", "B+", "A", "A+"], CEFR = ["A1", "A2", "B1", "B2", "C1", "C2"];
const rank = (l?: string | null) => l == null ? null : CEFR.includes(l) ? [1, CEFR.indexOf(l)] : LEVELS.includes(l) ? [0, LEVELS.indexOf(l)] : null;
export function atLeast(level: string | null, min: string) {
  const a = rank(level), b = rank(min);
  return !!a && !!b && a[0] === b[0] && a[1] >= b[1];
}
const certOut = (c: Any, t: string) => ({
  certificate: c.cert_type, subject: c.subject, level: c.level, result: c.result,
  valid_from: c.valid_from, valid_to: c.valid_to, expired: !!c.valid_to && c.valid_to < t,
});

const kindE = z.enum(Object.keys(KINDS) as [string, ...string[]]);
const cl = z.string().max(10).optional().describe("One class, like 11-A");
const gr = z.number().int().min(1).max(11).optional().describe("A whole grade, like 11");
const date = z.string().regex(/^\d{4}-\d{2}-\d{2}$/).refine((d) => { const x = new Date(d + "T00:00:00Z"); return !isNaN(+x) && x.toISOString().startsWith(d); }, "Not a real date");

async function checkClass(db: Reader, c?: string) {
  if (!c) return;
  const { data, error } = await read(db, "classes");
  if (error) throw new Error(error.message);
  if (!data.some((x: Any) => x.name === c)) throw new UserError(`There is no class ${c}. Classes: ${data.map((x: Any) => x.name).join(", ")}`);
}
const inClass = (k: Any, c?: string, g?: number) => (!c || k?.name === c) && (!g || k?.grade === g);
const studying = (db: Reader) => all(() => read(db, "students").eq("status", "studying").order("id"));

export async function findStudent(db: Reader, a: { name: string }) {
  const { data: key, error: e } = await db.rpc("norm_name", { s: a.name }, { get: true });
  if (e) throw new Error(e.message);
  const words = String(key ?? "").split(" ").filter(Boolean).slice(0, 5);
  if (!words.length) throw new UserError("Give at least part of a name.");
  let q = read(db, "students");
  for (const w of words) q = q.ilike("search_key", `%${w}%`);
  const { data, error } = await q.order("full_name").limit(26);
  if (error) throw new Error(error.message);
  return {
    more: data.length > 25,
    students: data.slice(0, 25).map((s: Any) => ({ student_id: s.id, name: s.full_name, class: s.classes?.name ?? null, status: s.status })),
  };
}

export async function absences(db: Reader, a: { from?: string; to?: string; class?: string; grade?: number; student_id?: string }, t = today()) {
  const to = a.to ?? a.from ?? t, from = a.from ?? to, c = cls(a.class);
  if (from > to) throw new UserError("The first day is after the last day.");
  if (days(from, to) > 92) throw new UserError("Ask for at most 92 days at a time.");
  await checkClass(db, c);
  const ps = await all(() => { let q = read(db, "pj_students"); if (a.student_id) q = q.eq("student_id", a.student_id); return q.order("piima_id"); });
  const who = new Map(ps.map((p: Any) => [p.piima_id, p]));
  const base = { from, to, source: "PIIMA journal, marked by teachers lesson by lesson. A day with no marks may mean the journal was not filled in." };
  if (a.student_id && !ps.length) return { ...base, students: [], note: "This student is not in the journal." };
  const rows = await all(() => {
    let q = read(db, "pj_marks").eq("absent", true).gte("pj_lessons.date", from).lte("pj_lessons.date", to);
    if (c) q = q.eq("pj_lessons.pj_journals.class_name", c);
    if (a.student_id) q = q.in("piima_student_id", ps.map((p: Any) => p.piima_id));
    return q.order("lesson_id").order("piima_student_id");
  });
  const by = new Map<unknown, Any>();
  for (const r of rows) {
    const j = r.pj_lessons.pj_journals, p = who.get(r.piima_student_id);
    if (a.grade && (p?.classes?.grade ?? j.classes?.grade) !== a.grade) continue;
    const s = by.get(r.piima_student_id) ?? by.set(r.piima_student_id, {
      student_id: p?.student_id ?? null, name: p?.full_name ?? "(unknown student)", class: p?.classes?.name ?? j.class_name, grade: p?.classes?.grade ?? j.classes?.grade,
      lessons_missed: 0, excused: 0, days: new Set<string>(), lessons: [],
    }).get(r.piima_student_id);
    s.lessons_missed++; if (r.excused) s.excused++;
    s.days.add(r.pj_lessons.date);
    s.lessons.push({ date: r.pj_lessons.date, lesson: r.pj_lessons.lesson_no, subject: j.subject, excused: !!r.excused });
  }
  const list = [...by.values()].sort(byName).map(({ grade: _g, days: d, lessons, ...s }) => ({
    ...s, days: [...d].sort(),
    ...(from === to || a.student_id ? { lessons: lessons.sort((x: Any, y: Any) => x.date.localeCompare(y.date) || (x.lesson ?? 0) - (y.lesson ?? 0)).slice(0, 100) } : {}),
  }));
  return { ...base, students_absent: list.length, students: list };
}

type CertArgs = { kind: string; class?: string; grade?: number; min_score?: number; min_level?: string; include_expired?: boolean };
async function certs(db: Reader, a: CertArgs, t: string) {
  const rows = await all(() => read(db, "student_exam_certificates").eq("students.status", "studying").order("id"));
  return rows.filter((c) => KINDS[a.kind].test(c) && (a.include_expired || !c.valid_to || c.valid_to >= t)
    && inClass(c.students.classes, cls(a.class), a.grade)
    && (a.min_score == null || (c.result != null && c.result !== "" && Number(c.result) >= a.min_score))
    && (!a.min_level || atLeast(c.level, a.min_level)));
}
export async function whoHas(db: Reader, a: CertArgs, t = today()) {
  await checkClass(db, cls(a.class));
  const by = new Map<string, Any>();
  for (const c of await certs(db, a, t)) {
    const s = c.students;
    const x = by.get(s.id) ?? by.set(s.id, { student_id: s.id, name: s.full_name, class: s.classes?.name ?? null, grade: s.classes?.grade, certificates: [] }).get(s.id);
    x.certificates.push(certOut(c, t));
  }
  const list = [...by.values()].sort(byName).map(({ grade: _g, ...s }) => s);
  return { looking_for: KINDS[a.kind].label, count: list.length, students: list };
}
export async function whoLacks(db: Reader, a: CertArgs, t = today()) {
  const c = cls(a.class);
  if (!c && !a.grade) throw new UserError("Say which class or grade.");
  await checkClass(db, c);
  const have = new Set((await certs(db, a, t)).map((x) => x.students.id));
  const group = (await studying(db)).filter((s) => inClass(s.classes, c, a.grade));
  const list = group.filter((s) => !have.has(s.id)).map((s) => ({ student_id: s.id, name: s.full_name, class: s.classes?.name ?? null, grade: s.classes?.grade })).sort(byName).map(({ grade: _g, ...s }) => s);
  return { looking_for: KINDS[a.kind].label, students_in_group: group.length, without: list.length, students: list };
}
export async function studentCard(db: Reader, a: { student_id: string }, t = today()) {
  const { data: s, error } = await read(db, "students").eq("id", a.student_id).maybeSingle();
  if (error) throw new Error(error.message);
  if (!s) throw new UserError("No student with this id. Use find_student first.");
  const cs = await all(() => read(db, "student_exam_certificates").eq("student_id", a.student_id).order("id"));
  const from = new Date(Date.parse(t) - 30 * 864e5).toISOString().slice(0, 10);
  const ab = await absences(db, { student_id: a.student_id, from, to: t }, t);
  const m = ab.students[0] as Any;
  return {
    name: s.full_name, class: s.classes?.name ?? null, status: s.status, certificates: cs.map((c) => certOut(c, t)),
    absences_last_30_days: { days: m?.days ?? [], lessons_missed: m?.lessons_missed ?? 0, excused: m?.excused ?? 0, source: ab.source },
  };
}
export async function classList(db: Reader, a: { class?: string }) {
  const c = cls(a.class);
  await checkClass(db, c);
  const list = await studying(db);
  if (c) {
    const s = list.filter((x) => x.classes?.name === c).map((x) => ({ student_id: x.id, name: x.full_name })).sort((x, y) => x.name.localeCompare(y.name));
    return { class: c, count: s.length, students: s };
  }
  const n: Record<string, number> = {}, g: Record<string, number> = {};
  for (const s of list) { const k = s.classes?.name ?? "no class"; n[k] = (n[k] ?? 0) + 1; g[k] = s.classes?.grade ?? 99; }
  return { total: list.length, classes: Object.keys(n).sort((x, y) => g[x] - g[y] || x.localeCompare(y)).map((k) => ({ class: k, students: n[k] })) };
}

export function buildServer(db: Reader, userId: string) {
  const server = new McpServer({ name: "kegeyli-portal", version: "0.1.0" });
  const add = (name: string, title: string, description: string, inputSchema: Any, run: (a: Any) => Promise<unknown>) =>
    server.registerTool(name, { title, description, inputSchema, annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false } }, async (a: Any) => {
      try {
        const { data: me, error } = await read(db, "profiles").eq("id", userId).maybeSingle();
        if (error) throw new Error(error.message);
        if (!["admin", "teacher"].includes(me?.role)) throw new UserError("Only school staff can use this connector.");
        return { content: [{ type: "text" as const, text: JSON.stringify(await run(a)) }] };
      } catch (e) {
        if (!(e instanceof UserError)) console.error(name, (e as Error).message);
        return { isError: true, content: [{ type: "text" as const, text: e instanceof UserError ? e.message : "The portal could not answer. Try again in a minute." }] };
      }
    });
  const cert = {
    kind: kindE.describe("Which certificate"), class: cl, grade: gr,
    min_score: z.number().optional().describe("Lowest score, like 6.5 for IELTS or 1200 for SAT"),
    min_level: z.enum([...CEFR, ...LEVELS] as [string, ...string[]]).optional().describe("Lowest level: B2 for languages, B+ for national subject certificates"),
    include_expired: z.boolean().default(false),
  };
  add("find_student", "Find a student", "Find students by part of a name, in Latin or Cyrillic. Also finds graduates and students who left.", z.object({ name: z.string().min(2).max(100) }), (a) => findStudent(db, a));
  add("student_card", "Student summary", "Class, exam certificates and absences in the last 30 days for one student.", z.object({ student_id: z.uuid() }), (a) => studentCard(db, a));
  add("who_was_absent", "Who was absent", "Students marked absent in the journal. Default: today. At most 92 days.", z.object({ from: date.optional(), to: date.optional(), class: cl, grade: gr }), (a) => absences(db, a));
  add("who_has_certificate", "Who has a certificate", "Current students who hold a certificate, with optional lowest score or level.", z.object(cert), (a) => whoHas(db, a));
  add("who_lacks_certificate", "Who is missing a certificate", "Current students of a class or grade without a valid certificate (or below the given score or level).", z.object(cert), (a) => whoLacks(db, a));
  add("class_list", "Classes and students", "Number of students in every class, or the names in one class.", z.object({ class: cl }), (a) => classList(db, a));
  return server;
}
