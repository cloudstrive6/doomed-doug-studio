# Visual review: 062-escobar-hippos-every-year

Keyframe rounds are in `keyframe_screen.md` and thumbnail rounds in `thumbnail_screen.md`. This file holds the
post-render screen.

## Round 1: post-render (final.mp4, samples, thumbnails A/B/C, Shorts) (2026-11-30)

I checked the 22 samples in `build/samples/` (640x360), `build/qc.json`, the first and last frames of final.mp4,
all three thumbnails at 1280x720 and 168x94, `metadata.json`, the three Shorts previews, and 7 frames from each
Short mp4: 0.5 s, 3 s, 12 s, 25 s, 38 s, the death beat and the end card. I did not render anything.

VERDICT (main): PASS
VERDICT (shorts): PASS

### Main video: PASS
- qc.json: 663.6 s, 1920x1080 with audio, `problems: []`. No black, blank, frozen or glitched samples.
- The opening frame is thumbnail A ("THEY ESCAPED", Doug on the ring, the big hippo head). The video opens on its
  own thumbnail.
- The HUD (DOUG DEATHS 435 to 440, "WELCOME TO PUERTO TRIUNFO / HIPPOS") is legible in every sample. The
  numbers only go up and match the chapters: 4, ABOUT 16, 40, 80, 90, 170, 250, ABOUT 1,400?. The red paint drip
  on the counter from s160 on was already cleared in the keyframe screen, and it still reads as paint.
- The chapter cards (THE FOUR, THE RIVER, PEPE, THE SNIP, THE LAKE, THE DART, THE LAWYERS, THE CRATE, FOURTEEN
  HUNDRED) are spelled right and not cropped. Doug is on-model in every frame: red cap, white head, readable.
- Gore and kid tone: nothing found. The deaths are off-screen or cartoon (ghost Doug with X eyes on the end
  card). The sterilization chapter only shows a curtain, a monitor and a clock, with no anatomy. Hippos are heavy,
  scowling and never cute.
- The ending pays off the title: five deaths, the 1993-to-2040 curve to 1,418, the stadium comparison, and a
  clean end-screen slate ("DOUG'S NEXT DEATH" + subscribe). There is no "???" teaser.
- Nits (not blocking, no action):
  - In the "PERSONS?" card in THE LAWYERS, the red X covers the "SO". The word still reads, and the X is the
    joke.
  - In the THE CRATE reeds shot, the hippo is small (head only, in the water). The narration carries it.

### Thumbnails: A PASS, B PASS, C PASS
- A (chosen, title "Escobar's Hippos and Every Way Doug Died Trying to Stop Them"): at 168x94 it has one focal
  point, the hippo head. Doug and the ring are readable bottom-left, and "THEY ESCAPED" is legible. It complements
  the title without repeating it, and it is not misleading because the video opens on it.
- B "4 → 250": the numbers and arrow read at feed size, and Doug is clear on the 250 tile. The hippo rows read as
  texture when small (already a known risk in decisions.md), but the 4-to-250 growth still lands. It is accurate
  to the facts (about 250 by 2026).
- C "STILL COUNTING": the tally board, the paint-roller Doug and the foreground hippo are all readable small.

### Shorts: PASS
All three are 1080x1920 and between 47 and 55 s long. The titles are legible in 3 lines (red with black outline),
in the safe zone, and not cropped. The drawings sit inside the frame with nothing cut off at the sides. The word-by-word
subtitles are large and legible. The @DoomedDoug tag is clear. Every Short ends on "FULL VIDEO: TAP BELOW" with
Doug pointing, and the red arrow points straight down.
- short01 "Colombia Could Have About 1,400 Hippos by 2040": the HUD goes from 250 to "ABOUT 1,400?", the curve
  rises to 2040, and the stadium reads FULL. This pays off the title. The death beat (black with only the cap) is
  cartoon.
- short02 "Colombia Marked Its Hippos With Paint. They Rubbed It Off": paid off at s105 to s106 (darted hippos
  with "?" over them), then the fence and paint roller, and a "PFFT" death on black. The beat is clean.
- short03 "Hippo Testes Can Move Away While the Surgeon Looks": paid off at s069 to s070 with "?" behind the
  curtain. The surgery stays behind the curtain, so there is no anatomy and no gore. The "Doug has died. Again."
  beat is cartoon.
- Nit: on short01 the title wraps with "2040" alone on line 3. It is fine, so there is no action.

### Fixes
None required.
