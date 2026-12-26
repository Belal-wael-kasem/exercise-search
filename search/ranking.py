"""TF-IDF (cosine) and BM25 ranking.

Usage: python search/ranking.py "chest workout with dumbbells"
"""
import math
import pickle
import sys
from collections import Counter

from index import load_docs
from preprocess import preprocess

K1, B = 1.2, 0.75


def load_index(path="data/index.pkl"):
    with open(path, "rb") as f:
        data = pickle.load(f)
    return data["index"], data["lengths"]


def tfidf(query, index, lengths):
    n = len(lengths)
    idf = {t: math.log(n / len(postings)) for t, postings in index.items()}
    # length of every document vector, needed for cosine similarity
    norms = dict.fromkeys(lengths, 0.0)
    for term, postings in index.items():
        for doc_id, positions in postings.items():
            norms[doc_id] += (len(positions) / lengths[doc_id] * idf[term]) ** 2
    counts = Counter(t for t in preprocess(query) if t in index)
    total = sum(counts.values())
    weights = {t: c / total * idf[t] for t, c in counts.items()}
    query_norm = math.sqrt(sum(w * w for w in weights.values()))
    scores = Counter()
    for term, weight in weights.items():
        for doc_id, positions in index[term].items():
            scores[doc_id] += weight * len(positions) / lengths[doc_id] * idf[term]
    return {d: s / (query_norm * math.sqrt(norms[d]))
            for d, s in scores.items() if s > 0}


def bm25(query, index, lengths):
    n = len(lengths)
    average = sum(lengths.values()) / n
    scores = Counter()
    for term in preprocess(query):
        postings = index.get(term, {})
        idf = math.log((n - len(postings) + 0.5) / (len(postings) + 0.5) + 1)
        for doc_id, positions in postings.items():
            tf = len(positions)
            length_factor = K1 * (1 - B + B * lengths[doc_id] / average)
            scores[doc_id] += idf * tf * (K1 + 1) / (tf + length_factor)
    return dict(scores)


def top(scores, k=5):
    return sorted(scores.items(), key=lambda item: item[1], reverse=True)[:k]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    index, lengths = load_index()
    titles = {d["id"]: d["title"] for d in load_docs()}
    for name, model in (("TF-IDF", tfidf), ("BM25", bm25)):
        print(f"\n{name}")
        for rank, (doc_id, score) in enumerate(top(model(sys.argv[1], index, lengths)), 1):
            print(f"  {rank}. {titles[doc_id]}  ({score:.3f})")


if __name__ == "__main__":
    main()
