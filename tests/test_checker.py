"""Tests for DCO parsing and verification."""

from dcoshield import parse_commits, unsigned

FIELD = "\x1f"
RECORD = "\x1e"


def _record(sha, name, email, body, sig="N"):
    return FIELD.join([sha, name, email, body, sig]) + RECORD


def test_signoff_matching_author_is_valid() -> None:
    raw = _record(
        "abc123",
        "Sakib",
        "sakib@example.com",
        "fix bug\n\nSigned-off-by: Sakib <sakib@example.com>",
    )
    (commit,) = parse_commits(raw)
    assert commit.dco_ok is True
    assert unsigned(parse_commits(raw)) == []


def test_signoff_with_wrong_email_is_invalid() -> None:
    raw = _record(
        "abc123", "Sakib", "sakib@example.com", "Signed-off-by: Sakib <other@example.com>"
    )
    assert parse_commits(raw)[0].dco_ok is False


def test_missing_signoff_is_reported() -> None:
    raw = _record("abc123", "Sakib", "sakib@example.com", "no signoff here")
    commits = parse_commits(raw)
    assert commits[0].dco_ok is False
    assert [c.sha for c in unsigned(commits)] == ["abc123"]


def test_multiple_commits_and_case_insensitive_match() -> None:
    raw = _record("a", "Sakib", "Sakib@Example.com", "Signed-off-by: sakib <sakib@example.com>")
    raw += _record("b", "Other", "other@example.com", "no signoff")
    commits = parse_commits(raw)
    assert commits[0].dco_ok is True
    assert commits[1].dco_ok is False
    assert [c.sha for c in unsigned(commits)] == ["b"]


def test_malformed_records_are_skipped() -> None:
    assert parse_commits("garbage" + RECORD) == []
