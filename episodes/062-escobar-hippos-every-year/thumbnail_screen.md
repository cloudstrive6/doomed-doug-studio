# Thumbnail screen: 062-escobar-hippos-every-year

## Round 2 (2026-11-30, visual screener)

Checked: build/thumbnail.png, thumbnail_b.png, thumbnail_c.png and their _small.png versions (168x94), against the
round-1 fixes. Titles per metadata.json packaging.variants (A/B/C).

Policy (all three): still clean. No drugs, money, guns, Escobar's face, blood or gore. Hippos heavy and blank-eyed,
not cute. Nothing reads as made for kids. Claims (4 in 1993, a count that keeps growing) are in facts.md. Doug has
his red cap and white head in all three.

### A: THEY ESCAPED (thumbnail.png): PASS
- Round-1 nit fixed. The full waterline ripple ellipse now sits inside the frame, so there is no stray band along the
  bottom edge. Still the strongest of the three at feed size: one focal point, Doug on the ring for scale, with the
  hippo heads stretching to the horizon.

### B: 4 IN 1993 (thumbnail_b.png): FAIL
Fixed since round 1: panel 1 shows exactly 4 whole hippos. Heads are about 2x larger with fewer per panel
(4 / 6 / 9 / 16), so the growth reads. Doug is about 250 px tall with his feet inside the frame.
1. (graphic designer) Tangent: Doug's neck and torso sit exactly in the blue gutter between panels 3 and 4, and the
   panel borders run down both sides of his body. His body vanishes into the black outlines, so he reads as a head
   on a pole (at 168x94 he is a red dot on a stick). Round 1 asked for him to overlap the lower-left corner of the
   largest panel. Move him about 120 px right so his whole body overlaps panel 4's lower-left area, well clear of
   the gutter. Optionally add a white 4 px outline to his body lines so they read against the brown.
2. (graphic designer / art director) Doug has no visible arms, so he looks off-model. Use a pose with clearly
   visible arms (e.g. the scared arms-up pose from A) and keep them off the panel borders.
3. (graphic designer, recommended) At 168x94 the hippo rows still look like grey stripes. After fix 1, check the
   small version again. If the panels still read as texture, drop panel 4 to 3 rows (12 heads) at a larger size.

### C: STILL COUNTING (thumbnail_c.png): PASS
- All four round-1 fixes are in. The patchy rects are gone, so every tally sits cleanly on the green sign. The
  hippo's two eyes now match. Doug stands clear of the right post with his feet inside the frame. The white box is
  gone, replaced by a paint roller dripping white and a paint bucket, which fits the concept and nothing reads as
  blood.
- At 168x94 the green tally board, the hippo and Doug's red cap all read. Tallies running off the sign past the
  frame edge deliver "still counting" and pair well with "Breeding Faster Than Doug Can Die".

Summary: A PASS, B FAIL (2 fixes + 1 recommended), C PASS. Re-screen B only.

## Round 3 (2026-11-30, visual screener): B only

Checked: build/thumbnail_b.png and thumbnail_b_small.png (168x94), rebuilt as "4 → 250" per the CD re-gate.
Title: "Escobar's Hippos Escaped, and Every Plan to Stop Them Died".

### B: 4 → 250 (thumbnail_b.png): PASS
- Round-2 fix 1 is done. Doug now stands over panel 4's lower-left area, clear of every gutter and border. His legs
  run down onto the blue below the panel, so he reads as a whole stick man and not a head on a pole.
- Round-2 fix 2 is done. He uses the scared arms-up pose from A, with both arms clearly visible and off the panel
  borders. He is on-model: red cap, white head, sweat drop, open mouth.
- The words read at feed size. The huge 4 (left) and 250 (top right) have heavy black outlines, and the red arrow
  carries the eye from one to the other. At 168x94 the story "4 became 250" lands in under a second. There is one
  focal path (4, then the arrow, then 250 with Doug under it), and the steps growing in size reinforce it.
- Claims check out. 4 left after 1993 and about 250 in 2026 are both in facts.md (Cornare: 250-260). The picture
  pairs with the title's "Escaped" and is not misleading. Policy is clean: no gore, nothing that makes it look like
  a kids' show, no Escobar, drugs, money or guns.

Non-blocking nits (graphic designer, optional):
1. At 168x94, panels 2 to 4 still read as grey/brown stripes, not hippos (round-2 recommendation 3 not taken). The
   numbers carry the meaning, so this does not block. If there is time, try fewer, larger rows in panel 4.
2. Doug's white torso line partly blends into the busy hippo texture. A 3-4 px dark outline on his body lines would
   make it crisper.
3. (titler) metadata.json packaging.variants[B].thumb_idea still describes the old "ABOUT 40 / ABOUT 170" labels.
   Update the text so it matches the shipped design.

Summary: A PASS, B PASS, C PASS. All three thumbnails cleared.

VERDICT: PASS
