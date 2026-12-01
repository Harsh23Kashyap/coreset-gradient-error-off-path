# UI spec: study-028 site

Written before any site code and revised after QA run 2 (sizes, spacing and the disclosure layout below); the direction did not change. The research object is a coreset: a small weighted subset whose summed gradient stands in for the full training set, checked by how far the stand-in misses. The direction comes from that act of weighing.

## Audience and job

Readers are Baharan Mirzasoleiman's group and other coreset researchers, plus a non-specialist reader with a few minutes. In one screen they should learn the question, what Figure 2 of the CRAIG paper showed, what we measured off the training path and how many blocks agree. Then they pick one held-out block, read its numbers beside a second block and download a record that a bundled checker accepts.

## Direction

- Product: an independent check of where CRAIG's gradient approximation was measured, with the per-block evidence open for inspection.
- Character: exact, weighed, plain.
- World: a weights and measures office. Brass weights, a balance rail, calibration slips. A coreset pick is a weight that stands for a cluster of points.
- Moment: the tether rail chart, the only place with rich marks.
- Signature: the filled weight (a point on the SGD path, where Figure 2 measures) and the open ring (a random point of the same norm, our probe). Every legend, table header and export field uses that same pair.

## Type pairing

- Superclarendon (macOS system face) for headings and the key figure, weight 400: h1 from 22 to 40 px, h2 from 22 to 32 px, h3 20 px, the key figure from 28 to 40 px, all in rem so they grow with enlarged text.
- Athelas (macOS system face) for text and tables, 16 px body, line height 1.55, tabular figures where the face supports them; numbers right-aligned in tables.
- Fallbacks: Rockwell, Georgia, serif for headings; Iowan Old Style, Georgia, serif for text. No web fonts, so nothing shifts after load.
- Weights 400 and 500 only. Sentence case labels, no tracked uppercase, no italic emphasis.

## Palette with contrast

One neutral ramp tinted a little warm, one brass accent. Every pair below is declared in `palette.json` and checked by `prt contrast` (32 of 32 pass).

| Role | Light | Dark | Contrast (light / dark) |
| --- | --- | --- | --- |
| Page | #f6f6f3 | #171613 | |
| Panel | #ffffff | #201f1b | |
| Primary text on page | #1d1c19 | #ecebe6 | 15.74 / 15.16 |
| Secondary text on page | #4b4840 | #c4c1b8 | 8.43 / 10.05 |
| Muted text on page | #5f5b52 | #a8a499 | 6.25 / 7.27 |
| Brass accent as text on page | #795b06 | #d4ab45 | 5.86 / 8.37 |
| Rail, tether and ratio-1 rule on panel | #858074 | #8a857a | 3.93 / 4.49 |
| Selected row band | #f3ecd9 | #332d1c | text 14.45 / 11.48 |

The accent appears on the open rings, the selected block and nothing else. Hairline borders are the text color at 10 percent opacity. The accent #795b06 was claimed in the design registry (`prt registry-claim`, PASS) before code.

## Spacing

4 px grid. Steps 4, 8, 12, 16, 24, 32, 40, 48. Page edges 16 to 32 px and panel padding 16 to 24 px, set in px with `clamp` so 200 and 250 percent text keep a usable measure on a phone. Section headings 40 above and 8 below, disclosures 8 apart. Radius 8 on controls, 12 on panels, 4 on chart bands.

## Layout archetype

Weighing-room split. First screen: left column holds the question, what the paper checked, our finding with its denominator and the cohort mean (C1, C2), the control result on the path (C5), scope and not run beside them (C12, C13), one saved example block and one action (Inspect a block). Right column holds the tether rail. Below: the paper half (aim and method in two sentences, with disclosures for the reproduction and the method detail), our half (one paragraph, with disclosures for the primary result in full, the other settings and the method), the block inspector (the one application view), and disclosures for validation and rerun, methods and limits, evidence files, sources and licenses. Every claim inside a disclosure sits under a heading that names its own setting. On phones everything stacks in reading order. Chrome repeats full-page screenshots past 16,384 px, so the collapsed page stays under that height at 250 percent text on a 390 px phone.

## Signature visualisation

The tether rail is the one measured chart. One row per held-out block (20 rows, blocks 3 to 22). The x axis is the ratio of CRAIG's error to the random control's mean error on a log scale, with a darker rule at 1 where CRAIG would be no better than random. Each row draws the filled weight at the on-path ratio and the open ring at the off-path ratio, joined by a tether whose length on the log axis is D. All tethers pointing left is the result. A toggle switches the control between the class-stratified random subsets and the paper's uniform ones. Labels, rows and marks are sized from the root font size and the measured width, redrawn when either changes; when the plot would be narrower than 14 label heights the rows take numeric labels under a "block" header, and tick labels thin out so they never touch. The chart sits in a named, focusable scroll region so it never widens the page.

## Control states

- Select (block, compare with): rest with a 1 px #858074 border, hover a surface step, focus a 3 px outline in the text color, disabled not used.
- Radio pair (control): the checked option gets the selected band and a brass ring mark; focus ring as above.
- Buttons (Inspect a block, Play all blocks, Reset, Download this record): dark ink fill with white text for the two primaries, outlined for the rest; hover is a surface step, press a 2 percent scale down; Play becomes Pause while playing.
- Loading: a status line with `aria-busy="true"`; error: a plain sentence and a Retry button; empty never occurs because the data always holds 20 blocks.

## Motion

One user-started playback steps the inspector through the 20 blocks, one every 900 ms, then stops. It pauses on a hidden tab and the Pause button. Under reduced motion the Play button is hidden and the chart already shows every block at once. Transitions are color and background only, 120 ms ease-out.

## Copy tone

Plain statements with denominators, setting named in every heading, limits beside the claim they limit. No hype, no exclamation marks, no trailing periods on labels. Headline and section numbers come from `claims.json` display values; per-block numbers in the inspector come from the validated block files through `build/project_data.py`, which asserts the validation passed and every input hash matches, and `build/check_projection.py` compares every projected field back.

## References used

1. Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (`skills/unslop/SKILL.md` and `references/signs.md`): weights 400 and 500, one accent used once or twice per screen, quiet chrome with one rich moment, sentence-case labels, the direction lines above.
2. CRAIG, Figure 2 (arXiv 1906.01827v3): the chart keeps Figure 2's quantity, the normalized gradient error relative to random subsets, and adds the off-path ring beside the on-path point it reports.
3. WCAG 2.2 contrast minimums (4.5:1 text, 3:1 large text and UI marks): the 32 declared pairs.
4. The package site starter (`src/base.css`): `.pair-list`, `.stack-grid` and named scroll regions so the 200 and 250 percent text views stack instead of squeezing.
5. A private frontend checklist: the 1.25 type scale and the list of default looks to avoid, which ruled out a cream page with a terracotta accent and a near-black page with a single acid accent.
