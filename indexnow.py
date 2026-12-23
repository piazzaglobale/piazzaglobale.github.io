"""Avvisa i motori di ricerca (Bing, Yandex, Seznam, Naver… tramite IndexNow) che il sito è stato aggiornato.

Gira su GitHub Actions dopo la pubblicazione. Per non sembrare spam invia le pagine del sito
una volta al giorno (giro delle 06 UTC) e, a ogni nuovo briefing, solo le pagine nuove.
La chiave è pubblica per design: il file <chiave>.txt sta nella radice del sito e dimostra che il sito è nostro.

Uso:  python indexnow.py                 → invio giornaliero (solo alle 06 UTC, altrimenti non fa nulla)
      python indexnow.py --tutto         → invia subito tutte le pagine della sitemap
      python indexnow.py pagina.html …   → invia solo queste pagine (percorsi relativi al sito)
"""
import datetime
import json
import re
import sys
import urllib.error
import urllib.request

from config_sito import URL_SITO

CHIAVE = "f0ea47c1dc9e985c193ca70f0ca77b2a"
API = "https://api.indexnow.org/indexnow"


def pagine_sitemap(sito):
    with urllib.request.urlopen(sito + "sitemap.xml", timeout=30) as r:
        return re.findall(r"<loc>([^<]+)</loc>", r.read().decode("utf-8"))


def invia(sito, urls):
    host = sito.split("://", 1)[1].strip("/")
    dati = {"host": host, "key": CHIAVE, "keyLocation": sito + CHIAVE + ".txt", "urlList": urls[:10000]}
    req = urllib.request.Request(API, data=json.dumps(dati).encode(), method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print(f"IndexNow: {len(urls)} pagine inviate (risposta {r.status}).")
    except urllib.error.HTTPError as e:
        # 202 = ricevuto, in verifica; 422/403 = chiave non ancora visibile: riprova al giro dopo
        print(f"IndexNow: risposta {e.code} {e.read().decode()[:200]}")


def main():
    sito = URL_SITO.rstrip("/") + "/"
    argomenti = [a for a in sys.argv[1:] if not a.startswith("--")]
    if argomenti:
        # i briefing nel repository (briefing/briefing-…-en.md) diventano pagine del sito
        urls = []
        for a in argomenti:
            m = re.search(r"(briefing-\d{4}-\d{2}-\d{2}-\d{4})(-en)?\.md$", a)
            if m:
                urls.append(sito + ("en/" if m.group(2) else "") + "briefing/" + m.group(1) + ".html")
            elif a.endswith(".html"):
                urls.append(sito + a)
        if urls:
            urls += [sito, sito + "en/"]
            invia(sito, urls)
        else:
            print("IndexNow: nessuna pagina nuova da inviare.")
        return
    if "--tutto" not in sys.argv and datetime.datetime.now(datetime.timezone.utc).hour != 6:
        print("IndexNow: invio giornaliero alle 06 UTC, ora niente da fare.")
        return
    invia(sito, pagine_sitemap(sito))


if __name__ == "__main__":
    main()
