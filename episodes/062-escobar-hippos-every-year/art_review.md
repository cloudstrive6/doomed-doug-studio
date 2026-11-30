# 062-escobar-hippos-every-year: art review, new assets (art director, 2026-11-30)

**Verdict: PASS for the assets.** All 20 drawings are APPROVED, one after an AD fix (`manatee_costume`). **Keyframes stay
blocked** until the director fixes D1 (`judge_bench` is missing) and D2/D3 below.

How I checked it: I read the illustrator's context sheet and the raw sheets, ran `keyframes` on s007 s013 s017 s032 s046 s055
s072 s074 s090 s093 s094 s099 s100 s113 s152 s172, and made scratch renders of the court (witness box at 0.8, tie and glasses
flipped at 0.55, calf at 0.12 and 0.25), the s172 crowd (waterline_front at 0.05 to 0.45 on a dusk swamp) and s096/s017 variants.

## Per asset

| # | Asset | Verdict | Notes |
|---|---|---|---|
| 1 | `colombia_magdalena_map` | APPROVE | Matches the world_map style, no labels, the river passes the ranch dot (s046). |
| 2 | `hacienda_gate` | APPROVE | The sign is blank, no Escobar imagery, and it reads in daylight. |
| 3 | `ranch_fence` | APPROVE | The pale mended rail reads. |
| 4 | `street_lamp` | APPROVE | The glow reads on night blue (s032). |
| 5 | `hippo_calf` | APPROVE | Hippo-family colours, mean brow, closed mouth, not cute. Reads as a calf next to the adult at 0.12-0.25 and in s013/s055. Small use only, as the CD asked. |
| 6 | `antillean_manatee` | APPROVE | Rounded paddle tail (not a dugong), bristly muzzle down to the grass. |
| 7 | `hippo_waterline_front` | APPROVE | Ears, eye bumps and nostril ridge read at 0.2 and up. The 0.05-0.13 rows are grey bumps, which is right for the horizon. The eyes stay blank and mean, not cute. |
| 8 | `hippo_witness_box` | APPROVE | A heavy, real hippo, too big for the box (the body hump over the rail is the joke), small mean eye, mouth shut. No mascot read. Without the courtroom the box alone reads a little like a sideboard, so the "court" read relies on `judge_bench` and the room (see D1). |
| 9 | `hippo_witness_box_asleep` | APPROVE | The eye is a shut curve, the ear is folded back and the head droops. It is clearly the same drawing. |
| 10 | `hospital_curtain` | APPROVE | No silhouette, and the hem is scalloped. |
| 11 | `hospital_curtain_bulge` | APPROVE | The round push-out, lifted hem and splayed poles read as "something big behind it". Nothing anatomical, no shape behind the curtain, so it stays inside the no-surgery condition. |
| 12 | `hippo_crate` | APPROVE | THIS WAY UP is legible and the lid sliver at -436 can hold the cap. |
| 13 | `hippo_crate_open` | APPROVE | Padding and straw read, and it is empty. |
| 14 | `dripping_tap` | APPROVE | |
| 15 | `claw_hammer` | APPROVE (asset) | The drawing is fine. Its placement in s017 is a composition fix (D2). |
| 16 | `paint_roller` | APPROVE | |
| 17 | `vet_dart_tube` | APPROVE | Crude tier, on Doug's line weight, `auto_ink`. The tube rests behind her head and points up and back at about 57 degrees, never forward, so it meets the CD condition. At 0.6 it reads as a carried tube, not a weapon being aimed. |
| 18 | `scrubs_top` | APPROVE | Face and cap are clear when flipped at 0.6 (s072/s074). |
| 19 | `tie_and_glasses` | APPROVE (AD sign-off given) | Flipped at 0.55, the clear lenses show the eyes and brows, and the cap and face are untouched. Doug stays on-model. |
| 20 | `manatee_costume` | APPROVE after AD fix | **Fixed by AD:** the tail paddle used to float under the body with a visible gap and read as a rock. The peduncle (element 0) was drawn first and hidden. It is now drawn after the tail and before the body, widened to x ±44, so the tail joins the tube. Bbox is unchanged (y +232 max). The arm problem is a pose issue, see D3. |

## Required fixes (route: director)

1. **D1 (blocker): `judge_bench` does not exist.** It is placed in s052, s119, s120, s121, s126 and s132-s135
   (`COURT` and the s119 line in the generator), but it is not in `asset_requests.md` and not in the library, so `keyframes`
   crashes on those shots. Either add a request for the illustrator (judge's raised wooden bench, front panel, gavel block,
   no figure or a crude-tier judge, anchor bottom-centre) or swap to an existing asset. I will review it when it is drawn.
2. **D2: s017 `claw_hammer`.** At `rotate: 0` the head overlaps the `sun_hat` brim. Add `"rotate": 25` (tested: the head clears
   the hat and the hand stays on the grip). Optional: move Doug about 40 px right so his hat stops covering the right end of
   the freshly mended rail, which is the joke of the shot.
3. **D3: s093-s096 manatee costume.** The `float` pose's raised arms stick out of the collar as two black stalks beside the
   head. Use `"pose": "stand"` for those four Doug elements (tested on s096: the arms hide inside the tube, and the flipper
   paddles read as his arms). Keep the costume at the same x/y/scale.

The illustrator does not need to redraw anything. Context-sheet previews still show the old costume tail. Re-run
`asset-preview manatee_costume` if a fresh sheet is wanted.

---

# Keyframe review (art director, 2026-11-30)

**Verdict: FAIL (composition only, nothing for the illustrator to redraw).** I reviewed all 15 contact sheets (s001-s178 + endslate) and opened
s085, s112 and s151 at full size. I also checked the shotlist geometry for the background strip (fix K1).

**What passes:**
- **Doug is on-model in every shot.** The red cap is visible everywhere, including the ghost shots (s041, s076, s117, s157, s173-s177),
  the scrubs (s072-s074), the costume (s093-s096), the tie and glasses (s132-s135) and the bare-cap deaths (s040, s075, s156, s172).
  He auto-inks white on night backgrounds (s030, s032, s085).
- **No gore.** All six deaths are offscreen (black card + cap, crate + cap, ghost). The Pepe shooting (s048-s049) and the cull
  (s148-s149) are sober grey text cards with no gun, body or blood. The surgery stays behind the curtain. s067 is a flat 3-layer
  diagram. s069 is a plain silhouette with a "?", with no anatomy shown. The red paint drip on the HUD sign is paint (s160 hand),
  not blood.
- **No drug imagery.** No Escobar likeness, cash piles, powder, guns or cartel signs. The gate sign stays blank. The s032 motorbike is neutral.
- **Style is consistent with the bible:** two tiers (crude Doug, shaded hippos/manatees), chapter caption bars, the persistent
  DOUG DEATHS and PUERTO TRIUNFO HUD, the dusk bookend (s003 and s169-s171) and the cream diagram cards. The underwater lake
  palette (s090-s096) stays consistent.

## Required keyframe fixes (route: director)

1. **K1 (blocker): there is an unpainted white strip between the sky bands (end y 640) and the ground rect (starts y 820).** At night
   it shows as a glaring white band (s112), and at dusk it reads as snow behind the theme-park lake (s173-s175). Fix: extend the
   last `bands` entry to `y1: 820` in the same colour (day `#d9f1ff`, dusk `#f8d8a0`, night `#2c3a62`). Affected shots:
   s007 s008 s009 s033 s034 s054 s112 s131 s137 s138 s144 s145 s147 s150 s151 s152 s153 s154 s155 s157 s173 s174 s175
   (s032 and s071 are already covered by the road, so leave them).
2. **K2 (blocker): in s151 the right-hand speech bubble sits behind the HUD,** so only its tail shows. Move that `speech` to about
   x 1450, y 420 (below y 320, the HUD bottom) with the tail toward the scientist.
3. **K3: the s060-s066 curtain composition repeats.** s060, s061, s062, s064, s065 and s066 use the same curtain-left / clock /
   Doug-right layout (6 of 7 shots), and s070, s072, s073, s074 and s076 bring it back again. Keep it for s060, s066, s070 and
   s072-s076 (the payoff). Re-lay s061, s062 and s064 as different shots:
   - s061: a cream diagram card with `$50,000+` large and a single hippo icon. No curtain.
   - s062: merge into s061 or show a price-tag close-up.
   - s064: put the scientist at a field desk outdoors (pond background), not beside the curtain.
4. **K4: s062 overlap.** The "WHEN IT GOES RIGHT" wordart (y 810) collides with the `$50,000+` label (y 900). If s062 survives K3,
   move the wordart to y 140 (sky) or drop the label.
5. **K5: identical grey cards back to back (s088/s089, s148/s149, and s048/s049).** Each pair reads as one held frame with a
   subtitle appended. Keep the second card of each pair. Make the first one a picture: s088 = a farmer silhouette by a field
   fence with a warning triangle, s148 = a clipboard "PLAN 2026" with "~80" and no weapons, s048 = a map with a tracking dotted line
   over 3 days.
6. **K6: s055-s057 are three near-identical frames** (Doug + placard left, reeds right). Keep s055. For s056, cut wider or follow
   the hippos into the reeds with Doug small behind them. For s057, make it a close-up of Doug with the sign drooping.
7. **K7: the "PLEASE GO HOME" placard text spills past the board edges** in s055-s057 (size 22 on a 0.55 placard). Use two lines
   ("PLEASE" / "GO HOME") at size 20, or scale the placard to 0.7.
8. **K8: the vet stands in the pond** in s099, s100 and s104 (`vet_dart_tube` at x 460, y 900 sits on the pond's lower rim). Move her
   onto the grass at x 960 for s099/s104 and at x 300, y 960 in front of the pond for s100. The hippo line already starts at x 800.
9. **K9: in s018 Doug's head is inside the Africa map** (map at 1480/640, Doug at 1540/932). Move Doug to x 1720 or the map to y 540.
10. **K10: in s138 the "THE CRATE" title clips the top of the crate.** Move the title to y 300 or lower the truck by 60 px.
11. **K11 (nit): placards hide the protesters' heads** (s052, s150, s151). Offset the placard about 60 px to the side so the
    head shows above or beside it. Headless figures read oddly at phone size.
12. **K12 (nit): label overlaps.** In s007 the "FROM A ZOO IN THE USA, 1981" label crosses the gate pillar, so move it to y 440. In
    s175 the "STILL COUNTING" label overlaps the left pillar, so move it to x 230. In s123 the "?" overlaps the centre newspaper,
    so move it to x 1250.
13. **K13 (nit): in s128 the `journal_paper` figure looks like a lizard or fish under INVASIVE SPECIES.** Overlay a small `hippo`
    (scale 0.15) on the figure box so the headline is about hippos.

**Not mine:** s001 is "(thumbnail pending)". That belongs to the graphic designer at the packaging stage.

Re-run `keyframes` on the touched shots after the fixes and I will re-check. K1, K2, K3 and K5 must be fixed before art_approved.

---

## Keyframe review, round 2 (2026-11-30): **PASS**

I re-checked the shots changed in 8fcf8309 at full keyframe size (build/keyframes): s002 s007 s008 s018 s021 s033 s048 s049 s052-s057
s060-s066 s082 s086 s088 s089 s099 s100 s104 s112 s123 s128 s131 s133 s134 s138 s144 s148-s155 s157 s160 s173-s175.

- **K1 fixed.** The sky now runs to the ground in day, night (s112) and dusk (s173-s175). There is no white strip.
- **K2 fixed.** In s151 the "NOT ENOUGH!" bubble sits below the HUD and its tail points to the scientist.
- **K3 fixed.** s061 is a cream `$50,000+` card with a hippo, s062 is a price-tag close-up, s063 is the pond, and s064 is a field desk.
  The curtain set is now limited to s060, s065 and s066.
- **K4 fixed.** In s062 the wordart and the tag no longer collide.
- **K5 fixed.** s048 is a 3-day tracking map, s088 is a farmer, fence and warning triangle, and s148 is a PLAN 2026 / ~80 clipboard.
  Each one is a different picture from the grey card after it.
- **K6 and K7 fixed.** s055, s056 and s057 are now a mid shot, a wide follow and a close-up. The two-line placard fits the board.
- **K8 fixed.** The vet stands on the grass in s099, s100 and s104. **K9 fixed:** in s018 Doug is clear of the map. **K10 fixed:** the s138 title is clear of the crate.
- **K11 fixed.** The protesters' heads are visible in s052, s150 and s151. **K12 and K13 fixed** (s123 "?", s175 label, s128 hippo photo).
- Doug is on-model with his cap in every shot I checked, including the new s157 ghost and the s160 repaint. There is no gore.

Optional nits (do not block):
1. In s007 the "FROM A ZOO IN THE USA, 1981" label still sits on the gate arch. It reads fine, but it could go up to y 380.
2. In s056 Doug's distant placard is blank. Fine at that scale; it could carry "PLEASE" if the director touches the shot again.
3. In s002 Doug stands behind the fence rails, which partly cross his body. Acceptable.
