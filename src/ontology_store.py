"""Load the ontology, run the reasoner once, and answer questions about it.

See the facts that the reasoner added:  python -m src.ontology_store
"""

from dataclasses import dataclass

import jdk4py
import owlready2
from owlready2 import World, sync_reasoner_pellet

from src import config

owlready2.JAVA_EXE = str(jdk4py.JAVA)   # Pellet is a Java program
IRI = "http://example.org/student_support.owl"


@dataclass
class Service:
    title: str
    contact: str
    eligibility: str


@dataclass
class Concern:
    """Everything the chatbot needs to know about one concern."""
    title: str
    description: str
    kind: str              # its class, such as ExamConcern
    severity: str
    agent: str             # chosen by the reasoner
    must_refer: bool       # chosen by the reasoner
    services: list         # the places that can help
    documents: list        # doc_id values from sources.csv
    related: list          # titles of related concerns
    synonyms: list         # (word, language) pairs


def load():
    """Read the .owl file into a new, empty world."""
    if not config.ONTOLOGY_FILE.exists():
        raise SystemExit("First run: python -m ontology.build_ontology")
    with open(config.ONTOLOGY_FILE, "rb") as file:
        return World().get_ontology(IRI).load(fileobj=file)


def reason(onto):
    """Run Pellet. It adds the facts that follow from the rules."""
    sync_reasoner_pellet(onto.world, infer_property_values=True, debug=0)


def rule_facts(onto):
    """Return the facts that only the rules can create, as sorted text."""
    facts = []
    for name in ("handledBy", "requiresReferral", "assignedTo"):
        for subject, value in onto[name].get_relations():
            facts.append(f"{subject.name} {name} {value.name}")
    return sorted(facts)


class OntologyStore:
    """The ontology after reasoning, copied into plain Python objects."""

    def __init__(self):
        self.onto = load()
        reason(self.onto)
        found = [self._read(item)
                 for item in self.onto.StudentConcern.instances()]
        self.concerns = {concern.title: concern
                         for concern in sorted(found, key=lambda c: c.title)}

    def _read(self, item):
        if len(item.handledBy) != 1:
            raise ValueError(f"{item.name} needs exactly one agent")
        return Concern(
            title=item.title,
            description=item.description,            kind=item.is_a[0].name,
            severity=item.hasSeverity.name,
            agent=item.handledBy[0].is_a[0].name,
            must_refer=bool(item.requiresReferral),
            services=[Service(s.title, s.contact, s.eligibility)
                      for s in item.supportedBy],
            documents=[d.name for d in item.recommendsResource],
            related=sorted(c.title for c in item.relatedConcern),
            synonyms=[(str(word), word.lang) for word in item.synonym])

    def get(self, title):
        """Return one concern, or None if the title is unknown."""
        return self.concerns.get(title)

    def referrals(self):
        """Ask with SPARQL: which concerns must be referred, and where?"""
        query = f"""
            PREFIX s: <{IRI}#>
            SELECT ?concern ?service ?contact WHERE {{
                ?c s:requiresReferral ?s .
                ?c s:title ?concern .
                ?s s:title ?service .
                ?s s:contact ?contact .
            }} ORDER BY ?concern ?service"""
        return list(self.onto.world.sparql(query))


if __name__ == "__main__":
    before = rule_facts(load())
    store = OntologyStore()
    after = rule_facts(store.onto)

    print(f"Facts from the rules before reasoning: {len(before)}")
    print(f"Facts from the rules after reasoning:  {len(after)}")
    print()
    for concern in store.concerns.values():
        refer = "refer" if concern.must_refer else "-"
        print(f"{concern.title:<28} {concern.severity:<9} "
              f"{concern.agent:<14} {refer}")
    print()
    print("SPARQL: who must be referred, and where?")
    for concern, service, contact in store.referrals():
        print(f"  {concern}: {service}")
    print()
    for fact in after:
        if fact.startswith(("SuicidalThoughts", "exampleStudent")):
            print("Added by the reasoner:", fact)