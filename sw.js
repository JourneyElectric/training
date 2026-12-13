// Minimal service worker so Android browsers offer "Install app" (a real app icon, no browser badge).
// It caches nothing: every request goes to the network, so the plan is always current.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => { e.respondWith(fetch(e.request)); });
