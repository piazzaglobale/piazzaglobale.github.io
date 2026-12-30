"""Storie di Instagram che portano al sito: ogni giorno una sul briefing e una su una pagina utile (richiesta dell'utente, 30 dicembre 2026).

Instagram non permette ai programmi di mettere link cliccabili nelle storie: la storia rimanda al «link in bio».
In piu' ogni giorno un promemoria ("link"): alle 18:30 Buffer avvisa l'utente sul telefono, che aggiunge l'adesivo con il link e pubblica.
Le altre escono subito, senza coda: Buffer gratis tiene solo 10 post in attesa per canale e quei posti servono ai video.

Uso:  python storie.py decidi               -> scrive quali storie mancano oggi ("briefing", "sito", "link" o niente)
      python storie.py crea TIPO            -> disegna pronte/storia-AAAA-MM-GG-TIPO.jpg
      python storie.py pubblica TIPO URL    -> la pubblica su Instagram, una sola volta al giorno
      python storie.py bozza TIPO URL       -> prova: crea una bozza su Buffer e la cancella, non esce nulla
"""
import datetime, glob, json, os, re, sys, time, urllib.request

SITO = "https://piazzaglobale.github.io/"
GIORNI, MESI = ("LUN", "MAR", "MER", "GIO", "VEN", "SAB", "DOM"), ("GEN", "FEB", "MAR", "APR", "MAG", "GIU", "LUG", "AGO", "SET", "OTT", "NOV", "DIC")
# (pagina, domanda, che cosa ci trovi, voce del menu dopo il link in bio)
PAGINE = [
    ("guide/calcolo-rata-mutuo.html", "Quanto pagheresti di mutuo al mese?", "Scrivi importo, tasso e anni: la rata esce subito", "Calcolatori"),
    ("guide/quanto-rendono-10000-euro.html", "I tuoi risparmi, quanto rendono davvero?", "Conto, deposito e titoli di Stato a confronto, tasse già tolte", "Calcolatori"),
    ("prezzo-oro-oggi.html", "Quanto vale l'oro che hai in casa?", "Il prezzo al grammo in euro e un calcolatore per il tuo", "Quotazioni"),
    ("guide/cos-e-l-inflazione.html", "I soldi fermi, quanto perdono?", "Metti la cifra e scopri quanto varrà fra qualche anno", "Calcolatori"),
    ("ftse-mib-oggi.html", "Come sta andando la Borsa di Milano?", "Il valore di oggi, il grafico e le notizie", "Quotazioni"),
    ("guide/interesse-composto-calcolo.html", "Risparmi un po' ogni mese: quanto diventa?", "Il calcolatore gratuito con il versamento mensile", "Calcolatori"),
    ("prezzo-bitcoin-oggi.html", "Quanto vale un Bitcoin adesso?", "Il prezzo in euro, il grafico e le notizie", "Quotazioni"),
    ("guide/cos-e-un-dividendo.html", "Che cos'è un dividendo?", "Spiegato semplice, con un calcolatore gratuito", "Calcolatori"),
    ("guide/calcolo-rata-prestito.html", "Un prestito, quanto ti costa davvero?", "Vedi subito la rata e il costo totale", "Calcolatori"),
    ("prezzo-petrolio-oggi.html", "Petrolio: sale o scende?", "Il prezzo di oggi, il grafico e le notizie", "Quotazioni"),
    ("guide/quanto-risparmiare-al-mese.html", "Quanto mettere via ogni mese?", "Scrivi la cifra e gli anni: lo vedi subito", "Calcolatori"),
]


def adesso():
    from tiktok_buffer import ROMA
    return datetime.datetime.now(ROMA)


def briefing_di_oggi(oggi):
    """L'ultimo briefing italiano di oggi, o None."""
    f = sorted(x for x in glob.glob(f"briefing/briefing-{oggi:%Y-%m-%d}-*.md") if not x.endswith("-en.md"))
    return f[-1] if f else None


def punti(percorso):
    """[(argomento, frase)] dal riassunto «In 30 secondi»."""
    with open(percorso, encoding="utf-8") as f: t = f.read()
    blocco = t.split("**In 30 secondi**", 1)[1].split("\n## ", 1)[0]
    out = []
    for r in blocco.splitlines():
        m = re.match(r"\s*[-*]\s+\*\*(.+?)\*\*\s*:?\s*(.+)", r)
        if m: out.append((m[1].strip(" :"), re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", m[2]).replace("**", "").strip()))
    if len(out) < 2: raise SystemExit("Riassunto del briefing non riconosciuto: nessuna storia.")
    return [(a, b[0].upper() + b[1:]) for a, b in out]


def pagina_del_giorno(oggi, tipo="sito"):
    """Quella del promemoria e' sempre diversa da quella automatica dello stesso giorno."""
    return PAGINE[(oggi.toordinal() + (5 if tipo == "link" else 1)) % len(PAGINE)]


def indirizzo(oggi): return SITO + pagina_del_giorno(oggi, "link")[0] + "?utm_source=instagram&utm_campaign=storia-link"


def titolo(tipo, oggi):
    """Prima riga del post: serve anche a riconoscere la storia gia' uscita."""
    return f"Storia {dict(briefing='del briefing', sito='del sito', link='con link')[tipo]} {oggi:%d/%m/%Y}"


# ------------------------------------------------------------ disegno
def righe(testo, f, largo):
    out = [""]
    for p in testo.split():
        q = (out[-1] + " " + p).strip()
        if f.getlength(q) > largo and out[-1]: out.append(p)
        else: out[-1] = q
    if len(out) > 1 and len(out[-1]) < 6 and " " in out[-2]:      # niente parolina sola sull'ultima riga
        prima, ultima = out[-2].rsplit(" ", 1); out[-2:] = [prima, ultima + " " + out[-1]]
    return out


def fondo():
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("RGB", (1080, 1920)); d = ImageDraw.Draw(im)
    for y in range(1920):
        k = y / 1919; d.line((0, y, 1080, y), fill=tuple(int(a + (b - a) * k) for a, b in zip((14, 44, 112), (5, 12, 34))))
    luce = Image.new("RGB", im.size); g = ImageDraw.Draw(luce); g.ellipse((420, -260, 1400, 640), fill=(26, 95, 208)); g.ellipse((-360, 1300, 460, 2100), fill=(16, 90, 110))
    from PIL import ImageChops
    return ImageChops.add(im, luce.filter(ImageFilter.GaussianBlur(170)).point(lambda v: int(v * .55)))


def testata(d, etichetta, oggi):
    import immagini as I
    from animazioni import font
    I._logo(d, 70, 150, 46); d.text((184, 148), "Piazza Globale", font=font(48), fill="white"); d.text((184, 206), "piazzaglobale.github.io", font=font(31, "medio"), fill=(255, 214, 120))
    s = f"{GIORNI[oggi.weekday()]} {oggi.day} {MESI[oggi.month - 1]}"; d.text((1010, 172), s, font=font(36, "medio"), fill=(214, 226, 250), anchor="ra")
    f = font(34); w = f.getlength(etichetta); d.rounded_rectangle((70, 292, 70 + w + 48, 352), radius=30, fill=(52, 226, 138)); d.text((94, 322), etichetta, font=f, fill=(6, 20, 40), anchor="lm")


def invito(d, sopra, sotto, y=1470):
    from animazioni import font
    d.text((540, y), sopra, font=font(46, "medio"), fill="white", anchor="mm")
    d.rounded_rectangle((170, y + 46, 910, y + 186), radius=70, fill=(255, 200, 66)); d.text((540, y + 116), "LINK IN BIO", font=font(76), fill=(12, 20, 40), anchor="mm")
    d.text((540, y + 232), sotto, font=font(36, "medio"), fill=(255, 222, 140), anchor="mm")


def invito_link(d, y=1470):
    """Sotto la freccia resta lo spazio vuoto per l'adesivo con il link."""
    from animazioni import font
    d.text((540, y), "Tocca il link: è gratis", font=font(48), fill=(255, 200, 66), anchor="mm")
    d.polygon([(505, y + 48), (575, y + 48), (540, y + 88)], fill=(255, 200, 66))


def disegna_briefing(percorso, oggi):
    from PIL import ImageDraw
    from animazioni import font
    im = fondo(); d = ImageDraw.Draw(im, "RGBA"); testata(d, "BRIEFING DI OGGI", oggi)
    d.text((70, 380), "Il mondo", font=font(104), fill="white"); d.text((70, 490), "in 30 secondi", font=font(104), fill=(255, 200, 66))
    tutti, su, giu = punti(percorso), 640, 1400; colori = [(255, 200, 66), (76, 190, 255), (52, 226, 138), (255, 120, 120), (190, 150, 255)]
    for n, dim in ((5, 36), (5, 34), (4, 36), (4, 34), (4, 32), (3, 36), (3, 32), (2, 32)):       # il testo non si taglia mai: se non ci sta, un punto in meno
        scelti = [(a, righe(b, font(dim, "medio"), 860)) for a, b in tutti[:n]]; alti = [66 + len(r) * (dim + 10) + 26 for _, r in scelti]
        if sum(alti) + 18 * (len(alti) - 1) <= giu - su: break
    else: raise SystemExit("Il riassunto e' troppo lungo per una storia.")
    y = su + (giu - su - sum(alti) - 18 * (len(alti) - 1)) // 2
    for (a, r), h, c in zip(scelti, alti, colori):
        d.rounded_rectangle((70, y, 1010, y + h), radius=26, fill=(255, 255, 255, 22)); d.rounded_rectangle((70, y + 16, 80, y + h - 16), radius=5, fill=c)
        d.text((108, y + 18), a, font=font(40), fill=c)
        for i, x in enumerate(r): d.text((108, y + 72 + i * (dim + 10)), x, font=font(dim, "medio"), fill="white")
        y += h + 18
    invito(d, "Leggi il briefing completo, gratis", "poi tocca «Briefing» nel menu"); return im


def fotografa(pagina):
    from playwright.sync_api import sync_playwright
    os.makedirs("pronte", exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_context(viewport={"width": 360, "height": 1400}, device_scale_factor=2, is_mobile=True, locale="it-IT", timezone_id="Europe/Rome").new_page()
        r = g.goto(SITO + pagina); g.wait_for_timeout(6000)
        if not r or r.status != 200: raise SystemExit(f"Pagina {pagina} non disponibile")
        g.add_style_tag(content=".share,.top .nav,.crumb,.tgbox{display:none!important}"); g.wait_for_timeout(500)
        y = g.evaluate("""() => { const e = document.querySelector('.calc') || document.querySelector('.oggi-hero') || document.querySelector('.phead, h1'); return Math.max(0, e.getBoundingClientRect().top + scrollY - 16) }""")
        g.screenshot(path="pronte/pagina.png", full_page=True); b.close()
    return int(y * 2)


def disegna_sito(oggi, tipo="sito"):
    from PIL import Image, ImageDraw
    from animazioni import font
    pagina, domanda, cosa, menu = pagina_del_giorno(oggi, tipo); y0 = fotografa(pagina)
    im = fondo(); d = ImageDraw.Draw(im, "RGBA"); testata(d, "GRATIS SUL NOSTRO SITO", oggi)
    dim = 92
    while len(righe(domanda, font(dim), 940)) > 2: dim -= 4
    y = 384
    for r in righe(domanda, font(dim), 940): d.text((70, y), r, font=font(dim), fill="white"); y += dim + 12
    for r in righe(cosa, font(40, "medio"), 940): d.text((70, y + 14), r, font=font(40, "medio"), fill=(255, 222, 140)); y += 52
    su, giu = y + 50, 1410; s = Image.open("pronte/pagina.png").convert("RGB"); k = 700 / s.width; alto = giu - su
    pezzo = s.crop((0, y0, s.width, min(s.height, y0 + int(alto / k)))); pezzo = pezzo.resize((700, int(pezzo.height * k)), Image.LANCZOS)
    foglio = Image.new("RGB", (700, alto), (244, 247, 252)); foglio.paste(pezzo, (0, 0)); m = Image.new("L", foglio.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 699, alto - 1), radius=44, fill=255)
    d.rounded_rectangle((172, su - 18, 908, giu + 18), radius=60, fill=(10, 14, 26, 255), outline=(160, 184, 230, 255), width=4); im.paste(foglio, (190, su), m)
    if tipo == "link": invito_link(ImageDraw.Draw(im)); return im
    invito(ImageDraw.Draw(im), "Provalo adesso, senza registrazione", f"poi tocca «{menu}» nel menu"); return im


# ------------------------------------------------------------ Buffer
def instagram(chiave):
    from tiktok_buffer import canali
    return next((c for c, s, _ in canali(chiave) if s == "instagram"), None)


def gia_uscite(chiave, canale):
    """Prime righe dei post recenti, anche non riusciti: meglio saltare un giorno che uscire due volte."""
    from tiktok_buffer import ORG, graphql
    d = graphql('query { posts(first: 50, input: { organizationId: "%s", filter: { status: [scheduled, sending, sent, error], channelIds: ["%s"] }, '
                'sort: [{ field: dueAt, direction: desc }] }) { edges { node { text } } } }' % (ORG, canale), chiave)
    return {(e["node"].get("text") or "").split("\n")[0].strip() for e in d["posts"]["edges"]}


def decidi(ora):
    """La storia del briefing appena ce n'e' uno di oggi; quella del sito dalle 17."""
    if os.environ.get("PROVA"): return ["briefing", "sito", "link"]
    chiave = os.environ.get("BUFFER_API_KEY", "").strip(); canale = chiave and instagram(chiave)
    if not canale: return []
    fatte, oggi, h = gia_uscite(chiave, canale), ora.date(), ora.hour + ora.minute / 60; out = []
    if 7.5 <= h < 22 and briefing_di_oggi(oggi) and titolo("briefing", oggi) not in fatte: out.append("briefing")
    if 17 <= h < 22 and titolo("sito", oggi) not in fatte: out.append("sito")
    if 16 <= h < 21 and titolo("link", oggi) not in fatte: out.append("link")       # dalle 16, per avere prezzi freschi; dopo le 18:30 parte subito
    return out


def manda(tipo, url, ora, bozza):
    from tiktok_buffer import carica_video, graphql
    chiave = os.environ["BUFFER_API_KEY"].strip(); canale = instagram(chiave); t = titolo(tipo, ora.date())
    if not canale: raise SystemExit("Instagram non e' collegato a Buffer.")
    if not bozza and t in gia_uscite(chiave, canale): print("Gia' uscita oggi:", t); return
    asset = carica_video(chiave, url, os.path.basename(url)); quando = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=60)
    tempi = f'mode: customScheduled, dueAt: "{quando.isoformat()}", saveToDraft: true' if bozza else "mode: shareNow"
    testo, modo, extra = t, "automatic", ""
    if tipo == "link":
        ore = ora.replace(hour=18, minute=30, second=0, microsecond=0); link = indirizzo(ora.date())
        testo, modo, extra = f"{t}\n\nAggiungi l'adesivo «Link» sotto la freccia e incolla:\n{link}", "notification", ", link: " + json.dumps(link)
        if not bozza and ora < ore - datetime.timedelta(minutes=5): tempi = f'mode: customScheduled, dueAt: "{ore.astimezone(datetime.timezone.utc).isoformat()}"'
    r = graphql('mutation { r: createPost(input: { text: %s, channelId: "%s", schedulingType: %s, %s, assets: [{ image: { id: "%s", metadata: { altText: %s } } }], '
                'metadata: { instagram: { type: story, shouldShareToFeed: false%s } } }) { ... on PostActionSuccess { post { id status } } ... on MutationError { message } } }'
                % (json.dumps(testo), canale, modo, tempi, asset, json.dumps(t), extra), chiave)["r"]
    if "post" not in r: raise SystemExit("Buffer: " + r.get("message", str(r)))
    print("bozza creata" if bozza else "pubblicata", t, r["post"])
    if bozza: print("bozza cancellata:", graphql('mutation { r: deletePost(input: { id: "%s" }) { __typename } }' % r["post"]["id"], chiave)["r"]["__typename"])


def in_linea(url, minuti=12):
    """Aspetta che il sito aggiornato sia online prima di mandarci le persone."""
    for _ in range(minuti * 3):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                if r.status == 200: return True
        except OSError: pass
        time.sleep(20)
    return False


def main():
    cosa, ora = sys.argv[1], adesso(); oggi = ora.date()
    if cosa == "decidi": print(" ".join(decidi(ora))); return
    tipo = sys.argv[2]
    if cosa == "crea":
        b = briefing_di_oggi(oggi)
        if tipo == "briefing" and not b and os.environ.get("PROVA"): b = sorted(x for x in glob.glob("briefing/briefing-*.md") if not x.endswith("-en.md"))[-1]
        if tipo == "briefing" and (not b or not in_linea(SITO + b[:-3] + ".html")): raise SystemExit("Il briefing di oggi non e' online: nessuna storia.")
        os.makedirs("pronte", exist_ok=True); im = disegna_briefing(b, oggi) if tipo == "briefing" else disegna_sito(oggi, tipo)
        p = f"pronte/storia-{oggi:%Y-%m-%d}-{tipo}.jpg"; im.save(p, quality=93); print(p)
    else: manda(tipo, sys.argv[3], ora, cosa == "bozza")


if __name__ == "__main__":
    main()
