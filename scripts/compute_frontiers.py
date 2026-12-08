"""Step 1. The exact unanimous-correction frontier of every market (Appendix C.3).

Writes tables/frontiers/unanimous_<day>.json: the steps of the frontier (price, errors,
and the group that reaches it), sorted by price, each with fewer errors than every
cheaper step. The search runs up to the price of the most expensive model in the market.

With --up-to-top8-price, the search instead runs up to the combined price of the eight
most accurate models in the market, and writes
tables/frontiers/unanimous_to_top8_price_<day>.json. The error-concentration figures
need the best unanimous correction at that budget (Appendix C.5).

With --start-from-saved, each search starts from the frontier already saved in tables/
(each saved group is recounted first) and only has to prove that nothing beats it. The
result is exact either way. From scratch, the whole run takes a few minutes on 16
processes.

Run from the repo root:
    python scripts/compute_frontiers.py [--start-from-saved] [day ...]
    python scripts/compute_frontiers.py --up-to-top8-price [day ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import data as D                                  # noqa: E402
from lib.unanimous import frontier as unanimous_frontier   # noqa: E402

OUT = D.TABLES / "frontiers"


def saved_groups(path):
    return [(r["default_model"], r["panel_models"]) for r in json.loads(path.read_text())]


def main():
    args = sys.argv[1:]
    days = [a for a in args if a in D.DAYS] or D.DAYS
    OUT.mkdir(parents=True, exist_ok=True)
    log = lambda s: print(s, flush=True)               # noqa: E731
    for day in days:
        saved = OUT / f"unanimous_{day}.json"
        if "--up-to-top8-price" in args:
            mk = D.load_market(day)
            top8 = np.argsort(mk["err"], kind="stable")[:8]
            bmax = int(mk["costs"][top8].sum())
            env = unanimous_frontier(day, log=log, start_groups=saved_groups(saved), bmax=bmax)
            (OUT / f"unanimous_to_top8_price_{day}.json").write_text(json.dumps(env, indent=1))
            print(f"{day}: unanimous correction up to {bmax / D.UNITS:.4f} $ per 1,000 queries, "
                  f"best {env[-1]['errors']} errors, {len(env)} steps", flush=True)
        else:
            start = saved_groups(saved) if "--start-from-saved" in args and saved.exists() else None
            env = unanimous_frontier(day, log=log, start_groups=start)
            saved.write_text(json.dumps(env, indent=1))
            print(f"{day}: unanimous correction, {len(env)} steps", flush=True)


if __name__ == "__main__":
    main()
