"""Consegna a Buffer il video parlato, al posto di quello automatico gia' programmato per la stessa ora.

Uso:  python notiziario_buffer.py URL_DEL_VIDEO            -> programma il video in pronto/ (se notiziario/attivo.txt contiene "si")
      python notiziario_buffer.py URL_DEL_VIDEO --bozza    -> prova con bozze che poi cancella: non esce nulla
Se qualcosa non va, il video automatico (spiegone o reel) resta programmato: e' la riserva.
"""
import datetime, json, os, sys, time
from copione import QUI, USCITE
from tiktok_buffer import ORG, ROMA, STORIA_DOPO, adatta, canali, carica_video, firma, graphql

ANTICIPO = 8                                   # minuti prima dell'uscita oltre i quali non si tocca piu' nulla
NOSTRI = ("#imparacontiktok", "#shorts", "#reels")    # i post creati dall'automazione hanno sempre uno di questi hashtag


def carica(chiave, url, nome):
    """Buffer a volte non riesce a prendere il file al primo colpo."""
    for n in range(4):
        try: return carica_video(chiave, url, nome)
        except RuntimeError as ex:
            if n == 3 or "HTTP 5" not in str(ex): raise
            print("Buffer non ha preso il video, riprovo:", ex); time.sleep(20 * (n + 1))


def post_in_fascia(chiave, canale, quando):
    """Post ancora da pubblicare di un canale, nello stesso minuto."""
    d = graphql('query { posts(first: 40, input: { organizationId: "%s", filter: { status: [scheduled], channelIds: ["%s"] }, '
                'sort: [{ field: dueAt, direction: asc }] }) { edges { node { id text dueAt } } } }' % (ORG, canale), chiave)
    out = []
    for e in d["posts"]["edges"]:
        n = e["node"]
        if n.get("dueAt") and abs((datetime.datetime.fromisoformat(n["dueAt"].replace("Z", "+00:00")) - quando).total_seconds()) < 60: out.append(n)
    return out


def impostazioni(servizio, testo, storia=False):
    """La voce e' sintetica: TikTok e Instagram chiedono di dichiararlo. Niente canzone di Instagram: coprirebbe la voce."""
    if servizio == "youtube":
        return "metadata: { youtube: { type: short, title: %s, categoryId: \"27\", madeForKids: false } }" % json.dumps(testo.split("\n")[0].strip()[:90] + " #shorts")
    if servizio == "instagram":
        return "metadata: { instagram: { type: %s, shouldShareToFeed: %s, isAiGenerated: true%s } }" % (("story", "false", "") if storia else ("reel", "true", ", audio: null"))
    if servizio == "facebook":     # Buffer non ha la casella "IA" per Facebook: la voce sintetica e' dichiarata nel video e nel testo
        return "metadata: { facebook: { type: reel } }"
    return "metadata: { tiktok: { isAiGenerated: true } }"


def esito(r):
    if "post" not in r: raise RuntimeError("Buffer: " + r.get("message", str(r)))
    return r["post"]["id"]


RISPOSTA = "{ ... on PostActionSuccess { post { id } } ... on MutationError { message } }"


def crea(chiave, canale, servizio, testo, asset, quando, storia=False, bozza=False):
    return esito(graphql('mutation { r: createPost(input: { text: %s, channelId: "%s", schedulingType: automatic, mode: customScheduled, dueAt: "%s", assets: [{ video: { id: "%s" } }], %s%s }) %s }'
                         % (json.dumps(testo), canale, quando.astimezone(datetime.timezone.utc).isoformat(), asset, impostazioni(servizio, testo, storia), ", saveToDraft: true" if bozza else "", RISPOSTA), chiave)["r"])


def sostituisci(chiave, post, servizio, testo, asset, storia=False, bozza=False):
    return esito(graphql('mutation { r: editPost(input: { id: "%s", text: %s, assets: [{ video: { id: "%s" } }], %s%s }) %s }'
                         % (post, json.dumps(testo), asset, impostazioni(servizio, testo, storia), ", saveToDraft: true" if bozza else "", RISPOSTA), chiave)["r"])


def cancella(chiave, post):
    return graphql('mutation { r: deletePost(input: { id: "%s" }) { __typename } }' % post, chiave)["r"]["__typename"]


def consegna(chiave, c, s, testo, asset, quando, storia=False):
    """Prende il posto del video automatico; se non c'e' ancora, crea il post. Un post messo a mano non si tocca mai."""
    nostro = (lambda n: n["text"].startswith("Storia: ")) if storia else (lambda n: any(h in n["text"] for h in NOSTRI))
    ora = post_in_fascia(chiave, c, quando)
    if any(not nostro(n) for n in ora): print(f"{s}: c'e' gia' un post messo a mano, non lo tocco."); return
    if ora: sostituisci(chiave, ora[0]["id"], s, testo, asset, storia); print(f"{s}{' storia' if storia else ''}: video parlato al posto di quello automatico, {quando:%d/%m %H:%M}.")
    else: crea(chiave, c, s, testo, asset, quando, storia); print(f"{s}{' storia' if storia else ''}: programmato, {quando:%d/%m %H:%M}.")


def doppioni(chiave, c, s, testo, quando, storia):
    """Se nel frattempo il giro del sito ha aggiunto il suo video alla stessa ora, resta solo quello parlato."""
    ora = post_in_fascia(chiave, c, quando); prima = firma(testo.split("\n")[0])
    miei = [n for n in ora if firma(n["text"].split("\n")[0]) == prima]
    if not miei: return
    for n in ora:
        auto = n["text"].startswith("Storia: ") if storia else any(h in n["text"] for h in NOSTRI)
        if n not in miei and auto: cancella(chiave, n["id"]); print(f"{s}: tolto il doppione automatico.")


def main():
    url, bozza = sys.argv[1], "--bozza" in sys.argv
    chiave = os.environ.get("BUFFER_API_KEY", "").strip()
    if not chiave: raise SystemExit("BUFFER_API_KEY non impostata.")
    with open("pronto/dati.json", encoding="utf-8") as f: dati = json.load(f)
    with open("pronto/didascalia.txt", encoding="utf-8") as f: testo = f.read().strip()
    if bozza:
        quando = datetime.datetime.now(ROMA) + datetime.timedelta(days=60); asset = carica(chiave, url, "prova.mp4"); print("video accettato da Buffer")
        for c, s, _ in canali(chiave):
            for st in ((False, True) if s == "instagram" else (False,)):
                p = None
                try:
                    p = crea(chiave, c, s, adatta(testo, s) if not st else "Storia: prova", asset, quando, st, True)
                    sostituisci(chiave, p, s, adatta(testo, s) if not st else "Storia: prova", asset, st, True); print(s, "storia" if st else "", "bozza creata e modificata: OK")
                finally:
                    if p: print("  bozza cancellata:", cancella(chiave, p))
        return
    with open(os.path.join(QUI, "notiziario", "attivo.txt"), encoding="utf-8") as f: attivo = f.read().strip().lower() == "si"
    if not attivo: print("Nuovo stile in prova: nulla consegnato a Buffer."); return
    uscita = datetime.datetime.combine(datetime.date.fromisoformat(dati["giorno"]), datetime.time(*USCITE[dati["tipo"]]), ROMA)
    if datetime.datetime.now(ROMA) > uscita - datetime.timedelta(minutes=ANTICIPO): print("Troppo tardi per questa uscita: resta il video di riserva."); return
    asset = carica(chiave, url, f"{dati['giorno']}-{dati['tipo']}.mp4"); fatti, errori = [], 0
    storia_alle = uscita + datetime.timedelta(minutes=STORIA_DOPO)
    for c, s, _ in canali(chiave):
        for st in ((False, True) if s == "instagram" else (False,)):
            q = storia_alle if st else uscita; tx = "Storia: " + testo.split("\n")[0] if st else adatta(testo, s)
            try: consegna(chiave, c, s, tx, asset, q, st); fatti.append((c, s, tx, q, st))
            except Exception as ex:
                if "maximum number of posts" in str(ex): print(f"{s}: limite giornaliero raggiunto, salto."); continue
                if "not available on the Free plan" in str(ex): print(f"{s}: non compreso nel piano gratuito di Buffer, salto."); continue
                errori += 1; print(f"{s}: ERRORE {ex}")
    time.sleep(240)
    for x in fatti:
        try: doppioni(chiave, *x)
        except Exception as ex: errori += 1; print("controllo doppioni:", ex)
    if errori: sys.exit(1)


if __name__ == "__main__":
    main()
