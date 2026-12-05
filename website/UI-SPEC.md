# UI spec: model collapse in regression, growing against equal synthetic budgets

## Audience and job

A reader who knows linear regression and wants two things in under a minute: what Dohmatob, Feng and Kempe showed about training on generations of synthetic data, and what happens to the Remark's growing schedule when the equal split gets the same 33,000 samples. The page's one job is to let that reader pick an evaluation seed, see its three test errors, compare it with another seed or with the 20-seed mean, and export the comparison.

## Visual direction from the research object

The object is a chain of copies: each generation's label faker is fitted on samples labelled by the previous one, so error is passed down and added to at every step. The page is drawn as a copy-generation sheet, the kind of log a print shop keeps when it copies a copy: ten numbered rungs, one per generation, each rung a bar whose length is the number of samples that generation's faker was fitted on. The growing schedule (600 m) sits above the equal split (3,300). Rungs where growing spends fewer samples than the equal split (generations one to five) carry the olive accent, because those are the rungs where most of its extra error enters: each generation adds sigma0^2 d / (T_m - d - 1), which is largest when T_m is small.

Olive (#54720c) reads as the ink of a late copy. It is the only saturated color. The equal split is drawn in a cool graphite (#3e4450) so the two series never depend on hue alone: growing bars are solid, equal-split bars are outlined, and the strip chart uses filled against open dots.

## Type pairing

- Headings and body: Iowan Old Style (fallback Palatino, Georgia, serif). A book face fits a theory paper read on paper.
- Labels, control text and legend: Avenir Next Condensed (fallback Avenir Next, Helvetica Neue, sans-serif), sentence case, normal tracking.
- Seeds and figures: SF Mono (fallback Menlo, ui-monospace), tabular figures.
- Weights 400 and 600 only. Sizes from a 1.25 scale on a 16px base: 13, 16, 20, 25, 32, 40.

## Palette with contrast

Declared in `palette.json` and checked by `prt contrast` (22 of 22 pairs pass). Light: paper #f3f4ee, surface #e8eadf, text #22261d (13.93:1), muted #4c5243 (7.32:1), accent #54720c (5.01:1 on paper, 4.56:1 on surface), rules #7c836c (3.57:1). Dark: #1b1e17, surface #262a20, text #e6e8df, muted #b5baa8, accent #a9c766, rules #7f8771. The dark scheme follows `prefers-color-scheme`.

## Spacing

4px base; steps 8, 16, 24, 32, 48, 64. Sections are 48px apart, items inside a group 8 or 16px apart. One radius (4px) on controls and panels; no shadows.

## Layout archetype

First screen: a two-column split at 1100px and up, stacked below. Left column: question, what the paper showed, our finding with its denominator, the control, one action link to the seed bench. Right column: the saved example, seed 100, drawn as its two generation ladders with its three errors under them.

Then the paper half beside our half under headings that name their own setting (paper: constant 600 per generation, Figure 1; ours: 33,000 samples over 10 generations). Then the seed bench: seed list, evidence sheet, compare picker, the one measured chart (a 20-seed paired strip of growing and equal-split errors), a finite walk-through and the export. Closed disclosures for methods, limits, checks, and sources and licenses close the page.

## Signature visualisation

The generation ladder (inline SVG, drawn from `data.json` schedules, no numbers inside the SVG beyond the axis ends 600 and 3,300 that the copy names). It appears once, on the first screen, for the saved seed.

## Control states

Seed buttons: rest (outlined), hover (surface step), focus (2px accent outline, 2px offset), pressed (`aria-pressed="true"`, solid accent with paper text). The compare picker is a native `select`. Buttons are at least 44px tall. Disabled is not used; every control always does something.

## Motion

One finite walk-through steps through the 20 seeds at 700 ms each, started only by the visitor, pausable, and paused when the tab is hidden. Under reduced motion the Play button is hidden and the bench shows the last state at once. No other animation.

## Copy tone

Plain and specific, numbers with denominators, every number taken from `claims.json` or, for per-seed values, projected from `results/extension-run-1/per_seed.json` after the validator passed. No exclamation marks, no hype, no sign-off.

## References used and the decision each informed

1. The paper's own Figure 1 (arXiv 2402.07712v2): error against generation n on one axis; informed keeping generation count as the ladder's vertical order.
2. Print-shop copy logs and carbon-copy ledgers: informed the numbered rungs and the ruled sheet look in place of cards.
3. Edward Tufte's dot strips in "The Visual Display of Quantitative Information": informed the one measured chart as paired dots per seed on a shared axis rather than bars.
4. Unslop signs by Damir Sokolovsky (CC BY 4.0, commit 620163e): informed the quiet chrome, one accent, sentence-case labels and no glows.
