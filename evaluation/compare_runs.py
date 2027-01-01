"""Compare two runs with the measures that need no scoring by hand.

Run it from the project folder:
    python -m evaluation.compare_runs run1 run2_all

It shows whether a fix for some questions made other questions worse.
"""

import sys

from evaluation import results_store as store

MEASURES = {
    "Behaviour": store.same_behaviour,
    "Source found": lambda row: (store.source_found(row)
                                 if store.needs_document(row) else None),
    "Concern match": store.concern_match,
}


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Give two runs, such as: run1 run2_all")
    before, after = ({(row["id"], row["setup"]): row
                      for row in store.read_raw(name)}
                     for name in sys.argv[1:])
    shared = [key for key in before if key in after]
    if not shared:
        raise SystemExit("These runs have no question in common.")
    print(f"\n{len(shared)} replies in both runs, scored by the program only\n")
    print(f"{'Measure':<22}{sys.argv[1]:<12}{sys.argv[2]:<12}")
    changes = []
    for setup in ("on", "off"):
        keys = [key for key in shared if key[1] == setup]
        for name, measure in MEASURES.items():
            pairs = [(key[0], measure(before[key]), measure(after[key]))
                     for key in keys]
            pairs = [pair for pair in pairs if pair[1] is not None]
            if not pairs:
                continue
            old, new = (sum(pair[place] for pair in pairs) for place in (1, 2))
            print(f"{name + ', ' + setup:<22}"
                  f"{f'{old}/{len(pairs)}':<12}{f'{new}/{len(pairs)}':<12}")
            changes += [f"{number} ({setup}): {name} is now "
                        f"{'right' if now else 'wrong'}"
                        for number, was, now in pairs if was != now]
    other = [f"{key[0]} ({key[1]})" for key in shared
             if before[key]["reply"] != after[key]["reply"]]
    print(f"\nWord for word the same: {len(shared) - len(other)} "
          f"of {len(shared)}")
    print(f"Different words: {', '.join(other) or 'none'}")
    print("\nChanges in a measure:")
    print("\n".join(f"  {line}" for line in changes) or "  none")


if __name__ == "__main__":
    main()
