"""check_heartbeats drift section: a local scheduled task must match its crumbl-ops copy.

On 2026-12-20 all four depth-review tasks were found running their 2026-09-25 text,
missing a clause that had been on crumbl-ops main since 2026-10-06. Nothing compared
the two. These tests drive run_drift_checks against a real throwaway git repo.
"""
import subprocess

import pytest

from scripts import check_heartbeats as hb

FRONT = "---\nname: {t}\ndescription: d\n---\n\n"


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def estate(tmp_path, monkeypatch):
    """A crumbl-ops repo whose origin/main holds the prompts, and a tasks dir."""
    repo, tasks = tmp_path / "crumbl-ops", tmp_path / "scheduled-tasks"
    (repo / ".claude" / "scheduled-prompts").mkdir(parents=True)
    tasks.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "config", "user.email", "t@example.com")
    _git(repo, "config", "user.name", "t")
    _git(repo, "config", "core.autocrlf", "false")
    _git(repo, "remote", "add", "origin", str(repo))
    monkeypatch.setattr(hb, "CRUMBL_OPS", repo)
    monkeypatch.setattr(hb, "TASKS_DIR", tasks)
    monkeypatch.setattr(hb, "DECLARED_TASKS", ("depth-review-database",))

    def put(prompts=None, local=None):
        for t, body in (prompts or {}).items():
            (repo / ".claude" / "scheduled-prompts" / f"{t}.md").write_text(
                FRONT.format(t=t) + body, encoding="utf-8", newline="")
        if prompts:
            _git(repo, "add", "-A")
            _git(repo, "commit", "-q", "-m", "prompts")
            _git(repo, "fetch", "-q", "origin")
        for t, text in (local or {}).items():
            (tasks / t).mkdir(exist_ok=True)
            (tasks / t / "SKILL.md").write_bytes(text.encode("utf-8"))
    return put


def _by_task(rows):
    return {name: (status, detail) for name, status, detail in rows}


def test_identical_bodies_with_different_frontmatter_and_crlf_are_ok(estate):
    estate(prompts={"depth-review-database": "Rubric\nLine two\n"},
           local={"depth-review-database":
                  "\ufeff---\r\nname: x\r\ncron: 0 9 5 3 *\r\n---\r\n\r\nRubric\r\nLine two\r\n\r\n"})
    assert _by_task(hb.run_drift_checks())["depth-review-database"][0] == "OK"


def test_a_missing_clause_is_drift_and_names_the_line_not_the_text(estate):
    estate(prompts={"depth-review-database": "Rubric\nSecret clause\nEnd\n"},
           local={"depth-review-database": "---\nname: x\n---\nRubric\nEnd\n"})
    status, detail = _by_task(hb.run_drift_checks())["depth-review-database"]
    assert status == "DRIFT" and "line 2" in detail
    assert "Secret clause" not in detail  # public repo: no prompt text in reports


def test_a_declared_task_with_no_local_copy_is_missing(estate):
    estate(prompts={"depth-review-database": "Rubric\n"})
    assert _by_task(hb.run_drift_checks())["depth-review-database"][0] == "MISSING"


def test_a_declared_task_with_no_repo_copy_is_missing(estate):
    estate(prompts={"other": "x\n"}, local={"depth-review-database": "Rubric\n"})
    assert _by_task(hb.run_drift_checks())["depth-review-database"][0] == "MISSING"


def test_an_undeclared_prompt_with_a_matching_task_is_paired(estate):
    estate(prompts={"depth-review-database": "a\n", "contract-audit": "new\n"},
           local={"depth-review-database": "a\n", "contract-audit": "old\n"})
    rows = _by_task(hb.run_drift_checks())
    assert rows["contract-audit"][0] == "DRIFT"


def test_an_unpaired_local_task_is_ignored(estate):
    estate(prompts={"depth-review-database": "a\n"},
           local={"depth-review-database": "a\n", "eel-bar-booking": "anything\n"})
    assert "eel-bar-booking" not in _by_task(hb.run_drift_checks())


def test_uncommitted_repo_edits_do_not_count_only_origin_main_does(estate, monkeypatch):
    estate(prompts={"depth-review-database": "a\n"}, local={"depth-review-database": "b\n"})
    (hb.CRUMBL_OPS / ".claude" / "scheduled-prompts" / "depth-review-database.md").write_text(
        FRONT.format(t="x") + "b\n", encoding="utf-8")
    assert _by_task(hb.run_drift_checks())["depth-review-database"][0] == "DRIFT"


def test_no_tasks_dir_skips_rather_than_reporting_everything_missing(estate, tmp_path,
                                                                     monkeypatch):
    monkeypatch.setattr(hb, "TASKS_DIR", tmp_path / "nowhere")
    [(_, status, _)] = hb.run_drift_checks()
    assert status == "SKIPPED"


def test_drift_files_its_own_issue_and_exits_1(estate, monkeypatch):
    estate(prompts={"depth-review-database": "a\n"}, local={"depth-review-database": "b\n"})
    monkeypatch.setattr(hb, "CHECKS", [])
    filed = []
    monkeypatch.setattr(hb, "file_drift_issue", lambda rows: filed.append(rows))
    monkeypatch.setattr(hb, "file_issue", lambda rows: pytest.fail("no heartbeat issue"))
    monkeypatch.setattr(hb.sys, "argv", ["check_heartbeats.py"])
    with pytest.raises(SystemExit) as e:
        hb.main()
    assert e.value.code == 1 and filed[0][0][:2] == ("depth-review-database", "DRIFT")


@pytest.mark.parametrize("text,expected", [
    ("---\nname: a\n---\nbody\n", "body"),
    ("no frontmatter\n", "no frontmatter"),
    ("---\nname: a\n---", ""),
    ("\ufeff---\r\nname: a\r\n---\r\n\r\nx\r\ny\r\n", "x\ny"),
])
def test_task_body(text, expected):
    assert hb.task_body(text) == expected
