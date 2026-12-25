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

## 2. Generar las tarjetas

```bash
python3 tools/make_cards.py --base-url https://www.24-7training.cl/verificacion
```

- Una fila por persona en `tools/members.csv` (`token,nombre,estado,vigencia,foto`). Deja `token` vacío y se crea solo.
- **`members.csv` es secreto:** no va al repo. Guarda una copia; sin él no se pueden regenerar las mismas tarjetas.
- En el repo solo se publica la huella SHA-256 de cada código (`verificacion/miembro/data/`).
- Para dar de baja: `estado` = `inactivo`, correr el script y subir.
- La app del guardia está en `/verificacion/app/` y avisa si una tarjeta se repite en menos de 1 hora.

## 4. Tarjetas digitales

Cada PDF es una sola pantalla 9:16 (logo, QR y nombre) para mostrar desde el teléfono. No se imprimen. En el modo B sale un PDF por persona.

## 5. Cuando pases el proyecto a Claude Code

- El logo está en `verificacion/assets/logo.png` (PNG con fondo transparente): lo usan las páginas y las tarjetas.
- El color de marca está en `--accent` (`verificacion/assets/style.css`) y `ACCENT` (`tools/make_cards.py`).
- Cuando quieran un dominio propio, agrégalo en Settings → Pages → Custom domain y vuelve a generar las tarjetas con la URL nueva.
