"""Tutti i testi del sito, in italiano e inglese. Per aggiungere una lingua, copia un blocco e traducilo."""
import config_sito as C

_SOCIAL = "\n".join(f"- [{n}]({u})" for n, u in {**({"Telegram": f"https://t.me/{C.TELEGRAM}"} if C.TELEGRAM else {}), **C.SOCIAL}.items())

# Righe della privacy sul contatore di visite: compaiono solo se il contatore è attivo
_STAT = {
    "it": """- **Statistiche — GoatCounter**: contiamo le visite in forma aggregata, senza cookie e senza identificare chi visita il sito. Informazioni: https://www.goatcounter.com/help/privacy
""",
    "en": """- **Statistics — GoatCounter**: we count visits in aggregate, without cookies and without identifying visitors. More: https://www.goatcounter.com/help/privacy
""",
} if getattr(C, "GOATCOUNTER", "") else {"it": "", "en": ""}

# Percorso di ogni pagina per lingua (l'italiano sta nella radice, l'inglese in /en/)
CARTELLA = {"it": "", "en": "en/"}
PAGINE = {
    "home": {"it": "index.html", "en": "index.html"},
    "mercati": {"it": "mercati.html", "en": "markets.html"},
    "oggi": {"it": "quotazioni-oggi.html", "en": "prices-today.html"},
    "notizie": {"it": "notizie.html", "en": "news.html"},
    "briefing": {"it": "briefing/index.html", "en": "briefing/index.html"},
    "chi": {"it": "chi-siamo.html", "en": "about.html"},
    "guide": {"it": "guide/index.html", "en": "index.html"},   # guide solo in italiano
    "calcolatori": {"it": "calcolatori.html", "en": "index.html"},   # solo in italiano
    "widget": {"it": "widget.html", "en": "widget.html"},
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

# Pagine "… oggi", pensate per le ricerche più frequenti su Google.
# fonte: "crypto:<id CoinGecko>" oppure "yahoo:<simbolo>" (vedi config.MERCATI); tv: simbolo TradingView per il grafico.
# unita: come mostrare il valore ("usd", "punti", "cambio"). parole: per scegliere le notizie collegate.
OGGI = [
    {"k": "bitcoin", "fonte": "crypto:bitcoin", "tv": "BITSTAMP:BTCUSD", "unita": "usd",
     "parole": ["bitcoin", "btc", "crypto", "cripto"],
     "it": {"file": "prezzo-bitcoin-oggi.html", "nome": "Bitcoin", "h1": "Prezzo del Bitcoin oggi in euro",
            "descr": "Quanto vale il Bitcoin oggi in euro e in dollari: prezzo aggiornato ogni 30 minuti, variazione nelle 24 ore, grafico e notizie.",
            "faq": [("Si può comprare meno di un Bitcoin?", "Sì. Un Bitcoin si divide in 100 milioni di parti, chiamate satoshi, quindi se ne può avere anche una piccola frazione. Le piattaforme possono fissare un importo minimo e chiedono commissioni."),
                    ("Da cosa dipende il prezzo del Bitcoin?", "Dall'incontro tra domanda e offerta sugli exchange di tutto il mondo. Lo influenzano i flussi degli ETF, le decisioni delle banche centrali sui tassi, le notizie sulle regole e l'umore degli investitori, misurato ad esempio dall'indice Fear & Greed."),
                    ("Il mercato del Bitcoin chiude mai?", "No: le criptovalute si scambiano 24 ore su 24, 7 giorni su 7, anche nei fine settimana e nei festivi. Per questo la variazione si misura sulle ultime 24 ore.")]},
     "en": {"file": "bitcoin-price-today.html", "nome": "Bitcoin", "h1": "Bitcoin price today",
            "descr": "What Bitcoin is worth today in US dollars: price updated every 30 minutes, 24-hour change, chart and news.",
            "faq": [("What drives the price of Bitcoin?", "Supply and demand on exchanges around the world. ETF flows, central bank interest-rate decisions, regulatory news and investor mood, measured for example by the Fear & Greed index, all play a part."),
                    ("Does the Bitcoin market ever close?", "No: crypto trades 24 hours a day, 7 days a week, including weekends and holidays. That is why the change is measured over the last 24 hours.")]}},
    {"k": "ethereum", "fonte": "crypto:ethereum", "tv": "BITSTAMP:ETHUSD", "unita": "usd",
     "parole": ["ethereum", "ether", "eth"],
     "it": {"file": "prezzo-ethereum-oggi.html", "nome": "Ethereum", "h1": "Prezzo di Ethereum oggi",
            "descr": "Quanto vale Ethereum (ETH) oggi in dollari: prezzo aggiornato ogni 30 minuti, variazione, grafico e notizie.",
            "faq": [("Che differenza c'è tra Ethereum ed Ether?", "Ethereum è la rete (blockchain) su cui funzionano applicazioni e smart contract; Ether (ETH) è la criptovaluta usata per pagare le operazioni sulla rete. Il prezzo indicato è quello dell'Ether in dollari."),
                    ("Perché Ethereum si muove spesso insieme al Bitcoin?", "Il Bitcoin è la criptovaluta più grande e orienta l'umore dell'intero mercato: quando sale o scende con forza, Ethereum e le altre crypto tendono a seguirlo, spesso con oscillazioni più ampie.")]},
     "en": {"file": "ethereum-price-today.html", "nome": "Ethereum", "h1": "Ethereum price today",
            "descr": "What Ethereum (ETH) is worth today in US dollars: price updated every 30 minutes, change, chart and news.",
            "faq": [("What is the difference between Ethereum and Ether?", "Ethereum is the network (blockchain) that runs applications and smart contracts; Ether (ETH) is the cryptocurrency used to pay for transactions on it. The price shown is Ether in US dollars."),
                    ("Why does Ethereum often move with Bitcoin?", "Bitcoin is the largest cryptocurrency and sets the mood for the whole market: when it rises or falls sharply, Ethereum and other coins tend to follow, often with bigger swings.")]}},
    {"k": "ftsemib", "fonte": "yahoo:FTSEMIB.MI", "tv": "INDEX:FTSEMIB", "unita": "punti",
     "parole": ["ftse mib", "ftse", "piazza affari", "borsa di milano", "milan", "milano", "btp", "spread"],
     "it": {"file": "ftse-mib-oggi.html", "nome": "FTSE MIB", "h1": "FTSE MIB oggi: la Borsa di Milano",
            "descr": "Come va oggi Piazza Affari: FTSE MIB aggiornato ogni 30 minuti, variazione rispetto alla chiusura, grafico e notizie.",
            "faq": [("Che cos'è il FTSE MIB?", "È il principale indice della Borsa di Milano: raccoglie le 40 società italiane più grandi e più scambiate, tra cui banche, energetiche e industriali."),
                    ("A che ora è aperta Piazza Affari?", "Le contrattazioni continue vanno dalle 9:00 alle 17:30 (ora italiana), dal lunedì al venerdì, esclusi i giorni di chiusura della borsa. Fuori orario il valore mostrato è quello dell'ultima chiusura.")]},
     "en": {"file": "ftse-mib-today.html", "nome": "FTSE MIB", "h1": "FTSE MIB today: the Milan stock exchange",
            "descr": "How the Milan stock market is doing today: FTSE MIB updated every 30 minutes, change from the previous close, chart and news.",
            "faq": [("What is the FTSE MIB?", "It is the benchmark index of the Milan stock exchange, made up of the 40 largest and most traded Italian companies, including banks, energy and industrial groups."),
                    ("When is the Milan stock exchange open?", "Continuous trading runs from 9:00 to 17:30 CET, Monday to Friday, except on exchange holidays. Outside those hours the value shown is the last close.")]}},
    {"k": "sp500", "fonte": "yahoo:^GSPC", "tv": "FOREXCOM:SPXUSD", "unita": "punti",
     "parole": ["s&p", "wall street", "nasdaq", "dow", "stocks", "nyse"],
     "it": {"file": "wall-street-oggi.html", "nome": "S&P 500", "h1": "Wall Street oggi: l'indice S&P 500",
            "descr": "Come va oggi Wall Street: S&P 500 aggiornato ogni 30 minuti, Nasdaq e Dow Jones, grafico e notizie dalla borsa americana.",
            "faq": [("Che cos'è l'S&P 500?", "È l'indice delle 500 maggiori società quotate negli Stati Uniti ed è il riferimento principale per misurare l'andamento di Wall Street."),
                    ("A che ora apre Wall Street in Italia?", "La borsa di New York è aperta dalle 15:30 alle 22:00 ora italiana (dalle 9:30 alle 16:00 a New York). Per qualche settimana all'anno, quando l'ora legale cambia in date diverse tra Europa e Stati Uniti, l'orario italiano si sposta di un'ora.")]},
     "en": {"file": "sp-500-today.html", "nome": "S&P 500", "h1": "S&P 500 today: Wall Street live",
            "descr": "How Wall Street is doing today: S&P 500 updated every 30 minutes, plus Nasdaq and Dow Jones, chart and US market news.",
            "faq": [("What is the S&P 500?", "It is the index of the 500 largest companies listed in the United States and the main benchmark for how Wall Street is performing."),
                    ("When is Wall Street open?", "The New York Stock Exchange trades from 9:30 to 16:00 New York time (15:30 to 22:00 CET), Monday to Friday, except on US market holidays.")]}},
    {"k": "oro", "fonte": "yahoo:GC=F", "tv": "TVC:GOLD", "unita": "usd",
     "parole": ["gold", "oro", "precious", "preziosi"],
     "it": {"file": "prezzo-oro-oggi.html", "nome": "Oro", "h1": "Prezzo dell'oro oggi al grammo in euro",
            "descr": "Quanto vale l'oro oggi al grammo in euro (24, 18 e 14 carati) e in dollari all'oncia: quotazione aggiornata ogni 30 minuti, calcolatore, grafico e notizie.",
            "faq": [("Quanto vale un grammo d'oro a 18 carati?", "L'oro 18 carati (750) contiene il 75% di oro puro: il metallo vale quindi tre quarti del prezzo dell'oro puro al grammo. La tabella in questa pagina mostra il valore aggiornato in euro."),
                    ("Quanto viene pagato l'oro usato?", "Meno del valore indicato qui: un compro oro valuta peso e carati e trattiene un margine, che cambia da negozio a negozio. Il valore del metallo serve per confrontare le offerte."),
                    ("Perché il prezzo dell'oro è in dollari all'oncia?", "L'oro si scambia a livello mondiale in dollari USA per oncia troy (circa 31,1 grammi). Il valore indicato è quello dei future sull'oro, il riferimento più seguito dai mercati."),
                    ("Cosa fa salire o scendere l'oro?", "L'oro è considerato un bene rifugio: tende a salire nei momenti di incertezza e quando i tassi reali scendono, mentre un dollaro forte e tassi in aumento lo frenano.")]},
     "en": {"file": "gold-price-today.html", "nome": "Gold", "h1": "Gold price today: per ounce and per gram in euros",
            "descr": "What gold is worth today in US dollars per ounce and in euros per gram: price updated every 30 minutes, change, chart and news.",
            "faq": [("Why is gold priced in dollars per ounce?", "Gold trades worldwide in US dollars per troy ounce (about 31.1 grams). The value shown is gold futures, the benchmark most followed by markets."),
                    ("What moves the price of gold?", "Gold is seen as a safe haven: it tends to rise in times of uncertainty and when real interest rates fall, while a strong dollar and rising rates weigh on it.")]}},
    {"k": "petrolio", "fonte": "yahoo:BZ=F", "extra": [("yahoo:CL=F", "WTI")], "tv": "TVC:UKOIL", "unita": "usd",
     "parole": ["oil", "petrolio", "brent", "wti", "opec", "crude", "greggio", "hormuz"],
     "it": {"file": "prezzo-petrolio-oggi.html", "nome": "Petrolio Brent", "h1": "Prezzo del petrolio oggi: Brent e WTI",
            "descr": "Quanto costa oggi il petrolio: Brent e WTI in dollari al barile, aggiornati ogni 30 minuti, con grafico e notizie.",
            "faq": [("Che differenza c'è tra Brent e WTI?", "Sono i due principali riferimenti del petrolio: il Brent (Mare del Nord) è usato per i prezzi europei e internazionali, il WTI per quelli degli Stati Uniti. Il prezzo è in dollari al barile (159 litri)."),
                    ("Cosa muove il prezzo del petrolio?", "Le decisioni dell'OPEC+ sulla produzione, le scorte, la crescita economica mondiale e le tensioni geopolitiche nelle aree di produzione e di transito, come il Medio Oriente.")]},
     "en": {"file": "oil-price-today.html", "nome": "Brent crude", "h1": "Oil price today: Brent and WTI",
            "descr": "What oil costs today: Brent and WTI in US dollars per barrel, updated every 30 minutes, with chart and news.",
            "faq": [("What is the difference between Brent and WTI?", "They are the two main oil benchmarks: Brent (North Sea) is used for European and international prices, WTI for US prices. Both are quoted in US dollars per barrel (159 litres)."),
                    ("What moves the price of oil?", "OPEC+ production decisions, inventories, global economic growth and geopolitical tension in producing and transit regions such as the Middle East.")]}},
    {"k": "eurusd", "fonte": "yahoo:EURUSD=X", "tv": "FX:EURUSD", "unita": "cambio",
     "parole": ["euro", "dollar", "dollaro", "eur/usd", "forex", "currency", "valuta", "ecb", "bce", "fed"],
     "it": {"file": "cambio-euro-dollaro-oggi.html", "nome": "Euro/Dollaro", "h1": "Cambio euro dollaro oggi",
            "descr": "Quanto vale l'euro in dollari oggi: cambio EUR/USD aggiornato ogni 30 minuti, variazione, grafico e notizie.",
            "faq": [("Come si legge il cambio euro dollaro?", "Indica quanti dollari servono per comprare un euro: se EUR/USD è 1,07, un euro vale 1,07 dollari. Se il numero sale, l'euro si rafforza."),
                    ("Cosa influenza il cambio euro dollaro?", "Soprattutto la differenza tra i tassi della BCE e della Fed, i dati su crescita e inflazione delle due aree e il clima di rischio sui mercati.")]},
     "en": {"file": "euro-dollar-today.html", "nome": "EUR/USD", "h1": "Euro to dollar exchange rate today",
            "descr": "What the euro is worth in US dollars today: EUR/USD updated every 30 minutes, change, chart and news.",
            "faq": [("How do you read the euro-dollar rate?", "It shows how many US dollars one euro buys: if EUR/USD is 1.07, one euro is worth 1.07 dollars. When the number rises, the euro is getting stronger."),
                    ("What moves the euro-dollar rate?", "Mainly the gap between ECB and Fed interest rates, growth and inflation data in both economies, and the overall risk mood in markets.")]}},
    {'k': 'argento', 'fonte': 'yahoo:SI=F', 'tv': 'TVC:SILVER', 'unita': 'usd',
     'parole': ['silver', 'argento', 'precious', 'preziosi'],
     'it': {'file': 'prezzo-argento-oggi.html', 'nome': 'Argento', 'h1': "Prezzo dell'argento oggi al grammo in euro", 'descr': "Quanto vale l'argento oggi al grammo in euro (999, 925 e 800) e in dollari all'oncia: quotazione aggiornata ogni 30 minuti, calcolatore, grafico e notizie.", 'faq': [("Cosa significa argento 925 e argento 800?", "Sono i millesimi di argento puro: il 925 ne contiene il 92,5%, l'800 l'80%. Il resto è un altro metallo, di solito rame. Il numero è quasi sempre inciso sull'oggetto."), ("Perché l'argento si muove più dell'oro?", "L'argento è sia metallo prezioso sia metallo industriale (elettronica, pannelli solari): risente quindi anche della crescita economica, e il suo mercato più piccolo rende le oscillazioni più ampie."), ("Cos'è il rapporto oro/argento?", "Indica quante once d'argento servono per comprare un'oncia d'oro. Molti investitori lo seguono per capire se uno dei due metalli è caro o economico rispetto all'altro.")]},
     'en': {'file': 'silver-price-today.html', 'nome': 'Silver', 'h1': 'Silver price today: per ounce and per gram in euros', 'descr': 'What silver is worth today in US dollars per ounce and in euros per gram: price updated every 30 minutes, change, chart and news.', 'faq': [('Why does silver move more than gold?', 'Silver is both a precious and an industrial metal (electronics, solar panels), so it also reacts to economic growth, and its smaller market makes swings bigger.'), ('What is the gold/silver ratio?', 'It shows how many ounces of silver buy one ounce of gold. Many investors follow it to judge whether one metal is expensive or cheap compared with the other.')]}},
    {'k': 'nasdaq', 'fonte': 'yahoo:^IXIC', 'tv': 'NASDAQ:IXIC', 'unita': 'punti',
     'parole': ['nasdaq', 'tech', 'tecnologic', 'nvidia', 'apple', 'microsoft', 'ai'],
     'it': {'file': 'nasdaq-oggi.html', 'nome': 'Nasdaq', 'h1': 'Nasdaq oggi: i titoli tecnologici di Wall Street', 'descr': 'Come va oggi il Nasdaq: indice aggiornato ogni 30 minuti, variazione rispetto alla chiusura, grafico e notizie sui titoli tecnologici.', 'faq': [("Che cos'è il Nasdaq Composite?", "È l'indice di tutte le società quotate sul mercato Nasdaq di New York, oltre 3.000, con un peso molto alto dei grandi gruppi tecnologici come Apple, Microsoft e Nvidia."), ("Che differenza c'è tra Nasdaq e Nasdaq 100?", 'Il Nasdaq Composite comprende tutte le società del listino; il Nasdaq 100 solo le 100 più grandi non finanziarie. Si muovono in modo molto simile.')]},
     'en': {'file': 'nasdaq-today.html', 'nome': 'Nasdaq', 'h1': 'Nasdaq today: Wall Street tech stocks', 'descr': 'How the Nasdaq is doing today: index updated every 30 minutes, change from the previous close, chart and tech news.', 'faq': [('What is the Nasdaq Composite?', "It is the index of all companies listed on New York's Nasdaq market, more than 3,000, heavily weighted towards big tech groups such as Apple, Microsoft and Nvidia."), ('What is the difference between the Nasdaq and the Nasdaq 100?', 'The Nasdaq Composite includes every company on the exchange; the Nasdaq 100 only the 100 largest non-financial ones. They move in a very similar way.')]}},
    {'k': 'dow', 'fonte': 'yahoo:^DJI', 'tv': 'FOREXCOM:DJI', 'unita': 'punti',
     'parole': ['dow', 'wall street', 'stocks', 'nyse'],
     'it': {'file': 'dow-jones-oggi.html', 'nome': 'Dow Jones', 'h1': 'Dow Jones oggi', 'descr': 'Come va oggi il Dow Jones: indice aggiornato ogni 30 minuti, variazione rispetto alla chiusura, grafico e notizie da Wall Street.', 'faq': [("Che cos'è il Dow Jones?", 'È il più antico indice di Wall Street: raccoglie 30 grandi società americane ed è calcolato in base al prezzo delle azioni, non alla capitalizzazione.'), ("Meglio guardare il Dow Jones o l'S&P 500?", "L'S&P 500, con 500 società pesate per capitalizzazione, rappresenta meglio il mercato americano; il Dow Jones resta molto citato dai media.")]},
     'en': {'file': 'dow-jones-today.html', 'nome': 'Dow Jones', 'h1': 'Dow Jones today', 'descr': 'How the Dow Jones is doing today: index updated every 30 minutes, change from the previous close, chart and Wall Street news.', 'faq': [('What is the Dow Jones?', "It is Wall Street's oldest index: 30 large US companies, weighted by share price rather than market value."), ('Should I follow the Dow Jones or the S&P 500?', 'The S&P 500, with 500 companies weighted by market value, better represents the US market; the Dow remains widely quoted by the media.')]}},
    {'k': 'dax', 'fonte': 'yahoo:^GDAXI', 'tv': 'XETR:DAX', 'unita': 'punti',
     'parole': ['dax', 'germania', 'germany', 'german', 'francoforte', 'frankfurt'],
     'it': {'file': 'dax-oggi.html', 'nome': 'DAX', 'h1': 'DAX oggi: la Borsa di Francoforte', 'descr': 'Come va oggi la Borsa tedesca: DAX aggiornato ogni 30 minuti, variazione rispetto alla chiusura, grafico e notizie.', 'faq': [("Che cos'è il DAX?", 'È il principale indice della Borsa di Francoforte: comprende le 40 maggiori società tedesche, come SAP, Siemens e Allianz, ed è il riferimento per i mercati europei.'), ("Perché il DAX conta anche per l'Italia?", "La Germania è il primo partner commerciale dell'Italia: l'andamento dell'economia e della borsa tedesca influenza spesso Piazza Affari.")]},
     'en': {'file': 'dax-today.html', 'nome': 'DAX', 'h1': 'DAX today: the Frankfurt stock exchange', 'descr': 'How the German stock market is doing today: DAX updated every 30 minutes, change from the previous close, chart and news.', 'faq': [('What is the DAX?', 'It is the benchmark index of the Frankfurt stock exchange: the 40 largest German companies, such as SAP, Siemens and Allianz, and a reference for European markets.'), ('When is the DAX traded?', 'Xetra trading runs from 9:00 to 17:30 CET, Monday to Friday. Outside those hours the value shown is the last close.')]}},
    {'k': 'gas', 'fonte': 'yahoo:NG=F', 'tv': 'CAPITALCOM:NATURALGAS', 'unita': 'usd',
     'parole': ['gas', 'gnl', 'lng', 'metano', 'energia', 'energy'],
     'it': {'file': 'prezzo-gas-oggi.html', 'nome': 'Gas naturale', 'h1': 'Prezzo del gas oggi', 'descr': "Quanto costa oggi il gas naturale: quotazione dei future americani (Henry Hub) aggiornata ogni 30 minuti, con grafico e notizie sull'energia.", 'faq': [('Quale prezzo del gas è indicato?', 'È il future sul gas naturale americano (Henry Hub), in dollari per milione di BTU, il riferimento mondiale più scambiato. In Europa il riferimento è il TTF di Amsterdam, che si muove spesso nella stessa direzione.'), ('Cosa muove il prezzo del gas?', 'Il meteo (inverni freddi ed estati calde fanno salire i consumi), le scorte, le esportazioni di gas liquefatto (GNL) e le tensioni geopolitiche sulle forniture.')]},
     'en': {'file': 'natural-gas-price-today.html', 'nome': 'Natural gas', 'h1': 'Natural gas price today', 'descr': 'What natural gas costs today: US Henry Hub futures updated every 30 minutes, with chart and energy news.', 'faq': [('Which gas price is shown?', 'US natural gas futures (Henry Hub), in dollars per million BTU, the most traded benchmark in the world. In Europe the reference is the Dutch TTF, which often moves in the same direction.'), ('What moves the price of gas?', 'Weather (cold winters and hot summers raise demand), inventories, liquefied natural gas (LNG) exports and geopolitical tension over supplies.')]}},
    {'k': 'solana', 'fonte': 'crypto:solana', 'tv': 'BINANCE:SOLUSDT', 'unita': 'usd',
     'parole': ['solana', 'sol'],
     'it': {'file': 'prezzo-solana-oggi.html', 'nome': 'Solana', 'h1': 'Prezzo di Solana oggi', 'descr': 'Quanto vale Solana (SOL) oggi in dollari: prezzo aggiornato ogni 30 minuti, variazione nelle 24 ore, grafico e notizie.', 'faq': [("Che cos'è Solana?", 'È una blockchain veloce ed economica per applicazioni e pagamenti; SOL è la criptovaluta usata per pagare le operazioni sulla rete.'), ('Perché Solana è così volatile?', "È più piccola di Bitcoin ed Ethereum e molto legata all'umore degli investitori sulle crypto: nelle fasi di euforia o di paura si muove spesso più del mercato.")]},
     'en': {'file': 'solana-price-today.html', 'nome': 'Solana', 'h1': 'Solana price today', 'descr': 'What Solana (SOL) is worth today in US dollars: price updated every 30 minutes, 24-hour change, chart and news.', 'faq': [('What is Solana?', 'It is a fast, low-cost blockchain for apps and payments; SOL is the cryptocurrency used to pay for transactions on it.'), ('Why is Solana so volatile?', 'It is smaller than Bitcoin and Ethereum and closely tied to crypto sentiment: in phases of euphoria or fear it often moves more than the market.')]}},
    {'k': 'xrp', 'fonte': 'crypto:ripple', 'tv': 'BITSTAMP:XRPUSD', 'unita': 'usd',
     'parole': ['xrp', 'ripple'],
     'it': {'file': 'prezzo-xrp-oggi.html', 'nome': 'XRP', 'h1': 'Prezzo di XRP (Ripple) oggi', 'descr': 'Quanto vale XRP oggi in dollari: prezzo aggiornato ogni 30 minuti, variazione nelle 24 ore, grafico e notizie su Ripple.', 'faq': [("Che differenza c'è tra XRP e Ripple?", 'Ripple è la società americana che sviluppa servizi di pagamento internazionali; XRP è la criptovaluta della rete XRP Ledger, usata anche da Ripple.'), ('Cosa muove il prezzo di XRP?', "Le notizie sulle regole (in particolare negli Stati Uniti), gli accordi con banche e servizi di pagamento e l'andamento generale del mercato crypto.")]},
     'en': {'file': 'xrp-price-today.html', 'nome': 'XRP', 'h1': 'XRP (Ripple) price today', 'descr': 'What XRP is worth today in US dollars: price updated every 30 minutes, 24-hour change, chart and Ripple news.', 'faq': [('What is the difference between XRP and Ripple?', 'Ripple is the US company building cross-border payment services; XRP is the cryptocurrency of the XRP Ledger, also used by Ripple.'), ('What moves the price of XRP?', 'Regulatory news (especially in the US), deals with banks and payment providers and the general direction of the crypto market.')]}},
]

# Soggetto della frase "… vale oggi" (in italiano serve l'articolo giusto)
OGGI_SOGGETTO = {"it": {"bitcoin": "Il Bitcoin", "ethereum": "Ethereum", "ftsemib": "Il FTSE MIB", "sp500": "L'S&P 500",
                        "oro": "L'oro", "petrolio": "Il petrolio Brent", "eurusd": "Il cambio euro/dollaro",
                        "argento": "L'argento", "nasdaq": "Il Nasdaq", "dow": "Il Dow Jones", "dax": "Il DAX",
                        "gas": "Il gas naturale", "solana": "Solana", "xrp": "XRP"},
                 "en": {"oro": "Gold", "petrolio": "Brent crude", "argento": "Silver", "gas": "Natural gas"}}

T = {
    "it": {
        "lang_nome": "Italiano", "locale": "it",
        "sottotitolo": "Mercati, economia, crypto e mondo: cosa conta adesso, in parole semplici",
        "descrizione": "Le notizie più importanti su borsa, economia, criptovalute e geopolitica, aggiornate ogni 30 minuti, con briefing quotidiani in italiano.",
        "nav": {"home": "Home", "calcolatori": "Calcolatori", "mercati": "Mercati", "oggi": "Quotazioni", "notizie": "Notizie", "briefing": "Briefing", "guide": "Guide", "chi": "Chi siamo"},
        "cond": "Condividi", "copia": "Copia link", "copiato": "Link copiato ✓",
        "oggi_t": "Quotazioni di oggi", "oggi_sub": "Borsa, oro, petrolio, cambi e criptovalute: i valori aggiornati ogni 30 minuti, con grafico e notizie.",
        "oggi_altre": "Altre quotazioni di oggi", "oggi_notizie": "Le notizie che muovono {n}", "oggi_grafico": "Grafico {n}",
        "oggi_faq": "Domande frequenti", "oggi_agg": "Aggiornato {data} alle {ora} (ora italiana)",
        "oggi_nodati": "Il valore non è disponibile in questo momento: il grafico qui sotto mostra il dato in tempo reale.",
        "oggi_vedi": "Vedi →", "rialzo": "in rialzo", "calo": "in calo", "stabile": "stabile",
        "rif_24h": "nelle ultime 24 ore", "rif_chiusura": "rispetto alla chiusura precedente",
        "col_var": "Variazione",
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
        "sessioni": "Borse aperte adesso", "sessioni_sub": "Ora italiana. Feste considerate solo per Milano e New York",
        "cross": "Cambi incrociati", "cross_sub": "Quanto vale una valuta rispetto alle altre",
        "cerca": "Cerca nei titoli…", "tutte_cat": "Tutte", "risultati": "{n} notizie", "nessun_ris": "Nessuna notizia con questi filtri.",
        "ora_tz": "ora italiana", "non_trovata": "Pagina non trovata", "non_trovata_txt": "La pagina che cerchi non esiste. [Torna alla home](index.html)",
    },
    "en": {
        "lang_nome": "English", "locale": "en",
        "sottotitolo": "Markets, economy, crypto and the world: what matters now, in plain words",
        "descrizione": "The most important news on stocks, the economy, crypto and geopolitics, updated every 30 minutes, with daily briefings.",
        "nav": {"home": "Home", "mercati": "Markets", "oggi": "Prices", "notizie": "News", "briefing": "Briefings", "chi": "About"},
        "cond": "Share", "copia": "Copy link", "copiato": "Link copied ✓",
        "oggi_t": "Prices today", "oggi_sub": "Stocks, gold, oil, currencies and crypto: live values updated every 30 minutes, with charts and news.",
        "oggi_altre": "More prices today", "oggi_notizie": "News moving {n}", "oggi_grafico": "{n} chart",
        "oggi_faq": "Frequently asked questions", "oggi_agg": "Updated {data} at {ora} CET",
        "oggi_nodati": "The value is not available right now: the chart below shows the live price.",
        "oggi_vedi": "View →", "rialzo": "up", "calo": "down", "stabile": "flat",
        "rif_24h": "over the last 24 hours", "rif_chiusura": "from the previous close",
        "col_var": "Change",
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
        "sessioni": "Market hours", "sessioni_sub": "Trading hours in CET. Holidays included for Milan and New York only",
        "cross": "Currency cross rates", "cross_sub": "What each currency is worth against the others",
        "cerca": "Search headlines…", "tutte_cat": "All", "risultati": "{n} stories", "nessun_ris": "No stories match these filters.",
        "ora_tz": "CET", "non_trovata": "Page not found", "non_trovata_txt": "The page you are looking for does not exist. [Back to home](index.html)",
    },
}

STATICHE = {
    "chi": {
        "it": ("Chi siamo e metodo", f"""{C.NOME_SITO} è un sito gratuito e indipendente che spiega borsa, economia, crypto e notizie dal mondo in parole semplici. Lo cura il {C.TITOLARE}. Non serve registrarsi.

## Cosa trovi qui
- [Quotazioni di oggi](quotazioni-oggi.html): borse, oro, petrolio, cambi e criptovalute.
- [Perché la Borsa sale o scende oggi](perche-la-borsa-sale-o-scende-oggi.html): i dati e le notizie della giornata.
- [Briefing](briefing/index.html): il riassunto delle notizie principali.
- [Guide](guide/index.html): spread, inflazione, mutui, ETF e altri temi spiegati da zero.
- [Calendario di Borsa 2027](calendario-borsa-2027.html): i giorni di chiusura di Milano e New York.

## Come lavoriamo
Il sito raccoglie ogni 30 minuti le notizie di decine di testate internazionali e italiane, istituzioni (BCE, Federal Reserve, SEC) e fonti di dati pubbliche, e le ordina per importanza. I dati di mercato possono arrivare con qualche minuto di ritardo.

## Come scegliamo le notizie
- Le notizie che parlano dello **stesso evento** vengono raggruppate: più testate ne parlano, più l'evento sale in classifica.
- Ogni notizia viene assegnata a un tema (borsa, tassi, economia, crypto, energia, aziende, geopolitica, politica, emergenze).
- Un sistema automatico assegna un punteggio di importanza in base al titolo, alla fonte e a quanto è recente.

## Briefing e traduzioni
Tre volte al giorno pubblichiamo un riepilogo redatto con l'aiuto dell'intelligenza artificiale, con i link alle fonti originali. I titoli in altre lingue sono tradotti automaticamente e segnalati con il simbolo 🌐. Anche le guide sono scritte con l'aiuto dell'intelligenza artificiale. Può sbagliare: se trovi un errore scrivici e lo correggiamo.

## Chi paga il sito
{"Il sito si sostiene con la pubblicità, che non influenza la scelta delle notizie." if C.ADSENSE_CLIENT else "Oggi il sito non ha pubblicità e non vende nulla. In futuro potrebbe ospitare annunci, che non influenzeranno la scelta delle notizie."}

## Cosa non facciamo
Non diamo consigli di investimento. Non riproduciamo gli articoli: mostriamo titolo, miniatura e link alla testata originale, che resta l'unica titolare dei contenuti.

## Dove seguirci
{_SOCIAL}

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

## Follow us
{_SOCIAL}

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
{_STAT["it"]}- **Immagini delle notizie**: le miniature sono caricate direttamente dai siti delle testate, che ricevono i dati tecnici della richiesta (senza l'indirizzo della pagina di provenienza).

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
{_STAT["en"]}- **News images**: thumbnails are loaded directly from the outlets' websites, which receive the technical data of the request (without the referring page address).

## Your rights
You can request access, rectification, erasure, restriction and objection by writing to {C.EMAIL_CONTATTO}, and lodge a complaint with the Italian Data Protection Authority (www.garanteprivacy.it).
"""),
    },
}
