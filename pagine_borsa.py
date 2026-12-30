"""Pagine in italiano "Perché la Borsa sale o scende oggi" e "Calendario di Borsa 2027".

Le usa genera.py, che passa sé stesso come primo argomento (G) per i pezzi comuni della pagina.
Ogni dicembre: aggiungere le chiusure del nuovo anno e aggiornare i testi del calendario.
"""
import re
from datetime import date

PERCHE = "perche-la-borsa-sale-o-scende-oggi.html"
CALENDARIO = "calendario-borsa-2027.html"
ANNO = 2027
FONTE_MI = "https://www.borsaitaliana.it/borsaitaliana/calendario-e-orari-di-negoziazione/calendario-borsa-orari-di-negoziazione.htm"
FONTE_NY = "https://www.nyse.com/markets/hours-calendars"

# Chiusure nei giorni feriali, dai calendari ufficiali di Borsa Italiana e NYSE (controllati il 30/12/2026)
MILANO = {date(2026, 12, 31): "San Silvestro",
          date(2027, 1, 1): "Capodanno", date(2027, 3, 26): "Venerdì Santo", date(2027, 3, 29): "Lunedì dell'Angelo"}
NEWYORK = {date(2027, 1, 1): "Capodanno", date(2027, 1, 18): "Martin Luther King Day", date(2027, 2, 15): "Washington's Birthday",
           date(2027, 3, 26): "Venerdì Santo", date(2027, 5, 31): "Memorial Day", date(2027, 6, 18): "Juneteenth (anticipato)",
           date(2027, 7, 5): "Independence Day (posticipato)", date(2027, 9, 6): "Labor Day", date(2027, 11, 25): "Thanksgiving",
           date(2027, 12, 24): "Natale (anticipato)"}
RIDOTTE_MI = {date(2027, 12, 24): "Vigilia di Natale", date(2027, 12, 31): "San Silvestro"}
RIDOTTE_NY = {date(2027, 11, 26): "giorno dopo Thanksgiving"}


# parole che legano una notizia ai mercati (il tema da solo è troppo largo: "economia" comprende anche bollette e clima)
MERCATO = re.compile(r"(?<!\w)(stocks?|shares|equit(?:y|ies)|wall street|s&p|nasdaq|dow jones|futures|treasur(?:y|ies)|yields?|bonds?|earnings|profits?|"
                     r"fed|federal reserve|ecb|bce|interest rates?|rate (?:cut|hike)s?|inflation|tariffs?|oil|brent|opec|dollar|euro|investors?|"
                     r"borsa|borse|piazza affari|ftse|dax|azioni|listin[oi]|spread|btp|tassi|inflazione|dazi|petrolio|dollaro|utili|mercati|investitori)(?!\w)", re.I)


def scegli_notizie(G, eventi, quante=8):
    """Le notizie più legate ai mercati: conta il titolo; un po' di vantaggio a quelle già in italiano."""
    temi = {"Borsa & Mercati", "Banche centrali & Tassi", "Macro & Economia", "Energia & Materie prime"}
    scelte = [n for n in eventi if temi & set(n["categorie"]) and "Crypto" not in n["categorie"]
              and MERCATO.search(n["titolo"] + " " + n["t"]["it"])]
    return sorted(scelte, key=lambda n: G.rilevanza(n) + (4 if G.lingua_fonte(n) == "it" else 0), reverse=True)[:quante]


def feste(nome):
    """Date chiuse per la barra "Borse aperte" (piazza.js), solo per le Borse di cui abbiamo il calendario."""
    return ",".join(d.isoformat() for d in {"Milano": MILANO, "New York": NEWYORK}.get(nome, ()))


def _data(G, d, anno=False):
    return f"{G.TX.GIORNI['it'][d.weekday()]} {d.day}{'°' if d.day == 1 else ''} {G.TX.MESI['it'][d.month - 1]}" + (f" {d.year}" if anno else "")


def stato_milano(adesso):
    """(aperta adesso?, frase) in base a giorno, ora italiana e calendario ufficiale."""
    g, minuti = adesso.date(), adesso.hour * 60 + adesso.minute
    if g.weekday() >= 5:
        return False, "Oggi Piazza Affari è chiusa per il fine settimana: i dati sono dell'ultima seduta."
    if g in MILANO:
        return False, f"Oggi Piazza Affari è chiusa ({MILANO[g]}): i dati sono dell'ultima seduta."
    if minuti < 9 * 60:
        return False, "Piazza Affari apre alle 9:00: fino ad allora i dati sono della seduta precedente."
    if g in RIDOTTE_MI:
        return False, "Oggi a Piazza Affari la seduta è ridotta: i mercati chiudono a metà giornata."
    if minuti < 17 * 60 + 30:
        return True, "La seduta di Piazza Affari è in corso: i valori possono cambiare fino alla chiusura."
    return False, "La seduta di Piazza Affari è finita: questi sono i valori di chiusura o vicini alla chiusura."


def _verso(v, su, giu, fermo):
    return fermo if v is None or abs(v) < 0.1 else su if v > 0 else giu


def _motori(quot):
    """I cinque indicatori da guardare: (nome, simbolo, unità, spiegazione in base al movimento)."""
    vix = (quot.get("yahoo:^VIX") or (None,))[0]
    clima = "" if vix is None else ("clima tranquillo" if vix < 15 else "clima normale" if vix < 20 else "clima teso" if vix < 30 else "forte paura")
    v = lambda s: (quot.get("yahoo:" + s) or (None, None))[1]
    return [
        ("VIX, l'indice della paura", "^VIX", "num", f"Misura le oscillazioni attese a Wall Street. Al livello attuale indica {clima}." if clima else ""),
        ("Tasso USA a 10 anni", "^TNX", "tasso", _verso(v("^TNX"), "Sale: di solito pesa sulle Borse, soprattutto sui titoli tecnologici.",
                                                        "Scende: di solito aiuta le Borse, a meno che non rifletta timori per l'economia.", "Quasi fermo: oggi conta poco.")),
        ("Petrolio Brent", "BZ=F", "usd", _verso(v("BZ=F"), "Sale: può aiutare i titoli dell'energia, ma aumenta i costi per le altre aziende.",
                                                "Scende: può pesare sui titoli dell'energia, ma riduce i costi per le altre aziende.", "Quasi fermo: oggi conta poco.")),
        ("Euro/dollaro", "EURUSD=X", "cambio", _verso(v("EURUSD=X"), "L'euro si rafforza: può pesare su chi esporta fuori dall'Europa.",
                                                     "L'euro si indebolisce: può aiutare chi esporta fuori dall'Europa.", "Quasi fermo: oggi conta poco.")),
        ("Oro", "GC=F", "usd", _verso(v("GC=F"), "Sale: a volte è un segno di prudenza tra gli investitori.",
                                     "Scende: a volte è un segno di minore prudenza tra gli investitori.", "Quasi fermo: oggi conta poco.")),
    ]


def pagina_perche(G, quot, eventi, brief):
    L, t, e, cur = "it", G.TX.T["it"], G.e, PERCHE
    ora = G.ora_italia(G.ADESSO)
    aperta, stato = stato_milano(ora)
    val, var, _ = quot.get("yahoo:FTSEMIB.MI", (None, None, None))
    titolo = "Perché la Borsa sale o scende oggi"
    if val is None or var is None:
        cifra, frase, corta = "", "<p>I dati di Piazza Affari non sono disponibili in questo momento.</p>", ""
    else:
        testo_var, cls = G.var_pct(var, L)
        verso = _verso(var, "in rialzo", "in calo", "quasi ferma")
        corta = f"Piazza Affari {verso}: FTSE MIB {G.var_testo(var, L)} a {G.valore_fmt(val, 'punti', L)} punti."
        cifra = f'<div class="og-v">{G.valore_fmt(val, "punti", L)}<small> punti</small></div><div class="og-c {cls}">{testo_var}</div>'
        frase = f"<p><strong>{corta}</strong> {stato}</p>"
    # gli altri listini: si muove solo Milano o tutto il mondo?
    indici = [("FTSE MIB (Milano)", "FTSEMIB.MI", "ftse"), ("DAX (Francoforte)", "^GDAXI", "dax"), ("Euro Stoxx 50 (Europa)", "^STOXX50E", None),
              ("S&P 500 (New York)", "^GSPC", "sp500"), ("Nasdaq (New York)", "^IXIC", "nasdaq")]
    pagine = {s["fonte"]: G.url_oggi(L, s) for s in G.TX.OGGI}
    righe, segni = "", []
    for nome, simb, _k in indici:
        v, c, _r = quot.get("yahoo:" + simb, (None, None, None))
        if v is None:
            continue
        tv_, cl = G.var_pct(c, L)
        if simb in ("FTSEMIB.MI", "^GDAXI", "^STOXX50E") and c is not None:
            segni.append(0 if abs(c) < 0.1 else 1 if c > 0 else -1)
        link = pagine.get("yahoo:" + simb)
        righe += (f'<tr><td><strong>{f"<a href={chr(34)}{link}{chr(34)}>{e(nome)}</a>" if link else e(nome)}</strong></td>'
                  f'<td class="r">{G.valore_fmt(v, "punti", L)}</td><td class="r {cl}">{tv_}</td></tr>')
    largo = ""
    if len(segni) == 3:
        if segni == [1, 1, 1] or segni == [-1, -1, -1]:
            largo = "Milano, Francoforte e l'indice europeo vanno nella stessa direzione: di solito vuol dire che il motivo è comune (tassi, economia, politica) e non riguarda solo l'Italia."
        else:
            largo = "Le Borse europee non vanno tutte nella stessa direzione: spesso contano di più le notizie sulle singole aziende o sui singoli Paesi."
    motori = ""
    for nome, simb, unita, testo in _motori(quot):
        v, c, _r = quot.get("yahoo:" + simb, (None, None, None))
        if v is None:
            continue
        valore = G.numero(v, 2, L) + "%" if unita == "tasso" else G.numero(v, 2, L) if unita == "num" else G.valore_fmt(v, unita, L)
        tv_, cl = G.var_pct(c, L)
        colore = "" if simb in ("^VIX", "^TNX") else cl     # qui "su" non vuol dire "bene"
        motori += f'<li><div><strong>{e(nome)}</strong><span>{valore} <b class="{colore}">{tv_}</b></span></div><p>{e(testo)}</p></li>'
    notizie = scegli_notizie(G, eventi)
    box_n = (G.riquadro("Le notizie di oggi su mercati ed economia", '<div class="ff">' + "".join(G.riga_ff(n, L) for n in notizie) + "</div>",
                        (G.percorso(L, "notizie"), t["vedi_tutto"])) if notizie else "")
    primo = brief[0] if brief else None
    box_b = ""
    if primo and primo["sintesi"]:
        box_b = (f'<section class="b30"><div class="b30-k"><span class="dot"></span>{t["in30"]}<small>{t["brief_del"].format(q=e(primo["quando"]))}</small></div>'
                 f'<div class="b30-c">{G.markdown(primo["sintesi"])}</div><a class="btn" href="briefing/{primo["slug"]}.html">{t["leggi_brief"]}</a></section>')
    spiega = G.markdown("""## Perché la Borsa si muove
Il prezzo di un'azione cambia quando cambia l'equilibrio tra chi compra e chi vende. Di solito succede per uno di questi motivi:

- **Tassi e banche centrali.** Se i tassi salgono, i prestiti costano di più e i titoli di Stato rendono di più: le azioni diventano meno attraenti.
- **Risultati delle aziende.** Utili migliori o peggiori del previsto muovono subito i titoli. Conta la differenza rispetto alle attese, non solo il numero.
- **Economia e inflazione.** I dati su crescita, lavoro e prezzi cambiano le previsioni su tassi e profitti.
- **Politica e guerre.** L'incertezza spinge molti investitori a ridurre i rischi.
- **Petrolio, gas e cambi.** Incidono su costi e ricavi delle aziende.

## Perché a volte scende con una buona notizia
I mercati guardano avanti. Se una buona notizia era già attesa, è spesso già compresa nel prezzo. Quando arriva davvero, qualcuno vende.

## Attenzione alle spiegazioni facili
Nessuno può provare con certezza perché un indice si è mosso in un singolo giorno. Qui trovi i dati e le notizie della giornata: sono indizi, non una prova di causa ed effetto. Per il quadro completo leggi la guida [Cos'è il FTSE MIB](guide/%s).
""" % G.GD.PER_NOME["ftse-mib"]["file"])
    faq = [("Perché la Borsa di Milano si muove insieme a Wall Street?", "Molti investitori operano su entrambe e reagiscono alle stesse notizie su tassi ed economia. Quando New York apre, alle 15:30 italiane, anche Milano spesso cambia passo."),
           ("A che ora apre e chiude la Borsa di Milano?", "La contrattazione continua va dalle 9:00 alle 17:30 circa, dal lunedì al venerdì, esclusi i giorni di chiusura del calendario ufficiale."),
           ("Se la Borsa scende devo vendere?", "Non diamo consigli di investimento. Un calo di un giorno dice poco sul lungo periodo: per una decisione che riguarda i tuoi soldi parla con un consulente abilitato.")]
    faq_h = "".join(f"<h3>{e(d)}</h3><p>{e(r)}</p>" for d, r in faq)
    agg = t["oggi_agg"].format(data=G.data_lunga(G.ADESSO, L), ora=G.orario(G.ADESSO))
    corpo = f"""<main class="wrap">
  <p class="crumb"><a href="{G.percorso(L, "home")}">{t["home"]}</a> / <a href="{G.percorso(L, "oggi")}">{t["oggi_t"]}</a></p>
  {G.intestazione(titolo, agg)}
  <div class="layout">
    <div class="col">
      <section class="card oggi-hero">{cifra}{frase}</section>
      {G.condividi(L, cur, f"{titolo} · {G.C.NOME_SITO}")}
      {box_n}
      {box_b}
      {G.annuncio("alto", L)}
      <section class="card"><h2 class="h">Cinque indizi da guardare</h2><ul class="drv">{motori or "<li>Dati non disponibili in questo momento.</li>"}</ul></section>
      <article class="doc">{spiega}</article>
      {G.riquadro(t["oggi_faq"], f'<div class="doc">{faq_h}</div>')}
      {G.box_telegram(L)}
      {G.box_guide(cur, ["ftse-mib", "wall-street", "tassi-bce"], "Per capire meglio")}
      {G.annuncio("basso", L)}
    </div>
    <aside class="side">
      <section class="card"><h2 class="h">Solo Milano o tutte le Borse?</h2><table class="cr">{righe}</table><p class="note">{largo}</p></section>
      {G.riquadro(t["sessioni"], G.sessioni(L), (CALENDARIO, "Calendario " + str(ANNO)), t["sessioni_sub"])}
      {G.annuncio("laterale", L)}
    </aside>
  </div>
</main>{G.faq_jsonld(faq)}"""
    descr = (corta + " " if corta else "") + "Le notizie, i tassi e gli indizi per capire perché la Borsa si muove oggi, in parole semplici."
    return G.pagina(L, cur, titolo, corpo, descr, attiva="oggi")


def pagina_calendario(G):
    L, t, e, cur = "it", G.TX.T["it"], G.e, CALENDARIO
    oggi = G.ora_italia(G.ADESSO).date()
    titolo = f"Calendario Borsa {ANNO}: quando è chiusa"

    def cella(g, chiuse, ridotte):
        if g in chiuse:
            return f'<strong class="down">Chiusa</strong><br><small>{e(chiuse[g])}</small>'
        if g in ridotte:
            return f'<strong>Seduta ridotta</strong><br><small>{e(ridotte[g])}</small>'
        return '<span class="up">Aperta</span>'

    giorni = sorted(g for g in {*MILANO, *NEWYORK, *RIDOTTE_MI, *RIDOTTE_NY} if g.year == ANNO)
    righe = "".join(f'<tr><td><strong>{_data(G, g)}</strong></td><td>{cella(g, MILANO, RIDOTTE_MI)}</td><td>{cella(g, NEWYORK, RIDOTTE_NY)}</td></tr>' for g in giorni)

    def prossima(chiuse):
        g = min((x for x in chiuse if x >= oggi), default=None)
        return f"{_data(G, g, True)} ({chiuse[g]})" if g else "nessuna in calendario"

    breve = (f"Nel {ANNO} la Borsa di Milano è chiusa, oltre a sabati e domeniche, solo tre giorni: venerdì 1° gennaio, venerdì 26 marzo (Venerdì Santo) "
             "e lunedì 29 marzo (Lunedì dell'Angelo). Il 24 e il 31 dicembre la seduta è ridotta. Wall Street chiude 10 giorni.")
    testo = G.markdown(f"""## Feste italiane in cui la Borsa è aperta
Piazza Affari non segue tutte le feste nazionali. Nel {ANNO} si lavora normalmente anche:

- mercoledì 6 gennaio (Epifania);
- mercoledì 2 giugno (Festa della Repubblica);
- lunedì 1° novembre (Ognissanti);
- mercoledì 8 dicembre (Immacolata).

Il 25 aprile, il 1° maggio, il 15 agosto e il 25 dicembre {ANNO} cadono di sabato o di domenica, quindi la Borsa è chiusa comunque.

## Orari in ora italiana
| Borsa | Apre | Chiude |
|---|---|---|
| Milano | 9:00 | 17:30 |
| New York | 15:30 | 22:00 |

Per alcuni giorni l'anno New York apre e chiude **un'ora prima** per noi (14:30-21:00), perché gli Stati Uniti cambiano l'ora in date diverse: nel {ANNO} succede dal 15 al 25 marzo e dal 1° al 5 novembre.

Venerdì 26 novembre New York chiude alle 13:00 locali, le 19:00 in Italia.

## Fonti
Date prese dai calendari ufficiali di [Borsa Italiana]({FONTE_MI}) e del [NYSE]({FONTE_NY}), controllati il 30 dicembre 2026. Le Borse possono cambiarle: prima di un'operazione importante verifica sul sito ufficiale.
""")
    faq = [(f"La Borsa è aperta il 2 giugno {ANNO}?", "Sì. Il 2 giugno è festa nazionale, ma non è tra i giorni di chiusura di Borsa Italiana: Piazza Affari è aperta."),
           (f"La Borsa è aperta il 24 dicembre {ANNO}?", "Milano è aperta con seduta ridotta e chiude a metà giornata. New York invece è chiusa, perché il Natale cade di sabato e la chiusura è anticipata al venerdì."),
           (f"Quando è chiusa la Borsa a Pasqua {ANNO}?", "Milano è chiusa venerdì 26 e lunedì 29 marzo. New York è chiusa solo venerdì 26 marzo e riapre lunedì 29."),
           ("Quando la Borsa è chiusa posso scambiare Bitcoin?", "Sì. Le criptovalute si scambiano 24 ore su 24, tutti i giorni, feste comprese.")]
    faq_h = "".join(f"<h3>{e(d)}</h3><p>{e(r)}</p>" for d, r in faq)
    corpo = f"""<main class="wrap narrow guida">
  <p class="crumb"><a href="{G.percorso(L, "home")}">{t["home"]}</a> / <a href="{G.percorso(L, "oggi")}">{t["oggi_t"]}</a></p>
  <h1 class="pt">{titolo}</h1>
  <section class="card risp"><strong>In breve</strong><p>{breve}</p></section>
  <section class="card"><h2 class="h">Prossime chiusure</h2><ul class="drv"><li><div><strong>Milano</strong><span>{e(prossima(MILANO))}</span></div></li>
  <li><div><strong>New York</strong><span>{e(prossima(NEWYORK))}</span></div></li></ul></section>
  <section class="card"><h2 class="h">Chiusure {ANNO}: Milano e New York</h2><div class="tab"><table class="cr full cal"><thead><tr><th>Giorno</th><th>Milano</th><th>New York</th></tr></thead><tbody>{righe}</tbody></table></div>
  <p class="note">In tabella solo i giorni feriali. Sabati e domeniche le Borse sono sempre chiuse.</p></section>
  {G.annuncio("alto", L)}
  <article class="doc">{testo}</article>
  {G.riquadro(t["oggi_faq"], f'<div class="doc">{faq_h}</div>')}
  {G.condividi(L, cur, titolo)}
  <p><a class="btn" href="{PERCHE}">Perché la Borsa sale o scende oggi</a></p>
  {G.box_telegram(L)}
  {G.box_guide(cur, ["ftse-mib", "wall-street", "etf"], "Per capire meglio")}
  {G.annuncio("basso", L)}
</main>{G.faq_jsonld(faq)}"""
    return G.pagina(L, cur, titolo, corpo, re.sub(r"\s+", " ", f"Giorni di chiusura della Borsa di Milano e di Wall Street nel {ANNO}, sedute ridotte e orari in ora italiana. Date dai calendari ufficiali."), attiva="oggi")
