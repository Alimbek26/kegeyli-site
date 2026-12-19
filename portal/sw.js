// Portal service worker (scope /portal/). It makes the Lesson observation page installable as an app and lets it open
// without internet. Registered by observe-app.js and the other installable pages (bank-ai-app.js: AI check); once registered it serves every portal page the same way the
// website's /sw.js does: the network first, the last saved copy when the network fails or is very slow.
// Only page files are kept: this site's own files and the three library/font hosts below. Nothing from the database
// (Supabase is another host) is ever saved here.
const CACHE = 'kq-portal-v1';
const LIBS = /^https:\/\/(cdn\.jsdelivr\.net|fonts\.googleapis\.com|fonts\.gstatic\.com)\//;
const SHELL = ['observe.html', 'observe.webmanifest', 'app/icon-192.png', 'data/timetable.json', '/timetable.json', '/logo-80.png', '/logo-512.png', '/favicon.ico'];
const SLOW = 4000;   // ms: after this a saved copy is shown instead of waiting for a weak connection

const keep = (req, res) => { if (res && (res.ok || res.type === 'opaque')) { const c = res.clone(); caches.open(CACHE).then(k => k.put(req, c)).catch(() => {}); } return res; };
const saved = (req) => caches.match(req).then(m => m || caches.match(req, { ignoreSearch: true }));

// at install: the observation page and everything it loads, so the app opens offline even right after installing
async function precache() {
  const k = await caches.open(CACHE);
  const add = async (u, opt) => { try { const r = await fetch(u, opt); if (r.ok || r.type === 'opaque') await k.put(u, r); } catch {} };
  await Promise.all(SHELL.map(u => add(u, { cache: 'no-cache' })));
  try {
    const html = await (await fetch('observe.html', { cache: 'no-cache' })).text();
    const urls = [...html.matchAll(/<(?:script[^>]+src|link[^>]+href)="([^"]+)"/g)].map(m => m[1]).filter(u => !/^https:\/\/fonts\.gstatic/.test(u));
    await Promise.all(urls.map(u => add(u, /^https:/.test(u) ? { mode: 'no-cors' } : { cache: 'no-cache' })));
  } catch {}
}
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(precache()); });
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const n of await caches.keys()) if (n.startsWith('kq-portal-') && n !== CACHE) await caches.delete(n);
  await self.clients.claim();
})()));
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (u.origin !== location.origin && !LIBS.test(r.url)) return;          // the database and everything else: untouched
  if (u.pathname.indexOf('/files/enginesim/') >= 0) return;                // keeps its own versioned copy
  e.respondWith((async () => {
    const net = fetch(r).then(res => keep(r, res));
    const slow = new Promise(ok => setTimeout(ok, SLOW, null));
    try {
      const first = await Promise.race([net, slow]);
      if (first) return first;
      const old = await saved(r);                                           // weak connection: a saved copy now,
      if (old) { net.catch(() => {}); return old; }                         // the fresh one is still saved for next time
      return await net;
    } catch (err) {
      const old = await saved(r);
      if (old) return old;
      throw err;
    }
  })());
});
