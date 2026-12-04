/* Inventory PWA service worker.
 * - Caches the app shell (JS/CSS, decoder WASM, icons) so the app opens with bad signal.
 * - Never caches API / Supabase data: stock numbers always come from the server.
 */
const VERSION = "inv-v1";
const STATIC = `${VERSION}-static`;
const PAGES = `${VERSION}-pages`;
const PRECACHE = ["/offline.html", "/wasm/zxing_reader.wasm", "/icons/icon-192.png", "/icons/icon-512.png", "/manifest.webmanifest"];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(STATIC).then((c) => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => !k.startsWith(VERSION)).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;           // Supabase etc.: network only
  if (url.pathname.startsWith("/api/")) return;               // never cache API

  // Immutable build assets + decoder: cache first.
  if (url.pathname.startsWith("/_next/static/") || url.pathname.startsWith("/wasm/") || url.pathname.startsWith("/icons/")) {
    event.respondWith(
      caches.match(req).then((hit) => hit || fetch(req).then((res) => {
        if (res.ok) { const copy = res.clone(); caches.open(STATIC).then((c) => c.put(req, copy)); }
        return res;
      })),
    );
    return;
  }

  // Pages: network first, fall back to the last cached shell, then offline page.
  if (req.mode === "navigate") {
    event.respondWith(
      fetch(req).then((res) => {
        if (res.ok && res.type === "basic" && !res.redirected) {
          const copy = res.clone();
          caches.open(PAGES).then((c) => c.put(url.pathname, copy));
        }
        return res;
      }).catch(async () => (await caches.match(url.pathname, { cacheName: PAGES })) || (await caches.match("/offline.html"))),
    );
  }
});
