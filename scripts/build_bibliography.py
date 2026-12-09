"""Rebuild the public bibliography from source-checked publication metadata.

Reads assets/publications.json (hand-checked records plus records merged from
the COBISS export by scripts/import_cobiss.py) and writes
_pages/publications.md and assets/bibliography.bib.
"""

import json
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "assets/publications.json").read_text(encoding="utf-8"))
works = sorted(data["publications"], key=lambda w: (-(w["year"] or 0), w["title"].lower()))

DEFAULT_CATEGORY = {"article": "journal", "inproceedings": "conference", "incollection": "chapter",
                    "phdthesis": "thesis", "thesis": "thesis", "techreport": "report", "misc": "talk"}
for w in works:
    w.setdefault("category", DEFAULT_CATEGORY[w["type"]])


def bib_name(name):
    first, last = name.rsplit(" ", 1)
    return f"{last}, {first}"


def bib_entry(work):
    fields = {
        "author": " and ".join(map(bib_name, work["authors"])),
        "title": "{" + work["title"] + "}",
        "year": work["year"],
    }
    for key in ("journal", "booktitle", "school", "publisher", "howpublished", "volume", "number",
                "pages", "eid", "doi", "url", "note"):
        if work.get(key):
            fields[key] = work[key]
    if work.get("project"):
        fields["note"] = "; ".join(filter(None, [fields.get("note"), "Project: " + work["project"]]))
    if work.get("cobiss"):
        fields["cobiss"] = work["cobiss"]
    fields["urldate"] = work["verified_on"]
    body = ",\n".join("  " + k + " = {" + str(v).replace("&", r"\&") + "}"
                        for k, v in fields.items())
    return "@" + work["type"] + "{" + work["id"] + ",\n" + body + "\n}"


def cobiss_url(work):
    return f"https://plus-legacy.cobiss.net/cobiss/si/sl/bib/{work['cobiss']}"


def citation(work):
    authors = work["authors"]
    shown = authors[:4] if len(authors) > 6 else authors
    names = ", ".join("**Klemen Kenda**" if n == "Klemen Kenda" else n for n in shown)
    if len(authors) > 6:
        names += ", et al."
    venue = (work.get("journal") or work.get("booktitle") or work.get("school")
             or work.get("howpublished") or work.get("note") or "")
    if work.get("volume"):
        venue += " " + work["volume"]
        if work.get("number"):
            venue += "(" + work["number"] + ")"
    if work.get("pages"):
        venue += ": " + work["pages"].replace("--", "–")
    elif work.get("eid"):
        venue += ", article " + work["eid"]
    if work["type"] == "thesis" and work.get("note"):
        venue = work["note"] + ", " + venue
    links = []
    if work.get("doi"):
        links.append("[DOI](https://doi.org/" + work["doi"] + ")")
    if work.get("url"):
        links.append("[Source](" + work["url"] + ")")
    if work.get("code"):
        links.append("[Code](" + work["code"] + ")")
    if work.get("cobiss"):
        links.append("[COBISS](" + cobiss_url(work) + ")")
    venue = venue.strip()
    return (f"- {names} ({work['year']}). *{work['title']}*." + (f" {venue}." if venue else "")
            + (" " + " · ".join(links) + "." if links else ""))


header = """---
title: Publications
description: Journal articles, conference papers, chapters, theses, talks and project reports.
lead: Journal articles, conference papers, book chapters and theses. Full records are in my COBISS bibliography.
layout: page
permalink: /publications/
nav_order: 3
last_verified: 2026-12-09
---

**Also on:** [COBISS personal bibliography](https://bib.cobiss.net/biblioweb/biblio/si/slv/cris/34645) · [SICRIS](https://cris.cobiss.net/ecris/si/sl/researcher/39344) · [ORCID](https://orcid.org/0000-0002-4918-0650) · [DBLP](https://dblp.dagstuhl.de/pid/121/4836.html) · [ResearchGate](https://www.researchgate.net/profile/Klemen-Kenda-2).

**Downloads:** [BibTeX](/assets/bibliography.bib) · [Structured bibliography](/assets/publications.json).

"""
header = header.replace("last_verified: 2026-12-09", "last_verified: " + data["verified_on"])
count = Counter(w["category"] for w in works)
export = data.get("cobiss_export", {})
parts = [header.rstrip()]


def section(heading, predicate, note=None):
    items = [citation(w) for w in works if predicate(w)]
    if not items:
        return
    parts.append("## " + heading)
    parts.extend(items)
    if note:
        parts.append(note)


section("Journal articles",  lambda w: w["category"] == "journal")
section("Recent conference papers", lambda w: w["category"] == "conference" and w["year"] >= 2024)
section("Earlier conference papers", lambda w: w["category"] == "conference" and w["year"] < 2024)
section("Book chapters",  lambda w: w["category"] == "chapter")
section("Theses",  lambda w: w["category"] == "thesis")
section("Talks and conference abstracts", lambda w: w["category"] in ("talk", "abstract"))

reports = [w for w in works if w["category"] == "report"]
if reports:
    by_project = OrderedDict()
    for w in sorted(reports, key=lambda w: (w.get("project") is None, w.get("project") or "", -(w["year"] or 0))):
        by_project.setdefault(w.get("project") or "Other project reports", []).append(w)
    parts.append("## Project reports and deliverables")
    block = ['<details markdown="1">', f"<summary>{len(reports)} reports, grouped by project</summary>", ""]
    for project, items in by_project.items():
        block += [f"**{project}**", ""] + [citation(w) for w in items] + [""]
    block.append("</details>")
    parts.append("\n".join(block))

(ROOT / "_pages/publications.md").write_text("\n\n".join(parts).rstrip() + "\n", encoding="utf-8")
bib = "% Bibliography of Klemen Kenda: COBISS export plus source-checked additions.\n% UTF-8. Verified " + data["verified_on"] + ".\n\n"
bib += "\n\n".join(map(bib_entry, works)) + "\n"
(ROOT / "assets/bibliography.bib").write_text(bib, encoding="utf-8")
# Copy for Jekyll layouts (home page "Selected publications" reads site.data.publications)
(ROOT / "_data/publications.json").write_text(json.dumps({"publications": works}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"Built {len(works)} bibliography entries: {dict(count)}")
