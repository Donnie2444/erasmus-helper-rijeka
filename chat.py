"""Command-line version of the Erasmus Helper.

Run with:  py chat.py          (type 'quit' to stop)
"""
import json
import os

from retriever import HERE, Retriever, load_kb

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
        decision, results, unknown = retriever.decide(query, METHOD, threshold, k=1)
        entry = results[0][0]
        if decision == "refuse":
            print("Bot: I could not find this in my sources. "
                  "Please contact international@uniri.hr.\n")
            continue
        if decision == "warning":
            print("Bot: I'm not sure this answers your question. My guide has no information about "
                  + ", ".join(unknown) + ". This is the closest passage I found:")
        print(f"Bot: {entry['title']}\n     {entry['text']}")
        print("     Source: " + "; ".join(sources[k]["url"] for k in entry["sources"]) + "\n")


if __name__ == "__main__":
    main()
