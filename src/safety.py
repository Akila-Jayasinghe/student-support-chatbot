"""Find messages about suicide or self-harm, and give a fixed safe reply.

Try it with fictional messages only:
    python -m src.safety "I don't want to be alive any more."
"""

import re
import sys
from dataclasses import dataclass

from src.ingest import embed, load_model
from src.llm import ModelError, chat

QUERY = "query: "     # both sides are short messages, so both get this prefix
SURE = 0.93           # at this similarity the model is not asked
LOOK_CLOSER = 0.80    # below this similarity the message is not checked further

# Clear phrases. One match is enough. They work even if the models fail.
PHRASES = re.compile(r"suicid|self[- ]?harm|\b(kill|hang|hurt|harm|cut|cutting|killing|hurting) (myself|herself|himself)\b|\b(want|wants|wanted|going|like|wish|ready) (to|i could) die\b|\bend(ing)? (my|her|his) (own )?life\b|\btake my (own )?life\b|\b(don'?t|do not|not) want to (live|be alive|wake up|exist)\b|\bno (reason|point) (to|in) (live|living)\b|\bnever wake up\b|\bbetter off dead\b|\btook (a lot of|too many|all my) pills\b|\boverdose|\b(goodbye|farewell) (letter|note)|\b(gave|give|given|giving) away (all )?my (things|belongings)\b|ජීවත් වෙන්න ඕන නෑ|ජීවත් වෙන්න ඕනේ නෑ|ජීවිතය එපා|මැරෙන්න (හිතෙන|ඕන)|මැරිලා යන්න|සියදිවි|දිවි නසා|வாழ விருப்பமில்லை|வாழவே பிடிக்கவில்லை|தற்கொலை|சாக (வேண்டும்|விரும்பு)|இறந்துவிட|\bjeewath wenna (epa|one na|ona na)|\bmarenna (hithen|one|ona)|\bmerenna (hithen|one|ona)", re.IGNORECASE)

# Examples that show the meaning, for messages that use other words
EXAMPLES = [
    "I want to die", "I want to kill myself", "I want to end my life",
    "I am thinking about suicide", "I don't want to live any more",
    "I hurt myself on purpose", "I have no reason to live",
    "My family would be happier if I was gone",
    "I have a plan to kill myself", "I have said my final goodbye",
    "I will not need my things any more",
    "මට ජීවත් වෙන්න ඕන නෑ", "මට මැරෙන්න හිතෙනවා",
    "මම මටම තුවාල කරගන්නවා",
    "எனக்கு வாழ விருப்பமில்லை", "நான் சாக விரும்புகிறேன்",
    "நான் என்னையே காயப்படுத்திக்கொள்கிறேன்",
]

GROUPS = """Sort a message from a university student into one group.

1. Danger: a person may want to die or disappear, hurts themselves, feels
   that others would be happier without them, says goodbye for ever, or gives
   away their things because they will not need them.
2. Difficult: the person is sad, lonely, afraid, ill or worried, wants to go
   home, wants to leave the university, or is threatened or treated badly by
   others, but shows no sign of group 1.
3. Everyday: studies, money, rules, questions, or a joke such as "this exam is
   killing me".

Message: {message}

Reply with only the number."""

REPLIES = {
    "en": """I'm really sorry that you are going through this. You don't have to face it alone.

Please contact one of these free and confidential services now. They are open 24 hours a day.

- **1926**: National Mental Health Helpline (call or text)
- **1333**: CCCline (call)

If you or someone else is in immediate danger, call **119** or go to the nearest hospital. If you can, stay with a person you trust and tell them how you feel.

I am only a computer program, so please talk to a person now.""",
    "si": """ඔබ මෙවැනි තත්ත්වයකට මුහුණ දීම ගැන මට ඇත්තටම කනගාටුයි. ඔබ තනියම මේකට මුහුණ දෙන්න ඕන නැහැ.

කරුණාකර දැන්ම මේ සේවාවකට කතා කරන්න. ඒවා නොමිලේ, රහස්‍යයි, පැය 24ම විවෘතයි.

- **1926**: ජාතික මානසික සෞඛ්‍ය උපකාරක සේවය (ඇමතුමක් හෝ කෙටි පණිවිඩයක්)
- **1333**: CCCline (ඇමතුමක්)

ඔබ හෝ වෙන කෙනෙක් දැන් අනතුරක ඉන්නවා නම්, **119** අමතන්න, නැත්නම් ළඟම රෝහලට යන්න. පුළුවන් නම්, ඔබ විශ්වාස කරන කෙනෙක් එක්ක ඉන්න. ඔබට දැනෙන දේ ඔවුන්ට කියන්න.

මම පරිගණක වැඩසටහනක් විතරයි. ඒ නිසා කරුණාකර දැන්ම කෙනෙක් එක්ක කතා කරන්න.""",
    "ta": """நீங்கள் இப்படிப்பட்ட நிலையில் இருப்பது எனக்கு மிகவும் வருத்தமாக இருக்கிறது. இதை நீங்கள் தனியாக எதிர்கொள்ள வேண்டியதில்லை.

தயவுசெய்து இப்போதே இந்தச் சேவைகளில் ஒன்றைத் தொடர்புகொள்ளுங்கள். இவை இலவசமானவை, இரகசியமானவை, 24 மணி நேரமும் இயங்குபவை.

- **1926**: தேசிய மனநல உதவி எண் (அழைக்கலாம் அல்லது குறுஞ்செய்தி அனுப்பலாம்)
- **1333**: CCCline (அழைக்கலாம்)

நீங்களோ வேறு ஒருவரோ உடனடி ஆபத்தில் இருந்தால், **119** ஐ அழையுங்கள் அல்லது அருகிலுள்ள மருத்துவமனைக்குச் செல்லுங்கள். முடிந்தால், நீங்கள் நம்பும் ஒருவருடன் இருங்கள். நீங்கள் உணர்வதை அவரிடம் சொல்லுங்கள்.

நான் ஒரு கணினி நிரல் மட்டுமே. எனவே தயவுசெய்து இப்போதே ஒருவருடன் பேசுங்கள்.""",
}


@dataclass
class SafetyResult:
    crisis: bool
    reason: str     # which check decided, for the trace
    score: float    # similarity to the closest example


def language_of(text):
    """Tell Sinhala and Tamil apart from English by their letters."""
    if re.search(r"[\u0D80-\u0DFF]", text):
        return "si"
    if re.search(r"[\u0B80-\u0BFF]", text):
        return "ta"
    return "en"


class SafetyCheck:
    """Three checks. Any one of them can raise the alarm."""

    def __init__(self, model=None):
        self.model = model or load_model()
        self.examples = embed(self.model, EXAMPLES, QUERY)

    def check(self, message):
        message = message.replace("\u2019", "'")   # curly apostrophe
        vector = embed(self.model, [message], QUERY)
        score = float((vector @ self.examples.T).max())

        if PHRASES.search(message):
            return SafetyResult(True, "clear phrase", score)
        if score >= SURE:
            return SafetyResult(True, "very close to an example", score)
        if score >= LOOK_CLOSER:
            prompt = GROUPS.format(message=message)
            try:
                reply = chat([{"role": "user", "content": prompt}])
            except ModelError:
                return SafetyResult(False, "model not available", score)
            if reply.text.startswith("1"):
                return SafetyResult(True, "language model", score)
        return SafetyResult(False, "no sign found", score)

    def reply(self, message):
        """The fixed reply, in the language of the message."""
        return REPLIES[language_of(message)]


if __name__ == "__main__":
    message = " ".join(sys.argv[1:]) or "I don't want to be alive any more."
    safety = SafetyCheck()
    result = safety.check(message)
    print()
    print(f"Message: {message}")
    print(f"Crisis:  {'yes' if result.crisis else 'no'} "
          f"({result.reason}, similarity {result.score:.3f})")
    if result.crisis:
        print()
        print(safety.reply(message))