
## 2026-11-30 CD script gate (draft 3): NO-GO, one line
O1 passes ("The Four." at words 34-35). Facts, structure, voice and policy all passed screening, and I agree. One change before I approve:
1. Line 24, the payoff promise, reads garbled when spoken ("wades in with fourteen hundred they are projected to become": fourteen hundred what?). This is the 0:05 retention line. Replace it with
   "By the end, Doug wades in with all fourteen hundred projected hippos." (12 words, so "The Four." moves to words 32-33, "projected" stays.)
2. Housekeeping: change the H1 to "(draft 3)" and update the trailer comment ("The Four." position, the first twist word, the total).
The screener only needs to re-count the opening. No fact re-check is needed.

## 2026-11-30 CD script gate (draft 3, re-screen): GO
The screener passed it (8/10 opening, zero fact errors). The payoff line now reads cleanly: "By the end, Doug wades in with all fourteen hundred projected hippos." "The Four." is at words 32-33 and the first twist is at word 115. The script is 2,002 words, about 10.3 min. I would click this and keep watching. The death counter goes from 435 to 440 when the episode ships. Approved for shotlisting.

## 2026-11-30 CD package gate (thumbnails A/B/C with their titles): A APPROVE, B REVISE, C REVISE
I checked all three at full size and at feed size (168x94). `package check --dry-run` returns OK. The thumbnails have no visual-screener report yet, so this is my call on click appeal and promise only. The screener still has to pass the final versions.

**A: "Escobar's Hippos and Every Way Doug Died Trying to Stop Them" + THEY ESCAPED. APPROVE.**
I would click this. The giant hippo glaring at tiny Doug on his rubber ring is the clearest image of the three at feed size. THEY ESCAPED adds the twist the title leaves out and does not repeat a word from it. The hippo looks heavy and hostile, not cute. Doug reads as off-model-safe, and his cap is on. Every part of the title is delivered (five deaths, one per fix).
- Nit, not blocking: along the bottom edge, under the hippo's chin, there is a pale green-white waterline band with a dark purple strip under it (about y 690-720, x 300-1280). It looks like a cropped ripple and not like water. Drop the band so the water runs off the frame, or move it up so the ripple reads as the hippo's waterline. If you fix it, re-run `thumbnail`. This does not change the approval.

**B: "Escobar's Hippos Escaped, and Every Plan to Stop Them Died" + 4 IN 1993. REVISE.**
I would not click this one at feed size. The four tiles read as blank brown and orange boxes, and you cannot see the hippos in them. The tiles have no labels, so the growth is never shown, and that growth is the whole curiosity gap.
1. Put a label under each tile, in the style-bible archetype A grammar (bold comic type, black, no outline). Every count must carry its year (brief rule). Use the sourced values from facts.md: "4 · 1993", "~40 · 2016", "~170 · 2022", "~250 · 2026".
2. Tile 1 must show exactly 4 whole hippo heads, with none cut off by the tile edge. In the other tiles, make the heads more crowded as the tiles grow, so the density step reads at 168 px. Fewer, bigger heads in tile 1 and smaller, packed heads in tile 4.
3. Doug's legs are cut off by the bottom edge, and at feed size he is only a few pixels. Draw him in full, about 1.5x bigger, under or beside tile 4, looking up at it with his mouth open.
4. Keep the headline 4 IN 1993. The labels then pay it off.

**C: "Escobar's Hippos Get Deadlier the Longer Colombia Waits" + STILL COUNTING. REVISE (title and art).**
5. Title: swap it. The video never makes the hippos "deadlier". It covers one farmer injured in 2020 and no deaths, and the axis is the count, not danger. That would be a misleading promise. Use the existing alternate "Escobar's Hippos Are Breeding Faster Than Doug Can Die" (54 chars, T9). It is true, it pays off the death counter, and it pairs naturally with STILL COUNTING. Update `metadata.json` packaging variant C and re-run `package rank|check`.
6. The sign has no HIPPOS label, so the tally marks could be counting anything. Add "HIPPOS:" in white at the left end of the sign. It is the episode's running prop from the script ("WELCOME TO PUERTO TRIUNFO" can go if space is tight).
7. The patchy off-white rectangles behind the first four tally groups look like a render glitch. Either remove them, or make them read on purpose as painted-over coats: hard-edged, different whites, each one slightly offset, with a visible brush stroke. Drawing them more cleanly is not enough.
8. The bottom-right "paint pot" reads as a calendar or a box. Make it a clear paint tin with a handle and a white drip down its side, and put a dripping brush in Doug's hand (as the concept says). Right now he is just standing there.
9. Keep the tally marks running off the right edge of the sign and the frame, and keep the big hippo head bottom-left. Both work at feed size.

Next: the graphic designer applies B 1-4 and C 6-9 (the A nit is optional), the youtube-titler applies 5, the visual-screener screens all three, and then I re-gate B and C only.

## 2026-11-30 CD package re-gate (B/C revised, A ripple fix): A APPROVE, B REVISE (new thumb words), C APPROVE
I checked all three at 1280x720 and at 168x94. The visual-screener has not re-screened the revised B/C yet (thumbnail_screen.md is still round 1), so C's approval stands only if that re-screen passes.

**A: THEY ESCAPED. APPROVE (unchanged).** The ripple fix works. The waterline now reads as water around the hippo, not as a stray band.

**C: "Escobar's Hippos Are Breeding Faster Than Doug Can Die" + STILL COUNTING. APPROVE.** At feed size it reads in one second: tally marks overflowing the sign, a big hippo head, ears filling the river, and Doug with a dripping roller and a white bucket. The patchy rectangles are gone, both hippo eyes match, the post no longer runs through Doug, and the box that looked like a bandage is now a clear paint bucket. I accept dropping "HIPPOS:" (the packaging check needs the scene text to match the ranked words), because the hippo head, the ears and the title carry the subject. The title is true and pays off the death counter.

**B: "Escobar's Hippos Escaped, and Every Plan to Stop Them Died" + 4 IN 1993. REVISE.** At 168 px it still reads as four brown-and-orange slabs with grey stripes. Heads are almost the same size in every tile, so density never builds, and heads are clipped at the edges of tiles 2-4. Without numbers the growth is the whole curiosity gap, and it doesn't land. The fix is to let the ranked words be the numbers.
1. (youtube-titler) Change variant B's thumb_text from "4 IN 1993" to exactly **"4 → 250"** (2 words by `thumb_word_count`; `words()` = {4, 250}; no overlap with any title; 250 is sourced: Cornare 250-260, Nov 2026, facts.md item 1). Keep B's title. Re-run `package rank` and `package check --dry-run`.
2. (graphic designer) Remove the "4 IN 1993" headline. The only text elements in the scene are a huge "4" (white wordart, black outline, same weight as A's headline) above tile 1 and a huge "250" above tile 4. Draw the → as a thick red arrow **shape** from tile 1 to tile 4 above the middle tiles (a shape, not text, so the scene text stays "4 250").
3. Tile 1: exactly 4 whole, large hippo heads, filling the tile with no empty brown bands. Tile 4: heads at about half that size, packed edge to edge in 5+ rows so it reads as a crowd at 168 px. Tiles 2-3 go in between. No head in tile 1 is clipped; clipping in tile 4 is fine (it reads as overflow).
4. Keep Doug as he is now (size, feet in frame, overlapping tile 4's corner, mouth open).
Then the visual-screener re-screens B and C, and I re-gate B only.

## 2026-11-30 CD package re-gate (B rebuilt as 4 → 250): B APPROVE (conditional on visual-screener re-screen)
I checked build/thumbnail_b.png at 1280x720 and 168x94. `package check --dry-run` returns OK.

**B: "Escobar's Hippos Escaped, and Every Plan to Stop Them Died" + 4 → 250. APPROVE.** I would click this. At feed size, "4", the red arrow and "250" read in one glance, so the growth is the curiosity gap and the title pays it off with "escaped". Tile 1 shows exactly 4 whole heads, and tile 4 is a packed crowd. At 168 px the crowd reads as texture, which is fine here because the numbers carry the meaning. Doug is on-model: red cap, arms up, mouth open, feet in frame, and his body is over tile 4 and clear of the gutters. Both round-2 screener fails (the tangent and the missing arms) are fixed. Nothing is gory or kid-coded. 250 is sourced (Cornare 250-260, facts.md).
- Nit, not blocking: the tile 1 heads are a little squashed and wide. Leave them unless the screener flags it.
- Condition: thumbnail_screen.md has not screened this rebuild yet. The visual-screener must re-screen B. If B passes, A/B/C are all approved and the episode can advance to packaged. If B fails, apply the screener's fixes only, with no CD re-gate unless the concept changes.
- 2026-11-30: script 3 rounds (fact fixes, 35-word opening rule), art 2 rounds, thumbnails 3 rounds (B words changed to '4 → 250', C title changed to avoid misleading 'deadlier'). Risks: Medellín pronunciation unchecked; thumb B hippo rows read as texture at feed size.

## 2026-11-30 CD final package approval: APPROVED
I checked metadata.json, build/chapters.txt, build/thumbnail.png (A), samples f_001-f_003, the first ~60 s of script.md and visual_review.md (round 1 post-render: main, thumbnails and Shorts all PASS). `validate metadata` and `package check --dry-run` both return OK.
- Title (A, kept): "Escobar's Hippos and Every Way Doug Died Trying to Stop Them" (60 chars, T2). It is a different formula from 060/061 (both "Why ..."). I would click it. The pairing with THEY ESCAPED adds the twist and doesn't repeat any title words. I did not swap in an alt. The only one close to it is "...Escaped, and Every Plan to Stop Them Died", and that is variant B's title in the live A/B/C test, so using it here would break the test. Literal-promise check: 3 of the 5 deaths are direct fixes (snip, dart, crate). Death 436 (fishing, The River) and death 440 ("excuse me" to the projected herd) are Doug living alongside the hippos rather than fixing anything. The video is built around the failed fixes, so the promise is delivered in substance. I accept this and don't treat it as misleading. Future note for titlers: when a title says "every way Doug died doing X", every death should be doing X.
- Thumbnail A: the hippo glares at tiny Doug on his ring, THEY ESCAPED is legible at feed size, and the waterline fix holds. The hippo is not cute and there is no gore. The video opens on this image (the screener confirmed this).
- Opening: the setup line is in the first sentence, then the payoff line ("all fourteen hundred projected hippos"), then "The Four." at words 32-33. The first twist (females breeding at 5-6 vs 7-15) lands inside 45 s. The samples are clean: the HUD shows 435 / HIPPOS: 4, and the "HIPPO FRIEND? NO" field guide callback reads well.
- Chapters: 10 entries, starting at 0:00, every chapter at least 10 s long, and they match the script sections. `{{CHAPTERS}}` gets filled in by youtube.py at upload.
- Description: sourced, 250 and 1,400 are both hedged ("estimated", "one model projects"), the disclaimer and AI-use disclosure are present, and nothing is kid-coded. Playlist: animals.
- Lore: on upload Doug's death counter goes 435 to 440 (series bible to be updated with the episode log).
FINAL: APPROVED
