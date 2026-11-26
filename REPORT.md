# Phase 2 sign-off

The Ministry Journeys of Jesus, version 1.0.0, 25 November 2026.

Phase 2 reviewed the rendered app three ways: as a design lead, as a Reformed biblical scholar and as a QA engineer. Nothing was rewritten from scratch. Every defect listed here is fixed. After the last fix the data was rebuilt, and the gate ran again on the local file and on the live site.

Live: https://ministry-journeys.vercel.app

## Final gate

| Check | Result |
|---|---|
| Schema | 0 Pydantic errors across 10 collections |
| References between records | 0 broken of 1,249 |
| Scripture references | 939 checked against the chapter and verse counts of their books, 0 out of range |
| Build assertions | 19 of 19 pass |
| Pandas against HyperFormula | 2,785 cells and 3,906 slider points compared as exact doubles, 0 mismatches |
| QA gate on `index.html` | 311 of 311 checks pass |
| QA gate on the live site | 311 of 311 checks pass |
| Console errors, warnings and page errors | 0 in every browser run |
| Horizontal overflow at 390 px | 0 on the page, in the stop drawer and in the formula inspector, light and dark |
| Broken SVG | 0 |
| Neon Postgres | The SQL sums of the legs equal the build's totals |

The gate runs in Chrome 158 at 390x844 and 1440x900, each in light and dark. On the live site the journey is drawn 3.2 seconds after the page opens, and the formula engine starts in under a tenth of a second.

## Visual

Found in the screenshots at mobile light, mobile dark and desktop light:

1. The drawer title sat 40 px to the right of the body when the back button was hidden. It lines up with the body now.
2. The formula in the inspector broke in the middle of a word. It breaks after commas and operators now.
3. The matrix intro spoke of "the dark squares", which was wrong in the dark theme. The sentence reads true in both themes now.
4. The feasts intro said he "kept" one feast in Galilee. It now says he went up to Jerusalem for five and stayed in Galilee for one.
5. On a desktop the phase chips under the map were cut off in a scroll row. They wrap now.
6. The whole-journey view ended as a heavy web of lines. Routes draw finer until you zoom in.
7. The bar chart changed width in a way that could make the page lay itself out again on each frame. Each bar keeps the change inside its own rail now.
8. The coverage table used bare abbreviations for its rows. They are `abbr` headers with the full Gospel name. The two "All" filter chips have labels a screen reader can tell apart.
9. A Gospel filter changed the map and the map did not say so. The map names the Gospel it is showing, and one touch on the name clears the filter.
10. The desktop header had no links to the sections, and the footer showed no version. Both are there now.

The gate had already caught six real defects before the review began, and they are fixed too:

- Touch targets under 44 px in five places: figures in running text, the chip row, the pace slider, stacked result figures and one table figure.
- The Samaritan green stood at 2.82:1 against the land in the light theme. It is `#199e70` now, at 3.41:1.
- Map names ran under the scale bar.
- The current stop lost its name at the edge of the frame.
- One road crossed 3.8 miles of Lake Huleh. A sourced waypoint west of the lake carries it now. Walked miles moved from 1,333.7 to 1,334.5 and hours from 518.86 to 519.16.
- A map laid out a few pixels wide froze the page. The scale went negative and a loop never ended. The fit has a floor now, and the gate squeezes the map to 2 px on every run to prove it.

## Mathematical

Pandas and HyperFormula never drifted apart. The stress test found two defects in what feeds the math and how the page shows it:

1. Four boat legs showed 30 ft of climb or descent because two shore pins sat at -650 ft. Both sit at lake level now, -680 ft. The totals were recomputed: 45,220 ft climbed and 44,340 ft descended.
2. The inspector listed an input cell twice when a formula read it twice. It lists each input once now.

The gate proves these on every run:

- Each of the 9 totals opens its exact HyperFormula expression, its inputs, its assumptions and its sources. The 412 input cells on screen equal the build's values.
- The walking pace slider recalculates walking hours, trip hours and all 59 legs at each of its 31 settings from 2.0 to 3.5 mph. Each result equals the build and a second calculation inside the test. The match is exact, which is stricter than one decimal.
- All 3,906 slider points replay in the page and equal the build.
- All 59 legs name their mode: 53 on foot and 6 by boat. Each rests on its own speed and road class.
- 33 uphill legs take longer than the same miles on the flat. The road from Jericho up to Bethany, at the edge of Jerusalem, is 16.3 miles with 3,020 ft of climb. It takes 7.44 hours against 5.93 on the flat. The steep-road factor is 1.30, and each 2,000 ft of climb adds an hour.

## Theological and source

A script checked every reference for bounds, overlaps and verses left unmapped. Then I read every stop, all 40 places, 17 differences, 6 feasts, 7 method notes, 10 assumptions, 5 ancient distances and 71 citations. Three attributions to A. T. Robertson were checked against the public-domain text of his harmony.

1. Stop 1 cited Luke 2:51, Luke 3:23, John 1:45-46 and Matthew 2:23 as if they narrate the departure from Nazareth. The stop now has two events: "Nazareth is his home town" and "He leaves Nazareth for the Jordan" (Matthew 3:13; Mark 1:9).
2. Stop 24 put Matthew 14:12-13 under the report of the Twelve. Matthew tells of John's disciples bringing the news, so it is its own event now.
3. Matthew 8:19-22, the two would-be followers, was unmapped. It is at stop 21 with cross notes.
4. Matthew 26:31-35 and Mark 14:27-31, the warning that all will fall away, were unmapped. They are at stop 55, with a note that Luke and John set the warning at the table.
5. Notes now cover the other unmapped passages: Matthew 27:3-10, Matthew 27:62-66, Matthew 28:11-15 and Mark 16:9-20. Matthew 8:1 joins the centurion reference.
6. The page credited Robertson with placing the Bethany supper on the Saturday before the entry. His harmony sets it on Tuesday evening. The Saturday view is credited to Carson now, and Robertson's is given as the other view.
7. The page said Robertson reads the feast of John 5:1 as a Passover. His heading says "possibly the Passover". Both sentences are corrected.
8. Stop 38 said only Luke records its material. Much of Luke 11 to 13 has parallels in Matthew. The sentence is rewritten.
9. Three phase summaries overstated: all the boat crossings in one phase, four departures from Galilee, and the phase span. Each is corrected.
10. About twenty sentences said more than the text says. Examples: "lame" for the man at Bethesda is "an invalid" now, "the house of Lazarus" is "the village of Lazarus", and "sent for him" is "sent word to him".
11. Differences in order are stated where they were silent: Matthew's arrangement at stops 16 and 23, Luke's order at stop 20, John's undated Greeks at stop 51, and the headings of Mark and John on leg 25.
12. Six place notes were corrected: Bethany beyond the Jordan, the wilderness, Sidon, the Decapolis shore, Gischala and Emmaus. The Emmaus note says plainly that the model's walk falls short of Luke's sixty stadia.
13. The method notes now separate stand-in places from the appearances after the resurrection, and they name Köstenberger and Taylor for the days of the last week.

Reviewed and found sound:

- All 71 citations name real works, and their authors, years and locators match what I know of them.
- The coordinates, elevations and culture tags of all 40 places hold, and each tag has a concrete historical sentence.
- Five feast trips to Jerusalem are flagged on the timeline and the map: Passover (John 2:13), the unnamed feast (John 5:1), Tabernacles (John 7:2), Dedication (John 10:22) and the last Passover (John 11:55). The Passover of John 6:4 is marked as kept in Galilee. The gate checks the markers.
- With the corrections above, each of the 17 differences states what each Gospel says and names the scholars who explain it.

## Editorial

The lint ran first and found nothing. Then a script flagged candidates, and I read all 1,185 strings a reader can see, about 17,000 words, from the dataset and the interface. That read led to 100 edits in the dataset and 7 in the interface.

1. Dramatic one-line closers and tee-ups came out at ten stops and in one feast note. "He escaped." and "The time had come." are two of them.
2. Back-to-back sentences built on three items were broken up in the Early Judean summary and at stops 26 and 51.
3. Twelve figurative phrases became plain statements. "Everything faces the cross" and "the Jewish heart of the lake" are two of them.
4. Choppy runs of short sentences were joined at four stops, and two long sentences were split.
5. Two section intros described the interface. They give a plain instruction now. "Why it matters" became "What the feast meant".
6. The read caught errors of fact. Stop 60 called the Emmaus road the longest walk after the resurrection, and Matthew 28:16 records the trip to Galilee. Leg 27 said "Tyre and Sidon" where the text supports "the region of Tyre".
7. The page quoted Scripture and named no translation, and 32 quotations followed the English Standard Version. Crossway's permissions page bars AI systems from using the ESV text and leaves reference works outside its free allowance. All 32 quotations now follow the Berean Standard Bible, which is in the public domain, and each was checked against the BSB text. The travel notes are retold in plain words. I had looked up a few ESV verses before I read that clause. None of that text remains in the project.
8. Stop titles use one capitalization: "The transfiguration" and "The ascension" match "The crucifixion".
9. The lint gained two rules, for stock phrases and for curly quotes, so these cannot come back unseen.

## Design checklist audit

Checked against five Checklist Design checklists, from the rendered screenshots and the source.

| Checklist | Present | Partly, or by choice | Not applicable |
|---|---|---|---|
| Map view | Pins, stacked pins, re-centre, bottom sheet, filter shown on the map (fixed in this pass) | | Native map, location permission |
| Drawer | Placement, size, content, triggers, header (fixed in this pass), overlay on a phone | No overlay on a desktop, so the map stays in use | Footer |
| Report view | Summary, charts, click-through to the formula, export as two JSON files | Version and source hash but no date, so a rebuild is byte for byte the same. Section links on a desktop only | |
| Filtering | Every item, with an empty state for the differences. The stop list dims and never empties | | |
| Slider | Style, steps of 0.05, handle, labels | The pressed state does not show in still screenshots | |

## Not verified, and the calls that are yours

- Citations and scholar attributions other than Robertson were checked from memory and not against the books.
- `audit_ai.py`, the second read by Claude, has not run. This project has no `ANTHROPIC_API_KEY` yet. Add one to `.env` and run `pnpm review`.
- HyperFormula is GPL-3.0-only, and the page ships it. Before you share the page widely, either publish this source under the GPL or buy a commercial HyperFormula license.
- The map outlines are drawn by hand and are approximate. The page says so.
- The model's road to Emmaus is 21.2 percent short of Luke's sixty stadia. That row is shown and is not enforced, because the site is only probable.
