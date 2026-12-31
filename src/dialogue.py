"""Small parts of a conversation: unclear messages, follow-ups, not found."""

import re

from src.llm import chat

# Words that do not say what the student needs
EMPTY_WORDS = set("""a about am an and any anyone are ask assist assistance
bad can could d do don don't everything feel for get give good got guide
guidance happened has have having hello help helping hey hi how i i'd i'm
i've in is issue issues it just know like little lot m me my need now of ok
okay please problem problems question questions really s situation some
somebody someone something stuck support t tell thank thanks that the there
things this to trouble ve want what with would wrong you your""".split())  # noqa: SIM905

CLARIFY = """I would like to help. What is it about?

- your studies or attendance
- an exam or a deadline
- how you feel, or life at KDU
- fees or money
- finding the right office or person

You can answer in one sentence. If you feel unsafe, call or text 1926 now."""

NOT_FOUND = ("I could not find reliable information about this in my "
             "documents, so I will not guess.")
ASK_KDU = "Your academic mentor or your faculty office may be able to tell you."

# Words that point back to the message before
POINTS_BACK = re.compile(
    r"^(and|but|so|then|also)\b|\b(what|how) (if|about)\b"
    r"|\b(it|its|that|this|those|these|they|them|there|then)\b",
    re.IGNORECASE)

FOLLOW_UP = """A student sends a new message to a KDU support chatbot.

Earlier message: {earlier}
New message: {message}

If the new message cannot be understood without the earlier message, rewrite it
as one complete message that includes the missing details. If it can be
understood alone, or if it changes the subject, repeat it without changes.
Keep it in the words of the student. Reply with only the message."""


def is_unclear(message):
    """True if no word in the message says what the student needs."""
    if re.search(r"[^\x00-\u024F\u2000-\u206F]", message):
        return False   # not in English letters, so this list does not fit
    words = re.findall(r"[a-z']+|\d+", message.lower().replace("\u2019", "'"))
    return all(word in EMPTY_WORDS for word in words)


def is_follow_up(message):
    """True if the message is very short or points back to something."""
    return len(message.split()) <= 3 or bool(POINTS_BACK.search(message))


def stand_alone(message, earlier):
    """Rewrite a follow-up so that the search can understand it alone."""
    prompt = FOLLOW_UP.format(earlier=earlier, message=message)
    reply = chat([{"role": "user", "content": prompt}]).text
    return " ".join(reply.split()).strip('"') or message


def not_found_reply(concern):
    """A fixed reply that suggests people from the ontology, if it can."""
    if concern is None:
        return f"{NOT_FOUND}\n\n{ASK_KDU}"
    people = "\n".join(f"- {service.title}: {service.contact}"
                       for service in concern.services)
    return f"{NOT_FOUND} You can ask here:\n\n{people}"