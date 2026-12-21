"""Video "spiegone": brevi spiegazioni sempre valide, da programmare in anticipo su TikTok, Reels e Shorts.

Uso:  python spiegoni.py            → crea tutti i video in social/spiegoni/
      python spiegoni.py bitcoin    → solo quello indicato
Per ogni video: <nome>.mp4 e <nome>.txt (didascalia con hashtag, pronta da incollare).
Per aggiungerne uno, copia una voce di SPIEGONI e cambia i testi: frasi brevi, una idea per punto.
"""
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


if __name__ == "__main__":
    main()
