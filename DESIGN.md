---
name: Bond convexity
description: A local price-yield sandbox for one fixed-coupon bond, read like a savings passbook.
colors:
  rail: "#1d4a39"
  rail-deep: "#163b2d"
  rail-line: "#3d6b57"
  rail-ink: "#eef4ef"
  rail-muted: "#a9c4b6"
  rail-focus: "#9fe0c2"
  page: "#f3f6f3"
  page-tint: "#e8eee9"
  ink: "#18223a"
  muted: "#56655f"
  line: "#ccd6d0"
  line-soft: "#e0e7e2"
  price: "#22336b"
  dur: "#bf6416"
  cvx: "#0f8a62"
  dur-ink: "#9a4a0c"
  cvx-ink: "#0a6e4e"
  stamp: "#c0233f"
  stamp-tint: "rgba(192, 35, 63, 0.07)"
  stamp-row: "#efe7e6"
  gain: "rgba(15, 138, 98, 0.11)"
typography:
  headline:
    fontFamily: "Hanken Grotesk, Segoe UI, system-ui, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 650
    lineHeight: 1.2
    letterSpacing: "-0.015em"
  title:
    fontFamily: "Hanken Grotesk, Segoe UI, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 650
    letterSpacing: "-0.01em"
  section:
    fontFamily: "Hanken Grotesk, Segoe UI, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 650
  body:
    fontFamily: "Hanken Grotesk, Segoe UI, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "\"tnum\" 1"
  meta:
    fontFamily: "Hanken Grotesk, Segoe UI, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 400
  label:
    fontFamily: "Hanken Grotesk, Segoe UI, system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 500
  figure:
    fontFamily: "JetBrains Mono, Cascadia Mono, Consolas, monospace"
    fontSize: "1.375rem"
    fontWeight: 500
    lineHeight: 1.1
    letterSpacing: "-0.03em"
  readout:
    fontFamily: "JetBrains Mono, Cascadia Mono, Consolas, monospace"
    fontSize: "1.375rem"
    fontWeight: 600
    letterSpacing: "-0.02em"
  entry-figure:
    fontFamily: "JetBrains Mono, Cascadia Mono, Consolas, monospace"
    fontSize: "1rem"
    fontWeight: 500
    letterSpacing: "-0.02em"
  input:
    fontFamily: "JetBrains Mono, Cascadia Mono, Consolas, monospace"
    fontSize: "0.9375rem"
    fontWeight: 500
  data:
    fontFamily: "JetBrains Mono, Cascadia Mono, Consolas, monospace"
    fontSize: "0.875rem"
    fontWeight: 400
  tick:
    fontFamily: "JetBrains Mono, Cascadia Mono, Consolas, monospace"
    fontSize: "11px"
    fontWeight: 400
rounded:
  track: "2px"
  control: "6px"
  round: "50%"
spacing:
  2xs: "4px"
  xs: "8px"
  sm: "10px"
  md: "14px"
  lg: "18px"
  xl: "24px"
  2xl: "28px"
  3xl: "36px"
components:
  rail-input:
    backgroundColor: "{colors.rail-deep}"
    textColor: "{colors.rail-ink}"
    typography: "{typography.input}"
    rounded: "{rounded.control}"
    padding: "0 10px"
    height: "38px"
  rail-select:
    backgroundColor: "{colors.rail-deep}"
    textColor: "{colors.rail-ink}"
    typography: "{typography.body}"
    rounded: "{rounded.control}"
    padding: "0 28px 0 10px"
    height: "38px"
  shock-thumb:
    backgroundColor: "{colors.stamp}"
    rounded: "{rounded.round}"
    size: "20px"
  figure-cell:
    textColor: "{colors.ink}"
    typography: "{typography.figure}"
    padding: "10px 14px 12px"
  entry-cell:
    backgroundColor: "{colors.page}"
    textColor: "{colors.ink}"
    typography: "{typography.entry-figure}"
    padding: "9px 14px 10px"
  scenario-cell:
    textColor: "{colors.ink}"
    typography: "{typography.data}"
    padding: "8px 12px"
  scenario-row-hover:
    backgroundColor: "{colors.page-tint}"
  scenario-row-current:
    backgroundColor: "{colors.stamp-row}"
    textColor: "{colors.stamp}"
  shock-bar-mobile:
    backgroundColor: "{colors.rail}"
    textColor: "{colors.rail-ink}"
    padding: "10px 20px 12px"
  tooltip:
    backgroundColor: "rgba(255, 255, 255, 0.96)"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "7px 10px"
---

# Design System: Bond convexity

## Overview

**Creative North Star: "The Savings Passbook"**

The screen reads like a savings passbook: a deep green cover on the left holds the inputs, and a pale ruled page on the right holds printed entries. Every number is set in a mono face with tabular figures, as if typed into a ledger column, and every label is a plain grotesk. The page is ruled, not boxed. Figures sit in strips divided by hairlines, and the one heavy rule is the ink line that opens a strip or a table.

One control, the yield shock, stamps its effect across the whole page at once. A single red stamp ink marks the shock line, the shocked point, the band between today and the shock, and the ring around today's position. Nothing else on the page is red, so the eye always finds the shock and today without searching. The density is high and calm: one screen, no tabs, no cards, all charts on the same yield axis.

The confirmed anti-reference is the grey card-grid fintech dashboard with a blue accent and a chart per card.

**Key Characteristics:**
- Two-material layout: a dark green rail (the cover) and a cool grey-green page (the sheet).
- Mono tabular numerals for every figure, grotesk for every label and unit.
- Hairline rules and ruled strips instead of cards and shadows.
- One reserved stamp red for the shock and for today, never for data.
- Three chart inks, each with its own line pattern (solid, dashed, dotted), plus darker text versions of the two estimate colours.
- One control remaps everything live; no submit step.

## Colors

A restrained cover-and-page palette: one deep green shell, a cool pale page, blue-black ink, three chart inks with two text variants, and one stamp red.

### Primary
- **Passbook Cover Green** (`rail`): the rail background, the identity colour of the shell. Only the rail uses it.
- **Cover Shadow Green** (`rail-deep`): field wells inside the rail (inputs and selects sit sunk into the cover).
- **Cover Rule** (`rail-line`): input borders, the rule above the shock control, the unfilled slider track and the rail scrollbar.
- **Cover Ink** (`rail-ink`): text on the rail and the white ring around the shock thumb.
- **Cover Muted** (`rail-muted`): field labels, unit suffixes, the slider scale and the rail footnote.
- **Mint Focus** (`rail-focus`): focus outlines and the caret on the rail. It exists only on the dark cover.

### Secondary
- **Stamp Red** (`stamp`): the shock line, the shock tag, the shocked point, today's ring, the slider thumb, the shock figure in the entry line and the current scenario row's label. Always the marker, never the data.
- **Stamp Wash** (`stamp-tint`): the translucent band between today's yield and the shocked yield on every chart.
- **Stamp Row** (`stamp-row`): the solid background of the current scenario row. Solid, so the sticky first column stays opaque over scrolled cells.

### Tertiary (data inks)
- **Ledger Ink** (`price`): a blue-black ink for the true price curve and the single series on the duration and convexity charts. Also the focus ring on scenario rows and the text selection tint.
- **Tangent Amber** (`dur`): the duration-only estimate on charts, always dashed, plus its legend sample and estimate dot. Stroke only.
- **Second-Order Green** (`cvx`): the duration-plus-convexity estimate on charts, always dotted, plus its legend sample and estimate dot. Stroke only.
- **Tangent Amber Text** (`dur-ink`): the duration-only figure in the entry line. About 5.7:1 on the page.
- **Second-Order Green Text** (`cvx-ink`): the duration-plus-convexity figure in the entry line and the convexity-gain column in the scenario table. About 5.7:1 on the page.
- **Gain Wash** (`gain`): the filled area between the true curve and the tangent (the convexity gain made visible) and its legend swatch.

### Neutral
- **Cool Page** (`page`): the sheet background. Grey-green, never cream. Also the fill inside today's ring and the halo around chart dots.
- **Page Tint** (`page-tint`): hover background on scenario rows.
- **Blue-Black Ink** (`ink`): all body text, figures, the heavy rule that opens a strip or table, the x-axis base line and the hover crosshair.
- **Ledger Grey** (`muted`): labels, units, tick text, the par line and its label.
- **Rule** (`line`): the closing rule under strips and tables, tooltip border.
- **Soft Rule** (`line-soft`): column dividers, chart grid lines, row separators.

Rail states use literals that are not yet tokens: input hover border (#5a8a74), invalid border and error box border (#f08a9b), error text (#ffd9df), and the shock-range fill on the slider track (#ff8fa2).

### Named Rules
**The One Stamp Rule.** Stamp Red marks the shock and today's position, nothing else. It is never a data series, never a loss, never a warning on the page. If a new element is not the shock or today, it is not red.

**The Three Inks Rule.** The chart series are Ledger Ink for the true price (solid), Tangent Amber for duration only (dashed) and Second-Order Green for duration plus convexity (dotted). Line style and the legend are the second cue, so no series depends on hue alone. The price ink is darker than the dataviz validator's lightness band. That is an accepted trade-off: it is the design's ink colour, and the pattern carries the distinction. A fourth series must pass the validator on the Cool Page surface before it ships.

**The Stroke and Text Rule.** Tangent Amber and Second-Order Green are for strokes only. Text in those colours uses their darker text tokens (`dur-ink`, `cvx-ink`).

**The One Gain Rule.** Convexity gain has one definition everywhere: the clean price minus the duration-only estimate, in points of par. The chart fill, the entry line, the tooltip and the table column all show this same number.

**The No Red Loss Rule.** Negative price changes print in Blue-Black Ink, not red. Red belongs to the stamp; green in the table means convexity gain, not profit.

## Typography

**Body Font:** Hanken Grotesk (with Segoe UI, system-ui), self-hosted variable 300 to 800
**Label/Mono Font:** JetBrains Mono (with Cascadia Mono, Consolas), self-hosted variable 400 to 600

**Character:** A plain, slightly warm grotesk for words and a crisp mono for numbers. The pairing makes the split between label and value visible at a glance, like printed captions over typed entries.

### Hierarchy
- **Headline** (650, 1.5rem, 1.2, balanced wrap): the bond name at the top of the sheet.
- **Title** (650, 1.25rem): the product name on the rail.
- **Section** (650, 1rem): panel headings (Price vs yield, Modified duration, Convexity, Shock scenarios).
- **Body** (400, 15px, 1.45, tabular figures on): default text, the shock label at 0.9375rem/600.
- **Meta** (400, 0.8125rem): rail subtitle, panel units, legend text, the bond meta line at 0.875rem.
- **Label** (500, 0.75rem, Ledger Grey or Cover Muted): figure captions, field labels, table headers, entry captions.
- **Figure** (mono 500, 1.375rem, 1.1, -0.03em): the seven key figures in the figure strip.
- **Readout** (mono 600, 1.375rem, -0.02em): the live bp value beside the shock slider.
- **Entry figure** (mono 500, 1rem, -0.02em): values in the entry line under the hero chart.
- **Input** (mono 500, 0.9375rem): typed values in rail inputs. Selects use the grotesk.
- **Data** (mono 400, 0.875rem): scenario table cells.
- **Tick** (mono 400, 11px): chart axis ticks and the shock tag (600).

### Named Rules
**The Mono Figures Rule.** Every number is mono with tabular figures. Every word, including a unit beside a number, is grotesk. Units sit small (0.75rem) and muted after the figure, never in the same face. In mixed notes such as "off by −0.25" the words stay in the sans and only the figure switches to mono.

**The True Minus Rule.** Negative values use the true minus sign (U+2212), signed changes always show + or −, numbers group in en-GB style, shocks read in bp ("+100 bp"), and dates in prose print as day, short month, year ("1 Sep 2033").

## Layout

Two columns on desktop: a 300px sticky rail at full viewport height, and a fluid sheet (`minmax(0, 1fr)`) padded 28px top, 36px sides, 48px bottom. The rail stacks its blocks with 28px gaps and pushes the footnote to the bottom.

The sheet runs top to bottom: identity (headline and meta), the figure strip (seven equal columns), the price-yield hero chart (380px tall) with its entry line directly below, the duration and convexity charts side by side (220px tall, 36px gutter), then the scenario table. Panels open with 26px of space above their heading.

All charts share one geometry: margins of 50px left, 16px right, 14px top, 28px bottom; the same yield range on the x-axis; the same shock band, shock line, ring and hover crosshair. Hovering or dragging on any chart moves the crosshair or the shock on all of them.

Spacing steps reused across the build: 4, 8, 10, 14, 18, 24, 28 and 36px. Field gaps are 14px, cell padding 14px horizontal, rail and sheet edges 24 to 36px.

Responsive behaviour:
- At 1240px the figure strip folds into 4 columns.
- At 980px the rail moves above the sheet (static, auto height), fields go two-up, the chart pair stacks, the entry line goes two-up, the hero chart drops to 320px and the sheet padding tightens to 24px 20px. The shock control leaves the rail and becomes a fixed bottom bar in Cover Green (hint hidden), the sheet gets 130px of bottom padding and the page sets scroll-padding-bottom to 120px so focused content is never hidden under the bar.
- At 560px fields go single column and the figure strip goes two-up.

### Named Rules
**The Shared Axis Rule.** Every yield chart uses the same x-range, margins and markers. A new chart that plots against yield joins this grid; it does not get its own axis.

## Elevation & Depth

Flat. Depth comes from material, not from lift: the dark rail against the pale page, and field wells one step darker than the rail. Resting surfaces never cast shadows and never sit in cards. Three shadows exist, all on things that float or move: the chart tooltip, the shock slider thumb and, below 980px, the fixed shock bar.

### Shadow Vocabulary
- **Tooltip float** (`box-shadow: 0 4px 14px rgba(24, 34, 58, 0.1)`): the hover tooltip over a chart, the only floating layer.
- **Thumb lift** (`box-shadow: 0 1px 3px rgba(0, 0, 0, 0.35)`): the red shock thumb on the slider.
- **Bar lift** (`box-shadow: 0 -6px 18px rgba(24, 34, 58, 0.14)`): the fixed shock bar at the bottom of narrow screens.

### Named Rules
**The Printed Page Rule.** Anything that rests on the page is printed onto it: ruled, not raised. Shadows are only for what floats over it: the tooltip, the draggable thumb and the fixed shock bar on narrow screens.

## Shapes

Square and ruled. Strips and tables have no corners at all: they open with a 1.5px Blue-Black Ink rule, close with a 1px Rule line, and divide columns with Soft Rule verticals. The figure strip closes with a 3px double Rule instead, like the totals line in a ledger. The first column of every strip sits flush left with no divider. Controls use gently rounded corners (6px) for inputs, selects, the error box and the tooltip. The slider track is a 4px bar with 2px ends. Circles are reserved for chart markers and the thumb: today's ring (r 6, 2.5px stamp stroke, page fill), the shocked point (r 5.5, stamp fill, page halo), estimate points (r 4, hollow, series stroke) and the hover dot (r 3.5, ink).

## Components

No buttons exist. The rail's inputs and the shock slider are the controls; scenario rows act as the only clickable list.

### Inputs / Fields
Sunk wells in the cover.
- **Style:** Cover Shadow Green fill, 1px Cover Rule border, 6px corners, 38px tall, 10px side padding, mono values. Selects use the grotesk, the preset select at 600.
- **Units:** a small muted grotesk suffix inside the right edge (%, % par).
- **Hover / Focus:** border lightens on hover (150ms); focus swaps the border for a 2px Mint Focus outline at 1px offset.
- **Error:** invalid fields take a pink border; a single error box under the fields shows the message on a faint pink wash. Number spinners are hidden.

### Shock Slider (signature)
The stamp itself.
- A 4px Cover Rule track with a centre tick at 0 and a pink fill from 0 to the current value.
- A 20px Stamp Red thumb ringed 3px in Cover Ink; scales to 1.15 while pressed (150ms, ease-out).
- A mono Readout above right shows the value in bp; a mono scale (−300, 0, +300) sits below.

### Figure Strip (signature)
One ruled strip of seven key figures: yield to maturity, clean, accrued, dirty, modified duration, convexity, DV01. Label caption on top, mono Figure below, unit trailing in small grotesk. It closes with a 3px double rule.

### Entry Line (signature)
The passbook entry printed under the hero chart, ruled top and bottom: shock ("Shock on 1 Jan 2026" caption, value in Stamp Red, shocked yield), clean price with change, duration-only estimate (Tangent Amber Text) with its error, duration-plus-convexity estimate (Second-Order Green Text) with its error, and the convexity gain in points of par. Main values are mono; the small notes under them are sans with only the figure in mono. When the shock changes from a table row the line flashes a stamp wash that fades over 420ms.

### Charts
- **Series:** true price solid Ledger Ink (2.25px); duration-only dashed Tangent Amber (1.75px, 7px dash, 5px gap); duration-plus-convexity dotted Second-Order Green (2.25px, round 1.5 4 dots). Estimates draw first so the true curve sits on top. Single-series charts draw in Ledger Ink.
- **Tooltip rows:** the price chart's tooltip adds a convexity-gain row with the same number as the entry line and table.
- **Furniture:** Soft Rule grid, ink x-axis base, mono ticks, a dotted muted par line labelled "par 100" on the price chart.
- **Markers:** stamp wash band from today to the shock, stamp shock line with a mono bp tag, today's ring with a "today" label up and to the right.
- **Hover:** a faint ink crosshair (35% opacity), an ink dot and the tooltip.
- **Stale:** while a recalculation is pending, charts, figures, entry and table fade to 45%.

### Tooltip
White at 96% over the chart, 1px Rule border, 6px corners, the Tooltip float shadow. A head row (yield and bp) above a hairline, then label and mono value per series. Flips to the left of the cursor near the right edge.

### Scenario Table
Same ruling as the strips: 1.5px ink rule over the header, label-style headers, right-aligned mono cells, Soft Rule row separators, first column flush left. The first column (Shock) is sticky on a solid page background, so the shock stays visible when the table scrolls sideways. Rows highlight in Page Tint on hover (120ms), take a 2px inset Ledger Ink outline on keyboard focus, and the current shock row fills with solid Stamp Row with its label in Stamp Red at 600. The convexity-gain column (header "Convexity gain, pts") prints in Second-Order Green Text; negative changes stay in ink.

### Legend
Inline above the hero chart, right of the heading: a 22px line sample per series with exactly the chart's stroke, width and dash (2.25 solid; 1.75 dashed 7 5; 2.25 dotted 1.5 4), plus a Gain Wash swatch with a faint green outline, with muted 0.8125rem labels.

## Do's and Don'ts

### Do:
- **Do** set every number in JetBrains Mono with tabular figures and every label or unit in Hanken Grotesk.
- **Do** open each strip or table with a 1.5px Blue-Black Ink rule and divide columns with Soft Rule hairlines.
- **Do** keep Stamp Red for the shock line, shock point, shock band, today's ring and the current scenario.
- **Do** use `dur-ink` and `cvx-ink` for text, and keep `dur` and `cvx` for chart strokes.
- **Do** compute convexity gain as clean minus the duration-only estimate, in points of par, wherever it appears.
- **Do** pair each chart series with its own line pattern (solid, dashed, dotted) as well as its ink.
- **Do** put every new yield chart on the shared axis, margins and markers.
- **Do** print negative changes in ink with a true minus sign.
- **Do** honour reduced motion: all transitions and the entry flash switch off.

### Don't:
- **Don't** build a grey card-grid dashboard with a blue accent and a chart per card.
- **Don't** put a card, panel box or shadow under a resting surface; shadows belong only to the tooltip, the slider thumb and the fixed shock bar.
- **Don't** use Stamp Red for a data series, a loss or a generic warning on the page.
- **Don't** warm the page towards cream; it stays cool grey-green (#f3f6f3).
- **Don't** add a chart series colour that has not passed the palette validator on the page surface.
- **Don't** set text in the stroke colours `dur` or `cvx`; they are too light for text on the page.
- **Don't** distinguish two series by hue alone.
