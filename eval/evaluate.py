"""Compare the retrieval systems.

python eval/evaluate.py pool    writes eval/judgments.csv: fill "relevant" with 1 or 0
python eval/evaluate.py score   computes P@3, P@5, Recall@5, F1 and MAP@5
"""
import csv
import os
import sys

sys.path.append("search")
from boolean import boolean_search  # noqa: E402
from index import load_docs  # noqa: E402
from query import search  # noqa: E402
from ranking import bm25, load_index, tfidf, top  # noqa: E402

JUDGMENTS = "eval/judgments.csv"
DEPTH = 5  # results judged per system and query
FIELDS = ["query", "title", "relevant", "muscles", "equipment", "instructions", "url"]


def run_systems():
    """{system: {query: [top urls]}} and {url: document}"""
    docs = load_docs()
    index, lengths = load_index()
    by_id = {d["id"]: d for d in docs}
    with open("eval/queries.csv", encoding="utf-8-sig") as f:
        queries = [row["query"] for row in csv.DictReader(f)]
    systems = {
        "Boolean": lambda q: boolean_search(q, index, lengths)[:DEPTH],
        "TF-IDF": lambda q: [i for i, _ in top(tfidf(q, index, lengths), DEPTH)],
        "BM25": lambda q: [i for i, _ in top(bm25(q, index, lengths), DEPTH)],
        "BM25+constraints": lambda q: [
            d["id"] for d, _ in search(q, docs, index, lengths, k=DEPTH)[1]],
    }
    runs = {name: {q: [by_id[i]["url"] for i in run(q)] for q in queries}
            for name, run in systems.items()}
    return runs, {d["url"]: d for d in docs}


def load_labels():
    if not os.path.exists(JUDGMENTS):
        return {}
    with open(JUDGMENTS, encoding="utf-8-sig", errors="replace") as f:
        return {(r["query"], r["url"]): r["relevant"].strip() for r in csv.DictReader(f)}


def pool():
    runs, docs = run_systems()
    old = load_labels()  # labels you already filled are kept
    queries = runs["BM25"]
    with open(JUDGMENTS, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, FIELDS)
        writer.writeheader()
        for query in queries:
            # sorted by url, so the judge cannot tell which system found it
            for url in sorted({u for run in runs.values() for u in run[query]}):
                d = docs[url]
                writer.writerow({
                    "query": query, "title": d["title"],
                    "relevant": old.get((query, url), ""),
                    "muscles": ", ".join(d["primary_muscles"] + d["secondary_muscles"]),
                    "equipment": ", ".join(d["equipment"]),
                    "instructions": d["instructions"][:300], "url": url})
    print("wrote", JUDGMENTS)


def metrics(results, relevant):
    hits, precision_sum = 0, 0.0
    for rank, url in enumerate(results, 1):
        if url in relevant:
            hits += 1
            precision_sum += hits / rank
    p3 = len(relevant & set(results[:3])) / 3
    p5 = hits / DEPTH
    recall = hits / len(relevant)
    f1 = 2 * p5 * recall / (p5 + recall) if hits else 0.0
    return p3, p5, recall, f1, precision_sum / len(relevant)


def score():
    runs, _ = run_systems()
    labels = load_labels()
    missing = sum(1 for run in runs.values() for q, urls in run.items()
                  for u in urls if labels.get((q, u)) not in ("0", "1"))
    if missing:
        sys.exit("Some results are not labelled 0 or 1. Run 'pool' and fill them.")
    relevant = {}
    for (query, url), label in labels.items():
        if label == "1":
            relevant.setdefault(query, set()).add(url)
    queries = [q for q in runs["BM25"] if q in relevant]
    print(f"queries with at least one relevant result: {len(queries)}")
    print(f"{'system':<18}{'P@3':>7}{'P@5':>7}{'R@5':>7}{'F1':>7}{'MAP':>7}")
    for name, run in runs.items():
        rows = [metrics(run[q], relevant[q]) for q in queries]
        averages = [sum(column) / len(rows) for column in zip(*rows)]
        print(f"{name:<18}" + "".join(f"{v:7.3f}" for v in averages))


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    {"pool": pool, "score": score}.get(command, lambda: print(__doc__))()
