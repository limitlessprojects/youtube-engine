import base64, json, subprocess, sys, os
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
TEND = float(os.environ.get("TEND", "21.0"))
HTML = open(f"{HERE}/scene.html").read().replace("window.__WORDS__", open(f"{HERE}/words.json").read()).replace("window.__TEND__", str(TEND))
def work(a):
    lo, hi, out = a
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e))); pg.set_content(HTML); pg.wait_for_function("window.ready===true")
        pg.wait_for_timeout(300)
        for i in range(lo, hi):
            d = pg.evaluate(f"renderAt({i})"); open(f"{out}/f{i:05d}.jpg", "wb").write(base64.b64decode(d.split(",", 1)[1]))
        if errs: print("ERR", errs[:2])
        b.close()
if __name__ == "__main__":
    out = f"{HERE}/frames"; os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 1:
        for t in sys.argv[1:]: i = int(float(t) * 30); work((i, i + 1, out))
        sys.exit()
    N = int(TEND * 30); W = 2; step = (N + W - 1) // W
    with ProcessPoolExecutor(W) as ex: list(ex.map(work, [(k * step, min(N, (k + 1) * step), out) for k in range(W)]))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", "30", "-i", f"{out}/f%05d.jpg", "-i", f"{HERE}/mix_m.m4a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "copy", "-shortest", "-movflags", "+faststart", f"{HERE}/knuckle.mp4"], check=True)
    print("done")
