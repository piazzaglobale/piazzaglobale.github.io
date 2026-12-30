"""Guide sempre valide (solo in italiano): una pagina per ogni "spiegone", pensate per le domande cercate su Google.

nome:     lo stesso di spiegoni.py (il video della guida è quello dello spiegone)
file:     indirizzo della pagina dentro guide/
titolo:   titolo della pagina e del risultato su Google · descr: descrizione su Google
breve:    la risposta in due frasi, in cima alla pagina
oggi:     chiave della pagina "… oggi" collegata (testi.OGGI), per mostrare il valore aggiornato
calcolo:  calcolatore da mostrare (vedi genera.calcolatore)
collegate: altre guide da proporre
Per aggiungerne una: copia una voce, cambia i testi e, se vuoi il video, aggiungi lo stesso nome in spiegoni.py.
"""
PUBBLICATE = "2026-12-24"

GUIDE = [
    {"nome": "oro", "file": "perche-sale-il-prezzo-oro.html", "oggi": "oro", "calcolo": "grammo",
     "titolo": "Perché sale il prezzo dell'oro? Le 4 cause principali",
     "descr": "Cosa fa salire e scendere il prezzo dell'oro: paura sui mercati, tassi reali, dollaro e banche centrali. Con il calcolo del prezzo al grammo in euro.",
     "breve": "Il prezzo dell'oro sale soprattutto quando cresce la paura sui mercati, quando i tassi d'interesse reali scendono e quando il dollaro si indebolisce. Anche gli acquisti delle banche centrali possono spingerlo in alto.",
     "testo": """## Le 4 forze che muovono l'oro
### 1. La paura
L'oro è considerato un **bene rifugio**: esiste da millenni, non dipende da un governo o da un'azienda e non può fallire. Quando scoppiano guerre, crisi bancarie o crolli di Borsa, una parte degli investitori sposta lì i propri soldi.

### 2. I tassi reali
L'oro non paga interessi né dividendi. Se un titolo di Stato sicuro rende il 4% e l'inflazione è al 2%, tenere oro significa rinunciare a un guadagno reale di circa il 2%. Quando i **tassi reali** (tasso meno inflazione) scendono, questa rinuncia pesa meno e l'oro diventa più interessante.

### 3. Il dollaro
Nel mondo l'oro si scambia in dollari. Se il dollaro si indebolisce, per chi paga in euro o in yen l'oro costa meno, e la domanda tende a crescere. Per questo oro e dollaro spesso si muovono in direzioni opposte, anche se non sempre.

### 4. Le banche centrali
Le banche centrali tengono oro tra le loro riserve. Quando ne comprano molto, per dipendere meno dal dollaro o per prudenza, sostengono il prezzo.

## Da oncia a grammo: come si calcola
Il prezzo che leggi nelle notizie è in **dollari per oncia troy**, che vale 31,1035 grammi. Per avere gli euro al grammo:

1. dividi il prezzo in dollari per 31,1035;
2. dividi il risultato per il cambio euro/dollaro.

Il valore vale per l'oro puro (24 carati). L'oro 18 carati ne contiene il 75%, quindi vale circa tre quarti. Un compro oro paga meno della quotazione, perché trattiene il suo margine.

## Quando l'oro scende
Non sale sempre. Può restare fermo o perdere valore per anni, soprattutto quando i tassi reali salgono e le Borse vanno bene. Dopo il picco del 2011, per esempio, ci sono voluti circa nove anni per tornare su quei livelli in dollari.""",
     "faq": [("L'oro protegge dall'inflazione?", "Su periodi molto lunghi ha conservato gran parte del suo potere d'acquisto. Su pochi anni il legame è debole: può scendere anche mentre i prezzi salgono."),
             ("Quanti grammi pesa un'oncia d'oro?", "Un'oncia troy, l'unità usata per i metalli preziosi, pesa 31,1035 grammi."),
             ("Perché il compro oro paga meno della quotazione?", "Perché la quotazione riguarda oro puro in grandi quantità. Il negozio valuta i carati e trattiene un margine per fusione, costi e guadagno.")],
     "collegate": ["inflazione", "tassi-bce", "euro-dollaro"]},

    {"nome": "spread", "file": "cos-e-lo-spread-btp-bund.html",
     "titolo": "Cos'è lo spread BTP-Bund, spiegato semplice",
     "descr": "Lo spread BTP-Bund è la differenza di rendimento tra titoli italiani e tedeschi a 10 anni. Cosa significa, come si calcola e cosa cambia per mutui e risparmi.",
     "breve": "Lo spread è la differenza tra il rendimento dei BTP italiani a 10 anni e quello dei Bund tedeschi con la stessa durata. Più è alto, più l'Italia deve pagare per farsi prestare soldi rispetto alla Germania.",
     "testo": """## Come si calcola lo spread
Lo Stato italiano si finanzia vendendo titoli, tra cui i **BTP**. La Germania fa lo stesso con i **Bund**, considerati tra i titoli più sicuri d'Europa. Lo spread confronta i due rendimenti:

| Titolo a 10 anni | Rendimento (esempio) |
|---|---|
| BTP italiano | 3,50% |
| Bund tedesco | 2,50% |
| **Spread** | **1,00% = 100 punti base** |

Un **punto base** è un centesimo di punto percentuale: 100 punti base fanno l'1%.

## Perché sale e perché scende
- **Sale** quando gli investitori vedono più rischio in Italia: conti pubblici in peggioramento, crisi di governo, crescita debole.
- **Scende** quando aumenta la fiducia, o quando la BCE interviene a sostegno dei titoli di Stato.
- Può muoversi anche per colpa della Germania: se il rendimento del Bund sale più di quello del BTP, lo spread si riduce senza che l'Italia sia migliorata.

Nel novembre 2011, in piena crisi del debito, lo spread superò i 500 punti.

## Cosa cambia per te
- **Tasse e spesa pubblica**: interessi più alti sul debito lasciano meno soldi per il resto. L'effetto è graduale, perché riguarda solo i titoli nuovi.
- **Mutui**: le rate dei mutui già in corso non dipendono dallo spread. I variabili seguono l'Euribor, i fissi restano fermi. Uno spread alto a lungo può però rendere più cari i prestiti nuovi.
- **BTP in portafoglio**: se i rendimenti salgono, il prezzo dei BTP già emessi scende. Chi li tiene fino alla scadenza riceve comunque il capitale nominale, salvo insolvenza dello Stato.

## Lo spread non dice tutto
Conta anche il **livello dei rendimenti**. Con uno spread a 100 punti l'Italia paga il 2% se il Bund è all'1%, ma il 4% se il Bund è al 3%: stesso spread, costo doppio.""",
     "faq": [("Cosa vuol dire spread a 100 punti?", "Che un BTP a 10 anni rende l'1% in più di un Bund tedesco con la stessa durata."),
             ("Lo spread fa aumentare la rata del mutuo?", "Non direttamente. La rata di un mutuo variabile segue l'Euribor, legato ai tassi della BCE. Uno spread alto per molto tempo può rendere più costosi i nuovi prestiti."),
             ("È meglio uno spread alto o basso?", "Per i conti pubblici è meglio basso: significa che l'Italia si finanzia a un costo vicino a quello tedesco.")],
     "collegate": ["tassi-bce", "inflazione", "ftse-mib"]},

    {"nome": "bitcoin", "file": "perche-bitcoin-sale-e-scende.html", "oggi": "bitcoin",
     "titolo": "Perché il Bitcoin sale e scende così tanto?",
     "descr": "Da cosa dipende il prezzo del Bitcoin: offerta limitata, halving, ETF, tassi d'interesse ed emotività del mercato. Spiegato in parole semplici.",
     "breve": "Il prezzo del Bitcoin dipende solo da quanti vogliono comprarlo e quanti vogliono venderlo. L'offerta è quasi fissa, quindi ogni cambio di umore, di tassi o di afflusso di denaro si scarica tutto sul prezzo.",
     "testo": """## Perché è così instabile
### L'offerta non si adatta
Non ci saranno mai più di **21 milioni** di bitcoin. Se la domanda aumenta, nessuno può produrne di più per calmare il prezzo. Vale anche al contrario: se tutti vendono, nessuno può ritirarne.

### Non c'è un valore di riferimento
Un'azienda ha utili, un'obbligazione paga interessi. Il Bitcoin no: vale quanto il mercato è disposto a pagarlo in quel momento. Per questo le aspettative contano moltissimo.

### Non si ferma mai
Si scambia 24 ore su 24, sette giorni su sette. Una notizia del sabato notte muove subito il prezzo, spesso con pochi scambi, quindi in modo più brusco.

## Cosa lo muove
- **Gli ETF.** Dal gennaio 2024 negli Stati Uniti esistono ETF che comprano Bitcoin per conto dei risparmiatori. I soldi che entrano o escono si vedono sul prezzo.
- **I tassi d'interesse.** Quando i tassi scendono, gli investitori cercano rendimento in attività rischiose. Quando salgono, spesso succede il contrario.
- **L'halving.** Circa ogni quattro anni la ricompensa per chi crea nuovi bitcoin si dimezza. L'ultimo, nell'aprile 2024, l'ha portata a 3,125 bitcoin per blocco.
- **I debiti.** Molti scommettono con denaro preso in prestito. Se il prezzo va contro di loro, le posizioni vengono chiuse in automatico e il movimento si amplifica.
- **Le regole.** Divieti, autorizzazioni e cause legali cambiano rapidamente l'umore.

## Come si misura l'umore
L'indice **Crypto Fear & Greed** va da 0 (paura estrema) a 100 (avidità estrema). Descrive il clima di oggi, non prevede il prezzo di domani. Lo trovi aggiornato nella pagina [Mercati](../mercati.html).

## Cosa tenere a mente
In passato il Bitcoin ha perso più volte oltre il 70% dal suo massimo. È un'attività ad alto rischio: si può perdere gran parte di quanto investito.""",
     "faq": [("Quanti bitcoin esistono?", "Il massimo previsto è di 21 milioni. La gran parte è già stata creata e gli ultimi arriveranno intorno al 2140."),
             ("Cos'è l'halving?", "È il dimezzamento, circa ogni quattro anni, dei nuovi bitcoin assegnati a chi convalida le transazioni. Rallenta la crescita dell'offerta."),
             ("Il Bitcoin si scambia anche nel weekend?", "Sì, sempre: 24 ore su 24, tutti i giorni, festivi compresi.")],
     "collegate": ["etf", "tassi-bce", "oro"]},

    {"nome": "ftse-mib", "file": "cos-e-il-ftse-mib.html", "oggi": "ftsemib",
     "titolo": "Cos'è il FTSE MIB e come funziona",
     "descr": "Il FTSE MIB è l'indice delle 40 principali azioni della Borsa di Milano. Come si calcola, quali settori pesano di più, orari e cosa significa se sale.",
     "breve": "Il FTSE MIB è l'indice più importante della Borsa di Milano: riassume in un solo numero l'andamento di 40 tra le società più grandi e più scambiate di Piazza Affari.",
     "testo": """## Come funziona
Un indice è come una media: invece di guardare 40 azioni una per una, guardi un numero solo. Nel FTSE MIB però le aziende **non contano tutte allo stesso modo**. Pesa di più chi ha più azioni disponibili sul mercato e un valore maggiore, il cosiddetto flottante.

Un esempio semplificato con due titoli:

| Azienda | Peso | Variazione | Effetto sull'indice |
|---|---|---|---|
| Grande banca | 10% | +2% | +0,20% |
| Azienda più piccola | 1% | +2% | +0,02% |

Lo stesso rialzo, sull'indice, vale dieci volte tanto.

## Quali settori pesano
A Milano contano molto **banche e assicurazioni**, poi energia, servizi pubblici, auto, industria e lusso. La tecnologia ha un peso molto minore che a Wall Street. Ecco perché il FTSE MIB reagisce tanto alle decisioni sui tassi della BCE.

## Orari di Piazza Affari
La Borsa di Milano è aperta dal lunedì al venerdì. La contrattazione continua va dalle **9:00 alle 17:30**, seguita da una breve asta di chiusura.

## Cosa vuol dire se sale dell'1%
Che, nel complesso e tenendo conto dei pesi, quelle 40 società valgono circa l'1% in più rispetto alla chiusura precedente. Non vuol dire che siano salite tutte, né che l'economia italiana stia andando bene: molte di queste aziende guadagnano soprattutto all'estero.

## Attenzione ai dividendi
Quando una società stacca il [dividendo](cos-e-un-dividendo.html), il suo prezzo scende di un importo simile. In primavera, quando molte grandi aziende lo fanno lo stesso giorno, il FTSE MIB può aprire in calo senza che ci sia una cattiva notizia.""",
     "faq": [("Quante aziende ci sono nel FTSE MIB?", "40, riviste periodicamente: chi perde i requisiti di dimensione e scambi esce e viene sostituito."),
             ("A che ora apre e chiude la Borsa di Milano?", "La contrattazione continua va dalle 9:00 alle 17:30, dal lunedì al venerdì, esclusi i festivi di Borsa."),
             ("Si può comprare il FTSE MIB?", "Non direttamente, perché è un indice. Esistono però ETF che ne replicano l'andamento.")],
     "collegate": ["etf", "dividendo", "wall-street"]},

    {"nome": "inflazione", "file": "cos-e-l-inflazione.html", "calcolo": "inflazione",
     "titolo": "Cos'è l'inflazione e quanto ti costa davvero",
     "descr": "Cos'è l'inflazione in parole semplici, da cosa nasce e quanto valore perdono i soldi fermi sul conto. Con calcolatore del potere d'acquisto.",
     "breve": "L'inflazione è l'aumento generale dei prezzi nel tempo. Con la stessa somma compri meno cose: i soldi fermi sul conto restano uguali come numero, ma perdono potere d'acquisto.",
     "testo": """## Come si misura
L'Istat segue ogni mese i prezzi di un **paniere**: centinaia di beni e servizi che rappresentano la spesa delle famiglie, dal pane alla benzina, dall'affitto al telefono. La variazione rispetto allo stesso mese dell'anno prima è l'inflazione annua.

Il tuo carovita personale può essere diverso. Chi usa molto l'auto sente di più i rincari dei carburanti, chi è in affitto quelli della casa.

## Da dove nasce
- **Troppa domanda**: se tutti vogliono comprare e i prodotti non bastano, i prezzi salgono.
- **Costi più alti**: se aumentano energia e materie prime, le aziende scaricano una parte sul prezzo finale.
- **Aspettative**: se tutti si aspettano rincari, chiedono stipendi e prezzi più alti in anticipo, e i rincari arrivano davvero.

Nel 2022, con la crisi dell'energia, l'inflazione media in Italia arrivò all'8,1%, il valore più alto dalla metà degli anni Ottanta.

## Chi perde e chi guadagna
- **Perde** chi tiene molti soldi fermi e chi ha uno stipendio o una pensione che non si adegua.
- **Guadagna** chi ha un debito a tasso fisso: la rata resta uguale, mentre stipendi e prezzi intorno salgono.

## Perché l'obiettivo è il 2% e non zero
La BCE punta al **2% nel medio periodo**. Un'inflazione bassa e stabile lascia margine contro il rischio opposto, la **deflazione**: se i prezzi scendono, le persone rimandano gli acquisti, le aziende vendono meno e l'economia si ferma.

## Se l'inflazione cala, i prezzi scendono?
No, ed è l'equivoco più comune. Se passa dall'8% al 2%, i prezzi **continuano a salire**, solo più lentamente. Per vederli scendere in generale servirebbe un'inflazione negativa.""",
     "faq": [("Cosa succede ai soldi sul conto con l'inflazione?", "Restano gli stessi come cifra, ma comprano meno. Con prezzi in crescita del 2% l'anno, dopo 10 anni 10.000 euro comprano quanto circa 8.200 euro di oggi."),
             ("Se l'inflazione scende, i prezzi calano?", "No. Significa che aumentano più lentamente. I prezzi calano in generale solo se l'inflazione diventa negativa."),
             ("Chi controlla l'inflazione nell'area euro?", "La Banca centrale europea, che usa soprattutto i tassi d'interesse per tenerla vicina al 2% nel medio periodo.")],
     "collegate": ["tassi-bce", "interesse-composto", "oro"]},

    {"nome": "tassi-bce", "file": "tassi-bce-e-mutui.html",
     "titolo": "Tassi BCE: perché cambiano e cosa succede al mutuo",
     "descr": "Perché la BCE alza o abbassa i tassi, ogni quanto decide e cosa cambia per mutui variabili e fissi, risparmi e Borsa. Con un esempio di rata.",
     "breve": "La BCE alza i tassi per frenare l'inflazione e li abbassa per sostenere l'economia. Chi ha un mutuo variabile se ne accorge presto, chi ha un fisso già firmato no.",
     "testo": """## Cosa sono i tassi della BCE
Sono il prezzo del denaro tra la Banca centrale europea e le banche. Il più importante oggi è il **tasso sui depositi**: quanto ricevono le banche se lasciano soldi alla BCE. Da lì l'effetto passa a prestiti, mutui e conti deposito.

## Perché li cambia
| Situazione | Cosa fa la BCE | Effetto cercato |
|---|---|---|
| Prezzi che corrono troppo | Alza i tassi | Prestiti più cari, meno spesa, prezzi più calmi |
| Economia debole, prezzi fermi | Abbassa i tassi | Prestiti più economici, più spesa e investimenti |

L'obiettivo è un'[inflazione](cos-e-l-inflazione.html) del 2% nel medio periodo. Gli effetti non sono immediati: servono molti mesi perché una decisione arrivi all'economia reale.

## Cosa succede al mutuo
**Mutuo variabile.** La rata segue l'**Euribor**, che si muove in base ai tassi della BCE e a quelli attesi. Ecco un esempio con 150.000 euro in 20 anni:

| Tasso | Rata al mese |
|---|---|
| 3% | circa 832 € |
| 4% | circa 909 € |

Un punto in più costa circa 77 euro al mese. Per i tuoi numeri usa il [calcolatore della rata](calcolo-rata-mutuo.html).

**Mutuo fisso già firmato.** Non cambia nulla fino alla fine.

**Mutuo fisso nuovo.** Dipende dall'**IRS**, che riflette quello che i mercati si aspettano per gli anni futuri. Per questo a volte i fissi scendono prima ancora che la BCE si muova.

## E i risparmi?
Con tassi alti rendono di più conti deposito e nuovi titoli di Stato. Con tassi in calo rendono meno i nuovi, ma sale il prezzo delle obbligazioni già emesse. Un confronto con i numeri: [quanto rendono 10.000 euro](quanto-rendono-10000-euro.html). Le azioni di solito gradiscono tassi più bassi, le banche un po' meno.

## Quando decide
Il Consiglio direttivo si riunisce per la politica monetaria **circa ogni sei settimane**, di giovedì salvo eccezioni. La decisione esce alle 14:15 e la conferenza stampa inizia alle 14:45. Spesso i mercati si muovono di più per le parole sul futuro che per la decisione stessa.""",
     "faq": [("Ogni quanto la BCE decide sui tassi?", "Circa ogni sei settimane, cioè otto volte l'anno."),
             ("Se la BCE abbassa i tassi, il mio mutuo scende?", "Se è variabile sì, di solito con qualche settimana o mese di ritardo, perché segue l'Euribor. Se è fisso ed è già firmato no."),
             ("Che differenza c'è tra Euribor e IRS?", "L'Euribor è il riferimento a breve termine per i mutui variabili. L'IRS è quello a lungo termine usato per fissare il tasso dei mutui fissi.")],
     "collegate": ["rata-mutuo", "inflazione", "spread"]},

    {"nome": "etf", "file": "cos-e-un-etf.html",
     "titolo": "Cos'è un ETF e come funziona, spiegato semplice",
     "descr": "Cos'è un ETF, come replica un indice, quanto costa, differenze con i fondi tradizionali e quali sono i rischi. Guida per chi parte da zero.",
     "breve": "Un ETF è un fondo quotato in Borsa che di solito copia un indice. Con un solo acquisto hai una piccola parte di decine o centinaia di titoli, a costi in genere bassi.",
     "testo": """## Un esempio
L'indice S&P 500 raccoglie circa 500 grandi aziende americane. Comprarle tutte costerebbe troppo. Un ETF sull'S&P 500 lo fa per te: tu compri una quota in Borsa, come fosse un'azione, e il suo valore segue quello dell'indice.

La sigla sta per *Exchange Traded Fund*, cioè fondo scambiato in Borsa.

## ETF e fondi tradizionali
| | ETF | Fondo attivo tradizionale |
|---|---|---|
| Obiettivo | Copiare un indice | Cercare di fare meglio dell'indice |
| Costo annuo | Spesso 0,05%-0,50% | Spesso 1%-2% |
| Come si compra | In Borsa, durante la giornata | Di solito in banca o online, prezzo a fine giornata |

La differenza sembra piccola, ma ogni anno si somma. Su orizzonti lunghi i costi pesano molto, come mostra l'[interesse composto](interesse-composto-calcolo.html).

## Le parole da conoscere
- **TER**: il costo annuo di gestione. È già tolto dal valore della quota, non lo paghi a parte.
- **Accumulazione o distribuzione**: i dividendi vengono reinvestiti nel fondo oppure versati sul tuo conto.
- **Replica fisica o sintetica**: l'ETF possiede davvero i titoli oppure ne riproduce l'andamento con contratti finanziari.
- **UCITS**: la sigla dei fondi che rispettano le regole europee a tutela dei risparmiatori.

## I rischi
- **Mercato**: se l'indice scende del 30%, l'ETF scende di circa il 30%. Diversificare riduce il rischio della singola azienda, non quello di un crollo generale.
- **Cambio**: se l'ETF investe in dollari, conta anche il [cambio euro/dollaro](come-si-legge-cambio-euro-dollaro.html).
- **Concentrazione**: un ETF su un solo settore o un solo Paese è molto meno diversificato di uno mondiale.
- **Leva**: gli ETF "2x" o "3x" amplificano i movimenti giornalieri e non sono pensati per essere tenuti a lungo.

## E se la società che lo gestisce fallisce?
Il patrimonio del fondo è separato da quello della società di gestione. Il rischio principale resta quindi l'andamento dei titoli che contiene.""",
     "faq": [("Quanti soldi servono per comprare un ETF?", "Basta il prezzo di una quota, spesso da poche decine a qualche centinaio di euro, più le commissioni. Alcuni intermediari permettono anche frazioni di quota."),
             ("Con un ETF si può perdere tutto?", "Con un ETF molto diversificato è estremamente improbabile, ma perdite del 30-50% durante una crisi sono già successe. Con ETF a leva o molto specifici il rischio è più alto."),
             ("Cosa vuol dire TER?", "È il costo totale annuo del fondo in percentuale. Un TER dello 0,20% significa circa 2 euro l'anno ogni 1.000 investiti.")],
     "collegate": ["interesse-composto", "ftse-mib", "wall-street"]},

    {"nome": "petrolio", "file": "differenza-brent-wti.html", "oggi": "petrolio",
     "titolo": "Brent e WTI: che differenza c'è tra i due petroli",
     "descr": "Brent e WTI sono i due prezzi di riferimento del petrolio. Da dove arrivano, perché costano diverso e quanto pesano sul prezzo della benzina.",
     "breve": "Il Brent è il riferimento del petrolio per l'Europa e gran parte del mondo, il WTI quello degli Stati Uniti. Sono entrambi greggi leggeri e di buona qualità, ma hanno origine e logistica diverse.",
     "testo": """## Le differenze in una tabella
| | Brent | WTI |
|---|---|---|
| Origine | Mare del Nord | Stati Uniti, soprattutto Texas |
| Riferimento per | Europa, Africa, Medio Oriente | Nord America |
| Consegna | Via mare | Cushing, in Oklahoma, via oleodotto |
| Qualità | Leggero, poco zolfo | Leggermente più leggero e con meno zolfo |

WTI sta per *West Texas Intermediate*. Dal 2023 anche un greggio americano, il WTI Midland, entra nel calcolo del prezzo di riferimento del Brent.

## Perché il Brent di solito costa di più
Il Brent si carica direttamente sulle navi, quindi raggiunge facilmente chi paga meglio. Il WTI arriva in un punto interno degli Stati Uniti: se lì i depositi si riempiono, il prezzo scende. Il caso estremo è del 20 aprile 2020, quando il contratto WTI in scadenza finì **sotto zero**: con la domanda crollata, chi doveva ritirare il petrolio non sapeva dove metterlo.

## Cosa muove il prezzo
- **OPEC+**: il gruppo dei grandi produttori decide se estrarre di più o di meno.
- **Tensioni geopolitiche**: basta il timore di un blocco, per esempio nello Stretto di Hormuz, per far salire le quotazioni.
- **Crescita economica**: più fabbriche e viaggi, più consumo.
- **Scorte americane**: il dato settimanale muove spesso i prezzi.
- **Dollaro**: il petrolio si paga in dollari, quindi per l'Europa conta anche il cambio.

## E la benzina?
Il petrolio è solo una parte del prezzo alla pompa. In Italia **accise e IVA** pesano per circa la metà o più. Per questo, se il greggio cala del 10%, la benzina scende molto meno, e di solito con qualche giorno o settimana di ritardo.

## Quanto è un barile
Un barile corrisponde a **circa 159 litri**, cioè 42 galloni americani.""",
     "faq": [("Quanti litri ci sono in un barile di petrolio?", "Circa 159 litri, pari a 42 galloni americani."),
             ("Perché se il petrolio scende la benzina non cala subito?", "Perché gran parte del prezzo è fatta di tasse fisse e perché i distributori vendono scorte comprate prima. Il calo arriva in ritardo e in misura minore."),
             ("Quale prezzo guardare in Italia?", "Il Brent, che è il riferimento per l'Europa.")],
     "collegate": ["inflazione", "euro-dollaro", "oro"]},

    {"nome": "euro-dollaro", "file": "come-si-legge-cambio-euro-dollaro.html", "oggi": "eurusd", "calcolo": "cambio",
     "titolo": "Come si legge il cambio euro dollaro (EUR/USD)",
     "descr": "Cosa significa EUR/USD, come convertire euro in dollari e viceversa, cosa muove il cambio e a chi conviene un euro forte. Con convertitore.",
     "breve": "EUR/USD dice quanti dollari servono per comprare un euro. Se il numero sale, l'euro si rafforza; se scende, si rafforza il dollaro.",
     "testo": """## La regola per non sbagliare
La **prima** valuta è quella che compri, la **seconda** è quella con cui paghi. EUR/USD a 1,10 vuol dire che 1 euro vale 1,10 dollari.

- Da euro a dollari: **moltiplica** per il cambio. 100 € × 1,10 = 110 $.
- Da dollari a euro: **dividi** per il cambio. 100 $ ÷ 1,10 = 90,91 €.

## Quanto cambia in pratica
Una spesa di 1.000 dollari, tra hotel e ristoranti, con due cambi diversi:

| EUR/USD | Costo in euro |
|---|---|
| 1,05 | circa 952 € |
| 1,15 | circa 870 € |

Con l'euro più forte risparmi circa 80 euro sulla stessa spesa.

## A chi conviene un euro forte
- **Conviene** a chi viaggia negli Stati Uniti e a chi importa energia e materie prime, pagate in dollari. Aiuta anche a frenare l'inflazione.
- **Non conviene** alle aziende europee che esportano in America, perché i loro prodotti diventano più cari.
- **Chi investe in azioni americane** senza copertura perde qualcosa quando l'euro sale, anche se i titoli restano fermi.

## Cosa lo muove
- **La differenza tra i tassi** di BCE e Federal Reserve. I capitali tendono ad andare dove rendono di più.
- **I dati economici**, come inflazione e lavoro negli Stati Uniti, perché cambiano le attese sui tassi.
- **La paura**: nelle crisi il dollaro spesso si rafforza, perché è considerato un rifugio.

## Perché la banca ti dà un cambio diverso
Il valore che leggi online è quello tra grandi operatori. Banche, carte e sportelli aggiungono un margine. Se all'estero un terminale ti chiede se pagare in euro o in valuta locale, di solito costa meno la **valuta locale**.""",
     "faq": [("Cosa vuol dire EUR/USD a 1,10?", "Che un euro vale 1,10 dollari."),
             ("Come converto i dollari in euro?", "Dividi i dollari per il cambio EUR/USD. Con il cambio a 1,10, 100 dollari sono circa 90,91 euro."),
             ("Quando il mercato dei cambi è aperto?", "24 ore su 24 nei giorni feriali, dalla domenica sera al venerdì sera, ora italiana.")],
     "collegate": ["tassi-bce", "petrolio", "wall-street"]},

    {"nome": "interesse-composto", "file": "interesse-composto-calcolo.html", "calcolo": "composto",
     "titolo": "Interesse composto: cos'è e calcolatore",
     "descr": "Cos'è l'interesse composto, la formula spiegata con esempi e un calcolatore gratuito con versamento mensile. Quanto diventano 1.000 € in 10, 20 e 30 anni.",
     "breve": "L'interesse composto è quando gli interessi guadagnati producono a loro volta altri interessi. All'inizio la differenza sembra minima, con il tempo diventa enorme.",
     "testo": """## La formula
**Capitale finale = capitale iniziale × (1 + tasso) ^ anni**

Con 1.000 euro al 5% l'anno, senza aggiungere altro:

| Anni | Interesse semplice | Interesse composto |
|---|---|---|
| 10 | 1.500 € | 1.629 € |
| 20 | 2.000 € | 2.653 € |
| 30 | 2.500 € | 4.322 € |

Nei primi 10 anni la differenza è di 129 euro. Dopo 30 anni supera i 1.800.

## La regola del 72
Per sapere in quanti anni raddoppia una somma, dividi 72 per il tasso. Al 4% servono circa 18 anni, al 6% circa 12. È un'approssimazione, ma funziona bene con tassi tra il 2% e il 10%.

## Perché il tempo conta più della cifra
Prendi due persone, con un rendimento ipotetico del 5% annuo:

- Anna versa 100 euro al mese dai 25 ai 35 anni, poi smette. Ha versato 12.000 euro.
- Bruno versa 100 euro al mese dai 35 ai 65 anni. Ha versato 36.000 euro.

A 65 anni Anna ha circa 66.700 euro e Bruno circa 81.500. Bruno ha versato il triplo, ma il suo capitale è più alto solo del 22%.

## Le cose che la formula non dice
- **I rendimenti veri non sono costanti.** Un investimento che rende in media il 5% può fare +20% un anno e −15% quello dopo.
- **I costi si compongono anche loro.** Un punto di spese l'anno riduce molto il risultato finale.
- **L'inflazione** riduce ciò che potrai comprare: vedi il calcolatore nella guida sull'[inflazione](cos-e-l-inflazione.html).
- **Le tasse** sui guadagni vanno tolte dal risultato.

## Vale anche per i debiti
Lo stesso meccanismo lavora contro di te con i debiti che si accumulano, per esempio le carte di credito a rate. Al 18% annuo, un debito non pagato raddoppia in circa quattro anni.""",
     "faq": [("Quanto diventano 1.000 euro al 5% in 10 anni?", "Circa 1.629 euro con l'interesse composto annuale, contro i 1.500 dell'interesse semplice. Prima di tasse e costi."),
             ("Cos'è la regola del 72?", "Un trucco per stimare gli anni necessari a raddoppiare un capitale: 72 diviso il tasso annuo. Al 6% servono circa 12 anni."),
             ("Che differenza c'è tra interesse semplice e composto?", "Con il semplice gli interessi si calcolano solo sul capitale iniziale. Con il composto anche sugli interessi già maturati.")],
     "collegate": ["etf", "inflazione", "dividendo"]},

    {"nome": "wall-street", "file": "orari-wall-street-ora-italiana.html", "oggi": "sp500",
     "titolo": "A che ora apre Wall Street in Italia? Orari e festivi",
     "descr": "Orari di apertura e chiusura di Wall Street in ora italiana, pre-market e after-hours, settimane con orario diverso e giorni di chiusura.",
     "breve": "Wall Street apre alle 15:30 e chiude alle 22:00, ora italiana, dal lunedì al venerdì. Per qualche settimana l'anno, quando l'ora legale non coincide, apre alle 14:30 e chiude alle 21:00.",
     "testo": """## Gli orari in ora italiana
| Fase | Ora italiana | Ora di New York |
|---|---|---|
| Pre-market | 10:00-15:30 | 4:00-9:30 |
| **Sessione normale** | **15:30-22:00** | **9:30-16:00** |
| After-hours | 22:00-2:00 | 16:00-20:00 |

Valgono sia per il New York Stock Exchange sia per il Nasdaq. Fuori dalla sessione normale gli scambi sono pochi e i prezzi più instabili.

## Le settimane in cui cambia tutto
Italia e Stati Uniti cambiano l'ora in date diverse. In questi periodi la differenza scende da sei a cinque ore e la Borsa apre alle **14:30**:

- **a marzo**, dalla seconda domenica all'ultima domenica del mese;
- **in autunno**, dall'ultima domenica di ottobre alla prima domenica di novembre.

## Quando è chiusa
Wall Street resta chiusa nel weekend e in questi festivi americani: Capodanno, Martin Luther King Day (gennaio), Presidents' Day (febbraio), Venerdì Santo, Memorial Day (maggio), Juneteenth (19 giugno), Independence Day (4 luglio), Labor Day (settembre), Thanksgiving (novembre) e Natale.

In alcune giornate, come il venerdì dopo Thanksgiving e spesso la vigilia di Natale, chiude in anticipo alle **19:00** ora italiana.

## I momenti più movimentati
- **14:30**: di solito escono i dati americani su lavoro e inflazione, un'ora prima dell'apertura.
- **15:30-16:30**: la prima ora concentra molti scambi.
- **20:00**: nei giorni di riunione, la Federal Reserve annuncia i tassi a quest'ora.
- **21:00-22:00**: l'ultima ora, quando i grandi fondi sistemano le posizioni.

## Gli indici da seguire
- **S&P 500**: circa 500 grandi aziende, il più rappresentativo.
- **Nasdaq**: molto esposto alla tecnologia. Vedi il [Nasdaq oggi](../nasdaq-oggi.html).
- **Dow Jones**: 30 grandi gruppi storici. Vedi il [Dow Jones oggi](../dow-jones-oggi.html).""",
     "faq": [("A che ora apre la Borsa americana in Italia?", "Alle 15:30. Per alcune settimane tra marzo e l'inizio di novembre, quando l'ora legale non coincide, alle 14:30."),
             ("A che ora chiude Wall Street?", "Alle 22:00 ora italiana, oppure alle 21:00 nelle settimane di orario sfasato."),
             ("Wall Street è aperta nei festivi italiani?", "Spesso sì: conta il calendario americano. È aperta per esempio il 25 aprile, il 1° maggio e il 15 agosto, se non cadono nel weekend.")],
     "collegate": ["ftse-mib", "etf", "euro-dollaro"]},

    {"nome": "dividendo", "file": "cos-e-un-dividendo.html", "calcolo": "dividendo",
     "titolo": "Cos'è un dividendo, quando si paga e come si calcola",
     "descr": "Cos'è un dividendo, cosa significa data di stacco, come si calcola il rendimento e quante tasse si pagano in Italia. Con calcolatore.",
     "breve": "Il dividendo è la parte di utili che un'azienda distribuisce ai suoi azionisti. Si riceve per ogni azione posseduta, ma non è garantito: la società può ridurlo o sospenderlo.",
     "testo": """## Le date che contano
- **Data di stacco**: da questo giorno chi compra l'azione non ha più diritto al dividendo in arrivo. Per averlo devi possederla già alla chiusura del giorno di Borsa precedente.
- **Data di pagamento**: quando i soldi arrivano sul conto, di solito due giorni dopo lo stacco.

## Perché l'azione scende allo stacco
Se un'azione vale 10 euro e stacca 0,50 euro, il giorno dello stacco parte in teoria da 9,50. I soldi sono usciti dall'azienda e finiti in tasca agli azionisti. Comprare il giorno prima solo per incassare il dividendo, quindi, **non è un guadagno gratis**: sul dividendo si pagano pure le tasse.

## Come si calcola il rendimento
**Rendimento = dividendo annuo ÷ prezzo dell'azione × 100**

Con 0,50 euro di dividendo e un prezzo di 10 euro, il rendimento è del 5%.

## Un rendimento altissimo è sempre un bene?
No, può essere un segnale d'allarme. Se il prezzo crolla da 10 a 5 euro, lo stesso dividendo rende sulla carta il 10%. Ma se il prezzo è crollato perché l'azienda è in difficoltà, quel dividendo potrebbe essere tagliato.

Un dato utile è il **payout**, la quota di utili distribuita. Se supera il 100%, l'azienda paga più di quanto guadagna, e non può farlo a lungo.

## Le tasse
In Italia, per una persona fisica, sui dividendi si applica di norma il **26%**. Su 100 euro lordi ne restano 74. Per le azioni estere si aggiunge spesso una ritenuta nel Paese di origine.

## Non tutte lo pagano
Molte aziende in crescita, soprattutto tecnologiche, preferiscono reinvestire gli utili. Altre ricomprano le proprie azioni, cosa che tende a sostenerne il prezzo. Banche, energia e servizi pubblici sono invece tra i settori che a Milano distribuiscono di più.""",
     "faq": [("Quando bisogna comprare per ricevere il dividendo?", "Entro la chiusura del giorno di Borsa prima della data di stacco."),
             ("Quante tasse si pagano sui dividendi?", "Per le persone fisiche in Italia di norma il 26%. Sulle azioni estere può aggiungersi una ritenuta del Paese di origine."),
             ("Ogni quanto si pagano i dividendi?", "Dipende dall'azienda: in Italia di solito una o due volte l'anno, negli Stati Uniti spesso ogni tre mesi.")],
     "collegate": ["ftse-mib", "etf", "interesse-composto"]},

    {"nome": "rata-mutuo", "file": "calcolo-rata-mutuo.html", "calcolo": "mutuo", "data": "2026-12-30",
     "titolo": "Calcolo rata mutuo: calcolatore e tabella",
     "descr": "Calcola gratis la rata del mutuo: importo, tasso e anni. Con i tassi medi in Italia dai dati BCE, la tabella delle rate per 100.000 € e gli interessi totali.",
     "breve": "La rata dipende da tre cose: importo, tasso e durata. Allungare gli anni abbassa la rata, ma fa pagare molti più interessi.",
     "testo": """## Come si calcola la rata
In Italia quasi tutti i mutui usano la rata costante (ammortamento "alla francese"). La formula è:

**Rata = importo × r / (1 − (1 + r)^−n)**

dove *r* è il tasso annuo diviso 12 e *n* è il numero di mesi. Il calcolatore qui sopra lo fa per te.

## Durata: rata bassa o meno interessi?
Esempio con 150.000 euro al 3,5%:

| Anni | Rata al mese | Interessi totali |
|---|---|---|
| 15 | circa 1.072 € | circa 43.000 € |
| 20 | circa 870 € | circa 58.800 € |
| 25 | circa 751 € | circa 75.300 € |
| 30 | circa 674 € | circa 92.500 € |

Passando da 20 a 30 anni la rata scende di circa 196 euro, ma gli interessi crescono di quasi 34.000.

## Fisso o variabile
- **Fisso:** la rata non cambia mai. Sai fin dall'inizio quanto pagherai.
- **Variabile:** la rata segue l'Euribor, quindi può scendere o salire. Per capire perché si muove leggi la guida sui [tassi della BCE](tassi-bce-e-mutui.html).

Per un variabile prova a rifare il conto con uno o due punti in più: se quella rata ti metterebbe in difficoltà, è bene saperlo prima.

## TAN e TAEG: quale guardare
Il **TAN** è il tasso puro, quello che serve per calcolare la rata. Il **TAEG** comprende anche buona parte delle spese, come istruttoria e perizia. Per confrontare due offerte guarda il TAEG.

## Cosa manca nella rata
Oltre alla rata ci sono costi che il calcolatore non conta: assicurazione sulla casa, perizia, notaio, imposte. Chiedi alla banca il documento **PIES**, che riassume tutte le condizioni dell'offerta.""",
     "faq": [("Quanto si paga al mese per un mutuo di 100.000 euro?", "Al 3,5% circa 580 euro in 20 anni, 501 in 25 e 449 in 30, solo per capitale e interessi. Con un altro tasso usa il calcolatore."),
             ("Perché all'inizio pago quasi solo interessi?", "Gli interessi si calcolano sul debito che resta. All'inizio il debito è alto, quindi la parte di interessi pesa di più; con gli anni cresce la parte di capitale."),
             ("Quanto cambia la rata se il tasso sale di un punto?", "Su 150.000 euro in 20 anni, passando dal 3% al 4%, la rata sale di circa 77 euro al mese.")],
     "collegate": ["tassi-bce", "diecimila-euro", "inflazione"]},

    {"nome": "diecimila-euro", "file": "quanto-rendono-10000-euro.html", "calcolo": "risparmi", "data": "2026-12-30",
     "titolo": "Quanto rendono 10.000 euro: conto, deposito e titoli di Stato",
     "descr": "Quanto rendono 10.000 euro su conto corrente, deposito vincolato e titoli di Stato, al netto di tasse e bollo. Calcolatore gratuito con i tassi medi della BCE.",
     "breve": "Dipende dal tasso, dalle tasse e dal tempo. Su un conto corrente di solito rendono quasi nulla, e il bollo può mangiarsi gli interessi. Depositi e titoli di Stato rendono di più, ma con vincoli diversi.",
     "testo": """## Le tasse cambiano il risultato
| Dove | Tassa sugli interessi | Bollo |
|---|---|---|
| Conto corrente | 26% | 34,20 € l'anno se la giacenza media supera 5.000 € |
| Conto deposito | 26% | 0,20% l'anno |
| Titoli di Stato italiani | 12,5% | 0,20% l'anno |

A parità di tasso lordo, quindi, un titolo di Stato lascia più soldi in tasca di un conto deposito. Regole per le persone fisiche, controllate a dicembre 2026: possono cambiare con le nuove leggi.

## Che differenza c'è tra i tre
- **Conto corrente:** i soldi sono sempre disponibili, ma rendono poco.
- **Conto deposito vincolato:** il tasso è fissato all'inizio, ma i soldi restano fermi fino alla scadenza. A volte si possono riavere prima, perdendo gli interessi.
- **Titoli di Stato:** se li tieni fino alla scadenza ricevi il valore nominale. Se vendi prima, il prezzo può essere più basso di quanto hai pagato.

Conti e depositi sono coperti dal Fondo interbancario di tutela dei depositi fino a 100.000 euro per persona e per banca. I titoli di Stato dipendono invece dalla capacità dello Stato di ripagare il debito: è anche ciò che misura lo [spread](cos-e-lo-spread-btp-bund.html).

## E gli ETF e le azioni?
Non li trovi nel calcolatore perché non hanno un tasso fissato: possono salire molto o perdere valore, anche per anni. Metterli in tabella accanto a un deposito sarebbe fuorviante. Come funzionano è spiegato nella guida sugli [ETF](cos-e-un-etf.html).

## Non dimenticare l'inflazione
Se i prezzi salgono del 2% l'anno, tra 5 anni serviranno circa 11.041 euro per comprare quello che oggi ne costa 10.000. Guadagnare meno dell'[inflazione](cos-e-l-inflazione.html) vuol dire perdere potere d'acquisto, anche se la cifra sul conto cresce.

## Prima di scegliere
Le domande utili sono due: quando mi serviranno questi soldi, e cosa succede se mi servono prima? Questa pagina aiuta a fare i conti, non consiglia un prodotto.""",
     "faq": [("Quanto rendono 10.000 euro al 3% in un anno?", "300 euro lordi. In un conto deposito ne restano circa 202, tolti il 26% di tasse e lo 0,20% di bollo. Con un titolo di Stato circa 242."),
             ("Conviene lasciare 10.000 euro sul conto corrente?", "Dipende da quanto ti servono a portata di mano. Con un tasso vicino allo zero il bollo di 34,20 euro può superare gli interessi, e l'inflazione riduce il potere d'acquisto."),
             ("I buoni fruttiferi postali come sono tassati?", "Come i titoli di Stato, al 12,5%. Per stimarli puoi scrivere il loro tasso nella casella dei titoli di Stato: il bollo può essere diverso.")],
     "collegate": ["interesse-composto", "inflazione", "rata-mutuo"]},

    {"nome": "rata-prestito", "file": "calcolo-rata-prestito.html", "calcolo": "prestito", "data": "2026-12-30",
     "titolo": "Calcolo rata prestito: calcolatore e costo totale",
     "descr": "Calcola gratis la rata di un prestito personale: importo, tasso e mesi. Con i tassi medi in Italia dai dati BCE e la differenza tra TAN e TAEG.",
     "breve": "Una rata bassa può nascondere un prestito più caro. Guarda sempre due numeri: quanto restituisci in tutto e il TAEG, che comprende le spese.",
     "testo": """## Rata bassa o prestito che costa meno?
Esempio con 10.000 euro al 9%:

| Durata | Rata al mese | Interessi totali |
|---|---|---|
| 36 mesi | 318 € | circa 1.448 € |
| 60 mesi | circa 208 € | circa 2.455 € |
| 84 mesi | circa 161 € | circa 3.515 € |

Con 84 mesi la rata è circa la metà rispetto a 36, ma gli interessi sono più del doppio.

## TAN e TAEG: che differenza c'è
- **TAN**: è il tasso degli interessi. Serve per calcolare la rata, ed è quello da scrivere nel calcolatore.
- **TAEG**: comprende anche le spese obbligatorie, per esempio istruttoria e incasso delle rate. È il numero giusto per confrontare due offerte con lo stesso importo e la stessa durata.

Un prestito "a TAN zero" può quindi avere un TAEG più alto di zero: gli interessi non ci sono, ma le spese sì.

## Cosa controllare prima di firmare
- **L'importo totale dovuto**, cioè tutto quello che restituirai.
- **L'assicurazione**: chiedi se è facoltativa e quanto cambia la rata senza.
- **Cosa succede se salti una rata**: interessi di mora e altre spese sono scritti nel contratto.
- **Il modulo europeo con le informazioni di base**: te lo devono dare prima della firma e serve proprio per confrontare le offerte.

## Se cambi idea o vuoi finire prima
Per i normali prestiti al consumo ci sono **14 giorni** per ripensarci dopo la firma, restituendo i soldi ricevuti e gli interessi maturati. Puoi anche chiudere il prestito in anticipo: in alcuni casi è previsto un piccolo compenso per la banca, indicato nel contratto.

Il prestito per comprare casa segue regole diverse: per quello c'è il [calcolatore del mutuo](calcolo-rata-mutuo.html). Se invece la spesa può aspettare, guarda [quanto dovresti mettere da parte ogni mese](quanto-risparmiare-al-mese.html).""",
     "faq": [("Quanto si paga al mese per un prestito di 10.000 euro?", "Dipende da tasso e durata. Al 9% sono circa 208 euro al mese per 60 mesi, oppure 318 euro per 36 mesi, spese escluse."),
             ("Meglio guardare il TAN o il TAEG?", "Per confrontare le offerte il TAEG, perché comprende anche le spese obbligatorie. Il TAN serve a calcolare la rata."),
             ("Si può estinguere un prestito in anticipo?", "Sì, in tutto o in parte. In alcuni casi la banca può chiedere un piccolo compenso, che deve essere indicato nel contratto.")],
     "collegate": ["rata-mutuo", "obiettivo", "tassi-bce"]},

    {"nome": "obiettivo", "file": "quanto-risparmiare-al-mese.html", "calcolo": "obiettivo", "data": "2026-12-30",
     "titolo": "Quanto risparmiare al mese per arrivare a una cifra",
     "descr": "Scegli la cifra e in quanti anni vuoi arrivarci: il calcolatore gratuito ti dice quanto mettere da parte ogni mese. Con tabella da 1.000 a 20.000 euro.",
     "breve": "Dividi la cifra che ti manca per i mesi che hai davanti. Per 10.000 euro in 5 anni servono circa 167 euro al mese.",
     "testo": """## Il conto, spiegato semplice
**Al mese = (cifra da raggiungere − quello che hai già) ÷ numero di mesi**

Per esempio, vuoi 10.000 euro tra 5 anni e ne hai già 2.000. Ne mancano 8.000, i mesi sono 60: servono circa 133 euro al mese.

## Più tempo conta più del rendimento
Per arrivare a 10.000 euro partendo da zero:

| | Senza interessi | Con il 2% netto l'anno |
|---|---|---|
| In 3 anni | circa 278 € al mese | circa 270 € al mese |
| In 5 anni | circa 167 € al mese | circa 159 € al mese |
| In 10 anni | circa 83 € al mese | circa 75 € al mese |

Su pochi anni gli interessi aiutano poco: fa più differenza iniziare prima. Su periodi lunghi il loro peso cresce, come mostra l'[interesse composto](interesse-composto-calcolo.html).

## Tre abitudini che aiutano
- **Un trasferimento automatico** il giorno dopo lo stipendio: metti da parte prima di spendere, non quello che avanza.
- **Un conto separato**, così i soldi dell'obiettivo non si confondono con quelli di tutti i giorni.
- **Una cifra che riesci a tenere**: 80 euro ogni mese valgono più di 200 per due mesi e poi niente.

## E l'inflazione?
Se la cosa che vuoi comprare rincara, anche la cifra da raggiungere sale. Con prezzi in aumento del 2% l'anno, quello che oggi costa 10.000 euro ne costerà circa 11.041 tra 5 anni. Puoi vedere l'effetto nella guida sull'[inflazione](cos-e-l-inflazione.html).

Per capire dove possono stare questi soldi nel frattempo c'è il confronto tra [conto, deposito e titoli di Stato](quanto-rendono-10000-euro.html).""",
     "faq": [("Quanto devo risparmiare al mese per avere 10.000 euro?", "Senza interessi circa 833 euro al mese in un anno, 278 in tre anni, 167 in cinque anni e 83 in dieci anni."),
             ("Quanto si mette da parte con 100 euro al mese?", "1.200 euro l'anno, quindi 6.000 in cinque anni e 12.000 in dieci, senza contare gli interessi."),
             ("Che rendimento devo scrivere?", "Se i soldi restano su un conto che non rende, lascia 0. Se hai un deposito, scrivi il tasso al netto di tasse e bollo.")],
     "collegate": ["diecimila-euro", "interesse-composto", "inflazione"]},
]

PER_NOME = {g["nome"]: g for g in GUIDE}
PER_OGGI = {g["oggi"]: g for g in GUIDE if g.get("oggi")}
