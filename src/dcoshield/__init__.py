"""dcoshield: verify DCO sign-offs on commits."""

from .checker import Commit, parse_commits, unsigned

__version__ = "0.1.0"
__all__ = ["Commit", "parse_commits", "unsigned", "__version__"]
