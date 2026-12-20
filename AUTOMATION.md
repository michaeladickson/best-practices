# Automation Registry

Every standing automated job that touches this repo, in one place. The rule that
earns each row its slot: **a job must name its cadence, its freshness signal
(dead-man's tell), and its kill criteria** — a scheduled job without a tell fails
silently (the WM-WeeklyDigest lesson: exit 127 on every run for two weeks,
invisible), and a job without kill criteria outlives its usefulness (the
crumbl-ops weekly-review lesson).

`scripts/check_heartbeats.py` (run weekly by the digest wrapper, and standalone
by the `CC-Heartbeats` Task Scheduler entry) machine-checks the tells marked ✓.
When adding a job here, add its check there too.

| Job | Cadence | Runs via | Freshness signal | ✓ | Kill criteria |
|---|---|---|---|---|---|
| **CC-WeeklyDigest** (3 digests → email + issues + knowledge files) | Fri 6pm ET | Windows Task Scheduler → WSL → `scripts/run_weekly_digest.sh` | `data/feed_archive/posts.json` mtime ≤ 9d | ✓ | Digest-idea acceptance ~0 across all repos for a quarter (see feed report readout) |
| **Practice-doc auto-update** (`digest/practice_updater.py`) | inside weekly run | wrapper step | `[automated]` practice commits; blocked docs exit non-zero | — | Two consecutive months of zero incorporations, or repeated validation blocks |
| **Verdict feedback** (`digest/verdict_feedback.py`) | inside weekly run, pre-analysis | `ai_digest.py` | new issue numbers in `data/digest_feedback/*.json` | — | Dies with the digest |
| **Telemetry** (feed report, citation discovery, heartbeats, GH usage, model pricing, Gemini deprecations, Vertex retirements) | inside weekly run | wrapper step | `data/feed_report.md` regenerated weekly | — | Best-effort by design; dies with the digest |
| **Citation discovery** (`digest/citation_discovery.py`) | inside weekly run | wrapper step | new `Feed candidate:` issues; untouched ones self-close at 30d | — | Acceptance stays ~0 for a quarter. Baseline 2026-09-13: **2 of 9** worth adding (huggingface.co, arcprize.org) — a fine discovery hit rate; the failure mode was zero triage, not zero signal. 2026-10-26 triage: **at most 1 of 12** (blog.cloudflare.com); 6 had no feed and are no longer filed, and app, event-host, wire and OpenAI domains joined `EXCLUDE` |
| **Model pricing watch** (`digest/model_pricing.py`) | inside weekly run | wrapper step | `data/model_pricing.json` `fetched_at` ≤ 9d; issues only for `ISSUE_GROUPS` (Anthropic, Google in use and migration targets) | — | Watchlist goes a year with no move that changes a decision, or OpenRouter list rates stop tracking first-party (spot-check two vendors before killing) |
| **Gemini deprecations watch** (`digest/model_pricing.py`, same step; [AI Studio deprecations page](https://aistudio.google.com/docs/deprecations)) | inside weekly run | wrapper step | `data/model_deprecations.json` mtime ≤ 9d (written only on a good read); an unreadable page files `Gemini deprecations watch: page unreadable` and exits 1 | ✓ | No Gemini id left in `EXPECTED_MODEL_STRINGS` (`tests/test_model_strings_pinned.py`): the digest no longer calls Gemini |
| **Vertex retirement watch** (`digest/model_pricing.py`, same step; [Vertex model-versions page](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/model-versions)) | inside weekly run | wrapper step | `data/vertex_model_versions.json` mtime ≤ 9d (written only when the page and every `VERTEX_CALLERS` pin file were read and every finding filed); failures file `Vertex model-versions watch: unreadable` here and exit 1. Findings file in the repo that pins the model | ✓ | No Gemini id left in any `VERTEX_CALLERS` repo's `EXPECTED_MODEL_STRINGS`: nothing calls Gemini through Vertex |
| **weekly-skills-sync** (cross-repo skill PR sync) | Mon 8am ET | Claude Code scheduled task (app storage) | `~/.claude/skills-sync/state.json` last_run ≤ 9d | ✓ | Two consecutive months where every `[skills-sync]` PR is closed unmerged |
| **monthly-backward-pass** (CLAUDE.md training proposals, 4 repos) | 1st, 8am | Claude Code scheduled task (app storage) | `~/.claude/backward-pass/*.json` last_run ≤ 40d; `last_review` ≤ 45d behind `last_run` (the repo's /start prints the unreviewed file) | ✓ | Three consecutive months of zero accepted edits |
| **Scheduled-task drift** (`scripts/check_heartbeats.py`, second section: each local `~/.claude/scheduled-tasks/<task>/SKILL.md` body vs crumbl-ops `.claude/scheduled-prompts/<task>.md` on origin/main; the four depth reviews are declared, any other same-named pair is picked up) | Tue 9am, and inside the weekly run | CC-Heartbeats; skipped under WSL, which has no task directory | prints OK / DRIFT / MISSING per task; any DRIFT or MISSING files `Scheduled-task drift: local task text differs from crumbl-ops` and exits 1. Report-only (see below) | ✓ | No local task left with a crumbl-ops copy |
| **CC-Heartbeats** (independent dead-man's check) | Tue 9am | Windows Task Scheduler → `scripts/check_heartbeats.cmd` | files a GitHub issue when anything is stale | n/a | Only if the whole estate shrinks to the point of pointlessness |
| **monthly-voice-sync** (voice memory reconcile, command-center) | monthly | Claude Code scheduled task (app storage) | app task history | — | Voice captures dry up for a quarter |
| **monthly-thesis-check** (wealth-mgmt thesis review → PR) | 10th, 8:15am | Claude Code scheduled task (app storage) | `knowledge/thesis-checks/` files in wealth-mgmt | — | Two consecutive quarters of PRs closed unread |
| **Quarterly depth reviews of crumbl-ops** (`reviews/{database,tenant-isolation,module-boundaries,failure-modes}-review.md` → one `depth-review` issue each, compared with the previous run) | each quarterly, 9am: module boundaries 5 Feb/May/Aug/Nov, failure modes 20 Feb/May/Aug/Nov, database 5 Mar/Jun/Sep/Dec, tenant isolation 20 Mar/Jun/Sep/Dec | Claude Code scheduled tasks (app storage); local because they need the Cloud SQL proxy and `gcloud`, which the Actions review workflow deliberately lacks | `~/.claude/depth-reviews/<review>.json` last_run ≤ 100d, per review | ✓ | A review whose previous Highs are all still open at its next run twice running: the findings are not being used, so fix the loop or drop the review |

### Scheduled-task text: which way a sync flows

A heartbeat says a task fired, not what text it ran. On 2026-12-20 all four
depth-review tasks were still running their 2026-09-25 text, without the secret-read
clause crumbl-ops main had carried since 2026-10-06; they were re-synced by hand that
day. The drift section of `check_heartbeats.py` now compares the two weekly.

- **Repo -> local.** The crumbl-ops copy is the maintained one, reviewed and guarded
  by its tests (`tests/test_agent_briefs_carry_secrets_clause.py` and others). Change
  the prompt there first, then bring the local task to it.
- **A task changes only through the scheduled-tasks update tool, with Michael's
  go-ahead.** The check never rewrites a task, and neither does any other automation.
- **Local ahead of repo** (the task carries text an open crumbl-ops PR adds, as with
  tenant isolation and crumbl-ops#4461 on 2026-12-20): the fix is merging that PR. The
  check keeps reporting DRIFT until it lands, which is intended.
- The issue names tasks and line numbers, never prompt text: this repo is public and
  the prompts name crumbl-ops databases and cloud accounts. Diff them locally.

Not in this repo but part of the estate: crumbl-ops self-hosts its review
workflows (rethink tracked in crumbl-ops#1920); wealth-mgmt consumes
`reviews/workflow-template.yml`; the WM weekly digest lives in wealth-mgmt.

## Rebuild on a new machine

Task Scheduler entries and Claude Code app tasks don't travel with git:

1. `powershell -ExecutionPolicy Bypass -File scripts/register_weekly_digest.ps1`
2. `powershell -ExecutionPolicy Bypass -File scripts/register_heartbeat.ps1`
3. Recreate the two Claude Code app tasks (Mon 8am skills-sync; monthly 1st 8am
   backward-pass) pointing at their SKILL.md files under `.claude/skills/`.
4. Recreate the four quarterly depth-review app tasks from crumbl-ops
   `.claude/scheduled-prompts/depth-review-*.md` (private repo: the prompts name its
   databases and cloud account), with the crons in the table above. State lives in
   `~/.claude/depth-reviews/`; seed each file from the latest `depth-review` issue
   in crumbl-ops, or the next run has nothing to compare against. Then run
   `python scripts/check_heartbeats.py --no-issue` from the main checkout: the drift
   section reads OK for each task only when the recreated text matches the repo.
