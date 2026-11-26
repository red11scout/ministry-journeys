---
name: The Ministry Journeys of Jesus
description: A journey drawn in ink on a white plate, where every figure opens into its formula.
colors:
  bg: "#ffffff"
  panel: "#f7f6f3"
  ink: "#15161a"
  ink-2: "#47453f"
  ink-3: "#6d6b65"
  line: "#e6e3dd"
  line-2: "#cfcbc3"
  sea: "#e9ecef"
  water: "#dce1e6"
  shore: "#a3acb6"
  route-todo: "#d6d2ca"
  jewish: "#2a78d6"
  samaritan: "#199e70"
  gentile: "#eb6834"
  gold: "#eda100"
  bad: "#b3261e"
  dark-bg: "#121316"
  dark-panel: "#1a1b1f"
  dark-ink: "#f2f1ee"
  dark-ink-2: "#c8c6bf"
  dark-ink-3: "#9a9891"
  dark-line: "#2b2c31"
  dark-line-2: "#3d3e44"
  dark-land: "#1c1d21"
  dark-sea: "#0f1012"
  dark-jewish: "#3987e5"
  dark-samaritan: "#199e70"
  dark-gentile: "#d95926"
  dark-gold: "#c98500"
  dark-bad: "#ff8f85"
typography:
  headline:
    fontFamily: "Libre Franklin, ui-sans-serif, system-ui, sans-serif"
    fontSize: "24px"
    fontWeight: 680
    lineHeight: 1.15
    letterSpacing: "-0.02em"
  title:
    fontFamily: "Libre Franklin, ui-sans-serif, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 650
    lineHeight: 1.25
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Libre Franklin, ui-sans-serif, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Libre Franklin, ui-sans-serif, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 560
    lineHeight: 1
  figure:
    fontFamily: "Libre Franklin, ui-sans-serif, system-ui, sans-serif"
    fontSize: "24px"
    fontWeight: 690
    lineHeight: 1.05
    letterSpacing: "-0.025em"
  map-region:
    fontFamily: "Libre Franklin, ui-sans-serif, system-ui, sans-serif"
    fontSize: "9.5px"
    fontWeight: 650
    letterSpacing: "0.17em"
rounded:
  focus: "6px"
  bar: "8px"
  control: "12px"
  plate: "16px"
  sheet: "20px"
  chip: "22px"
spacing:
  page: "16px"
  part: "36px"
  block: "56px"
  touch: "44px"
components:
  chip:
    textColor: "{colors.ink-2}"
    rounded: "{rounded.chip}"
    height: "44px"
    padding: "0 14px"
  chip-on:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.bg}"
  play:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.bg}"
    size: "48px"
  map-plate:
    backgroundColor: "{colors.sea}"
    rounded: "{rounded.plate}"
  drawer:
    backgroundColor: "{colors.bg}"
    rounded: "{rounded.sheet}"
---

# Design System: The Ministry Journeys of Jesus

Derived from `src/app.css` as shipped. The tokens above are the source of truth. This file was written without an interview, from the build and from `PRODUCT.md`.

## Overview

The map leads and the numbers hang off it. The ground is white, the type is near-black ink, and the hairlines are warm slate. The page refuses the dashboard of equal cards. High-level views stay sparse, and the detail lives in drawers.

Every figure is a door. A number in running text carries a dotted underline, and a tap opens its formula, its inputs and its sources.

## Colors

- Ink does the work. The route, the play button, the bars and the pressed state of every control are ink on white, or the reverse in the dark theme.
- Three data hues mark culture: blue for Jewish, green for Samaritan, orange for Gentile. A Mixed place wears a pin split between blue and orange. Each culture also has its own pin shape, so identity never rests on color alone.
- Gold marks a feast and nothing else.
- The dark theme has its own steps for each hue. It is a second palette, checked against the dark ground, and it is remembered between visits.
- Text keeps to WCAG AA in both themes. The QA gate measures the contrast of the text it renders.

## Typography

Libre Franklin throughout, set as a variable font. Headings are heavy and tight. Body copy is 16 px at 1.55. The map uses atlas lettering: tracked capitals for regions and italics for water. Figures use lining numerals.

## Layout

- Phone first, at 390 px. The first screen holds the title, one sentence, four totals in a ruled strip, the map at about half the height, the play button and the timeline.
- At 620 px the totals grow and the lists move to two and three columns.
- At 1040 px the map becomes a sticky left column and the reading runs down the right. Drawers open from the right edge.
- Sections sit 56 px apart on a phone and 72 px apart on a desktop.
- Nothing scrolls sideways. Every touch target is at least 44 by 44 px.

## Elevation & Depth

The page is flat. One soft shadow lifts the things that float: the controls on the map, the key, the tour card and the drawer. Rules and hairlines separate everything else.

## Shapes

Hairline borders of 1 px. Radii step from 8 px on bars to 12 px on controls, 16 px on the map plate and cards, and 20 px on the top of a sheet. Chips and the play button are fully round. Bar ends are square at the baseline and rounded 4 px at the data end.

## Components

- Totals strip: four figures in a ruled row. Each is a button that opens the formula inspector.
- Map plate: an SVG with land, water, culture zones, the route, pins and labels. Walking legs are solid and boat legs are dashed. A feast trip carries a gold flag.
- Transport: a round play button, a scrubber with one band for each phase, a speed button and phase chips.
- Drawer: a native `dialog`. It is a modal bottom sheet on a phone and a side panel beside the page on a desktop. Stops, legs, feasts, differences and formulas all open in it.
- Formula inspector: the exact HyperFormula expression, its input cells, the assumptions and the sources, with a pace slider that recalculates live.
- Coverage matrix: one column for each stop and one row for each Gospel.
- Guided tour: five steps in a small dialog that points at each part in turn. Hint chips sit in the page under the thing they explain, and each can be dismissed.

## Do's and Don'ts

- Do open detail in the drawer. Don't add a card to the main view for it.
- Do draw every number from the workbook. Don't type a total into the page.
- Do pair each color with a shape, a line style or a label.
- Do honor `prefers-reduced-motion`. Every animation and transition has a still fallback.
- Don't use gold for anything but a feast.
- Don't add a second typeface or a decorative gradient.
