"""Tassi ufficiali della BCE (gratis, senza chiave) e riquadri delle guide su mutuo, risparmi, tassi e spread.

I valori entrano in "quot" con chiavi "bce:…": (valore, None, periodo). Se la BCE non risponde si usa RISERVA,
che porta con sé il suo mese: la pagina scrive sempre a quando si riferisce il dato.
"""
import csv
import io
from concurrent.futures import ThreadPoolExecutor

import raccolta

BASE = "https://data-api.ecb.europa.eu/service/data/"
SERIE = {"depositi_bce": "FM/D.U2.EUR.4F.KR.DFR.LEV",            # tasso BCE sui depositi, giornaliero
         "euribor3": "FM/M.U2.EUR.RT.MM.EURIBOR3MD_.HSTA",        # Euribor 3 mesi, media del mese
         "mutui": "MIR/M.IT.B.A2C.A.R.A.2250.EUR.N",              # nuovi mutui casa, famiglie, Italia
         "mutui_fissi": "MIR/M.IT.B.A2C.P.R.A.2250.EUR.N",        # … tasso fermo per oltre 10 anni
         "mutui_variabili": "MIR/M.IT.B.A2C.F.R.A.2250.EUR.N",    # … tasso fermo per meno di 1 anno
         "prestiti": "MIR/M.IT.B.A2B.A.R.A.2250.EUR.N",           # nuovi prestiti al consumo, famiglie, Italia (tasso senza spese)
         "prestiti_taeg": "MIR/M.IT.B.A2B.A.C.A.2250.EUR.N",      # … TAEG, spese comprese
         "vincolati": "MIR/M.IT.B.L22.A.R.A.2250.EUR.N",          # nuovi depositi con scadenza, famiglie, Italia
         "conti": "MIR/M.IT.B.L21.A.R.A.2250.EUR.N",              # conti correnti, famiglie, Italia
         "btp10": "IRS/M.IT.L.L40.CI.0000.EUR.N.Z",               # titoli di Stato a 10 anni, media del mese
         "bund10": "IRS/M.DE.L.L40.CI.0000.EUR.N.Z"}
RISERVA = {"depositi_bce": (2.75, "2026-12-30"), "euribor3": (2.787, "2026-11"), "mutui": (3.7, "2026-10"), "mutui_fissi": (3.75, "2026-10"),
           "mutui_variabili": (3.48, "2026-10"), "prestiti": (9.29, "2026-10"), "prestiti_taeg": (10.84, "2026-10"), "vincolati": (3.14, "2026-10"), "conti": (0.26, "2026-10"), "btp10": (4.497, "2026-11"), "bund10": (3.293, "2026-11")}
FONTE = '<a href="https://data.ecb.europa.eu" target="_blank" rel="noopener">BCE</a>'
# Regole fiscali italiane, controllate a dicembre 2026
TASSE, TASSE_STATO, BOLLO, BOLLO_CONTO, SOGLIA_CONTO = 0.26, 0.125, 0.002, 34.2, 5000


def leggi():
    def una(k):
        try:
            testo = raccolta.scarica(BASE + SERIE[k] + "?lastNObservations=1&format=csvdata", timeout=12).decode("utf-8")
            r = list(csv.DictReader(io.StringIO(testo)))[-1]
            v = float(r["OBS_VALUE"])
            if not -2 < v < 30:
                raise ValueError(f"valore strano: {v}")
            return "bce:" + k, (v, None, r["TIME_PERIOD"])
        except Exception as ex:
            print(f"  tasso BCE '{k}' non disponibile, uso quello di riserva:", str(ex)[:80])
            return "bce:" + k, (RISERVA[k][0], None, RISERVA[k][1])
    with ThreadPoolExecutor(5) as p:
        return dict(p.map(una, SERIE))


def tasso(quot, k):
    v = quot.get("bce:" + k)
    return (v[0], v[2]) if v else RISERVA[k]


# ---------------------------------------------------------------- conti (gli stessi di piazza.js)
def rata(capitale, tasso_annuo, anni):
    n, r = round(anni * 12), tasso_annuo / 1200
    return capitale / n if r == 0 else capitale * r / (1 - (1 + r) ** -n)


def capitale(rata_mese, tasso_annuo, anni):
    """Il mutuo che si ripaga con una certa rata (il contrario di rata)."""
    return rata_mese / rata(1, tasso_annuo, anni)


def netto(c, anni, t, tipo):
    """Capitale finale al netto di tasse e bollo. tipo: conto, vincolato, stato."""
    for _ in range(anni):
        if tipo == "conto":
            c = c * (1 + t / 100 * (1 - TASSE)) - (BOLLO_CONTO if c > SOGLIA_CONTO else 0)
        else:
            c *= 1 + t / 100 * (1 - (TASSE_STATO if tipo == "stato" else TASSE)) - BOLLO
    return c


# ---------------------------------------------------------------- riquadri
def _mese(G, p):
    a, m = p.split("-")[:2]
    return f"{G.TX.MESI['it'][int(m) - 1]} {a}"


def _tabella(testa, righe):
    th = "".join(f'<th{" class=r" if i else ""}>{x}</th>' for i, x in enumerate(testa))
    tr = "".join("<tr>" + "".join(f'<td class="r">{x}</td>' if i else f"<td><strong>{x}</strong></td>" for i, x in enumerate(r)) + "</tr>" for r in righe)
    return f'<div class="tab"><table class="cr full"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def _card(titolo, corpo, nota):
    return f'<section class="card"><h2 class="h">{titolo}</h2>{corpo}<p class="note">{nota}</p></section>'


def box(G, nome, quot):
    """Riquadro con i dati ufficiali per la guida indicata ("" per le altre guide)."""
    perc = lambda k, d=2: G.numero(tasso(quot, k)[0], d, "it") + "%"
    mese = lambda k: _mese(G, tasso(quot, k)[1])
    if nome == "rata-mutuo":
        tassi, anni = (2.5, 3, 3.5, 4, 4.5, 5), (15, 20, 25, 30)
        medi = _card("Tassi medi dei nuovi mutui in Italia", _tabella(["Tipo", "Tasso medio"], [
            ["Fisso per oltre 10 anni", perc("mutui_fissi")], ["Variabile o fisso per meno di 1 anno", perc("mutui_variabili")], ["Tutti i nuovi mutui casa", perc("mutui")]]),
            f"Media di {mese('mutui')}, fonte {FONTE}. È il tasso senza le spese: la tua offerta può essere diversa.")
        rate = _card("Rata al mese per 100.000 €", _tabella(["Tasso"] + [f"{a} anni" for a in anni], [
            [G.numero(t, 1, "it") + "%"] + [G.numero(rata(100000, t, a), 0, "it") + " €" for a in anni] for t in tassi]),
            "Rata costante, solo capitale e interessi. Per 150.000 € moltiplica per 1,5; per 200.000 € per 2.")
        return medi + rate
    if nome == "mutuo-stipendio":
        t, anni = round(tasso(quot, "mutui")[0], 2), (20, 25, 30)
        return _card("Mutuo possibile in base allo stipendio", _tabella(["Netto al mese", "Rata"] + [f"{a} anni" for a in anni], [
            [G.numero(s, 0, "it") + " €", G.numero(s / 3, 0, "it") + " €"] + [G.numero(round(capitale(s / 3, t, a) / 1000) * 1000, 0, "it") + " €" for a in anni]
            for s in (1200, 1400, 1500, 1600, 1800, 2000, 2500, 3000)]),
            f"Rata pari a un terzo del netto, nessun altro debito, cifre arrotondate. Tasso {perc('mutui')}: media dei nuovi mutui di {mese('mutui')}, fonte {FONTE}.")
    if nome == "oro-usato":
        g = G.al_grammo(next(s for s in G.TX.OGGI if s["k"] == "oro"), quot)
        if not g:
            return ""
        return _card("Quanto vale oggi un grammo di oro usato", _tabella(["Purezza", "Valore", "Meno 10%", "Meno 20%"], [
            [n.split(" (")[0]] + [G.euro(g * q * k, "it") for k in (1, .9, .8)] for n, _, q in G.PUREZZE["oro"]]),
            "Euro al grammo, dalle ultime quotazioni internazionali e dal cambio euro/dollaro. Le colonne «meno 10%» e «meno 20%» mostrano quanto ricevi se il negozio trattiene quel margine: sono esempi, ognuno decide il suo.")
    if nome == "rata-prestito":
        durate = (24, 36, 48, 60, 84)
        medi = _card("Tassi medi dei nuovi prestiti in Italia", _tabella(["Tipo", "Media"], [["Tasso senza spese", perc("prestiti")], ["TAEG, con le spese", perc("prestiti_taeg")]]),
                     f"Prestiti al consumo alle famiglie, media di {mese('prestiti')}, fonte {FONTE}. Sono medie, non offerte.")
        rate = _card("Rata al mese per 10.000 €", _tabella(["Tasso"] + [f"{m} mesi" for m in durate], [
            [f"{t}%"] + [G.numero(rata(10000, t, m / 12), 0, "it") + " €" for m in durate] for t in (5, 7, 9, 11, 13)]),
            "Solo capitale e interessi. Per 5.000 € dividi per 2; per 20.000 € moltiplica per 2.")
        return medi + rate
    if nome == "obiettivo":
        anni = (1, 2, 3, 5, 10)
        return _card("Quanto mettere da parte ogni mese", _tabella(["Obiettivo"] + ["1 anno"] + [f"{a} anni" for a in anni[1:]], [
            [G.numero(c, 0, "it") + " €"] + [G.numero(c / a / 12, 0, "it") + " €" for a in anni] for c in (1000, 3000, 5000, 10000, 20000)]),
            "Partendo da zero e senza interessi.")
    if nome == "diecimila-euro":
        righe = [[n, perc(k)] + [G.numero(netto(10000, a, round(tasso(quot, k)[0], 2), tipo), 0, "it") + " €" for a in (1, 5, 10)]
                 for n, k, tipo in (("Conto corrente", "conti", "conto"), ("Deposito vincolato", "vincolati", "vincolato"), ("Titoli di Stato", "btp10", "stato"))]
        return _card("10.000 € dopo 1, 5 e 10 anni, al netto delle tasse", _tabella(["Dove", "Tasso", "1 anno", "5 anni", "10 anni"], righe),
                     f"Ipotesi: tasso fermo e interessi reinvestiti. Tassi medi in Italia, fonte {FONTE}: conti e depositi {mese('vincolati')}, titoli di Stato a 10 anni {mese('btp10')}. "
                     "Sono medie, non offerte: il tasso reale dipende da banca, durata e giorno.")
    if nome == "tassi-bce":
        return _card("I tassi adesso", _tabella(["Tasso", "Valore"], [
            ["BCE sui depositi", perc("depositi_bce")], [f"Euribor 3 mesi (media {mese('euribor3')})", perc("euribor3")],
            [f"Nuovi mutui in Italia (media {mese('mutui')})", perc("mutui")]]), f"Fonte: {FONTE}. Aggiornati quando la BCE pubblica i nuovi dati.")
    if nome == "spread":
        b, d = tasso(quot, "btp10"), tasso(quot, "bund10")
        if b[1] != d[1]:
            return ""
        return _card(f"Lo spread in media a {_mese(G, b[1])}", _tabella(["Dato", "Valore"], [
            ["Titolo italiano a 10 anni", perc("btp10")], ["Titolo tedesco a 10 anni", perc("bund10")], ["Spread", G.numero((b[0] - d[0]) * 100, 0, "it") + " punti"]]),
            f"Media del mese calcolata sui dati {FONTE}. Lo spread di oggi può essere diverso: lo trovi nelle <a href=\"../notizie.html\">notizie</a>.")
    return ""
