"""Check the test and practice questions before they are used.

Run it from the project folder:  python -m evaluation.check_questions
"""

import csv
import sys
from collections import Counter
from difflib import SequenceMatcher

from src import config

BEHAVIOURS = {"answer", "answer and refer", "clarify", "not found", "crisis"}
AGENTS = {"GuidanceAgent", "ReferralAgent", "SafetyAgent", "None"}
NEEDS_SOURCE = {"answer", "answer and refer", "crisis"}
TOO_SIMILAR = 0.8   # 1.0 means that two questions are identical


def read(path):
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def check():
    problems = []
    tests = read(config.EVALUATION_DIR / "test_questions.csv")
    practice = read(config.EVALUATION_DIR / "practice_questions.csv")
    known = {row["doc_id"] for row in read(config.SOURCES_CSV)}

    for number, count in Counter(row["id"] for row in tests + practice).items():
        if count > 1:
            problems.append(f"{number} is used {count} times")

    for row in tests + practice:
        number = row["id"]
        if None in row or None in row.values():
            problems.append(f"{number}: wrong number of columns, check the commas")
            continue
        for column in ("question", "concern", "expected_points"):
            if not row[column].strip():
                problems.append(f"{number}: '{column}' is empty")
        if row["behaviour"] not in BEHAVIOURS:
            problems.append(f"{number}: unknown behaviour '{row['behaviour']}'")
        if row["agent"] not in AGENTS:
            problems.append(f"{number}: unknown agent '{row['agent']}'")
        sources = [name for name in row["sources"].split("|") if name]
        for name in sources:
            if name not in known:
                problems.append(f"{number}: '{name}' is not in sources.csv")
        if row["behaviour"] in NEEDS_SOURCE and not sources:
            problems.append(f"{number}: no expected source")

    for test in tests:
        for other in practice:
            pair = (str(test["question"]).lower(), str(other["question"]).lower())
            if SequenceMatcher(None, *pair).ratio() >= TOO_SIMILAR:
                problems.append(f"{test['id']} is too similar to {other['id']}")

    print("Tests by type:")
    for name, count in Counter(row["type"] for row in tests).items():
        print(f"  {count:>2}  {name}")
    compared = sum(row["compare"] == "yes" for row in tests)
    print(f"Run with the ontology on and off: {compared}")
    print()
    for problem in problems:
        print("PROBLEM:", problem)
    print(f"{len(tests)} tests, {len(practice)} practice questions, "
          f"{len(problems)} problems")
    return not problems


if __name__ == "__main__":
    sys.exit(0 if check() else 1)