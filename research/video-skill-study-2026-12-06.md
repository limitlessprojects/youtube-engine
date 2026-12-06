# Video skill study — 2026-12-06

Sources studied: lemomo-ai/lemo-opuscar (DIRECTOR.md, TECHNIQUE.md), awesomeclaude.ai motion-graphics skill,
Barty-Bart/motion-graphics, vxlabs "minimal-premium-edit" (blog write-up), Safiullah-Rahu/claude-video-skills
(vertical-reels, explainer-*), zhuyansen/awesome-claude-video-skills (tested ranking).

## Directing
- Judge in order: sound, rhythm, camera, directing. Pretty frames are only the start.
- Pick 1–2 benchmark works per topic; write what to learn and what not to take.
- One subject, one goal, one turn. Hook in 1–3 s. Ending echoes the opening. One "native move" at the peak.
- TREATMENT.md before building: 3 candidate structures, logline, shot list (framing/move/why), beat sheet, cue map, sound table.
- Measure a reference style, don't describe it: scene-detect cuts, sample hex, text px at 1080×1920, music dB under voice, SFX/min.

## Rhythm and reading
- One timeline.json drives picture, score, SFX, captions and checks; script a cue check (aim 0 ms).
- Vary pace: one acceleration or deceleration, one breath. Don't cut every beat.
- Text hold after landing ≈ letters/15 + 1.5 s; captions ≥ 1.8 s and ≥ line + 0.6 s; title ≥ 4 s; final frame 0.8–1.2 s.

## Camera and transitions
- ≥ 4 different camera moves, one signature shot. Transitions are objects (shape, flood, dot), hard cuts only on downbeats.
- Text is UI and never rides the camera (matches our L-151).
- One world→screen function for anything that tracks a subject.

## Sound
- Three layers: ambience, foley for every visible action, music. ≥ 2 real silences before the peak. J/L-cuts ≥ 2.
- Talking-head minimal style: music ~18 dB under voice, 0–3 SFX/min.
- Trim SFX to onset (60–250 ms lead silence makes hits late); place risers by their peak.
- TTS: compress then balance by RMS (voice ~10 dB over music); spell numbers for TTS, digits in captions; ASR-check every line.
- Low end 20–120 Hz ≈ −3 dB vs rest; bass harmonics for phones. True-peak check on the encoded AAC (≤ −1 dBTP).

## Render engine
- render(t) pure function; bake history at load; fonts embedded; JPEG screenshots, worker per browser, grain in ffmpeg.
- Options per beat rendered as short previews with sound beat text descriptions.

## 16:9 → 9:16
- Frame, don't crop: full frame at 1080×608 (y 656–1264) over blurred luma-capped copy (lutyuv=y=min(val,92)).
- Safe zones: top 0–250, bottom 1550–1920, right 150 px from y≈900. Captions ~y 1296. No overlapping caption events.

## Delivery
- One fix round, then deliver. Report the two weakest moments. CREDITS lists every third-party asset and licence.

## From the tested ranking
- Claude with no skill passed all checks in 4.4 min; a skill earns its place with a look, a workflow or footage to edit.
