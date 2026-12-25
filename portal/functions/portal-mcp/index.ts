// "portal-mcp": read-only connector between Claude and the school portal.
// Deploy with verify_jwt = false: it checks the caller's portal sign-in itself and answers 401 without one.
import { createMcpHandler } from "npm:@modelcontextprotocol/server@2.6.0";
import { pipeline } from "npm:@supabase/middleware@1.0.0";
import { withOAuthProtectedResource, withSupabase } from "npm:@supabase/server@1.10.0";
import { buildServer, type Reader } from "./tools.ts";

Deno.serve(pipeline(
  [withOAuthProtectedResource(), withSupabase({ auth: "user" })],
  (req, { supabase, jwtClaims }) => {
    const uid = jwtClaims?.sub;   // the token was already checked by withSupabase
    if (!uid) return Promise.resolve(new Response("Unauthorized", { status: 401 }));
    return createMcpHandler(() => buildServer(supabase as unknown as Reader, uid)).fetch(req);
  },
));
