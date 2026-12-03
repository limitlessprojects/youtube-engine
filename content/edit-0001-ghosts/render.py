"""Render scene.html frame-by-frame -> JPEG pipe -> ffmpeg; mux the clip audio."""
import base64, json, subprocess, sys, os
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(f"{HERE}/features.json"))
HTML = open(f"{HERE}/scene.html").read().replace("window.__F__", json.dumps(F))

def work(args):
    lo, hi, outdir = args
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--disable-gpu"]); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.set_content(HTML); pg.wait_for_function("window.ready === true")
        pg.evaluate("document.fonts.load('900 100px Anton')"); pg.wait_for_timeout(300)
        for i in range(lo, hi):
            d = pg.evaluate(f"renderAt({i})")
            open(f"{outdir}/f{i:05d}.jpg", "wb").write(base64.b64decode(d.split(",", 1)[1]))
        b.close()

if __name__ == "__main__":
    frames = [int(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else None
    out = f"{HERE}/frames"; os.makedirs(out, exist_ok=True)
    if frames:  # probe stills
        for f in frames: work((f, f + 1, out))
        sys.exit()
    N, W = F["N"], int(os.environ.get("WORKERS", "2"))
    step = (N + W - 1) // W
    with ProcessPoolExecutor(W) as ex: list(ex.map(work, [(k * step, min(N, (k + 1) * step), out) for k in range(W)]))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", "30", "-i", f"{out}/f%05d.jpg", "-i", os.environ.get("AUDIO", f"{HERE}/clip_m.m4a"),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
                    "-c:a", "copy", "-shortest", "-movflags", "+faststart", f"{HERE}/ghosts_n_stuff.mp4"], check=True)
    print("done")
