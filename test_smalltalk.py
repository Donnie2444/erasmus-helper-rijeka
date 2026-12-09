"""Checks for the small-talk rules: python test_smalltalk.py"""
import json
import os

from smalltalk import small_talk_kind, strip_greeting

HERE = os.path.dirname(os.path.abspath(__file__))

SHOULD_MATCH = {
    "hello": "greeting", "Hi!": "greeting", "hey there": "greeting", "Ciao": "greeting",
    "good morning": "greeting", "Hello, how are you?": "greeting", "bok": "greeting",
    "thanks": "thanks", "Thank you very much!": "thanks", "ok thanks": "thanks",
    "grazie mille": "thanks", "hvala": "thanks",
    "bye": "bye", "Goodbye!": "bye", "see you later": "bye",
    "Who are you?": "about", "what can you do?": "about", "help": "about",
    "How does this work?": "about", "Are you a bot?": "about",
}
SHOULD_NOT_MATCH = [
    "Hi, where is the student dormitory?", "Hello, how do I get a bus pass?",
    "Thanks, and when does the semester start?", "Where is Rijeka?", "Is Rijeka safe?",
    "Can you help me find a room?", "What can I do in Rijeka at the weekend?",
]

STRIP = {
    "Hi, where is the student dormitory?": "where is the student dormitory?",
    "Hello! How do I get a bus pass?": "How do I get a bus pass?",
    "Hiking near Rijeka?": "Hiking near Rijeka?",
    "high rent?": "high rent?",
}


def all_test_questions():
    for name in ("tests.json", "tests_heldout.json", "tests_beginner.json", "tests_expansion.json"):
        with open(os.path.join(HERE, name), encoding="utf-8") as file:
            data = json.load(file)
        for group in ("in_scope", "out_of_scope"):
            for item in data[group]:
                yield item["q"]


def main():
    errors = []
    for text, kind in SHOULD_MATCH.items():
        if small_talk_kind(text) != kind:
            errors.append(f"{text!r}: expected {kind}, got {small_talk_kind(text)}")
    for text, expected in STRIP.items():
        if strip_greeting(text) != expected:
            errors.append(f"strip_greeting({text!r}) gave {strip_greeting(text)!r}")
    all_questions = set(all_test_questions())
    questions = SHOULD_NOT_MATCH + sorted(all_questions)
    for text in questions:
        if small_talk_kind(text) is not None or (text in all_questions and strip_greeting(text) != text):
            errors.append(f"{text!r} should go to the search, got {small_talk_kind(text)}")
    print(f"{len(SHOULD_MATCH)} small-talk messages, {len(questions)} real questions checked.")
    if errors:
        print("\n".join(errors))
        raise SystemExit(1)
    print("All small-talk checks passed.")


if __name__ == "__main__":
    main()
