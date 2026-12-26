"""Find duplicate exercises with a checksum (exact) and SimHash (near).

Usage: python crawler/dedup.py           (report only)
       python crawler/dedup.py --apply   (also remove the duplicates)
"""
import hashlib
import json
import re
import sys
from collections import Counter

PATH = "data/exercises.jsonl"
BITS, MAX_DISTANCE = 64, 3


def words(doc):
    return re.findall(r"[a-z0-9]+", doc["instructions"].lower())


def shingles(doc):
    """Overlapping 3-word groups, so common single words matter much less."""
    w = words(doc)
    return [" ".join(w[i:i + 3]) for i in range(max(1, len(w) - 2))]


def checksum(doc):
    return hashlib.md5(" ".join(words(doc)).encode()).hexdigest()


def simhash(doc):
    totals = [0] * BITS
    for word, count in Counter(shingles(doc)).items():
        value = int(hashlib.md5(word.encode()).hexdigest()[:16], 16)
        for bit in range(BITS):
            totals[bit] += count if value >> bit & 1 else -count
    return sum(1 << bit for bit in range(BITS) if totals[bit] > 0)


def find_duplicates(docs):
    """Return (kept document, duplicate document, method) for each duplicate."""
    kept, found = [], []
    for doc in docs:
        if len(words(doc)) < 20:  # too little text to compare
            kept.append((doc, None, None))
            continue
        exact, near = checksum(doc), simhash(doc)
        for other, other_exact, other_near in kept:
            if exact == other_exact:
                found.append((other, doc, "checksum"))
                break
            if other_near is not None and bin(near ^ other_near).count("1") <= MAX_DISTANCE:
                found.append((other, doc, "simhash"))
                break
        else:
            kept.append((doc, exact, near))
    return found


def main():
    with open(PATH, encoding="utf-8") as f:
        docs = [json.loads(line) for line in f]
    found = find_duplicates(docs)
    for original, copy, method in found:
        print(f"{method}: '{copy['title']}' duplicates '{original['title']}'")
    print("documents:", len(docs), "| duplicates:", len(found))
    if "--apply" in sys.argv:
        remove = {copy["id"] for _, copy, _ in found}
        with open(PATH, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(d) + "\n" for d in docs if d["id"] not in remove)
        print("removed. Now run: python search/index.py")


if __name__ == "__main__":
    main()
