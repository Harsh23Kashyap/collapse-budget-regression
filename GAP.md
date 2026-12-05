# Gap

## Demonstrated

Theorem 4.1 of arXiv 2402.07712v2 gives the test error of OLS trained on data from the n-th generation of a chain of OLS label fakers: sigma^2 phi / (1 - phi) + n sigma0^2 phi0 / (1 - phi0), with phi = d / T and phi0 = d / T0. It assumes Gaussian inputs with Sigma = I, a linear ground truth, T0 >= d + 2 and T >= d + 2, lambda = 0, the same T0 and sigma0 in every generation, and a downstream model trained only on the last generation. Figure 1 checks it on synthetic data (d = 300, T0 = 600, sigma = 0.1, sigma0 = 0.2, 10 repeats). The Remark after the theorem states, without a figure, that a growing schedule T_m = m T gives error near log n times the clean error.

## Reproducible here

All of it at the Figure 1 scale. The data are synthetic and each fit is a 300-column least-squares solve, so a 10-generation chain runs in under a second on a laptop CPU (expected; timed in the baseline). No code is released, so the run is a separate implementation.

## Weakness

The Remark compares the growing schedule T_m = m T0 against the constant schedule T_m = T0. Those two use different total amounts of synthetic data: for n = 10 the growing schedule uses 55 T0 samples against 10 T0. The Remark therefore mixes two effects, a larger budget and a different allocation of it, and does not say which one keeps collapse at bay. The per-generation term d / (T_m - d - 1) is convex in T_m, which suggests that at a fixed total budget an equal split beats a growing one. The paper does not test this, and its harmonic-sum approximation also drops the 1 / (1 - phi0) factor, which is 2 at phi0 = 0.5.

## Prior work

Read in this package: the paper's own Remark (Section 4.1) and Section 7, which says training on intermediate generations "could in principle" avoid collapse at a larger data budget. Not searched at quick depth: later work on accumulating rather than replacing data across generations, and any work on budget allocation across generations.

## Outcomes

- Useful: at matched total budget, the growing schedule's error at n = 10 is clearly above the equal-split error (ratio with a 95% interval above 1.25), and both arms match the term-by-term formula. This would show that the Remark's gain comes from the extra budget, not from growing the generator data.
- Tie: the ratio's 95% interval sits inside 0.9 to 1.1, meaning allocation does not matter at this scale.
- Failure: the equal split is worse (interval below 1), or either arm misses the formula by more than 10%, which would mean the term-by-term extension of Theorem 4.1 is wrong here.
