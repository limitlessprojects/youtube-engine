"""Apollo 11 '60 seconds' Short. Source: NASA film 'The Eagle Has Landed' (NARA ARC 45017, CC0/public domain);
picture + radio kept in their original sync, segment by segment. Original score. Writes apollo.mp4."""
import json, subprocess, sys, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import lfilter, fftconvolve

FPS, W, H, SR = 30, 1080, 1920, 48000
OFF = 595.0  # hq.mpeg t=0 == film 595 s
# (film_start, film_end, speed, mute_film_audio)
SEGS = [(606.0, 613.3, 1, 0, 650.0), (619.0, 622.3, 1, 0, 666.0), (640.0, 648.3, 1, 0), (659.8, 664.3, 1, 0),
        (674.8, 679.3, 1, 0), (688.8, 698.6, 1, 0), (700.0, 704.0, 0.8, 1)]
CAPS = [  # film time start, end, speaker, text
    (606.0, 609.2, "ARMSTRONG", "Give us a reading on the 1202 program alarm."),
    (610.0, 613.1, "HOUSTON", "Roger, we got you. We're go on that alarm."),
    (619.0, 622.2, "HOUSTON", "Eagle, Houston. You're go for landing."),
    (640.0, 644.5, "ALDRIN", "1201. 1201."),
    (644.5, 648.2, "HOUSTON", "Roger, 1201 alarm. We're go, same type. We're go."),
    (660.0, 662.0, "HOUSTON", "60 seconds."),
    (662.0, 664.2, "ALDRIN", "Lights on."),
    (675.0, 679.2, "ALDRIN", "40 feet, down two and a half. Picking up some dust."),
    (689.0, 690.6, "ALDRIN", "Contact light."),
    (690.6, 692.0, "ARMSTRONG", "Okay. Engine stop."),
    (692.0, 694.8, "HOUSTON", "We copy you down, Eagle."),
    (695.0, 698.5, "ARMSTRONG", "Houston, Tranquility Base here. The Eagle has landed."),
]
# map film time -> output time
OUT = []; t = 0.0
PIC = []
for sg in SEGS:
    a, b, sp, mute = sg[:4]; PIC.append(sg[4] if len(sg) > 4 else a)
    d = (b - a) / sp; OUT.append((t, t + d, a, b, sp, mute)); t += d
T_END = t + 0.6
def film_at(to):
    for k, (o0, o1, a, b, sp, mute) in enumerate(OUT):
        if o0 <= to < o1: return PIC[k] + (to - o0) * sp
    return PIC[-1] + (OUT[-1][3] - OUT[-1][2])
def out_of(film):
    for o0, o1, a, b, sp, mute in OUT:
        if a <= film <= b: return o0 + (film - a) / sp
    return None
CONTACT = out_of(689.0); LANDED = out_of(695.6)

F = "/usr/share/fonts/opentype/inter/"
fBlack = lambda s: ImageFont.truetype(F + "InterDisplay-Black.otf", s)
fBold = lambda s: ImageFont.truetype(F + "InterDisplay-Bold.otf", s)
fMed = lambda s: ImageFont.truetype(F + "Inter-Medium.otf", s)
fMono = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)
cl = lambda x, a=0.0, b=1.0: max(a, min(b, x)); seg = lambda x, a, b: cl((x - a) / (b - a))

# ---------------- audio ----------------
def audio():
    film, _ = sf.read("film.wav"); N = int(T_END * SR); radio = np.zeros(N)
    for o0, o1, a, b, sp, mute in OUT:
        if mute: continue
        s = film[int((a - OFF) * SR):int((b - OFF) * SR)].copy(); f = int(0.02 * SR); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
        i = int(o0 * SR); radio[i:i + len(s)] += s[:N - i]
    radio = radio / (np.sqrt((radio[radio != 0] ** 2).mean()) + 1e-9) * 0.1
    rng = np.random.default_rng(11); t = np.arange(N) / SR; mus = np.zeros(N)
    def hz(n): return 440 * 2 ** (n / 12)
    # tension drone (D minor-ish), fades out at contact light
    drone = sum(np.sin(2 * np.pi * hz(k) * t + k) for k in (-31, -24, -19)) * 0.33
    drone *= np.clip(t / 2, 0, 1) * (1 - np.clip((t - CONTACT + 0.2) / 0.2, 0, 1))
    mus += lfilter([0.2], [1, -0.8], drone) * 0.5
    # accelerating clock pulse 0 -> contact
    tk, per = 0.2, 0.55
    while tk < CONTACT - 0.3:
        n = int(0.03 * SR); i = int(tk * SR); s = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR / 0.005)
        mus[i:i + n] += (s - lfilter([0.3], [1, -0.7], s)) * (0.25 + 0.5 * tk / CONTACT); tk += per; per = max(0.18, per * 0.985)
    # sub heartbeat in the last 10 s
    for tk in np.arange(CONTACT - 10, CONTACT - 0.3, 0.8):
        n = int(0.3 * SR); tt = np.arange(n) / SR; i = int(tk * SR); mus[i:i + n] += np.sin(2 * np.pi * (48 + 40 * np.exp(-tt / 0.02)) * tt) * np.exp(-tt / 0.1) * 0.8
    # bloom on 'the Eagle has landed'
    i0 = int(LANDED * SR); n = N - i0; tt = np.arange(n) / SR
    bloom = sum(np.sin(2 * np.pi * hz(k) * tt + k) / (1 + 0.15 * j) for j, k in enumerate((-19, -12, -5, -3, 0, 4, 7)))
    bloom *= np.minimum(1, tt / 0.8) * np.exp(-tt / 9); mus[i0:] += lfilter([0.3], [1, -0.7], bloom) * 0.22
    for k, (nn, dt) in enumerate([(9, 0.6), (7, 1.8), (5, 3.0), (4, 4.2)]):
        j = int((LANDED + dt) * SR); m = min(int(4 * SR), N - j); tt = np.arange(m) / SR
        mus[j:j + m] += sum(a * np.sin(2 * np.pi * hz(nn) * h * tt) * np.exp(-tt * h / 2.5) for h, a in ((1, 1), (2, .4), (3, .2))) * 0.12
    ir = rng.normal(0, 1, int(2.5 * SR)) * np.exp(-np.arange(int(2.5 * SR)) / SR / 0.7); ir /= np.sqrt((ir ** 2).sum())
    mus = mus * 0.8 + fftconvolve(mus, ir)[:N] * 0.5
    env = np.abs(lfilter([0.003], [1, -0.997], np.abs(radio))); duck = 1 - 0.55 * (env > 0.004)
    mix = radio + mus * 0.35 * duck
    fo = int(1.2 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
    mix /= np.abs(mix).max() * 1.1; sf.write("mix.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
    sys.path.insert(0, "/home/claude/youtube-engine/tools"); from master_audio import master
    print(master("mix.wav", "mix_m.m4a", SR, I=-14.0, TP=-1.5)["loudnorm_mode"])

# ---------------- picture ----------------
def src_frame(film_t):
    k = int(round((film_t - OFF) * 30)) + 1
    return Image.open(f"src/{min(max(k, 1), 3312):05d}.jpg").convert("RGB")

def dsky(d, x, y, label, value, on=True, blink=False, t=0):
    d.rounded_rectangle([x, y, x + 400, y + 170], 18, fill=(18, 20, 22, 235), outline=(70, 75, 80, 255), width=4)
    d.text((x + 24, y + 18), label, font=fBold(30), fill=(150, 160, 150, 255))
    col = (110, 255, 120, 255) if (on and not (blink and int(t * 4) % 2)) else (30, 70, 35, 255)
    d.text((x + 24, y + 58), value, font=fMono(88), fill=col)

def overlay(t):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    def centred(y, s, font, rgb, a, shadow=True):
        if a <= 0: return
        w = d.textlength(s, font=font)
        if shadow: d.text(((W - w) / 2, y + 4), s, font=font, fill=(0, 0, 0, int(200 * a)))
        d.text(((W - w) / 2, y), s, font=font, fill=rgb + (int(255 * a),))
    o = [x[0] for x in OUT]
    # top story text
    beats = [(o[0], o[1], ["MINUTES FROM THE MOON,", "THE COMPUTER IS OVERLOADING"]), (o[1], o[2], ["MISSION CONTROL:", "KEEP GOING"]),
             (o[2], o[2] + 4.0, ["THEN ANOTHER ALARM"]), (o[2] + 4.0, o[3], ["AND THE AUTOPILOT IS AIMING", "AT A FIELD OF BOULDERS"]),
             (o[3], o[4], ["60 SECONDS", "TO LAND OR ABORT"]), (o[4], CONTACT, ["ARMSTRONG FLIES IT", "BY HAND"])]
    for a, b, lines in beats:
        al = (1.0 if a <= 0 else seg(t, a, a + 0.2)) * (1 - seg(t, b - 0.15, b))
        for k, ln in enumerate(lines):
            big = ln == "60 SECONDS"
            y = (70 if big else (240 if (k == 1 and lines[0] == "60 SECONDS") else 120 + k * 78))
            centred(y, ln, fBlack(150 if big else 58), (255, 205, 90) if (k == 1 or big) else (255, 255, 255), al)
    # DSKY readouts
    if o[0] <= t < o[1]: dsky(d, 340, 300, "PROG ALARM", "1202", blink=True, t=t)
    if o[2] <= t < o[2] + 4.0: dsky(d, 340, 300, "PROG ALARM", "1201", blink=True, t=t)
    if o[4] <= t < CONTACT:
        alt = 40 - 38 * seg(t, o[4], CONTACT); dsky(d, 340, 300, "ALTITUDE  FT", f"{alt:4.0f}")
    # ending
    centred(150, "JULY 20, 1969", fBlack(66), (255, 255, 255), seg(t, CONTACT + 0.6, CONTACT + 1.0))
    centred(240, "4:17 PM HOUSTON TIME", fBold(40), (200, 210, 220), seg(t, CONTACT + 0.9, CONTACT + 1.3))
    a = seg(t, OUT[-1][0] + 0.2, OUT[-1][0] + 0.7)
    centred(1380, "THEY LANDED", fBlack(70), (255, 255, 255), a)
    centred(1460, "WITH SECONDS TO SPARE.", fBlack(70), (255, 205, 90), a)
    centred(1700, "Footage & radio: NASA  ·  Original score", fMed(30), (170, 170, 170), a)
    # radio captions
    for f0, f1, spk, txt in CAPS:
        s, e = out_of(f0), out_of(f1)
        if s is None or not (s - 0.05 <= t <= e + 0.25): continue
        al = seg(t, s - 0.05, s + 0.08) * (1 - seg(t, e + 0.05, e + 0.25))
        centred(1355, spk, fBold(34), (120, 255, 140), al)
        words, cur, rows, f = txt.split(), "", [], fMed(54)
        for wd in words:
            if d.textlength((cur + " " + wd).strip(), font=f) > 950: rows.append(cur); cur = wd
            else: cur = (cur + " " + wd).strip()
        rows.append(cur)
        for k, r in enumerate(rows): centred(1408 + k * 68, r, f, (255, 255, 255), al)
    return ov

VIG = None
def compose(i):
    global VIG
    t = i / FPS; ft = film_at(t); fr = src_frame(ft)
    bg = fr.resize((int(1920 * 720 / 480), 1920)); x0 = (bg.width - W) // 2; bg = bg.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(28))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.62)
    zoom = 1.0 + 0.08 * ((t % 9) / 9) if t < (CONTACT or 99) else 1.04 + 0.04 * seg(t, CONTACT, T_END)
    fw, fh = int(W * 1.0 * zoom), int(W * 1.0 * zoom * 480 / 720)
    fg = fr.resize((fw, fh), Image.LANCZOS).crop(((fw - W) // 2, 0, (fw - W) // 2 + W, fh))
    bg.paste(fg, (0, 560 - (fh - 720) // 2))
    a = np.asarray(bg).astype(np.float32)
    if VIG is None:
        y, x = np.mgrid[0:H, 0:W]; VIG = (1 - 0.5 * np.clip(np.sqrt(((x - W / 2) / W) ** 2 + ((y - H / 2) / (H * 0.8)) ** 2) - 0.35, 0, 1))[..., None]
    a *= VIG; a += np.random.default_rng(i).normal(0, 6, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if CONTACT <= t < CONTACT + 0.3: im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), 0.8 * (1 - (t - CONTACT) / 0.3))
    for o0 in [x[0] for x in OUT[1:]]:
        if 0 <= t - o0 < 2 / FPS: im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), 0.12)
    return Image.alpha_composite(im.convert("RGBA"), overlay(t)).convert("RGB")

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "audio": audio(); sys.exit()
    if sys.argv[1:]:
        for s in sys.argv[1:]: compose(int(float(s) * FPS)).save(f"probe_{s}.jpg", quality=88)
        print("T_END", round(T_END, 2), "CONTACT", round(CONTACT, 2), "LANDED", round(LANDED, 2)); sys.exit()
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", "mix_m.m4a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-profile:v", "high",
                            "-c:a", "copy", "-shortest", "-movflags", "+faststart", "apollo.mp4"], stdin=subprocess.PIPE)
    for i in range(int(T_END * FPS)): enc.stdin.write(compose(i).tobytes())
    enc.stdin.close(); enc.wait(); print("done", round(T_END, 2))
