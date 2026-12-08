# UI-SPEC: proxy adjustment study site

## Audience and job
A causal inference or meta-learning researcher who knows adjustment sets. In under a minute they should learn what the paper's Table 1 showed for the Bernoulli prior, what we tested (whether the {Z1, Z2} advantage needs Z2 to be a proxy for U) and that our answer is inconclusive at our scale. Then they can open any replicate pair, read its numbers and receipts, set it beside the same pair under the other prior and export a note that a bundled checker accepts.

## Direction
- Product: a study page for one causal estimation experiment and the replicate pairs behind it.
- Character: exact, patient, marked up by hand.
- World: a causal diagram on a referee's desk, drawn in graphite with corrections in red pencil. The one red mark that matters is the U to Z2 edge, drawn in the paper's prior and struck out in our control.

## Type pairing
Baskerville for headings at weight 400 (system stack: Baskerville, "Baskerville Old Face", Georgia, serif). Seravek for text and controls (Seravek, "Gill Sans", "Trebuchet MS", sans-serif). Menlo for figures, run ids and hashes with tabular figures (Menlo, "SF Mono", Consolas, monospace). Sizes: 15, 17, 20, 26, 36 px on a 1.25 step. Weights 400 and 500 only.

## Palette and contrast
Light: paper #f6f3ec, raised #fffdf8, ink #23211c, muted ink #5b574d, hairline #23211c at 12% opacity, red pencil #b45454 (accent). Dark: paper #1a1916, raised #24221e, ink #ece8de, muted #b3ad9f, red pencil #e48c84. Every pair is declared in palette.json and checked by `prt contrast`: body text 4.5:1 or more, the accent is used for marks, lines and focus rings (3:1 or more) and for large text only.

## Spacing
4 px base; steps 4, 8, 12, 16, 24, 32, 48, 64. Cards use 24 px padding. Gaps inside a group are 8 to 12 px; between groups 32 to 48 px.

## Layout archetype
Adjustment-card split. First screen: left column holds the question, the paper's Table 1 result, our inconclusive contrast with its denominator, the no-proxy control result and one action ("Open pair bench"); right column holds the saved case, pair 1 under the paper's prior drawn on its causal diagram with both RMSE figures. Below: the paper half beside our half, each under a heading that names its setting. Then the pair bench (one application view) with the one measured chart. Then closed disclosures: extension, reproduction, methods and limits, evidence, sources and licenses. Uses `.stack-grid` and `.pair-list` from base.css so everything stacks at 200% and 250% text.

## Signature visualisation
The causal diagram card: five nodes (U dashed because it is unobserved, Z1, Z2, T, Y) with the five edges of Figure 2a. Nodes in the chosen adjustment set are ringed in graphite. Under the paper's prior the U to Z2 edge is a red pencil line; under the no-proxy prior it is struck out with a red cross. The card shows the pair's two RMSE figures and the gap.

## Measured chart
One dot chart: per-pair gap RMSE({Z1}) minus RMSE({Z1, Z2}) for both priors, 4 dots per row, the mean as a tick and the 95% t interval as a bar, a zero line, and the paper's 0.0018 gap as a thin red tick for scale. The selected pair's dots are ringed. A table with the same numbers sits under the chart for screen readers and copying.

## Control states
Buttons and radio chips: 44 px minimum height, 1 px hairline border, 6 px radius; hover darkens the border; focus shows a 2 px red pencil outline with 2 px offset; selected uses ink fill with paper text; disabled is not used. Loading shows a status line with `aria-busy`; the error box explains the failure and has a Retry button.

## Motion
One user-started step-through ("Step through pairs") that moves the selection over the 4 pairs, 900 ms per step, finite, pausable, stops when the tab is hidden. Under reduced motion the Play button is hidden and all pairs are reachable by the list. No other motion.

## Copy tone
Plain sentences with denominators. No hype, no exclamation marks, sentence case labels with no trailing periods. The result is called inconclusive wherever it appears; the partial rerun is always "2 of 16 cells".

## References and the decision each informed
- The paper's Figure 2a DAG (arXiv 2606.19361v1): node set and edges of the signature card.
- Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), signs.md: one accent used once or twice per screen, weights 400 and 500, no uppercase tracked labels, hairline borders.
- Pearl-style causal diagram conventions (dashed node for a latent variable): U drawn dashed.
- Referee's marked-up proof: red pencil for the one edit that the study is about, graphite for the rest.
