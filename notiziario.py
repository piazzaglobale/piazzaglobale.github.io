"""Video in stile telegiornale: foto vere in movimento, titoli in basso, mappe e grafici, sottotitoli a tempo con la voce.

Tutto parte da un copione (notiziario/AAAA-MM-GG-notizia.json o -mercati.json, scritto dal briefing; regole in COPIONE.md).
Uso:  python notiziario.py monta notiziario/2026-12-29-mercati.json     (serve la voce registrata in voce/)
Gira su GitHub Actions: vedi .github/workflows/notiziario.yml. I controlli del copione sono in copione.py.
"""
import difflib, functools, glob, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import urllib.request
import datetime, time, zlib
import animazioni as A
import immagini as I
from animazioni import W, H, FPS, CX, BIANCO, GRIGIO, VERDE, ROSSO, AZZURRO, ORO, SCURO, esce, molla, lim, mix, font, testo, incolla, pannello, disco, numero
from copione import parlato, ELENCO, MUSICHE, QUI
from video import FFMPEG

VIS = 1240                    # la parte alta e' dell'immagine, sotto ci sono titolo e sottotitoli
RITMO = 2.65                   # parole al secondo: una lettura lenta suona a pezzi, quindi si porta qui (senza esagerare)

# ------------------------------------------------------------ voce -> tempi delle parole
def pulisci(s): return re.sub(r"[^a-z0-9]", "", s.lower().translate(str.maketrans("àèéìòù", "aeeiou")))

def gettoni(frase):
    """[(testo a schermo, parole dette)]"""
    out = []
    for p in re.findall(r"[^\s{]*\{[^}]*\}[^\s{]*|\S+", frase):
        m = re.match(r"([^{]*)\{([^|}]*)\|([^}]*)\}(.*)", p)
        out.append((m[1] + m[2] + m[4], (m[1] + m[3]).split()) if m else (p, [p]))
    return out

def trascrivi(wav):
    from faster_whisper import WhisperModel
    m = trascrivi.m = getattr(trascrivi, "m", None) or WhisperModel("small", compute_type="int8")
    pcm = subprocess.run([FFMPEG, "-loglevel", "error", "-i", wav, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, dtype="float32")
    segm = list(m.transcribe(x, language="it", word_timestamps=True, beam_size=5)[0])
    return len(x) / 16000, [(w.word.strip(), w.start, w.end) for s in segm for w in s.words]

def allinea(frasi, sentite, durata):
    """Tempo d'inizio e fine di ogni parola a schermo: agganci sicuri dove il riascolto coincide, in mezzo in proporzione alle lettere."""
    dette = [(fi, gi, w) for fi, f in enumerate(frasi) for gi, (_, ww) in enumerate(gettoni(f)) for w in ww]
    a, b = [pulisci(w) for *_, w in dette], [pulisci(w) for w, *_ in sentite]
    pos = np.cumsum([0] + [len(w) + 1 for w in a]).astype(float)
    xs, ys = [], []
    for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(m.size):
            i, j = m.a + k, m.b + k
            for x, y in ((pos[i], sentite[j][1]), (pos[i + 1] - .5, sentite[j][2])):
                if not xs or (x > xs[-1] and y >= ys[-1]): xs.append(x); ys.append(y)
    if xs[0] > 0: xs.insert(0, 0.); ys.insert(0, min(ys[0], sentite[0][1]))
    xs.append(pos[-1] + 1); ys.append(max(ys[-1], sentite[-1][2]))
    t = np.interp(pos, xs, ys)
    out = [[] for _ in frasi]
    for n, (fi, gi, w) in enumerate(dette):
        if len(out[fi]) == gi + 1: out[fi][gi][2] = float(t[n + 1])
        else: out[fi].append([gettoni(frasi[fi])[gi][0], float(t[n]), float(t[n + 1])])
    return out, len([1 for x in a if x in b]) / len(a)

def fedelta(frasi, sentite):
    """Quanto il riascolto corrisponde al testo, numeri esclusi (chi ascolta li scrive in cifre)."""
    a = "".join(pulisci(w) for f in frasi for mostra, ww in gettoni(f) if not any(c.isdigit() for c in mostra) for w in ww)
    b = "".join(pulisci(w) for w, *_ in sentite if not any(c.isdigit() for c in w))
    lettere = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    # parole capite una per una: "lunedi" sentito come "l'une di" ha le stesse lettere ma e' detto male
    pp = [pulisci(p) for f in frasi for mostra, ww in gettoni(f) if not any(c.isdigit() for c in mostra) for w in ww for p in re.split(r"['’\s]+", w) if pulisci(p)]
    qq = {pulisci(p) for w, *_ in sentite for p in re.split(r"['’\s]+", w)}
    return .7 * lettere + .3 * sum(p in qq for p in pp) / len(pp)

def numeri_sbagliati(frasi, sentite):
    """I numeri del copione che nel riascolto non si ritrovano, ne' in cifre ne' in parole: un numero detto male e' un errore grave."""
    cifre = " ".join(re.sub(r"\D", "", x) for x in re.findall(r"\d[\d.,\s]*", " ".join(w for w, *_ in sentite)))
    lettere = "".join(pulisci(w) for w, *_ in sentite); male = []
    for f in frasi:
        for mostra, ww in gettoni(f):
            n = re.sub(r"\D", "", mostra)
            if n and not re.search(rf"(?<!\d){n}(?!\d)", cifre) and "".join(pulisci(w) for w in ww) not in lettere: male.append(mostra)
    return male

def scegli_voce(frasi):
    """Tra le registrazioni tiene quella che, riascoltata, corrisponde meglio al testo. Se nessuna e' buona, niente video."""
    voto, parole = [], sum(len(parlato(f).split()) for f in frasi)
    for p in sorted(x for x in glob.glob("voce/*.wav") if not x.endswith(".v.wav")):
        q = p[:-4] + ".v.wav"
        d0 = len(subprocess.run([FFMPEG, "-loglevel", "error", "-i", p, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB", "-f", "s16le", "-ac", "1", "-ar", "8000", "-"], capture_output=True, check=True).stdout) / 16000
        VEL = lim(RITMO * d0 / parole, 1.0, 1.22)
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", p, "-af",
            f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={VEL},highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-16:TP=-2:LRA=7", "-ar", "44100", "-ac", "1", q], check=True)
        d, s = trascrivi(q)
        if not s: continue
        r, ritmo = fedelta(frasi, s), parole / d
        print(p, f"{d:.1f}s fedelta {r:.3f} ritmo {ritmo:.2f}", " ".join(w for w, *_ in s), flush=True)
        male = numeri_sbagliati(frasi, s)
        if male: print("  scartata, numeri non riconosciuti:", male, flush=True); continue
        if r >= .92 and 2.0 <= ritmo <= 3.6 and d <= 45: voto.append((r - max(0, d - 35) * .01 - .5 * ("riserva" in p), q, d, allinea(frasi, s, d)[0]))
    if not voto: raise SystemExit("Nessuna registrazione abbastanza fedele al testo: resta il video di riserva.")
    return max(voto)[1:]

# ------------------------------------------------------------ pezzi di grafica
@functools.lru_cache(maxsize=2)
def studio():
    """Fondo dello studio: blu notte con una luce morbida."""
    im = Image.new("RGB", (54, 96)); px = im.load()
    for y in range(96):
        for x in range(54):
            k = max(0, 1 - math.hypot(x - 27, (y - 66) * .7) / 42)
            px[x, y] = mix((6, 10, 22), (22, 52, 110), k * .9)
    return im.resize((W, H), Image.BICUBIC)

@functools.lru_cache(maxsize=2)
def velo():
    """Maschera: la foto sfuma nello studio."""
    m = np.ones((VIS, W), "float32") * 255
    y = np.arange(VIS)
    m *= (1 - np.clip((y - (VIS - 330)) / 330, 0, 1) ** 1.3)[:, None]
    return Image.fromarray(m.astype("uint8"))

@functools.lru_cache(maxsize=2)
def ombra():
    y = np.arange(VIS); a = np.clip(1 - y / 330, 0, 1) * 175 + 26
    return Image.fromarray(np.repeat(a[:, None], W, 1).astype("uint8"))

@functools.lru_cache(maxsize=16)
def foto(nome, fx, fy=.5):
    """Foto ritagliata sul riquadro (piu' larga, per poterla muovere) e un po' piu' contrastata."""
    im = ImageOps.exif_transpose(Image.open(os.path.join(QUI, "archivio", nome + ".jpg"))).convert("RGB")
    w, h = int(W * 1.22), int(VIS * 1.22)
    im = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(fx, fy))
    im = im.filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    return ImageOps.autocontrast(im, cutoff=.4)

def metti_foto(im, nome, t, dur, verso=1, scuro=0.):
    v = ELENCO[nome]; f = foto(nome, v.get("x", .5), v.get("y", .5)); k = t / dur
    z = 1.22 - .16 * k if verso > 0 else 1.05 + .16 * k          # si avvicina o si allontana
    w, h = f.width / (z + .17), f.height / (z + .17)
    cx = f.width / 2 + verso * (k - .5) * 70
    cx = lim(cx, w / 2, f.width - w / 2); cy = f.height / 2
    v = f.resize((W, VIS), Image.BILINEAR, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    if scuro: v = Image.blend(v, Image.new("RGB", v.size, (8, 14, 30)), scuro)
    v.paste((5, 9, 20), (0, 0), ombra())
    im.paste(v, (0, 0), velo())

def numerone(im, t, s, sotto, col, y=640):
    k = molla(lim(t / .3))
    if k <= .02: return
    incolla(im, pannello(900, 290, (8, 14, 30), 205, 46, 90), CX, y + 14, 1, min(1, t * 6))
    testo(im, s, CX, y - 26, 170, col, alone=120, scala=k, largo=800)
    testo(im, sotto, CX, y + 106, 42, (222, 230, 246), "medio", largo=820, alfa=lim(t / .3))

# ------------------------------------------------------------ mappa vera (Natural Earth, pubblico dominio)
@functools.lru_cache(maxsize=4)
def mappa_base(lon, lat, gradi, acceso):
    """Mappa centrata sul luogo; gradi = quanti gradi di longitudine entrano nella larghezza."""
    sc = 2 * W / gradi; k = 1 / max(.3, math.cos(math.radians(lat)))
    im = Image.new("RGB", (W * 2, VIS * 2), (14, 42, 82)); d = ImageDraw.Draw(im)
    for i in range(0, VIS * 2, 120): d.line((0, i, W * 2, i), fill=(20, 52, 96), width=2)
    for i in range(0, W * 2, 120): d.line((i, 0, i, VIS * 2), fill=(20, 52, 96), width=2)
    nomi = []
    for f in json.load(open(os.path.join(QUI, "archivio", "mondo.json"), encoding="utf-8")):
        dentro = []
        for pol in f["p"]:
            q = [(W + (x - lon) * sc, VIS - 40 - (y - lat) * sc * k) for x, y in pol]
            if max(x for x, _ in q) < 0 or min(x for x, _ in q) > W * 2 or max(y for _, y in q) < 0 or min(y for _, y in q) > VIS * 2: continue
            d.polygon(q, fill=(196, 150, 48) if f["n"] in acceso else (74, 90, 122), outline=(150, 166, 200)); dentro.append(q)
        if dentro: nomi.append((f["n"], (W + (f["x"] - lon) * sc) / 2, (VIS - 40 - (f["y"] - lat) * sc * k) / 2, max(max(x for x, _ in q) - min(x for x, _ in q) for q in dentro) / 2))
    return im.resize((W, VIS), Image.LANCZOS), nomi

def mappa(im, t, dur, lon, lat, nome, gradi=16, acceso=()):
    base, nomi = mappa_base(lon, lat, gradi, tuple(acceso))
    z = 1 + .35 * esce(t / dur * 1.2); hx, hy = W / 2, VIS / 2 - 20
    w, h = W / z, VIS / z; x0, y0 = hx - w / 2, hy - h / 2 + 20 / z
    v = base.resize((W, VIS), Image.BICUBIC, box=(x0, max(0, y0), x0 + w, min(VIS, max(0, y0) + h)))
    y0 = max(0, y0); d = ImageDraw.Draw(v, "RGBA"); x, y = (hx - x0) * z, (hy - y0) * z
    for i in range(3):
        k = (t * .8 + i / 3) % 1; r = 20 + 130 * k
        d.ellipse((x - r, y - r, x + r, y + r), outline=ROSSO + (int(230 * (1 - k)),), width=7)
    d.ellipse((x - 17, y - 17, x + 17, y + 17), fill=ROSSO + (255,), outline=(255, 255, 255, 255), width=4)
    f = font(46); q = f.getlength(nome) / 2 + 28; yy = y - 170
    occupati = [(x - q - 20, yy - 60, x + q + 20, y + 60)]
    for n, nx, ny, largo in sorted(nomi, key=lambda a: -a[3]):          # i nomi dei Paesi solo dove c'e' posto
        X, Y = (nx - x0) * z, (ny - y0) * z; g = font(36, "medio").getlength(n.upper()) / 2 + 12
        r = (X - g, Y - 30, X + g, Y + 30)
        if largo * z < g * 1.5 or r[0] < 20 or r[2] > W - 20 or r[1] < 300 or r[3] > VIS - 190: continue
        if any(r[0] < o[2] and r[2] > o[0] and r[1] < o[3] and r[3] > o[1] for o in occupati): continue
        testo(v, n.upper(), X, Y, 36, (226, 234, 250), "medio"); occupati.append(r)
    v.paste((5, 9, 20), (0, 0), ombra()); im.paste(v, (0, 0), velo())
    k = lim((t - .25) / .3)
    if k > 0:
        d = ImageDraw.Draw(im, "RGBA"); d.line((x, y - 22, x, yy + 40), fill=(255, 255, 255, 255), width=4)
        d.rounded_rectangle((x - q * esce(k), yy - 42, x + q * esce(k), yy + 42), radius=16, fill=ROSSO + (255,))
        if k > .7: d.text((x - q + 28, yy - 30), nome, font=f, fill=BIANCO)

# ------------------------------------------------------------ grafico con date e valori veri
def grafico(im, t, dur, serie, col, titolo, punti=(), dopo=" €", dec=0, fonte="", sfondo=None):
    """serie: [(data, valore)]; punti: [(indice, quando, colore, sotto?)] = valori da mettere in evidenza."""
    if sfondo: metti_foto(im, sfondo, t, dur, scuro=.72)
    incolla(im, pannello(980, 760, (8, 14, 30), 200, 46, 80), CX, 690)
    d = ImageDraw.Draw(im, "RGBA")
    d.text((90, 340), titolo, font=font(44), fill=BIANCO)
    d.text((90, 398), fonte, font=font(27, "medio"), fill=(164, 180, 208))
    x0, x1, y0, y1 = 110, 950, 560, 960
    v = [q for _, q in serie]; lo, hi = min(v), max(v); lo -= (hi - lo) * .12
    X = lambda i: x0 + (x1 - x0) * i / (len(v) - 1)
    Y = lambda q: y1 - (q - lo) / (hi - lo) * (y1 - y0)
    for i in range(4): d.line((x0, y0 + i * (y1 - y0) / 3, x1, y0 + i * (y1 - y0) / 3), fill=(255, 255, 255, 26), width=2)
    k = esce(t / max(.9, dur * .45)) * (len(v) - 1); m = int(k)
    pp = [(X(i), Y(v[i])) for i in range(m + 1)]
    if m < len(v) - 1: pp.append((X(k), Y(v[m] + (v[m + 1] - v[m]) * (k - m))))
    if len(pp) > 1:
        d.polygon(pp + [(pp[-1][0], y1 + 24), (pp[0][0], y1 + 24)], fill=col + (38,))
        for w, al in ((26, 34), (16, 60), (9, 255)): d.line(pp, fill=col + (al,), width=w, joint="curve")
    incolla(im, disco(15, col), *pp[-1], 1 + .15 * math.sin(t * 9))
    d.text((x0 - 16, y1 + 38), serie[0][0], font=font(32, "medio"), fill=(196, 208, 230))
    I._testo_dx(d, x1 + 26, y1 + 38, serie[-1][0], font(32, "medio"), (196, 208, 230))
    for i, q, c, sotto in punti:
        s = lim((t - q) / .28)
        if s <= 0 or k < i - .01: continue
        x, y = X(i), Y(v[i])
        d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(255, 255, 255, 255), outline=c + (255,), width=6)
        tx = numero(v[i], dec) + dopo; q2 = font(62).getlength(tx) / 2 + 24
        xc, yc = lim(x, 80 + q2, W - 80 - q2), y + (82 if sotto else -82)
        d.rounded_rectangle((xc - q2 * esce(s), yc - 46, xc + q2 * esce(s), yc + 46), radius=18, fill=c + (255,))
        if s > .6: d.text((xc - q2 + 24, yc - 40), tx, font=font(62), fill=SCURO)

# ------------------------------------------------------------ altre scene
def schede(im, t, dur, voci):
    """voci: [(quando, titolo, esito, colore, verso)]; verso: su, giu, pari o niente."""
    n = len(voci); alto = 240 if n < 3 else 215
    for i, (q, nome, esito, c, su) in enumerate(voci):
        k = esce((t - q + .15) / .35)
        if k <= 0: continue
        x = CX + (1 - k) * 900; y = 660 + (i - (n - 1) / 2) * (alto + 35)
        incolla(im, pannello(920, alto, (8, 14, 30), 225, 40, 110), x, y)
        d = ImageDraw.Draw(im, "RGBA"); d.rounded_rectangle((x - 460, y - alto / 2, x - 440, y + alto / 2), radius=10, fill=c + (255,))
        d.text((x - 400, y - 78), nome, font=font(40, "medio"), fill=(206, 216, 236)); dim = 66
        while font(dim).getlength(esito) > (690 if su else 820): dim -= 2
        d.text((x - 400, y + 22 - dim * .6), esito, font=font(dim), fill=c)
        a = x + 360
        if su == "pari": d.rounded_rectangle((a - 46, y - 34, a + 46, y - 10), radius=8, fill=c + (255,)); d.rounded_rectangle((a - 46, y + 10, a + 46, y + 34), radius=8, fill=c + (255,))
        elif su:
            v = 1 if su == "su" else -1; b = y - 8 * v + 8 * math.sin(t * 6)
            d.polygon([(a - 44, b + 4 * v), (a + 44, b + 4 * v), (a, b - 70 * v)], fill=c + (255,)); d.rectangle((a - 16, min(b, b + 40 * v), a + 16, max(b, b + 40 * v)), fill=c + (255,))

def colonne(im, t, dur, voci, dopo, dec):
    incolla(im, pannello(980, 800, (8, 14, 30), 170, 46, 80), CX, 660)
    A.v_barre(im, t, dur, VERDE, voci=voci, dopo=dopo, dec=dec)

def classifica(im, t, dur, titolo_, righe, nota):
    """Chi sale e chi scende: una riga per titolo, con la barra."""
    incolla(im, pannello(980, 150 + 118 * len(righe), (8, 14, 30), 215, 46, 80), CX, 320 + (150 + 118 * len(righe)) / 2)
    d = ImageDraw.Draw(im, "RGBA"); d.text((90, 345), titolo_, font=font(44), fill=BIANCO); d.text((90, 400), nota, font=font(27, "medio"), fill=(164, 180, 208))
    mx = max(abs(v) for _, v in righe) or 1
    for i, (nome, v) in enumerate(righe):
        k = esce((t - .15 - i * .22) / .45)
        if k <= 0: continue
        c = VERDE if v > .004 else ROSSO if v < -.004 else GRIGIO; y = 462 + i * 118
        d.rounded_rectangle((90, y + 62, 90 + 900 * abs(v) / mx * k, y + 76), radius=7, fill=c + (255,))
        d.text((90, y), nome, font=font(48), fill=BIANCO)
        I._testo_dx(d, 990, y - 2, ("+" if v > 0 else "−" if v < 0 else "") + numero(abs(v) * k, 1) + "%", font(52), c)

@functools.lru_cache(maxsize=2)
def schermata(nome, largo=500):
    s = Image.open(f"schermo/{nome}.png").convert("RGB"); k = largo / s.width
    try:
        with open(f"schermo/{nome}.json") as f: tappe = [int(y * k) for y in json.load(f)["tappe"]]
    except (OSError, ValueError, KeyError): tappe = [0, 0, 0]
    return s.resize((largo, int(s.height * k)), Image.LANCZOS), tappe

UTILE = [["", "Prezzi di oggi", "aggiornati ogni giorno"], ["", "Grafici chiari", "si leggono al volo"], ["", "Notizie spiegate", "in parole semplici"]]
def sito(im, t, dur, pagina, perche, voci):
    """Perche' il sito e' utile: la pagina vera in un telefono e tre vantaggi, accesi quando la voce li dice. voci: [(quando, titolo, sotto)]"""
    voci = [(min(q, m), a, b) for (q, a, b), m in zip(voci, (.9, dur * .38, dur * .68))]   # la voce li elenca in fretta: ognuno resta sullo schermo il tempo di guardarlo
    s, tappe = schermata(pagina); alto = 716; y0 = 366; oro = A.COLORI["oro"]
    im.paste(Image.blend(studio(), Image.new("RGB", (W, H), (30, 80, 190)), .22).crop((0, 0, W, VIS)), (0, 0), velo())
    testo(im, perche, CX, 300, 58, BIANCO, largo=960, alfa=lim(t / .3))
    # telefono: la pagina scorre fino al punto di cui parla la voce
    x = 48 - (1 - esce(t / .45)) * 620; fondo = max(0, s.height - alto); off = 0
    for (q, *_), y in zip(voci, tappe): off += (min(fondo, y) - off) * (lambda k: k * k * (3 - 2 * k))(lim((t - q) / .6))
    f = Image.new("RGB", (530, alto + 30), (16, 20, 32)); f.paste(s.crop((0, int(off), 500, int(off) + alto)), (15, 15))
    m = Image.new("L", f.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 529, alto + 29), radius=54, fill=255)
    im.paste(f, (int(x), y0), m); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((x, y0, x + 529, y0 + alto + 29), radius=54, outline=(150, 176, 224, 255), width=5)
    attivo = max([i for i, v in enumerate(voci) if v[0] <= t], default=-1)
    for i, (q, a, b) in enumerate(voci):
        k = esce((t - .2 - i * .12) / .4); x = 604 + (1 - k) * 520; y = y0 + i * 212
        if k <= 0: continue
        acceso = i == attivo; detto = i <= attivo
        d.rounded_rectangle((x, y, x + 428, y + 190), radius=30, fill=(24, 52, 112, 255) if acceso else (12, 22, 48, 255), outline=(oro if acceso else (70, 96, 150)) + (255,), width=5 if acceso else 2)
        d.ellipse((x + 24, y + 28, x + 76, y + 80), fill=(VERDE if detto else (52, 70, 112)) + (255,))
        d.line([(x + 37, y + 55), (x + 47, y + 66), (x + 64, y + 43)], fill=BIANCO + (255,), width=7, joint="curve")
        for r, yy, dim, c, peso in ((a, y + 24, 46, BIANCO, None), (b, y + 108, 34, (206, 218, 242), "medio")):
            sx = x + 94 if r == a else x + 28; posto = 428 - (sx - x) - 22; F = (lambda n: font(n, peso)) if peso else font
            while F(dim).getlength(r) > posto: dim -= 1
            d.text((sx, yy + (46 - dim) * .6 if r == a else yy), r, font=F(dim), fill=c)
    k = molla(lim((t - .6) / .4)); z = 1 + .025 * math.sin(t * 5)
    if k > .02:
        cx, cy, q, h = 818, y0 + 696, 214 * k * z, 56 * k * z
        d.rounded_rectangle((cx - q, cy - h, cx + q, cy + h), radius=h, fill=oro + (255,)); ImageDraw.Draw(im).text((cx, cy), "Link in bio", font=font(int(54 * k * z)), fill=SCURO, anchor="mm")

# ------------------------------------------------------------ cornice, titolo in basso, sottotitoli
def cornice(im, T, tot, v):
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((60, 60, W - 60, 68), radius=4, fill=(255, 255, 255, 70)); d.rounded_rectangle((60, 60, 60 + (W - 120) * lim(T / tot), 68), radius=4, fill=v["col"] + (255,))
    I._logo(d, 60, 100, 40)
    d.text((158, 100), "Piazza Globale", font=font(44), fill=BIANCO)
    d.text((158, 152), "piazzaglobale.github.io", font=font(31, "medio"), fill=(255, 214, 110))
    I._testo_dx(d, W - 60, 104, v["data"], font(34, "medio"), (232, 238, 250)); I._testo_dx(d, W - 60, 154, "Voce sintetica", font(25, "medio"), (188, 200, 224))

def titolo(im, t, tag, riga, v):
    """Fascia da telegiornale: etichetta colorata e titolo su bianco."""
    k = esce(t / .35)
    if k <= 0: return
    d = ImageDraw.Draw(im, "RGBA"); y = 1190
    dim = 50
    while font(dim).getlength(riga) > 880: dim -= 2
    d.rectangle((60, y, 60 + 960 * k, y + 88), fill=(246, 248, 252, 255)); d.rectangle((60, y, 72, y + 88), fill=v["col"] + (255,))
    q = font(34).getlength(tag) + 44
    d.rectangle((60, y - 56, 60 + q * k, y), fill=v["col"] + (255,))
    if k > .75:
        d.text((82, y - 52), tag, font=font(34), fill=SCURO if sum(v["col"]) > 420 else BIANCO); d.text((98, y + 44 - dim * .62), riga, font=font(dim), fill=(12, 20, 40))

def gruppi(parole):
    """Sottotitoli di poche parole, spezzati dove si respira."""
    out, g = [], []
    for w in parole:
        if g and font(80).getlength(" ".join(x[0] for x in g + [w])) > 1500: out.append(g); g = []
        g.append(w)
        if re.search(r"[.:?!,]$", w[0]) and len(g) >= 2: out.append(g); g = []
    if g: out.append(g)
    for i in range(len(out) - 1, 0, -1):                    # niente parole rimaste sole
        if len(out[i]) == 1 and not re.search(r"[.:?!]$", out[i - 1][-1][0]):
            if len(out[i - 1]) > 2: out[i].insert(0, out[i - 1].pop())
            else: out[i - 1] += out.pop(i)
    return out

def sottotitoli(im, T, gg, v):
    att = [g for g in gg if g[0][1] - .06 <= T] or gg[:1]
    g = att[-1]; f = font(80); sp = f.getlength(" ") * 1.45
    righe, r, x = [], [], 0
    for w in g:
        q = f.getlength(w[0])
        if r and x + q > 900: righe.append((r, x - sp)); r, x = [], 0
        r.append((w, x, q)); x += q + sp
    righe.append((r, x - sp))
    y = 1392 if len(righe) > 1 else 1436
    for j, (r, largo) in enumerate(righe):
        for w, x, q in r:
            ora, detta = w[1] - .05 <= T < w[2] + .05, T >= w[1] - .05 or T < gg[0][0][1] - .05
            forte = any(c.isdigit() for c in w[0])
            c = v["col"] if ora or (forte and detta) else BIANCO if detta else (138, 152, 182)
            incolla(im, A.scritta(w[0], 80, c, "nero", 90 if ora else 0), CX - largo / 2 + x + q / 2, y + j * 96, 1.03 if ora else 1)

def credito(im, s):
    if not s: return
    d = ImageDraw.Draw(im, "RGBA"); f = font(25, "medio"); q = f.getlength(s)
    d.rounded_rectangle((60, 216, 60 + q + 28, 256), radius=10, fill=(5, 9, 20, 170)); d.text((74, 220), s, font=f, fill=(220, 228, 244))

def suoni(percorso, tagli, colpi, dur, sr=44100):
    """Fruscio ai cambi di scena e un tocco basso quando arriva un numero."""
    import wave
    n = int(dur * sr); x = np.zeros(n); g = np.random.default_rng(4)
    for t in tagli:
        a, l = int((t - .22) * sr), int(.42 * sr)
        if a < 0 or a + l > n: continue
        u = np.linspace(0, 1, l); s = np.cumsum(g.standard_normal(l)); s -= np.convolve(s, np.ones(200) / 200, "same"); s /= np.abs(s).max()
        x[a:a + l] += s * np.sin(np.pi * u) ** 2 * .30
    for t in colpi:
        a, l = int(t * sr), int(.5 * sr)
        if a < 0 or a + l > n: continue
        u = np.arange(l) / sr; x[a:a + l] += np.sin(2 * np.pi * (58 * u + 6 * (1 - np.exp(-u * 18)))) * np.exp(-u * 8) * .42
    with wave.open(percorso, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


# ------------------------------------------------------------ regia: dal copione alle scene
GIORNI, MESI = "LUN MAR MER GIO VEN SAB DOM".split(), "GEN FEB MAR APR MAG GIU LUG AGO SET OTT NOV DIC".split()

def quando(parole, cerca, t0):
    """Secondi, dall'inizio della scena, in cui si sente la parola."""
    cerca = pulisci(cerca.split()[0])
    for w in parole:
        if cerca and cerca in pulisci(w[0] + " " + w[3]): return max(0, w[1] - t0 - .3)
    return .3

def storico(simbolo, da, giorno):
    """[(data, chiusura)] da Yahoo Finance, dal giorno indicato fino a ieri (oggi la seduta non e' finita)."""
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(simbolo)}?interval=1d&period1={int(time.mktime(time.strptime(da, '%Y-%m-%d')))}&period2={int(time.time())}"
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r: j = json.load(r)["chart"]["result"][0]
    fuso = j["meta"].get("gmtoffset", 0); out = []
    giorno = min(giorno, f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d}")   # video preparato il giorno prima: la seduta di oggi e' ancora aperta
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        g = datetime.datetime.fromtimestamp(t + fuso, datetime.timezone.utc)
        if c and f"{g:%Y-%m-%d}" < giorno: out.append((f"{g.day} {MESI[g.month - 1].lower()}" + (f" {g.year}" if da[:4] < giorno[:4] else ""), c, f"{g:%Y-%m-%d}"))
    if len(out) < 4: raise SystemExit(f"Dati insufficienti per {simbolo}: resta il video di riserva.")
    return out

def scena(s, parole, t0, giorno, i, ultima):
    """[(inizio, funzione di disegno, credito)] per una frase del copione."""
    g = s.get("visuale", {}); C = A.COLORI; q = lambda w: quando(parole, w, t0)
    def cr(n): return f"Archivio · Foto: {ELENCO[n].get('breve', ELENCO[n]['autore'])}, {ELENCO[n]['licenza']}" if n else ""
    def fondo(im, t, D):
        if g.get("sfondo"): metti_foto(im, g["sfondo"], t, D, scuro=.72)
    if ultima:
        vv = [(q(x[0]) if x[0] else .8 + n * 1.5, x[1], x[2]) for n, x in enumerate(s.get("utile") or UTILE)]
        return [(0, lambda im, t, D: sito(im, t, D, "pagina", s.get("perche") or "Capire l'economia è più facile", vv), "")]
    if g["tipo"] == "foto":
        nn = [(q(x[3]), x[0], x[1], C[x[2]]) for x in g.get("numeri", [])]
        def disegna(im, t, D, n, dopo):
            metti_foto(im, n, t, D, 1 if i % 2 else -1)
            for j, (k, a, b, c) in enumerate(nn): numerone(im, t + dopo - k, a, b, c, (430, 745)[j])
        out = [(0, lambda im, t, D: disegna(im, t, D, g["foto"], 0), cr(g["foto"]))]
        if g.get("foto2"):
            k = max(1.0, q(g["cambia"])); out.append((k, lambda im, t, D: disegna(im, t, D, g["foto2"], k), cr(g["foto2"])))
        return out
    if g["tipo"] == "mappa": return [(0, lambda im, t, D: mappa(im, t, D, g["lon"], g["lat"], g["nome"], g.get("gradi", 16), g.get("accesi", ())), "Mappa: Natural Earth")]
    if g["tipo"] == "grafico":
        dati = storico(g["simbolo"], g["da"], giorno); v = [x[1] for x in dati]; dec = g.get("dec", 2)
        ini_ = next((j for j, x in enumerate(dati) if x[2] >= g.get("evidenzia", "")), 0) if g.get("evidenzia") else 0
        c = C[g["colore"]] if g.get("colore") else (VERDE if v[-1] >= v[ini_] else ROSSO)
        su = v[-1] >= v[ini_]
        print("grafico", g["simbolo"], dati[0], dati[ini_], dati[-1])
        return [(0, lambda im, t, D: grafico(im, t + (.5 if i == 0 else 0), min(D, 4.5), [x[:2] for x in dati], c, g["titolo"], [(ini_, .9, AZZURRO, su), (len(v) - 1, 1.9, c, not su)],
                 dopo=g.get("unita", " €"), dec=dec, fonte=g.get("nota", "Prezzi di chiusura · Yahoo Finance"), sfondo=g.get("sfondo")), cr(g.get("sfondo")))]
    if g["tipo"] == "schede":
        vv = [(q(x[0]), x[1], x[2], C[x[3]], x[4]) for x in g["voci"]]
        return [(0, lambda im, t, D: (fondo(im, t, D), schede(im, t, D, vv)), cr(g.get("sfondo")))]
    if g["tipo"] == "colonne": return [(0, lambda im, t, D: (fondo(im, t, D), colonne(im, t, D, g["voci"], g.get("unita", " €"), g.get("dec", 0))), cr(g.get("sfondo")))]
    return [(0, lambda im, t, D: (fondo(im, t, D), classifica(im, t, D, g["titolo"], g["righe"], g["nota"])), cr(g.get("sfondo")))]

@functools.lru_cache(maxsize=1)
def intero():
    m = Image.new("L", (W, H), 0); m.paste(velo(), (0, 0)); return m

def monta(percorso):
    from copione import controlla, didascalia
    with open(percorso, encoding="utf-8") as f: c = json.load(f)
    err = controlla(c, percorso)
    if err: raise SystemExit("Copione da correggere: " + "; ".join(err))
    frasi = [s["voce"] for s in c["scene"]]
    g = datetime.date.fromisoformat(c["giorno"])
    v = dict(col=A.COLORI[c["colore"]], data=f"{GIORNI[g.weekday()]} {g.day} {MESI[g.month - 1]}")
    brano = MUSICHE[c["umore"]][g.toordinal() % 2]
    voce, dv, par = scegli_voce(frasi); print("scelta", voce)
    AV = .12                                                 # la voce parte quasi subito
    for f, fr in zip(par, frasi):
        for w, (_, detto) in zip(f, gettoni(fr)): w[1] += AV; w[2] += AV; w.append(" ".join(detto))
    t0 = [0.] + [f[0][1] - .10 for f in par[1:]]; tot = dv + AV + .45
    ns = len(par)
    piani = [(t0[i] + q, fn, cr) for i, s in enumerate(c["scene"]) for q, fn, cr in scena(s, par[i], t0[i], c["giorno"], i, i == ns - 1)]
    fine = [p[0] for p in piani[1:]] + [tot]
    gg = [x for f in par for x in gruppi(f)]
    tit = [(t0[i], *s["titolo"]) for i, s in enumerate(c["scene"]) if s.get("titolo")]
    colpi = [w[1] for f in par for w in f if any(x.isdigit() for x in w[0])]
    os.makedirs("pronto", exist_ok=True); suoni("fx.wav", [p[0] for p in piani[1:]], colpi, tot)
    fil = (f"[1:a]adelay={int(AV*1000)}|{int(AV*1000)},apad,atrim=0:{tot},asplit=2[v][k];[2:a]atrim=0:{tot},asetpts=PTS-STARTPTS,loudnorm=I=-29:TP=-9,aresample=44100,afade=t=in:d=0.3,afade=t=out:st={tot-.7}:d=0.7[m];"
           f"[m][k]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=320[md];[v][md][3:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100[a]")
    cmd = [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", voce, "-i", os.path.join(QUI, "archivio", brano + ".mp3"), "-i", "fx.wav",
           "-filter_complex", fil, "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p", "-t", f"{tot:.3f}", "-movflags", "+faststart", "pronto/video.mp4"]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    fermo = ultimo = None; prec = -1
    for k in range(math.ceil(tot * FPS)):
        T = k / FPS; n = max(i for i, p in enumerate(piani) if p[0] <= T + 1e-6)
        if n != prec: fermo, prec = ultimo, n
        t = T - piani[n][0]
        im = studio().copy(); piani[n][1](im, t, fine[n] - piani[n][0])
        if n and t < .6: im = Image.composite(A._transizione(im, fermo, t, n), studio(), intero())   # il movimento resta sopra i sottotitoli
        ultimo = im.copy()                                    # cornice e testi restano fermi durante i cambi di scena
        credito(im, piani[n][2]); cornice(im, T, tot, v)
        a = [x for x in tit if x[0] <= T + 1e-6][-1]; titolo(im, T - a[0] + (.4 if a[0] == 0 else 0), a[1], a[2], v)
        sottotitoli(im, T, gg, v)
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    if proc.wait(): raise SystemExit("ffmpeg non ha finito il video")
    # ultimo controllo: nel video finito, sopra la musica, si capisce ancora tutto?
    d, s = trascrivi("pronto/video.mp4"); r = fedelta(frasi, s); peso = os.path.getsize("pronto/video.mp4")
    print(f"finito: {tot:.1f}s, {peso // 1024} KB, fedelta con la musica {r:.3f}")
    male = numeri_sbagliati(frasi, s)
    if male: print("numeri poco chiari sopra la musica:", male)
    if len(male) > 1 or r < .90 or not 20 <= d <= 46 or peso < 1_000_000: raise SystemExit("Il video finito non supera i controlli: resta quello di riserva.")
    with open("pronto/didascalia.txt", "w", encoding="utf-8") as f: f.write(didascalia(c, brano))
    with open("pronto/dati.json", "w", encoding="utf-8") as f: json.dump({"giorno": c["giorno"], "tipo": c["tipo"], "piani": [p[0] for p in piani], "tot": tot}, f)

if __name__ == "__main__":
    monta(sys.argv[2])
