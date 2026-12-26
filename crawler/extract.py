"""Turn data/raw/*.html into data/exercises.jsonl

Usage: python crawler/extract.py
"""
import json
import os
import re

from bs4 import BeautifulSoup

# standard name -> words that mean it
MUSCLES = {
    "chest": r"chest|pectorals?|pectoralis|pecs",
    "back": r"latissimus|lats|rhomboids?|trapezius|erector spinae|back muscles|upper back|lower back",
    "shoulders": r"deltoids?|shoulder muscles",
    "biceps": r"biceps brachii|biceps(?! femoris)",
    "triceps": r"triceps(?! surae)",
    "forearms": r"forearms?",
    "abdominals": r"abdominals?|abs|rectus abdominis|obliques?|core muscles",
    "quadriceps": r"quadriceps|quads",
    "hamstrings": r"hamstrings?|biceps femoris",
    "glutes": r"glutes|gluteus|gluteal",
    "calves": r"calf|calves|gastrocnemius|soleus|triceps surae",
}
EQUIPMENT = {
    "dumbbell": r"dumbbells?",
    "barbell": r"barbells?",
    "kettlebell": r"kettlebells?",
    "bench": r"bench",
    "cable": r"cable machine|cables?",
    "pull-up bar": r"pull-?up bar|chin-?up bar|horizontal bar",
    "dip bars": r"parallel bars|dip bars?",
    "machine": r"machine",
}
NOT_EXERCISES = {"Eccentric training", "Split weight training"}
STOP_SECTIONS = {"see also", "references", "external links", "notes", "further reading"}


def find(table, text):
    return [name for name, pattern in table.items()
            if re.search(rf"\b(?:{pattern})\b", text, re.IGNORECASE)]


def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    title = soup.find("h1").get_text(strip=True)
    content = soup.select_one("div.mw-parser-output") or soup
    # noise removal: tables, navigation boxes, references
    for tag in content.select("table, style, script, sup.reference, .navbox, .reflist"):
        tag.decompose()
    lead, rest, in_lead = [], [], True
    for tag in content.find_all(["h2", "p", "li"]):
        text = " ".join(tag.get_text(" ").split())
        if tag.name == "h2":
            if text.replace("[ edit ]", "").strip().lower() in STOP_SECTIONS:
                break
            in_lead = False
        elif text:
            (lead if in_lead else rest).append(text)
    return title, " ".join(lead), " ".join(rest)


def extract(html):
    title, lead, rest = parse(html)
    # The introduction describes the exercise itself; later text often lists variations.
    intro = f"{title} {lead}"
    primary = find(MUSCLES, intro)
    secondary = [m for m in find(MUSCLES, rest) if m not in primary]
    return {
        "title": title,
        "instructions": f"{lead} {rest}".strip(),
        "primary_muscles": primary,
        "secondary_muscles": secondary,
        "equipment": find(EQUIPMENT, intro) or ["bodyweight"],
    }


def load_corrections(path="data/corrections.json"):
    """Fields you checked by hand: {"title": {"field": value}}"""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    kept, skipped = [], []
    corrections = load_corrections()
    with open("data/raw/pages.jsonl", encoding="utf-8") as manifest:
        for line in manifest:
            page = json.loads(line)
            with open(f"data/raw/{page['file']}", encoding="utf-8") as f:
                record = extract(f.read())
            record.update(corrections.get(record["title"], {}))
            title = record["title"]
            has_muscle = record["primary_muscles"] or record["secondary_muscles"]
            if has_muscle and title not in NOT_EXERCISES and not title.startswith("List of"):
                kept.append({"id": len(kept) + 1, "url": page["url"], **record})
            else:
                skipped.append(record["title"])  # probably not an exercise
    with open("data/exercises.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r) + "\n" for r in kept)
    with open("data/skipped.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(skipped))
    print("kept:", len(kept), "| skipped:", len(skipped))


if __name__ == "__main__":
    main()
