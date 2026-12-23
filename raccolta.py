"""Raccolta dati da fonti gratuite: RSS/Atom, Reddit, GDELT, mercati, crypto, terremoti.

Solo libreria standard di Python: nessuna installazione necessaria.
"""
import html
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import config

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36 UfficioMonitor/1.0")


UA_SEMPLICE = "Mozilla/5.0 UfficioMonitor/1.0"  # Reddit blocca gli UA "da browser" usati da script


def scarica(url, timeout=20):
    ua = UA_SEMPLICE if "reddit.com" in url else UA
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.URLError as e:
        # Alcuni siti (es. BCE) non inviano il certificato intermedio: Python non lo
        # recupera da solo, Windows sì. Riprovo con PowerShell, che verifica comunque il certificato.
        if "CERTIFICATE_VERIFY_FAILED" not in str(e) or os.name != "nt":
            raise
        cmd = ["powershell", "-NoProfile", "-Command",
               "[Console]::OutputEncoding=[Text.Encoding]::UTF8;"
               "(Invoke-WebRequest -UseBasicParsing -TimeoutSec %d -Uri $env:UFFICIO_URL).Content" % timeout]
        r = subprocess.run(cmd, capture_output=True, timeout=timeout + 15,
                           env={**os.environ, "UFFICIO_URL": url})
        if r.returncode != 0:
            raise
        return r.stdout


def scarica_json(url, timeout=20):
    return json.loads(scarica(url, timeout).decode("utf-8", "replace"))


def _pulisci(testo, maxlen=400):
    if not testo:
        return ""
    testo = re.sub(r"<[^>]+>", " ", testo)
    testo = html.unescape(testo)
    testo = re.sub(r"\s+", " ", testo).strip()
    return testo[:maxlen]


def _data(testo):
    """Converte una data RSS/ISO in ISO UTC. Se non leggibile, usa 'adesso'."""
    if testo:
        testo = testo.strip()
        for fn in (parsedate_to_datetime, datetime.fromisoformat):
            try:
                d = fn(testo)
                if d.tzinfo is None:
                    d = d.replace(tzinfo=timezone.utc)
                return d.astimezone(timezone.utc).isoformat(timespec="seconds")
            except Exception:
                pass
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _locale(tag):
    return tag.rsplit("}", 1)[-1].lower()


def _figlio(el, *nomi):
    for c in el:
        if _locale(c.tag) in nomi:
            return c
    return None


_IMG_EST = re.compile(r"\.(jpe?g|png|webp|gif)(\?|$)", re.I)


def _immagine(el):
    """Cerca la miniatura che il feed stesso fornisce (media:thumbnail, media:content,
    enclosure, o la prima <img> nel testo). Sceglie la più grande dichiarata."""
    candidati = []
    for c in el.iter():
        nome = _locale(c.tag)
        url = c.get("url") or c.get("href") or ""
        if not url.startswith("http"):
            continue
        tipo = (c.get("type") or "").lower()
        medium = (c.get("medium") or "").lower()
        if nome == "thumbnail" or (nome in ("content", "enclosure", "link") and
                                   (tipo.startswith("image") or medium == "image" or _IMG_EST.search(url))):
            if nome == "link" and c.get("rel") not in ("enclosure", None):
                continue
            try:
                larghezza = int(c.get("width") or 0)
            except ValueError:
                larghezza = 0
            candidati.append((larghezza, url))
    if candidati:
        # la più vicina a 600px di larghezza (nitida ma leggera); senza dimensioni, la prima
        con_dim = [x for x in candidati if x[0]]
        if con_dim:
            return min(con_dim, key=lambda x: abs(x[0] - 600))[1]
        return candidati[0][1]
    for c in el:
        if _locale(c.tag) in ("description", "encoded", "content", "summary") and c.text:
            m = re.search(r"<img[^>]+src=[\"'](https?://[^\"']+)", c.text)
            if m:
                return html.unescape(m.group(1))
    return ""


def leggi_feed(nome, url, area):
    """Legge un feed RSS 2.0 / RSS 1.0 / Atom e restituisce una lista di notizie."""
    root = ET.fromstring(scarica(url))
    notizie = []
    for el in root.iter():
        if _locale(el.tag) not in ("item", "entry"):
            continue
        t = _figlio(el, "title")
        titolo = _pulisci(t.text if t is not None else "", 300)
        if not titolo:
            continue
        link_el = _figlio(el, "link")
        link = ""
        if link_el is not None:
            link = (link_el.text or "").strip() or link_el.get("href", "")
        if not link:
            g = _figlio(el, "guid", "id")
            link = (g.text or "").strip() if g is not None else ""
        d = _figlio(el, "pubdate", "published", "updated", "date")
        s = _figlio(el, "description", "summary", "content")
        notizie.append({
            "titolo": titolo,
            "link": link,
            "fonte": nome,
            "area": area,
            "pubblicato": _data(d.text if d is not None else None),
            "sommario": _pulisci(s.text if s is not None else ""),
            "immagine": _immagine(el),
        })
    return notizie[:60]


def leggi_gdelt(nome, query):
    q = urllib.parse.urlencode({
        "query": query, "mode": "artlist", "format": "json",
        "maxrecords": 75, "timespan": "2h", "sort": "datedesc",
    })
    testo = scarica("https://api.gdeltproject.org/api/v2/doc/doc?" + q, 30).decode("utf-8", "replace")
    if not testo.strip().startswith("{"):
        raise RuntimeError(testo[:120])
    dati = json.loads(testo)
    notizie = []
    for a in dati.get("articles", []):
        sd = a.get("seendate", "")
        try:
            pub = datetime.strptime(sd, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).isoformat(timespec="seconds")
        except ValueError:
            pub = _data(None)
        notizie.append({
            "titolo": _pulisci(a.get("title", ""), 300),
            "link": a.get("url", ""),
            "fonte": f"{a.get('domain', 'GDELT')}",
            "area": "gdelt",
            "pubblicato": pub,
            "sommario": f"{nome} · {a.get('sourcecountry', '')}",
            "immagine": a.get("socialimage", "") if str(a.get("socialimage", "")).startswith("https") else "",
        })
    return notizie


def leggi_terremoti():
    dati = scarica_json("https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson")
    notizie = []
    for f in dati.get("features", []):
        p = f["properties"]
        mag = p.get("mag") or 0
        notizie.append({
            "titolo": f"Earthquake M{mag:.1f} - {p.get('place', '')}",
            "link": p.get("url", ""),
            "fonte": "USGS",
            "area": "mondo",
            "pubblicato": datetime.fromtimestamp(p["time"] / 1000, timezone.utc).isoformat(timespec="seconds"),
            "sommario": f"Tsunami: {'SÌ' if p.get('tsunami') else 'no'} · allerta: {p.get('alert') or '-'}",
            "magnitudo": mag,
        })
    return notizie


def leggi_mercati():
    risultati = []
    for simbolo, nome in config.MERCATI:
        try:
            url = ("https://query1.finance.yahoo.com/v8/finance/chart/"
                   + urllib.parse.quote(simbolo) + "?range=1d&interval=15m")
            res = scarica_json(url)["chart"]["result"][0]
            m = res["meta"]
            prezzo = m.get("regularMarketPrice")
            prec = m.get("chartPreviousClose") or m.get("previousClose")
            var = (prezzo - prec) / prec * 100 if prezzo and prec else None
            try:
                chiusure = res["indicators"]["quote"][0]["close"]
                orari = res.get("timestamp") or [None] * len(chiusure)
                coppie = [(t, round(c, 5)) for t, c in zip(orari, chiusure) if c is not None]
                serie = [c for _, c in coppie]
                tempi = [t for t, _ in coppie]
            except (KeyError, IndexError, TypeError):
                serie, tempi = [], []
            risultati.append({"nome": nome, "simbolo": simbolo, "valore": prezzo, "variazione": var,
                              "precedente": prec, "serie": serie, "tempi": tempi, "gruppo": _gruppo_mercato(simbolo)})
        except Exception as e:  # una fonte che non risponde non blocca le altre
            risultati.append({"nome": nome, "simbolo": simbolo, "valore": None, "variazione": None, "errore": str(e)[:80]})
    return risultati


def _gruppo_mercato(simbolo):
    if simbolo in ("^TNX", "EURUSD=X", "DX-Y.NYB", "^VIX"):
        return "Tassi, cambi & volatilità"
    if simbolo.endswith("=F"):
        return "Materie prime"
    return "Indici azionari"


def leggi_crypto():
    url = ("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=" + ",".join(config.CRYPTO)
           + "&sparkline=true&price_change_percentage=24h")
    dati = scarica_json(url)
    out = []
    for c in sorted(dati, key=lambda x: x.get("market_cap_rank") or 999):
        serie = (c.get("sparkline_in_7d") or {}).get("price") or []
        out.append({"nome": c.get("name"), "simbolo": (c.get("symbol") or "").upper(),
                    "valore": c.get("current_price"), "variazione": c.get("price_change_percentage_24h"),
                    "serie": [round(p, 6) for p in serie[-48:]],  # ultime 48 ore (dati orari)
                    "gruppo": "Crypto"})
    try:
        storia = scarica_json("https://api.alternative.me/fng/?limit=30")["data"]
        fg = storia[0]
        out.append({"nome": "Fear & Greed", "simbolo": "F&G", "valore": int(fg["value"]), "variazione": None,
                    "nota": fg["value_classification"], "gruppo": "Sentiment",
                    "serie": [int(x["value"]) for x in reversed(storia)]})
    except Exception:
        pass
    return out


_giro_gdelt = int(time.time() // 600)


def raccogli_notizie(log=print):
    """Scarica tutte le fonti in parallelo. Restituisce (notizie, stato_fonti)."""
    from concurrent.futures import ThreadPoolExecutor

    paralleli = {n: (leggi_feed, (n, u, a)) for n, u, a in config.FEED if "reddit.com" not in u}
    paralleli["USGS Terremoti"] = (leggi_terremoti, ())
    # Reddit e GDELT limitano le richieste: si scaricano uno alla volta con pause
    seq_reddit = [(n, leggi_feed, (n, u, a)) for n, u, a in config.FEED if "reddit.com" in u]
    # GDELT è molto restrittivo: una sola ricerca per giro, a rotazione
    global _giro_gdelt
    n_q, q_q = config.GDELT_QUERY[_giro_gdelt % len(config.GDELT_QUERY)]
    _giro_gdelt += 1
    seq_gdelt = [(n_q, leggi_gdelt, (n_q, q_q))]
    stato, tutte = {}, []

    def esegui(nome, fn, args, tentativi=1, pausa_retry=0):
        for i in range(tentativi):
            try:
                r = fn(*args)
                return nome, r, f"ok ({len(r)})"
            except Exception as e:
                errore = f"errore: {str(e)[:90]}"
                if "429" not in str(e) or i == tentativi - 1:
                    return nome, [], errore
                time.sleep(pausa_retry)

    def sequenza(lista, pausa, tentativi, pausa_retry):
        out = []
        for nome, fn, args in lista:
            out.append(esegui(nome, fn, args, tentativi, pausa_retry))
            time.sleep(pausa)
        return out

    with ThreadPoolExecutor(max_workers=14) as ex:
        f_reddit = ex.submit(sequenza, seq_reddit, 4, 2, 15)
        f_gdelt = ex.submit(sequenza, seq_gdelt, 8, 2, 20)
        risultati = list(ex.map(lambda k: esegui(k, *paralleli[k]), paralleli))
        risultati += f_reddit.result() + f_gdelt.result()

    for nome, r, s in risultati:
        tutte.extend(r)
        stato[nome] = s
    return [n for n in tutte if n["titolo"] and n["link"]], stato
