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
