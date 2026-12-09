"""Command-line version of the Erasmus Helper.

Run with:  py chat.py          (type 'quit' to stop)
"""
import json
import os

from retriever import HERE, Retriever, load_kb
from smalltalk import small_talk_reply, strip_greeting

METHOD = "bm25"


def load_threshold(method):
    path = os.path.join(HERE, "results.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)[method]["threshold"]
    return 7.05


def main():
    sources, entries = load_kb()
    retriever = Retriever(entries)
    threshold = load_threshold(METHOD)
    print("Erasmus Helper - Rijeka. Ask a question, or type 'quit'.\n")
    while True:
        try:
            query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if query.lower() in {"quit", "exit", ""}:
            break
        reply = small_talk_reply(query)
        if reply:
            print(f"Bot: {reply}\n")
            continue
        decision, results, unknown = retriever.decide(strip_greeting(query), METHOD, threshold, k=3)
        entry = results[0][0]
        if decision == "refuse":
            print("Bot: Sorry, I don't have a reliable answer to this question, so I won't guess.")
            print("     Did you mean one of these topics? "
                  + " | ".join(e["title"] for e, _score in results))
            print("     You can also ask with other words, or e-mail international@uniri.hr.\n")
            continue
        if decision == "warning":
            print("Bot: This may not answer your question. My guide has nothing about "
                  + ", ".join(unknown) + ". Here is the closest passage I found:")
        print(f"Bot: {entry['title']}\n     {entry['text']}")
        print("     Source: " + "; ".join(sources[k]["url"] for k in entry["sources"]) + "\n")


if __name__ == "__main__":
    main()
