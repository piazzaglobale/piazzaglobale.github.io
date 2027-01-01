"""Regole e controlli dei copioni dei video parlati. Solo libreria standard: gira anche sul PC, dal briefing.

Uso:  python copione.py controlla notiziario/2026-12-29-mercati.json   → "OK" oppure l'elenco degli errori
      python copione.py foto                                           → le foto disponibili con la descrizione
"""
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(QUI, "archivio", "foto.json"), encoding="utf-8") as _f:
        ELENCO = json.load(_f)
except OSError:
    ELENCO = {}
COLORI = ("oro", "verde", "rosso", "azzurro", "viola", "bianco")
USCITE = {"notizia": (12, 30), "mercati": (19, 0)}
# Musica di Kevin MacLeod (incompetech.com), licenza CC BY 4.0: due brani per umore, si alternano
MUSICHE = {"tensione": ["Industrial Cinematic", "The Complex"], "energia": ["The Complex", "Rising Tide"],
           "leggero": ["Inspired", "Airship Serenity"], "sobrio": ["Floating Cities", "Disquiet"]}
PAGINE = ("briefing", "index.html", "mercati.html", "quotazioni-oggi.html", "notizie.html", "ftse-mib-oggi.html", "wall-street-oggi.html",
          "nasdaq-oggi.html", "dow-jones-oggi.html", "dax-oggi.html", "prezzo-bitcoin-oggi.html", "prezzo-ethereum-oggi.html", "prezzo-oro-oggi.html",
          "prezzo-argento-oggi.html", "prezzo-petrolio-oggi.html", "cambio-euro-dollaro-oggi.html", "guide/perche-sale-il-prezzo-oro.html",
          "guide/cos-e-lo-spread-btp-bund.html", "guide/perche-bitcoin-sale-e-scende.html", "guide/cos-e-il-ftse-mib.html", "guide/cos-e-l-inflazione.html",
          "guide/tassi-bce-e-mutui.html", "guide/cos-e-un-etf.html", "guide/interesse-composto-calcolo.html", "guide/cos-e-un-dividendo.html",
          "guide/calcolo-rata-mutuo.html", "guide/quanto-rendono-10000-euro.html", "perche-la-borsa-sale-o-scende-oggi.html", "calendario-borsa-2027.html",
          "calcolatori.html", "guide/calcolo-rata-prestito.html", "guide/quanto-risparmiare-al-mese.html",
          "guide/quanto-mutuo-posso-avere.html", "guide/oro-usato-quanto-vale-al-grammo.html", "guide/bollo-auto-2027-chi-non-paga.html")
CONSIGLI = r"\b(compra|comprate|vendi|vendete|investi|investite|conviene comprare|conviene vendere|affrettati|guadagno sicuro|occasione da non perdere)\b"


def parlato(s):
    """Il testo come va pronunciato: {a schermo|a voce} → a voce."""
    return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\2", s)


def mostrato(s):
    return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", s)


def controlla(c, percorso=""):
    e = []
    for k in ("giorno", "tipo", "umore", "colore", "titolo_post", "punti", "domanda", "hashtag", "fonti", "pagina", "scene"):
        if not c.get(k):
            e.append(f"manca '{k}'")
    if e:
        return e
    if c["tipo"] not in USCITE: e.append("tipo: notizia o mercati")
    if c["umore"] not in MUSICHE: e.append("umore: " + ", ".join(MUSICHE))
    if c["colore"] not in COLORI: e.append("colore: " + ", ".join(COLORI))
    if c["pagina"] not in PAGINE: e.append(f"pagina '{c['pagina']}' non ammessa: " + ", ".join(PAGINE))
    if percorso and os.path.basename(percorso) != f"{c['giorno']}-{c['tipo']}.json": e.append("il nome del file deve essere GIORNO-TIPO.json")
    if len(c["titolo_post"]) > 85: e.append("titolo_post: massimo 85 caratteri")
    if not 2 <= len(c["punti"]) <= 4: e.append("punti: da 2 a 4")
    if len(c["fonti"]) < 2: e.append("fonti: almeno 2")
    sc = c["scene"]
    if not 5 <= len(sc) <= 8: e.append("scene: da 5 a 8")
    tutto = " ".join(parlato(s.get("voce", "")) for s in sc)
    n = len(tutto.split())
    if not 60 <= n <= 110: e.append(f"testo parlato: {n} parole, devono essere 60-110")
    # dal 31 dicembre 2026: apertura a tutto schermo e discorso senza frammenti
    ga = c.get("gancio")
    if ga is None:
        if c["giorno"] >= "2026-12-31": e.append("manca 'gancio': [riga sopra max 26, parola o numero forte max 10, riga sotto max 28]")
    elif len(ga) != 3 or len(ga[0]) > 26 or len(ga[1]) > 10 or len(ga[2]) > 28: e.append("gancio: [riga sopra max 26, parola o numero forte max 10, riga sotto max 28]")
    elif sc[0].get("visuale", {}).get("tipo") != "foto": e.append("con il gancio la prima scena deve essere una foto (meglio con foto2)")
    if ga:
        frasi = [f for f in re.split(r"(?<=[.!?])\s+", tutto) if f.strip()]
        corte = [f for f in frasi if len(f.split()) < 6]
        if len(corte) > 1: e.append("discorso a pezzi, frasi troppo corte: " + " / ".join(corte))
        if len(frasi) > 7: e.append(f"{len(frasi)} frasi: massimo 7, legale tra loro")
    if "link in bio" not in sc[-1].get("voce", "").lower(): e.append("l'ultima scena deve finire con 'link in bio'")
    if len(sc[-1].get("perche", "")) > 36: e.append("ultima scena, perche: massimo 36 caratteri")
    ut = sc[-1].get("utile")
    if ut is not None:
        if len(ut) != 3 or any(len(x) != 3 or len(x[1]) > 18 or len(x[2]) > 28 for x in ut): e.append("ultima scena, utile: 3 voci [parola detta, vantaggio max 18, spiegazione max 28]")
        elif any(x[0].lower() not in parlato(sc[-1].get("voce", "")).lower() for x in ut): e.append("ultima scena, utile: la parola detta deve essere nella voce")
    if re.search(CONSIGLI, (tutto + " " + c["titolo_post"] + " " + " ".join(c["punti"])).lower()): e.append("niente consigli: togli compra/vendi/investi")
    if not sc[0].get("titolo"): e.append("la prima scena deve avere il titolo")
    for i, s in enumerate(sc, 1):
        v, g = s.get("voce", ""), s.get("visuale", {})
        q = f"scena {i}: "
        if not v: e.append(q + "manca 'voce'"); continue
        if len(parlato(v).split()) > 26: e.append(q + "massimo 26 parole")
        if re.search(r"\d|%|€|\$|&", parlato(v)): e.append(q + "numeri e simboli vanno scritti {a schermo|a voce}, es. {+7,5%|più sette e mezzo per cento}")
        if v.count("{") != v.count("}") or v.count("{") != v.count("|"): e.append(q + "parentesi {schermo|voce} non corrette")
        t = s.get("titolo")
        if t and (len(t) != 2 or len(t[0]) > 22 or len(t[1]) > 36): e.append(q + "titolo: [etichetta max 22 lettere, riga max 36]")
        if i == len(sc): continue                      # l'ultima mostra sempre la pagina del sito
        tipo = g.get("tipo")
        for k in ("foto", "foto2", "sfondo"):
            if g.get(k) and g[k] not in ELENCO: e.append(q + f"foto '{g[k]}' inesistente (elenco: python copione.py foto)")
        chiede = {"foto": ("foto",), "mappa": ("nome", "lon", "lat"), "grafico": ("simbolo", "titolo", "da"), "colonne": ("voci",),
                  "schede": ("voci",), "classifica": ("titolo", "nota", "righe")}
        if tipo not in chiede: e.append(q + "visuale.tipo: " + ", ".join(chiede)); continue
        for k in chiede[tipo]:
            if g.get(k) in (None, "", []): e.append(q + f"visuale {tipo}: manca '{k}'")
        if g.get("foto2") and not g.get("cambia"): e.append(q + "con foto2 serve 'cambia': la parola detta quando arriva")
        det = mostrato(v).lower() + " " + parlato(v).lower()
        for x in g.get("numeri", []):
            if len(x) != 4 or x[2] not in COLORI: e.append(q + "numeri: [testo, sotto, colore, parola detta]")
            elif x[3].lower() not in det: e.append(q + f"'{x[3]}' non e' nella voce")
            elif len(x[0]) > 9 or len(x[1]) > 38: e.append(q + "numeri: testo max 9 lettere, sotto max 38")
        if len(g.get("numeri", [])) > 2: e.append(q + "massimo 2 numeri")
        if g.get("cambia") and g["cambia"].lower() not in det: e.append(q + f"'{g['cambia']}' non e' nella voce")
        if tipo == "schede":
            for x in g.get("voci", []):
                if len(x) != 5 or x[3] not in COLORI or x[4] not in ("su", "giu", "pari", ""): e.append(q + "schede: [parola detta, titolo, esito, colore, su|giu|pari|]")
                elif x[0].lower() not in det: e.append(q + f"'{x[0]}' non e' nella voce")
            if not 2 <= len(g.get("voci", [])) <= 3: e.append(q + "schede: 2 o 3")
        if tipo == "colonne" and (not 2 <= len(g["voci"]) <= 4 or any(len(x) != 3 or x[2] not in COLORI or x[1] <= 0 for x in g["voci"])): e.append(q + "colonne: da 2 a 4 [nome, valore positivo, colore]")
        if tipo == "classifica" and (not 3 <= len(g["righe"]) <= 6 or any(len(x) != 2 or not isinstance(x[1], (int, float)) for x in g["righe"])): e.append(q + "classifica: da 3 a 6 [nome, variazione %]")
    foto = [g.get(k) for g in (s.get("visuale", {}) for s in sc) for k in ("foto", "foto2") if g.get(k)]
    if len(foto) < 2: e.append("servono almeno 2 scene con foto")
    if len(foto) != len(set(foto)): e.append("la stessa foto e' usata due volte")
    return e


def didascalia(c, brano):
    """Testo del post. tiktok_buffer.adatta() cambia poi link e hashtag per YouTube e Instagram."""
    usate = [g.get(k) for g in (s.get("visuale", {}) for s in c["scene"][:-1]) for k in ("foto", "foto2", "sfondo") if g.get(k)]
    autori = list(dict.fromkeys(f"{ELENCO[u]['autore']} ({ELENCO[u]['licenza']})" for u in usate))
    return (c["titolo_post"] + "\n\n" + "\n".join("👉 " + p for p in c["punti"]) + f"\n\n💬 {c['domanda']} Scrivilo nei commenti"
            "\n\n🌐 Grafici e notizie sul nostro sito: link in bio"
            f"\nFonti: {', '.join(c['fonti'])}."
            f"\nMusica: “{brano}” di Kevin MacLeod (incompetech.com), CC BY 4.0. Foto d'archivio: {', '.join(autori)}. Voce sintetica: Pocket TTS di Kyutai (CC BY 4.0)."
            "\nInformazione, non consulenza finanziaria.\n\n" + c["hashtag"].replace("#imparacontiktok", "").strip() + " #imparacontiktok")


if __name__ == "__main__":
    for uscita in (sys.stdout, sys.stderr):
        try: uscita.reconfigure(encoding="utf-8")
        except AttributeError: pass
    if sys.argv[1] == "controlla":
        try:
            with open(sys.argv[2], encoding="utf-8") as f: errori = controlla(json.load(f), sys.argv[2])
        except ValueError as ex: errori = [f"JSON non valido: {ex}"]
        print("\n".join("- " + x for x in errori) or "OK"); sys.exit(bool(errori))
    elif sys.argv[1] == "foto":
        for k, v in sorted(ELENCO.items()): print(f"{k}: {v['cosa']}")
