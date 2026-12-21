"""Immagini per i social, rigenerate a ogni aggiornamento del sito.

card.png     1080×1080  "I mercati di oggi": da pubblicare su Telegram, Instagram, X, stati WhatsApp
og.png       1200×630   anteprima che compare quando qualcuno condivide un link del sito (italiano)
og-en.png    1200×630   la stessa anteprima in inglese

Serve Pillow (pip install pillow). Se manca, il sito funziona lo stesso, solo senza immagini.
"""
import os

try:
    from PIL import Image, ImageDraw, ImageFont
    DISPONIBILE = True
except ImportError:
    DISPONIBILE = False

FONDO, FONDO_2 = (11, 29, 57), (19, 41, 77)
BIANCO, GRIGIO, LINEA = (255, 255, 255), (170, 182, 200), (40, 60, 92)
ACCENTO, SU, GIU, PIATTO = (110, 168, 255), (74, 222, 128), (248, 113, 113), (170, 182, 200)

_FONT = {
    True: ["C:/Windows/Fonts/segoeuib.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
           "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"],
    False: ["C:/Windows/Fonts/segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf", "C:/Windows/Fonts/arial.ttf"],
}


def font(dim, grassetto=False):
    for p in _FONT[grassetto]:
        if os.path.exists(p):
            return ImageFont.truetype(p, dim)
    return ImageFont.load_default(dim)


# Simbolo del marchio: il mondo (cerchio) con dentro le candele di borsa.
# Ogni candela: (posizione x, corpo dall'alto, corpo al basso, stoppino dall'alto, stoppino al basso, sale?)
# in frazioni del raggio, partendo dal centro.
CANDELE = [(-0.44, 0.19, 0.50, 0.0, 0.62, True), (-0.16, 0.0, 0.31, -0.19, 0.44, False),
           (0.16, -0.25, 0.19, -0.44, 0.31, True), (0.44, -0.56, -0.06, -0.72, 0.06, True)]


def simbolo(d, cx, cy, r):
    w = max(2, round(r * 0.09))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=BIANCO, width=w)
    bw, sw = r * 0.2, max(1, round(r * 0.04))
    for dx, bt, bb, st, sb, sale in CANDELE:
        x = cx + dx * r
        d.line((x, cy + st * r, x, cy + sb * r), fill=BIANCO, width=sw)
        d.rounded_rectangle((x - bw / 2, cy + bt * r, x + bw / 2, cy + bb * r), radius=max(1, int(r * 0.04)),
                            fill=SU if sale else GIU)


def _logo(d, x, y, r):
    """Icona del marchio: simbolo su quadrato blu arrotondato (lato 2r)."""
    d.rounded_rectangle((x, y, x + 2 * r, y + 2 * r), radius=int(r * 0.55), fill=(26, 95, 208))
    simbolo(d, x + r, y + r, r * 0.7)


def _freccia(d, x, y, dim, var):
    """Triangolo su/giù (la direzione non è affidata solo al colore)."""
    if var is None or abs(var) < 0.005:
        d.rectangle((x, y + dim * 0.35, x + dim * 0.8, y + dim * 0.65), fill=PIATTO)
        return PIATTO
    if var > 0:
        d.polygon([(x, y + dim), (x + dim * 0.9, y + dim), (x + dim * 0.45, y + dim * 0.15)], fill=SU)
        return SU
    d.polygon([(x, y + dim * 0.15), (x + dim * 0.9, y + dim * 0.15), (x + dim * 0.45, y + dim)], fill=GIU)
    return GIU


def _testo_dx(d, x_destra, y, testo, f, colore):
    w = d.textlength(testo, font=f)
    d.text((x_destra - w, y), testo, font=f, fill=colore)
    return w


def _righe(d, righe, x0, x_val, x_var, y, passo, dim):
    f_n, f_v = font(dim, True), font(dim)
    for i, r in enumerate(righe):
        yy = y + i * passo
        if i:
            d.line((x0, yy - passo * 0.18, x_var, yy - passo * 0.18), fill=LINEA, width=2)
        d.text((x0, yy), r["nome"], font=f_n, fill=BIANCO)
        _testo_dx(d, x_val, yy, r["valore"], f_v, BIANCO)
        w = _testo_dx(d, x_var, yy, r["var_txt"], f_n, SU if (r["var"] or 0) >= 0.005 else GIU if (r["var"] or 0) <= -0.005 else PIATTO)
        _freccia(d, x_var - w - dim * 0.95, yy + dim * 0.24, dim * 0.72, r["var"])


def card(righe, fg, quando, testi, sito, canale, percorso):
    """Riquadro quadrato con i numeri del giorno."""
    W = 1080
    im = Image.new("RGB", (W, W), FONDO)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 190), fill=FONDO_2)
    _logo(d, 60, 52, 42)
    d.text((168, 50), "Piazza Globale", font=font(50, True), fill=BIANCO)
    d.text((170, 112), quando, font=font(28), fill=GRIGIO)
    d.text((60, 222), testi["titolo"], font=font(40, True), fill=ACCENTO)
    passo = min(82, int(560 / max(len(righe), 1)))
    _righe(d, righe, 60, 700, 1020, 296, passo, 38)
    y = 296 + len(righe) * passo + 10
    if fg:
        d.line((60, y, 1020, y), fill=LINEA, width=2)
        d.text((60, y + 22), f'{testi["fg"]}: {fg[0]} · {fg[1]}', font=font(32, True), fill=BIANCO)
    d.rectangle((0, W - 96, W, W), fill=FONDO_2)
    piede = f"{sito}" + (f"   ·   t.me/{canale}" if canale else "")
    d.text(((W - d.textlength(piede, font=font(32, True))) / 2, W - 70), piede, font=font(32, True), fill=ACCENTO)
    im.save(percorso, optimize=True)


def anteprima(righe, quando, testi, sito, percorso):
    """Immagine orizzontale per le anteprime dei link (WhatsApp, Telegram, Facebook, X)."""
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), FONDO)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 470, H), fill=FONDO_2)
    _logo(d, 56, 70, 44)
    d.text((56, 180), "Piazza", font=font(64, True), fill=BIANCO)
    d.text((56, 250), "Globale", font=font(64, True), fill=BIANCO)
    y = 350
    for riga in testi["slogan"]:
        d.text((56, y), riga, font=font(30), fill=GRIGIO)
        y += 42
    d.text((56, H - 70), sito, font=font(26, True), fill=ACCENTO)
    d.text((520, 58), testi["titolo"], font=font(34, True), fill=ACCENTO)
    d.text((520, 104), quando, font=font(24), fill=GRIGIO)
    # un po' di tutto: borsa italiana e americana, cambio, materie prime, crypto
    preferite = ["FTSE MIB", "S&P 500", "EUR/USD", "Oro", "Gold", "Brent", "Bitcoin"]
    scelte = [r for r in righe if r["nome"] in preferite] or righe
    _righe(d, scelte[:6], 520, 920, 1150, 170, 74, 32)
    im.save(percorso, optimize=True)


def genera_tutte(cartella, righe, fg, quando, sito, canale):
    """righe: [{"nome", "valore", "var", "var_txt"}] in italiano; quando e fg in entrambe le lingue."""
    if not DISPONIBILE:
        print("  immagini social saltate (pip install pillow)")
        return []
    testi = {
        "it": {"titolo": "I mercati di oggi", "fg": "Crypto Fear & Greed",
               "slogan": ["Mercati, economia, crypto", "e mondo: cosa conta adesso,", "in parole semplici."]},
        "en": {"titolo": "Markets today", "fg": "Crypto Fear & Greed",
               "slogan": ["Markets, economy, crypto", "and the world: what matters", "now, in plain words."]},
    }
    fatti = []
    card(righe["it"], fg.get("it"), quando["it"], testi["it"], sito, canale, os.path.join(cartella, "card.png"))
    anteprima(righe["it"], quando["it"], testi["it"], sito, os.path.join(cartella, "og.png"))
    anteprima(righe["en"], quando["en"], testi["en"], sito, os.path.join(cartella, "og-en.png"))
    fatti += ["card.png", "og.png", "og-en.png"]
    return fatti
