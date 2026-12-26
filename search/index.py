"""Build a positional inverted index: term -> {doc_id: [positions]}

Usage: python search/index.py            (build and show a summary)
       python search/index.py dumbbell   (also look up one word)
"""
import json
import pickle
import sys

from preprocess import preprocess


def load_docs(path="data/exercises.jsonl"):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def build_index(docs):
    index, lengths = {}, {}
    for doc in docs:
        text = " ".join([doc["title"], doc["instructions"],
                         *doc["primary_muscles"], *doc["secondary_muscles"],
                         *doc["equipment"]])
        terms = preprocess(text)
        lengths[doc["id"]] = len(terms)
        for position, term in enumerate(terms):
            index.setdefault(term, {}).setdefault(doc["id"], []).append(position)
    return index, lengths


def main():
    docs = load_docs()
    index, lengths = build_index(docs)
    with open("data/index.pkl", "wb") as f:
        pickle.dump({"index": index, "lengths": lengths}, f)
    print("documents:", len(docs))
    print("vocabulary:", len(index), "terms")
    print("average length:", round(sum(lengths.values()) / len(docs), 1))
    if len(sys.argv) > 1:
        titles = {d["id"]: d["title"] for d in docs}
        for term in preprocess(sys.argv[1]):
            postings = index.get(term, {})
            print(f"\n'{term}' appears in {len(postings)} documents:")
            for doc_id, positions in list(postings.items())[:10]:
                print(f"  {titles[doc_id]}  (tf={len(positions)})")


if __name__ == "__main__":
    main()
