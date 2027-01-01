"""Pagina con tutti i calcolatori e riquadro "Visto nel video?" della home (solo in italiano).

Il riquadro prende l'ultimo video già uscito dai copioni in notiziario/ e porta alla pagina che il video consiglia.
"""
import glob
import json
import os
from datetime import datetime

PAGINA = "calcolatori.html"
ORE_VIDEO = {"notizia": (12, 30), "mercati": (19, 0)}     # quando escono sui social, ora italiana

# nome della guida, titolo, che cosa fa, etichetta breve per la home ("" = non in home)
VOCI = [
    ("rata-mutuo", "Rata del mutuo", "Importo, tasso e anni: vedi la rata e gli interessi totali.", "Mutuo"),
    ("mutuo-stipendio", "Quanto mutuo puoi avere", "Dallo stipendio alla cifra che la banca potrebbe darti.", ""),
    ("rata-prestito", "Rata di un prestito", "Quanto paghi al mese e quanto ti costa davvero in tutto.", "Prestito"),
    ("diecimila-euro", "Quanto rendono i tuoi soldi", "Conto, deposito e titoli di Stato a confronto, tasse già tolte.", "I tuoi risparmi"),
    ("obiettivo", "Quanto mettere da parte al mese", "Scegli la cifra e gli anni: esce quanto serve ogni mese.", "Obiettivo"),
    ("inflazione", "Quanto valore perdono i soldi fermi", "L'effetto dell'aumento dei prezzi sulla tua somma.", "Inflazione"),
    ("interesse-composto", "Interesse composto", "Un po' ogni mese: quanto può diventare negli anni.", ""),
    ("oro", "Quanto vale il tuo oro", "Grammi e carati, con il prezzo dell'oro di oggi.", ""),
    ("euro-dollaro", "Convertitore euro/dollaro", "Con il cambio aggiornato, che puoi modificare.", ""),
    ("dividendo", "Rendimento da dividendo", "Quanto rende un'azione, lordo e netto.", ""),
]


def ultimo_video(G):
    """(titolo, pagina) dell'ultimo video già pubblicato, oppure None."""
    adesso = datetime.now(G.ROMA) if getattr(G, "ROMA", None) else G.ora_italia(G.ADESSO)
    adesso = adesso.replace(tzinfo=None)
    buone = {G.url_guida(g) for g in G.GD.GUIDE} | {G.url_oggi("it", s) for s in G.TX.OGGI} | {PAGINA}
    usciti = []
    for f in glob.glob(os.path.join(G.BASE, "notiziario", "*.json")):
        try:
            with open(f, encoding="utf-8") as h:
                d = json.load(h)
            ora, minuti = ORE_VIDEO[d["tipo"]]
            quando = datetime.strptime(d["giorno"], "%Y-%m-%d").replace(hour=ora, minute=minuti)
            pagina = G.percorso("it", "briefing") if d.get("pagina") == "briefing" else d.get("pagina")
            if quando <= adesso and (pagina in buone or pagina == G.percorso("it", "briefing")):
                usciti.append((quando, d["titolo_post"], pagina))
        except Exception as ex:      # un copione rotto non deve fermare il sito
            print("  copione ignorato per la home:", os.path.basename(f), str(ex)[:80])
    return max(usciti)[1:] if usciti else None


def box_home(G, cur):
    e, rel = G.e, G.rel
    v = ultimo_video(G)
    video = (f'<a class="vv-v" href="{e(rel(cur, v[1]))}"><small>Visto nel video?</small><strong>{e(v[0])}</strong>'
             f'<span>Vai alla pagina</span></a>') if v else ""
    voci = "".join(f'<a href="{rel(cur, G.url_guida(G.GD.PER_NOME[n]))}">{e(b)}</a>' for n, _, _, b in VOCI if b)
    return (f'<section class="vv" aria-label="Dai nostri video">{video}<div class="vv-c"><strong>Calcolatori gratuiti</strong>'
            f'<div class="vv-l">{voci}<a class="vv-t" href="{rel(cur, PAGINA)}">Vedi tutti</a></div></div></section>')


def pagina(G):
    e, rel, L, cur = G.e, G.rel, "it", PAGINA
    sub = "Mutuo, prestito, risparmi, inflazione, oro: scrivi i tuoi numeri e il risultato esce subito. Gratis e senza registrarsi."
    schede = "".join(f'<article class="crd gd"><div class="crd-b"><h2><a href="{rel(cur, G.url_guida(G.GD.PER_NOME[n]))}">{e(t)}</a></h2><p>{e(d)}</p></div></article>'
                     for n, t, d, _ in VOCI)
    url = G.C.URL_SITO.rstrip("/") + "/"
    ld = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": t, "url": url + G.url_guida(G.GD.PER_NOME[n])} for i, (n, t, _, _) in enumerate(VOCI)]}
    corpo = f"""<main class="wrap">
  {G.intestazione("Calcolatori gratuiti per i tuoi soldi", sub)}
  <div class="crd-row gd-tutte">{schede}</div>
  <section class="card"><h2 class="h">Come funzionano</h2><p>I conti si fanno sul tuo telefono o computer: i numeri che scrivi non vengono inviati a noi. I tassi di partenza di mutui, prestiti, conti e titoli di Stato sono le medie ufficiali pubblicate dalla BCE, e puoi sempre cambiarli con quelli della tua offerta.</p>
  <p class="note">Sono stime per farsi un'idea, non consulenza finanziaria.</p></section>
  {G.condividi(L, cur, "Calcolatori gratuiti per i tuoi soldi")}
  {G.box_telegram(L)}
</main><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>"""
    return G.pagina(L, cur, "Calcolatori gratuiti: mutuo, prestito, risparmi", corpo, sub, attiva="calcolatori")
