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


def copertina(percorso):
    """Copertina fissa per tutti i reel (1080×1920). Tutto il testo sta nella fascia centrale 3:4,
    l'unica che si vede nella griglia del profilo di TikTok e Instagram."""
    W, H, s = 1080 * 2, 1920 * 2, 2
    im = _sfumato(W, H, (12, 32, 66), (6, 18, 40)).convert("RGBA")
    # grafico a candele sullo sfondo, appena visibile, in salita
    fondo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = ImageDraw.Draw(fondo)
    prezzi = [0, .5, .2, .9, 1.4, 1.1, 1.8, 2.5, 2.2, 2.9, 3.6, 3.3, 4.1, 4.8]
    passo = (W - 120 * s) / len(prezzi)
    for i in range(1, len(prezzi)):
        a, b = prezzi[i - 1], prezzi[i]
        x = 60 * s + passo * (i + 0.5)
        y = lambda v: (1650 - v * 190) * s
        col = (74, 222, 128, 46) if b >= a else (248, 113, 113, 46)
        f.line((x, y(max(a, b) + .3), x, y(min(a, b) - .3)), fill=(255, 255, 255, 34), width=5 * s)
        f.rounded_rectangle((x - passo * .3, y(max(a, b)), x + passo * .3, y(min(a, b)) + 6 * s), radius=8 * s, fill=col)
    im = Image.alpha_composite(im, fondo).convert("RGB")
    d = ImageDraw.Draw(im)

    def centro(y, testo, fnt, colore):
        d.text(((W - d.textlength(testo, font=fnt)) / 2, y * s), testo, font=fnt, fill=colore)

    lato = 280 * s
    icona, maschera = _icona(lato, lato * 0.34, angoli=int(lato * 0.24))
    im.paste(icona, ((W - lato) // 2, 330 * s), maschera)
    centro(690, "I MERCATI", I.font(170 * s, True), I.BIANCO)
    centro(880, "DI OGGI", I.font(170 * s, True), I.BIANCO)
    pill = "in 20 secondi"
    fp = I.font(64 * s, True)
    lw = d.textlength(pill, font=fp)
    d.rounded_rectangle(((W - lw) / 2 - 50 * s, 1110 * s, (W + lw) / 2 + 50 * s, 1220 * s), radius=55 * s, fill=(26, 95, 208))
    centro(1124, pill, fp, I.BIANCO)
    centro(1275, "Borsa · Crypto · Oro · Petrolio · Cambi", I.font(46 * s), I.GRIGIO)
    centro(1490, "Piazza Globale", I.font(64 * s, True), I.BIANCO)
    centro(1575, "ogni sera i numeri che contano", I.font(42 * s), I.ACCENTO)
    im.resize((1080, 1920), Image.LANCZOS).save(percorso, optimize=True)


if __name__ == "__main__":
    os.makedirs("social", exist_ok=True)
    profilo("social/logo-profilo.png")
    orizzontale("social/logo-orizzontale.png")
    copertina("social/copertina-reel.png")
    print("fatto: social/logo-profilo.png, social/logo-orizzontale.png, social/copertina-reel.png")
