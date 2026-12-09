"""Merge a COBISS personal-bibliography HTML export into assets/publications.json.

Usage (from the project root):
    python scripts/import_cobiss.py _research/cobiss/<export>.html [--dry-run]
    python scripts/build_bibliography.py

* Records are matched by COBISS.SI-ID, then DOI, then normalised title, so the
  import can be re-run on a newer export without creating duplicates.
* Existing hand-checked records are never overwritten; they only gain a
  `cobiss` field.
* Citation counts and JCR/SNIP data in the export are deliberately ignored.
* Secondary authorship (editor, co-supervisor, narrator) and unclassified
  items are not publications; co-supervised theses are reported for
  the Teaching page but not added here.
"""

import html
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "assets/publications.json"

# COBISS typology -> (BibTeX type, site category)
TYPOLOGY = {
    "1.01": ("article", "journal"),
    "1.03": ("article", "journal"),
    "1.05": ("article", "popular"),
    "1.08": ("inproceedings", "conference"),
    "1.10": ("inproceedings", "abstract"),
    "1.12": ("inproceedings", "abstract"),
    "1.16": ("incollection", "chapter"),
    "2.08": ("phdthesis", "thesis"),
    "2.11": ("thesis", "thesis"),
    "2.12": ("techreport", "report"),
    "2.13": ("techreport", "report"),
    "2.14": ("techreport", "report"),
    "3.15": ("misc", "talk"),
    "3.16": ("misc", "talk"),
}
# Typologies kept out of the public bibliography (school/seminar work, bulletins)
SKIP_TYPOLOGY = {"2.25"}
NOTES = {
    "1.03": "Short scientific article",
    "1.05": "Popular article (in Slovene)",
    "1.10": "Invited lecture, published abstract",
    "1.12": "Published abstract",
    "2.11": "Diploma thesis",
    "2.12": "Final research report",
    "2.13": "Project report",
    "2.14": "Project deliverable",
    "3.15": "Conference presentation without proceedings",
    "3.16": "Invited lecture without proceedings",
}
# Readable venue names for proceedings whose catalogue titles are very long (by COBISS.SI-ID)
VENUE_OVERRIDES = {
    "29098791": "ES4ML Workshop, NIPS 2014, Montreal",
    "87617283": "Advances in Production Management Systems (APMS 2021)",
    "87606019": "CAiSE 2021 International Workshops",
    "28308995": "9th International Young Scientists Conference in Computational Science (YSC 2020)",
    "31722791": "Fragile Earth Workshop, KDD 2018, London",
    "28974083": "KDD 2018 Project Showcase Track, London",
    "28975619": "KDD 2018 Project Showcase Track, London",
    "30871079": "Information Society IS 2017, volume C",
    "28022823": "Discovery Science 2014, late-breaking papers",
    "15286055": "Accelerator and Large Experimental Physics Control Systems (ICALEPCS)",
    "29384743": "IISA 2015, 6th International Conference on Information, Intelligence, Systems and Applications",
    "29384999": "IISA 2015, 6th International Conference on Information, Intelligence, Systems and Applications",
    "247360771": "17th Jožef Stefan International Postgraduate School Students' Conference",
    "25921575": "Pervasive 2012 Workshops, Newcastle",
}
# Project detection for reports and deliverables (keyword in catalogue record -> project)
PROJECTS = [("NRG4CAST", "NRG4CAST"), ("SUNSEED", "SUNSEED"), ("FACTLOG", "FACTLOG"),
            ("NAIADES", "NAIADES"), ("Water4Cities", "Water4Cities"),
            ("PerceptiveSentinel", "PerceptiveSentinel"), ("eLENS", "EnviroLENS"),
            ("Plooto", "Plooto"), ("CRIS ", "Plooto"), ("Renoir", "RENOIR"),
            ("construction sector", "AI in construction"), ("gradbenem sektorju", "AI in construction")]
# Project assignments confirmed by the owner where the catalogue record does not name the project
PROJECT_OVERRIDES = {
    "28173607": "SUNSEED",  # D2.2.1 DSO-telecom converged communication networks (2014)
    "30612263": "SUNSEED",  # D5.3 Field trial measurement reports (2014)
    "29814823": "SUNSEED",  # D4.2.2 Smart grid forecasting algorithms and mechanisms prototype (2016)
}
JOURNAL_NAMES = {
    "Applied sciences": "Applied Sciences",
    "IEEE transactions on plasma science": "IEEE Transactions on Plasma Science",
}

UP = "A-ZČŠŽĆĐÖÜÄÉÈ"
AUTHOR = rf"[{UP}][{UP}'\- ]+, [^,]+?(?: \([^)]*\))?"


def text_of(fragment):
    fragment = re.sub(r"<[^>]+>", "", fragment)
    return re.sub(r"\s+", " ", html.unescape(fragment)).strip()


def norm_title(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return re.sub(r"[^a-z0-9]+", "", t)[:60]


def person(raw):
    raw = re.sub(r"\s*\([^)]*\)", "", raw).strip()
    surname, given = raw.split(", ", 1)
    surname = " ".join("-".join(q.capitalize() for q in p.split("-")) for p in surname.split(" "))
    return f"{given.strip()} {surname}"


def split_authors(s):
    """Return (authors, rest) from 'SURNAME, Given, SURNAME, Given[, et al]. Rest'."""
    m = re.match(rf"^((?:{AUTHOR}, )*{AUTHOR})(, et al)?\.(?: (.*))?$", s)
    if not m:
        return [], s
    names = re.findall(rf"(?:^|, )({AUTHOR})(?=, [{UP}][{UP}'\- ]+, |$)", m.group(1))
    return [person(n) for n in names], m.group(3) or ""


def short_venue(v):
    v = re.sub(r"\s+", " ", v).strip(" .")
    year = re.search(r"\b(?:IS|SiKDD) ?(\d{4})\b", v)
    if "SiKDD" in v and year:
        return f"SiKDD {year.group(1)}, Information Society"
    if "multikonference Informacijska družba" in v and year:
        return f"Information Society IS {year.group(1)}"
    if v in JOURNAL_NAMES:
        return JOURNAL_NAMES[v]
    parts = [p.strip() for p in v.split(" : ")]
    out = parts[0]
    if len(parts) > 1 and len(parts[1]) < 45 and not re.search(r"\d{1,2}\.|\d{4}|ur\.", parts[1]):
        out += ": " + parts[1]
    return out


def parse(path):
    src = Path(path).read_text(encoding="utf-8")
    body = src.split("SEKUNDARNO AVTORSTVO")[0]  # primary authorship only
    secondary = src.split("SEKUNDARNO AVTORSTVO")[1] if "SEKUNDARNO AVTORSTVO" in src else ""
    records, typ = [], None
    for m in re.finditer(r'<h4[^>]*>(.*?)</h4>|<div class="rec"[^>]*>(.*?)</div>', body, re.S):
        if m.group(1):
            typ = text_of(m.group(1)).split()[0]
            continue
        raw = m.group(2)
        cobiss = re.search(r"COBISS\.SI-ID\s*<a href=\"([^\"]+)\"[^>]*>(\d+)</a>", raw)
        doi = re.search(r'dx\.doi\.org/([^"]+)"', raw)
        links = [h for h in re.findall(r'href="([^"]+)"', raw)
                 if not re.search(r"cobiss\.net|webofscience|scopus\.com|doi\.org", h)]
        italic = re.search(r"<i>(.*?)</i>", raw, re.S)
        pre = text_of(re.sub(r"<a name=[^>]*>.*?</a>", "", raw[: italic.start()] if italic else raw))
        post = text_of(raw[italic.end():]) if italic else ""
        authors, rest = split_authors(pre)
        bibtype, category = TYPOLOGY.get(typ, (None, None))
        rec = {"typology": typ, "type": bibtype, "category": category, "authors": authors,
               "cobiss": cobiss.group(2) if cobiss else None,
               "cobiss_url": cobiss.group(1) if cobiss else None}
        if typ and typ.startswith("1."):          # contribution: <i> is the venue
            title = re.split(r"\. V:|\. https?://", rest)[0].rstrip(" .")
            venue = text_of(italic.group(1)) if italic else ""
            tail = post
        else:                                     # monograph/talk: <i> is the title
            title = text_of(italic.group(1)) if italic else rest.split(" . ")[0]
            venue, tail = "", post or rest
        if " : presented at " in title:
            title, event = title.split(" : presented at ", 1)
            rec["howpublished"] = "Presented at " + event.strip(" .")
        rec["title"] = re.sub(r"\s+:\s+", ": ", title).strip(" .")
        yr = r"\b(19[89]\d|20[0-3]\d)\b"
        year = (re.search(yr, tail) or re.search(yr, rest) or re.search(yr, venue)
                or re.search(yr, rec.get("howpublished", "")) or re.search(yr, text_of(raw)))
        rec["year"] = int(year.group(1)) if year else None
        pages = re.search(r"\b[Ss]tr\. ?(\d+(?:-\d+)?)(?:-(\d+))?", tail)
        if pages and rec["type"] in ("article", "inproceedings", "incollection"):
            rec["pages"] = pages.group(1).replace("-", "--")
        vol = re.search(r"vol\.? ?(\d+)", tail)
        num = re.search(r"(?:no\.|iss\.|št\.) ?([\d/]+)", tail)
        if rec["type"] == "article":
            rec["journal"] = short_venue(venue)
            if vol: rec["volume"] = vol.group(1)
            if num: rec["number"] = num.group(1)
        elif rec["type"] in ("inproceedings", "incollection"):
            rec["booktitle"] = short_venue(venue)
        elif rec["type"] in ("thesis", "phdthesis"):
            rec["school"] = "University of Ljubljana" if typ == "2.11" else "Jožef Stefan International Postgraduate School"
        if rec["cobiss"] in VENUE_OVERRIDES:
            rec["booktitle"] = VENUE_OVERRIDES[rec["cobiss"]]
        if category == "report":
            blob = text_of(raw).lower()
            rec["project"] = (PROJECT_OVERRIDES.get(rec["cobiss"])
                              or next((p for k, p in PROJECTS if k.lower() in blob), None))
        if doi: rec["doi"] = html.unescape(doi.group(1)).replace("%2F", "/")
        if links: rec["url"] = html.unescape(links[0])
        if typ in NOTES: rec["note"] = NOTES[typ]
        records.append(rec)
    cosup = []
    if "Somentor" in secondary:
        block = secondary.split("Somentor")[1]
        block = re.split(r"<h4|Pripovedovalec|NERAZPOREJENO", block.split("</h4>", 1)[1])[0]
        for m in re.finditer(r'<div class="rec"[^>]*>(.*?)</div>', block, re.S):
            raw = m.group(1)
            student = text_of(re.sub(r"<a name=[^>]*>.*?</a>", "", raw)).split(". ")[0]
            title = text_of(re.search(r"<i>(.*?)</i>", raw, re.S).group(1))
            year = re.search(r"\b(20\d\d)\b", text_of(raw[raw.find("</i>"):]))
            cob = re.search(r'href="([^"]+bib/(\d+))"', raw)
            cosup.append({"student": person(student), "title": title, "year": int(year.group(1)),
                          "cobiss": cob.group(2), "cobiss_url": cob.group(1)})
    return records, cosup


def make_id(rec, taken):
    first = rec["authors"][0].split()[-1] if rec["authors"] else "Anon"
    first = unicodedata.normalize("NFKD", first).encode("ascii", "ignore").decode()
    words = [w for w in re.findall(r"[A-Za-z]+", unicodedata.normalize("NFKD", rec["title"]))
             if len(w) > 3 and w.lower() not in {"with", "from", "using", "based", "deliverable", "towards"}]
    base = f"{first}{rec['year'] or ''}{(words[0].capitalize() if words else 'Work')}"
    out, i = base, 2
    while out in taken:
        out, i = f"{base}{(words[i - 1].capitalize() if len(words) >= i else i)}", i + 1
    taken.add(out)
    return out


def main():
    export, dry = sys.argv[1], "--dry-run" in sys.argv
    records, cosup = parse(export)
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    works = data["publications"]
    by_cobiss = {w.get("cobiss"): w for w in works if w.get("cobiss")}
    by_doi = {w["doi"].lower(): w for w in works if w.get("doi")}
    by_title = {norm_title(w["title"]): w for w in works}
    taken = {w["id"] for w in works}
    today = date.today().isoformat()
    added, tagged, skipped = [], 0, []
    for r in records:
        if r["typology"] in SKIP_TYPOLOGY or not r["type"]:
            skipped.append(r); continue
        existing = (by_cobiss.get(r["cobiss"]) or (r.get("doi") and by_doi.get(r["doi"].lower()))
                    or by_title.get(norm_title(r["title"])))
        if existing:
            if r["cobiss"] and not existing.get("cobiss"):
                existing["cobiss"] = r["cobiss"]; tagged += 1
            existing.setdefault("category", r["category"])
            if r.get("project") and existing.get("project") != r["project"]:
                existing["project"] = r["project"]; tagged += 1
            continue
        w = {"id": make_id(r, taken), "type": r["type"], "category": r["category"],
             "authors": r["authors"], "title": r["title"], "year": r["year"]}
        for k in ("journal", "booktitle", "school", "howpublished", "project", "volume", "number",
                  "pages", "doi", "url", "note"):
            if r.get(k): w[k] = r[k]
        w["cobiss"] = r["cobiss"]
        w["verified_on"] = today
        w["sources"] = [r["cobiss_url"]]
        works.append(w); added.append(w)
        by_cobiss[r["cobiss"]] = w
    works.sort(key=lambda w: (-(w["year"] or 0), w["title"].lower()))
    data["cosupervised_theses"] = sorted(cosup, key=lambda t: -t["year"])
    data["scope"] = ("COBISS personal bibliography (primary authorship) plus source-checked "
                     "additions; citation metrics deliberately omitted")
    data["cobiss_export"] = {"file": Path(export).name, "imported_on": today, "records": len(records)}
    print(f"{len(records)} primary records: {len(added)} added, {tagged} existing tagged, {len(skipped)} skipped; "
          f"{len(cosup)} co-supervised theses")
    for w in added:
        print(f"  + [{w['category']}] {w['year']} {w['id']}: {w['title'][:70]} | {', '.join(w['authors'][:3])}"
              f" | {w.get('journal') or w.get('booktitle') or w.get('howpublished') or w.get('note', '')} | {w.get('project','')}")
    for r in skipped:
        print(f"  - skipped {r['typology']} {r['year']}: {r['title'][:70]}")
    if not dry:
        JSON_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
