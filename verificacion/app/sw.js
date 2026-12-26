// Abre al instante desde la copia guardada y la actualiza por detrás.
// Los datos de las tarjetas (.json de miembro/data) nunca se guardan.
var CACHE = "247-check-3";
self.addEventListener("fetch", function (e) {
  var url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin || url.pathname.indexOf("/miembro/") !== -1) return;
  e.respondWith(caches.open(CACHE).then(function (c) {
    return c.match(e.request).then(function (guardado) {
      var red = fetch(e.request).then(function (r) {
        if (r.ok) c.put(e.request, r.clone());
        return r;
      });
      if (!guardado) return red;
      e.waitUntil(red.catch(function () {}));
      return guardado;
    });
  }));
});
