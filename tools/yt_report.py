#!/usr/bin/env python3
"""yt_report.py — what is each upload's real state, and how well is it retained?

  --status     videos.list(part=status): privacy + scheduled publishAt for every
               content/*/published.json (shorts AND edits). Works with the
               current grant (youtube.readonly).
  --analytics  YouTube Analytics API v2: views, avg view duration, AVERAGE %
               VIEWED, likes, subs gained per video since publish -> logs/retention.csv.
               Needs the extra scope https://www.googleapis.com/auth/yt-analytics.readonly.
               Without it the API answers 403 and this prints the one-time fix.

Audit 2026-12-03: retention (not views) is the metric that decides whether
YouTube pushes a Short past its ~1.2k test batch (docs/retention-diagnosis-2026-12-03.md).
Note: the Shorts-only "stayed to watch vs swiped away" split is NOT exposed by
the public API; read it in Studio. averageViewPercentage is.
"""
from __future__ import annotations
import argparse, csv, datetime as dt, json, sys
from pathlib import Path
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from views_api import load_token, refresh  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = "https://www.googleapis.com/youtube/v3/videos"
REPORTS = "https://youtubeanalytics.googleapis.com/v2/reports"
OUT = ROOT / "logs" / "retention.csv"
METRICS = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,subscribersGained"


def uploads() -> list[dict]:
    out = []
    for p in sorted((ROOT / "content").glob("*/published.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if d.get("video_id"):
            d["source"] = str(p.parent.relative_to(ROOT)); out.append(d)
    return out


def status(acc: str, vids: list[dict]) -> None:
    ids = [v["video_id"] for v in vids]
    for i in range(0, len(ids), 50):
        r = requests.get(VIDEOS, params={"part": "status,snippet", "id": ",".join(ids[i:i + 50])},
                         headers={"Authorization": f"Bearer {acc}"}, timeout=60)
        if not r.ok:
            sys.exit(f"videos.list {r.status_code}: {r.text[:300]}")
        for it in r.json().get("items", []):
            st = it["status"]
            print(f"{it['id']:12} {st.get('privacyStatus'):8} publishAt={st.get('publishAt', '-'):22} {it['snippet']['title'][:60]}")


def analytics(acc: str, vids: list[dict]) -> int:
    today = dt.date.today().isoformat(); rows = []
    for v in vids:
        start = (v.get("published_at") or "2026-11-01")[:10]
        r = requests.get(REPORTS, params={"ids": "channel==MINE", "startDate": start, "endDate": today, "metrics": METRICS,
                                          "dimensions": "video", "filters": f"video=={v['video_id']}"},
                         headers={"Authorization": f"Bearer {acc}"}, timeout=60)
        if r.status_code in (401, 403):
            print(f"analytics {r.status_code}: {r.text[:200]}")
            print("FIX (one time, the channel owner): re-mint the token with the analytics scope:\n"
                  "  python3 tools/oauth_mint.py   # default scopes now include yt-analytics.readonly\n"
                  "then update the YOUTUBE_TOKEN_JSON Actions secret with the new token.json.")
            return 2
        if not r.ok:
            print(f"{v['video_id']}: {r.status_code} {r.text[:200]}"); continue
        for row in r.json().get("rows", []) or []:
            rows.append([today, v["video_id"], v.get("title", "")[:80]] + row[1:])
    new = not OUT.exists()
    with OUT.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "video_id", "title"] + METRICS.split(","))
        w.writerows(rows)
    for r_ in rows:
        print(f"{r_[1]:12} views={r_[3]:>6} avg%={r_[6]:>6} avgdur={r_[5]:>5}s  {r_[2][:50]}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--status", action="store_true"); ap.add_argument("--analytics", action="store_true")
    ap.add_argument("--token-file")
    a = ap.parse_args()
    acc = refresh(load_token(a.token_file)); vids = uploads()
    print(f"{len(vids)} uploads on record")
    if a.status or not a.analytics:
        status(acc, vids)
    if a.analytics:
        return analytics(acc, vids)
    return 0


if __name__ == "__main__":
    sys.exit(main())
