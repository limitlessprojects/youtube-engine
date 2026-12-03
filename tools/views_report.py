#!/usr/bin/env python3
"""views_report.py — one table: latest views vs gate score vs rounds spent, per live Short.

Why (audit 2026-12-03): the loop spent 13-16 gate rounds on single Shorts while the
data showed views do not track the gate score (5.20 -> 1,153 views; 7.50 after 13
rounds -> 1,187). This makes that check reproducible in one command so every
session can see whether polish or topic is buying views.

Reads: logs/views.csv (newest row per video), content/short-*/published.json,
       content/short-*/gate/ultracritic_r*.json (grand_mean).
Usage: python3 tools/views_report.py [--csv]   (no network, no secrets)
"""
from __future__ import annotations

import csv
import glob
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def latest_views() -> dict[str, tuple[str, int]]:
    out: dict[str, tuple[str, int]] = {}
    path = REPO / "logs" / "views.csv"
    if not path.exists():
        return out
    for r in csv.DictReader(path.open()):
        vid, day = r["video_id"], r["date"]
        try:
            n = int(r["views"])
        except ValueError:
            continue
        if vid not in out or day > out[vid][0]:
            out[vid] = (day, n)
    return out


def gate_history(slug: str) -> list[float]:
    vals = []
    for g in sorted(glob.glob(str(REPO / "content" / slug / "gate" / "ultracritic_r*.json"))):
        try:
            v = json.load(open(g)).get("grand_mean")
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(v, (int, float)):
            vals.append(float(v))
    return vals


def lane(title: str) -> str:
    return "fiction" if title.lower().startswith("in this town") else "science/what-if"


def main() -> int:
    views = latest_views()
    rows = []
    for p in sorted((REPO / "content").glob("short-*/published.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        slug = p.parent.name
        g = gate_history(slug)
        day, n = views.get(d["video_id"], ("", None))
        rows.append({"slug": slug, "lane": lane(d.get("title", "")), "views": n, "as_of": day,
                     "gate_best": max(g) if g else None, "rounds": len(g),
                     "published": d.get("published_at", "")[:10], "title": d.get("title", "")})
    if "--csv" in sys.argv:
        w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
        return 0
    print(f"{'slug':11} {'lane':16} {'views':>6} {'gate':>5} {'rnds':>4}  published   title")
    for r in rows:
        gb = f"{r['gate_best']:.2f}" if r["gate_best"] is not None else "  -  "
        vw = f"{r['views']:>6}" if r["views"] is not None else "     ?"
        print(f"{r['slug']:11} {r['lane']:16} {vw} {gb:>5} {r['rounds']:>4}  {r['published']}  {r['title'][:50]}")
    scored = [r for r in rows if r["gate_best"] is not None and r["views"] is not None]
    if len(scored) >= 3:
        xs = [r["gate_best"] for r in scored]
        ys = [r["views"] for r in scored]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        vx = sum((x - mx) ** 2 for x in xs) ** 0.5
        vy = sum((y - my) ** 2 for y in ys) ** 0.5
        if vx and vy:
            print(f"\nPearson r(gate_best, views) over {len(scored)} scored shorts = {cov / (vx * vy):+.2f}")
    for ln in ("science/what-if", "fiction"):
        v = [r["views"] for r in rows if r["lane"] == ln and r["views"] is not None]
        if v:
            print(f"{ln:16} n={len(v):2}  median views={sorted(v)[len(v) // 2]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
