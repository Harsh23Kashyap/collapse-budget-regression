# Unslop review

Signs from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), applied to the screenshots of the first QA pass that passed (qa/screenshots/desktop-home.png and a crop of qa/screenshots/phone-text-250.png; 2 of 3 allowed screenshots opened, plus that crop).

## Surfaces and color

- No gradients, glows, blobs or glass. One paper surface and one raised surface with a hairline. Pass.
- One accent (olive #54720c). It marks the growing schedule only: rungs 1 to 5 of the ladder, the filled dots in the strip, the headline figure, the selected seed and the two actions. Pass.

## Type

- Headings at weight 600, body 400; no uppercase tracked labels; figures in one mono face with tabular numbers. Pass.
- Legend text hyphenated "genera-tions" at desktop width. Fixed: the legend no longer hyphenates and its label is shorter ("growing, fewer samples than the equal split").

## Icons, spacing, copy, components

- No icons or emoji. Spacing from the 4px scale. No exclamation marks or hype; buttons have no trailing periods. Pass.
- One chart, two series, muted grid, mono tick labels, one highlight band for the selected seed. Pass.

## Template look

- The "Saved results loaded" status line under the masthead reads as template chrome. Kept, at 13px muted, because it is the live region that announces loading and errors; hiding it caused the 200% text check to fail and removing it would drop the loading state.
- The page is specific to this paper: the ladder is drawn from the two schedules, and the headline names the budget question.

## Enlarged text

- Phone at 250%: headings and body reflow into one column and read cleanly in the crop (question, What the paper showed). The full-page capture is 24,769 px tall and was not read end to end; the QA overflow and narrow-column checks passed for it.
- Tablet at 200%: not opened as an image (screenshot limit); QA overflow and narrow-column checks passed.

## Result

2 fixes made (legend hyphenation, legend label), 1 sign kept with a reason (status line). QA rerun after the fixes.
