"""Check that the bound on the weights of the generalized weighted vote never matters.

lib/gw_vote.py keeps every weight and offset in [-L, L] (L = 100) so that the
mixed-integer program can be written with linear constraints (Appendix C.6). This
reruns the program for each plotted group of three models (tables/hard_cores_three_models.csv)
with L = 10, 100, 1,000 and 10,000, and checks that alpha(G) is the same every time.

Run from the repo root (after scripts/hard_cores.py):  python checks/check_gw_vote_bound.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import data as D                            # noqa: E402
from lib.gw_vote import best_gw_vote, counts_table   # noqa: E402

BOUNDS = (10, 100, 1_000, 10_000)


def main():
    groups = pd.read_csv(D.TABLES / "hard_cores_three_models.csv")
    ok = True
    for day in D.DAYS:
        mk = D.load_market(day)
        names = list(mk["models"])
        G = [names.index(m) for m in groups[groups.day == day].models.iloc[0].split(";")]
        tab = counts_table(mk["pred"][:, G], mk["truth"])
        errs = [best_gw_vote(tab, L=L)[0] for L in BOUNDS]
        print(day, "  ".join(f"L = {L:,}: {100 * e:.4f}%" for L, e in zip(BOUNDS, errs)))
        ok &= len(set(errs)) == 1
    print("OK" if ok else "THE BOUND MATTERS")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
