"""Video verticali (1080×1920, circa 15 secondi) per Reels, TikTok e YouTube Shorts: reel del giorno e spiegoni.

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
from datetime import datetime, timedelta

import immagini as I

try:
    import animazioni as A
except ImportError:       # senza Pillow niente video, ma il sito funziona
    A = None

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG = None

W, H, FPS = 1080, 1920, 30


def _accorcia(r, limite):
    """Frase breve da leggere al volo: senza parentesi, tagliata alla fine di una proposizione se si può."""
    r = re.sub(r"\s*\([^)]*\)", "", r).strip()
    if len(r) <= limite:
        return r
    tagli = [m.start() for m in re.finditer(r"[;:.,](?=\s)", r) if 45 <= m.start() <= limite]
    if tagli and r[:tagli[-1]].count("\"") % 2 == 0:
        return r[:tagli[-1]]
    r = r[:limite - 1].rsplit(" ", 1)[0]
    r = re.sub(r"(\s+(\w{1,3}|\w*['’]|con|per|tra|fra|dal|dalla|del|della|dello|nel|nella|sul|sulla|alla|che))+$", "", r)   # mai finire su una preposizione
    return r.rstrip(",;:") + "…"


def notizie_da_sintesi(sintesi, quante=3, limite=0):
    """Punti dell'"In 30 secondi" del briefing, senza markdown. Con limite: versione corta per i video."""
    out = []
    for r in sintesi.splitlines():
        r = r.strip()
        if not re.match(r"^([-*•]|\d+[.)])\s+", r):
            continue
        r = re.sub(r"^([-*•]|\d+[.)])\s+", "", r)
        r = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", r)
        r = re.sub(r"[*_`#]", "", r).strip()
        if limite:
            r = _accorcia(r, limite)
        elif len(r) > 150:
            r = r[:147].rsplit(" ", 1)[0] + "…"
        if r:
            out.append(r)
    return out[:quante]


# ---------------------------------------------------------------- montaggio (la grafica è in animazioni.py)
def _scene(voci):
    """[(testo, visuale, colore)] → scene complete di durata, al passo con la musica."""
    return [{"testo": t, "visuale": vis, "colore": c, "durata": A.durata(t)} for t, vis, c in voci]


def spiegone(percorso, voci, sito, nota=""):
    """Video sempre valido: si apre sul problema, ogni frase ha la sua animazione, finisce quando finisce la storia."""
    return _monta(percorso, _scene(voci), sito, nota)


def poster(percorso, voci):
    """Copertina del video (il primo fotogramma), per la pagina della guida."""
    im = next(A.fotogrammi(_scene(voci)[:1], piede="Le guide gratis"))
    im.resize((540, 960)).save(percorso, quality=88)


def recente(slug, adesso, roma, ore=14):
    """Vero se il briefing (briefing-AAAA-MM-GG-HHMM, ora italiana) è di giornata."""
    return adesso - datetime.strptime(slug, "briefing-%Y-%m-%d-%H%M").replace(tzinfo=roma) < timedelta(hours=ore)


DOVE = {"Bitcoin": "in Bitcoin", "Ethereum": "in Ethereum", "Oro": "in oro", "Brent": "sul petrolio", "S&P 500": "sull'S&P 500",
        "Nasdaq": "sul Nasdaq", "FTSE MIB": "sul FTSE MIB", "DAX": "sul DAX"}


def protagonista(righe, borse_chiuse=False):
    """Il movimento più forte del giorno; a Borse chiuse conta solo ciò che si scambia davvero (le crypto)."""
    voci = [r for r in righe if r["var"] is not None and r["nome"] in DOVE
            and (not borse_chiuse or r["nome"] in ("Bitcoin", "Ethereum"))]
    return max(voci, key=lambda r: abs(r["var"]), default=None)


def gancio_reel(r):
    """Il movimento del giorno raccontato con i soldi di chi guarda."""
    return f"Avevi 1.000 € {DOVE[r['nome']]}? Oggi sono {A.numero(1000 * (1 + r['var'] / 100))} €."


def crea(percorso, righe, fg, quando, notizie, sito, canale, borse_chiuse=False):
    """Reel del giorno: cosa è successo ai tuoi 1.000 €, i mercati, le notizie."""
    voci = []
    r = protagonista(righe, borse_chiuse)
    if r:
        su = r["var"] >= 0
        serie = r.get("serie") or []
        if len(serie) < 8 or (serie[-1] >= serie[0]) != su:      # la linea deve raccontare lo stesso verso del numero
            serie = None
        voci.append((gancio_reel(r), ("linea", {"forma": "su" if su else "giu", "da": 1000, "a": 1000 * (1 + r["var"] / 100),
                                                "serie": serie, "etichetta": f"{r['nome']} {r['var_txt']}"}), "verde" if su else "rosso"))
    scene = _scene(voci)
    tab = _scene([("Borse chiuse: ecco gli *ultimi* *prezzi*" if borse_chiuse else "Ecco i *mercati* di oggi",
                   ("tabella", {"righe": [(x["nome"], x["valore"], x["var"], x["var_txt"]) for x in righe[:8]]}), "azzurro")])[0]
    tab.update(durata=round(3.4 / A.BATTITO) * A.BATTITO, y=1300)
    scene.append(tab)
    for i, n in enumerate(notizie, 1):
        s = _scene([(n, ("notizia", {"n": i, "titolo": "COSA È SUCCESSO"}), ("oro", "viola")[(i - 1) % 2])])[0]
        s.update(y=860, righe=6)
        scene.append(s)
    return _monta(percorso, scene, sito, quando)


def _monta(percorso, scene, piede="", nota=""):
    if not (I.DISPONIBILE and FFMPEG):
        print("  video saltato (pip install pillow imageio-ffmpeg)")
        return False
    totale = sum(s["durata"] for s in scene)
    # colonna sonora originale: diversa per ogni video (dipende dal nome del file e dalla durata)
    audio = os.path.join(tempfile.gettempdir(), "pg-audio-" + os.path.basename(percorso) + ".wav")
    tagli, acc = [], 0.0
    for s in scene[:-1]:
        acc += s["durata"]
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
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-maxrate", "9M", "-bufsize", "18M",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", percorso]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for im in A.fotogrammi(scene, seme, piede, nota):
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    ok = proc.wait() == 0
    if con_audio:
        try:
            os.remove(audio)
        except OSError:
            pass
    return ok


def didascalia(righe, notizie, sito, canale, borse_chiuse=False):
    """Testo da incollare sotto il video, con gli hashtag."""
    def trova(nome):
        return next((r for r in righe if r["nome"] == nome), None)
    pezzi = []
    # a Borse chiuse i loro numeri sono dell'ultima seduta: tra i "mercati di oggi" restano solo le crypto
    for nome in ("Bitcoin", "Ethereum") if borse_chiuse else ("FTSE MIB", "S&P 500", "Bitcoin", "Oro"):
        r = trova(nome)
        if r and r["var"] is not None and abs(r["var"]) >= 0.005:      # "+0,00%" vuol dire mercato fermo
            pezzi.append(f'{nome} {r["var_txt"]}')
    r = protagonista(righe, borse_chiuse)
    testo = "I mercati di oggi in 15 secondi 📊\n"      # prima riga fissa: tiktok_buffer.py la usa per non pubblicare due volte
    if r:
        testo += gancio_reel(r) + "\n"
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
