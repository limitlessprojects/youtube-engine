# Lab channel: COD edits vs Turkish drama edits (plan, 2026-12-06)

Why a separate channel: Jack Blessed's audience is science/real-history. Off-niche uploads get shown to that
audience, they swipe, and the next science Short is hurt. Run new lanes on a lab channel (brand account).

## What research says (Dec 2026)
- Shorts under 60 s with a Content ID claim stay up (revenue goes to the owner). Over 60 s with any active
  claim: blocked worldwide. Keep every lab Short <= 58 s.
- Rights holders monetize >90% of Content ID claims rather than block. A claim is not a strike; a manual
  takedown is. Three strikes = channel deleted (another reason for a separate channel).
- YPP "reused content" judges the whole channel: clips edited with little narrative are not monetizable even
  with permission. Allowed: own storyline/commentary, rewritten dialogue/voiceover, substantive edits.
  "Inauthentic content" (Jul 2025): templated mass production with superficial differences.
- Activision tolerates gameplay videos; its historical strikes target glitch/exploit/cheat videos. Never post those.
- COD: MW4 out Oct 23 2026 (fresh season). Clips that travel: outcome-in-doubt moments (clutches, last circle),
  absurd fails, reactions; Warzone's shrinking circle gives a built-in clock. Streamer footage is theirs: credit + ask.
- Turkish dizi: producers run official YouTube channels (e.g. Arafta, YouTube-first, 1M subs in 43 days) and say
  fan edits drive their trending. Expect near-certain Content ID claims (monetized by owner), rare blocks.
- Trending Shorts packaging (week of Nov 24): ranked "top 5 moments, best one last", numbered parts, series titles.

## Lanes and hypotheses
| Lane | Format | Hypothesis | Transform added |
|---|---|---|---|
| L1 COD montage | 20-30 s beat-synced clutch montage, speed ramps, one song | Music-edit craft beats raw clips | grade, ramps, beat cuts, kill-counter UI |
| L2 COD ranked | "Top 5 clutches this week, #1 is insane", number on screen | Ranking structure lifts retention vs L1 | ranking, on-screen stakes text, own VO optional |
| L3 COD story | One clip told as a mini-story: setup caption, freeze-frame "he had 3 HP", payoff | Narrative framing = monetizable + higher stayed-to-watch | freeze-frame annotations, VO, slow-mo |
| L4 Dizi emotional | 30-45 s emotional peak scene, English captions + context line | Translation/context unlocks non-Turkish audience | captions, context hook, re-cut, score |
| L5 Dizi ranked/funny | "Top 5 times he couldn't hide it" funny/romantic beats | Ranking + humor beats pure romance | ranking, captions, comedic timing |

2 videos per lane = 10 videos over ~5 days, 2/day spaced 4+ h. All <= 58 s.

## Measure (24 h and 72 h, Studio)
stayed-to-watch, avg % viewed, views, subs gained, claims (type/owner/policy). Kill a lane if 2/2 videos are
< 55% stayed AND < 40% avg viewed. Double down on any lane > 70% / > 60%.

## Sourcing and credit rules
- COD: Jack's own capture first; else clips from 2-3 creators who publicly allow reuse or reply yes to a DM.
  Credit "@creator" on screen (last 2 s) + description. No glitch/exploit/cheat content.
- Dizi: official channel uploads only (traceable owner). Credit show + channel in description. No full scenes > 45 s.
- Music: CC/royalty-free or accept claim on Shorts (<60 s stays up).

## Needed from Jack
1. Create the lab channel (brand account) and mint an OAuth token for it (same flow as oauth_mint.py).
2. Pick a channel name/look per lane family (or one "Clips Lab" name for the test).
3. COD clips: own gameplay, or approve the creator list I propose.
4. Downloading from YouTube may be blocked from CI IPs; fallback is Jack sending clip files/links via Drive.
