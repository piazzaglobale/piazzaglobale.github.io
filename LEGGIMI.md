# Piazza Globale — sito pubblico (costo 0 €)

Il sito è **statico**: un programma (`genera.py`) raccoglie le notizie e scrive le pagine HTML nella cartella `sito/`.
Online lo fa girare **GitHub Actions** ogni 30 minuti e lo pubblica gratis su **GitHub Pages**:
il tuo PC non deve restare acceso.

Il sito è in **italiano** (nella radice) e in **inglese** (cartella `/en/`), con selettore della lingua in alto.

## Struttura
| File | Cosa fa |
|---|---|
| `config_sito.py` | nome, indirizzo, contatti, lingue, immagini, codice AdSense: **si personalizza qui** |
| `testi.py` | tutti i testi delle pagine in italiano e inglese (per aggiungere una lingua, copia un blocco) |
| `genera.py` | crea tutte le pagine: home, mercati, ultime notizie, briefing, chi siamo, note legali, privacy, sitemap |
| `traduci.py` | traduzione automatica gratuita e offline dei titoli (modelli aperti Argos Translate) |
| `statico/style.css` | la grafica (tema chiaro, scuro automatico, ottimizzata per telefono) |
| `statico/piazza.js` | orologio, borse aperte/chiuse in tempo reale, "12 min fa", filtri della pagina Notizie |
| `config.py`, `raccolta.py`, `analisi.py` | il motore di raccolta (come l'ufficio, più le immagini delle notizie) |
| `briefing/` | i briefing: `briefing-AAAA-MM-GG-HHMM.md` (italiano) e `…-en.md` (inglese) diventano pagine |
| `.github/workflows/pubblica.yml` | aggiornamento e pubblicazione automatici ogni 30 minuti |

## Cosa c'è nel sito
L'impaginazione prende spunto da Yahoo Finanza (notizia di apertura con foto grande), Investing.com (riquadri densi con
"Vedi tutto", cambi incrociati) e Forex Factory (flusso notizie con ora e impatto a tacche, orari delle borse).
L'**impatto** (alto/medio/basso) è stimato dal punteggio delle parole chiave e dal numero di testate: soglie in `genera.py` (`IMP_ALTO`, `IMP_MEDIO`).

- **Home**: barra prezzi in diretta, riassunto in 30 secondi dell'ultimo briefing, le notizie che contano con miniatura,
  panoramica dei mercati con grafico, sezioni Mercati / Crypto / Mondo, indicatore Fear & Greed a lancetta, crypto con mini-grafici a 7 giorni.
- **Mercati**: mappa di calore S&P 500, panoramica indici/materie prime/valute/obbligazioni, calendario economico,
  crypto che si muovono di più, andamento della paura/avidità a 30 giorni, tabella delle 20 crypto principali.
- **Immagini**: la miniatura che la testata stessa pubblica nel suo feed; se manca o non si carica, un'icona colorata del tema.
- **Traduzioni**: i titoli in altra lingua sono tradotti in automatico e segnati con 🌐 (passandoci sopra si vede l'originale).

## Provarlo sul PC
```
pip install -r requirements.txt
python genera.py
python -m http.server 8766 --directory sito
```
poi apri http://localhost:8766 (la prima volta scarica i modelli di traduzione, circa 170 MB).

## Metterlo online (gratis)
1. Crea un account su github.com (gratuito).
2. Crea un nuovo repository **pubblico** (es. `piazza-globale`) e caricaci tutti i file di questa cartella (non `sito/`).
3. Nel repository: **Settings → Pages → Source: GitHub Actions**.
4. Vai in **Actions**, apri "Aggiorna e pubblica il sito" e premi **Run workflow**. Dopo 2-3 minuti il sito è online su
   `https://<tuo-utente>.github.io/piazza-globale/`.
5. In `config_sito.py` imposta `URL_SITO`, `EMAIL_CONTATTO` e `TITOLARE`.

## Dominio e pubblicità
- **Dominio proprio** (circa 10 €/anno, es. `piazzaglobale.it`): è l'unico costo, ma serve per AdSense, che non accetta
  gli indirizzi `github.io`. Si collega da **Settings → Pages → Custom domain**.
- **Google AdSense**: richiedi l'approvazione dopo qualche settimana di contenuti. Quando arriva, incolla il codice
  `ca-pub-…` in `ADSENSE_CLIENT` (e, se vuoi, gli ID delle unità in `ADSENSE_SLOT`). Il sito aggiunge da solo lo script, gli spazi e `ads.txt`.
- **Consenso cookie (obbligatorio in UE)**: per mostrare annunci in Italia Google richiede un banner certificato (TCF).
  Il più semplice è quello gratuito di AdSense: **Privacy e messaggi → GDPR**. Non serve altro codice.
- **AdSense e contenuti**: Google rifiuta spesso i siti che sono solo elenchi di link. I **briefing originali** sono ciò che dà valore:
  pubblicarne con regolarità è la cosa più importante per farsi approvare e posizionarsi su Google.

## Pubblicare i briefing
Copia i file `.md` dalla cartella `briefing/` dell'ufficio in `briefing/` del repository e fai commit:
il sito si aggiorna da solo. Si può automatizzare (l'attività del briefing può fare anche il `git push`).

## Prima di andare online: aspetti legali da verificare
- **Testate**: il sito mostra solo titolo, miniatura, nome della testata e link (niente testi degli articoli). È la pratica degli
  aggregatori, ma alcuni feed RSS (es. NYT, BBC, Guardian) hanno termini che limitano l'uso commerciale:
  leggi i termini di ciascuna fonte ed elenca in `FONTI_ESCLUSE` quelle che non lo consentono.
- **Immagini**: le miniature appartengono alle testate (o alle loro agenzie fotografiche) e vengono caricate dai loro server.
  È il punto più delicato sul piano del diritto d'autore: se una fonte non lo consente o se preferisci non rischiare,
  metti `MOSTRA_IMMAGINI = False` e il sito userà solo le icone colorate dei temi.
- **Dati di mercato**: i prezzi di borsa vengono dal widget gratuito di TradingView (consentito sui siti pubblici, con il loro marchio);
  le crypto da CoinGecko e il Fear & Greed da alternative.me, entrambi con citazione della fonte (già presente nel piè di pagina).
  I dati Yahoo usati dall'ufficio **non** sono usati qui: i loro termini non consentono la ridistribuzione.
- **Privacy e note legali**: le pagine generate sono una bozza. Completale con i tuoi dati e falle controllare da un professionista.
- **Finanza**: il sito non deve dare consigli di investimento. Il disclaimer è in ogni pagina e nei briefing.
- **Intelligenza artificiale**: i briefing sono dichiarati come redatti con l'aiuto dell'AI, come richiesto dalle regole UE sulla trasparenza.
- **Redditi**: i guadagni da pubblicità vanno dichiarati. Chiedi a un commercialista (occasionale o partita IVA).

## Limiti attuali
- La traduzione automatica dei titoli è comprensibile ma non perfetta (es. "strikes" tradotto "scioperi" invece di "attacchi").
  I briefing invece sono scritti da Claude direttamente nelle due lingue.
- Il punteggio di importanza usa parole chiave: a volte sbaglia. In home contano anche la freschezza e il numero di testate.
- GDELT a volte rifiuta le richieste ("429"); il sito si genera comunque con le altre fonti.
