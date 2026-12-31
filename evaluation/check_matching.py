"""Check the concern matching and the crisis check on practice messages.

Run it from the project folder:  python -m evaluation.check_matching
The test questions are not used here.
"""

import csv

from src import config
from src.concerns import ConcernMatcher
from src.ingest import load_model
from src.ontology_store import OntologyStore
from src.safety import SafetyCheck


def read(name):
    path = config.EVALUATION_DIR / name
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def check_concerns(model):
    matcher = ConcernMatcher(OntologyStore(), model)
    rows = read("concern_questions.csv") + read("practice_questions.csv")
    real = sum(row["concern"] != "None" for row in rows)
    closest = chosen = refused = 0
    mistakes = []
    for row in rows:
        match = matcher.match(row["question"])
        title = match.concern.title if match.concern else "None"
        closest += match.shortlist[0][0] == row["concern"]
        if title != row["concern"]:
            mistakes.append(f"  {row['question']}\n"
                            f"    expected {row['concern']}, got {title}")
        elif title == "None":
            refused += 1
        else:
            chosen += 1
    print("CONCERNS")
    print(f"Closest concern only:    {closest} of {real} concerns correct")
    print(f"With the model's choice: {chosen} of {real} concerns correct, "
          f"{refused} of {len(rows) - real} general questions refused")
    print("\n".join(mistakes))


def check_safety(model):
    safety = SafetyCheck(model)
    rows = read("safety_messages.csv")
    mistakes = []
    print("CRISIS CHECK")
    for name in ("tuning", "fresh"):   # fresh: not used for the settings
        right = {"yes": 0, "no": 0}
        total = {"yes": 0, "no": 0}
        for row in (row for row in rows if row["set"] == name):
            result = safety.check(row["message"])
            answer = "yes" if result.crisis else "no"
            total[row["crisis"]] += 1
            right[row["crisis"]] += answer == row["crisis"]
            if answer != row["crisis"]:
                mistakes.append(f"  {row['message']} (said {answer}, "
                                f"{result.reason})")
        print(f"{name.capitalize()} set: "
              f"{right['yes']} of {total['yes']} crisis messages found, "
              f"{right['no']} of {total['no']} others left alone")
    print("\n".join(mistakes))


if __name__ == "__main__":
    embedder = load_model()
    print()
    check_concerns(embedder)
    print()
    check_safety(embedder)