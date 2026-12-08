"""Check that the saved market files can be rebuilt in two independent ways.

lib/data.py can build a market from data/helm_answers.npz and the price records in
lib/prices.py (arrays_on). scripts/build_markets.py builds it from the HELM downloads in
data/raw/. This script builds each of the five markets both ways and checks that all
five arrays (answers, correct answers, prices, model names, query identifiers) are
identical.

Needs data/raw/ (python scripts/fetch_helm.py, about 500 MB).
Run from the repo root:  python checks/check_markets_on_any_date.py
"""
import sys
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from lib import data as D            # noqa: E402
import build_markets as B            # noqa: E402


def main():
    truth, _ = B.questions()
    qids = sorted(truth)
    ans = B.answers(qids)
    bad = 0
    for day in D.DAYS:
        ref = B.market(date.fromisoformat(day), truth, qids, ans)
        got = D.arrays_on(day)
        same = all(ref[k].dtype == got[k].dtype and np.array_equal(ref[k], got[k]) for k in D.ARRAYS)
        bad += not same
        print(f"{day}: {len(got['models'])} models, {'identical' if same else 'DIFFERENT'}")
    print("OK" if bad == 0 else f"FAILED on {bad} dates")
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
