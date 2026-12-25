// node tools/test_verificar.js
const assert = require("assert");
const { codigoDeTarjeta: c, vigente: v, huella } = require("../verificacion/app/verificar.js");
const base = "https://www.24-7training.cl/verificacion/miembro/?id=";
assert.strictEqual(c(base + "izMaVqvB"), "izMaVqvB");
for (const malo of ["hola", base, base + "../x", base.replace("https", "http") + "abcd",
  "https://24-7training.cl.falso.com/verificacion/miembro/?id=abcd",
  "https://www.24-7training.cl/otra/?id=abcd"]) assert.strictEqual(c(malo), null, malo);
const hoy = new Date("2027-12-31T12:00:00");
assert(v({ estado: "activo", vigencia: "2027-12-31" }, hoy));
assert(!v({ estado: "inactivo", vigencia: "2027-12-31" }, hoy));
assert(!v({ estado: "activo", vigencia: "2027-12-30" }, hoy));
huella("abc").then((h) => {
  assert.strictEqual(h, require("crypto").createHash("sha256").update("abc").digest("hex"));
  console.log("OK");
});
