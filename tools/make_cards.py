#!/usr/bin/env python3
"""Verificación 24/7 Training: genera el QR y las tarjetas digitales.

Modo A (por defecto): una sola tarjeta para todos. El QR apunta a la página principal.
    python3 tools/make_cards.py --base-url https://USUARIO.github.io/verificacion-247-training

Modo B (plan B): una tarjeta por persona, con nombre. El QR apunta a /miembro/?id=CODIGO
    python3 tools/make_cards.py --base-url https://USUARIO.github.io/verificacion-247-training --modo B

Requisitos:  pip install segno reportlab
Logo: si existe assets/logo.png (PNG con fondo transparente) se usa en la tarjeta;
      si no, se dibuja un logo provisorio con texto.
"""
import argparse
import csv
import json
import re
import secrets
import sys
from pathlib import Path

import segno
from reportlab.lib.colors import HexColor, white
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
CSV_PATH = Path(__file__).resolve().parent / "members.csv"
DATA_DIR = ROOT / "verificacion" / "miembro" / "data"
LOGO_PNG = ROOT / "verificacion" / "assets" / "logo.png"

ACCENT = HexColor("#0b8048")   # mismo color de assets/style.css
BG = HexColor("#0b0b0c")
GREY = HexColor("#9a9aa2")

# Tarjeta digital 9:16 para mostrar en el teléfono.
PAGE_W, PAGE_H = 90 * mm, 160 * mm


def draw_qr(c, url, x, y, size):
    """Dibuja el QR como vectores (nítido al imprimir). Corrección de error nivel Q."""
    matrix = segno.make(url, error="q", micro=False).matrix
    n = len(matrix)
    m = size / n
    c.setFillColor(BG)
    c.setStrokeColor(BG)
    c.setLineWidth(0.04 * mm)  # cierra micro-rendijas entre módulos
    for r, row in enumerate(matrix):
        col = 0
        while col < n:
            if row[col]:
                start = col
                while col < n and row[col]:
                    col += 1
                c.rect(x + start * m, y + (n - 1 - r) * m, (col - start) * m, m, stroke=1, fill=1)
            else:
                col += 1


def page_card(c, url, nombre=None):
    c.setFillColor(BG)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, 0, PAGE_W, 8 * mm, stroke=0, fill=1)
    c.drawImage(str(LOGO_PNG), 7 * mm, PAGE_H - 48 * mm, width=76 * mm, height=34 * mm,
                preserveAspectRatio=True, anchor="c", mask="auto")
    box = 64 * mm                                   # cuadro blanco (incluye zona de silencio)
    bx, by = (PAGE_W - box) / 2, 38 * mm
    c.setFillColor(white)
    c.roundRect(bx, by, box, box, 4 * mm, stroke=0, fill=1)
    draw_qr(c, url, bx + 5 * mm, by + 5 * mm, box - 10 * mm)
    c.setFillColor(GREY)
    c.setFont("Helvetica", 9)
    c.drawCentredString(PAGE_W / 2, 31 * mm, "ESCANEA PARA VERIFICAR")
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(PAGE_W / 2, 19 * mm, (nombre or "TARJETA DE MIEMBRO")[:26])
    c.showPage()


def save_qr_files(url, stem):
    q = segno.make(url, error="q", micro=False)
    q.save(OUT / f"{stem}.svg", scale=10, border=4)
    q.save(OUT / f"{stem}.png", scale=20, border=4)


def modo_a(base):
    url = base.rstrip("/") + "/"
    c = canvas.Canvas(str(OUT / "tarjeta_general.pdf"), pagesize=(PAGE_W, PAGE_H))
    c.setTitle("Tarjeta 24/7 Training")
    page_card(c, url)
    c.save()
    save_qr_files(url, "qr_general")
    print(f"OK  Modo A  ->  {OUT/'tarjeta_general.pdf'}\n    QR apunta a: {url}")


def leer_miembros():
    if not CSV_PATH.exists():
        sys.exit(f"Falta {CSV_PATH}. Columnas: token,nombre,estado,vigencia,foto")
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:                                   # genera código aleatorio si falta
        if not (r.get("token") or "").strip():
            r["token"] = secrets.token_urlsafe(6).replace("_", "x").replace("-", "y")
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:   # guarda los códigos nuevos
        w = csv.DictWriter(f, fieldnames=["token", "nombre", "estado", "vigencia", "foto"])
        w.writeheader()
        w.writerows({k: r.get(k, "") for k in w.fieldnames} for r in rows)
    return rows


def modo_b(base):
    rows = leer_miembros()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for old in DATA_DIR.glob("*.json"):              # un archivo por persona; refleja el CSV al día
        old.unlink()
    for r in rows:
        token = r["token"].strip()
        data = {"nombre": r["nombre"].strip(), "estado": (r.get("estado") or "activo").strip().lower(),
                "vigencia": (r.get("vigencia") or "").strip(), "foto": (r.get("foto") or "").strip()}
        (DATA_DIR / f"{token}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        nombre_pdf = re.sub(r"[^\w-]+", "_", data["nombre"] or "miembro")
        c = canvas.Canvas(str(OUT / f"tarjeta_{nombre_pdf}_{token}.pdf"), pagesize=(PAGE_W, PAGE_H))
        c.setTitle(f"Tarjeta 24/7 Training - {data['nombre'] or token}")
        page_card(c, f"{base.rstrip('/')}/miembro/?id={token}", data["nombre"])
        c.save()
    print(f"OK  Modo B  ->  {len(rows)} PDF en {OUT}")
    print(f"    Datos publicables en {DATA_DIR}  (súbelos al repo)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", required=True, help="URL base publicada, ej: https://usuario.github.io/verificacion-247-training")
    ap.add_argument("--modo", choices=["A", "B"], default="A")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    (modo_a if a.modo == "A" else modo_b)(a.base_url)
