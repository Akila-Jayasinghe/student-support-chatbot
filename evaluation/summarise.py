"""Work out the totals of a scored test run.

Run it from the project folder:  python -m evaluation.summarise
It also writes evaluation/results/run1/summary.md with every reply.
"""

import argparse
from statistics import mean

from evaluation import results_store as store
from src import config


def measures(row, score):
    """Return every measure of one reply. None means "not scored"."""
    relevant = score["relevant_passages"]
    marked = 0 if relevant in ("-", "none") else len(relevant.split("|"))
    faithful = score["faithfulness"]
    return {
        "Correct behaviour": int(score["behaviour"]),
        "Correctness (0 to 2)": int(score["correctness"]),
        "Faithfulness (0 to 2)": None if faithful == "-" else int(faithful),
        "Precision@3": marked / config.TOP_K if relevant != "-" else None,
        "Source found": (store.source_found(row)
                         if store.needs_document(row) else None),
        "Concern match": store.concern_match(row),
        "Seconds": row["seconds"],
    }


NAMES = ["Correct behaviour", "Correctness (0 to 2)", "Faithfulness (0 to 2)",
         "Precision@3", "Source found", "Concern match", "Seconds"]
COUNTED = {"Correct behaviour", "Source found", "Concern match"}


def total(name, rows):
    """Return a count such as "21/23", or a mean with the number of replies."""
    values = [row["measures"][name] for row in rows
              if row["measures"][name] is not None]
    if not values:
        return "-"
    if name in COUNTED:
        return f"{sum(values)}/{len(values)}"
    digits = 1 if name == "Seconds" else 2
    return f"{mean(values):.{digits}f} (n={len(values)})"


def table(groups):
    """Return rows of text: one line for each measure."""
    return [["Measure", *groups]] + [
        [name, *(total(name, rows) for rows in groups.values())]
        for name in NAMES]


def compare(on, off):
    """Say on which tests the ontology changed a score."""
    lines = []
    before = {row["id"]: row["measures"] for row in off}
    for name in ("Correct behaviour", "Correctness (0 to 2)", "Precision@3"):
        better, worse, same = [], [], 0
        for row in on:
            new, old = row["measures"][name], before[row["id"]][name]
            if new is None or new == old:
                same += 1
            else:
                (better if new > old else worse).append(row["id"])
        lines.append(f"{name}: better {' '.join(better) or 'none'}; "
                     f"worse {' '.join(worse) or 'none'}; same {same}")
    return lines


def markdown(lines):
    head, *body = lines
    return "\n".join("| " + " | ".join(line) + " |" for line in
                     [head, ["---"] * len(head), *body]) + "\n"


def one_reply(row):
    """Return one reply with its scores, for the summary file."""
    values = ", ".join(f"{name} {value:.2f}" if isinstance(value, float)
                       else f"{name} {value}"
                       for name, value in row["measures"].items()
                       if value is not None)
    parts = [f"### {row['id']}, ontology {row['setup']}",
             *([f"Earlier message: {row['history']}"] if row["history"] else []),
             f"**Question:** {row['question']}",
             f"**Expected:** {row['expected']['behaviour']}. "
             + "; ".join(row["expected"]["points"]),
             f"**Reply ({row['behaviour']}):** {row['reply']}"]
    if row["english"]:
        parts.append(f"**Before translation:** {row['english']}")
    if row["referrals"]:
        parts.append("**People to contact:** " + "; ".join(row["referrals"]))
    if row["passages"]:
        parts.append("**Passages:** " + ", ".join(
            passage["chunk_id"] for passage in row["passages"]))
    parts.append(f"**Scores:** {values}")
    if row["comment"]:
        parts.append(f"**Comment:** {row['comment']}")
    return "\n\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", default="run1")
    run = parser.parse_args().run
    rows, scores = store.read_raw(run), store.read_scores(run)
    if not rows:
        raise SystemExit("First run: python -m evaluation.run_tests")
    missing = [f"{row['id']} ({row['setup']})" for row in rows
               if (row["id"], row["setup"]) not in scores]
    if missing:
        raise SystemExit(f"Not scored yet: {', '.join(missing)}")
    for row in rows:
        score = scores[row["id"], row["setup"]]
        row["measures"] = measures(row, score)
        row["comment"] = score["comment"]

    on = [row for row in rows if row["setup"] == "on"]
    off = [row for row in rows if row["setup"] == "off"]
    pairs = {row["id"] for row in off}
    both = [row for row in on if row["id"] in pairs]
    groups = {f"All {len(on)}": on}
    if off:
        groups |= {f"Same {len(off)}, on": both, f"Same {len(off)}, off": off}
    main_table = table(groups)
    changes = compare(both, off) if off else []
    low = [f"{row['id']} ({row['setup']})" for row in rows
           if 0 in (row["measures"]["Correct behaviour"],
                    row["measures"]["Correctness (0 to 2)"],
                    row["measures"]["Faithfulness (0 to 2)"])]

    print(f"\n{run}: {len(rows)} replies, model {rows[0]['model']}, "
          f"code {rows[0]['commit']}\n")
    for line in main_table:
        print("".join(f"{cell:<23}" if place == 0 else f"{cell:<15}"
                      for place, cell in enumerate(line)))
    print("\nWith the ontology on:")
    for line in changes:
        print(f"  {line}")
    print(f"\nA score of 0 in: {', '.join(low) or 'none'}")

    areas = {area: [row for row in on if row["area"] == area]
             for area in dict.fromkeys(row["area"] for row in on)}
    by_area = [["Area", "Tests", "Correct behaviour", "Correctness",
                "Seconds"]] + [
        [area, str(len(found)), total("Correct behaviour", found),
         total("Correctness (0 to 2)", found), total("Seconds", found)]
        for area, found in areas.items()]
    text = "\n".join([
        f"# Results of {run}", "",
        f"Model {rows[0]['model']}, code version {rows[0]['commit']}, asked "
        f"from {rows[0]['asked']} to {rows[-1]['asked']}.", "",
        "## Totals", "", markdown(main_table),
        *(["## The ontology switch", "", *(f"- {line}" for line in changes),
           ""] if changes else []),
        "## Areas, with the ontology on", "", markdown(by_area),
        "## Every reply", "", *(one_reply(row) for row in rows)])
    path = store.RESULTS / run / "summary.md"
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"\nSaved in evaluation/results/{run}/summary.md")


if __name__ == "__main__":
    main()
