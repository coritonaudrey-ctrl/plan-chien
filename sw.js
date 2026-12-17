// Plan chien réactif : tout est mis en cache pour fonctionner sans connexion.
// Change VERSION à chaque mise à jour des fichiers pour que les téléphones la récupèrent.
const VERSION = "plan-chien-v5";
const FILES = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./boutique.js",
  "./fonts/fraunces-600.woff2",
  "./fonts/fraunces-italic.woff2",
  "./fonts/nunito.woff2",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/maskable-512.png",
  "./icons/apple-touch-icon.png"
];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  // Page : réseau d'abord (pour les mises à jour), cache si hors ligne.
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req)
        .then((res) => { const copy = res.clone(); caches.open(VERSION).then((c) => c.put("./index.html", copy)); return res; })
        .catch(() => caches.match("./index.html"))
    );
    return;
  }
  // Polices, icônes : cache d'abord.
  e.respondWith(caches.match(req, { ignoreSearch: true }).then((hit) => hit || fetch(req)));
});
