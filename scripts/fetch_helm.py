"""Step 0a (run by scripts/build_data.py). Download every model's MMLU answers from the public storage of HELM.

HELM is a public benchmark project at Stanford; its authors publish every model's answer to
every question. This downloads, for the MMLU leaderboard of HELM (release v1.13.0: 79 models, 57
subjects, 4,503 runs, one run per model and subject):
  - each run's answers (display_predictions.json). One run in the release has no such
    file (AI21 Jamba 1.5 Mini on the "miscellaneous" subject); its answers are read from
    the run's full record (scenario_state.json) instead;
  - for each subject, the questions with their correct options (instances.json), taken
    from one run, since every run of a subject asks the same questions.
Files go to data/raw/ (about 500 MB; not kept in git). Files already there are not
downloaded again. scripts/build_markets.py then turns them into the five market files.

The storage is publicly readable at https://storage.googleapis.com/crfm-helm-public/.
Its layout: a release index (runs_to_run_suites.json) maps each run's name to the folder
that holds its files.

Run from the repo root:  python scripts/fetch_helm.py     (about 10 minutes, 16 threads)
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib.data import DATA          # noqa: E402

BASE = "https://storage.googleapis.com/crfm-helm-public/mmlu/benchmark_output"
RELEASE = "v1.13.0"
RAW = DATA / "raw"


def get(url: str, dest: Path, tries: int = 5) -> bool:
    """Download url to dest (unless it is already there). False if the file does not exist."""
    if dest.exists():
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.parse.quote(url, safe=":/=,"), timeout=60) as r:
                data = r.read()
            tmp = dest.with_suffix(".part")
            tmp.write_bytes(data)
            tmp.replace(dest)
            return True
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return False
            time.sleep(2 ** k)
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            time.sleep(2 ** k)
    raise RuntimeError(f"could not download {url}")


def runs():
    """(run name, run folder, subject, model token) for every MMLU run in the release."""
    idx = RAW / "runs_to_run_suites.json"
    if not get(f"{BASE}/releases/{RELEASE}/runs_to_run_suites.json", idx):
        raise RuntimeError("release index not found")
    out = []
    for name, suite in json.loads(idx.read_text()).items():
        if not name.startswith("mmlu:"):
            continue
        args = dict(kv.split("=", 1) for kv in name[len("mmlu:"):].split(","))
        out.append((name, suite, args["subject"], args["model"]))
    return sorted(out)


def run_dir(subject: str, token: str) -> Path:
    return RAW / "runs" / urllib.parse.quote(token, safe="") / subject


def fetch_run(r):
    name, suite, subject, token = r
    url = f"{BASE}/runs/{suite}/{name}"
    d = run_dir(subject, token)
    if get(f"{url}/display_predictions.json", d / "display_predictions.json"):
        return None
    if get(f"{url}/scenario_state.json", d / "scenario_state.json"):
        return name
    raise RuntimeError(f"no answers found for {name}")


def main():
    rs = runs()
    print(f"{len(rs)} runs in release {RELEASE}", flush=True)
    first = {}
    for name, suite, subject, token in rs:
        first.setdefault(subject, (name, suite))
    with ThreadPoolExecutor(16) as pool:
        fallbacks = [x for x in pool.map(fetch_run, rs) if x]
        list(pool.map(lambda kv: get(f"{BASE}/runs/{kv[1][1]}/{kv[1][0]}/instances.json",
                                     RAW / "instances" / f"{kv[0]}.json"), first.items()))
    print(f"done; answers read from the full run record for {len(fallbacks)} run(s): {fallbacks}")


if __name__ == "__main__":
    main()
