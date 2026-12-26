"""Check ONE page before crawling a site.

Usage: python crawler/check_site.py <page URL> "<exercise name shown on that page>"
"""
import sys
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests

AGENT = "StudentIRProject/0.1 (belalwael88827@gmail.com)"


def allowed_by_robots(url):
    response = requests.get(urljoin(url, "/robots.txt"),
                            headers={"User-Agent": AGENT}, timeout=15)
    if response.status_code == 404:  # no rules file
        return True
    response.raise_for_status()  # any other error: stop and look
    rules = RobotFileParser()
    rules.parse(response.text.splitlines())
    return rules.can_fetch(AGENT, url)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    url, name = sys.argv[1], sys.argv[2]
    if not allowed_by_robots(url):
        sys.exit("STOP: robots.txt does not allow this page.")
    print("robots.txt: allowed")
    page = requests.get(url, headers={"User-Agent": AGENT}, timeout=15)
    print("HTTP status:", page.status_code)
    page.raise_for_status()
    with open("data/raw/test_page.html", "w", encoding="utf-8") as f:
        f.write(page.text)
    if name.lower() in page.text.lower():
        print("GOOD: the name is in the HTML, so a simple crawler can read it.")
    else:
        print("NOT FOUND: the page may be built by JavaScript, or check the spelling.")


if __name__ == "__main__":
    main()
