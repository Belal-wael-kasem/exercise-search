"""Translate an Arabic gym query into the English words the engine understands."""
import re


def normalize(text):
    text = re.sub(r"[\u064b-\u0652\u0640]", "", text)
    return text.translate(str.maketrans("أإآىة", "ااايه"))


WORDS = {normalize(k): v for k, v in {
    "صدر": "chest", "ظهر": "back", "كتف": "shoulders", "اكتاف": "shoulders",
    "باي": "biceps", "بايسبس": "biceps", "تراي": "triceps", "ترايسبس": "triceps",
    "ساعد": "forearms", "سواعد": "forearms", "بطن": "abdominals", "معده": "abdominals",
    "رجل": "legs", "ارجل": "legs", "رجلين": "legs", "فخذ": "quadriceps",
    "خلفيه": "hamstrings", "مؤخره": "glutes", "سمانه": "calves",
    "دمبل": "dumbbell", "دامبل": "dumbbell", "بار": "barbell", "بنش": "bench",
    "كيبل": "cable", "كابل": "cable", "جهاز": "machine", "مكنه": "machine",
    "ضغط": "press", "سحب": "pull", "سكوات": "squat", "تفتيح": "fly", "تجديف": "row",
    "بدون": "no", "بلا": "no", "لا": "no", "غير": "no", "فقط": "only",
}.items()}
SKIP = {normalize(w) for w in "تمرين تمارين عايز اريد من مع علي في و".split()}


def translate(query):
    words, unknown = [], []
    for word in re.findall(r"[\u0621-\u064a]+|[a-zA-Z0-9]+", normalize(query)):
        for form in (word, re.sub(r"^(وال|بال|لل|ال|و|ب|ل)", "", word)):
            if form in WORDS or form in SKIP or form.isascii():
                if form == "فقط" and words:   # "دمبل فقط" -> "only dumbbell"
                    words.insert(len(words) - 1, "only")
                elif form not in SKIP:
                    words.append(WORDS.get(form, form))
                break
        else:
            unknown.append(word)
    return " ".join(words), unknown
