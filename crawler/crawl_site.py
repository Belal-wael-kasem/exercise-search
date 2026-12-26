"""Crawl the local practice site and ADD its exercises to data/exercises.jsonl

Usage: keep "python -m http.server 8000 --directory site" running, then
       python crawler/crawl_site.py
"""
import json
import re
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

START = "http://localhost:8000/index.html"
BACK = {"lats", "middle back", "lower back", "traps"}
EQUIPMENT = {"body only": "bodyweight", "kettlebells": "kettlebell", "e-z curl bar": "barbell"}
# things the dataset does not list as equipment, found in the text
SUPPORTS = {"bench": r"bench",
            "pull-up bar": r"(pull|chin)[- ]?up bar",
            "dip bars": r"(dip|parallel) bars"}


def texts(soup, css_class):
    return [li.get_text(strip=True) for li in soup.select(f"ul.{css_class} li")]


def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    title = soup.find("h1").get_text(strip=True)
    instructions = " ".join(texts(soup, "instructions"))
    primary = list(dict.fromkeys("back" if m in BACK else m for m in texts(soup, "primary")))
    secondary = [m for m in dict.fromkeys(
        "back" if m in BACK else m for m in texts(soup, "secondary")) if m not in primary]
    equipment = [EQUIPMENT.get(e, e) for e in texts(soup, "equipment")] or ["other"]
    for name, pattern in SUPPORTS.items():
        if re.search(rf"\b{pattern}\b", f"{title} {instructions}", re.IGNORECASE):
            equipment.append(name)
    return {"title": title, "instructions": instructions, "primary_muscles": primary,
            "secondary_muscles": secondary, "equipment": equipment}


def main(start=START, path="data/exercises.jsonl"):
    session = requests.Session()
    response = session.get(start, timeout=15)
    response.raise_for_status()
    links = [urljoin(start, a["href"])
             for a in BeautifulSoup(response.text, "html.parser").select("a[href]")]
    with open(path, encoding="utf-8") as f:  # keep what came from other sites
        docs = [d for d in map(json.loads, f) if not d["url"].startswith(urljoin(start, "/"))]
    kept = len(docs)
    for url in dict.fromkeys(links):  # our own server, so no delay is needed
        page = session.get(url, timeout=15)
        page.raise_for_status()
        docs.append({"url": url, **parse(page.content.decode("utf-8"))})
    with open(path, "w", encoding="utf-8") as f:
        for number, doc in enumerate(docs, 1):
            f.write(json.dumps({**doc, "id": number}) + "\n")
    print(f"kept: {kept} | added: {len(docs) - kept} | total: {len(docs)}")


if __name__ == "__main__":
    main()
