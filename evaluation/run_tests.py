"""Ask every test question, and save the raw output before any scoring.

Run it from the project folder:
    python -m evaluation.run_tests
    python -m evaluation.run_tests --run run2 --only T03 T07

If it stops early, run the same command again. It continues where it stopped.
"""

import argparse
import csv
import subprocess
from datetime import datetime

from evaluation.results_store import add_raw, read_raw
from src import config
from src.pipeline import Chatbot

NAMES = {"unclear": "clarify"}     # the scoring rules call it "clarify"


def read_tests(name):
    with open(config.EVALUATION_DIR / name, encoding="utf-8",
              newline="") as file:
        return list(csv.DictReader(file))


def commit():
    """The Git commit of the tested code, with + if it was changed since."""
    def git(*words):
        return subprocess.run(["git", *words], cwd=config.ROOT, text=True,
                              capture_output=True).stdout.strip()
    changed = git("status", "--porcelain", "--untracked-files=no")
    return git("rev-parse", "--short", "HEAD") + ("+" if changed else "")


def passages(chatbot, trace):
    """Return the full text of the top three passages, from the trace."""
    chunks = {chunk["chunk_id"]: chunk for chunk in chatbot.retriever.chunks}
    found = []
    for step, decision in trace:
        if step.startswith("Passage "):
            score, *_, chunk_id = decision.split()
            fields = ("doc_id", "title", "label", "heading", "text")
            found.append({"number": int(step.split()[1]),
                          "chunk_id": chunk_id, "score": float(score),
                          **{name: chunks[chunk_id][name] for name in fields}})
    return found


def ask(chatbot, test, setup, version):
    """Ask one question, and return everything worth keeping."""
    result = chatbot.ask(test["question"], test["history"] or None,
                         use_ontology=setup == "on")
    if result.kind == "error":
        raise SystemExit(f"\nStopped at {test['id']}: {result.text}")
    trace = dict(result.trace)
    behaviour = NAMES.get(result.kind, result.kind)
    if behaviour == "answer" and result.referrals:
        behaviour = "answer and refer"
    concern = trace.get("Concern", "").split(" (")[0]
    return {
        "id": test["id"], "setup": setup, "area": test["area"],
        "type": test["type"], "language": test["language"],
        "history": test["history"], "question": test["question"],
        "expected": {
            "behaviour": test["behaviour"],
            "concern": test["concern"],
            "agent": test["agent"],
            "sources": [name for name in test["sources"].split("|") if name],
            "points": [point.strip() for point in
                       test["expected_points"].split(";")],
        },
        "behaviour": behaviour,
        "concern": "None" if concern in ("", "none of these") else concern,
        "agent": trace["Rule"].split()[-1] if "Rule" in trace else "None",
        "reply": result.text, "english": result.english,
        "referrals": [f"{service.title}: {service.contact}"
                      for service in result.referrals],
        "cited": [number for number, _ in result.sources],
        "passages": passages(chatbot, result.trace),
        "trace": result.trace, "seconds": round(result.seconds, 2),
        "model": config.LLM_MODEL, "commit": version,
        "asked": datetime.now().isoformat(" ", "seconds"),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", default="run1", help="name of this run")
    parser.add_argument("--only", nargs="+", help="some tests, such as T03")
    parser.add_argument("--questions", default="test_questions.csv")
    options = parser.parse_args()

    tests = read_tests(options.questions)
    unknown = set(options.only or []) - {test["id"] for test in tests}
    if unknown:
        raise SystemExit(f"Unknown test: {', '.join(sorted(unknown))}")
    jobs = [(test, setup) for test in tests for setup in ("on", "off")
            if (setup == "on" or test["compare"] == "yes")
            and (not options.only or test["id"] in options.only)]
    saved = {(row["id"], row["setup"]) for row in read_raw(options.run)}
    jobs = [job for job in jobs if (job[0]["id"], job[1]) not in saved]
    if not jobs:
        raise SystemExit(f"{options.run} is complete. Raw output is never "
                         "replaced. Use --run run2 for a new run.")

    version = commit()
    print("Loading the models...")
    chatbot = Chatbot()
    chatbot.translator.load()
    # A first question loads the language model, so the times are fair
    warm_up = chatbot.ask("How do I renew my passport?")
    if warm_up.kind == "error":
        raise SystemExit(warm_up.text)
    print(f"{len(jobs)} replies to collect, code version {version}\n")
    for test, setup in jobs:
        row = ask(chatbot, test, setup, version)
        add_raw(options.run, row)
        print(f"{row['id']}  ontology {setup:<3}  {row['seconds']:5.1f} s  "
              f"{row['behaviour']}")
    print(f"\nSaved in evaluation/results/{options.run}/raw.jsonl")


if __name__ == "__main__":
    main()
