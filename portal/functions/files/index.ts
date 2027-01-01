// Supabase Edge Function "files": uploads/downloads/deletes for Cloudflare R2, with access checks from Supabase.
// Deployed to project kegeyli-portal. This copy is kept in the repo for reference only (the site does not run it).
// Actions (POST JSON): sign-upload, confirm, sign-download, cert-download, delete, list.
// Task files (purpose task / task-report) open only for the people on the task, managers and admins (sql/20).
// Secrets needed: R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_PUBLIC_URL.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";
import { AwsClient } from "npm:aws4fetch@1.0.20";

const env = (k: string, d?: string) => Deno.env.get(k) ?? d ?? "";
const ACCOUNT = env("R2_ACCOUNT_ID");
const BUCKETS: Record<string, string> = {
  public: env("R2_PUBLIC_BUCKET", "kegeyli-public"),
  private: env("R2_PRIVATE_BUCKET", "kegeyli-private"),
};
// files.kegeyliqm.uz does not exist yet (DNS at ahost.uz), so the default is the bucket's public r2.dev address (sql/65).
const PUBLIC_URL = env("R2_PUBLIC_URL", "https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev").replace(/\/$/, "");

const MB = 1024 * 1024;
const LIMIT = { staff: 200 * MB, student: 20 * MB };
const ALLOWED_EXT = new Set([
  "jpg", "jpeg", "png", "webp", "gif", "heic", "pdf", "doc", "docx", "xls", "xlsx",
  "ppt", "pptx", "txt", "csv", "zip", "mp3", "m4a", "wav", "mp4", "mov", "webm",
]);
// Private files in these folders can be opened by every approved member (lesson and homework materials).
const MEMBER_READ = new Set(["lessons", "assignments"]);
// Only teachers and admins may upload into these folders.
// "exam-certs": certificate files that head teachers/admins attach to a student; "certificates": personal (staff) certificates.
// "task", "task-report": assignment planner files (sql/20).
const STAFF_UPLOAD = new Set(["lessons", "assignments", "site", "news", "gallery", "documents", "exam-certs", "certificates", "task", "task-report", "observe"]);
// Student documents (sql/35: spravka, mandat, kvota, application papers, certificate scans): private only,
// uploaded and opened by admins only (the uploader too), never public.
const ADMIN_ONLY = new Set(["student-docs"]);
// Assignment planner files (sql/20): only the people on the task and the managers may open them.
const TASK_FILES = new Set(["task", "task-report"]);
// Lesson observation photos (sql/54): only the uploader, admins, observers (obs_staff) and the observed teacher open them.
const OBS_FILES = new Set(["observe"]);
// Portfolio proofs (sql/93): private; only the uploader and the people who may see that entry open them.
const PORT_FILES = new Set(["portfolio"]);
// Signed copies of orders (sql/107): private; who may upload and open them is decided by the database function ord_file().
const ORDER_FILES = new Set(["orders"]);
// Certificates sent in by students (sql/205): private; only the sender and admins open them. cu_file() says who may upload.
// After approval the file gets purpose "exam-certs" and is opened through cert-download like every other certificate.
const CERT_UP = new Set(["cert-upload"]);
const CERT_UP_MAX = 10 * MB;
// Voice recordings (sql/216): private. vo_file() says who may upload and open: the reader, and signed readers who check it; not other staff or admins.
const VOICE = "voice";
// What the file really is, by its first bytes: the name and the type sent by the browser prove nothing.
function sniff(b: Uint8Array): { ext: string; mime: string } | null {
  if (b[0] === 0x25 && b[1] === 0x50 && b[2] === 0x44 && b[3] === 0x46 && b[4] === 0x2d) return { ext: "pdf", mime: "application/pdf" };
  if (b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff) return { ext: "jpg", mime: "image/jpeg" };
  if (b[0] === 0x89 && b[1] === 0x50 && b[2] === 0x4e && b[3] === 0x47 && b[4] === 0x0d && b[5] === 0x0a) return { ext: "png", mime: "image/png" };
  return null;
}
// Documents a programme student sends (sql/201): private; only the sender and admins open them. Role "dastur" may use this folder and nothing else.
const SENT = "md-sent";
const DASTUR_CAN = new Set(["sign-upload", "confirm", "sign-download", "delete"]);
async function sentRule(fn: "md_can_send" | "md_sent_used", args: Record<string, string>): Promise<boolean> {
  const { data, error } = await admin.rpc(fn, args);
  if (error) throw error;
  return data === true;
}

// Can this person open a task file? Owner, admin, managers (director and deputies), or someone on that task.
async function canReadTaskFile(fileId: string, me: string, role: string): Promise<boolean> {
  if (role === "admin") return true;
  const { data: t } = await admin.from("teachers").select("can_assign_tasks").eq("profile_id", me).maybeSingle();
  if (t?.can_assign_tasks) return true;
  const path = JSON.stringify([{ path: "r2:" + fileId }]);
  // task attachment: any person on the task
  const { data: tasks } = await admin.from("staff_tasks").select("id").contains("files", path).limit(20);
  for (const task of tasks ?? []) {
    const { data: a } = await admin.from("staff_task_assignees").select("id")
      .eq("task_id", task.id).eq("assignee", me).neq("status", "removed").maybeSingle();
    if (a) return true;
  }
  return false;
}

// Can this person open a lesson observation photo? Admin, an observer, or the teacher of an observation that uses it.
async function canReadObsFile(fileId: string, me: string, role: string): Promise<boolean> {
  if (role === "admin") return true;
  const { data: o } = await admin.from("obs_staff").select("profile_id").eq("profile_id", me).maybeSingle();
  if (o) return true;
  const { data: rows } = await admin.from("lesson_observations").select("teacher_slug").contains("photos", [fileId]).limit(5);
  if (!rows?.length) return false;
  const { data: t } = await admin.from("teachers").select("slug").eq("profile_id", me).in("slug", rows.map((r) => r.teacher_slug)).limit(1);
  return !!t?.length;
}

// Can this person open a portfolio proof? Admin, the pupil, the class teacher, the counsellor, or the teacher named on the entry.
// The same rule as the read policy on portfolio_items.
async function canReadPortFile(fileId: string, me: string, role: string): Promise<boolean> {
  if (role === "admin") return true;
  const { data: it } = await admin.from("portfolio_items").select("confirmer_id, students(profile_id, current_class_id)").eq("proof_file", fileId).limit(1).maybeSingle();
  if (!it) return false;
  const st: any = Array.isArray(it.students) ? it.students[0] : it.students;
  if (st?.profile_id === me) return true;
  if (role !== "teacher") return false;
  if (it.confirmer_id === me) return true;
  const { data: c } = await admin.from("cns_staff").select("profile_id").eq("profile_id", me).maybeSingle();
  if (c) return true;
  if (!st?.current_class_id) return false;
  const { data: h } = await admin.from("teacher_classes").select("class_id").eq("profile_id", me).eq("class_id", st.current_class_id).eq("role", "head").limit(1);
  return !!h?.length;
}

async function orderFile(me: string, fileId: string | null): Promise<{ upload?: boolean; open?: boolean; used?: boolean }> {
  const { data, error } = await admin.rpc("ord_file", { p_user: me, p_file: fileId });
  if (error) throw error;
  return data ?? {};
}

async function certUpFile(me: string, fileId: string | null): Promise<{ upload?: boolean; open?: boolean; used?: boolean }> {
  const { data, error } = await admin.rpc("cu_file", { p_user: me, p_file: fileId });
  if (error) throw error;
  return data ?? {};
}

async function voiceFile(me: string, fileId: string | null): Promise<{ upload?: boolean; open?: boolean; used?: boolean }> {
  const { data, error } = await admin.rpc("vo_file", { p_user: me, p_file: fileId });
  if (error) throw error;
  return data ?? {};
}

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json" } });

// Server key: prefer the new secret keys, fall back to the legacy service role key.
function serverKey(): string {
  try {
    const keys = JSON.parse(env("SUPABASE_SECRET_KEYS", "{}"));
    const v = keys.default ?? Object.values(keys)[0];
    if (typeof v === "string" && v) return v;
  } catch { /* ignore */ }
  return env("SUPABASE_SERVICE_ROLE_KEY");
}
const admin = createClient(env("SUPABASE_URL"), serverKey(), { auth: { persistSession: false, autoRefreshToken: false } });
const r2 = new AwsClient({
  accessKeyId: env("R2_ACCESS_KEY_ID"),
  secretAccessKey: env("R2_SECRET_ACCESS_KEY"),
  service: "s3",
  region: "auto",
});
const objUrl = (vis: string, key: string) =>
  `https://${ACCOUNT}.r2.cloudflarestorage.com/${BUCKETS[vis]}/${key.split("/").map(encodeURIComponent).join("/")}`;

async function presign(method: string, vis: string, key: string, seconds: number, headers: Record<string, string> = {}, query: Record<string, string> = {}) {
  const u = new URL(objUrl(vis, key));
  for (const [k, v] of Object.entries(query)) u.searchParams.set(k, v);
  u.searchParams.set("X-Amz-Expires", String(seconds));
  const signed = await r2.sign(new Request(u, { method, headers }), { aws: { signQuery: true } });
  return signed.url;
}

function safeName(n: string) {
  return n.normalize("NFKD").replace(/[^\w.\-]+/g, "_").replace(/_+/g, "_").slice(-80) || "file";
}
// Content-Disposition that keeps non-Latin names (Karakalpak, Russian) intact
function disposition(name: string, download: boolean) {
  const ascii = safeName(name).replace(/"/g, "");
  return `${download ? "attachment" : "inline"}; filename="${ascii}"; filename*=UTF-8''${encodeURIComponent(name)}`;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "method" }, 405);
  if (!ACCOUNT || !env("R2_ACCESS_KEY_ID")) return json({ error: "R2 is not configured yet" }, 503);

  // Who is calling?
  const token = (req.headers.get("Authorization") ?? "").replace(/^Bearer /, "");
  const { data: u } = await admin.auth.getUser(token);
  if (!u?.user) return json({ error: "not signed in" }, 401);
  const { data: prof, error: profErr } = await admin.from("profiles").select("id, role, muted_until").eq("id", u.user.id).maybeSingle();
  if (profErr) { console.error("profile lookup failed", profErr); return json({ error: "profile lookup failed" }, 500); }
  const role = prof?.role ?? "pending";
  if (!["student", "teacher", "admin", "dastur"].includes(role)) return json({ error: "account not approved" }, 403);
  const staff = role === "teacher" || role === "admin";

  let body: any;
  try { body = await req.json(); } catch { return json({ error: "bad json" }, 400); }

  try {
    if (role === "dastur") {
      if (!DASTUR_CAN.has(body.action)) return json({ error: "forbidden" }, 403);
      if (body.action === "sign-upload") { if (body.purpose !== SENT) return json({ error: "forbidden" }, 403); }
      else {
        const { data: own } = await admin.from("files").select("owner_id, purpose").eq("id", body.id).maybeSingle();
        if (!own || own.owner_id !== prof!.id || own.purpose !== SENT) return json({ error: "not found" }, 404);
      }
    }
    switch (body.action) {
      case "sign-upload": {
        if (prof!.muted_until && new Date(prof!.muted_until) > new Date()) return json({ error: "muted" }, 403);
        const name = String(body.name ?? "").trim();
        const mime = String(body.mime || "application/octet-stream").slice(0, 100);
        const size = Number(body.size ?? 0);
        const vis = body.visibility === "public" ? "public" : "private";
        const purpose = /^[a-z0-9-]{2,30}$/.test(body.purpose ?? "") ? body.purpose : "general";
        const ext = name.split(".").pop()?.toLowerCase() ?? "";
        if (!name || !ALLOWED_EXT.has(ext)) return json({ error: "file type not allowed" }, 400);
        // blog pictures: any member may upload a public picture (max 8 MB) for a post; posts go public only after approval
        const blogPic = purpose === "blog" && /^image\/(jpeg|png|webp|gif)$/.test(mime) && ["jpg", "jpeg", "png", "webp", "gif"].includes(ext) && size <= 8 * MB;
        if (purpose === "blog" && !blogPic) return json({ error: "blog: pictures only (JPG, PNG, WebP, GIF), max 8 MB" }, 400);
        if (vis === "public" && !staff && !blogPic) return json({ error: "only staff can publish public files" }, 403);
        if (STAFF_UPLOAD.has(purpose) && !staff) return json({ error: "only staff can upload here" }, 403);
        if (ADMIN_ONLY.has(purpose) && (role !== "admin" || vis === "public")) return json({ error: "only admins can upload here" }, 403);
        if (OBS_FILES.has(purpose) && (vis === "public" || !/^image\/(jpeg|png|webp)$/.test(mime) || size > 8 * MB)) return json({ error: "observe: private pictures only (JPG, PNG, WebP), max 8 MB" }, 400);
        if (PORT_FILES.has(purpose) && (vis === "public" || !/^(application\/pdf|image\/(jpeg|png|webp|heic))$/.test(mime) || size > 20 * MB)) return json({ error: "portfolio: private PDF or picture only, max 20 MB" }, 400);
        if (ORDER_FILES.has(purpose)) {
          if (vis === "public" || !/^(application\/pdf|image\/(jpeg|png|webp))$/.test(mime) || size > 20 * MB) return json({ error: "orders: private PDF or picture only, max 20 MB" }, 400);
          if (!(await orderFile(prof!.id, null)).upload) return json({ error: "forbidden" }, 403);
        }
        if (CERT_UP.has(purpose)) {
          if (vis === "public" || !/^(application\/pdf|image\/(jpeg|png))$/.test(mime) || !["pdf", "jpg", "jpeg", "png"].includes(ext) || size > CERT_UP_MAX) return json({ error: "certificate: PDF, JPG or PNG only, max 10 MB" }, 400);
          if (!(await certUpFile(prof!.id, null)).upload) return json({ error: "certificate upload not allowed" }, 403);
        }
        if (purpose === VOICE) {
          if (vis === "public" || mime !== "audio/wav" || ext !== "wav" || size > 12 * MB) return json({ error: "voice: private WAV only, max 12 MB" }, 400);
          if (!(await voiceFile(prof!.id, null)).upload) return json({ error: "forbidden" }, 403);
        }
        if (purpose === SENT) {
          if (vis === "public" || !/^(application\/pdf|image\/(jpeg|png|webp|heic))$/.test(mime) || size > 20 * MB) return json({ error: "private PDF or picture only, max 20 MB" }, 400);
          if (!(await sentRule("md_can_send", { p_user: prof!.id }))) return json({ error: "too many files, or not a programme student" }, 403);
        }
        const limit = staff ? LIMIT.staff : LIMIT.student;
        if (!(size > 0) || size > limit) return json({ error: `file too large (max ${limit / MB} MB)` }, 400);

        const d = new Date();
        const key = `${purpose}/${d.getUTCFullYear()}/${String(d.getUTCMonth() + 1).padStart(2, "0")}/${crypto.randomUUID()}-${safeName(name)}`;
        const { data: row, error } = await admin.from("files")
          .insert({ visibility: vis, key, name: name.slice(0, 200), mime, size, purpose, owner_id: prof!.id })
          .select("id").single();
        if (error) throw error;
        const upload_url = await presign("PUT", vis, key, 900, { "content-type": mime });
        return json({ id: row.id, upload_url, headers: { "Content-Type": mime }, public_url: vis === "public" ? `${PUBLIC_URL}/${key}` : null });
      }

      case "confirm": {
        const { data: f } = await admin.from("files").select("*").eq("id", body.id).single();
        if (!f || f.owner_id !== prof!.id) return json({ error: "not found" }, 404);
        const head = await r2.fetch(objUrl(f.visibility, f.key), { method: "HEAD" });
        if (!head.ok) return json({ error: "upload not found in storage" }, 409);
        const real = Number(head.headers.get("content-length") ?? 0);
        if (CERT_UP.has(f.purpose)) {
          if (f.status === "ready") return json({ id: f.id, status: "ready", public_url: null });
          const drop = async (error: string) => {
            await r2.fetch(objUrl("private", f.key), { method: "DELETE" });
            await admin.from("files").delete().eq("id", f.id);
            return json({ error }, 400);
          };
          if (!(real > 0) || real > CERT_UP_MAX) return await drop("file too large");
          const got = await r2.fetch(objUrl("private", f.key));
          if (!got.ok) return json({ error: "upload not found in storage" }, 409);
          const bytes = new Uint8Array(await got.arrayBuffer());
          const kind = sniff(bytes);
          if (!kind || bytes.length > CERT_UP_MAX) return await drop("certificate: this is not a PDF, JPG or PNG");
          // The upload link works for 15 minutes. The checked bytes move to a new address that the link cannot reach,
          // so the file an administrator looks at is the file that is approved.
          const sentTo = f.key, key = sentTo.replace(/[^/]+$/, `${crypto.randomUUID()}.${kind.ext}`);
          const put = await r2.fetch(objUrl("private", key), { method: "PUT", headers: { "content-type": kind.mime }, body: bytes });
          if (!put.ok) return json({ error: "storage write failed" }, 502);
          const name = `${f.name.replace(/\.[^.]*$/, "")}.${kind.ext}`;
          const { error } = await admin.from("files").update({ status: "ready", size: bytes.length, key, mime: kind.mime, name }).eq("id", f.id);
          if (error) throw error;
          await r2.fetch(objUrl("private", sentTo), { method: "DELETE" });
          return json({ id: f.id, status: "ready", public_url: null });
        }
        const limit = staff ? LIMIT.staff : LIMIT.student;
        if (real > limit) {
          await r2.fetch(objUrl(f.visibility, f.key), { method: "DELETE" });
          await admin.from("files").delete().eq("id", f.id);
          return json({ error: "file too large" }, 400);
        }
        await admin.from("files").update({ status: "ready", size: real }).eq("id", f.id);
        return json({ id: f.id, status: "ready", public_url: f.visibility === "public" ? `${PUBLIC_URL}/${f.key}` : null });
      }

      case "sign-download": {
        const { data: f } = await admin.from("files").select("*").eq("id", body.id).single();
        if (!f || f.status !== "ready") return json({ error: "not found" }, 404);
        if (f.visibility === "public" && !body.download) return json({ url: `${PUBLIC_URL}/${f.key}` });
        const canRead = ADMIN_ONLY.has(f.purpose) || f.purpose === SENT
          ? f.owner_id === prof!.id || role === "admin"
          : TASK_FILES.has(f.purpose)
          ? f.owner_id === prof!.id || await canReadTaskFile(f.id, prof!.id, role)
          : OBS_FILES.has(f.purpose)
          ? f.owner_id === prof!.id || await canReadObsFile(f.id, prof!.id, role)
          : PORT_FILES.has(f.purpose)
          ? f.owner_id === prof!.id || await canReadPortFile(f.id, prof!.id, role)
          : ORDER_FILES.has(f.purpose)
          ? !!(await orderFile(prof!.id, f.id)).open
          : CERT_UP.has(f.purpose)
          ? !!(await certUpFile(prof!.id, f.id)).open
          : f.purpose === VOICE
          ? !!(await voiceFile(prof!.id, f.id)).open
          : f.visibility === "public" || f.owner_id === prof!.id || staff || MEMBER_READ.has(f.purpose);
        if (!canRead) return json({ error: "forbidden" }, 403);
        const url = await presign("GET", f.visibility, f.key, 600, {}, {
          "response-content-disposition": disposition(f.name, !!body.download),
          "response-content-type": f.mime || "application/octet-stream",
        });
        return json({ url, expires_in: 600 });
      }

      case "cert-download": {
        // Original exam certificate PDF (student_exam_certificates.file_key, private bucket).
        // Allowed: teachers and admins, or the student whose record it is (students.profile_id = caller).
        const id = Number(body.cert_id);
        if (!Number.isInteger(id)) return json({ error: "bad id" }, 400);
        const { data: c } = await admin.from("student_exam_certificates")
          .select("id, subject, cert_type, file_key, file_id, students(full_name, profile_id)").eq("id", id).maybeSingle();
        if (!c || (!c.file_key && !c.file_id)) return json({ error: "not found" }, 404);
        const st: any = Array.isArray(c.students) ? c.students[0] : c.students;
        if (!staff && st?.profile_id !== prof!.id) return json({ error: "forbidden" }, 403);
        // Imported from Eduerp: file_key. Added by a teacher in the portal: file_id -> files (purpose exam-certs).
        let key = c.file_key as string | null, mime = "application/pdf", ext = "pdf";
        if (!key) {
          const { data: f } = await admin.from("files").select("key, mime, name, status, purpose, visibility").eq("id", c.file_id).maybeSingle();
          if (!f || f.status !== "ready" || f.purpose !== "exam-certs" || f.visibility !== "private") return json({ error: "not found" }, 404);
          key = f.key; mime = f.mime || "application/octet-stream"; ext = (f.name.split(".").pop() || "pdf").toLowerCase();
        }
        const kind = /SAT/.test(c.cert_type ?? "") ? "SAT" : /IELTS/.test(c.cert_type ?? "") ? "IELTS" : "Sertifikat";
        const name = `${st?.full_name ?? "student"} - ${kind} - ${c.subject ?? ""}.${ext}`.replace(/\s+/g, " ");
        const url = await presign("GET", "private", key!, 300, {}, {
          "response-content-disposition": disposition(name, !!body.download),
          "response-content-type": mime,
        });
        return json({ url, expires_in: 300 });
      }

      case "delete": {
        const { data: f } = await admin.from("files").select("*").eq("id", body.id).single();
        if (!f) return json({ error: "not found" }, 404);
        if (f.owner_id !== prof!.id && role !== "admin") return json({ error: "forbidden" }, 403);
        if (TASK_FILES.has(f.purpose) && role !== "admin") {
          // A report that was handed in is part of the school's records: it cannot be deleted afterwards.
          const { data: used } = await admin.from("staff_task_assignees").select("id")
            .contains("report_files", JSON.stringify([{ path: "r2:" + f.id }]))
            .in("status", ["submitted", "approved"]).limit(1);
          if (used?.length) return json({ error: "this file is part of a handed-in report" }, 409);
        }
        // A document that was sent has a line in the database: the student takes the line back first.
        if (f.purpose === SENT && role !== "admin" && await sentRule("md_sent_used", { p_file: f.id })) return json({ error: "this document was sent" }, 409);
        // The signed copy of an order is kept, whoever asks.
        if (ORDER_FILES.has(f.purpose) && (await orderFile(prof!.id, f.id)).used) return json({ error: "this file is the signed copy of an order" }, 409);
        // A certificate that waits for an answer is taken back first (cu_withdraw), so an administrator never sees an empty upload.
        if (CERT_UP.has(f.purpose) && (await certUpFile(prof!.id, f.id)).used) return json({ error: "this certificate is waiting for an answer" }, 409);
        // A recording is taken out of the recorder first (vo_desk delete), so no line stays without its sound.
        if (f.purpose === VOICE && (f.owner_id !== prof!.id || (await voiceFile(prof!.id, f.id)).used)) return json({ error: "this recording is in use" }, 409);
        const del = await r2.fetch(objUrl(f.visibility, f.key), { method: "DELETE" });
        if (!del.ok && del.status !== 404) return json({ error: "storage delete failed" }, 502);
        await admin.from("files").delete().eq("id", f.id);
        return json({ deleted: f.id });
      }

      case "list": {
        // Staff see every file; students see their own. Optional filters: purpose, visibility, mine.
        let q = admin.from("files").select("id, name, mime, size, visibility, purpose, status, owner_id, created_at, key")
          .eq("status", "ready").order("created_at", { ascending: false }).limit(Math.min(Number(body.limit) || 200, 500));
        if (!staff || body.mine) q = q.eq("owner_id", prof!.id);
        else if (role !== "admin") q = q.or(`owner_id.eq.${prof!.id},purpose.not.in.(task,task-report,observe,portfolio,md-sent,student-docs,orders,cert-upload,voice)`);
        else q = q.or(`owner_id.eq.${prof!.id},purpose.not.in.(orders,voice)`);   // staff orders are not for every admin
        if (typeof body.purpose === "string" && body.purpose) q = q.eq("purpose", body.purpose);
        if (body.visibility === "public" || body.visibility === "private") q = q.eq("visibility", body.visibility);
        const { data: rows, error } = await q;
        if (error) throw error;
        const ids = [...new Set((rows ?? []).map((r) => r.owner_id).filter(Boolean))];
        const names: Record<string, string> = {};
        if (ids.length) {
          const { data: ps } = await admin.from("profiles").select("id, full_name").in("id", ids);
          (ps ?? []).forEach((p) => { names[p.id] = p.full_name; });
        }
        return json({
          files: (rows ?? []).map(({ key, ...r }) => ({
            ...r, owner_name: names[r.owner_id] ?? null, mine: r.owner_id === prof!.id,
            public_url: r.visibility === "public" ? `${PUBLIC_URL}/${key}` : null,
          })),
        });
      }

      default:
        return json({ error: "unknown action" }, 400);
    }
  } catch (e) {
    console.error(e);
    return json({ error: "server error" }, 500);
  }
});
