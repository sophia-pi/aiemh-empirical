"""Step 3. Error concentration (Section 6.3, Appendices C.5 and D.2 of the paper).

For each market, the group G is the eight most accurate models in the market. The
figure shows their errors, one row per model and one column per query, with the queries
on which at least one of them errs first. It marks three quantities:
  - the error spread Pr(E_cup): the fraction of queries on which at least one of the
    eight errs (dashed line);
  - the theoretical bound of the theorem "Error concentration" (Section 3), at a budget B
    equal to the combined price of the eight models (green dotted line):
        2 R(B) - Pr(E_cap) + sum over h in G of delta_h(B) + (k - 2) Delta_UC(B)
      = sum over h in G of p_h - (k - 2) R_UC(B) - Pr(E_cap),       with k = 8,
    where R(B) is the lowest error of a model affordable at B, R_UC(B) the lowest error
    of a unanimous correction affordable at B (from the search up to this budget,
    scripts/compute_frontiers.py --up-to-top8-price), and Pr(E_cap) the fraction of
    queries on which all eight err;
  - the error spread the eight models would have if they kept their error rates but
    erred independently, 1 - product over h in G of (1 - p_h) (Proposition "Independent
    errors", Appendix C.5; gray dotted line).
The script also computes u(G), the lowest error of a unanimous correction within the
eight models, by trying all 8 x 120 = 960 choices of a default and at least two other
models on the panel, and checks that R_UC(B) = u(G): the best unanimous correction at this
budget uses only models among the eight.

Figures (figures/error_concentration/): error_concentration_<market>, the figure "Error
concentration" of Section 6.3 for January 2025, and its variants for the four earlier
markets (Appendix D.2).
Table: tables/error_concentration.csv.

Run from the repo root:  python scripts/error_concentration.py
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import data as D, style as S            # noqa: E402
from lib.strips import draw                      # noqa: E402
from lib.unanimous import rule_errors            # noqa: E402


ORDERS = {}        # market date -> position of each query in the figure (0 = leftmost)


def top8(mk):
    return np.argsort(mk["err"], kind="stable")[:8]


def best_uc_within(mk, G):
    """u(G): the lowest error of a unanimous correction within the models G (single models
    included). Returns (errors, default, panel); the panel is () when a
    single model is best."""
    G = [int(h) for h in G]
    errs = mk["wrong"][:, G].sum(axis=0)
    best = (int(errs.min()), G[int(np.argmin(errs))], ())
    for d in G:
        rest = [h for h in G if h != d]
        for r in range(2, len(rest) + 1):
            for S_ in itertools.combinations(rest, r):
                e = rule_errors(mk["pred"], mk["truth"], d, list(S_))
                if e < best[0]:
                    best = (e, d, S_)
    return best


def concentration(mk, day):
    G = top8(mk)
    W = mk["wrong"][:, G]
    n, k = mk["n"], len(G)
    nw = W.sum(axis=1)
    union = nw > 0
    spread = float(union.mean())
    # the queries at least one model errs on first (those most of the eight miss at the
    # far left), then the queries all eight answer correctly
    pattern = W @ (1 << np.arange(k))
    order = np.lexsort((np.arange(n), -pattern, -nw, ~union))

    B = int(mk["costs"][G].sum())
    uc = json.loads((D.TABLES / "frontiers" / f"unanimous_to_top8_price_{day}.json").read_text())
    r_uc = min(r["errors"] for r in uc if r["cost_units"] <= B) / n
    R = float(mk["err"][mk["costs"] <= B].min())
    p_cap = float(W.all(axis=1).mean())
    bound = float(2 * R - p_cap + (mk["err"][G] - R).sum() + (k - 2) * (R - r_uc))
    assert abs(bound - (mk["err"][G].sum() - (k - 2) * r_uc - p_cap)) < 1e-12
    assert spread <= bound + 1e-12, "theorem violated"
    u_errs, d, S_ = best_uc_within(mk, G)
    assert u_errs == round(r_uc * n), "the best unanimous correction at B is not within the eight"
    independent = float(1 - np.prod(1 - mk["err"][G]))

    label = "theoretical bound" if bound < 1 else "theoretical bound (above 100%, so not drawn)"
    draw(mk, G, order, spread, "union of errors (questions at least one model gets wrong)",
         "error_concentration", f"error_concentration_{D.TAG[day]}",
         dotted=[(bound, S.C_UC, label),
                 (independent, S.MUTED, "union of errors if the models erred independently")])
    position = np.empty(n, dtype=int)
    position[order] = np.arange(n)
    ORDERS[day] = position
    return dict(day=day, models=";".join(mk["models"][G]),
                combined_price_usd_per_1k=B / D.UNITS, error_spread=spread, all_wrong=p_cap,
                sum_of_errors=float(mk["err"][G].sum()), R_at_B=R, R_UC_at_B=r_uc,
                u_G=u_errs / n, u_G_default=mk["models"][d],
                u_G_panel=";".join(mk["models"][h] for h in S_),
                theoretical_bound=bound, spread_if_independent=independent)


if __name__ == "__main__":
    rows = [concentration(D.load_market(day), day) for day in D.DAYS]
    D.TABLES.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv(D.TABLES / "error_concentration.csv", index=False)
    pd.DataFrame(dict(query=D.load_market(D.DAYS[0])["qids"], **ORDERS)).to_csv(
        D.TABLES / "error_concentration_strip_order.csv", index=False)
    print(df[["day", "error_spread", "theoretical_bound", "spread_if_independent"]].round(4)
          .to_string(index=False))
