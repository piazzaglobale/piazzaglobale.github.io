"""Pubblica su TikTok, tramite Buffer, i 2 video del giorno: lo spiegone alle 12:30 e il reel alle 19:00 (ora italiana).

Gira su GitHub Actions dopo ogni aggiornamento programmato del sito, quindi funziona anche a PC spento.
Serve il segreto BUFFER_API_KEY (Buffer → Settings → API). Senza, lo script non fa nulla e non dà errore.

Uso:  python tiktok_buffer.py            → pubblica se è l'ora giusta e il video di oggi non è già in Buffer
      python tiktok_buffer.py --prova    → dice solo cosa farebbe, senza caricare né pubblicare
"""
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

from config_sito import URL_SITO

ORG = "6b296d483ae4417e2010f336"        # organizzazione Buffer di Piazza Globale
CANALE = "6b296d9901be4a856ca05c3a"     # TikTok @piazzaglobale_news
try:
    ROMA = ZoneInfo("Europe/Rome")
except Exception:   # Windows senza tzdata: solo per le prove locali (ora solare)
    ROMA = datetime.timezone(datetime.timedelta(hours=1))
API, UPLOAD = "https://api.buffer.com", "https://uploads.buffer.com/uploads/url"

# video, didascalia, ora di uscita, finestra in cui programmarlo, fino a quando recuperarlo se in ritardo
VIDEO = [
    {"nome": "spiegone", "mp4": "spiegone.mp4", "txt": "spiegone-didascalia.txt",
     "uscita": (12, 30), "da": (10, 0), "fino": (15, 0)},
    {"nome": "reel", "mp4": "reel.mp4", "txt": "reel-didascalia.txt",
     "uscita": (19, 0), "da": (18, 0), "fino": (21, 0)},
]


def chiama(url, dati, chiave):
    req = urllib.request.Request(url, data=json.dumps(dati).encode(), method="POST", headers={
        "Authorization": "Bearer " + chiave, "Content-Type": "application/json", "Prefer": "wait=30"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{url}: HTTP {e.code} {e.read().decode()[:300]}")


def graphql(query, chiave):
    r = chiama(API, {"query": query}, chiave)
    if r.get("errors"):
        raise RuntimeError("Buffer: " + json.dumps(r["errors"])[:400])
    return r["data"]


def scarica_testo(url):
    with urllib.request.urlopen(url + "?n=" + str(time.time()), timeout=30) as r:
        return r.read().decode("utf-8").strip()


def gia_fatti_oggi(chiave, oggi):
    """Prime righe dei post TikTok di oggi già in Buffer (programmati, in uscita o usciti)."""
    d = graphql('query { posts(first: 20, input: { organizationId: "%s", '
                'filter: { status: [scheduled, sending, sent], channelIds: ["%s"] }, '
                'sort: [{ field: dueAt, direction: desc }] }) '
                '{ edges { node { text dueAt createdAt } } } }' % (ORG, CANALE), chiave)
    righe = set()
    for e in d["posts"]["edges"]:
        n = e["node"]
        for campo in ("dueAt", "createdAt"):
            if n.get(campo):
                quando = datetime.datetime.fromisoformat(n[campo].replace("Z", "+00:00")).astimezone(ROMA)
                if quando.date() == oggi:
                    righe.add((n.get("text") or "").split("\n")[0].strip())
    return righe


def carica_video(chiave, url, nome):
    a = chiama(UPLOAD, {"url": url, "metadata": {"filename": nome, "organizationId": ORG}}, chiave)
    attesa = 5
    while a.get("status") == "processing":
        time.sleep(attesa)
        attesa = min(attesa * 2, 60)
        d = graphql('query { assets(input: { organizationId: "%s", ids: ["%s"] }) '
                    '{ edges { node { id status } } } }' % (ORG, a["id"]), chiave)
        a = d["assets"]["edges"][0]["node"]
    if a.get("status") != "ready":
        raise RuntimeError(f"video non accettato da Buffer: {a}")
    return a["id"]


def pubblica(chiave, testo, asset, uscita):
    if uscita:
        tempi = 'mode: customScheduled, dueAt: %s' % json.dumps(uscita.astimezone(datetime.timezone.utc).isoformat())
    else:
        tempi = 'mode: shareNow'
    d = graphql('mutation { createPost(input: { text: %s, channelId: "%s", schedulingType: automatic, %s, '
                'assets: [{ video: { id: "%s" } }] }) '
                '{ ... on PostActionSuccess { post { id dueAt } } ... on MutationError { message } } }'
                % (json.dumps(testo), CANALE, tempi, asset), chiave)
    r = d["createPost"]
    if "post" not in r:
        raise RuntimeError("Buffer ha rifiutato il post: " + r.get("message", str(r)))
    return r["post"]


def main():
    prova = "--prova" in sys.argv
    chiave = os.environ.get("BUFFER_API_KEY", "").strip()
    if not chiave and not prova:
        print("BUFFER_API_KEY non impostata: nessun video pubblicato.")
        return
    adesso = datetime.datetime.now(ROMA)
    oggi = adesso.date()
    sito = URL_SITO.rstrip("/") + "/"
    fatti = None
    errori = 0
    if chiave and not prova:
        # a ogni giro controlla che chiave e collegamento funzionino, anche fuori orario (1 richiesta)
        fatti = gia_fatti_oggi(chiave, oggi)
        print("Collegamento a Buffer OK. Post TikTok di oggi già in Buffer:", sorted(fatti) or "nessuno")
    for v in VIDEO:
        da = adesso.replace(hour=v["da"][0], minute=v["da"][1], second=0, microsecond=0)
        fino = adesso.replace(hour=v["fino"][0], minute=v["fino"][1], second=0, microsecond=0)
        uscita = adesso.replace(hour=v["uscita"][0], minute=v["uscita"][1], second=0, microsecond=0)
        if not da <= adesso < fino:
            print(f"{v['nome']}: non è l'ora ({adesso:%H:%M}), niente da fare.")
            continue
        try:
            testo = scarica_testo(sito + v["txt"])
            prima = testo.split("\n")[0].strip()
            if prova:
                print(f"{v['nome']}: pubblicherei «{prima}» alle {uscita:%H:%M}" if adesso < uscita - datetime.timedelta(minutes=5)
                      else f"{v['nome']}: pubblicherei «{prima}» subito")
                continue
            if fatti is None:
                fatti = gia_fatti_oggi(chiave, oggi)
            if prima in fatti:
                print(f"{v['nome']}: «{prima}» è già in Buffer per oggi.")
                continue
            asset = carica_video(chiave, f"{sito}{v['mp4']}?d={adesso:%Y%m%d%H%M}", f"{v['nome']}-{oggi}.mp4")
            quando = uscita if adesso < uscita - datetime.timedelta(minutes=5) else None
            post = pubblica(chiave, testo, asset, quando)
            print(f"{v['nome']}: «{prima}» programmato su TikTok ({post.get('dueAt') or 'subito'}).")
        except Exception as ex:
            errori += 1
            print(f"{v['nome']}: ERRORE {ex}")
    if errori:
        sys.exit(1)


if __name__ == "__main__":
    main()
