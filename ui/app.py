"""Web interface.  Run from the project folder:  streamlit run ui/app.py"""
import sys
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent / "search"))
from index import build_index, load_docs  # noqa: E402
from muscle_map import muscle_map  # noqa: E402
from query import search  # noqa: E402
from ranking import bm25, tfidf, top  # noqa: E402

MUSCLES = ["any", "chest", "back", "shoulders", "biceps", "triceps", "forearms",
           "abdominals", "quadriceps", "hamstrings", "glutes", "calves"]
EQUIPMENT = ["any", "bodyweight", "dumbbell", "barbell", "kettlebell", "cable", "machine"]


@st.cache_resource
def load():
    docs = load_docs()
    index, lengths = build_index(docs)
    return docs, index, lengths


st.title("Exercise Search Engine")
query = st.text_input("Search", "chest workout with dumbbells, no bench")
left, middle, right = st.columns(3)
muscle = left.selectbox("Muscle", MUSCLES)
equipment = middle.selectbox("Equipment", EQUIPMENT)
model = right.selectbox("Model", ["BM25", "TF-IDF"])
smart = st.toggle("Constraint-aware search (no / without / only)", value=True)

# the dropdown choices are added in front of the typed query
full = " ".join([x for x in (muscle, equipment) if x != "any"] + [query]).strip()

if full:
    docs, index, lengths = load()
    ranker = bm25 if model == "BM25" else tfidf
    q, results = search(full, docs, index, lengths, model=ranker, k=5)
    if not smart:  # plain model: the words are searched as typed, nothing is filtered
        by_id = {d["id"]: d for d in docs}
        results = [(by_id[i], s) for i, s in top(ranker(full, index, lengths), 5)]
    understood = {
        "muscles": q["muscles"], "with": q["need"], "only": q["only"],
        "without": q["not_equipment"] | q["not_muscles"] | q["not_words"]}
    st.caption(" | ".join(f"{name}: {', '.join(sorted(v))}"
                          for name, v in understood.items() if v)
               if smart else f"Plain {model}: no constraints applied")
    if not results:
        st.warning("No exercise satisfies all the constraints.")
    for doc, score in results:
        with st.container(border=True):
            text, figure = st.columns([2, 1])
            text.subheader(doc["title"])
            text.write(f"**Primary:** {', '.join(doc['primary_muscles']) or '-'}")
            text.write(f"**Secondary:** {', '.join(doc['secondary_muscles']) or '-'}")
            text.write(f"**Equipment:** {', '.join(doc['equipment'])}")
            text.caption(f"score {score:.3f}")
            if doc["url"].startswith("http"):
                text.markdown(f"[Source]({doc['url']})")
            figure.image(muscle_map(doc["primary_muscles"], doc["secondary_muscles"]))
            with st.expander("Instructions"):
                st.write(doc["instructions"])
