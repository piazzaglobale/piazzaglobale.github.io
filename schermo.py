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
    g = b.new_context(viewport={"width": 390, "height": 1500}, device_scale_factor=2, is_mobile=True, locale="it-IT", timezone_id="Europe/Rome").new_page()
    r = g.goto(SITO + pagina); g.wait_for_timeout(6000)
    if not r or r.status != 200: raise SystemExit(f"Pagina {pagina} non disponibile")
    g.screenshot(path="schermo/pagina.png"); print("pagina mostrata:", pagina)
