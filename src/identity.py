"""What the chatbot says about itself, and its name in a message.

Students speak to a chatbot with a name: "Hi Riya", "Are you real?".
Try it:  python -m src.identity "Hi Riya, who are you?"
"""

import re
import sys

from src.config import NAME
from src.language import language_of

GREETING = (r"(?:hi|hello|hey|good (?:morning|afternoon|evening)|ආයුබෝවන්"
            r"|හලෝ|හායි|வணக்கம்|ஹலோ|ஹாய்)(?: there)?")
THANKS = (r"(?:ok(?:ay)? )?(?:thanks|thank you|thank u)"
          r"(?: a lot| so much| very much)?(?: for (?:your|the) help)?"
          r"|(?:බොහොම )?(?:ස්තූතියි|ස්තුතියි|ඉස්තූතියි)"
          r"|(?:மிக்க )?நன்றி")
HELLO = {"en": "Hello", "si": "ආයුබෝවන්", "ta": "வணக்கம்"}
OPENING = r"ok(?:ay)?|so|well|yes|no|sorry|please|bye|goodbye"

# The name is removed only where the student speaks to the chatbot. In "My
# friend Riya is sad" it is another person, so it stays.
NAMES = "|".join(NAME.values())
SPEAKS_ON = (r"(?:i|i'm|i've|im|my|how|what|when|where|why|who|which|please"
             r"|(?:can|could|do|should|am|are) (?:i|you)|is there|tell me"
             r"|help me|මට|මම|මගේ|ඔයා|ඔබ|எனக்கு|என்|நான்|நீங்கள்)(?!\S)")
AT_START = re.compile(
    rf"^(?:({THANKS}|{OPENING})|{GREETING}|)[\s,]*(?:{NAMES})"
    rf"(?:\s*[,.!?:-]+\s*|\s*$|\s+(?={SPEAKS_ON}))", re.IGNORECASE)
AT_END = re.compile(
    r"(?:,\s*|(?<=\byou )|(?<=\bme )|(?<=\bokay )|(?<=\bplease ))"
    rf"(?:{NAMES})(?=\s*[.!?]*$)", re.IGNORECASE)

# Each of these must be the whole message. "Are you real? I want to die" is
# longer, so it still goes to the crisis check.
KINDS = (r"(?:(?:a|an) )?(?:(?:real|live) )?(?:real|human(?: being)?|person"
         r"|robot|bot|chatbot|ai|computer(?: program)?|program|machine"
         r"|counsell?or|student|woman|girl)")
QUESTIONS = (
    rf"(?:who|what) are you|(?:what is|what's) your name|are you {KINDS}"
    rf"(?: or {KINDS})?|am i (?:talking|speaking|chatting) (?:to|with) {KINDS}"
    rf"(?: or {KINDS})?|(?:who|what) is (?:{NAMES})|are you (?:{NAMES})"
    r"|who (?:made|created|built) you|introduce yourself"
    r"|tell me about yourself|what (?:can|do) you do"
    r"|what can you help(?: me)? with"
    r"|(?:ඔයා|ඔබ) කවුද|(?:ඔයාගේ|ඔබේ|ඔබගේ) නම (?:මොකක්ද|කුමක්ද)"
    r"|(?:ඔයා|ඔබ) (?:ඇත්ත |ඇත්තම )?(?:කෙනෙක්ද|මනුස්සයෙක්ද|මිනිහෙක්ද)"
    r"|(?:ඔයා|ඔබ) (?:රොබෝ කෙනෙක්ද|රොබෝවෙක්ද|පරිගණකයක්ද)"
    r"|(?:நீங்கள்|நீ) யார்|(?:உங்கள்|உன்) பெயர் என்ன"
    r"|நீங்கள் (?:உண்மையான )?(?:மனிதரா|மனிதனா|நபரா|ரோபோவா)")
INTRODUCTION = re.compile(rf"{GREETING}|(?:{GREETING} )?(?:{QUESTIONS})",
                          re.IGNORECASE)
THANK_YOU = re.compile(THANKS, re.IGNORECASE)

REPLIES = {
    "introduction": {
        "en": f"""Hi, I'm {NAME["en"]}. I am a computer program, not a person and not a counsellor.

I can answer questions about studies, exams, money, life at KDU and how you feel. I look for the answer in a small set of documents and show you where it comes from. I can make mistakes, so check important rules with your faculty.

What would you like to ask? If you want to talk to a person, you can call or text 1926 at any time.""",
        "si": f"""ආයුබෝවන්, මම {NAME["si"]}. මම පරිගණක වැඩසටහනක්. මම මනුස්සයෙක් හෝ උපදේශකවරයෙක් නෙවෙයි.

පාඩම්, විභාග, මුදල්, KDU ජීවිතය සහ ඔබට දැනෙන දේ ගැන ප්‍රශ්නවලට මට උත්තර දෙන්න පුළුවන්. මම ලේඛන කිහිපයකින් උත්තරය හොයලා, ඒක ලැබුණු තැන පෙන්වනවා. මට වැරදෙන්න පුළුවන්. ඒ නිසා වැදගත් නීති ඔබේ පීඨයෙන් අහලා තහවුරු කරගන්න.

ඔබට අහන්න ඕන මොකක්ද? කෙනෙක් එක්ක කතා කරන්න ඕන නම්, ඕනෑම වෙලාවක 1926 අංකයට කතා කරන්න, නැත්නම් කෙටි පණිවිඩයක් යවන්න.""",
        "ta": f"""வணக்கம், நான் {NAME["ta"]}. நான் ஒரு கணினி நிரல். நான் மனிதரோ ஆலோசகரோ அல்ல.

படிப்பு, தேர்வுகள், பணம், KDU வாழ்க்கை மற்றும் உங்கள் உணர்வுகள் பற்றிய கேள்விகளுக்கு என்னால் பதில் சொல்ல முடியும். நான் சில ஆவணங்களில் பதிலைத் தேடி, அது கிடைத்த இடத்தைக் காட்டுகிறேன். நான் தவறு செய்யலாம். எனவே முக்கியமான விதிகளை உங்கள் பீடத்தில் சரிபாருங்கள்.

நீங்கள் என்ன கேட்க விரும்புகிறீர்கள்? ஒருவருடன் பேச விரும்பினால், எந்த நேரத்திலும் 1926 ஐ அழைக்கலாம் அல்லது குறுஞ்செய்தி அனுப்பலாம்.""",
    },
    "thanks": {
        "en": "You are welcome. You can ask me something else at any time.",
        "si": "සතුටුයි. ඕනෑම වෙලාවක තව දෙයක් අහන්න පුළුවන්.",
        "ta": "மகிழ்ச்சி. எந்த நேரத்திலும் வேறு ஏதாவது கேட்கலாம்.",
    },
}


def without_name(message):
    """Remove the name of the chatbot, if the student speaks to it.

    "Hi Riya, I miss home." becomes "I miss home."."""
    message = message.replace("\u2019", "'").strip()
    short = AT_START.sub(lambda found: f"{found[1]}, " if found[1] else "",
                         message)
    short = AT_END.sub("", short).strip(" ,")
    if short == message:
        return message
    return short[:1].upper() + short[1:] or HELLO[language_of(message)]


def kind_of(message):
    """Return introduction, thanks, or None for every other message."""
    plain = " ".join(re.sub(r"[.,!?]+", " ", message).split())
    if INTRODUCTION.fullmatch(plain):
        return "introduction"
    if THANK_YOU.fullmatch(plain):
        return "thanks"
    return None


def reply(kind, message):
    """The fixed reply, in the language of the message."""
    return REPLIES[kind][language_of(message)]


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) or "Hi Riya, who are you?"
    message = without_name(text)
    kind = kind_of(message)
    print()
    print(f"Message:      {text}")
    print(f"Without name: {message}")
    print(f"Kind:         {kind or 'a normal question'}")
    if kind:
        print()
        print(reply(kind, message))
