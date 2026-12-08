"""Check every price per 1,000 questions in the two price tables by a second route.

scripts/price_table.py computes each price from lib/prices.py: the seller's list price
applied to the model's average prompt length over a group of questions (the whole
benchmark, a supercategory or a subject), read from the averages in
data/prompt_lengths*.csv. This script recomputes every one of those prices from the
prompt length of each single question (data/prompt_lengths_by_question.npz): it takes
the questions of the group, averages their lengths, multiplies by the input price, and
adds one output token (or character) at the output price. It also checks that each
market file's price per question equals the table's whole-benchmark price.

The two routes differ only by rounding: the averages in the CSV files have two
decimals, and the tables give six significant digits.

Run from the repo root:  python checks/check_group_costs.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lib import data as D            # noqa: E402

TOLERANCE = 1e-4                     # relative


def main():
    z = np.load(D.DATA / "prompt_lengths_by_question.npz")
    models = [str(m) for m in z["models"]]
    qids = z["qids"]
    subj = np.array([q.split("/")[0] for q in qids])
    sup = json.loads((D.DATA / "mmlu_supercategories.json").read_text())
    cat = {s: c for c, ss in sup.items() for s in ss}
    cats = np.array([cat[s] for s in subj])
    groups = {"cost_per_1k_questions": np.ones(len(qids), bool)}
    groups.update({f"cost_per_1k_super_{c}": cats == c for c in sup})
    groups.update({f"cost_per_1k_subject_{s}": subj == s for s in sorted(set(subj))})
    ok = True
    for name in ("prices_by_market.csv", "price_history.csv"):
        t = pd.read_csv(D.DATA / name)
        t = t[t.seller.notna()]
        missing = [c for c in groups if c not in t.columns]
        if missing:
            print(f"{name}: missing columns {missing[:3]}")
            ok = False
            continue
        worst, cells = 0.0, 0
        for _, r in t.iterrows():
            j = models.index(r.model)
            per_token = r.unit.startswith("$ per 1M")
            lengths = z["tokens"][:, j] if per_token else z["chars_no_space"][:, j]
            scale = 1e6 if per_token else 1e3
            for col, rows in groups.items():
                exact = (lengths[rows].mean() * r.input_price + r.output_price) / scale * 1000
                worst = max(worst, abs(exact - r[col]) / exact)
                cells += 1
        print(f"{name}: {cells} prices, largest relative difference {worst:.1e}")
        ok &= worst < TOLERANCE
    t = pd.read_csv(D.DATA / "prices_by_market.csv")
    for day in D.DAYS:
        with np.load(D.DATA / f"helm_{day}.npz") as mk:
            got = dict(zip(mk["models"], mk["costs"] / D.UNITS))
        want = t[(t.market == day) & t.seller.notna()].set_index("model").cost_per_1k_questions
        same = set(got) == set(want.index) and all(abs(got[m] - want[m]) / want[m] < TOLERANCE for m in got)
        print(f"helm_{day}.npz: {len(got)} models, prices {'match' if same else 'DIFFER FROM'} the table")
        ok &= same
    print("OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
