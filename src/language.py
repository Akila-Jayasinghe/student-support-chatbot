"""Find the language of a message by its letters.

Try it:  python -m src.language "මට ගෙදර මතක් වෙනවා."
"""

import sys

NAMES = {"en": "English", "si": "Sinhala", "ta": "Tamil"}


def language_of(text):
    """Return si, ta or en. Sinhala and Tamil have their own letters."""
    sinhala = sum("\u0D80" <= letter <= "\u0DFF" for letter in text)
    tamil = sum("\u0B80" <= letter <= "\u0BFF" for letter in text)
    if sinhala == tamil == 0:
        return "en"
    return "si" if sinhala >= tamil else "ta"


if __name__ == "__main__":
    examples = sys.argv[1:] or [
        "I miss home.", "මට ගෙදර මතක් වෙනවා.",
        "எனக்கு வீட்டு நினைவாக இருக்கிறது.", "මගේ GPA එක අඩුයි.",
        "mata gedara mathak wenawa",
    ]
    for text in examples:
        print(f"{NAMES[language_of(text)]:<8} {text}")
