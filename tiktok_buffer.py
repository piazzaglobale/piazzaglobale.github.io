"""Pubblica tramite Buffer i 2 video del giorno (spiegone alle 12:30, reel alle 19:00, ora italiana) su TikTok
e su ogni altro canale video collegato a Buffer: YouTube (come Short), Instagram e Facebook (come Reel).

Gira su GitHub Actions dopo ogni aggiornamento programmato del sito, quindi funziona anche a PC spento.
Serve il segreto BUFFER_API_KEY (Buffer → Settings → API). Senza, lo script non fa nulla e non dà errore.

Uso:  python tiktok_buffer.py            → programma su Buffer i video non ancora presenti (oggi e lo spiegone di domani)
      python tiktok_buffer.py --prova    → dice solo cosa farebbe, senza caricare né pubblicare
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import zlib
from zoneinfo import ZoneInfo

from config_sito import TELEGRAM, URL_SITO

ORG = "6b296d483ae4417e2010f336"        # organizzazione Buffer di Piazza Globale
CANALE = "6b296d9901be4a856ca05c3a"     # TikTok @piazzaglobale_news (sempre presente)
VIDEO_OK = ("tiktok", "youtube", "instagram", "facebook")   # servizi che accettano i nostri video verticali
try:
    ROMA = ZoneInfo("Europe/Rome")
except Exception:   # Windows senza tzdata: solo per le prove locali (ora solare)
    ROMA = datetime.timezone(datetime.timedelta(hours=1))
API, UPLOAD = "https://api.buffer.com", "https://uploads.buffer.com/uploads/url"

# GitHub non garantisce i giri ogni 30 minuti (a volte passano ore): per questo lo spiegone di domani
# viene programmato già oggi, e il reel ha una finestra ampia.
# giorno: 0 = oggi, 1 = domani; da/fino: ore (italiane) in cui il giro può programmarlo; uscita: ora di pubblicazione
VIDEO = [
    {"nome": "spiegone", "mp4": "spiegone.mp4", "txt": "spiegone-didascalia.txt",
     "giorno": 0, "uscita": (12, 30), "da": (2, 0), "fino": (15, 0)},
    {"nome": "spiegone di domani", "mp4": "spiegone-domani.mp4", "txt": "spiegone-domani-didascalia.txt",
     "giorno": 1, "uscita": (12, 30), "da": (2, 0), "fino": (24, 0)},
    {"nome": "reel", "mp4": "reel.mp4", "txt": "reel-didascalia.txt",
     "giorno": 0, "uscita": (19, 0), "da": (13, 0), "fino": (21, 0)},
]


STORIA_DOPO = 15      # minuti tra il Reel e la stessa clip nelle storie di Instagram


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


def canali(chiave):
    """Canali video collegati a Buffer: [(id, servizio, nome)]. Se l'elenco non si legge, solo TikTok."""
    try:
        d = graphql('query { channels(input: { organizationId: "%s" }) { id name service isDisconnected } }' % ORG, chiave)
        lista = [(c["id"], c["service"], c.get("name") or c["service"]) for c in d["channels"]
                 if c.get("service") in VIDEO_OK and not c.get("isDisconnected")]
        if lista:
            return lista
    except Exception as ex:
        print("Elenco canali non disponibile, uso solo TikTok:", ex)
    return [(CANALE, "tiktok", "piazzaglobale_news")]


def gia_in_buffer(chiave, canale):
    """Coppie (giorno di uscita, prima riga) dei post di un canale già in Buffer (programmati, in uscita o usciti)."""
    d = graphql('query { posts(first: 30, input: { organizationId: "%s", '
                'filter: { status: [scheduled, sending, sent], channelIds: ["%s"] }, '
                'sort: [{ field: dueAt, direction: desc }] }) '
                '{ edges { node { text dueAt createdAt } } } }' % (ORG, canale), chiave)
    fatti = set()
    for e in d["posts"]["edges"]:
        n = e["node"]
        campo = n.get("dueAt") or n.get("createdAt")
        if campo:
            quando = datetime.datetime.fromisoformat(campo.replace("Z", "+00:00")).astimezone(ROMA)
            fatti.add((quando.date(), firma((n.get("text") or "").split("\n")[0])))
            fatti.add((quando.date(), f"{quando:%H:%M}"))      # fascia occupata: se cambio un testo, non esce un doppione
    return fatti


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


def adatta(testo, servizio):
    """La didascalia nasce per TikTok: per gli altri social cambiano hashtag e link."""
    if servizio in ("youtube", "facebook"):
        # qui i link nel testo sono cliccabili e non esiste il "link in bio"
        da = f"utm_source={servizio}&utm_campaign={servizio}"
        sito = URL_SITO.rstrip("/") + "/?" + da
        testo = re.sub(r"(/guide/[\w-]+\.html)", lambda m: m.group(1) + "?" + da, testo)
        tg = f"https://t.me/{TELEGRAM}" if TELEGRAM else ""
        testo = testo.replace("link in bio o su Telegram", "su Telegram")
        testo = testo.replace("Telegram: link in bio", f"Telegram: {tg}\n🌐 Grafici e notizie: {sito}" if tg else f"il sito: {sito}")
        testo = testo.replace("link in bio", sito)
        testo = testo.replace("#imparacontiktok", "#shorts" if servizio == "youtube" else "#reels")
    elif servizio == "instagram":
        testo = testo.replace("#imparacontiktok", "#reels")
    if servizio not in ("youtube", "facebook"):   # qui i link non sono cliccabili: basta l'indirizzo del sito, facile da ricordare
        testo = re.sub(r"https://([\w.-]+)/guide/[\w-]+\.html", r"\1", testo)
    return testo


def firma(riga):
    """Prima riga del post senza la durata: serve a riconoscere un video già in Buffer anche se cambia quel numero."""
    return re.sub(r"\d+ secondi", "secondi", riga).strip()


# Per i Reel: prima le canzoni di tendenza; se Instagram non ne offre, una di queste ricerche (cambia ogni giorno).
RICERCHE = ("money trap instrumental", "lofi beat", "phonk instrumental", "hip hop instrumental", "upbeat instrumental")


def canzone(chiave, canale, seme):
    """Un brano della libreria musicale di Instagram, o None: in quel caso resta la musica originale del video.

    Solo brani di tipo "music": gli "originalSound" sono audio di altri utenti, spesso con voci o pubblicità."""
    campi = ("{ __typename ... on SearchInstagramAudioSuccess "
             "{ audio { id title type duration displayArtist creatorUsername } } }")
    n = zlib.crc32(seme.encode())
    tentativi = ['trendingInstagramAudio(input: { channelId: "%s", audioType: music })' % canale]
    for i in range(len(RICERCHE)):
        tentativi.append('searchInstagramAudio(input: { channelId: "%s", audioType: music, query: %s })'
                         % (canale, json.dumps(RICERCHE[(n + i) % len(RICERCHE)])))
    for t in tentativi:
        try:
            r = graphql("query { r: %s %s }" % (t, campi), chiave)["r"]
        except Exception as ex:
            print("Canzoni Instagram: ricerca non riuscita:", ex)
            continue
        if r["__typename"] != "SearchInstagramAudioSuccess":
            print("Canzoni Instagram: il canale va ricollegato a Buffer tramite Facebook.")
            return None
        brani = [b for b in r["audio"] if b["type"] == "music" and b["duration"] >= 25000]
        if not t.startswith("trending"):   # nelle ricerche meglio gli strumentali: niente testi a sorpresa
            brani = [b for b in brani if "instrumental" in b["title"].lower()]
        if brani:
            return brani[(n // 7) % len(brani)]
    return None


def extra(servizio, testo, brano=None, storia=False):
    """Impostazioni richieste da ogni social: YouTube vuole titolo e categoria, Instagram il tipo (Reel)."""
    if servizio == "youtube":
        titolo = testo.split("\n")[0].strip()[:95] + " #shorts"
        return ', metadata: { youtube: { type: short, title: %s, categoryId: "27", madeForKids: false } }' % json.dumps(titolo)
    if servizio == "facebook":
        return ", metadata: { facebook: { type: reel } }"
    if storia:
        return ", metadata: { instagram: { type: story, shouldShareToFeed: false } }"
    if servizio == "instagram":
        audio = ""
        if brano:   # la canzone sostituisce la nostra musica: due basi insieme si coprirebbero
            audio = (', audio: { audioId: %s, title: %s, type: music, duration: %d, displayArtist: %s, '
                     'audioVolume: 100, videoVolume: 0 }' % (json.dumps(brano["id"]), json.dumps(brano["title"]),
                                                              brano["duration"], json.dumps(brano.get("displayArtist"))))
        return ', metadata: { instagram: { type: reel, shouldShareToFeed: true%s } }' % audio
    return ""


def pubblica(chiave, testo, asset, uscita, canale=CANALE, servizio="tiktok", brano=None, storia=False):
    if uscita:
        tempi = 'mode: customScheduled, dueAt: %s' % json.dumps(uscita.astimezone(datetime.timezone.utc).isoformat())
    else:
        tempi = 'mode: shareNow'
    d = graphql('mutation { createPost(input: { text: %s, channelId: "%s", schedulingType: automatic, %s, '
                'assets: [{ video: { id: "%s" } }]%s }) '
                '{ ... on PostActionSuccess { post { id dueAt } } ... on MutationError { message } } }'
                % (json.dumps(testo), canale, tempi, asset, extra(servizio, testo, brano, storia)), chiave)
    r = d["createPost"]
    if "post" not in r:
        raise RuntimeError("Buffer ha rifiutato il post: " + r.get("message", str(r)))
    return r["post"]


def storia(chiave, v, prima, uscita, adesso, cid, fatti, asset, sito):
    """Lo stesso video anche nelle storie di Instagram, un quarto d'ora dopo il Reel. Restituisce l'asset usato."""
    ora = uscita + datetime.timedelta(minutes=STORIA_DOPO)
    if (uscita.date(), firma(prima)) not in fatti or (ora.date(), f"{ora:%H:%M}") in fatti:
        return asset        # il Reel non c'è, oppure la storia è già programmata
    if adesso > ora - datetime.timedelta(minutes=5):
        return asset
    if not asset:
        asset = carica_video(chiave, f"{sito}{v['mp4']}?d={adesso:%Y%m%d%H%M}", f"{v['mp4'][:-4]}-{uscita:%Y%m%d}.mp4")
    pubblica(chiave, "Storia: " + prima, asset, ora, cid, "instagram", storia=True)
    fatti.add((ora.date(), f"{ora:%H:%M}"))
    print(f"{v['nome']}: storia programmata su instagram ({ora:%d/%m %H:%M}).")
    return asset


def main():
    prova = "--prova" in sys.argv
    chiave = os.environ.get("BUFFER_API_KEY", "").strip()
    if not chiave and not prova:
        print("BUFFER_API_KEY non impostata: nessun video pubblicato.")
        return
    adesso = datetime.datetime.now(ROMA)
    oggi = adesso.date()
    sito = URL_SITO.rstrip("/") + "/"
    mezzanotte = datetime.datetime.combine(oggi, datetime.time(0, 0), ROMA)
    ore = lambda h_m, giorni=0: mezzanotte + datetime.timedelta(days=giorni, hours=h_m[0], minutes=h_m[1])
    fatti = {}
    errori = 0
    elenco = [(CANALE, "tiktok", "piazzaglobale_news")]
    if chiave and not prova:
        # a ogni giro controlla che chiave e collegamento funzionino, anche fuori orario
        elenco = canali(chiave)
        for cid, serv, nome in elenco:
            fatti[cid] = gia_in_buffer(chiave, cid)
            print(f"Collegamento a Buffer OK ({serv} {nome}). Già in Buffer:",
                  sorted(f"{g} {t}" for g, t in fatti[cid] if g >= oggi) or "nessuno")
            if serv == "instagram":   # controllo a ogni giro che la ricerca delle canzoni funzioni
                b = canzone(chiave, cid, str(oggi))
                print("Canzoni Instagram:", f"OK, per esempio «{b['title']}» di {b.get('displayArtist')}" if b else "nessuna")
    for v in VIDEO:
        uscita = ore(v["uscita"], v["giorno"])
        if not ore(v["da"]) <= adesso < ore(v["fino"]):
            print(f"{v['nome']}: non è l'ora ({adesso:%H:%M}), niente da fare.")
            continue
        try:
            testo = scarica_testo(sito + v["txt"])
            prima = testo.split("\n")[0].strip()
            quando = uscita if adesso < uscita - datetime.timedelta(minutes=5) else None
            if prova:
                print(f"{v['nome']}: pubblicherei «{prima}» " + (f"il {uscita:%d/%m alle %H:%M}" if quando else "subito"))
                continue
        except Exception as ex:
            errori += 1
            print(f"{v['nome']}: ERRORE {ex}")
            continue
        asset = None
        for cid, serv, nome in elenco:
            try:
                if {(uscita.date(), firma(prima)), (uscita.date(), f"{uscita:%H:%M}")} & fatti.get(cid, set()):
                    print(f"{v['nome']}: «{prima}» è già in Buffer su {serv} per il {uscita:%d/%m}.")
                    continue
                if not asset:
                    asset = carica_video(chiave, f"{sito}{v['mp4']}?d={adesso:%Y%m%d%H%M}", f"{v['mp4'][:-4]}-{uscita:%Y%m%d}.mp4")
                brano = canzone(chiave, cid, f"{uscita.date()}{prima}") if serv == "instagram" else None
                try:
                    post = pubblica(chiave, adatta(testo, serv), asset, quando, cid, serv, brano)
                except RuntimeError as ex:
                    # solo se Buffer ha rifiutato il post (non per errori di rete: rischierei un doppione)
                    if not brano or not (str(ex).startswith("Buffer") or "HTTP 400" in str(ex)) or "maximum number of posts" in str(ex):
                        raise
                    print(f"{v['nome']}: canzone non accettata ({ex}), uso la musica originale.")
                    brano = None
                    post = pubblica(chiave, adatta(testo, serv), asset, quando, cid, serv)
                if brano:
                    print(f"{v['nome']}: canzone «{brano['title']}» di {brano.get('displayArtist')}.")
                fatti.setdefault(cid, set()).add((uscita.date(), firma(prima)))
                print(f"{v['nome']}: «{prima}» programmato su {serv} ({post.get('dueAt') or 'subito'}).")
            except Exception as ex:
                if "maximum number of posts" in str(ex):   # limite giornaliero del social (YouTube: 1): non è un guasto
                    print(f"{v['nome']} su {serv}: limite giornaliero raggiunto, salto.")
                    continue
                if "not available on the Free plan" in str(ex):   # Buffer gratis, dal 29/12/2026, a volte rifiuta YouTube
                    print(f"{v['nome']} su {serv}: non compreso nel piano gratuito di Buffer, salto.")
                    continue
                errori += 1
                print(f"{v['nome']} su {serv}: ERRORE {ex}")
        for cid, serv, nome in elenco:
            if serv == "instagram":
                try:
                    asset = storia(chiave, v, prima, uscita, adesso, cid, fatti.get(cid, set()), asset, sito)
                except Exception as ex:      # la storia è un di più: se non riesce, il resto va avanti
                    print(f"{v['nome']}: storia non programmata ({ex}).")
    if errori:
        sys.exit(1)


if __name__ == "__main__":
    main()
