"""Focused BFS crawler: Wikipedia exercise categories -> data/raw/*.html

Usage: python crawler/crawl.py
"""
import json
import os
import sys
import time
from collections import deque
from urllib.parse import urldefrag, urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from check_site import AGENT  

SEEDS = [
    "https://en.wikipedia.org/wiki/Category:Bodyweight_exercises",
    "https://en.wikipedia.org/wiki/Category:Weight_training_exercises",
]
DELAY = 1.0      # politeness: seconds between requests
MAX_DEPTH = 2    # how far to follow subcategories
MAX_PAGES = 500  # safety stop


def load_rules(url, session):
    response = session.get(urljoin(url, "/robots.txt"), timeout=15)
    rules = RobotFileParser()
    if response.status_code != 404:
        response.raise_for_status()
        rules.parse(response.text.splitlines())
    else:
        rules.parse([])
    return rules


def category_links(url, html):
    """Links to subcategories and articles listed on a category page."""
    soup = BeautifulSoup(html, "html.parser")
    for a in soup.select("#mw-subcategories a[href], #mw-pages a[href]"):
        link = urldefrag(urljoin(url, a["href"])).url
        path = a["href"]
        is_category = "/wiki/Category:" in path
        is_article = "/wiki/" in path and ":" not in path.split("/wiki/")[-1]
        if is_category or is_article:
            yield link


def crawl(seeds):
    os.makedirs("data/raw", exist_ok=True)
    session = requests.Session()
    session.headers["User-Agent"] = AGENT
    rules = load_rules(seeds[0], session)

    frontier = deque((url, 0) for url in seeds)  # FIFO queue = BFS
    seen = set(seeds)
    saved = 0
    with open("data/raw/pages.jsonl", "w", encoding="utf-8") as manifest:
        while frontier and saved < MAX_PAGES:
            url, depth = frontier.popleft()
            if not rules.can_fetch(AGENT, url):
                print("blocked by robots.txt:", url)
                continue
            time.sleep(DELAY)
            try:
                response = session.get(url, timeout=15)
                response.raise_for_status()
            except requests.RequestException as error:
                print("failed:", url, error)
                if getattr(error.response, "status_code", None) == 429:
                    sys.exit("The site asks us to slow down. Stop and raise DELAY.")
                continue

            if "/wiki/Category:" in url:
                if depth < MAX_DEPTH:
                    for link in category_links(url, response.text):
                        if link not in seen:
                            seen.add(link)
                            frontier.append((link, depth + 1))
                continue  # category pages are only for finding links

            saved += 1
            name = f"{saved:04d}.html"
            with open(f"data/raw/{name}", "w", encoding="utf-8") as f:
                f.write(response.text)
            title = BeautifulSoup(response.text, "html.parser").find("h1")
            record = {"file": name, "url": url,
                      "title": title.get_text(strip=True) if title else ""}
            manifest.write(json.dumps(record) + "\n")
            print(saved, record["title"])
    print("done. pages saved:", saved)


if __name__ == "__main__":
    crawl(sys.argv[1:] or SEEDS)
