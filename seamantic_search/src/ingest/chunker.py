CHUNK_SIZE = 500
OVERLAP = 50


def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = OVERLAP,
) -> list[tuple[str, int, int]]:
    """Split text into overlapping character windows.

    Returns a list of (chunk_text, char_start, char_end) tuples.
    Positions refer to the string that was passed in (cleaned text).
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and < chunk_size")

    if not text:
        return []

    chunks: list[tuple[str, int, int]] = []
    start = 0
    length = len(text)

    while start < length:
        end = min(start + chunk_size, length)
        chunks.append((text[start:end], start, end))
        if end == length:
            break
        start = end - overlap

    return chunks
