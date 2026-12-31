"""Clean the documents and split them into labelled chunks.

See the result:         python -m src.chunks
Try another size:       python -m src.chunks --words 60 --overlap 15
"""

import argparse
import csv
import re

from src import config

# Facts from sources.csv that travel with every chunk
SOURCE_COLUMNS = ["doc_id", "title", "label", "publisher", "url", "published"]


def clean(text):
    """Remove Markdown symbols and extra spaces, and keep the words."""
    text = re.sub(r"^>.*$", "", text, flags=re.MULTILINE)   # sample notice
    text = re.sub(r"^#+ ", "", text, flags=re.MULTILINE)    # heading marks
    text = text.replace("**", "")
    return " ".join(text.split())


def sections(text):
    """Return (heading, text) for the introduction and each ## section."""
    first, *others = re.split(r"^## ", text, flags=re.MULTILINE)
    parts = [("About this document", first.partition("\n")[2])]
    for part in others:
        heading, _, body = part.partition("\n")
        parts.append((heading.strip(), body))
    return [(heading, clean(body)) for heading, body in parts if clean(body)]


def split_words(text, size, overlap):
    """Cut a long text into pieces that share a few words at each cut."""
    if not 0 <= overlap < size:
        raise ValueError("The overlap must be smaller than the chunk size")
    words = text.split()
    pieces = []
    start = 0
    while True:
        pieces.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            return pieces
        start += size - overlap


def make_chunks(size=config.CHUNK_WORDS, overlap=config.CHUNK_OVERLAP):
    """Read every document in sources.csv and return a list of chunks."""
    with open(config.SOURCES_CSV, encoding="utf-8", newline="") as file:
        sources = list(csv.DictReader(file))

    chunks = []
    for source in sources:
        path = config.DOCUMENTS_DIR / source["file"]
        number = 0
        for heading, text in sections(path.read_text(encoding="utf-8")):
            for piece in split_words(text, size, overlap):
                number += 1
                chunk = {column: source[column] for column in SOURCE_COLUMNS}
                chunk["chunk_id"] = f"{source['doc_id']}-{number:02d}"
                chunk["heading"] = heading
                chunk["text"] = piece
                chunks.append(chunk)
    return chunks


def show(chunk):
    print(f"[{chunk['chunk_id']}] {chunk['title']}")
    print(f"  Label:   {chunk['label']}")
    print(f"  Heading: {chunk['heading']}")
    print(f"  Text:    {chunk['text']}")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--words", type=int, default=config.CHUNK_WORDS)
    parser.add_argument("--overlap", type=int, default=config.CHUNK_OVERLAP)
    parser.add_argument("--show", nargs="*", default=[],
                        help="chunk ids to print, such as rules2024-02")
    options = parser.parse_args()

    found = make_chunks(options.words, options.overlap)
    lengths = [len(chunk["text"].split()) for chunk in found]
    counts = {}
    for chunk in found:
        counts[chunk["doc_id"]] = counts.get(chunk["doc_id"], 0) + 1

    for doc_id, count in counts.items():
        print(f"{count:>3} chunks  {doc_id}")
    print()
    print(f"{len(counts)} documents, {len(found)} chunks")
    print(f"Words in a chunk: {min(lengths)} to {max(lengths)}, "
          f"average {sum(lengths) / len(lengths):.0f}")
    print()
    for chunk in found:
        if chunk["chunk_id"] in options.show:
            show(chunk)