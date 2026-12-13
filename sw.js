// Service worker: lets Android install the app, and keeps it opening on a weak connection (gym basements).
// Network first, so the plan is always current when there is signal; if the network fails,
// fall back to the last copy saved on the phone instead of showing "This site can't be reached".
// Only the app's own files and the Supabase library are saved. Workout data always comes live from Supabase.
const CACHE = 'pain-v2';
const SHELL = ['./', './index.html', './config.js', './manifest.webmanifest',
  'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.js'];

self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(SHELL.map(u => c.add(u).catch(() => {})))));
});
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k !== CACHE) await caches.delete(k);
  await self.clients.claim();
})()));

self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== 'GET') return;                       // saves and sign-in go straight to the network
  const mine = url.origin === location.origin, lib = url.hostname === 'cdn.jsdelivr.net';
  if (!mine && !lib) return;                              // Supabase data, videos etc.: browser handles normally
  e.respondWith((async () => {
    try {
      const res = await fetch(req);
      if (res.ok) { const c = await caches.open(CACHE); c.put(req.mode === 'navigate' ? './' : req, res.clone()); }
      return res;
    } catch (err) {
      const hit = await caches.match(req.mode === 'navigate' ? './' : req, { ignoreSearch: req.mode === 'navigate' });
      if (hit) return hit;
      if (req.mode === 'navigate') return new Response(
        '<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><body style="font:18px system-ui;padding:32px;background:#141018;color:#fff"><h1>No connection</h1><p>The app needs internet to load your workout. Turn Wi-Fi off to use mobile data (or the other way round), then pull down to reload.</p><button onclick="location.reload()" style="font:inherit;padding:12px 20px">Try again</button>',
        { headers: { 'Content-Type': 'text/html' } });
      throw err;
    }
  })());
});
