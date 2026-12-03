# Phase 2 sign-off

The Ministry Journeys of Jesus, version 1.0.0, 25 November 2026.

In this report "I" is Claude, the AI model from Anthropic that built and edited the project in Claude Code. "You" is the owner of the project. Dates are in US Eastern time.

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

This table is the build of 25 November. The gate now runs 328 checks. The section on the publication of the source records runs of 315 checks, and the section on the map of 3 December records the later runs.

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
## Second read, 26 November 2026

`audit_ai.py` did not run. The project still has no `ANTHROPIC_API_KEY`, in `.env` or in the shell, so the script is untested against the API. I ran the second read as subagent workflows in Claude Code: 602 agents in eighteen passes. Fifteen passes ran on 26 November. The last three ran on 29 November: a second audit of this write-up, a check of the fixes it led to, and a sweep for statements the corrections had left stale. The count leaves out one fetch agent that I ran myself to open Luca's study. I wrote the record on 27 November and this section on 29 November. I wrote the record out again on 29 November to add the second audit, the fix check and the sweep, and its `record_written` field reads 29 November. I wrote it out three more times that day: for the deploy of the second-read build, for the publication of the source and for the release. Its last limit says what the last two of these changed. `qa/second_read.json` records every finding, every source check and what was done with each. No figure on the page comes from it.

I committed the fixes to the branch `review/second-read-fixes` on 29 November and merged them into `main` the same day, as pull request 1. That day I also deployed the build to the live site and loaded it into the Neon database. The section on the gate gives the checks I ran on both.

### What ran

| Passes | Agents | What it did |
|---|---|---|
| Second read | 138 | Read the dataset in 49 units against the Bible text. One checker tested every finding, and a second checker tested the 109 that the first one confirmed. |
| Source checks, four rounds | 150 | Sent two readers to the source for each of 75 checks of claims about scholars, ancient writers and cited works. Round 3 batched several citations into each check, and one claim, on Lane, was checked twice. Round 4 took 18 of the checks and graded 74 statements in them one by one. |
| Leg audit | 30 | Had two readers classify all 59 leg labels. A third reader read 33 of them, including the one leg where the first two disagreed. |
| Edit checks, eight rounds | 253 | Had two auditors read each field I changed, round by round. A third tested each problem they raised. Three last fixes were read by me only, and so were four that came later. Each of six sources I had read myself was re-read by two more readers: five passages of Calvin and Augustine, and one modern study. |
| Write-up audit, two rounds and a fix check | 15 | Round 1 had three auditors read the first version of this section and the README against the record, for the numbers, the content and what was left unsaid. A fourth tested each problem they raised. Round 2 had four auditors read the rewritten section and the README for the same three things and for style. One checker for each auditor tested the problems that auditor raised. The fix check had two readers test the changes I made after round 2, and a third tested each problem they raised. |
| Stale-statement sweep | 16 | Had eleven readers look for text that the corrections had left stale. Six searched the rest of the page text and the docs for claims that the changes had dropped. Five read the page chrome, the build scripts, the two check scripts, the docs and my last edits to this write-up. Five of the eleven raised problems, and a checker for each of those five tested them. |

The second read checked the dataset against the Berean Standard Bible. A few source-check readers also opened other translations on the pages they were reading, and the MacArthur check read his notes in an online ESV edition. The record lists those pages under `limits`. I know of no wording from those pages in the dataset. No check compared the dataset with those translations.

### What the second read found

The readers raised 585 findings. A first check refuted 218 and left 258 as judgment calls, and no second checker looked at those. A second check tested the 109 that the first one confirmed and rejected 3. That left 106 confirmed. I applied 96 of those, fixed 5 another way and left 5. Two of the five findings I left said Hoehner takes the feast of John 5:1 as a Passover. The checks that confirmed them rested on memory of his book or on reports they did not name. The source check found two reports of the book, Constable's notes and Dulle's summary, that say he takes the feast as Tabernacles. No reader saw the book. The page had said he argues for the Feast of Booths. It says now that he prefers it. The other three are choices for you, each with its reason in the record.

Four findings were graded error, and both checks confirmed all four. Three of them were fixed. They cover two errors of fact, because the Sidon mistake was raised twice. The fourth is one of the two on Hoehner above, and I left it alone. The two fixes:

1. Stop 29 said only Mark names Sidon. Matthew names the district of Tyre and Sidon (Matthew 15:21). The note now says only Mark has him go through Sidon (Mark 7:31).
2. Leg 38, from Bethany to Jerusalem, was labeled as a move the text gives. No verse narrates it. It is labeled Inferred now.

Others said more than the passage says. Examples:

- Stop 35 said Peter found the coin in the fish's mouth. Matthew 17:24-27 records the instruction and the promise and stops there. The summary does the same now.
- Stop 56 joined the oath question in Matthew to the answer in Mark. It now gives Matthew's answer, 'You have said it yourself' (Matthew 26:64).
- Thirteen "why" lines gave reasons or details that the cited passages do not give. The lines of stops 1, 4, 6 and 44 gave motives or scene details that no cited passage gives. The lines of stops 10, 25 and 64 mixed a reason the text gives with detail it does not: 'openly' at stop 10, the Antipas motive at stop 25 and the move back to Jerusalem at stop 64. The other six, at stops 7, 20, 40, 42, 48 and 62, added a reason or a detail the passage lacks, such as the pilgrims at stop 7 and the council at stop 40. Each now says what the text says. Four other "why" lines, at stops 12, 28, 29 and 53, changed in later rounds.
- The Perea road note cited Josephus for the Baptist's arrest over the marriage. That reason is the Gospels' (Mark 6:17-18). Josephus says Antipas feared John's influence over the crowds. The note gives both now. Two findings raised this. Both checks confirmed the one on the citation, and I applied it. The one on the place note was a judgment call.
- The note for Bethany beyond the Jordan read as if the Madaba map backed the east bank. Readers found in a transcription of the map's labels and in secondary reports that the map marks Bethabara on the west bank, and the note says so. No reader saw the commentary of Piccirillo and Alliata on the map.
- The Chorazin note cited a volume that has no chapter on Chorazin. It cites the excavation report for the synagogue now.

The 258 judgment calls are findings a checker neither confirmed nor refuted. Of these, 67 are graded doubtful and 191 minor. I did not apply them as findings. Some of the fields changed for other reasons. The Perea road note is one, and it changed through the confirmed finding that raised the same problem. Each judgment call is in the record with the checker's reason. Four of the 258 are about single words where the retelling follows other translations and the Berean Standard Bible has a different word: 'a pound of pure nard' at stop 46, 'destroy him' at stop 49, 'the palace of Caiaphas' at stop 53 and 'the Helper' at stop 54. None is inside quotation marks. For each word the reader or the checker names the English Standard Version among the translations that use it, beside the King James Version or the NASB. Phase 2 moved all 32 quotations off the English Standard Version, because its publisher bars AI use. The summary of stop 16 also says 'destroy him' where the Berean Standard Bible has 'kill' (Mark 3:6). No finding raised that one, and I found it while checking this paragraph. These words are yours to settle.

### Sources

Phase 2 said all 71 citations matched what I knew of them, and that attributions other than Robertson's were checked from memory. The source checks replaced memory with reading wherever the readers could reach the source. For some works they confirmed only the catalog record, and for others only a report of what the author says, and the counts below include those.

The first three rounds of source checks ran 57 checks. The first reader of each found the page's wording fully supported in 21, partly supported in 31 and out of reach in 5. The other reader of each then confirmed 44 of those 57 results, overturned 4 and could not reach the source for 9.

The fourth source check ran after you told me to spend the credits. It took the works that earlier readers had not read on the point cited. Two readers graded 74 statements in 18 checks and said where they read each one: in the work itself, in a report of it, or in another source. Both readers called 42 statements right and 25 partly right. They split on 3, and one or both could not check the other 4. Both readers read 15 of the 74 statements in the work itself, and at least one of the two did for 20. For the other 54, neither read the work itself. Those stand on reports of the work or on other sources, except one that neither reader could check. That round read Blomberg's second edition, Roll's article on the Roman roads, Edersheim, Poythress's book and Moritz's paper directly, and dated the BibleProject videos to 2016 from their upload dates.

The page now credits scholars by one rule. A claim a reader found in the source itself is stated plainly. A claim confirmed only through a named secondary report keeps the scholar's name, and the record lists the report. Where no reader could confirm a claim, the name usually came out, and the sentence became the map's own statement, was credited to a source that was read, or was dropped. Wenham and the works listed under "What stayed unverified" stay named on points no reader confirmed in the work itself.

What that changed:

1. The notes named Carson 11 times and name him 4 times now, each on the strength of a report the record names. Phase 2 credited the Saturday supper at Bethany to him. No reader could confirm that, so the note gives John's own sequence and says the map sets the supper before the entry.
2. Two citations came out. No reader could open the harmony of Thomas and Gundry, and four readers in two rounds could not open Lane's commentary on Mark. No note leans on either now.
3. Ten citations went in: Josephus, Antiquities 18.252 and The Jewish War 2.301 and 3.48; Philo, On the Embassy to Gaius 299-305; Epiphanius, On Weights and Measures 14; Peter the Deacon's guide to the holy places; Yeivin's excavation report for the synagogue at Chorazin; Nun's booklet on the lake's fishermen; Wilkinson's translation of Egeria; and Luca's study of Tabgha. The dataset has 79 citations.
4. Twenty-four citations say more exactly what they are cited for, and ten have a new or corrected locator. Loffreda's guide to Capernaum is dated 1985 now. The two BibleProject videos are credited to BibleProject, because its pages name no speaker.
5. The fourth source check changed 37 fields and added 4 citations. Among them: the fig tree note said Blomberg allows the tree to have withered at once, and he says Mark allows it to have begun dying at once. Roll's article shows no milestones on the road from Jerusalem to Jericho, so his line no longer claims them. The Jericho note lost a customs house that no reader could find. The praetorium note had Philo and Josephus say the governors stayed at Herod's palace. It now gives what each text says, after I read both. The breakfast by the lake was placed at the springs of Tabgha, which belong to the feeding of the crowd. It is placed at the rock by the shore now.
6. I read six sources directly. Five are passages: Calvin's harmony on Mark 15:25, Matthew 20:29 and Matthew 8:5, and Augustine's harmony at 2.19.43-47 and 2.24.56. The sixth is M. Luca's study of Tabgha (2024), which I read in full when the seventh edit check found no listed source for the rock called the Table of Christ. Two independent readers then re-read each. Eight of the twelve readings confirmed my statement outright. Four answered 'partly'. The Calvin reader called my statement a faithful but compressed summary. The Augustine reader said it left out that Augustine is tentative and does not choose between two readings, and that the page's phrase 'to the disciples' drops a hedge. That phrase is still on the page. Both readers of Luca's study confirmed every part of my account of it and then said two sentences on the page go beyond it. The record gives their reports in my English paraphrase, because they quote the study at length in Italian. That is the next item.
7. The Tabgha note and stop 62 say tradition marks the breakfast at the rock called the Table of Christ. Luca's study calls the rock the mensa and ties it to the appearance of the risen Jesus and to the charge to Peter (John 21:15-19). It does not use the English name, and it does not mention the breakfast of John 21:1-14. The name and the tie to the breakfast rest on Wikipedia's page for the Church of the Primacy of Saint Peter, which two readers of the fourth source check read. I left the sentences as they are. The two auditors of the eighth edit check and its checker also read the study. They let the sentences stand. If you want the page to say only what the study says, the sentence becomes "Tradition marks the place at the rock by the shore where the church of the Primacy stands."
8. After the fourth source check I also read these pages myself: the Hebrew University page that prints Peter the Deacon's passage, three passages of Josephus, Philo's Embassy 299-305, a blog that quotes Nun's booklet, and Joshua 18. The later edit checks tested the fields that rest on them. No independent reader re-read those pages. The page range 196-200 for Peter the Deacon comes from Luca's study, whose bibliography dates Wilkinson's book 1973. The Hebrew University page cites p. 196, note 3, of the 1981 edition. No reader saw either edition, and the page's two citations give 1981.

### Leg labels

I reworded the three captions, because the old ones defined the labels in ways that did not match how the labels were applied. That was my choice. The other course was to keep the old captions and relabel the legs to fit them.

| Label | Caption now |
|---|---|
| Text | A Gospel narrates this move. |
| Inferred | No Gospel narrates this move. The stops on each side imply it. |
| Stand-in | A Gospel narrates this move but names no town, only a district or an unnamed village. The pin stands in for it. |

Seven legs changed label. Legs 26 and 38 went from Text to Inferred after the second read. The leg audit moved legs 3 and 19 to Text and legs 7, 29 and 37 to Stand-in. The count is 47 Text, 7 Stand-in and 5 Inferred. A method note now says the totals count the moves the Gospels narrate or imply, says that a district named by its town, such as the region of Tyre, counts as naming the town, and names the two walks after the resurrection that are counted, to Emmaus and out to the Mount of Olives.

A label changes no figure. Every leg's miles and hours, the phase tables and the totals are identical to the build of 25 November.

### Edit checks

Each round checked only the fields changed since the round before. The rounds read fields of the dataset. They did not read the changes to code: the lint rule in `voice.py`, the entry for Joshua 18 in the verse table of `schema.py` and the three captions in `src/app.js`. Only the build checks and the gate ran on those. The sweep's readers later read those files for stale statements. They did not test the lint rule or the verse count.

| Round | Problems raised | Upheld | Judgment calls | Refuted |
|---|---|---|---|---|
| 1 | 102 | 58 | 27 | 17 |
| 2 | 100 | 58 | 22 | 20 |
| 3 | 49 | 22 | 13 | 14 |
| 4 | 16 | 7 | 6 | 3 |
| 5 | 4 | 2 | 1 | 1 |
| 6 | 60 | 19 | 23 | 18 |
| 7 | 25 | 0 | 10 | 15 |
| 8 | 9 | 5 | 1 | 3 |

Rounds 6 to 8 followed the fourth source check. Round 6 read the 37 changed fields and 4 new citations and led to 22 more changed fields and 1 more citation. Round 7 upheld nothing and led to 5 changed fields and the citation for Luca's study. Round 8 upheld five wording problems, all in the line I had written for that study, and offered one verb for the praetorium note. I took the checker's own words for the study line and for the verb. The last two rounds had upheld nothing outside that one new line, so I stopped there. Only I read those two changes, and no further check of the data ran. A third change was also read by me only. After the fifth edit check I reworded one clause of the note for Bethany beyond the Jordan, and no later check read that field. A fourth came on 29 November. The check of this write-up's fixes found that the line under the walking total still said only the moves the Gospels narrate are counted, while the method note says 'narrate or imply'. I added 'or imply' to that line in `build_data.py`, rebuilt and ran the gate again. Only I read that change. The sweep led to three more, and its section below gives them.

Of the 103 judgment calls in the edit checks, I adopted or changed 32, left 34 as they were, and answered 12 by a change elsewhere, such as a new citation. Later changes to the field overtook the other 25. The grouping is mine, from what the record says was done with each.

Three of the problems were of my own making. I caught the first, and checks caught the other two. First, my brief for the second round left out three of the leg audit's six rulings, so that round asked for legs 20, 27 and 30 to become stand-ins. The labels stayed on the leg audit's fourth ruling, which counts a named district as naming the place. The method note states that ruling only for a district named by its town. Legs 20 and 30 name a district by its people or by a name otherwise unknown, so those two labels are your call. The third round was given the six rulings word for word. Second, I added a sentence to Robertson's citation line saying the notes name him wherever they report one of his placements. The third round showed that false for stops 15 and 43, and the sentence came out.

The third came later. After reading two passages of Josephus I wrote that the road north ran 'on the Galilee side' of Lake Semechonitis. The sixth round showed that neither passage draws that line, and the phrase came out of both notes.

In all, 228 fields changed in 155 records. That counts the line under the walking total and the line for stop 16 that the sweep changed. The sweep's other two fields had already changed in the second read. The count takes each Gospel's entry in a note's list of passages as a field of its own. Counted by whole field it is 227, because the note on the order of the temptations changed its passages for two Gospels. Ten citations were added and two removed.

### The audit of this write-up

Three auditors read the first version of this section and the README against the record. That version came before the fourth source check, the sixth to eighth edit checks and my reading of Luca's study. They raised 48 problems. The checker upheld 41, called 5 judgment calls and refuted 2. None was an error in the data. The upheld ones included sentences here that said more than the record: that two checkers tested every finding, that every reader used the Berean Standard Bible, that the fixes were on the branch when they were uncommitted, and that names always came out where no reader confirmed a claim. Others were counts that were wrong or that later rounds changed. I rewrote the section with the checker's wording for each and the counts of the final build.

Four auditors read the rewritten section and the README on 29 November, and a checker for each tested what that auditor raised. They raised 76 problems. The checkers upheld 51, called 21 judgment calls and refuted 4. The 76 fall on 40 lines, because several auditors raised the same sentence. Again none was an error in the data. Among the upheld: I had dated the record two days late, named two fixes that only I read where there were three, written of a third error-grade finding where there were four, said the source check found Hoehner's view when no reader saw his book, misstated which checks had web search, and left three confirmed findings off your list. Two README lines were out of date. One still described the totals in the words that the second read replaced, and one miscounted the files that go to Vercel, an error older than the second read. I applied all 51, merging the checkers' wording where several covered one sentence, and adopted 17 of the 21 judgment calls. Where my text departs from a checker's, the record says how.

Two readers then checked those changes on 29 November. One tested each of the 76 rows against the new text. The other read every changed sentence for new errors. A third agent tested the 11 problems they raised. It upheld 7, called 4 judgment calls and refuted none. The 7 cover five faults. The list of changed files left out the built page, this report and the README. The date I gave for the record no longer matched the record. I had called two README lines older than the second read when only one was. The count of statements read in the work itself passed over one that neither reader could check. One entry in the record described the wrong change. I applied all 7 and adopted the 4 judgment calls, one of them in part. One of the four was about the page itself: the line under the walking total, which the section on the edit checks covers. A reader in the sweep then read the changes I made after this check and raised no problem.

### The sweep for stale statements

The fix check found a line on the page that the corrections had left stale, in a field no edit check had read. I then found a second by chance: `PRODUCT.md` still said 71 citations. So I ran one more pass on 29 November for that kind of fault alone. Six readers took the changes in slices and searched the rest of the page's text and the docs for claims the corrections had dropped. Five more read the page chrome in `src/app.js` and `src/app.html`, the strings in the build scripts, `qa_check.py` and `audit_ai.py`, the docs and config files, and my last edits to this write-up. A checker tested what each reader raised.

The readers raised 11 problems. The checkers upheld 3, called 3 judgment calls and refuted 5. Six readers raised nothing, among them the readers of the page chrome, the docs and my last edits.

Three fields of the dataset changed:

1. The note of leg 16 said tradition since the fourth century points to the slope above the Seven Springs. The place note had replaced that date with Peter the Deacon's guide of 1137, whose link to a pilgrim of the 380s is only probable. The checker upheld the problem. I took 'since the fourth century' out and left the rest, a smaller edit than the checker's text.
2. The note of leg 20 called Kursi the one place on the east shore with a steep bank near the water. The place note had dropped 'the one spot' during the second read. This was a judgment call, and I adopted it. The note says 'a place' now.
3. The line for stop 16 read 'Spring, with grain ripe in the fields'. Mark 2:23 says the disciples picked heads of grain, and a confirmed finding had already taken 'ripe' out of the note on how long the ministry lasted. This was a judgment call too, and I adopted it. The line reads 'Spring, with heads of grain in the fields'.

The other two upheld problems were in code and were older than the second read. The prompt in `audit_ai.py` said years run 1 to 4, and five stops carry year 0. A comment in `schema.py` said only the chapters in use are listed, and three listed chapters are cited nowhere. I corrected both lines. I left the third judgment call, a loose docstring in `publish_db.py`.

No auditor read these five changes after I made them. With the four named under the edit checks, that is seven changed fields of the dataset that only I read as they now stand. The sweep did compare the line under the walking total with the method note, and it raised nothing there. The sweep looked for conflicts between texts. It did not test the corrected texts against the Bible or the sources again. The record lists what each reader compared and could not check under `stale_sweep_readers`. One reader wrote a copy of the main branch's dataset to a temporary folder and deleted it, against its brief.

### Gate after the second read

| Check | Result |
|---|---|
| Schema | 0 Pydantic errors |
| References between records | 0 broken of 1,249 |
| Scripture references | 1,079 checked, 0 out of range |
| Build assertions | 19 of 19 pass |
| Pandas against HyperFormula | 2,785 cells and 3,906 slider points, 0 mismatches |
| QA gate on `index.html` | 311 of 311 checks pass |
| Totals | Unchanged: 1,334.5 miles walked, 42.3 sailed, 519.16 hours in motion |

The Final gate table above is the build of 25 November. This table is the build after the second read, so the reference counts differ. Scripture references went from 939 to 1,079. References between records stand at 1,249 in both, which is a coincidence: citations were removed and added, and source lists changed.

The gate failed once along the way, at 310 of 311. The copy lint barred the word 'testament', and the title of Nun's booklet ends 'in the New Testament'. The lint in `voice.py` now lets 'New Testament' and 'Old Testament' pass, with a line in its self-check. Every run since has passed. I rebuilt twice on 29 November, after the change to the line under the walking total and after the sweep's fixes, and ran the gate each time. Both runs passed 311 of 311, and every figure in the table above held.

I deployed this build to the live site on 29 November, from the commit on the branch. The three built files the site serves are identical, byte for byte, to the ones in the commit. The gate then ran against the live site and passed 311 of 311. I loaded the dataset into Neon with `pnpm db`, and the loader's sums in SQL matched the totals. I then read the twelve data tables back and compared every row and column with the dataset. All 5,091 values matched, and the row in the `build` table carries this build's source hash. No auditor checked the live site or the database. These checks are mine. The version still reads 1.0.0. The source hash in the footer differs from the build of 25 November, so the two builds can be told apart.

### What stayed unverified

- No reader could open Lane's commentary on Mark, Carson's two commentaries, Morris's commentary on John, Köstenberger's commentary on John or Hoehner's book. Lane's citation is gone. The others are credited with a claim only where a report cites them, and the record lists each report under `kept_on_a_secondary_report`. Carson's commentary on John also stays in the source lists of stops 7 and 37 and of the two Passover feasts, with no claim credited to him.
- For Hoehner, the date of 3 April AD 33, the three and a half years, his two reckonings of the day and his view of the feast of John 5:1 all rest on reviews and reports. The record lists them.
- MacArthur's notes were read in the 2010 ESV edition of his study Bible, and the citation says so. No reader had the 1997 edition.
- For these works the readers confirmed the catalog details and did not read what the work says on the point cited: Beitzel, Rainey and Notley, Murphy-O'Connor, Gibson, Wachsmann, Nun's article and his booklet, Notley on Bethsaida, Reed, Loffreda, McCollough, Tzaferis, Wilkinson and Dorsey. No reader saw the text of Sinnott's article, which the page cites for the haversine formula. The record lists the points under `not_verified`. Wenham's sequence of the resurrection morning is still on the page and rests on two reports that cite his book by page.
- The Chorazin note cites Yeivin's report for its black basalt, and no reader checked that point or the volume number, IAA Reports 10, which I gave from my own knowledge.
- Some claims the readers confirmed rest on secondary reports. Examples are the Sinaiticus reading at Luke 24:13, the site of Sennabris, Naismith's walking rule, Capernaum's population and the years of Caiaphas. `kept_on_a_secondary_report` in the record lists 27 of them.
- Two map points were left where they are. The Jericho pin sits about 1.1 miles due south of the old mound and two thirds of a mile east of Herod's palaces. The note puts Herod's Jericho a mile and a third south-southwest of the mound. The points for Bethel and Ephraim are about 4.9 miles apart, and the note says four miles. Moving a pin changes the modelled distances, so I left both for you.
- The web search allowance ran out during the third source check. The fourth and fifth edit checks ran without search. A new allowance came with your next instruction, and the fourth source check used about 100 searches. The sixth and seventh edit checks were rationed, and the eighth had none. More searching, or the books in hand, would close several of these.
- Readers opened pages through a fetch tool that often returns a summary of a long page. Where the record says a source was read, it may have been read in that form.
- Two sites refused the fetch tool through their robots files, Open Library and bible.helloao.org. I did not work around either. The publisher of Nun's booklet is unconfirmed for that reason.
- Two readers in the fourth source check each saved a PDF to a temporary folder outside the project, against their brief. The files are not in the project.

## Publication of the source, 29 November 2026

HyperFormula is free to use under the GNU General Public License, version 3. The page ships the engine. I read that license as asking for the source of the page on the same terms, and no lawyer has confirmed that reading. On 29 November you chose to publish the source. This section says what I changed, what I checked before making the repository public, and how the release went.

### What changed

- `LICENSE.txt` holds the license. `package.json` and `pyproject.toml` name it as GPL-3.0-only.
- `THIRD-PARTY-NOTICES.txt` gives the copyright line and the license text of HyperFormula, of the six parts inside its file and of Libre Franklin. A script copied each text from the license file of the installed package or from the notice inside HyperFormula's file. Two texts came from the projects' own repositories. HyperFormula's file names core-js 3.50.0 and points to its license, so I took that text from the release in the core-js repository. The npm package of chevrotain leaves out its NOTICE file, so I took that file from the repository at the tag of the release. The script is not in the repository. From here on the file is edited by hand.
- `build_html.py` puts a copy of the notices into `index.html` as a comment, so a saved copy of the page carries them.
- The footer of the page now gives the copyright line, the license and the lack of warranty. It links to the license, to the notices, to the repository and to HyperFormula's source, and it says that the source of the build is the newest tag whose name starts with `live-`. The links sit in a row of their own, so the lines of the text keep an even height on a phone.
- `.vercelignore` lets `LICENSE.txt` and `THIRD-PARTY-NOTICES.txt` through, so the site serves both beside the page.
- `package.json` pins HyperFormula at 3.5.0 and the font package at 5.3.0. The lockfile already held both versions.
- `qa_check.py` has four new checks, in a run named `license`. They test the footer notice and its links, the copy of the notices inside the page, the text of the two license files, and that both files sit beside the page and are on the upload list. The gate now runs 315 checks.
- `README.md` has a license section, a caution about `pnpm db`, a line on corrections and the rule for tagging a deploy.
- I brought the second-read section and the list of what is not verified up to date with the merge of pull request 1.
- `qa/qa_report.json` and `qa/last_run.txt` hold the gate's run on this build.
- In the record I put five notes into my own words. They quoted D. A. Carson or John Wenham at length, from pages that quote the two books. I also changed two verse fragments in other notes to the wording of the Berean Standard Bible, and I added a pointer to five rows of the second write-up audit. The last limit of the record lists each one.

No file behind the source hash changed. The dataset, the totals, the version and the source hash are those of the build before this one. For the same reason the dataset still writes HyperFormula's license as GPL-3.0. The exact name is GPL-3.0-only, and the license files and the manifests use it.

### What I checked

- I searched every version of every file in the history for keys, tokens, connection strings, local paths, addresses and account identifiers, and found none. The commits carry the author name set in Git and a GitHub no-reply address.
- A fresh clone of `main` as it stood after pull request 1 (commit 0b43580) rebuilt `index.html`, `ministry_data.json` and `verification_report.json` byte for byte. That was the build before the license notice. The part on the release has the rebuild of the merge commit.
- An audit ran as a workflow of 38 agents. Twenty-three readers went through the record, the documents, the history, the licenses of the bundled parts and the terms of the GPL. Fifteen checkers tested what they raised. The readers raised 75 problems, and the checkers upheld 66 and called 9 judgment calls. Three were blockers, and all three were the missing license. Twenty-one more called for a fix. Pull request 2 made most of them, and the switch to public, the deploy and the tag made the rest. The other 51 were notes.
- A review of the change ran as a workflow of 12 agents before I committed it. Six readers took the terms of the GPL, the notices, the truth of the documents, the prose, safety and the plan. Six checkers tested what they raised. The readers raised 53 problems, and none was a blocker. The checkers upheld 13 problems that called for a fix and 13 notes, called 23 judgment calls and refuted 4. Ten of the 13 are met in the files. The other three set the order of the release: read the pull requests again before the switch to public, deploy before the tag, and confirm that issues are open on the repository.
- A second review, of the final change, ran as a workflow of 10 agents: five readers and five checkers. The readers raised 48 problems, and none was a blocker. The checkers upheld 9 that called for a fix and 12 notes, called 21 judgment calls and refuted 6. Six of the 9 are met in the files: three changes to the license checks in the gate, a line in `README.md` on linking a fresh clone to Vercel, and two corrections of fact, one in `REPORT.md` and one in the record. The other three are steps of the release: read both pull requests before the switch to public, confirm that GitHub detects the license, and check the served files and the response headers after the deploy. From the notes I took one change to the page, the row of footer links. No review read that last change. The gate and my own look at the footer at both widths checked it.
- The gate passed on this build: 315 of 315 checks in 172.5 s on Chrome 158.0.8127.37. I also read the footer in headless Chrome at 390 and 1440 px wide. Its six links are each at least 44 px high and wide, nothing overflows, and the console is clean.
- The audit asked where the content came from. I wrote the coordinates and elevations of the places into `source/places.py` by hand, from what I know of each site, and imported no outside dataset. I drew the icons and the map outlines for this page. To my knowledge the repository holds no outside data or artwork besides the parts named in `THIRD-PARTY-NOTICES.txt`, and what it quotes it cites. No tool can prove that from the files.
- Issues are open on the repository, so the line on corrections in `README.md` works.

### The release

The merge, the deploy and the tag came in the evening of 29 November in US Eastern time, so in UTC they fall on 30 November.

- Pull request 2 carried the change into `main` on 29 November. GitHub reads `LICENSE.txt` as GPL-3.0.
- I read both pull requests again and found nothing in them that should stay private. Then I made the repository public. A reader who is not signed in can open the repository, the license file and the list of tags.
- A fresh clone of the merge commit rebuilt `index.html`, `ministry_data.json` and `verification_report.json` byte for byte.
- I deployed with the Vercel CLI from a clean checkout of the merge commit. The site serves five files: the page, the dataset, the verification report, `LICENSE.txt` and `THIRD-PARTY-NOTICES.txt`. Each is identical, byte for byte, to the one in that commit. Each comes with the content security policy and the `nosniff` and `no-referrer` headers. The two text files come as UTF-8 plain text.
- The site answers 404 for `README.md`, `package.json`, `vercel.json`, `qa_check.py`, `src/app.js`, `.vercelignore` and `.env`.
- I tagged the merge commit `live-2026-11-29` and pushed the tag. The footer of the page says that the source of the build is the newest tag whose name starts with `live-`, and on that day this was the newest. It is the first tag. The earlier deploys have none.
- The gate then ran against the live site and passed 315 of 315 checks in 175.8 s on Chrome 158.0.8127.37. `qa/qa_report.live.json` and `qa/last_run.live.txt` hold that run.
- I also read the footer of the live page in headless Chrome at 390 and 1440 px wide. Its six links are each at least 44 px high and wide, nothing overflows, and the console is clean. The links lead to the two data files, the license, the notices, the repository and HyperFormula's source. The gate does not request all six, so I requested each address myself, and each returned its page or file.
- The dataset did not change, so I did not load Neon again. I read the twelve data tables back once more and compared every row and column with the dataset. All 5,091 values matched, and the row in the `build` table carries this build's source hash.
- Vercel gives each deploy an address of its own and keeps a second address for the project. These addresses, those of the older builds included, redirect to Vercel's sign-in. Of the addresses I found, only https://ministry-journeys.vercel.app serves the page without a sign-in.
- A review of this part ran as a workflow of 8 agents before I committed it: four readers and four checkers. The readers tested the claims above against GitHub, the tag and the live site. They had no means to repeat some of my checks: the rebuild from a fresh clone, the state of the checkout at the deploy, the comparison with Neon, the read of the footer in Chrome and my second reading of both pull requests. They could not tell whether I made the repository public before the deploy. Those rest on my word. The readers raised 50 problems, and none was a blocker. The checkers upheld 11 that called for a fix and 8 notes, called 22 judgment calls and refuted 9. All 11 fixes are made, in this report, `README.md`, the record and the description of the pull request. I took the 8 notes too, apart from one point that three of them made. They wanted the commit to name another AI model as its co-author. The commit names the model that wrote this change. From the judgment calls I took some changes of wording and left the rest. The checkers added 4 points of their own. Two were problems, and both are fixed. Two confirmed that the public files hold nothing private and that no served file changed.
- A closing check of 4 agents then read the text after those changes: two readers and two checkers. The readers raised 27 problems, and none was a blocker. The checkers upheld 7 that called for a fix and 3 notes, called 14 judgment calls and refuted 3. The 7 fixes and the 3 notes are made, and so are some of the judgment calls. The checkers added 2 notes, and both are taken. No review read the text after that.

Apart from its visibility, I changed no setting of the repository on 29 November. Secret scanning, push protection and Dependabot's security updates were off that day, and the next part says what changed on 30 November. The wiki and Projects are on. The repository has no homepage link. I also left two things in place. The branches of pull requests 1 and 2, `review/second-read-fixes` and `license/gpl-3-publication`, are still on the remote, and the branch of this record, `docs/record-gpl-publication`, stays there after its merge. The older deploys are still on Vercel.

### After the release, 30 November

On 30 November you asked for two settings of the repository and for another deploy.

- Secret scanning and push protection are on. GitHub now blocks a push that holds a key it knows, such as an Anthropic key, a GitHub token or most Vercel tokens. It raises an alert for one already in the history. Anyone with write access can pass the block by giving a reason, and GitHub then raises an alert. I did not test the block with a push.
- These settings do not cover the database. GitHub's list of patterns gives Neon's connection string and Neon's API key no alert for the owner and no block. It reports them to Neon. The file `.env` stays out of Git, and that still protects `DATABASE_URL`.
- I also tried to turn on the scan for generic patterns, which include Postgres connection strings. GitHub left it off and gave no reason. Its documentation offers that scan to repositories owned by an organization on a paid plan, and this one belongs to a user account.
- The repository had no alerts that morning. GitHub gives no way here to see whether its first scan of the history had finished, so the empty list does not yet prove a clean history.
- I deployed `main` again from a clean checkout of commit b76c81b, the merge of pull request 3. The first try was refused as not authorized and made no deploy. The second went through. The site serves the same five files, each identical, byte for byte, to the one in that commit and in the commit of the first tag. The headers and the 404 answers are as before. Nothing a visitor sees changed.
- I tagged that commit `live-2026-11-30` and pushed the tag. The gate then ran against the live site and passed 315 of 315 checks in 174.9 s on Chrome 158.0.8127.37. I did not commit that run. `qa/qa_report.live.json` and `qa/last_run.live.txt` still hold the run of 29 November.
- Vercel keeps no commit for a deploy from the CLI, and both tagged commits hold the same served files. That the deploy came from commit b76c81b rests on my check of the checkout before it.
- A check of 6 agents tested fifteen claims about the settings, the deploy and the tag: three readers and three checkers. All fifteen held. The readers raised 25 problems, and none was a blocker. The checkers upheld 6 that called for a fix. Five were sentences of this report that the changes had left out of date, and they are corrected. The sixth was the last limit of the record of the second read. I left the record unchanged. That limit ends with the release of 29 November, and the dataset on the site is still the one the record describes. No review read this part.
- You asked for one more deploy once this part is in `main`. From here on the tags are the record of the deploys. Each deploy has a tag whose name starts with `live-`, and this report does not list the deploys after `live-2026-11-30`.

### What is yours to settle

- The copyright line names the GitHub account, `red11scout`. It should name whoever holds the copyright, a person or an organization. Change it if that is someone else.
- The license covers the dataset and the prose as well as the code. I assume you hold the copyright in all of it. If you do, you can offer the dataset on other terms as well. If anyone else has a claim to the work, an employer or a client for example, settle that now. The source is already public.
- I am an AI model, and I wrote most of the code and the prose at your direction. How far copyright covers work made this way is unsettled, and it differs by country. The notice claims for you whatever copyright there is in the project.
- No lawyer read the license notice or the third-party notices. They follow my reading of the licenses, the audit and the reviews of 12 and 10 agents.
- The settings of the repository, the merged branches and the older deploys are as the part on the release and the part after it describe them. Whether to change any of them is your call. Keep the repository public for as long as the site serves the page, because the page points to it for its source.

## The map, 3 December 2026

On 3 December you asked for a map with more controls and more detail, and for an overlay of the land and the tribes. Two pull requests built it, and both are live.

### What changed

- Pull request 5 added the controls. Previous and Next walk the road one stop at a time and halt there. A counter names the stop and opens a list of all 65, searchable by place, event or verse. The arrow keys step, Shift and an arrow step a phase, and F toggles full screen. Full screen uses the browser's own where it is offered. iPhone Safari offers it only for video, so there the map fills the window, and Back leaves. A Layers panel replaced the Key, with switches for roads, place names, other towns, region names and the region tint. On a desktop the mouse over a pin names the place and its stops. Five towns of the day joined the map: Sebaste, Hebron, Lydda, Ashkelon and Gamla.
- Pull request 6 added the land of Numbers 34:1-12 and the twelve shares of Joshua 13 to 19. They live in `source/tribes.py`, pass through the schema and the build, and load into Neon as the table `territories`. A Land view frames the whole border, from the Brook of Egypt and Kadesh-barnea to Lebo-hamath and Hazar-enan. A tap on a share opens its card: the passage retold with chapter and verse, the towns named on its border with a grade of certainty, and the stops of the ministry inside it. Dan's move north is marked at Leshem. The land's card says why Reuben, Gad and half of Manasseh lie outside the border, and why Levi has no share. Each stop's card now names the tribe whose land it lay in. The build finds it with a test of point in polygon.
- The cards retell each passage. They do not quote it, because I could not check the wording of the Berean Standard Bible here.
- The borders follow Aharoni, and Rainey and Notley. They are approximate, and the page says so on every card. Four places in Numbers 34 cannot be placed: Mount Hor in the north, Shepham, Riblah and Ain. The land's card lists them without a position, and the line runs between the points that can be placed. `aharoni_land` is a new citation, and the support line of `rainey_notley` now names the tribal borders.
- The coast on the map now runs north to Tripoli and south to the Brook of Egypt, so the whole land fits.
- `qa_check.py` has two new runs. `map controls` has 7 checks and `tribes` has 6, so the gate now runs 328.

### What I checked

- The build verified both times: 0 schema errors, 0 broken references and exact parity between Pandas and HyperFormula. All 34 places he visited fall inside a share.
- The gate passed 322 of 322 on the file for pull request 5 and 328 of 328 for pull request 6. I looked at screenshots on a phone and a desktop, in light and dark. Each preview deploy served the file of its branch byte for byte, apart from the feedback script Vercel adds to previews. The previews sit behind Vercel's login, so the gate did not run on them.
- After each merge, production deployed from `main` on its own. The live page matched the merged `index.html` byte for byte. I tagged the merges `live-2026-12-03` and `live-2026-12-03b`. The gate then passed on the live site, 322 of 322 and then 328 of 328. `qa/qa_report.live.json` holds the second run.
- I loaded Neon again after pull request 6. The loader replaced the schema `ministry` in one transaction, and the SQL totals matched the build. The table `territories` holds the land and the twelve shares, with 80 named points between them. No place he visited lacks a tribe.
- No review of agents read this work. The checks above are mine and the gate's.

### What else changed

- I linked the Vercel project to this repository with the Vercel CLI. Preview deploys and deploys of `main` now come from Git, and `README.md` says so.

## Not verified, and the calls that are yours

- Scholar attributions and citations were checked in the second read against web pages, public-domain texts, reviews and catalog records, as far as the readers could reach them. For many works no reader opened the book. The section above lists what they could not reach.
- `audit_ai.py` has still not run, because the project has no `ANTHROPIC_API_KEY`. The second read ran as subagent workflows instead. To test the script, add a key to `.env` and run `pnpm review`. One sentence of its prompt changed after the sweep, and that is untested too.
- The second-read fixes went into `main` on 29 November, as pull request 1 from the branch `review/second-read-fixes`. I had deployed the build to the live site from that branch earlier the same day and loaded it into Neon. The merge deployed nothing. The repository has no CI, GitHub records no deployments for it, and I deploy with the Vercel CLI. Besides the dataset and its sources, the first commit holds the built `index.html`, `verification_report.json` and `qa/qa_report.json`, and changes to `schema.py` (Joshua 18 is now in the verse table, and one comment), `voice.py` (the lint change above), `src/app.js` (the three captions), `build_data.py` (the line under the walking total), `PRODUCT.md` (the same sentence, and the count of citations), `audit_ai.py` (one sentence of its prompt), `.gitignore` (it now ignores a folder of browser logs), `.vercelignore` (one comment), `README.md` and `REPORT.md`. `qa/second_read.json` is new. A second commit records the deploy. It changes this report, limit 13 of the record (the record counts its limits from 0), the gate's report on the live site, and `qa/last_run.txt` and `qa/last_run.live.txt`, the logs of the gate's last run on the file and on the live site.
- The publication went into `main` on 29 November, as pull request 2 from the branch `license/gpl-3-publication`. I deployed from its merge commit and tagged that commit `live-2026-11-29`. A third pull request, from the branch `docs/record-gpl-publication`, records the release. It changes this report, `README.md`, the record, the gate's report on the live site and `qa/last_run.live.txt`. It changes no file the site serves, so the tag still names the commit the page was built from. On 30 November I deployed `main` again and tagged it `live-2026-11-30`. A fourth pull request, from the branch `docs/record-30-november`, records that deploy and the two settings you had me turn on. It changes this report only.
- Yours to settle from the second read: the 258 judgment calls, the translation words at stops 16, 46, 49, 53 and 54, the three confirmed findings I did not apply (the other views on the order of the temptations, the Text label on leg 10 and the John parallel for the mocking at stop 57), the labels of legs 20 and 30, the reworded captions, the two map points, the two sentences on the Table of Christ, the phrase 'to the disciples' in the note on the Sermon on the Mount and the Sermon on the Plain, and the wording of the three fields the sweep changed.
- HyperFormula is GPL-3.0-only, and the page ships it. Pull request 2 published the project's source under the same license. The section on the publication says what changed, records the release and the changes of 30 November, names what I left in place and lists five things that are yours to settle.
- The map outlines are drawn by hand and are approximate. The page says so. The tribal borders are approximate too, and every card says so.
- The model's road to Emmaus is 21.2 percent short of Luke's sixty stadia. That row is shown and is not enforced, because the site is disputed and the page grades it Uncertain.
