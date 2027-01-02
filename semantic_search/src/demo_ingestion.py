"""Print ingest() output so we can inspect chunks before embeddings."""

from src.ingest import ingest


def main() -> None:
    chunks = ingest()
    separator = "=" * 80

    print(separator)
    print(f"Total chunks: {len(chunks)}")
    print(separator)

    for index, chunk in enumerate(chunks, start=1):
        print(f"CHUNK {index} of {len(chunks)}")
        print(f"chunk_id:   {chunk['chunk_id']}")
        print(f"source:     {chunk['source']}")
        print(f"char_start: {chunk['char_start']}")
        print(f"char_end:   {chunk['char_end']}")
        print("-" * 80)
        print(chunk["text"])
        print(separator)


if __name__ == "__main__":
    main()
