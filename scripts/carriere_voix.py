"""Génère la voix off (ElevenLabs, voix Camille) + minutage par mot pour chaque épisode En carrière.
Usage : python3 scripts/carriere_voix.py [--dossier modeles/cours] <episode> [...]  → <dossier>/<ep>.mp3 et <ep>_timing.json"""
import sys, json, base64, os, urllib.request
VOICE = "Da9VfudgKUvFOKayCiue"  # Camille - Content Creator (choix de la fondatrice, 13/12)
args = sys.argv[1:]
D = os.path.join(os.path.dirname(__file__), "..", "modeles", "carriere")
if args and args[0] == "--dossier": D = os.path.join(os.path.dirname(__file__), "..", args[1]); args = args[2:]
eps = json.load(open(os.path.join(D, "episodes.json")))
for ep in args:
    sc = eps[ep]["scenes"]; parts = [(s.get("tag", "") + " " + s["text"]).strip() for s in sc]; text = " ".join(parts)
    # Réglages Camille (fondatrice) : eleven_v4, français, stabilité 0,5, ressemblance 0,75,
    # pas de vitesse ni de style (débit naturel), MP3 44,1 kHz 128 kb/s. Balises : accroche [excited],
    # erreurs [serious], solutions [warmly]. Un seul appel par vidéo = une piste continue. Ne pas accélérer ni couper l'audio ensuite.
    body = json.dumps({"text": text, "model_id": "eleven_v4", "language_code": "fr",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
                                 data=body, headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req))
    open(os.path.join(D, ep + ".mp3"), "wb").write(base64.b64decode(r["audio_base64"]))
    al = r["alignment"]; ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    # mots + scène de chaque mot
    words, pos, cur = [], 0, None
    bounds = []; p = 0
    for t in parts: bounds.append((p, p + len(t))); p += len(t) + 1
    for i, c in enumerate(ch):
        if c.strip():
            if cur is None: cur = {"w": "", "s": st[i], "i": i}
            cur["w"] += c; cur["e"] = en[i]
        elif cur: words.append(cur); cur = None
    if cur: words.append(cur)
    words = [w for w in words if not (w["w"].startswith("[") or w["w"].endswith("]"))]  # balises retirées des sous-titres
    for w in words: w["sc"] = next(k for k, (a, b) in enumerate(bounds) if a <= w["i"] < b); del w["i"]
    json.dump({"words": words, "dur": en[-1]}, open(os.path.join(D, ep + "_timing.json"), "w"), ensure_ascii=False)
    print(ep, round(en[-1], 2), "s", len(words), "mots")
