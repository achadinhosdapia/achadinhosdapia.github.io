"use strict";
const CACHE = "achadinhos-v10";
const ARQUIVOS = ["/", "/index.html", "/style.css", "/app.js", "/offers.json", "/jogo.html", "/sobre.html", "/contato.html", "/politica-de-privacidade.html", "/termos-de-uso.html", "/img/logo.png", "/img/achadinho-mascote.jpg"];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ARQUIVOS)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  // ofertas sempre da rede primeiro (preço fresco); resto cache-first
  if (e.request.url.includes("offers.json")) {
    e.respondWith(fetch(e.request).then(r => { const cp = r.clone(); caches.open(CACHE).then(c => c.put(e.request, cp)); return r; }).catch(() => caches.match(e.request)));
    return;
  }
  e.respondWith(caches.match(e.request).then(r => r || fetch(e.request)));
});
