// Cloudflare Worker: serves the static app (assets) and a tiny sync API under /api/.
// Login is done by Cloudflare Access (email one-time PIN) in front of the whole site. This Worker verifies the
// Access token on every API call and stores one JSON document per email in KV. See DEPLOY.md.
import { cleanDoc, emptyDoc, mergeDocs, type SyncDoc } from "../src/lib/merge";

interface KV {
  get(key: string, type: "json"): Promise<unknown>;
  put(key: string, value: string): Promise<void>;
  delete(key: string): Promise<void>;
}
interface Env {
  ASSETS: { fetch(req: Request): Promise<Response> };
  SYNC: KV;
  ACCESS_TEAM_DOMAIN?: string; // e.g. https://yourteam.cloudflareaccess.com
  ACCESS_AUD?: string; // the Access application's "Application Audience (AUD) Tag"
  DEV_USER_EMAIL?: string; // local `wrangler dev` only: honored for localhost requests, never in production
}

const MAX_BODY = 5 * 1024 * 1024;

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json", "cache-control": "no-store", "x-content-type-options": "nosniff" },
  });

const b64url = (s: string) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/").padEnd(Math.ceil(s.length / 4) * 4, "=")), (c) => c.charCodeAt(0));
const parsePart = (s: string) => JSON.parse(new TextDecoder().decode(b64url(s))) as Record<string, unknown>;

let certs: { at: number; keys: JsonWebKey[] } | null = null;
async function accessKeys(team: string, refresh = false): Promise<JsonWebKey[]> {
  if (!refresh && certs && Date.now() - certs.at < 3600_000) return certs.keys;
  const r = await fetch(`${team}/cdn-cgi/access/certs`);
  if (!r.ok) throw new Error(`certs ${r.status}`);
  const keys = ((await r.json()) as { keys: JsonWebKey[] }).keys;
  certs = { at: Date.now(), keys };
  return keys;
}

/** Returns the signed-in email, or null if the request carries no valid Access token. */
async function userEmail(req: Request, env: Env): Promise<string | null> {
  const host = new URL(req.url).hostname;
  if (env.DEV_USER_EMAIL && (host === "localhost" || host === "127.0.0.1")) return env.DEV_USER_EMAIL.toLowerCase();
  const team = env.ACCESS_TEAM_DOMAIN?.replace(/\/+$/, "");
  if (!team || !env.ACCESS_AUD) return null;
  const cookie = /(?:^|;\s*)CF_Authorization=([^;]+)/.exec(req.headers.get("cookie") ?? "")?.[1];
  const token = req.headers.get("cf-access-jwt-assertion") ?? cookie;
  if (!token) return null;
  const [h, p, s] = token.split(".");
  if (!h || !p || !s) return null;
  try {
    const header = parsePart(h), payload = parsePart(p);
    if (header.alg !== "RS256") return null;
    let jwk = (await accessKeys(team)).find((k) => (k as { kid?: string }).kid === header.kid);
    if (!jwk) jwk = (await accessKeys(team, true)).find((k) => (k as { kid?: string }).kid === header.kid);
    if (!jwk) return null;
    const key = await crypto.subtle.importKey("jwk", jwk, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["verify"]);
    const ok = await crypto.subtle.verify("RSASSA-PKCS1-v1_5", key, b64url(s), new TextEncoder().encode(`${h}.${p}`));
    const aud = Array.isArray(payload.aud) ? payload.aud : [payload.aud];
    const now = Date.now() / 1000;
    if (!ok || !aud.includes(env.ACCESS_AUD) || payload.iss !== team) return null;
    if (typeof payload.exp !== "number" || payload.exp < now) return null;
    if (typeof payload.nbf === "number" && payload.nbf > now + 60) return null;
    return typeof payload.email === "string" && payload.email ? payload.email.toLowerCase() : null;
  } catch {
    return null;
  }
}

async function handleApi(req: Request, env: Env, path: string): Promise<Response> {
  if (path !== "/api/sync") return json({ error: "not found" }, 404);
  if (!env.SYNC || (!env.DEV_USER_EMAIL && (!env.ACCESS_TEAM_DOMAIN || !env.ACCESS_AUD)))
    return json({ error: "sync is not configured on the server" }, 503);
  const email = await userEmail(req, env);
  if (!email) return json({ error: "not signed in" }, 401);
  const key = `doc:${email}`;
  const stored = async (): Promise<SyncDoc> => cleanDoc((await env.SYNC.get(key, "json")) ?? emptyDoc());

  if (req.method === "GET") return json({ email, doc: await stored() });
  if (req.method === "DELETE") {
    await env.SYNC.delete(key);
    return json({ email, doc: emptyDoc() });
  }
  if (req.method === "PUT") {
    if (!(req.headers.get("content-type") ?? "").includes("application/json")) return json({ error: "expected JSON" }, 415);
    const text = await req.text();
    if (text.length > MAX_BODY) return json({ error: "too large" }, 413);
    let incoming: SyncDoc;
    try {
      incoming = cleanDoc(JSON.parse(text));
    } catch {
      return json({ error: "invalid JSON" }, 400);
    }
    const merged = mergeDocs(await stored(), incoming);
    await env.SYNC.put(key, JSON.stringify(merged));
    return json({ email, doc: merged });
  }
  return json({ error: "method not allowed" }, 405);
}

export default {
  async fetch(req: Request, env: Env): Promise<Response> {
    const path = new URL(req.url).pathname;
    if (path.startsWith("/api/")) return handleApi(req, env, path);
    return env.ASSETS.fetch(req);
  },
};
