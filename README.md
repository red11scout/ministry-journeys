# The Ministry Journeys of Jesus

An interactive map of where Jesus went, in order, across Matthew, Mark, Luke and John. It runs from one HTML file. Pandas computes every mile and hour on the page, HyperFormula computes them again, and the build stops unless the two agree exactly.

Live: https://ministry-journeys.vercel.app

## What is here

| File | What it is |
|---|---|
| `index.html` | The app. The data, the fonts and the formula engine travel inside it, so it works offline. |
| `ministry_data.json` | The verified dataset: 65 stops, 59 legs, 40 places, 6 feasts, 17 Gospel differences, 79 cited works. |
| `verification_report.json` | The build's own audit: 19 assertions, the parity counts and the engine versions. |
| `schema.py` | Strict Pydantic v2 models. A verse that does not exist cannot enter the dataset. |
| `build_data.py` | The pipeline. Pandas computes, HyperFormula recomputes, the build compares. |
| `source/` | The journey as written: places, stops, notes and citations. Edit the content here. |
| `src/` | The page's HTML, CSS and JavaScript before they are joined. |
| `build_html.py` | Joins `src/`, the data, the fonts, the engine and the third-party notices into `index.html`. |
| `verify_hf.mjs` | Runs the workbook in HyperFormula under Node during the build. |
| `voice.py` | The copy rules as a lint. The build and the QA gate both run it. |
| `qa_check.py` | The headless QA gate: 328 checks in Chrome at 390x844 and 1440x900, light and dark. |
| `publish_db.py` | Loads the dataset into Neon Postgres and adds the totals up again in SQL. |
| `audit_ai.py` | An optional review of the dataset by Claude through the API. It advises and changes nothing. |
| `REPORT.md` | The sign-off on the review of the first build (Phase 2), the second read and the publication of the source: what was caught and fixed, what stays open or unverified, and the gate numbers. |
| `qa/second_read.json` | The record of the second read of 26 November 2026: every finding, every source check and what was done with each. |
| `DESIGN.md` | The design tokens and rules the page follows. |
| `LICENSE.txt` | The GNU General Public License, version 3. The site serves it beside the page. |
| `THIRD-PARTY-NOTICES.txt` | The copyright lines and license texts of the engine, the libraries inside it and the typeface. The page carries a copy in a comment, and the site serves the file too. |

## Run it

You need uv, pnpm, Node 22 and Google Chrome.

```bash
pnpm install
```

```bash
uv sync
```

```bash
pnpm all
```

`pnpm all` builds the data, builds the page and runs the gate. Each step also runs alone:

| Command | What it does |
|---|---|
| `pnpm data` | Validates `source/`, computes the figures, checks parity, writes the two JSON files. |
| `pnpm html` | Writes `index.html`. |
| `pnpm qa` | Runs the gate and writes `qa/qa_report.json`. |
| `pnpm db` | Publishes the dataset to Neon. |
| `pnpm review` | Runs the Claude review. |

`pnpm all` needs no keys. `pnpm db` and `pnpm review` read `.env`. Copy `.env.example` to `.env` and fill in the keys you use.

## The figures

| Figure | Value |
|---|---|
| Miles walked | 1,334.5 |
| Miles sailed | 42.3 |
| Hours in motion | 519.16 |
| Feet climbed | 45,220 |
| Festival trips to Jerusalem | 5 |
| Stops | 65 |

These totals are a floor. They count the moves the Gospels narrate or imply between places, and each leg says which. Three preaching tours of Galilee and the months in Perea have no itinerary, so he walked more than this.

## How a figure is made

1. Each leg is a chain of waypoints along a known road. The Haversine formula gives the straight-line miles of each link, rounded to a hundredth of a mile.
2. A winding factor for the kind of road turns straight miles into route miles: 1.10 on the lake, 1.15 in a valley, 1.25 in hill country and 1.30 on a steep road.
3. Walking hours are route miles divided by 2.75 mph, plus one hour for each 2,000 feet of climb. Descents add nothing. Boat hours are route miles divided by 3.75 mph.
4. Pandas computes every cell. The build lays the same figures out as a spreadsheet workbook and runs it in HyperFormula. The two must match as IEEE-754 doubles, with no tolerance, across 2,785 cells and 3,906 slider points.
5. The same workbook ships inside the page. Your browser runs it on load and again each time you move a slider.

Each assumption sits in `source/notes.py` beside its source. The walking pace slider runs from 2.0 to 3.5 mph.

## Checks

The build stops on any of these:

- a Pydantic error or a broken reference between records
- a Scripture reference outside the chapter and verse counts of its book (1,079 are checked)
- a cell where Pandas and HyperFormula differ
- an ancient distance that the model misses by more than its tolerance
- a total that does not add up
- a line of prose that breaks the voice rules

The QA gate drives the built page in headless Chrome. It looks for console errors, page errors, broken SVG, horizontal overflow, touch targets under 44 px and text contrast under WCAG AA. It walks the tour, the Gospel filters and the sliders, and it recomputes every expected value from `ministry_data.json`.

The same gate runs against the live site:

```bash
QA_URL=https://ministry-journeys.vercel.app/ uv run qa_check.py
```

## Scripture and sources

Quotations follow the Berean Standard Bible, which is in the public domain. The rest is retold in plain words with chapter and verse. The order of events follows Robertson's harmony in the main. Where the Gospels differ, the page says so and names the scholars who explain the difference.

## Database

```bash
pnpm db
```

This step is optional, and the page never reads the database. It loads the dataset into the `ministry` schema of a Neon Postgres database. Then it adds up the legs in SQL and compares the sums with the build. It reads `DATABASE_URL` from `.env`, so point that at a database of your own. Each run drops the `ministry` schema and loads it again in one transaction. A run stops if it finds a `ministry` schema it did not make. The loader uses psycopg and plain SQL because the pipeline is Python.

## The Claude review

```bash
pnpm review
```

Claude Opus 5.5 reads the dataset in batches and lists what looks wrong. It writes `qa/ai_audit.json` and changes nothing, and no number comes from it. It reads `ANTHROPIC_API_KEY` from `.env`. To list the batches without calling the API, run `uv run audit_ai.py --dry-run`.

This script has not yet run against the API, because the project has no key. The second read of 26 November 2026 ran as subagent workflows in Claude Code instead. `REPORT.md` has the summary, and `qa/second_read.json` has every finding, every source check and what was done with each.

## Deploy

Since 3 December 2026 the Vercel project is linked to this repository. A pull request gets a preview deploy, behind Vercel's login. A merge to `main` deploys production. To deploy by hand instead, run:

```bash
vercel deploy --prod
```

`.vercelignore` lets six files through: `index.html`, `ministry_data.json`, `verification_report.json`, `LICENSE.txt`, `THIRD-PARTY-NOTICES.txt` and `vercel.json`. `vercel.json` sets a Content Security Policy under which the page can load nothing from the network.

The page links to this repository as its source, and its footer says that the source of the build is the newest tag whose name starts with `live-`. For a deploy by hand in a fresh clone, link the folder to the Vercel project first with `vercel link`, and deploy from a clean checkout of a commit on `main`. After every deploy, tag that commit with the date in US Eastern time, as in `live-2026-11-29`, and push the tag. For a second deploy on one day, add a letter, as in `live-2026-11-29b`. Tag every deploy, and keep every `live` tag. A rollback gets a new tag on the commit it restores. The first tag is `live-2026-11-29`, and earlier deploys carry none. `main` can sit ahead of the newest `live-` tag when a commit changes no file the site serves. The tag still names the commit the page was built from.

## Corrections

If you find a mistake, open an issue on GitHub. Name the stop, the leg between two stops or the note, and give the source you read.

Where the page says what a modern scholar holds, it rests on the cited work or on a named report of that work. `REPORT.md` lists the works no reader could open.

## Secrets

Keys live in `.env`, which git ignores. `.env.example` lists the names.

## License

Copyright 2026 red11scout.

This project is free software under the GNU General Public License, version 3 (GPL-3.0-only). You may use it, change it and share it under that license. It comes with no warranty. The text is in `LICENSE.txt`.

The license covers the code, the dataset and the prose written for this project. Scripture quotations follow the Berean Standard Bible, which is in the public domain. Short quotations from other writers remain theirs.

The page carries work by other people:

- HyperFormula 3.5.0 by Handsoncode is GPL-3.0-only and runs here under its `gpl-v3` key. The engine ships inside `index.html`, and this project offers the page as a whole under the same license. The engine's source is at https://github.com/handsontable/hyperformula/tree/3.5.0.
- Libre Franklin is under the SIL Open Font License 1.1.
- `THIRD-PARTY-NOTICES.txt` gives the copyright line and the license text of each part, with the libraries inside HyperFormula's file. Update it when you change the engine or the font.

The footer of the live page links to the license, to the notices, to the engine's source and to this repository. The newest tag whose name starts with `live-` is the source of the page on the site. Keep this repository public for as long as the site serves the page, because the page points here for its source.

If you pass on a saved copy of the page, send `LICENSE.txt` with it. The page carries the notices inside.
