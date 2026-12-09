# Personal website content

Source-checked Markdown content for **Klemen Kenda**, covering research, professional experience, publications, teaching, orienteering and West Coast Swing. Last research pass: **9 December 2026**.

## Content

All page content lives in **`_pages/`** (one Markdown file per page; the URL comes from each file's `permalink`).

| File | Purpose |
|---|---|
| `_pages/index.md` | Introduction and recent highlights |
| `_pages/cv.md` | Education, professional affiliations, research and service |
| `_pages/research.md` | Research areas and representative work |
| `_pages/publications.md` | Generated selected bibliography and full-record links |
| `_pages/projects.md` | Qlector, Senira.ai and Seensy involvement; 13 research-project entries; software and community work |
| `_pages/teaching.md` | Courses (Sensor Data Analysis, with slide PDF in `assets/teaching/`), supervision and talks |
| `_pages/orienteering.md` | Competition, federation service and event organisation |
| `_pages/dancing.md` | Public WCS biography, teaching and selected results |
| `_pages/guitar.md` | Classical guitar programme, performances and *Tabor* column |
| `_pages/scouting.md` | Scout (ZTS) roles, training and writing |
| `_pages/web-development.md` | Web-development timeline and selected projects |
| `_pages/news.md` | Dated, evidenced milestones |
| `_pages/contact.md` | Professional address and confirmed public profiles |

The site is built with **Jekyll** (see *Site theme* below) and is meant to be served by GitHub Pages at <https://klemenkenda.github.io>. No finished CV PDF is present.

## Bibliography

- `assets/publications.json`: canonical metadata for **125 works** (hand-checked records plus the COBISS personal-bibliography import), with full authors, sources, COBISS IDs and verification dates.
- `_research/cobiss/`: the raw COBISS HTML export (not published).
- `assets/bibliography.bib`: generated UTF-8 BibTeX.
- `_pages/publications.md`: generated public bibliography.
- `_research/sources.md`: evidence, source conflicts and remaining questions.

To refresh from a new COBISS export, save it under `_research/cobiss/` and run from the project root (the import is safe to repeat; it never overwrites hand-checked records):

```powershell
python scripts/import_cobiss.py _research/cobiss/<export>.html --dry-run   # review first
python scripts/import_cobiss.py _research/cobiss/<export>.html
python scripts/build_bibliography.py
```

After editing the publication metadata by hand, run only `build_bibliography.py`. Secondary authorship, school work and citation metrics from COBISS are intentionally left out. Links to the national bibliography, SICRIS, ORCID and DBLP are on the publications page. Prefer journal versions over duplicate preprints; distinguish online dates from issue years and corrections.

## Updating dancing with Claude

The project skill is [.claude/skills/update-dancing/SKILL.md](.claude/skills/update-dancing/SKILL.md). In Claude Code, request `/update-dancing`, optionally specifying the milestone or pages to refresh.

The skill uses public Westie information and public results. For an authorised private reference, supply its address in the conversation or through an externally configured `DANCE_REFERENCE_URL` environment variable. **Do not put the private address in this repository**, including a checked-in environment file, comments, source notes or skill instructions.

The private archive remains private: no internal media links, lesson notes or recaps are copied into public content. “Finalist” does not imply an exact place, and Jack & Jill, Strictly, leader and follower results stay distinct.

## Editing conventions

- Preserve page YAML fields: `title`, `description`, `layout`, `permalink`, `nav_order`; update `last_verified` when rechecking the content.
- Claims link to public evidence where available. Owner-supplied LinkedIn role details are identified in the source notes. Treat project dates separately from personal participation dates.
- Meaningful unresolved facts are marked with `TODO:` in HTML comments. The site layouts strip HTML comments from the published pages, but the Markdown source is public in the GitHub repository, so never put private information in them.
- No missing portrait, research figure or CV PDF is linked. Add approved assets before introducing their links.
- Check that summaries on the home, CV, teaching and news pages remain consistent with the detailed pages.
- `_research/` and `Klemen_Kenda_avtobiografija.pdf` are private working material: they are listed in `.gitignore` and exist only locally, never in the public repository.
- `.claude/`, `_research/`, `scripts/`, `README.md`, local configuration and editor files are excluded in `_config.yml`. Keep that list current when adding internal files. Publish only intended pages and public assets.

Find the remaining editorial questions with:

```powershell
rg -n "TODO:" _pages
```

The main gaps are Seensy title/dates/contributions, detailed Senira responsibilities, diploma details, specific academic courses and supervision, additional service, language/proficiency levels and owner-approved images. Qlector employment ended in November 2026; its role dates, current Senira role, teaching assistantship and JSI start date were supplied by the owner from LinkedIn.

## Site theme (Jekyll)

GitHub Pages builds plain Jekyll natively, so no Actions workflow is needed. The site puts research first; orienteering and dancing are linked from the footer only.

| Path | What it does |
|---|---|
| `_config.yml` | Site title, author, footer affiliation, plugins, excluded paths, per-page `list_style` |
| `_data/navigation.yml` | Main menu |
| `_data/themes.yml` | The four research themes on the home page (link to anchors on `/research/`); `topics` feed the field map on `/research/` |
| `_data/projects.yml` | Projects (current, past, industry) with optional `logo`; feeds the home logo wall and `/projects/` |
| `_data/featured.yml` | Publication ids shown under "Selected publications" on the home page |
| `_data/news.yml` | Three or four short news items on the home page |
| `_data/publications.json` | Copy of `assets/publications.json` written by `scripts/build_bibliography.py` |
| `_layouts/home.html` | Intro with portrait (`hero_image`), research themes, logo wall, publications and news. The text of `_pages/index.md` is the intro. |
| `_layouts/projects.html` | Projects page built from `_data/projects.yml`; the Markdown body follows (software) |
| `_layouts/page.html` | Other pages: title, `lead` (or `description`), body. HTML comments are stripped. `page_class` (set in `_config.yml`) adds a `page--<name>` class. |
| `_includes/research-map.html` | Field-of-interest figure at the top of `/research/`, built from `_data/themes.yml` |
| `assets/css/main.css` | All styling; tokens at the top (Fraunces headings, Inter text, plain white with a grey accent `#8a919c`) |
| `assets/img/logos/` | Project and organisation logos (official marks) |

The detailed pages from before the December 2026 simplification, with all source notes and TODOs, are kept in `_research/archive/pages-2026-12-09/`.

### Publishing

1. Create the GitHub repository **`klemenkenda.github.io`** and push this folder to `main`.
2. Settings → Pages → *Deploy from a branch* → `main` / root.

Local preview (needs Ruby): `bundle install`, then `bundle exec jekyll serve` → <http://localhost:4000>.

