"""Impostazioni del sito pubblico. Cambia qui nome, indirizzo e pubblicità.
I testi delle pagine (in italiano e inglese) sono in testi.py."""

# --- Identità del sito ---
NOME_SITO = "Piazza Globale"
# Indirizzo pubblico definitivo (serve per sitemap e condivisioni). Es. "https://www.piazzaglobale.com"
URL_SITO = "https://piazzaglobale.github.io"
EMAIL_CONTATTO = "piazza.globale.buisness@gmail.com"   # indirizzo pubblico per contatti e privacy
TITOLARE = "Piazza Globale Team"  # obbligatorio nella privacy policy
# Canale Telegram pubblico (senza @). Lascia vuoto per nascondere i pulsanti "Seguici su Telegram".
TELEGRAM = "piazzaglobale"
# Profili social mostrati in fondo a ogni pagina, in "Chi siamo" e nei dati per Google
SOCIAL = {"Instagram": "https://www.instagram.com/piazzaglobale_news/", "TikTok": "https://www.tiktok.com/@piazzaglobale_news",
          "YouTube": "https://www.youtube.com/@PiazzaGlobale"}
# Newsletter gratuita su Buttondown (buttondown.com): nome utente dell'account. Vuoto = riquadro "Iscriviti" nascosto.
NEWSLETTER = ""
# Contatore di visite GoatCounter (goatcounter.com, gratuito e senza cookie): il codice scelto all'iscrizione,
# es. "piazzaglobale" se l'indirizzo è piazzaglobale.goatcounter.com. Vuoto = nessun contatore.
GOATCOUNTER = "piazzaglobale"

# --- Lingue ---
# La prima è la principale (sta nella radice del sito), le altre in sottocartelle (/en/).
LINGUE = ["it", "en"]
# Fonti che scrivono in italiano (tutte le altre sono considerate in inglese)
FONTI_ITALIANE = ["ANSA", "ANSA Mondo", "ANSA Economia", "Il Sole 24 Ore Finanza", "Il Sole 24 Ore Economia"]
TRADUCI_TITOLI = True   # traduzione automatica gratuita (vedi traduci.py)

# --- Immagini delle notizie ---
# True: mostra la miniatura che la testata stessa mette nel suo feed (caricata dal loro sito).
# False: mostra solo un'icona colorata del tema. Verifica i termini delle fonti prima di andare online.
MOSTRA_IMMAGINI = True

# --- Pubblicità (Google AdSense) ---
# Lascia vuoto finché AdSense non approva il sito: al posto degli annunci
# l'anteprima mostra dei riquadri tratteggiati "Spazio pubblicitario".
# Quando approvato, incolla qui il tuo codice editore, es. "ca-pub-1234567890123456"
ADSENSE_CLIENT = ""
# True: senza AdSense mostra i riquadri tratteggiati "Spazio pubblicitario" (utile per vedere dove andranno gli annunci).
# False: senza AdSense non mostra nulla (consigliato sul sito online).
ANTEPRIMA_ANNUNCI = False
# ID delle unità pubblicitarie create in AdSense (facoltativi: se vuoti, si usano annunci automatici)
ADSENSE_SLOT = {"alto": "", "centro": "", "laterale": "", "basso": ""}

# --- Contenuti ---
NOTIZIE_IN_EVIDENZA = 8          # "Le notizie che contano" in home
NOTIZIE_PER_SEZIONE = 6          # per Mercati / Crypto / Mondo in home
NOTIZIE_PAGINA_ULTIME = 80       # pagina "Ultime notizie"
BRIEFING_IN_HOME = 6

# Fonti NON mostrate sul sito pubblico (es. se i loro termini vietano l'uso commerciale).
# Il nome deve coincidere con quello in config.py. Verifica i termini di ogni fonte prima di andare online.
FONTI_ESCLUSE = []
