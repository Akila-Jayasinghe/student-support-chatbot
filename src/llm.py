"""Send messages to the language model that runs in Ollama on this computer.

Try it:  python -m src.llm "How much attendance do I need?"
"""

import sys
import time
from dataclasses import dataclass

import ollama

from src import config

KEEP_LOADED = "30m"   # keep the model in memory between questions


class ModelError(Exception):
    """The model could not answer. The message says what to do."""


@dataclass
class Reply:
    text: str
    seconds: float
    tokens: int


def chat(messages):
    """Send the messages and return the reply with its response time."""
    start = time.perf_counter()
    try:
        answer = ollama.chat(model=config.LLM_MODEL, messages=messages,
                             options=config.LLM_OPTIONS,
                             keep_alive=KEEP_LOADED)
    except ollama.ResponseError as error:
        help_text = (f" Run: ollama pull {config.LLM_MODEL}"
                     if error.status_code == 404 else " Please try again.")
        raise ModelError(f"Ollama reported: {error.error}.{help_text}")
    except ConnectionError:
        raise ModelError("Ollama is not running. Open the Ollama app first.")
    return Reply(text=answer.message.content.strip(),
                 seconds=time.perf_counter() - start,
                 tokens=answer.eval_count or 0)


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "How much attendance do I need?"
    try:
        reply = chat([{"role": "user", "content": question}])
    except ModelError as problem:
        sys.exit(str(problem))
    print(reply.text)
    print()
    print(f"[{config.LLM_MODEL}, {reply.tokens} tokens, {reply.seconds:.1f} s]")