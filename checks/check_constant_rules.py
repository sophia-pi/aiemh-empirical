"""What the zero-price constant rules change (Section 6.1 of the paper).

Every market contains the four constant rules at price zero (lib/data.py). This check
recomputes each frontier on the commercial models alone and compares it with the
frontier of the full market, at every budget level of either.

It must find, in every market:
  - the same single-model frontier;
  - the same largest arbitrage gap for unanimous correction and for both routers.
It reports the largest change of each frontier at any budget, in percentage points.

Run from the repo root (a few minutes on 16 processes):
    python checks/check_constant_rules.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import data as D                                              # noqa: E402
from lib.frontiers import router_frontier, single_frontier, step_at    # noqa: E402
from lib.unanimous import frontier                                     # noqa: E402


def commercial_only(mk):
    """The market without the constant rules."""
    keep = mk["commercial"]
    return dict(mk, pred=mk["pred"][:, keep], costs=mk["costs"][keep], models=mk["models"][keep],
                wrong=mk["wrong"][:, keep], err=mk["err"][keep], commercial=keep[keep])


def main():
    ok = True
    for day in D.DAYS:
        mk = D.load_market(day)
        paid = commercial_only(mk)
        full = json.loads((D.TABLES / "frontiers" / f"unanimous_{day}.json").read_text())
        alone = frontier(day, log=lambda s: None, subset=list(range(mk["n_commercial"])))
        fc, fe = [r["cost_units"] for r in full], [r["errors"] for r in full]
        ac, ae = [r["cost_units"] for r in alone], [r["errors"] for r in alone]
        budgets = np.union1d(D.budget_grid(mk, fc), D.budget_grid(paid, ac))
        single = single_frontier(mk, budgets)
        same_single = bool(np.array_equal(single, single_frontier(paid, budgets)))
        rows = [("unanimous correction", step_at(fc, fe, budgets) / mk["n"], step_at(ac, ae, budgets) / mk["n"]),
                ("router by supercategory", router_frontier(mk, budgets, mk["cats"]),
                 router_frontier(paid, budgets, mk["cats"])),
                ("router by subject", router_frontier(mk, budgets, mk["subjects"]),
                 router_frontier(paid, budgets, mk["subjects"]))]
        print(f"{day}: single-model frontier {'unchanged' if same_single else 'CHANGED'}")
        ok &= same_single
        for name, with_c, without_c in rows:
            assert (with_c <= without_c + 1e-12).all()      # a larger market cannot do worse
            gap_with, gap_without = 100 * (single - with_c).max(), 100 * (single - without_c).max()
            same = abs(gap_with - gap_without) < 1e-9
            ok &= same
            print(f"    {name}: largest gap {gap_without:.3f} without and {gap_with:.3f} with the constant "
                  f"rules ({'same' if same else 'DIFFERENT'}); largest change of the frontier at any "
                  f"budget {100 * (without_c - with_c).max():.3f}; budgets changed "
                  f"{int((without_c - with_c > 1e-12).sum())} of {len(budgets)}", flush=True)
    print("OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
