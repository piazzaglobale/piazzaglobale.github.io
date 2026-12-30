"""Fotografa la pagina vera del sito da mostrare in chiusura. Uso: python schermo.py COPIONE.json"""
import glob, json, os, sys, urllib.request
from playwright.sync_api import sync_playwright

SITO = "https://piazzaglobale.github.io/"
with open(sys.argv[1], encoding="utf-8") as f: pagina = json.load(f)["pagina"]
if pagina == "briefing":                      # il briefing piu' recente gia' online
    pagina = "notizie.html"
    for p in sorted((x for x in glob.glob("briefing/*.md") if not x.endswith("-en.md")), reverse=True)[:6]:
        u = "briefing/" + os.path.basename(p)[:-3] + ".html"
        try: urllib.request.urlopen(SITO + u, timeout=20); pagina = u; break
        except OSError: pass
os.makedirs("schermo", exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    g = b.new_context(viewport={"width": 360, "height": 2000}, device_scale_factor=2, is_mobile=True, locale="it-IT", timezone_id="Europe/Rome").new_page()
    r = g.goto(SITO + pagina); g.wait_for_timeout(6000)
    if not r or r.status != 200: raise SystemExit(f"Pagina {pagina} non disponibile")
    # solo quello che serve a chi guarda: via i pulsanti di condivisione e il menu
    g.add_style_tag(content=".share,.top .nav,.crumb,.tgbox{display:none!important}"); g.wait_for_timeout(500)
    # tre punti della pagina, [inizio, altezza]: in alto, il grafico o il calcolatore, le notizie o la spiegazione
    tappe = g.evaluate("""() => { const q = (l, no) => { for (const s of l) for (const e of document.querySelectorAll(s)) { const b = e.closest('.box, .card') || e; if (b !== no && b.offsetHeight) return b } return null };
        const r = e => { if (!e) return [0, 0]; const b = e.getBoundingClientRect(); return [Math.max(0, b.top + scrollY - 14) * 2, b.height * 2] };
        const a = q(['.oggi-hero', '.phead', 'h1']), b = q(['.tv', '.calc', '.hms', '.tab'], a), c = b && b.querySelector('.calc-out') || q(['.ff', '.doc', '.tab'], b); return [a, b, c].map(r) }""")
    with open("schermo/pagina.json", "w") as f: json.dump({"tappe": tappe}, f)
    print("tappe", tappe); g.screenshot(path="schermo/pagina.png"); print("pagina mostrata:", pagina)
