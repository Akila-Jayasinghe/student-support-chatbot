"""Fill the ontology with facts and save it as student_support.owl.

Run it from the project folder:  python -m ontology.build_ontology
"""

import csv
import sys

from owlready2 import AllDifferent, World, locstr

from ontology.rules import add_rules
from ontology.schema import IRI, create_schema
from src import config

FOLDER = config.ONTOLOGY_FILE.parent
SEVERITIES = {"Low": 1, "Moderate": 2, "High": 3, "Critical": 4}

# Documents that apply only to some students
APPLIES_TO = {
    "rules2024": "Intake 41 onwards",
    "amendment2025": "Students under the 2021 and 2024 rules",
    "handbook2023": "Day scholars",
    "handbook2025": "Written for the Department of Social Sciences, Intake 42",
    "engineering2025": "Written for the Department of Mechanical Engineering",
    "admission2026": "Applicants for Intake 44",
    "fees2025": "Day scholars in Intake 43",
    "exit2025": "Day scholars from Intake 43 onwards",
    "loans2025": "Students at the listed institutes. KDU is not listed",
    "crisis": "Anyone in Sri Lanka",
}


def read(path):
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def split(text):
    return [part.strip() for part in text.split("|") if part.strip()]


def build():
    onto = create_schema()

    def find(name, kind):
        """Return a fact that already exists, or stop with a clear message."""
        thing = onto[name]
        if thing is None or not isinstance(thing, kind):
            sys.exit(f"PROBLEM: '{name}' is not a known {kind.name}")
        return thing

    with onto:
        levels = [onto.Severity(name, severityLevel=number)
                  for name, number in SEVERITIES.items()]
        AllDifferent(levels)

        # One worker for each agent role
        onto.GuidanceAgent("guidanceAgent",
                           description="Answers from the documents")
        onto.ReferralAgent("referralAgent",
                           description="Answers and refers to a person")
        onto.SafetyAgent("safetyAgent",
                         description="Gives the fixed crisis reply")

        for row in read(config.SOURCES_CSV):
            onto.GuidanceDocument(
                row["doc_id"], title=row["title"], source=row["url"],
                description=row["notes"], sourceType=row["label"],
                effectiveDate=row["published"],
                eligibility=APPLIES_TO.get(row["doc_id"], "All students"))

        for row in read(FOLDER / "services.csv"):
            onto.ReferralService(
                row["id"], title=row["title"], description=row["description"],
                contact=row["contact"], eligibility=row["eligibility"],
                describedIn=[find(row["document"], onto.GuidanceDocument)])

        rows = read(FOLDER / "concerns.csv")
        for row in rows:
            kind = onto[row["class"]]
            if kind is None or onto.StudentConcern not in kind.ancestors():
                sys.exit(f"PROBLEM: '{row['class']}' is not a concern class")
            concern = kind(row["id"], title=row["title"],
                           description=row["description"])
            concern.hasSeverity = find(row["severity"], onto.Severity)
            concern.recommendsResource = [
                find(name, onto.GuidanceDocument)
                for name in split(row["documents"])]
            concern.supportedBy = [find(name, onto.ReferralService)
                                   for name in split(row["services"])]
            concern.synonym = [locstr(word, language)
                               for language in ("en", "si", "ta")
                               for word in split(row[f"synonyms_{language}"])]

        # Every concern exists now, so they can be connected to each other
        for row in rows:
            onto[row["id"]].relatedConcern = [
                find(name, onto.StudentConcern)
                for name in split(row["related"])]

        # A fictional student, used to show the rules in step 7
        onto.Student("exampleStudent",
                     description="Fictional student for demonstration",
                     hasConcern=[onto.ExamStress])

    add_rules(onto)
    onto.save(file=str(config.ONTOLOGY_FILE), format="rdfxml")

def report():
    """Read the saved file again, to prove that everything was stored."""
    with open(config.ONTOLOGY_FILE, "rb") as file:
        onto = World().get_ontology(IRI).load(fileobj=file)
    concerns = sorted(onto.StudentConcern.instances(), key=lambda c: c.name)

    for concern in concerns:
        words = {"en": 0, "si": 0, "ta": 0}
        for word in concern.synonym:
            words[word.lang] += 1
        print(f"{concern.title:<28} {concern.hasSeverity.name:<9}"
              f"{len(concern.recommendsResource)} documents, "
              f"{len(concern.supportedBy)} services, "
              f"words: {words['en']} en, {words['si']} si, {words['ta']} ta")

    print()
    print(f"Classes:       {len(list(onto.classes()))}")
    print(f"Relationships: {len(list(onto.object_properties()))}")
    print(f"Properties:    {len(list(onto.data_properties()))} data, "
          f"{len(list(onto.annotation_properties()))} annotation")
    print(f"Instances:     {len(list(onto.individuals()))} "
          f"({len(concerns)} concerns, "
          f"{len(onto.GuidanceDocument.instances())} documents, "
          f"{len(onto.ReferralService.instances())} services)")
    print(f"Rules:         {len(list(onto.rules()))}")
    print(f"Saved to {config.ONTOLOGY_FILE.relative_to(config.ROOT)}")

if __name__ == "__main__":
    build()
    report()