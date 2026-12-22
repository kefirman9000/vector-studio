// Offline support: the Python runtime from the CDN is cached once; the page and design code are fetched fresh
// when online (so updates arrive) and served from the cache when offline.
const CACHE = "vs-swipe-v1";
self.addEventListener("install", (e) => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET") return;
  if (url.hostname === "cdn.jsdelivr.net") {
    e.respondWith(caches.open(CACHE).then(async (c) => {
      const hit = await c.match(e.request);
      if (hit) return hit;
      const r = await fetch(e.request);
      if (r.ok) c.put(e.request, r.clone());
      return r;
    }));
    return;
  }
  if (url.origin === self.location.origin && url.searchParams.has("v")) {      // design code, named by its hash: never changes
    e.respondWith(caches.open(CACHE).then(async (c) => {
      const hit = await c.match(e.request);
      if (hit) return hit;
      const r = await fetch(e.request);
      if (r.ok) c.put(e.request, r.clone());
      return r;
    }));
    return;
  }
  if (url.origin === self.location.origin) {
    // "no-cache": always ask the server whether the page changed, never trust the browser's own 10-minute copy
    const ask = e.request.mode === "navigate" ? new Request(e.request.url, { cache: "no-cache" }) : new Request(e.request, { cache: "no-cache" });
    e.respondWith(fetch(ask).then((r) => {
      if (r.ok) { const copy = r.clone(); caches.open(CACHE).then((c) => c.put(e.request, copy)); }   // copied before the page reads it
      return r;
    }).catch(() => caches.match(e.request, { ignoreSearch: url.pathname.endsWith("files.json") })));
  }
});
