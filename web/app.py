"""Run from the project folder:  python web/app.py  then open http://localhost:5000"""
import sys
import time
from pathlib import Path
from urllib.parse import quote_plus

from flask import Flask, jsonify, request, send_file

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "search"))
from arabic import translate  # noqa: E402
from index import build_index, load_docs  # noqa: E402
from query import search  # noqa: E402
from ranking import bm25, tfidf  # noqa: E402

app = Flask(__name__)
docs = load_docs(ROOT / "data" / "exercises.jsonl")
index, lengths = build_index(docs)


@app.get("/")
def home():
    return send_file(Path(__file__).with_name("index.html"))


@app.get("/api/search")
def api():
    start = time.perf_counter()
    typed, unknown = translate(request.args.get("q", ""))
    full = " ".join(filter(None, [request.args.get("muscle"),
                                  request.args.get("equipment"), typed]))
    model = tfidf if request.args.get("model") == "tfidf" else bm25
    found = search(full, docs, index, lengths, model=model, k=20)[1] if full else []
    results = [{**d, "score": round(s, 3),
                "video": "https://www.youtube.com/results?search_query="
                         + quote_plus(d["title"] + " exercise tutorial")}
               for d, s in found]
    return jsonify(results=results, unknown=unknown,
                   ms=round((time.perf_counter() - start) * 1000))


if __name__ == "__main__":
    app.run(debug=True)
