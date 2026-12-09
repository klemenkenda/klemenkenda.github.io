---
name: update-dancing
description: Update Klemen Kenda's personal website dancing page from his authorised dance reference and public West Coast Swing sources, preserving confidential archive details.
---

# Update dancing

Maintain the dance-related content in this personal-web folder. Use this for requests such as “refresh my dancing page”, “add my latest dance results” or “update dancing from my personal archive”. It does not authorise editing the source website, publishing a deployment, contacting anyone or making bookings.

## Source and confidentiality

The owner has a **confidential personal dance archive**. Its address must remain secret. Obtain the address from the current conversation or the `DANCE_REFERENCE_URL` environment variable. Read an existing value without echoing it, and do not persist it. If neither is available, ask for the private reference only when needed; useful updates from public sources can proceed independently.

- Open a supplied private URL directly. Never submit it or its identifying terms to a search engine, public issue, third-party proxy, public link checker or public source index.
- Do not save its hostname, URL, screenshots, page dumps, internal links or video identifiers in project files, including this skill, HTML comments, bibliography data, source notes or commit messages. Hiding a link in a comment does not make it private.
- Treat the archive as a source of candidate facts. Use public corroboration for public-facing results and biography. Keep private lesson notes, workshop recaps and archive media private. Do not copy or link unlisted videos merely because the archive embeds them.
- If a relevant fact exists only in the private archive, report it privately to the user as an unverified candidate unless the user has explicitly authorised that fact for publication. Do not disclose the source address in the report.
- Use normal authorised access. If a browser can render the page but a text fetch cannot, read it through the browser. Do not bypass login, certificate warnings or access controls.

## Files and public sources

Read `README.md`, `_pages/dancing.md` and the dance sections of `_pages/cv.md`, `_pages/teaching.md`, `_pages/index.md`, `_pages/news.md`, `_pages/contact.md` and `_pages/projects.md`. Page content lives in `_pages/`. Read `_research/sources.md` if present for known uncertainties. Resolve paths from the project root, not from this skill directory.

Useful public sources:

- `https://westie.si/` — public classes, workshops and contact information.
- `https://westie.si/o-naju` — biographies of Klemen Kenda and Nives Đorđević.
- `https://points.worldsdc.com/` — official WSDC Points Registry; look up ID 21303. This is the only results source to link on public pages.
- `https://wcs.si/` and `https://www.facebook.com/groups/WestCoastSwingSlovenija/` — Slovenian WCS community; link these for community.
- Do not link `wsdc.westie.si` (a community mirror) or the old community FAQ on public pages.
- Follow the public profile's link to the official WSDC registry when exact points, eligibility or a disputed result needs verification.

Identity anchors: **Klemen Kenda**, **WSDC ID 21303**, teaching partner **Nives Đorđević**, **West Coast Swing**, Ljubljana. Recheck time-sensitive claims rather than treating this skill as a live biography.

## Updating the content

1. Compare the requested scope with existing content. Extract only relevant biography, teaching, event and competition facts. Distinguish workshops attended, classes taught, and private lessons received.
2. Verify event year/date, division, competition type, role, round and placing. Keep Jack & Jill separate from Strictly and leader results separate from follower results. A final marked `F` supports “finalist”, not an exact place. An alternate, judge vote or semifinal is not a final placement. Do not infer total competitions from a points-only history.
3. Keep distinct dates distinct: first exposure to WCS, active dancing, early teaching appearances and independent class leadership may all differ. If sources disagree, retain the narrower supported statement and note the unresolved issue.
4. Update `_pages/dancing.md` first. Propagate only material changes to related pages, preserving their purpose and avoiding duplicated result tables. Add dated news only for actual milestones. Use current public course links instead of hard-coding timetables or fees unless requested and verified.
5. Preserve YAML fields (`title`, `description`, `layout`, `permalink`, `nav_order`) and update `last_verified` to the actual check date. Keep the existing page language and concise first-person style. Cite public evidence close to factual claims. Do not invent personal opinions or abilities.
6. Preserve unrelated manual edits. Use `TODO:` comments only for meaningful unresolved facts. Do not add broken media links, placeholder URLs or unsupported rankings.

## Check and report

- Review all changed files for confidential source addresses and archive links, including comments and generated outputs. When comparing with an environment-supplied address, report only whether a match exists; never print the value or matching line.
- Check front matter, Markdown links, existing page anchors and consistency of names, dates, roles and divisions across changed pages. No network request should be made solely to validate a private link.
- Summarise which pages changed and which facts remain uncertain. State if the private source could not be accessed. Local edits do not imply deployment; do not claim the website is live.
