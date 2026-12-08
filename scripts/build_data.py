"""Step 0. Get and clean all the data, from the public sources, with one command.

    python scripts/build_data.py

This runs the four data steps in order:
  0a. fetch_helm.py            downloads the response of every model to every query from
                               the public storage of HELM (release v1.13.0), into
                               data/raw/ (about 650 MB with step 0b; files already there
                               are not downloaded again);
  0b. fetch_prompt_lengths.py  reads the number of prompt tokens of every model on every
                               query, counts characters for the sellers that charge per
                               character, and writes the prompt-length files;
  0c. price_table.py           writes the two price tables from the price records in
                               lib/prices.py and the prompt lengths;
  0d. build_markets.py         drops the four malformed questions, turns each response
                               into a label (A, B, C, D or no-parse), and writes the five
                               market files and data/helm_answers.npz.

Two inputs are not downloaded, because no public file holds them. The price records,
with the first and last day of every offer and a source for every number, were collected
by hand and are kept in lib/prices.py (data/RULES.md gives the rules).
data/mmlu_supercategories.json is the grouping of the 57 subjects from the MMLU
repository.

The data files in data/ are also saved in the repository, so that the results can be
rebuilt without downloading anything. After rebuilding them, this script compares every
data file with the copy that was there before, array by array or line by line, and
reports whether it is identical. It exits with an error if any file changed.

Takes a few minutes, most of it downloading (about 650 MB). scripts/build_all.py then rebuilds every
figure and table from these files.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
STEPS = [("fetch_helm", ()), ("fetch_prompt_lengths", ()), ("price_table", ()), ("build_markets", ("--write",))]
BUILT = ("*.npz", "*.csv")          # the data files the steps write


def run(name, *args):
    print(f"\n=== {name} {' '.join(args)}", flush=True)
    subprocess.run([sys.executable, str(HERE / f"{name}.py"), *args], check=True, cwd=HERE.parent)


def same(new: Path, old: Path) -> bool:
    """True if the two files hold the same data. .npz files are compared array by array,
    since the file itself also stores the time it was written."""
    if new.suffix == ".npz":
        with np.load(new, allow_pickle=False) as a, np.load(old, allow_pickle=False) as b:
            return sorted(a.files) == sorted(b.files) and all(
                a[k].dtype == b[k].dtype and np.array_equal(a[k], b[k]) for k in a.files)
    return new.read_bytes() == old.read_bytes()


def main():
    before = Path(tempfile.mkdtemp(prefix="data_before_"))
    saved = sorted(f for pattern in BUILT for f in DATA.glob(pattern))
    for f in saved:
        shutil.copy2(f, before / f.name)
    for name, args in STEPS:
        run(name, *args)
    print("\n=== data files, compared with the copies saved before this run")
    ok, compared = True, 0
    for f in sorted(f for pattern in BUILT for f in DATA.glob(pattern)):
        old = before / f.name
        if not old.exists():
            print(f"{f.name}: new (no saved copy to compare with)")
            continue
        identical = same(f, old)
        ok &= identical
        compared += 1
        print(f"{f.name}: {'identical' if identical else 'DIFFERENT'}")
    shutil.rmtree(before)
    if not ok:
        print("DIFFERENCES FOUND")
    elif compared:
        print(f"ALL {compared} FILES IDENTICAL TO THE SAVED COPIES")
    else:
        print("NO SAVED COPIES TO COMPARE WITH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
