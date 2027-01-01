"""Genera il sito pubblico statico (italiano + inglese) nella cartella sito/.

Uso:  python genera.py
Ogni esecuzione raccoglie le notizie, le analizza, traduce i titoli e riscrive tutte le pagine.
Online lo esegue GitHub Actions ogni 30 minuti (vedi .github/workflows/pubblica.yml).
"""
import html
import json
import math
import os
import posixpath
import re
import shutil
import sys
import urllib.parse
from datetime import datetime, timedelta, timezone

import analisi
import calcolatori as CL
import config_sito as C
import guide as GD
import immagini
import pagine_borsa as PB
import video
import raccolta
import tassi as TS
import testi as TX
import traduci

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "sito")
BRIEF_DIR = os.path.join(BASE, "briefing")
ADESSO = datetime.now(timezone.utc)
PRINCIPALE = C.LINGUE[0]
try:
    from zoneinfo import ZoneInfo
    ROMA = ZoneInfo("Europe/Rome")
except Exception:   # Windows senza tzdata
    ROMA = timezone(timedelta(hours=1))
e = html.escape
STABLE = {"USDT", "USDC", "DAI", "FDUSD", "TUSD", "USDE", "USDS", "PYUSD", "USD1", "BUSD", "USDD", "RLUSD"}


# ================================================================ utilità
def _ultima_domenica(anno, mese):
    d = datetime(anno, mese + 1, 1, tzinfo=timezone.utc) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() + 1) % 7)


def ora_italia(dt):
    """UTC -> ora italiana (CET/CEST) senza dipendenze esterne."""
    inizio = _ultima_domenica(dt.year, 3).replace(hour=1)
    fine = _ultima_domenica(dt.year, 10).replace(hour=1)
    return dt + timedelta(hours=2 if inizio <= dt < fine else 1)


def iso(s):
    return datetime.fromisoformat(s).astimezone(timezone.utc)


def data_lunga(dt, L):
    l = ora_italia(dt)
    return f"{TX.GIORNI[L][l.weekday()]} {l.day} {TX.MESI[L][l.month - 1]} {l.year}"


def orario(dt):
    return ora_italia(dt).strftime("%H:%M")


def numero(v, dec, L):
    s = f"{v:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".") if L == "it" else s


def prezzo(v, L):
    if v is None:
        return "–"
    return "$" + numero(v, 0 if v >= 1000 else 2 if v >= 1 else 4, L)


def var_pct(v, L):
    if v is None:
        return "–", ""
    cls = "up" if v >= 0.005 else "down" if v <= -0.005 else ""
    seg = "▲" if cls == "up" else "▼" if cls == "down" else "■"
    return f"{seg} {numero(abs(v), 2, L)}%", cls


def capitalizzazione(v, L):
    if not v:
        return "–"
    for soglia, suff in ((1e12, {"it": " mila mld", "en": "T"}), (1e9, {"it": " mld", "en": "B"}), (1e6, {"it": " mln", "en": "M"})):
        if v >= soglia:
            return "$" + numero(v / soglia, 2 if soglia == 1e12 else 1, L) + suff[L]
    return "$" + numero(v, 0, L)


def percorso(L, chiave):
    return TX.CARTELLA[L] + TX.PAGINE[chiave][L]


def rel(da, a):
    """Link relativo da una pagina a un'altra (funziona anche se il sito sta in una sottocartella)."""
    return posixpath.relpath(a, posixpath.dirname(da) or ".")


# ================================================================ markdown -> HTML
def _inline(s):
    s = e(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener nofollow">\1</a>', s)
    s = re.sub(r"\[([^\]]+)\]\(([\w./-]+\.html)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(^|[^*])\*([^*\s][^*]*)\*", r"\1<em>\2</em>", s)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


def markdown(md):
    righe, out, lista, i = md.replace("\r", "").split("\n"), [], None, 0

    def chiudi():
        nonlocal lista
        if lista:
            out.append(f"</{lista}>")
            lista = None

    while i < len(righe):
        r = righe[i]
        if r.lstrip().startswith("|"):
            chiudi()
            tab = []
            while i < len(righe) and righe[i].lstrip().startswith("|"):
                tab.append(righe[i])
                i += 1
            celle = lambda x: [c.strip() for c in x.strip().strip("|").split("|")]
            corpo = [x for x in tab if not re.match(r"^\s*\|?\s*:?-{2,}", x)]
            out.append('<div class="tab"><table><thead><tr>' + "".join(f"<th>{_inline(c)}</th>" for c in celle(corpo[0]))
                       + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in celle(x)) + "</tr>" for x in corpo[1:])
                       + "</tbody></table></div>")
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", r)
        if m:
            chiudi()
            n = min(len(m.group(1)) + 1, 4)
            out.append(f"<h{n}>{_inline(m.group(2))}</h{n}>")
        elif re.match(r"^\s*[-*]\s+", r):
            if lista != "ul":
                chiudi(); out.append("<ul>"); lista = "ul"
            out.append(f"<li>{_inline(re.sub(r'^\s*[-*]\s+', '', r))}</li>")
        elif re.match(r"^\s*\d+[.)]\s+", r):
            if lista != "ol":
                chiudi(); out.append("<ol>"); lista = "ol"
            out.append(f"<li>{_inline(re.sub(r'^\s*\d+[.)]\s+', '', r))}</li>")
        elif r.startswith(">"):
            chiudi(); out.append(f"<blockquote>{_inline(r[1:].strip())}</blockquote>")
        elif r.strip() and not re.match(r"^\s*(---|\*\*\*)\s*$", r):
            chiudi(); out.append(f"<p>{_inline(r)}</p>")
        else:
            chiudi()
        i += 1
    chiudi()
    return "\n".join(out)


# ================================================================ dati
def leggi_briefing(L):
    """briefing-AAAA-MM-GG-HHMM.md = italiano · briefing-AAAA-MM-GG-HHMM-en.md = inglese."""
    if not os.path.isdir(BRIEF_DIR):
        return []
    suff = "" if L == "it" else f"-{L}"
    out = []
    for nome in sorted(os.listdir(BRIEF_DIR), reverse=True):
        m = re.match(rf"briefing-(\d{{4}})-(\d{{2}})-(\d{{2}})-(\d{{2}})(\d{{2}}){re.escape(suff)}\.md$", nome)
        if not m:
            continue
        with open(os.path.join(BRIEF_DIR, nome), encoding="utf-8") as f:
            testo = f.read()
        y, mo, d, h, mi = map(int, m.groups())
        quando = f"{d} {TX.MESI[L][mo - 1]} {y}, {h:02d}:{mi:02d}"
        mm = re.search(r"(?:\*\*|#{1,3}\s*)[^\n]*30 (?:secondi|seconds)[^\n]*\n(.*?)(?=\n#{1,3}\s|\Z)", testo, re.S | re.I)
        corpo = re.sub(r"^#\s.*\n", "", testo, count=1)
        out.append({"slug": f"briefing-{y}-{mo:02d}-{d:02d}-{h:02d}{mi:02d}", "quando": quando,
                    "corpo": corpo, "sintesi": mm.group(1).strip() if mm else ""})
    return out


def leggi_crypto():
    url = ("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=50&page=1"
           "&sparkline=true&price_change_percentage=24h,7d")
    monete = raccolta.scarica_json(url)
    try:
        fg = raccolta.scarica_json("https://api.alternative.me/fng/?limit=30")["data"]
    except Exception:
        fg = []
    return monete, list(reversed(fg))


def lingua_fonte(n):
    return "it" if n["fonte"] in C.FONTI_ITALIANE else "en"


def prepara_titoli(eventi):
    """Aggiunge a ogni evento il titolo in ogni lingua (tradotto se serve)."""
    for n in eventi:
        n["t"] = {L: n["titolo"] for L in C.LINGUE}
        n["trad"] = {L: False for L in C.LINGUE}
    if not C.TRADUCI_TITOLI:
        return
    if not traduci.DISPONIBILE:
        print("  traduzione non disponibile (pip install ctranslate2 sentencepiece): titoli in lingua originale")
        return
    for da in {lingua_fonte(n) for n in eventi}:
        for a in C.LINGUE:
            if a == da:
                continue
            gruppo = [n for n in eventi if lingua_fonte(n) == da]
            tradotti = traduci.traduci([n["titolo"] for n in gruppo], da, a)
            for n, t in zip(gruppo, tradotti):
                if t and t != n["titolo"]:
                    n["t"][a], n["trad"][a] = t, True
    traduci.salva_cache()


# ================================================================ grafici (SVG fatti a mano, nessuna libreria)
def gauge(valore, etichetta):
    cx, cy, r = 110, 104, 84
    pt = lambda v, rr=r: (cx + rr * math.cos(math.pi * (1 - v / 100)), cy - rr * math.sin(math.pi * (1 - v / 100)))
    zone = [(0, 25, "#dc3c3d"), (25, 45, "#f18a59"), (45, 55, "#a7a7a7"), (55, 75, "#6fc36f"), (75, 100, "#0aac23")]
    archi = ""
    for a, b, col in zone:
        (x1, y1), (x2, y2) = pt(a + (0.8 if a else 0)), pt(b - (0.8 if b < 100 else 0))
        archi += f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 0 1 {x2:.1f},{y2:.1f}" stroke="{col}" stroke-width="18" fill="none"/>'
    nx, ny = pt(valore, r - 26)
    return (f'<svg class="gauge" viewBox="0 0 220 130" role="img" aria-label="{valore}/100 {e(etichetta)}">{archi}'
            f'<line x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" class="ndl"/><circle cx="{cx}" cy="{cy}" r="6" class="ndl-c"/>'
            f'<text x="{cx}" y="{cy - 22}" text-anchor="middle" class="g-v">{valore}</text></svg>')


def linea_fg(storia, L):
    if len(storia) < 2:
        return ""
    W, H, P, S = 320, 110, 22, 6
    x = lambda i: P + i * (W - P - S) / (len(storia) - 1)
    y = lambda v: 8 + (100 - v) / 100 * (H - 26)
    griglia = "".join(f'<line x1="{P}" x2="{W - S}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="gl"/>'
                      f'<text x="{P - 5}" y="{y(v) + 3.5:.1f}" text-anchor="end">{v}</text>' for v in (0, 25, 50, 75, 100))
    pts = " ".join(f"{x(i):.1f},{y(int(d['value'])):.1f}" for i, d in enumerate(storia))
    punti = ""
    for i, d in enumerate(storia):
        g = datetime.fromtimestamp(int(d["timestamp"]), timezone.utc)
        punti += f'<circle cx="{x(i):.1f}" cy="{y(int(d["value"])):.1f}" r="7" class="hit"><title>{g.day} {TX.MESI[L][g.month - 1][:3]}: {d["value"]}</title></circle>'
    ux, uy = x(len(storia) - 1), y(int(storia[-1]["value"]))
    return (f'<svg class="fg30" viewBox="0 0 {W} {H}" role="img">{griglia}<polyline points="{pts}" class="ln"/>'
            f'<circle cx="{ux:.1f}" cy="{uy:.1f}" r="4" class="dot-l"/>{punti}</svg>')


def spark(serie, su):
    if not serie or len(serie) < 2:
        return ""
    passo = max(1, len(serie) // 56)
    s = serie[::passo] + ([serie[-1]] if (len(serie) - 1) % passo else [])
    lo, hi = min(s), max(s)
    span = (hi - lo) or 1
    W, H = 110, 32
    pts = " ".join(f"{i * W / (len(s) - 1):.1f},{H - 2 - (v - lo) / span * (H - 4):.1f}" for i, v in enumerate(s))
    return f'<svg class="spk {"up" if su else "down"}" viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true"><polyline points="{pts}"/></svg>'


def movers(monete, L):
    def ancorata(c):  # stablecoin e titoli tokenizzati: prezzo fermo, non interessano qui
        v7 = c.get("price_change_percentage_7d_in_currency") or 0
        return (c.get("symbol") or "").upper() in STABLE or (abs(v7) < 1.5 and abs(c.get("price_change_percentage_24h") or 0) < 0.5)
    m = [c for c in monete if not ancorata(c) and c.get("price_change_percentage_24h") is not None]
    m.sort(key=lambda c: c["price_change_percentage_24h"], reverse=True)
    scelti = m[:5] + m[-5:] if len(m) >= 10 else m
    if not scelti:
        return ""
    W, R, LAB = 340, 27, 54
    massimo = max(abs(c["price_change_percentage_24h"]) for c in scelti) or 1
    centro = LAB + (W - LAB) / 2
    meta = (W - LAB) / 2 - 46
    righe = ""
    for i, c in enumerate(scelti):
        v = c["price_change_percentage_24h"]
        yy = 6 + i * R + (8 if i >= 5 else 0)
        w = max(2, abs(v) / massimo * meta)
        x0 = centro if v >= 0 else centro - w
        tx = centro + w + 6 if v >= 0 else centro - w - 6
        testo, _ = var_pct(v, L)
        righe += (f'<g><title>{e(c["name"])}: {testo}</title><text x="0" y="{yy + 14}" class="sym">{e(c["symbol"].upper()[:6])}</text>'
                  f'<rect x="{x0:.1f}" y="{yy + 2}" width="{w:.1f}" height="16" rx="4" class="{"bu" if v >= 0 else "bd"}"/>'
                  f'<text x="{tx:.1f}" y="{yy + 14}" text-anchor="{"start" if v >= 0 else "end"}" class="val">{testo}</text></g>')
    h = 6 + len(scelti) * R + 16
    return (f'<svg class="movers" viewBox="0 0 {W} {h}" role="img">'
            f'<line x1="{centro}" x2="{centro}" y1="0" y2="{h - 4}" class="ax"/>{righe}</svg>')


# ================================================================ mercati "dal vivo": dati nostri (Yahoo + CoinGecko), grafici disegnati nel browser
MERC = []   # riempito da main() con raccolta.leggi_mercati(): valore, variazione, serie intraday a 15 minuti
NOMI_EN = {"Argento": "Silver", "Oro": "Gold", "Petrolio WTI": "WTI crude", "Gas naturale": "Natural gas", "Tasso USA 10a": "US 10Y yield"}
GRUPPI = {"Indici azionari": ("Indici azionari", "Stock indices"), "Materie prime": ("Materie prime", "Commodities"),
          "Tassi, cambi & volatilità": ("Tassi, cambi e volatilità", "Rates, FX & volatility"), "Crypto": ("Crypto", "Crypto")}
POLSO = ["FTSEMIB.MI", "^GSPC", "^IXIC", "^GDAXI", "GC=F", "BZ=F", "EURUSD=X", "bitcoin"]


def nome_m(m, L):
    return NOMI_EN.get(m["nome"], m["nome"]) if L == "en" else m["nome"]


def dec_m(m):
    v = m.get("valore") or 0
    if m.get("simbolo") in ("EURUSD=X",):
        return 4
    if m.get("simbolo") in ("^TNX", "NG=F"):
        return 3
    return 0 if v >= 10000 else 2


def mercati_live(monete):
    """Mercati di borsa + le crypto principali, tutti con la stessa forma (per ticker, riquadri e mappa)."""
    out = [dict(m, chiave=m["simbolo"]) for m in MERC if m.get("valore") is not None]
    ora = int(ADESSO.timestamp())
    for c in monete[:6]:
        if (c.get("symbol") or "").upper() in STABLE or c.get("current_price") is None:
            continue
        s = ((c.get("sparkline_in_7d") or {}).get("price") or [])[-49:]
        out.append({"nome": c["name"], "simbolo": c["symbol"].upper(), "chiave": c["id"], "valore": c["current_price"],
                    "variazione": c.get("price_change_percentage_24h"), "precedente": s[-25] if len(s) > 25 else None,
                    "serie": [round(x, 6) for x in s], "tempi": [ora - (len(s) - 1 - i) * 3600 for i in range(len(s))],
                    "gruppo": "Crypto", "crypto": c["id"]})
    return out


def fmt_m(m, L):
    return numero(m["valore"], dec_m(m), L)


def freccia(v, L):
    if v is None:
        return '<span class="vr">–</span>'
    return f'<span class="vr {"up" if v >= 0 else "down"}">{"▲" if v >= 0 else "▼"} {var_testo(v, L)}</span>'


def nastro(L, monete):
    """Ticker scorrevole con i nostri dati (si ferma passandoci sopra; fermo se l'utente preferisce meno movimento)."""
    voci = "".join(f'<span class="tp-i"><b>{e(nome_m(m, L))}</b><span class="tp-v"{f" data-live={chr(34)}{m["crypto"]}{chr(34)}" if m.get("crypto") else ""}>{fmt_m(m, L)}</span>'
                   f'{freccia(m.get("variazione"), L)}</span>' for m in mercati_live(monete))
    if not voci:
        return ""
    return f'<div class="tape" aria-label="{"Mercati" if L == "it" else "Markets"}"><div class="tape-in">{voci}<span aria-hidden="true" class="tape-dup">{voci}</span></div></div>'


def mini_area(serie, su, prec=None):
    """Mini grafico ad area per i riquadri (si disegna con un'animazione all'apertura)."""
    if not serie or len(serie) < 2:
        return ""
    lo, hi = min(serie + ([prec] if prec else [])), max(serie + ([prec] if prec else []))
    span = (hi - lo) or 1
    W, H = 120, 36
    pts = [(i * W / (len(serie) - 1), H - 3 - (v - lo) / span * (H - 6)) for i, v in enumerate(serie)]
    linea = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    base = f'<line x1="0" x2="{W}" y1="{H - 3 - (prec - lo) / span * (H - 6):.1f}" y2="{H - 3 - (prec - lo) / span * (H - 6):.1f}" class="ma-p"/>' if prec else ""
    return (f'<svg class="ma {"up" if su else "down"}" viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true">{base}'
            f'<polygon points="0,{H} {linea} {W},{H}" class="ma-f"/><polyline points="{linea}" class="ma-l" /></svg>')


def polso(L, monete):
    """Riquadri dei mercati principali: clic su uno per vederlo nel grafico grande (disegnato da piazza.js)."""
    tutti = {m["chiave"]: m for m in mercati_live(monete)}
    scelti = [tutti[k] for k in POLSO if k in tutti]
    if not scelti:
        return "", ""
    dati, tiles = [], ""
    for i, m in enumerate(scelti):
        v = m.get("variazione")
        dati.append({"n": nome_m(m, L), "d": dec_m(m), "v": m["valore"], "c": v, "p": m.get("precedente"),
                     "s": m.get("serie", [])[-120:], "t": m.get("tempi", [])[-120:], "x": "24h" if m.get("crypto") else "1d"})
        tiles += (f'<button type="button" class="ptl" data-i="{i}" aria-pressed="{"true" if i == 0 else "false"}">'
                  f'<span class="pt-n">{e(nome_m(m, L))}</span>'
                  f'<span class="pt-v" data-count="{m["valore"]}" data-dec="{dec_m(m)}"{f" data-live={chr(34)}{m["crypto"]}{chr(34)}" if m.get("crypto") else ""}>{fmt_m(m, L)}</span>'
                  f'{freccia(v, L)}{mini_area(m.get("serie", []), (v or 0) >= 0, m.get("precedente"))}</button>')
    t = TX.T[L]
    griglia = f'<div class="pts" role="group" aria-label="{e(t["mercati_t"])}">{tiles}</div>'
    fuoco = (f'<div class="fz" id="fz"><div class="fz-h"><div><span class="fz-n"></span><span class="fz-v"></span><span class="fz-c"></span></div>'
             f'<span class="fz-x"></span></div><div class="fz-g"><svg class="fz-s" role="img" aria-label=""></svg><div class="fz-tip" hidden></div></div>'
             f'<script type="application/json" id="fz-dati">{json.dumps(dati, separators=(",", ":"))}</script></div>')
    return griglia, fuoco


def mappa(L, monete):
    """Mappa di calore dei mercati: il colore dice quanto si è mosso (verde sale, rosso scende, grigio fermo)."""
    gruppi = {}
    for m in mercati_live(monete):
        gruppi.setdefault(m["gruppo"], []).append(m)
    if not gruppi:
        return ""
    def passo(v):
        if v is None:
            return 0
        return max(-3, min(3, round(v / 0.6))) if abs(v) >= 0.15 else 0
    out = ""
    for g in ("Indici azionari", "Materie prime", "Tassi, cambi & volatilità", "Crypto"):
        if g not in gruppi:
            continue
        celle = "".join(f'<div class="hm-c" data-s="{passo(m.get("variazione"))}" title="{e(nome_m(m, L))}: {fmt_m(m, L)} ({var_testo(m.get("variazione"), L)})">'
                        f'<span class="hm-n">{e(nome_m(m, L))}</span><span class="hm-v">{fmt_m(m, L)}</span>'
                        f'<span class="hm-p">{var_testo(m.get("variazione"), L)}</span></div>' for m in gruppi[g])
        out += f'<div class="hm-g"><h3>{GRUPPI[g][0 if L == "it" else 1]}</h3><div class="hm">{celle}</div></div>'
    leg = "".join(f'<i data-s="{s}"></i>' for s in range(-3, 4))
    return f'<div class="hms">{out}</div><div class="hm-leg"><span>−2%</span>{leg}<span>+2%</span></div>'


# ================================================================ widget TradingView (gratuiti per siti pubblici)
def tv(widget, cfg, altezza, L):
    """Il widget lo monta piazza.js quando entra nello schermo, nel tema (chiaro/scuro) scelto dal visitatore."""
    cfg = {**cfg, "locale": TX.T[L]["locale"], "width": "100%", "height": "100%"}
    return (f'<div class="tv" style="height:{altezza}px" data-tv="{widget}" data-cfg="{e(json.dumps(cfg, separators=(",", ":")))}">'
            f'<div class="tv-wait">TradingView…</div></div>')


def ticker(L):
    s = [("FOREXCOM:SPXUSD", "S&P 500"), ("FOREXCOM:NSXUSD", "Nasdaq 100"), ("INDEX:DEU40", "DAX"), ("FX:EURUSD", "EUR/USD"),
         ("TVC:GOLD", "Gold" if L == "en" else "Oro"), ("TVC:UKOIL", "Brent"), ("TVC:US10Y", "US 10Y"),
         ("BITSTAMP:BTCUSD", "Bitcoin"), ("BITSTAMP:ETHUSD", "Ethereum")]
    cfg = {"symbols": [{"proName": p, "title": t} for p, t in s], "showSymbolLogo": True, "isTransparent": True,
           "displayMode": "adaptive", "colorTheme": "light", "locale": TX.T[L]["locale"]}
    return f'<div class="ticker" data-tv="ticker-tape" data-cfg="{e(json.dumps(cfg, separators=(",", ":")))}"></div>'


def grafico_apertura(L):
    """Grafico grande della home: un indice per scheda, intervalli da 1 giorno a tutto lo storico (widget TradingView)."""
    oro = "Oro" if L == "it" else "Gold"
    simboli = [("S&P 500", "FOREXCOM:SPXUSD"), ("Nasdaq 100", "FOREXCOM:NSXUSD"), ("DAX", "INDEX:DEU40"),
               ("FTSE MIB", "INDEX:FTSEMIB"), ("Bitcoin", "BITSTAMP:BTCUSD"), (oro, "TVC:GOLD"), ("EUR/USD", "FX:EURUSD")]
    cfg = {"symbols": [[n, f"{s}|1M"] for n, s in simboli], "chartOnly": False, "isTransparent": True, "autosize": True,
           "showVolume": False, "hideDateRanges": False, "scalePosition": "right", "scaleMode": "Normal",
           "fontSize": "10", "valuesTracking": "1", "changeMode": "price-and-percent", "chartType": "area", "lineWidth": 2,
           "lineType": 0, "lineColor": "rgba(26,95,208,1)", "topColor": "rgba(26,95,208,0.28)", "bottomColor": "rgba(26,95,208,0.02)",
           "dateRanges": ["1d|1", "1m|30", "3m|60", "12m|1D", "60m|1W", "all|1M"]}
    return tv("symbol-overview", cfg, 470, L)


def panoramica(L, altezza):
    nomi = {"it": ("Indici", "Materie prime", "Valute", "Obbligazioni"), "en": ("Indices", "Commodities", "Forex", "Bonds")}[L]
    tabs = [
        (nomi[0], [("FOREXCOM:SPXUSD", "S&P 500"), ("FOREXCOM:NSXUSD", "Nasdaq 100"), ("FOREXCOM:DJI", "Dow 30"),
                   ("INDEX:DEU40", "DAX"), ("FOREXCOM:UKXGBP", "FTSE 100"), ("INDEX:NKY", "Nikkei 225")]),
        (nomi[1], [("TVC:GOLD", "Gold"), ("TVC:SILVER", "Silver"), ("TVC:UKOIL", "Brent"), ("TVC:USOIL", "WTI"), ("NYMEX:NG1!", "Natural gas")]),
        (nomi[2], [("FX:EURUSD", "EUR/USD"), ("FX:GBPUSD", "GBP/USD"), ("FX:USDJPY", "USD/JPY"), ("FX:USDCHF", "USD/CHF"), ("TVC:DXY", "Dollar index")]),
        (nomi[3], [("TVC:US10Y", "US 10Y"), ("TVC:DE10Y", "Germany 10Y"), ("TVC:IT10Y", "Italy 10Y"), ("TVC:GB10Y", "UK 10Y"), ("TVC:JP10Y", "Japan 10Y")]),
    ]
    cfg = {"dateRange": "1D", "showChart": True, "isTransparent": True, "showSymbolLogo": True, "showFloatingTooltip": True,
           "plotLineColorGrowing": "rgba(10,172,35,1)", "plotLineColorFalling": "rgba(220,60,61,1)",
           "belowLineFillColorGrowing": "rgba(10,172,35,0.12)", "belowLineFillColorFalling": "rgba(220,60,61,0.12)",
           "tabs": [{"title": t, "symbols": [{"s": s, "d": d} for s, d in sy]} for t, sy in tabs]}
    return tv("market-overview", cfg, altezza, L)


# ================================================================ pezzi di pagina
def annuncio(posto, L):
    if not C.ADSENSE_CLIENT:
        if not getattr(C, "ANTEPRIMA_ANNUNCI", True):
            return ""
        return f'<div class="ad ad-{posto}" aria-hidden="true"><span>{TX.T[L]["ad"]}</span></div>'
    slot = C.ADSENSE_SLOT.get(posto, "")
    if not slot:
        return ""
    return (f'<div class="ad ad-{posto} ad-live"><span class="ad-lbl">{TX.T[L]["ad_lbl"]}</span>'
            f'<ins class="adsbygoogle" style="display:block" data-ad-client="{e(C.ADSENSE_CLIENT)}" '
            f'data-ad-slot="{e(slot)}" data-ad-format="auto" data-full-width-responsive="true"></ins>'
            f'<script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></div>')


def miniatura(n, classe="thumb"):
    cat = next((c for c in n["categorie"] if c != "Altro"), "Altro")
    icona, colore = TX.ICONE.get(cat, ("📰", "grigio"))
    img = ""
    if C.MOSTRA_IMMAGINI and (n.get("immagine") or "").startswith("https://"):
        img = (f'<img src="{e(n["immagine"])}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer" '
               f'onerror="this.remove()">')
    return f'<div class="{classe} c-{colore}" data-i="{icona}">{img}</div>'


def badge(cat, L):
    nome = TX.CATEGORIE[L].get(cat, cat)
    return f'<span class="b b-{TX.ICONE.get(cat, ("", "grigio"))[1]}">{e(nome)}</span>'


def titolo_link(n, L):
    tr = f' <span class="tr" title="{e(TX.T[L]["trad"])}: {e(n["titolo"])}">🌐</span>' if n["trad"][L] else ""
    lang = "" if n["trad"][L] or lingua_fonte(n) == L else f' lang="{lingua_fonte(n)}"'
    return f'<a href="{e(n["link"])}" target="_blank" rel="noopener nofollow"{lang}>{e(n["t"][L])}</a>{tr}'


IMP_ALTO, IMP_MEDIO = 6, 3  # soglie di punteggio per l'impatto stimato (stile Forex Factory)

# Borse principali: nome it, nome en, fuso orario, apertura e chiusura locali (il browser calcola ora legale e stato)
BORSE = [("Sydney", "Sydney", "Australia/Sydney", "10:00", "16:00"),
         ("Tokyo", "Tokyo", "Asia/Tokyo", "09:00", "15:30"),
         ("Hong Kong", "Hong Kong", "Asia/Hong_Kong", "09:30", "16:00"),
         ("Francoforte", "Frankfurt", "Europe/Berlin", "09:00", "17:30"),
         ("Milano", "Milan", "Europe/Rome", "09:00", "17:30"),
         ("Londra", "London", "Europe/London", "08:00", "16:30"),
         ("New York", "New York", "America/New_York", "09:30", "16:00")]


def cat_principale(n):
    return next((c for c in n["categorie"] if c != "Altro"), "Altro")


def slug_cat(cat):
    return TX.CATEGORIE["en"].get(cat, "Other").lower()


def impatto(n):
    if n["punteggio"] >= IMP_ALTO or n["n_fonti"] >= 4:
        return "h"
    if n["punteggio"] >= IMP_MEDIO or n["n_fonti"] >= 2:
        return "m"
    return "l"


def ico_imp(L, k):
    nome = TX.T[L]["imp"][k]
    return f'<span class="imp imp-{k}" role="img" aria-label="{nome}" title="{nome}"><i></i><i></i><i></i></span>'


def etichette(n, L):
    cat = cat_principale(n)
    return f'<div class="cats">{ico_imp(L, impatto(n))}{badge(cat, L) if cat != "Altro" else ""}</div>'


def caldo(n, L):
    if n["n_fonti"] < 2:
        return ""
    return f'<span class="hot" title="{e(TX.T[L]["riportata"].format(n=n["n_fonti"]))}">🔥 {TX.T[L]["n_testate"].format(n=n["n_fonti"])}</span>'


def meta(n, L):
    dt = iso(n["ultimo"])
    return (f'<div class="m"><span class="src">{e(n["fonte"])}</span>'
            f'<time datetime="{dt.isoformat()}" data-rel>{orario(dt)}</time>{caldo(n, L)}</div>')


def apertura(n, L):
    """Notizia di apertura: immagine grande con titolo sovrapposto (stile Yahoo Finanza)."""
    return (f'<article class="lead">{miniatura(n, "thumb xl")}<div class="lead-b">{etichette(n, L)}'
            f'<h2>{titolo_link(n, L)}</h2>{meta(n, L)}</div></article>')


def secondaria(n, L):
    return f'<article class="sec"><div class="sec-b">{etichette(n, L)}<h3>{titolo_link(n, L)}</h3>{meta(n, L)}</div>{miniatura(n, "thumb sm2")}</article>'


def carta(n, L):
    return f'<article class="crd">{miniatura(n, "thumb md")}<div class="crd-b">{etichette(n, L)}<h3>{titolo_link(n, L)}</h3>{meta(n, L)}</div></article>'


def riga_ff(n, L):
    """Riga del flusso notizie in stile Forex Factory: ora, impatto, immagine, titolo."""
    dt = iso(n["ultimo"])
    cat = cat_principale(n)
    return (f'<div class="ff-row" data-imp="{impatto(n)}" data-cat="{" ".join(slug_cat(c) for c in n["categorie"])}">'
            f'<time class="ff-t" datetime="{dt.isoformat()}">{orario(dt)}</time>{ico_imp(L, impatto(n))}{miniatura(n, "thumb xs")}'
            f'<div class="ff-b"><div class="ff-h">{titolo_link(n, L)}</div><div class="m">{badge(cat, L) if cat != "Altro" else ""}'
            f'<span class="src">{e(n["fonte"])}</span>{caldo(n, L)}</div></div></div>')


def riquadro(titolo, corpo, link=None, sub="", cls=""):
    a = f'<a class="box-l" href="{link[0]}">{link[1]}</a>' if link else ""
    s = f'<p class="sub">{sub}</p>' if sub else ""
    return f'<section class="box {cls}"><div class="box-h"><h2>{titolo}</h2>{a}</div>{s}{corpo}</section>'


def sessioni(L):
    """Orari delle borse (come la barra 'Market hours' di Forex Factory): lo stato lo calcola il browser."""
    righe = "".join(f'<div class="sx" data-tz="{tz}" data-o="{o}" data-c="{c}" data-f="{PB.feste(a)}"><span class="sx-n">{a if L == "it" else b}</span>'
                    f'<span class="sx-bar"><i></i><i></i></span><span class="sx-s">{o}–{c}</span></div>' for a, b, tz, o, c in BORSE)
    scala = "".join(f"<b>{h:02d}</b>" for h in (0, 6, 12, 18, 24))
    return f'<div class="sxs">{righe}<div class="sx-ax"><span></span><span class="sx-scale">{scala}</span><span></span></div></div>'


def pillole_borse(L):
    scelte = [x for x in BORSE if x[0] in ("Tokyo", "Londra", "Milano", "New York")]
    return "".join(f'<span class="pill" data-tz="{tz}" data-o="{o}" data-c="{c}" data-f="{PB.feste(a)}">{a if L == "it" else b}</span>' for a, b, tz, o, c in scelte)


def temi(eventi, L):
    """Quante notizie per tema: barre orizzontali, una sola serie."""
    conta = {}
    for n in eventi:
        c = cat_principale(n)
        if c != "Altro":
            conta[c] = conta.get(c, 0) + 1
    top = sorted(conta.items(), key=lambda x: -x[1])[:8]
    if not top:
        return ""
    mx = top[0][1]
    return '<div class="tms">' + "".join(
        f'<div class="tm" title="{e(TX.CATEGORIE[L][c])}: {v}"><span class="tm-n">{TX.ICONE[c][0]} {e(TX.CATEGORIE[L][c])}</span>'
        f'<span class="tm-b"><i style="width:{max(3, v / mx * 100):.0f}%"></i></span><span class="tm-v">{v}</span></div>' for c, v in top) + "</div>"


def piu_riprese(eventi, L):
    lista = sorted((n for n in eventi if n["n_fonti"] > 1 and n["punteggio"] > 0 and n["categorie"] != ["Altro"]), key=lambda n: (n["n_fonti"], rilevanza(n)), reverse=True)[:5]
    if not lista:
        return ""
    return '<ol class="trend">' + "".join(
        f'<li><span class="pos">{i}</span><div><div class="lt">{titolo_link(n, L)}</div>{meta(n, L)}</div></li>'
        for i, n in enumerate(lista, 1)) + "</ol>"


def riga(n, L):
    dt = iso(n["ultimo"])
    return (f'<li>{miniatura(n, "thumb sm")}<div><div class="lt">{titolo_link(n, L)}</div>'
            f'<div class="m"><span>{e(n["fonte"])}</span><time datetime="{dt.isoformat()}" data-rel>{orario(dt)}</time></div></div></li>')


# ---------------------------------------------------------------- Telegram
ICONA_TG = ('<svg class="tg-i" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M21.9 4.6 18.7 19.7c-.2 1.1-.9 1.3-1.8.8l-4.9-3.6-2.4 2.3c-.3.3-.5.5-1 .5l.4-5 9-8.2c.4-.4-.1-.6-.6-.2L6.3 13.3l-4.8-1.5c-1-.3-1.1-1 .2-1.5L20.5 3c.9-.3 1.7.2 1.4 1.6z"/></svg>')


def tg_link(classe, testo):
    if not C.TELEGRAM:
        return ""
    return f'<a class="{classe}" href="https://t.me/{e(C.TELEGRAM)}" target="_blank" rel="noopener">{ICONA_TG}<span>{testo}</span></a>'


def box_telegram(L):
    if not C.TELEGRAM:
        return ""
    t = TX.T[L]
    return (f'<section class="tgbox"><div class="tgbox-i">{ICONA_TG}</div><div class="tgbox-c"><strong>{t["tg_t"]}</strong>'
            f'<p>{t["tg_txt"]}</p></div>{tg_link("btn tg-btn", t["tg_cta"])}</section>') + box_newsletter(L)


def box_newsletter(L):
    """Iscrizione alla newsletter settimanale (Buttondown, gratuito). Nascosto finché config_sito.NEWSLETTER è vuoto."""
    if not getattr(C, "NEWSLETTER", ""):
        return ""
    it = L == "it"
    return (f'<form class="tgbox nl" action="https://buttondown.com/api/emails/embed-subscribe/{e(C.NEWSLETTER)}" method="post" target="_blank">'
            f'<div class="tgbox-c"><strong>{"La settimana dei mercati, ogni domenica" if it else "The week in markets, every Sunday"}</strong>'
            f'<p>{"I 5 fatti che contano, gratis nella tua email. Ti cancelli quando vuoi." if it else "The 5 things that mattered, free in your inbox. Unsubscribe any time."}</p></div>'
            f'<div class="nl-f"><input type="email" name="email" required placeholder="{"la tua email" if it else "your email"}" aria-label="Email">'
            f'<button class="btn" type="submit">{"Iscriviti" if it else "Subscribe"}</button></div></form>')


# ---------------------------------------------------------------- condivisione
def condividi(L, cur, testo):
    """Pulsanti per condividere la pagina: WhatsApp, Telegram, X, Facebook e copia link."""
    t = TX.T[L]
    url = C.URL_SITO.rstrip("/") + "/" + cur
    q = urllib.parse.quote
    voci = [("wa", "WhatsApp", f"https://wa.me/?text={q(testo + ' ' + url)}"),
            ("tgs", "Telegram", f"https://t.me/share/url?url={q(url)}&text={q(testo)}"),
            ("x", "X", f"https://x.com/intent/post?text={q(testo)}&url={q(url)}"),
            ("fb", "Facebook", f"https://www.facebook.com/sharer/sharer.php?u={q(url)}")]
    bottoni = "".join(f'<a class="sh sh-{k}" href="{e(h)}" target="_blank" rel="noopener">{n}</a>' for k, n, h in voci)
    return (f'<div class="share"><span class="share-k">{t["cond"]}</span>{bottoni}'
            f'<button type="button" class="sh sh-cp" data-copia="{e(url)}" data-ok="{e(t["copiato"])}">{t["copia"]}</button></div>')


def link_social():
    return "".join(f'<br><a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a>' for n, u in C.SOCIAL.items())


def dati_sito(L):
    """Dati strutturati della home: chi pubblica il sito e quali profili social sono i nostri."""
    url = C.URL_SITO.rstrip("/") + "/"
    org = {"@type": "Organization", "@id": url + "#org", "name": C.NOME_SITO, "url": url, "logo": url + "logo.svg", "email": C.EMAIL_CONTATTO,
           "sameAs": ([f"https://t.me/{C.TELEGRAM}"] if C.TELEGRAM else []) + list(C.SOCIAL.values())}
    sito = {"@type": "WebSite", "@id": url + "#sito", "name": C.NOME_SITO, "url": url, "description": TX.T[L]["descrizione"], "inLanguage": list(C.LINGUE),
            "publisher": {"@id": url + "#org"}}
    return ('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [org, sito]}, ensure_ascii=False).replace("</", "<\\/")
            + "</script>")


def pagina(L, cur, titolo, corpo, descr=None, alt=None, attiva=""):
    t = TX.T[L]
    descr = descr or t["descrizione"]
    titolo_completo = f"{titolo} · {C.NOME_SITO}" if titolo else f"{C.NOME_SITO} · {t['sottotitolo']}"
    alt = alt or {L: cur}
    url = C.URL_SITO.rstrip("/") + "/"
    hreflang = "".join(f'<link rel="alternate" hreflang="{l}" href="{e(url + p)}">' for l, p in alt.items())
    if PRINCIPALE in alt:
        hreflang += f'<link rel="alternate" hreflang="x-default" href="{e(url + alt[PRINCIPALE])}">'
    ads = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={e(C.ADSENSE_CLIENT)}" '
           f'crossorigin="anonymous"></script>') if C.ADSENSE_CLIENT else ""
    voci = "".join(f'<a href="{rel(cur, percorso(L, k))}"{" class=on aria-current=page" if k == attiva else ""}>{t["nav"][k]}</a>'
                   for k in ("home", "calcolatori", "mercati", "oggi", "notizie", "briefing", "guide", "chi") if k in t["nav"])
    conta = (f'<script data-goatcounter="https://{e(C.GOATCOUNTER)}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
             if getattr(C, "GOATCOUNTER", "") else "")
    # anteprima dei link condivisi (immagine rigenerata a ogni aggiornamento, ?v= per evitare copie vecchie)
    og_img = f'{url}{"og.png" if L == "it" else "og-en.png"}?v={ADESSO.strftime("%Y%m%d%H%M")}'
    lingue = "".join(
        f'<a href="{rel(cur, alt.get(l, percorso(l, "home")))}" hreflang="{l}" lang="{l}"{" class=on" if l == L else ""} title="{TX.T[l]["lang_nome"]}">{l.upper()}</a>'
        for l in C.LINGUE)
    return f"""<!DOCTYPE html>
<html lang="{L}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titolo_completo)}</title>
<meta name="description" content="{e(descr)}">
<link rel="canonical" href="{e(url + cur)}">{hreflang}
<meta property="og:title" content="{e(titolo_completo)}">
<meta property="og:description" content="{e(descr)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{e(url + cur)}">
<meta property="og:site_name" content="{e(C.NOME_SITO)}">
<meta property="og:image" content="{e(og_img)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:locale" content="{"it_IT" if L == "it" else "en_GB"}">
<meta name="theme-color" content="#070b14">
<script>try{{var s=localStorage.getItem("pg-tema");if(s)document.documentElement.dataset.theme=s}}catch(x){{}}</script>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0' stop-color='%232c78f0'/%3E%3Cstop offset='1' stop-color='%230e2854'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='32' height='32' rx='8' fill='url(%23g)'/%3E%3Ccircle cx='16' cy='16' r='10.5' fill='none' stroke='%23fff' stroke-width='1.9'/%3E%3Cpath d='M11.4 16V22.5M14.3 14V20.6M17.7 11.4V19.3M20.6 8.4V16.6' stroke='%23fff' stroke-width='.7'/%3E%3Crect x='10.35' y='18' width='2.1' height='3.25' rx='.4' fill='%234ade80'/%3E%3Crect x='13.25' y='16' width='2.1' height='3.26' rx='.4' fill='%23f87171'/%3E%3Crect x='16.63' y='13.4' width='2.1' height='4.6' rx='.4' fill='%234ade80'/%3E%3Crect x='19.57' y='10.1' width='2.1' height='5.25' rx='.4' fill='%234ade80'/%3E%3C/svg%3E">
<link rel="alternate" type="application/rss+xml" title="{e(C.NOME_SITO)} · {t["nav"]["briefing"]}" href="{e(url + TX.CARTELLA[L] + "feed.xml")}">
<link rel="stylesheet" href="{rel(cur, "style.css")}">
<script src="{rel(cur, "piazza.js")}" defer></script>
{ads}
</head>
<body>
<div class="util"><div class="wrap util-in">
  <span class="clk" id="clk">{data_lunga(ADESSO, L)} · {orario(ADESSO)}</span>
  <div class="pills" aria-label="{t["sessioni"]}">{pillole_borse(L)}</div>
  <button type="button" class="tema" id="tema" aria-label="{"Tema chiaro o scuro" if L == "it" else "Light or dark theme"}" title="{"Tema chiaro / scuro" if L == "it" else "Light / dark theme"}"><span aria-hidden="true"></span></button>
  <div class="lang">{lingue}</div>
</div></div>
<header class="top">
  <div class="wrap top-in">
    <a class="logo" href="{rel(cur, percorso(L, "home"))}"><span class="logo-m" aria-hidden="true"></span><span>{e(C.NOME_SITO)}</span></a>
    <nav class="nav">{voci}</nav>
    {tg_link("tg-top", t["tg_btn"])}
  </div>
</header>
{corpo}
<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <div><a class="logo" href="{rel(cur, percorso(L, "home"))}"><span class="logo-m" aria-hidden="true"></span><span>{e(C.NOME_SITO)}</span></a><p>{e(t["descrizione"])}</p></div>
      <div><strong>{t["foot_sito"]}</strong><p><a href="{rel(cur, percorso(L, "mercati"))}">{t["nav"]["mercati"]}</a><br><a href="{rel(cur, percorso(L, "notizie"))}">{t["nav"]["notizie"]}</a><br><a href="{rel(cur, percorso(L, "oggi"))}">{t["oggi_t"]}</a><br><a href="{rel(cur, percorso(L, "briefing"))}">{t["nav"]["briefing"]}</a>{f'<br><a href="{rel(cur, percorso(L, "guide"))}">Guide</a><br><a href="{rel(cur, CL.PAGINA)}">Calcolatori gratuiti</a><br><a href="{rel(cur, PB.PERCHE)}">Perché la Borsa si muove oggi</a><br><a href="{rel(cur, PB.CALENDARIO)}">Calendario Borsa {PB.ANNO}</a>' if L == "it" else ""}<br><a href="{rel(cur, percorso(L, "widget"))}">{"Widget gratuito per il tuo sito" if L == "it" else "Free widget for your site"}</a><br><a href="{rel(cur, TX.CARTELLA[L] + "feed.xml")}">RSS</a></p></div>
      <div><strong>{t["legali_l"]}</strong><p><a href="{rel(cur, percorso(L, "chi"))}">{t["chi_l"]}</a><br><a href="{rel(cur, percorso(L, "legali"))}">{t["legali_l"]}</a><br><a href="{rel(cur, percorso(L, "privacy"))}">{t["privacy_l"]}</a></p><strong>{"Seguici" if L == "it" else "Follow us"}</strong><p>{tg_link("", "Telegram")}{link_social()}</p></div>
      <div><strong>{t["foot_fonti"]}</strong><p>{t["fonti_txt"]} · Crypto: <a href="https://www.coingecko.com" target="_blank" rel="noopener">CoinGecko</a> · Fear &amp; Greed: <a href="https://alternative.me/crypto/fear-and-greed-index/" target="_blank" rel="noopener">alternative.me</a> · Charts: <a href="https://www.tradingview.com" target="_blank" rel="noopener">TradingView</a> · <a href="https://www.gdeltproject.org" target="_blank" rel="noopener">GDELT</a> · Translation: <a href="https://www.argosopentech.com" target="_blank" rel="noopener">Argos Translate</a></p></div>
    </div>
    <p class="disc">{t["disc"]}</p>
  </div>
</footer>
{conta}
</body>
</html>
"""


# ================================================================ blocchi
def box_crypto(monete, fg, L, cur, completo=False):
    t = TX.T[L]
    if not monete:
        return ""
    righe = ""
    for c in monete[:20 if completo else 6]:
        v24, cls = var_pct(c.get("price_change_percentage_24h_in_currency"), L)
        logo = f'<img src="{e(c["image"])}" alt="" width="20" height="20" loading="lazy" referrerpolicy="no-referrer">' if (c.get("image") or "").startswith("https://") else ""
        serie = (c.get("sparkline_in_7d") or {}).get("price") or []
        v7 = c.get("price_change_percentage_7d_in_currency")
        if completo:
            t7, c7 = var_pct(v7, L)
            righe += (f'<tr><td class="mu">{c.get("market_cap_rank") or ""}</td><td><span class="coin">{logo}<strong>{e(c["name"])}</strong> <span class="mu">{e(c["symbol"].upper())}</span></span></td>'
                      f'<td class="r">{prezzo(c["current_price"], L)}</td><td class="r {cls}">{v24}</td><td class="r hide-s {c7}">{t7}</td>'
                      f'<td class="r hide-s">{capitalizzazione(c.get("market_cap"), L)}</td><td class="hide-s">{spark(serie, (v7 or 0) >= 0)}</td></tr>')
        else:
            righe += (f'<tr><td><span class="coin">{logo}<strong>{e(c["symbol"].upper())}</strong></span></td>'
                      f'<td>{spark(serie, (v7 or 0) >= 0)}</td><td class="r">{prezzo(c["current_price"], L)}</td><td class="r {cls}">{v24}</td></tr>')
    if completo:
        k = t["col"]
        return (f'<section class="card"><h2 class="h">{t["tab_crypto"]}</h2><div class="tab"><table class="cr full"><thead><tr><th>#</th><th>{k["nome"]}</th>'
                f'<th class="r">{k["prezzo"]}</th><th class="r">{k["h24"]}</th><th class="r hide-s">{k["d7"]}</th><th class="r hide-s">{k["cap"]}</th><th class="hide-s">{k["graf"]}</th></tr></thead>'
                f'<tbody>{righe}</tbody></table></div><p class="note">{t["crypto_note"]}</p></section>')
    g = ""
    if fg:
        ult = fg[-1]
        etichetta = t["fg"].get(ult["value_classification"], ult["value_classification"])
        a, b = t["fg_ass"]
        g = (f'<div class="fgbox"><div class="fg-h">{t["fg_t"]}</div>{gauge(int(ult["value"]), etichetta)}'
             f'<div class="fg-l"><span>{a}</span><strong>{e(etichetta)}</strong><span>{b}</span></div></div>')
    return (f'<section class="card"><h2 class="h">{t["crypto_t"]}</h2>{g}<table class="cr">{righe}</table>'
            f'<a href="{rel(cur, percorso(L, "mercati"))}" class="more">{t["vai_mercati"]}</a><p class="note">{t["crypto_note"]}</p></section>')


def rilevanza(n):
    ore = (ADESSO - iso(n["ultimo"])).total_seconds() / 3600
    fuori_tema = 3 if n["categorie"] == ["Altro"] else 0  # il sito parla di mercati e mondo, non di spettacolo/sport
    return n["punteggio"] + 1.5 * min(n["n_fonti"] - 1, 5) - ore / 3 - fuori_tema


# ================================================================ pagine
def con_immagine(n):
    return C.MOSTRA_IMMAGINI and (n.get("immagine") or "").startswith("https://")


def numero_fonti(eventi):
    return len({n["fonte"] for n in eventi} | {a["fonte"] for n in eventi for a in n.get("altre", [])})


def intestazione(titolo, sotto, destra=""):
    return f'<div class="phead"><div><h1>{titolo}</h1><p class="sub">{sotto}</p></div>{destra}</div>'


def guide_del_giorno(quante=3):
    """Tre guide in home, diverse ogni giorno."""
    n = ADESSO.toordinal() * quante
    return [GD.GUIDE[(n + i) % len(GD.GUIDE)]["nome"] for i in range(quante)]


def home(L, eventi, monete, fg, brief):
    t = TX.T[L]
    cur = percorso(L, "home")
    agg = t["aggiornato"].format(data=data_lunga(ADESSO, L), ora=orario(ADESSO))
    top = sorted(eventi, key=rilevanza, reverse=True)[:C.NOTIZIE_IN_EVIDENZA]
    usati = {n["link"] for n in top}
    flusso = [n for n in sorted(eventi, key=lambda n: n["ultimo"], reverse=True) if n["link"] not in usati][:14]
    usati |= {n["link"] for n in flusso}

    tiles, fuoco = polso(L, monete)
    grafico = fuoco or grafico_apertura(L)
    blocco_top = ""
    if top:
        blocco_top = (f'<section class="top-grid">{riquadro(t["grafico"], grafico, (rel(cur, percorso(L, "mercati")), t["vedi_tutto"]), cls="chart")}'
                      f'<div class="sec-list">{"".join(secondaria(n, L) for n in top[:5])}</div></section>')
        if len(top) > 5:
            blocco_top += f'<section><h2 class="lbl">{t["altre_top"]}</h2><div class="crd-row">{"".join(carta(n, L) for n in top[5:8])}</div></section>'
    primo = brief[0] if brief else None
    in30 = ""
    if primo and primo["sintesi"]:
        in30 = (f'<section class="b30"><div class="b30-k"><span class="dot"></span>{t["in30"]}<small>{t["brief_del"].format(q=e(primo["quando"]))}</small></div>'
                f'<div class="b30-c">{markdown(primo["sintesi"])}</div>'
                f'<a class="btn" href="{rel(cur, TX.CARTELLA[L] + "briefing/" + primo["slug"] + ".html")}">{t["leggi_brief"]}</a></section>')

    sezioni = []
    for nomi, cats in TX.SEZIONI:
        titolo, sotto = nomi[L]
        lista = sorted((n for n in eventi if n["link"] not in usati and any(c in cats for c in n["categorie"])), key=rilevanza, reverse=True)
        lista = lista[:C.NOTIZIE_PER_SEZIONE]
        usati |= {n["link"] for n in lista}
        sezioni.append(riquadro(e(titolo), f'<ul class="lst">{"".join(riga(n, L) for n in lista) or "<li class=mu>" + t["nessuna"] + "</li>"}</ul>', sub=e(sotto), cls="sez"))
    ultimi = "".join(f'<li><a href="{rel(cur, TX.CARTELLA[L] + "briefing/" + b["slug"] + ".html")}">{t["brief_del"].format(q=e(b["quando"]))}</a></li>'
                     for b in brief[:C.BRIEFING_IN_HOME])
    destra = f'<p class="agg"><span class="dot"></span>{agg}<span class="agg-n">{t["fonti_n"].format(n=len(eventi), f=numero_fonti(eventi))}</span></p>'
    vai_mercati = (rel(cur, percorso(L, "mercati")), t["vedi_tutto"])
    corpo = f"""
{nastro(L, monete) or ticker(L)}
<main class="wrap">
  {intestazione(t["hero"], e(t["sottotitolo"]) + ".", destra)}
  {CL.box_home(sys.modules[__name__], cur) if L == "it" else ""}
  {tiles}
  <div class="layout">
    <div class="col">
      {blocco_top}
      {in30}
      {box_telegram(L)}
      {box_guide(cur, guide_del_giorno()) if L == "it" else ""}
      {annuncio("centro", L)}
      {riquadro(t["flusso"], '<div class="ff">' + "".join(riga_ff(n, L) for n in flusso) + '</div>', (rel(cur, percorso(L, "notizie")), t["vedi_tutto"]), t["flusso_sub"])}
      {riquadro(t["mercati_t"], panoramica(L, 430), vai_mercati, t["mercati_sub"])}
      <div class="sez-grid">{"".join(sezioni)}</div>
    </div>
    <aside class="side">
      {riquadro(t["sessioni"], sessioni(L), vai_mercati, t["sessioni_sub"])}
      {box_crypto(monete, fg, L, cur)}
      {riquadro(t["riprese"], piu_riprese(eventi, L), sub=t["riprese_sub"])}
      {annuncio("laterale", L)}
      {riquadro(t["temi"], temi(eventi, L), sub=t["temi_sub"])}
      {riquadro(t["ultimi_brief"], '<ul class="lst brief">' + (ultimi or "<li class=mu>" + t["nessun_brief"] + "</li>") + "</ul>", (rel(cur, percorso(L, "briefing")), t["vedi_tutto"]))}
    </aside>
  </div>
  {annuncio("basso", L)}
</main>{dati_sito(L)}"""
    return pagina(L, cur, "", corpo, alt={l: percorso(l, "home") for l in C.LINGUE}, attiva="home")


def pagina_mercati(L, monete, fg):
    t = TX.T[L]
    cur = percorso(L, "mercati")
    heat = tv("stock-heatmap", {"exchanges": [], "dataSource": "SPX500", "grouping": "sector", "blockSize": "market_cap_basic",
                                "blockColor": "change", "hasTopBar": False, "isDataSetEnabled": False, "isZoomEnabled": True,
                                "hasSymbolTooltip": True, "isMonoSize": False}, 560, L)
    cal = tv("events", {"isTransparent": True, "importanceFilter": "0,1", "countryFilter": "us,eu,it,de,gb,cn,jp"}, 470, L)
    cross = tv("forex-cross-rates", {"currencies": ["EUR", "USD", "JPY", "GBP", "CHF", "AUD", "CAD", "CNY"], "isTransparent": True}, 400, L)
    fg_card = ""
    if fg:
        ult = fg[-1]
        etichetta = t["fg"].get(ult["value_classification"], ult["value_classification"])
        a, b = t["fg_ass"]
        fg_card = riquadro(t["fg_t"], f'<div class="fg-2"><div class="fgbox">{gauge(int(ult["value"]), etichetta)}'
                                      f'<div class="fg-l"><span>{a}</span><strong>{e(etichetta)}</strong><span>{b}</span></div></div>'
                                      f'<div><p class="sub">{t["fg_30"]}</p>{linea_fg(fg, L)}</div></div>')
    hm = mappa(L, monete)
    hm_box = riquadro("Mappa dei mercati" if L == "it" else "Market map", hm,
                      sub="Verde sale, rosso scende: più è intenso, più si è mosso oggi. Passa sopra per i dettagli." if L == "it"
                      else "Green is up, red is down: the deeper the colour, the bigger today's move. Hover for details.") if hm else ""
    corpo = f"""{nastro(L, monete) or ticker(L)}
<main class="wrap">
  {intestazione(t["pag_mercati"], t["pag_mercati_sub"])}
  <nav class="qlinks">{"".join(f'<a href="{rel(cur, url_oggi(L, s))}">{e(s[L]["h1"].split(":")[0])}</a>' for s in TX.OGGI)}</nav>
  {hm_box}
  {annuncio("alto", L)}
  {riquadro(t["heatmap"], heat, sub=t["heatmap_sub"])}
  <div class="grid2">
    {riquadro(t["overview"], panoramica(L, 470))}
    {riquadro(t["calendario"], cal, sub=t["calendario_sub"])}
  </div>
  <div class="grid2">
    {riquadro(t["sessioni"], sessioni(L), sub=t["sessioni_sub"])}
    {riquadro(t["cross"], cross, sub=t["cross_sub"])}
  </div>
  {annuncio("centro", L)}
  <div class="grid2">
    {riquadro(t["movers"], movers(monete, L), sub=t["movers_sub"])}
    {fg_card}
  </div>
  {box_crypto(monete, fg, L, cur, completo=True)}
  {annuncio("basso", L)}
</main>"""
    return pagina(L, cur, t["pag_mercati"], corpo, t["pag_mercati_sub"], alt={l: percorso(l, "mercati") for l in C.LINGUE}, attiva="mercati")


def pagina_notizie(L, eventi):
    t = TX.T[L]
    cur = percorso(L, "notizie")
    lista = sorted(eventi, key=lambda n: n["ultimo"], reverse=True)[:C.NOTIZIE_PAGINA_ULTIME]
    gruppi, giorno = [], None
    for i, n in enumerate(lista):
        g = data_lunga(iso(n["ultimo"]), L)
        if g != giorno:
            if giorno:
                gruppi.append("</div></section>")
            gruppi.append(f'<section class="ffg"><h2 class="ffg-h">{e(g)}</h2><div class="ff">')
            giorno = g
        gruppi.append(riga_ff(n, L))
        if i in (20, 50):
            gruppi.append(annuncio("centro", L))
    if giorno:
        gruppi.append("</div></section>")
    livelli = "".join(f'<button type="button" class="tg" data-imp="{k}" aria-pressed="true">{ico_imp(L, k)}{t["imp_s"][k]}</button>' for k in "hml")
    presenti = {c for n in lista for c in n["categorie"] if c != "Altro"}
    chips = f'<button type="button" class="chip" data-cat="" aria-pressed="true">{t["tutte_cat"]}</button>' + "".join(
        f'<button type="button" class="chip" data-cat="{slug_cat(c)}" aria-pressed="false">{TX.ICONE[c][0]} {e(TX.CATEGORIE[L][c])}</button>'
        for c in TX.CATEGORIE["it"] if c in presenti)
    filtri = (f'<div class="flt" id="flt" data-n="{e(t["risultati"])}"><div class="flt-r"><input type="search" placeholder="{e(t["cerca"])}" aria-label="{e(t["cerca"])}">'
              f'<span class="flt-k">{t["imp_t"]}</span>{livelli}</div><div class="flt-r chips">{chips}<span class="flt-n" aria-live="polite"></span></div></div>')
    corpo = f"""<main class="wrap">
  {intestazione(t["ultime"], t["ultime_sub"])}
  {annuncio("alto", L)}
  <div class="layout">
    <div class="col">
      {filtri}
      <div class="box feed">{"".join(gruppi)}<p class="vuoto" hidden>{t["nessun_ris"]}</p></div>
      {annuncio("basso", L)}
    </div>
    <aside class="side">
      {riquadro(t["sessioni"], sessioni(L), sub=t["sessioni_sub"])}
      {riquadro(t["riprese"], piu_riprese(eventi, L), sub=t["riprese_sub"])}
      {annuncio("laterale", L)}
      {riquadro(t["temi"], temi(eventi, L), sub=t["temi_sub"])}
    </aside>
  </div>
</main>"""
    return pagina(L, cur, t["ultime"], corpo, t["ultime_sub"], alt={l: percorso(l, "notizie") for l in C.LINGUE}, attiva="notizie")


def pagina_briefing(L, b, prec, succ, slug_altre):
    t = TX.T[L]
    cur = TX.CARTELLA[L] + f"briefing/{b['slug']}.html"
    nav = '<nav class="bnav">' + (f'<a href="{prec["slug"]}.html">{t["prec"]}</a>' if prec else "<span></span>") + \
          (f'<a href="{succ["slug"]}.html">{t["succ"]}</a>' if succ else "<span></span>") + "</nav>"
    titolo = t["brief_del"].format(q=b["quando"])
    corpo = f"""<main class="wrap narrow"><p class="crumb"><a href="{rel(cur, percorso(L, "home"))}">{t["home"]}</a> / <a href="index.html">{t["brief_t"]}</a></p>
<h1 class="pt">{e(titolo)}</h1><p class="ai">{t["ai_nota"]}</p>
{condividi(L, cur, f"{titolo} · {C.NOME_SITO}")}
{annuncio("alto", L)}<article class="doc">{markdown(b["corpo"])}</article>{condividi(L, cur, f"{titolo} · {C.NOME_SITO}")}{box_telegram(L)}{annuncio("basso", L)}{nav}</main>"""
    alt = {l: TX.CARTELLA[l] + f"briefing/{b['slug']}.html" for l in C.LINGUE if b["slug"] in slug_altre.get(l, ())}
    return pagina(L, cur, titolo, corpo, f"{titolo}: {t['sottotitolo']}.", alt=alt, attiva="briefing")


def indice_briefing(L, brief):
    t = TX.T[L]
    cur = percorso(L, "briefing")
    voci = "".join(f'<li><a href="{b["slug"]}.html">{t["brief_del"].format(q=e(b["quando"]))}</a></li>' for b in brief)
    corpo = f"""<main class="wrap narrow"><h1 class="pt">{t["brief_t"]}</h1><p class="sub">{t["brief_sub"]}</p>
{annuncio("alto", L)}<ul class="lst big">{voci or "<li class=mu>" + t["nessun_brief"] + "</li>"}</ul></main>"""
    return pagina(L, cur, t["brief_t"], corpo, t["brief_sub"], alt={l: percorso(l, "briefing") for l in C.LINGUE}, attiva="briefing")


def statica(L, chiave):
    if chiave == "404":
        titolo, testo = TX.T[L]["non_trovata"], TX.T[L]["non_trovata_txt"]
    else:
        titolo, testo = TX.STATICHE[chiave][L]
    cur = percorso(L, chiave)
    corpo = f'<main class="wrap narrow"><h1 class="pt">{e(titolo)}</h1><article class="doc">{markdown(testo)}</article></main>'
    return pagina(L, cur, titolo, corpo, alt={l: percorso(l, chiave) for l in C.LINGUE}, attiva=chiave)


# ================================================================ pagine "… oggi" (ricerche Google)
def leggi_quotazioni(monete):
    """Valori per pagine "oggi" e card: {fonte: (valore, variazione %, riferimento)}."""
    q = {}
    try:
        MERC[:] = raccolta.leggi_mercati()
        for m in MERC:
            if m.get("valore") is not None:
                q["yahoo:" + m["simbolo"]] = (m["valore"], m["variazione"], "chiusura")
    except Exception as ex:
        print("  quotazioni di borsa non disponibili:", ex)
    for c in monete:
        q["crypto:" + c["id"]] = (c.get("current_price"), c.get("price_change_percentage_24h"), "24h")
    q.update(TS.leggi())
    return q


def valore_fmt(v, unita, L):
    if v is None:
        return "–"
    if unita == "cambio":
        return numero(v, 4, L)
    if unita == "punti":
        return numero(v, 0 if v >= 1000 else 2, L)
    return prezzo(v, L) if v >= 1000 else "$" + numero(v, 2, L)


def var_testo(v, L):
    """+1,11% / −0,84% con il segno vero (per testi e immagini)."""
    if v is None:
        return "–"
    return ("+" if v >= 0 else "−") + numero(abs(v), 2, L) + "%"


def url_oggi(L, spec):
    return TX.CARTELLA[L] + spec[L]["file"]


def frase_oggi(L, spec, val, var, rif):
    t, s = TX.T[L], spec[L]
    v = valore_fmt(val, spec["unita"], L)
    unita = {"punti": " punti" if L == "it" else " points", "usd": "", "cambio": ""}[spec["unita"]]
    if spec["k"] in PUREZZE:
        unita = " all'oncia" if L == "it" else " per ounce"
    dove = t["rif_24h"] if rif == "24h" else t["rif_chiusura"]
    if var is None or abs(var) < 0.005:
        mov = t["stabile"]
    else:
        mov = f'{t["rialzo"] if var > 0 else t["calo"]} ({var_testo(var, L)})'
    sogg = TX.OGGI_SOGGETTO.get(L, {}).get(spec["k"], s["nome"])
    if L == "it":
        return f"{sogg} vale oggi <strong>{v}{unita}</strong>, {mov} {dove}."
    return f"{sogg} is at <strong>{v}{unita}</strong> today, {mov} {dove}."


def altre_oggi(L, cur, quot, salta=None):
    t = TX.T[L]
    righe = ""
    for s in TX.OGGI:
        if s["k"] == salta:
            continue
        val, var, _ = quot.get(s["fonte"], (None, None, None))
        testo, cls = var_pct(var, L)
        righe += (f'<tr><td><a href="{rel(cur, url_oggi(L, s))}"><strong>{e(s[L]["nome"])}</strong></a></td>'
                  f'<td class="r">{valore_fmt(val, s["unita"], L)}</td><td class="r {cls}">{testo}</td>'
                  f'<td class="r"><a class="more" href="{rel(cur, url_oggi(L, s))}">{t["oggi_vedi"]}</a></td></tr>')
    return f'<table class="cr qt"><tbody>{righe}</tbody></table>'


def faq_jsonld(faq):
    return ('<script type="application/ld+json">' + json.dumps(
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": d, "acceptedAnswer": {"@type": "Answer", "text": r}} for d, r in faq]},
        ensure_ascii=False).replace("</", "<\\/") + "</script>")


def box_bitcoin(btc):
    """Quanto valgono in euro le frazioni di Bitcoin, e quanto Bitcoin si ha con una cifra in euro."""
    righe = "".join(f'<tr><td><strong>{q} BTC</strong></td><td class="r">{euro(btc * v, "it")}</td></tr>'
                    for q, v in (("1", 1), ("0,1", .1), ("0,01", .01), ("0,001", .001)))
    contrario = "".join(f'<tr><td><strong>{n} €</strong></td><td class="r">{numero(n / btc, 6, "it")} BTC</td></tr>' for n in (50, 100, 500))
    return ('<section class="card"><h2 class="h">Bitcoin in euro: quanto vale una frazione</h2><div class="tab"><table class="cr full"><thead><tr><th>Quantità</th><th class="r">Valore</th></tr></thead>'
            f'<tbody>{righe}{contrario}</tbody></table></div><p class="note">Prezzo in dollari convertito al cambio euro/dollaro. '
            'Le piattaforme possono mostrare un valore un po\' diverso e aggiungono commissioni.</p></section>')


ONCIA = 31.1034768     # grammi in un'oncia troy
# purezza: (nome it, nome en, quota di metallo puro)
PUREZZE = {"oro": [("24 carati (oro puro)", "24 karat (pure gold)", 1), ("22 carati", "22 karat", 22 / 24), ("18 carati (750)", "18 karat (750)", 18 / 24),
                   ("14 carati (585)", "14 karat (585)", 14 / 24), ("9 carati (375)", "9 karat (375)", 9 / 24)],
           "argento": [("Argento puro (999)", "Pure silver (999)", .999), ("Argento 925", "Sterling silver 925", .925), ("Argento 800", "Silver 800", .8)]}


def al_grammo(spec, quot):
    """Euro per grammo di metallo puro, o None se manca il prezzo o il cambio."""
    val, cambio = (quot.get(spec["fonte"]) or (None,))[0], (quot.get("yahoo:EURUSD=X") or (None,))[0]
    return val / ONCIA / cambio if spec["k"] in PUREZZE and val and cambio else None


def euro(v, L):
    return numero(v, 2, L) + " €" if L == "it" else "€" + numero(v, 2, L)


def box_grammo(L, spec, g):
    """Tabella del valore al grammo in euro per purezza (oro e argento)."""
    it, oro = L == "it", spec["k"] == "oro"
    pesi = [(1, "1 g"), (10, "10 g"), (100, "100 g")] if oro else [(1, "1 g"), (100, "100 g"), (1000, "1 kg")]
    nome = ("dell'oro" if oro else "dell'argento") if it else ("Gold" if oro else "Silver")
    righe = "".join(f'<tr><td><strong>{n[0 if it else 1]}</strong></td>' + "".join(f'<td class="r">{euro(g * n[2] * p, L)}</td>' for p, _ in pesi) + "</tr>"
                    for n in PUREZZE[spec["k"]])
    nota = ("Valore teorico del metallo, dalla quotazione internazionale e dal cambio euro/dollaro. "
            + ("Un compro oro paga meno per l'oro usato e una gioielleria chiede di più: contano margine e lavorazione." if oro
               else "Chi compra argento usato paga meno, un negozio chiede di più: contano margine, lavorazione e IVA.")) if it else \
           "Theoretical metal value from the international price and the EUR/USD rate. Dealers pay less for scrap, and shops charge more for workmanship and margin."
    return (f'<section class="card"><h2 class="h">{f"Prezzo {nome} al grammo in euro" if it else f"{nome} price per gram in euros"}</h2>'
            f'<div class="tab"><table class="cr full"><thead><tr><th>{"Purezza" if it else "Purity"}</th>{"".join(f"<th class=r>{p}</th>" for _, p in pesi)}</tr></thead>'
            f'<tbody>{righe}</tbody></table></div><p class="note">{nota}</p></section>')


def pagina_oggi(L, spec, quot, eventi):
    t, s = TX.T[L], spec[L]
    cur = url_oggi(L, spec)
    val, var, rif = quot.get(spec["fonte"], (None, None, None))
    agg = t["oggi_agg"].format(data=data_lunga(ADESSO, L), ora=orario(ADESSO))
    testo_var, cls = var_pct(var, L)
    extra = ""
    for fonte, nome in spec.get("extra", []):
        ev, evar, _ = quot.get(fonte, (None, None, None))
        if ev is not None:
            tv_, c_ = var_pct(evar, L)
            extra += f'<div class="og-x"><span>{e(nome)}</span><strong>{valore_fmt(ev, spec["unita"], L)}</strong><span class="{c_}">{tv_}</span></div>'
    if val is not None:
        cifra = (f'<div class="og-v">{valore_fmt(val, spec["unita"], L)}<small>{"" if spec["unita"] != "punti" else (" punti" if L == "it" else " pts")}</small></div>'
                 f'<div class="og-c {cls}">{testo_var}</div>')
        frase = f'<p>{frase_oggi(L, spec, val, var, rif)}</p>'
    else:
        cifra, frase = "", f'<p>{t["oggi_nodati"]}</p>'
    g_eur, grammo, breve = al_grammo(spec, quot), "", ""
    if g_eur:
        it, oro = L == "it", spec["k"] == "oro"
        if it:     # in Italia si cerca il prezzo al grammo: va in primo piano, l'oncia in dollari resta accanto
            cifra = f'<div class="og-v">{euro(g_eur, L)}<small> al grammo</small></div>'
            extra += f'<div class="og-x"><span>All’oncia</span><strong>{valore_fmt(val, spec["unita"], L)}</strong><span class="{cls}">{testo_var}</span></div>'
            frase = f'<p>L’{"oro" if oro else "argento"} puro vale oggi <strong>{euro(g_eur, L)} al grammo</strong>. {frase_oggi(L, spec, val, var, rif)}</p>'
        else:
            extra += f'<div class="og-x"><span>Per gram, pure metal</span><strong>{euro(g_eur, L)}</strong></div>'
        q = PUREZZE[spec["k"]][2 if oro else 1]
        breve = (f'{"Oro" if oro else "Argento"} al grammo: {euro(g_eur, L)} puro, {euro(g_eur * q[2], L)} {"a 18 carati" if oro else "il 925"}. ' if it else
                 f'Per gram: {euro(g_eur, L)} pure, {euro(g_eur * q[2], L)} {"18 karat" if oro else "sterling 925"}. ')
        grammo = box_grammo(L, spec, g_eur) + (calcolatore("grammo" if oro else "argento", quot) if it else "")
    # parole intere: "eth" non deve trovare "together", "oro" non deve trovare "coronavirus"
    cerca = re.compile(r"(?<![\w])(" + "|".join(re.escape(p) for p in spec["parole"]) + r")(?![\w])", re.I)
    collegate = [n for n in sorted(eventi, key=lambda n: n["ultimo"], reverse=True)
                 if cerca.search(n["titolo"] + " " + n["t"][L])][:8]
    grafico = tv("symbol-overview", {"symbols": [[s["nome"], f'{spec["tv"]}|1D']], "chartOnly": False, "isTransparent": True,
                                     "autosize": True, "showVolume": False, "chartType": "area", "lineWidth": 2,
                                     "lineColor": "rgba(26,95,208,1)", "topColor": "rgba(26,95,208,0.28)", "bottomColor": "rgba(26,95,208,0.02)",
                                     "dateRanges": ["1d|1", "1m|30", "3m|60", "12m|1D", "60m|1W", "all|1M"]}, 420, L)
    faq = "".join(f"<h3>{e(d)}</h3><p>{e(r)}</p>" for d, r in s["faq"])
    notizie = (riquadro(t["oggi_notizie"].format(n=e(s["nome"])), '<div class="ff">' + "".join(riga_ff(n, L) for n in collegate) + '</div>',
                        (rel(cur, percorso(L, "notizie")), t["vedi_tutto"])) if collegate else "")
    guida = ""
    if L == "it":   # la guida sullo stesso tema (se c'è) più quelle collegate
        g = GD.PER_OGGI.get(spec["k"])
        nomi = [g["nome"]] + g["collegate"][:2] if g else {"dax": ["ftse-mib", "etf", "tassi-bce"], "dow": ["wall-street", "etf", "dividendo"],
                "nasdaq": ["wall-street", "etf", "euro-dollaro"], "argento": ["oro", "inflazione", "euro-dollaro"],
                "gas": ["petrolio", "inflazione", "euro-dollaro"]}.get(spec["k"], ["bitcoin", "etf", "interesse-composto"])
        guida = box_guide(cur, nomi, "Per capire meglio")
    cambio = (quot.get("yahoo:EURUSD=X") or (None,))[0]
    if L == "it" and spec["k"] == "bitcoin" and val and cambio:
        btc = val / cambio
        cifra = f'<div class="og-v">{numero(btc, 0, L)} €</div><div class="og-c {cls}">{testo_var}</div>'
        extra += f'<div class="og-x"><span>In dollari</span><strong>{valore_fmt(val, spec["unita"], L)}</strong></div>'
        frase = f'<p>Un Bitcoin vale oggi circa <strong>{numero(btc, 0, L)} €</strong>. {frase_oggi(L, spec, val, var, rif)}</p>'
        breve = f"Un Bitcoin vale oggi circa {numero(btc, 0, L)} €. "
        grammo = box_bitcoin(btc)
    perche = f'<a class="perche" href="{rel(cur, PB.PERCHE)}">Perché la Borsa sale o scende oggi →</a>' if L == "it" and spec["unita"] == "punti" else ""
    corpo = f"""<main class="wrap">
  <p class="crumb"><a href="{rel(cur, percorso(L, "home"))}">{t["home"]}</a> / <a href="{rel(cur, percorso(L, "oggi"))}">{t["oggi_t"]}</a></p>
  {intestazione(e(s["h1"]), agg)}
  <div class="layout">
    <div class="col">
      <section class="card oggi-hero">{cifra}{extra}{frase}</section>{perche}
      {condividi(L, cur, f'{s["h1"]} · {C.NOME_SITO}')}
      {grammo}
      {annuncio("alto", L)}
      {riquadro(t["oggi_grafico"].format(n=e(s["nome"])), grafico)}
      {notizie}
      {box_telegram(L)}
      {riquadro(t["oggi_faq"], f'<div class="doc">{faq}</div>')}
      {guida}
      {annuncio("basso", L)}
    </div>
    <aside class="side">
      {riquadro(t["oggi_altre"], altre_oggi(L, cur, quot, spec["k"]), (rel(cur, percorso(L, "oggi")), t["vedi_tutto"]))}
      {annuncio("laterale", L)}
    </aside>
  </div>
</main>{faq_jsonld(s["faq"])}"""
    descr = s["descr"]
    if val is not None:
        descr = breve + re.sub(r"<[^>]+>", "", frase_oggi(L, spec, val, var, rif)) + ("" if breve else " " + descr)
    alt = {l: url_oggi(l, spec) for l in C.LINGUE}
    return pagina(L, cur, s["h1"], corpo, descr, alt=alt, attiva="oggi")


def pagina_quotazioni(L, quot):
    t = TX.T[L]
    cur = percorso(L, "oggi")
    corpo = f"""<main class="wrap narrow">
  {intestazione(t["oggi_t"], e(t["oggi_sub"]) + " " + t["oggi_agg"].format(data=data_lunga(ADESSO, L), ora=orario(ADESSO)))}
  {condividi(L, cur, f'{t["oggi_t"]} · {C.NOME_SITO}')}
  {annuncio("alto", L)}
  <section class="card">{altre_oggi(L, cur, quot)}</section>
  {f'<p><a class="btn" href="{rel(cur, PB.PERCHE)}">Perché la Borsa si muove oggi</a> <a class="btn" href="{rel(cur, PB.CALENDARIO)}">Calendario Borsa {PB.ANNO}</a></p>' if L == "it" else ""}
  {box_telegram(L)}
  {annuncio("basso", L)}
</main>"""
    return pagina(L, cur, t["oggi_t"], corpo, t["oggi_sub"], alt={l: percorso(l, "oggi") for l in C.LINGUE}, attiva="oggi")


def immagini_social(quot, fg, sintesi=""):
    """Card del giorno e anteprime dei link, con i valori principali."""
    scelta = [("FTSE MIB", "FTSE MIB", "yahoo:FTSEMIB.MI", "punti"), ("DAX", "DAX", "yahoo:^GDAXI", "punti"),
              ("S&P 500", "S&P 500", "yahoo:^GSPC", "punti"), ("Nasdaq", "Nasdaq", "yahoo:^IXIC", "punti"),
              ("EUR/USD", "EUR/USD", "yahoo:EURUSD=X", "cambio"), ("Oro", "Gold", "yahoo:GC=F", "usd"),
              ("Brent", "Brent", "yahoo:BZ=F", "usd"), ("Bitcoin", "Bitcoin", "crypto:bitcoin", "usd"),
              ("Ethereum", "Ethereum", "crypto:ethereum", "usd")]
    righe = {L: [] for L in ("it", "en")}
    for n_it, n_en, fonte, unita in scelta:
        if fonte not in quot or quot[fonte][0] is None:
            continue
        val, var, _ = quot[fonte]
        for L, nome in (("it", n_it), ("en", n_en)):
            righe[L].append({"nome": nome, "valore": valore_fmt(val, unita, L), "var": var, "var_txt": var_testo(var, L),
                             "serie": next((m.get("serie") for m in MERC if "yahoo:" + m["simbolo"] == fonte), None)})
    quando = {L: f"{data_lunga(ADESSO, L)} · {orario(ADESSO)}" for L in ("it", "en")}
    fgd = {}
    if fg:
        u = fg[-1]
        fgd = {L: (u["value"], TX.T[L]["fg"].get(u["value_classification"], u["value_classification"])) for L in ("it", "en")}
    sito = C.URL_SITO.split("://", 1)[-1].rstrip("/")
    fatti = []
    try:
        fatti = immagini.genera_tutte(OUT, righe, fgd, quando, sito, C.TELEGRAM)
    except Exception as ex:  # un'immagine non riuscita non deve fermare il sito
        print("  immagini social non generate:", ex)
    # video verticale per Reels / TikTok / Shorts, con la didascalia pronta da incollare
    try:
        notizie = video.notizie_da_sintesi(sintesi, 2, 110)
        # fine settimana e feste comuni a Milano e New York: nel reel contano solo le crypto
        chiuse = ADESSO.weekday() >= 5 or (ADESSO.month, ADESSO.day) in ((1, 1), (12, 25))
        if righe["it"] and video.crea(os.path.join(OUT, "reel.mp4"), righe["it"], fgd.get("it"), quando["it"],
                                      notizie, sito, C.TELEGRAM, chiuse):
            with open(os.path.join(OUT, "reel-didascalia.txt"), "w", encoding="utf-8") as f:
                f.write(video.didascalia(righe["it"], notizie, sito, C.TELEGRAM, chiuse))
            fatti += ["reel.mp4", "reel-didascalia.txt"]
    except Exception as ex:
        print("  video non generato:", ex)
    # spiegone del giorno (calendario in spiegoni.py), per l'invio delle 12:30 su TikTok
    try:
        import spiegoni
        nome = spiegoni.crea_del_giorno(OUT, ADESSO.date(), sito, C.TELEGRAM)
        if nome:
            fatti += [f"spiegone.mp4 ({nome})", "spiegone-didascalia.txt"]
        # anche quello di domani, così tiktok_buffer.py può programmarlo in anticipo
        domani = spiegoni.crea_del_giorno(OUT, ADESSO.date() + timedelta(days=1), sito, C.TELEGRAM,
                                          "spiegone-domani")
        if domani:
            fatti += [f"spiegone-domani.mp4 ({domani})"]
    except Exception as ex:
        print("  spiegone non generato:", ex)
    # logo per i profili social, scaricabile dal sito
    try:
        import logo
        logo.profilo(os.path.join(OUT, "logo-profilo.png"))
        logo.orizzontale(os.path.join(OUT, "logo-orizzontale.png"))
        logo.copertina(os.path.join(OUT, "copertina-reel.png"))
        fatti += ["logo-profilo.png", "logo-orizzontale.png", "copertina-reel.png"]
    except Exception as ex:
        print("  logo non generato:", ex)
    return fatti


# ================================================================ guide (solo in italiano, testi in guide.py)
def url_guida(g):
    return "guide/" + g["file"]


def calcolatore(tipo, quot, cur=""):
    """Piccoli calcolatori delle guide: i conti li fa piazza.js nel browser."""
    cambio = (quot.get("yahoo:EURUSD=X") or (None,))[0]
    oro = (quot.get("yahoo:GC=F") or (None,))[0]
    arg = (quot.get("yahoo:SI=F") or (None,))[0]
    campi = {
        "composto": ("Calcola l'interesse composto", [("c", "Capitale iniziale (€)", 1000, 100), ("m", "Versamento al mese (€)", 100, 10),
                                                       ("t", "Rendimento annuo (%)", 5, 0.1), ("a", "Anni", 20, 1)],
                     "Esempio teorico con rendimento costante, prima di tasse, costi e inflazione. Nessun rendimento reale è garantito."),
        "inflazione": ("Quanto valore perdono i tuoi soldi", [("c", "Somma ferma (€)", 10000, 100), ("t", "Inflazione annua (%)", 2, 0.1),
                                                            ("a", "Anni", 10, 1)],
                       "Calcolo con inflazione costante e soldi che non rendono nulla."),
        "cambio": ("Convertitore euro/dollaro", [("c", "Importo", 100, 1), ("x", "Cambio EUR/USD", round(cambio or 1.10, 4), 0.0001)],
                   "Cambio " + ("aggiornato ogni 30 minuti" if cambio else "di esempio") + ": puoi modificarlo. Banche e carte aggiungono un margine."),
        "grammo": ("Quanto vale l'oro al grammo", [("g", "Grammi", 10, 1), ("k", "Carati (24 = puro)", 18, 1),
                                                 ("o", "Oro ($ per oncia)", round(oro or 3000, 2), 1),
                                                 ("x", "Cambio EUR/USD", round(cambio or 1.10, 4), 0.0001)],
                   "Valore teorico del metallo" + (" con le ultime quotazioni" if oro and cambio else ", quotazioni di esempio")
                   + ". Un compro oro paga meno, perché trattiene un margine."),
        "argento": ("Quanto vale il tuo argento", [("g", "Grammi", 100, 1), ("k", "Titolo in millesimi (925, 800…)", 925, 1),
                                                   ("o", "Argento ($ per oncia)", round(arg or 40, 2), 0.1),
                                                   ("x", "Cambio EUR/USD", round(cambio or 1.10, 4), 0.0001)],
                    "Valore teorico del metallo" + (" con le ultime quotazioni" if arg and cambio else ", quotazioni di esempio")
                    + ". Chi compra argento usato paga meno, perché trattiene un margine."),
        "dividendo": ("Calcola il rendimento da dividendo", [("p", "Prezzo dell'azione (€)", 10, 0.01), ("d", "Dividendo annuo per azione (€)", 0.5, 0.01),
                                                            ("n", "Numero di azioni", 100, 1), ("i", "Tasse (%)", 26, 1)],
                      "Il dividendo passato non garantisce quello futuro."),
    }
    tt = lambda k: round(TS.tasso(quot, k)[0], 2)
    campi["mutuo"] = ("Calcola la rata del mutuo", [("c", "Importo del mutuo (€)", 150000, 1000), ("t", "Tasso annuo (%)", tt("mutui"), 0.1), ("a", "Anni", 25, 1)],
                      "Si parte dal tasso medio dei nuovi mutui in Italia: scrivi quello della tua offerta. Assicurazione, perizia, notaio e imposte non sono compresi.")
    campi["stipendio"] = ("Quanto mutuo puoi avere", [("s", "Reddito netto al mese (€)", 1500, 50), ("d", "Altre rate che già paghi (€)", 0, 10), ("t", "Tasso annuo (%)", tt("mutui"), 0.1), ("a", "Anni", 30, 1)],
                          "Stima con rate fino a un terzo del reddito e il tasso medio dei nuovi mutui in Italia, che puoi cambiare. Non è un'offerta: decide la banca.")
    campi["risparmi"] = ("Quanto rendono i tuoi soldi", [("c", "Somma (€)", 10000, 100), ("a", "Anni", 5, 1), ("k", "Tasso conto corrente (%)", tt("conti"), 0.1),
                                                         ("d", "Tasso deposito vincolato (%)", tt("vincolati"), 0.1), ("s", "Tasso titoli di Stato (%)", tt("btp10"), 0.1),
                                                         ("i", "Inflazione annua (%)", 2, 0.1)],
                         "Si parte dai tassi medi in Italia, ma puoi cambiarli. Conto teorico: tasso fermo, interessi reinvestiti, titoli tenuti fino alla scadenza. Non è un consiglio.")
    campi["prestito"] = ("Calcola la rata del prestito", [("c", "Importo del prestito (€)", 10000, 500), ("t", "TAN, tasso annuo (%)", tt("prestiti"), 0.1), ("a", "Durata (mesi)", 60, 6)],
                         "Si parte dal tasso medio dei nuovi prestiti in Italia: scrivi il TAN della tua offerta. Spese e assicurazione non sono comprese: per quelle guarda il TAEG.")
    campi["obiettivo"] = ("Quanto devi mettere da parte", [("f", "Cifra da raggiungere (€)", 10000, 500), ("c", "Hai già da parte (€)", 0, 100), ("a", "Anni", 5, 1),
                                                           ("t", "Rendimento netto annuo (%)", 0, 0.1)],
                          "Con 0% i soldi restano fermi. Se scrivi un rendimento, è un'ipotesi costante: quello vero può essere diverso e non è garantito.")
    if tipo not in campi:
        return ""
    titolo, voci, nota = campi[tipo]
    inp = "".join(f'<label><span>{e(n)}</span><input type="number" inputmode="decimal" name="{k}" value="{v}" min="0" step="any"></label>'
                  for k, n, v, _ in voci)
    return (f'<section class="card calc" data-calc="{tipo}"><h2 class="h">{e(titolo)}</h2><div class="calc-in">{inp}</div>'
            f'<div class="calc-out" aria-live="polite"></div>'
            f'<div class="share"><a class="sh sh-wa calc-wa" data-url="{e(C.URL_SITO.rstrip("/") + "/" + cur)}" target="_blank" rel="noopener" hidden>Manda il risultato su WhatsApp</a></div>'
            f'<p class="note">{e(nota)}</p></section>')


def scheda_guida(g, cur, livello="h3"):
    return (f'<article class="crd gd"><div class="crd-b"><{livello}><a href="{rel(cur, url_guida(g))}">{e(g["titolo"])}</a></{livello}>'
            f'<p>{e(g["descr"].split(":")[0] if len(g["descr"].split(":")[0]) > 60 else g["descr"].split(". ")[0])}.</p></div></article>'.replace("..</p>", ".</p>"))


def box_guide(cur, nomi, titolo="Capire i mercati"):
    schede = "".join(scheda_guida(GD.PER_NOME[n], cur) for n in nomi)
    return (f'<section><h2 class="lbl">{e(titolo)} <a class="more" href="{rel(cur, percorso("it", "guide"))}">Tutte le guide</a></h2>'
            f'<div class="crd-row">{schede}</div></section>')


def pagina_guida(g, quot, con_video):
    L, t = "it", TX.T["it"]
    cur = url_guida(g)
    base = C.URL_SITO.rstrip("/") + "/"
    spec = next((s for s in TX.OGGI if s["k"] == g.get("oggi")), None)
    adesso = ""
    if spec:
        val, var, rif = quot.get(spec["fonte"], (None, None, None))
        if val is not None:
            testo_var, cls = var_pct(var, L)
            adesso = (f'<section class="card oggi-hero"><div class="og-v">{valore_fmt(val, spec["unita"], L)}</div><div class="og-c {cls}">{testo_var}</div>'
                      f'<p>{frase_oggi(L, spec, val, var, rif)} <a href="{rel(cur, url_oggi(L, spec))}">Grafico e notizie aggiornati</a></p></section>')
    vid = vid_ld = ""
    if con_video:
        f = f"video/{g['nome']}"
        vid = (f'<figure class="gvid"><video controls playsinline preload="none" poster="{f}.jpg" width="1080" height="1920" src="{f}.mp4"></video>'
               f'<figcaption>La versione video, in pochi secondi</figcaption></figure>')
        vid_ld = {"@context": "https://schema.org", "@type": "VideoObject", "name": g["titolo"], "description": g["breve"],
                  "thumbnailUrl": base + "guide/" + f + ".jpg", "contentUrl": base + "guide/" + f + ".mp4", "uploadDate": GD.PUBBLICATE + "T09:00:00+01:00"}
    art = {"@context": "https://schema.org", "@type": "Article", "headline": g["titolo"], "description": g["descr"], "inLanguage": "it",
           "datePublished": g.get("data", GD.PUBBLICATE), "mainEntityOfPage": base + cur, "image": base + "og.png",
           "author": {"@type": "Organization", "name": C.NOME_SITO, "url": base}, "publisher": {"@type": "Organization", "name": C.NOME_SITO, "url": base}}
    ld = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/") + "</script>"
                 for x in (art, vid_ld) if x)
    faq = "".join(f"<h3>{e(d)}</h3><p>{e(r)}</p>" for d, r in g["faq"])
    corpo = f"""<main class="wrap narrow guida">
  <p class="crumb"><a href="{rel(cur, percorso(L, "home"))}">{t["home"]}</a> / <a href="index.html">Guide</a></p>
  <h1 class="pt">{e(g["titolo"])}</h1>
  <section class="card risp"><strong>In breve</strong><p>{e(g["breve"])}</p></section>
  {adesso}
  {calcolatore(g.get("calcolo"), quot, cur)}
  {TS.box(sys.modules[__name__], g["nome"], quot)}
  {annuncio("alto", L)}
  <article class="doc">{vid}{markdown(g["testo"]).replace("<h3>", "<h2>").replace("</h3>", "</h2>").replace("<h4>", "<h3>").replace("</h4>", "</h3>")}</article>
  {riquadro("Domande frequenti", f'<div class="doc">{faq}</div>')}
  {condividi(L, cur, g["titolo"])}
  {box_telegram(L)}
  {box_guide(cur, g["collegate"], "Continua da qui")}
  {annuncio("basso", L)}
  <p class="note">Guida scritta con l'aiuto dell'intelligenza artificiale. È informazione generale, non consulenza finanziaria. Hai trovato un errore? Scrivi a {e(C.EMAIL_CONTATTO)}.</p>
</main>{ld}{faq_jsonld(g["faq"])}"""
    return pagina(L, cur, g["titolo"], corpo, g["descr"], attiva="guide")


def indice_guide():
    L, cur = "it", percorso("it", "guide")
    sub = "Borsa, tassi, inflazione, oro, Bitcoin: risposte chiare in pochi minuti, senza paroloni e senza niente da vendere."
    corpo = f"""<main class="wrap">
  {intestazione("Guide: capire i mercati in parole semplici", sub)}
  <div class="crd-row gd-tutte">{"".join(scheda_guida(g, cur, "h2") for g in GD.GUIDE)}</div>
  {box_telegram(L)}
</main>"""
    return pagina(L, cur, "Guide: capire i mercati in parole semplici", corpo, sub, attiva="guide")


def video_guide(cartella):
    """Un video per guida (gli spiegoni), preso dalla cache o creato. Ritorna i nomi riusciti."""
    fatti = set()
    try:
        import spiegoni
        os.makedirs(cartella, exist_ok=True)
        sito = C.URL_SITO.split("://", 1)[-1].rstrip("/")
        for s, (mp4, jpg) in spiegoni.pronti([s for s in spiegoni.SPIEGONI if s["nome"] in GD.PER_NOME], sito):
            if mp4:
                shutil.copy(mp4, os.path.join(cartella, s["nome"] + ".mp4"))
                shutil.copy(jpg, os.path.join(cartella, s["nome"] + ".jpg"))
                fatti.add(s["nome"])
    except Exception as ex:   # senza video le guide escono lo stesso
        print("  video delle guide non generati:", ex)
    return fatti


# ================================================================ promozione: widget, RSS, WhatsApp, newsletter
def dati_widget(monete):
    """dati/mercati.json: i mercati principali per il widget da incorporare su altri siti."""
    tutti = {m["chiave"]: m for m in mercati_live(monete)}
    out = []
    for k in POLSO:
        m = tutti.get(k)
        if not m:
            continue
        s_ = m.get("serie", [])
        passo = max(1, len(s_) // 40)
        out.append({"n": {"it": nome_m(m, "it"), "en": nome_m(m, "en")}, "v": m["valore"], "d": dec_m(m),
                    "c": None if m.get("variazione") is None else round(m["variazione"], 2), "s": s_[::passo][-40:]})
    return json.dumps({"ora": f"{data_breve(ADESSO)} {orario(ADESSO)}", "mercati": out}, ensure_ascii=False, separators=(",", ":"))


def data_breve(d):
    return d.astimezone(ROMA).strftime("%d/%m")


def pagina_widget(L):
    it = L == "it"
    cur = percorso(L, "widget")
    url = C.URL_SITO.rstrip("/") + "/"
    codice = {tema: f'<script src="{url}widget.js" data-lingua="{L}" data-tema="{tema}" async></script>' for tema in ("scuro", "chiaro")}
    titolo = "Widget gratuito dei mercati per il tuo sito" if it else "Free market widget for your website"
    sub = ("Borse, oro, petrolio, euro/dollaro e Bitcoin aggiornati ogni 30 minuti, con mini grafici. Copia una riga di codice e incollala nel tuo blog o sito: è gratis, senza registrazione e senza pubblicità."
           if it else "Stocks, gold, oil, EUR/USD and Bitcoin updated every 30 minutes, with mini charts. Copy one line of code and paste it into your blog or website: free, no sign-up and no ads.")
    passi = (["Scegli il tema (scuro o chiaro) e copia il codice.", "Incollalo nel tuo sito dove vuoi che compaia il riquadro: in WordPress usa un blocco “HTML personalizzato”.",
              "Fatto: il widget si aggiorna da solo. Con <code>data-righe=\"4\"</code> mostri solo i primi 4 mercati; con <code>data-lingua=\"en\"</code> passa all'inglese."]
             if it else ["Pick a theme (dark or light) and copy the code.", "Paste it where you want the box to appear: in WordPress use a “Custom HTML” block.",
                         "Done: the widget updates itself. Add <code>data-righe=\"4\"</code> to show only the first 4 markets, or <code>data-lingua=\"it\"</code> for Italian."])
    blocchi = ""
    for tema, nome in (("scuro", "Tema scuro" if it else "Dark theme"), ("chiaro", "Tema chiaro" if it else "Light theme")):
        blocchi += (f'<section class="card wg"><h2 class="h">{nome}</h2><div class="wg-in"><div class="wg-prev">{codice[tema]}</div>'
                    f'<div class="wg-code"><textarea readonly rows="4" aria-label="{"Codice da copiare" if it else "Code to copy"}">{e(codice[tema])}</textarea>'
                    f'<button type="button" class="btn wg-copia">{"Copia il codice" if it else "Copy code"}</button></div></div></section>')
    corpo = f"""<main class="wrap narrow">
  {intestazione(titolo, e(sub))}
  <section class="card"><ol class="doc">{"".join(f"<li>{p}</li>" for p in passi)}</ol>
  <p class="note">{"Il widget mostra un piccolo link a Piazza Globale come fonte dei dati: lascialo, è l'unica cosa che chiediamo." if it else "The widget shows a small link to Piazza Globale as the data source: please keep it, it is all we ask."}</p></section>
  {blocchi}
  {box_telegram(L)}
</main>
<script>document.querySelectorAll(".wg-copia").forEach(function(b){{b.addEventListener("click",function(){{var t=b.parentNode.querySelector("textarea");t.select();
(navigator.clipboard?navigator.clipboard.writeText(t.value):Promise.reject()).catch(function(){{document.execCommand("copy")}});var o=b.textContent;b.textContent="{"Copiato ✓" if it else "Copied ✓"}";setTimeout(function(){{b.textContent=o}},1800)}})}})</script>"""
    return pagina(L, cur, titolo, corpo, sub, alt={l: percorso(l, "widget") for l in C.LINGUE})


def feed_rss(L, brief):
    """feed.xml con gli ultimi briefing (per Feedly, Flipboard, Google News e la newsletter)."""
    from email.utils import format_datetime
    t = TX.T[L]
    url = C.URL_SITO.rstrip("/") + "/"
    voci = ""
    for b in brief[:20]:
        m = re.search(r"(\d{4})-(\d{2})-(\d{2})-(\d{2})(\d{2})", b["slug"])
        quando = datetime(*map(int, m.groups()), tzinfo=ROMA) if m else ADESSO
        link = url + TX.CARTELLA[L] + "briefing/" + b["slug"] + ".html"
        testo = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", b.get("sintesi") or "")
        testo = re.sub(r"[*_`#>]", "", testo).strip()
        voci += (f"<item><title>{e(t['brief_del'].format(q=b['quando']))}</title><link>{e(link)}</link><guid isPermaLink=\"true\">{e(link)}</guid>"
                 f"<pubDate>{format_datetime(quando)}</pubDate><description>{e(testo)}</description></item>\n")
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
            f'<title>{e(C.NOME_SITO)} · {e(t["nav"]["briefing"])}</title><link>{e(url + TX.CARTELLA[L])}</link>'
            f'<atom:link href="{e(url + TX.CARTELLA[L] + "feed.xml")}" rel="self" type="application/rss+xml"/>'
            f'<description>{e(t["descrizione"])}</description><language>{L}</language>'
            f'<lastBuildDate>{format_datetime(ADESSO)}</lastBuildDate>\n{voci}</channel></rss>\n')


def testo_whatsapp(quot, sintesi):
    """whatsapp.txt: il messaggio del giorno da incollare nel canale WhatsApp (WhatsApp non permette l'invio automatico)."""
    righe = []
    for nome, fonte, unita in (("FTSE MIB", "yahoo:FTSEMIB.MI", "punti"), ("S&P 500", "yahoo:^GSPC", "punti"), ("Oro", "yahoo:GC=F", "usd"),
                               ("Brent", "yahoo:BZ=F", "usd"), ("EUR/USD", "yahoo:EURUSD=X", "cambio"), ("Bitcoin", "crypto:bitcoin", "usd")):
        val, var, _ = quot.get(fonte, (None, None, None))
        if val is not None:
            righe.append(f"{'🟢' if (var or 0) >= 0 else '🔴'} *{nome}* {valore_fmt(val, unita, 'it')} ({var_testo(var, 'it')})")
    punti = video.notizie_da_sintesi(sintesi) if sintesi else []
    sito = C.URL_SITO.rstrip("/")
    testo = f"📊 *Piazza Globale · {data_lunga(ADESSO, 'it')}*\n\n" + "\n".join(righe)
    if punti:
        testo += "\n\n📰 *In 30 secondi*\n" + "\n".join(f"• {p}" for p in punti)
    testo += f"\n\n👉 Grafici e notizie: {sito}/?utm_source=whatsapp&utm_campaign=whatsapp"
    if C.TELEGRAM:
        testo += f"\n📲 Telegram: t.me/{C.TELEGRAM}"
    return testo + "\n"


def testo_newsletter(brief):
    """newsletter.txt: la settimana in breve dai briefing degli ultimi 7 giorni (pronta da incollare in Buttondown)."""
    sito = C.URL_SITO.rstrip("/")
    limite = (ADESSO - timedelta(days=7)).astimezone(ROMA).strftime("%Y-%m-%d")
    scelti = [b for b in brief if b["slug"][9:19] >= limite][:7]
    out = [f"# La settimana dei mercati · {data_lunga(ADESSO, 'it')}", ""]
    for b in scelti:
        punti = video.notizie_da_sintesi(b.get("sintesi") or "", 3)
        if punti:
            out += [f"## {TX.T['it']['brief_del'].format(q=b['quando'])}"] + [f"- {p}" for p in punti] + \
                   [f"[Leggi il briefing completo]({sito}/briefing/{b['slug']}.html?utm_source=newsletter&utm_campaign=newsletter)", ""]
    out += [f"Grafici e quotazioni aggiornati ogni 30 minuti: {sito}/?utm_source=newsletter&utm_campaign=newsletter", "",
            "_Solo informazione, non è consulenza finanziaria._"]
    return "\n".join(out) + "\n"


# ================================================================ main
def main():
    print("Raccolta notizie…")
    notizie, stato = raccolta.raccogli_notizie()
    errori = [k for k, v in stato.items() if v.startswith("errore")]
    print(f"  {len(notizie)} notizie, fonti in errore: {errori or 'nessuna'}")
    limite = (ADESSO - timedelta(hours=30)).isoformat(timespec="seconds")
    notizie = [analisi.classifica(n) for n in notizie if n["fonte"] not in C.FONTI_ESCLUSE and n["pubblicato"] >= limite]
    eventi = analisi.raggruppa(notizie)
    print("Traduzione titoli…")
    prepara_titoli(eventi)
    try:
        monete, fg = leggi_crypto()
    except Exception as ex:
        print("  crypto non disponibili:", ex)
        monete, fg = [], []
    quot = leggi_quotazioni(monete)
    print(f"  mercati: {sum(1 for m in MERC if m.get('valore') is not None)}/{len(MERC)} con dati")
    brief = {L: leggi_briefing(L) for L in C.LINGUE}
    slug = {L: {b["slug"] for b in brief[L]} for L in C.LINGUE}

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    # grafica, script e file di verifica (es. Google Search Console) vanno nella radice del sito
    for f in os.listdir(os.path.join(BASE, "statico")):
        shutil.copy(os.path.join(BASE, "statico", f), OUT)

    def scrivi(rel_path, testo):
        p = os.path.join(OUT, *rel_path.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(testo)

    pagine_sitemap = []
    for L in C.LINGUE:
        scrivi(percorso(L, "home"), home(L, eventi, monete, fg, brief[L]))
        scrivi(percorso(L, "mercati"), pagina_mercati(L, monete, fg))
        scrivi(percorso(L, "notizie"), pagina_notizie(L, eventi))
        scrivi(percorso(L, "briefing"), indice_briefing(L, brief[L]))
        for i, b in enumerate(brief[L]):
            p = TX.CARTELLA[L] + f"briefing/{b['slug']}.html"
            scrivi(p, pagina_briefing(L, b, brief[L][i + 1] if i + 1 < len(brief[L]) else None, brief[L][i - 1] if i else None, slug))
            pagine_sitemap.append(p)
        for k in ("chi", "legali", "privacy", "404"):
            scrivi(percorso(L, k), statica(L, k))
        scrivi(percorso(L, "oggi"), pagina_quotazioni(L, quot))
        for s in TX.OGGI:
            scrivi(url_oggi(L, s), pagina_oggi(L, s, quot, eventi))
            pagine_sitemap.append(url_oggi(L, s))
        scrivi(percorso(L, "widget"), pagina_widget(L))
        scrivi(TX.CARTELLA[L] + "feed.xml", feed_rss(L, brief[L]))
        pagine_sitemap += [percorso(L, k) for k in ("home", "mercati", "oggi", "notizie", "briefing", "chi", "widget")]
    scrivi(PB.PERCHE, PB.pagina_perche(sys.modules[__name__], quot, eventi, brief.get("it")))
    scrivi(PB.CALENDARIO, PB.pagina_calendario(sys.modules[__name__]))
    pagine_sitemap += [PB.PERCHE, PB.CALENDARIO]
    con_video = video_guide(os.path.join(OUT, "guide", "video"))
    scrivi(percorso("it", "guide"), indice_guide())
    pagine_sitemap.append(percorso("it", "guide"))
    scrivi(CL.PAGINA, CL.pagina(sys.modules[__name__]))
    pagine_sitemap.append(CL.PAGINA)
    for g in GD.GUIDE:
        scrivi(url_guida(g), pagina_guida(g, quot, g["nome"] in con_video))
        pagine_sitemap.append(url_guida(g))
    print(f"  guide: {len(GD.GUIDE)}, con video: {len(con_video)}")
    sintesi = brief["it"][0]["sintesi"] if brief.get("it") else ""
    # nel reel solo notizie di giornata: se il briefing è vecchio (PC spento) meglio nessuna che quelle di ieri
    fresca = sintesi if sintesi and video.recente(brief["it"][0]["slug"], ADESSO, ROMA) else ""
    print("  immagini social:", immagini_social(quot, fg, fresca) or "nessuna")
    scrivi("dati/mercati.json", dati_widget(monete))
    scrivi("whatsapp.txt", testo_whatsapp(quot, sintesi))
    scrivi("newsletter.txt", testo_newsletter(brief.get("it", [])))

    url = C.URL_SITO.rstrip("/")
    scrivi("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "".join(f"<url><loc>{e(url + '/' + p)}</loc></url>\n" for p in pagine_sitemap) + "</urlset>\n")
    scrivi("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {url}/sitemap.xml\n")
    if C.ADSENSE_CLIENT:
        scrivi("ads.txt", f"google.com, {C.ADSENSE_CLIENT.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
    scrivi("stato.json", json.dumps({"generato": ADESSO.isoformat(timespec="seconds"), "eventi": len(eventi),
                                     "briefing": {L: len(b) for L, b in brief.items()}, "fonti_in_errore": errori}, ensure_ascii=False, indent=1))
    print(f"Sito generato in {OUT}: {len(eventi)} eventi, lingue {C.LINGUE}, briefing {[len(b) for b in brief.values()]}.")


if __name__ == "__main__":
    main()
