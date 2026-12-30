# Unslop review: study-028 site

Method: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (`skills/unslop/SKILL.md`, `references/signs.md`). Screenshots were opened as images three times, each one named below. Everything else was checked by the QA runner or by measuring the DOM.

## Direction

- Product: an independent check of where CRAIG's gradient approximation was measured, with each held-out block open for inspection.
- Character: exact, weighed, plain.
- World: a weights and measures office: brass weights, a balance rail, calibration slips.
- Moment: the tether rail, the only place with rich marks.
- Signature: the filled weight (a point on the SGD path) and the open brass ring (a random point of the same norms), used in the chart, the legend, the saved example and the table labels.

## Audit and fixes

Look 1, `qa/screenshots/desktop-home.png` from QA run 1 (1440 px wide, full page):

- Evidence labels drawn as bordered chips after every claim, repeated 13 times: changed to muted text in parentheses.
- Third table column headed "No second block" with empty cells: the column is now hidden until a second block is chosen.
- Numeric column headers left-aligned over right-aligned figures: headers now align right with their figures.
- Disclosure rows showed no marker because the summary was a flex box: the default marker is back, tinted muted.
- First screen out of balance, with the chart column ending far above the text column: chart rows went from 22 viewBox units to 2.4 label heights (31 px at 100 percent text).
- Not found: gradients, glows, emoji, uppercase tracked labels, pills, sparkles, exclamation marks, weights above 500.

Look 2, `qa/screenshots/tablet-text-200.png` from QA run 2 (768 px wide, 19,322 px tall):

- The bottom 2,938 px repeated the top of the page. Chrome stops drawing full-page screenshots at 16,384 px and repeats from the top: the 400 pixel rows starting at row 16,384 match the first 400 rows exactly. The phone 250 percent screenshot was 43,999 px tall and repeated at rows 16,384 and 32,768.
- Fix: the reproduction details, secondary settings, method, validation, limits, evidence and sources moved into disclosures, as the package standard lists them; copy was shortened; body text went from 18 to 16 px; page and panel padding moved to px so enlarged text keeps a usable measure. Each claim keeps a heading that names its own setting inside its disclosure.
- The chart now sizes its labels, rows and marks from the root font size and its measured width, and switches to a compact layout with numeric row labels when the plot would be narrower than 14 label heights.

Look 3, one image tiling the phone 250 percent and tablet 200 percent screenshots from QA run 3 (heights 15,123 and 8,231 px, both under 16,384, no repeats):

- The "block" header over the compact chart's row labels was clipped at the left edge: it now starts at x = 0 (measured: 0 to 74 px inside a 324 px chart).
- The radio buttons shrank inside their flex labels: they no longer shrink (measured: 45 px at 250 percent text).
- At 250 percent text on a 390 px phone the block table is wider than the screen and scrolls sideways inside its named region, as the site starter intends for tables; the page itself does not scroll sideways (QA check passes).
- Words in large headings hyphenate at 250 percent ("gradi-ent", "exten-sion"). Kept: the alternative is text wider than the screen.

Final QA run (run 4, after the last two fixes): 40 of 40 checks pass, including both enlarged-text overflow and squeeze checks, axe in light, dark, default and expanded states, and Lighthouse on localhost (performance 100, accessibility 100, CLS 0 mobile and 0.024 desktop). Page heights measured in the same browser after run 4: phone 250 percent 15,185 px, tablet 200 percent 8,231 px.

## Checklist

- Direction written and followed: yes.
- Spacing on the 4 px scale, equal things equal: yes; rem steps are multiples of 4 px at 16 px root.
- One warm neutral ramp, three text roles, one accent with contrast: yes (32 of 32 declared pairs pass).
- No hue gradients, gradient text, glows or color blobs: none.
- No emoji, one mark set (two SVG circles): yes.
- Weights 400 and 500, no uppercase tracked labels, no italic emphasis, no negative tracking: yes.
- No exclamation marks, no trailing periods on labels or buttons, no greeting headline, no unverified claims: yes; every headline number comes from `claims.json`.
- Tabular figures, one number format (three decimals for ratios and D): yes.
- Nested radii: panels 12, controls 8, bands 4.
- One easing curve (120 ms ease-out on color only), no looping motion; playback is user-started, finite and pauses on hidden tabs.
- Template check: the headline names CRAIG, its Figure 2 and the training path, and the chart could only belong to this study.

## Copy pass

The site copy went through the /humanizer rules for documentation (critical and high tables, documentation patterns). Edits: a "not a reversal" construction became a plain statement, the method paragraph was split so its detail sits in a disclosure, and the inspector instructions were cut to one line. Claim texts are unchanged from `claims.json`.

## Not checked

- No screen reader session (VoiceOver or NVDA) and no usability test with people.
- The tablet 200 percent view after run 3 was seen only in the tiled image; after run 4 it was checked by the QA rules and by DOM measurement, not opened again.


## Fresh review, December 30, 2026

The current screenshots in `qa/screenshots/` were captured from the local published build. The set covers desktop light and dark, expanded disclosures, tablet, phone, enlarged text, four application states and the 404 page. The fresh run passed 39 of 39 checks. It exercised block selection, comparison, both controls, the method disclosure, reduced-motion behavior, playback, JSON export and keyboard focus. No browser console problems were recorded.

Axe found no violations in the checked views. It marked 24 SVG text nodes as incomplete for automatic color-contrast review because the SVG has no explicit background. Those labels use the chart's declared muted and secondary text colors on a solid chart panel, with selected rows using the declared selected-row fill. The palette pairs pass the repository's contrast check. A spoken VoiceOver/NVDA session and a user usability study have not been run.

The footer uses the intended author credit. Research and required third-party attributions remain in their appropriate notices.
