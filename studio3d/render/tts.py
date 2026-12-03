"""Voice-over with ElevenLabs + word timestamps (run on your machine / Claude Code).

Usage: ELEVENLABS_API_KEY=... python render/tts.py episodes/ep.json
Writes voice/<id>.mp3 and voice/<id>.words.json, then aligns the episode timing.
"""
import base64, json, os, subprocess, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOICE_ID = os.environ.get("HT_VOICE_ID", "wQjKP9DkO6pDLKdaqFn6")  # "Bass - Warm, Deep Storytelling"
MODEL = os.environ.get("HT_TTS_MODEL", "eleven_multilingual_v2")

ep_path = Path(sys.argv[1]); ep = json.loads(ep_path.read_text())
text = "\n".join(sc["voice"] for sc in ep["scenes"])
req = urllib.request.Request(
    f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps",
    data=json.dumps({"text": text, "model_id": MODEL,
                     "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.3}}).encode(),
    headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
res = json.load(urllib.request.urlopen(req))
(ROOT / "voice").mkdir(exist_ok=True)
mp3 = ROOT / "voice" / f"{ep['id']}.mp3"; mp3.write_bytes(base64.b64decode(res["audio_base64"]))

al = res["alignment"]; words, cur, st = [], "", None
for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
    if ch.isspace():
        if cur: words.append([cur, st, last]); cur = ""
        continue
    if not cur: st = s
    cur += ch; last = e
if cur: words.append([cur, st, last])
wpath = ROOT / "voice" / f"{ep['id']}.words.json"; wpath.write_text(json.dumps(words, ensure_ascii=False))
subprocess.run([sys.executable, str(ROOT / "render" / "sync_timing.py"), str(ep_path), str(wpath)], check=True)
print("->", mp3)
