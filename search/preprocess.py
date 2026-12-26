"""Tokenize, remove stop words, stem. Used for BOTH documents and queries."""
import re
from nltk.stem import PorterStemmer

STOP_WORDS = {
    "a", "an", "and", "the", "of", "to", "in", "on", "at", "for", "with",
    "your", "you", "is", "are", "it", "then", "from", "or", "while", "until",
}
stemmer = PorterStemmer()


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def preprocess(text):
    return [stemmer.stem(t) for t in tokenize(text) if t not in STOP_WORDS]


if __name__ == "__main__":
    print(preprocess("Lie on the floor and press two Dumbbells over your chest."))
    print(preprocess("chest workout with dumbbells"))
