"""Step 1: read the six PDFs, clean the text and split it by section."""
import json
import re
from pathlib import Path

import pymupdf

BASE = Path(__file__).parent
DATA = BASE / "data"

CATEGORIES = {
    "sample_1.pdf": "Fixed Deposits & Wealth",
    "sample_2.pdf": "Payments & UPI",
    "sample_3.pdf": "Credit Cards",
    "sample_4.pdf": "Savings Accounts",
    "sample_5.pdf": "Personal Loans",
    "sample_6.pdf": "KYC & Security",
}


def clean(line):
    line = line.replace("**", "")
    # The rupee sign is read as "I" or a black box, e.g. I25,000
    line = re.sub(r"(?<![A-Za-z])[I■](?=\d)", "₹", line)
    return re.sub(r"[ \t]+", " ", line).strip()


def load_sections():
    sections = []
    for filename, category in CATEGORIES.items():
        current = None
        with pymupdf.open(DATA / filename) as doc:
            for page_number, page in enumerate(doc, start=1):
                for raw in page.get_text().splitlines():
                    line = clean(raw)
                    if not line:
                        continue
                    # A new heading such as "Section 4: ..." starts a new section.
                    # Table of contents lines start with a bullet, so they don't match.
                    if re.match(r"Section \d+:", line):
                        current = {"source": filename, "category": category,
                                   "section": line, "page": page_number, "text": "", "lines": []}
                        sections.append(current)
                    elif current:
                        current["text"] += line + "\n"
                        current["lines"].append((page_number, line))
    return sections


if __name__ == "__main__":
    sections = load_sections()
    (BASE / "sections.json").write_text(
        json.dumps(sections, indent=2, ensure_ascii=False), encoding="utf-8")
    for name in CATEGORIES:
        print(name, sum(s["source"] == name for s in sections), "sections")
    print("Total:", len(sections))
