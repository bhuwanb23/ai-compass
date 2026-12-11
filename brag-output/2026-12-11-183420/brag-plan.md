# AI Compass — Launch Video v5 (layout corrected)

Built **only** from existing `brag-output/` material (Dec-3 captures, soundtrack,
voiceover, branded assets). No new captures, no new copy, same 60s story and audio.
This cut fixes the component placement that was still wrong in v4.

## Root causes found and fixed
- **Projective warp was inverted, then mis-solved.** `tilt_paste()` fed the
  perspective coefficients in the wrong direction *and* `_find_coeffs()` solved
  against the wrong right-hand side (`pa` instead of `pb`). The result: every
  tilted screenshot was drawn ~1.45× too large and pushed up-left, so cards
  overflowed the frame and sat on top of titles, tags and captions. The
  homography is now solved dst→src (the direction PIL's PERSPECTIVE transform
  samples), verified numerically: quad corner (360,180) → source (24,20),
  center (960,512) → (624,351), corner (1560,840) → (1224,678).
- **Ghost copy of each screenshot.** A projective map also folds the source back
  into regions outside the quad, printing a second copy across the frame. The
  warp is now clipped to a supersampled quad mask, so only the card is drawn.
- **Square halo around every compass glow.** The blurred sprite was clipped by
  its own bounds; the sprite is now padded by 2.5× the blur radius.
- **Problem scene:** compass sat on top of the "What am I paying for?" card and
  rings ran through card text. Rebuilt as one hub + three cards on a single row
  (centers 400/960/1520, y 610), connectors fanning from the hub, rings behind
  the hub only, compass 150px.
- **Reveal scene:** hero card overlapped the headline, and "AI COMPASS" /
  "Evidence before hype." were mint/white on a near-white background (invisible).
  Hero moved to the right (620×376 at 1500,470), brand plate text recoloured navy
  and teal on a translucent white plate.
- **Demo scene:** panel no longer grows/jumps at the verdict swap (constant
  1248×702 at 960,512), so tags, card and caption keep their margins. Removed the
  heavy 26px green scan bar that read as a floating stripe over the card; cursor
  is now a clean white-haloed dot with a thin ring.
- **Evidence scene:** had no heading and sat top-heavy. Added kicker + "What the
  verdict shows." + subline, screenshot 1000×562 at 600,530, connector shortened
  to the side panel (1160–1800).
- **Impact scene:** underlines crossed through the words. Removed.
- **Outro:** repeated the lockup's own baked-in tagline as a second line, plus a
  duplicate of the reveal's closing line. Now: lockup, one closing line
  ("Name the tool. See the evidence. Understand the risk."), one rule.

## Scenes (60s, 30fps, 1800 frames)
Noise 0–6 · Problem 6–13 · Reveal 13–20 · Demo 20–33 · Evidence 33–42 ·
Features 42–50 · Impact 50–56 · Twist/outro 56–60. Poster = frame 0 logo slate.

## Validation (measured on the delivered file)
- Duration **00:01:00.00**, h264 High 1920×1080 30fps 2892 kb/s,
  AAC LC 44100 Hz stereo 193 kb/s
- Full decode check: **OK**
- Loudness: mean_volume **−17.6 dB**, max_volume **−1.4 dB** (same audio chain as v3/v4)
- Size **23 MB** (CRF26 delivery encode); root `brag.mp4` == this file
  (md5 `f4223096364122ab0401e6dd679a6bb2`)
- Frames re-extracted from the encoded delivery at 8.5s / 27.0s / 45.0s / 58.6s
  and inspected: cards centred with correct margins, no ghost, no overlaps.

## Files
- `brag.mp4` — final cut (also copied to repo root `brag.mp4`)
- `brag.jpg` — poster (95 KB, frame 0)
- `work/render_video_v5.py` — renderer; `work/stills/` — QA stills (PNG + previews)
- Prior cuts preserved untouched: `2026-12-11-180129/` (v4), `2026-12-11-172010/`
  (v3), `2026-12-03-115539/` (v2), Dec-2 cut.

## Render log
Frames 368s (1800/1800), mux total 384s, exit 0 (CRF18 master, 361 MB).
CRF26 delivery re-encode → 23 MB; master and intermediates deleted.
