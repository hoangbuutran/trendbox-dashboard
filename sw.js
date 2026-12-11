// Service worker tối giản cho PWA: chỉ lưu sẵn giao diện + icon để mở app nhanh / khi mạng chập chờn.
// Số liệu (meta.json, data.bin, x/*.bin – đã mã hoá) LUÔN lấy mới từ mạng, không lưu.
const C = "tb-shell-v3";
const SHELL = ["./", "index.html", "manifest.webmanifest", "icons/icon-192.png?v=2", "icons/icon-512.png?v=2"];
self.addEventListener("install", e => { e.waitUntil(caches.open(C).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin) return;
  if (/\/(meta\.json|data\.bin)$/.test(u.pathname) || u.pathname.includes("/x/")) return;   // số liệu: mạng
  // giao diện: thử mạng trước (luôn bản mới), mất mạng thì dùng bản đã lưu
  e.respondWith(fetch(e.request).then(r => { const cp = r.clone(); caches.open(C).then(c => c.put(e.request, cp)); return r; })
    .catch(() => caches.match(e.request)));
});
