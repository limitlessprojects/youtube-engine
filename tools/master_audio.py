#!/usr/bin/env python3
"""master_audio.py — mastering that keeps the mix's dynamics: fixed gain + true-peak limiter (L-153).

Why (audit 2026-12-03): ffmpeg's loudnorm silently drops from linear to DYNAMIC mode when
  (a) pass 2 omits LRA (default 7 < measured LRA), or
  (b) the linear gain needed would push the true peak over TP.
(b) hit every shipped master: e.g. #0010's mix measured -19.88 LUFS / -3.86 dBTP, needing
+5.9 dB, so loudnorm went dynamic and landed -15.19 LUFS (the shipped -15.0…-15.6 band)
and pumped quiet passages. Fix: measure, apply ONE fixed gain to the target, catch peaks with a 4x-oversampled
limiter, re-measure, re-trim once. loudnorm is used only as a meter.

API:  master(raw_wav, out_path, sr, I=-14.0, TP=-1.5, LRA=11, codec_args=None) -> dict
CLI:  python3 tools/master_audio.py in.wav out.m4a [--sr 48000]   (self-test: --selftest)
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path


def _ff(args: list[str]) -> str:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {' '.join(args[:6])}…\n{r.stderr[-800:]}")
    return r.stderr


def _json_tail(text: str) -> dict:
    a, b = text.rfind("{"), text.rfind("}")
    if a < 0 or b < a:
        raise ValueError("no loudnorm JSON in ffmpeg output")
    return json.loads(text[a:b + 1])


def measure(path: str, I: float, TP: float, LRA: float) -> dict:
    return _json_tail(_ff(["-i", str(path), "-af",
                           f"loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json", "-f", "null", "-"]))


def master(raw_wav: str | Path, out_path: str | Path, sr: int, I: float = -14.0, TP: float = -1.5,
           LRA: float = 11, codec_args: list[str] | None = None) -> dict:
    """Fixed gain to the target + oversampled true-peak limiter; re-trim once.

    Never uses loudnorm's normalising stage (which goes DYNAMIC whenever the gain would break
    TP — every shipped master did, L-153). The limiter only touches peaks, so the programme
    keeps its dynamics: quiet intros stay quiet, silences stay silent.
    """
    codec_args = codec_args or ["-c:a", "aac", "-b:a", "192k"]
    ceiling = 10 ** ((TP - 0.5) / 20)  # 0.5 dB margin for AAC / inter-sample overs
    m = measure(raw_wav, I, TP, LRA)
    gain = I - float(m["input_i"])
    rep: dict = {}
    for attempt in range(3):
        chain = (f"volume={gain:.3f}dB,aresample=192000,"
                 f"alimiter=limit={ceiling:.5f}:attack=0.5:release=40:level=disabled:asc=1,"
                 f"aresample={sr}")
        _ff(["-y", "-i", str(raw_wav), "-af", chain, *codec_args, str(out_path)])
        o = measure(out_path, I, TP, LRA)
        rep = {"loudnorm_mode": "linear", "method": "fixed gain + true-peak limiter", "gain_db": round(gain, 2),
               "input_i": float(m["input_i"]), "output_i": float(o["input_i"]), "output_tp": float(o["input_tp"]),
               "output_lra": float(o["input_lra"]), "passes": attempt + 1}
        miss = I - rep["output_i"]
        if abs(miss) <= 0.3:
            break
        gain += miss  # the limiter shaved loudness off the peaks; add it back once more
    if abs(I - rep["output_i"]) > 0.6 or rep["output_tp"] > TP + 0.2:
        rep["loudnorm_mode"] = "out_of_spec"
        print(f"WARNING: master out of spec ({rep['output_i']} LUFS / {rep['output_tp']} dBTP) — mix is "
              "too peaky for clean gain; lower SFX/bed peaks", file=sys.stderr)
    return rep


def _selftest() -> int:
    d = Path(tempfile.mkdtemp())
    ok = True
    # peaky, dynamic mix like a real Short: loud/quiet alternation + spikes, LRA ~10
    _ff(["-y", "-f", "lavfi", "-i", "sine=f=220:d=20", "-af",
         "volume=-6dB,volume='if(lt(mod(t,8),4),1,0.3)':eval=frame,"
         "volume='if(lt(mod(t,1),0.02),3,1)':eval=frame", str(d / "a.wav")])
    rep = master(d / "a.wav", d / "a.m4a", 48000)
    print("selftest:", rep)
    ok &= rep["loudnorm_mode"] == "linear" and abs(rep["output_i"] + 14) <= 0.3 and rep["output_tp"] <= -1.3
    print("✅ master_audio selftest pass" if ok else "❌ master_audio selftest FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(_selftest())
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sr = int(sys.argv[sys.argv.index("--sr") + 1]) if "--sr" in sys.argv else 48000
    if len(a) < 2:
        raise SystemExit(__doc__)
    print(json.dumps(master(a[0], a[1], sr), indent=2))
