"""Evaluate the three search methods on the test questions.

Usage:
  py evaluate.py                      development run on tests.json; chooses the
                                      refusal thresholds and writes results.json
  py evaluate.py tests_heldout.json   held-out run; uses the thresholds saved in
                                      results.json and writes results-heldout.json
  py evaluate.py --keep-thresholds    development run that keeps the thresholds
                                      already saved in results.json (used after
                                      kb75 was added, see README)
  py evaluate.py tests_beginner.json  same for the beginner questions; writes
                                      results-beginner.json

Retrieval metrics (on all in-scope questions):
  Top-1  : the first result is a correct passage
  Top-3  : a correct passage is among the first three results
  MRR    : mean reciprocal rank of the first correct passage

Answer decision for each question:
  refuse   : the best score is below the method's threshold (unless rule 3 of
             Retriever.decide applies: every topic word is in the best passage)
  warning  : the score is high enough, but the question contains words that never
             appear in the knowledge base, so the passage is shown with a warning
  answer   : a normal, confident answer
"correct shown" counts questions where the passage actually shown is a gold one.

In the development run the threshold is chosen on every second question (the
development half) and reported on the other half (the test half). The held-out
run uses questions that were never used for any choice.

Each development question has a "set" label: "v1" (written for the first version,
49 passages), "v1-moved" (a nightlife question that became answerable) and "v2"
(written for the 74-passage version). Results are also reported per set.
"""
import json
import os
import sys

from retriever import HERE, Retriever, load_kb

METHODS = ["tfidf", "bm25", "chars"]
NAMES = {"tfidf": "TF-IDF", "bm25": "BM25", "chars": "Char n-gram"}


def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def rank_of_first_gold(ranked_ids, gold):
    for pos, entry_id in enumerate(ranked_ids, start=1):
        if entry_id in gold:
            return pos
    return None


def choose_threshold(in_scores, out_scores):
    """Pick the threshold with the best balanced accuracy on the dev half."""
    candidates = sorted(set(in_scores + out_scores))
    best_t, best_val = 0.0, -1.0
    for t in candidates + [max(candidates) + 1e-9]:
        accept_in = mean([s >= t for s in in_scores])
        reject_out = mean([s < t for s in out_scores])
        val = (accept_in + reject_out) / 2
        if val > best_val:
            best_val, best_t = val, t
    return best_t


def run_method(retriever, ids, inn, out, m):
    rows = []
    for item in inn:
        s = retriever.scores(item["q"], m)
        order = sorted(range(len(s)), key=lambda i: -s[i])
        ranked = [ids[i] for i in order]
        rows.append({
            "q": item["q"], "gold": item["gold"], "set": item.get("set", ""),
            "top3": ranked[:3], "top1_score": float(s[order[0]]),
            "rank": rank_of_first_gold(ranked, item["gold"]),
            "unknown": retriever.unknown_words(item["q"]),
        })
    out_rows = []
    for item in out:
        s = retriever.scores(item["q"], m)
        order = sorted(range(len(s)), key=lambda i: -s[i])
        out_rows.append({"q": item["q"], "top1": ids[order[0]], "top1_score": float(s[order[0]]),
                         "unknown": retriever.unknown_words(item["q"])})
    return rows, out_rows


def decision_summary(retriever, method, rows, out_rows, thr):
    """Counts for valid (in-scope) and off-topic questions under one threshold.

    The decision is made by Retriever.decide, the same function the app uses."""
    valid, correct = [], []
    for r in rows:
        d, results, _ = retriever.decide(r["q"], method, thr)
        valid.append(d)
        correct.append(d != "refuse" and results[0][0]["id"] in r["gold"])
    off = [retriever.decide(r["q"], method, thr)[0] for r in out_rows]
    return {
        "n_valid": len(rows), "n_off_topic": len(out_rows),
        "valid_answered": sum(d == "answer" for d in valid),
        "valid_warning": sum(d == "warning" for d in valid),
        "valid_refused": sum(d == "refuse" for d in valid),
        "valid_correct_shown": sum(correct),
        "off_topic_refused": sum(d == "refuse" for d in off),
        "off_topic_warning": sum(d == "warning" for d in off),
        "off_topic_answered": sum(d == "answer" for d in off),
        "off_topic_not_refused": [r["q"] for d, r in zip(off, out_rows) if d != "refuse"],
    }


def retrieval_summary(rows):
    ranks = [r["rank"] for r in rows]
    return {
        "n": len(ranks),
        "top1": float(mean([x == 1 for x in ranks])),
        "top3": float(mean([x is not None and x <= 3 for x in ranks])),
        "mrr": float(mean([1 / x if x else 0 for x in ranks])),
    }


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    keep = "--keep-thresholds" in sys.argv
    heldout = len(args) > 0
    test_file = args[0] if heldout else "tests.json"
    _, entries = load_kb()
    with open(os.path.join(HERE, test_file), encoding="utf-8") as f:
        tests = json.load(f)
    inn, out = tests["in_scope"], tests["out_of_scope"]
    retriever = Retriever(entries)
    ids = [e["id"] for e in entries]
    saved = None
    if heldout or keep:
        with open(os.path.join(HERE, "results.json"), encoding="utf-8") as f:
            saved = json.load(f)

    results = {}
    for m in METHODS:
        rows, out_rows = run_method(retriever, ids, inn, out, m)
        res = retrieval_summary(rows)
        if heldout:
            thr = saved[m]["threshold"]
            res["threshold"] = thr
            res["decisions"] = decision_summary(retriever, m, rows, out_rows, thr)
        else:
            if keep:
                thr = saved[m]["threshold"]
            else:
                thr = choose_threshold([r["top1_score"] for r in rows[::2]],
                                       [r["top1_score"] for r in out_rows[::2]])
            res["threshold"] = float(thr)
            res["decisions_test_half"] = decision_summary(retriever, m, rows[1::2], out_rows[1::2], thr)
            res["decisions_all"] = decision_summary(retriever, m, rows, out_rows, thr)
            res["by_set"] = {name: retrieval_summary([r for r in rows if r["set"] == name])
                             for name in sorted({r["set"] for r in rows})}
        res["failures_top1"] = [r for r in rows if r["rank"] != 1]
        res["out_of_scope_rows"] = out_rows
        results[m] = res

    if not heldout:
        out_file = "results.json"
    else:
        stem = os.path.splitext(os.path.basename(test_file))[0]
        out_file = "results-" + (stem[6:] if stem.startswith("tests_") else stem) + ".json"
    with open(os.path.join(HERE, out_file), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"{'Held-out' if heldout else 'Development'} run on {test_file}: "
          f"{len(inn)} in-scope, {len(out)} out-of-scope questions\n")
    print(f"{'Method':12} {'Top-1':>6} {'Top-3':>6} {'MRR':>6} {'Thr':>7}")
    for m in METHODS:
        r = results[m]
        print(f"{NAMES[m]:12} {r['top1']:6.2f} {r['top3']:6.2f} {r['mrr']:6.2f} {r['threshold']:7.3f}")
    key = "decisions" if heldout else "decisions_test_half"
    print(f"\nAnswer decisions ({'all questions' if heldout else 'test half'}):")
    for m in METHODS:
        d = results[m][key]
        print(f"  {NAMES[m]:12} valid: {d['valid_answered']} answered, {d['valid_warning']} with warning, "
              f"{d['valid_refused']} refused, {d['valid_correct_shown']}/{d['n_valid']} correct shown | "
              f"off-topic: {d['off_topic_refused']}/{d['n_off_topic']} refused, "
              f"{d['off_topic_warning']} warning, {d['off_topic_answered']} answered")
    if not heldout:
        print("\nRetrieval per question set (n, Top-1, Top-3, MRR):")
        for m in METHODS:
            for name, v in results[m]["by_set"].items():
                print(f"  {NAMES[m]:12} {name:9} n={v['n']:3}  {v['top1']:.2f}  {v['top3']:.2f}  {v['mrr']:.2f}")
    print("\nTop-1 failures per method:")
    for m in METHODS:
        print(f"\n[{NAMES[m]}] {len(results[m]['failures_top1'])} failures")
        for r in results[m]["failures_top1"]:
            print(f"  - {r['q']}  gold={r['gold']} got={r['top3']} rank={r['rank']}")


if __name__ == "__main__":
    main()
