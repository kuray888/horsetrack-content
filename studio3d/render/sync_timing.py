"""Align scene durations and caption word timings to the voice-over word timestamps.

Usage: python render/sync_timing.py episodes/ep.json voice/ep.words.json
Each scene's `voice` text is matched, in order, to the timestamped words.
Writes scene["dur"] and scene["wordTimes"] (caption word reveal times, relative to scene start).
"""
import json, sys
ep_path, words_path = sys.argv[1], sys.argv[2]
ep = json.load(open(ep_path)); words = json.load(open(words_path))
words = [w for w in words if not w[0].startswith("[")]
i = 0; bounds = []
for sc in ep["scenes"]:
    n = len(sc["voice"].split())
    seg = words[i:i + n]; i += n
    bounds.append((seg[0][1], seg[-1][2], [w[1] for w in seg]))
TAIL = 1.4
for k, (sc, (s, e, starts)) in enumerate(zip(ep["scenes"], bounds)):
    start = 0.0 if k == 0 else s - 0.12
    end = bounds[k + 1][0] - 0.12 if k + 1 < len(bounds) else e + TAIL
    sc["dur"] = round(end - start, 3)
    nc = len(sc["caption"].split())
    sc["wordTimes"] = [round(starts[min(len(starts) - 1, round(j * len(starts) / nc))] - start, 3) for j in range(nc)]
json.dump(ep, open(ep_path, "w"), ensure_ascii=False, indent=2)
print([(sc["id"], sc["dur"]) for sc in ep["scenes"]], "total", round(sum(sc["dur"] for sc in ep["scenes"]), 2))
