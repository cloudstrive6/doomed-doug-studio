# 062 Escobar's hippos: script review (draft 2)

Script screener, 2026-11-30. This re-screen checks draft 2 against the draft 1 review: fixes F1-F4, V1, V2 and the TTS note.
I re-opened the sources behind every changed claim: MinAmbiente 14 Apr 2023, Mongabay 17 Apr 2026, Smithsonian 2020 and NSGLC.
The 20 unchanged verified claims from draft 1 still stand. Together with these, more than 10 claims have been checked against sources.

**VERDICT: FAIL** (1 item: writer rule 2 / retention opening. "The Four." ends at word 36, and the limit is word 35. It is a one-word fix. All fact fixes pass.)

## Scores
| Check | Result |
|---|---|
| 1. Facts | Pass. Zero errors; F1-F4 all resolved |
| 2. Opening (retention) | **8/10**, but **FAIL item O1** (rule 2, word 35) |
| 3. Structure and pacing | 8/10, pass |
| 4. Voice and humour | 8/10, pass (V1 and V2 resolved) |
| 5. TTS readiness | Pass. The Medellín pronunciation has been added |
| 6. Policy | Pass. No items |
| 7. Length | Pass. 2,005 spoken words, about 10.3 min; items 201-254 words |

## Fix verification
| Fix | Status | Evidence |
|---|---|---|
| F1. 2022 count | **Fixed** | "A government count published the next year found at least one hundred and sixty-nine." The MinAmbiente page, dated 14 Apr 2023, says 169 individuals were recorded, with a minimum of 181, so "at least 169" is accurate. The Star row has been removed. The sign stays at ABOUT 170, which is still monotonic. |
| F2. Ohio court | **Fixed** | Now the court grants permission to question two experts. NSGLC confirms the court granted a section 1782 motion to depose two experts in nonsurgical sterilization and made no interested-person finding. The "They had not." beat still works. |
| F3. Shops and motorbikes | **Fixed** | The spoken detail is cut. The motorbike is kept only in the stage direction (line 72), which is allowed. |
| F4a. "measurable, but not dramatic" | **Fixed** | The row now cites Smithsonian 2020, where Shurin is quoted to National Geographic. Confirmed. |
| F4b. "seriously" | **Fixed** | Dropped from both the line and the card ("A FARMER HURT"). |
| F4c. Euthanasia and "cruel" | **Fixed** | The script now says "announced a plan to put down about eighty". Mongabay confirms about 80 and does not use "last resort". "Some activists oppose it" matches Scientific American's "divided reactions". |
| V1. "where a vet would like them" | **Fixed** | Removed. The anatomy is now a plain statement. |
| V2. $50k vs $10k | **Fixed** | "far below the earlier fifty thousand" reconciles the two figures, and facts.md has a row for it. That sentence is now 35 words, exactly at the rule 9 cap, with nothing to spare. |
| TTS. Medellín | **Fixed** | "meh-deh-YEEN" is in the pronunciation note. |

Rule 9 still passes. The longest sentence is 35 words, the average is about 14.4 words, and Flesch is 67.3. Rule 13 marker rotation and the rule 3 and 4 beats are unchanged and still pass.

## O1. The 35-word rule: FAIL
Count, with hyphenated numbers counted as one word, as textstat does:
"In nineteen ninety-three ... nobody has stopped them since." = words 1-19.
"By the end, Doug wades in with **all** fourteen hundred they are projected to become." = words 20-34.
"**The** (35) **Four.** (36)"

Rule 2 says the first item name "must appear within the first 35 words", and the brief says "'The Four.' by word 35". This name is two words long and ends at word 36, so it is not within the first 35 words. The gate is a hard count, so a name that straddles the limit does not pass. Draft 1 had it at 34-35, which passed.
The cause is the word "all". I suggested adding it as an optional polish in the draft 1 review. That suggestion was my mistake, because it pushed the opening over the gate.

## Required fixes
1. **O1 (rule 2).** Line: "By the end, Doug wades in with all fourteen hundred they are projected to become." Delete "all", which puts "The Four." back at words 34-35. Any other single-word trim before item 1 also works. Then update the trailer comment to say words 34-35 and give the new first twist position (about 117).

Nothing else needs to change. If the only change is O1, a re-screen only needs to confirm the word count.
