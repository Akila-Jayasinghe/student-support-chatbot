"""Compare ways of splitting the documents, using the practice questions only.

Run it from the project folder:  python -m evaluation.compare_chunks
"""

import csv

from src import config
from src.chunks import make_chunks, split_words
from src.ingest import build_index, embed, load_model


def ignore_headings(size, overlap):
    """Join all sections of a document, then cut at a fixed length."""
    documents = {}
    for chunk in make_chunks(size=10_000, overlap=0):   # whole sections
        first, texts = documents.setdefault(chunk["doc_id"], (chunk, []))
        texts.append(f"{chunk['heading']}. {chunk['text']}")
    return [{**first, "heading": "", "text": piece}
            for first, texts in documents.values()
            for piece in split_words(" ".join(texts), size, overlap)]


def measure(model, chunks, rows, questions):
    index = build_index(model, chunks)
    scores, places = index.search(questions, config.TOP_K)
    found = precision = answerable = 0
    good, bad = [], []
    for row, best, positions in zip(rows, scores, places):
        expected = set(filter(None, row["sources"].split("|")))
        if not expected:             # the documents cannot answer this one
            bad.append(best[0])
            continue
        answerable += 1
        good.append(best[0])
        right = [chunks[p]["doc_id"] in expected for p in positions]
        found += right[0]
        precision += sum(right) / len(right)
    return (f"{len(chunks):>6} {found:>8}/{answerable} "
            f"{precision / answerable:>9.2f} "
            f"{min(good):>12.3f} {max(bad):>14.3f}")


if __name__ == "__main__":
    path = config.EVALUATION_DIR / "practice_questions.csv"
    with open(path, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    model = load_model()
    questions = embed(model, [row["question"] for row in rows],
                      config.QUERY_PREFIX)
    settings = {
        "By heading, 180 words, overlap 30": make_chunks(180, 30),
        "By heading, 40 words, overlap 10": make_chunks(40, 10),
        "Ignore headings, 180, overlap 30": ignore_headings(180, 30),
    }

    print()
    print(f"{'Setting':<34} chunks right 1st  prec@3  lowest good  highest wrong")
    for name, chunks in settings.items():
        print(f"{name:<34}", measure(model, chunks, rows, questions))
    print()
    print("Lowest good:   best score of the weakest answerable question")
    print("Highest wrong: best score of a question we have no document for")