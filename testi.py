"""Tutti i testi del sito, in italiano e inglese. Per aggiungere una lingua, copia un blocco e traducilo."""
import config_sito as C

# Percorso di ogni pagina per lingua (l'italiano sta nella radice, l'inglese in /en/)
CARTELLA = {"it": "", "en": "en/"}
PAGINE = {
    "home": {"it": "index.html", "en": "index.html"},
    "mercati": {"it": "mercati.html", "en": "markets.html"},
    "notizie": {"it": "notizie.html", "en": "news.html"},
    "briefing": {"it": "briefing/index.html", "en": "briefing/index.html"},
    "chi": {"it": "chi-siamo.html", "en": "about.html"},
    "legali": {"it": "note-legali.html", "en": "legal.html"},
    "privacy": {"it": "privacy.html", "en": "privacy.html"},
    "404": {"it": "404.html", "en": "404.html"},
}

MESI = {"it": "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split(),
        "en": "January February March April May June July August September October November December".split()}
GIORNI = {"it": "lunedì martedì mercoledì giovedì venerdì sabato domenica".split(),
          "en": "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()}

CATEGORIE = {
    "it": {"Borsa & Mercati": "Borsa", "Banche centrali & Tassi": "Tassi", "Macro & Economia": "Economia",
           "Crypto": "Crypto", "Energia & Materie prime": "Energia", "Aziende & Tech": "Aziende",
           "Geopolitica & Conflitti": "Geopolitica", "Politica & Stati": "Politica",
           "Disastri & Emergenze": "Emergenze", "Altro": "Altro"},
    "en": {"Borsa & Mercati": "Markets", "Banche centrali & Tassi": "Rates", "Macro & Economia": "Economy",
           "Crypto": "Crypto", "Energia & Materie prime": "Energy", "Aziende & Tech": "Business",
           "Geopolitica & Conflitti": "Geopolitics", "Politica & Stati": "Politics",
           "Disastri & Emergenze": "Emergencies", "Altro": "Other"},
}
# Icona e colore di riserva quando la notizia non ha immagine
ICONE = {"Borsa & Mercati": ("📈", "blu"), "Banche centrali & Tassi": ("🏦", "blu"), "Macro & Economia": ("💶", "blu"),
         "Crypto": ("₿", "oro"), "Energia & Materie prime": ("🛢️", "arancio"), "Aziende & Tech": ("💡", "viola"),
         "Geopolitica & Conflitti": ("🌍", "rosso"), "Politica & Stati": ("🏛️", "verde"),
         "Disastri & Emergenze": ("⚠️", "rosso"), "Altro": ("📰", "grigio")}

SEZIONI = [
    ({"it": ("Mercati ed economia", "Borsa, banche centrali, tassi, inflazione, energia"),
      "en": ("Markets & economy", "Stocks, central banks, rates, inflation, energy")},
     ["Borsa & Mercati", "Banche centrali & Tassi", "Macro & Economia", "Energia & Materie prime", "Aziende & Tech"]),
    ({"it": ("Crypto", "Bitcoin, Ethereum e il mondo delle criptovalute"),
      "en": ("Crypto", "Bitcoin, Ethereum and the world of digital assets")}, ["Crypto"]),
    ({"it": ("Mondo", "Geopolitica, governi, conflitti ed emergenze"),
      "en": ("World", "Geopolitics, governments, conflicts and emergencies")},
     ["Geopolitica & Conflitti", "Politica & Stati", "Disastri & Emergenze"]),
]

T = {
    "it": {
        "lang_nome": "Italiano", "locale": "it",
        "sottotitolo": "Mercati, economia, crypto e mondo: cosa conta adesso, in parole semplici",
        "descrizione": "Le notizie più importanti su borsa, economia, criptovalute e geopolitica, aggiornate ogni 30 minuti, con briefing quotidiani in italiano.",
        "nav": {"home": "Home", "mercati": "Mercati", "notizie": "Notizie", "briefing": "Briefing", "chi": "Chi siamo"},
        "hero": "Cosa sta succedendo adesso", "aggiornato": "Aggiornato {data} alle {ora}",
        "in30": "In 30 secondi", "brief_del": "Briefing del {q}", "leggi_brief": "Leggi il briefing completo →",
        "primo_piano": "In primo piano",
        "tg_btn": "Seguici su Telegram", "tg_t": "Il briefing arriva su Telegram",
        "tg_txt": "Tre volte al giorno (8:00 · 13:00 · 19:00) le notizie che contano su mercati, economia, crypto e mondo, direttamente sul telefono. Gratis.",
        "tg_cta": "Unisciti al canale",
        "top": "Le notizie che contano", "top_sub": "Ordinate per importanza e per numero di testate che ne parlano",
        "riportata": "riportata da {n} testate", "tutte": "Tutte le ultime notizie →", "nessuna": "Nessuna notizia rilevante al momento.",
        "trad": "Traduzione automatica dall'originale",
        "mercati_t": "Mercati in tempo reale", "mercati_sub": "Indici, materie prime, valute e obbligazioni",
        "vai_mercati": "Heatmap, calendario e crypto →",
        "crypto_t": "Criptovalute", "crypto_note": "Variazione nelle ultime 24 ore. Dati: CoinGecko, alternative.me",
        "fg_t": "Umore del mercato crypto", "fg_30": "Ultimi 30 giorni",
        "fg": {"Extreme Fear": "Paura estrema", "Fear": "Paura", "Neutral": "Neutrale", "Greed": "Avidità", "Extreme Greed": "Avidità estrema"},
        "fg_ass": ("Paura", "Avidità"),
        "ultimi_brief": "Ultimi briefing", "archivio_brief": "Archivio briefing →", "nessun_brief": "Il primo briefing arriva a breve.",
        "ad": "Spazio pubblicitario", "ad_lbl": "Pubblicità",
        "pag_mercati": "Mercati", "pag_mercati_sub": "Il quadro dei mercati in un colpo d'occhio: borsa, materie prime, valute, criptovalute e agenda economica.",
        "heatmap": "Mappa di calore S&P 500", "heatmap_sub": "Ogni riquadro è un'azienda: grandezza = valore in borsa, colore = variazione di oggi",
        "overview": "Panoramica", "calendario": "Calendario economico", "calendario_sub": "Dati macro e appuntamenti delle banche centrali",
        "movers": "Le crypto che si muovono di più", "movers_sub": "Migliori e peggiori nelle ultime 24 ore tra le 50 più grandi",
        "tab_crypto": "Le 20 criptovalute principali",
        "col": {"nome": "Nome", "prezzo": "Prezzo", "h24": "24h", "d7": "7 giorni", "cap": "Capitalizzazione", "graf": "Ultimi 7 giorni"},
        "ultime": "Ultime notizie", "ultime_sub": "Le notizie più recenti da tutte le fonti, aggiornate ogni 30 minuti. Clicca un titolo per leggere l'articolo sulla testata originale.",
        "brief_t": "Briefing", "brief_sub": "Tre volte al giorno (8:00, 13:00, 19:00, ora italiana) un riepilogo di ciò che conta su mercati, economia, crypto e mondo.",
        "prec": "← Briefing precedente", "succ": "Briefing successivo →", "home": "Home",
        "ai_nota": "Redatto con l'aiuto dell'intelligenza artificiale a partire da fonti pubbliche citate nel testo. Non è consulenza finanziaria.",
        "foot_sito": "Il sito", "foot_fonti": "Fonti dei dati", "chi_l": "Chi siamo e metodo", "legali_l": "Note legali e disclaimer", "privacy_l": "Privacy e cookie",
        "fonti_txt": "Titoli, immagini e link appartengono alle testate originali",
        "disc": "Le informazioni pubblicate hanno scopo esclusivamente informativo e non costituiscono consulenza finanziaria, raccomandazione o sollecitazione all'investimento. I briefing e le traduzioni sono prodotti con l'aiuto dell'intelligenza artificiale e possono contenere errori: verifica sempre sulle fonti originali.",
        "imp": {"h": "Impatto alto", "m": "Impatto medio", "l": "Impatto basso"}, "imp_t": "Impatto", "imp_s": {"h": "Alto", "m": "Medio", "l": "Basso"},
        "n_testate": "{n} testate", "fonti_n": "{n} notizie da {f} fonti",
        "flusso": "Flusso in tempo reale", "flusso_sub": "Le ultime notizie man mano che escono, con l'impatto stimato sui mercati",
        "vedi_tutto": "Vedi tutto ›", "altre_top": "Altre notizie importanti", "grafico": "Andamento dei mercati",
        "riprese": "Le più riprese", "riprese_sub": "Le storie di cui parlano più testate",
        "temi": "Di cosa si parla", "temi_sub": "Notizie delle ultime 24 ore per tema",
        "sessioni": "Borse aperte adesso", "sessioni_sub": "Orari di contrattazione in ora italiana; festività non considerate",
        "cross": "Cambi incrociati", "cross_sub": "Quanto vale una valuta rispetto alle altre",
        "cerca": "Cerca nei titoli…", "tutte_cat": "Tutte", "risultati": "{n} notizie", "nessun_ris": "Nessuna notizia con questi filtri.",
        "ora_tz": "ora italiana", "non_trovata": "Pagina non trovata", "non_trovata_txt": "La pagina che cerchi non esiste. [Torna alla home](index.html)",
    },
    "en": {
        "lang_nome": "English", "locale": "en",
        "sottotitolo": "Markets, economy, crypto and the world: what matters now, in plain words",
        "descrizione": "The most important news on stocks, the economy, crypto and geopolitics, updated every 30 minutes, with daily briefings.",
        "nav": {"home": "Home", "mercati": "Markets", "notizie": "News", "briefing": "Briefings", "chi": "About"},
        "hero": "What's happening right now", "aggiornato": "Updated {data} at {ora} CET",
        "in30": "In 30 seconds", "brief_del": "Briefing of {q}", "leggi_brief": "Read the full briefing →",
        "primo_piano": "Top headlines",
        "tg_btn": "Follow on Telegram", "tg_t": "Get the briefing on Telegram",
        "tg_txt": "Three times a day (8:00 · 13:00 · 19:00 CET) the stories that matter in markets, the economy, crypto and the world, straight to your phone. Free (posts in Italian).",
        "tg_cta": "Join the channel",
        "top": "Top stories", "top_sub": "Ranked by importance and by how many outlets are covering them",
        "riportata": "reported by {n} outlets", "tutte": "All the latest news →", "nessuna": "No major stories right now.",
        "trad": "Machine-translated from the original",
        "mercati_t": "Live markets", "mercati_sub": "Indices, commodities, currencies and bonds",
        "vai_mercati": "Heatmap, calendar and crypto →",
        "crypto_t": "Cryptocurrencies", "crypto_note": "Change over the last 24 hours. Data: CoinGecko, alternative.me",
        "fg_t": "Crypto market mood", "fg_30": "Last 30 days",
        "fg": {"Extreme Fear": "Extreme fear", "Fear": "Fear", "Neutral": "Neutral", "Greed": "Greed", "Extreme Greed": "Extreme greed"},
        "fg_ass": ("Fear", "Greed"),
        "ultimi_brief": "Latest briefings", "archivio_brief": "Briefing archive →", "nessun_brief": "The first English briefing is coming soon.",
        "ad": "Advertisement", "ad_lbl": "Advertisement",
        "pag_mercati": "Markets", "pag_mercati_sub": "The markets at a glance: stocks, commodities, currencies, crypto and the economic calendar.",
        "heatmap": "S&P 500 heatmap", "heatmap_sub": "Each tile is a company: size = market value, colour = today's change",
        "overview": "Overview", "calendario": "Economic calendar", "calendario_sub": "Macro data releases and central bank meetings",
        "movers": "Biggest crypto movers", "movers_sub": "Best and worst over the last 24 hours among the top 50",
        "tab_crypto": "Top 20 cryptocurrencies",
        "col": {"nome": "Name", "prezzo": "Price", "h24": "24h", "d7": "7 days", "cap": "Market cap", "graf": "Last 7 days"},
        "ultime": "Latest news", "ultime_sub": "The most recent stories from all our sources, updated every 30 minutes. Click a headline to read it on the original outlet.",
        "brief_t": "Briefings", "brief_sub": "Three times a day (8:00, 13:00, 19:00 CET) a roundup of what matters in markets, the economy, crypto and the world.",
        "prec": "← Previous briefing", "succ": "Next briefing →", "home": "Home",
        "ai_nota": "Written with the help of artificial intelligence from public sources cited in the text. Not financial advice.",
        "foot_sito": "The site", "foot_fonti": "Data sources", "chi_l": "About & method", "legali_l": "Legal notice & disclaimer", "privacy_l": "Privacy & cookies",
        "fonti_txt": "Headlines, images and links belong to the original outlets",
        "disc": "Information on this site is for informational purposes only and does not constitute financial advice, a recommendation or a solicitation to invest. Briefings and translations are produced with the help of artificial intelligence and may contain errors: always check the original sources.",
        "imp": {"h": "High impact", "m": "Medium impact", "l": "Low impact"}, "imp_t": "Impact", "imp_s": {"h": "High", "m": "Medium", "l": "Low"},
        "n_testate": "{n} outlets", "fonti_n": "{n} stories from {f} sources",
        "flusso": "Live news feed", "flusso_sub": "The latest stories as they break, with their estimated market impact",
        "vedi_tutto": "See all ›", "altre_top": "More top stories", "grafico": "Market chart",
        "riprese": "Most covered", "riprese_sub": "The stories most outlets are reporting",
        "temi": "What the news is about", "temi_sub": "Stories from the last 24 hours by topic",
        "sessioni": "Market hours", "sessioni_sub": "Trading hours in CET; public holidays not included",
        "cross": "Currency cross rates", "cross_sub": "What each currency is worth against the others",
        "cerca": "Search headlines…", "tutte_cat": "All", "risultati": "{n} stories", "nessun_ris": "No stories match these filters.",
        "ora_tz": "CET", "non_trovata": "Page not found", "non_trovata_txt": "The page you are looking for does not exist. [Back to home](index.html)",
    },
}

STATICHE = {
    "chi": {
        "it": ("Chi siamo e metodo", f"""{C.NOME_SITO} raccoglie ogni 30 minuti le notizie di decine di testate internazionali e italiane, istituzioni (BCE, Federal Reserve, SEC) e fonti di dati pubbliche, e le ordina per importanza.

## Come scegliamo le notizie
- Le notizie che parlano dello **stesso evento** vengono raggruppate: più testate ne parlano, più l'evento sale in classifica.
- Ogni notizia viene assegnata a un tema (borsa, tassi, economia, crypto, energia, aziende, geopolitica, politica, emergenze).
- Un sistema automatico assegna un punteggio di importanza in base al titolo, alla fonte e a quanto è recente.

## Briefing e traduzioni
Tre volte al giorno pubblichiamo un riepilogo redatto con l'aiuto dell'intelligenza artificiale, con i link alle fonti originali. I titoli in altre lingue sono tradotti automaticamente e segnalati con il simbolo 🌐.

## Cosa non facciamo
Non diamo consigli di investimento. Non riproduciamo gli articoli: mostriamo titolo, miniatura e link alla testata originale, che resta l'unica titolare dei contenuti.

## Contatti
Per segnalazioni, correzioni o richieste di rimozione: {C.EMAIL_CONTATTO}
"""),
        "en": ("About & method", f"""{C.NOME_SITO} collects news from dozens of international and Italian outlets, institutions (ECB, Federal Reserve, SEC) and public data sources every 30 minutes, and ranks it by importance.

## How we pick the news
- Stories about the **same event** are grouped together: the more outlets cover it, the higher it ranks.
- Each story is assigned a topic (markets, rates, economy, crypto, energy, business, geopolitics, politics, emergencies).
- An automated system scores importance based on the headline, the source and how recent it is.

## Briefings and translations
Three times a day we publish a roundup written with the help of artificial intelligence, linking to the original sources. Headlines in other languages are machine-translated and marked with 🌐.

## What we don't do
We don't give investment advice. We don't republish articles: we show the headline, a thumbnail and a link to the original outlet, which remains the sole owner of the content.

## Contact
For reports, corrections or removal requests: {C.EMAIL_CONTATTO}
"""),
    },
    "legali": {
        "it": ("Note legali e disclaimer", f"""## Titolare del sito
{C.TITOLARE} — contatto: {C.EMAIL_CONTATTO}

## Natura delle informazioni
I contenuti di {C.NOME_SITO} hanno finalità esclusivamente informativa. Non costituiscono consulenza finanziaria, legale o fiscale, né raccomandazione, offerta o sollecitazione all'acquisto o alla vendita di strumenti finanziari o cripto-attività. Investire comporta il rischio di perdere il capitale. Prima di qualsiasi decisione rivolgiti a un consulente abilitato.

## Dati e notizie di terzi
Titoli, immagini e link appartengono alle rispettive testate. I dati di mercato possono essere in ritardo o contenere errori. Briefing e traduzioni sono prodotti con l'aiuto dell'intelligenza artificiale e possono contenere imprecisioni: fa sempre fede la fonte originale.

## Segnalazioni e rimozione
Se sei titolare di un contenuto e desideri che non venga più mostrato, scrivi a {C.EMAIL_CONTATTO}: provvederemo alla rimozione.
"""),
        "en": ("Legal notice & disclaimer", f"""## Site owner
{C.TITOLARE} — contact: {C.EMAIL_CONTATTO}

## Nature of the information
Content on {C.NOME_SITO} is for informational purposes only. It does not constitute financial, legal or tax advice, nor a recommendation, offer or solicitation to buy or sell financial instruments or crypto-assets. Investing involves the risk of losing capital. Consult a licensed adviser before making any decision.

## Third-party data and news
Headlines, images and links belong to their respective outlets. Market data may be delayed or contain errors. Briefings and translations are produced with the help of artificial intelligence and may be inaccurate: the original source always prevails.

## Reports and removal
If you own content and would like it no longer shown, write to {C.EMAIL_CONTATTO} and we will remove it.
"""),
    },
    "privacy": {
        "it": ("Privacy e cookie", f"""*Bozza da completare e verificare con un professionista prima della pubblicazione.*

## Titolare del trattamento
{C.TITOLARE} — {C.EMAIL_CONTATTO}

## Dati raccolti
Il sito non richiede registrazione e non raccoglie direttamente dati personali. I dati tecnici di navigazione (indirizzo IP, browser) sono trattati dal fornitore di hosting per il funzionamento e la sicurezza del sito.

## Cookie e servizi di terze parti
- **Pubblicità — Google AdSense**: Google e i suoi partner possono usare cookie per mostrare annunci, anche personalizzati, solo dopo il tuo consenso raccolto tramite il banner. Informazioni: https://policies.google.com/technologies/ads
- **Grafici di mercato — TradingView**: i widget dei mercati sono forniti da TradingView, che può trattare dati tecnici di navigazione. Informazioni: https://www.tradingview.com/privacy-policy/
- **Immagini delle notizie**: le miniature sono caricate direttamente dai siti delle testate, che ricevono i dati tecnici della richiesta (senza l'indirizzo della pagina di provenienza).

## I tuoi diritti
Puoi chiedere accesso, rettifica, cancellazione, limitazione e opposizione al trattamento scrivendo a {C.EMAIL_CONTATTO}, e proporre reclamo al Garante per la protezione dei dati personali (www.garanteprivacy.it).
"""),
        "en": ("Privacy & cookies", f"""*Draft: complete it and have it checked by a professional before publishing.*

## Data controller
{C.TITOLARE} — {C.EMAIL_CONTATTO}

## Data collected
The site requires no registration and does not directly collect personal data. Technical browsing data (IP address, browser) is processed by the hosting provider to run and secure the site.

## Cookies and third-party services
- **Advertising — Google AdSense**: Google and its partners may use cookies to show ads, including personalised ads, only after your consent is collected through the banner. More: https://policies.google.com/technologies/ads
- **Market charts — TradingView**: market widgets are provided by TradingView, which may process technical browsing data. More: https://www.tradingview.com/privacy-policy/
- **News images**: thumbnails are loaded directly from the outlets' websites, which receive the technical data of the request (without the referring page address).

## Your rights
You can request access, rectification, erasure, restriction and objection by writing to {C.EMAIL_CONTATTO}, and lodge a complaint with the Italian Data Protection Authority (www.garanteprivacy.it).
"""),
    },
}
