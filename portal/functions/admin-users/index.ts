// Supabase Edge Function "admin-users": things only the server key can do with accounts.
// Deployed with verify_jwt = true (default): Supabase checks the caller's login before this code runs.
// The portal calls it with the admin's own token, POST JSON:
//   {action: "reset", user_id}  → admin only: sets a new temporary password for that account and returns it
//                                  ({password}). The account is marked pw_temp, so on the next login the portal
//                                  asks the person to choose their own password (login.js / dashboard.js → reset.html).
//   {action: "cleanup", days, dry} → admin only: accounts that never confirmed their e-mail for `days` (≥ 7, default 14)
//                                  and hold nothing (sql/58 admin_stale_unconfirmed). dry = true only counts them;
//                                  otherwise deletes them and returns {deleted}. Started only by the admin's button.
// No secrets to add: SUPABASE_URL and the server key are provided by Supabase automatically.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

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
const admin = createClient(env("SUPABASE_URL"), serverKey(), { auth: { persistSession: false, autoRefreshToken: false } });

// Easy to read aloud and type on a phone: no 0/O, 1/l/I. Example: Kq-mexa-4827
export function tempPassword(rand: (n: number) => number = (n) => crypto.getRandomValues(new Uint32Array(1))[0] % n): string {
  const cons = "bdfghjkmnprstvz", vow = "aeiou";
  let w = "";
  for (let i = 0; i < 4; i++) w += (i % 2 ? vow : cons)[rand(i % 2 ? vow.length : cons.length)];
  let d = "";
  for (let i = 0; i < 4; i++) d += "23456789"[rand(8)];
  return `Kq-${w}-${d}`;
}

export async function handle(req: Request, db = admin): Promise<Response> {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "POST only" }, 405);

  const token = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: who } = await db.auth.getUser(token);
  const me = who?.user;
  if (!me) return json({ error: "Not signed in" }, 401);
  const { data: myProfile } = await db.from("profiles").select("role").eq("id", me.id).maybeSingle();
  if (myProfile?.role !== "admin") return json({ error: "Only the portal admin can do this" }, 403);

  let body: { action?: string; user_id?: string } = {};
  try { body = await req.json(); } catch { /* empty */ }

  if (body.action === "reset") {
    const id = String(body.user_id || "");
    if (!/^[0-9a-f-]{36}$/.test(id)) return json({ error: "Which account?" }, 400);
    if (id === me.id) return json({ error: "Change your own password on your profile page" }, 400);
    const { data: target, error: e1 } = await db.auth.admin.getUserById(id);
    if (e1 || !target?.user) return json({ error: "Account not found" }, 404);
    const password = tempPassword();
    const meta = { ...(target.user.user_metadata || {}), pw_temp: true };
    const { error: e2 } = await db.auth.admin.updateUserById(id, { password, user_metadata: meta });
    if (e2) return json({ error: e2.message }, 500);
    // log out every device that is still signed in with the old password (sql/56, server key only)
    await db.rpc("admin_end_sessions", { p_user: id });
    return json({ password, email: target.user.email ?? null });
  }
  if (body.action === "cleanup") {
    const days = Math.max(7, Math.round(Number((body as { days?: number }).days) || 14));
    const { data: ids, error: e3 } = await db.rpc("admin_stale_unconfirmed", { p_days: days });
    if (e3) return json({ error: e3.message }, 500);
    const list: string[] = (ids ?? []).map((x: unknown) => (typeof x === "string" ? x : (x as Record<string, string>).admin_stale_unconfirmed));
    if ((body as { dry?: boolean }).dry) return json({ count: list.length, days });
    let deleted = 0;
    for (const id of list) {
      const { error } = await db.auth.admin.deleteUser(id);
      if (!error) deleted++;
    }
    return json({ deleted, days });
  }
  return json({ error: "Unknown action" }, 400);
}

Deno.serve((req) => handle(req));
