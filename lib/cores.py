"""The largest hard core of a group of models (Definition "Hard core" in Section 4 of
the paper), as an exact linear program solved with HiGHS through SciPy (Appendix C.6).

A hard core is a weighting of the queries together with a randomized alternative key:
on each query, the correct label moves to a different label with probability equal to
the weight of the query. The alternative key must leave unchanged, for every model in
the group, how often each of its outputs occurs with each label, and it must leave the
frequency of each label unchanged. The mass of the hard core is the average weight.
No-parse is a fifth label (K = 5 in the paper). No query has it as the correct answer,
so these constraints never let the alternative key assign it, and the program needs
only the four letters as labels and the five outputs per model.

largest_hard_core() solves the program. verify_hard_core() rechecks every constraint of
a solution with plain numpy, independently of the solver.
"""
from __future__ import annotations

import numpy as np
from scipy import sparse
from scipy.optimize import linprog

from .data import NOPARSE


def to_core_input(pred_G: np.ndarray) -> np.ndarray:
    """Answer codes 0-4 (4 = no-parse) to the convention of this module (-1 = no-parse)."""
    p = pred_G.copy()
    p[p == NOPARSE] = -1
    return p


def _solve(c_obj, A_ub, b_ub, A_eq, b_eq, bounds):
    res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds,
                  method="highs")
    if not res.success:
        raise RuntimeError(f"LP failed: {res.message}")
    return res


def largest_hard_core(pred_G: np.ndarray, truth: np.ndarray, K: int) -> dict:
    """The largest hard core of the group with answers pred_G.

    pred_G is (n, g) with entries -1 (no-parse) or 0..K-1; truth is (n,) in 0..K-1.
    Variables: omega[i, r] >= 0, the probability that the label of query i moves to
    label r; omega[i, truth[i]] is fixed at zero. The weight of query i is
    w_i = sum_r omega[i, r] <= 1. Equalities, one for each model, output o and label s
    (over the queries where the model outputs o): the weight leaving label s equals the
    probability arriving at label s. Plus the same equalities over all queries, which
    keep the frequency of each label. Maximize the mean of the w_i.
    Returns dict(beta = the mass of the hard core, omega (n, K), w (n,))."""
    n, g = pred_G.shape
    n_out = K + 1
    a_idx = pred_G + 1                                   # 0..K (0 = no-parse)
    nv = n * K                                           # omega, flattened i*K + r
    all_r = np.arange(K)

    rows, cols, vals = [], [], []
    # row sums: sum_r omega[i, r] <= 1  (the pinned column is zero, harmless)
    rs_rows = np.repeat(np.arange(n), K)
    rs_cols = (np.arange(n)[:, None] * K + all_r[None, :]).ravel()
    rows += rs_rows.tolist(); cols += rs_cols.tolist(); vals += [1.0] * (n * K)
    rhs_ub = [1.0] * n
    r_ub = n
    A_ub = sparse.coo_matrix((vals, (rows, cols)), shape=(r_ub, nv)).tocsr()

    # equalities: one set per model and output, then one set over all queries (label frequencies)
    e_rows, e_cols, e_vals = [], [], []
    r_eq = 0
    fibers = [(j, o) for j in range(g) for o in range(n_out)] + [(None, None)]
    for j, o in fibers:
        fib = np.arange(n) if j is None else np.flatnonzero(a_idx[:, j] == o)
        if len(fib) == 0:
            continue
        y_fib = truth[fib]
        for s in range(K):
            src = fib[y_fib == s]                        # weight leaving label s
            # +1 on every omega[i, r] of the leaving questions (w_i expanded) ...
            pc = (src[:, None] * K + all_r[None, :]).ravel()
            # ... and -1 on omega[i, s] of every fiber question (arriving probability).
            mc = fib * K + s
            e_rows += [r_eq] * (len(pc) + len(mc))
            e_cols += pc.tolist() + mc.tolist()
            e_vals += [1.0] * len(pc) + [-1.0] * len(mc)
            r_eq += 1
    A_eq = sparse.coo_matrix((e_vals, (e_rows, e_cols)), shape=(r_eq, nv)).tocsr()

    c_obj = np.full(nv, -1.0)                            # maximize the total weight
    bounds = [(0.0, 0.0) if r == truth[i] else (0.0, None)
              for i in range(n) for r in all_r]
    res = _solve(c_obj, A_ub, np.array(rhs_ub), A_eq, np.zeros(r_eq), bounds)
    omega = np.clip(res.x.reshape(n, K), 0, None)
    omega[np.arange(n), truth] = 0.0
    w = np.minimum(omega.sum(axis=1), 1.0)
    return dict(beta=float(-res.fun) / n, omega=omega, w=w)


def verify_hard_core(omega: np.ndarray, pred_G: np.ndarray, truth: np.ndarray,
                           K: int, tol: float = 1e-6) -> None:
    """Recompute every constraint of the hard core from omega with plain numpy."""
    n, g = pred_G.shape
    a_idx = pred_G + 1
    assert (omega >= -tol).all()
    assert (omega[np.arange(n), truth] <= tol).all(), "weight on the unchanged label"
    w = omega.sum(axis=1)
    assert (w <= 1 + tol).all(), "a question changes with probability above one"
    for j in list(range(g)) + [None]:
        for o in range(K + 1):
            fib = np.arange(n) if j is None else np.flatnonzero(a_idx[:, j] == o)
            if len(fib) == 0:
                continue
            for s in range(K):
                leave = w[fib[truth[fib] == s]].sum()
                arrive = omega[fib, s].sum()
                assert abs(leave - arrive) <= tol * n, \
                    f"member {j} output {o} label {s}: {leave} vs {arrive}"
            if j is None:
                break                                     # label rows need one pass
