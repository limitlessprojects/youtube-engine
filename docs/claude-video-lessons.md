# Video lessons from Jack's other projects (Claude, Nov–Dec 2026)

Jack (the boss) also has Claude edit films, promos and TikToks. These lessons came from that work and
from his direct feedback. They apply here wherever a Short is cut, mixed or reviewed. Jack's style:
direct, no fluff; he notices sound problems first.

## Sound (where he complained most)

- **Voices on top, always.** Put dialogue/VO on its own bus; music and SFX on another, ducked ~10 dB
  while anyone speaks and back up between lines. "The music is too overwhelming, I can't hear the speakers"
  was his #1 complaint on the horror short.
- **Never run a dynamic `loudnorm` on the final master.** It lifted a quiet intro by 17–20 dB (it "hurt the
  ears") and filled every intended silence. Do: slow glue compressor → fixed gain to the target LUFS
  (−14 for Shorts) → true-peak limiter. Measure with `ebur128`, then check the gaps are actually quiet.
- **Intros and UI moments stay gentle.** Chat/phone-screen sequences need soft pops and room tone, not a
  melodic hook at full level.
- **Heartbeats / drum layers "do too much" quickly.** One rhythmic layer, low-passed, well under the VO.
- **Rewind/whoosh sweeps read as "a horn"** to a listener who wasn't told what it is. Sound effects that
  aren't obviously motivated by the picture confuse people.
- **Silence is a tool.** A dip to black with silence before a reveal was praised. A hit after a short
  silence lands harder than a loud bed (matches TOP10 #7 here).
- **Measure what you can't hear.** You can't listen: run Whisper on the FINAL mix for every spoken line
  (intelligibility), RMS per 0.5 s around every cut (level jumps), and look for clipped samples.

## Voices

- **AI voices with the wrong accent were rejected immediately** (US voices on a Kenyan cast, and clones made
  from noisy set audio). If no clean voice exists, drop the line or put it as text on black. Don't fake it.
- Fish Audio works with an IP-locked key; `s2.1-pro-free` model, `reference_id` to a model created via
  `POST /model` (inline `references` failed with 400). Library voice IDs can be paid-only (402).

## Picture and review

- **Watch the whole cut, not just stills:** 1 fps contact sheets for flow, plus 8 frames at 4 fps around
  EVERY cut for stray/black frames, bad in-points, and retakes. Several real errors only showed up there.
- **Repeated actions read as mistakes** (same walk shot twice, same pose three times). The audience must
  feel it happened once.
- **Flashes:** 1–2 frame "memory" flashes of a later shot, planted earlier, were Jack's director friend's
  favourite device. Keep any strobe at **≤ 3 flashes per second** (photosensitivity; festivals/streamers check).
- **Captions/credits must be readable at the delivery size** (he wants 480p shares ~15–20 MB). Text that's
  fine at 1080p disappears at 480p.
- **Tone matches subject.** A tragedy edited like hype was his biggest disappointment ("this is a tragedy").
  Hype grammar is for anime/sport/events.

## Process that worked

- **Client notes first:** transcribe the feedback (voice calls in Swahili/Sheng → faster-whisper `small`,
  then a second forced `sw` + `en` pass with beam 5 on unclear windows), make a checklist, tick every item.
  When a note is unclear, find the clip it refers to before guessing.
- **Separate agents for separate jobs:** one critic watching picture, one sound engineer owning the mix,
  coordinated so they don't edit the same files at once.
- **One exhaustive critique, then one implementation pass** beats endless critic → fix → critic loops.
  (Same conclusion this repo's data reaches about gate rounds — see `docs/audit-2026-12-03.md`.)
- **Commit/record every decision as you go** — sandboxes die mid-build (L-145 here).
