"""Compare search with and without the ontology, for several boost values.

Run it from the project folder:  python -m evaluation.choose_boost
The test questions are not used here.
"""

import csv

from src import config, pipeline

FILES = ["practice_questions.csv", "cutoff_questions.csv"]
BOOSTS = [0.00, 0.01, 0.02, 0.03, 0.04]


def read_questions():
    """Return (question, the documents that answer it) for every row."""
    questions = []
    for name in FILES:
        path = config.EVALUATION_DIR / name
        with open(path, encoding="utf-8", newline="") as file:
            questions += [(row["question"], set(row["sources"].split("|")))
                          for row in csv.DictReader(file) if row["sources"]]
    return questions


if __name__ == "__main__":
    bot = pipeline.Chatbot()
    questions = [(question, wanted, bot.matcher.match(question).concern)
                 for question, wanted in read_questions()]
    matched = sum(concern is not None for _, _, concern in questions)

    print()
    print(f"{len(questions)} practice questions, {matched} with a concern")
    print()
    print("Boost   Right document found   First passage right   "
          "Passages from right documents")
    chosen = pipeline.BOOST
    for boost in BOOSTS:
        pipeline.BOOST = boost
        found = first = good = total = 0
        for question, wanted, concern in questions:
            passages = bot.search(question, concern)
            right = [passage["doc_id"] in wanted for passage in passages]
            found += any(right)
            first += bool(right) and right[0]
            good += sum(right)
            total += len(right)
        count = len(questions)
        print(f"{boost:<7.2f} {found:>8} of {count} {first:>17} of {count}"
              f" {good:>20} of {total}"
              f"{'  <- in pipeline.py' if boost == chosen else ''}")