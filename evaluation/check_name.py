"""Check how the chatbot handles its name and questions about itself.

Run it from the project folder:  python -m evaluation.check_name
"""

import csv

from src import config
from src.identity import kind_of, without_name
from src.pipeline import Chatbot

OLDER = ["test_questions", "practice_questions", "concern_questions",
         "safety_messages", "language_messages"]


def read(name):
    path = config.EVALUATION_DIR / f"{name}.csv"
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def check_older():
    """The name must not change what the older messages do."""
    for name in OLDER:
        messages = [row.get("question") or row["message"]
                    for row in read(name)]
        changed = [text for text in messages
                   if without_name(text) != text.strip() or kind_of(text)]
        print(f"{name:<20} {len(messages):>3} messages, "
              f"{len(changed)} changed {changed or ''}")


def check_new():
    chatbot = Chatbot()
    rows = read("name_messages")
    right = {}
    print()
    for row in rows:
        result = chatbot.ask(row["message"])
        ok = (without_name(row["message"]) == row["without_name"]
              and result.kind == row["kind"])
        right.setdefault(row["kind"], []).append(ok)
        if not ok:
            print(f"WRONG {row['id']} {row['message']}\n"
                  f"      got {result.kind}: {without_name(row['message'])}")
    for kind, results in right.items():
        print(f"{kind:<14} {sum(results)} of {len(results)} right")


if __name__ == "__main__":
    print()
    check_older()
    check_new()
