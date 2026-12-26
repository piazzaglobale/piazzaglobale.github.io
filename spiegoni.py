"""Video "spiegone": brevi storie sui soldi di tutti i giorni, da programmare in anticipo su TikTok, Reels e Shorts.

Uso:  python spiegoni.py            → crea tutti i video in social/spiegoni/
      python spiegoni.py bitcoin    → solo quello indicato
Per ogni video: <nome>.mp4 e <nome>.txt (didascalia con hashtag, pronta da incollare).

Per aggiungerne uno, copia una voce di SPIEGONI. scene = (frase, (animazione, {parametri}), colore):
- la PRIMA frase deve parlare di chi guarda e mostrare subito il problema (niente "Cos'è..." o introduzioni);
- frasi brevi, massimo 60 caratteri; numeri e *parole* tra asterischi escono in colore;
- l'ultima frase chiude la storia: nessun "seguici", chi guarda deve poter ricominciare da capo.
Le animazioni disponibili sono le funzioni v_... di animazioni.py.
domanda e punti = didascalia. Se in guide.py c'è una guida con lo stesso nome, la didascalia la segnala.
"""
import concurrent.futures
import datetime
import glob
import json
import os
import shutil
import sys
import zlib

import config_sito as C
import guide
import video

COMUNI = "#soldi #finanzapersonale #risparmio #imparacontiktok"

SPIEGONI = [
    # ------------------------------------------------ vita di tutti i giorni
    {"nome": "bollo-auto",
     "scene": [("La tua auto non supera 80 kW? Nel 2027 *niente* *bollo*.", ("auto", {"timbro": "BOLLO 0 €"}), "verde"),
               ("Guarda il libretto: voce P.2, i kW", ("misura", {"da": .1, "a": .55, "nome": "80 kW = 109 CV", "testo_a": "0", "testo_b": "150 kW"}), "oro"),
               ("Vale per benzina e diesel, anche ibride", ("confronto", {"a": ("Benzina o diesel", "SÌ", "verde"), "b": ("Ibrida", "SÌ", "verde"), "segno": "+"}), "verde"),
               ("Ma solo per *una* auto a persona", ("confronto", {"a": ("La prima auto", "0 €", "verde"), "b": ("La seconda auto", "PAGHI", "rosso")}), "azzurro"),
               ("La seconda? Quella la *paghi*.", ("auto", {"contro": "2ª AUTO", "tinta": "rosso"}), "rosso")],
     "nota": "Auto di privati, assicurate",
     "domanda": "La tua auto non supera 80 kW? Nel 2027 niente bollo.",
     "punti": ["Vale per i bolli in scadenza dal 1° gennaio 2027.", "Auto a benzina o diesel, anche ibride, fino a 80 kW (circa 109 CV).",
               "Una sola auto per persona, intestata a un privato e assicurata.", "Per i dettagli controlla il sito della tua Regione o dell'ACI."],
     "hashtag": "#bolloauto #auto #2027 #bollo #novità #tasse " + COMUNI},
    {"nome": "saldi",
     "scene": [("Sconto 50% più 20%? *Non* paghi il 70% in meno.", ("prezzi", {"da": 100, "a": 30, "bollino": "−70%", "vero": False}), "rosso"),
               ("Una giacca da 100 €, a metà prezzo: 50 €", ("prezzi", {"da": 100, "a": 50, "bollino": "−50%"}), "oro"),
               ("Il 20% si toglie da 50, *non* da 100", ("prezzi", {"da": 50, "a": 40, "bollino": "−20%"}), "oro"),
               ("Paghi 40 €: lo sconto vero è il 60%", ("barre", {"voci": [("Pensavi", 30, "rosso"), ("Paghi", 40, "verde")]}), "verde")],
     "domanda": "Sconto 50% più 20%? Non paghi il 70% in meno.",
     "punti": ["Una giacca da 100 € al 50% costa 50 €.", "Il secondo sconto si calcola sul prezzo già ribassato: 20% di 50 € = 10 €.",
               "Paghi 40 €: lo sconto totale è il 60%, non il 70%."],
     "hashtag": "#saldi #sconti #shopping #saldi2027 #matematica " + COMUNI},
    {"nome": "aumento",
     "scene": [("Ti aumentano lo stipendio. E sei più *povero*.", ("telefono", {"avvisi": [("Accredito stipendio", "+30 € rispetto a prima", "1.530 €", "verde"), ("Spesa del mese", "+60 € rispetto a prima", "1.560 €", "rosso")]}), "rosso"),
               ("Prendevi 1.500 €. Ora 1.530 €: +2%", ("linea", {"forma": "su", "da": 1500, "a": 1530, "etichetta": "il tuo stipendio"}), "verde"),
               ("Ma intanto i prezzi salgono del 4%", ("misura", {"da": .1, "a": .9, "nome": "PREZZI +4%", "testo_a": "0%", "testo_b": "5%"}), "rosso"),
               ("Per comprare le stesse cose servono 1.560 €", ("confronto", {"a": ("Hai", "1.530 €", "verde"), "b": ("Ti servono", "1.560 €", "rosso")}), "rosso"),
               ("L'aumento c'è. Ma ti *mancano* 30 € al mese", ("banconota", {"cifra": "30", "perso": 1, "da": 30, "a": 0}), "rosso")],
     "nota": "Esempio con numeri ipotetici",
     "domanda": "Ti aumentano lo stipendio. E sei più povero.",
     "punti": ["Da 1.500 € a 1.530 €: +2%.", "Se nello stesso periodo i prezzi salgono del 4%, per comprare le stesse cose servono 1.560 €.",
               "Lo stipendio è più alto, il potere d'acquisto più basso.", "Per questo un aumento va sempre confrontato con l'inflazione."],
     "hashtag": "#stipendio #inflazione #lavoro #bustapaga #carovita " + COMUNI},
    {"nome": "caffe",
     "scene": [("Quel caffè al bar ti costa 474 € l'anno.", ("monete", {"pile": ((4, ""), (7, ""), (12, "474 €"))}), "oro"),
               ("1,30 € al giorno, tutti i giorni", ("telefono", {"avvisi": [("Bar", "oggi", "−1,30 €", "rosso"), ("Bar", "ieri", "−1,30 €", "rosso"), ("Bar", "l'altro ieri", "−1,30 €", "rosso")]}), "rosso"),
               ("In 10 anni sono 4.745 €", ("linea", {"forma": "su", "da": 0, "a": 4745, "etichetta": "spesi in caffè"}), "oro"),
               ("Investiti al 5%, in 30 anni: circa 31.500 €", ("linea", {"forma": "curva", "da": 0, "a": 31500, "etichetta": "ipotesi: 5% l'anno"}), "verde"),
               ("Bevilo pure. Ma ora lo *sai*.", ("moneta", {"simbolo": "€", "sale": True}), "oro")],
     "nota": "Esempio teorico, rendimento non garantito",
     "domanda": "Quel caffè al bar ti costa 474 € l'anno.",
     "punti": ["1,30 € al giorno per 365 giorni fanno 474 € l'anno.", "In 10 anni sono 4.745 €.",
               "474 € l'anno al 5% per 30 anni diventerebbero circa 31.500 €: un esempio, non una promessa.",
               "Non devi rinunciare al caffè: basta sapere dove vanno le spese piccole."],
     "hashtag": "#caffè #risparmiare #spese #budget #abitudini " + COMUNI},
    {"nome": "rate",
     "scene": [("Il tuo telefono da 1.000 € può costarne 1.221.", ("prezzi", {"da": 1000, "a": 1221, "bollino": "RATE"}), "rosso"),
               ("24 rate da 50,90 €. Sembra *poco*.", ("telefono", {"avvisi": [("Rata telefono", "gennaio", "−50,90", "rosso"), ("Rata telefono", "febbraio", "−50,90", "rosso"), ("Rata telefono", "marzo", "−50,90", "rosso")]}), "oro"),
               ("Con un tasso del 20% regali 221 € di *interessi*", ("barre", {"voci": [("Telefono", 1000, "azzurro"), ("Totale", 1221, "rosso")]}), "rosso"),
               ("Prima di firmare cerca una parola: *TAEG*", ("misura", {"da": .05, "a": .92, "nome": "TAEG", "testo_a": "0%", "testo_b": "20%"}), "oro"),
               ("La rata ti dice *quando*. Il TAEG ti dice *quanto*.", ("confronto", {"a": ("La rata", "50,90 €", "bianco"), "b": ("Quello che paghi davvero", "1.221 €", "rosso")}), "rosso")],
     "nota": "Esempio: 24 rate, tasso 20%, senza altre spese",
     "domanda": "Il tuo telefono da 1.000 € può costarne 1.221.",
     "punti": ["1.000 € in 24 rate con tasso al 20%: circa 50,90 € al mese.", "Totale pagato: circa 1.221 €, cioè 221 € di interessi.",
               "Il TAEG comprende interessi e spese: è il numero da confrontare.", "Se il TAEG è 0%, controlla comunque spese e costi extra."],
     "hashtag": "#rate #taeg #prestito #telefono #comprare #debiti " + COMUNI},
    {"nome": "perdita",
     "scene": [("Hai perso il 50%. Un +50% *non* ti salva.", ("candele", {"verso": "giu", "variazione": -50}), "rosso"),
               ("Avevi 100 €. Ora ne hai 50", ("banconota", {"cifra": "100", "perso": .5, "da": 100, "a": 50}), "rosso"),
               ("+50% su 50 € fa solo 75 €", ("barre", {"voci": [("Prima", 100, "azzurro"), ("Adesso", 75, "oro")]}), "oro"),
               ("Per tornare a 100 € ti serve +100%", ("candele", {"verso": "su", "variazione": 100}), "verde"),
               ("Per questo *limitare* le perdite conta tanto", ("confronto", {"a": ("Perdi il 10%, ti serve", "+11%", "verde"), "b": ("Perdi il 50%, ti serve", "+100%", "rosso")}), "azzurro")],
     "domanda": "Hai perso il 50%. Un +50% non ti salva.",
     "punti": ["Da 100 € scendi a 50 €.", "+50% su 50 € fa 75 €: sei ancora sotto.", "Per tornare a 100 € serve +100%.",
               "Con una perdita del 10% basta circa +11%."],
     "hashtag": "#investire #borsa #trading #matematica #perdite #crypto " + COMUNI},
    # ------------------------------------------------ gli stessi temi delle guide
    {"nome": "inflazione",
     "scene": [("I tuoi 100 € si stanno *sbriciolando*. Adesso.", ("banconota", {"cifra": "100", "perso": .2, "da": 100, "a": 98}), "rosso"),
               ("Con i prezzi a +2% l'anno, fermi sul conto,", ("telefono", {"avvisi": [("Saldo", "un anno fa", "100 €", "verde"), ("Saldo", "oggi", "100 €", "verde")]}), "oro"),
               ("tra 10 anni comprano come 82 €", ("linea", {"forma": "giu", "da": 100, "a": 82, "etichetta": "quanto comprano davvero"}), "rosso"),
               ("Tra 20 anni, come 67 €", ("barre", {"voci": [("Oggi", 100, "verde"), ("10 anni", 82, "oro"), ("20 anni", 67, "rosso")]}), "rosso"),
               ("Il numero è *uguale*. Quello che compri, no.", ("confronto", {"a": ("Sul conto leggi", "100 €", "bianco"), "b": ("Ma compri come con", "67 €", "rosso")}), "rosso")],
     "nota": "Esempio con inflazione costante al 2%",
     "domanda": "I tuoi 100 € si stanno sbriciolando. Adesso.",
     "punti": ["L'inflazione è l'aumento generale dei prezzi nel tempo.", "Al 2% l'anno, 100 € fermi comprano come 82 € tra 10 anni.",
               "Tra 20 anni, come 67 €.", "La BCE punta a tenerla intorno al 2% nel medio periodo."],
     "hashtag": "#inflazione #prezzi #carovita #conto #bce " + COMUNI},
    {"nome": "interesse-composto",
     "scene": [("Metti via 1.000 € e poi *dimenticali*.", ("monete", {"pile": ((14, "1.000 €"),)}), "oro"),
               ("Al 5% l'anno, dopo 10 anni: 1.629 €", ("linea", {"forma": "curva", "da": 1000, "a": 1629}), "verde"),
               ("Dopo 20 anni: 2.653 €", ("linea", {"forma": "curva", "da": 1629, "a": 2653}), "verde"),
               ("Dopo 30 anni: 4.322 €", ("barre", {"voci": [("10 anni", 1629, "azzurro"), ("20 anni", 2653, "viola"), ("30 anni", 4322, "verde")]}), "verde"),
               ("Tu non hai fatto niente. Ha lavorato il *tempo*.", ("orologio", {"ora": 12, "minuti": 0, "giro": 30}), "oro")],
     "nota": "Esempio teorico, rendimento non garantito",
     "domanda": "Metti via 1.000 € e poi dimenticali.",
     "punti": ["Con l'interesse composto guadagni anche sugli interessi già maturati.", "1.000 € al 5% l'anno: circa 1.629 € dopo 10 anni.",
               "Circa 4.322 € dopo 30 anni.", "Il tempo conta più della cifra: prima inizi, più pesa."],
     "hashtag": "#interessecomposto #investire #pac #futuro #educazionefinanziaria " + COMUNI},
    {"nome": "bitcoin",
     "scene": [("Compri Bitcoin. Il giorno dopo hai il 10% in *meno*.", ("candele", {"verso": "giu", "variazione": -10}), "rosso"),
               ("Non chiude *mai*: notte, Natale, domenica", ("orologio", {"ora": 3, "minuti": 0, "giro": 24}), "oro"),
               ("Nessuna banca lo frena: solo chi *compra* e chi *vende*", ("confronto", {"a": ("Chi compra", "SPINGE SU", "verde"), "b": ("Chi vende", "SPINGE GIÙ", "rosso"), "segno": "VS"}), "azzurro"),
               ("Domani può fare +10%. O un altro −10%.", ("candele", {"verso": "volatile", "etichetta": "Nessuno lo sa prima"}), "oro")],
     "domanda": "Compri Bitcoin. Il giorno dopo hai il 10% in meno.",
     "punti": ["Si scambia 24 ore su 24, anche nei giorni di festa.", "Il prezzo lo fanno solo domanda e offerta.",
               "Pesano i soldi che entrano o escono dagli ETF e i tassi delle banche centrali.", "Per questo si muove tanto, in tutte e due le direzioni."],
     "hashtag": "#bitcoin #crypto #criptovalute #btc #investire " + COMUNI},
    {"nome": "oro",
     "scene": [("L'oro che hai in casa cambia prezzo *ogni* *giorno*.", ("moneta", {"simbolo": "Au", "sale": True}), "oro"),
               ("C'è *paura* sui mercati? Tutti lo cercano", ("linea", {"forma": "su", "etichetta": "quando c'è paura"}), "verde"),
               ("I tassi salgono? Perde fascino: *non* paga interessi", ("misura", {"da": .2, "a": .9, "nome": "TASSI", "testo_a": "bassi", "testo_b": "alti"}), "rosso"),
               ("Le banche centrali ne tengono *tonnellate*", ("monete", {"pile": ((8, ""), (13, ""), (10, ""))}), "oro"),
               ("Il tuo anello segue le loro *mosse*", ("moneta", {"simbolo": "Au", "sale": True}), "oro")],
     "domanda": "L'oro che hai in casa cambia prezzo ogni giorno.",
     "punti": ["È un bene rifugio: quando c'è paura, molti lo comprano.", "Non paga interessi: se i tassi salgono, attira meno.",
               "Un dollaro debole spesso lo aiuta, perché nel mondo si paga in dollari.", "Anche le banche centrali lo comprano per le riserve."],
     "hashtag": "#oro #gold #comprooro #gioielli #investire " + COMUNI},
    {"nome": "tassi-bce",
     "scene": [("La tua rata può salire senza che tu *firmi* niente.", ("telefono", {"avvisi": [("Rata mutuo", "l'anno scorso", "−650 €", "azzurro"), ("Rata mutuo", "quest'anno", "−720 €", "rosso")]}), "rosso"),
               ("Succede con il mutuo *variabile*", ("linea", {"forma": "su", "da": 650, "a": 720, "etichetta": "la rata, un esempio"}), "rosso"),
               ("Prezzi troppo alti? La BCE *alza* i tassi", ("misura", {"da": .25, "a": .9, "nome": "TASSI", "testo_a": "bassi", "testo_b": "alti"}), "rosso"),
               ("Economia debole? Li *abbassa* e respiri", ("misura", {"da": .9, "a": .2, "nome": "TASSI", "testo_a": "bassi", "testo_b": "alti"}), "verde"),
               ("Decidono a Francoforte. *Paghi* tu.", ("banconota", {"cifra": "70", "perso": .7, "da": 70, "a": 0}), "rosso")],
     "nota": "Importi di esempio",
     "domanda": "La tua rata può salire senza che tu firmi niente.",
     "punti": ["Nei mutui a tasso variabile la rata segue i tassi di mercato.", "Se l'inflazione è alta, la BCE alza i tassi.",
               "Se l'economia è debole, tende ad abbassarli.", "Con il tasso fisso la rata resta la stessa."],
     "hashtag": "#mutuo #casa #bce #tassi #rata " + COMUNI},
    {"nome": "etf",
     "scene": [("Compri *una* cosa sola. Dentro ce ne sono 500.", ("griglia", {"quanti": 500, "etichetta": "aziende in un acquisto"}), "azzurro"),
               ("Si chiama *ETF*: copia un indice, come l'S&P 500", ("linea", {"forma": "su", "etichetta": "segue l'indice"}), "verde"),
               ("Una fallisce? Te ne restano 499", ("griglia", {"quanti": 500, "spenta": True, "etichetta": "ancora in piedi"}), "verde"),
               ("Ma se scendono *tutte*, scendi anche tu", ("griglia", {"quanti": 500, "tutte": True, "etichetta": "in rosso"}), "rosso")],
     "domanda": "Compri una cosa sola. Dentro ce ne sono 500.",
     "punti": ["Un ETF è un fondo quotato in Borsa.", "Di solito copia un indice, per esempio l'S&P 500.",
               "Dividi il rischio tra tante aziende con un solo acquisto.", "Se tutto il mercato scende, scende anche l'ETF."],
     "hashtag": "#etf #investire #borsa #sp500 #pac " + COMUNI},
    {"nome": "dividendo",
     "scene": [("Ti arrivano 50 €. E non hai *lavorato*.", ("telefono", {"avvisi": [("Dividendo", "100 azioni", "+50 €", "verde"), ("Ore di lavoro", "questo mese, per averlo", "0", "azzurro")]}), "verde"),
               ("Hai 100 azioni: ognuna ti paga 0,50 €", ("monete", {"pile": ((5, ""), (8, "50 €"), (6, ""))}), "oro"),
               ("Se costano 10 € l'una, rendono il 5%", ("barre", {"voci": [("Azione", 10, "azzurro"), ("Dividendo", .5, "verde")], "dec": 2}), "verde"),
               ("Occhio: l'azienda può *tagliarlo* quando vuole", ("linea", {"forma": "giu", "da": 50, "a": 0, "etichetta": "il tuo dividendo"}), "rosso")],
     "nota": "Esempio prima delle tasse",
     "domanda": "Ti arrivano 50 €. E non hai lavorato.",
     "punti": ["Il dividendo è la parte di utili che un'azienda dà ai suoi azionisti.", "100 azioni con dividendo di 0,50 € danno 50 € lordi.",
               "Rendimento = dividendo diviso prezzo dell'azione.", "Non è garantito: può essere ridotto o sospeso."],
     "hashtag": "#dividendi #azioni #rendita #borsa #investire " + COMUNI},
    {"nome": "ftse-mib",
     "scene": [("La tua azione scende e Milano *sale*. Come mai?", ("confronto", {"a": ("Borsa di Milano", "+1%", "verde"), "b": ("La tua azione", "−3%", "rosso")}), "rosso"),
               ("L'indice FTSE MIB segue solo 40 aziende", ("griglia", {"quanti": 40, "etichetta": "le più grandi di Piazza Affari"}), "azzurro"),
               ("E non pesano uguale: le *grandi* comandano", ("monete", {"pile": ((13, "Le grandi"), (3, "Le altre"))}), "oro"),
               ("Bastano poche *banche* in rialzo e l'indice sale", ("candele", {"verso": "su", "etichetta": "FTSE MIB"}), "verde"),
               ("Milano sale. Il tuo portafoglio, *forse*.", ("confronto", {"a": ("L'indice", "SALE", "verde"), "b": ("Le tue azioni", "DIPENDE", "oro")}), "oro")],
     "domanda": "La tua azione scende e Milano sale. Come mai?",
     "punti": ["Il FTSE MIB raccoglie le 40 aziende principali della Borsa di Milano.", "Le più grandi pesano di più nel calcolo.",
               "Le banche hanno un peso importante.", "Se l'indice sale, non salgono per forza tutte le azioni."],
     "hashtag": "#ftsemib #borsa #piazzaaffari #azioni #investire " + COMUNI},
    {"nome": "spread",
     "scene": [("Questo numero lo paghi anche *tu*.", ("misura", {"da": .1, "a": .8, "nome": "SPREAD", "testo_a": "basso", "testo_b": "alto"}), "rosso"),
               ("È quanto l'Italia paga *più* della Germania", ("barre", {"voci": [("Germania", 2.5, "azzurro"), ("Italia", 3.5, "rosso")], "dopo": "%", "dec": 1}), "rosso"),
               ("100 punti = 1% di interessi in più", ("confronto", {"a": ("Spread", "100", "oro"), "b": ("Interessi in più", "1%", "rosso"), "segno": "="}), "oro"),
               ("Più interessi, meno soldi per *tutto* *il* *resto*", ("banconota", {"cifra": "100", "perso": .35, "da": 100, "a": 65, "dopo": ""}), "rosso")],
     "nota": "Numeri di esempio",
     "domanda": "Lo spread: questo numero lo paghi anche tu.",
     "punti": ["È la differenza tra il rendimento dei BTP italiani e dei Bund tedeschi a 10 anni.", "100 punti valgono l'1% di interesse in più.",
               "Più è alto, più costa il nuovo debito dello Stato.", "Sale quando i mercati si fidano meno dei conti italiani."],
     "hashtag": "#spread #btp #italia #economia #tasse " + COMUNI},
    {"nome": "petrolio",
     "scene": [("Fai benzina? Il *prezzo* nasce qui.", ("candele", {"verso": "volatile", "etichetta": "petrolio"}), "oro"),
               ("Un barile: 159 litri di petrolio", ("griglia", {"quanti": 159, "etichetta": "litri"}), "azzurro"),
               ("Ha due prezzi: *Brent* e *WTI*", ("confronto", {"a": ("Riferimento per l'Europa", "BRENT", "azzurro"), "b": ("Riferimento per gli Stati Uniti", "WTI", "oro"), "segno": "+"}), "oro"),
               ("Se scende, alla pompa cala *piano*", ("linea", {"forma": "giu", "etichetta": "il petrolio"}), "verde"),
               ("Perché nel prezzo ci sono anche le *tasse*", ("telefono", {"avvisi": [("Carburante", "nel tuo pieno", "SÌ", "azzurro"), ("Accise", "nel tuo pieno", "SÌ", "rosso"), ("IVA", "nel tuo pieno", "SÌ", "rosso")]}), "rosso")],
     "domanda": "Fai benzina? Il prezzo nasce qui.",
     "punti": ["Il Brent è il riferimento per l'Europa, il WTI per gli Stati Uniti.", "Si misurano in dollari al barile: un barile è circa 159 litri.",
               "Nel prezzo alla pompa ci sono anche accise e IVA.", "Per questo la benzina non segue subito il petrolio."],
     "hashtag": "#benzina #petrolio #auto #accise #pieno " + COMUNI},
    {"nome": "euro-dollaro",
     "scene": [("Vai in America? L'hotel può costarti 100 € in *più*.", ("telefono", {"avvisi": [("Hotel New York", "prenotato ieri", "1.000 €", "verde"), ("Hotel New York", "prenotato oggi", "1.100 €", "rosso")]}), "rosso"),
               ("Il prezzo è lo *stesso*: 1.100 dollari", ("moneta", {"simbolo": "$", "tinta": "verde"}), "verde"),
               ("Con l'euro a 1,10 paghi 1.000 €", ("confronto", {"a": ("Euro/dollaro", "1,10", "verde"), "b": ("Paghi", "1.000 €", "verde"), "segno": "="}), "verde"),
               ("Con l'euro a 1,00 ne paghi 1.100", ("linea", {"forma": "su", "da": 1000, "a": 1100, "etichetta": "se l'euro scende"}), "rosso"),
               ("Euro *forte*, viaggio più leggero", ("moneta", {"simbolo": "€", "sale": True}), "oro")],
     "nota": "Esempio, senza commissioni di cambio",
     "domanda": "Vai in America? L'hotel può costarti 100 € in più.",
     "punti": ["EUR/USD a 1,10 vuol dire che 1 euro vale 1,10 dollari.", "Se il numero sale, l'euro si rafforza e in America paghi meno.",
               "Se scende, lo stesso hotel costa di più.", "A muoverlo sono soprattutto i tassi della BCE e della Fed."],
     "hashtag": "#america #viaggi #newyork #euro #dollaro " + COMUNI},
    {"nome": "wall-street",
     "scene": [("Alle 15:30 i tuoi risparmi possono *cambiare* *direzione*.", ("orologio", {"ora": 15, "minuti": 30, "giro": 6}), "rosso"),
               ("Apre *Wall* *Street*, la Borsa più grande del mondo", ("candele", {"verso": "volatile", "etichetta": "New York"}), "azzurro"),
               ("Se New York scende, spesso l'Europa la *segue*", ("linea", {"forma": "giu", "etichetta": "S&P 500"}), "rosso"),
               ("Chiude alle 22:00. Domani si *ricomincia*.", ("orologio", {"ora": 22, "minuti": 0, "giro": 6.5}), "azzurro")],
     "domanda": "Alle 15:30 i tuoi risparmi possono cambiare direzione.",
     "punti": ["La Borsa di New York apre alle 15:30, ora italiana.", "Chiude alle 22:00, dal lunedì al venerdì.",
               "Per qualche settimana l'anno l'orario si sposta di un'ora, per l'ora legale.", "L'indice più seguito è l'S&P 500."],
     "hashtag": "#wallstreet #borsa #sp500 #newyork #investire " + COMUNI},
]


# Domanda facile in fondo alla didascalia: i commenti aiutano il video a girare.
DOMANDE = {
    "bollo-auto": "Quanti kW ha la tua auto?",
    "saldi": "Qual è lo sconto più furbo che hai visto?",
    "aumento": "L'ultimo aumento ti ha fatto stare davvero meglio?",
    "caffe": "Quanto costa il caffè nel tuo bar?",
    "rate": "Tu compri a rate o aspetti?",
    "perdita": "Dopo una perdita tu vendi o aspetti?",
    "inflazione": "Qual è la cosa che è rincarata di più, secondo te?",
    "interesse-composto": "Se potessi, a che età avresti iniziato a risparmiare?",
    "bitcoin": "Tu ci dormiresti la notte?",
    "oro": "Tu l'oro di famiglia lo terresti o lo venderesti?",
    "tassi-bce": "Mutuo fisso o variabile: tu cosa hai scelto?",
    "etf": "Li conoscevi già o è la prima volta?",
    "dividendo": "Meglio un dividendo sicuro oggi o un'azienda che cresce?",
    "ftse-mib": "Quale azienda italiana guardi di più?",
    "spread": "Ne avevi già sentito parlare?",
    "petrolio": "Quanto costa la benzina dalle tue parti?",
    "euro-dollaro": "Qual è il prossimo viaggio che vuoi fare?",
    "wall-street": "Segui più Milano o New York?",
}


def didascalia(s, sito, canale):
    testo = s["domanda"] + "\n\n" + "\n".join("👉 " + p for p in s["punti"])
    if s["nome"] in DOMANDE:
        testo += f"\n\n💬 {DOMANDE[s['nome']]} Scrivilo nei commenti"
    if canale:
        testo += "\n\nBriefing gratis su Telegram: link in bio"
    g = guide.PER_NOME.get(s["nome"])
    if g:   # tiktok_buffer.py lo accorcia dove i link non sono cliccabili
        testo += f"\n📖 Guida completa: {C.URL_SITO.rstrip('/')}/guide/{g['file']}"
    if s.get("nota"):
        testo += f"\n{s['nota']}."
    testo += "\nInformazione, non consulenza finanziaria.\n\n" + s["hashtag"]
    return testo


# Uscite legate a una data precisa: vincono sul calendario.
SPECIALI = {datetime.date(2026, 12, 26): "bollo-auto", datetime.date(2027, 1, 2): "saldi"}
# Ordine di uscita, uno al giorno; finita la lista ricomincia da capo. Prima i temi più vicini alla vita di tutti.
CALENDARIO = ["aumento", "inflazione", "caffe", "rate", "tassi-bce", "interesse-composto", "perdita", "oro", "bitcoin",
              "dividendo", "petrolio", "etf", "euro-dollaro", "spread", "ftse-mib", "wall-street"]
INIZIO = datetime.date(2026, 12, 27)


def del_giorno(giorno):
    nome = SPECIALI.get(giorno)
    if not nome:
        saltati = sum(INIZIO <= g < giorno for g in SPECIALI)      # una data speciale non fa perdere il turno a nessuno
        nome = CALENDARIO[((giorno - INIZIO).days - saltati) % len(CALENDARIO)]
    return next(s for s in SPIEGONI if s["nome"] == nome)


def pronto(s, sito):
    """(mp4, jpg) dello spiegone, dalla cartella cache/ se nulla è cambiato: così non si rifà a ogni aggiornamento del sito."""
    qui = os.path.dirname(os.path.abspath(__file__))
    impronta = json.dumps([s["scene"], s.get("nota"), sito]).encode()
    for f in ("video.py", "musica.py", "animazioni.py"):
        with open(os.path.join(qui, f), "rb") as h:
            impronta += h.read()
    cartella = os.path.join(qui, "cache", "spiegoni")
    os.makedirs(cartella, exist_ok=True)
    base = os.path.join(cartella, f"{s['nome']}-{zlib.crc32(impronta):08x}")
    if not (os.path.exists(base + ".mp4") and os.path.exists(base + ".jpg")):
        for vecchio in glob.glob(os.path.join(cartella, s["nome"] + "-????????.*")):
            os.remove(vecchio)
        if not video.spiegone(base + "_.mp4", s["scene"], sito, s.get("nota", "")):
            return None, None
        video.poster(base + ".jpg", s["scene"])
        os.replace(base + "_.mp4", base + ".mp4")
    return base + ".mp4", base + ".jpg"


def pronti(elenco, sito):
    """[(spiegone, (mp4, jpg))] riusciti, preparati in parallelo: la prima volta sono parecchi."""
    with concurrent.futures.ProcessPoolExecutor(max(1, min(4, (os.cpu_count() or 2) // 2))) as ex:
        fatti = list(ex.map(pronto, elenco, [sito] * len(elenco)))
    return [(s, f) for s, f in zip(elenco, fatti) if f[0]]


def crea_del_giorno(cartella, giorno, sito, canale, nome_file="spiegone"):
    """Usato da genera.py: <nome_file>.mp4 + <nome_file>-didascalia.txt con lo spiegone di quel giorno."""
    s = del_giorno(giorno)
    mp4, txt = os.path.join(cartella, nome_file + ".mp4"), os.path.join(cartella, nome_file + "-didascalia.txt")
    fatto, _ = pronto(s, sito)
    if not fatto:
        return None
    shutil.copy(fatto, mp4)
    with open(txt, "w", encoding="utf-8") as f:
        f.write(didascalia(s, sito, canale))
    return s["nome"]


def main():
    scelti = [s for s in SPIEGONI if not sys.argv[1:] or s["nome"] in sys.argv[1:]]
    cartella = os.path.join("social", "spiegoni")
    os.makedirs(cartella, exist_ok=True)
    sito = C.URL_SITO.split("://", 1)[-1].rstrip("/")
    for s, (mp4, _) in pronti(scelti, sito):
        base = os.path.join(cartella, s["nome"])
        shutil.copy(mp4, base + ".mp4")
        with open(base + ".txt", "w", encoding="utf-8") as f:
            f.write(didascalia(s, sito, C.TELEGRAM))
        print("fatto:", base + ".mp4")


if __name__ == "__main__":
    main()
