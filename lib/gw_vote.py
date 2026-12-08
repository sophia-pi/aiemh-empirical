"""The best generalized weighted vote on three models, by a mixed-integer program
(Appendix C.6 of the paper), solved with HiGHS through SciPy.

A generalized weighted vote gives each label a an offset b_a and, for each model h and
output o, a weight s_h(o -> a) added to the score of label a when h outputs o. It returns
the label with the highest total score. A query counts as correct only when the correct
label has the strictly highest score, so a tie is an error.

Each model has five outputs (A-D and no-parse), so three models have 5^3 = 125 output
combinations. Queries with the same output combination and the same correct answer are
interchangeable, so the program works on the 125-by-4 table of counts (counts_table).

The program. For each output combination and each letter, a 0-or-1 variable says
whether the vote returns that letter; exactly one is 1. The returned letter must lead
every other letter by at least one point. To write this with linear constraints, every
weight and offset lies in [-L, L] (L = 100), so no score difference exceeds 8L, and the
constraint of a letter that is not returned is relaxed by 8L + 1. The objective is the
number of queries whose correct answer is not the returned letter. A vote returning
no-parse would always be wrong, so the program returns only A-D.
checks/check_gw_vote_bound.py shows that L = 10, 100, 1,000 and 10,000 give the same
optimum on every plotted group.

gw_vote_error() applies a solved vote to every query and counts its errors directly.
"""
from __future__ import annotations

import numpy as np
from scipy import sparse
from scipy.optimize import Bounds, LinearConstraint, milp

from .data import K

OUT = 5


def counts_table(pred3: np.ndarray, truth: np.ndarray) -> np.ndarray:
    """(125, K) counts of questions by the three models' outputs and the correct letter."""
    code = pred3[:, 0] * 25 + pred3[:, 1] * 5 + pred3[:, 2]
    return np.bincount(code * K + truth, minlength=125 * K).reshape(125, K)


def best_gw_vote(table: np.ndarray, L: float = 100.0, time_limit: float = 600):
    """alpha(G): the lowest error of a generalized weighted vote on three models, from the
    125-by-K counts table. Returns (error rate, weights W (3, 5, K), offsets b (K,))."""
    n = table.sum()
    pats = np.flatnonzero(table.sum(axis=1))
    nW, nb = 3 * OUT * K, K
    nv = nW + nb + len(pats) * K
    wi = lambda j, o, a: j * OUT * K + o * K + a
    bi = lambda a: nW + a
    zi = lambda i, a: nW + nb + i * K + a
    M = 1.0 + 8 * L                       # no score difference can exceed 8L
    rows, cols, vals, lo, hi = [], [], [], [], []
    r = 0
    for i, p in enumerate(pats):
        o = (p // 25, (p // 5) % 5, p % 5)
        rows += [r] * K; cols += [zi(i, a) for a in range(K)]; vals += [1.0] * K
        lo.append(1); hi.append(1); r += 1                       # exactly one letter chosen
        for a in range(K):
            for q in range(K):
                if q == a:
                    continue
                # if letter a is chosen: F_a - F_q >= 1, written F_a - F_q - M z >= 1 - M
                cs = [bi(a), bi(q)] + [wi(j, o[j], a) for j in range(3)] + \
                     [wi(j, o[j], q) for j in range(3)] + [zi(i, a)]
                vs = [1, -1] + [1] * 3 + [-1] * 3 + [-M]
                rows += [r] * len(cs); cols += cs; vals += vs
                lo.append(1 - M); hi.append(np.inf); r += 1
    A = sparse.csr_matrix((vals, (rows, cols)), shape=(r, nv))
    c = np.zeros(nv)
    for i, p in enumerate(pats):
        for a in range(K):
            c[zi(i, a)] = table[p].sum() - table[p, a]
    integ = np.zeros(nv); integ[nW + nb:] = 1
    bnd = Bounds(np.r_[-L * np.ones(nW + nb), np.zeros(len(pats) * K)],
                 np.r_[L * np.ones(nW + nb), np.ones(len(pats) * K)])
    res = milp(c, constraints=LinearConstraint(A, lo, hi), integrality=integ, bounds=bnd,
               options=dict(time_limit=time_limit, mip_rel_gap=0))
    assert res.status == 0, f"generalized weighted vote program: {res.message}"
    W = res.x[:nW].reshape(3, OUT, K)
    b = res.x[nW:nW + nb]
    return float(round(res.fun)) / n, W, b


def gw_vote_scores(W, b, pred3):
    """Per question: the generalized weighted vote's scores (n, K)."""
    return b[None, :] + sum(W[j][pred3[:, j]] for j in range(3))


def gw_vote_wrong(W, b, pred3, truth) -> np.ndarray:
    """Per question: True where the generalized weighted vote is wrong (ties count as wrong)."""
    F = gw_vote_scores(W, b, pred3)
    top = F.max(axis=1)
    ok = (F[np.arange(len(truth)), truth] >= top - 1e-9) & \
         ((F >= top[:, None] - 1e-9).sum(axis=1) == 1)
    return ~ok


def gw_vote_error(W, b, pred3, truth) -> float:
    return float(gw_vote_wrong(W, b, pred3, truth).mean())
