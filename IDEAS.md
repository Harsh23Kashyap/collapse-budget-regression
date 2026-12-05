# Ideas

## Candidates

1. Budget-matched allocation (chosen). Compare the Remark's growing schedule T_m = m T0 with an equal split of the same total budget, at n = 10. Mechanism: convexity of d / (T_m - d - 1).
2. Accumulated data. Train the downstream model on the union of all generations instead of only the last one, and measure whether the error stays bounded in n. Section 7 names this as a possibility without testing it.
3. Harmonic approximation check. Measure how far the Remark's "(1 + 1/2 + ... ) E_test(w_0)" approximation sits from the term-by-term finite-sample sum at phi0 = 0.5, where the dropped 1 / (1 - phi0) factor is 2. This is folded into candidate 1 as a secondary measure.

## Novelty check

Not searched (quick depth). The closest work met in the reading is the paper itself: the Remark after Theorem 4.1 (arXiv 2402.07712v2, Section 4.1), which states the growing-schedule result but does not hold the total budget fixed. Candidate 2 is close to the paper's Section 7 remark and may already be covered by later work; that was not checked.

## Chosen hypothesis

At d = 300, T0 = 600, sigma = 0.1, sigma0 = 0.2, T = 1000, lambda = 0 and n = 10, the downstream test error after the growing schedule (T_m = 600 m, total 33,000 synthetic samples) is about 2.0 times the error after an equal split of the same 33,000 samples (T_m = 3,300 each). The mechanism is that each generation adds sigma0^2 d / (T_m - d - 1) to the error, a convex function of T_m, so for a fixed total the sum is smallest when the T_m are equal (Jensen's inequality). Predicted values: 0.0898 for growing, 0.0443 for equal split, ratio 2.03. The outcomes can be told apart: a ratio near 2 supports the mechanism, a ratio near 1 says allocation does not matter, and a ratio below 1 contradicts it. A mechanism check compares each arm's measured error with its term-by-term prediction.
