"""Logo di Piazza Globale per i social: il mondo con dentro le candele di borsa (stesso simbolo di sito, card e reel).

Uso: python logo.py  →  cartella social/
  logo-profilo.png      1080×1080  immagine profilo (Instagram, TikTok, Telegram, YouTube, X): regge il ritaglio rotondo
  logo-orizzontale.png  1600×500   logo con il nome, per copertine e intestazioni
"""
import os

from PIL import Image, ImageDraw

import immagini as I

CHIARO, SCURO = (44, 120, 240), (14, 40, 84)
S = 4  # disegno 4 volte più grande e poi riduco: bordi lisci


def _sfumato(w, h, c1, c2):
    """Sfumatura diagonale da c1 (in alto a sinistra) a c2 (in basso a destra)."""
    g = Image.new("L", (256, 256))
    g.putdata([(x + y) // 2 for y in range(256) for x in range(256)])
    g = g.resize((w, h), Image.BILINEAR)
    return Image.composite(Image.new("RGB", (w, h), c2), Image.new("RGB", (w, h), c1), g)


def _icona(lato, r_simbolo, angoli=0):
    """Fondo sfumato con meridiano ed equatore appena accennati, poi il simbolo."""
    im = _sfumato(lato, lato, CHIARO, SCURO).convert("RGBA")
    c, r = lato / 2, r_simbolo
    velo = Image.new("RGBA", (lato, lato), (0, 0, 0, 0))
    v = ImageDraw.Draw(velo)
    w = int(r * 0.04)
    v.line((c - r * 0.93, c, c + r * 0.93, c), fill=(255, 255, 255, 70), width=w)
    v.ellipse((c - r * 0.42, c - r, c + r * 0.42, c + r), outline=(255, 255, 255, 70), width=w)
    im = Image.alpha_composite(im, velo).convert("RGB")
    I.simbolo(ImageDraw.Draw(im), c, c, r)
    if angoli:
        m = Image.new("L", (lato, lato), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, lato, lato), radius=angoli, fill=255)
        return im, m
    return im, None


def profilo(percorso):
    L = 1080 * S
    im, _ = _icona(L, L * 0.32)   # resta ben dentro il cerchio del ritaglio
    im.resize((1080, 1080), Image.LANCZOS).save(percorso, optimize=True)


def orizzontale(percorso):
    W, H = 1600 * S, 500 * S
    im = Image.new("RGB", (W, H), I.FONDO)
    d = ImageDraw.Draw(im)
    lato = 300 * S
    x, y = 110 * S, (H - lato) // 2
    icona, maschera = _icona(lato, lato * 0.34, angoli=int(lato * 0.24))
    im.paste(icona, (x, y), maschera)
    tx = x + lato + 70 * S
    d.text((tx, 120 * S), "Piazza Globale", font=I.font(150 * S, True), fill=I.BIANCO)
    d.text((tx + 6 * S, 310 * S), "Mercati, economia e mondo in parole semplici", font=I.font(52 * S), fill=I.GRIGIO)
    im.resize((1600, 500), Image.LANCZOS).save(percorso, optimize=True)


if __name__ == "__main__":
    os.makedirs("social", exist_ok=True)
    profilo("social/logo-profilo.png")
    orizzontale("social/logo-orizzontale.png")
    print("fatto: social/logo-profilo.png, social/logo-orizzontale.png")
