"""Video "spiegone": brevi spiegazioni sempre valide, da programmare in anticipo su TikTok, Reels e Shorts.

Uso:  python spiegoni.py            → crea tutti i video in social/spiegoni/
      python spiegoni.py bitcoin    → solo quello indicato
Per ogni video: <nome>.mp4 e <nome>.txt (didascalia con hashtag, pronta da incollare).
Per aggiungerne uno, copia una voce di SPIEGONI e cambia i testi: frasi brevi, una idea per punto.
"""
import datetime
import os
import sys

import config_sito as C
import video

SPIEGONI = [
    {"nome": "bitcoin", "tema": "Bitcoin",
     "domanda": "Perché il Bitcoin sale e scende così tanto?",
     "punti": ["Il prezzo lo decidono domanda e offerta, 24 ore su 24, anche nel weekend.",
               "Pesano i soldi che entrano o escono dagli ETF sul Bitcoin.",
               "Contano i tassi delle banche centrali: tassi più bassi, più voglia di rischiare.",
               "E l'umore del mercato: l'indice Fear & Greed va da 0, paura, a 100, avidità."],
     "hashtag": "#bitcoin #crypto #criptovalute #btc #investire #finanza #economia #imparacontiktok #finanzapersonale #soldi"},
    {"nome": "oro", "tema": "Oro",
     "domanda": "Cosa fa salire il prezzo dell'oro?",
     "punti": ["È un bene rifugio: quando c'è paura sui mercati, si compra oro.",
               "Sale quando i tassi reali scendono, perché l'oro non paga interessi.",
               "Un dollaro debole lo aiuta: l'oro nel mondo si paga in dollari.",
               "Anche le banche centrali lo comprano per le loro riserve."],
     "hashtag": "#oro #gold #investire #finanza #economia #borsa #benerifugio #imparacontiktok #finanzapersonale #soldi"},
    {"nome": "spread", "tema": "Spread",
     "domanda": "Cos'è lo spread BTP-Bund?",
     "punti": ["È la differenza tra il rendimento dei BTP italiani e dei Bund tedeschi a 10 anni.",
               "Si misura in punti base: 100 punti valgono l'1% di interesse in più.",
               "Più è alto, più lo Stato italiano paga per farsi prestare soldi.",
               "Sale quando i mercati si fidano meno dei conti pubblici italiani."],
     "hashtag": "#spread #btp #italia #economia #finanza #borsa #investire #imparacontiktok #finanzapersonale #notizie"},
    {"nome": "ftse-mib", "tema": "Borsa di Milano",
     "domanda": "Cos'è il FTSE MIB?",
     "punti": ["È l'indice principale della Borsa di Milano, Piazza Affari.",
               "Raccoglie le 40 aziende italiane più grandi e più scambiate.",
               "Dentro ci sono soprattutto banche, energia e industria.",
               "Se sale, in media le grandi aziende italiane valgono di più."],
     "hashtag": "#ftsemib #borsa #piazzaaffari #borsaitaliana #azioni #investire #finanza #imparacontiktok #finanzapersonale #economia"},
    {"nome": "inflazione", "tema": "Inflazione",
     "domanda": "Cos'è l'inflazione, in parole semplici?",
     "punti": ["È l'aumento generale dei prezzi nel tempo.",
               "Con inflazione al 2%, quello che costa 100 € dopo un anno ne costa 102.",
               "Fa perdere valore ai soldi lasciati fermi sul conto.",
               "La BCE punta a tenerla intorno al 2% nel medio periodo."],
     "hashtag": "#inflazione #prezzi #bce #economia #soldi #risparmio #finanza #imparacontiktok #finanzapersonale #carovita"},
    {"nome": "tassi-bce", "tema": "Tassi BCE",
     "domanda": "Perché la BCE alza o abbassa i tassi?",
     "punti": ["I tassi sono il costo del denaro per banche, famiglie e imprese.",
               "Se l'inflazione è alta, la BCE li alza per frenare la spesa.",
               "Se l'economia rallenta, li abbassa per spingere prestiti e investimenti.",
               "Cambiano le rate dei mutui variabili e i rendimenti dei conti deposito."],
     "hashtag": "#bce #tassi #mutuo #inflazione #economia #finanza #soldi #imparacontiktok #finanzapersonale #lagarde"},
    {"nome": "etf", "tema": "ETF",
     "domanda": "Cos'è un ETF?",
     "punti": ["È un fondo quotato in Borsa, che si compra e si vende come un'azione.",
               "Di solito replica un indice, per esempio l'S&P 500 o il FTSE MIB.",
               "Con un solo acquisto investi in tante aziende insieme.",
               "I costi di gestione sono in genere più bassi dei fondi tradizionali."],
     "hashtag": "#etf #investire #borsa #risparmio #finanzapersonale #azioni #finanza #imparacontiktok #soldi #educazionefinanziaria"},
    {"nome": "petrolio", "tema": "Petrolio",
     "domanda": "Brent o WTI: che differenza c'è?",
     "punti": ["Sono i due prezzi di riferimento del petrolio nel mondo.",
               "Il Brent viene dal Mare del Nord ed è il riferimento per l'Europa.",
               "Il WTI è il riferimento per il petrolio degli Stati Uniti.",
               "Si misurano in dollari al barile: un barile è circa 159 litri."],
     "hashtag": "#petrolio #brent #wti #energia #benzina #economia #finanza #borsa #imparacontiktok #materieprime"},
    {"nome": "euro-dollaro", "tema": "Cambi",
     "domanda": "Come si legge il cambio euro/dollaro?",
     "punti": ["EUR/USD a 1,07 vuol dire che 1 euro vale 1,07 dollari.",
               "Se il numero sale, l'euro si rafforza sul dollaro.",
               "Un euro forte rende più economici viaggi e acquisti in dollari.",
               "A muoverlo sono soprattutto i tassi della BCE e della Fed."],
     "hashtag": "#euro #dollaro #forex #cambio #viaggi #economia #finanza #imparacontiktok #finanzapersonale #trading"},
    {"nome": "interesse-composto", "tema": "Risparmio",
     "domanda": "Cos'è l'interesse composto?",
     "punti": ["È guadagnare interessi anche sugli interessi già maturati.",
               "1.000 € al 5% l'anno: dopo 10 anni diventano circa 1.629 €.",
               "Con l'interesse semplice sarebbero solo 1.500 €.",
               "L'ingrediente più importante è il tempo: prima inizi, più conta."],
     "hashtag": "#interessecomposto #risparmio #investire #soldi #finanzapersonale #educazionefinanziaria #finanza #imparacontiktok #pac #futuro"},
    {"nome": "wall-street", "tema": "Wall Street",
     "domanda": "A che ora apre Wall Street?",
     "punti": ["La Borsa di New York apre alle 15:30, ora italiana.",
               "Chiude alle 22:00, dal lunedì al venerdì.",
               "Per qualche settimana l'anno l'orario si sposta di un'ora, per l'ora legale.",
               "L'indice più seguito è l'S&P 500: le 500 maggiori aziende americane."],
     "hashtag": "#wallstreet #borsa #sp500 #nasdaq #azioni #investire #trading #finanza #imparacontiktok #america"},
    {"nome": "dividendo", "tema": "Azioni",
     "domanda": "Cos'è un dividendo?",
     "punti": ["È la parte degli utili che un'azienda distribuisce ai suoi azionisti.",
               "Si paga per ogni azione posseduta, una o più volte l'anno.",
               "Il rendimento è il dividendo diviso il prezzo dell'azione.",
               "Non è garantito: l'azienda può ridurlo o sospenderlo."],
     "hashtag": "#dividendi #azioni #borsa #investire #rendita #finanzapersonale #finanza #imparacontiktok #soldi #educazionefinanziaria"},
]


def didascalia(s, sito, canale):
    testo = f"{s['domanda']} 🤔\nTe lo spiego in 20 secondi 👇\n\n"
    testo += "\n".join(f"{i}️⃣ {p}" for i, p in enumerate(s["punti"], 1))
    testo += "\n\nSegui per capire i mercati senza paroloni 🔔"
    if canale:
        testo += "\nBriefing gratis su Telegram: link in bio"
    testo += "\nInformazione, non consulenza finanziaria.\n\n" + s["hashtag"]
    return testo


def main():
    scelti = sys.argv[1:]
    cartella = os.path.join("social", "spiegoni")
    os.makedirs(cartella, exist_ok=True)
    sito = C.URL_SITO.split("://", 1)[-1].rstrip("/")
    for s in SPIEGONI:
        if scelti and s["nome"] not in scelti:
            continue
        base = os.path.join(cartella, s["nome"])
        if video.spiegone(base + ".mp4", s["tema"], s["domanda"], s["punti"], sito, C.TELEGRAM):
            with open(base + ".txt", "w", encoding="utf-8") as f:
                f.write(didascalia(s, sito, C.TELEGRAM))
            print("fatto:", base + ".mp4")


# Ordine di uscita, uno al giorno dal 22 dicembre 2026; finita la lista ricomincia da capo.
CALENDARIO = ["bitcoin", "oro", "interesse-composto", "euro-dollaro", "etf", "dividendo",
              "ftse-mib", "spread", "inflazione", "tassi-bce", "petrolio", "wall-street"]
INIZIO = datetime.date(2026, 12, 22)


def del_giorno(giorno):
    nome = CALENDARIO[(giorno - INIZIO).days % len(CALENDARIO)]
    return next(s for s in SPIEGONI if s["nome"] == nome)


def crea_del_giorno(cartella, giorno, sito, canale, nome_file="spiegone"):
    """Usato da genera.py: <nome_file>.mp4 + <nome_file>-didascalia.txt con lo spiegone di quel giorno."""
    s = del_giorno(giorno)
    mp4, txt = os.path.join(cartella, nome_file + ".mp4"), os.path.join(cartella, nome_file + "-didascalia.txt")
    if not video.spiegone(mp4, s["tema"], s["domanda"], s["punti"], sito, canale):
        return None
    with open(txt, "w", encoding="utf-8") as f:
        f.write(didascalia(s, sito, canale))
    return s["nome"]


if __name__ == "__main__":
    main()
