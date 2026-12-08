"""Paths, the five markets, and the loader for one market.

A market (Appendix C.2 of the paper) is the set of models that a buyer could purchase on
a given date, with their prices on that date. Each market file holds every model's
answer to the 14,038 MMLU test questions we keep (Appendix C.1) and each model's price
per query (Appendix C.3). The answers come from the MMLU leaderboard of HELM (release
v1.13.0). data/README.md says how the files are built.

Constant rules. As in Section 2 of the paper, every market also contains, at price zero,
the four constant rules: the rules that give the same letter (A, B, C or D) on every
query. load_market adds them after the commercial models, under the names in CONSTANTS.
They are not in the market files, which hold only the commercial models. The budget
levels start at the price of the cheapest commercial model (budget_grid).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TABLES = ROOT / "tables"
FIGURES = ROOT / "figures"

# The market dates: the first day of every quarter from January 2024 to January 2025
# (the same dates as MARKET_DATES in lib/prices.py).
DAYS = ["2024-01-01", "2024-04-01", "2024-07-01", "2024-10-01", "2025-01-01"]
TITLES = {"2024-01-01": "January 2024", "2024-04-01": "April 2024", "2024-07-01": "July 2024",
          "2024-10-01": "October 2024", "2025-01-01": "January 2025"}
TAG = {d: d[:7] for d in DAYS}

UNITS = 1_000_000      # price units per dollar; prices are per 1,000 questions
NOPARSE = 4            # answer code for no-parse (A-D are 0-3): a fifth output that is always wrong
OPTIONS = 5            # outputs a model can give: A-D and no-parse (K = 5 labels in the paper)
K = 4                  # labels that can be correct (no question has no-parse as its answer)
CONSTANTS = [f"constant/{letter}" for letter in "ABCD"]   # the zero-price constant rules

SUPER_ORDER = ["STEM", "humanities", "social_sciences", "other"]
SUPER_LABEL = {"STEM": "STEM", "humanities": "Humanities",
               "social_sciences": "Social sciences", "other": "Other"}


ARRAYS = ("pred", "truth", "costs", "models", "qids")     # the arrays of a market file


def arrays_on(day: str) -> dict:
    """The five arrays of the market on a date, built from data/helm_answers.npz and
    lib/prices.py instead of the saved market file. The models are those on sale on that
    date, priced as scripts/build_markets.py prices them, so the arrays equal the saved
    market file (checks/check_markets_on_any_date.py)."""
    from datetime import date
    from . import prices
    when = date.fromisoformat(day)
    with np.load(DATA / "helm_answers.npz", allow_pickle=False) as z:
        allm = {k: z[k] for k in ("pred", "truth", "models", "qids")}
    col = {str(m): j for j, m in enumerate(allm["models"])}
    models = [m for m in prices.menu(when) if m in col]
    return dict(pred=allm["pred"][:, [col[m] for m in models]], truth=allm["truth"],
                costs=np.array([int(round(prices.cost_per_query(m, when) * 1e9)) for m in models],
                               dtype=np.int64),
                models=np.array(models), qids=allm["qids"])


def load_market(day: str) -> dict:
    """One market as a dict (from its file in data/ if there is one, otherwise built by
    arrays_on):
    pred (n, m) answer codes 0-4; truth (n,) correct letters 0-3; costs (m,) price units
    per 1,000 questions; models (m,) names; qids, subjects, cats (supercategory) per
    question; wrong (n, m) True where the answer is wrong or no-parse; err (m,) error
    rates; n questions.

    The m models are the commercial models of the market followed by the four constant
    rules at price zero (CONSTANTS). commercial (m,) is True for the commercial models,
    and n_commercial is their number."""
    f = DATA / f"helm_{day}.npz"
    if f.exists():
        with np.load(f, allow_pickle=False) as z:
            pred, truth, costs, models, qids = (z[k] for k in ARRAYS)
    else:
        pred, truth, costs, models, qids = (arrays_on(day)[k] for k in ARRAYS)
    n_commercial = len(models)
    pred = np.hstack([pred, np.tile(np.arange(K, dtype=pred.dtype), (len(truth), 1))])
    costs = np.r_[costs, np.zeros(K, dtype=costs.dtype)]
    models = np.r_[np.array([str(m) for m in models]), np.array(CONSTANTS)]
    sup = json.loads((DATA / "mmlu_supercategories.json").read_text())
    rev = {s: c for c, subs in sup.items() for s in subs}
    subjects = np.array([q.split("/")[0] for q in qids])
    cats = np.array([rev[s] for s in subjects])
    wrong = pred != truth[:, None]          # no-parse (code 4) never matches
    return dict(day=day, pred=pred.astype(np.int64), truth=truth.astype(np.int64),
                costs=costs.astype(np.int64), models=np.array([str(m) for m in models]),
                qids=qids, subjects=subjects, cats=cats, wrong=wrong,
                err=wrong.mean(axis=0), n=len(truth), n_commercial=n_commercial,
                commercial=np.arange(len(models)) < n_commercial)


def budget_grid(mk: dict, *extra) -> np.ndarray:
    """The budget levels B^t of Appendix C.3: the price of every commercial model, plus
    the prices in `extra` (the prices of the groups on the unanimous-correction
    frontier), kept between the prices of the cheapest and the most expensive commercial
    model. Below the cheapest commercial model, only the constant rules are affordable."""
    paid = mk["costs"][mk["commercial"]]
    lo, hi = int(paid.min()), int(paid.max())
    brk = {lo, hi} | set(map(int, paid))
    for e in extra:
        brk |= set(map(int, e))
    return np.array(sorted(b for b in brk if lo <= b <= hi))
