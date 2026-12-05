# Paper selection


## Candidate 1: Model Collapse Demystified: The Case of Regression

- Venue and year: NeurIPS 2024 (poster, per OpenReview https://openreview.net/forum?id=bioHNTRnQk); arXiv 2402.07712, v1 2024-02-12, v2 2024-04-30.
- Authors: Elvis Dohmatob, Yunzhen Feng, Julia Kempe. Kempe is last author. Affiliations in the arXiv v2 source (main.tex): Center for Data Science, New York University; Courant Institute, New York University; Meta FAIR. Authorship confirmed on the arXiv API record and on her homepage publication list.
- Open access: https://arxiv.org/abs/2402.07712v2 (arXiv license: nonexclusive-distrib 1.0, so the paper text is not redistributable; cite and link only). OpenReview lists CC BY 4.0 for the NeurIPS version.
- Code: no official code release found. The arXiv page, the paper source and one web search (2026-12-01) show no repository. There is no LICENSE file to read because there is no code. The experiment is reimplemented from the paper's equations with numpy (pip), which needs no third-party code.
- Data: synthetic Gaussian data generated from the paper's stated model (Section 3, Eq. data distribution and fake data chain). No dataset license applies. The MNIST kernel experiment (Section 6.2) is not part of the reproduction.
- Feasibility gate:
  - Authorship: pass (last author, NYU affiliation in the paper).
  - Access: pass (arXiv v2 PDF and LaTeX source downloaded).
  - Artifact: pass with a caveat. No released code; the mechanism is short (OLS and ridge on Gaussian data) and is reimplemented. Evidence label for any result will be "separately implemented local validation", not a replay of released code.
  - Data: pass (synthetic, generated locally).
  - Compute fit: pass. Figure 1 uses d = 300, T0 = 600, T up to 10,000, 10 repeats, test set of 100,000 points. Each fit is a 300 by 300 solve; the full figure is expected to run in minutes on a CPU (an expectation, not yet timed).
  - Scale: pass. The effect (test error rising by about n times sigma0 squared times phi0 / (1 - phi0) per generation) is a closed form that holds at d = 300 and can be checked at smaller d.
  - Avoids compile-from-source toolchains and wall-clock timing studies: yes.
- Substance scores:
  - Scientific value (30): 22. Gives exact test-error formulas for training on recursively generated data; Theorem 4.1 is a clean, checkable statement.
  - Centrality (25): 18. One of her model collapse papers (with "A Tale of Tails" and "Strong Model Collapse"); collapse is a recurring theme in her 2024 and 2025 list, though her page says her focus is moving to representation learning and world modeling.
  - Headroom (20): 13. The paper restricts to Gaussian inputs, equal T0 across generations and training only on the last generation (core.tex, Remark after Theorem 4.1); varying these leaves room for a small follow-up.
  - Scale invariance (15): 14. The prediction is analytic in d, T, T0, n; a toy scale shows the same effect.
  - Application and fit (10): 7. CPU, numpy, minutes; fits the 2 hour package budget.
  - Total: 74 / 100.

## Candidate 2: Strong Model Collapse

- Venue and year: ICLR 2025 Spotlight (homepage list); arXiv 2410.04840 (v2 on the arXiv API, checked 2026-12-01).
- Authors: Elvis Dohmatob, Yunzhen Feng, Arjun Subramonian, Julia Kempe (arXiv API record). Kempe is last author. Affiliations not checked in this stage.
- Code, data, licenses, gate and scores: not evaluated. Candidate 1 passed the gate first, and the speed-first rule says to stop there.

## Chosen paper

Chosen paper: Model Collapse Demystified: The Case of Regression (arXiv 2402.07712v2), Dohmatob, Feng, Kempe, NeurIPS 2024.

Why it won: it was the first candidate to pass the gate. Its primary result (Figure 1, Theorem 4.1: test error of OLS trained on n-fold synthetic data in isotropic regression) runs from synthetic data with numpy on a CPU, and the paper states the exact formula to compare against. The main caveat is that there is no released code, so the run is a separate implementation from the paper's equations.
