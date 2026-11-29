## 2026-10-09 01:10 UTC — schedule gap Sat 10 Oct / Mon 12 Oct
Cause: 009 was scheduled for Sun 11 Oct 5:00 NZDT, leaving Sat 10 Oct empty; no episode queued for Mon 12 Oct.
Change: moved 009-every-prehistoric-ocean (wbBQSRcTLGU) publishAt 2026-10-10T16:00Z -> 2026-10-09T16:00Z (15 h of review window) via videos.update; metadata.json publish_at updated.
Verification: read back via videos.list, publishAt = 2026-10-09T16:00:00Z.
Remaining: Sun 11 Oct and Mon 12 Oct now open; production (need_episode) must supply the next episodes. Nothing needed from the owner.

## 2026-10-27 04:10 UTC — schedule gap (Wed 28 / Fri 30 Oct)
Cause: daily cadence outran production; only 3 long videos queued with gaps between them.
Changed: moved 025 (b85fECVktMA) to 2026-10-27T16:00Z (Wed 28 5AM NZDT), 026 (PZtxJTh4bUQ) to 2026-10-28T16:00Z, 027 (KCh-dKve4iM) to 2026-10-29T16:00Z, via videos.update and metadata.json. All read back correctly (about 12h+ review window for 025).
Verification: health now only flags Sat 31 Oct, which production (auto) must fill. Needs owner: none.

## 2026-11-08 UTC — production stuck (039-chimp-family-tree at idea, 50 h)
Cause: every produce.yml run since 2026-11-06 fails within ~1 min. Claude stages report "Credit balance is too low" (ANTHROPIC_API_KEY_BACKUP) and the subscription token reports "You've hit your weekly limit · resets 7pm (UTC)". Not a code bug; no agent can run.
Changed: nothing (re-dispatching now would only fail again; no quality gates touched). Episodes up to 038 are uploaded, the queue runs through Tue 10 Nov.
Verification: run 42502798789 log shows both is_error results.
Needs owner: top up Anthropic API credit (console billing) so the backup key works; subscription limit resets 19:00 UTC today, after which the next scheduled produce run should resume 039. If it doesn't, run `gh workflow run produce.yml`.

## 2026-11-09 06:02 UTC — produce failing: Claude credits/limit exhausted
- Cause: runs 42559498936 and 42564882471 failed at stage A. The API key reported "Credit balance is too low", and the subscription fallback reported "5-hour limit, resets 5:10am UTC". This was not a code bug.
- Change: no code changes. Re-dispatched produce.yml at 06:02 UTC, after the subscription limit reset.
- Verification: new run started. Check that it passes stage A.
- Needs owner: top up the Anthropic API credit (console.anthropic.com > Billing). Without it, production only has the subscription 5-hour limit and will keep failing whenever that is hit.

## 2026-11-28 22:00 UTC — produce failing: Google TTS 403 (061-tsavo-lions-bridge)
- Cause: runs 46168210448 and 46193901391 both failed in Stage B (`render --final`) at `studio/tts.py` with `HTTP 403 PERMISSION_DENIED "Permission denied on the service." ACCESS_DENIED` from texttospeech.googleapis.com. The GOOGLE_TTS_API_KEY secret is being rejected (API disabled, billing off, or key restriction/rotation). Not a code bug; Claude stages were fine. Earlier runs today succeeded.
- Change: none. I did not add silent/fallback narration (would ship a voiceless video and weaken quality). Queue is covered through Wed 2 Dec (060 scheduled), so there is ~4 days of runway; 061 is waiting at `packaged`.
- Needs owner: in Google Cloud Console check (1) "Cloud Text-to-Speech API" is enabled, (2) the project's billing account is active, (3) the key's API restrictions include Cloud Text-to-Speech API and have no IP/referrer restriction (GitHub runners use changing IPs). If the key was deleted, create a new one and update the GOOGLE_TTS_API_KEY repo secret. Then run `gh workflow run produce.yml`.

## 2026-11-29 06:02 UTC — Production failing: Google TTS 403
- Cause: all 4 recent produce runs (46168210448, 46193901391, 46198074582, 46227282000) fail in "Stage B" at `studio/tts.py` narration for 061-tsavo-lions-bridge (stuck at `packaged`): HTTP 403 PERMISSION_DENIED "Permission denied on the service" from Google Cloud Text-to-Speech. No code change in tts.py in the last 3 days, so it's the GOOGLE_TTS_API_KEY / GCP project, not the pipeline.
- Changed: nothing (credentials/billing are owner-only).
- Needs owner: in Google Cloud console, for the project that owns the GOOGLE_TTS_API_KEY secret, check that the Cloud Text-to-Speech API is enabled, billing is active, and the key's API restrictions allow texttospeech.googleapis.com. If the key was replaced, update the GOOGLE_TTS_API_KEY repo secret. Then run `gh workflow run produce.yml`. 061 resumes from `packaged`.
- Impact: uploads scheduled through Wed 2 Dec (060); episodes after that will have a schedule gap if not fixed.

## 2026-11-29 UTC — Production failing: Google TTS 403 (unchanged)
- Cause: same as the 06:02 entry. Latest run 46227282000 still fails at narration for 061-tsavo-lions-bridge with Google TTS HTTP 403 PERMISSION_DENIED. No code bug; no change made.
- Needs owner: enable Cloud Text-to-Speech API, check billing and the key's API/IP restrictions (or replace the GOOGLE_TTS_API_KEY secret), then `gh workflow run produce.yml`.
