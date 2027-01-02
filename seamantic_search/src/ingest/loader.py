from pathlib import Path


def load_text(path: str | Path) -> str:
    """Read a text file as UTF-8."""
    return Path(path).read_text(encoding="utf-8")
