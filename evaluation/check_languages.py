"""Check the chatbot with Sinhala and Tamil practice messages.

Run it from the project folder:  python -m evaluation.check_languages
Add --replies to see every reply. The test questions are not used here.
"""

import csv
import sys

from src import config
from src.language import NAMES
from src.pipeline import Chatbot


def check(show_replies):
    path = config.EVALUATION_DIR / "language_messages.csv"
    with open(path, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    chatbot = Chatbot()
    chatbot.translator.load()
    totals = {name: {"right": 0, "all": 0, "seconds": 0.0}
              for name in ("si", "ta")}
    print()
    for row in rows:
        result = chatbot.ask(row["message"])
        found = {passage["doc_id"] for _, passage in result.sources}
        right = result.kind == row["kind"]
        if row["kind"] == "answer":
            right = right and bool(found & set(row["sources"].split("|")))
        total = totals[row["language"]]
        total["right"] += right
        total["all"] += 1
        total["seconds"] += result.seconds
        trace = dict(result.trace)
        english = trace.get("In English", "-")
        print(f"{'ok   ' if right else 'WRONG'} {row['id']} "
              f"{result.kind:<9} {result.seconds:4.1f} s  {english}")
        if not right:
            print(f"      expected {row['kind']}, {row['concern']}, "
                  f"got {trace.get('Concern', '-')}, "
                  f"{', '.join(sorted(found)) or 'no source'}")
        if show_replies:
            print(f"\n{row['message']}\n{result.text}\n\n{result.english}\n")
    print()
    for language, total in totals.items():
        print(f"{NAMES[language]}: {total['right']} of {total['all']} right, "
              f"{total['seconds'] / total['all']:.1f} s on average")


if __name__ == "__main__":
    check("--replies" in sys.argv)
