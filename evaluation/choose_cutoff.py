"""Show how each possible cut-off score treats real and unrelated questions.

Run it from the project folder:  python -m evaluation.choose_cutoff
The test questions are not used here.
"""

import csv

from src import config
from src.retriever import Retriever

FILES = ["practice_questions.csv", "cutoff_questions.csv"]
CUTOFFS = [0.78, 0.79, 0.80, 0.81, 0.82, 0.83, 0.84, 0.85, 0.86]


def read_questions():
    """Return (question, has a source) for every tuning question."""
    questions = []
    for name in FILES:
        path = config.EVALUATION_DIR / name
        with open(path, encoding="utf-8", newline="") as file:
            questions += [(row["question"], bool(row["sources"]))
                          for row in csv.DictReader(file)]
    return questions


if __name__ == "__main__":
    retriever = Retriever()
    real, unrelated = [], []
    for question, has_source in read_questions():
        best = retriever.rank(question, top_k=1)[0]["score"]
        (real if has_source else unrelated).append((best, question))

    print()
    print("Cut-off   Real questions kept   Unrelated questions stopped")
    for cutoff in CUTOFFS:
        kept = sum(score >= cutoff for score, _ in real)
        stopped = sum(score < cutoff for score, _ in unrelated)
        chosen = "  <- in config.py" if cutoff == config.MIN_SCORE else ""
        print(f"{cutoff:<9.2f} {kept:>8} of {len(real)}"
              f" {stopped:>19} of {len(unrelated)}{chosen}")

    print()
    print("Real questions with the lowest scores:")
    for score, question in sorted(real)[:5]:
        print(f"  {score:.3f}  {question}")
    print("Unrelated questions with the highest scores:")
    for score, question in sorted(unrelated, reverse=True)[:5]:
        print(f"  {score:.3f}  {question}")