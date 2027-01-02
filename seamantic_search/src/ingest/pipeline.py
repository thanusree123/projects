from pathlib import Path

from .chunker import CHUNK_SIZE, OVERLAP, chunk_text
from .cleaner import clean_text
from .loader import load_text

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = PROJECT_ROOT / "data" / "sample.txt"


def ingest(
    path: str | Path | None = None,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = OVERLAP,
) -> list[dict]:
    """Load, clean, and chunk a document. Default source is data/sample.txt."""
    source_path = Path(path) if path is not None else DEFAULT_SOURCE
    cleaned = clean_text(load_text(source_path))
    source_name = source_path.name

    chunks = []
    for index, (text, char_start, char_end) in enumerate(
        chunk_text(cleaned, chunk_size=chunk_size, overlap=overlap)
    ):
        chunks.append(
            {
                "chunk_id": f"{source_name}-{index:03d}",
                "source": source_name,
                "text": text,
                "char_start": char_start,
                "char_end": char_end,
            }
        )
    return chunks
