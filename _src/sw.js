// Offline support: network first, fall back to the last saved copy.
const CACHE = 'kegeyli-qm-v1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  if (new URL(r.url).pathname.indexOf('/files/enginesim/') >= 0) return;   // the engine simulator keeps its own versioned copy (worker.js)
  if (new URL(r.url).pathname.indexOf('/files/kitap/') >= 0) return;   // Kitap's reading engine and language files are big; Tesseract keeps its own copy
  e.respondWith(fetch(r).then(res => {
    if (res.ok) { const c = res.clone(); caches.open(CACHE).then(k => k.put(r, c)); }
    return res;
  }).catch(() => caches.match(r).then(m => m || caches.match(r, { ignoreSearch: true }))));
});
