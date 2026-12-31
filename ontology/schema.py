"""The classes, relationships and properties of the student support ontology.

See the class list:  python -m ontology.schema
"""

from owlready2 import (
    AllDisjoint,
    AnnotationProperty,
    DataProperty,
    FunctionalProperty,
    ObjectProperty,
    SymmetricProperty,
    Thing,
    World,
)

IRI = "http://example.org/student_support.owl"


def create_schema():
    """Return a new ontology that has its structure but no facts yet."""
    onto = World().get_ontology(IRI)

    with onto:
        # --- Classes: the kinds of things we describe -------------------
        class Student(Thing): pass

        class StudentConcern(Thing): pass
        class AcademicConcern(StudentConcern): pass
        class ExamConcern(StudentConcern): pass
        class WellbeingConcern(StudentConcern): pass
        class AdjustmentConcern(StudentConcern): pass
        class FinancialConcern(StudentConcern): pass
        class ServiceConcern(StudentConcern): pass
        class CrisisConcern(StudentConcern): pass

        class SupportResource(Thing): pass
        class GuidanceDocument(SupportResource): pass

        class ReferralService(Thing): pass

        class Severity(Thing): pass

        class Agent(Thing): pass
        class GuidanceAgent(Agent): pass
        class ReferralAgent(Agent): pass
        class SafetyAgent(Agent): pass

        # One thing cannot belong to two of these groups
        AllDisjoint([Student, StudentConcern, SupportResource,
                     ReferralService, Severity, Agent])
        AllDisjoint([GuidanceAgent, ReferralAgent, SafetyAgent])

        # --- Relationships: how the things are connected ----------------
        class hasConcern(ObjectProperty):
            domain, range = [Student], [StudentConcern]

        class hasSeverity(ObjectProperty, FunctionalProperty):
            domain, range = [StudentConcern], [Severity]

        class recommendsResource(ObjectProperty):
            domain, range = [StudentConcern], [SupportResource]

        class applicableConcern(ObjectProperty):
            domain, range = [SupportResource], [StudentConcern]
            inverse_property = recommendsResource

        class supportedBy(ObjectProperty):
            domain, range = [StudentConcern], [ReferralService]

        class relatedConcern(ObjectProperty, SymmetricProperty):
            domain, range = [StudentConcern], [StudentConcern]

        class describedIn(ObjectProperty):
            domain, range = [ReferralService], [GuidanceDocument]

        # These three stay empty here. The rules fill them in.
        class requiresReferral(ObjectProperty):
            domain, range = [StudentConcern], [ReferralService]

        class handledBy(ObjectProperty):
            domain, range = [StudentConcern], [Agent]

        class assignedTo(ObjectProperty):
            domain, range = [Student], [Agent]

        # --- Properties: facts about one thing --------------------------
        class title(DataProperty, FunctionalProperty): range = [str]
        class description(DataProperty, FunctionalProperty): range = [str]
        class source(DataProperty, FunctionalProperty): range = [str]
        class sourceType(DataProperty, FunctionalProperty): range = [str]
        class effectiveDate(DataProperty, FunctionalProperty): range = [str]
        class eligibility(DataProperty, FunctionalProperty): range = [str]
        class contact(DataProperty, FunctionalProperty): range = [str]
        class severityLevel(DataProperty, FunctionalProperty): range = [int]

        # Words that students use, tagged as English, Sinhala or Tamil.
        # An annotation, because the reasoner rejects tagged text in a
        # normal text property.
        class synonym(AnnotationProperty): pass

    return onto


def print_classes(cls, depth=0):
    print("  " * depth + cls.name)
    for child in sorted(cls.subclasses(), key=lambda c: c.name):
        print_classes(child, depth + 1)


if __name__ == "__main__":
    ontology = create_schema()
    for top in ontology.classes():
        if top.is_a == [Thing]:
            print_classes(top)
    print()
    print(f"{len(list(ontology.classes()))} classes, "
          f"{len(list(ontology.object_properties()))} relationships, "
          f"{len(list(ontology.data_properties()))} data properties, "
          f"{len(list(ontology.annotation_properties()))} annotation property")