"""Resserre les pauses d'une voix off En carrière (v3 en met beaucoup) et recale le minutage.
Usage : python3 scripts/carriere_compact.py <episode> [...]
Entrée : modeles/carriere/<ep>.mp3 + <ep>_timing.json (copiés en <ep>_brut.*) → sortie au même nom."""
import sys, os, json, shutil, subprocess, numpy as np, soundfile as sf
D = os.path.join(os.path.dirname(__file__), "..", "modeles", "carriere"); SR = 44100
MAXG, KEEP, XF = 0.25, 0.15, 0.015
for ep in sys.argv[1:]:
    mp3, tj = os.path.join(D, ep + ".mp3"), os.path.join(D, ep + "_timing.json")
    if not os.path.exists(os.path.join(D, ep + "_brut.mp3")):
        shutil.copy(mp3, os.path.join(D, ep + "_brut.mp3")); shutil.copy(tj, os.path.join(D, ep + "_brut_timing.json"))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(D, ep + "_brut.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).copy(); T = json.load(open(os.path.join(D, ep + "_brut_timing.json"))); W = T["words"]
    cuts = []  # (début, fin) à retirer, en secondes
    for a, b in zip(W, W[1:]):
        g = b["s"] - a["e"]
        if g > MAXG: m = (a["e"] + b["s"]) / 2; r = (g - KEEP) / 2; cuts.append((m - r, m + r))
    end = W[-1]["e"] + 0.25; cuts.append((end, len(x) / SR))  # fin : 0,25 s après le dernier mot
    if W[0]["s"] > 0.08: cuts.insert(0, (0, W[0]["s"] - 0.05))
    out, pos, xf = [], 0, int(XF * SR)
    for c0, c1 in cuts:
        i0, i1 = int(c0 * SR), int(c1 * SR)
        seg = x[pos:i0].copy()
        if out and len(seg) > xf: seg[:xf] *= np.linspace(0, 1, xf)
        if len(seg) > xf: seg[-xf:] *= np.linspace(1, 0, xf)
        out.append(seg); pos = i1
    y = np.concatenate(out)
    def remap(t): return t - sum(min(c1, t) - c0 for c0, c1 in cuts if t > c0)
    for w in W: w["s"], w["e"] = round(remap(w["s"]), 3), round(remap(w["e"]), 3)
    wav = os.path.join(D, ep + "_tmp.wav"); sf.write(wav, y, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-b:a", "160k", mp3], check=True); os.remove(wav)
    json.dump({"words": W, "dur": len(y) / SR}, open(tj, "w"), ensure_ascii=False)
    print(ep, round(T["dur"], 1), "→", round(len(y) / SR, 1), "s ; avec ×1,1 :", round(len(y) / SR / 1.1, 1), "s")
