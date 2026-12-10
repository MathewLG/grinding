// Cloudflare Worker: serves the static app (assets) and a tiny API under /api/:
//   GET  /api/login     → redirect to GitHub to sign in
//   GET  /api/callback  → GitHub redirects back here; creates a session (HttpOnly cookie) for allowed users only
//   POST /api/logout    → ends the session
//   GET|PUT|DELETE /api/sync → the signed-in user's progress document (one JSON value per user in KV)
// Setup (README → "Sign in with GitHub"): GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET (secret), ALLOWED_GITHUB_USERS.
import { cleanDoc, emptyDoc, mergeDocs, type SyncDoc } from "../src/lib/merge";

interface KV {
  get(key: string, type: "json"): Promise<unknown>;
  put(key: string, value: string, opts?: { expirationTtl?: number }): Promise<void>;
  delete(key: string): Promise<void>;
}
export interface Env {
  ASSETS: { fetch(req: Request): Promise<Response> };
  SYNC: KV;
  GITHUB_CLIENT_ID?: string;
  GITHUB_CLIENT_SECRET?: string;
  ALLOWED_GITHUB_USERS?: string; // comma-separated GitHub usernames allowed to sign in
  DEV_USER?: string; // local `wrangler dev` only: treated as signed in for localhost requests, never in production
}
interface Session { id: number; login: string }

const MAX_BODY = 5 * 1024 * 1024;
const SESSION_DAYS = 90;
const SESSION_COOKIE = "__Host-grinding_session";
const STATE_COOKIE = "__Host-grinding_oauth_state";
const UA = "grinding-sync";

const json = (body: unknown, status = 200, extra: Record<string, string> = {}) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json", "cache-control": "no-store", "x-content-type-options": "nosniff", ...extra },
  });
const redirect = (to: string, cookies: string[] = []) => {
  const h = new Headers({ location: to, "cache-control": "no-store" });
  for (const c of cookies) h.append("set-cookie", c);
  return new Response(null, { status: 302, headers: h });
};
const cookie = (name: string, value: string, maxAge: number) =>
  `${name}=${value}; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=${maxAge}`;
const readCookie = (req: Request, name: string) =>
  new RegExp(`(?:^|;\\s*)${name.replace(/[-_]/g, "\\$&")}=([^;]+)`).exec(req.headers.get("cookie") ?? "")?.[1];
const randomId = () => [...crypto.getRandomValues(new Uint8Array(32))].map((b) => b.toString(16).padStart(2, "0")).join("");
const isLocal = (url: URL) => url.hostname === "localhost" || url.hostname === "127.0.0.1";
const allowed = (env: Env) => (env.ALLOWED_GITHUB_USERS ?? "").split(",").map((s) => s.trim().toLowerCase()).filter(Boolean);
const configured = (env: Env) => !!env.SYNC && (!!env.DEV_USER || (!!env.GITHUB_CLIENT_ID && !!env.GITHUB_CLIENT_SECRET && allowed(env).length > 0));

async function currentUser(req: Request, env: Env): Promise<Session | null> {
  if (env.DEV_USER && isLocal(new URL(req.url))) return { id: 0, login: env.DEV_USER };
  const sid = readCookie(req, SESSION_COOKIE);
  if (!sid || !/^[0-9a-f]{64}$/.test(sid)) return null;
  const s = (await env.SYNC.get(`session:${sid}`, "json")) as Session | null;
  // Re-check the allow-list so removing a name takes effect immediately.
  return s && allowed(env).includes(s.login.toLowerCase()) ? s : null;
}

async function login(url: URL, env: Env): Promise<Response> {
  const state = randomId();
  const gh = new URL("https://github.com/login/oauth/authorize");
  gh.searchParams.set("client_id", env.GITHUB_CLIENT_ID!);
  gh.searchParams.set("redirect_uri", `${url.origin}/api/callback`);
  gh.searchParams.set("state", state);
  gh.searchParams.set("allow_signup", "false"); // no scope: only the public profile is read
  return redirect(gh.toString(), [cookie(STATE_COOKIE, state, 600)]);
}

async function callback(req: Request, url: URL, env: Env): Promise<Response> {
  const fail = (why: string) => redirect(`/?signin=${why}#/settings`, [cookie(STATE_COOKIE, "", 0)]);
  const code = url.searchParams.get("code"), state = url.searchParams.get("state");
  const expected = readCookie(req, STATE_COOKIE);
  if (!code || !state || !expected || state !== expected) return fail("expired");
  const tok = await fetch("https://github.com/login/oauth/access_token", {
    method: "POST",
    headers: { accept: "application/json", "content-type": "application/json", "user-agent": UA },
    body: JSON.stringify({ client_id: env.GITHUB_CLIENT_ID, client_secret: env.GITHUB_CLIENT_SECRET, code, redirect_uri: `${url.origin}/api/callback` }),
  });
  const token = tok.ok ? ((await tok.json()) as { access_token?: string }).access_token : undefined;
  if (!token) return fail("failed");
  const me = await fetch("https://api.github.com/user", {
    headers: { authorization: `Bearer ${token}`, accept: "application/vnd.github+json", "user-agent": UA },
  });
  const user = me.ok ? ((await me.json()) as { id?: number; login?: string }) : {};
  if (typeof user.id !== "number" || typeof user.login !== "string") return fail("failed");
  if (!allowed(env).includes(user.login.toLowerCase())) return fail("denied");
  const sid = randomId();
  const ttl = SESSION_DAYS * 86400;
  await env.SYNC.put(`session:${sid}`, JSON.stringify({ id: user.id, login: user.login } satisfies Session), { expirationTtl: ttl });
  return redirect("/?signin=ok#/settings", [cookie(SESSION_COOKIE, sid, ttl), cookie(STATE_COOKIE, "", 0)]);
}

async function sync(req: Request, env: Env, user: Session): Promise<Response> {
  const key = `doc:gh:${user.id}`; // keyed by GitHub's numeric id, which survives username changes
  const stored = async (): Promise<SyncDoc> => cleanDoc((await env.SYNC.get(key, "json")) ?? emptyDoc());
  if (req.method === "GET") return json({ user: user.login, doc: await stored() });
  if (req.method === "DELETE") {
    await env.SYNC.delete(key);
    return json({ user: user.login, doc: emptyDoc() });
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
    return json({ user: user.login, doc: merged });
  }
  return json({ error: "method not allowed" }, 405);
}

async function handleApi(req: Request, env: Env, url: URL): Promise<Response> {
  const route = `${req.method} ${url.pathname}`;
  if (!["/api/login", "/api/callback", "/api/logout", "/api/sync"].includes(url.pathname)) return json({ error: "not found" }, 404);
  if (!configured(env)) {
    // Name what's missing (never values) so setup problems are easy to spot from the Settings page.
    const missing = [
      !env.SYNC && "the SYNC KV binding",
      !env.GITHUB_CLIENT_ID && "the GITHUB_CLIENT_ID variable",
      !env.GITHUB_CLIENT_SECRET && "the GITHUB_CLIENT_SECRET secret",
      allowed(env).length === 0 && "the ALLOWED_GITHUB_USERS variable",
    ].filter(Boolean);
    return json({ error: `sync is not configured on the server (missing ${missing.join(", ")}).` }, 503);
  }
  // Requests that change data must come from this site's own pages (cookies are SameSite=Lax as well).
  const origin = req.headers.get("origin");
  if (!["GET", "HEAD"].includes(req.method) && origin !== null && origin !== url.origin) return json({ error: "bad origin" }, 403);

  if (route === "GET /api/login") return login(url, env);
  if (route === "GET /api/callback") return callback(req, url, env);
  if (route === "POST /api/logout") {
    const sid = readCookie(req, SESSION_COOKIE);
    if (sid && /^[0-9a-f]{64}$/.test(sid)) await env.SYNC.delete(`session:${sid}`);
    return json({ ok: true }, 200, { "set-cookie": cookie(SESSION_COOKIE, "", 0) });
  }
  if (url.pathname === "/api/sync") {
    const user = await currentUser(req, env);
    if (!user) return json({ error: "not signed in" }, 401);
    return sync(req, env, user);
  }
  return json({ error: "method not allowed" }, 405);
}

/** Settings pasted into the dashboard often pick up spaces or newlines; ignore them. */
function tidy(env: Env): Env {
  const t = (v?: string) => v?.trim() || undefined;
  return { ...env, GITHUB_CLIENT_ID: t(env.GITHUB_CLIENT_ID), GITHUB_CLIENT_SECRET: t(env.GITHUB_CLIENT_SECRET),
    ALLOWED_GITHUB_USERS: t(env.ALLOWED_GITHUB_USERS), DEV_USER: t(env.DEV_USER) };
}

export default {
  async fetch(req: Request, rawEnv: Env): Promise<Response> {
    const env = tidy(rawEnv);
    const url = new URL(req.url);
    if (url.pathname.startsWith("/api/")) return handleApi(req, env, url);
    return env.ASSETS.fetch(req);
  },
};
