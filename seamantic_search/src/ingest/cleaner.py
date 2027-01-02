import re


def clean_text(text: str) -> str:
    """Strip edges and collapse runs of whitespace into single spaces."""
    return re.sub(r"\s+", " ", text).strip()
