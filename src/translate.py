"""Translate Sinhala and Tamil on this computer with the NLLB-200 model.

Try it:
    python -m src.translate "මට රෑට නින්ද යන්නේ නෑ."
    python -m src.translate --to si "You need at least 80% attendance [1]."
"""

import argparse
import csv
import re
import threading

from src import config
from src.language import language_of
from src.llm import ModelError

CODES = {"en": "eng_Latn", "si": "sin_Sinh", "ta": "tam_Taml"}
COLUMNS = {"si": "sinhala", "ta": "tamil"}

MARK = r"\[[\d, ]+\]"                          # a source number, such as [1]
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'\u201C])")
LIST_ITEM = re.compile(r"\s*(?:[-*\u2022]|\d+\.)\s+")

# NLLB loses the hidden character inside joined Sinhala letters, such as in
# "ප්‍රශ්න". These pairs were chosen by counting them in Sinhala Wikipedia.
JOINED = re.compile(
    "([කගටඩතදපබශෆභධඝ]්) (?=ර)|([ඛගජටණතථදධභවශෂ]්) (?=ය)"
    "|([නලකමස]්) (?=ය(?!න|ු|ා|ො|ට|ම්|ැ|ව|ි|ළ|ෝ|ෙ|ක))")
NUMBER_WORDS = {word: str(number) for number, word in enumerate(
    "one two three four five six seven eight nine ten".split(), start=1)}


def read(name):
    with open(config.ROOT / "data" / name, encoding="utf-8-sig",
              newline="") as file:
        return list(csv.DictReader(file))


def facts(text):
    """The parts that a translation must not change: numbers and grades."""
    numbers = re.findall(r"\d+(?:[.,]\d+)*", text)
    grades = re.findall(r"\b[A-F][+-]|\b[B-F]\b", text.replace(" +", "+"))
    return {number.replace(",", "") for number in numbers} | set(grades)


def same_facts(english, translated):
    """True if no number or grade was lost, and no number was added."""
    before, after = facts(english), facts(translated)
    words = {NUMBER_WORDS[word] for word in
             re.findall(r"[a-z]+", english.lower()) if word in NUMBER_WORDS}
    return before <= after and after <= before | words


class Translator:
    """Loads the model at the first use, so English stays fast."""

    def __init__(self):
        self.model = None
        self.lock = threading.Lock()   # one translation at a time
        self.fixed = {language: {row["english"]: row[column]
                                 for row in read("fixed_texts.csv")}
                      for language, column in COLUMNS.items()}
        self.glossary = read("glossary.csv")

    def load(self):
        """Load the model once. It takes a few seconds."""
        with self.lock:
            if self.model is None:
                from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
                name = config.TRANSLATION_MODEL
                try:
                    self.tokenizer = AutoTokenizer.from_pretrained(name)
                    self.model = AutoModelForSeq2SeqLM.from_pretrained(name)
                except OSError:
                    raise ModelError("The translation model is missing. "
                                     f"Run: hf download {name}")

    def run(self, sentences, source, target):
        """Translate a list of sentences with NLLB-200."""
        self.load()
        with self.lock:
            self.tokenizer.src_lang = CODES[source]
            inputs = self.tokenizer(sentences, return_tensors="pt",
                                    padding=True, truncation=True,
                                    max_length=256)
            output = self.model.generate(
                **inputs, num_beams=4, max_length=256,
                forced_bos_token_id=self.tokenizer.convert_tokens_to_ids(
                    CODES[target]))
        return self.tokenizer.batch_decode(output, skip_special_tokens=True)

    def fixed_text(self, text, language):
        """Look up a fixed text. It never needs the model."""
        fixed = self.fixed.get(language, {})
        return " ".join(fixed.get(sentence, sentence)
                        for sentence in SENTENCE_END.split(text))

    def words(self, language, use):
        return [(row["word"], row["english"]) for row in self.glossary
                if row["language"] == language and row["use"] == use]

    def to_english(self, message):
        """Translate a message from a student into English."""
        language = language_of(message)
        if language == "en":
            return message
        for word, english in self.words(language, "question"):
            # Replace the word together with its ending
            message = re.sub(word + "[\u0B80-\u0DFF\u200D]*", english, message)
        parts = re.split(r"(?<=[.!?])\s+|\n+", message.strip())
        return " ".join(self.run(parts, language, "en"))

    def from_english(self, text, language):
        """Translate a reply. Return it with the number of sentences that
        had to stay in English."""
        fixed, waiting, plan = self.fixed[language], [], []
        for line in text.split("\n"):
            start = LIST_ITEM.match(line)
            start = start.group() if start else ""
            rest = line[len(start):].strip()
            title, colon, contact = rest.partition(": ")
            known = SENTENCE_END.split(contact)
            if colon and all(part in fixed for part in known):
                rest, start = contact, f"{start}{title}: "   # a service
            parts = []
            for sentence in SENTENCE_END.split(rest) if rest else []:
                marks = "".join(f" {mark}" for mark
                                in re.findall(MARK, sentence))
                sentence = re.sub(rf"\s*{MARK}", "", sentence)
                parts.append((sentence, marks))
                if sentence not in fixed and sentence not in waiting:
                    waiting.append(sentence)
            plan.append((start, parts))

        done = dict(fixed)
        kept = 0
        if waiting:
            ready = [self.prepare(sentence, language) for sentence in waiting]
            for sentence, new in zip(waiting,
                                     self.run(ready, "en", language)):
                new = self.tidy(new, language)
                if not same_facts(sentence, new):
                    new, kept = sentence, kept + 1   # wrong facts are worse
                done[sentence] = new
        lines = [start + " ".join(self.add_marks(done[sentence], marks)
                                  for sentence, marks in parts)
                 for start, parts in plan]
        return "\n".join(lines), kept

    def prepare(self, sentence, language):
        """Put the right word into the sentence before it is translated."""
        sentence = sentence.replace("**", "")
        for word, english in self.words(language, "answer"):
            sentence = re.sub(rf"\b{english}\b", word, sentence,
                              flags=re.IGNORECASE)
        return sentence

    @staticmethod
    def tidy(text, language):
        if language == "si":
            text = JOINED.sub(lambda found: (found[1] or found[2] or found[3])
                              + "\u200D", text)
            text = text.replace("ඔයාගේ", "ඔබේ").replace("ඔයා", "ඔබ")
        return text.replace(" %", "%")

    @staticmethod
    def add_marks(sentence, marks):
        """Put the source numbers back, before the full stop."""
        if not marks:
            return sentence
        end = sentence[-1] if sentence[-1:] in (".", "!", "?") else ""
        return sentence[:len(sentence) - len(end)] + marks + end


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("text")
    parser.add_argument("--to", choices=["si", "ta"])
    options = parser.parse_args()
    translator = Translator()
    print()
    if options.to:
        print(translator.from_english(options.text, options.to)[0])
    else:
        print(translator.to_english(options.text))
