"""Original score for 'Earthrise' (Claude, 2026). D major, 72 BPM. Pure numpy synthesis.
Also places the Apollo 8 onboard crew lines (NASA, public domain) and mixes + ducks.
Writes mix.wav (48 kHz stereo) and cues.json (line timings for captions)."""
import numpy as np, soundfile as sf, json
SR = 48000
DUR = 41.0
N = int(DUR * SR)
rng = np.random.default_rng(1968)
mus = np.zeros((N, 2))

def hz(note):  # 'D3' -> Hz
    names = {'C': -9, 'C#': -8, 'D': -7, 'D#': -6, 'E': -5, 'F': -4, 'F#': -3, 'G': -2, 'G#': -1, 'A': 0, 'A#': 1, 'B': 2}
    n, o = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((names[n] + (o - 4) * 12) / 12)

def env(n, a, r, sustain=1.0):
    e = np.ones(n) * sustain
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, sustain, na) if na else e[:na]
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e

def lp(x, fc):  # one-pole lowpass, fc may be array
    a = np.exp(-2 * np.pi * np.asarray(fc) / SR) * np.ones(len(x))
    y = np.zeros_like(x); v = 0.0
    for i in range(len(x)):
        v = (1 - a[i]) * x[i] + a[i] * v; y[i] = v
    return y

def place(sig, t, pan=0.0, gain=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if j <= i: return
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    mus[i:j, 0] += sig[:j - i] * gain * l; mus[i:j, 1] += sig[:j - i] * gain * r

def saw(f, n, phase=0.0):
    t = np.arange(n) / SR
    return 2 * ((f * t + phase) % 1.0) - 1

def pad(notes, t, dur, gain=0.06, cutoff=1400, a=1.2, r=1.8):
    n = int(dur * SR); s = np.zeros(n)
    for note in notes:
        f = hz(note)
        for det in (-0.006, 0.0, 0.0065):
            s += saw(f * (1 + det), n, rng.random())
    s = np.convolve(s, np.ones(6) / 6, 'same')
    s = lp_fast(s, cutoff) * env(n, a, r)
    place(s, t, pan=-0.25, gain=gain / len(notes)); place(s[::-1][::-1] * 0.9, t + 0.011, pan=0.3, gain=gain / len(notes))

def lp_fast(x, fc):  # vectorised 2x one-pole via scipy
    from scipy.signal import lfilter
    a = np.exp(-2 * np.pi * fc / SR)
    return lfilter([1 - a], [1, -a], lfilter([1 - a], [1, -a], x))

def pluck(note, t, gain=0.08, dec=0.7, pan=0.0):
    n = int(2.0 * SR); tt = np.arange(n) / SR; f = hz(note)
    s = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.12 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt / dec)
    s *= env(n, 0.004, 0.05)
    place(s, t, pan, gain)

def piano(note, t, gain=0.16, dec=3.2, pan=0.0):
    n = int(6 * SR); tt = np.arange(n) / SR; f = hz(note); s = np.zeros(n)
    for k, amp in enumerate([1, 0.5, 0.32, 0.18, 0.1, 0.06], start=1):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        s += amp * np.sin(2 * np.pi * fk * tt) * np.exp(-tt * (k * 0.6) / dec)
    s += rng.normal(0, 1, n) * np.exp(-tt / 0.008) * 0.15
    s *= env(n, 0.002, 0.3)
    place(s, t, pan, gain)

def tick(t, gain=0.03, pan=0.0):
    n = int(0.03 * SR); s = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR / 0.006)
    s = s - lp_fast(s, 4000)
    place(s, t, pan, gain)

def thump(t, gain=0.5):
    n = int(0.6 * SR); tt = np.arange(n) / SR
    f = 55 + 60 * np.exp(-tt / 0.03)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.16)
    place(s, t, 0.0, gain)

def riser(t, dur, gain=0.12):
    n = int(dur * SR); x = rng.normal(0, 1, n); k = np.linspace(0, 1, n)
    from scipy.signal import lfilter
    out = np.zeros(n); blk = 2048
    for i in range(0, n, blk):
        fc = 300 + 7000 * k[i] ** 2
        a = np.exp(-2 * np.pi * fc / SR)
        seg = x[i:i + blk]; lo = lfilter([1 - a], [1, -a], seg)
        out[i:i + blk] = lo
    out *= k ** 2.2
    place(out, t, -0.2, gain); place(out[::-1][::-1], t + 0.017, 0.2, gain)

def shutter(t, gain=0.5):
    for dt, g in ((0.0, 1.0), (0.055, 0.6)):
        n = int(0.05 * SR); tt = np.arange(n) / SR
        s = rng.normal(0, 1, n) * np.exp(-tt / 0.004) + 0.6 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.01)
        place(s, t + dt, 0.0, gain * g)

B = 60 / 72  # beat
# ---- section 1: wonder (0 - 16.6) ----
chords = [(0.0, ['D3', 'A3', 'C#4', 'E4', 'F#4']), (3.33, ['B2', 'F#3', 'A3', 'C#4', 'D4']), (6.67, ['G2', 'D3', 'F#3', 'B3', 'C#4']),
          (10.0, ['A2', 'E3', 'G3', 'B3', 'D4']), (13.33, ['F#2', 'D3', 'A3', 'C#4', 'E4'])]
for t0, ch in chords: pad(ch, t0, 3.33 + 1.6, gain=0.22, cutoff=900 + 300 * (t0 / 13.33))
for t0, ch in chords: pluck(ch[0][:-1] + '2', t0, 0.18, 2.2)  # bass roots
arp = ['D5', 'A4', 'F#5', 'A4', 'E5', 'A4', 'C#5', 'A4']
for k in range(int((16.6 - 6.0) / (B / 2))):
    t0 = 6.0 + k * B / 2
    if t0 > 16.4: break
    pluck(arp[k % 8], t0, 0.05 + 0.04 * (t0 - 6) / 10, 0.45, pan=0.4 if k % 2 else -0.4)
for k in range(int((16.5 - 8.2) / (B / 4))):  # clock ticks during the film scramble
    t0 = 8.2 + k * B / 4
    tick(t0, 0.02 + 0.05 * (t0 - 8.2) / 8.3, pan=0.3 if k % 2 else -0.3)
# ---- section 2: 'missed it' — near silence + heartbeat ----
n = int(4.0 * SR); tt = np.arange(n) / SR
place(np.sin(2 * np.pi * hz('D2') * tt) * env(n, 0.8, 1.2) * 0.6, 16.6, 0, 0.09)
for t0 in (17.3, 17.65, 18.9, 19.25): thump(t0, 0.45)
# ---- section 3: build to the photo (20.2 - 25.8) ----
riser(20.2, 5.4, 0.16)
for t0 in np.arange(20.4, 25.4, B / 2): thump(t0, 0.18 + 0.2 * (t0 - 20.4) / 5)
pad(['B2', 'F#3', 'A3', 'D4'], 20.3, 2.8, gain=0.16, cutoff=900, a=1.5, r=0.6)
pad(['A2', 'E3', 'G3', 'C#4'], 22.9, 2.9, gain=0.2, cutoff=1500, a=1.0, r=0.3)
shutter(25.8, 0.55)
shutter(10.6, 0.3)
# ---- section 4: bloom (25.85 - end) ----
pad(['D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'E5'], 25.85, 15.0, gain=0.32, cutoff=2200, a=0.05, r=8.0)
n = int(14 * SR); tt = np.arange(n) / SR
place(np.sin(2 * np.pi * hz('D1') * tt) * np.exp(-tt / 5) * env(n, 0.01, 2), 25.85, 0, 0.35)
for k, (nt, t0) in enumerate([('F#5', 27.0), ('E5', 28.7), ('D5', 30.3), ('A4', 31.9), ('B4', 33.5), ('C#5', 35.0), ('D5', 36.6)]):
    piano(nt, t0, 0.2, pan=(-0.2 if k % 2 else 0.2))
for nt, t0 in [('D4', 36.6), ('A4', 36.6), ('F#4', 36.62)]: piano(nt, t0, 0.1)

# ---- reverb (synthetic IR) ----
from scipy.signal import fftconvolve
ir_n = int(3.2 * SR); ir_t = np.arange(ir_n) / SR
ir = rng.normal(0, 1, (ir_n, 2)) * np.exp(-ir_t / 0.9)[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(mus[:, c], ir[:, c])[:N] for c in range(2)], 1)
mus = mus * 0.8 + wet * 0.55

# ---- crew lines (NASA onboard audio, public domain) ----
crew, _ = sf.read('crew.wav')
LINES = [  # key, src_start, src_end, place_at, speaker, caption
    ("A1", 65.45, 70.65, 0.4, "ANDERS", "Oh my God, look at that picture over there!|There's the Earth coming up. Wow, is that pretty!"),
    ("A2", 72.45, 74.2, 6.0, "BORMAN", "Hey, don't take that, it's not scheduled."),
    ("A3", 78.6, 83.05, 8.2, "ANDERS", "You got a color film, Jim?|Hand me a roll of color, quick."),
    ("A4", 89.75, 92.95, 13.0, "ANDERS", "Jim, it's out here.|Just grab me a color."),
    ("A6", 127.6, 129.05, 20.4, "LOVELL", "Hey, I got it right here!"),
    ("A7", 145.1, 147.5, 23.0, "LOVELL", "Well, I got it right— aw, that's a beautiful shot."),
    ("A8", 150.95, 152.45, 27.6, "ANDERS", "250 at f/11."),
]
voice = np.zeros(N); duck = np.zeros(N)
for k, a, b, at, spk, cap in LINES:
    s = crew[int(a * SR):int(b * SR)].copy()
    s /= np.sqrt((s ** 2).mean()) + 1e-9; s *= 0.09
    fade = int(0.04 * SR); s[:fade] *= np.linspace(0, 1, fade); s[-fade:] *= np.linspace(1, 0, fade)
    i = int(at * SR); voice[i:i + len(s)] += s; duck[max(0, i - int(0.2 * SR)):i + len(s) + int(0.3 * SR)] = 1
from scipy.signal import lfilter
a = np.exp(-1 / (0.12 * SR)); duck = lfilter([1 - a], [1, -a], duck)
g = 10 ** (-9 * duck / 20)
mix = mus * g[:, None] + voice[:, None] * np.array([1.0, 1.0])
# tape hiss bed for the 1968 texture (very low)
mix += rng.normal(0, 1, (N, 2)) * 0.0025
fo = int(1.5 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix /= np.abs(mix).max() * 1.12
sf.write('mix.wav', mix.astype(np.float32), SR)
json.dump([{"key": k, "start": at, "end": at + (b - a), "speaker": spk, "text": cap} for k, a, b, at, spk, cap in LINES], open('cues.json', 'w'), indent=1)
print("ok", DUR)
