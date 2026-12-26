// Supabase Edge Function "storage-monitor": how full the free services are (portal storage.html, sql/145; control.html, sql/150).
// Deployed with verify_jwt = false: it checks the caller itself.
//   POST {action: "collect"} with header X-Storage-Cron = cron_secrets 'storage'   → hourly timer (pg_cron storage-collect)
//   POST {action: "collect"} with an admin's portal token (Authorization: Bearer …) → "Refresh now" button
//   Control panel "Backups" tab (control.html, sql/153), admin token + the "backups" tool (cp_can_uid; with the 6-digit code when that rule is on):
//     {action: "backups"}            → the .dump files in kegeyli-private/db-backups/ + the last runs of db-backup.yml
//     {action: "backup_url", key}    → a download link that works for 5 minutes (written into cp_backup_log)
//     {action: "build_site"}         → starts build.yml on GitHub, so that news published in the portal (sql/207) appears in minutes, not at 00:05 (same secret)
//     {action: "backup_now"}         → starts db-backup.yml on GitHub (needs secret GH_ACTIONS_TOKEN: fine-grained, this repo, Actions: write)
// Saves one snapshot per service with sd_save(): github, supabase, r2. The Oracle server sends its own (sd_oracle_push).
// Secrets: R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY (already set for the files function).
// Optional: GITHUB_TOKEN (read-only, for private repos + higher rate limit), GITHUB_REPOS (default Alimbek26/kegeyli-site),
//           CF_API_TOKEN (Account Analytics: Read) for R2 operations this month, R2_BUCKETS (default kegeyli-public,kegeyli-private).
// Never returns or logs a secret.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";
import { AwsClient } from "npm:aws4fetch@1.0.20";

const env = (k: string, d?: string) => Deno.env.get(k) ?? d ?? "";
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
const db = createClient(env("SUPABASE_URL"), serverKey(), { auth: { persistSession: false, autoRefreshToken: false } });

const errText = (e: unknown) => String((e as Error)?.message || e).slice(0, 300);

/* ---------- GitHub ---------- */
async function gh(path: string) {
  const h: Record<string, string> = { "Accept": "application/vnd.github+json", "User-Agent": "kegeyli-storage-monitor" };
  if (env("GITHUB_TOKEN")) h["Authorization"] = "Bearer " + env("GITHUB_TOKEN");
  const r = await fetch("https://api.github.com" + path, { headers: h });
  if (!r.ok) throw new Error(`GitHub ${r.status} on ${path.split("?")[0]}`);
  return await r.json();
}
export async function github() {
  const repos = env("GITHUB_REPOS", "Alimbek26/kegeyli-site").split(",").map(s => s.trim()).filter(Boolean);
  const out: Record<string, unknown>[] = [];
  for (const full of repos) {
    const r = await gh(`/repos/${full}`);   // size is in KB
    const row: Record<string, unknown> = { name: full, private: !!r.private, bytes: (r.size || 0) * 1024, pushed_at: r.pushed_at };
    try {   // the newest published website (artifact "github-pages")
      const a = await gh(`/repos/${full}/actions/artifacts?name=github-pages&per_page=1`);
      const x = a.artifacts?.[0];
      if (x) row.pages = { bytes: x.size_in_bytes, at: x.created_at };
    } catch { /* not a Pages repo */ }
    try {   // last runs of every workflow
      const w = await gh(`/repos/${full}/actions/runs?per_page=20`);
      const seen = new Set<string>();
      row.runs = (w.workflow_runs || []).filter((x: { name: string }) => !seen.has(x.name) && seen.add(x.name)).slice(0, 8)
        .map((x: Record<string, string>) => ({ name: x.name, status: x.status, result: x.conclusion, at: x.updated_at, url: x.html_url }));
    } catch { /* ignore */ }
    out.push(row);
  }
  const main = out[0] || {};
  const res: Record<string, unknown> = { repos: out, repo_bytes: main.bytes ?? 0, pages_bytes: (main.pages as { bytes?: number })?.bytes ?? null };
  try { if (repos[0]) res.watch = watchIssue(await gh(`/repos/${repos[0]}/issues?labels=site-watch&state=open&per_page=1`)); }
  catch { /* no answer: the control panel shows no light for the website */ }
  return res;
}
// What the site watchdog found (_src/watch.py keeps one open issue with the list in <!-- keep:[[kind, where, what], …] -->); for control.html, sql/150.
// main = a main page, a public database function or the whole site is down (kinds site | key | data), not just a link.
export function watchIssue(issues: { body?: string; html_url?: string }[]) {
  const i = issues?.[0];
  if (!i) return { n: 0, main: false, items: [], url: null };
  let keep: unknown[][] = [];
  try { keep = JSON.parse((String(i.body || "").match(/<!-- keep:([\s\S]*?) -->/) || [])[1] || "[]"); } catch { /* the list could not be read */ }
  if (!Array.isArray(keep)) keep = [];
  return { n: Math.max(1, keep.length), main: keep.some((k) => ["site", "key", "data"].includes(String(k?.[0]))),
    items: keep.slice(0, 10).map((k) => `${k?.[1] ?? ""}: ${k?.[2] ?? ""}`.slice(0, 200)), url: i.html_url ?? null };
}

/* ---------- Supabase ---------- */
export async function supabase() {
  const { data, error } = await db.rpc("sd_db_stats");
  if (error) throw new Error(error.message);
  return data;
}

/* ---------- Cloudflare R2: list every object (S3 API) ---------- */
export async function r2() {
  const account = env("R2_ACCOUNT_ID");
  if (!account) throw new Error("R2_ACCOUNT_ID is not set");
  const s3 = new AwsClient({ accessKeyId: env("R2_ACCESS_KEY_ID"), secretAccessKey: env("R2_SECRET_ACCESS_KEY"), service: "s3", region: "auto" });
  const buckets = env("R2_BUCKETS", "kegeyli-public,kegeyli-private").split(",").map(s => s.trim()).filter(Boolean);
  const list: Record<string, unknown>[] = [];
  let bytes = 0, objects = 0;
  const backup = { at: null as string | null, bytes: 0, n: 0 };   // newest file of the weekly database backup (db-backup.yml)
  for (const b of buckets) {
    let token = "", n = 0, size = 0, pages = 0;
    const folders: Record<string, { bytes: number; n: number }> = {};
    const big: { key: string; bytes: number }[] = [];
    do {
      const u = new URL(`https://${account}.r2.cloudflarestorage.com/${b}`);
      u.searchParams.set("list-type", "2"); u.searchParams.set("max-keys", "1000");
      if (token) u.searchParams.set("continuation-token", token);
      const r = await s3.fetch(u.toString());
      if (!r.ok) throw new Error(`R2 ${r.status} listing ${b}`);
      const xml = await r.text();
      for (const m of xml.matchAll(/<Contents>([\s\S]*?)<\/Contents>/g)) {
        const key = (m[1].match(/<Key>([\s\S]*?)<\/Key>/) || [])[1] || "";
        const sz = +((m[1].match(/<Size>(\d+)<\/Size>/) || [])[1] || 0);
        n++; size += sz;
        if (b === "kegeyli-private" && /^db-backups\/.+\.dump$/.test(key)) {
          const at = (m[1].match(/<LastModified>([\s\S]*?)<\/LastModified>/) || [])[1] || "";
          backup.n++; if (at > (backup.at || "")) { backup.at = at; backup.bytes = sz; }
        }
        const top = key.includes("/") ? key.split("/")[0] : "(root)";
        (folders[top] ||= { bytes: 0, n: 0 }).bytes += sz; folders[top].n++;
        if (big.length < 8 || sz > big[big.length - 1].bytes) {
          big.push({ key: key.replace(/&amp;/g, "&"), bytes: sz }); big.sort((a, c) => c.bytes - a.bytes); big.length = Math.min(big.length, 8);
        }
      }
      token = /<IsTruncated>true<\/IsTruncated>/.test(xml) ? ((xml.match(/<NextContinuationToken>([\s\S]*?)<\/NextContinuationToken>/) || [])[1] || "") : "";
      pages++;
    } while (token && pages < 200);
    bytes += size; objects += n;
    list.push({ name: b, bytes: size, objects: n, folders: Object.entries(folders).sort((a, c) => c[1].bytes - a[1].bytes).slice(0, 40).map(([k, v]) => ({ name: k, ...v })), biggest: big });
  }
  const out: Record<string, unknown> = { bytes, objects, buckets: list };
  if (buckets.includes("kegeyli-private")) out.backup = backup;
  if (env("CF_API_TOKEN")) {   // operations this month (optional)
    try {
      const start = new Date(); start.setUTCDate(1); start.setUTCHours(0, 0, 0, 0);
      const q = `query($a:String!,$s:Time!,$e:Time!){viewer{accounts(filter:{accountTag:$a}){r2OperationsAdaptiveGroups(limit:1000,filter:{datetime_geq:$s,datetime_leq:$e}){sum{requests}dimensions{actionType}}}}}`;
      const r = await fetch("https://api.cloudflare.com/client/v4/graphql", {
        method: "POST", headers: { "Authorization": "Bearer " + env("CF_API_TOKEN"), "Content-Type": "application/json" },
        body: JSON.stringify({ query: q, variables: { a: account, s: start.toISOString(), e: new Date().toISOString() } }),
      });
      const j = await r.json();
      const rows = j?.data?.viewer?.accounts?.[0]?.r2OperationsAdaptiveGroups || [];
      // Class A = writes and lists, Class B = reads (Cloudflare's pricing page); deletes are free
      const A = new Set(["ListBuckets", "PutBucket", "ListObjects", "PutObject", "CopyObject", "CompleteMultipartUpload", "CreateMultipartUpload", "ListMultipartUploads", "UploadPart", "UploadPartCopy", "ListParts", "PutBucketEncryption", "PutBucketCors", "PutBucketLifecycleConfiguration", "LifecycleStorageTierTransition"]);
      const B = new Set(["HeadBucket", "HeadObject", "GetObject", "UsageSummary", "GetBucketEncryption", "GetBucketLocation", "GetBucketCors", "GetBucketLifecycleConfiguration"]);
      let a = 0, bb = 0;
      for (const x of rows) { const t = x.dimensions.actionType, n = x.sum.requests || 0; if (A.has(t)) a += n; else if (B.has(t)) bb += n; }
      out.class_a = a; out.class_b = bb; out.ops_since = start.toISOString();
    } catch (e) { out.ops_error = errText(e); }
  }
  return out;
}

const COLLECT: Record<string, () => Promise<unknown>> = { github, supabase, r2 };

export async function collectAll() {
  const res: Record<string, string> = {};
  await Promise.all(Object.entries(COLLECT).map(async ([name, fn]) => {
    try {
      const data = await fn();
      await db.rpc("sd_save", { p_source: name, p_ok: true, p_data: data, p_error: null });
      res[name] = "ok";
    } catch (e) {
      await db.rpc("sd_save", { p_source: name, p_ok: false, p_data: {}, p_error: errText(e) });
      res[name] = "error";
    }
  }));
  return res;
}

/* ---------- backups (control panel, sql/153) ---------- */
const BACKUP_BUCKET = "kegeyli-private", BACKUP_RE = /^db-backups\/[\w.\-]+\.dump$/;
function r2s3() {
  return new AwsClient({ accessKeyId: env("R2_ACCESS_KEY_ID"), secretAccessKey: env("R2_SECRET_ACCESS_KEY"), service: "s3", region: "auto" });
}
export async function backupList() {
  const account = env("R2_ACCOUNT_ID");
  if (!account) throw new Error("R2_ACCOUNT_ID is not set");
  const u = new URL(`https://${account}.r2.cloudflarestorage.com/${BACKUP_BUCKET}`);
  u.searchParams.set("list-type", "2"); u.searchParams.set("prefix", "db-backups/"); u.searchParams.set("max-keys", "200");
  const r = await r2s3().fetch(u.toString());
  if (!r.ok) throw new Error(`R2 ${r.status} listing backups`);
  const xml = await r.text(), files: { key: string; bytes: number; at: string }[] = [];
  for (const m of xml.matchAll(/<Contents>([\s\S]*?)<\/Contents>/g)) {
    const key = ((m[1].match(/<Key>([\s\S]*?)<\/Key>/) || [])[1] || "").replace(/&amp;/g, "&");
    if (!BACKUP_RE.test(key)) continue;
    files.push({ key, bytes: +((m[1].match(/<Size>(\d+)<\/Size>/) || [])[1] || 0), at: (m[1].match(/<LastModified>([\s\S]*?)<\/LastModified>/) || [])[1] || "" });
  }
  files.sort((a, b) => b.at.localeCompare(a.at));
  let runs: unknown[] = [];
  try {
    const repo = env("GITHUB_REPOS", "Alimbek26/kegeyli-site").split(",")[0].trim();
    const j = await gh(`/repos/${repo}/actions/workflows/db-backup.yml/runs?per_page=5`);
    runs = (j.workflow_runs || []).map((w: Record<string, unknown>) => ({ at: w.created_at, status: w.status, result: w.conclusion, event: w.event, url: w.html_url }));
  } catch { /* GitHub did not answer: the list of files is enough */ }
  return { files, runs, can_start: !!env("GH_ACTIONS_TOKEN") };
}
export async function backupUrl(key: string) {
  if (!BACKUP_RE.test(key)) throw new Error("bad key");
  const u = new URL(`https://${env("R2_ACCOUNT_ID")}.r2.cloudflarestorage.com/${BACKUP_BUCKET}/${key.split("/").map(encodeURIComponent).join("/")}`);
  u.searchParams.set("X-Amz-Expires", "300");
  u.searchParams.set("response-content-disposition", `attachment; filename="${key.split("/").pop()}"`);
  const signed = await r2s3().sign(u.toString(), { method: "GET", aws: { signQuery: true } });
  return signed.url;
}
export const backupNow = () => startWorkflow("db-backup.yml");
// a second press while a build waits is harmless: build.yml keeps only the newest run
export const buildSite = () => startWorkflow("build.yml");
async function startWorkflow(file: string) {
  const tok = env("GH_ACTIONS_TOKEN");
  if (!tok) return { ok: false, code: "no_token" };
  const repo = env("GITHUB_REPOS", "Alimbek26/kegeyli-site").split(",")[0].trim();
  const r = await fetch(`https://api.github.com/repos/${repo}/actions/workflows/${file}/dispatches`, {
    method: "POST", headers: { "Accept": "application/vnd.github+json", "Authorization": "Bearer " + tok, "User-Agent": "kegeyli-storage-monitor", "Content-Type": "application/json" },
    body: JSON.stringify({ ref: "main" }),
  });
  if (r.status !== 204) return { ok: false, code: "github", status: r.status };
  return { ok: true };
}

// what a portal token says about itself; the token itself is checked by getUser first
function claims(token: string): Record<string, unknown> {
  try {
    const p = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    return JSON.parse(atob(p + "=".repeat((4 - p.length % 4) % 4)));
  } catch { return {}; }
}
// the "aal" of a portal token (aal2 = signed in with the 6-digit code from a phone app)
export function tokenAal(token: string): string { return String(claims(token).aal || "aal1"); }

type Who = { cron: boolean; id?: string; name?: string; aal?: string };
async function caller(req: Request): Promise<Who | null> {
  const cron = req.headers.get("X-Storage-Cron");
  if (cron) {
    const { data } = await db.from("cron_secrets").select("value").eq("name", "storage").maybeSingle();
    return !!data?.value && data.value === cron ? { cron: true } : null;
  }
  const token = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  if (!token) return null;
  const { data: who } = await db.auth.getUser(token);
  if (!who?.user) return null;
  const { data: p } = await db.from("profiles").select("role, full_name").eq("id", who.user.id).maybeSingle();
  if (p?.role !== "admin") return null;
  let aal = tokenAal(token);
  if (aal !== "aal2" && claims(token).session_id) {   // a sign-in checked with a Telegram code counts too (sql/154)
    const { data: ok } = await db.rpc("cp_tg_ok", { p_uid: who.user.id, p_session: String(claims(token).session_id) });
    if (ok === true) aal = "aal2";
  }
  return { cron: false, id: who.user.id, name: p.full_name, aal };
}
// the database decides (sql/153): admin, the tool, and the 6-digit code when that rule is on
async function may(w: Who, tool: string): Promise<boolean> {
  if (w.cron || !w.id) return false;
  const { data, error } = await db.rpc("cp_can_uid", { p_uid: w.id, p_tool: tool, p_aal: w.aal });
  return !error && data === true;
}
async function log(w: Who, action: string, file: string | null) {
  try { await db.from("cp_backup_log").insert({ by_id: w.id, by_name: w.name, action, file }); } catch { /* never blocks the answer */ }
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  const w = await caller(req);
  if (!w) return json({ error: "Not allowed" }, 403);
  let body: { action?: string; key?: string } = {};
  try { body = await req.json(); } catch { /* empty */ }
  try {
    switch (body.action) {
      case "collect": return json({ ok: true, result: await collectAll() });
      case "backups":
        if (!(await may(w, "backups"))) return json({ error: "Not allowed" }, 403);
        return json({ ok: true, ...(await backupList()) });
      case "backup_url": {
        if (!(await may(w, "backups"))) return json({ error: "Not allowed" }, 403);
        const key = String(body.key || "");
        if (!BACKUP_RE.test(key) || !(await backupList()).files.some((f) => f.key === key)) return json({ error: "No such backup" }, 404);
        await log(w, "download", key);
        return json({ ok: true, url: await backupUrl(key) });
      }
      case "build_site": {   // any administrator: caller() lets nobody else in
        if (w.cron) return json({ error: "Not allowed" }, 403);
        const r = await buildSite();
        return json(r, r.ok ? 200 : r.code === "no_token" ? 503 : 502);
      }
      case "backup_now": {
        if (!(await may(w, "backups"))) return json({ error: "Not allowed" }, 403);
        const r = await backupNow();
        if (r.ok) await log(w, "start", null);
        return json(r, r.ok ? 200 : r.code === "no_token" ? 503 : 502);
      }
      default: return json({ error: "Unknown action" }, 400);
    }
  } catch (e) {
    return json({ error: errText(e) }, 500);
  }
});
