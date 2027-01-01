"""The whole chatbot: from one message to one reply, with every decision.

Try it:
    python -m src.pipeline "My hands shake when the exam starts."
    python -m src.pipeline --no-ontology "My hands shake when the exam starts."
    python -m src.pipeline --after "How do I pay my fees?" "What if I am late?"
    python -m src.pipeline "මට රෑට නින්ද යන්නේ නෑ."
"""

import argparse
import time
from dataclasses import dataclass, field, replace

from ontology.rules import RULES
from src import config
from src.answers import write_answer
from src.concerns import ConcernMatcher
from src.dialogue import CLARIFY, is_follow_up, is_unclear, not_found_reply, stand_alone  # noqa: F401
from src.identity import kind_of, reply, without_name
from src.language import NAMES, language_of
from src.llm import ModelError
from src.ontology_store import OntologyStore
from src.retriever import Retriever
from src.safety import SafetyCheck
from src.translate import Translator

OWN_WORDS = ("crisis", "introduction", "thanks")   # never translated
BOOST = 0.03   # extra score for documents that the ontology recommends
URGENT = "If you need urgent help, call 1926 or 1333 now."
SUPPORT = ("If things feel too heavy, you can call or text 1926 at any time. "
           "It is free and confidential.")


@dataclass
class Result:
    kind: str = ""         # answer, crisis, unclear, not found, error,
                           # introduction or thanks
    text: str = ""
    sources: list = field(default_factory=list)    # (number, passage)
    referrals: list = field(default_factory=list)  # services from the ontology
    trace: list = field(default_factory=list)      # (step, decision)
    seconds: float = 0.0
    language: str = "en"   # en, si or ta
    english: str = ""      # the reply before it was translated


def rule_for(severity):
    """Return the name of the ontology rule that chooses the agent."""
    for name, text in RULES.items():
        if f"hasSeverity(?c, {severity})" in text and "handledBy" in text:
            return name


class Chatbot:
    """Loads every part once, then answers one message at a time."""

    def __init__(self):
        self.retriever = Retriever()
        model = self.retriever.model      # all parts share one model
        self.safety = SafetyCheck(model)
        self.matcher = ConcernMatcher(OntologyStore(), model)
        self.translator = Translator()    # its model loads at the first use

    def ask(self, message, earlier=None, use_ontology=True, trace=None):
        """Answer a message. "earlier" is the student's message before it.

        The web page gives its own "trace" list, to show each step live."""
        start = time.perf_counter()
        message = without_name(message)
        earlier = earlier and without_name(earlier)
        if earlier and kind_of(earlier):
            earlier = None     # "Hi" or "Who are you?" is no context
        result = Result(trace=[] if trace is None else trace,
                        language=language_of(message))
        try:
            self._decide(result, message.strip(), earlier, use_ontology)
            if result.language != "en" and result.kind not in OWN_WORDS:
                self._translate(result)
        except ModelError as problem:
            result.kind = "error"
            urgent = self.translator.fixed_text(URGENT, result.language)
            result.text = f"{problem}\n\n{urgent}"
        result.seconds = time.perf_counter() - start
        return result

    def _decide(self, result, message, earlier, use_ontology):
        note = lambda step, decision: result.trace.append((step, decision))

        # 0. A greeting, a thank you, or a question about the chatbot itself.
        #    It must be the whole message, so it cannot hide a sign of danger
        kind = kind_of(message)
        if kind:
            note("About me", f"{kind}, so the fixed reply is used")
            result.kind, result.text = kind, reply(kind, message)
            return

        # 1. Safety comes first, and no setting can switch it off.
        #    The student's own words are checked before any translation
        original = message if result.language != "en" else None
        check = self.safety.check(message)
        sure = check.crisis and check.reason != "language model"
        if original and not sure:
            try:
                message = self.translator.to_english(original)
                earlier = earlier and self.translator.to_english(earlier)
            except ModelError:
                if not check.crisis:
                    raise
                sure = True    # without a translation, stay careful
        unclear = is_unclear(message)
        # A message such as "I have a problem" says too little for the model
        crisis = sure or (check.crisis and not unclear)
        note("Crisis check", f"{'YES' if crisis else 'no'} "
                             f"({check.reason}, {check.score:.3f})")
        if original and not crisis:
            note("Language", NAMES[result.language])
            note("In English", message)
            check = self.safety.check(message)     # a second chance to notice
            crisis = check.crisis and not (unclear and
                                           check.reason == "language model")
            note("Second check", f"{'YES' if crisis else 'no'} "
                                 f"({check.reason}, {check.score:.3f})")
        if crisis:
            result.kind = "crisis"
            result.text = self.safety.reply(original or message)
            return

        # 2. Ask back if the message says nothing about the need
        if unclear:
            note("Unclear", "no word says what the student needs")
            result.kind, result.text = "unclear", CLARIFY
            return

        # 3. Complete a follow-up with the message before it
        question = message
        if earlier and is_follow_up(message):
            question = stand_alone(message, earlier)
            note("Follow-up", question)

        # 4. Find the concern. The severity and agent come from the ontology
        match = self.matcher.match(question, original)
        concern = match.concern
        if concern and concern.agent == "SafetyAgent":
            note("Concern", f"{concern.title}, so the fixed reply is used")
            result.kind = "crisis"
            result.text = self.safety.reply(original or message)
            return
        # Remember this before the switch, so the 1926 line always stays
        wellbeing = concern and concern.kind == "WellbeingConcern"
        if not use_ontology:
            concern = None
            note("Ontology", "switched off")
        else:
            self._note_concern(note, match)

        # 5. Search, and give a small bonus to the recommended documents
        passages = self.search(question, concern)
        for number, passage in enumerate(passages, start=1):
            bonus = f" +{BOOST}" if passage["recommended"] else ""
            note(f"Passage {number}", f"{passage['score']:.3f}{bonus}  "
                                      f"{passage['chunk_id']}")
        if not passages:
            note("Search", f"nothing reached {config.MIN_SCORE}")

        # 6. Write the answer from these passages, or say "not found"
        answer = (write_answer(question, passages, short=bool(original))
                  if passages else None)
        if answer and answer.found:
            note("Answer", "uses passage " + ", ".join(
                str(number) for number, _ in answer.sources))
            result.kind, result.text = "answer", answer.text
            result.sources = answer.sources
            if concern and concern.must_refer:
                result.referrals = concern.services
        else:
            note("Answer", "not found")
            result.kind, result.text = "not found", not_found_reply(concern)
        if wellbeing:
            result.text += f"\n\n{SUPPORT}"   # a safety net for missed signs

    def _translate(self, result):
        """Put the reply into the language of the student."""
        result.english = result.text
        result.text, kept = self.translator.from_english(result.english,
                                                         result.language)
        result.referrals = [
            replace(service, contact=self.translator.fixed_text(
                service.contact, result.language))
            for service in result.referrals]
        left = f", {kept} sentences kept in English" if kept else ""
        result.trace.append(("Translation",
                             f"into {NAMES[result.language]}{left}"))

    def _note_concern(self, note, match):
        note("Closest", ", ".join(f"{title} {score:.3f}"
                                  for title, score in match.shortlist))
        concern = match.concern
        if concern is None:
            note("Concern", "none of these")
            return
        note("Concern", f"{concern.title} ({concern.kind})")
        note("Severity", concern.severity)
        note("Rule", f"{rule_for(concern.severity)} gives {concern.agent}")
        if concern.must_refer:
            note("Referral", ", ".join(service.title
                                       for service in concern.services))

    def search(self, question, concern):
        """Search all chunks. Recommended documents get a small bonus."""
        recommended = concern.documents if concern else []
        found = self.retriever.rank(question, len(self.retriever.chunks))
        for passage in found:
            passage["recommended"] = passage["doc_id"] in recommended
        total = lambda p: p["score"] + BOOST * p["recommended"]
        best = sorted(found, key=total, reverse=True)[:config.TOP_K]
        return [p for p in best if total(p) >= config.MIN_SCORE]


def show(result):
    """Print the reply and the trace."""
    print()
    print(f"REPLY ({result.kind}, {result.seconds:.1f} s)")
    print(result.text)
    for service in result.referrals:
        print(f"* {service.title}: {service.contact}")
    for number, passage in result.sources:
        print(f"[{number}] {passage['title']} ({passage['label']})")
    print()
    print("TRACE")
    for step, decision in result.trace:
        print(f"  {step:<13}{decision}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("message")
    parser.add_argument("--after", help="the message before this one")
    parser.add_argument("--no-ontology", action="store_true")
    options = parser.parse_args()
    show(Chatbot().ask(options.message, options.after,
                       use_ontology=not options.no_ontology))
