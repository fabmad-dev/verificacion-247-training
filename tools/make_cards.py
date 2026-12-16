#!/usr/bin/env python3
"""Verificación 24/7 Training: genera el QR y las tarjetas PVC.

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
DATA_DIR = ROOT / "miembro" / "data"
LOGO_PNG = ROOT / "assets" / "logo.png"

ACCENT = HexColor("#0b8048")   # mismo color de assets/style.css
BG = HexColor("#0b0b0c")
GREY = HexColor("#9a9aa2")

# Tarjeta CR80 (credencial estándar) + 3 mm de sangrado por lado, que pide la imprenta.
CARD_W, CARD_H, BLEED = 85.6 * mm, 54 * mm, 3 * mm
PAGE_W, PAGE_H = CARD_W + 2 * BLEED, CARD_H + 2 * BLEED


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


def draw_logo(c, cx, top_y, width):
    if LOGO_PNG.exists():
        c.drawImage(str(LOGO_PNG), cx - width / 2, top_y - width * 0.42, width=width,
                    height=width * 0.42, preserveAspectRatio=True, anchor="c", mask="auto")
        return
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 30)
    c.drawCentredString(cx, top_y - 12 * mm, "24/7")
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(cx, top_y - 17.5 * mm, "T R A I N I N G")


def page_front(c, nombre=None):
    c.setPageSize((PAGE_W, PAGE_H))
    c.setFillColor(BG)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, 0, PAGE_W, BLEED + 5 * mm, stroke=0, fill=1)   # franja inferior (llega al sangrado)
    draw_logo(c, PAGE_W / 2, PAGE_H - BLEED - 8 * mm, 52 * mm)
    c.setFillColor(GREY)
    c.setFont("Helvetica", 7)
    c.drawCentredString(PAGE_W / 2, BLEED + 14 * mm, "TARJETA DE MIEMBRO" if not nombre else "MIEMBRO")
    if nombre:
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 13)
        c.drawCentredString(PAGE_W / 2, BLEED + 8.2 * mm, nombre[:32])
    c.showPage()


def page_back(c, url, pie):
    c.setPageSize((PAGE_W, PAGE_H))
    c.setFillColor(BG)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    box = 34 * mm                                   # cuadro blanco (incluye zona de silencio)
    bx, by = (PAGE_W - box) / 2, BLEED + 8 * mm
    c.setFillColor(white)
    c.roundRect(bx, by, box, box, 2 * mm, stroke=0, fill=1)
    draw_qr(c, url, bx + 3 * mm, by + 3 * mm, box - 6 * mm)   # QR de 28 mm
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(PAGE_W / 2, PAGE_H - BLEED - 5 * mm, "ESCANEA PARA VERIFICAR")
    c.setFillColor(GREY)
    c.setFont("Helvetica", 6)
    c.drawCentredString(PAGE_W / 2, BLEED + 3.5 * mm, pie)
    c.showPage()


def save_qr_files(url, stem):
    q = segno.make(url, error="q", micro=False)
    q.save(OUT / f"{stem}.svg", scale=10, border=4)
    q.save(OUT / f"{stem}.png", scale=20, border=4)


def modo_a(base):
    url = base.rstrip("/") + "/"
    c = canvas.Canvas(str(OUT / "tarjeta_general.pdf"), pagesize=(PAGE_W, PAGE_H))
    c.setTitle("Tarjeta 24/7 Training")
    page_front(c)
    page_back(c, url, url.replace("https://", "").rstrip("/"))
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
    c = canvas.Canvas(str(OUT / "tarjetas_miembros.pdf"), pagesize=(PAGE_W, PAGE_H))
    c.setTitle("Tarjetas de miembros 24/7 Training")
    for r in rows:
        token = r["token"].strip()
        data = {"nombre": r["nombre"].strip(), "estado": (r.get("estado") or "activo").strip().lower(),
                "vigencia": (r.get("vigencia") or "").strip(), "foto": (r.get("foto") or "").strip()}
        (DATA_DIR / f"{token}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        url = f"{base.rstrip('/')}/miembro/?id={token}"
        page_front(c, data["nombre"])
        page_back(c, url, f"N° {token}")
    c.save()
    print(f"OK  Modo B  ->  {OUT/'tarjetas_miembros.pdf'}  ({len(rows)} tarjetas)")
    print(f"    Datos publicables en {DATA_DIR}  (súbelos al repo)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", required=True, help="URL base publicada, ej: https://usuario.github.io/verificacion-247-training")
    ap.add_argument("--modo", choices=["A", "B"], default="A")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    (modo_a if a.modo == "A" else modo_b)(a.base_url)
