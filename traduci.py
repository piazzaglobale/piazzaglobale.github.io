"""Traduzione automatica gratuita e offline dei titoli (italiano <-> inglese).

Usa i modelli aperti di Argos Translate (licenza libera) con il motore CTranslate2.
Nessun servizio a pagamento, nessuna chiave: i modelli (~85 MB ciascuno) si scaricano
una volta nella cartella modelli/ e le traduzioni già fatte si salvano in cache/.
Se le librerie non sono installate, il sito si genera lo stesso con i titoli originali.
"""
import glob
import json
import os
import urllib.request
import zipfile

BASE = os.path.dirname(os.path.abspath(__file__))
MODELLI = os.path.join(BASE, "modelli")
CACHE = os.path.join(BASE, "cache", "traduzioni.json")
URL = "https://argos-net.com/v1/translate-{}-1_0.argosmodel"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

try:
    import ctranslate2
    import sentencepiece
    DISPONIBILE = True
except ImportError:
    DISPONIBILE = False

_motori = {}
_cache = None


def _carica_cache():
    global _cache
    if _cache is None:
        try:
            with open(CACHE, encoding="utf-8") as f:
                _cache = json.load(f)
        except (OSError, ValueError):
            _cache = {}
    return _cache


def salva_cache():
    if _cache is None:
        return
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    # tengo solo le ultime 20.000 voci per non far crescere il file all'infinito
    voci = list(_cache.items())[-20000:]
    with open(CACHE, "w", encoding="utf-8") as f:
        json.dump(dict(voci), f, ensure_ascii=False)


def _motore(da, a):
    chiave = f"{da}_{a}"
    if chiave in _motori:
        return _motori[chiave]
    cartella = os.path.join(MODELLI, chiave)
    if not glob.glob(os.path.join(cartella, "*", "model")):
        os.makedirs(MODELLI, exist_ok=True)
        pacchetto = os.path.join(MODELLI, f"{chiave}.argosmodel")
        if not os.path.exists(pacchetto):
            print(f"  scarico il modello di traduzione {chiave}…")
            # il server rifiuta (403) i programmi che si presentano come "Python-urllib"
            req = urllib.request.Request(URL.format(chiave), headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as r, open(pacchetto + ".part", "wb") as f:
                while blocco := r.read(1 << 20):
                    f.write(blocco)
            os.replace(pacchetto + ".part", pacchetto)
        with zipfile.ZipFile(pacchetto) as z:
            z.extractall(cartella)
    radice = os.path.dirname(glob.glob(os.path.join(cartella, "*", "model"))[0])
    traduttore = ctranslate2.Translator(os.path.join(radice, "model"), device="cpu", inter_threads=2)
    sp = sentencepiece.SentencePieceProcessor(model_file=os.path.join(radice, "sentencepiece.model"))
    _motori[chiave] = (traduttore, sp)
    return _motori[chiave]


def traduci(testi, da, a):
    """Traduce una lista di testi. Restituisce una lista della stessa lunghezza
    (con il testo originale dove la traduzione non è possibile)."""
    if da == a or not testi:
        return list(testi)
    cache = _carica_cache()
    chiavi = [f"{da}>{a}|{t}" for t in testi]
    mancanti = sorted({t for t, k in zip(testi, chiavi) if k not in cache})
    if mancanti and DISPONIBILE:
        try:
            traduttore, sp = _motore(da, a)
            token = sp.encode(mancanti, out_type=str)
            risultati = traduttore.translate_batch(token, max_batch_size=32, beam_size=2, max_decoding_length=160)
            for t, r in zip(mancanti, risultati):
                cache[f"{da}>{a}|{t}"] = sp.decode(r.hypotheses[0]).strip()
        except Exception as ex:  # il sito deve generarsi comunque
            print(f"  traduzione {da}->{a} non riuscita: {ex}")
    return [cache.get(k, t) for t, k in zip(testi, chiavi)]
