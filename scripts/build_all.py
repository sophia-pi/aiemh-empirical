"""Rebuild every figure and table of Section 6 and Appendix D of the paper, in order.

    python scripts/build_all.py                  # from the data in data/ and the
                                                 # frontiers saved in tables/frontiers/
                                                 # (about two minutes)
    python scripts/build_all.py --frontiers      # first recomputes the frontiers,
                                                 # starting from the saved ones
    python scripts/build_all.py --frontiers-from-scratch   # first recomputes the
                                                 # frontiers from nothing (a few minutes
                                                 # more)
    python scripts/build_all.py --from-scratch   # everything from the public sources:
                                                 # downloads and cleans the data
                                                 # (scripts/build_data.py), recomputes
                                                 # the frontiers from nothing, rebuilds
                                                 # every figure and table, and runs the
                                                 # checks (about 12 minutes)

Every way gives the same, exact results.

Steps: build_data (only with --from-scratch), compute_frontiers (optional),
arbitrage_gaps, error_concentration, hard_cores, specialization, then the checks in
checks/ (only with --from-scratch, or with --checks). Each script can also be run on its
own, in this order.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = ("arbitrage_gaps", "error_concentration", "hard_cores", "specialization")
CHECKS = ("check_unanimous_small", "check_constant_rules", "check_gw_vote_bound", "check_saved_hard_cores",
          "check_group_costs", "check_markets_on_any_date")


def run(name, *args, folder=HERE):
    print(f"\n=== {name} {' '.join(args)}", flush=True)
    subprocess.run([sys.executable, str(folder / f"{name}.py"), *args], check=True, cwd=HERE.parent)


if __name__ == "__main__":
    from_scratch = "--from-scratch" in sys.argv
    if from_scratch:
        run("build_data")
    if from_scratch or "--frontiers-from-scratch" in sys.argv:
        run("compute_frontiers")
        run("compute_frontiers", "--up-to-top8-price")
    elif "--frontiers" in sys.argv:
        run("compute_frontiers", "--start-from-saved")
        run("compute_frontiers", "--up-to-top8-price")
    for step in RESULTS:
        run(step)
    if from_scratch or "--checks" in sys.argv:
        raw = (HERE.parent / "data" / "raw").exists()
        for check in CHECKS:
            if check == "check_markets_on_any_date" and not raw:
                print(f"\n=== {check}: skipped (needs data/raw/; run scripts/build_data.py first)")
                continue
            run(check, folder=HERE.parent / "checks")
