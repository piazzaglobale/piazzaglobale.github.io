"""Registra la voce del copione: voce maschile italiana di Pocket TTS (Kyutai), sintetica, gratuita, licenza CC BY 4.0.
Uso: python voce.py COPIONE.json 1 2 3  (numeri = tentativi). Il montaggio tiene la lettura piu' naturale tra quelle fedeli al testo.
Scelta dall'utente il 30 dicembre 2026: quella di prima era una voce americana e in italiano suonava robotica."""
import json, os, sys, time
import numpy as np, soundfile as sf, torch
from pocket_tts import TTSModel
from copione import controlla, parlato

with open(sys.argv[1], encoding="utf-8") as f: c = json.load(f)
err = controlla(c, sys.argv[1])
if err: raise SystemExit("Copione da correggere:\n- " + "\n- ".join(err))
testo = " ".join(parlato(s["voce"]) for s in c["scene"])
os.makedirs("voce", exist_ok=True)
m = TTSModel.load_model(language="italian_24l"); voce = m.get_state_for_audio_prompt("giovanni")
for seme in map(int, sys.argv[2:]):
    torch.manual_seed(seme); np.random.seed(seme); a = time.time()
    x = m.generate_audio(voce, testo).numpy().astype("float32").squeeze(); sf.write(f"voce/{seme}.wav", x, m.sample_rate)
    print(f"registrazione {seme}: {len(x) / m.sample_rate:.1f}s, creata in {time.time() - a:.0f}s", flush=True)
