// Decide si un QR escaneado corresponde a un miembro vigente.
// Devuelve el código si el QR es una tarjeta de 24-7training.cl; si no, null.
function codigoDeTarjeta(texto) {
  var u;
  try { u = new URL(texto); } catch (e) { return null; }
  if (u.protocol !== "https:" || !/^(www\.)?24-7training\.cl$/.test(u.host)) return null;
  if (u.pathname !== "/verificacion/miembro/") return null;
  var id = u.searchParams.get("id") || "";
  return /^[A-Za-z0-9_-]{4,64}$/.test(id) ? id : null;
}
function vigente(m, ahora) {
  return m.estado === "activo" && (!m.vigencia || new Date(m.vigencia + "T23:59:59") >= ahora);
}
// El archivo de cada miembro se llama como la huella SHA-256 de su código:
// así los códigos de las tarjetas no quedan publicados en ninguna parte.
function huella(id) {
  return crypto.subtle.digest("SHA-256", new TextEncoder().encode(id)).then(function (b) {
    return Array.from(new Uint8Array(b), function (x) { return x.toString(16).padStart(2, "0"); }).join("");
  });
}
if (typeof module !== "undefined") module.exports = { codigoDeTarjeta: codigoDeTarjeta, vigente: vigente, huella: huella };
