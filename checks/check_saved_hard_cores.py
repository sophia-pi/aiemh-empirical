"""Check the saved solutions behind the hard-core figures, without solving anything.

scripts/hard_cores.py saves, in tables/hard_cores/, each largest hard core (the weight of
every query and the alternative key) and each best generalized weighted vote (its weights
and offsets). This check reads those files and the market files only:

  - Hard cores. For each market and each plotted group (eight models, three models), it
    rebuilds the weights and the alternative key from the file and rechecks every
    condition of the definition with plain numpy (verify_hard_core in lib/cores.py):
    every weight is between 0 and 1, the alternative key never gives the correct answer,
    and for every model, every output and every label, the weight is the same under the
    two keys. The mass must equal the value in tables/hard_cores_*_models.csv.
  - Votes. For each market, it applies the saved weights and offsets to every query and
    recounts the errors. The error rate must equal alpha in
    tables/hard_cores_three_models.csv, and the counts for each combination of outputs
    must equal tables/hard_cores/vote_answers_<day>.csv.
  - Orders. Every column of the two strip-order files must be a permutation of the
    queries.

Run from the repo root:  python checks/check_saved_hard_cores.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import data as D                                    # noqa: E402
from lib.cores import to_core_input, verify_hard_core        # noqa: E402
from lib.gw_vote import gw_vote_wrong                        # noqa: E402

SOLUTIONS = D.TABLES / "hard_cores"
LETTERS = "ABCD"
OUTPUTS = ["A", "B", "C", "D", "no-parse"]


def main():
    ok = True
    tables = {"eight_models": pd.read_csv(D.TABLES / "hard_cores_eight_models.csv").set_index("day"),
              "three_models": pd.read_csv(D.TABLES / "hard_cores_three_models.csv").set_index("day")}
    for day in D.DAYS:
        mk = D.load_market(day)
        n, col = mk["n"], {m: j for j, m in enumerate(mk["models"])}
        row_of = {q: i for i, q in enumerate(mk["qids"])}
        for group, table in tables.items():
            G = [col[m] for m in table.loc[day, "models"].split(";")]
            core = pd.read_csv(SOLUTIONS / f"hard_core_{group}_{day}.csv")
            rows = core["query"].map(row_of).to_numpy()
            omega = np.zeros((n, D.K))
            omega[rows] = core[[f"to_{a}" for a in LETTERS]].to_numpy()
            assert (core.correct_answer.to_numpy() == np.array(list(LETTERS))[mk["truth"][rows]]).all()
            assert np.allclose(omega.sum(axis=1)[rows], core.weight.to_numpy(), atol=1e-9)
            verify_hard_core(omega, to_core_input(mk["pred"][:, G]), mk["truth"], D.K)
            mass = omega.sum() / n
            same = abs(mass - table.loc[day, "hard_core"]) < 1e-9
            ok &= same
            print(f"{day} {group}: {len(core)} queries with positive weight, mass {100 * mass:.4f}%, "
                  f"every condition holds, {'equal to' if same else 'DIFFERENT FROM'} the table")
        # the vote
        t3 = tables["three_models"].loc[day]
        G = [col[m] for m in t3["models"].split(";")]
        wts = pd.read_csv(SOLUTIONS / f"vote_weights_{day}.csv", keep_default_na=False)
        scores = [f"score_{a}" for a in LETTERS]
        b = wts[wts.model == "(offset)"][scores].to_numpy(float)[0]
        W = np.array([[wts[(wts.model == mk["models"][h]) & (wts.output == o)][scores].to_numpy(float)[0]
                       for o in OUTPUTS] for h in G])
        p3 = mk["pred"][:, G]
        wrong = gw_vote_wrong(W, b, p3, mk["truth"])
        same = abs(wrong.mean() - t3["alpha"]) < 1e-12
        ans = pd.read_csv(SOLUTIONS / f"vote_answers_{day}.csv")
        code = {o: i for i, o in enumerate(OUTPUTS)}
        for r in ans.itertuples():
            here = (p3 == [code[r.output_1], code[r.output_2], code[r.output_3]]).all(axis=1)
            same &= int(here.sum()) == r.queries and int(wrong[here].sum()) == r.wrong
        same &= int(ans.queries.sum()) == n
        ok &= bool(same)
        print(f"{day} vote: {int(wrong.sum())} errors recounted ({100 * wrong.mean():.4f}%), "
              f"{'equal to' if same else 'DIFFERENT FROM'} the tables")
    for f in (SOLUTIONS / "strip_order.csv", D.TABLES / "error_concentration_strip_order.csv"):
        d = pd.read_csv(f)
        perm = all(sorted(d[c]) == list(range(len(d))) for c in d.columns if c != "query")
        ok &= perm
        print(f"{f.name}: {len(d.columns) - 1} orders, {'all permutations of the queries' if perm else 'NOT PERMUTATIONS'}")
    print("OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
