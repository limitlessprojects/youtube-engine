"""Earthrise Short compositor: NASA SVS 4K shots (public domain) -> 1080x1920 cut with captions + grade.
Usage: python3 comp.py            full render -> earthrise.mp4
       python3 comp.py t1 t2 ...  stills to probe_<t>.jpg"""
import json, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, W, H, DUR = 30, 1080, 1920, 41.0
SW, SH = 3840, 2160
F = "/usr/share/fonts/opentype/inter/"
fBlack = lambda s: ImageFont.truetype(F + "InterDisplay-Black.otf", s)
fBold = lambda s: ImageFont.truetype(F + "InterDisplay-Bold.otf", s)
fMed = lambda s: ImageFont.truetype(F + "Inter-Medium.otf", s)
fMono = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", s)
CUES = json.load(open("cues.json"))

cl = lambda x, a=0.0, b=1.0: max(a, min(b, x))
seg = lambda x, a, b: cl((x - a) / (b - a))
ease = lambda k: k * k * (3 - 2 * k)
eio = lambda k: 4 * k ** 3 if k < 0.5 else 1 - (-2 * k + 2) ** 3 / 2

# out_start, out_end, source, src_start, speed, (cx0,cy0,zoom0), (cx1,cy1,zoom1), look
SHOTS = [
    (0.0, 6.0, "earthrise_2160p30.mp4", 58.0, 6.0, (1700, 1080, 1.0), (1640, 1080, 1.16), "norm"),
    (6.0, 8.2, "csm_2160p30.mp4", 95.0, 2.0, (1800, 1080, 1.12), (1820, 1080, 1.0), "norm"),
    (8.2, 10.6, "earthrise_2160p30.mp4", 100.0, 2.0, (1590, 1110, 1.35), (1590, 1080, 1.5), "norm"),
    (10.6, 11.2, "as08_13_2329_fit.png", 0, 0, (1840, 1240, 1.7), (1840, 1240, 1.8), "photo"),
    (11.2, 16.6, "right_2160p30.mp4", 92.0, 2.0, (1760, 1000, 1.0), (1850, 820, 1.4), "norm"),
    (16.6, 20.2, "right_2160p30.mp4", 150.0, 1.0, (1700, 1080, 1.0), (1700, 1080, 1.06), "dim"),
    (20.2, 23.0, "csm_2160p30.mp4", 138.0, 2.0, (2000, 1080, 1.0), (2000, 1080, 1.1), "norm"),
    (23.0, 25.8, "earthrise_2160p30.mp4", 140.0, 2.0, (1990, 900, 1.2), (1990, 640, 2.0), "finder"),
    (25.8, 41.0, "as08_14_2383_fit.png", 0, 0, (1960, 760, 2.2), (1960, 1080, 1.0), "photo"),
]

class Src:
    """Streams one shot's source frames (strip-cropped 4K) through ffmpeg."""
    def __init__(self, shot):
        self.s = shot; o0, o1, src, ss, sp = shot[:5]
        self.n = int(round((o1 - o0) * FPS)) + 2
        cx = (shot[5][0] + shot[6][0]) / 2
        self.x0 = int(cl(cx - 800, 0, SW - 1600)); self.sw = 1600
        if src.endswith(".png"):
            im = Image.open(src).convert("RGBA"); bg = Image.new("RGB", im.size, (0, 0, 0)); bg.paste(im, mask=im.split()[3])
            self.still = bg; self.x0 = 0; self.sw = SW; self.p = None
        else:
            self.still = None
            vf = f"setpts=PTS/{sp},fps={FPS},crop={self.sw}:{SH}:{self.x0}:0"
            self.p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(ss), "-i", src, "-t", str((o1 - o0) * sp + 1),
                                       "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.last = None
    def frame(self):
        if self.still is not None: return self.still
        b = self.p.stdout.read(self.sw * SH * 3)
        if len(b) == self.sw * SH * 3: self.last = Image.frombytes("RGB", (self.sw, SH), b)
        return self.last
    def close(self):
        if self.p: self.p.stdout.close(); self.p.kill()

def view(img, x0, cx, cy, z):
    w, h = 1215 / z, 2160 / z
    cx = cl(cx, w / 2, SW - w / 2) - x0; cy = cl(cy, h / 2, SH - h / 2)
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    return img.resize((W, H), Image.LANCZOS, box=box, reducing_gap=2.0)

VIG = None
_yy = np.arange(H)[:, None, None].astype(np.float32)
CAPBAND = (1 - 0.45 * np.exp(-((_yy - 1520) / 170) ** 2)).astype(np.float32)
def vignette():
    global VIG
    if VIG is None:
        y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.58)) ** 2)
        VIG = np.clip(1 - 0.55 * np.clip(d - 0.55, 0, 1) ** 1.4, 0, 1)[..., None].astype(np.float32)
    return VIG

def grade(im, t, look):
    a = np.asarray(im).astype(np.float32)
    if look == "dim": a = a * 0.42 + a.mean(2, keepdims=True) * 0.18
    a *= vignette()
    if CAPBAND is not None: a *= CAPBAND
    r = np.random.default_rng(int(t * FPS)); a += r.normal(0, 7.5, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def text_c(d, y, s, font, fill, shadow=True, spacing=0, alpha=1.0):
    if spacing: s = (" " * spacing).join(s) if False else s
    w = d.textlength(s, font=font); x = (W - w) / 2
    return x, w

def overlay(t):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    def put(xy, s, font, rgb, a, shadow=True):
        if a <= 0: return
        if shadow: ds.text((xy[0], xy[1] + 4), s, font=font, fill=(0, 0, 0, int(200 * a)))
        d.text(xy, s, font=font, fill=rgb + (int(255 * a),))
    def centred(y, s, font, rgb, a, shadow=True):
        w = d.textlength(s, font=font); put(((W - w) / 2, y), s, font, rgb, a, shadow)
    # mission HUD (first shot)
    a = seg(t, 0.3, 0.9) * (1 - seg(t, 5.3, 5.9))
    put((70, 120), "APOLLO 8  ·  LUNAR ORBIT 4", fMono(34), (200, 220, 235), a * 0.95)
    put((70, 168), "24 DEC 1968  16:39 UT", fMono(34), (255, 196, 110), a * 0.95)
    # captions
    for c in CUES:
        if not (c["start"] - 0.1 <= t <= c["end"] + 0.35): continue
        a = seg(t, c["start"] - 0.1, c["start"] + 0.05) * (1 - seg(t, c["end"] + 0.15, c["end"] + 0.35))
        lines = c["text"].split("|"); y0 = 1430
        if len(lines) > 1 and t < c["start"] + (c["end"] - c["start"]) * 0.48: lines = lines[:1]
        elif len(lines) > 1: lines = lines[1:]
        centred(y0, c["speaker"], fBold(34), (150, 214, 255), a)
        f = fMed(56); y = y0 + 58
        for ln in lines:
            words, cur, rows = ln.split(), "", []
            for wd in words:
                if d.textlength((cur + " " + wd).strip(), font=f) > 940: rows.append(cur); cur = wd
                else: cur = (cur + " " + wd).strip()
            rows.append(cur)
            for r in rows: centred(y, r, f, (255, 255, 255), a); y += 70
    # 'missed it' beat
    centred(330, "FOR A MOMENT,", fBlack(76), (255, 255, 255), seg(t, 16.9, 17.3) * (1 - seg(t, 19.8, 20.2)))
    centred(430, "THEY THOUGHT", fBlack(76), (255, 255, 255), seg(t, 17.7, 18.1) * (1 - seg(t, 19.8, 20.2)))
    centred(530, "THEY'D MISSED IT.", fBlack(76), (255, 196, 110), seg(t, 18.3, 18.7) * (1 - seg(t, 19.8, 20.2)))
    # camera settings stamp on the photo
    a = seg(t, 27.6, 27.9) * (1 - seg(t, 29.6, 30.0))
    put((70, 140), "1/250 s  ·  f/11  ·  EKTACHROME", fMono(34), (255, 196, 110), a)
    # ending
    centred(300, "THEY FLEW TO THE MOON.", fBlack(70), (255, 255, 255), seg(t, 30.6, 31.1))
    centred(400, "THEY FOUND THE EARTH.", fBlack(70), (140, 205, 255), seg(t, 33.0, 33.5))
    a = seg(t, 36.4, 37.0)
    centred(1640, "APOLLO 8  ·  CHRISTMAS EVE 1968", fBold(36), (230, 230, 230), a)
    centred(1695, "Footage & crew audio: NASA  ·  Original score", fMed(28), (170, 170, 170), a)
    # viewfinder during the last window shot
    if 23.0 <= t < 25.8:
        a = seg(t, 23.0, 23.3); col = (255, 255, 255, int(200 * a)); L, m = 90, 120
        for (x, y, dx, dy) in [(m, 260, 1, 1), (W - m, 260, -1, 1), (m, 1300, 1, -1), (W - m, 1300, -1, -1)]:
            d.line([(x, y), (x + dx * L, y)], fill=col, width=5); d.line([(x, y), (x, y + dy * L)], fill=col, width=5)
        d.ellipse([W / 2 - 60, 780 - 60, W / 2 + 60, 780 + 60], outline=col, width=3)
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), ov)

def shot_at(t):
    for k, s in enumerate(SHOTS):
        if s[0] <= t < s[1]: return k
    return len(SHOTS) - 1

def render(times, out=None):
    enc = None
    if out:
        enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-i", "mix_m.m4a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-profile:v", "high",
                                "-c:a", "copy", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    cur_k, src = -1, None
    for t in times:
        k = shot_at(t); s = SHOTS[k]
        if k != cur_k:
            if src: src.close()
            if not out:  # probe: seek into the shot
                s2 = list(s); off = (t - s[0]) * (s[4] or 0); s2[3] = s[3] + off; s2[0] = t; src = Src(tuple(s2))
            else: src = Src(s)
            cur_k = k if out else -1
        u = eio(seg(t, s[0], s[1]))
        (cx0, cy0, z0), (cx1, cy1, z1) = s[5], s[6]
        cx, cy = cx0 + (cx1 - cx0) * u, cy0 + (cy1 - cy0) * u
        z = z0 * (z1 / z0) ** (ease(seg(t, s[0], min(s[1], s[0] + 13))) if s[7] == "photo" and k == len(SHOTS) - 1 else u)
        im = grade(view(src.frame(), src.x0, cx, cy, z), t, s[7])
        # flash on the shutters
        fl = max(cl(1 - (t - 25.8) / 0.25) if t >= 25.8 else 0, cl(1 - (t - 10.6) / 0.15) if 10.6 <= t < 11.2 else 0)
        if fl > 0: im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), fl * 0.9)
        # cut flashes: 2 frames of lift on every hard cut
        for s_ in SHOTS[1:]:
            if 0 <= t - s_[0] < 2 / FPS and s_[0] not in (10.6, 25.8, 16.6): im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), 0.12)
        im = Image.alpha_composite(im.convert("RGBA"), overlay(t)).convert("RGB")
        if out: enc.stdin.write(im.tobytes())
        else: im.save(f"probe_{t:.1f}.jpg", quality=90)
    if src: src.close()
    if enc: enc.stdin.close(); enc.wait()

if __name__ == "__main__":
    if len(sys.argv) > 1: render([float(x) for x in sys.argv[1:]])
    else: render([i / FPS for i in range(int(DUR * FPS))], "earthrise.mp4"); print("done")
