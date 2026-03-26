const CACHE = 'morning-brief-v1';
const ASSETS = ['./index.html', './manifest.json'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)));
  self.skipWaiting();
});

self.addEventListener('activate', e => {
  e.waitUntil(self.clients.claim());
});

self.addEventListener('fetch', e => {
  e.respondWith(
    caches.match(e.request).then(r => r || fetch(e.request))
  );
});

// Handle notification click — open the app
self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(
    clients.matchAll({ type: 'window', includeUncontrolled: true }).then(list => {
      if (list.length > 0) {
        list[0].focus();
        list[0].postMessage({ type: 'OPEN_BRIEF' });
      } else {
        clients.openWindow('./index.html?autoplay=1');
      }
    })
  );
});

// Alarm: check every minute if it's 7:30
self.addEventListener('message', e => {
  if (e.data && e.data.type === 'SCHEDULE_ALARM') {
    scheduleAlarm();
  }
});

function scheduleAlarm() {
  // Re-schedule every day
  const now = new Date();
  const next = new Date();
  next.setHours(7, 30, 0, 0);
  if (now >= next) next.setDate(next.getDate() + 1);
  const delay = next - now;

  setTimeout(() => {
    self.registration.showNotification('☀️ Morning Brief', {
      body: 'Tvůj ranní brief je připraven',
      icon: './icon-192.png',
      badge: './icon-192.png',
      tag: 'morning-brief',
      renotify: true,
      requireInteraction: true,
      data: { url: './index.html?autoplay=1' }
    });
    scheduleAlarm(); // Schedule next day
  }, delay);
}

// Start alarm on SW activation
scheduleAlarm();
