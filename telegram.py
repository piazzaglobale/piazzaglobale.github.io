"""Pubblica sul canale Telegram il riassunto dei nuovi briefing italiani.

Uso:  python telegram.py briefing/briefing-AAAA-MM-GG-HHMM.md [altri file…]
      python telegram.py --prova briefing/…md   (mostra il messaggio senza inviarlo)
      python telegram.py --annuncio messaggi/benvenuto.html [--fissa]   (messaggio libero, eventualmente fissato)

Servono due variabili d'ambiente (in GitHub: Settings → Secrets → Actions):
  TELEGRAM_BOT_TOKEN  la chiave del bot creato con @BotFather
  TELEGRAM_CHAT_ID    il nome del canale, es. @piazzaglobale (il bot deve esserne amministratore)
Se mancano, lo script non fa nulla e non dà errore.
"""
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from config_sito import URL_SITO


def md_in_html(testo):
    """Converte il poco markdown dei briefing nell'HTML accettato da Telegram."""
    testo = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", testo)  # i link alle fonti restano sul sito
    testo = html.escape(testo, quote=False)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", testo)


def messaggio(percorso):
    with open(percorso, encoding="utf-8") as f:
        righe = f.read().splitlines()
    titolo = next((r[2:].strip() for r in righe if r.startswith("# ")), "Briefing")
    punti, dentro = [], False
    for r in righe:
        if r.strip().startswith("**In 30 secondi"):
            dentro = True
            continue
        if dentro:
            if r.startswith("- "):
                punti.append("• " + md_in_html(r[2:].strip()))
            elif punti and (r.startswith("#") or not r.strip()):
                break
    nome = os.path.splitext(os.path.basename(percorso))[0]
    link = f"{URL_SITO}/briefing/{nome}.html"
    corpo = "\n\n".join(punti) if punti else "Il nuovo briefing è online."
    return (f"📊 <b>{md_in_html(titolo)}</b>\n\n<b>In 30 secondi</b>\n\n{corpo}\n\n"
            f"👉 <a href=\"{link}\">Leggi il briefing completo</a>\n"
            f"🌍 <a href=\"{URL_SITO}/\">Piazza Globale</a> · mercati, economia, crypto e mondo")


def chiama(metodo, token, **campi):
    """Chiama un metodo dell'API dei bot; restituisce la risposta (anche in caso di rifiuto)."""
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{metodo}",
                                 data=urllib.parse.urlencode(campi).encode())
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as err:
        return json.load(err)


def invia(testo, token, chat):
    """Briefing con la card del giorno: foto con il testo come didascalia se ci sta (max 1024 caratteri),
    altrimenti foto con titolo e poi il testo. Se la foto non va, solo testo."""
    card = f"{URL_SITO}/card.png?v={int(time.time())}"  # ?v= : Telegram non riusa una copia vecchia
    visibile = html.unescape(re.sub(r"<[^>]+>", "", testo))
    if len(visibile) <= 1024:
        if chiama("sendPhoto", token, chat_id=chat, photo=card, caption=testo, parse_mode="HTML").get("ok"):
            return True
    else:
        titolo = testo.split("\n", 1)[0]
        if chiama("sendPhoto", token, chat_id=chat, photo=card, caption=titolo, parse_mode="HTML").get("ok"):
            return chiama("sendMessage", token, chat_id=chat, text=testo, parse_mode="HTML",
                          disable_web_page_preview="true").get("ok", False)
    return chiama("sendMessage", token, chat_id=chat, text=testo, parse_mode="HTML",
                  disable_web_page_preview="false").get("ok", False)


def annuncio(percorso, fissa, token, chat):
    """Pubblica un messaggio già scritto (file HTML in messaggi/) e, se richiesto, lo fissa in alto."""
    with open(percorso, encoding="utf-8") as f:
        testo = f.read().strip()
    r = chiama("sendMessage", token, chat_id=chat, text=testo, parse_mode="HTML", disable_web_page_preview="true")
    if not r.get("ok"):
        sys.exit(f"Telegram ha rifiutato il messaggio: {r.get('description')}")
    print(percorso, "→ pubblicato")
    if fissa:
        p = chiama("pinChatMessage", token, chat_id=chat, message_id=r["result"]["message_id"],
                   disable_notification="true")
        print("→ fissato in alto" if p.get("ok") else
              f"→ non fissato: {p.get('description')} (al bot serve il permesso 'Modifica messaggi altrui')")


def main(argv):
    if argv and argv[0] == "--annuncio":
        token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
        if not (token and chat):
            sys.exit("Telegram non configurato (mancano TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID).")
        annuncio(argv[1], "--fissa" in argv, token, chat)
        return
    prova = "--prova" in argv
    file_ = [a for a in argv if not a.startswith("--")
             and os.path.basename(a).startswith("briefing-") and a.endswith(".md")
             and not a.endswith("-en.md") and os.path.exists(a)]
    if not file_:
        print("Nessun nuovo briefing italiano da pubblicare.")
        return
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not prova and not (token and chat):
        print("Telegram non configurato (mancano TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID): salto.")
        return
    for p in sorted(file_)[-2:]:  # al massimo gli ultimi due, per non intasare il canale
        testo = messaggio(p)
        if prova:
            print(testo, "\n" + "-" * 40)
        else:
            print(p, "→ inviato" if invia(testo, token, chat) else "→ Telegram ha rifiutato il messaggio")


if __name__ == "__main__":
    main(sys.argv[1:])
