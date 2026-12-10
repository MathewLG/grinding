// Checks the Worker's Access-token verification and the sync merge rules. Run: npm run test:worker
import { build } from "esbuild";
import { mergeDocs } from "../src/lib/merge.ts";
const out = await build({ entryPoints: [new URL("./index.ts", import.meta.url).pathname], bundle: true, format: "esm", write: false, logLevel: "warning" });
const worker = (await import("data:text/javascript;base64," + Buffer.from(out.outputFiles[0].text).toString("base64"))).default;
let failed = 0;
const check = (ok, name, extra = "") => { console.log(ok ? "PASS" : "FAIL", name, extra); if (!ok) failed++; };
const team = "https://t.cloudflareaccess.com", aud = "AUD1";
const { publicKey, privateKey } = await crypto.subtle.generateKey({ name: "RSASSA-PKCS1-v1_5", modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: "SHA-256" }, true, ["sign", "verify"]);
const jwk = { ...(await crypto.subtle.exportKey("jwk", publicKey)), kid: "k1" };
globalThis.fetch = async (u) => { if (String(u) === team + "/cdn-cgi/access/certs") return new Response(JSON.stringify({ keys: [jwk] })); throw new Error("unexpected " + u); };
const b64 = (x) => Buffer.from(typeof x === "string" ? x : new Uint8Array(x)).toString("base64url");
async function tok(p, kid = "k1", key = privateKey) {
  const h = b64(JSON.stringify({ alg: "RS256", kid })), b = b64(JSON.stringify(p));
  return `${h}.${b}.${b64(await crypto.subtle.sign("RSASSA-PKCS1-v1_5", key, new TextEncoder().encode(`${h}.${b}`)))}`;
}
const store = new Map();
const env = { ASSETS: {}, SYNC: { get: async (k) => (store.has(k) ? JSON.parse(store.get(k)) : null), put: async (k, v) => store.set(k, v), delete: async (k) => store.delete(k) }, ACCESS_TEAM_DOMAIN: team, ACCESS_AUD: aud, DEV_USER_EMAIL: undefined };
const now = Math.floor(Date.now() / 1000), good = { aud: [aud], iss: team, exp: now + 600, email: "Me@X.com" };
const other = (await crypto.subtle.generateKey({ name: "RSASSA-PKCS1-v1_5", modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: "SHA-256" }, true, ["sign"])).privateKey;
const cases = [
  ["valid", await tok(good), 200],
  ["no token", null, 401],
  ["wrong aud", await tok({ ...good, aud: ["X"] }), 401],
  ["wrong iss", await tok({ ...good, iss: "https://evil.cloudflareaccess.com" }), 401],
  ["expired", await tok({ ...good, exp: now - 5 }), 401],
  ["unknown kid", await tok(good, "zz"), 401],
  ["forged signature", await tok(good, "k1", other), 401],
  ["tampered payload", (await tok(good)).replace(/^([^.]+)\.[^.]+/, (m, h) => h + "." + b64(JSON.stringify({ ...good, email: "victim@x.com" }))), 401],
];
for (const [name, t, want] of cases) {
  const r = await worker.fetch(new Request("https://grinding.example.workers.dev/api/sync", { headers: t ? { "cf-access-jwt-assertion": t } : {} }), env);
  const email = r.status === 200 ? (await r.json()).email : "";
  check(r.status === want && (want !== 200 || email === "me@x.com"), name, `${r.status} ${email}`);
}
const devEnv = { ...env, DEV_USER_EMAIL: "dev@x.com" };
const r = await worker.fetch(new Request("https://grinding.example.workers.dev/api/sync"), devEnv);
check(r.status === 401, "dev bypass ignored on a real host", r.status);

// Merge: newest record wins per id; attempts are combined without duplicates.
const m = mergeDocs(
  { progress: [{ id: "a", updatedAt: 2, v: "old" }, { id: "b", updatedAt: 9, v: "keep" }], code: [], attempts: [{ problemId: "a", at: 1, mode: "submit" }] },
  { progress: [{ id: "a", updatedAt: 5, v: "new" }, { id: "b", updatedAt: 3, v: "stale" }], code: [{ id: "a", updatedAt: 1 }], attempts: [{ problemId: "a", at: 1, mode: "submit" }, { problemId: "a", at: 2, mode: "run" }] },
);
check(m.progress.map((p) => p.v).join() === "new,keep", "merge keeps the newest record");
check(m.attempts.length === 2 && m.code.length === 1, "merge combines attempts without duplicates");

// PUT merges into what's stored instead of replacing it.
const put = (doc) => worker.fetch(new Request("http://localhost/api/sync", { method: "PUT", headers: { "content-type": "application/json" }, body: JSON.stringify(doc) }), devEnv);
await put({ progress: [{ id: "x", updatedAt: 10, s: "A" }] });
const res = await (await put({ progress: [{ id: "x", updatedAt: 4, s: "B" }, { id: "y", updatedAt: 1 }] })).json();
check(res.doc.progress.length === 2 && res.doc.progress[0].s === "A", "PUT merges with the stored copy (older change loses)");
const bad = await worker.fetch(new Request("http://localhost/api/sync", { method: "PUT", headers: { "content-type": "application/json" }, body: "{" }), devEnv);
check(bad.status === 400, "invalid JSON is rejected", bad.status);
if (failed) { console.error(`${failed} check(s) failed`); process.exit(1); }
