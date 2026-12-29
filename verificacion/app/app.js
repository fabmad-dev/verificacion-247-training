(function () {
  var video = document.getElementById("video");
  var salida = document.getElementById("resultado");
  var boton = document.getElementById("boton");
  var lienzo = document.createElement("canvas");
  var ctx = lienzo.getContext("2d", { willReadFrequently: true });
  var stream = null, ocupado = false;
  var instalada = matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
  var pausa = 0;

  function apagar() {
    if (stream) stream.getTracks().forEach(function (t) { t.stop(); });
    stream = null;
    seguir();
    video.hidden = true;
    boton.hidden = !instalada;
  }
  // Cierra el resultado y deja la cámara lista para la siguiente persona.
  function seguir() {
    salida.hidden = true;
    ocupado = false;
    pausa = Date.now() + 1000; // da tiempo a retirar la tarjeta anterior
  }
  // tipo: "si" (verde), "no" (rojo), "duda" (no se pudo comprobar)
  function mostrar(tipo, titulo, detalle) {
    salida.className = tipo;
    salida.replaceChildren();
    [["b", { si: "✓", no: "✕", duda: "!" }[tipo]], ["h1", titulo], ["p", detalle]].forEach(function (x) {
      var n = document.createElement(x[0]);
      n.textContent = x[1];
      salida.appendChild(n);
    });
    var sig = document.createElement("button");
    sig.type = "button";
    sig.textContent = stream ? "Escanear nuevo miembro" : "Volver";
    sig.addEventListener("click", seguir);
    salida.appendChild(sig);
    salida.hidden = false;
    if (navigator.vibrate) navigator.vibrate(tipo === "si" ? 100 : [100, 80, 100]);
  }

  function comprobar(id) {
    if (!id) return mostrar("no", "No puede entrar", "Este QR no es una tarjeta de 24/7 Training.");
    var corte = new AbortController();
    var limite = setTimeout(function () { corte.abort(); }, 5000);
    // Siempre se pregunta al servidor: una tarjeta dada de baja se rechaza altiro.
    huella(id)
      .then(function (h) {
        return fetch("../miembro/data/" + h + ".json?t=" + Date.now(), { cache: "no-store", signal: corte.signal });
      })
      .then(function (r) {
        if (r.status === 404) return null;
        if (!r.ok) throw new Error(r.status);
        return r.json();
      })
      .then(function (m) {
        if (!m || !vigente(m, new Date())) return mostrar("no", "No puede entrar", "La tarjeta no existe o no está vigente.");
        mostrar("si", "Puede entrar", m.nombre || "Miembro oficial de 24/7 Training");
      })
      .catch(function () {
        mostrar("duda", "Sin conexión", "Revisa el internet y escanea de nuevo.");
      })
      .then(function () { clearTimeout(limite); });
  }

  function leer() {
    if (!stream) return;
    if (!ocupado && Date.now() > pausa && video.readyState >= 2 && video.videoWidth) {
      // Solo el cuadrado central (lo que se ve en pantalla), a baja resolución: lee más rápido.
      var lado = Math.min(video.videoWidth, video.videoHeight);
      lienzo.width = lienzo.height = Math.min(lado, 600);
      ctx.drawImage(video, (video.videoWidth - lado) / 2, (video.videoHeight - lado) / 2, lado, lado,
        0, 0, lienzo.width, lienzo.height);
      var img = ctx.getImageData(0, 0, lienzo.width, lienzo.height);
      var qr = jsQR(img.data, img.width, img.height, { inversionAttempts: "dontInvert" });
      if (qr && qr.data) {
        ocupado = true;
        comprobar(codigoDeTarjeta(qr.data));
      }
    }
    setTimeout(leer, 80);
  }

  boton.addEventListener("click", function () {
    boton.hidden = true;
    pausa = 0;
    Promise.resolve()
      .then(function () { return navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" }, audio: false }); })
      .then(function (s) {
        stream = s;
        video.srcObject = s;
        video.hidden = false;
        return video.play();
      })
      .then(leer)
      .catch(function () {
        apagar();
        mostrar("duda", "No se pudo usar la cámara", "Permite el acceso a la cámara en los ajustes del teléfono.");
      });
  });
  // La cámara se apaga si el guardia sale de la app.
  document.addEventListener("visibilitychange", function () {
    if (document.hidden && stream) apagar();
  });
  // Verificar solo aparece en la app instalada; en el navegador se explica cómo instalarla.
  var instalar = document.getElementById("instalar"), ayuda = document.getElementById("ayuda"), aviso = null;
  if (instalada) {
    boton.hidden = false;
  } else {
    // iPadOS se presenta como Mac, por eso se revisa también la pantalla táctil.
    var ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || (/Mac/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);
    ayuda.textContent = ios
      ? "Para instalarla: toca Compartir y luego Agregar a inicio. Después ábrela desde el ícono 24-7 Check."
      : "Para instalarla: toca el menú ⋮ y luego Agregar a la pantalla principal. Después ábrela desde el ícono 24-7 Check.";
    ayuda.hidden = false;
    window.addEventListener("beforeinstallprompt", function (e) {
      e.preventDefault();
      aviso = e;
      instalar.hidden = false;
    });
    instalar.addEventListener("click", function () {
      instalar.hidden = true;
      aviso.prompt();
    });
    window.addEventListener("appinstalled", function () {
      instalar.hidden = true;
      ayuda.textContent = "App instalada. Ábrela desde el ícono 24-7 Check.";
    });
  }

  // Guarda la app en el teléfono para que abra al instante.
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");
})();
