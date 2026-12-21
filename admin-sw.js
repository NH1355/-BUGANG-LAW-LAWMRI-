// 부강 홈페이지 공유(admin.html) 설치용 — 범위는 /admin 으로 한정, 캐시하지 않고 그대로 통과시킨다.
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', function () {});
