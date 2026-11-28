"""Pure DCO sign-off parsing and verification."""

from __future__ import annotations

import re
from dataclasses import dataclass

_SIGNOFF = re.compile(r"^Signed-off-by:\s*(.+?)\s*<([^>]+)>", re.IGNORECASE | re.MULTILINE)
_RECORD = "\x1e"
_FIELD = "\x1f"


@dataclass(frozen=True)
class Commit:
    """A commit as reported by ``git log``."""

    sha: str
    author_name: str
    author_email: str
    body: str
    signature_status: str = "N"

    @property
    def signoffs(self) -> tuple[tuple[str, str], ...]:
        return tuple((name.strip(), email.strip()) for name, email in _SIGNOFF.findall(self.body))

    @property
    def dco_ok(self) -> bool:
        """True when a sign-off matches the commit author."""
        author = (self.author_name.strip().lower(), self.author_email.strip().lower())
        return any((name.lower(), email.lower()) == author for name, email in self.signoffs)


def parse_commits(raw: str) -> list[Commit]:
    """Parse ``git log`` output produced with the CLI's format string."""
    commits: list[Commit] = []
    for record in raw.split(_RECORD):
        record = record.strip()
        if not record:
            continue
        parts = record.split(_FIELD)
        if len(parts) < 4:
            continue
        commits.append(
            Commit(
                sha=parts[0].strip(),
                author_name=parts[1].strip(),
                author_email=parts[2].strip(),
                body=parts[3].strip("\n"),
                signature_status=(parts[4].strip() if len(parts) > 4 else "N"),
            )
        )
    return commits


def unsigned(commits: list[Commit]) -> list[Commit]:
    """Return commits whose author has not signed off."""
    return [commit for commit in commits if not commit.dco_ok]
