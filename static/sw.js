// Clear all caches and unregister on install
self.addEventListener('install', () => {
  self.skipWaiting();
  caches.keys().then(keys => keys.forEach(k => caches.delete(k)));
});
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then(keys => Promise.all(keys.map(k => caches.delete(k))))
    .then(() => self.clients.claim())
  );
});
// No caching — pass everything through to the server
self.addEventListener('fetch', () => {});
