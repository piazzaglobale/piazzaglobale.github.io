# Copioni dei video parlati

Il briefing scrive i copioni; GitHub Actions (`.github/workflows/notiziario.yml`) registra la voce, monta il video e lo mette su Buffer al posto di quello automatico della stessa ora. Se qualcosa non va, esce il video automatico: è la riserva.

| File | Esce alle | Contenuto |
|---|---|---|
| `notiziario/AAAA-MM-GG-notizia.json` | 12:30 | la notizia del giorno che tocca le tasche o il mondo, oppure soldi di tutti i giorni |
| `notiziario/AAAA-MM-GG-mercati.json` | 19:00 | chi sale o chi scende e perché (Borsa, aziende, materie prime, crypto) |

Lo stile nuovo va online solo se `notiziario/attivo.txt` contiene `si`. Le regole complete per scrivere stanno nel COPIONE.md della cartella di lavoro; i controlli automatici in `copione.py`.
