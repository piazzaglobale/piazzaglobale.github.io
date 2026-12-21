"""Logo di Piazza Globale per i social: lo stesso mappamondo dell'icona del sito.

Uso: python logo.py  →  cartella social/
  logo-profilo.png      1080×1080  immagine profilo (Instagram, TikTok, Telegram, YouTube, X): regge il ritaglio rotondo
  logo-orizzontale.png  1600×500   logo con il nome, per copertine e intestazioni
"""
import os

from PIL import Image, ImageDraw

import immagini as I

BLU, BLU_SCURO = (26, 95, 208), (14, 62, 150)
S = 4  # disegno 4 volte più grande e poi riduco: bordi lisci


def _sfumato(w, h, c1, c2):
    """Sfumatura diagonale da c1 (in alto a sinistra) a c2 (in basso a destra)."""
    g = Image.new("L", (256, 256))
    g.putdata([(x + y) // 2 for y in range(256) for x in range(256)])
    g = g.resize((w, h), Image.BILINEAR)
    return Image.composite(Image.new("RGB", (w, h), c2), Image.new("RGB", (w, h), c1), g)


def mappamondo(d, cx, cy, r, colore=(255, 255, 255)):
    """Cerchio, meridiano ed equatore: stesse proporzioni della favicon (r 9, meridiano 4, tratto 2,4 su 32)."""
    w = int(r * 0.26)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=colore, width=w)
    d.ellipse((cx - r * 0.44, cy - r, cx + r * 0.44, cy + r), outline=colore, width=int(w * 0.92))
    d.rectangle((cx - r + w * 0.5, cy - w * 0.46, cx + r - w * 0.5, cy + w * 0.46), fill=colore)  # resta dentro il cerchio


def profilo(percorso):
    L = 1080 * S
    im = _sfumato(L, L, (40, 112, 232), BLU_SCURO)
    d = ImageDraw.Draw(im)
    mappamondo(d, L / 2, L / 2, L * 0.25)   # resta ben dentro il cerchio del ritaglio
    im.resize((1080, 1080), Image.LANCZOS).save(percorso, optimize=True)


def orizzontale(percorso):
    W, H = 1600 * S, 500 * S
    im = Image.new("RGB", (W, H), I.FONDO)
    d = ImageDraw.Draw(im)
    lato = 300 * S
    x, y = 110 * S, (H - lato) // 2
    icona = _sfumato(lato, lato, (40, 112, 232), BLU_SCURO)
    maschera = Image.new("L", (lato, lato), 0)
    ImageDraw.Draw(maschera).rounded_rectangle((0, 0, lato, lato), radius=int(lato * 0.24), fill=255)
    im.paste(icona, (x, y), maschera)
    mappamondo(d, x + lato / 2, y + lato / 2, lato * 0.28)
    tx = x + lato + 70 * S
    d.text((tx, 120 * S), "Piazza Globale", font=I.font(150 * S, True), fill=I.BIANCO)
    d.text((tx + 6 * S, 310 * S), "Mercati, economia e mondo in parole semplici", font=I.font(52 * S), fill=I.GRIGIO)
    im.resize((1600, 500), Image.LANCZOS).save(percorso, optimize=True)


if __name__ == "__main__":
    os.makedirs("social", exist_ok=True)
    profilo("social/logo-profilo.png")
    orizzontale("social/logo-orizzontale.png")
    print("fatto: social/logo-profilo.png, social/logo-orizzontale.png")
