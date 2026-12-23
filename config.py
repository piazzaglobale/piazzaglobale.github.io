"""Configurazione dell'Ufficio di Monitoraggio Globale.

Qui si aggiungono/tolgono fonti, categorie e parole chiave.
Tutte le fonti sono gratuite e non richiedono chiavi API.
"""

# Ogni quanti minuti fare un giro di raccolta
INTERVALLO_MINUTI = 10

# Quante ore di notizie mostrare nella dashboard
ORE_DASHBOARD = 24

# Soglia di urgenza oltre la quale una notizia diventa "ALLERTA"
SOGLIA_ALLERTA = 6

# Sito web: porta e visibilità.
# SOLO_QUESTO_PC = True  -> raggiungibile solo da questo computer (http://localhost:8765)
# SOLO_QUESTO_PC = False -> raggiungibile anche da telefono/PC sulla stessa rete Wi-Fi
PORTA_WEB = 8765
SOLO_QUESTO_PC = True

# ---------------------------------------------------------------------------
# FEED RSS / ATOM  (nome, url, area)
#   area: "finanza", "crypto", "mondo", "istituzioni", "social"
# ---------------------------------------------------------------------------
FEED = [
    # --- Finanza e mercati ---
    ("CNBC", "https://www.cnbc.com/id/100003114/device/rss/rss.html", "finanza"),
    ("CNBC Markets", "https://www.cnbc.com/id/15839069/device/rss/rss.html", "finanza"),
    ("MarketWatch", "https://feeds.content.dowjones.io/public/rss/mw_topstories", "finanza"),
    ("NYT Business", "https://rss.nytimes.com/services/xml/rss/nyt/Business.xml", "finanza"),
    ("BBC Business", "https://feeds.bbci.co.uk/news/business/rss.xml", "finanza"),
    ("Guardian Business", "https://www.theguardian.com/uk/business/rss", "finanza"),
    ("Investing.com", "https://www.investing.com/rss/news.rss", "finanza"),
    ("Il Sole 24 Ore Finanza", "https://www.ilsole24ore.com/rss/finanza.xml", "finanza"),
    ("Il Sole 24 Ore Economia", "https://www.ilsole24ore.com/rss/economia.xml", "finanza"),
    ("ANSA Economia", "https://www.ansa.it/sito/notizie/economia/economia_rss.xml", "finanza"),
    # --- Crypto ---
    ("Bitcoin Magazine", "https://bitcoinmagazine.com/feed", "crypto"),
    ("Cointelegraph", "https://cointelegraph.com/rss", "crypto"),
    ("Decrypt", "https://decrypt.co/feed", "crypto"),
    ("The Block", "https://www.theblock.co/rss.xml", "crypto"),
    # --- Istituzioni / banche centrali ---
    ("BCE", "https://www.ecb.europa.eu/rss/press.html", "istituzioni"),
    ("Federal Reserve", "https://www.federalreserve.gov/feeds/press_all.xml", "istituzioni"),
    ("SEC", "https://www.sec.gov/news/pressreleases.rss", "istituzioni"),
    # --- Mondo ---
    ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml", "mondo"),
    ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml", "mondo"),
    ("Guardian World", "https://www.theguardian.com/world/rss", "mondo"),
    ("NYT World", "https://rss.nytimes.com/services/xml/rss/nyt/World.xml", "mondo"),
    ("DW", "https://rss.dw.com/xml/rss-en-all", "mondo"),
    ("France 24", "https://www.france24.com/en/rss", "mondo"),
    ("ANSA", "https://www.ansa.it/sito/ansait_rss.xml", "mondo"),
    ("ANSA Mondo", "https://www.ansa.it/sito/notizie/mondo/mondo_rss.xml", "mondo"),
    # --- Social (Reddit, feed pubblici) ---
    # Reddit blocca gli accessi automatici non autenticati: va collegato con
    # l'API ufficiale (gratuita, richiede un account). Disattivato per ora.
    # ("r/worldnews", "https://old.reddit.com/r/worldnews/.rss", "social"),
    # ("r/Economics", "https://old.reddit.com/r/Economics/.rss", "social"),
    # ("r/stocks", "https://old.reddit.com/r/stocks/.rss", "social"),
    # ("r/CryptoCurrency", "https://old.reddit.com/r/CryptoCurrency/.rss", "social"),
]

# ---------------------------------------------------------------------------
# GDELT: motore che indicizza notizie da tutto il mondo ogni 15 minuti
# ---------------------------------------------------------------------------
GDELT_QUERY = [
    ("GDELT Finanza", '("stock market" OR "central bank" OR inflation OR recession OR tariffs OR "interest rates") sourcelang:english'),
    ("GDELT Crypto", '(bitcoin OR ethereum OR crypto OR stablecoin) sourcelang:english'),
    ("GDELT Mondo", '(war OR missile OR coup OR sanctions OR earthquake OR "state of emergency") sourcelang:english'),
]

# ---------------------------------------------------------------------------
# MERCATI (Yahoo Finance, dati gratuiti con qualche minuto di ritardo)
# ---------------------------------------------------------------------------
MERCATI = [
    ("^GSPC", "S&P 500"), ("^IXIC", "Nasdaq"), ("^DJI", "Dow Jones"),
    ("FTSEMIB.MI", "FTSE MIB"), ("^GDAXI", "DAX"), ("^STOXX50E", "Euro Stoxx 50"),
    ("^N225", "Nikkei"), ("^HSI", "Hang Seng"), ("^VIX", "VIX"),
    ("^TNX", "Tasso USA 10a"), ("EURUSD=X", "EUR/USD"), ("DX-Y.NYB", "Dollar Index"),
    ("GC=F", "Oro"), ("CL=F", "Petrolio WTI"), ("BZ=F", "Brent"), ("NG=F", "Gas naturale"), ("SI=F", "Argento"),
]

CRYPTO = ["bitcoin", "ethereum", "solana", "ripple", "binancecoin", "tether"]

# ---------------------------------------------------------------------------
# CATEGORIE: parole chiave (inglese + italiano), minuscole.
# ---------------------------------------------------------------------------
CATEGORIE = {
    "Borsa & Mercati": [
        "stock", "stocks", "shares", "equities", "s&p", "nasdaq", "dow", "wall street",
        "index", "futures", "bond", "bonds", "treasury", "yield", "ipo", "earnings",
        "borsa", "azioni", "piazza affari", "ftse", "spread", "btp", "titoli", "listino",
        "rally", "sell-off", "selloff", "market", "markets", "mercati", "investor", "hedge fund",
    ],
    "Banche centrali & Tassi": [
        "fed", "federal reserve", "ecb", "bce", "bank of england", "boj", "bank of japan",
        "interest rate", "rate cut", "rate hike", "tassi", "powell", "lagarde",
        "monetary policy", "politica monetaria", "quantitative", "central bank", "banca centrale",
    ],
    "Macro & Economia": [
        "inflation", "inflazione", "gdp", "pil", "recession", "recessione", "unemployment",
        "disoccupazione", "jobs report", "payrolls", "cpi", "pmi", "economy", "economia",
        "tariff", "tariffs", "dazi", "trade war", "deficit", "debt", "debito", "budget", "imf", "fmi",
        "world bank", "growth", "crescita", "consumer", "retail sales",
    ],
    "Crypto": [
        "bitcoin", "btc", "ethereum", "eth", "crypto", "cripto", "blockchain", "stablecoin",
        "solana", "xrp", "binance", "coinbase", "defi", "token", "etf bitcoin", "altcoin", "nft",
    ],
    "Energia & Materie prime": [
        "oil", "petrolio", "brent", "wti", "opec", "gas", "lng", "energy", "energia",
        "gold", "oro", "copper", "rame", "commodities", "materie prime", "wheat", "grano", "lithium",
    ],
    "Aziende & Tech": [
        "apple", "microsoft", "nvidia", "google", "alphabet", "amazon", "meta", "tesla",
        "openai", "anthropic", "ai", "intelligenza artificiale", "chip", "semiconductor",
        "merger", "acquisition", "fusione", "acquisizione", "layoffs", "licenziamenti", "ceo",
    ],
    "Geopolitica & Conflitti": [
        "war", "guerra", "missile", "attack", "attacco", "military", "militare", "troops",
        "nato", "ukraine", "ucraina", "russia", "israel", "israele", "gaza", "iran", "china",
        "cina", "taiwan", "sanctions", "sanzioni", "ceasefire", "tregua", "drone", "nuclear", "nucleare",
    ],
    "Politica & Stati": [
        "election", "elezioni", "government", "governo", "president", "presidente",
        "prime minister", "premier", "parliament", "parlamento", "congress", "senate",
        "eu", "ue", "european union", "commissione", "white house", "casa bianca", "trump",
        "minister", "ministro", "coup", "golpe", "protest", "proteste",
    ],
    "Disastri & Emergenze": [
        "earthquake", "terremoto", "flood", "alluvione", "hurricane", "uragano", "wildfire",
        "incendio", "tsunami", "explosion", "esplosione", "pandemic", "outbreak", "epidemia",
        "emergency", "emergenza", "blackout", "cyberattack", "hack", "hacked",
    ],
}

# Parole che alzano l'urgenza (peso)
URGENZA = {
    "breaking": 4, "urgente": 4, "just in": 3, "ultim'ora": 4, "flash": 2,
    "crash": 4, "plunge": 3, "plunges": 3, "crollo": 4, "crolla": 3, "tumble": 2,
    "soar": 2, "surge": 2, "record": 1, "all-time high": 2, "massimo storico": 2,
    "default": 4, "bankruptcy": 3, "fallimento": 3, "bank run": 4, "contagion": 3,
    "emergency": 3, "emergenza": 3, "rate cut": 3, "rate hike": 3, "taglio dei tassi": 3,
    "rialzo dei tassi": 3, "surprise": 2, "unexpected": 2, "halt": 3, "halted": 3, "sospes": 2,
    "war": 2, "guerra": 2, "invasion": 4, "invasione": 4, "missile": 2, "attack": 2,
    "nuclear": 3, "coup": 4, "golpe": 4, "assassinat": 4, "sanctions": 2, "sanzioni": 2,
    "earthquake": 2, "terremoto": 2, "tsunami": 4, "hack": 2, "exploit": 2, "depeg": 4,
    "liquidat": 2, "dead": 1, "killed": 2, "morti": 2,
    # Pesi negativi: articoli storici, anniversari, necrologi, approfondimenti
    "anni dopo": -6, "years after": -6, "years ago": -5, "anni fa": -5, "anniversar": -5,
    "dies at": -4, "dies aged": -4, "passes away": -4, "passed away": -4, "è morto": -3, "muore a": -4, "morto a": -4, "obituary": -5, "what do we know": -2,
    "explainer": -3, "opinion": -3, "review": -2, "quiz": -5,
}

# Fonti istituzionali: ogni loro comunicato pesa di più
BONUS_FONTE = {"BCE": 2, "Federal Reserve": 3, "SEC": 1}
