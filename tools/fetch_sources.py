#!/usr/bin/env python3
"""fetch_sources.py — plain yt-dlp download of the videos listed in a file
(id label per line) into out_dir/<label>.mp4. No proxies. Optional player
client via YTDLP_PLAYER_CLIENT. Skips files already present."""
from __future__ import annotations
import json, os, subprocess, sys
from pathlib import Path

FMT = "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/bv*[height<=1080]+ba/b"

def main() -> int:
    lst, outdir = Path(sys.argv[1]), Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    got = {}
    for ln in lst.read_text().splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        vid, label = ln.split()[:2]
        out = outdir / f"{label}.mp4"
        cmd = [sys.executable, "-m", "yt_dlp", "-q", "--no-warnings", "-f", FMT,
               "--merge-output-format", "mp4", "--no-playlist", "-o", str(out),
               f"https://www.youtube.com/watch?v={vid}"]
        pc = os.environ.get("YTDLP_PLAYER_CLIENT", "").strip()
        if pc:
            cmd += ["--extractor-args", f"youtube:player_client={pc}"]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if out.exists() and out.stat().st_size > 50_000:
            got[label] = vid
            print(f"OK {label} {out.stat().st_size // 1024} KB")
        else:
            print(f"FAIL {label}: {(r.stderr or '')[-250:]}")
    (outdir / "manifest.json").write_text(json.dumps(got, indent=1))
    print(f"{len(got)} downloaded")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
