# Plan: Dec 4 – Dec 17, 2026 (written 2026-12-03 by Claude for Jack)

Read first: `docs/retention-diagnosis-2026-12-03.md` (why every Short stalls at ~1.2k, and the R-A..R-G rules).

## The bet, and the hedges
**Main bet:** retention, not polish, unlocks distribution. Every new Short follows R-A..R-G, and the score that matters is **stayed-to-watch ≥ 70%** and **average % viewed ≥ 70%** (Studio → video → Engagement).

**Hedges** (so one wrong guess doesn't stall the channel):
1. **Format hedge: four lanes in rotation**, each with a live test this week:
   - A. Everyday-object science in our style (fork, Dec 4)
   - B. Zack-format clone (pen cap, Dec 5)
   - C. Inside the body (knuckles, Dec 6)
   - D. Real-voices history, NASA public domain (Earthrise Dec 3, Apollo 11 Dec 7)
2. **Length hedge:** 21–22 s (A/B/C) against 41–43 s (D). If D's avg % viewed holds up despite the length, real voices beat brevity.
3. **Platform hedge:** every finished mp4 is 9:16, under 60 s and has no copyrighted music except edit-0001. Jack can post the same files to **TikTok and Instagram Reels** by hand; they live under `content/*/` (`*.mp4`). Cross-posting triples the test audience at zero production cost. Don't post edit-0001 (deadmau5) there without adding the song from the app's own library.
4. **Cadence hedge:** one upload a day at 17:00 UTC (noon US Eastern; the audience is US-heavy). Builds take 1–2 h each with the canvas/PIL pipelines (see below), so a 5-video batch fits in one session.
5. **Tooling hedge:** nothing depends on the dead agent cron or a VLM. Build locally with `scene.html` + `render.py` (canvas) or a PIL compositor, then publish with `publish-file.yml` (`publish_at` schedules it).

## Decision rules (apply after each video's 24 h read)
| If… | Then… |
|---|---|
| A lane hits ≥70% stayed AND ≥70% avg viewed | Make 3 more in that lane next week |
| A lane is ≥60% stayed but <50% avg viewed | Keep the topic type and cut length to ~18 s; move the payoff earlier |
| A lane is <55% stayed | The first second is failing; redesign frame 0 (motion + subject, no text card) before trying it again |
| Zack-clone (B) beats our style (A) on both metrics | Adopt its visual grammar (flat sky, small captions, wrong-theory beat) as the default |
| D (real voices) ≥ the median science Short in views at 48 h | Make it a weekly series (candidates below) |
| Any video breaks 5k views | Make a direct sequel within 48 h (same hook shape, next topic) |
| Three lanes all under 1.2k at 48 h | The problem is beyond format; test the hook line alone: same video, two titles/first lines, a week apart |

## Topic backlog (fact-check each at build time; sources in the description)
**A/B: everyday objects** (Zack's McFlurry lane: a weird design detail and the real reason)
- Why airplane windows are round
- The tiny hole in airplane windows
- Why there's a pocket in your jeans' pocket
- Why ketchup bottles have "57" on the neck
- Why traffic lights are red, yellow, green
- Why your phone charger gets hot
- Why ice cubes are cloudy
- Why you can't tickle yourself

**C: inside the body**
- What a brain freeze actually is
- Why you get goosebumps
- What happens when you swallow gum
- Why your stomach growls
- What a hiccup is (the diaphragm spasm)
- Why fingers prune in water

**D: real voices (NASA/NARA public domain only)**
- Apollo 13 "Houston, we've had a problem"
- Apollo 8 Genesis reading (Christmas Eve, timely)
- Voyager's Pale Blue Dot (NASA image + JPL audio; no Sagan audio, which is copyrighted)
- Gemini 8, the spin that nearly killed Armstrong
- Apollo 12 struck by lightning at launch (SCE to AUX)
- Check the source on archive.org first: NARA "gov.archives.arc.*" items are CC0; TV network broadcasts (CBS, Cronkite) are not.

## One-time actions only Jack can do
1. **Grant analytics read access** (lets the repo log retention daily instead of screenshots): re-run the OAuth consent with the extra scope `https://www.googleapis.com/auth/yt-analytics.readonly` (`tools/oauth_mint.py --scope "<upload> <readonly> <analytics>"`) and update the `YOUTUBE_TOKEN_JSON` Actions secret. `tools/yt_report.py --analytics` is ready to use the new token.
2. **Read Studio 24 h after each release** (until step 1 is done): stayed-to-watch and avg % viewed for Dec 3–7.
3. **Optional cross-posting** to TikTok/Reels (platform hedge above).

## Risks
- **Content ID:** only edit-0001 uses third-party music; everything else is public domain or ours.
- **Token expiry:** if any publish run fails at "check-token", the Google OAuth app must be in Production (see AGENTS.md §7) and re-consented.
- **Repo size:** mp4s are now committed for publish-file.yml (50–70 MB each). If the repo nears 1 GB, move finished mp4s to GitHub Releases and download them in the workflow.
- **Scheduled uploads** show "Scheduled" in Studio; if one is missing at release time, check the publish-file run log for the `init OK` line.
