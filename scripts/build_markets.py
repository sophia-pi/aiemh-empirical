"""Step 0d (run by scripts/build_data.py). Build the five market files data/helm_<date>.npz from the HELM answers,
and data/helm_answers.npz, which holds every model's answers.

Reads what scripts/fetch_helm.py downloaded to data/raw/, and the release dates and
prices in lib/prices.py. Recipe:
  1. Questions. For each MMLU subject, every test question and its correct option (the
     reference tagged "correct" on HELM, as a letter A-D). MMLU's test split has 14,042
     questions; the 4 that have two identical options both tagged correct are left out,
     leaving 14,038. A question's identifier is subject/HELM-instance-id; questions are
     sorted by identifier.
  2. Answers. Each model's reply to each question (first trial). A reply counts as a
     letter only if, once surrounding spaces are removed, it is exactly A, B, C or D;
     anything else, including an empty reply, is "no readable answer" (code 4).
  3. Markets. For each date, the models on sale then (lib/prices.py: some seller the
     rule allows was selling the model on that date; data/RULES.md gives the rules), in
     the order lib/prices.py lists them. Each model's price per question is that seller's
     list price applied to the model's own average prompt length as the HELM authors counted it
     (data/prompt_lengths.csv) and one output token, or one output character for
     sellers that charged per character. It is stored in millionths of a dollar per
     1,000 questions (nanodollars per question), rounded to a whole number.
  4. All answers. data/helm_answers.npz holds the answers of every model the HELM authors ran (79,
     in the order lib/prices.py lists them), with the same questions, and no prices.
     lib/data.py builds the market of any other date from it. (Models leave the markets
     when no seller sells them any more, so no single market holds them all.)

Run from the repo root (after scripts/fetch_helm.py):
    python scripts/build_markets.py           # compare with the market files in data/
    python scripts/build_markets.py --write   # overwrite them
"""
from __future__ import annotations

import json
import sys
import urllib.parse
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import prices                         # noqa: E402
from lib.data import DATA, DAYS, NOPARSE       # noqa: E402

RAW = DATA / "raw"
LETTERS = "ABCD"


def questions():
    """qid -> correct letter index, for every test question with one correct option."""
    truth, dropped = {}, []
    for f in sorted((RAW / "instances").glob("*.json")):
        for inst in json.loads(f.read_text()):
            if inst.get("split") != "test":
                continue
            correct = [i for i, ref in enumerate(inst["references"]) if "correct" in ref["tags"]]
            qid = f"{f.stem}/{inst['id']}"
            if len(correct) == 1:
                truth[qid] = correct[0]
            else:
                dropped.append(qid)
    return truth, dropped


def replies(run: Path):
    """instance id -> reply text (first trial) for one run."""
    out = {}
    if (run / "display_predictions.json").exists():
        for p in json.loads((run / "display_predictions.json").read_text()):
            if p.get("train_trial_index", 0) == 0:
                out[p["instance_id"]] = p.get("predicted_text")
    else:                                       # the run's full record
        state = json.loads((run / "scenario_state.json").read_text())
        for rs in state["request_states"]:
            if rs.get("train_trial_index", 0) == 0:
                comp = (rs.get("result") or {}).get("completions") or []
                out[rs["instance"]["id"]] = comp[0]["text"] if comp else None
    return out


def code(text) -> int:
    t = text.strip() if isinstance(text, str) else ""
    return LETTERS.index(t) if len(t) == 1 and t in LETTERS else NOPARSE


def answers(qids):
    """model -> array of answer codes over qids."""
    pos = {q: i for i, q in enumerate(qids)}
    out = {}
    for mdir in sorted((RAW / "runs").iterdir()):
        model = urllib.parse.unquote(mdir.name).replace("_", "/", 1)
        a = np.full(len(qids), -1, dtype=np.int64)
        for sdir in mdir.iterdir():
            for iid, text in replies(sdir).items():
                q = f"{sdir.name}/{iid}"
                if q in pos:
                    a[pos[q]] = code(text)
        assert (a >= 0).all(), f"{model}: {(a < 0).sum()} questions without a reply"
        out[model] = a
    return out


def market(when, truth, qids, ans):
    """The five arrays of the market on one date (a datetime.date)."""
    models = [m for m in prices.menu(when) if m in ans]
    return dict(
        pred=np.stack([ans[m] for m in models], axis=1).astype(np.uint8),
        truth=np.array([truth[q] for q in qids], dtype=np.uint8),
        costs=np.array([int(round(prices.cost_per_query(m, when) * 1e9)) for m in models], dtype=np.int64),
        models=np.array(models),
        qids=np.array(qids))


def build():
    truth, dropped = questions()
    qids = sorted(truth)
    print(f"{len(qids)} questions ({len(dropped)} left out: {dropped})")
    ans = answers(qids)
    print(f"{len(ans)} models with answers")
    markets = {}
    for day, when in zip(DAYS, prices.MARKET_DATES):
        assert when.isoformat() == day
        markets[day] = market(when, truth, qids, ans)
    markets["answers"] = dict(
        pred=np.stack([ans[m] for m in prices.MODELS if m in ans], axis=1).astype(np.uint8),
        truth=np.array([truth[q] for q in qids], dtype=np.uint8),
        models=np.array([m for m in prices.MODELS if m in ans]),
        qids=np.array(qids))
    return markets


def main():
    write = "--write" in sys.argv
    ok = True
    for day, mk in build().items():
        f = DATA / f"helm_{day}.npz"      # day "answers": data/helm_answers.npz
        if write:
            np.savez_compressed(f, **mk)
            print(f"wrote {f.name}: {mk['pred'].shape[1]} models")
            continue
        if not f.exists():
            print(f"{f.name}: missing")
            ok = False
            continue
        with np.load(f) as z:
            same = {k: (z[k].dtype == v.dtype and np.array_equal(z[k], v)) for k, v in mk.items()}
        print(f"{f.name}: " + ", ".join(f"{k} {'identical' if s else 'DIFFERENT'}" for k, s in same.items()))
        ok &= all(same.values())
    if not write:
        print("ALL IDENTICAL" if ok else "DIFFERENCES FOUND")
        return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
