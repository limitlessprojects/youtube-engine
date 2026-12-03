# Retention diagnosis — why every Short stops at ~1.2k (2026-12-03)

Source: Jack's YouTube Studio screenshots (honey #0015 at ~8 h, thread doctors #0006 all-time) + logs/views.csv + Zack D. Films corpus notes (research/video-notes/VL-01..05, research/zack-d-films-intel.md).

## The numbers
| | Honey #0015 | Thread doctors |
|---|---|---|
| Views | 1.2k (8 h) | 1,435 (flat since day 2) |
| Stayed to watch (vs swiped) | **50.2%** | 70.4% |
| Avg watched (watch-time / views) | ~12.6 s of 38 s = **33%** | ~15 s of 40 s = **38%** |
| Retention curve | not enough data yet | ~100% → ~45% by 0:10, then flat to ~30% |
| Traffic | Shorts feed 83% | Shorts feed; 97% new viewers |

Every science Short gets one ~1.2k test batch on day 1 and is not expanded. With ~1 in 2 viewers swiping in the first second and only a third of the video watched on average, the feed has no reason to push further.

## What Zack D. Films (83B views) does that we don't
1. **Frame 0 is the thing, in action, with no title card.** The stitches Short opens on the open wound; the McFlurry Short on the weird spoon in a hand. Our honey opened on a static title card in a dark tomb, which was the "dead second 0–1" watch_video flagged.
2. **23–31 s, not 34–40 s.**
3. **149–181 WPM, not 196–211.** He breathes; we cram.
4. **Captions follow the voice, 1–3 words, bottom centre.** We banned narration captions ("stamps only"), but a large share of feed viewers start muted.
5. **The first words name an object everyone knows** ("When you get stitches…", "Have you ever noticed the McFlurry spoon…").
6. **One subject, one continuous camera, state A → state B.** Momentum comes from a visible transformation, not from 12 scene cuts.
7. **Cadence: about 5 per day.** We post about 1 every 2 days; each post is one lottery ticket.

## New rules (supersede TOP10 #4/#5 where they conflict)
- R-A: frame 0 = the subject mid-action. No title card before 1.0 s. (watch_video: second 0–1 must not be dead.)
- R-B: target 22–26 s; hard cap 30 s.
- R-C: 150–175 WPM.
- R-D: word captions, 1–3 words, bottom-centre band, synced to the VO (ASR word timestamps).
- R-E: the hook line names an everyday object or event in its first 4 words.
- R-F: one subject, one continuous push or orbit; at most 4 hard cuts.
- R-G: loop the last frame to frame 0.
Measure each new Short on "stayed to watch" (target ≥70%) and avg viewed (target ≥70%), not views.

## Experiment schedule (all 17:00 UTC = 20:00 Nairobi = noon US Eastern)
| Date | Video | id | Tests |
|---|---|---|---|
| Dec 3 (live) | Earthrise (edit-0002) | YP6GznFn6z8 | real NASA voices + original score, 41 s |
| Dec 4 | Fork in microwave (short-0016) | PiE061nvyQo | our style under R-A..R-G, 21 s |
| Dec 5 | Pen-cap hole (short-0017) | 4yOAnplfmNY | Zack D. format clone (sky backdrop, wrong-theory beat, small captions), 22 s |
| Dec 6 | Knuckle cracking (short-0018) | EdLKifaMPYQ | Zack's top lane (inside the body) in our style, 22 s |
| Dec 7 | Apollo 11 landing (edit-0003) | I5zxlsZE1tI | real-voices format #2 (archival 16mm + radio), 43 s |
| Dec 8 | Airplane window hole (short-0019) | KJTuPYd9z0w | lane A #2 (everyday object), 19 s |
| Dec 9 | Brain freeze (short-0020) | 9CRMOSGdSQA | lane C #2 (inside the body), 19 s |
Read each at ~24 h in Studio: stayed-to-watch, avg % viewed, views. Baselines: honey 50% / 33%; thread doctors 70% / 38%.
Uploads: `publish-file.yml` with `publish_at` (tools/youtube_upload.py --publish-at; uploads private until then).
