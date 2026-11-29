# Product

<!-- impeccable:product-schema 1 -->

Written from the project specification alone. No interview was held; items marked (inferred) are my reading of the brief.

## Platform

web

## Stack

Static single-file HTML built by a Python pipeline (Pydantic, Pandas) with HyperFormula running in the page. Set by the specification.

## Users

A reader on a phone who wants to follow where Jesus went, in order, across Matthew, Mark, Luke and John. Students, teachers and small-group leaders in the Reformed and evangelical tradition (inferred). They read first and check second: a figure on the screen should open into its formula and its sources.

## Product Purpose

Map the whole ministry as a journey: every stop, every leg, every festival trip to Jerusalem, with distances and hours that are computed and can be audited. Success is a reader who sees the map, the totals and the timeline within five seconds on a 390px screen, and who can open any number and find the formula, the inputs and the citation behind it.

## Positioning

Every number is deterministic and reproducible. Pandas computes it, HyperFormula computes it again from spreadsheet formulas, and the page shows those same formulas running live. No total is typed by hand.

## Operating Context

Read on a phone, often beside an open Bible. Also used on a desktop for teaching. Works offline once loaded: one self-contained file.

## Capabilities and Constraints

- Animated first-century map, journey playback with a scrubber, travel totals, charts, four-Gospel coverage, festival timeline, harmony notes, formula inspector with live sensitivity sliders, guided tour.
- Totals are a documented floor: only the moves the Gospels narrate or imply between places are counted.
- Every claim cites Scripture by chapter and verse, or a named historical source.
- No horizontal overflow at 390px. 44px touch targets. Full keyboard use. Reduced-motion fallback.

## Brand Commitments

- Light theme on pure white (#FFFFFF) with high-contrast ink type and subtle warm-slate borders. Dark theme at WCAG AA, remembered.
- Voice: Hemingway writing a field guide. Short declarative sentences, concrete nouns, active verbs. No em dashes, no negative-contrast constructions, no stock phrases. The banned-word list lives in `voice.py`.
- Clarity, tactile motion, zero clutter. High-level views stay sparse; detail lives in drawers.

## Evidence on Hand

`ministry_data.json` (65 stops, 59 legs, 40 places, 6 festivals, 17 Gospel differences, 79 citations) and `verification_report.json`, both written by `build_data.py`. Map outlines are hand-drawn approximations and are labeled as such.

## Product Principles

1. The map comes first. Everything else explains it.
2. A number is a door: tap it and the math opens.
3. Say what the text says, flag what is inferred, and name the source.
4. Sparse by default, complete on request.

## Accessibility & Inclusion

WCAG AA contrast in both themes. Identity is never carried by color alone: cultures also differ by pin shape, travel modes by line style. Keyboard access to every control. Motion respects `prefers-reduced-motion`.
