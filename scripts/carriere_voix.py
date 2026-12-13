"""Génère la voix off (ElevenLabs, voix Camille) + minutage par mot pour chaque épisode En carrière.
Usage : python3 scripts/carriere_voix.py <episode> [...]  → modeles/carriere/<ep>.mp3 et <ep>_timing.json"""
import sys, json, base64, os, urllib.request
VOICE = "Da9VfudgKUvFOKayCiue"  # Camille - Content Creator (choix de la fondatrice, 13/12)
D = os.path.join(os.path.dirname(__file__), "..", "modeles", "carriere")
eps = json.load(open(os.path.join(D, "episodes.json")))
for ep in sys.argv[1:]:
    sc = eps[ep]["scenes"]; text = " ".join(s["text"] for s in sc)
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.3, "speed": 1.08}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
                                 data=body, headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req))
    open(os.path.join(D, ep + ".mp3"), "wb").write(base64.b64decode(r["audio_base64"]))
    al = r["alignment"]; ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    # mots + scène de chaque mot
    words, pos, cur = [], 0, None
    bounds = []; p = 0
    for s in sc: bounds.append((p, p + len(s["text"]))); p += len(s["text"]) + 1
    for i, c in enumerate(ch):
        if c.strip():
            if cur is None: cur = {"w": "", "s": st[i], "i": i}
            cur["w"] += c; cur["e"] = en[i]
        elif cur: words.append(cur); cur = None
    if cur: words.append(cur)
    for w in words: w["sc"] = next(k for k, (a, b) in enumerate(bounds) if a <= w["i"] < b); del w["i"]
    json.dump({"words": words, "dur": en[-1]}, open(os.path.join(D, ep + "_timing.json"), "w"), ensure_ascii=False)
    print(ep, round(en[-1], 2), "s", len(words), "mots")
