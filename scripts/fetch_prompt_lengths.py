"""Step 0b (run by scripts/build_data.py). Measure how long the MMLU prompts on HELM were, for every model and question.

A model's price per question depends on how much text it is sent. The authors of HELM (a
public benchmark project at Stanford, whose answers we use) sent each model one prompt per
question: a line of instructions, five worked example questions with their answers,
then the question itself. This script measures every prompt in two ways.

1. Tokens. A token is the unit most vendors charge by: a short piece of text, usually a
   word or part of a word. Each model splits text into tokens in its own way. The HELM authors
   counted the tokens of every prompt they sent, with the tokenizer (the program that
   splits text) they use for that model, and saved the count for each question in the
   run's answers file (display_predictions.json, "num_prompt_tokens"; one run is one
   model on one subject). We read those counts for every model and question. For models
   whose developer publishes no tokenizer, the HELM authors counted with a stand-in (for example,
   Gemma's tokenizer for Gemini, GPT-2's for Amazon Nova). The output names the
   tokenizer, read from the HELM configuration file (src/helm/config/model_deployments.yaml
   on the main branch of HELM, or in its release v0.5.4 for deployments the main branch no
   longer lists; the file in force when a run was made may have differed). Each count is
   checked against the run's average in stats.json.
   One run has no answers file (AI21 Jamba 1.5 Mini on "miscellaneous"). Its counts are
   taken from Jamba 1.5 Large, whose count equals Jamba 1.5 Mini's on every one of the
   13,259 questions both have, and whose average on "miscellaneous" equals the one saved
   on HELM for Jamba 1.5 Mini there.

2. Characters. Google's Vertex AI (the collection service for Google's models) charged
   some models per character. We download the full prompts for one model per subject
   (display_requests.json for google/gemini-1.5-pro-001) and count the characters of
   each, with and without whitespace. The prompts are the same for every model except
   the instruction line, which comes in four versions; each model's count is adjusted by
   the difference in length of its own instruction line, read from its run_spec.json.

The four questions that MMLU marks with two correct options (see data/README.md) are
left out, so every average is over the same 14,038 questions as the market files: the
total over the questions in a group, divided by their number.

Outputs (data/):
  prompt_lengths_by_question.npz        every model's prompt length for every question:
                                        tokens, characters, characters without
                                        whitespace (questions x models), with models
                                        and qids in the order of the market files' qids
  prompt_lengths.csv                    one row per model, over the whole benchmark:
                                        average prompt tokens, the tokenizer the HELM
                                        authors counted with, average characters with and
                                        without whitespace, and whether every run used
                                        five worked examples and one output token
  prompt_lengths_by_supercategory.csv   the same averages per model and supercategory
  prompt_lengths_by_subject.csv         the same per model and subject, with the average
                                        saved on HELM for the run (over all its questions)

Needs scripts/fetch_helm.py first (the answers files). Other downloads go to data/raw/.
Run from the repo root:  python scripts/fetch_prompt_lengths.py    (a few minutes)
"""
from __future__ import annotations

import csv
import json
import re
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np                                # noqa: E402

from lib.data import DATA                         # noqa: E402
from fetch_helm import BASE, RAW, get, runs       # noqa: E402

HELM_CONFIG = "https://raw.githubusercontent.com/stanford-crfm/helm/{}/src/helm/config/model_deployments.yaml"
CONFIG_VERSIONS = ["main", "v0.5.4"]      # the main branch first; the 2024 release for names it dropped
REFERENCE = "google_gemini-1.5-pro-001"   # the model whose full prompts we download
DROPPED = {("elementary_mathematics", "id159"), ("high_school_macroeconomics", "id231"),
           ("international_law", "id69"), ("sociology", "id224")}


def run_dir(subject: str, token: str) -> Path:
    return RAW / "runs" / urllib.parse.quote(token, safe="") / subject


def fetch(r):
    name, suite, subject, token = r
    url = f"{BASE}/runs/{suite}/{name}"
    d = run_dir(subject, token)
    for f in ("stats.json", "run_spec.json"):
        if not get(f"{url}/{f}", d / f):
            raise RuntimeError(f"{f} missing for {name}")
    if token == REFERENCE and not get(f"{url}/display_requests.json", d / "display_requests.json"):
        raise RuntimeError(f"display_requests.json missing for {name}")


def stat(stats: list, key: str) -> float:
    for s in stats:
        n = s["name"]
        if n["name"] == key and n.get("split") == "test" and "perturbation" not in n:
            return s["mean"]
    raise KeyError(key)


def nonspace(s: str) -> int:
    return sum(not c.isspace() for c in s)


def tokenizers() -> dict:
    """HELM deployment name -> the tokenizer HELM counts its tokens with."""
    out = {}
    for version in CONFIG_VERSIONS:
        path = RAW / f"model_deployments_{version}.yaml"
        if not get(HELM_CONFIG.format(version), path):
            raise RuntimeError(f"HELM configuration file ({version}) not found")
        for block in path.read_text().split("\n  - name: ")[1:]:
            name = block.split("\n", 1)[0].strip()
            tok = re.search(r"tokenizer_name: (\S+)", block)
            out.setdefault(name, tok.group(1) if tok else "")
    return out


def kept_qids():
    """The 14,038 question identifiers (subject/instance id) with one correct option, sorted,
    as in scripts/build_markets.py (not imported, since it needs this script's output)."""
    out = []
    for f in sorted((RAW / "instances").glob("*.json")):
        for inst in json.loads(f.read_text()):
            if inst.get("split") == "test" and sum("correct" in r["tags"] for r in inst["references"]) == 1:
                out.append(f"{f.stem}/{inst['id']}")
    return sorted(out)


def lengths_by_question(rs, qids):
    """(models, tokens, chars, chars_no_space): per question and model, in qid order."""
    qpos = {q: i for i, q in enumerate(qids)}
    ref = {}
    for _, _, subject, token in rs:
        if token == REFERENCE:
            d = run_dir(subject, token)
            reqs = json.loads((d / "display_requests.json").read_text())
            instr = json.loads((d / "run_spec.json").read_text())["adapter_spec"]["instructions"]
            ref[subject] = ({x["instance_id"]: x["request"]["prompt"] for x in reqs}, instr)
    by_model = {}
    for _, _, subject, token in rs:
        by_model.setdefault(urllib.parse.unquote(token).replace("_", "/", 1), []).append((subject, token))
    models = sorted(by_model)
    n, m = len(qids), len(models)
    tokens = np.full((n, m), -1, dtype=np.int32)
    chars = np.full((n, m), -1, dtype=np.int32)
    nonsp = np.full((n, m), -1, dtype=np.int32)
    missing = []
    for j, model in enumerate(models):
        for subject, token in by_model[model]:
            d = run_dir(subject, token)
            instr = json.loads((d / "run_spec.json").read_text())["adapter_spec"]["instructions"]
            prompts, ref_instr = ref[subject]
            for iid, text in prompts.items():
                if f"{subject}/{iid}" in qpos:
                    i = qpos[f"{subject}/{iid}"]
                    chars[i, j] = len(text) + len(instr) - len(ref_instr)
                    nonsp[i, j] = nonspace(text) + nonspace(instr) - nonspace(ref_instr)
            f = d / "display_predictions.json"
            if not f.exists():
                missing.append((j, subject, d))
                continue
            counts = {p["instance_id"]: p["stats"]["num_prompt_tokens"]
                      for p in json.loads(f.read_text()) if p["train_trial_index"] == 0}
            mean = stat(json.loads((d / "stats.json").read_text()), "num_prompt_tokens")
            assert abs(sum(counts.values()) / len(counts) - mean) < 1e-6, (model, subject)
            for iid, c in counts.items():
                if f"{subject}/{iid}" in qpos:
                    tokens[qpos[f"{subject}/{iid}"], j] = int(c)
    # a run without an answers file: borrow the counts of a model whose counts equal its
    # own on every other question and whose average on this subject equals its own
    subj = np.array([q.split("/")[0] for q in qids])
    for j, subject, d in missing:
        mean = stat(json.loads((d / "stats.json").read_text()), "num_prompt_tokens")
        other = (subj != subject) & (tokens[:, j] >= 0)
        donors = [k for k in range(m) if k != j and np.array_equal(tokens[other, k], tokens[other, j])]
        ok = []
        for k in donors:
            dk = run_dir(subject, [t for s_, t in by_model[models[k]] if s_ == subject][0])
            if abs(stat(json.loads((dk / "stats.json").read_text()), "num_prompt_tokens") - mean) < 1e-6:
                ok.append(k)
        if not ok:
            raise RuntimeError(f"no token counts for {models[j]} on {subject}")
        tokens[subj == subject, j] = tokens[subj == subject, ok[0]]
        print(f"{models[j]} on {subject}: token counts taken from {models[ok[0]]}")
    assert (tokens >= 0).all() and (chars >= 0).all() and (nonsp >= 0).all()
    return models, tokens, chars, nonsp


def main():
    tok = tokenizers()
    rs = runs()
    print(f"{len(rs)} runs", flush=True)
    with ThreadPoolExecutor(16) as pool:
        list(pool.map(fetch, rs))
    qids = kept_qids()
    models, tokens, chars, nonsp = lengths_by_question(rs, qids)
    np.savez_compressed(DATA / "prompt_lengths_by_question.npz", models=np.array(models), qids=np.array(qids),
                        tokens=tokens, chars=chars, chars_no_space=nonsp)

    subj = np.array([q.split("/")[0] for q in qids])
    sup = json.loads((DATA / "mmlu_supercategories.json").read_text())
    cat = {s_: c for c, ss in sup.items() for s_ in ss}
    cats = np.array([cat[s_] for s_ in subj])
    spec = {}
    for _, _, subject, token in rs:
        d = run_dir(subject, token)
        spec[(urllib.parse.unquote(token).replace("_", "/", 1), subject)] = (
            json.loads((d / "run_spec.json").read_text())["adapter_spec"], json.loads((d / "stats.json").read_text()))

    def averages(j, rows):
        return dict(questions=int(rows.sum()), prompt_tokens=round(float(tokens[rows, j].mean()), 2),
                    chars=round(float(chars[rows, j].mean()), 2),
                    chars_no_space=round(float(nonsp[rows, j].mean()), 2))

    by_subject, by_super, whole = [], [], []
    for j, model in enumerate(models):
        for subject in sorted(set(subj)):
            a, stats = spec[(model, subject)]
            by_subject.append(dict(model=model, subject=subject, supercategory=cat[subject],
                                   deployment=a["model_deployment"], **averages(j, subj == subject),
                                   questions_helm=int(stat(stats, "num_instances")),
                                   prompt_tokens_helm=round(stat(stats, "num_prompt_tokens"), 3),
                                   worked_examples=a["max_train_instances"], max_output_tokens=a["max_tokens"]))
        for c in sup:
            by_super.append(dict(model=model, supercategory=c, subjects=len(sup[c]), **averages(j, cats == c)))
        rr = [r for r in by_subject if r["model"] == model]
        whole.append(dict(model=model, deployment=rr[0]["deployment"], tokenizer=tok.get(rr[0]["deployment"], ""),
                          subjects=len(rr), **averages(j, np.ones(len(qids), bool)),
                          five_examples_everywhere=all(r["worked_examples"] == 5 for r in rr),
                          one_output_token_everywhere=all(r["max_output_tokens"] == 1 for r in rr)))
    for name, rows in (("prompt_lengths.csv", whole), ("prompt_lengths_by_supercategory.csv", by_super),
                       ("prompt_lengths_by_subject.csv", by_subject)):
        with open(DATA / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    print(f"wrote {len(whole)} models to data/prompt_lengths*.csv and data/prompt_lengths_by_question.npz")


if __name__ == "__main__":
    main()
