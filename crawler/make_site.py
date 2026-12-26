"""Build a local practice website from the free-exercise-db dataset.

Run once: python crawler/make_site.py   (creates the folder site/)
"""
import json
import os
from html import escape

import requests

SOURCE = ("https://raw.githubusercontent.com/yuhonas/free-exercise-db/"
          "main/dist/exercises.json")


def page(title, body):
    return (f"<!doctype html><html><head><meta charset='utf-8'>"
            f"<title>{escape(title)}</title></head><body>{body}</body></html>")


def items(css_class, values):
    lis = "".join(f"<li>{escape(v)}</li>" for v in values)
    return f"<ul class='{css_class}'>{lis}</ul>"


def build(exercises, folder="site"):
    os.makedirs(f"{folder}/exercise", exist_ok=True)
    links = []
    for number, ex in enumerate(exercises, 1):
        equipment = [ex["equipment"]] if ex.get("equipment") else []
        body = (f"<h1>{escape(ex['name'])}</h1>"
                "<h2>Primary muscles</h2>" + items("primary", ex["primaryMuscles"])
                + "<h2>Secondary muscles</h2>" + items("secondary", ex["secondaryMuscles"])
                + "<h2>Equipment</h2>" + items("equipment", equipment)
                + "<h2>Instructions</h2>" + items("instructions", ex["instructions"]))
        with open(f"{folder}/exercise/{number}.html", "w", encoding="utf-8") as f:
            f.write(page(ex["name"], body))
        links.append(f"<li><a href='exercise/{number}.html'>{escape(ex['name'])}</a></li>")
    with open(f"{folder}/index.html", "w", encoding="utf-8") as f:
        f.write(page("Exercises", "<ul>" + "".join(links) + "</ul>"))
    with open(f"{folder}/robots.txt", "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\n")
    return len(links)


if __name__ == "__main__":
    response = requests.get(SOURCE, timeout=60)
    response.raise_for_status()
    print("pages created:", build(response.json()))
