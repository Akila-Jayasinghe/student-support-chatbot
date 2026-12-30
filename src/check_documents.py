"""Check the documents before they go into the knowledge base.

Run it from the project folder:  python -m src.check_documents
"""

import csv
import re
import sys

from src import config

LABELS = {config.LABEL_OFFICIAL, config.LABEL_PUBLIC, config.LABEL_SYNTHETIC}
COLUMNS = ["doc_id", "file", "title", "label", "publisher", "url",
           "published", "checked"]
# Sri Lankan mobile and office numbers, such as 071 234 5678 or 011 234 5678
PHONE = re.compile(r"\b0\d{2}[\s-]?\d{3}[\s-]?\d{4}\b")
SAMPLE_PHONE = "0000000000"
SAMPLE_NOTICE = "Sample contact, not real"


def check():
    problems = []
    with open(config.SOURCES_CSV, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    listed = {row["file"] for row in rows}
    on_disk = {path.name for path in config.DOCUMENTS_DIR.glob("*.md")}
    problems += [f"{name} is not listed in sources.csv" for name in on_disk - listed]
    problems += [f"{name} is listed but does not exist" for name in listed - on_disk]

    for row in rows:
        name = row["file"]
        problems += [f"{name}: '{column}' is empty"
                     for column in COLUMNS if not row[column].strip()]
        if row["label"] not in LABELS:
            problems.append(f"{name}: unknown label '{row['label']}'")
        if name not in on_disk:
            continue

        text = (config.DOCUMENTS_DIR / name).read_text(encoding="utf-8")
        sections = re.findall(r"^## ", text, flags=re.MULTILINE)
        for number in PHONE.findall(text):
            if re.sub(r"\D", "", number) != SAMPLE_PHONE:
                problems.append(f"{name}: contains the phone number {number}")
        if row["label"] == config.LABEL_SYNTHETIC and "synthetic sample" not in text.lower():
            problems.append(f"{name}: does not say that it is a synthetic sample")
        for line in text.splitlines():
            made_up = "example.com" in line or SAMPLE_PHONE in re.sub(r"\D", "", line)
            if made_up and SAMPLE_NOTICE not in line:
                problems.append(f"{name}: a sample contact has no notice")
        print(f"{row['label']:<17} {len(sections):>2} sections "
              f"{len(text.split()):>5} words  {name}")

    print()
    for problem in problems:
        print("PROBLEM:", problem)
    print(f"{len(rows)} documents, {len(problems)} problems")
    return not problems


if __name__ == "__main__":
    sys.exit(0 if check() else 1)