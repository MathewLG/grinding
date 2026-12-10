// Service worker for offline use. The build fills in VERSION and PRECACHE (see emit-service-worker in vite.config.ts).
// - The app shell and every built asset are cached on install, so the app opens offline after the first visit.
// - Pyodide (13 MB, rarely changes) is fetched into its own cache in the background after install, so coding
//   works offline too.
// - /api/* (sign-in and sync) always goes to the network.
const VERSION = "__VERSION__";
const PRECACHE = __PRECACHE__;
const PYODIDE = __PYODIDE__;
const SHELL = `shell-${VERSION}`;
const RUNTIME = "runtime-v1";

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(SHELL).then((c) => c.addAll(PRECACHE)));
});

self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) if (key.startsWith("shell-") && key !== SHELL) await caches.delete(key);
    await self.clients.claim();
  })());
  // Not awaited: activation shouldn't wait for 13 MB. Anything missed is cached on first use instead.
  warmPyodide();
});

async function warmPyodide() {
  const rt = await caches.open(RUNTIME);
  for (const f of PYODIDE) if (!(await rt.match(f))) await rt.add(f).catch(() => {});
}

self.addEventListener("message", (event) => {
  if (event.data === "skip-waiting") self.skipWaiting();
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== self.location.origin || url.pathname.startsWith("/api/")) return;

  if (req.mode === "navigate") {
    // Network first so a new deploy shows up; fall back to the cached shell offline.
    event.respondWith(fetch(req).catch(async () => (await caches.match("./index.html", { ignoreSearch: true })) ?? Response.error()));
    return;
  }
  event.respondWith((async () => {
    const hit = await caches.match(req, { ignoreSearch: true });
    if (hit) return hit;
    const res = await fetch(req);
    if (res.ok && url.pathname.includes("/pyodide/")) (await caches.open(RUNTIME)).put(req, res.clone());
    return res;
  })());
});
