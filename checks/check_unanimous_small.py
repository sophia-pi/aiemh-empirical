"""Check the unanimous-correction search against checking every group, on small sets of
models (Appendix C.3).

lib/unanimous.py finds the best group at every budget by a search that skips groups it
can prove cannot improve the frontier. Here the errors of every possible group (each
default d and each panel S of at least two other models) are counted directly from the
rule, on sets of models small enough to list every group: two random sets of 11 models
from each market (seed 0). The two frontiers must agree at every budget.

Run from the repo root:  python checks/check_unanimous_small.py
"""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import data as D                                  # noqa: E402
from lib.frontiers import step_at                          # noqa: E402
from lib.unanimous import frontier                         # noqa: E402


def envelope(costs, errors):
    """Indices of the frontier of (price, errors) points: sorted by price, each with
    fewer errors than every cheaper point."""
    costs, errors = np.asarray(costs), np.asarray(errors)
    keep, best = [], np.inf
    for i in np.lexsort((np.arange(len(costs)), errors, costs)):
        if errors[i] < best:
            keep.append(int(i))
            best = errors[i]
    return keep


def brute_force(mk, subset):
    """The errors of every group on the set of models, counted from the rule; returns the
    frontier."""
    pred, truth = mk["pred"][:, subset], mk["truth"]
    costs = mk["costs"][subset]
    bmax = costs.max()
    m = len(subset)
    pts = [(int(costs[d]), int(((pred[:, d] != truth)).sum())) for d in range(m)]
    for d in range(m):
        others = [h for h in range(m) if h != d]
        for size in range(2, m):
            for S_ in itertools.combinations(others, size):
                cost = costs[d] + costs[list(S_)].sum()
                if cost > bmax:
                    continue
                pp = pred[:, list(S_)]
                agree = (pp == pp[:, :1]).all(axis=1)       # no-parse is an answer too
                out = np.where(agree, pp[:, 0], pred[:, d])
                pts.append((int(cost), int((out != truth).sum())))
    keep = envelope([p[0] for p in pts], [p[1] for p in pts])
    return [pts[i] for i in keep]


def main():
    rng = np.random.default_rng(0)
    menus = []
    for day in D.DAYS:
        m = len(D.load_market(day)["models"])
        menus += [(day, sorted(rng.choice(m, 11, replace=False).tolist())) for _ in range(2)]
    ok = True
    for day, subset in menus:
        mk = D.load_market(day)
        bf = brute_force(mk, subset)
        ours = frontier(day, procs=4, log=lambda s: None, subset=subset)
        oc, oe = [r["cost_units"] for r in ours], [r["errors"] for r in ours]
        bc, be = zip(*bf)
        budgets = np.array(sorted(set(oc) | set(bc)))
        bad = int((step_at(oc, oe, budgets) != step_at(bc, be, budgets)).sum())
        print(f"{day}, {len(subset)} models: {bad} of {len(budgets)} budgets disagree")
        ok &= bad == 0
    print("OK" if ok else "DISAGREEMENT FOUND")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
