"""Analisi locale (gratuita): categorie, urgenza, raggruppamento della stessa notizia."""
import re

import config

_CAT_RE = {
    cat: re.compile(r"\b(" + "|".join(re.escape(k) for k in sorted(kws, key=len, reverse=True)) + r")\b", re.I)
    for cat, kws in config.CATEGORIE.items()
}
_URG = [(re.compile(r"\b" + re.escape(k), re.I), p) for k, p in config.URGENZA.items()]

_STOP = set("""the a an of to in on for and or with from by at as is are was be after over amid
says said new will its his her their this that into than more about could would may has have
del della delle dei degli il lo la le gli un una per con su tra fra che non nel nella sono come
alla alle dal dalla anche dopo""".split())


def classifica(n):
    testo = f"{n['titolo']} {n.get('sommario', '')}"
    cats = [c for c, rx in _CAT_RE.items() if rx.search(testo)]
    if not cats:
        cats = {"crypto": ["Crypto"]}.get(n["area"], ["Altro"])
    # l'urgenza si calcola sul titolo (i sommari sono rumorosi)
    urg = sum(p for rx, p in _URG if rx.search(n["titolo"]))
    urg += config.BONUS_FONTE.get(n["fonte"], 0)
    mag = n.get("magnitudo") or 0
    if mag >= 7:
        urg += 7
    elif mag >= 6:
        urg += 4
    elif mag >= 5.5:
        urg += 1
    n["categorie"] = cats
    n["urgenza"] = urg
    return n


def _token(titolo):
    parole = re.findall(r"[a-zà-ü0-9$€%]+", titolo.lower())
    return {p for p in parole if len(p) > 2 and p not in _STOP}


def raggruppa(notizie, soglia=0.42):
    """Raggruppa titoli simili (stesso evento da fonti diverse).

    Restituisce una lista di gruppi ordinati per importanza; ogni gruppo ha
    la notizia principale, le altre fonti e un punteggio.
    """
    gruppi = []
    for n in sorted(notizie, key=lambda x: x["pubblicato"]):
        tk = _token(n["titolo"])
        if not tk:
            continue
        migliore, sim_max = None, 0.0
        for g in gruppi:
            inter = len(tk & g["token"])
            if inter < 2:
                continue
            sim = inter / len(tk | g["token"])
            if sim > sim_max:
                migliore, sim_max = g, sim
        if migliore is not None and sim_max >= soglia:
            migliore["notizie"].append(n)
            migliore["fonti"].add(n["fonte"])
        else:
            gruppi.append({"token": tk, "notizie": [n], "fonti": {n["fonte"]}})

    risultato = []
    for g in gruppi:
        ns = sorted(g["notizie"], key=lambda x: (-x["urgenza"], x["pubblicato"]))
        principale = dict(ns[0])
        n_fonti = len(g["fonti"])
        principale["punteggio"] = max(x["urgenza"] for x in ns) + min(n_fonti - 1, 5)
        principale["n_fonti"] = n_fonti
        principale["immagine"] = next((x["immagine"] for x in ns if x.get("immagine")), "")
        principale["ultimo"] = max(x["pubblicato"] for x in ns)
        principale["altre"] = [{"fonte": x["fonte"], "link": x["link"], "titolo": x["titolo"]}
                               for x in ns[1:8]]
        cats = []
        for x in ns:
            for c in x["categorie"]:
                if c not in cats:
                    cats.append(c)
        principale["categorie"] = [c for c in cats if c != "Altro"] or ["Altro"]
        risultato.append(principale)
    risultato.sort(key=lambda x: (x["punteggio"], x["ultimo"]), reverse=True)
    return risultato
