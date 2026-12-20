"""
scripts/check_heartbeats.py
Unified dead-man's tell for every scheduled job, so a silent death becomes a
loud one. The WM-WeeklyDigest incident (exit 127 on every run for two weeks,
invisible because nobody looked) is the tuition this pays back.

Each check reads a freshness signal and compares against a max age:
  - file_mtime:     newest mtime of a file or glob
  - json_last_run:  a "last_run" ISO date inside a JSON state file (or the
                    newest across a glob of them)

Statuses: OK / STALE / PENDING (state has never existed — a job that hasn't
had its first run yet, e.g. monthly-backward-pass before Sep 1) / UNREADABLE
(a state file exists but holds no readable last_run).

UNREADABLE is not PENDING. The 2026-11-09 skills-sync run wrote state.json with
a UTF-8 byte order mark, json.load rejected it, and the job read "no state yet
(never run?)": a tell that could never go STALE. State files are read with
utf-8-sig, and one that still cannot be read alerts like a stale job.

When anything is STALE or UNREADABLE, opens a GitHub issue in this repo
(skipped if an open heartbeat issue already exists — no weekly duplicates) and
exits 1.

Run from repo root: python scripts/check_heartbeats.py [--no-issue]
Wired into scripts/run_weekly_digest.sh; safe to run manually anytime.

To add a job: append to CHECKS. Keep max_age comfortably above the cadence
(weekly job -> 9d) so a single late run doesn't page.

Scheduled-task drift (second section). A job can be alive and still be running
old text. Claude Code app tasks live at ~/.claude/scheduled-tasks/<task>/SKILL.md;
the maintained copies live in crumbl-ops .claude/scheduled-prompts/<task>.md on
origin/main, guarded by crumbl-ops tests. On 2026-12-20 all four depth-review
tasks were found running their 2026-09-25 text: the 2026-10-06 secret-read clause
had landed in the repo and never reached the tasks. This section compares each
pair's body (frontmatter stripped, CRLF and BOM ignored) and files its own issue
on any difference. Report-only: a task changes only through the scheduled-tasks
update tool, with Michael's go-ahead. Sync flows repo -> local; when the local
text is ahead (an open crumbl-ops PR), the fix is merging that PR, not editing
the task. The issue names tasks and line numbers only, never prompt text: this
repo is public and the prompts name crumbl-ops databases and cloud accounts.
"""
import glob
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
ROOT = Path(__file__).parent.parent

CHECKS = [
    {
        "name": "CC-WeeklyDigest (Fri 6pm)",
        "type": "file_mtime",
        "path": str(ROOT / "data" / "feed_archive" / "posts.json"),
        "max_age_days": 9,
    },
    # Written only on a good read, so a page that keeps failing goes stale here
    # even if its "page unreadable" issue could not be filed.
    {
        "name": "Gemini deprecations watch (inside weekly run)",
        "type": "file_mtime",
        "path": str(ROOT / "data" / "model_deprecations.json"),
        "max_age_days": 9,
    },
    {
        "name": "Vertex retirement watch (inside weekly run)",
        "type": "file_mtime",
        "path": str(ROOT / "data" / "vertex_model_versions.json"),
        "max_age_days": 9,
    },
    {
        "name": "weekly-skills-sync (Mon 8am)",
        "type": "json_last_run",
        "path": str(HOME / ".claude" / "skills-sync" / "state.json"),
        "max_age_days": 9,
    },
    {
        "name": "monthly-backward-pass (1st, 8am)",
        "type": "json_last_run",
        "path": str(HOME / ".claude" / "backward-pass" / "*.json"),
        "max_age_days": 40,
    },
    # Quarterly depth reviews of crumbl-ops, one state file each so a single dead
    # review is not hidden by the others (a newest-of-glob check would be).
    *({
        "name": f"depth-review-{r} (quarterly)",
        "type": "json_last_run",
        "path": str(HOME / ".claude" / "depth-reviews" / f"{r}.json"),
        "max_age_days": 100,
    } for r in ("database", "tenant-isolation", "module-boundaries", "failure-modes")),
]

REPO = "michaeladickson/best-practices"
ISSUE_TITLE = "Heartbeat: scheduled job(s) stale"

# --- Scheduled-task drift -------------------------------------------------
TASKS_DIR = HOME / ".claude" / "scheduled-tasks"
CRUMBL_OPS = HOME / "crumbl-ops"
PROMPTS_DIR = ".claude/scheduled-prompts"
# Declared pairs are checked even when one side is missing, so a deleted task or
# prompt is drift rather than a silent drop. Any other prompt whose name matches a
# local task directory is paired automatically.
DECLARED_TASKS = (
    "depth-review-database",
    "depth-review-failure-modes",
    "depth-review-module-boundaries",
    "depth-review-tenant-isolation",
)
DRIFT_ISSUE_TITLE = "Scheduled-task drift: local task text differs from crumbl-ops"


def _newest_mtime(pattern: str):
    paths = glob.glob(pattern)
    if not paths:
        return None
    return max(Path(p).stat().st_mtime for p in paths)


def _newest_last_run(pattern: str):
    """(newest last_run as a timestamp or None, [(path, why) for each file that
    exists but gives no readable last_run])."""
    newest, unreadable = None, []
    for p in glob.glob(pattern):
        try:
            # utf-8-sig: PowerShell 5.1 writes UTF-8 with a byte order mark.
            with open(p, encoding="utf-8-sig") as f:
                raw = json.load(f).get("last_run")
            if not raw:
                raise ValueError("no last_run")
            ts = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            if newest is None or ts > newest:
                newest = ts
        except (json.JSONDecodeError, ValueError, OSError, AttributeError) as e:
            unreadable.append((p, f"{type(e).__name__}: {e}"[:120]))
    return (newest.timestamp() if newest else None), unreadable


def run_checks():
    now = datetime.now(timezone.utc).timestamp()
    results = []
    for check in CHECKS:
        if check["type"] == "file_mtime":
            ts, unreadable = _newest_mtime(check["path"]), []
        else:
            ts, unreadable = _newest_last_run(check["path"])
        if unreadable:
            path, why = unreadable[0]
            results.append((check["name"], "UNREADABLE", f"{path}: {why}"))
            continue
        if ts is None:
            results.append((check["name"], "PENDING", "no state yet (never run?)"))
            continue
        age_days = (now - ts) / 86400
        status = "STALE" if age_days > check["max_age_days"] else "OK"
        results.append((check["name"], status,
                        f"last signal {age_days:.1f}d ago (max {check['max_age_days']}d)"))
    return results


def task_body(text: str) -> str:
    """The part of a task or prompt file after its YAML frontmatter, with CRLF,
    a BOM and trailing blank lines normalised away. The local frontmatter is app
    metadata and is not compared."""
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    if text.startswith("---\n"):
        end = text.find("\n---\n", 3)
        if end != -1:
            text = text[end + len("\n---\n"):]
        elif text.endswith("\n---"):
            text = ""
    return text.strip("\n")


def _git(*args, timeout=60):
    # Python calls git.exe directly, so the `ref:path` argument is not
    # MSYS-mangled even when this script is launched from Git Bash.
    return subprocess.run(["git", "-C", str(CRUMBL_OPS), *args], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=timeout)


def _first_difference(a: str, b: str) -> int:
    al, bl = a.split("\n"), b.split("\n")
    for i, (x, y) in enumerate(zip(al, bl), 1):
        if x != y:
            return i
    return min(len(al), len(bl)) + 1


def run_drift_checks():
    """[(task, status, detail)]. Statuses: OK / DRIFT / MISSING (one side absent:
    drift too) / SKIPPED (this machine cannot see one side at all, e.g. the
    Friday run under WSL, where HOME has no scheduled-tasks directory)."""
    if not TASKS_DIR.is_dir():
        return [("scheduled-task drift", "SKIPPED", f"no {TASKS_DIR} on this machine")]
    if not (CRUMBL_OPS / ".git").exists():
        return [("scheduled-task drift", "SKIPPED", f"no crumbl-ops checkout at {CRUMBL_OPS}")]
    note = ""
    try:
        fetched = _git("fetch", "-q", "origin", "main")
        if fetched.returncode != 0:
            note = " (fetch failed: compared with origin/main as last fetched)"
    except subprocess.TimeoutExpired:
        note = " (fetch timed out: compared with origin/main as last fetched)"
    listing = _git("ls-tree", "--name-only", "origin/main", f"{PROMPTS_DIR}/")
    if listing.returncode != 0:
        return [("scheduled-task drift", "SKIPPED",
                 f"cannot list crumbl-ops origin/main:{PROMPTS_DIR}: "
                 f"{listing.stderr.strip()[:120]}")]
    repo_tasks = {Path(p).stem for p in listing.stdout.split() if p.endswith(".md")}
    local_tasks = {p.parent.name for p in TASKS_DIR.glob("*/SKILL.md")}
    results = []
    for task in sorted(set(DECLARED_TASKS) | (repo_tasks & local_tasks)):
        local = TASKS_DIR / task / "SKILL.md"
        if task not in repo_tasks:
            results.append((task, "MISSING",
                            f"no {PROMPTS_DIR}/{task}.md on crumbl-ops origin/main{note}"))
            continue
        if not local.is_file():
            results.append((task, "MISSING", f"no local task at {local}"))
            continue
        shown = _git("show", f"origin/main:{PROMPTS_DIR}/{task}.md")
        if shown.returncode != 0:
            results.append((task, "MISSING",
                            f"cannot read crumbl-ops origin/main copy: "
                            f"{shown.stderr.strip()[:120]}"))
            continue
        repo_body = task_body(shown.stdout)
        local_body = task_body(local.read_text(encoding="utf-8-sig", errors="replace"))
        if repo_body == local_body:
            results.append((task, "OK", f"matches crumbl-ops origin/main{note}"))
        else:
            results.append((task, "DRIFT",
                            f"differs from crumbl-ops origin/main from body line "
                            f"{_first_difference(repo_body, local_body)} (repo "
                            f"{len(repo_body.splitlines())} lines, local "
                            f"{len(local_body.splitlines())}){note}"))
    return results


def _file_once(title, body, what):
    check = subprocess.run(
        ["gh", "issue", "list", "--repo", REPO, "--state", "open",
         "--search", f'"{title}" in:title', "--json", "number"],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check.returncode == 0 and json.loads(check.stdout or "[]"):
        print(f"Open {what} issue already exists; not duplicating.")
        return
    subprocess.run(["gh", "issue", "create", "--repo", REPO,
                    "--title", title, "--body", body],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(f"Filed {what} issue.")


def file_issue(stale_rows):
    body = ("Detected by scripts/check_heartbeats.py during the weekly run.\n\n"
            + "\n".join(f"- **{n}** — {d}" for n, _, d in stale_rows)
            + "\n\nA stale heartbeat means the job has silently stopped firing "
              "(the WM-WeeklyDigest failure mode). An unreadable one means its state "
              "file exists but this check cannot read it, so it could not go stale "
              "either. Check the job's own logs/state, fix, then close this issue.")
    _file_once(ISSUE_TITLE, body, "heartbeat")


def file_drift_issue(drift_rows):
    body = ("Detected by scripts/check_heartbeats.py. Each local Claude Code task at "
            "`~/.claude/scheduled-tasks/<task>/SKILL.md` is compared, after its "
            "frontmatter, with crumbl-ops `" + PROMPTS_DIR + "/<task>.md` on "
            "origin/main.\n\n"
            + "\n".join(f"- **{n}** {s}: {d}" for n, s, d in drift_rows)
            + "\n\nSync flows repo -> local. The crumbl-ops copy is the maintained one "
              "and its tests guard it. To resolve:\n"
              "1. Diff the two in a local session (prompt text stays out of this "
              "public repo).\n"
              "2. If an open crumbl-ops PR changes the prompt and the local task "
              "already carries its text, merge that PR.\n"
              "3. Otherwise update the task to the repo text with the scheduled-tasks "
              "update tool, after Michael's go-ahead. Never rewrite a task "
              "automatically.\n\n"
              "The check re-runs every Tuesday (CC-Heartbeats). Close this issue once "
              "it reads OK for every task.")
    _file_once(DRIFT_ISSUE_TITLE, body, "scheduled-task drift")


def _print_rows(rows):
    width = max((len(n) for n, _, _ in rows), default=0)
    for name, status, detail in rows:
        print(f"{name:<{width}}  {status:<10} {detail}")


def main():
    results = run_checks()
    _print_rows(results)
    stale = [r for r in results if r[1] in ("STALE", "UNREADABLE")]
    print("\nScheduled-task drift (local task vs crumbl-ops origin/main):")
    drift_rows = run_drift_checks()
    _print_rows(drift_rows)
    drift = [r for r in drift_rows if r[1] in ("DRIFT", "MISSING")]
    if "--no-issue" not in sys.argv:
        if stale:
            file_issue(stale)
        if drift:
            file_drift_issue(drift)
    if stale or drift:
        sys.exit(1)


if __name__ == "__main__":
    main()
