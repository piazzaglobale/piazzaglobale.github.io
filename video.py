"""Video verticale "I mercati di oggi" (1080×1920, circa 20 secondi) per Reels, TikTok e YouTube Shorts.

Si rigenera a ogni aggiornamento del sito: reel.mp4 + reel-didascalia.txt (testo e hashtag da incollare).
Ogni video ha una colonna sonora originale creata da musica.py (niente diritti da pagare), con un effetto a ogni
cambio di scena. Tonalità e giro di accordi cambiano da un video all'altro.

Serve Pillow e imageio-ffmpeg (pip install pillow imageio-ffmpeg). Se mancano, il sito funziona lo stesso.
I contenuti stanno lontani dai bordi in basso e a destra, dove TikTok e Instagram mettono pulsanti e didascalia.
"""
import os
import re
import subprocess
import tempfile
import zlib

import immagini as I

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG = None

W, H, FPS = 1080, 1920, 30
X0, X1 = 80, 960          # margini sicuri (a destra TikTok mette like e commenti)


def _ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def _mix(c, a):
    """Colore c sfumato verso lo sfondo (a=0 invisibile, a=1 pieno): sullo sfondo a tinta unita equivale a una dissolvenza."""
    return tuple(int(f + (v - f) * a) for v, f in zip(c, I.FONDO))


def _a_capo(d, testo, f, larghezza):
    righe, riga = [], ""
    for parola in testo.split():
        prova = (riga + " " + parola).strip()
        if d.textlength(prova, font=f) <= larghezza or not riga:
            riga = prova
        else:
            righe.append(riga)
            riga = parola
    if riga:
        righe.append(riga)
    return righe


def _centro(d, y, testo, f, colore):
    d.text(((W - d.textlength(testo, font=f)) / 2, y), testo, font=f, fill=colore)


def _testata(d):
    I._logo(d, X0, 120, 26)
    d.text((X0 + 70, 124), "Piazza Globale", font=I.font(36, True), fill=I.BIANCO)


def _barra(d, t, durata):
    d.rectangle((X0, 60, X1, 66), fill=I.LINEA)
    d.rectangle((X0, 60, X0 + (X1 - X0) * min(1, t / durata), 66), fill=I.ACCENTO)


def notizie_da_sintesi(sintesi, quante=3):
    """Punti dell'"In 30 secondi" del briefing, senza markdown."""
    out = []
    for r in sintesi.splitlines():
        r = r.strip()
        if not re.match(r"^([-*•]|\d+[.)])\s+", r):
            continue
        r = re.sub(r"^([-*•]|\d+[.)])\s+", "", r)
        r = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", r)
        r = re.sub(r"[*_`#]", "", r).strip()
        if len(r) > 150:
            r = r[:147].rsplit(" ", 1)[0] + "…"
        if r:
            out.append(r)
    return out[:quante]


# ---------------------------------------------------------------- le scene
def scena_apertura(d, t, quando):
    a = _ease(t / 0.6)
    I._logo(d, W // 2 - 60, 470 - int(40 * (1 - a)), 60)
    f = I.font(92, True)
    righe = _a_capo(d, "Cosa è successo oggi sui mercati?", f, X1 - X0)
    for i, r in enumerate(righe):
        ai = _ease((t - 0.25 - i * 0.15) / 0.5)
        _centro(d, 680 + i * 112 + int(30 * (1 - ai)), r, f, _mix(I.BIANCO, ai))
    y = 680 + len(righe) * 112 + 40
    _centro(d, y, quando, I.font(40), _mix(I.GRIGIO, _ease((t - 0.8) / 0.5)))
    _centro(d, y + 90, "in 20 secondi", I.font(44, True), _mix(I.ACCENTO, _ease((t - 1.1) / 0.5)))


def scena_mercati(d, t, righe, fg):
    _testata(d)
    d.text((X0, 250), "I MERCATI DI OGGI", font=I.font(60, True), fill=I.ACCENTO)
    passo, y0, dim = 104, 400, 50
    f_n, f_v = I.font(dim, True), I.font(dim)
    for i, r in enumerate(righe):
        a = _ease((t - 0.3 - i * 0.32) / 0.45)
        if a <= 0:
            continue
        dx = int(80 * (1 - a))
        y = y0 + i * passo
        if i:
            d.line((X0, y - 22, X1, y - 22), fill=_mix(I.LINEA, a), width=2)
        su = (r["var"] or 0) >= 0.005
        giu = (r["var"] or 0) <= -0.005
        col = I.SU if su else I.GIU if giu else I.PIATTO
        d.text((X0 + dx, y), r["nome"], font=f_n, fill=_mix(I.BIANCO, a))
        I._testo_dx(d, 640 + dx, y, r["valore"], f_v, _mix(I.BIANCO, a))
        w = I._testo_dx(d, X1 + dx, y, r["var_txt"], f_n, _mix(col, a))
        if a > 0.6:
            I._freccia(d, X1 + dx - w - dim * 0.95, y + dim * 0.24, dim * 0.72, r["var"])
    if fg:
        a = _ease((t - 0.4 - len(righe) * 0.32) / 0.5)
        y = y0 + len(righe) * passo + 10
        d.text((X0, y), f"Crypto Fear & Greed: {fg[0]} · {fg[1]}", font=I.font(42, True), fill=_mix(I.BIANCO, a))


def scena_notizie(d, t, notizie):
    _testata(d)
    d.text((X0, 250), "LE NOTIZIE DEL GIORNO", font=I.font(60, True), fill=I.ACCENTO)
    f = I.font(46)
    y = 400
    for i, n in enumerate(notizie):
        a = _ease((t - 0.3 - i * 1.6) / 0.5)
        righe = _a_capo(d, n, f, X1 - X0 - 60)
        alto = 40 + len(righe) * 60
        if a > 0:
            dy = int(50 * (1 - a))
            d.rounded_rectangle((X0, y + dy, X1, y + dy + alto), radius=22, fill=_mix(I.FONDO_2, a))
            d.rectangle((X0, y + dy + 14, X0 + 6, y + dy + alto - 14), fill=_mix(I.ACCENTO, a))
            for j, r in enumerate(righe):
                d.text((X0 + 36, y + dy + 20 + j * 60), r, font=f, fill=_mix(I.BIANCO, a))
        y += alto + 34


def scena_finale(d, t, sito, canale):
    a = _ease(t / 0.5)
    I._logo(d, W // 2 - 60, 430, 60)
    _centro(d, 620, "Segui Piazza Globale", I.font(76, True), _mix(I.BIANCO, a))
    for i, r in enumerate(["Il briefing dei mercati, gratis,", "3 volte al giorno."]):
        _centro(d, 740 + i * 62, r, I.font(46), _mix(I.GRIGIO, _ease((t - 0.3) / 0.5)))
    pulsa = 1 + 0.04 * abs(((t * 1.6) % 2) - 1)   # pulsante che "respira"
    voci = ([f"Telegram: t.me/{canale}"] if canale else []) + [sito]
    for i, v in enumerate(voci):
        ai = _ease((t - 0.6 - i * 0.3) / 0.5)
        f = I.font(int(44 * (pulsa if i == 0 else 1)), True)
        lw = d.textlength(v, font=f)
        y = 960 + i * 140
        fondo = (26, 95, 208) if i == 0 else I.FONDO_2
        d.rounded_rectangle(((W - lw) / 2 - 44, y, (W + lw) / 2 + 44, y + 100), radius=50, fill=_mix(fondo, ai))
        _centro(d, y + 22, v, f, _mix(I.BIANCO, ai))


# ---------------------------------------------------------------- "spiegoni": video sempre validi, da programmare
def scena_domanda(d, t, tema, domanda):
    _testata(d)
    a = _ease(t / 0.5)
    _centro(d, 560, tema.upper(), I.font(46, True), _mix(I.ACCENTO, a))
    f = I.font(96, True)
    righe = _a_capo(d, domanda, f, X1 - X0)
    for i, r in enumerate(righe):
        ai = _ease((t - 0.2 - i * 0.15) / 0.5)
        _centro(d, 660 + i * 116 + int(30 * (1 - ai)), r, f, _mix(I.BIANCO, ai))
    y = 660 + len(righe) * 116 + 50
    _centro(d, y, "Te lo spiego in 20 secondi", I.font(44, True), _mix(I.GRIGIO, _ease((t - 0.9) / 0.5)))


def scena_punto(d, t, tema, n, totale, testo):
    _testata(d)
    d.text((X0, 250), tema.upper(), font=I.font(52, True), fill=I.ACCENTO)
    a = _ease(t / 0.45)
    # numero del punto in un cerchio
    cx, cy, r = W // 2, 620, 70
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=_mix((26, 95, 208), a))
    num = f"{n}"
    fn = I.font(80, True)
    d.text((cx - d.textlength(num, font=fn) / 2, cy - 52), num, font=fn, fill=_mix(I.BIANCO, a))
    _centro(d, 710, f"{n} di {totale}", I.font(34), _mix(I.GRIGIO, a))
    f = I.font(66, True)
    righe = _a_capo(d, testo, f, X1 - X0)
    y0 = 820
    for i, rr in enumerate(righe):
        ai = _ease((t - 0.15 - i * 0.12) / 0.45)
        _centro(d, y0 + i * 84 + int(26 * (1 - ai)), rr, f, _mix(I.BIANCO, ai))


def scena_finale_spiegone(d, t, sito, canale):
    scena_finale(d, t, sito, canale)
    _centro(d, 1300, "Informazione, non consulenza finanziaria", I.font(32), _mix(I.GRIGIO, _ease((t - 1) / 0.5)))


def spiegone(percorso, tema, domanda, punti, sito, canale):
    """Video sempre valido: domanda, 3-4 punti, invito a seguire. Durata circa 18-22 secondi."""
    scene = [(2.8, lambda d, t: scena_domanda(d, t, tema, domanda))]
    for i, p in enumerate(punti, 1):
        durata = 2.6 + len(p) * 0.022   # più testo, più tempo per leggerlo
        scene.append((durata, lambda d, t, i=i, p=p: scena_punto(d, t, tema, i, len(punti), p)))
    scene.append((3.4, lambda d, t: scena_finale_spiegone(d, t, sito, canale)))
    return _monta(percorso, scene)


# ---------------------------------------------------------------- montaggio
def crea(percorso, righe, fg, quando, notizie, sito, canale):
    scene = [(2.6, lambda d, t: scena_apertura(d, t, quando)),
             (0.9 + len(righe) * 0.32 + 2.6, lambda d, t: scena_mercati(d, t, righe, fg))]
    if notizie:
        scene.append((0.8 + len(notizie) * 1.6 + 2.0, lambda d, t: scena_notizie(d, t, notizie)))
    scene.append((3.4, lambda d, t: scena_finale(d, t, sito, canale)))
    return _monta(percorso, scene)


def _monta(percorso, scene):
    if not (I.DISPONIBILE and FFMPEG):
        print("  video saltato (pip install pillow imageio-ffmpeg)")
        return False
    totale = sum(s[0] for s in scene)
    # colonna sonora originale: diversa per ogni video (dipende dal nome del file e dalla durata)
    audio = os.path.join(tempfile.gettempdir(), "pg-audio-" + os.path.basename(percorso) + ".wav")
    tagli, acc = [], 0.0
    for durata, _ in scene[:-1]:
        acc += durata
        tagli.append(acc)
    seme = zlib.crc32(f"{os.path.basename(percorso)}{totale:.2f}{len(scene)}".encode())
    try:
        import musica
        con_audio = musica.crea(audio, totale, tagli, seme)
    except Exception as ex:
        print("  musica non creata, video senza audio:", ex)
        con_audio = False
    cmd = [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if con_audio:
        cmd += ["-i", audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "160k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", percorso]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    inizio = 0.0
    for durata, disegna in scene:
        n = int(round(durata * FPS))
        for k in range(n):
            t = k / FPS
            im = I.Image.new("RGB", (W, H), I.FONDO)
            d = I.ImageDraw.Draw(im)
            disegna(d, t)
            _barra(d, inizio + t, totale)
            sfuma = min(1.0, t / 0.2, (durata - t) / 0.2)   # breve dissolvenza tra una scena e l'altra
            if sfuma < 1:
                im = I.Image.blend(I.Image.new("RGB", (W, H), I.FONDO), im, max(0.0, sfuma))
            proc.stdin.write(im.tobytes())
        inizio += durata
    proc.stdin.close()
    ok = proc.wait() == 0
    if con_audio:
        try:
            os.remove(audio)
        except OSError:
            pass
    return ok


def didascalia(righe, notizie, sito, canale):
    """Testo da incollare sotto il video, con gli hashtag."""
    def trova(nome):
        return next((r for r in righe if r["nome"] == nome), None)
    pezzi = []
    for nome in ("FTSE MIB", "S&P 500", "Bitcoin", "Oro"):
        r = trova(nome)
        if r:
            pezzi.append(f'{nome} {r["var_txt"]}')
    testo = "I mercati di oggi in 20 secondi 📊\n"
    if pezzi:
        testo += " · ".join(pezzi) + "\n"
    if notizie:
        testo += "\n" + "\n".join("👉 " + n for n in notizie[:2]) + "\n"
    testo += "\nIl briefing gratis 3 volte al giorno: link in bio"
    if canale:
        testo += f" o su Telegram https://t.me/{canale}"
    testo += (f"\n🌐 https://{sito}\n\n"   # indirizzo completo: diventa un link cliccabile
              "#borsa #finanza #mercati #investire #economia #bitcoin #crypto #ftsemib #wallstreet #oro "
              "#trading #notizie #finanzapersonale #imparacontiktok")
    return testo
