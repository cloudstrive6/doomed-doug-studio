# 062-escobar-hippos-every-year: asset requests (director, 2026-11-30)

**21 new drawings.** The shotlist already places them by name, so please keep the **anchor, bounding box and key points**
given here. The generator (`episodes/062-escobar-hippos-every-year/build/gen_shotlist.py`, git-ignored scratch) places Doug,
the cap, worn props and labels relative to them. If a key point moves, note the real value under the request and I will
re-run the generator. Everything **faces right** unless noted (the shotlist flips). House style: detailed tier for animals,
props and places (thick 5-6 outlines, flat fills, interior shading); crude tier (Doug's line weight, `auto_ink`) for humans.

**CD conditions for this episode (brief section 7):**
- **Hippos are heavy, blank-eyed, never cute**: no smiles, no pink, no big sparkly eyes, no 013 yawn. Reuse the `hippo`
  family colours (#8a7f8f body, #6f6474 back, #a89ca8 belly) and its small mean eye under a heavy brow.
- **No drugs, money, guns or Escobar imagery anywhere**: no portrait, no house, no plane on the gate.
- **No surgery, incisions or anatomy**: the Snip is a curtain, a clock and a clipboard only.
- **The dart tube is never aimed**: it rests on the vet's shoulder, pointing up and back.
- **The calf is only ever drawn small and far away** (no baby-hippo close-ups).

**Art-director approval needed before keyframes:** `tie_and_glasses` and `scrubs_top` (worn over Doug: face and red cap stay
fully visible), `manatee_costume`, `hippo_witness_box` / `_asleep` (must read as a heavy real hippo, not a cartoon mascot),
`hippo_calf`, and the episode device below.

**Episode device (no drawing): HIPPOS sign.** Primitives in the shotlist, under the death counter: green road-sign board
`rect` x 1345-1835, y 212-298, fill `#2f6b3e`, 4 px white frame; white bold "WELCOME TO PUERTO TRIUNFO" size 21 at (1590,232);
white "HIPPOS:" size 26 at (1440,272); the number sits on a painted-over patch `rect` x 1510-1822, y 254-292 in a slightly
different white per item (`PATCH` in the generator) with dark text size 27. Each chapter card paints the new patch at appear 0.5
(0.6 at the boss). Values: 4 (opener, item 1), ABOUT 16 (2, 3), ABOUT 40 (4), ABOUT 80 (5), ABOUT 90 (6), ABOUT 170 (7),
ABOUT 250 (8), **ABOUT 1,400?** in red (9 to the end) with a red drip running off the right edge and down to y 330.
The reserved HUD zone is therefore x 1300-1860, y 110-335; no wordart, title or creature enters it (checked).
s159/s160 show a big in-scene copy of the sign (x 260-1260, y 340-620, posts to the ground at y 900); the narrator's
`narrator_hand_pencil` (scale 1.0, tip at (1150,560), sleeve off the right edge below the HUD) writes "ABOUT 1,400?" and the red
runs down the right post.

**Other notes for the art director / CD (please log in decisions.md):**
- Death beats are all cut-aways: s040 (empty deckchair + floating cap on black), s075 (cap hanging on the curtain rail on black),
  s116 (off-screen "PFFT" on black), s156 (crate rocked 4 degrees, cap on top, dark frame), s172 (a thousand ears turn to face
  Doug, cut to black at 0.35 with the cap). Ghost Doug floats on the follow-up shots (s041, s076, s117, s157, s173-s178).
  No `on_back` bodies anywhere.
- One cap per frame: survival beats keep the cap on Doug (the brief's "cap on the fence post / sign / bench" ideas are only used
  after deaths: cap by the deckchair s040-s041, curtain rail s075, numbered hippo "4" s117, crate top s156-s157, gate post s175).
- Field guide: 013 HIPPO page with red NO (s018), the new HIPPO (COLOMBIA) page stapled over it (s019, library `staple`), NO stamp
  at the first death (s041), pencilled grey "MAYBE" at item 7 (s134). STILL COUNTING sticky note at the close (s175, primitives).
- Sober grey cards `#5f6366`, no Doug, no counter: s049-s050 (Pepe, JUNE 2009), s088-s089 (farmer hurt, 2020), s148-s149
  (euthanasia plan, 2026). Nothing about Pepe's death or the cull is drawn.
- s001 is `scene_ref: thumbnail`: `thumbnail.json` is the graphic designer's (not yet written; validate flags it until then).

---

## Places and maps

### `colombia_magdalena_map`: s011 s022 s025 s028 s029 s036 s046 s047 s084 s162
Colombia in the `world_map` / `south_america_map` style: flat green land, dark green outline, light-blue sea (Caribbean at the top,
Pacific at the left) with white wave ticks, black frame, **no labels**. Neighbouring countries in a paler grey-green. The
**Magdalena River** drawn bold in blue (#1f5fa8, ~8 units) from its source in the south up to the Caribbean, plus a few thin
tributaries. **Anchor centre, frame 900x1000 (x -450..450, y -500..500).** Projection (please keep exactly, the shotlist puts the
ranch dot, hippo icons and arrows by lat/lon): **x = (lon + 73.0) * 60, y = -(lat - 4.3) * 60**. Key points: Hacienda Nápoles /
Puerto Triunfo (5.93 N, 74.72 W) = (-103, -98); Puerto Berrío (6.49, -74.40) = (-84, -131); Barrancabermeja (7.07, -73.85) =
(-51, -166); Magdalena mouth at Barranquilla (11.0, -74.8) = (-108, -402); source (1.9, -76.6) = (-216, +144). The river must
pass close to Puerto Triunfo, Puerto Berrío and Barrancabermeja. Used at scale 0.84 centred (640,590) and 0.62.


**DONE** (illustrator, 2026-11-30): `assets/library/colombia_magdalena_map.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). Projection kept exactly. The river passes Puerto Triunfo at (-98,-98), 5 px east of the town dot. Leticia is clipped by the frame bottom.
### `hacienda_gate`: s007 s008 s009 s173 s174 s175
A generic ranch / private-zoo entrance gate: two thick whitewashed pillars with small pitched caps, a plain white arch between them
with a **blank** cream sign panel (no text, no plane, no logo), and two black iron gate leaves **swung fully open** inward. A strip
of gravel path runs through it. Anchor **bottom-centre** (pillar feet on y=0), bbox x -450..450, y -600..0. Key point: **right pillar
cap top at (+400, -400)** (the cap hangs there in s175). Used at scale 0.9-1.0. Reads in daylight and at dusk.


**DONE** (illustrator, 2026-11-30): `assets/library/hacienda_gate.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). The right pillar cap top is at (+400,-400). The sign panel is blank (y -596..-512). The cap overhang reaches x +-452.
### `ranch_fence`: s002 s017 s020 s021
Wooden post-and-rail ranch fence section, front view: five weathered grey-brown posts, three horizontal rails, **one freshly mended
rail** in pale new wood with two shiny nail heads (Doug just fixed it). Anchor bottom-centre, bbox x -550..550, y -300..0. Doug stands
in front of it (feet about 100 below its base in s017).


**DONE** (illustrator, 2026-11-30): `assets/library/ranch_fence.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). The mended rail is the middle row between posts 3 and 4: x -10..+250, y -178..-142.
### `street_lamp`: s032
Small-town street lamp: thin dark grey pole, curved arm, lamp head with a warm yellow glowing bulb and a soft `#fff3b0` spray glow.
Reads on a night sky `#16244a`. Anchor bottom-centre, bbox x -90..90, y -620..0. Used at scale 0.9.


**DONE** (illustrator, 2026-11-30): `assets/library/street_lamp.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). The bulb is at about (+52,-552). The glow spray reaches x +150.
## Animals

### `hippo_calf`: s013 s046 s055 s056 s058
Hippo calf, side view facing right: the `hippo` drawing's proportions made younger (shorter muzzle, rounder body, short legs),
same colours, small dark eye under a brow, mouth closed, **not cute** (no big eyes, no smile, no pink). Anchor bottom-centre,
bbox x -180..180, y -170..0 (so at the same scale it is half the adult). Only used small (0.09-0.5).


**DONE** (illustrator, 2026-11-30): `assets/library/hippo_calf.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). Bbox x -165..+180, y -178..0 (ear tip 8 above the requested -170).
### `antillean_manatee`: s090 s091 s092 s096
Antillean (West Indian) manatee grazing underwater, side view facing right: grey-brown #7d7a72 wrinkled torpedo body with sparse
whisker dots, small round head with a big bristly squared muzzle bent down to the seagrass, tiny eye, two paddle flippers,
**rounded paddle tail** (not forked, not a dugong). Interior shading, darker back. Anchor centre, bbox x -360..360, y -130..130.


**DONE** (illustrator, 2026-11-30): `assets/library/antillean_manatee.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). Bbox x -362..+330, y -116..+136 (seagrass blades at the mouth reach +136).
### `hippo_waterline_front`: s172 (crowd, ~120 copies)
The `hippo_waterline` head seen **from the front**, as if it just turned to face the viewer: two ears up, two eye bumps with small
dark eyes (looking straight at the viewer), the broad nostril ridge, pale ripple ring at y=0, dark shape under the surface. Anchor
centre on the waterline, bbox x -130..130, y -80..+20, **same footprint as `hippo_waterline`** so a row swaps cleanly. Must read
at scale 0.05-0.5 (the crowd to the horizon).


**DONE** (illustrator, 2026-11-30): `assets/library/hippo_waterline_front.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). Same footprint as `hippo_waterline`. At 0.05-0.1 it reads as a row of grey bumps; the eyes only show from about 0.3 up.
### `hippo_witness_box` and `hippo_witness_box_asleep`: s132 / s133 s134 s135
A wooden courtroom witness box (brown panelled front, rail on top) with an adult hippo **sitting upright** in it facing right,
head and shoulders and front legs resting on the rail, small mean eye open, mouth closed. The asleep version: eyes shut (curved
line), head drooped slightly, ears folded. Same drawing otherwise. Anchor bottom-centre (box base on the floor), bbox x -300..300,
y -560..0. Used at scale 0.8 at (400,750); keep the ears below local y -540.


**DONE** (illustrator, 2026-11-30): `assets/library/hippo_witness_box.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). Also `assets/library/hippo_witness_box_asleep.json`. Ear tip y -540. The box front is x -250..+250 with a 3/4 side face to +300. The chin rests at y -338 on the rail (rail top -330). In the asleep version the head droops 10 degrees, the eye is shut and the ear is folded back.
## Props

### `hospital_curtain`: s060 s061 s062 s064 s065 s066 s070 s072 s073 s076 s097
Hospital cubicle curtain on a mobile frame: thin grey metal rail at the top on two poles with wheeled feet, pale teal `#9fd3c7`
curtain hanging in folds almost to the floor (vertical fold shading, scalloped bottom hem), **nothing visible behind it** (no
silhouette, no legs). Anchor bottom-centre (wheels on y=0), bbox x -350..350, y -620..0; rail top at y -610.


**DONE** (illustrator, 2026-11-30): `assets/library/hospital_curtain.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). Rail top -612, wheels on y=0, feet out to x +-368.
### `hospital_curtain_bulge`: s074
The same curtain with **one big rounded bulge** pushed out toward the viewer in the middle (the folds stretched over it), the
bottom hem lifted on one side and the poles leaning slightly. Nothing visible behind it. Same anchor and bbox.


**DONE** (illustrator, 2026-11-30): `assets/library/hospital_curtain_bulge.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). The bulge is centred about (+20,-330). The right hem is lifted to y -160. The poles splay out to about x +-394 at the feet.
### `hippo_crate`: s136 s138 s144 s147 s154 s155 s156 s157
Giant reinforced wooden transport crate: heavy planks, steel corner brackets, diagonal braces, big bolts, small air holes in a row
near the top, stencilled black **THIS WAY UP** with two up arrows on the front. Closed. Anchor bottom-centre, bbox x -350..350,
y -420..0 (top at -420: the cap sits there).


**DONE** (illustrator, 2026-11-30): `assets/library/hippo_crate.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). Front top is -420; a 16-unit lid sliver goes up to -436, so a cap can sit at -436.
### `hippo_crate_open`: s152 s153
The same crate with the **front door slid up** (portcullis style, held at the top) showing a dark interior with thick grey quilted
padding on the walls and a little straw on the floor. Empty. Same anchor and bbox; door opening about x -250..250, y -360..0.


**DONE** (illustrator, 2026-11-30): `assets/library/hippo_crate_open.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). The opening is x -250..+250, y -360..0. The raised door bottom shows at y -420..-360.
### `dripping_tap`: s016
Old chrome wall tap (faucet) facing right, attached to a short pipe from the left, cross handle on top, a single blue water drop
falling from the spout, a second smaller drop below. Anchor centre, bbox x -200..200, y -150..150; spout tip at (+150, +40).


**DONE** (illustrator, 2026-11-30): `assets/library/dripping_tap.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). Spout tip (+150,+40). Drops at y +92 and +136.
### `claw_hammer`: s017
Ordinary claw hammer: wooden handle, grey steel head with a curved claw. Anchor = **grip** (bottom of the handle, in Doug's hand);
handle runs up and slightly right, head at about (+40, -170). Bbox about x -40..90, y -200..10.


**DONE** (illustrator, 2026-11-30): `assets/library/claw_hammer.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). Grip (0,0), head centre about (+40,-170). In s017 (thumbs_up at 0.6) the head sits about level with the cap brim; nudge it right if it overlaps.
### `paint_roller`: s112 s113
Paint roller with a white roller dripping a little white paint: grey wire frame, red plastic handle. Anchor = **grip** (handle end);
the frame runs up-right to the roller centred at about (+90, -110). Bbox x -20..140, y -150..10.


**DONE** (illustrator, 2026-11-30): `assets/library/paint_roller.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). The roller is centred at (+94,-111).
## Humans and worn props

### `vet_dart_tube`: s099 s100 s104 s113 s114 s115
Crude-tier woman vet (stick_man_plain proportions and line weight, no cap, short dark hair, khaki field shirt as a simple vest
shape, neutral face) with a **long grey dart tube resting on her shoulder, pointing up and back at about 45 degrees** behind her,
both hands on it. Never pointed forward. `auto_ink`. Anchor = feet (0,0), head top about -450, tube top end about (-220, -620).


**DONE** (illustrator, 2026-11-30): `assets/library/vet_dart_tube.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). The tube rests behind her head, top end (-220,-620), mouthpiece low in front at (+44,-214). It is steeper than 45 degrees (about 57) so it sits on the shoulder. auto_ink, checked on night blue.
### `scrubs_top`: s072 s073 s074
Teal `#2a9d8f` surgical scrubs top worn by Doug (vet_coat convention): short-sleeve tunic with a V-neck and one chest pocket with a
pen, no sleeves drawn past the shoulder so every arm pose works, hem at about the hips. Anchor = Doug's hips at scale 1; neck point
(0,-150). Used flipped (Doug faces left) at scale 0.6. Head and cap fully visible.


**DONE** (illustrator, 2026-11-30): `assets/library/scrubs_top.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). Checked flipped at 0.6 with stand and arms_up. Head and cap are clear.
### `tie_and_glasses`: s132 s133 s134 s135
Worn prop: a red-and-navy striped necktie from the neck point (0,-150) down to about y -40, plus small round black-framed reading
glasses with **clear lenses** sitting on Doug's eyes so the eyes and brows still show. Anchor = Doug's hips at scale 1. Used flipped
at scale 0.55 with `stand`. Needs the art director's sign-off (worn on the face).


**DONE** (illustrator, 2026-11-30): `assets/library/tie_and_glasses.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). Lens centres (4,-220) and (42,-220), r 19, clear. Checked flipped at 0.55. Needs the AD sign-off.
### `manatee_costume`: s093 s094 s095 s096
Grey manatee costume for Doug in the `float` pose: a padded grey-brown body tube from the neck down with two small flipper paddles
at the sides and the rounded paddle tail at the bottom, seam and zipper line, **head, face and red cap fully outside the collar**.
Anchor = Doug's hips at scale 1 (same x/y/scale as the `doug` element), bbox about x -130..130, y -150..+230. Doug floats at the
swamp waterline (y 440) with hips at y 470, so the costume's lower half sits under water.


**DONE** (illustrator, 2026-11-30): `assets/library/manatee_costume.json`. Preview: `assets/previews/062-escobar-hippos-every-year-assets.png` (context sheet; raw `asset-preview` sheets `-assets-1.png`, `-assets-2.png`). Collar y -150..-124, below the chin. In the float pose Doug's arms come out above the flipper paddles. The tail is a round paddle tilted to the right, y +140..+232.### `judge_bench`: s052 s119 s120 s121 s126 s132 s133 s134 s135
(Added after art review D1.) Raised wooden courtroom judge's bench, front view, no people. Anchor bottom-centre on the floor. Used at
(760,750) scale 1.0 in the courtroom and at (1450,760) scale 0.55 in s052.


**DONE** (illustrator, 2026-11-30): `assets/library/judge_bench.json`. Preview: `assets/previews/062-escobar-hippos-every-year-judge_bench.png` (next to `hippo_witness_box`; the sheet crops the tops of both). Checked in keyframes s052, s119 and s132. It uses the same wood as the witness box: two recessed panels, a dark centre panel with a gold scales-of-justice seal, an overhanging top with a blank brass plate, a gavel on its block at top right, and an empty oxblood high-backed chair behind. Bbox x -280..+328, y -424..0. In s119 the "THE LAWYERS" title sits over the chair, as planned. In s132 the witness box overlaps the bench's left panel and reads as standing in front of it.
