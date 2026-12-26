"""Boolean retrieval: every word must appear (AND); words after no/without are NOT."""
from preprocess import preprocess, tokenize

IGNORE = {"workout", "exercise", "exercises", "i", "want", "only"}


def boolean_search(query, index, lengths):
    include, exclude, negate = [], [], False
    for word in tokenize(query):
        if word in {"no", "without", "not"}:
            negate = True
            continue
        if word in IGNORE:
            continue
        for term in preprocess(word):
            (exclude if negate else include).append(term)
            negate = False
    if not include:
        return []
    result = set(lengths)
    for term in include:
        result &= set(index.get(term, {}))
    for term in exclude:
        result -= set(index.get(term, {}))
    return sorted(result)  # Boolean results have no ranking
