const C = 'offlineshiksha-v1';
const CAP = '/api/capsules/math-g7-fractions/content';
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(['/student', CAP, '/static/icon-192.png'])).catch(()=>{}).then(()=>self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const p = new URL(e.request.url).pathname;
  if (p.startsWith('/api/capsules') || p.startsWith('/static') || p === '/manifest.webmanifest') {
    e.respondWith(caches.match(e.request).then(r => { const n = fetch(e.request).then(res => { caches.open(C).then(c => c.put(e.request, res.clone())); return res; }).catch(()=>r); return r || n; }));
  } else if (p === '/student') {
    e.respondWith(fetch(e.request).then(res => { caches.open(C).then(c => c.put(e.request, res.clone())); return res; }).catch(() => caches.match('/student')));
  }
});