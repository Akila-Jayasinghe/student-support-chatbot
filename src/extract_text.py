"""Turn the KDU PDFs in data/raw into plain text, and search that text.

Extract every PDF:   python -m src.extract_text
Search the text:     python -m src.extract_text --find "attendance"
"""

import argparse
import re

from pypdf import PdfReader

from src import config


def clean(text):
    """Remove extra spaces and empty lines left over from the PDF layout."""
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def extract_all():
    pdfs = sorted(config.RAW_DIR.glob("*.pdf"))
    if not pdfs:
        print(f"No PDFs found in {config.RAW_DIR}")
    for pdf in pdfs:
        reader = PdfReader(pdf)
        pages = [clean(page.extract_text() or "") for page in reader.pages]
        parts = [f"=== Page {number} ===\n{text}"
                 for number, text in enumerate(pages, start=1)]
        output = pdf.with_suffix(".txt")
        output.write_text("\n\n".join(parts), encoding="utf-8")

        words = sum(len(text.split()) for text in pages)
        empty = sum(1 for text in pages if not text)
        print(f"{pdf.name}: {len(pages)} pages, {words} words, "
              f"{empty} pages without text")


def find(phrase):
    """Print each line that contains the phrase, with the lines around it."""
    for file in sorted(config.RAW_DIR.glob("*.txt")):
        page = "?"
        lines = file.read_text(encoding="utf-8").splitlines()
        for number, line in enumerate(lines):
            if line.startswith("=== Page"):
                page = line.strip("= ")
            elif phrase.lower() in line.lower():
                around = " ".join(lines[max(0, number - 1):number + 3])
                print(f"\n[{file.stem}, {page}]\n{around}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--find", help="a word or phrase to look for")
    arguments = parser.parse_args()
    if arguments.find:
        find(arguments.find)
    else:
        extract_all()