"""Render an episode JSON into a vertical 1080x1920 MP4.

Usage:
  python render/render.py episodes/ep01.json                 # full render -> out/<id>.mp4
  python render/render.py episodes/ep01.json --stills        # a few test frames -> out/stills/
  python render/render.py episodes/ep01.json --audio vo.mp3  # mux a voice-over (and optional --music bed.mp3)
"""
import argparse, base64, functools, http.server, json, os, subprocess, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FPS = 30


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    handler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


def open_page(p, port):
    browser = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    page = browser.new_page(viewport={"width": 1080, "height": 1920})
    page.on("console", lambda m: print("[page]", m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: print("[pageerror]", e))
    page.goto(f"http://127.0.0.1:{port}/render/scene.html")
    page.wait_for_function("window.READY === true", timeout=60000)
    return browser, page


def frame(page, sc, t, opts):
    url = page.evaluate("([sc,t,o]) => window.renderFrame(sc,t,o)", [sc, t, opts])
    return base64.b64decode(url.split(",", 1)[1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode"); ap.add_argument("--stills", action="store_true")
    ap.add_argument("--audio"); ap.add_argument("--music"); ap.add_argument("--only", help="comma list of scene ids")
    a = ap.parse_args()
    ep = json.loads(Path(a.episode).read_text())
    scenes = ep["scenes"]; total = sum(s["dur"] for s in scenes)
    out = ROOT / "out" / ep["id"]; out.mkdir(parents=True, exist_ok=True)
    port = serve()
    with sync_playwright() as p:
        browser, page = open_page(p, port)
        start = 0.0
        for i, sc in enumerate(scenes):
            opts = {"label": ep["label"], "total": total, "last": i == len(scenes) - 1, "first": i == 0}
            if a.stills:
                for frac in (0.15, 0.5, 0.7):
                    t = sc["dur"] * frac; opts["gt"] = start + t
                    (out / f"still_{i}_{sc['id']}_{int(frac*100)}.jpg").write_bytes(frame(page, sc, t, opts))
            elif not a.only or sc["id"] in a.only.split(","):
                n = round(sc["dur"] * FPS)
                tmp, final = out / f"scene_{i:02d}.tmp.mp4", out / f"scene_{i:02d}.mp4"
                ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                                       "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                                       "-pix_fmt", "yuv420p", "-r", str(FPS), str(tmp)], stdin=subprocess.PIPE)
                for f in range(n):
                    t = f / FPS; opts["gt"] = start + t
                    ff.stdin.write(frame(page, sc, t, opts))
                ff.stdin.close()
                if ff.wait() == 0: tmp.rename(final)
                print(f"scene {i} {sc['id']} done ({n} frames)", flush=True)
            start += sc["dur"]
        browser.close()
    if a.stills:
        return
    lst = out / "list.txt"
    lst.write_text("".join(f"file 'scene_{i:02d}.mp4'\n" for i in range(len(scenes))))
    silent = out / "video_silent.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(silent)], check=True)
    final = ROOT / "out" / f"{ep['id']}.mp4"
    if a.audio:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", a.audio]
        if a.music:
            cmd += ["-stream_loop", "-1", "-i", a.music, "-filter_complex",
                    "[2:a]volume=0.12[m];[1:a][m]amix=inputs=2:duration=first:dropout_transition=0[a]", "-map", "0:v", "-map", "[a]"]
        else:
            cmd += ["-map", "0:v", "-map", "1:a"]
        cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)]
        subprocess.run(cmd, check=True)
    else:
        silent.replace(final)
    print("->", final)


if __name__ == "__main__":
    main()
