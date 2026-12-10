// Checks the Worker's GitHub sign-in, sessions and sync API, and the merge rules. Run: npm run test:worker
import { build } from "esbuild";
import { mergeDocs } from "../src/lib/merge.ts";

const out = await build({ entryPoints: [new URL("./index.ts", import.meta.url).pathname], bundle: true, format: "esm", write: false, logLevel: "warning" });
const worker = (await import("data:text/javascript;base64," + Buffer.from(out.outputFiles[0].text).toString("base64"))).default;
let failed = 0;
const check = (ok, name, extra = "") => { console.log(ok ? "PASS" : "FAIL", name, extra); if (!ok) failed++; };

// Fake GitHub: code "good" → user alice (allowed), code "eve" → user eve (not allowed), anything else fails.
const users = { "tok-good": { id: 42, login: "Alice" }, "tok-eve": { id: 7, login: "eve" } };
globalThis.fetch = async (u, init = {}) => {
  u = String(u);
  if (u === "https://github.com/login/oauth/access_token") {
    const { code, client_secret } = JSON.parse(init.body);
    const ok = client_secret === "shh" && (code === "good" || code === "eve");
    return new Response(JSON.stringify(ok ? { access_token: `tok-${code}` } : { error: "bad_verification_code" }));
  }
  if (u === "https://api.github.com/user") {
    const user = users[(init.headers.authorization ?? "").replace("Bearer ", "")];
    return user ? new Response(JSON.stringify(user)) : new Response("{}", { status: 401 });
  }
  throw new Error("unexpected fetch " + u);
};

const store = new Map();
const kv = { get: async (k) => (store.has(k) ? JSON.parse(store.get(k)) : null), put: async (k, v) => store.set(k, v), delete: async (k) => store.delete(k) };
const env = { ASSETS: { fetch: async () => new Response("asset") }, SYNC: kv, GITHUB_CLIENT_ID: "cid", GITHUB_CLIENT_SECRET: "shh", ALLOWED_GITHUB_USERS: "alice, bob" };
const BASE = "https://grinding.example.workers.dev";
const req = (path, opts = {}, e = env) => worker.fetch(new Request(BASE + path, opts), e);
const cookiesOf = (r) => r.headers.getSetCookie().map((c) => c.split(";")[0]);
const loc = (r) => r.headers.get("location") ?? "";

// 1. Login redirects to GitHub with a state that is also set as a cookie.
const login = await req("/api/login");
const authorize = new URL(loc(login));
const state = authorize.searchParams.get("state");
const stateCookie = cookiesOf(login).find((c) => c.startsWith("__Host-grinding_oauth_state="));
check(login.status === 302 && authorize.host === "github.com" && authorize.searchParams.get("client_id") === "cid", "login redirects to GitHub");
check(stateCookie === `__Host-grinding_oauth_state=${state}` && login.headers.getSetCookie()[0].includes("HttpOnly"), "state cookie is set (HttpOnly)");
check(authorize.searchParams.get("redirect_uri") === `${BASE}/api/callback`, "redirect_uri points back to this site");

const spaced = new URL(loc(await req("/api/login", {}, { ...env, GITHUB_CLIENT_ID: "  cid \n" })));
check(spaced.searchParams.get("client_id") === "cid", "spaces pasted around the client id are ignored");

// 2. Callback rules.
const cb = (code, st, cookie = stateCookie) => req(`/api/callback?code=${code}&state=${st}`, { headers: cookie ? { cookie } : {} });
check(loc(await cb("good", "wrong")).includes("signin=expired"), "state mismatch is rejected");
check(loc(await cb("good", state, null)).includes("signin=expired"), "missing state cookie is rejected");
check(loc(await cb("nope", state)).includes("signin=failed"), "bad code is rejected");
const eve = await cb("eve", state);
check(loc(eve).includes("signin=denied") && !cookiesOf(eve).some((c) => c.startsWith("__Host-grinding_session=") && c.length > 30), "a user who isn't allowed gets no session");
const ok = await cb("good", state);
const session = cookiesOf(ok).find((c) => c.startsWith("__Host-grinding_session="));
check(loc(ok).includes("signin=ok") && /=[0-9a-f]{64}$/.test(session ?? ""), "allowed user (case-insensitive) gets a session");
check(ok.headers.getSetCookie().some((c) => c.includes("Secure") && c.includes("SameSite=Lax") && c.includes("Max-Age=7776000")), "session cookie is Secure, SameSite=Lax, 90 days");

// 3. Sync needs a valid session.
check((await req("/api/sync")).status === 401, "sync without a session is 401");
check((await req("/api/sync", { headers: { cookie: "__Host-grinding_session=" + "a".repeat(64) } })).status === 401, "a made-up session id is 401");
const me = await req("/api/sync", { headers: { cookie: session } });
check(me.status === 200 && (await me.json()).user === "Alice", "sync with the session works");
const put = (doc, headers = {}) => req("/api/sync", { method: "PUT", headers: { cookie: session, "content-type": "application/json", ...headers }, body: JSON.stringify(doc) });
await put({ progress: [{ id: "x", updatedAt: 10, s: "A" }] });
const res = await (await put({ progress: [{ id: "x", updatedAt: 4, s: "B" }, { id: "y", updatedAt: 1 }] })).json();
check(res.doc.progress.length === 2 && res.doc.progress[0].s === "A", "PUT merges with the stored copy (older change loses)");
check(store.has("doc:gh:42"), "data is keyed by GitHub's numeric id");
check((await put({}, { origin: "https://evil.example" })).status === 403, "PUT from another site is refused");
const bad = await req("/api/sync", { method: "PUT", headers: { cookie: session, "content-type": "application/json" }, body: "{" });
check(bad.status === 400, "invalid JSON is rejected", bad.status);

// 4. Removing the user from the allow-list locks them out at once; logout ends the session.
check((await req("/api/sync", { headers: { cookie: session } }, { ...env, ALLOWED_GITHUB_USERS: "bob" })).status === 401, "allow-list is re-checked on every request");
const out2 = await req("/api/logout", { method: "POST", headers: { cookie: session, origin: BASE } });
check(out2.status === 200 && cookiesOf(out2)[0] === "__Host-grinding_session=", "logout clears the cookie");
check((await req("/api/sync", { headers: { cookie: session } })).status === 401, "the old session no longer works after logout");

// 5. Misconfiguration and the local dev bypass.
const off = await req("/api/sync", {}, { ...env, GITHUB_CLIENT_SECRET: undefined });
check(off.status === 503 && (await off.json()).error.includes("missing the GITHUB_CLIENT_SECRET secret"), "missing secret → 503 naming what's missing");
check((await req("/api/sync", {}, { ...env, DEV_USER: "dev" })).status === 401, "DEV_USER is ignored on a real host");
check((await worker.fetch(new Request("http://localhost:8787/api/sync"), { ...env, DEV_USER: "dev" })).status === 200, "DEV_USER works on localhost");
check(await (await req("/")).text() === "asset", "non-API paths are served as assets");

// 6. Merge rules.
const m = mergeDocs(
  { progress: [{ id: "a", updatedAt: 2, v: "old" }, { id: "b", updatedAt: 9, v: "keep" }], code: [], attempts: [{ problemId: "a", at: 1, mode: "submit" }] },
  { progress: [{ id: "a", updatedAt: 5, v: "new" }, { id: "b", updatedAt: 3, v: "stale" }], code: [{ id: "a", updatedAt: 1 }], attempts: [{ problemId: "a", at: 1, mode: "submit" }, { problemId: "a", at: 2, mode: "run" }] },
);
check(m.progress.map((p) => p.v).join() === "new,keep", "merge keeps the newest record");
check(m.attempts.length === 2 && m.code.length === 1, "merge combines attempts without duplicates");
const q = mergeDocs(
  { progress: [], code: [], attempts: [], questions: [{ id: "q1", updatedAt: 1, text: "why?" }] },
  { progress: [], code: [], attempts: [], questions: [{ id: "q1", updatedAt: 4, text: "why?", deleted: true }, { id: "q2", updatedAt: 2 }] },
);
check(q.questions.length === 2 && q.questions[0].deleted === true, "merge keeps the newest question, including deletions");

if (failed) { console.error(`${failed} check(s) failed`); process.exit(1); }
