"""Tests for the dcoshield CLI."""

import json
from pathlib import Path

from dcoshield import cli

FIELD = "\x1f"
RECORD = "\x1e"


def test_json_output_and_exit_zero(monkeypatch, capsys) -> None:
    raw = (
        FIELD.join(["abc", "Sakib", "s@example.com", "Signed-off-by: Sakib <s@example.com>", "N"])
        + RECORD
    )
    monkeypatch.setattr(cli, "load_commits", lambda repo, rev: cli.parse_commits(raw))
    assert cli.main(["--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data[0]["dco_ok"] is True


def test_text_output_reports_missing_and_exit_one(monkeypatch, capsys) -> None:
    raw = FIELD.join(["abc", "Sakib", "s@example.com", "no signoff", "N"]) + RECORD
    monkeypatch.setattr(cli, "load_commits", lambda repo, rev: cli.parse_commits(raw))
    assert cli.main([]) == 1
    out = capsys.readouterr().out
    assert "MISSING" in out
    assert "git commit --amend --signoff" in out


def test_git_failure_exits_two(monkeypatch, capsys) -> None:
    def boom(repo, rev):
        raise RuntimeError("not a git repository")

    monkeypatch.setattr(cli, "load_commits", boom)
    assert cli.main([]) == 2
    assert "not a git repository" in capsys.readouterr().out


def test_load_commits_invokes_git(monkeypatch, tmp_path: Path) -> None:
    captured = []

    def fake_run(args, **kwargs):
        captured.append(args)
        return type("Result", (), {"returncode": 0, "stderr": "", "stdout": ""})()

    monkeypatch.setattr("dcoshield.cli.subprocess.run", fake_run)
    cli.load_commits(tmp_path, "HEAD~2..HEAD")
    assert captured[0][:3] == ["git", "-C", str(tmp_path)]
    assert captured[0][3] == "log"
