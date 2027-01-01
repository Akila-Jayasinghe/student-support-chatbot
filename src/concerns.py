"""Match a question to one concern in the ontology.

Try it:  python -m src.concerns "I miss home"
"""

import re
import sys
from dataclasses import dataclass

import numpy as np

from src.ingest import embed, load_model
from src.llm import ModelError, chat
from src.ontology_store import OntologyStore

QUERY = "query: "   # both sides are short messages, so both get this prefix
BEST_PHRASES = 3    # average the three closest phrases of each concern
SHORTLIST = 4       # how many concerns the language model may choose from

RULES = """You sort messages from university students by topic.
Choose the topic that best fits the message. Choose 0 if the message is a
general question, small talk, or fits no topic.
{hint}Reply with only the number."""

# Added only if Low mood is on the shortlist, so other messages stay the same
LOW_MOOD = "Low mood"
MOOD_HINT = """Lost interest or pulling away from people is a sign of low mood, even if the
message is also about studies.
"""


@dataclass
class Match:
    concern: object    # a Concern from the ontology, or None
    shortlist: list    # (title, score) of the closest concerns


class ConcernMatcher:
    """The ontology gives the words, and the model makes the last choice."""

    def __init__(self, store, model=None):
        self.model = model or load_model()
        self.concerns = list(store.concerns.values())
        phrases, owners = [], []
        for number, concern in enumerate(self.concerns):
            words = [word for word, language in concern.synonyms]
            for phrase in words + [concern.title, concern.description]:
                phrases.append(phrase)
                owners.append(number)
        self.vectors = embed(self.model, phrases, QUERY)
        self.owners = np.array(owners)

    def closest(self, *questions):
        """Rank all concerns by the similarity of their phrases."""
        # A translated question also comes in the words of the student
        vectors = embed(self.model, list(questions), QUERY)
        scores = (self.vectors @ vectors.T).max(axis=1)
        ranked = []
        for number, concern in enumerate(self.concerns):
            own = np.sort(scores[self.owners == number])[-BEST_PHRASES:]
            ranked.append((float(own.mean()), concern))
        return sorted(ranked, key=lambda pair: pair[0], reverse=True)

    def match(self, question, original=None):
        """Shortlist by similarity, then let the model choose or refuse."""
        texts = [question, original] if original else [question]
        best = self.closest(*texts)[:SHORTLIST]
        topics = "\n".join(
            f"{number}. {concern.title}: {concern.description}"
            for number, (score, concern) in enumerate(best, start=1))
        near_mood = any(concern.title == LOW_MOOD for score, concern in best)
        rules = RULES.format(hint=MOOD_HINT if near_mood else "")
        reply = chat([
            {"role": "system", "content": rules},
            {"role": "user", "content": f"Topics:\n0. None of these\n{topics}"
                                        f"\n\nMessage: {question}\n\nNumber:"},
        ])
        found = re.search(r"\d+", reply.text)
        choice = int(found.group()) if found else 0
        concern = best[choice - 1][1] if 1 <= choice <= len(best) else None
        return Match(concern, [(c.title, score) for score, c in best])


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "I miss home"
    matcher = ConcernMatcher(OntologyStore())
    try:
        result = matcher.match(question)
    except ModelError as problem:
        sys.exit(str(problem))

    print()
    print(f"Question: {question}")
    print()
    print("Closest concerns:")
    for title, score in result.shortlist:
        print(f"  {score:.3f}  {title}")
    print()
    if result.concern is None:
        print("Chosen: none of these")
    else:
        concern = result.concern
        print(f"Chosen:    {concern.title} ({concern.kind})")
        print(f"Severity:  {concern.severity}")
        print(f"Agent:     {concern.agent}")
        print(f"Referral:  {'yes' if concern.must_refer else 'no'}")
        print(f"Documents: {', '.join(sorted(concern.documents))}")
