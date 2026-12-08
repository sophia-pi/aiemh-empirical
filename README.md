# The AI Efficient Market Hypothesis: Ensemble Arbitrage and Model Monoculture

Surbhi Goel, Meena Jagadeesan, Michael Kearns, Sophia Pi, Aaron Roth

**Paper:** https://arxiv.org/abs/2612.11677

This repository generates the results reported in our paper (Section 6, Appendices C and D).

## Requirements

- **Python 3.10 or later**, numpy, scipy, pandas and matplotlib.
  Run the following to install:

  ```sh
  python -m pip install -r requirements.txt
  ```
- We use an optimization solver to compute the largest hard core (an LP) and the best generalized weighted vote (an MILP). We solve both with HiGHS, an open-source solver that is included in scipy. 
- **Roughly 650 MB of disk space** if you would like to download the data again (`scripts/build_data.py`). This can be bypassed by using the cleaned data (in `data/`).

## Quick start

```sh
python scripts/build_data.py    # retrieves and cleans the data from HELM public storage
python scripts/build_all.py     # rebuilds every figure and table
```

- **`scripts/build_data.py`** downloads the response of every model to every query from
  the public storage of HELM, reads the prompt lengths, writes the price tables, and builds
  the five markets. The files it writes are also saved in `data/`, so this step can be
  skipped. When it is run, it reports whether each file it rebuilt is identical to the
  saved copy.
- **`scripts/build_all.py`** rebuilds every figure in `figures/` and every table in
  `tables/` from the files in `data/`. By default it uses the unanimous-correction
  frontiers saved in `tables/frontiers/`. With `--frontiers-from-scratch` it recomputes
  them first.

To rebuild everything from the public sources, and run the checks at the
end:

```sh
python scripts/build_all.py --from-scratch
```

## Paper-to-code index

| Paper Location | Description | Code | Output |
|---|---|---|---|
| Appendix C.1 | Benchmark and model responses | `scripts/fetch_helm.py`, `scripts/build_markets.py` | `data/helm_answers.npz`, `data/helm_<date>.npz` |
| Appendix C.2 | Markets: sellers, offers, and their first and last days | `lib/prices.py` | `data/RULES.md`, `data/price_history.csv` |
| Appendix C.3 | Prices and cost per query | `lib/prices.py`, `scripts/fetch_prompt_lengths.py`, `scripts/price_table.py` | `data/prices_by_market.csv`, `data/prompt_lengths.csv` |
| Appendix C.3 | Budget levels and the search for unanimous correction | `lib/data.py` (`budget_grid`), `lib/unanimous.py`, `scripts/compute_frontiers.py` | `tables/frontiers/` |
| Section 6.2, Appendices C.4 and D.1 | Arbitrage gaps: the frontiers and the largest gap of each class | `lib/frontiers.py`, `scripts/arbitrage_gaps.py` | `figures/arbitrage_gaps/`, `tables/frontiers.csv`, `tables/largest_gaps.csv` |
| Section 6.3, Appendices C.5 and D.2 | Error concentration | `scripts/error_concentration.py` | `figures/error_concentration/`, `tables/error_concentration.csv`, `tables/error_concentration_strip_order.csv` |
| Section 6.3, Appendices C.6 and D.2 | Hard cores | `lib/cores.py`, `lib/gw_vote.py`, `scripts/hard_cores.py` | `figures/hard_cores/`, `tables/hard_cores_*.csv`, `tables/hard_cores/` |
| Section 6.3, Appendices C.7 and D.2 | Specialization | `scripts/specialization.py` | `figures/specialization/`, `tables/specialization_*.csv` |

### Figures and tables

| Paper Location | File |
|---|---|
| Figure "Arbitrage gaps" (Section 6.2) | `figures/arbitrage_gaps/arbitrage_gaps_2025-01.pdf` |
| Its left panel for the earlier markets (Appendix D.1) | `figures/arbitrage_gaps/frontiers_<market>.pdf` |
| Figure "Error concentration" (Section 6.3), and its variants (Appendix D.2) | `figures/error_concentration/error_concentration_<market>.pdf` |
| Figure "Hard core" (Section 6.3) | `figures/hard_cores/hard_cores_2025-01.pdf` |
| Figure "Hard core" (Section 6.3) left and right panels for the earlier markets (Appendix D.2) | `figures/hard_cores/eight_models_<market>.pdf`, `figures/hard_cores/three_models_<market>.pdf` |
| Figure "Specialization" (Section 6.3), and its variants (Appendix D.2) | `figures/specialization/supercategories_<market>.pdf`, `figures/specialization/subjects_<market>.pdf` |

Every figure is also written as a PNG next to its PDF.

### Figure data

We save the data used to generate the figures to `tables/`.

| Figure | Files in `tables/` | What they hold |
|---|---|---|
| Arbitrage gaps | `frontiers.csv`, `largest_gaps.csv`, `frontiers/` | Every frontier at every budget level of every market; the largest gap of each class in each market and its budget; the default model, panel, price and number of errors of every group on the unanimous-correction frontier |
| Error concentration | `error_concentration.csv`, `error_concentration_strip_order.csv` | The eight models, the error spread, the theoretical bound and the error spread under independent errors; the position of every query in each figure. The errors of each model on each query are in the market files in `data/` |
| Hard cores | `hard_cores_eight_models.csv`, `hard_cores_three_models.csv`, `hard_cores/` | The mass of each largest hard core, that of the most accurate model on its own, the error of the best generalized weighted vote, and the bound. In `hard_cores/`: for each market and group, the weight of every query in the largest hard core and the alternative key (`hard_core_<group>_<market>.csv`); the weights and offsets of the best vote (`vote_weights_<market>.csv`) and its answer on each combination of outputs (`vote_answers_<market>.csv`); and the position of every query in each figure (`strip_order.csv`) |
| Specialization | `specialization_supercategories.csv`, `specialization_subjects.csv` | Every plotted error, advantage and bound, for each supercategory and each subject in each market |

`checks/check_saved_hard_cores.py` rechecks the saved hard cores and votes directly from
these files.

Note that a largest hard core and a best vote are not unique: other hard cores can have the same mass, and other votes the same error. The mass and the error are exact and do not depend on the machine. The particular hard core and vote that are saved, and so the order of the queries in the hard-core figures, can differ with another version of the solver. On one machine, rerunning gives the same files.

## Layout

| Folder | What it holds |
|---|---|
| `data/` | The five markets, the responses of all 79 models, the prompt lengths, the price records and their rules. `data/README.md` describes every file |
| `lib/` | Shared code: loading a market (`data.py`), sellers, offers and prices with their sources (`prices.py`), the single-model and router frontiers (`frontiers.py`), the unanimous-correction search (`unanimous.py`), the hard core (`cores.py`), the best generalized weighted vote (`gw_vote.py`), and drawing (`style.py`, `strips.py`) |
| `scripts/` | `build_data.py` and `build_all.py`, and one script for each step they run, numbered in its docstring |
| `tables/` | The numbers behind the figures and the text |
| `figures/` | Every figure, as PDF and PNG |
| `checks/` | Independent checks of the results by a second route; `checks/README.md` lists them |

## Where the data comes from

`scripts/build_data.py` runs four steps, each of which can also be run on its own:

| Step | Script | What it does |
|---|---|---|
| 0a | `scripts/fetch_helm.py` | Downloads the responses of the 79 models on the MMLU leaderboard of HELM (release v1.13.0) to `data/raw/`, about 650 MB with step 0b. Files already there are not downloaded again |
| 0b | `scripts/fetch_prompt_lengths.py` | Reads the number of prompt tokens of every model on every query, counts characters for the sellers that charge per character, and writes the prompt-length files |
| 0c | `scripts/price_table.py` | Writes `data/price_history.csv` and `data/prices_by_market.csv` from the price records and the prompt lengths |
| 0d | `scripts/build_markets.py` | Drops the four malformed questions, turns each response into a label (A, B, C, D or no-parse), and writes the five market files and `data/helm_answers.npz` |

We do not download the following inputs:

- **The price records.** The first and last day of every offer and every list price, each
  with its source, were collected by hand from price pages and their archived copies. They
  are kept in `lib/prices.py`. `data/RULES.md` gives the rules, and `data/PRICES.md` prints
  the records model by model.
- **The supercategories.** We take the grouping of the 57 subjects into four supercategories
  from the file [`categories.py`](https://github.com/hendrycks/test/blob/1668818d3b9730255f587f72792441528b991b80/categories.py) in the MMLU repository. The MMLU authors define the
  grouping there in two tables. The first assigns each subject to one of 17 subcategories
  (for example, "college_mathematics" to "math"). The second assigns each subcategory to one
  of four categories: STEM, humanities, social sciences, and "other (business, health,
  misc.)". We combine the two tables, so that each subject gets one category, and we call
  the four categories supercategories. This gives 18 subjects in STEM, 13 in humanities, 12
  in social sciences and 14 in other. The result is saved in
  `data/mmlu_supercategories.json`. We copied it once, and the scripts read the saved file.

## Citation

```bibtex
@misc{goel2026aiemh,
  title         = {The {AI} Efficient Market Hypothesis: Ensemble Arbitrage and Model Monoculture},
  author        = {Goel, Surbhi and Jagadeesan, Meena and Kearns, Michael and Pi, Sophia and Roth, Aaron},
  year          = {2026},
  eprint        = {2612.11677},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2612.11677}
}
```
