"""Constraint-aware search: understands no / without / not / only.

Usage: python search/query.py "chest workout with dumbbells, no bench"
"""
import re
import sys

from index import load_docs
from preprocess import preprocess, tokenize
from ranking import bm25, load_index

EQUIPMENT = {"dumbbell": "dumbbell", "dumbbells": "dumbbell", "db": "dumbbell",
             "barbell": "barbell", "barbells": "barbell", "bench": "bench",
             "kettlebell": "kettlebell", "kettlebells": "kettlebell",
             "cable": "cable", "cables": "cable", "machine": "machine",
             "machines": "machine", "pullupbar": "pull-up bar",
             "dipbars": "dip bars", "bodyweight": "bodyweight"}
MUSCLES = {name: [name] for name in (
    "chest", "back", "shoulders", "biceps", "triceps", "forearms",
    "abdominals", "quadriceps", "hamstrings", "glutes", "calves")}
MUSCLES.update({"pecs": ["chest"], "abs": ["abdominals"], "core": ["abdominals"],
                "quads": ["quadriceps"], "shoulder": ["shoulders"],
                "legs": ["quadriceps", "hamstrings", "glutes", "calves"]})
NEGATIONS, CONNECTORS = {"no", "without", "not"}, {"and", "or", "nor", "a", "any"}
# Articles list these as alternatives ("dumbbell or barbell"), not all needed at once.
ALTERNATIVES = {"dumbbell", "barbell", "kettlebell", "cable", "machine"}
IGNORE = {"workout", "exercise", "exercises", "with", "for", "i", "want"}


def edit_distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            new.append(min(row[j] + 1, new[j - 1] + 1, row[j - 1] + (x != y)))
        row = new
    return row[-1]


def correct(word, vocabulary):
    if len(word) < 4 or word in vocabulary:
        return word
    best = min(sorted(vocabulary), key=lambda v: edit_distance(word, v))
    return best if edit_distance(word, best) <= 2 else word


def parse(query, vocabulary):
    text = query.lower()
    text = re.sub(r"body[ -]?weight", "bodyweight", text)
    text = re.sub(r"(pull|chin)[ -]?up bar", "pullupbar", text)
    text = re.sub(r"dip bars?", "dipbars", text)
    q = {"need": set(), "only": set(), "not_equipment": set(), "muscles": set(),
         "not_muscles": set(), "not_words": set(), "terms": []}
    mode, used = None, False
    for word in tokenize(text):
        if word in NEGATIONS or word == "only":
            mode, used = ("only" if word == "only" else "not"), False
            continue
        if word in CONNECTORS:
            continue
        if used:  # the constraint already has its object
            mode, used = None, False
        word = correct(word, vocabulary)
        if word in EQUIPMENT:
            key = {"not": "not_equipment", "only": "only", None: "need"}[mode]
            q[key].add(EQUIPMENT[word])
        elif word in MUSCLES:
            q["not_muscles" if mode == "not" else "muscles"].update(MUSCLES[word])
        elif mode == "not":
            q["not_words"].update(preprocess(word))
        elif word in IGNORE:
            continue
        if mode != "not":
            # search with the standard names, so "pecs" also finds "chest"
            q["terms"].extend(MUSCLES.get(word, [EQUIPMENT.get(word, word)]))
        used = mode is not None
    return q


def allowed(doc, q):
    equipment, primary = set(doc["equipment"]), set(doc["primary_muscles"])
    title = set(preprocess(doc["title"]))
    banned = q["not_equipment"]
    banned_in_title = {t for e in banned for t in preprocess(e)} | q["not_words"]
    if equipment & banned or title & banned_in_title:
        return False
    if primary & q["not_muscles"]:
        return False
    if q["muscles"] and not (primary | set(doc["secondary_muscles"])) & q["muscles"]:
        return False
    if q["need"] and not equipment & q["need"]:
        return False
    if q["only"]:
        supports = equipment - ALTERNATIVES - {"bodyweight"}  # bench, bars
        options = equipment & ALTERNATIVES
        if not supports <= q["only"] or (options and not options & q["only"]):
            return False
    return True


def search(query, docs, index, lengths, model=bm25, k=5):
    vocabulary = set(EQUIPMENT) | set(MUSCLES) | IGNORE
    for d in docs:
        vocabulary.update(tokenize(d["title"] + " " + d["instructions"]))
    q = parse(query, vocabulary)
    by_id = {d["id"]: d for d in docs}
    scores = model(" ".join(q["terms"]), index, lengths)
    scores = {i: s for i, s in scores.items() if allowed(by_id[i], q)}
    # exercises that use the equipment you named come before the others
    wanted = q["need"] | q["only"]
    ranked = sorted(scores.items(), reverse=True,
                    key=lambda x: (  # main muscle first, then your equipment, then score
                        bool(q["muscles"] & set(by_id[x[0]]["primary_muscles"])),
                        bool(wanted & set(by_id[x[0]]["equipment"])), x[1]))
    return q, [(by_id[i], s) for i, s in ranked[:k]]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    index, lengths = load_index()
    q, results = search(sys.argv[1], load_docs(), index, lengths)
    print("understood:", {k: sorted(v) if isinstance(v, set) else v
                          for k, v in q.items() if v})
    for rank, (doc, score) in enumerate(results, 1):
        print(f"{rank}. {doc['title']}  ({score:.3f})")
        print(f"   muscles: {', '.join(doc['primary_muscles'])} | "
              f"equipment: {', '.join(doc['equipment'])}")
    if not results:
        print("No exercise satisfies all the constraints.")


if __name__ == "__main__":
    main()
