#!/usr/bin/env python3
"""vo_pipeline.py — keyless VO: edge-tts synth -> ffprobe measure -> ASR verify -> synced timeline.

Usage:
  python tools/vo_pipeline.py <slug>                # full run (writes vo/, vo/asr_report.json)
  python tools/vo_pipeline.py <slug> --verify-only  # re-ASR existing mp3s

Reads the script lines from a small embedded LINES table (or content/<slug>/vo_lines.json
if present), synthesizes each with edge-tts (en-US-AndrewNeural, +45% rate — validated
day 007 at 179 WPM on the hook), measures real durations (L-003: measure, never
estimate), ASR-verifies each line via `z-ai asr` (L-006), computes the synced timeline
(0.45s gaps, same as short-0001) and writes vo/asr_report.json + prints the timeline.

Fish Audio path (tools/fish_tts.py) stays the preferred voice when a key exists
(env FISH_AUDIO_KEY or CI secret) — this tool is the keyless default for daily cadence.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
VOICE = "en-US-AndrewNeural"
# Rate override (day-009): text-dependent speed made +45% run 238 WPM on
# short-0003 vs the shipped #0002 at 207 (same measure) — scripts set
# VO_RATE to match the 200-210 band; default stays the day-007 value.
RATE = os.environ.get("VO_RATE", "+45%")
GAP_S = float(os.environ.get("VO_GAP_S", "0.45"))  # day-010: 0.25 for the brisk cut-density class (L-075)
PASS_WER, WARN_WER = 0.15, 0.30

# TTS text normalization: em-dashes read inconsistently in neural TTS; commas breathe.
def tts_text(s: str) -> str:
    return s.replace(" — ", ", ").replace(" —", ",").replace("—", ", ")


# canonical form: lowercase, strip punctuation, digits -> words (ASR writes digits)
_NUMS = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five",
         "6": "six", "7": "seven", "8": "eight", "9": "nine", "10": "ten",
         "10000": "ten thousand", "10,000": "ten thousand"}
_PUNCT = str.maketrans("", "", ".,!?;:'\"—-()[]")


def canon(s: str) -> list[str]:
    toks = [w.translate(_PUNCT) for w in s.lower().split()]
    out = []
    for w in toks:
        if w in _NUMS:
            out += _NUMS[w].split()
        elif w:
            out.append(w)
    return out


def wer(ref: str, hyp: str) -> float:
    r, h = canon(ref), canon(hyp)
    if not r:
        return 0.0
    # Levenshtein on words
    prev = list(range(len(h) + 1))
    for i, rw in enumerate(r, 1):
        cur = [i]
        for j, hw in enumerate(h, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (rw != hw)))
        prev = cur
    return prev[-1] / len(r)


def synth_line(text: str, out: Path, rate: str | None = None) -> None:
    import edge_tts

    async def run() -> None:
        # day-024: per-line rate override (vo_lines.json "rate" field) — the boss
        # craft note "fast for the montage, slow for the horror" needs line-level
        # pacing; default stays the global VO_RATE so old tables build byte-identical.
        await edge_tts.Communicate(text, VOICE, rate=rate or RATE).save(str(out))

    asyncio.run(run())


def dur_of(f: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(f)], capture_output=True, text=True)
    return round(float(r.stdout.strip()), 3)


def asr_local(wav: Path) -> str:
    """Offline ASR via whisper.cpp (`whisper-cli`) when it and a ggml model exist.

    Model lookup: $WHISPER_MODEL, then ~/.cache/whisper/ggml-*.bin, then any
    ggml-{small,base,medium}*.bin under ~/.local/share. Returns "" when unavailable so the
    caller falls through to `z-ai asr`. Set VO_ASR=remote to skip it.
    """
    import glob, os, shutil
    if os.environ.get("VO_ASR") == "remote" or not shutil.which("whisper-cli"):
        return ""
    cands = [os.environ.get("WHISPER_MODEL", "")]
    for pat in ("~/.cache/whisper/ggml-*.bin", "~/.local/share/**/ggml-small*.bin",
                "~/.local/share/**/ggml-base*.bin", "~/.local/share/**/ggml-medium*.bin"):
        cands += sorted(glob.glob(os.path.expanduser(pat), recursive=True))
    model = next((c for c in cands if c and os.path.exists(c)), "")
    if not model:
        return ""
    try:
        r = subprocess.run(["whisper-cli", "-m", model, "-f", str(wav), "-l", "en", "-nt", "-np"],
                           capture_output=True, text=True, timeout=300)
    except Exception:
        return ""
    return " ".join(r.stdout.split()).strip() if r.returncode == 0 else ""


_FW = None


def asr_faster_whisper(wav: Path) -> str:
    """Offline fallback #2 (audit 2026-12-03): faster-whisper (pip), CPU int8, 'small' model.
    Used when neither whisper-cli nor the z-ai CLI exists — previously asr() crashed with
    FileNotFoundError on any box without z-ai, killing the whole VO run."""
    global _FW
    try:
        if _FW is None:
            from faster_whisper import WhisperModel
            _FW = WhisperModel(os.environ.get("FW_MODEL", "small"), device="cpu", compute_type="int8",
                               cpu_threads=int(os.environ.get("FW_THREADS", "2")))
        import wave, numpy as np  # decode ourselves: some PyAV builds break faster-whisper's loader
        with wave.open(str(wav)) as w:
            pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        segs, _ = _FW.transcribe(pcm, language="en", beam_size=3)
        return " ".join(s.text.strip() for s in segs).strip()
    except Exception as e:  # noqa: BLE001
        print(f"[asr] faster-whisper unavailable: {e}", file=sys.stderr)
        return ""


def asr(f: Path) -> str:
    """z-ai asr only accepts WAV/WebM — convert to 16k mono WAV first."""
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "a.wav"
        out = Path(td) / "a.json"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-ar", "16000",
                        "-ac", "1", str(wav)], check=True, capture_output=True)
        txt = ""
        local = asr_local(wav)
        if local:            # offline whisper.cpp present: no throttle, no credits (L-118)
            return local
        import shutil
        if not shutil.which("z-ai"):
            return asr_faster_whisper(wav)
        for attempt in range(3):
            subprocess.run(["z-ai", "asr", "-f", str(wav), "-o", str(out)],
                           capture_output=True, text=True, timeout=240)
            if out.exists():
                raw = out.read_text().strip()
                try:  # output is JSON like {"text": "..."} (or bare text)
                    obj = json.loads(raw)
                    txt = obj.get("text", raw) if isinstance(obj, dict) else raw
                except json.JSONDecodeError:
                    txt = raw
                if txt and "Initializing" not in txt[:80]:
                    return txt
            import time
            time.sleep(3 * (attempt + 1))
        return txt or ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--verify-only", action="store_true")
    a = ap.parse_args()
    short = REPO / "content" / a.slug
    vo = short / "vo"
    vo.mkdir(parents=True, exist_ok=True)

    lines_src = short / "vo_lines.json"
    LINES = json.loads(lines_src.read_text())["lines"] if lines_src.exists() else None
    if LINES is None:
        print(f"missing {lines_src} — write the line table first", file=sys.stderr)
        return 1

    rows = []
    t = 0.0
    import time
    for i, ln in enumerate(LINES):
        key = f"{i:02d}"
        mp3 = vo / f"{key}.mp3"
        if not a.verify_only and not (mp3.exists() and mp3.stat().st_size > 1000):
            # L-111 (made structural): NoAudioReceived is a per-line flake, not a
            # script bug — retry the LINE instead of restarting the whole table,
            # and never re-synth lines already on disk (resume after flake/kill).
            ok = False
            for attempt in range(4):
                try:
                    synth_line(tts_text(ln["narration"]), mp3, ln.get("rate"))
                    ok = True
                    break
                except Exception as e:
                    print(f"[{key}] synth flake attempt {attempt + 1}/4: {type(e).__name__}", flush=True)
                    mp3.unlink(missing_ok=True)
                    time.sleep(3)
            if not ok:
                print(f"[{key}] SYNTH FAILED after 4 attempts — abort (re-run resumes from here)", flush=True)
                return 1
            time.sleep(float(os.environ.get("ASR_SLEEP_S", "2")))
        d = dur_of(mp3)
        heard = asr(mp3)
        w = wer(ln["narration"], heard)
        verdict = "PASS" if w <= PASS_WER else ("WARN" if w <= WARN_WER else "FAIL")
        # known ASR bias (day-008 control test): plural 's' after 'bird' is
        # consistently dropped by the ASR model even at normal TTS rate.
        if "birds" in ln["narration"].lower() and w <= PASS_WER + 0.05:
            verdict = "PASS (asr-plural-bias)"
        rows.append({"line": key, "role": ln["role"], "expected": ln["narration"],
                     "heard": heard, "wer": round(w, 3), "accuracy": round(1 - w, 3),
                     "verdict": verdict, "audio_dur_s": d, "synced_start_s": round(t, 3),
                     "rate": ln.get("rate") or RATE})
        print(f"[{key}] {verdict} wer={w:.2f} dur={d}s start={t:.2f}  «{heard[:60]}»")
        t = round(t + d + GAP_S, 3)
        # ASR service flakes when hammered (day-008; L-111: the 2 s default
        # still trips the per-minute throttle on re-runs back-to-back —
        # ASR_SLEEP_S lets a verify-only re-run widen the gap without
        # editing the file, e.g. ASR_SLEEP_S=9 after a fresh throttled run)
        time.sleep(float(os.environ.get("ASR_SLEEP_S", "2")))

    total_end = round(rows[-1]["synced_start_s"] + rows[-1]["audio_dur_s"], 3)
    n_fail = sum(1 for r in rows if r["verdict"] == "FAIL")
    report = {"short": a.slug, "verified_at": datetime.now(timezone.utc).isoformat(),
              "voice": f"edge-tts {VOICE} rate {RATE}", "gap_s": GAP_S,
              "total_vo_s": round(sum(r["audio_dur_s"] for r in rows), 3),
              "timeline_end_s": total_end, "n_fail": n_fail,
              "thresholds": {"pass_wer": PASS_WER, "warn_wer": WARN_WER}, "lines": rows}
    (vo / "asr_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"\nvoice: edge-tts {VOICE} {RATE} | timeline end {total_end}s | fails: {n_fail}")
    print("NEXT: write script.json with these synced_start_s values (hook=00, scenes=01..)")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
