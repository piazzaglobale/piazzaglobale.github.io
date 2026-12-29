"""Registra la voce del copione (Aiden, voce sintetica Qwen3-TTS, licenza Apache-2.0). Uso: python voce.py COPIONE.json 1 2 3  (numeri = tentativi)
Il modello grande segue le indicazioni di tono; il tentativo 5 usa quello piccolo, piu' piatto ma veloce: e' la riserva."""
import json, os, sys, time
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
from copione import controlla, parlato

with open(sys.argv[1], encoding="utf-8") as f: c = json.load(f)
err = controlla(c, sys.argv[1])
if err: raise SystemExit("Copione da correggere:\n- " + "\n- ".join(err))
testo = " ".join(parlato(s["voce"]) for s in c["scene"])
os.makedirs("voce", exist_ok=True)
TONO = {"sobrio": "Leggi come un conduttore del telegiornale che racconta un'unica notizia dall'inizio alla fine: tono serio, rispettoso e costante, voce calda, frasi legate tra loro, dizione italiana chiarissima."}.get(c["umore"],
    "Leggi come un conduttore del telegiornale che racconta un'unica storia dall'inizio alla fine: tono vivo, sicuro e naturale, uguale dalla prima all'ultima frase. Ogni frase continua il discorso di quella prima, senza stacchi e senza cambi d'umore. Dizione italiana chiarissima.")
for seme in map(int, sys.argv[2:]):
    piccolo = seme == 5
    q = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-%s-CustomVoice" % ("0.6B" if piccolo else "1.7B"), device_map="cpu", dtype=torch.float32)
    torch.manual_seed(seme); np.random.seed(seme); a = time.time()
    w, sr = q.generate_custom_voice(text=testo, language="Italian", speaker="Aiden", instruct=None if piccolo else TONO, max_new_tokens=700)
    sf.write(f"voce/{'riserva-' if piccolo else ''}{seme}.wav", np.asarray(w[0], dtype="float32").squeeze(), sr)
    print(f"registrazione {seme}: {len(w[0]) / sr:.1f}s, creata in {time.time() - a:.0f}s", flush=True)
