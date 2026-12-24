// Service worker of the SAA-C03 simulator (docs/specs/008-pwa.md).
// Same-site requests: network-first with a timeout, so new questions arrive as soon as
// there is a connection and the last downloaded version is used offline.
// Google Fonts: cache-first. Bump VERSION only when this file's logic changes.
const VERSION = "saa-v11";  // v11: schema.js writes the map, spec 040; v10: schema.js + study/schema.json, spec 039; v9: final.js, spec 028; v8: study.js + study/index.json, spec 027; v2: app split (spec 015); v3: cards.json (spec 021); v4: learn.json + learn.js, spec 023; v5: labs.js, spec 025; v6: guide.json, spec 026; v7: cards.json removed (flashcards dropped)
const SHELL = [
  "./", "index.html", "styles.css", "app.js", "diagrams.js", "learn.js", "study.js", "labs.js", "final.js", "schema.js", "bank.json", "topics.json", "learn.json", "guide.json", "study/index.json", "study/schema.json", "credits.txt", "manifest.json",
  "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png", "icons/apple-touch-icon.png",
];
const NETWORK_TIMEOUT_MS = 4000;
const FONT_HOSTS = ["fonts.googleapis.com", "fonts.gstatic.com"];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(VERSION)
      .then((cache) => cache.addAll(SHELL.map((url) => new Request(url, { cache: "reload" }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

function withTimeout(promise, ms) {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error("timeout")), ms);
    promise.then((v) => { clearTimeout(timer); resolve(v); }, (e) => { clearTimeout(timer); reject(e); });
  });
}

async function networkFirst(request) {
  const cache = await caches.open(VERSION);
  try {
    const response = await withTimeout(fetch(request, { cache: "no-cache" }), NETWORK_TIMEOUT_MS);
    if (response.ok) await cache.put(request, response.clone());
    return response;
  } catch (err) {
    const cached = await cache.match(request, { ignoreSearch: true });
    if (cached) return cached;
    if (request.mode === "navigate") {
      const shell = await cache.match("index.html");
      if (shell) return shell;
    }
    throw err;
  }
}

async function cacheFirst(request) {
  const cache = await caches.open(VERSION);
  const cached = await cache.match(request);
  if (cached) return cached;
  const response = await fetch(request);
  if (response.ok || response.type === "opaque") await cache.put(request, response.clone());
  return response;
}

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin === self.location.origin) {
    event.respondWith(networkFirst(request));
  } else if (FONT_HOSTS.includes(url.hostname)) {
    event.respondWith(cacheFirst(request));
  }
  // Anything else (for example the AWS documentation links) goes to the network as usual.
});
