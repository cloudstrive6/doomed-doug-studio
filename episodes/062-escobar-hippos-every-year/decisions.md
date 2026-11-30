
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
