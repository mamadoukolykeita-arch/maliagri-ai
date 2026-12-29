// Service worker PWA SENEKELA IA : installation + mode hors ligne sans casser l'API ni les mises à jour.
const CACHE = 'senekela-v5.0.0';
const SHELL = ['/', '/index.html', '/manifest.webmanifest', '/icon-192.png', '/icon-512.png'];
const OFFLINE_API = ['/api/reference', '/api/markets', '/api/alerts', '/api/weather/', '/api/assistant/documents'];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) => cache.addAll(SHELL)).catch(() => {}).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;
  if (event.request.method !== 'GET') return;

  // API de lecture : réseau d'abord, cache en secours (mode hors ligne)
  if (OFFLINE_API.some((p) => url.pathname.startsWith(p))) {
    event.respondWith(
      fetch(event.request).then((res) => {
        if (res.ok) {
          const copy = res.clone();
          caches.open(CACHE).then((cache) => cache.put(event.request, copy));
        }
        return res;
      }).catch(() => caches.match(event.request))
    );
    return;
  }
  // API d'écriture / scan / assistant : toujours réseau
  if (url.pathname.startsWith('/api')) return;

  // Navigation : réseau d'abord pour voir les mises à jour, cache hors ligne
  if (event.request.mode === 'navigate') {
    event.respondWith(fetch(event.request).catch(() => caches.match('/index.html')));
    return;
  }

  // Fichiers statiques : cache d'abord, réseau ensuite
  if (url.pathname.startsWith('/assets/') || url.pathname === '/manifest.webmanifest' || url.pathname.startsWith('/icon-')) {
    event.respondWith(
      caches.match(event.request).then((hit) => hit || fetch(event.request).then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((cache) => cache.put(event.request, copy));
        return res;
      }))
    );
  }
});
