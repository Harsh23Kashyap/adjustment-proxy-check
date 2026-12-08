# Unslop review

Source of the signs: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (references/signs.md). Screens reviewed as images after QA: the desktop home page (top 2600 px), the phone page at 250% text and the tablet page at 200% text.

## Signs found and fixed
- Chart labels rendered at about twice the body size because the SVG scaled to the full column width. Fixed: the chart is capped at 46rem wide, so its 13 px labels stay near body size.
- Automatic hyphenation split words such as "diagram" and "paper's" across lines in body text. Fixed: hyphenation is manual for paragraphs, list items and definitions.
- At 250% text the page padding took 120 px of a 390 px phone width and squeezed the headline (found by QA). Fixed: padding uses pixels with a clamp, so it does not grow with text size.
- The "Saved results loaded" status line stayed on screen after loading. Fixed: it is hidden once data is ready.

## Signs checked and not present
- Surfaces and color: no gradients, glows or blobs; one neutral paper surface and one raised surface with a hairline; the red pencil accent appears on the U to Z2 edge, the finding rule, the selected chart dot and the paper's gap tick.
- Type: headings at weight 400, body at 400 and 500, no uppercase tracked labels, tabular mono figures in one format (4 decimals).
- Icons: none; no emoji.
- Spacing: steps on a 4 px scale; one padding for every card.
- Copy: no greetings, exclamation marks or hype; labels and buttons carry no trailing periods; every number comes from claims.json.
- Components: one chart, one series style with a single highlight; chips use a 6 px radius, not full pills; no badges.
- Hero: an asymmetric split (question and result left, the saved case on its causal diagram right), one action.

## Result
QA runs: the first run failed 4 of 40 checks (narrow text at 200% and 250%, layout shift in both Lighthouse runs); the run after those fixes and the two runs after the chart and copy fixes each passed 40 of 40 (qa/qa-report.json). Earlier reports are kept in qa/history/.

## Copy pass
/humanizer scan of the site copy: two figurative verbs replaced ("carries no weight" and "drives the outcome Y"); no other tells found.
