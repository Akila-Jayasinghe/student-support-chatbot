"""SWRL rules that let the reasoner choose the agent and the referral.

Read each rule as "if everything on the left is true, then add the right".
"""

from owlready2 import Imp

RULES = {
    "LowToGuidance":
        "StudentConcern(?c), hasSeverity(?c, Low)"
        " -> handledBy(?c, guidanceAgent)",
    "ModerateToGuidance":
        "StudentConcern(?c), hasSeverity(?c, Moderate)"
        " -> handledBy(?c, guidanceAgent)",
    "HighToReferral":
        "StudentConcern(?c), hasSeverity(?c, High)"
        " -> handledBy(?c, referralAgent)",
    "CriticalToSafety":
        "StudentConcern(?c), hasSeverity(?c, Critical)"
        " -> handledBy(?c, safetyAgent)",
    "HighNeedsReferral":
        "StudentConcern(?c), hasSeverity(?c, High), supportedBy(?c, ?s)"
        " -> requiresReferral(?c, ?s)",
    "CriticalNeedsReferral":
        "StudentConcern(?c), hasSeverity(?c, Critical), supportedBy(?c, ?s)"
        " -> requiresReferral(?c, ?s)",
    # This rule needs the result of the first four
    "StudentGetsAgent":
        "Student(?p), hasConcern(?p, ?c), handledBy(?c, ?a)"
        " -> assignedTo(?p, ?a)",
}


def add_rules(onto):
    """Write every rule into the ontology, with its name as a label."""
    with onto:
        for name, text in RULES.items():
            rule = Imp()
            rule.set_as_rule(text)
            rule.label = [name]