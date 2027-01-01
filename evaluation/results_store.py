"""Read and write the files of one test run. The other scripts share this.

evaluation/results/run1/raw.jsonl    every question, reply and passage
evaluation/results/run1/scores.csv   the scores given by a person
evaluation/results/run1/summary.md   the totals and every reply
"""

import csv
import json

from src import config

RESULTS = config.EVALUATION_DIR / "results"
ANSWERS = {"answer", "answer and refer"}      # these need a document
SCORES = ["id", "setup", "behaviour", "correctness", "faithfulness",
          "relevant_passages", "comment"]


def read_raw(run):
    """Return the saved replies of a run, or an empty list."""
    path = RESULTS / run / "raw.jsonl"
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def add_raw(run, row):
    """Add one reply to the end of the file. Nothing is ever replaced."""
    path = RESULTS / run / "raw.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as file:
        file.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_scores(run):
    """Return the scores by (test, setup)."""
    path = RESULTS / run / "scores.csv"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8-sig", newline="") as file:
        return {(row["id"], row["setup"]): row for row in csv.DictReader(file)}


def write_scores(run, scores):
    """Save all scores, in the order of the tests."""
    path = RESULTS / run / "scores.csv"
    with open(path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, SCORES)
        writer.writeheader()
        for key in sorted(scores, key=lambda key: (key[0], key[1] != "on")):
            writer.writerow(scores[key])


# --- What the program can work out without a person ---------------------

def needs_document(row):
    return row["expected"]["behaviour"] in ANSWERS


def has_claims(row):
    """Faithfulness needs a written answer. Fixed replies claim nothing."""
    return needs_document(row) and row["behaviour"] in ANSWERS


def same_behaviour(row):
    return int(row["behaviour"] == row["expected"]["behaviour"])


def source_found(row):
    """1 if an expected document is among the top three passages."""
    found = {passage["doc_id"] for passage in row["passages"]}
    return int(bool(found & set(row["expected"]["sources"])))


def concern_match(row):
    """1 if the concern and the agent are both right, or None."""
    if row["setup"] == "off" or row["expected"]["behaviour"] in ("crisis",
                                                                 "clarify"):
        return None
    return int(row["concern"] == row["expected"]["concern"]
               and row["agent"] == row["expected"]["agent"])
