// 沒網路也能玩：頁面先問網路（有新版就換新版），4 秒沒回應就拿上次存的；聲音、字型、three.js 存過就直接用
const C = 'bm';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
const page = async () => {
  const c = await caches.open(C), url = new URL('./', self.registration.scope).href, old = await c.match(url);
  const net = fetch(url, { cache: 'no-cache' }).then(r => { if (r.ok) c.put(url, r.clone()); return r; });
  if (!old) return net;
  return Promise.race([net.catch(() => old), new Promise(y => setTimeout(() => y(old), 4000))]);
};
const file = async u => {
  const c = await caches.open(C), old = await c.match(u);
  if (old) return old;
  const r = await fetch(u, { mode: 'cors', credentials: 'omit' });
  if (r.ok) c.put(u, r.clone());
  return r;
};
self.addEventListener('fetch', e => {
  const q = e.request, u = new URL(q.url);
  if (q.method !== 'GET') return;
  if (q.mode === 'navigate') { if (u.pathname.replace(/index\.html$/, '') === new URL(self.registration.scope).pathname) e.respondWith(page()); return; }
  if (u.origin === location.origin ? /\/v\/\d+\/|\.(png|webmanifest)$/.test(u.pathname) : /(^|\.)(cdnjs\.cloudflare\.com|fonts\.googleapis\.com|fonts\.gstatic\.com)$/.test(u.host)) e.respondWith(file(q.url));
});
