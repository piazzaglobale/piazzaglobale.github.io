"""Motore grafico dei video: sfondo vivo, parole animate a tempo, transizioni e scene che "recitano" la frase.

Ogni scena è una coppia (testo, visuale). La visuale è una tupla ("nome", {parametri}) presa da VISUALI, in fondo al file.
Regole dei video (dai dati dei nostri post e dei canali che crescono): il primo fotogramma mostra già il problema,
la prima frase parla di chi guarda, niente resta fermo, nessuna scena finale che invita ad andarsene.
"""
import functools
import math
import os
import random
import re

import immagini as I
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
LARGO = 880                       # larghezza massima dei testi: a destra i social mettono i pulsanti
CX = W // 2
BATTITO = 60 / 118                # stesso tempo di musica.py: i cambi di scena cadono sul battito
BIANCO, GRIGIO = (255, 255, 255), (150, 166, 192)
VERDE, ROSSO, AZZURRO, ORO, VIOLA = (52, 226, 140), (255, 84, 100), (76, 190, 255), (255, 200, 70), (150, 110, 255)
COLORI = {"verde": VERDE, "rosso": ROSSO, "azzurro": AZZURRO, "oro": ORO, "viola": VIOLA, "bianco": BIANCO}
SCURO = (7, 11, 22)

_FONT = {
    "nero": ["/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", "/usr/share/fonts/opentype/inter/Inter-Black.otf",
             "C:/Windows/Fonts/seguibl.ttf"],
    "medio": ["/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "C:/Windows/Fonts/seguisb.ttf"],
}


@functools.lru_cache(maxsize=256)
def font(dim, peso="nero"):
    for p in _FONT[peso]:
        if os.path.exists(p):
            return ImageFont.truetype(p, dim)
    return I.font(dim, True)


# ---------------------------------------------------------------- tempi e curve
def lim(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def esce(x):                      # parte veloce, arriva morbido
    return 1 - (1 - lim(x)) ** 3


def molla(x):                     # supera un po' il traguardo e torna: dà "peso" agli oggetti
    x = lim(x)
    return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2


def mix(a, b, k):
    return tuple(int(p + (q - p) * lim(k)) for p, q in zip(a, b))


def numero(v, dec=0):
    s = f"{v:,.{dec}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


# ---------------------------------------------------------------- testo e oggetti pronti (disegnati una volta sola)
@functools.lru_cache(maxsize=1500)
def scritta(testo, dim, colore=BIANCO, peso="nero", alone=0):
    """Testo su fondo trasparente, con ombra ed eventuale alone colorato."""
    f = font(dim, peso)
    x0, y0, x1, y1 = f.getbbox(testo)
    b = 34 if alone else 12
    im = Image.new("RGBA", (int(x1 - x0) + 2 * b, int(dim * 1.3) + 2 * b), colore + (0,))
    if alone:
        g = Image.new("L", im.size, 0)
        ImageDraw.Draw(g).text((b - x0, b), testo, font=f, fill=alone)
        g = g.filter(ImageFilter.GaussianBlur(15))
        im.putalpha(g)
    s = Image.new("L", im.size, 0)
    ImageDraw.Draw(s).text((b - x0, b + 5), testo, font=f, fill=150)
    om = Image.new("RGBA", im.size, (0, 0, 0, 0))
    om.putalpha(s.filter(ImageFilter.GaussianBlur(5)))
    im = Image.alpha_composite(im, om)
    ImageDraw.Draw(im).text((b - x0, b), testo, font=f, fill=colore + (255,))
    return im


def incolla(im, sp, cx, cy, scala=1.0, alfa=1.0):
    """Mette lo sprite con il centro in (cx, cy)."""
    if scala <= 0.02 or alfa <= 0.02:
        return
    if abs(scala - 1) > 0.004:
        sp = sp.resize((max(1, int(sp.width * scala)), max(1, int(sp.height * scala))), Image.BILINEAR)
    if alfa < 0.99:
        sp = sp.copy()
        sp.putalpha(sp.getchannel("A").point(lambda v: int(v * alfa)))
    im.paste(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)), sp)


def testo(im, t, cx, cy, dim, colore=BIANCO, peso="nero", alone=0, scala=1.0, alfa=1.0, largo=0):
    while largo and font(dim, peso).getlength(t) > largo and dim > 24:
        dim -= 4
    incolla(im, scritta(t, dim, colore, peso, alone), cx, cy, scala, alfa)


@functools.lru_cache(maxsize=160)
def pannello(w, h, colore=(255, 255, 255), alfa=20, raggio=44, bordo=60):
    """Vetro smerigliato: riquadro chiaro semitrasparente con bordo luminoso (bordi lisci grazie al doppio formato)."""
    m = Image.new("RGBA", (w * 2, h * 2), colore + (0,))
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((2, 2, w * 2 - 3, h * 2 - 3), radius=raggio * 2, fill=colore + (alfa,), outline=colore + (bordo,), width=5)
    return m.resize((w, h), Image.LANCZOS)


@functools.lru_cache(maxsize=60)
def disco(r, colore, alone=True):
    """Punto luminoso."""
    b = r * 3 if alone else 2
    n = 2 * (r + b)
    im = Image.new("RGBA", (n, n), colore + (0,))
    if alone:
        g = Image.new("L", (n, n), 0)
        ImageDraw.Draw(g).ellipse((b - r * 0.7, b - r * 0.7, n - b + r * 0.7, n - b + r * 0.7), fill=170)
        im.putalpha(g.filter(ImageFilter.GaussianBlur(r)))
    p = Image.new("RGBA", (n * 2, n * 2), colore + (0,))
    ImageDraw.Draw(p).ellipse((b * 2, b * 2, (n - b) * 2, (n - b) * 2), fill=colore + (255,))
    return Image.alpha_composite(im, p.resize((n, n), Image.LANCZOS))


@functools.lru_cache(maxsize=24)
def moneta_img(simbolo, colore, r):
    n = r * 4
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, n - 4, n - 4), fill=mix(colore, (0, 0, 0), .35) + (255,))
    d.ellipse((r * .16, r * .16, n - r * .16, n - r * .16), fill=colore + (255,))
    d.ellipse((r * .42, r * .42, n - r * .42, n - r * .42), fill=mix(colore, (255, 255, 255), .22) + (255,),
              outline=mix(colore, (0, 0, 0), .25) + (255,), width=max(2, r // 14))
    f = font(int(r * (2 if len(simbolo) == 1 else 1.35)))
    x0, y0, x1, y1 = f.getbbox(simbolo)
    d.text((n / 2 - (x0 + x1) / 2, n / 2 - (y0 + y1) / 2), simbolo, font=f, fill=mix(colore, (40, 20, 0), .72) + (255,))
    return im.resize((r * 2, r * 2), Image.LANCZOS)


@functools.lru_cache(maxsize=8)
def banconota_img(cifra, w=760, h=390):
    """Banconota di fantasia (non riproduce quelle vere)."""
    im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=50, fill=(38, 150, 104, 255))
    for i in range(18):
        c = mix((38, 150, 104), (120, 226, 170), i / 24)
        d.ellipse((w * 2 * .5 - 900 + i * 50, h - 900 + i * 50, w * 2 * .5 + 900 - i * 50, h + 900 - i * 50), outline=c + (255,), width=5)
    d.rounded_rectangle((26, 26, w * 2 - 27, h * 2 - 27), radius=36, outline=(205, 255, 226, 255), width=7)
    d.ellipse((w - 230, h - 230, w + 230, h + 230), fill=(20, 106, 72, 255), outline=(205, 255, 226, 255), width=7)
    f = font(190)
    d.text((w - f.getlength(cifra) / 2, h - 135), cifra, font=f, fill=(235, 255, 243, 255))
    f = font(92)
    d.text((80, 60), cifra, font=f, fill=(235, 255, 243, 255))
    d.text((w * 2 - 80 - f.getlength(cifra), h * 2 - 180), cifra, font=f, fill=(235, 255, 243, 255))
    return im.resize((w, h), Image.LANCZOS)


# ---------------------------------------------------------------- sfondo vivo
class Sfondo:
    """Luci colorate che si muovono, griglia in prospettiva che scorre e pulviscolo. Il colore segue l'umore della scena."""

    def __init__(self, seme=0):
        r = random.Random(seme)
        self.punti = [(r.random() * W, r.random() * H, r.uniform(14, 60), r.choice((2, 2, 3, 4)), r.random() * 6) for _ in range(46)]
        self.fase = r.random() * 6
        self.macchia = Image.new("L", (72, 72), 0)
        px = self.macchia.load()
        for y in range(72):
            for x in range(72):
                k = 1 - math.hypot(x - 35.5, y - 35.5) / 36
                px[x, y] = int(255 * max(0, k) ** 1.7)

    def disegna(self, t, colore, polso):
        p = Image.new("RGB", (54, 96), SCURO)
        for i, (c, forza) in enumerate(((colore, .62 + .16 * polso), ((58, 72, 210), .55), (mix(colore, VIOLA, .6), .36))):
            a = t * (.5 + .16 * i) + self.fase + i * 2.1
            r = 64 + 10 * i
            m = self.macchia.resize((r, r)).point(lambda v, forza=forza: int(v * forza))
            x, y = 27 + 24 * math.cos(a) - r / 2, (22, 74, 48)[i] + 14 * math.sin(a * 1.3) - r / 2
            p.paste(c, (int(x), int(y)), m)
        im = p.resize((W, H), Image.BICUBIC)
        d = ImageDraw.Draw(im, "RGBA")
        oriz = 1330                                              # pavimento a griglia che scorre verso chi guarda
        for i in range(-9, 10):
            d.line((CX + i * 46, oriz, CX + i * 330, H), fill=(255, 255, 255, 15), width=2)
        for i in range(12):
            k = ((i + t * 1.4) % 12) / 12
            y = oriz + (H - oriz) * k ** 2.3
            d.line((0, y, W, y), fill=(255, 255, 255, int(6 + 24 * k)), width=2)
        for x, y, v, r, f in self.punti:
            yy = (y - t * v) % H
            d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 255, 255, int(45 + 40 * math.sin(t * 2 + f))))
        return im


# ---------------------------------------------------------------- frase animata, parola per parola
def _componi(frase, dim_max=98, righe_max=4):
    parole = re.sub(r"(\d) (€|kW|CV|anni|litri)", "\\1\u00a0\\2", frase).split(" ")
    dim = dim_max
    while True:
        f = font(dim)
        sp = f.getlength(" ") * 1.25
        righe, riga, x = [], [], 0.0
        for p in parole:
            w = f.getlength(p.replace("*", ""))
            if riga and x + w > LARGO:
                righe.append((riga, x - sp))
                riga, x = [], 0.0
            riga.append((p, x, w))
            x += w + sp
        righe.append((riga, x - sp))
        if (len(righe) <= righe_max and max(r[1] for r in righe) <= LARGO) or dim <= 48:
            return dim, righe
        dim -= 4


def frase(im, t, testo_, colore, y=1130, subito=False, ritmo=.13, righe_max=4):
    """Le parole saltano dentro una alla volta; numeri e *parole* tra asterischi sono in colore. subito: già tutta visibile."""
    dim, righe = _componi(testo_, righe_max=righe_max)
    n, alto = 0, int(dim * 1.16)
    dentro = False
    for j, (riga, largo) in enumerate(righe):
        for p, x, w in riga:
            k = 1.0 if subito else lim((t - .05 - n * ritmo) / .22)
            forte = dentro or "*" in p or any(c.isdigit() for c in p)
            if p.count("*") == 1:
                dentro = not dentro
            n += 1
            if k <= 0:
                continue
            s = scritta(p.replace("*", ""), dim, colore if forte else BIANCO, "nero", 130 if forte else 0)
            onda = 1 + (.05 * max(0, math.sin((t - n * .09) * 5)) if forte else 0)
            incolla(im, s, CX - largo / 2 + x + w / 2, y + j * alto + (1 - esce(k)) * 46 + 14, molla(k) * onda, min(1, k * 2))
    return y + len(righe) * alto


# ================================================================ le visuali: funzione(im, t, durata, colore, **parametri)
# Occupano la fascia y 270-1010. avvio: secondi già trascorsi al primo fotogramma (per la scena d'apertura).
def _forma(tipo, n=60, seme=3):
    r = random.Random(seme)
    out, rum = [], 0.0
    for i in range(n):
        x = i / (n - 1)
        rum = rum * .72 + r.uniform(-1, 1) * .055
        base = {"su": x ** 1.6, "giu": 1 - x ** 1.4, "curva": x ** 2.6,
                "volatile": .5 + .4 * math.sin(x * 15) * (1 - .3 * x)}[tipo]
        out.append(base + (0 if tipo == "curva" else rum * math.sin(math.pi * x) * 1.6))
    return out


def _titolino(im, t, sotto, col):
    if sotto:
        testo(im, t, CX, 490, 42, GRIGIO, "medio", largo=840)
    else:
        testo(im, t, CX, 400, 88, col, alone=110, largo=840)


def v_linea(im, t, dur, col, forma="su", da=None, a=None, prima="", dopo=" €", dec=0, etichetta="", serie=None):
    """Grafico che si disegna da solo con il numero che scorre."""
    pt = serie or _forma(forma)
    lo, hi = min(pt), max(pt)
    pt = [(v - lo) / ((hi - lo) or 1) for v in pt]
    x0, x1, y0, y1 = 100, 980, 560, 960
    incolla(im, pannello(960, 760), CX, 640)
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(4):
        yy = y0 + i * (y1 - y0) / 3
        d.line((x0, yy, x1, yy), fill=(255, 255, 255, 22), width=2)
    k = esce(t / max(1.0, dur * .62))
    m = max(2, int(k * (len(pt) - 1)) + 1)
    pp = [(x0 + (x1 - x0 - 30) * i / (len(pt) - 1), y1 - v * (y1 - y0)) for i, v in enumerate(pt[:m])]
    f = k * (len(pt) - 1) - (m - 1)
    if m < len(pt) and f > 0:
        q = (x0 + (x1 - x0 - 30) * m / (len(pt) - 1), y1 - pt[m] * (y1 - y0))
        pp.append((pp[-1][0] + (q[0] - pp[-1][0]) * f, pp[-1][1] + (q[1] - pp[-1][1]) * f))
    for s, al in ((0, 40), (110, 26), (230, 16)):                # area sfumata sotto la linea
        d.polygon([(x, min(y1 + 30, y + s)) for x, y in pp] + [(pp[-1][0], y1 + 30), (pp[0][0], y1 + 30)], fill=col + (al,))
    for w, al in ((30, 26), (20, 44), (13, 90), (9, 255)):
        d.line(pp, fill=col + (al,), width=w, joint="curve")
    incolla(im, disco(17, col), *pp[-1], 1 + .18 * math.sin(t * 9))
    if da is not None:
        testo(im, prima + numero(da + (a - da) * k, dec) + dopo, CX, 385, 150, col, alone=110, largo=840)
    if etichetta:
        _titolino(im, etichetta, da is not None, col)


def v_barre(im, t, dur, col, voci=(), dopo=" €", dec=0):
    """voci: (etichetta, valore, colore). Le barre crescono con un rimbalzo, il numero sale insieme."""
    n = len(voci)
    mx = max(v for _, v, _ in voci)
    lw = min(250, int(860 / n) - 40)
    d = ImageDraw.Draw(im, "RGBA")
    d.line((90, 930, 990, 930), fill=(255, 255, 255, 70), width=4)
    for i, (nome, v, c) in enumerate(voci):
        c = COLORI[c]
        k = lim((t - .08 - i * .28) / .6)
        x = CX + (i - (n - 1) / 2) * (lw + 50)
        h = 520 * v / mx * molla(k)
        if h > 8:
            d.rounded_rectangle((x - lw / 2 - 10, 930 - h - 10, x + lw / 2 + 10, 930), radius=34, fill=c + (38,))
            d.rounded_rectangle((x - lw / 2, 930 - h, x + lw / 2, 930), radius=min(28, h / 2), fill=mix(c, SCURO, .38) + (255,))
            d.rounded_rectangle((x - lw / 2, 930 - h, x + lw / 2 - lw * .22, 930), radius=min(28, h / 2), fill=c + (255,))
            y = 930 - h + (h * ((t * .7 + i * .3) % 1.6))          # riflesso che scorre
            if y < 880:
                d.rectangle((x - lw / 2, y, x + lw / 2, y + 34), fill=(255, 255, 255, 40))
        testo(im, numero(v * esce(k), dec) + dopo, x, 930 - h - 58, 72, BIANCO, largo=lw + 40, alfa=min(1, k * 3))
        testo(im, nome, x, 975, 40, GRIGIO, "medio", largo=lw + 46)


def v_banconota(im, t, dur, col, cifra="100", perso=.2, da=100, a=82, dopo=" €"):
    """La banconota si sbriciola da destra: i pezzi volano via e il valore scende."""
    b = banconota_img(cifra)
    nx, ny = 20, 10
    lx, ly = b.width // nx, b.height // ny
    x0, y0 = CX - b.width // 2, 360 + int(10 * math.sin(t * 2.4))
    r = random.Random(5)
    ordine = sorted(((nx - 1 - i) + r.uniform(0, 5.5), i, j, r.uniform(-1, 1), r.random()) for i in range(nx) for j in range(ny))
    via = int(len(ordine) * perso)
    fermi = Image.new("L", b.size, 255)
    dm = ImageDraw.Draw(fermi)
    volo = []
    for q, (_, i, j, g, u) in enumerate(ordine[:via]):
        parte = q / max(1, via) * dur * .8 - .35
        if t > parte:
            dm.rectangle((i * lx, j * ly, i * lx + lx, j * ly + ly), fill=0)
            volo.append((i, j, g, u, t - parte))
    alone = scritta(" ", 10)                                       # niente alone: il contrasto basta
    del alone
    m = Image.composite(b.getchannel("A"), Image.new("L", b.size, 0), fermi)
    im.paste(b, (x0, y0), m)
    d = ImageDraw.Draw(im, "RGBA")
    for i, j, g, u, s in volo:
        if s > 1.5:
            continue
        x = x0 + i * lx + (150 + 260 * u) * s
        y = y0 + j * ly + g * 190 * s - 160 * s + 300 * s * s
        q = (1 - s / 1.6) * lx * .62
        an = s * (4 + 5 * u)
        cc = mix((120, 226, 170), ROSSO, s * 1.3) + (int(255 * (1 - s / 1.5)),)
        d.polygon([(x + q * math.cos(an + z), y + q * math.sin(an + z)) for z in (0, 1.57, 3.14, 4.71)], fill=cc)
    k = esce(t / (dur * .8))
    testo(im, numero(da + (a - da) * k) + dopo, CX, 890, 170, col, alone=130)


def v_monete(im, t, dur, col, pile=((4, ""), (7, ""), (12, "")), simbolo="€"):
    """Monete che cadono una sopra l'altra. pile: (quante, etichetta)."""
    n = len(pile)
    rx = min(120, int(400 / n))
    d = ImageDraw.Draw(im, "RGBA")
    tot = sum(q for q, _ in pile)
    messe = 0
    for i, (q, nome) in enumerate(pile):
        x = CX + (i - (n - 1) / 2) * (rx * 2 + 60)
        d.ellipse((x - rx - 14, 905, x + rx + 14, 955), fill=(0, 0, 0, 90))
        cima = 915
        for z in range(q):
            s = t + .3 - (messe / tot) * dur * .62
            messe += 1
            if s <= 0:
                continue
            y = 915 - z * 36
            k = lim(s / .26)
            y -= (1 - k * k) * 520
            cima = min(cima, y) if k >= 1 else cima
            sch = 1 + .12 * math.sin(min(1, max(0, s - .26) / .18) * math.pi)
            for dy, c in ((26, mix(ORO, (90, 40, 0), .55)), (0, ORO)):
                d.ellipse((x - rx * sch, y - 26 + dy, x + rx * sch, y + 26 + dy), fill=c + (255,))
            d.rectangle((x - rx * sch, y, x + rx * sch, y + 26), fill=mix(ORO, (90, 40, 0), .4) + (255,))
            d.ellipse((x - rx * sch, y - 26, x + rx * sch, y + 26), fill=ORO + (255,), outline=(255, 236, 170, 255), width=4)
            d.ellipse((x - rx * .66, y - 15, x + rx * .66, y + 15), outline=(196, 138, 20, 255), width=4)
        if nome and cima < 915:
            testo(im, nome, x, cima - 90, 62, BIANCO, largo=rx * 2 + 50)
    if n == 1 and not pile[0][1]:
        incolla(im, moneta_img(simbolo, ORO, 90), CX, 300)


def v_candele(im, t, dur, col, verso="giu", variazione=None, etichetta=""):
    """Candele di borsa che spuntano una dopo l'altra, con la percentuale che corre."""
    r = random.Random(11 if verso == "giu" else 8)
    n, v = 15, .5
    cand = []
    spinta = {"giu": -.052, "su": .052, "volatile": 0}[verso]
    for i in range(n):
        delta = spinta + r.uniform(-.05, .05) if verso != "volatile" else (.2 if i % 4 < 2 else -.2) * r.uniform(.5, 1.1)
        cand.append((v, v + delta, r.uniform(.01, .05), r.uniform(.01, .05)))
        v += delta
    lo = min(min(a, b) - s for a, b, _, s in cand)
    hi = max(max(a, b) + s for a, b, s, _ in cand)
    Y = lambda q: 960 - (q - lo) / (hi - lo) * 470
    incolla(im, pannello(960, 760), CX, 640)
    d = ImageDraw.Draw(im, "RGBA")
    passo = 850 / n
    for i, (a, b, s1, s2) in enumerate(cand):
        k = molla((t + .35 - i * dur * .55 / n) / .25)
        if t + .35 - i * dur * .55 / n <= 0:
            break
        x = 130 + i * passo
        c = VERDE if b >= a else ROSSO
        m = (Y(a) + Y(b)) / 2
        q = lambda y: m + (y - m) * k
        d.line((x, q(Y(max(a, b) + s1)), x, q(Y(min(a, b) - s2))), fill=c + (255,), width=5)
        su, giu = sorted((q(Y(a)), q(Y(b))))
        d.rounded_rectangle((x - 25, su - 6, x + 25, giu + 6), radius=12, fill=c + (45,))
        d.rounded_rectangle((x - 19, su, x + 19, max(giu, su + 6)), radius=7, fill=c + (255,))
    if variazione is not None:
        q = variazione * esce(t / (dur * .6) + .15)
        testo(im, f"{'+' if q > 0 else '−' if q < 0 else ''}{numero(abs(q), 0 if float(variazione).is_integer() else 2)}%", CX, 385, 160, col, alone=130)
    if etichetta:
        _titolino(im, etichetta, variazione is not None, col)


def v_griglia(im, t, dur, col, quanti=500, etichetta="", spenta=False, tutte=False):
    """Un quadratino per ogni cosa contata, con il totale che sale. spenta: una diventa rossa; tutte: diventano rosse a onda."""
    nx = max(5, round(math.sqrt(quanti * 1.6)))
    ny = math.ceil(quanti / nx)
    lato = min(900 / nx, 470 / ny)
    x0, y0 = CX - nx * lato / 2, 530
    d = ImageDraw.Draw(im, "RGBA")
    pieno = spenta or tutte
    fatte = quanti if pieno else int(quanti * esce((t + .25) / (dur * .7)))
    g = lato * .11
    for i in range(fatte):
        x, y = x0 + (i % nx) * lato, y0 + (i // nx) * lato
        luce = .5 + .5 * math.sin(t * 5 - (i % nx + i // nx) * .35)
        c = mix(mix(col, SCURO, .45), col, luce)
        if spenta:
            c = mix(mix(VERDE, SCURO, .55), VERDE, luce * .6)
            if i == int(nx * (ny // 2) + nx * .45):
                gg = lato * (.5 + .35 * abs(math.sin(t * 6)))
                d.rounded_rectangle((x - gg, y - gg, x + lato + gg, y + lato + gg), radius=lato * .3, fill=ROSSO + (110,))
                c = ROSSO
        elif tutte:
            c = mix(VERDE, ROSSO, (t * 1.5 - (i % nx) / nx - .1) * 4)
            c = mix(mix(c, SCURO, .4), c, luce)
            y += 10 * math.sin(t * 6 + i % nx * .3)
        d.rounded_rectangle((x + g, y + g, x + lato - g, y + lato - g), radius=lato * .2, fill=c + (255,))
    testo(im, numero(499 if spenta and quanti == 500 else fatte), CX, 370, 190, ROSSO if tutte else VERDE if spenta else col, alone=130)
    if etichetta:
        testo(im, etichetta, CX, 480, 42, GRIGIO, "medio", largo=840)


def v_telefono(im, t, dur, col, avvisi=()):
    """Telefono con le notifiche che arrivano. avvisi: (titolo, sottotitolo, importo, colore)."""
    w, h = 620, 780
    y0 = 262 + 6 * math.sin(t * 2)
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((CX - w / 2 - 12, y0 - 12, CX + w / 2 + 12, y0 + h + 12), radius=86, fill=col + (40,))
    d.rounded_rectangle((CX - w / 2, y0, CX + w / 2, y0 + h), radius=76, fill=(14, 19, 34, 255), outline=(120, 138, 176, 255), width=6)
    d.rounded_rectangle((CX - 86, y0 + 24, CX + 86, y0 + 58), radius=17, fill=(0, 0, 0, 255))
    testo(im, "09:41", CX, y0 + 150, 116, (226, 234, 250))
    for i, (tit, sotto, imp, c) in enumerate(avvisi):
        k = lim((t + (.5 if i == 0 else 0) - i * dur * .3) / .3)
        if k <= 0:
            continue
        c = COLORI[c]
        y = y0 + 330 + i * 178
        trema = 9 * math.sin(k * 40) * (1 - k)
        s = molla(k)
        incolla(im, pannello(760, 160, (236, 242, 255), 245, 38, 255), CX + trema, y, s)
        if k > .55:
            incolla(im, disco(26, c, False), CX - 312, y)
            for txt, f_, yy, cc in ((tit, 42, y - 26, (16, 24, 44)), (sotto, 30, y + 30, (96, 108, 134))):
                ff = font(f_, "medio")
                while ff.getlength(txt) > 370 and f_ > 20:
                    f_ -= 2
                    ff = font(f_, "medio")
                d.text((CX - 268, yy - f_ * .6), txt, font=ff, fill=cc)
            ff = font(54)
            d.text((CX + 350 - ff.getlength(imp), y - 36), imp, font=ff, fill=mix(c, (0, 0, 0), .28))


@functools.lru_cache(maxsize=4)
def _cartellino():
    im = Image.new("RGBA", (1360, 860), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 430), (260, 20), (1300, 20), (1350, 70), (1350, 790), (1300, 840), (260, 840)], fill=(250, 204, 66, 255))
    d.polygon([(50, 430), (285, 60), (1290, 60), (1310, 80), (1310, 780), (1290, 800), (285, 800)], outline=(150, 96, 0, 255), width=6)
    d.ellipse((160, 375, 270, 485), fill=(0, 0, 0, 0), outline=(150, 96, 0, 255), width=10)
    return im.resize((680, 430), Image.LANCZOS)


def v_prezzi(im, t, dur, col, da=100, a=50, bollino="−50%", vero=True):
    """Cartellino del prezzo: il vecchio prezzo viene sbarrato, quello nuovo cade al suo posto."""
    dond = 5 * math.sin(t * 3.2) * (1 if t > .3 else .4)
    c = _cartellino().rotate(dond, Image.BICUBIC, expand=True)
    im.paste(c, (CX - c.width // 2, 590 - c.height // 2), c)
    k = lim((t - .15) / .3)
    ink = (60, 34, 0)
    testo(im, numero(da) + " €", CX + 40, 505, 104, ink)
    d = ImageDraw.Draw(im, "RGBA")
    if k > 0:
        d.line((CX - 110, 545, CX - 110 + 310 * esce(k), 545 - 70 * esce(k)), fill=ROSSO + (255,), width=16)
    k2 = lim((t - .5) / .28)
    if k2 > 0:
        testo(im, numero(a) + " €" + ("" if vero else "?"), CX + 45, 655, 190, ink, scala=2.4 - 1.4 * esce(k2), alfa=k2, largo=450)
    if bollino:
        k3 = lim((t + .4) / .3)
        s = molla(k3) * (1 + .05 * math.sin(t * 7))
        incolla(im, disco(118, ROSSO if vero else GRIGIO, False), CX + 300, 370, s)
        testo(im, bollino, CX + 300, 370, 82, BIANCO, scala=s, largo=210)
        if not vero:
            d.line((CX + 200, 450, CX + 400, 290), fill=ROSSO + (255,), width=20)
            d.line((CX + 200, 290, CX + 400, 450), fill=ROSSO + (255,), width=20)


def v_confronto(im, t, dur, col, a=("", "", "bianco"), b=("", "", "bianco"), segno="≠"):
    """Due riquadri che si scontrano: (etichetta, valore, colore)."""
    urto = lim((t + .22) / .32)
    for lato, (nome, val, c) in ((-1, a), (1, b)):
        c = COLORI[c]
        y = 440 if lato < 0 else 840
        x = CX + lato * (1 - esce(urto)) * 900
        x += 12 * math.sin(t * 60) * max(0, 1 - abs(t + .22 - .36) / .16)
        x += lato * 8 * math.sin(t * 2.2)
        incolla(im, pannello(860, 300, c, 34, 54, 150), x, y)
        testo(im, nome, x, y - 82, 48, (214, 224, 242), "medio", largo=780)
        testo(im, val, x, y + 36, 146, c, alone=110, largo=780)
    s = molla((t - .12) / .3)
    if t > .12:
        incolla(im, disco(66, BIANCO, True), CX, 640, s * (1 + .06 * math.sin(t * 8)))
        testo(im, segno, CX, 634, 96 if len(segno) == 1 else 70, SCURO, scala=s)


def v_orologio(im, t, dur, col, ora=15, minuti=30, giro=6, scritta_=""):
    """Le lancette corrono fino all'ora giusta."""
    k = esce((t + .3) / (dur * .6))
    cx, cy, r = CX, 620, 310
    d = ImageDraw.Draw(im, "RGBA")
    puls = max(0, math.sin((t - dur * .5) * 9)) if k > .97 else 0
    for q, al in ((60 + 30 * puls, 22), (30 + 16 * puls, 40)):
        d.ellipse((cx - r - q, cy - r - q, cx + r + q, cy + r + q), fill=col + (al,))
    incolla(im, disco(r, (15, 22, 40), False), cx, cy)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (255,), width=12)
    for i in range(60):
        an = i * math.pi / 30
        a1, w = (r - 62, 9) if i % 5 == 0 else (r - 36, 3)
        d.line((cx + a1 * math.sin(an), cy - a1 * math.cos(an), cx + (r - 24) * math.sin(an), cy - (r - 24) * math.cos(an)),
               fill=(255, 255, 255, 220 if i % 5 == 0 else 90), width=w)
    fine = ora + minuti / 60
    h = fine - giro * (1 - k)
    for an, l, w, c in ((h * math.pi / 6, 165, 22, BIANCO), (h * 2 * math.pi, 238, 13, col)):
        x, y = cx + l * math.sin(an), cy - l * math.cos(an)
        d.line((cx, cy, x, y), fill=c + (255,), width=w)
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=c + (255,))
    incolla(im, disco(22, col), cx, cy)
    m = int(round((h % 24) * 60))
    testo(im, scritta_ or f"{m // 60 % 24:02d}:{m % 60:02d}", cx, cy + 128, 100, BIANCO, alone=120)


def v_misura(im, t, dur, col, da=.2, a=.85, nome="", testo_a="", testo_b=""):
    """Contagiri: la lancetta sale (o scende) e vibra al limite."""
    cx, cy, r = CX, 800, 400
    d = ImageDraw.Draw(im, "RGBA")
    k = molla((t + .1) / (dur * .5))
    v = da + (a - da) * k + .008 * math.sin(t * 34)
    for i in range(48):
        q = i / 47
        c = mix(VERDE, ORO, q * 2) if q < .5 else mix(ORO, ROSSO, q * 2 - 1)
        acc = q <= v
        an = math.pi * (1 - q)
        x, y = math.cos(an), -math.sin(an)
        d.line((cx + (r - 74) * x, cy + (r - 74) * y, cx + r * x, cy + r * y), fill=c + (255 if acc else 46,), width=16)
    an = math.pi * (1 - lim(v))
    px, py = cx + 290 * math.cos(an), cy - 290 * math.sin(an)
    nx, ny = 17 * math.sin(an), 17 * math.cos(an)
    d.polygon([(px, py), (cx + nx, cy + ny), (cx - nx, cy - ny)], fill=BIANCO + (255,))
    incolla(im, disco(34, BIANCO), cx, cy)
    if nome:
        testo(im, nome, cx, cy + 105, 84, col, alone=120, largo=860)
    testo(im, testo_a, cx - r + 40, cy + 40, 36, GRIGIO, "medio")
    testo(im, testo_b, cx + r - 40, cy + 40, 36, GRIGIO, "medio")


def v_moneta(im, t, dur, col, simbolo="€", tinta="oro", sale=None):
    """Grande moneta che gira su se stessa, con scie che salgono o scendono."""
    d = ImageDraw.Draw(im, "RGBA")
    r = random.Random(4)
    for i in range(18):
        x, v, f = r.uniform(80, 1000), r.uniform(500, 1000), r.random()
        y = (f * 800 + (t * v if sale is False else -t * v)) % 800 + 240
        d.line((x, y, x, y + 90), fill=col + (90,), width=6)
    m = moneta_img(simbolo, COLORI[tinta], 270)
    giro = t * 3.1 - 1.1
    s = math.cos(giro)
    larg = max(14, int(m.width * abs(s)))
    cy = 630 + 16 * math.sin(t * 2.6)
    spess = int(40 * math.sqrt(max(0, 1 - s * s))) * (1 if math.sin(giro) > 0 else -1)
    incolla(im, disco(200, COLORI[tinta]), CX, cy, 1.0, .25)
    bordo = moneta_img(simbolo, mix(COLORI[tinta], (60, 30, 0), .5), 270).resize((larg, m.height), Image.BILINEAR)
    for q in range(0, abs(spess), 5):
        incolla(im, bordo, CX + (q if spess > 0 else -q), cy)
    incolla(im, m.resize((larg, m.height), Image.BILINEAR), CX, cy)


@functools.lru_cache(maxsize=4)
def _auto(colore):
    im = Image.new("RGBA", (1520, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(330, 260), (520, 60), (980, 60), (1200, 260)], fill=mix(colore, (0, 0, 0), .2) + (255,))
    d.polygon([(400, 256), (540, 100), (730, 100), (730, 256)], fill=(196, 226, 255, 255))
    d.polygon([(770, 256), (770, 100), (960, 100), (1120, 256)], fill=(196, 226, 255, 255))
    d.rounded_rectangle((60, 240, 1460, 500), radius=100, fill=colore + (255,))
    d.rounded_rectangle((60, 400, 1460, 500), radius=50, fill=mix(colore, (0, 0, 0), .3) + (255,))
    d.ellipse((1360, 290, 1450, 370), fill=(255, 246, 190, 255))
    d.rounded_rectangle((66, 300, 110, 370), radius=14, fill=(255, 80, 80, 255))
    return im.resize((760, 320), Image.LANCZOS)


def v_auto(im, t, dur, col, timbro="", contro="", tinta="azzurro"):
    """Auto in corsa; alla fine cala un timbro."""
    y = 640 + 5 * math.sin(t * 22)
    x = CX - (1 - esce((t + .5) / .8)) * 700
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 860, W, 872), fill=(255, 255, 255, 90))
    for i in range(9):
        q = (i * 260 - t * 1500) % (W + 260) - 200
        d.rounded_rectangle((q, 905, q + 140, 921), radius=8, fill=(255, 255, 255, 120))
        d.line((q * 1.1, 430 + (i * 53) % 330, q * 1.1 + 170, 430 + (i * 53) % 330), fill=col + (90,), width=5)
    incolla(im, _auto(COLORI[tinta]), x, y)
    for dx in (-205, 215):
        a, b = x + dx, y + 92
        incolla(im, disco(74, (18, 22, 34), False), a, b)
        d.ellipse((a - 42, b - 42, a + 42, b + 42), fill=(176, 188, 210, 255))
        for z in range(5):
            an = t * 16 + z * 1.257
            d.line((a, b, a + 40 * math.cos(an), b + 40 * math.sin(an)), fill=(70, 80, 104, 255), width=9)
    if contro:
        testo(im, contro, CX, 350, 140, col, alone=130, largo=860)
    if timbro:
        k = lim((t - .45) / .2)
        if k > 0:
            s = scritta(timbro, 128, VERDE, "nero", 0)
            b = Image.new("RGBA", (s.width + 50, s.height + 4), (0, 0, 0, 0))
            ImageDraw.Draw(b).rounded_rectangle((4, 4, b.width - 5, b.height - 5), radius=30, fill=(6, 30, 22, 235), outline=VERDE + (255,), width=11)
            b.paste(s, (25, -6), s)
            incolla(im, b.rotate(9, Image.BICUBIC, expand=True), CX, 400, 2.6 - 1.6 * esce(k), k)


def v_tabella(im, t, dur, col, righe=()):
    """Mercati del giorno: ogni riga entra di lato con la sua barra. righe: (nome, valore, variazione, testo)."""
    d = ImageDraw.Draw(im, "RGBA")
    mx = max([abs(r[2] or 0) for r in righe] + [.5])
    passo = min(118, 960 // max(1, len(righe)))
    for i, (nome, val, var, var_t) in enumerate(righe):
        k = esce((t + .25 - i * .1) / .35)
        if k <= 0:
            continue
        su = (var or 0) >= .005
        c = VERDE if su else ROSSO if (var or 0) <= -.005 else GRIGIO
        y = 300 + i * passo
        x = CX + (1 - k) * (900 if i % 2 else -900)
        incolla(im, pannello(940, passo - 16, c, 26, 30, 90), x, y + passo / 2 - 8)
        q = 936 * abs(var or 0) / mx * esce((t - .2 - i * .1) / .7)
        if q > 40:
            d.rounded_rectangle((x - 468, y + passo - 26, x - 468 + q, y + passo - 18), radius=4, fill=c + (255,))
        if k > .5:
            y += passo / 2 - 10
            f = font(50)
            d.text((x - 436, y - 34), nome, font=f, fill=BIANCO)
            I._testo_dx(d, x + 180, y - 28, val, font(42, "medio"), (206, 216, 236))
            I._testo_dx(d, x + 436, y - 34, var_t, f, c)


def v_notizia(im, t, dur, col, n=1, titolo="ULTIMA ORA"):
    """Onde radio e fascia da telegiornale."""
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(5):
        k = ((t * .8 + i / 5) % 1)
        r = 90 + 420 * k
        d.ellipse((CX - r, 480 - r, CX + r, 480 + r), outline=col + (int(170 * (1 - k)),), width=8)
    s = 1 + .07 * abs(math.sin(t * 6.2))
    incolla(im, disco(104, col), CX, 480, s)
    testo(im, str(n), CX, 480, 150, SCURO, scala=s)
    x = CX - (1 - esce((t + .1) / .3)) * 900
    d.rounded_rectangle((x - 330, 705, x + 330, 805), radius=22, fill=col + (255,))
    testo(im, titolo, x, 757, 58, SCURO, largo=600)


VISUALI = {k[2:]: v for k, v in list(globals().items()) if k.startswith("v_")}


# ---------------------------------------------------------------- regia
def durata(testo_, minimo=1.9):
    """Tempo per leggere la frase, arrotondato al battito della musica."""
    s = max(minimo, .95 + len(testo_.replace("*", "")) * .042)
    return math.ceil(s / BATTITO) * BATTITO


def fotogrammi(scene, seme=0, piede="", nota=""):
    """Genera i fotogrammi. scene: [{testo, visuale, colore, durata, y}]."""
    fondo = Sfondo(seme)
    totale = sum(s["durata"] for s in scene)
    ultimo, tempo, colore = None, 0.0, COLORI[scene[0]["colore"]]
    passati = 0
    for n, s in enumerate(scene):
        fine = round((tempo + s["durata"]) * FPS)
        nome, par = s["visuale"]
        prima_, col = colore, COLORI[s["colore"]]
        colore = col
        fermo = ultimo
        for k in range(fine - passati):
            t, T = k / FPS, (passati + k) / FPS
            polso = max(0, 1 - (T % BATTITO) / BATTITO * 1.6) ** 2
            im = fondo.disegna(T, mix(prima_, col, t / .4), polso)
            VISUALI[nome](im, t + (.45 if n == 0 else 0), s["durata"], col, **par)
            frase(im, t, s["testo"], col, y=s.get("y", 1110), subito=(n == 0),
                  ritmo=min(.13, s["durata"] * .5 / len(s["testo"].split())), righe_max=s.get("righe", 4))
            _cornice(im, T, totale, piede, nota, col)
            im = _transizione(im, fermo, t, n)
            yield im
            ultimo = im
        passati = fine
        tempo += s["durata"]


def _cornice(im, T, totale, piede, nota, col):
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((70, 74, W - 70, 84), radius=5, fill=(255, 255, 255, 40))
    d.rounded_rectangle((70, 74, 70 + (W - 140) * lim(T / totale), 84), radius=5, fill=col + (255,))
    I._logo(d, 70, 134, 34)
    d.text((154, 130), "Piazza Globale", font=font(38, "medio"), fill=(232, 239, 252))
    d.text((154, 176), piede, font=font(27, "medio"), fill=(158, 176, 206))
    if nota:
        f = font(25, "medio")
        for i, r in enumerate(nota.split(", ", 1)):               # su due righe se c'è una virgola
            d.text((W - 70 - f.getlength(r), 140 + i * 32), r, font=f, fill=(158, 176, 206))


def _transizione(im, prima, t, n):
    """Cambio di scena: panoramica velocissima con scia, oppure zoom "a pugno"; poi piccolo assestamento."""
    if prima is None:
        z = 1 + .05 * (1 - esce(t / .5))
        return _zoom(im, z) if z > 1.003 else im
    D = .2
    if t < D:
        k = esce(t / D)
        if n % 3 == 2:
            return Image.blend(_zoom(prima, 1 + .7 * k), _zoom(im, 1.5 - .45 * k), lim(k * 1.25))
        out = Image.new("RGB", (W, H))
        if n % 3 == 1:                                            # orizzontale, con scia
            x = int(W * k)
            out.paste(prima, (-x, 0))
            out.paste(im, (W - x, 0))
            q = 1 + int(26 * math.sin(math.pi * min(1, t / D + .12)))
            return out.resize((max(8, W // q), H), Image.BOX).resize((W, H), Image.BILINEAR)
        y = int(H * k)
        out.paste(prima, (0, -y))
        out.paste(im, (0, H - y))
        q = 1 + int(26 * math.sin(math.pi * min(1, t / D + .12)))
        return out.resize((W, max(8, H // q)), Image.BOX).resize((W, H), Image.BILINEAR)
    z = 1 + .05 * (1 - esce((t - D) / .3))
    return _zoom(im, z) if z > 1.003 else im


def _zoom(im, z):
    w, h = W / z, H / z
    return im.resize((W, H), Image.BILINEAR, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
