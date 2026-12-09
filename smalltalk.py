"""Short friendly replies for greetings and small talk.

These rules run before the search. They only match a message that contains
nothing else, such as "hello", "thanks!" or "what can you do?", so a real
question like "Hi, where is the student dormitory?" still goes to the search.
"""
import re
import unicodedata

GREETING_WORDS = {"hi", "hello", "hey", "hiya", "heya", "ciao", "bok", "hola", "howdy",
                  "greetings", "yo", "morning", "afternoon", "evening"}
THANKS_WORDS = {"thanks", "thank", "thx", "ty", "grazie", "hvala", "cheers"}
BYE_WORDS = {"bye", "goodbye", "cya", "farewell"}
FILLER_WORDS = {"there", "everyone", "all", "bot", "erasmus", "helper", "good", "how", "are",
                "you", "doing", "is", "it", "going", "u", "very", "much", "so", "a", "lot",
                "ok", "okay", "cool", "great", "perfect", "nice", "awesome", "for", "the",
                "help", "see", "later", "soon", "have", "day", "and", "mille", "puno",
                "lijepa", "dear", "friend", "again"}
ABOUT_PATTERN = re.compile(
    r"^(who are you|what are you|what is this( app| chatbot| bot)?|"
    r"what can you (do|help( me)? with)|what do you (do|know)|"
    r"what can i ask( you)?|how (does this|do you|does it) work|"
    r"help( me)?( please)?|are you (a )?(bot|robot|human|real person|ai))$"
)


def normalise(text):
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"[^a-z ]+", " ", text).split()


def small_talk_kind(query):
    """Return "greeting", "thanks", "bye", "about" or None."""
    words = normalise(query)
    if not words or len(words) > 8:
        return None
    if ABOUT_PATTERN.match(" ".join(words)):
        return "about"
    if words == ["see", "you"] or words[:2] == ["see", "you"] and set(words) <= FILLER_WORDS:
        return "bye"
    allowed = GREETING_WORDS | THANKS_WORDS | BYE_WORDS | FILLER_WORDS
    if not set(words) <= allowed:
        return None
    for kind, vocabulary in (("thanks", THANKS_WORDS), ("bye", BYE_WORDS),
                             ("greeting", GREETING_WORDS)):
        if set(words) & vocabulary:
            return kind
    if words in (["good", "morning"], ["good", "evening"], ["good", "day"]):
        return "greeting"
    return None


def small_talk_reply(query, name=""):
    """Return a friendly reply, or None if the message is a real question."""
    kind = small_talk_kind(query)
    name = name if name and name != "there" else ""
    if kind == "greeting":
        return (f"Hi{' ' + name if name else ''}! 👋 I'm the Erasmus Helper. Ask me anything about "
                "studying and living in Rijeka, for example housing, documents, buses or food.")
    if kind == "thanks":
        return (f"You're welcome{', ' + name if name else ''}! Ask me anything else about Rijeka "
                "whenever you need.")
    if kind == "bye":
        return (f"Good luck with your exchange{', ' + name if name else ''}! Come back any time "
                "you have a question. 👋")
    if kind == "about":
        return ("I'm the Erasmus Helper, a small chatbot made by an Erasmus student at FIDIT. "
                "I answer practical questions about studying and living in Rijeka with passages "
                "from official documents, and I always show the source. I don't write my own "
                "text, so when I'm not sure, I say so. Try asking, for example, "
                "\"How do I get a student bus pass?\"")
    return None


def strip_greeting(query):
    """Remove a greeting at the start of a real question: "Hi, where is ..." -> "where is ..."."""
    match = re.match(r"^\s*((hi|hello|hey|hiya|ciao|bok|hola|good (morning|afternoon|evening))"
                     r"( there| everyone| all)?[\s,.!:;-]+)(?=\S)", query, flags=re.IGNORECASE)
    return query[match.end():] if match else query
