# Verificación 24/7 Training

Sistema simple para que el guardia del colegio escanee el QR de la tarjeta y vea que la persona pertenece a **24/7 Training**.

Es un sitio estático (solo HTML), así que se puede publicar gratis con **GitHub Pages**.

## Qué trae

| Archivo | Qué es |
|---|---|
| `verificacion/index.html` | Página general: solo pide escanear el QR; no aprueba a nadie. Las tarjetas usan `miembro/?id=CODIGO`. No usar `--modo A`. |
| `verificacion/miembro/index.html` | **Opción B (plan B):** página con nombre, foto y vigencia de cada persona. Se abre con `/miembro/?id=CODIGO`. |
| `verificacion/miembro/data/` | Un archivo `.json` por persona (los genera el script). **Los de ejemplo son de prueba: bórralos antes de usar de verdad.** |
| `tools/make_cards.py` | Genera el QR y las tarjetas en PDF listos para imprenta. |
| `tools/members.csv` | Lista de miembros para la Opción B. |
| `verificacion/assets/logo.png` | Logo con fondo transparente (páginas y tarjetas). |
| `verificacion/assets/style.css` | Colores y estilos. El color de marca está en la variable `--accent`. |

## 1. Subir la prueba a GitHub Pages

1. Crea un repositorio público en tu GitHub, por ejemplo `verificacion-247-training`, y sube todo el contenido de esta carpeta.
2. En el repo: **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `(root)` → Save**.
3. Después de 1 a 2 minutos queda publicado en `https://TU-USUARIO.github.io/verificacion-247-training/`.
4. Ábrelo en el celular y revisa que se vea bien.

## 2. Generar el QR y la tarjeta

Requisitos: Python 3 y `pip install segno reportlab`.

```bash
# Opción A: una tarjeta para todos
python3 tools/make_cards.py --base-url https://TU-USUARIO.github.io/verificacion-247-training

# Opción B (plan B): una tarjeta por persona, con nombre
python3 tools/make_cards.py --base-url https://www.24-7training.cl/verificacion --modo B
```

Los archivos quedan en `out/`:

- `tarjeta_general.pdf` (una pantalla 9:16), más `qr_general.svg` y `qr_general.png`.
- `tarjeta_<nombre>_<codigo>.pdf` (Opción B: uno por persona).

**Importante:** el QR queda grabado con la URL que le pases en `--base-url`. Cuando tengan el dominio definitivo, vuelve a generar las tarjetas **antes de imprimir**. Una vez impresas no se puede cambiar.

## 3. Plan B: activar nombre y foto

1. Completa `tools/members.csv`: una fila por persona (`nombre`, `estado` = `activo` o `inactivo`, `vigencia` = `AAAA-MM-DD`, `foto` opcional). Deja `token` vacío: el script crea un código aleatorio.
2. Las fotos van en `verificacion/miembro/fotos/` y en el CSV se escribe solo el nombre del archivo (ej. `juan.jpg`). Cuadradas y livianas (menos de 200 KB).
3. Corre el script con `--modo B`, sube al repo `verificacion/miembro/data/` y las fotos, y entrega a cada persona su PDF de `out/`.
4. Para dar de baja a alguien: cambia su `estado` a `inactivo`, vuelve a correr el script y sube los cambios. La tarjeta pasa a decir "Membresía inactiva" sin reimprimir nada.

Ojo con los datos: en GitHub Pages los archivos de `verificacion/miembro/data/` son públicos. Los códigos son aleatorios y no hay una lista que se pueda recorrer, pero quien conozca un código puede ver ese JSON. Por eso solo se guarda nombre, foto y vigencia (nada de RUT ni teléfono). Si el colegio exige más control, ese es el momento de pasar a un sistema con base de datos.

## 4. Tarjetas digitales

Cada PDF es una sola pantalla 9:16 (logo, QR y nombre) para mostrar desde el teléfono. No se imprimen. En el modo B sale un PDF por persona.

## 5. Cuando pases el proyecto a Claude Code

- El logo está en `verificacion/assets/logo.png` (PNG con fondo transparente): lo usan las páginas y las tarjetas.
- El color de marca está en `--accent` (`verificacion/assets/style.css`) y `ACCENT` (`tools/make_cards.py`).
- Cuando quieran un dominio propio, agrégalo en Settings → Pages → Custom domain y vuelve a generar las tarjetas con la URL nueva.
