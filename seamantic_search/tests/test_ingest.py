import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.ingest.chunker import chunk_text
from src.ingest.cleaner import clean_text
from src.ingest.loader import load_text
from src.ingest.pipeline import DEFAULT_SOURCE, ingest


def test_load_sample_txt():
    text = load_text(DEFAULT_SOURCE)
    assert "Disaster management" in text
    assert len(text) > 0


def test_clean_collapses_whitespace():
    messy = "  hello   world\n\nnext  line  "
    assert clean_text(messy) == "hello world next line"


def test_chunking_splits_long_text():
    text = "a" * 1200
    chunks = chunk_text(text, chunk_size=500, overlap=50)
    assert len(chunks) > 1
    assert chunks[0][1] == 0
    assert chunks[0][2] == 500
    assert all(len(piece) <= 500 for piece, _, _ in chunks)


def test_chunks_overlap():
    text = "".join(str(i % 10) for i in range(800))
    overlap = 50
    chunks = chunk_text(text, chunk_size=500, overlap=overlap)
    first_text, _, first_end = chunks[0]
    second_text, second_start, _ = chunks[1]
    assert second_start == first_end - overlap
    assert second_text[:overlap] == first_text[-overlap:]


def test_ingest_sample_has_metadata():
    chunks = ingest()
    assert len(chunks) >= 1
    required = {"chunk_id", "source", "text", "char_start", "char_end"}
    for chunk in chunks:
        assert required <= chunk.keys()
        assert chunk["source"] == "sample.txt"
        assert chunk["text"]
        assert chunk["char_start"] < chunk["char_end"]
