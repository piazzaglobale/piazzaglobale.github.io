"""Colonna sonora originale per i video (reel e spiegoni), creata dal programma: nessun diritto d'autore da pagare.

Base elettronica / "news" a 118 BPM: accordi morbidi, basso, batteria leggera, arpeggio e un piccolo effetto
(whoosh + campanella) a ogni cambio di scena. Tonalità e giro di accordi cambiano da un video all'altro.
Serve numpy (già installato con il traduttore). Se manca, i video escono senza audio come prima.
"""
import wave

try:
    import numpy as np
except Exception:   # senza numpy: niente musica, il video si fa lo stesso
    np = None

SR = 44100
BPM = 118          # lo stesso tempo è in animazioni.py (BATTITO)
# giri di accordi (semitoni sopra La2 = 110 Hz): fondamentale + tipo (m = minore, M = maggiore)
GIRI = [
    [(0, "m"), (8, "M"), (3, "M"), (10, "M")],    # Am F C G
    [(5, "m"), (1, "M"), (8, "M"), (3, "M")],     # Dm Bb F C
    [(7, "m"), (3, "M"), (10, "M"), (5, "M")],    # Em C G D
    [(3, "M"), (10, "M"), (0, "m"), (8, "M")],    # C G Am F
    [(2, "m"), (10, "M"), (5, "M"), (0, "M")],    # Bm G D A
]


def _hz(semi, ottava=0):
    return 110.0 * 2 ** ((semi + 12 * ottava) / 12)


def _accordo(radice, tipo):
    terza = 3 if tipo == "m" else 4
    return [radice, radice + terza, radice + 7]


def _passa_basso(x, a):
    """Filtro a un polo (rende i suoni più morbidi). a vicino a 1 = più scuro."""
    y = np.empty_like(x)
    acc = 0.0
    b = 1 - a
    for i in range(0, len(x), 4096):          # a blocchi per restare veloce
        blocco = x[i:i + 4096]
        out = np.empty_like(blocco)
        for j, v in enumerate(blocco):
            acc = acc * a + v * b
            out[j] = acc
        y[i:i + 4096] = out
    return y


def _onda(f, t, armoniche=4):
    """Onda calda: somma di poche armoniche (tra seno e dente di sega)."""
    s = np.zeros_like(t)
    for k in range(1, armoniche + 1):
        s += np.sin(2 * np.pi * f * k * t) / (k ** 1.6)
    return s


def crea(percorso, durata, tagli=(), seme=0):
    """Scrive un WAV stereo lungo `durata` secondi; `tagli` = istanti dei cambi di scena (per gli effetti)."""
    if np is None:
        return False
    rng = np.random.default_rng(seme)
    giro = GIRI[seme % len(GIRI)]
    trasp = int(rng.integers(-2, 3))
    n = int(durata * SR) + SR // 2
    t = np.arange(n) / SR
    sx, dx = np.zeros(n), np.zeros(n)
    battito = 60.0 / BPM
    battuta = battito * 4

    # --- accordi (pad) e basso: un accordo per battuta
    pad = np.zeros(n)
    basso = np.zeros(n)
    k = 0
    inizio = 0.0
    while inizio < durata + 1:
        radice, tipo = giro[k % len(giro)]
        radice += trasp
        a, b = int(inizio * SR), min(n, int((inizio + battuta) * SR))
        if a >= n:
            break
        tt = t[a:b] - inizio
        inv = np.minimum(1, tt / 0.35) * np.minimum(1, (battuta - tt) / 0.25 + 0.15)   # attacco e rilascio lenti
        for semi in _accordo(radice, tipo):
            for stacc in (-0.06, 0.06):                                                 # leggero chorus
                pad[a:b] += _onda(_hz(semi, 1) * (1 + stacc / 100), tt, 3) * inv * 0.13
        fb = _hz(radice, -1)
        for q in range(8):                                                              # basso a crome
            if q in (0, 3, 4, 6):
                qa = a + int(q * battito / 2 * SR)
                qb = min(b, qa + int(battito / 2 * SR * 0.9))
                if qa < qb:
                    tq = t[qa:qb] - t[qa]
                    basso[qa:qb] += (np.sin(2 * np.pi * fb * tq) + 0.35 * np.sin(4 * np.pi * fb * tq)) * np.exp(-tq * 5) * 0.34
        # arpeggio (pluck) a semicrome, alternato tra sinistra e destra
        note = _accordo(radice, tipo) + [radice + 12]
        for q in range(16):
            if rng.random() < 0.25 and q % 4:
                continue
            qa = a + int(q * battito / 4 * SR)
            qb = min(b, qa + int(0.35 * SR))
            if qa >= qb:
                continue
            tq = t[qa:qb] - t[qa]
            f = _hz(note[(q * 3 + k) % len(note)], 2)
            nota = np.sin(2 * np.pi * f * tq) * np.exp(-tq * 11) * 0.14
            if q % 2:
                sx[qa:qb] += nota * 0.8
                dx[qa:qb] += nota * 0.3
            else:
                sx[qa:qb] += nota * 0.3
                dx[qa:qb] += nota * 0.8
        inizio += battuta
        k += 1
    pad = _passa_basso(pad, 0.78)
    basso = _passa_basso(basso, 0.6)

    # --- batteria (parte dopo la prima battuta, così l'apertura è più "pulita")
    batt = np.zeros(n)
    rumore = rng.standard_normal(n)
    hh = rumore - _passa_basso(rumore, 0.55)          # rumore acuto per il charleston
    q = 0
    while q * battito / 2 < durata:
        pos = q * battito / 2
        a = int(pos * SR)
        if True:                                                           # la batteria parte subito: niente attese
            if q % 2 == 0 or (q % 8 == 7 and rng.random() < 0.5):          # cassa
                m = min(n, a + int(0.35 * SR))
                tq = t[a:m] - t[a]
                fr = 45 + 75 * np.exp(-tq * 28)
                batt[a:m] += np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tq * 9) * 0.7
            if q % 4 == 2:                                                 # rullante / battito di mani
                m = min(n, a + int(0.22 * SR))
                tq = t[a:m] - t[a]
                batt[a:m] += rumore[a:m] * np.exp(-tq * 22) * 0.28 + np.sin(2 * np.pi * 190 * tq) * np.exp(-tq * 30) * 0.2
            m = min(n, a + int(0.06 * SR))                                 # charleston su ogni croma
            tq = t[a:m] - t[a]
            batt[a:m] += hh[a:m] * np.exp(-tq * 70) * (0.11 if q % 2 else 0.06)
        q += 1

    # --- effetti sui cambi di scena: whoosh che sale + campanella
    fx = np.zeros(n)
    for tc in tagli:
        if tc <= 0.3 or tc >= durata - 0.3:
            continue
        a, b = int((tc - 0.45) * SR), int(tc * SR)
        tq = np.linspace(0, 1, b - a)
        w = rumore[a:b] * (tq ** 2) * 0.34
        fx[a:b] += w - _passa_basso(w, 0.9 - 0.5 * float(tq.mean()))
        m = min(n, b + int(0.6 * SR))
        tq = t[b:m] - t[b]
        fd = _hz(giro[0][0] + trasp + 7, 3)
        fx[b:m] += (np.sin(2 * np.pi * fd * tq) + 0.3 * np.sin(2 * np.pi * fd * 2.01 * tq)) * np.exp(-tq * 7) * 0.12

    centro = pad + basso + batt + fx
    sx += centro
    dx += centro
    # dissolvenza in apertura e in chiusura
    inv = np.minimum(1, t / 0.02) * np.clip((durata - t) / 0.25, 0, 1)   # quasi netta: il video riparte da capo senza buchi
    st = np.stack([sx * inv, dx * inv], axis=1)[: int(durata * SR)]
    st = np.tanh(st * 1.3)                                                  # compressione morbida
    st *= 0.84 / max(1e-6, np.abs(st).max())                                # circa −1,5 dB di picco
    dati = (st * 32767).astype("<i2").tobytes()
    with wave.open(percorso, "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(dati)
    return True


if __name__ == "__main__":
    import time
    t0 = time.time()
    crea("prova-musica.wav", 21, tagli=[2.8, 6.5, 10.2, 14.0, 17.6], seme=3)
    print(f"prova-musica.wav creato in {time.time() - t0:.1f} s")
