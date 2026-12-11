# AI Compass — Launch Video v4 (fixed-layout cut)

Built **only** from existing `brag-output/` material (Dec-3 captures, soundtrack,
voiceover, branded assets). No new captures. Same 60s story/copy/audio as v2/v3 —
this cut fixes the frame arrangement that was wrong in v3.

## What was wrong in v3 → fixed in v4
- **Screenshots sliced by cover-crop** (demo/evidence/features cards cut off the
  app navbar and sides). `prepare()` now **contain-fits** the whole 1600×900
  capture inside an exact 16:9 panel — nothing is cropped. Demo panel is exact
  16:9 in both states (1248×702 → 1333×750); evidence panel 960×540 fully visible.
- **Problem cards bleeding off edges** (left card off-frame, bottom card text
  clipped). Card centers are now clamped so the whole card always stays on-frame
  at every pop/pulse value; text only shows once the card is near full width.
- **Reveal compass overlapping the hero card.** Compass moved left (center
  W/2−270) with a clear gap to the hero card (now ending at x≈1470).
- **Features next-card peek thumbnail covering panel text** ("Clear evidence
  frame." was hidden). Peek thumbnail deleted.
- **Outro rings crossing the logo text.** Rings removed; logo unobscured.
- **Twist word "scores." near-invisible in stills.** Word stagger reaches full
  alpha; verified solid in the outro still.
- Cursor still lands on the Check button (capture-normalized 0.636, 0.378 via
  quad homography) at exact 16:9 — verified in stills.

## Scenes (60s, 30fps, 1800 frames)
Noise 0–6 · Problem 6–13 · Reveal 13–20 · Demo 20–33 · Evidence 33–42 ·
Features 42–50 · Impact 50–56 · Twist/outro 56–60. Poster = frame 0 logo slate.

## Validation (measured on the delivered file)
- Duration **00:01:00.00**, h264 High 1920×1080 30fps 2953 kb/s,
  AAC LC 44100 Hz stereo 193 kb/s, 3145 kb/s overall
- Full decode check: **OK**
- Loudness: mean_volume **−17.6 dB**, max_volume **−1.4 dB**
- Size **23 MB** (CRF26 delivery encode); root `brag.mp4` == this file (md5 match)

## Files
- `brag.mp4` — final cut (also copied to repo root `brag.mp4`)
- `brag.jpg` — poster (95 KB)
- `work/render_video_v4.py` — renderer; `work/stills/` — QA stills (full-res PNG + previews)
- Prior cuts preserved untouched: `2026-12-11-172010/` (v3), `2026-12-03-115539/` (v2), Dec-2 cut.

## Render log
Frames 273s (1800/1800), mux total 288s, exit 0. CRF18 master → CRF26 delivery
re-encode (grain makes CRF18 ~366 MB; delivery file deletes intermediates).
