# Doomed Doug studio

> **Only the 2D toon What If format is made since 2026-12-01 (owner: "effective immediately - all scheduled old format
> will stay as is").** New episodes: `.github/workflows/whatif.yml`, `channel/whatif_bible.md`,
> `data/whatif_ideas.md`, `studio/whatif*.py`, `studio/toon*.py`. The MS Paint format described below is retired
> (`production.old_format: false` in `config/channel.yaml`): never start, resume or dispatch an old-format episode or a
> new marathon, and never move or change one that is already scheduled. Only the owner can turn it back on.

Automated faceless YouTube channel **Doomed Doug** (@DoomedDoug): MS Paint stick-figure videos in the
disturbing science & nature lane. Every video the narrator sends Doug (stick man, red cap) somewhere nature
really doesn't want him. Format replicated from The Paint Explainer (structure/hooks/titles, not content).

## Goal (owner, 2026-10-20)
Get the channel **monetized (YouTube Partner Program with ad revenue) as fast as possible**, then reach **$1,000/day
from AdSense** as fast as possible. Ad eligibility = 1,000 subscribers AND 4,000 public long-form watch hours
(12 months) or 10M Shorts views (90 days); revenue comes almost entirely from long videos (Shorts pay ~1-2% as
much per view). So: Shorts for discovery and subscribers, **long-video watch time and click-through is the
north star**, and everything stays inside YouTube policy (no bought views/subs, sub4sub, misleading packaging,
reused or repetitive content); a policy strike or a YPP rejection is the slowest path of all.
Progress: `python -m studio ypp` (data/ypp/).

## Map
| Path | What |
|---|---|
| `config/channel.yaml` | channel, voice (Chirp 3 HD), video, style, schedule, playlists, competitors |
| `style/paint_explainer_style_bible.md` | the replicated format: titles, hooks, script structure, visuals, thumbnails, rules per agent |
| `channel/series_bible.md` | Doug, narrator, running gags, death counter, episode log |
| `channel/art_bible.md` | palette, zone colours, line weights, layouts |
| `docs/SCENE_SCHEMA.md` | shotlist/scene/asset JSON format for the MS Paint engine |
| `.claude/agents/` | the team: creative-director, growth-analyst, script-writer, script-screener, youtube-titler, director, illustrator, art-director, graphic-designer, editor, visual-screener |
| `pipeline/prompts/` | showrunner prompts run by CI (`produce_episode`, `review_final`, `weekly_growth`, `monitor`) |
| `studio/health.py` | hourly ops monitor: schedule gaps, failing/stuck production, YouTube state, Shorts, cross-posts, cron ticks; state + incidents in `data/monitor/` |
| `studio/` | Python engine: `paint.py` (renderer), `doug.py` (rig), `scene.py`, `assemble.py`, `tts.py`, `youtube.py`, `validate.py`, `notify.py` |
| `assets/library/` | reusable drawings (JSON) · `assets/fonts/` bundled open fonts |
| `episodes/<NNN-slug>/` | brief, script, facts, reviews, shotlist, metadata, thumbnail, status; `build/` is scratch (git-ignored) |
| `data/` | `ideas.md` backlog, `analytics/`, `competitors/`, `insights/` memos |

## Commands (`python -m studio <cmd>`, from this folder)
`status` · `new <slug>` · `stage <ep> <stage>` · `validate <ep> [shotlist|metadata|packaging]` · `keyframes <ep> [--shots s001,s002]`
· `topics` (idea shortlist with the lane rule) · `package <ep> rank|check [--dry-run]` (packaging gate D4: 10 titles ranked, top 3 paired with thumbnails A/B/C)
· `asset-preview <name...>` · `thumbnail <ep>` · `art <scene.json> <out.png>` · `narrate <ep>` ·
`render <ep> [--limit N] [--final]` · `qc <ep>` · `upload <ep> [--dry-run]` · `analytics` · `notify "<text>" [--photo p]`
· `voices` · `auth` · `branding` · `queue` · `actions-usage` · `shorts validate|render|upload <ep>` · `shorts pending` · `shorts mark-related <shortYouTubeId>` · `auth-meta` · `social release <ep>` · `social publish-due [--dry-run]` · `signals "<query>"...` · `competitors` · `gate <ep>` · `health [--fix] [--alert]` · `ypp [--notify]`

Stages: idea → scripted → script_approved → shotlisted → art_approved → packaged → built → qc_passed → uploaded.

## Rules for every agent
- Stay in the lane (nature horror). Real, sourced science; cartoon deaths only; never gore; adult-coded humour,
  never kids-show tone (the channel is **not made for kids**).
- Original scripts and drawings. Replicate the *format* in the style bible; never copy a competitor's wording,
  drawings or exact titles.
- Doug's design is locked (`studio/doug.py`); only the art director may add poses/gear.
- Never commit or print secrets (`.env`, tokens). Uploads happen only through `python -m studio upload` after QC.
- Uploads are scheduled `publishAt` ≥ 18 h out (`schedule.review_window_days`); the owner reviews in YouTube Studio during that window.
- Cadence: one episode every day (5 AM NZ) + 3 Shorts each (3 a day) + a marathon every Sunday (`config/channel.yaml`).
