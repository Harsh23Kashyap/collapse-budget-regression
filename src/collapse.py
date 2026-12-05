"""Isotropic linear regression on recursively relabelled data (Dohmatob, Feng, Kempe, arXiv 2402.07712v2, Section 3)."""
import numpy as np

D, T0, T, SIGMA, SIGMA0 = 300, 600, 1000, 0.1, 0.2


def unit_w0(d, rng):
    # The paper does not state w0; a unit-norm random direction is used. OLS error does not depend on it.
    w = rng.standard_normal(d)
    return w / np.linalg.norm(w)


def fit(X, y, lam=0.0):
    if lam == 0.0:
        return np.linalg.lstsq(X, y, rcond=None)[0]
    n, d = X.shape
    return np.linalg.solve(X.T @ X / n + lam * np.eye(d), X.T @ y / n)


def fake_chain(w0, schedule, sigma0, rng):
    """Generation m relabels fresh N(0, I) inputs with the previous model plus N(0, sigma0^2) noise and refits OLS."""
    w = w0
    d = w0.shape[0]
    for size in schedule:
        X = rng.standard_normal((size, d))
        w = fit(X, X @ w + sigma0 * rng.standard_normal(size))
    return w


def downstream_error(w0, w_gen, n_train, sigma, lam, rng):
    """E_test = ||w_pred - w0||^2, exact for Sigma = I, so no test sample is drawn."""
    d = w0.shape[0]
    X = rng.standard_normal((n_train, d))
    w_pred = fit(X, X @ w_gen + sigma * rng.standard_normal(n_train), lam)
    return float(np.sum((w_pred - w0) ** 2))


def predicted_error(d, n_train, sigma, sigma0, schedule):
    """Finite-sample form of Theorem 4.1 (Lemma A.1), lambda = 0, extended term by term to unequal generation sizes."""
    return sigma**2 * d / (n_train - d - 1) + sum(sigma0**2 * d / (s - d - 1) for s in schedule)


def schedules(n, t0=T0):
    constant = [t0] * n
    growing = [t0 * m for m in range(1, n + 1)]
    equal_budget = [sum(growing) // n] * n if n else []
    return {"constant": constant, "growing": growing, "equal_budget": equal_budget}


def one_repeat(seed, schedule, d=D, n_train=T, sigma=SIGMA, sigma0=SIGMA0, lam=0.0):
    rng = np.random.default_rng(seed)
    w0 = unit_w0(d, rng)
    w_gen = fake_chain(w0, schedule, sigma0, rng)
    return downstream_error(w0, w_gen, n_train, sigma, lam, rng)
