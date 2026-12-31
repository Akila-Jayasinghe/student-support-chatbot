"""Find the passages that best match a question.

Try it:  python -m src.retriever "How much attendance do I need?"
"""

import sys

from src import config
from src.ingest import embed, load, load_model


class Retriever:
    """Keeps the model and the index in memory, so each search is fast."""

    def __init__(self):
        self.model = load_model()
        self.index, self.chunks = load()

    def rank(self, question, top_k=config.TOP_K):
        """Return the closest chunks, each with its score, best first."""
        vector = embed(self.model, [question], config.QUERY_PREFIX)
        scores, places = self.index.search(vector, top_k)
        return [{**self.chunks[place], "score": float(score)}
                for score, place in zip(scores[0], places[0])]

    def search(self, question, top_k=config.TOP_K,
               min_score=config.MIN_SCORE):
        """Like rank, but leave out passages below the cut-off score."""
        return [passage for passage in self.rank(question, top_k)
                if min_score is None or passage["score"] >= min_score]


def show(passage, used):
    mark = "used" if used else "below the cut-off"
    print(f"{passage['score']:.3f}  [{passage['label']}] {passage['title']}")
    print(f"       {passage['heading']} ({passage['chunk_id']}, {mark})")
    print(f"       {passage['text'][:150]}...")
    print()


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "How much attendance do I need?"
    retriever = Retriever()
    used = {passage["chunk_id"] for passage in retriever.search(question)}

    print()
    print(f"Question: {question}")
    print(f"Cut-off:  {config.MIN_SCORE}")
    print()
    for passage in retriever.rank(question):
        show(passage, passage["chunk_id"] in used)
    if not used:
        print("Nothing reached the cut-off, so the chatbot has no source.")